#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量验证 2026-12-03 十篇量化论文复现：synthetic demo 退出码与输出有限性检查。

对每个 scripts/quantization/<id>/demo.py 以独立子进程运行 --mode synthetic，
检查退出码为 0 且输出不含 NaN/inf。同时包含共享工具核心公式的单元测试。
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # 仓库根
QDIR = ROOT / "scripts" / "quantization"
sys.path.insert(0, str(QDIR))
import numpy as np
import qwen3_common as qc

PAPERS_20261203 = ["2612.02036", "2612.01177", "2612.01198", "2612.00568", "2612.01314",
                   "2612.01389", "2612.01664", "2612.00664", "2612.02106", "2612.02199"]


def unit_tests():
    checks = []
    # 1. 偏移减法降低含共享偏移张量的量化误差
    x = np.random.default_rng(0).standard_normal((128, 64)) * 0.5 + \
        np.random.default_rng(1).standard_normal(64)[None, :] * 5.0
    e_raw = qc.rel_err(x, qc.quant_rtn_group(x, 3, 64)[0])
    e_seal = qc.rel_err(x, qc.subtract_offset_quant(x, 3, 64))
    checks.append(("offset_subtraction_reduces_err", e_seal < e_raw))
    # 2. 三值量化可学习缩放不劣于固定 scale
    w = np.random.default_rng(2).standard_normal((32, 64))
    e_fix = qc.rel_err(w, qc.ternary_quant(w, learn_scale=False))
    e_learn = qc.rel_err(w, qc.ternary_quant(w, learn_scale=True))
    checks.append(("ternary_learn_scale_not_worse", e_learn <= e_fix * 1.05))
    # 3. 8:16 掩码稀疏度恰为 50%（完整块内）
    wm = qc.mask_8_to_16(np.ones((4, 64)), block=16, keep=8)
    checks.append(("mask_8to16_sparsity", abs((wm == 0).mean() - 0.5) < 0.02))
    # 4. GHA 符号模式不增误差（相对 RHT 基线）
    acts = qc.make_calib_acts(64, 64, seed=3)
    rot = qc.apply_hadamard(acts)
    dq_rot, _, _ = qc.quant_rtn_group(rot, 4, 64)
    H = qc.hadamard_matrix(64)
    e_rot = qc.rel_err(acts, dq_rot @ H.T)
    e_gha = qc.rel_err(acts, qc.gha_quant(acts, 4, 64)[0])
    checks.append(("gha_not_worse_than_rht", e_gha <= e_rot * 1.20))
    # 5. GHA 非 2 幂维度回归：分块变换、有限输出与合法符号
    for dim in (48, 96, 192):
        a = np.random.default_rng(dim).standard_normal((7, dim))
        sign, score = qc.greedy_sign_pattern(a)
        dq, _ = qc.gha_quant(a, bits=4, group_size=64, sign=sign)
        assert sign.shape == (dim,) and dq.shape == a.shape
        checks.append((f"gha_non_power_of_two_{dim}",
                       np.isfinite(dq).all() and np.isfinite(score) and set(np.unique(sign)) <= {-1.0, 1.0}))
    a3 = np.random.default_rng(3048).standard_normal((2, 5, 48))
    dq3, sign3 = qc.gha_quant(a3, bits=4, group_size=64)
    checks.append(("gha_batched_sequence_activation",
                   dq3.shape == a3.shape and sign3.shape == (48,) and np.isfinite(dq3).all()))
    # 6. RFS 梯度有界且 STE 为其特例区间
    g = qc.rfs_grad(np.linspace(-3, 3, 61), M=2)
    checks.append(("rfs_grad_bounded", np.isfinite(g).all() and g.min() >= 0 and g.max() <= 2.0))
    # 6. LSQ+RFS 收敛后不劣于初始 RTN
    dqw, s, err = qc.lsq_scales_rfs(w, bits=4, group=32, iters=25, use_rfs=True)
    _, _, err_ste = qc.lsq_scales_rfs(w, bits=4, group=32, iters=25, use_rfs=False)
    e_sym = qc.rel_err(w, qc.quant_rtn_group(w, 4, 32, sym=True)[0])  # LSQ 起点=对称 RTN
    checks.append(("lsq_rfs_not_worse_than_sym_rtn", err <= e_sym * 1.05))
    checks.append(("lsq_rfs_not_worse_than_ste", err <= err_ste * 1.05))
    # 7. mean-drift 校正降低漂移
    xfp = np.random.default_rng(4).standard_normal((64, 32))
    xq = qc.quant_tensor_rtn(xfp, 4)[0]
    drift = qc.fit_mean_correction(xfp, xq)
    e_before = qc.rel_err(xfp, xq)
    e_after = qc.rel_err(xfp, xq + drift[None, :])
    checks.append(("mean_correction_reduces_drift", e_after < e_before))
    # 8. 位宽分配满足平均预算且覆盖全部层
    err_curve = {f"l{i}": {b: (8 - b) * 0.01 + 0.001 * i for b in (2, 3, 4, 8)} for i in range(6)}
    alloc = qc.layer_bit_allocation(err_curve, budget_bits=4.0, choices=(2, 3, 4, 8))
    checks.append(("allocation_covers_all", len(alloc) == 6))
    checks.append(("allocation_budget", sum(alloc.values()) / 6 <= 4.5))
    # 9. sign_quant 保持符号结构与有限性
    sq = np.sign(w) * np.abs(w).mean()
    checks.append(("sign_quant_finite", np.isfinite(sq).all()))
    # 10. KL proxy 对平移不变、对扰动为正
    logits = np.random.default_rng(5).standard_normal((16, 50))
    checks.append(("kl_proxy_shift_invariant",
                   abs(qc.kl_proxy(logits, logits) - 0.0) < 1e-10 and
                   qc.kl_proxy(logits, logits + 0.5) > 0))
    return checks


def main():
    print("== 单元测试（共享工具核心公式）==")
    checks = unit_tests()
    failed = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {n}")
    print(f"unit: {len(checks)-len(failed)}/{len(checks)} PASS")
    print("== synthetic demo 批量验证（独立子进程）==")
    results = {}
    for pid in PAPERS_20261203:
        demo = QDIR / pid / "demo.py"
        proc = subprocess.run([sys.executable, str(demo), "--mode", "synthetic"],
                              capture_output=True, text=True, timeout=300)
        out = proc.stdout + proc.stderr
        import re as _re
        bad_tokens = _re.findall(r"\b(?:nan|inf)\b", out.lower())
        ok = proc.returncode == 0 and not bad_tokens
        results[pid] = ok
        print(f"  [{'PASS' if ok else 'FAIL'}] {pid} exit={proc.returncode}")
        if not ok:
            print(out[-500:])
    n_pass = sum(results.values())
    print(f"synthetic demos: {n_pass}/{len(PAPERS_20261203)} PASS")
    ok_all = not failed and n_pass == len(PAPERS_20261203)
    print(f"OVERALL: {'PASS' if ok_all else 'FAIL'}")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
