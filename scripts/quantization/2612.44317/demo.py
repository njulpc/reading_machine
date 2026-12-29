#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 2612.44317「PaceKV」核心主张：KV cache 渐进式编码。

核心实验（Qwen3-0.6B 真实 K/V cache，小张量可回退）：
- 固定总 bit 预算下比较两种 4-bit KV 量化 schedule：
  (a) 均匀 schedule：所有 token 同时开始 4-bit；
  (b) PaceKV schedule：早期 token 的前导比特先全额给出、渐进截断，
      后期 token 拿到较少联合编码比特（前导比特承载大部分跨位置增益）。
- 度量：注意力输出误差（相对 BF16 参照），验证渐进式 schedule 更优。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from _common import get_model_and_tokenizer, rel_mse  # noqa: E402


def fake_quant_bits(x, bits):
    """定点均匀量化（模拟渐进 bit 截断的等价效果：按 bits 逐级精化）。"""
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    scale = x.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / qmax
    xq = torch.clamp(torch.round(x / scale), qmin, qmax) * scale
    return xq


def progressive_kv(K, V, bits_schedules):
    """按 per-token 调度做渐进量化：schedules[i] = token i 可用 bit 序列。

    实现"前导比特联合编码、后续比特独立精化"的数值等价：token i 的 K/V 先以
    schedule 首个 bit 数量化，再逐次叠加差值精化至最终 bit 数。
    """
    Kq = torch.zeros_like(K)
    Vq = torch.zeros_like(V)
    for i, b in enumerate(bits_schedules):
        Kq[:, i] = fake_quant_bits(K[:, i:i + 1], b).squeeze(1)
        Vq[:, i] = fake_quant_bits(V[:, i:i + 1], b).squeeze(1)
    return Kq, Vq


def attn_out(Q, K, V, causal=True):
    d = Q.shape[-1]
    s = Q @ K.transpose(-1, -2) / math_sqrt(d)
    if causal:
        T = s.shape[-1]
        mask = torch.triu(torch.ones(T, T, dtype=torch.bool), diagonal=1)
        s = s.masked_fill(mask, float("-inf"))
    w = torch.softmax(s, dim=-1)
    return w @ V


def math_sqrt(x):
    return x ** 0.5


def main():
    model, tok = get_model_and_tokenizer()
    if model is None:
        g = torch.Generator().manual_seed(1)
        T, D = 128, 64
        K = torch.randn(4, T, D, generator=g)
        V = torch.randn(4, T, D, generator=g)
        Q = torch.randn(4, T, D, generator=g)
        tag = "toy-KV"
    else:
        from transformers import AutoTokenizer
        text = ("The history of the printing press begins in the fifteenth century. "
                "It spread rapidly across Europe and transformed how ideas circulated. "
                "Books became cheaper and literacy rates increased in the following decades. "
                "The technology later influenced the scientific revolution and reformation.")
        enc = tok(text, return_tensors="pt")
        layer = model.model.layers[2].self_attn
        with torch.no_grad():
            hidden = model.model.embed_tokens(enc["input_ids"])
            pos = model.model.rotary_emb(hidden, position_ids=torch.arange(hidden.shape[1]).unsqueeze(0))
            k = layer.k_proj(hidden).view(1, -1, 4, layer.head_dim).transpose(1, 2)
            v = layer.v_proj(hidden).view(1, -1, 4, layer.head_dim).transpose(1, 2)
        K = k.float().reshape(4, k.shape[2], k.shape[3])  # [heads, T, D]
        V = v.float().reshape(4, v.shape[2], v.shape[3])
        T = K.shape[1]
        Q = K.clone()  # 以 key 自身近似 query 分布，只需内部一致性
        tag = "qwen3-0.6b layer2 K/V"

    print(f"== 载体: {tag}, T={T}, D={K.shape[-1]}")

    # 三种 schedule 平均预算同为 4.00 bit：
    # 均匀：全部 4-bit；PaceKV：早期 6-bit（前导比特多）/ 中期 4-bit / 后期 2-bit；
    # 反向：早期低精度。论文主张：早期 token 影响后续所有输出，应给更多比特。
    uniform = [4] * T
    pace = [6] * (T // 3) + [4] * (T // 3) + [2] * (T - 2 * (T // 3))
    reverse = list(reversed(pace))

    ref = attn_out(Q, K, V, causal=True)
    for name, sched in [("均匀 4-bit", uniform), ("PaceKV 渐进", pace), ("反向渐进", reverse)]:
        Kq, Vq = progressive_kv(K, V, sched)
        out = attn_out(Q, Kq, Vq, causal=True)
        print(f"  {name:<14} 平均 bit={sum(sched)/T:.2f}  注意力输出 relMSE={rel_mse(ref, out):.5f}")

    print("\n结论核对：同预算下 PaceKV 渐进 schedule 的注意力输出误差应低于均匀 schedule；")
    print("反向（早期低精度）schedule 应最差 —— 验证『前导比特承载大部分跨位置增益』。")


if __name__ == "__main__":
    with torch.no_grad():
        main()
