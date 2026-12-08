#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Partial numerical diagnostic; see README for paper differences and validation scope."""
import json
import torch

torch.manual_seed(1)


def pack_ternary(w):
    """把 {-1,0,+1} 权重打包为 2-bit/权重（00=0, 01=+1, 11=-1）。"""
    if not torch.isin(w,torch.tensor([-1,0,1])).all(): raise ValueError("not ternary")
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
            if code == 2: raise ValueError("reserved code")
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
    kv_bytes = (ctx_len + 1) * kv_bytes_per_token_all_layers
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
    assert ok
    ratio = packed.numel() / (w.numel() * 4)  # vs FP32 存储
    print(f"[ternary datapath] 功能正确: {ok}  压缩(FP32→2-bit): {1/ratio:.1f}×", flush=True)

    # 2) 带宽数字复算（论文: 125M-100B 配置、32-2048 ctx；1.07-2.13 GB/token）
    # BitNet b1.58: 2-bit 权重；KV cache 按 8 bit/元素、GQA 近似
    results = {}
    for name, P, L, D in [("BitNet 125M", 125e6, 16, 768),
                          ("BitNet 1.3B", 1.3e9, 24, 2048),
                          ("BitNet 7B", 7e9, 32, 4096)]:
        kv_per_token_all = L * 2 * D * 2  # illustrative MHA, BF16 KV: 2 bytes per element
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
    print('Illustrative 2-bit weights + BF16 MHA KV read/write accounting. Not checkpoint traffic, roofline, or hardware speedup validation.')





def ternary(w):
    scale=w.abs().mean(1,keepdim=True).clamp_min(1e-12)
    return (w/scale).round().clamp(-1,1)*scale


if __name__ == '__main__':
    import argparse,sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from review_common import run_qwen,affine
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=['all','toy','qwen'],default='all')
    args=parser.parse_args();torch.set_num_threads(4)
    if args.mode in ('all','toy'):main()
    if args.mode in ('all','qwen'):
        run_qwen('2612.09494',lambda w,n,x,g:ternary(w),activation_bits=8,gradients=False)
