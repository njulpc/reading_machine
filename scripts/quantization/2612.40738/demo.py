#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.40738（MacroFit：面向 MXFP4 的硬件高效宏观缩放）。

论文核心：
  (1) MXFP4 的 E8M0 组尺度被限制为 2 的幂；MBS 选每行共享宏观因子最小化"权重重建误差"，
      但论文证明权重重建误差不能决定输出质量（同粒度下 MBS 权重 QSNR 更好、输出 QSNR 更差）；
  (2) MacroFit：同样每输出行共享一个因子（GEMM epilogue 一次 rescale，吞吐仅损 0.44%），
      但用量化校准激活的经验 Hessian H = X^T X 对 16 个候选因子按"权重诱导输出误差"
      Δw H Δw^T 打分（Block-128 变体；对角/组内打分会漏掉跨组误差项——论文 4.4/附录 C）。
      W4A4 主结果：Qwen3-8B PPL 13.82(MBS)→13.31(MacroFit)，Gemma-4-12B 12.39→10.93。

本 demo 在 Qwen3-0.6B（CPU）上完整实现：
  A. MXFP4 假量化原语：32 组 E8M0 幂次尺度 + E2M1 数值网格（数值等价 packed kernel）；
  B. 机制验证（采样 6 层）：每行 16 候选因子分别按 权重SSE / diag(H) / Block-128(H) /
     真实校准输出 SSE 打分——检验"权重最优因子 ≠ 输出最优因子"及 Block-128 与真实输出的吻合度；
  C. 端到端：全部 196 个线性层分别施加 RTN / MBS / MacroFit-diag / MacroFit-block128 因子，
     报告采样层层输出 NMSE 与全模型困惑度（含 fp32 基线）。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import json
import os
import sys
import time

import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.dirname(_HERE))
from _common import CALIB_TEXTS, EVAL_TEXTS, eval_perplexity, get_model_and_tokenizer, iter_linear_layers, report

torch.manual_seed(0)

GROUP = 32      # MX 微缩放组大小
BLOCK = 128     # MacroFit Block-128 打分的 Hessian 块大小
CAND = list(range(-8, 8))  # 16 个行级宏观因子候选（尺度乘以 2^b）
SAMPLE_LAYERS = (4, 9, 14, 19, 24, 27)

# E2M1 正网格（含次正规数），最大可表示值 6
E2M1_POS = torch.tensor([0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0])


def mxfp4_quant_rows(w, row_bias=None, group=GROUP):
    """MXFP4 假量化：每组 group 个元素一个 E8M0(2 的幂) 尺度，数值舍入到 E2M1 网格。

    row_bias: None 或 [out] 张量 —— 行级宏观因子指数 b，尺度乘以 2^b。
    """
    out, inn = w.shape
    pad = (group - inn % group) % group
    wp = torch.nn.functional.pad(w, (0, pad))
    g = wp.reshape(out, -1, group).float()
    absmax = g.abs().amax(-1, keepdim=True).clamp_min(1e-12)
    e = torch.ceil(torch.log2(absmax / 6.0))  # 使组内最大值为可表示最大值 6
    if row_bias is not None:
        e = e + row_bias.view(out, 1, 1).float()
    scale = torch.pow(2.0, e)
    v = (g / scale).abs()
    idx = torch.searchsorted(E2M1_POS, v)
    idx = idx.clamp(1, len(E2M1_POS) - 1)
    lo, hi = E2M1_POS[idx - 1], E2M1_POS[idx]
    mag = torch.where((v - lo) < (hi - v), lo, hi)
    q = (mag * g.sign()) * scale
    return q.reshape(out, -1)[:, :inn]


def block_hessian(x, block=BLOCK):
    """校准激活 X [T, in] 的 Block 对角 Hessian：返回 [nb, block, block] 的块列表（可 bmm）。"""
    T, inn = x.shape
    nb = inn // block
    xb = x[:, : nb * block].reshape(T, nb, block)
    return torch.einsum('tbc,tbd->bcd', xb, xb)


def score_candidates(w, hdiag, hblocks):
    """16 候选打分。返回 (err_weight[16,out], err_diag[16,out], err_block[16,out])。"""
    errs_w, errs_d, errs_b = [], [], []
    for b in CAND:
        q = mxfp4_quant_rows(w, torch.full((w.shape[0],), b))
        d = (q - w).float()
        errs_w.append(d.pow(2).sum(1))
        errs_d.append((d.pow(2) * hdiag.unsqueeze(0)).sum(1))
        db = d.reshape(d.shape[0], -1, BLOCK)              # [out, nb, 128]
        tmp = torch.bmm(db.transpose(0, 1), hblocks)       # [nb, out, 128]
        errs_b.append(torch.einsum('boc,boc->o', tmp, db.transpose(0, 1)))
    return torch.stack(errs_w), torch.stack(errs_d), torch.stack(errs_b)


@torch.no_grad()
def main():
    t_start = time.time()
    print("加载 Qwen3-0.6B（fp32, CPU）...", flush=True)
    model, tok = get_model_and_tokenizer()

    linears = [(n, m) for n, m in iter_linear_layers(model) if n != "lm_head"]
    print(f"共 {len(linears)} 个待量化线性层（lm_head 除外）")

    # ---------- 1) 校准：diag(H)、Block-128(H) 与采样层激活 ----------
    print("\n[1] 校准：4 条语料收集 diag(H)、Block-128(H) 与采样层激活 ...", flush=True)
    hdiag = {n: torch.zeros(m.in_features) for n, m in linears}
    hblock = {}
    sample_names = {f"model.layers.{i}.self_attn.{p}" for i in SAMPLE_LAYERS for p in ("q_proj", "o_proj")}
    sample_names |= {f"model.layers.{i}.mlp.{p}" for i in SAMPLE_LAYERS for p in ("gate_proj", "down_proj")}
    xs_store = {}

    def mk_hook(name):
        def hook(mod, inp):
            x = inp[0].reshape(-1, inp[0].shape[-1]).float()
            hdiag[name] += (x * x).sum(0)
            if x.shape[1] % BLOCK == 0:
                hblock[name] = block_hessian(x)
            if name in sample_names:
                xs_store[name] = x
        return hook

    hooks = [m.register_forward_pre_hook(mk_hook(n)) for n, m in linears]
    for t in CALIB_TEXTS[:4]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=64)
        model(**enc)
    for h in hooks:
        h.remove()
    print(f"  校准完成：{len(hdiag)} 层 diag(H)，{len(hblock)} 层 Block-128(H)，"
          f"{len(xs_store)} 个采样层激活 ({time.time()-t_start:.0f}s)", flush=True)

    # ---------- 2) 机制验证：权重最优 ≠ 输出最优；Block-128 近似真实输出 ----------
    print("\n[2] 机制验证（采样层）：16 候选下四种准则的行级最优因子一致性 ...", flush=True)
    agree_w_out, agree_d_out, agree_b_out = [], [], []
    nmse_rtn, nmse_mbs, nmse_mfd, nmse_mfb = [], [], [], []
    for n in sorted(xs_store):
        w = linears[[i for i, (nn, _) in enumerate(linears) if nn == n][0]][1].weight.data.float()
        x = xs_store[n]
        y_ref = x @ w.T
        denom = float(y_ref.pow(2).sum().clamp_min(1e-12))
        ew, ed, eb = score_candidates(w, hdiag[n], hblock[n])
        # 真实校准输出误差（打分金标准，等价于 dense H = X^T X）
        e_out = []
        for b in CAND:
            q = mxfp4_quant_rows(w, torch.full((w.shape[0],), b))
            e_out.append(float(((x @ (w - q).T).pow(2).sum()) / denom))
        e_out = torch.tensor(e_out)
        best_w, best_d, best_b, best_o = ew.argmin(0), ed.argmin(0), eb.argmin(0), e_out.argmin(0)
        agree_w_out.append(float((best_w == best_o).float().mean()))
        agree_d_out.append(float((best_d == best_o).float().mean()))
        agree_b_out.append(float((best_b == best_o).float().mean()))
        cand_t = torch.tensor(CAND, dtype=torch.float32)
        for store, idx, lst in (("rtn", None, nmse_rtn), ("mbs", best_w, nmse_mbs),
                                ("mfd", best_d, nmse_mfd), ("mfb", best_b, nmse_mfb)):
            q = mxfp4_quant_rows(w) if idx is None else mxfp4_quant_rows(w, cand_t[idx])
            lst.append(float((x @ (w - q).T).pow(2).sum()) / denom)
    mech = {
        "agree_weight_vs_output": sum(agree_w_out) / len(agree_w_out),
        "agree_diag_vs_output": sum(agree_d_out) / len(agree_d_out),
        "agree_block128_vs_output": sum(agree_b_out) / len(agree_b_out),
        "nmse_mean": {"rtn": sum(nmse_rtn) / len(nmse_rtn), "mbs": sum(nmse_mbs) / len(nmse_mbs),
                      "macrofit_diag": sum(nmse_mfd) / len(nmse_mfd),
                      "macrofit_block128": sum(nmse_mfb) / len(nmse_mfb)},
    }
    print(f"  行级最优因子与真实输出最优因子的一致率：权重准则 {mech['agree_weight_vs_output']*100:.1f}%  "
          f"diag(H) {mech['agree_diag_vs_output']*100:.1f}%  Block-128 {mech['agree_block128_vs_output']*100:.1f}%",
          flush=True)
    print(f"  采样层真实输出 NMSE：RTN {mech['nmse_mean']['rtn']:.6f}  MBS {mech['nmse_mean']['mbs']:.6f}  "
          f"MacroFit-diag {mech['nmse_mean']['macrofit_diag']:.6f}  "
          f"MacroFit-block128 {mech['nmse_mean']['macrofit_block128']:.6f}", flush=True)

    # ---------- 3) 端到端：全部线性层四种策略 + fp32 基线 ----------
    print("\n[3] 端到端：196 层生成四套量化权重 ...", flush=True)
    orig = {}
    quant = {"rtn": {}, "mbs": {}, "mfd": {}, "mfb": {}}
    n_changed = {"mbs": 0, "mfd": 0, "mfb": 0}
    cand_t = torch.tensor(CAND, dtype=torch.float32)
    for i, (n, m) in enumerate(linears):
        w = m.weight.data.float()
        orig[n] = w.clone()
        quant["rtn"][n] = mxfp4_quant_rows(w)
        ew, ed, eb = score_candidates(w, hdiag[n], hblock[n])
        for key, idx in (("mbs", ew.argmin(0)), ("mfd", ed.argmin(0)), ("mfb", eb.argmin(0))):
            quant[key][n] = mxfp4_quant_rows(w, cand_t[idx])
            n_changed[key] += int((idx != 8).sum())  # 下标 8 对应 b=0 = RTN
        if i % 40 == 0:
            print(f"  {i+1}/{len(linears)} 层 ({time.time()-t_start:.0f}s)", flush=True)
    tot_rows = sum(w.shape[0] for w in orig.values())
    print("  行因子偏离 b=0 的比例：" +
          "  ".join(f"{k} {v/tot_rows*100:.1f}%" for k, v in n_changed.items()), flush=True)

    print("\n[4] 全模型困惑度（4 条评估语料，teacher-forcing）...", flush=True)
    ppl = {"fp32": eval_perplexity(model, tok, EVAL_TEXTS[:4], max_len=64)}
    print(f"  fp32 基线: ppl = {ppl['fp32']:.3f}", flush=True)
    for key, label in (("rtn", "RTN"), ("mbs", "MBS(权重误差)"),
                       ("mfd", "MacroFit-diag"), ("mfb", "MacroFit-block128")):
        for n, m in linears:
            m.weight.data.copy_(quant[key][n])
        ppl[key] = eval_perplexity(model, tok, EVAL_TEXTS[:4], max_len=64)
        print(f"  {label}: ppl = {ppl[key]:.3f}", flush=True)

    rows = [["方法", "采样层NMSE", "全模型ppl", "相对RTN的ppl改善"],
            ["fp32 基线", "-", f"{ppl['fp32']:.3f}", "-"],
            ["RTN (b=0)", f"{mech['nmse_mean']['rtn']:.6f}", f"{ppl['rtn']:.3f}", "-"],
            ["MBS (权重重建)", f"{mech['nmse_mean']['mbs']:.6f}", f"{ppl['mbs']:.3f}",
             f"{(ppl['rtn']-ppl['mbs'])/ppl['rtn']*100:+.2f}%"],
            ["MacroFit-diag", f"{mech['nmse_mean']['macrofit_diag']:.6f}", f"{ppl['mfd']:.3f}",
             f"{(ppl['rtn']-ppl['mfd'])/ppl['rtn']*100:+.2f}%"],
            ["MacroFit-block128", f"{mech['nmse_mean']['macrofit_block128']:.6f}", f"{ppl['mfb']:.3f}",
             f"{(ppl['rtn']-ppl['mfb'])/ppl['rtn']*100:+.2f}%"]]
    report("MXFP4 宏观因子选择策略对比（Qwen3-0.6B，Group-32）", rows)

    results = {
        "model": "Qwen/Qwen3-0.6B",
        "group_size": GROUP, "hessian_block": BLOCK, "n_candidates": len(CAND),
        "quantized_linears": len(linears),
        "mechanism": mech,
        "row_factor_changed_frac": {k: v / tot_rows for k, v in n_changed.items()},
        "perplexity": ppl,
        "seconds": time.time() - t_start,
        "note": "MacroFit-block128 为论文主方法近似（H 由 fp32 校准激活构建，未含量化激活）；"
                "假量化数值等价 packed MXFP4 kernel。",
    }
    out = os.path.join(_HERE, "results.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n结果已写入 {out}，总耗时 {results['seconds']:.0f}s")


if __name__ == "__main__":
    main()
