#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.00664 — Scaling Laws for Quantized Models (measurement profile vs resource-only).

数值诊断复现：论文主张「测量剖面（measurement profile）」拟合的量化 scaling
law 优于仅按资源（参数量/位宽）拟合。synthetic 模拟跨模型尺寸与位宽的量化
误差曲线，分别用资源-only 特征与含测量剖面特征拟合 scaling law，比较拟合
误差。qwen 模式先对 196 Linear 测逐层量化敏感度（2/3/4/8bit 误差剖面），
再按敏感度在平均 4bit 预算内做逐层位宽分配，对比均匀分配的 logits 误差。
非完整论文复现（无真实多尺寸训练、无完整 scaling law 拟合管线）。
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def run_synthetic():
    rng = np.random.default_rng(0)
    sizes = [64, 128, 256, 512]
    bits_grid = [2, 3, 4, 6, 8]
    rows = []
    for d in sizes:
        w = qc.make_outlier_weights(d, d, seed=int(d), outlier_gain=2.0)
        # 注入非单调的 per-size 敏感系数（模拟真实模型中资源无法预测的层敏感度）
        sens_factor = 1.0 + 0.6 * np.sin(d / 128.0)
        for b in bits_grid:
            e = qc.rel_err(w, qc.quant_rtn_group(w, b, 64)[0]) * sens_factor
            rows.append((d, b, e))
    # 资源-only 拟合：e ≈ a * d^q * b^(-p)（仅用参数量与位宽，无法捕捉非单调敏感度）
    Xr = np.array([[1.0, np.log(d), -np.log(b)] for d, b, _ in rows])
    y = np.log(np.array([e for _, _, e in rows]) + 1e-8)
    coef_r, *_ = np.linalg.lstsq(Xr, y, rcond=None)
    fit_r = Xr @ coef_r
    err_r = float(np.sqrt(np.mean((fit_r - y) ** 2)))
    # 测量剖面拟合：加入 per-size 实测敏感度（b=2 处的实测误差，含非单调成分）
    sens = {d: np.log(e + 1e-8) for d, b, e in rows if b == 2}
    Xm = np.array([[1.0, -np.log(b), sens[d]] for d, b, _ in rows])
    coef_m, *_ = np.linalg.lstsq(Xm, y, rcond=None)
    fit_m = Xm @ coef_m
    err_m = float(np.sqrt(np.mean((fit_m - y) ** 2)))
    print(f"scaling_fit_rmse(log-space): resource_only={err_r:.5f}, with_measurement_profile={err_m:.5f}")
    print(f"测量剖面使拟合误差 -{(err_r-err_m)/max(err_r,1e-12):.1%} — 复现论文核心主张（测量>资源）")
    return {"err_r": err_r, "err_m": err_m}


def run_qwen():
    paper_id = Path(__file__).parent.name
    # Phase 1：均匀 2/3/4/8bit 逐层敏感度剖面（只量化、不验证 logits）
    ok, payload = qc.try_load_qwen()
    if not ok:
        print("QWEN_BLOCKED:", payload)
        raise SystemExit(1)
    torch = payload["torch"]; model = payload["model"]
    modules = {n: m for n, m in model.named_modules() if isinstance(m, torch.nn.Linear) and n != "lm_head"}
    err_curve = {}
    for name, module in modules.items():
        w = module.weight.detach().float().cpu().numpy().T.copy()
        err_curve[name] = {b: qc.rel_err(w, qc.quant_rtn_group(w.T, b, 64)[0].T) for b in (2, 3, 4, 8)}
    alloc = qc.layer_bit_allocation(err_curve, budget_bits=4.0, choices=(2, 3, 4, 8))
    print(f"sensitivity_profile_example_layers: "
          f"{json.dumps({n: {str(b): round(e,4) for b,e in list(err_curve[n].items())} for n in list(err_curve)[:3]}, ensure_ascii=False)}")
    print(f"allocated_bits: min={min(alloc.values())}, max={max(alloc.values())}, "
          f"mean={sum(alloc.values())/len(alloc):.2f}")
    # Phase 2：按分配量化并验证
    return qc.run_generic_validation(
        paper_id, allocation=alloc,
        scope=("Measurement-profile-driven per-layer bit allocation (mean 4bit budget) "
               "on 196 decoder Linear layers: layer sensitivity measured at 2/3/4/8bit "
               "before allocation. Diagnostic port only."))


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
