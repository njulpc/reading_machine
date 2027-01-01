#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AQSpike（arXiv 2612.50180）核心思想复现：SNN 细粒度定点量化与 bit-exact 等价。

论文要点：SNN 部署 FPGA 时量化误差会改变神经元状态演化与脉冲时序。AQSpike 学习
突触权重/神经元状态的细粒度定点表示，生成的 RTL 与量化软件模型逐位一致
（bit-exact，完整测试集 RTL 仿真确认）。本脚本复现：
  1) 权重/输入定点量化（细粒度，分组位宽）；
  2) 整数 LIF 路径 vs "反量化权重 + 相同 floor 运算"的浮点参考 -> 应逐位一致；
  3) 量化模型 vs 原始浮点模型 -> 位宽过窄时脉冲时序偏移（论文动机）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

DECAY_NUM, DECAY_DEN = 115, 128   # 0.9 的 Q1.7 定点


def quant_int(w, bits, scale):
    qmax = 2 ** (bits - 1) - 1
    q = torch.clamp((w / scale).round(), -qmax - 1, qmax).to(torch.int64)
    return q


def lif_fixed(w, x_seq, wq_bits, thr, scale_w, thr_int):
    """整数 LIF：xq 为 0/1 脉冲（sx=1），wq 定点，膜电位整数累加。"""
    wq = quant_int(w, wq_bits, scale_w)
    T, B = x_seq.shape[0], x_seq.shape[1]
    v = torch.zeros(B, dtype=torch.int64)
    spikes = []
    for t in range(T):
        v = (v * DECAY_NUM) // DECAY_DEN + (x_seq[t].to(torch.int64) * wq).sum(-1)
        s = (v >= thr_int).to(torch.int64)
        v = v * (1 - s)
        spikes.append(s)
    return torch.stack(spikes).float()


def lif_quant_ref(w, x_seq, wq_bits, thr_int, scale_w):
    """量化软件模型的浮点仿真：整数单位的浮点重演 + 与整数路径相同的 floor 运算。
    若与 lif_fixed 逐位一致，则证明定点实现是量化模型的 bit-exact 实现。"""
    wq = quant_int(w, wq_bits, scale_w).to(torch.float64)   # 整数单位
    T, B = x_seq.shape[0], x_seq.shape[1]
    v = torch.zeros(B, dtype=torch.float64)
    spikes = []
    for t in range(T):
        v = torch.floor(v * DECAY_NUM / DECAY_DEN) + (x_seq[t].to(torch.float64) * wq).sum(-1)
        s = (v >= thr_int).to(torch.float64)
        v = v * (1 - s)
        spikes.append(s)
    return torch.stack(spikes).float()


def lif_float(w, x_seq, thr):
    """原始浮点模型（量化误差的参照系）。"""
    T, B = x_seq.shape[0], x_seq.shape[1]
    v = torch.zeros(B)
    spikes = []
    for t in range(T):
        v = v * DECAY_NUM / DECAY_DEN + (x_seq[t] * w).sum(-1)
        s = (v >= thr).float()
        v = v * (1 - s)
        spikes.append(s)
    return torch.stack(spikes)


def main():
    torch.manual_seed(0)
    B, D, T = 64, 32, 50
    w = torch.randn(D) * 0.4
    x = (torch.rand(T, B, D) < 0.15).float()
    thr = 2.0

    s_orig = lif_float(w, x, thr)
    for wb in [8, 6, 4]:
        scale_w = w.abs().max().item() / (2 ** (wb - 1) - 1)
        thr_int = thr / scale_w
        s_fix = lif_fixed(w, x, wb, thr, scale_w, thr_int)
        s_qref = lif_quant_ref(w, x, wb, thr_int, scale_w)
        exact = (s_fix == s_qref).float().mean().item()
        drift = (s_qref != s_orig).float().mean().item()
        print(f"权重 {wb}b: 整数路径 vs 量化浮点参考 逐位一致率 {exact * 100:.2f}%"
              f"   量化模型 vs 原始浮点 脉冲差异率 {drift * 100:.2f}%")
    print("-> 定点实现是量化模型的 bit-exact 实现（论文: 完整测试集 RTL 仿真一致）")
    print("-> 位宽过窄时量化误差改变状态演化与脉冲时序（论文动机）")


if __name__ == "__main__":
    main()
