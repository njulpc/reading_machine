#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.39602（Less Precision, Less Forgetting）核心机制。

论文核心（第 4-5 节）：全量微调时，把权重/梯度/AdamW 状态存成 bf16（而非 fp32），
大量小更新会被舍入"吞掉"（bf16 步长 ~w/128），等效隐式限制可更新权重集合，
从而一致地减少灾难性遗忘（16/16 配对 BF16 遗忘更少，最高差 16.3 点）。

本 demo 在 Qwen3-0.6B 上：
  - 构造小型 SFT 任务（内置语料的 factoid QA），全量微调 N 步；
  - 两个臂：BF16 存储（每步后权重/梯度/Adam m,v 舍入到 bf16 网格）vs FP32 存储；
  - 度量：训练后权重变化比例（论文 Finding 6）、评估语料困惑度漂移（遗忘代理）、
    任务留出题准确率（学习量）。

如实声明的偏差：论文两臂前反向计算均为 bf16；本机 CPU 为速度采用 fp32 计算，
仅存储精度忠实复现（论文表 14 显示计算精度不是主因；机制是存储舍入）。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import json
import os
import sys
import time

import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.dirname(_HERE))
from _common import CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer

LR = 5e-5
STEPS = 16


def to_bf16_grid(x):
    return x.bfloat16().float()


def build_task(tok):
    """内置语料构造 factoid QA：前 12 句做训练，后 6 句的关键词做留出测试。"""
    def qa(text):
        words = text.rstrip(".").split()
        ans = words[0]
        q = f"Question: what is the first word of the following sentence? \"{text}\"\nAnswer:"
        return q, ans
    train = [qa(t) for t in CALIB_TEXTS[:12]]
    test = [qa(t) for t in CALIB_TEXTS[12:16]]
    return train, test


@torch.no_grad()
def task_accuracy(model, tok, items, max_len=80):
    ok, tot = 0, 0
    for q, a in items:
        enc = tok(q, return_tensors="pt", truncation=True, max_length=max_len)
        out = model.generate(**enc, max_new_tokens=3, do_sample=False,
                             pad_token_id=tok.eos_token_id)
        gen = tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        if gen.strip().lower().startswith(a.lower()):
            ok += 1
        tot += 1
    return ok / max(tot, 1)


@torch.no_grad()
def ppl(model, tok):
    import math
    loss_sum, tok_sum = 0.0, 0
    for t in EVAL_TEXTS:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=64)
        out = model(**enc, labels=enc["input_ids"])
        n = enc["input_ids"].numel() - 1
        if n > 0:
            loss_sum += out.loss.item() * n
            tok_sum += n
    return math.exp(loss_sum / max(tok_sum, 1))


def run_arm(model, tok, train_items, storage, init_weights):
    """全量微调 STEPS 步，手动 AdamW；storage ∈ {"bf16","fp32"}。"""
    model.requires_grad_(True)   # _common 加载时冻结了参数，微调需重新开启
    params = [p for p in model.parameters()]
    m = [torch.zeros_like(p) for p in params]
    v = [torch.zeros_like(p) for p in params]
    b1, b2, eps = 0.9, 0.999, 1e-8

    def fwd_loss():
        item = train_items[run_arm.step % len(train_items)]
        run_arm.step += 1
        text = item[0] + " " + item[1]
        enc = tok(text, return_tensors="pt", truncation=True, max_length=80)
        out = model(**enc, labels=enc["input_ids"])
        return out.loss

    model.train()
    t0 = time.time()
    for step in range(STEPS):
        model.zero_grad(set_to_none=True)
        loss = fwd_loss()
        loss.backward()
        with torch.no_grad():
            for i, p in enumerate(params):
                g = p.grad
                if storage == "bf16":
                    g = to_bf16_grid(g)              # 梯度存储 bf16
                    m[i] = to_bf16_grid(b1 * m[i] + (1 - b1) * g)
                    v[i] = to_bf16_grid(b2 * v[i] + (1 - b2) * g * g)
                else:
                    m[i] = b1 * m[i] + (1 - b1) * g
                    v[i] = b2 * v[i] + (1 - b2) * g * g
                mh = m[i] / (1 - b1 ** (step + 1))
                vh = v[i] / (1 - b2 ** (step + 1))
                p.data -= LR * mh / (vh.sqrt() + eps)
                if storage == "bf16":
                    p.data.copy_(to_bf16_grid(p.data))   # 权重主副本存储 bf16
        if step % 4 == 3:
            print(f"    step {step+1}/{STEPS} loss={loss.item():.4f} ({time.time()-t0:.0f}s)", flush=True)
    model.eval()

    changed, total = 0, 0
    with torch.no_grad():
        for p, p0 in zip(params, init_weights):
            a = to_bf16_grid(p.data)
            b = to_bf16_grid(p0.to(a.dtype))
            changed += int((a != b).sum())
            total += a.numel()
    return changed / max(total, 1)


def main():
    torch.manual_seed(42)
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    train_items, test_items = build_task(tok)
    print(f"[setup] 任务: {len(train_items)} 训练 QA / {len(test_items)} 留出 QA, "
          f"lr={LR}, steps={STEPS}", flush=True)

    ppl0 = ppl(model, tok)
    acc0 = task_accuracy(model, tok, test_items)
    print(f"[before] ppl={ppl0:.3f}  task_acc={acc0*100:.0f}%", flush=True)

    results = {"lr": LR, "steps": STEPS, "ppl_before": ppl0, "task_acc_before": acc0}
    model.requires_grad_(True)
    init_weights = [p.detach().clone() for p in model.parameters()]

    for storage in ("fp32", "bf16"):
        # 每个臂从同一初始权重出发
        with torch.no_grad():
            for p, p0 in zip(model.parameters(), init_weights):
                p.data.copy_(p0)
        run_arm.step = 0
        print(f"[arm] storage={storage}", flush=True)
        frac = run_arm(model, tok, train_items, storage, init_weights)
        ppl1 = ppl(model, tok)
        acc1 = task_accuracy(model, tok, test_items)
        results[storage] = {"weight_change_ratio": round(frac, 6),
                            "ppl_after": round(ppl1, 4),
                            "ppl_drift": round(ppl1 - ppl0, 4),
                            "task_acc_after": round(acc1, 3)}
        print(f"  -> 权重变化比例 {frac*100:.2f}%  ppl {ppl0:.3f}->{ppl1:.3f} "
              f"(漂移 {ppl1-ppl0:+.3f})  任务准确率 {acc0*100:.0f}%->{acc1*100:.0f}%", flush=True)

    json.dump(results, open(os.path.join(_HERE, "results.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"[done] {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
