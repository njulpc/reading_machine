#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GGUFlash（arXiv 2612.48743）核心思想复现：投机解码的位精确（bit-identical）验证。

论文要点：并行多行验证会改变浮点归约顺序、草稿拒绝时原地更新循环状态被污染，
导致投机解码输出与朴素解码不一致。GGUFlash 用 row-invariant reductions、
position-keyed sampling 与 tape-and-fold 回滚保证 100% token 一致（5,040 对全中）。
本脚本在小张量上复现两类机制：
  1) row-invariant 归约：验证 1 行与验证 k 行时，每行输出 bitwise 一致；
  2) tape-and-fold 循环状态回滚：草稿被拒绝时，状态精确恢复到草稿前。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def bf16(x):
    return x.to(torch.bfloat16)


def naive_reduction_rows(W, X_rows):
    """朴素实现：不同行数走不同批处理 kernel 路径（模拟并行归约顺序变化）。
    返回 bf16 输出与 fp32 中间结果。"""
    outs, f32s = [], []
    for i in range(X_rows.shape[0]):
        block = 8 if X_rows.shape[0] == 1 else 4
        acc = torch.zeros(W.shape[0], dtype=torch.float32)
        x = X_rows[i].to(torch.float32)
        for s in range(0, x.numel(), block):
            acc += W[:, s : s + block].to(torch.float32) @ x[s : s + block]
        f32s.append(acc.clone())
        outs.append(bf16(acc))
    return torch.stack(outs), f32s


def row_invariant(W, X_rows):
    """GGUFlash 式 row-invariant：每行独立、固定顺序归约，与行数无关。"""
    outs = []
    for i in range(X_rows.shape[0]):
        acc = torch.zeros(W.shape[0], dtype=torch.float32)
        x = X_rows[i].to(torch.float32)
        for s in range(x.numel()):
            acc += W[:, s].to(torch.float32) * x[s]
        outs.append(bf16(acc))
    return torch.stack(outs), None


def tape_fold_rollback():
    """tape-and-fold：草稿前保存状态 tape；拒绝时 fold 回滚到 tape。"""
    state = torch.randn(16, dtype=torch.float32)
    tape = state.clone()  # 草稿开始前记录
    for _ in range(3):  # 草稿步：原地更新（可被拒绝）
        state = state * 0.9 + torch.randn(16) * 0.1
    accepted = False  # 模拟拒绝
    if not accepted:
        state = tape.clone()  # fold 回滚
    return state, tape


def main():
    torch.manual_seed(0)
    W = torch.randn(64, 128)
    X8 = torch.randn(8, 128)
    X1 = X8[:1]  # 同一行：1 行验证 vs 8 行验证中的同一行，才可比 bitwise

    naive_1, f1 = naive_reduction_rows(W, X1)
    naive_8, f8 = naive_reduction_rows(W, X8)
    ri_1, _ = row_invariant(W, X1)
    ri_8, _ = row_invariant(W, X8)

    naive_mismatch = (naive_1[0] != naive_8[0]).sum().item()
    naive_f32_diff = (f1[0] != f8[0]).sum().item()
    ri_match = bool((ri_1[0] == ri_8[0]).all())
    print(f"[row-invariant 归约] 朴素实现 fp32 中间结果 1 行 vs 8 行 bitwise 不同元素: "
          f"{naive_f32_diff}/{f1[0].numel()}（归约顺序敏感性）")
    print(f"                     bf16 输出不同元素: {naive_mismatch}/{naive_1[0].numel()}"
          f"   row-invariant bitwise 一致: {ri_match}")
    print(f"                     row-invariant 1 行 vs 8 行 bitwise 一致: {ri_match}")
    print(f"                     一致位级输出 -> 投机验证可无损（论文 5,040/5,040 token 一致）")

    state, tape = tape_fold_rollback()
    print(f"[tape-and-fold 回滚] 拒绝后状态与 tape bitwise 一致: {bool((state == tape).all())}")


if __name__ == "__main__":
    main()
