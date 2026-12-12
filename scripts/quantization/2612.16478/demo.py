#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.16478《OPQSpec》的核心思想：接受率导向的混合精度分配。

复现内容（Qwen3-0.6B 假量化 CPU 复现，以模型自身模拟 draft-target 对）：
1. 用 FP 模型模拟 target，量化模型模拟 draft；以 next-token 预测一致率
   作为平均接受 token 数（MAT）的无成本代理。
2. 敏感性评分（对照论文三合一）：激活加权 MSE(0.6) + 特征 KL(0.1) + 余弦(0.3)，
   用校准输入捕获逐层 FP/量化输出差异。
3. 精度分配：
   - 均匀 W4(g=128)
   - OPQSpec 式混合：按评分把 1/8 敏感层升到 8-bit、其余保持 4-bit
     （混合精度，平均 4.5 bit，高于 4-bit 均匀基线 12.5%）
4. 对比两者 MAT：验证"敏感子层保护"提升接受率。

环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch
import torch.nn.functional as F

from _common import CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer, iter_linear_layers, quantize_tensor_rtn, report

SENS_FRAC = 1 / 8
W_SENS, W_REST = 8, 4  # 敏感层 8-bit，其余 4-bit → 平均 4.5（混合精度超 4-bit 均匀基线 12.5%）


def score_layer(w, x, bits):
    """三合一敏感性评分：act-weighted MSE + KL proxy + cosine。

    act-weighted MSE 在权重误差上按输入通道激活幅度加权（高幅度激活
    对应的输入维度误差惩罚更大），与论文"activation-weighted"同义。
    """
    w_q, _ = quantize_tensor_rtn(w, bits, group_size=128)
    y = x @ w.T
    y_q = x @ w_q.T
    act_w = x.abs().mean(dim=0) + 1e-6          # [in_f]，广播到权重误差矩阵各行
    mse_w = ((w_q - w).pow(2) * act_w).mean() / (w.pow(2).mean() + 1e-8)
    cos = 1 - F.cosine_similarity(y_q, y, dim=-1).mean()
    p = F.softmax(y.float(), dim=-1).clamp_min(1e-8)
    q = F.softmax(y_q.float(), dim=-1).clamp_min(1e-8)
    kl = F.kl_div(q.log(), p, reduction="batchmean") / (y.shape[-1] * 1.0)
    return 0.6 * mse_w.item() + 0.1 * kl.item() + 0.3 * cos.item()


@torch.no_grad()
def capture_inputs(model, tok):
    store = {}
    texts = CALIB_TEXTS[:6]
    enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=48)

    def mk(name):
        def hook(mod, inp, out):
            if name not in store:
                x = inp[0].reshape(-1, inp[0].shape[-1]).float()
                idx = torch.randperm(x.shape[0])[:128]
                store[name] = x[idx]
        return hook

    hooks = [mod.register_forward_hook(mk(n)) for n, mod in iter_linear_layers(model)]
    model(**enc)
    for h in hooks:
        h.remove()
    return store


@torch.no_grad()
def mat_proxy(model, tok, mixed_map=None):
    """平均接受率代理：量化模型与 FP 模型 next-token 预测一致比例。"""
    agree, total = 0, 0
    for t in EVAL_TEXTS:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=64)
        logits_fp = model(**enc).logits[0, :-1]
        # 应用量化
        saved = {}
        for name, mod in iter_linear_layers(model):
            saved[name] = mod.weight.data.clone()
            bits = 4 if mixed_map is None else mixed_map[name]
            w_q, _ = quantize_tensor_rtn(saved[name].float(), bits, group_size=128)
            mod.weight.data.copy_(w_q.to(mod.weight.dtype))
        logits_q = model(**enc).logits[0, :-1]
        for name, mod in iter_linear_layers(model):
            mod.weight.data.copy_(saved[name])
        agree += (logits_q.argmax(-1) == logits_fp.argmax(-1)).float().mean().item()
        total += 1
    return agree / total


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    store = capture_inputs(model, tok)
    print(f"[calib] 捕获 {len(store)} 层输入 ({time.time()-t0:.0f}s)")

    # 1) 逐层评分
    scores = {}
    for name, mod in iter_linear_layers(model):
        if name in store:
            scores[name] = score_layer(mod.weight.data.float(), store[name], 4)
    order = sorted(scores, key=scores.get, reverse=True)
    n_sens = max(1, int(len(order) * SENS_FRAC))
    sens = set(order[:n_sens])
    mixed_map = {n: (W_SENS if n in sens else W_REST) for n, _ in iter_linear_layers(model)}
    avg_bits = sum(mixed_map.values()) / len(mixed_map)
    print(f"[alloc] 敏感层 {n_sens}/{len(mixed_map)} → 8-bit，其余 → {W_REST}-bit，平均 {avg_bits:.2f} bit")

    # 2) 前 8 个敏感层
    top = order[:8]
    rows = [["层(按评分 Top-8)", "三合一评分", "分配"]]
    for n in top:
        rows.append([n.split(".")[-2] + "." + n.split(".")[-1], f"{scores[n]:.4f}", f"{mixed_map[n]}-bit"])
    report("敏感性评分与分配", rows)

    # 3) MAT 对比（前 4 个量化层逐步生效会太慢，直接全模型两种配置）
    mat_uni = mat_proxy(model, tok, mixed_map=None)
    print(f"[mat] 均匀 4-bit MAT = {mat_uni:.4f} ({time.time()-t0:.0f}s)", flush=True)
    mat_mix = mat_proxy(model, tok, mixed_map=mixed_map)
    print(f"[mat] 混合 {avg_bits:.2f}-bit MAT = {mat_mix:.4f}", flush=True)

    report("接受率代理对比", [["配置", "平均 bit", "MAT(一致率)"],
                               ["均匀", "4.00", f"{mat_uni:.4f}"],
                               ["OPQSpec 式混合", f"{avg_bits:.2f}", f"{mat_mix:.4f}"]])
    print(f"[done] 总耗时 {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
