#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TanPPO（arXiv 2612.20643）核心估计器复现：4-bit 量化模型上的切线策略优化。

设定：Qwen3-0.6B 权重做组内 FP4(E2M1) 假量化（NVFP4 权重侧的 CPU 数值等价），
策略 = 量化骨干 + LoRA adapter（前 4 层 q/v 投影）。

对照两个更新器（同一批 rollout、同一奖励、同样步数与学习率）：
  A) ste-ppo：STE 穿过量化器更新"主拷贝"权重 —— 复现论文失败模式
     （激活取整 -> 微小更新引发不连续预测跳变；梯度权重在序列后部才放大，
      类比"梯度权重压到后期去噪步"）。
  B) tanppo：切线估计器 —— 策略梯度只在连续 adapter 空间计算（量化骨干冻结），
     同前向输出正则（||lora 增量||_F^2 惩罚），位置权重前重后轻
     （w_t ∝ (T-t)，类比去噪日程权重前移）。

指标：奖励（目标续写负 CE）、预测漂移/更新范数（连续性）、argmax 翻转率、
      adapter 梯度与 FP32 连续权重参照梯度的余弦。
"""
import os, sys, time, math
import torch
import torch.nn.functional as Fn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import get_model_and_tokenizer, report, fp4_grid_quantize_tensor

torch.manual_seed(0)
GS = 128
LORA_R = 8
LORA_ALPHA = 16
N_STEPS = 6
LR_A = 1e-3      # STE 主拷贝学习率
LR_B = 5e-3      # TanPPO adapter 学习率
REG = 0.05

PROMPTS = ["The capital of France is", "Water is made of", "The sun rises in the"]
TARGETS = [" Paris, the largest city in France.", " hydrogen and oxygen atoms.", " the east every morning."]


def quantize_fp4_grouped(w, gs=GS):
    o, i = w.shape
    pad = (gs - i % gs) % gs
    wp = Fn.pad(w, (0, pad))
    g = wp.reshape(o, -1, gs)
    s = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / 6.0
    q = fp4_grid_quantize_tensor(g / s) * s
    return q.reshape(o, -1)[:, :i].contiguous()


def attach_lora(model, layers=range(0, 4)):
    loras = {}
    for i in layers:
        for n, mod in model.model.layers[i].named_modules():
            if isinstance(mod, torch.nn.Linear) and ("q_proj" in n or "v_proj" in n):
                mod.weight.requires_grad_(False)
                mod.lora_A = torch.nn.Parameter(torch.randn(LORA_R, mod.in_features) * 0.02)
                mod.lora_B = torch.nn.Parameter(torch.zeros(mod.out_features, LORA_R))
                loras[f"{i}.{n}"] = mod
    return loras


def lora_delta(mod):
    return (mod.lora_B @ mod.lora_A) * (LORA_ALPHA / LORA_R)


def forward_policy(model, full, mode, master=None, lora_override=None):
    """mode: 'fp32'|'quant'；master: 量化权重主拷贝 dict(name->tensor)；
    lora_override: {name: (A, B)} 临时替换 LoRA 参数。"""
    saved = []
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear) and hasattr(mod, "lora_A"):
            w = master[name] if master is not None else mod.weight
            if mode == "quant":
                w_used = w + (quantize_fp4_grouped(w) - w).detach()
            else:
                w_used = w
            if lora_override is not None and name in lora_override:
                A, B = lora_override[name]
                w_used = w_used + (B @ A) * (LORA_ALPHA / LORA_R)
            else:
                w_used = w_used + lora_delta(mod)
            saved.append((mod, mod._parameters["weight"]))
            mod._parameters["weight"] = w_used   # 权重换绑（非 .data 拷贝），保持 STE 梯度通路
    out = model(**full)
    for mod, orig in saved:
        mod._parameters["weight"] = orig       # 恢复原参数
    return out


def ce_loss(out, full, enc_p):
    n_prompt = enc_p["input_ids"].shape[1]
    tgt = full["input_ids"][0, n_prompt:]
    lg = out.logits[0, n_prompt - 1:n_prompt - 1 + tgt.shape[0]].float()
    return Fn.cross_entropy(lg, tgt, reduction="none"), tgt.shape[0]


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)
    model.train().requires_grad_(False)
    loras = attach_lora(model)
    print(f"[lora] 挂载 {len(loras)} 个 LoRA (r={LORA_R}, q/v, layers0-3)", flush=True)

    batch = [(tok(p, return_tensors="pt"), tok(p + t, return_tensors="pt"))
             for p, t in zip(PROMPTS, TARGETS)]

    def reward(logits_list):
        tot = 0.0
        for (enc_p, full), out in zip(batch, logits_list):
            ce, n = ce_loss(out, full, enc_p)
            tot += -ce.mean().item()
        return tot / len(batch)

    @torch.no_grad()
    def snapshot(master, mode="quant"):
        outs = [forward_policy(model, full, mode, master=master) for (_, full) in batch]
        return [o.logits for o in outs], reward(outs)

    # ---------- A) STE-PPO 对照 ----------
    master = {}
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear) and hasattr(mod, "lora_A"):
            master[name] = mod.weight.data.clone()

    base, r0 = snapshot(master)
    print(f"[ste] 初始奖励 {r0:.4f}", flush=True)
    rewsA, driftA, flipA = [], [], []
    for step in range(N_STEPS):
        for n in master:
            master[n] = master[n].detach().requires_grad_(True)
        loss = 0.0
        for (enc_p, full) in batch:
            out = forward_policy(model, full, "quant", master=master)
            ce, n_tok = ce_loss(out, full, enc_p)
            # 加权 FP4 PPO 类比：位置权重后置（梯度权重压到序列后部）
            T = ce.shape[0]
            w = torch.arange(1, T + 1, dtype=torch.float32); w = w / w.sum()
            loss = loss + (ce * w).sum()
        loss = loss / len(batch)
        loss.backward()
        with torch.no_grad():
            upd = math.sqrt(sum(master[n].grad.pow(2).sum().item() for n in master))
            for n in master:
                master[n] = master[n] - LR_A * master[n].grad
            new, rew = snapshot(master)
        drift = sum((a - b).norm().item() for a, b in zip(new, base)) / len(batch)
        flip = sum((a.argmax(-1) != b.argmax(-1)).float().mean().item()
                   for a, b in zip(new, base)) / len(batch)
        rewsA.append(rew); driftA.append(drift / max(upd, 1e-12)); flipA.append(flip)
        base = new
        print(f"[ste] step {step}: reward={rew:.4f} 漂移/更新范数={driftA[-1]:.3e} "
              f"翻转={flip:.4f}", flush=True)

    # ---------- B) TanPPO ----------
    for mod in loras.values():
        mod.lora_A = torch.nn.Parameter(torch.randn(LORA_R, mod.in_features) * 0.02)
        mod.lora_B = torch.nn.Parameter(torch.zeros(mod.out_features, LORA_R))
    params = [p for mod in loras.values() for p in (mod.lora_A, mod.lora_B)]
    opt = torch.optim.SGD(params, lr=LR_B)
    base, rB0 = snapshot(master)
    print(f"[tan] 初始奖励 {rB0:.4f}", flush=True)
    rewsB, driftB, flipB, cosB = [], [], [], []
    for step in range(N_STEPS):
        opt.zero_grad()
        loss = 0.0
        for (enc_p, full) in batch:
            out = forward_policy(model, full, "quant", master=master)
            ce, _ = ce_loss(out, full, enc_p)
            T = ce.shape[0]
            w = torch.arange(T, 0, -1, dtype=torch.float32); w = w / w.sum()   # 前重后轻
            loss = loss + (ce * w).sum()
        reg = sum(lora_delta(mod).pow(2).sum() for mod in loras.values())       # 输出正则
        (loss / len(batch) + REG * reg).backward()
        with torch.no_grad():
            g_tan = torch.cat([p.grad.reshape(-1) for p in params])
        # FP32 连续权重参照梯度（lora_override 用克隆 leaf，不污染训练参数）
        ov, ref_params = {}, []
        for name, mod in model.named_modules():
            if isinstance(mod, torch.nn.Linear) and hasattr(mod, "lora_A"):
                A = mod.lora_A.detach().clone().requires_grad_(True)
                B = mod.lora_B.detach().clone().requires_grad_(True)
                ov[name] = (A, B)
                ref_params += [A, B]
        loss_ref = 0.0
        for (enc_p, full) in batch:
            out = forward_policy(model, full, "fp32", master=master, lora_override=ov)
            ce, _ = ce_loss(out, full, enc_p)
            T = ce.shape[0]
            w = torch.arange(T, 0, -1, dtype=torch.float32); w = w / w.sum()
            loss_ref = loss_ref + (ce * w).sum()
        (loss_ref / len(batch)).backward()
        with torch.no_grad():
            g_ref = torch.cat([p.grad.reshape(-1) for p in ref_params])
            cos = Fn.cosine_similarity(g_tan, g_ref, dim=0).item()
            upd = math.sqrt(sum(p.grad.pow(2).sum().item() for p in params))
            opt.step()
            new, rew = snapshot(master)
        drift = sum((a - b).norm().item() for a, b in zip(new, base)) / len(batch)
        flip = sum((a.argmax(-1) != b.argmax(-1)).float().mean().item()
                   for a, b in zip(new, base)) / len(batch)
        rewsB.append(rew); driftB.append(drift / max(upd, 1e-12)); flipB.append(flip); cosB.append(cos)
        base = new
        print(f"[tan] step {step}: reward={rew:.4f} 漂移/更新范数={driftB[-1]:.3e} "
              f"翻转={flip:.4f} cos(FP32)={cos:.3f}", flush=True)

    rows = [["方法", "Δ奖励", "漂移/更新范数(越低越连续)", "argmax翻转率(越低越好)", "梯度cos(FP32参照)"],
            ["STE-PPO(加权FP4)", f"{rewsA[-1]-r0:+.4f}", f"{sum(driftA)/len(driftA):.3e}",
             f"{sum(flipA)/len(flipA):.4f}", "-"],
            ["TanPPO(切线+输出正则+前重权重)", f"{rewsB[-1]-rB0:+.4f}", f"{sum(driftB)/len(driftB):.3e}",
             f"{sum(flipB)/len(flipB):.4f}", f"{sum(cosB)/len(cosB):.3f}"]]
    report("TanPPO 估计器小规模数值复现（Qwen3-0.6B 4-bit + LoRA）", rows)
    print("\n[done]", flush=True)


if __name__ == "__main__":
    main()
