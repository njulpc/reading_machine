#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Partial numerical diagnostic; see README for paper differences and validation scope."""
import copy, time, json, random, io, importlib.util
import torch
import torch.nn as nn
import torch.nn.functional as F

torch.manual_seed(42)

# ---------------------------------------------------------------- 词表与数据
V_FREQ = 48          # 高频词（承载情感信号 + 常见中性词）
V_RARE = 1952        # 低频干扰词（每词仅出现 1–2 次，类似真实词表长尾）
V = V_FREQ + V_RARE
POS = list(range(2, 14))
NEG = list(range(14, 26))
NEU = list(range(26, V_FREQ+2))
RARE = list(range(V_FREQ+2, V+2))


def make_sample(rng):
    n_pos, n_neg = rng.randint(0, 3), rng.randint(0, 3)
    n_neu = rng.randint(2, 5)
    seq = [rng.choice(POS) for _ in range(n_pos)] + \
          [rng.choice(NEG) for _ in range(n_neg)] + \
          [rng.choice(NEU) for _ in range(n_neu)]
    if rng.random() < 0.25:  # 25% 样本含 1 个低频词
        seq.append(rng.choice(RARE))
    rng.shuffle(seq)
    label = 1 if n_pos > n_neg else 0
    return seq, label


def make_dataset(n, seed):
    rng = random.Random(seed)
    return [make_sample(rng) for _ in range(n)]


def collate(batch):
    batch.sort(key=lambda x: -len(x[0]))
    seqs, labels = zip(*batch)
    maxl = max(len(s) for s in seqs)
    x = torch.zeros(len(batch), maxl, dtype=torch.long)
    for i, s in enumerate(seqs):
        x[i, :len(s)] = torch.tensor(s)
    return x, torch.tensor(labels), torch.tensor([len(s) for s in seqs])


# ---------------------------------------------------------------- 模型
class BiLSTMClf(nn.Module):
    def __init__(self, vocab_size, emb_dim=64, hid=16):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, emb_dim, padding_idx=0)
        self.lstm = nn.LSTM(emb_dim, hid, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(2 * hid, 2)

    def forward(self, x, lens):
        e = self.emb(x)
        packed = nn.utils.rnn.pack_padded_sequence(e, lens, batch_first=True)
        _, (hidden, _) = self.lstm(packed)
        return self.fc(torch.cat([hidden[-2],hidden[-1]],dim=1))


def param_breakdown(model):
    emb = sum(p.numel() for n, p in model.named_parameters() if "emb" in n)
    return emb, sum(p.numel() for p in model.parameters()) - emb


def disk_bytes(model):
    buf=io.BytesIO(); torch.save(model.state_dict(),buf); return len(buf.getvalue())


def train(model, data, epochs=5, lr=5e-3, seed=0):
    torch.manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    model.train()
    l1 = 2e-4  # 对 recurrent/dense 权重的 L1：诱导冗余，使高稀疏剪枝接近无损
    for ep in range(epochs):
        perm = torch.randperm(len(data), generator=torch.Generator().manual_seed(seed * 100 + ep))
        for i in range(0, len(data), 64):
            chunk = [data[j] for j in perm[i:i + 64].tolist()]
            x, y, lens = collate(chunk)
            loss = F.cross_entropy(model(x, lens), y)
            reg = sum(p.abs().sum() for n, p in model.named_parameters()
                      if "emb" not in n and p.dim() >= 2)
            loss = loss + l1 * reg
            opt.zero_grad(); loss.backward(); opt.step()
    return model


@torch.no_grad()
def evaluate(model, data):
    model.eval()
    correct = 0
    for i in range(0, len(data), 128):
        x, y, lens = collate(data[i:i + 128])
        correct += (model(x, lens).argmax(1) == y).sum().item()
    return correct / len(data) * 100


def magnitude_prune(model, sparsity):
    m = copy.deepcopy(model)
    with torch.no_grad():
        for n, p in m.named_parameters():
            if "emb" not in n and p.dim() >= 2:
                k = int(p.numel() * sparsity)
                if k > 0:
                    thr = p.detach().abs().flatten().kthvalue(k).values
                    p.mul_((p.detach().abs() > thr).float())
    return m


def int8_dynamic_quantize(model):
    # Actual packed dynamic qint8 LSTM and Linear; embeddings stay float.
    torch.backends.quantized.engine='qnnpack'
    return torch.ao.quantization.quantize_dynamic(copy.deepcopy(model).eval(),{nn.LSTM,nn.Linear},dtype=torch.qint8)


def benchmark(model, data, iters=8):
    model.eval()
    x, y, lens = collate(data[:256])
    with torch.no_grad():
        model(x[:8], lens[:8])
        t0 = time.time()
        for _ in range(iters):
            model(x, lens)
        return (time.time() - t0) / iters


def main():
    train_data = make_dataset(6000, seed=1)
    test_data = make_dataset(800, seed=2)

    base = BiLSTMClf(V + 2)  # PAD=0, UNK=1
    emb_n, other_n = param_breakdown(base)
    print(f"模型参数: total={emb_n+other_n} (emb={emb_n}, {emb_n/(emb_n+other_n)*100:.1f}%, "
          f"recurrent+dense={other_n})  论文: 1.45M, 88% 在嵌入", flush=True)

    train(base, train_data, seed=0)
    acc_base = evaluate(base, test_data)
    size_base = disk_bytes(base)
    print(f"[baseline] acc={acc_base:.2f} disk={size_base/1024:.0f} KB", flush=True)
    t_fp32 = benchmark(base, test_data)

    # 1) 97% 幅度剪枝（仅 recurrent/dense）+ 90% 对照
    pruned = magnitude_prune(base, 0.97)
    acc_pruned = evaluate(pruned, test_data)
    print(f"[prune97%] acc={acc_pruned:.2f} (Δ={acc_pruned-acc_base:+.2f}) "
          f"disk={disk_bytes(pruned)/1024:.0f} KB (稠密存储不变)", flush=True)
    pruned90 = magnitude_prune(base, 0.90)
    acc_p90 = evaluate(pruned90, test_data)
    print(f"[prune90%] acc={acc_p90:.2f} (Δ={acc_p90-acc_base:+.2f})", flush=True)

    # 2) 词表缩减：仅保留高频词 + UNK
    KEEP = V_FREQ + 2  # PAD + 高频
    small = BiLSTMClf(KEEP)
    small.emb.weight.data[:KEEP] = base.emb.weight.data[:KEEP]
    small.lstm.load_state_dict(base.lstm.state_dict())
    small.fc.load_state_dict(base.fc.state_dict())
    ratio_vocab = size_base / disk_bytes(small)

    def recode(data):
        # 低频词 -> UNK(1)？词表缩减后无 UNK 行，直接丢弃低频词（论文为词表裁剪）
        return [( [t if t < KEEP else 1 for t in seq], lab) for seq, lab in data]

    small_test = recode(test_data)
    acc_vocab = evaluate(small, small_test)
    print(f"[vocab↓] 词表 {V+2}->{KEEP} ({ratio_vocab:.1f}×) acc={acc_vocab:.2f} "
          f"(Δ={acc_vocab-acc_base:+.2f})  论文: 3.4× 仅 −0.14 点", flush=True)

    # 3) INT8 量化精度中立性 + 计时
    q8 = int8_dynamic_quantize(base)
    acc_q8 = evaluate(q8, test_data)
    t_q8 = benchmark(q8, test_data)
    onnx_status = "ONNX full pipeline not implemented; installed=" + str([bool(importlib.util.find_spec(n)) for n in ["onnx","onnxruntime"]])
    print(f"[int8] acc={acc_q8:.2f} (Δ={acc_q8-acc_base:+.2f}) "
          f"fp32={t_fp32*1000:.1f}ms dynamic-int8={t_q8*1000:.1f}ms "
          f"(真实 qint8 LSTM/Linear，FP32 embedding; {onnx_status})", flush=True)

    # 4) 不可加性：剪枝 + 词表缩减
    pruned_small = magnitude_prune(small, 0.97)
    acc_joint = evaluate(pruned_small, small_test)
    solo = (acc_pruned - acc_base) + (acc_vocab - acc_base)
    joint = acc_joint - acc_base
    print(f"[non-additive] 联合Δ={joint:+.2f} 点, 单独之和={solo:+.2f} 点 "
          f"(论文: 0.79 vs 0.41, 不可加)", flush=True)

    # 5) 最简单流水线：词表缩减 + INT8
    small_q8 = int8_dynamic_quantize(small)
    acc_simple = evaluate(small_q8, small_test)
    print(f"[simple vocab+int8] acc={acc_simple:.2f} "
          f"size={disk_bytes(small_q8)/1024:.0f} KB (论文: 4.7× 更小且近乎无损)", flush=True)

    print("\n=== SUMMARY ===")
    print(json.dumps({
        "structure": {"emb_params": emb_n, "other_params": other_n,
                      "emb_pct": round(emb_n / (emb_n + other_n) * 100, 1)},
        "baseline": {"acc": round(acc_base, 2), "disk_KB": round(size_base / 1024)},
        "prune97": {"acc": round(acc_pruned, 2), "disk_same": disk_bytes(pruned)==size_base},
        "prune90": {"acc": round(acc_p90, 2)},
        "vocab_reduction": {"ratio": round(ratio_vocab, 1), "acc": round(acc_vocab, 2)},
        "int8": {"acc": round(acc_q8, 2), "onnx_speedup": "not reproduced"},
        "non_additive": {"joint_delta": round(joint, 2), "solo_sum_delta": round(solo, 2)},
        "simple_vocab_int8": {"acc": round(acc_simple, 2),
                              "disk_KB": round(disk_bytes(small_q8) / 1024)},
    }, indent=2, ensure_ascii=False))



def symmetric8(w):
    scale=w.abs().amax(1,keepdim=True).clamp_min(1e-12)/127
    return (w/scale).round().clamp(-127,127)*scale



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
        run_qwen('2612.11281',lambda w,n,x,g:symmetric8(w),activation_bits=None,gradients=False)
