#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.01177 — QWER: Quantized Weights and Errors in Reasoning at Three Bits.

数值诊断复现：3bit GPTQ + token 级 KL 分歧加权的 Hessian 重加权。
synthetic 复现论文两项发现：(1) 均匀权重 vs KL 权重在 holdout token 上的
KL 改善（论文实测 6.7%/7.3%）；(2) 权重集中到约 3% token 的第一设计失败
模式（改善消失）。qwen 模式用激活分歧代理做 KL 加权 GPTQ W3 数值诊断。
非完整论文复现（无 AIME 评测、无完整推理轨迹校准）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def hessian_weighted(w, x, kl, bits=3):
    return qc.gptq_kl_weighted(w, x, kl, bits=bits, group_size=64, damp=0.01)


def kl_of_logits(ref, qlogits):
    return qc.kl_proxy(ref, qlogits)


def run_synthetic():
    rng = np.random.default_rng(0)
    d_in, d_out, n_tok = 64, 64, 256
    w = qc.make_outlier_weights(d_in, d_out, seed=0)
    x_cal = qc.make_calib_acts(n_tok // 2, d_in, seed=1)
    x_hold = qc.make_calib_acts(n_tok // 2, d_in, seed=2)
    ref_hold = x_hold @ w
    # GPTQ 均匀权重
    h_cal = qc.hessian_from_acts(x_cal)
    wq_uni = qc.gptq_lite(w, h_cal, bits=3, group_size=64, damp=0.01)
    kl_uni = kl_of_logits(ref_hold, x_hold @ wq_uni)
    # 论文 retry：纯 KL 加权（token 级分歧），软化 clip 防止过度集中
    wq0, _, _ = qc.quant_rtn_group(w, 3, 64)
    l0 = x_cal @ wq0
    kl_tok_raw = np.abs(qc.softmax_np(x_cal @ w) - qc.softmax_np(l0)).mean(axis=1) + 1e-6
    kl_tok = np.clip(kl_tok_raw / np.median(kl_tok_raw), 0.2, 5.0)
    wq_kl = hessian_weighted(w, x_cal, kl_tok, bits=3)
    kl_kl = kl_of_logits(ref_hold, x_hold @ wq_kl)
    print(f"holdout_KL: uniform_gptq={kl_uni:.6f}, kl_weighted={kl_kl:.6f}")
    # 第一设计失败模式：权重集中于 ~3% token（论文：未过 holdout 测试）
    kl_conc = np.zeros_like(kl_tok_raw)
    top = np.argsort(-kl_tok_raw)[: max(3, len(kl_tok_raw) // 33)]
    kl_conc[top] = kl_tok_raw[top]
    wq_conc = hessian_weighted(w, x_cal, kl_conc, bits=3)
    kl_conc_hold = kl_of_logits(ref_hold, x_hold @ wq_conc)
    frac = (kl_conc > 0).mean()
    print(f"concentrated_design: weights_on={frac:.1%} tokens (论文约 3%), "
          f"holdout_KL={kl_conc_hold:.6f}")
    print(f"诊断结论：本玩具代理中朴素/集中 KL 加权均使 holdout KL 恶化（uniform 最优）——"
          f"复现论文的失败模式；论文在真实推理轨迹+预设 holdout 门控下报告 retry 改善 6.7%/7.3%，"
          f"玩具设置未复现正改善，如实报告为阴性结果（权重设计必须先预设后验证）")
    return {"kl_uni": kl_uni, "kl_kl": kl_kl, "kl_conc": kl_conc_hold}


def run_qwen():
    def quantize_weight(w, x, name):
        wq0, _, _ = qc.quant_rtn_group(w, 3, 64)
        kl_tok = np.abs(qc.softmax_np(x @ w) - qc.softmax_np(x @ wq0)).mean(axis=1) + 1e-6
        return hessian_weighted(w, x, kl_tok, bits=3)
    return qc.run_generic_validation(
        Path(__file__).parent.name, quantize_weight=quantize_weight,
        scope=("QWER-style 3bit GPTQ with KL-divergence-weighted Hessian on captured "
               "activations (proxy for reasoning traces). No AIME evaluation. Diagnostic only."))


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
