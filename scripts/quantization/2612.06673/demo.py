#!/usr/bin/env python3
"""Synthetic sentiment-edit order diagnostic on real Qwen. Not abliteration/GGUF.
RTN quantizes all transformer Linear weights; embedding/lm_head remain FP32.
Route C uses a separate rank-one forward adapter. No refusal-direction editing.
"""
import argparse
import json
import os
import time
from pathlib import Path
import torch
from torch import nn

PROBE_PROMPTS = ["The movie was", "The food at the restaurant was",
                 "After using the product for a week, I found it", "The service quality of this hotel was"]


def quantize_perchannel(w, bits):
    """Symmetric narrow-range RTN; 2-bit has THREE levels, not GGUF Q2_K."""
    if bits not in (2, 4, 8):
        raise ValueError("bits must be 2, 4, or 8")
    limit = 2 ** (bits - 1) - 1
    scale = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-12) / limit
    return (w / scale).round().clamp(-limit, limit) * scale


def route_weights(w, delta, bits):
    return quantize_perchannel(w + delta, bits), quantize_perchannel(w, bits)


def adapter_output(x, u_in, u_out, strength):
    return strength * (x @ u_in).unsqueeze(-1) * u_out


def main(export_dir=None):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    start = time.perf_counter()
    source = os.environ.get("QWEN_MODEL_PATH", "Qwen/Qwen3-0.6B")
    model = AutoModelForCausalLM.from_pretrained(source, dtype=torch.float32).eval()
    tok = AutoTokenizer.from_pretrained(source)
    good, bad = [tok(s, add_special_tokens=False).input_ids for s in (" good", " bad")]
    assert len(good) == len(bad) == 1, "Probe requires single-token alternatives"
    batches = [tok(p, return_tensors="pt").input_ids for p in PROBE_PROMPTS]
    targets = [(n,m) for n,m in model.named_modules() if isinstance(m, nn.Linear) and n != "lm_head"]
    originals = {n: m.weight.detach().clone() for n,m in targets}
    name = "model.layers.20.mlp.down_proj"
    down = dict(targets)[name]
    acts = []
    hook = down.register_forward_pre_hook(lambda m, args: acts.append(args[0].detach()))
    with torch.no_grad():
        for ids in batches: model(ids)
        h = model.model(batches[0], output_hidden_states=True).hidden_states[21][0,-1]
    hook.remove()
    x = torch.cat([a.reshape(-1, a.shape[-1]) for a in acts[:len(batches)]])
    u_in = torch.linalg.svd(x, full_matrices=False).Vh[0]
    u_out = h / h.norm().clamp_min(1e-12)
    strength = 6.
    delta = strength * torch.outer(u_out, u_in)

    def gap():
        values = []
        with torch.no_grad():
            for ids in batches:
                logits = model(ids).logits[0,-1]
                assert torch.isfinite(logits).all()
                values.append((logits[good[0]]-logits[bad[0]]).item())
        return sum(values)/len(values)

    def install(bits, edited=False, forced=False):
        with torch.no_grad():
            for n,m in targets:
                w = originals[n]
                if n == name and edited: w = w + delta
                b = 2 if forced and n == name else bits
                m.weight.copy_(quantize_perchannel(w,b))

    base = gap()
    with torch.no_grad(): down.weight.copy_(originals[name] + delta)
    edited_fp = gap()
    results = []
    for bits, forced in [(8,False), (4,False), (2,False), (4,True)]:
        install(bits, forced=forced)
        qbase = gap()
        install(bits, edited=True, forced=forced)
        a = gap()
        install(bits, forced=forced)
        adapter = down.register_forward_hook(lambda m,args,out: out + adapter_output(args[0],u_in,u_out,strength))
        c = gap()
        with torch.no_grad():
            generated = model.generate(batches[0],attention_mask=torch.ones_like(batches[0]),max_new_tokens=4,do_sample=False,pad_token_id=tok.eos_token_id)
        # Verify actual separate adapter against a merged float diagnostic.
        adapter.remove()
        with torch.no_grad(): down.weight.add_(delta)
        merged = gap()
        assert abs(merged-c) < 2e-3, (merged,c)
        results.append(dict(bits=bits,forced=forced,quant_base=qbase,route_a=a,route_c=c,
                            edit_effect_a=a-qbase,edit_effect_c=c-qbase,
                            interaction_a=(a-edited_fp)-(qbase-base),
                            generated_ids=generated[0,-4:].tolist(),adapter_merge_error=abs(merged-c)))
    report = dict(real_model=source,base=base,edited_fp=edited_fp,layers=len(targets),
                  calibration_prompts=len(batches),calibration_tokens=sum(i.numel() for i in batches),
                  scope="synthetic residual rank-one edit, full transformer RTN, no GGUF/refusal claim",results=results)
    report["export_format"]="float32 layer replacements plus adapter.pt; use original checkpoint and adapter_output hook"
    if export_dir:
        # Save last route C base and separate adapter, not merged quantized weights.
        install(4, forced=True)
        dest=Path(export_dir); dest.mkdir(parents=True,exist_ok=True)
        for n,m in targets:
            file=dest/(n+".pt"); torch.save(m.weight.detach().cpu(),file)
            assert torch.equal(torch.load(file,weights_only=True),m.weight.detach().cpu())
        torch.save(dict(u_in=u_in,u_out=u_out,strength=strength,layer=name),dest/"adapter.pt")
        loaded=torch.load(dest/"adapter.pt",weights_only=True)
        assert torch.equal(adapter_output(x,loaded['u_in'],loaded['u_out'],loaded['strength']),adapter_output(x,u_in,u_out,strength))
        report['export_verified_layers']=len(targets)
        (dest/"manifest.json").write_text(json.dumps(report,indent=2))
    report['seconds']=time.perf_counter()-start
    print(json.dumps(report,ensure_ascii=False))
    return report


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export-dir')
    args=parser.parse_args()
    torch.set_num_threads(4)
    main(args.export_dir)
