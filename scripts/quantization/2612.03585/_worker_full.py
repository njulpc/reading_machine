# -*- coding: utf-8 -*-
"""worker：全量驻留 + 末 2 层 LoRA 训练，测进程 RSS 峰值（标准 QLoRA 同构）。"""
import json
import platform
import resource
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_common"))
from qd_utils import load_qwen  # noqa: E402

_UNIT = 1024.0 ** 3 if platform.system() == "Darwin" else 1024.0 ** 2  # macOS: bytes; Linux: KB
RSS = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / _UNIT


def main():
    model, tok, src = load_qwen(device="cpu")
    ids = tok("量化压缩测试文本。", return_tensors="pt")["input_ids"][:, :32]

    # LoRA(r=8) 挂在末 2 层 q/v 投影
    for p in model.parameters():
        p.requires_grad_(False)
    loras = []
    for lay in list(model.model.layers)[-2:]:
        for name in ("q_proj", "v_proj"):
            lin = getattr(lay.self_attn, name)
            a = torch.nn.Parameter(torch.zeros(8, lin.in_features))
            b = torch.nn.Parameter(torch.zeros(lin.out_features, 8))
            lin._lora_a, lin._lora_b = a, b
            loras += [a, b]
            orig_forward = lin.forward

            def mk(lin=lin, a=a, b=b, orig_forward=orig_forward):
                def fwd(x):
                    return orig_forward(x) + x @ a.T @ b.T
                return fwd
            lin.forward = mk()
    opt = torch.optim.Adam(loras, lr=1e-4)

    peak = 0.0
    pos_ids = torch.arange(ids.shape[1]).unsqueeze(0)
    for step in range(3):
        h = model.model.embed_tokens(ids)
        pos = model.model.rotary_emb(h, pos_ids)
        for lay in model.model.layers:
            out = lay(h, position_embeddings=pos)
            h = out[0] if isinstance(out, tuple) else out
        logits = model.lm_head(h)
        loss = logits.float().mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        peak = max(peak, RSS())
    print(f"RESULT_JSON={json.dumps({'peak_gb': round(peak, 3), 'src': src})}")


if __name__ == "__main__":
    main()
