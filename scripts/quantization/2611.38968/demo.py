#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.38968 — Joint KV-Cache and Recurrent-State Quantization 复现。

论文要点：在同一内存预算下联合分配 KV cache 与 recurrent state 的量化位宽；
误差弱耦合假设下分别标定二者敏感度，并用误差反馈(error feedback)抑制
state 舍入误差在长序列上的累积。

兼容说明：Qwen3-0.6B 为稠密(full attention)模型，无 recurrent state。
本 demo 在 synthetic 模式下用张量代理模拟 KV/state 联合预算分配；
qwen 模式对真实 KV 投影权重执行论文的联合位宽分配逻辑（state 部分以
第二 KV 张量代理），不声称复现 hybrid 模型的 state 语义。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def proxy_err(t, bits):
    """量化到 bits 位时的归一化重建误差（敏感度代理）。"""
    dq, _ = qc.quant_tensor_rtn(t, bits)
    return qc.rel_err(t, dq)


def allocate_budget(kv, state, budget_bits=10):
    """网格搜索 (kv_bits, state_bits)，满足 kv_bits+state_bits<=budget，误差最小。

    对应论文：弱耦合下分别对 KV 与 state 求误差曲线，再按预算联合选点。
    """
    best = None
    for kb in (2, 3, 4, 6, 8):
        for sb in (2, 3, 4, 6, 8):
            if kb + sb > budget_bits:
                continue
            e = proxy_err(kv, kb) + proxy_err(state, sb)
            if best is None or e < best[0]:
                best = (e, kb, sb)
    return best[1], best[2], best[0]


def quantize_state_with_error_feedback(seq_deltas, bits=4, use_ef=True):
    """state 序列递推量化：s_t = s_{t-1} + delta_t，误差反馈缓冲抑制漂移。"""
    s = np.zeros_like(seq_deltas[0])
    ef = np.zeros_like(seq_deltas[0])
    ref = np.zeros_like(seq_deltas[0])
    for d in seq_deltas:
        ref = ref + d
        s = s + d
        if use_ef:
            q = qc.quant_tensor_rtn(s + ef, bits)[0]
            ef = (s + ef) - q
            s = q
        else:
            s = qc.quant_tensor_rtn(s, bits)[0]
    return qc.rel_err(ref, s)


def run_synthetic():
    rng = np.random.default_rng(0)
    kv = rng.standard_normal((256, 128))
    state = rng.standard_normal((256, 128)) * 0.5
    kb, sb, err = allocate_budget(kv, state, budget_bits=10)
    print(f"budget=10bits -> kv_bits={kb}, state_bits={sb}, proxy_err={err:.5f}")
    deltas = [rng.standard_normal((128,)) * 0.3 for _ in range(200)]
    e_ef = quantize_state_with_error_feedback(deltas, bits=4, use_ef=True)
    e_no = quantize_state_with_error_feedback(deltas, bits=4, use_ef=False)
    print(f"4bit state, 200 steps: err_with_error_feedback={e_ef:.5f}, err_without={e_no:.5f}")
    print(f"memory_ratio_vs_bf16={(kb + sb) / 32:.3f}")
    return {"kv_bits": kb, "state_bits": sb, "ef_err": e_ef, "noef_err": e_no}


def run_qwen():
    ok, payload = qc.try_load_qwen()
    if not ok:
        print("QWEN_BLOCKED:", payload)
        return {"qwen": "blocked"}
    mdl = payload["model"]
    import torch
    wk = wv = None
    for n, p in mdl.named_parameters():
        if p.dim() == 2 and "k_proj" in n:
            wk = p.detach().float().cpu().numpy()
        if p.dim() == 2 and "v_proj" in n:
            wv = p.detach().float().cpu().numpy()
        if wk is not None and wv is not None:
            break
    kb, sb, err = allocate_budget(wk, wv, budget_bits=10)
    print(f"qwen k_proj/v_proj budget=10 -> k_bits={kb}, v_bits={sb}, proxy_err={err:.5f}")
    return {"qwen": "ok", "k_bits": kb, "v_bits": sb}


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
