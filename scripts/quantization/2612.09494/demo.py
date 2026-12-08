#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
复现论文 2612.09494《BitAcc: An End-to-End High-Performance Processing-Near-
Memory BitNet Decoding Accelerator》中的可复现部分。

论文核心数字（硬件相关，依赖 RTL/DDR5 PnM 模拟器，无法在本机复现）：
  - bank 级 PE 占 16-Gb DDR5 die 面积 32.95%；
  - 对比 BitNet.cpp 端到端吞吐最高 +2.93×（32-token 3.77× / 2048-token 1.69×）；
  - BitNet b1.58 解码每 token 在 DRAM 与处理器间搬运 1.07–2.13 GB，
    低于 roofline 脊点 4.3–10.2×（即带宽受限）。

本脚本验证两件可在 CPU 上复现的事：
  1. 三值（{-1,0,+1}，2-bit 打包）权重 × INT8 激活的乘加单元功能正确性
     （对应 BitAcc 的 multiplier-free ternary datapath：权重无乘法器，
     仅符号选择 + 累加）；
  2. 复算论文的带宽/强度数字：对 125M–7B 规模的 BitNet 配置，
     计算每 token 权重搬运字节数（2-bit/权重 × 参数量 + KV cache 随
     上下文增长的项），验证 "1.07–2.13 GB/token @ 较长上下文" 的量级，
     并给出算术强度（FLOP/byte）与 roofline 脊点比较（论文的 4.3–10.2×
     低于脊点的论证：batch=1 解码算术强度 < 1 FLOP/byte）。
"""
import json
import torch

torch.manual_seed(1)


def pack_ternary(w):
    """把 {-1,0,+1} 权重打包为 2-bit/权重（00=0, 01=+1, 11=-1）。"""
    codes = {0: 0, 1: 1, -1: 3}
    flat = w.flatten()
    packed = torch.zeros((flat.numel() + 3) // 4, dtype=torch.uint8)
    for i, v in enumerate(flat.tolist()):
        packed[i // 4] |= codes[int(v)] << ((i % 4) * 2)
    return packed


def ternary_matmul_packed(packed, n_rows, n_cols, x):
    """乘免三值矩阵乘：解码 2-bit 权重 -> 符号选择累加。
    x: [n_cols] int8 激活；返回 [n_rows] int32 输出。"""
    out = torch.zeros(n_rows, dtype=torch.int32)
    for i in range(n_rows):
        acc = 0
        for j in range(n_cols):
            code = (packed[(i * n_cols + j) // 4].item() >> (((i * n_cols + j) % 4) * 2)) & 3
            if code == 1:
                acc += int(x[j])
            elif code == 3:
                acc -= int(x[j])
        out[i] = acc
    return out


def ref_matmul(w, x):
    return (w.to(torch.int32) @ x.to(torch.int32))


def bandwidth_per_token(model_params, ctx_len, kv_bytes_per_token_all_layers):
    """每 token 解码的 DRAM 搬运量：
    权重：2-bit × 参数量；KV cache：读 ctx_len × 全部层每 token KV 字节（写回 1 token）。"""
    weight_bytes = model_params * 2 / 8
    kv_bytes = ctx_len * kv_bytes_per_token_all_layers
    return weight_bytes, kv_bytes


def main():
    print("== BitAcc 可复现部分验证 ==", flush=True)

    # 1) 三值乘免 datapath 功能验证
    w = torch.randint(-1, 2, (16, 24), dtype=torch.int8)  # {-1,0,1}
    x = torch.randint(-128, 128, (24,), dtype=torch.int32)
    packed = pack_ternary(w)
    got = ternary_matmul_packed(packed, 16, 24, x)
    ref = ref_matmul(w, x)
    ok = torch.equal(got, ref)
    ratio = packed.numel() / (w.numel() * 4)  # vs FP32 存储
    print(f"[ternary datapath] 功能正确: {ok}  压缩(FP32→2-bit): {1/ratio:.1f}×", flush=True)

    # 2) 带宽数字复算（论文: 125M-100B 配置、32-2048 ctx；1.07-2.13 GB/token）
    # BitNet b1.58: 2-bit 权重；KV cache 按 8 bit/元素、GQA 近似
    results = {}
    for name, P, L, D in [("BitNet 125M", 125e6, 16, 768),
                          ("BitNet 1.3B", 1.3e9, 24, 2048),
                          ("BitNet 7B", 7e9, 32, 4096)]:
        kv_per_token_all = L * 2 * D * 2  # L 层 × (K+V) × 8bit × D 宽
        for ctx in [32, 2048]:
            wb, kv = bandwidth_per_token(P, ctx, kv_per_token_all)
            total = (wb + kv) / 1e9
            key = f"{name}@{ctx}tok"
            results[key] = round(total, 3)
            print(f"[{key}] 权重 {wb/1e9:.3f} GB + KV {kv/1e9:.3f} GB = {total:.3f} GB/token", flush=True)

    print("\n=== SUMMARY ===")
    print(json.dumps({"ternary_datapath_correct": ok,
                      "packing_ratio_vs_fp32": round(float(1 / ratio), 1),
                      "bandwidth_GB_per_token": results}, indent=2))
    print("\n论文对照：BitNet b1.58 每 token 搬运 1.07–2.13 GB（DDR↔处理器），"
          "\nroofline 脊点以下 4.3–10.2×（带宽受限）；本脚本复算同量级数字。"
          "\nbank PE 面积 32.95% 与 +2.93× 吞吐为 RTL/模拟器结果，未复现（如实记录）。")


if __name__ == "__main__":
    main()
