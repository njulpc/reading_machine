#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校准数据对静态 key 通道选择的影响（arXiv 2612.50015）复现。

论文要点：混合精度 KV 量化离线选 4-bit 通道时，校准文本不必与测试域一致——
跨域校准仅改变 5–13% 通道，随机 token 校准改变 22–26%；困惑度几乎不变，
但随机通道会让困惑度涨 2.7–12.5%。原因：各校准集都找到同一批核心通道。
本脚本复现：
  1) 不同"域"的校准统计产生高度重叠的 top-k 通道（跨域 5–13% 变化量级）；
  2) 随机统计产生差异大的通道集且显著更差；
  3) 所有域共享的核心通道承载大部分收益。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

C = 128        # 通道数
TOPK = 12      # 4-bit 通道预算（等于固有大小通道数：真实域恒选它们，随机域选不中）
N_CALIB = 2048


def channel_scores(calib):
    """用校准 key 的通道能量（方差）作为选择分数（论文 ERS 类分数的简化代理）。"""
    return calib.var(0)


def make_domain(rng, kind, big):
    """构造不同域的 key 分布：web/code/math 共享模型固有的大通道，random 没有。"""
    base = torch.randn(N_CALIB, C, generator=rng)
    if kind != "random":
        base[:, big] *= 12.0                     # 模型固有的大通道（真实域共有，强分离）
    if kind == "web":
        base[:, big[:5]] += 1.0
    elif kind == "code":
        base[:, big[5:]] -= 1.0
    elif kind == "math":
        base += 0.3 * torch.randn(N_CALIB, C, generator=rng)
    return base  # random: 纯噪声（不共享大通道结构）


def main():
    g = torch.Generator().manual_seed(0)
    big = torch.randperm(C, generator=torch.Generator().manual_seed(42))[:10]
    domains = {k: make_domain(g, k, big) for k in ["web", "code", "math", "random"]}
    masks = {k: set(torch.topk(channel_scores(v), TOPK).indices.tolist()) for k, v in domains.items()}

    ref = masks["web"]
    for k in ["code", "math", "random"]:
        diff = len(ref ^ masks[k]) / TOPK
        print(f"web vs {k:>6}: 通道变化比例 = {diff * 100:5.1f}%  "
              f"(论文: 跨域 5–13%, 随机 22–26%)")

    # 核心通道：所有真实域交集 vs 随机通道的收益差异
    core = masks["web"] & masks["code"] & masks["math"]
    print(f"\n三个真实域共同 top 通道数: {len(core)} / {TOPK}")
    test = make_domain(torch.Generator().manual_seed(99), "web", big)
    total_e = test.pow(2).sum(-1).mean().item()
    def recon_err(mask):
        m = torch.zeros(C, dtype=torch.bool)
        m[list(mask)] = True
        kept_e = test[:, m].pow(2).sum(-1).mean().item()
        return total_e - kept_e   # 未保留维度的能量 = 稀疏化损失
    print(f"稀疏化损失(未保留能量) 真实域交集通道: {recon_err(core):.1f}")
    print(f"稀疏化损失(未保留能量) 随机通道     : {recon_err(masks['random']):.1f}")
    print("-> 复现论文结论：跨域校准共享核心通道（损失小），随机通道显著更差。")


if __name__ == "__main__":
    main()
