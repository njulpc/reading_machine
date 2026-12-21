#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.31117 —— 面向多核 AI 推理加速器的硬件感知全栈 PTQ。

论文要点：把量化当作"精度/存储/吞吐"联合优化而非最小化量化误差；
硬件支持格式、计算单元、ISA 与 runtime/编译器约束全部进入优化问题；
格式设计空间（元素/scale 数据类型、group size、层级 scale，MXFP/NVFP 及
非标准构造）也是搜索变量；核心实证：纸面误差最小的方案未必改善 Pareto 前沿。

本复现（单卡 CPU，Qwen3-0.6B）：
1. 定义一个模拟多核边缘加速器的硬件模型：支持的格式集合 + 每格式存储成本
   （元素位宽 + scale 开销）+ 每格式相对解码吞吐（带宽受限解码 ∝ 算力/字节）。
   刻意设置 FP8 在该硬件上"纸面精度好但算力慢"（模拟论文指出的陷阱）。
2. 校准：一次前向捕获全部线性层输入激活，估计逐输入通道二阶矩 E[x^2]
   （Hessian 对角代理），据此计算逐输出通道、逐格式的加权量化误差 —
   这是"硬件感知的误差-成本联合优化"中误差侧的替代实现。
3. 两种分配策略（拉格朗日价格扫描，逐通道选格式）：
   - error-only：min 误差 + λ·存储   —— "只优化论文指标"的纸面基线
   - joint：min 误差 + λ·存储 + μ·(存储/吞吐) —— 本文方法
   两者在相同平均存储预算下求解。
4. 真实执行：按分配结果对 Qwen3-0.6B 全模型逐通道混合格式假量化，
   评测困惑度；并用硬件成本模型估计每种方案的模拟解码吞吐。
5. 结论检验：joint 是否在几乎不损失精度的前提下获得显著更高模拟吞吐。

与论文差异（如实声明）：无真实 RISC-V 加速器与 K-quant 基线；吞吐为成本
模型估计而非实测；格式集合为模拟子集。验证的是方法论论点：精度/存储/吞吐
联合优化能在同存储下推开 Pareto 前沿，且纯误差最小化会系统性偏向慢格式。
"""
import json
import time
from pathlib import Path

import torch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # scripts/quantization
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, report, quantize_tensor_rtn)

torch.manual_seed(0)

# ---------------- 模拟硬件模型 ----------------
# name: (元素位宽, scale位宽, group_size, 相对解码算力)
# 存储成本 bytes/weight = elem + scale/group；解码吞吐 ∝ 算力/bytes（带宽受限）
FORMATS = {
    "FP16": dict(elem=16, scale=0, group=1, speed=1.0),
    "INT8.g128": dict(elem=8, scale=16, group=128, speed=1.6),
    "INT6.g128": dict(elem=6, scale=16, group=128, speed=1.4),   # 纸面误差小、硬件无快路径（慢）
    "INT4.g128": dict(elem=4, scale=16, group=128, speed=3.2),
    "FP4.mx.g32": dict(elem=4, scale=8, group=32, speed=2.6),     # MXFP 风格
}
FNAMES = list(FORMATS)


def bytes_per_weight(f):
    m = FORMATS[f]
    return (m["elem"] + (m["scale"] / m["group"] if m["scale"] else 0.0)) / 8.0


def _rtn_anybits(w, bits, group):
    """RTN 假量化，支持任意 2–16 bit（quantize_tensor_rtn 仅支持 2/3/4/8）。"""
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    if group > 0:
        pad = (group - w.shape[1] % group) % group
        wp = torch.nn.functional.pad(w, (0, pad))
        g = wp.reshape(w.shape[0], -1, group)
    else:
        g = w.reshape(w.shape[0], 1, -1)
    absmax = g.abs().amax(-1, keepdim=True).clamp_min(1e-8) / qmax
    best_s, best_e = absmax.clone(), torch.full_like(absmax, float("inf"))
    for r in (1.0, 0.95, 0.9, 0.85, 0.8, 0.7):
        sc = absmax * r
        q = (g / sc).round().clamp(qmin, qmax) * sc
        e = (q - g).pow(2).mean(-1, keepdim=True)
        better = e < best_e
        best_s = torch.where(better, sc, best_s)
        best_e = torch.where(better, e, best_e)
    q = (g / best_s).round().clamp(qmin, qmax) * best_s
    return q.reshape(w.shape[0], -1)[:, : w.shape[1]]


def quantize_rows(w, fmt):
    m = FORMATS[fmt]
    if fmt == "FP16":
        return w.clone()
    bits = m["elem"]
    q = _rtn_anybits(w, bits, m["group"] if m["group"] > 1 else -1)
    if fmt == "FP4.mx.g32":
        # MXFP 风格：scale 为 2 的幂（E8M0）→ 块内最大值的 2 的幂缩放
        g = m["group"]
        pad = (g - w.shape[1] % g) % g
        wp = torch.nn.functional.pad(w, (0, pad))
        blocks = wp.reshape(w.shape[0], -1, g)
        amax = blocks.abs().amax(-1, keepdim=True).clamp_min(1e-8)
        scale = torch.exp2(torch.ceil(torch.log2(amax / 6.0)))  # E4M3-ish 动态范围 6
        q = (blocks / scale).round().clamp(-3, 3) * scale
        q = q.reshape(w.shape[0], -1)[:, : w.shape[1]]
    return q


def main():
    t0 = time.time()
    print("[1/5] 加载 Qwen3-0.6B ...", flush=True)
    model, tok = get_model_and_tokenizer()
    layers = model.model.layers
    linear_names = ["self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj",
                    "self_attn.o_proj", "mlp.gate_proj", "mlp.up_proj", "mlp.down_proj"]

    # 保存原始权重
    saved = {}
    for l, lyr in enumerate(layers):
        for nm in linear_names:
            mod = lyr.get_submodule(nm)
            saved[(l, nm)] = mod.weight.data.clone()
    n_params = sum(w.numel() for w in saved.values())
    print(f"  模型加载 {time.time()-t0:.1f}s；参数量(线性层) {n_params/1e6:.0f}M", flush=True)

    # ---------- [2/5] 校准：捕获各线性层输入，估计 E[x^2] ----------
    print("[2/5] 校准前向（捕获线性层输入激活）...", flush=True)
    inputs = {(l, nm): [] for l in range(len(layers)) for nm in linear_names}
    hooks = []
    for l, lyr in enumerate(layers):
        for nm in linear_names:
            def mk(key):
                def hook(mod, inp, out):
                    inputs[key].append(inp[0].detach().reshape(-1, inp[0].shape[-1]).float().pow(2).mean(0))
                return hook
            hooks.append(lyr.get_submodule(nm).register_forward_hook(mk((l, nm))))
    with torch.no_grad():
        for t in CALIB_TEXTS:
            enc = tok(t, return_tensors="pt", truncation=True, max_length=48)
            model(**enc)
    for h in hooks:
        h.remove()
    h2 = {k: torch.stack(v).mean(0) for k, v in inputs.items()}  # 逐输入通道 E[x^2]
    print("  校准完成", flush=True)

    # ---------- [3/5] 逐通道逐格式加权误差 ----------
    print("[3/5] 计算逐输出通道加权误差 ...", flush=True)
    # 汇总所有通道：errs [n_ch, n_fmt], rows 记录归属
    all_errs, all_keys, all_rows = [], [], []
    for key, w in saved.items():
        h = h2[key].clamp_min(0) + 1e-8
        base = (w.pow(2) * h).sum(1).clamp_min(1e-12)   # [out]
        errs = []
        for f in FNAMES:
            wq = quantize_rows(w, f)
            e = (((wq - w).pow(2) * h).sum(1) / base).clamp_min(1e-12)
            errs.append(torch.log1p(e))                    # 对数压缩，避免数值跨度
        all_errs.append(torch.stack(errs, 1))
        for o in range(w.shape[0]):
            all_keys.append(key)
            all_rows.append(o)
    E = torch.cat(all_errs)                                  # [N, n_fmt]
    B = torch.tensor([bytes_per_weight(f) for f in FNAMES])  # [n_fmt]
    S = torch.tensor([FORMATS[f]["speed"] for f in FNAMES])
    cost = B / S                                             # 解码时间代理（越小越快）
    N = E.shape[0]
    print(f"  通道总数 {N}", flush=True)

    # ---------- [4/5] 两种分配策略（拉格朗日扫描） ----------
    print("[4/5] 拉格朗日价格扫描求解两种分配 ...", flush=True)
    BUDGET_BITS = 6.5  # 平均存储预算（bit/weight）：INT6 单独可行、INT4 与 8-bit 可混合

    def allocate(lam, mu):
        """逐通道选格式：min 误差 + lam*bytes + mu*cost。返回 [N] 格式下标。"""
        return (E + lam * B + mu * cost).argmin(1)

    def stats(pick):
        avg_bytes = B[pick].mean().item()
        # 模拟解码吞吐（相对 FP16=1）：总参数字节 / 逐格式解码时间加权和
        thr = (B[0] * N) / (B[pick] / S[pick]).sum().item()
        return avg_bytes * 8, thr

    def total_err(pick):
        return E[torch.arange(N), pick].sum().item()

    # error-only（纸面基线）：min 误差 + lam*bytes，预算内取误差最小
    best_e = None
    for lam in torch.arange(0.0, 0.30, 0.002):
        pick = allocate(float(lam), 0.0)
        bits, thr = stats(pick)
        if bits <= BUDGET_BITS:
            te = total_err(pick)
            if best_e is None or te < best_e[0]:
                best_e = (te, pick.clone(), bits, thr, float(lam))
    assert best_e, "error-only 预算内无可行解"
    _, pick_error, bits_e, thr_e, lam_e = best_e
    err_floor = best_e[0]

    # joint（本文方法）：预算内且总误差 <= 1.2*err_floor，最大化模拟吞吐
    best_j = None
    for lam in torch.arange(0.0, 0.30, 0.004):
        for mu in torch.arange(0.0, 0.30, 0.004):
            pick = allocate(float(lam), float(mu))
            bits, thr = stats(pick)
            if bits <= BUDGET_BITS and total_err(pick) <= 1.2 * err_floor:
                if best_j is None or thr > best_j[0]:
                    best_j = (thr, pick.clone(), bits, thr, float(lam), float(mu))
    assert best_j, "joint 预算内无可行解"
    _, pick_joint, bits_j, thr_j, lam_j, mu_j = best_j
    print(f"  error-only: {bits_e:.2f} bit, 模拟吞吐 {thr_e:.3f}, λ={lam_e:.3f}", flush=True)
    print(f"  joint:      {bits_j:.2f} bit, 模拟吞吐 {thr_j:.3f}, λ={lam_j:.3f}, μ={mu_j:.3f}", flush=True)
    fmt_share = lambda pick: {FNAMES[i]: round((pick == i).float().mean().item(), 4) for i in range(len(FNAMES))}
    print(f"  格式占比 error-only: {fmt_share(pick_error)}", flush=True)
    print(f"  格式占比 joint:      {fmt_share(pick_joint)}", flush=True)

    # ---------- [5/5] 真实量化执行 + 端到端评估 ----------
    print("[5/5] 端到端评估（全模型逐通道假量化，评测困惑度）...", flush=True)

    def apply_alloc(pick):
        idx = 0
        for key, w in saved.items():
            out_dim = w.shape[0]
            wq = w.clone()
            for fi, f in enumerate(FNAMES):
                mask = pick[idx: idx + out_dim] == fi
                if mask.any():
                    rows = mask.nonzero(as_tuple=True)[0]
                    wq[rows] = quantize_rows(w[rows], f)
            mod = layers[key[0]].get_submodule(key[1])
            mod.weight.data.copy_(wq)
            idx += out_dim

    def restore():
        for key, w in saved.items():
            layers[key[0]].get_submodule(key[1]).weight.data.copy_(w)

    restore()
    ppl_fp = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"  FP32 基线 PPL = {ppl_fp:.4f}", flush=True)

    rows = [["方案", "存储(bit/权重)", "模拟解码吞吐", "PPL", "ΔPPL vs FP32"]]
    results = {"fp32_ppl": ppl_fp, "hardware_model": {f: FORMATS[f] for f in FNAMES},
               "budget_bits": BUDGET_BITS}

    # 基线：uniform INT4 g128
    restore()
    for key, w in saved.items():
        layers[key[0]].get_submodule(key[1]).weight.data.copy_(quantize_rows(w, "INT4.g128"))
    ppl_u4 = eval_perplexity(model, tok, EVAL_TEXTS)
    rows.append(["uniform INT4.g128", f"{bytes_per_weight('INT4.g128')*8:.2f}",
                 f"{(B[0]*N)/(B[3]/S[3]*N):.3f}", f"{ppl_u4:.4f}", f"{ppl_u4-ppl_fp:+.4f}"])
    results["uniform_int4"] = {"ppl": ppl_u4}
    print(f"  uniform INT4: PPL={ppl_u4:.4f}", flush=True)

    for name, pick, bits, thr in [("error-only", pick_error, bits_e, thr_e),
                                  ("joint(ours)", pick_joint, bits_j, thr_j)]:
        restore()
        apply_alloc(pick)
        ppl = eval_perplexity(model, tok, EVAL_TEXTS)
        rows.append([name, f"{bits:.2f}", f"{thr:.3f}", f"{ppl:.4f}", f"{ppl-ppl_fp:+.4f}"])
        results[name] = {"ppl": ppl, "bits": bits, "sim_throughput": thr}
        print(f"  {name}: PPL={ppl:.4f}", flush=True)
    restore()

    report("结果汇总（窗口论文 2612.31117 复现）", rows)
    print(f"\n总耗时 {time.time()-t0:.1f}s")
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1, default=lambda o: float(o)))
    print(f"结果已写入 {out}")


if __name__ == "__main__":
    main()
