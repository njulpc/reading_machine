#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BitECG Eq.(1)-(3) numerical diagnostic, not full biometric reproduction.
Run python demo.py; --part a/b/all and --export-dir are supported.
Qwen uses the paper operator as PTQ: it is not a trained BitECG model.
"""

import argparse
import os
import json
from pathlib import Path
import math
import time

import torch
import torch.nn as nn
import torch.nn.functional as F

# ---------------------------------------------------------------------------
# 1) 三值量化核心算子（按论文公式逐项实现）
# ---------------------------------------------------------------------------

def ternarize(w: torch.Tensor, granularity="channel", group_size=0):
    """Literal Eq.(1)-(2): per-output-channel; scale = norm * beta / 128.
    Groupwise/tensor absmean are NOT the BitECG method and are rejected.
    Zero norm is handled by epsilon; latent-weight gradient uses identity STE.
    """
    if granularity != "channel" or group_size:
        raise ValueError("BitECG specifies per-output-channel quantization")
    wd = w.detach()
    dims = tuple(range(1, w.dim()))
    norm = wd.square().sum(dim=dims, keepdim=True).sqrt().clamp_min(1e-12)
    normalized = wd / norm
    centered = normalized - normalized.mean(dim=dims, keepdim=True)
    beta = centered.abs().mean(dim=dims, keepdim=True)
    codes = (centered > .7 * beta).to(w.dtype) - (centered < -.7 * beta).to(w.dtype)
    dequant = codes * norm * beta / 128
    # Exact forward values without cancellation; identity derivative.
    return dequant + (w - w.detach())


def activation_int8(x, dim=-1):
    scale = x.detach().abs().amax(dim=dim, keepdim=True).clamp_min(1e-12) / 127
    dq = (x.detach() / scale).round().clamp(-127, 127) * scale
    return dq + (x - x.detach())


def stratified_split(y, seed=0):
    gen = torch.Generator().manual_seed(seed)
    train, test = [], []
    for label in y.unique():
        ids = torch.where(y == label)[0]
        ids = ids[torch.randperm(len(ids), generator=gen)]
        cut = int(.8 * len(ids))
        train.append(ids[:cut]); test.append(ids[cut:])
    tr = torch.cat(train); te = torch.cat(test)
    return tr[torch.randperm(len(tr), generator=gen)], te


class TernaryLinear(nn.Linear):
    """三值 BitLinear。active=False 时等价普通 Linear（对应论文 Phase 1 的 FP32 图）。"""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.active = True

    def forward(self, x):
        w = ternarize(self.weight, "channel") if self.active else self.weight
        return F.linear(activation_int8(x) if self.active else x, w, self.bias)


class TernaryConv1d(nn.Conv1d):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.active = True

    def forward(self, x):
        w = ternarize(self.weight, "channel") if self.active else self.weight
        return F.conv1d(activation_int8(x, 1) if self.active else x, w, self.bias, self.stride, self.padding, self.dilation, self.groups)


class SubLN(nn.Module):
    """论文 III-B 的 per-position LayerNorm：对通道维归一化（对应 Conv1d 的 C 维）。"""

    def __init__(self, channels):
        super().__init__()
        self.ln = nn.LayerNorm(channels)

    def forward(self, x):  # x: (B, C, L)
        return self.ln(x.transpose(1, 2)).transpose(1, 2)


# ---------------------------------------------------------------------------
# Part A：合成 ECG 样信号 + 小 1D-CNN 两阶段训练
# ---------------------------------------------------------------------------

def make_ecg_dataset(n_subjects=4, n_per=64, length=128, seed=0):
    """合成 ECG 样心跳信号：每类一个双正弦模板 + 类特异相位/频率 + 噪声 + QRS 样尖峰。"""
    g = torch.Generator().manual_seed(seed)
    data, labels = [], []
    for s in range(n_subjects):
        f1, f2 = 3.0 + 0.7 * s, 11.0 + 1.3 * s
        phase = 0.5 * s
        for _ in range(n_per):
            t = torch.linspace(0, 1, length)
            beat = torch.sin(2 * math.pi * f1 * t + phase) + 0.4 * torch.sin(2 * math.pi * f2 * t)
            beat += 0.2 * torch.randn(length, generator=g)
            qrs = 20 + 3 * s
            beat[qrs:qrs + 5] += 1.5
            data.append(beat.unsqueeze(0))
            labels.append(s)
    return torch.stack(data), torch.tensor(labels)


class BitECGNet(nn.Module):
    """论文 III 节结构的迷你版：FP32 patch conv → SubLN → 2×三值卷积 →
    三值 BitLinear → FP32 分类头。"""

    def __init__(self, n_classes=4, ternary=True):
        super().__init__()
        C = TernaryConv1d if ternary else nn.Conv1d
        self.patch = nn.Conv1d(1, 16, kernel_size=7, stride=2)   # FP32（论文：首层保 FP32）
        self.subln1 = SubLN(16)
        self.conv2 = C(16, 32, kernel_size=5, stride=2)
        self.subln2 = SubLN(32)
        self.conv3 = C(32, 64, kernel_size=3, stride=2)
        self.subln3 = SubLN(64)
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.bitlin = C(64, 32, kernel_size=1)                   # 1x1 conv 充当 BitLinear
        self.head = nn.Linear(32, n_classes)                     # FP32 头

    def forward(self, x):
        x = F.relu(self.subln1(self.patch(x)))
        x = F.relu(self.subln2(self.conv2(x)))
        x = F.relu(self.conv3(x))
        x = self.pool(x).squeeze(-1)
        x = F.relu(self.bitlin(self.subln3(x.unsqueeze(-1))).squeeze(-1))
        return self.head(x)


def set_ternary(m, flag):
    for mod in m.modules():
        if isinstance(mod, (TernaryLinear, TernaryConv1d)):
            mod.active = flag


def part_a():
    print("=" * 72)
    print("Part A：小张量端到端验证（合成 ECG + 两阶段 QAT）")
    print("=" * 72)
    torch.manual_seed(0)
    X, y = make_ecg_dataset()
    n = X.shape[0]
    tr, te = stratified_split(y)
    n_tr = len(tr)
    Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]
    print("split train/test by class", ytr.bincount().tolist(), yte.bincount().tolist())

    net = BitECGNet(ternary=True)
    net_fp = BitECGNet(ternary=False)
    net_fp.load_state_dict(net.state_dict())

    WARM, QAT_EPOCHS = 30, 3

    # Phase 1：FP32 warmup（三值层先按 FP32 图训练）
    set_ternary(net, False)
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3)
    opt_fp = torch.optim.AdamW(net_fp.parameters(), lr=1e-3)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt, WARM)
    scheduler_fp = torch.optim.lr_scheduler.CosineAnnealingLR(opt_fp, WARM)
    for ep in range(WARM):
        for i in range(0, n_tr, 64):
            loss = F.cross_entropy(net(Xtr[i:i + 64]), ytr[i:i + 64])
            opt.zero_grad(); loss.backward(); opt.step()
            loss_fp = F.cross_entropy(net_fp(Xtr[i:i + 64]), ytr[i:i + 64])
            opt_fp.zero_grad(); loss_fp.backward(); opt_fp.step()
        scheduler.step(); scheduler_fp.step()
    acc_warm = (net(Xte).argmax(1) == yte).float().mean().item()
    print(f"Phase 1 结束（FP32 warmup {WARM} epoch）测试准确率: {acc_warm * 100:.1f}%")

    # Phase 2：冻结 patch conv 与分类头，激活三值层 QAT
    set_ternary(net, True)
    for name, p in net.named_parameters():
        if name.startswith(("patch", "head")):
            p.requires_grad_(False)
    opt = torch.optim.AdamW([p for p in net.parameters() if p.requires_grad], lr=1e-5)
    for ep in range(QAT_EPOCHS):
        for i in range(0, n_tr, 64):
            loss = F.cross_entropy(net(Xtr[i:i + 64]), ytr[i:i + 64])
            opt.zero_grad(); loss.backward(); opt.step()
    # FP32 参照继续训练到相同总 epoch 数（公平对照）
    for ep in range(QAT_EPOCHS):
        for i in range(0, n_tr, 64):
            loss_fp = F.cross_entropy(net_fp(Xtr[i:i + 64]), ytr[i:i + 64])
            opt_fp.zero_grad(); loss_fp.backward(); opt_fp.step()

    acc = lambda m: (m(Xte).argmax(1) == yte).float().mean().item()
    acc_q, acc_fp = acc(net), acc(net_fp)

    # 校验三值性：对每个输出通道，ternarize 后生效权重的不同取值数应 ≤ 3 且形如 {-a, 0, +a}
    max_vals, ok_sym = 0, True
    with torch.no_grad():
        for mod in net.modules():
            if isinstance(mod, (TernaryConv1d,)):
                wq = ternarize(mod.weight, "channel")  # (out, in, k)
                for oc in range(wq.shape[0]):
                    # STE 浮点回算噪声约 1e-7~1e-6 相对量级，按 1e-4 聚类档位
                    u = ((wq[oc] * 1e4).round() / 1e4 + 0.0).unique()  # +0.0 消除 -0.0/0.0 双档
                    max_vals = max(max_vals, len(u))
                    nz = u[u.abs() > 1e-6]
                    if len(nz) > 2 or (len(nz) == 2 and abs(nz[0] + nz[-1]) > 1e-6):
                        ok_sym = False
    print(f"三值性校验        : 每通道最大不同取值数 = {max_vals}（应 ≤ 3），"
          f"对称性 {'OK' if ok_sym else 'FAIL'}（形如 {{-a, 0, +a}}）")
    tern_ratio = sum(p.numel() for n_, p in net.named_parameters()
                     if n_.startswith(("conv2", "conv3", "bitlin"))) / \
                 sum(p.numel() for n_, p in net.named_parameters())

    print(f"FP32 参照测试准确率 : {acc_fp * 100:.1f}%  （{WARM + QAT_EPOCHS} epoch 全精度）")
    print(f"1.58-bit QAT 准确率 : {acc_q * 100:.1f}%  （{WARM} FP32 warmup + {QAT_EPOCHS} 三值 QAT）")
    print(f"三值层参数占比      : {tern_ratio * 100:.1f}%（首层与头保持 FP32；迷你结构）")
    assert max_vals <= 3 and ok_sym
    if abs(acc_q - acc_fp) < .01:
        print("合成分类诊断：本次 QAT 与 FP32 准确率接近，不代表论文复现。")
    else:
        print("结论：三值 QAT 与 FP32 存在差距，见 README 的真实原因分析。")


# ---------------------------------------------------------------------------
# Part B：Qwen3-0.6B 权重三值化
# ---------------------------------------------------------------------------

PROBE_TEXT = (
    "The heart's electrical activity can be measured by an electrocardiogram. "
    "Quantization reduces the memory footprint of neural networks on edge devices. "
    "Ternary networks store each weight with one of three values and use additions "
    "instead of multiplications, which saves energy on microcontrollers."
)


def part_b(export_dir=None):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    source = os.environ.get("QWEN_MODEL_PATH", "Qwen/Qwen3-0.6B")
    start = time.perf_counter()
    model = AutoModelForCausalLM.from_pretrained(source, dtype=torch.float32).eval()
    tok = AutoTokenizer.from_pretrained(source)
    ids = tok(PROBE_TEXT, return_tensors="pt").input_ids
    with torch.no_grad():
        base = model(ids, labels=ids).loss.item()
    targets = [(n,m) for n,m in model.named_modules() if isinstance(m, nn.Linear) and n != "lm_head"]
    handles = []
    with torch.no_grad():
        for name, mod in targets:
            mod.weight.copy_(ternarize(mod.weight))
            handles.append(mod.register_forward_pre_hook(lambda m, args: (activation_int8(args[0]),)))
        out = model(ids, labels=ids)
        assert torch.isfinite(out.logits).all() and torch.isfinite(out.loss)
        generated = model.generate(ids[:, :8], attention_mask=torch.ones_like(ids[:, :8]), max_new_tokens=4, do_sample=False, pad_token_id=tok.eos_token_id)
    result = dict(real_model=source, token_count=ids.numel(), layers=len(targets),
                  quantized_weights=sum(m.weight.numel() for _,m in targets),
                  fp_ce=base, quant_ce=out.loss.item(), generated_ids=generated[0,-4:].tolist(),
                  scope="literal BitECG W-ternary/A8 operator applied post-training, not BitECG QAT",
                  seconds=time.perf_counter()-start)
    result["export_format"] = "float32 per-layer replacements; original checkpoint required; install activation_int8 input hooks on listed layers"
    if export_dir:
        # Streaming layer files avoid a second in-memory model; floating diagnostic export.
        dest = Path(export_dir); dest.mkdir(parents=True, exist_ok=True)
        for name, mod in targets:
            file = dest / (name + ".pt")
            torch.save(mod.weight.detach().cpu(), file)
            assert torch.equal(torch.load(file, weights_only=True), mod.weight.detach().cpu())
        (dest / "manifest.json").write_text(json.dumps(result, indent=2))
        result["export_verified_layers"] = len(targets)
    result["seconds"] = time.perf_counter()-start
    print(json.dumps(result, ensure_ascii=False))
    for h in handles: h.remove()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["a", "b", "all"], default="all")
    parser.add_argument("--export-dir")
    args = parser.parse_args()
    torch.set_num_threads(4)
    if args.part in ("a", "all"): part_a()
    if args.part in ("b", "all"): part_b(args.export_dir)
