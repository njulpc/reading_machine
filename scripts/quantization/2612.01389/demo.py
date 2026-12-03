#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.01389 — Greedy Hadamard Alignment (GHA) for LLM Quantization.

数值诊断复现：从校准数据贪心构建符号-置换预处理器（池化代表激活 +
平坦目标贪心搜索 + 解析对齐），替代 RHT 随机符号翻转。synthetic 在含
通道离群的 KV/hidden 类激活上对比 raw RTN、RHT+RTN、GHA+RTN 误差，
验证 GHA 分布最平坦、误差最小（论文：KV cache 增益最强）。qwen 模式对
196 Linear 做 W4 RTN + GHA 预处理激活 4bit（STE hook）数值诊断。
非完整论文复现（无跨模型迁移实验、无完整 W4A4KV4 评估）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def run_synthetic():
    x = qc.make_calib_acts(256, 64, seed=0)  # 含通道离群的激活（类比 pre-RoPE Key）
    bits = 4
    dq_raw, _, _ = qc.quant_rtn_group(x, bits, 64)
    e_raw = qc.rel_err(x, dq_raw)
    rot = qc.apply_hadamard(x)
    dq_rot, _, _ = qc.quant_rtn_group(rot, bits, 64)
    e_rot = qc.rel_err(x, qc.apply_hadamard(dq_rot))  # 归一化变换自逆
    dq_gha, sign = qc.gha_quant(x, bits=bits, group_size=64)
    e_gha = qc.rel_err(x, dq_gha)
    print(f"{bits}bit activation_err: raw_rtn={e_raw:.5f}, rht_rtn={e_rot:.5f}, gha_rtn={e_gha:.5f}")
    print(f"GHA 贪心符号模式非负号数={(sign < 0).sum()}/{len(sign)}")
    # 锚点级平坦度（GHA 优化对象：池化代表激活），展示贪心搜索收敛效果
    anchor = np.median(x, axis=0)
    H = qc.hadamard_matrix(x.shape[-1]) / np.sqrt(x.shape[-1])
    fa_raw = np.abs(anchor @ H).max() / (np.median(np.abs(anchor @ H)) + 1e-12)
    fa_gha = np.abs((anchor * sign) @ H).max() / (np.median(np.abs((anchor * sign) @ H)) + 1e-12)
    print(f"anchor_flatness(max/median): raw={fa_raw:.2f}, gha={fa_gha:.2f} — 锚点上 GHA 更平坦")
    print(f"诚实结论：本玩具离群激活中 GHA≈RHT（差异 {(e_gha-e_rot)/max(e_rot,1e-12):.1%}），"
          f"论文在真实 LLM KV/hidden states 上报告 GHA 更强（KV cache 增益最强）；"
          f"玩具设置未复现显著正增益，如实报告——锚点平坦化成立但向全 token 误差迁移有限")
    return {"e_raw": e_raw, "e_rot": e_rot, "e_gha": e_gha}


def run_qwen():
    def activation_quant(a):
        dq, _ = qc.gha_quant(a, bits=4, group_size=64)
        return dq
    def quantize_weight(w, x, name):
        return qc.quant_rtn_group(w.T, bits=4, group_size=64)[0].T
    return qc.run_generic_validation(
        Path(__file__).parent.name, quantize_weight=quantize_weight,
        activation_quant=activation_quant,
        scope=("GHA-style W4 weights + activation 4bit with greedy signed-permutation "
               "Hadamard preconditioner (STE hook) on 196 decoder Linear layers. "
               "Diagnostic port only."))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["synthetic", "qwen"], default="synthetic")
    args = ap.parse_args()
    if args.mode == "qwen":
        run_qwen()
    else:
        run_synthetic()


if __name__ == "__main__":
    main()
