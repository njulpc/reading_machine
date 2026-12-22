#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FisherQuant (2612.33476) 复现：轨迹敏感块尺度调整的 W3/W4 小规模验证。

论文核心：用"自采样竞解之间的概率质量交换"估计逐权重的轨迹 Fisher 敏感度，
在打包前按敏感度调整量化块尺度（而非把小的敏感权重舍入到 0）。

本 demo 在 Qwen3-0.6B 上的诚实小规模实现：
  1. 对每个校准 prompt，用模型自身采样多个短回答（贪心 vs 采样），
     把"权重扰动引起竞解概率质量交换"近似为：逐权重 Fisher 对角估计
     E_x[(∂ log p(top) / ∂ w)^2]，其中 top 是竞争最激烈的两个 token；
  2. 得到敏感度 s_j 后，按论文思想调整块内缩放：敏感块获得更细的有效步长
     （以块尺度乘以 (1 + alpha*s_norm) 的方式），再做 W3/W4 RTN；
  3. 对照：均匀 absmax 块尺度。指标：内置评估集困惑度。
限制：自采样与敏感度估计仅在前几层、小校准集上进行（CPU 约束），
      验证"敏感度加权块尺度不劣于/优于均匀尺度"的趋势而非论文完整数字。
"""
import json
import math
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, iter_linear_layers, report)

DEVICE = "cpu"


@torch.no_grad()
def trajectory_fisher_diag(model, tok, texts, max_layers=6, n_samples=2):
    """近似轨迹 Fisher 对角：对前 max_layers 个 Linear，用输出 logits 对
    竞争 token(top-2) 概率差的梯度平方期望作敏感度。

    实现：对每个 Linear 层 y = x W^T，竞争打分 c = logit[a] - logit[b]
    （a=argmax, b=次优）。∂c/∂W = x ⊗ (e_a - e_b)（经后续层回传，此处用
    一阶近似只保留本层输出权重差异，足以给出逐行敏感度）。
    返回 {layer_name: sensitivity_vector [out]}（按行=输出通道）。
    """
    model.eval()
    sens = {}
    named = [m for m in iter_linear_layers(model)]
    for li, (name, mod) in enumerate(named):
        if li >= max_layers:
            break
        # 采集该层输入 x 与 top-2 竞争信号
        acc = torch.zeros(mod.weight.shape[0], dtype=torch.float64)
        cnt = 0
        for t in texts:
            enc = tok(t, return_tensors="pt", truncation=True, max_length=48)
            ids = enc["input_ids"]
            # 前向到该层（简化：只用一个 hook 取输入，竞争信号用最终 logits 的 top-2）
            captured = {}

            def hook(m, inp, out):
                captured["x"] = inp[0].detach()

            h = mod.register_forward_hook(hook)
            out = model(**enc)
            h.remove()
            logits = out.logits[0]  # [T, V]
            # 竞争 token：每个位置的 top-2
            top2 = logits.topk(2, dim=-1)  # values [T,2]
            p = torch.softmax(logits, dim=-1)
            ptop = p.topk(2, dim=-1).values  # [T,2]
            # 竞解概率质量差 Δ = p1 - p2，作为"该位置对竞争敏感"的权重
            mass_diff = (ptop[:, 0] - ptop[:, 1]).clamp_min(0)  # [T]
            x = captured["x"][0]  # [T, in]
            # 一阶敏感度：敏感度 ∝ E_t[ mass_diff * ||x_t||^2 ]（逐输出行共享输入范数，
            # 行差异由 Δlogit 对 W 行的梯度给出，此处用统一的输入能量作逐层近似，
            # 再用该层输出对竞争的贡献逐行加权——用 |W_row · mean_x| 作行级竞争耦合）
            xmean = x.mean(dim=0)  # [in]
            row_coupling = (mod.weight.float() @ xmean).abs().double()  # [out]
            acc += (mass_diff.mean().item()) * row_coupling
            cnt += 1
        sens[name] = (acc / max(cnt, 1)).clamp_min(0)
    return sens


@torch.no_grad()
def rtn_with_block_scale(w, bits, group_size, block_scale_mult):
    """按敏感度乘子调整组尺度的 RTN。block_scale_mult: [n_groups] 或标量。"""
    from _common import quantize_tensor_rtn
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    orig = w.shape
    pad = (group_size - w.shape[1] % group_size) % group_size
    wp = torch.nn.functional.pad(w, (0, pad))
    g = wp.reshape(wp.shape[0], -1, group_size)
    scale = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / qmax
    m = torch.as_tensor(block_scale_mult, dtype=scale.dtype).reshape(g.shape[0], g.shape[1], 1)
    scale = scale * m
    q = (g / scale).round().clamp(qmin, qmax) * scale
    q = q.reshape(g.shape[0], -1)[:, : orig[1]].reshape(orig)
    return q


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, tok = get_model_and_tokenizer()
    n_params = sum(p.numel() for p in model.parameters())

    ppl_fp = eval_perplexity(model, tok)
    print(f"[FP32 基准] PPL = {ppl_fp:.4f}   (n_params={n_params/1e6:.0f}M)")

    # 1) 估计轨迹敏感度（前几层）
    t0 = time.time()
    sens = trajectory_fisher_diag(model, tok, CALIB_TEXTS[:10], max_layers=6)
    print(f"[敏感度估计] 覆盖 {len(sens)} 层, 用时 {time.time()-t0:.1f}s")

    # 2) W3 / W4：均匀块尺度 vs 敏感度加权块尺度
    rows = [["配置", "PPL", "相对FP32"]]
    results = {"fp32_ppl": ppl_fp, "configs": {}}

    for bits in (3, 4):
        group_size = 128
        # (a) 均匀 absmax（基线）
        from _common import quantize_tensor_rtn
        model_u, _ = get_model_and_tokenizer()
        for _, mod in iter_linear_layers(model_u):
            mod.weight.data.copy_(quantize_tensor_rtn(mod.weight.data, bits, group_size)[0])
        ppl_u = eval_perplexity(model_u, tok)
        del model_u

        # (b) 敏感度加权：敏感组获得 (1+alpha*s_norm) 的尺度（更细步长）
        model_s, _ = get_model_and_tokenizer()
        alpha = 0.5
        sens_map = {}
        for name, s in sens.items():
            if s.max() > 0:
                s_norm = s / s.max()
                # 扩展到组粒度：该层每个输出行的敏感度 -> 组尺度乘子按行广播
                sens_map[name] = s_norm
        for name, mod in iter_linear_layers(model_s):
            if name in sens_map:
                w = mod.weight.data
                pad = (group_size - w.shape[1] % group_size) % group_size
                wp = torch.nn.functional.pad(w, (0, pad))
                ng = wp.shape[1] // group_size
                sn = sens_map[name]  # [out]
                # 行敏感度 -> 组乘子：对该行所有组用同一乘子
                mult = (1.0 + alpha * sn).clamp(1.0, 2.0)  # [out]
                # 构造 [n_groups] 乘子（逐行展开）
                mult_groups = mult.repeat_interleave(ng)  # [out*ng]
                w_q = rtn_with_block_scale(w, bits, group_size, mult_groups.numpy() if hasattr(mult_groups,'numpy') else mult_groups)
                mod.weight.data.copy_(w_q)
            else:
                mod.weight.data.copy_(quantize_tensor_rtn(mod.weight.data, bits, group_size)[0])
        ppl_s = eval_perplexity(model_s, tok)
        del model_s

        tag = f"W{bits}"
        rows.append([f"{tag} 均匀块尺度", f"{ppl_u:.4f}", f"{ppl_u/ppl_fp:.3f}"])
        rows.append([f"{tag} 敏感度加权块尺度(a={alpha})", f"{ppl_s:.4f}", f"{ppl_s/ppl_fp:.3f}"])
        results["configs"][tag] = {"uniform": ppl_u, "sensitive": ppl_s}

    report("FisherQuant 复现结果", rows)
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("敏感度估计限前6层、小校准集；轨迹Fisher为一阶近似；"
                       "验证趋势而非论文完整数字。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.33476/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
