# -*- coding: utf-8 -*-
"""worker：层流式训练的 RSS 测量，两种模式（子进程隔离，避免分配器高水位污染）：

  --save            加载 Qwen3-0.6B，把 28 个 decoder layer 的 state_dict + embedding/lm_head
                    权重 + config 落盘到临时目录，打印 TMP=<dir>；
  --measure TMPDIR  全新进程：从不实例化完整模型，只从盘载入 embedding + 逐层载入 decoder
                    layer（per-layer gradient checkpointing 前/反向，反向时按需重算），
                    任何时刻驻留 ~1 层参数，测干净 RSS 峰值。
"""
import gc
import json
import resource
import sys
import tempfile
from pathlib import Path

import torch
from torch.utils.checkpoint import checkpoint

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_common"))
from qd_utils import load_qwen  # noqa: E402

import platform
_UNIT = 1024.0 ** 3 if platform.system() == "Darwin" else 1024.0 ** 2  # macOS: bytes; Linux: KB
RSS = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / _UNIT


def mode_save():
    tmp = Path(tempfile.mkdtemp(prefix="lsqlora_"))
    model, tok, src = load_qwen(device="cpu")
    for i, lay in enumerate(model.model.layers):
        torch.save(lay.state_dict(), tmp / f"layer_{i:02d}.pt")
    torch.save(model.model.embed_tokens.weight.detach().clone(), tmp / "emb.pt")
    if model.lm_head.weight.data_ptr() != model.model.embed_tokens.weight.data_ptr():
        torch.save(model.lm_head.weight.detach().clone(), tmp / "head.pt")
    cfg = model.config.to_dict()
    cfg["_num_layers"] = len(model.model.layers)
    import json as _json
    (tmp / "config.json").write_text(_json.dumps(cfg))
    print(f"TMP={tmp}")
    print(f"RESULT_JSON={_json.dumps({'saved': True})}")


def mode_measure(tmp: Path):
    from transformers import AutoConfig
    from transformers.models.qwen3.modeling_qwen3 import Qwen3RotaryEmbedding

    cfg_d = json.loads((tmp / "config.json").read_text())
    n_layers = cfg_d.pop("_num_layers")
    cfg = AutoConfig.from_pretrained("Qwen/Qwen3-0.6B")  # 仅用其类定义字段
    for k, v in cfg_d.items():
        if k == "_attn_implementation" or v is None:
            continue
        if hasattr(cfg, k):
            setattr(cfg, k, v)
    cfg._attn_implementation = "eager"   # 小张量用 eager，语义最直白
    LayerCls = None  # 延迟到首次构造
    from transformers.models.qwen3.modeling_qwen3 import Qwen3DecoderLayer
    LayerCls = Qwen3DecoderLayer
    rope = Qwen3RotaryEmbedding(config=cfg)

    emb_w = torch.load(tmp / "emb.pt")
    head_path = tmp / "head.pt"
    head_w = torch.load(head_path) if head_path.exists() else emb_w  # tied

    # tokenizer 需要一个 —— 用 transformers 的快速分词器
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
    ids = tok("量化压缩测试文本。", return_tensors="pt")["input_ids"][:, :32]
    pos_ids = torch.arange(ids.shape[1]).unsqueeze(0)

    base = RSS()

    # LoRA 参数（末 2 层 q/v，r=8）
    d = emb_w.shape[1]
    lora_params = [torch.nn.Parameter(torch.randn(8, d) * 0.01) for _ in range(4)] + \
                  [torch.nn.Parameter(torch.randn(d, 8) * 0.01) for _ in range(4)]
    opt = torch.optim.Adam(lora_params, lr=1e-4)

    def load_layer(i):
        lay = LayerCls(cfg, layer_idx=i)
        lay.load_state_dict(torch.load(tmp / f"layer_{i:02d}.pt"))
        lay.train()
        for p in lay.parameters():
            p.requires_grad_(False)
        return lay

    def layer_forward(i, h):
        lay = load_layer(i)
        pos = rope(h, pos_ids)
        out = lay(h, position_embeddings=pos)
        x = out[0] if isinstance(out, tuple) else out
        if i >= n_layers - 2:
            k = (i - (n_layers - 2)) * 2
            a0, a1, b0, b1 = lora_params[k], lora_params[k + 1], lora_params[4 + k], lora_params[4 + k + 1]
            x = x + (h @ a0.T) @ b0.T + (h @ a1.T) @ b1.T
        return x

    peak = base
    for step in range(3):
        h = emb_w[ids]
        for i in range(n_layers):
            h = checkpoint(layer_forward, i, h, use_reentrant=False)
            peak = max(peak, RSS())
        logits = h @ head_w.T
        loss = logits.float().mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        peak = max(peak, RSS())
        gc.collect()

    result = {
        "base_gb": round(base, 3),
        "stream_peak_gb": round(peak, 3),
        "emb_mb": round(emb_w.numel() * 4 / 1e6, 1),
    }
    print("RESULT_JSON=" + json.dumps(result))


def main():
    args = sys.argv[1:]
    if args and args[0] == "--save":
        mode_save()
    elif len(args) >= 2 and args[0] == "--measure":
        mode_measure(Path(args[1]))
    else:
        raise SystemExit("usage: _worker_stream.py --save | --measure TMPDIR")


if __name__ == "__main__":
    main()
