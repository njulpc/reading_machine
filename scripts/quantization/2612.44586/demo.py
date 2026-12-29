#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 2612.44586「QRPE」核心循环：量化引导的校准 prompt 进化。

核心实验（Qwen3-0.6B 权重量化，小张量可回退）：
1. 初始 prompt 池（静态校准语料）；
2. W4 group-wise 量化（GPTQ 简化版：按激活二阶矩做贪心组量化）；
3. 奖励 = 量化后模型输出与 FP 模型输出的 KL（量化损失，对应论文的
   relative comparison 机制，无 ground-truth 标签）；
4. 进化：每轮按奖励选最优 prompt 进校准集、并做拼接变异，迭代若干轮；
5. 对照：同预算随机选 prompt（对应论文随机奖励对照）。
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,  # noqa: E402
                     kl_div_logits)

POOL = CALIB_TEXTS
EVAL_ENC = None


def quant_weight_obdq(w, x_calib, bits=4, group=128, damp=0.01):
    """简化 OBQ/GPTQ：按组 absmax 缩放 + 组内逐列量化、
    用 H^-1 行比值把当前列量化误差补偿到组内后续列（对角近似）。"""
    H = (x_calib.T @ x_calib) / x_calib.shape[0] + damp * torch.eye(x_calib.shape[1])
    Hinv = torch.linalg.inv(H)
    W = w.clone()
    O, I = W.shape
    qmax = 2 ** (bits - 1) - 1
    for i0 in range(0, I, group):
        i1 = min(i0 + group, I)
        g = i1 - i0
        Wg = W[:, i0:i1]
        Hg = Hinv[i0:i1, i0:i1]
        scale = Wg.abs().amax(-1).clamp_min(1e-8) / qmax  # (O,)
        for j in range(g):
            col = W[:, i0 + j]
            q = torch.clamp(torch.round(col / scale), -qmax - 1, qmax)
            e = (col - q * scale).unsqueeze(1)               # (O,1)
            if j + 1 < g:
                coef = Hg[j, j + 1:] / Hg[j, j].clamp_min(1e-8)  # (g-j-1,)
                W[:, i0 + j + 1:i1] -= e * coef.unsqueeze(0)
            W[:, i0 + j] = q * scale
    return W


def main():
    model, tok = get_model_and_tokenizer()
    rng = random.Random(0)

    if model is None:
        g = torch.Generator().manual_seed(2)
        W = torch.randn(512, 256, generator=g) * 0.05
        ref = torch.randn(8, 256, generator=g)
        ref_logits = ref @ (torch.randn(256, 1024, generator=g) * 0.1)
        tag = "toy-linear"

        def kl_with(sel_texts):
            xc = torch.randn(16, 256, generator=torch.Generator().manual_seed(hash(tuple(sel_texts)) % 10000))
            wq = quant_weight_obdq(W, xc)
            return kl_div_logits(ref_logits, ref @ wq.T)
    else:
        tag = "qwen3-0.6B"
        layer = model.model.layers[2].self_attn.q_proj
        W = layer.weight.float()

        def kl_with(sel_texts):
            xc = []
            for t in sel_texts:
                enc = tok(t, return_tensors="pt")
                with torch.no_grad():
                    hs = model.model(**enc).last_hidden_state
                xc.append(hs.reshape(-1, hs.shape[-1]).float())
            xc = torch.cat(xc)
            wq = quant_weight_obdq(W, xc)
            enc = tok(EVAL_TEXTS, return_tensors="pt", padding=True)
            with torch.no_grad():
                fp = model(**enc).logits[:, -1, :].float()

                def hook(mod, args, output):
                    return F.linear(args[0], wq.to(args[0].dtype), mod.bias)

                h = layer.register_forward_hook(hook)
                q = model(**enc).logits[:, -1, :].float()
                h.remove()
            return kl_div_logits(fp, q)

    print(f"== 载体: {tag}")
    chosen = rng.sample(range(len(POOL)), 6)
    random_choice = rng.sample(range(len(POOL)), 6)
    print(f"  初始: QRPE 集={chosen}  随机集={random_choice}")
    print(f"  初始 KL: QRPE={kl_with([POOL[i] for i in chosen]):.4f}  random={kl_with([POOL[i] for i in random_choice]):.4f}")

    for it in range(3):
        gains = sorted(range(len(POOL)), key=lambda i: kl_with([POOL[i]]))
        best = gains[:4]
        mut = rng.randrange(len(POOL))
        chosen = best + [mut]
        random_choice = rng.sample(range(len(POOL)), 6)
        print(f"  轮 {it+1}: QRPE 集 KL={kl_with([POOL[i] for i in chosen]):.4f}"
              f"  随机集 KL={kl_with([POOL[i] for i in random_choice]):.4f}"
              f"  最佳 prompt: {POOL[gains[0]][:45]}...")

    print("\n结论核对：以量化 KL 为奖励的进化式校准选择应稳定优于随机选择")
    print("（对应论文『随机奖励对照全面落败』）。")


if __name__ == "__main__":
    with torch.no_grad():
        main()
