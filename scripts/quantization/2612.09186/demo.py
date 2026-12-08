#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Partial numerical diagnostic; see README for paper differences and validation scope."""
import json
import torch
import torch.nn as nn
import torch.nn.functional as F

torch.manual_seed(11)
GEN = torch.Generator().manual_seed(99)


def make_data(n, seed):
    g = torch.Generator().manual_seed(seed)
    x = torch.zeros(n, 1, 28, 28)
    y = torch.randint(0, 4, (n,), generator=g)
    yy, xx = torch.meshgrid(torch.arange(28), torch.arange(28), indexing="ij")
    for i in range(n):
        cx = int(torch.randint(8, 20, (1,), generator=g))
        cy = int(torch.randint(8, 20, (1,), generator=g))
        r = 2.5 + int(y[i])
        mask = (yy - cy) ** 2 + (xx - cx) ** 2 <= r * r
        x[i, 0, mask] = 0.8 + 0.2 * torch.rand(int(mask.sum()), generator=g)
        x[i] += 0.08 * torch.rand(28, 28, generator=g)
    return x, y


class SmallCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 16, 3, padding=1)
        self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
        self.fc = nn.Linear(32 * 7 * 7, 4)

    def forward(self, x):
        x = F.relu(F.max_pool2d(self.conv1(x), 2))
        x = F.relu(F.max_pool2d(self.conv2(x), 2))
        return self.fc(x.flatten(1))


def int8_deploy(model,calibration):
    m=SmallCNN();m.load_state_dict(model.state_dict());m.eval()
    handles=[]
    for mod in [m.conv1,m.conv2,m.fc]:
        mod.register_buffer('input_scale',torch.tensor(1.))
        def calibrate(layer,args):
            layer.input_scale.copy_(args[0].detach().abs().max().clamp_min(1e-12)/127)
        handles.append(mod.register_forward_pre_hook(calibrate))
    with torch.no_grad():m(calibration)
    for h in handles:h.remove()
    with torch.no_grad():
        for mod in [m.conv1,m.conv2,m.fc]:
            dims=tuple(range(1,mod.weight.ndim))
            s=mod.weight.abs().amax(dims,keepdim=True).clamp_min(1e-12)/127
            mod.weight.copy_((mod.weight/s).round().clamp(-127,127)*s)
            sb=s.flatten()*mod.input_scale
            bq=(mod.bias.double()/sb.double()).round().clamp(-2**31,2**31-1).to(torch.int32)
            mod.bias.copy_(bq.float()*sb)
    return m


def stored_tensors(model, int8_semantics):
    """提取存储域张量列表：FP32 模型为 float 张量（32-bit 翻转），
    INT8 模型权重为 int8、bias 为 int32。"""
    mods = [model.conv1, model.conv2, model.fc]
    W, B, meta = [], [], []
    for m in mods:
        if int8_semantics:
            s = m.weight.data.abs().amax(tuple(range(1,m.weight.ndim)),keepdim=True).clamp_min(1e-12) / 127.0
            wq = torch.round(m.weight.data / s).clamp(-127, 127).to(torch.int8)
            sb = s.flatten()*m.input_scale
            bq = torch.round(m.bias.data.double() / sb.double()).clamp(-2**31,2**31-1).to(torch.int32)
            W.append(wq.clone()); B.append(bq.clone())
            meta.append((s, sb))
        else:
            W.append(m.weight.data.clone())
            B.append(m.bias.data.clone())
            meta.append((None, None))
    return W, B, meta


def flip_random(t, generator):
    idx = int(torch.randint(0, t.numel(), (1,), generator=generator))
    bit = int(torch.randint(0, 8 * t.element_size(), (1,), generator=generator))
    flat = t.view(-1)
    if t.element_size() == 1:
        b = flat[idx].view(torch.uint8)
        b = (b.to(torch.int64) ^ (1 << bit)).to(torch.uint8)
        flat[idx] = b.view(flat.dtype)
    else:
        b = flat[idx].view(torch.int32)
        b = (b.to(torch.int64) ^ (1 << bit)).to(torch.int32)
        flat[idx] = b.view(flat.dtype)


def flip_at(t, idx, bit):
    flat = t.view(-1)
    if t.element_size() == 1:
        b = flat[idx].view(torch.uint8)
        b = (b.to(torch.int64) ^ (1 << bit)).to(torch.uint8)
        flat[idx] = b.view(flat.dtype)
    else:
        b = flat[idx].view(torch.int32)
        b = (b.to(torch.int64) ^ (1 << bit)).to(torch.int32)
        flat[idx] = b.view(flat.dtype)


@torch.no_grad()
def evaluate_stored(xte, yte, W, B, meta, int8_semantics):
    m = SmallCNN()
    mods = [m.conv1, m.conv2, m.fc]
    for i, mod in enumerate(mods):
        s, sb = meta[i]
        if int8_semantics:
            mod.weight.data = W[i].to(torch.float32) * s
            mod.bias.data = B[i].to(torch.float32) * sb
        else:
            mod.weight.data = W[i].clone()
            mod.bias.data = B[i].clone()
    m.eval()
    out=m(xte)
    valid=torch.isfinite(out).all(1)
    return ((out.argmax(1) == yte)&valid).float().mean().item() * 100


def run_random_scenario(model, xte, yte, int8_semantics, n_w, n_b, repeats=30):
    base = stored_tensors(model, int8_semantics)
    accs = []
    for _ in range(repeats):
        W = [w.clone() for w in base[0]]
        B = [b.clone() for b in base[1]]
        for _ in range(n_w):
            flip_random(W[int(torch.multinomial(torch.tensor([w.numel()*w.element_size() for w in W],dtype=torch.float),1,generator=GEN))], GEN)
        for _ in range(n_b):
            flip_random(B[int(torch.multinomial(torch.tensor([b.numel()*b.element_size() for b in B],dtype=torch.float),1,generator=GEN))], GEN)
        accs.append(evaluate_stored(xte, yte, W, B, base[2], int8_semantics))
    return sum(accs) / len(accs)


def bitpos_study_bias(xte, yte, model):
    base = stored_tensors(model, True)
    classes = {"sign": [31], "high": list(range(27, 31)), "low": list(range(0, 4))}
    accs = {k: [] for k in classes}
    for _ in range(60):
        for cls, bits in classes.items():
            B = [b.clone() for b in base[1]]
            bi = int(torch.randint(0, 3, (1,), generator=GEN))
            flip_at(B[bi], int(torch.randint(0, B[bi].numel(), (1,), generator=GEN)),
                    bits[int(torch.randint(0, len(bits), (1,), generator=GEN))])
            accs[cls].append(evaluate_stored(xte, yte, base[0], B, base[2], True))
    return {k: round(sum(v) / len(v), 2) for k, v in accs.items()}


def bitpos_study_wint8(xte, yte, model):
    base = stored_tensors(model, True)
    classes = {"sign": [7], "high": [5, 6], "low": [0, 1, 2]}
    accs = {k: [] for k in classes}
    for _ in range(60):
        for cls, bits in classes.items():
            W = [w.clone() for w in base[0]]
            wi = int(torch.randint(0, 3, (1,), generator=GEN))
            flip_at(W[wi], int(torch.randint(0, W[wi].numel(), (1,), generator=GEN)),
                    bits[int(torch.randint(0, len(bits), (1,), generator=GEN))])
            accs[cls].append(evaluate_stored(xte, yte, W, base[1], base[2], True))
    return {k: round(sum(v) / len(v), 2) for k, v in accs.items()}


def main():
    xtr, ytr = make_data(1500, seed=1)
    xte, yte = make_data(400, seed=2)

    model = SmallCNN()
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    for ep in range(10):
        perm = torch.randperm(len(xtr))
        for i in range(0, len(xtr), 128):
            idx = perm[i:i + 128]
            loss = F.cross_entropy(model(xtr[idx]), ytr[idx])
            opt.zero_grad(); loss.backward(); opt.step()
    model.eval()
    base_acc = (model(xte).argmax(1) == yte).float().mean().item() * 100

    int8m = int8_deploy(model,xtr[:256])
    int8_acc = (int8m(xte).argmax(1) == yte).float().mean().item() * 100
    w_bytes_fp32 = sum(m.weight.numel() * 4 for m in [model.conv1, model.conv2, model.fc])
    w_bytes_int8 = sum(m.weight.numel() for m in [model.conv1, model.conv2, model.fc])
    print(f"[clean] FP32 acc={base_acc:.2f} | INT8 acc={int8_acc:.2f} | "
          f"权重字节 FP32={w_bytes_fp32}B vs INT8={w_bytes_int8}B (4×)", flush=True)

    r_fp32_8 = run_random_scenario(model, xte, yte, False, 8, 0)
    r_int8_8 = run_random_scenario(int8m, xte, yte, True, 8, 0)
    r_fp32_32 = run_random_scenario(model, xte, yte, False, 32, 0)   # 每比特内存等剂量
    r_int8_32 = run_random_scenario(int8m, xte, yte, True, 32, 0)   # 压力对照
    r_bias_1 = run_random_scenario(int8m, xte, yte, True, 0, 1)
    r_bias_4 = run_random_scenario(int8m, xte, yte, True, 0, 4)
    bias_pos = bitpos_study_bias(xte, yte, int8m)
    wint8_pos = bitpos_study_wint8(xte, yte, int8m)

    results = {
        "baseline": {"fp32": round(base_acc, 2), "int8": round(int8_acc, 2)},
        "equal_flip_count_x8": {"fp32_weights": round(r_fp32_8, 2), "int8_weights": round(r_int8_8, 2)},
        "per_memory_dose": {"fp32_x32_vs_int8_x8": [round(r_fp32_32, 2), round(r_int8_8, 2)],
                            "int8_stress_x32": round(r_int8_32, 2)},
        "bias_32bit_random": {"x1": round(r_bias_1, 2), "x4": round(r_bias_4, 2)},
        "bitpos_bias32": bias_pos,
        "bitpos_int8_weight": wint8_pos,
    }
    print(f"[flip x8]   FP32 权重 {r_fp32_8:.2f} ({r_fp32_8-base_acc:+.2f}) | "
          f"INT8 权重 {r_int8_8:.2f} ({r_int8_8-int8_acc:+.2f})", flush=True)
    print(f"[剂量对照]  FP32 x32 {r_fp32_32:.2f} vs INT8 x8 {r_int8_8:.2f}（每比特内存等剂量）| "
          f"INT8 压力 x32 {r_int8_32:.2f}", flush=True)
    print(f"[bias 随机] x1 {r_bias_1:.2f} | x4 {r_bias_4:.2f}", flush=True)
    print(f"[bitpos bias-32bit] {bias_pos}", flush=True)
    print(f"[bitpos int8-weight] {wint8_pos}", flush=True)

    print("\n=== SUMMARY ===")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    print('Software stored-parameter diagnostic only. Float execution, no TFLite/accelerator or radiation validation. Nonfinite outputs counted as failures.')






def fault_quant(w,name):
    scale=w.abs().amax(1,keepdim=True).clamp_min(1e-12)/127
    codes=(w/scale).round().clamp(-127,127).to(torch.int8)
    if name=='model.layers.0.self_attn.q_proj':flip_at(codes,0,7)
    return codes.float()*scale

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
        run_qwen('2612.09186',lambda w,n,x,g:fault_quant(w,n),activation_bits=None,gradients=False)
