"""Shared numerical diagnostics; does not claim native low-bit kernels or paper reproduction."""
import json, os, time, math
from pathlib import Path
import torch
from torch import nn


def affine(w,bits=4,group=128):
    if bits < 2 or group < 1: raise ValueError('invalid quantizer')
    rows,cols=w.shape
    wp=torch.nn.functional.pad(w.detach().float(),(0,(-cols)%group)).reshape(rows,-1,group)
    lo=torch.minimum(wp.amin(-1,keepdim=True),torch.zeros_like(wp[:,:,:1]))
    hi=torch.maximum(wp.amax(-1,keepdim=True),torch.zeros_like(lo))
    scale=(hi-lo).clamp_min(1e-12)/(2**bits-1)
    zero=(-lo/scale).round().clamp(0,2**bits-1)
    return (((wp/scale).round()+zero).clamp(0,2**bits-1)-zero).mul(scale).reshape(rows,-1)[:,:cols].to(w.dtype)


def activation(x,bits=8):
    limit=2**(bits-1)-1
    scale=x.detach().abs().amax(-1,keepdim=True).clamp_min(1e-12)/limit
    return (x/scale).round().clamp(-limit,limit)*scale


def export_layers(model,destination,extra=None):
    dest=Path(destination); dest.mkdir(parents=True,exist_ok=True)
    names=[]
    for n,m in model.named_modules():
        if isinstance(m,nn.Linear) and n!='lm_head':
            file=dest/(n+'.pt'); torch.save(m.weight.detach(),file)
            assert torch.equal(torch.load(file,weights_only=True),m.weight.detach())
            names.append(n)
    (dest/'manifest.json').write_text(json.dumps(dict(layers=names,format='FP32 replacement tensors; original checkpoint and documented hooks required',extra=extra),indent=2))
    return len(names)


def run_qwen(paper,transform,activation_bits=None,gradients=False):
    from transformers import AutoModelForCausalLM,AutoTokenizer
    start=time.perf_counter(); torch.set_num_threads(4); torch.manual_seed(9)
    source=os.environ.get('QWEN_MODEL_PATH','Qwen/Qwen3-0.6B')
    model=AutoModelForCausalLM.from_pretrained(source,dtype=torch.float32).eval()
    tok=AutoTokenizer.from_pretrained(source)
    inputs=tok('Quantization changes the numerical precision of neural networks. Explain this briefly.',return_tensors='pt')
    captures={}; handles=[]
    for name,mod in model.named_modules():
        if isinstance(mod,nn.Linear) and name!='lm_head':
            def hook(m,args,out,n=name):
                captures[n]=[args[0].detach().reshape(-1,args[0].shape[-1]),None]
                if gradients:
                    out.register_hook(lambda grad,n=n: captures[n].__setitem__(1,grad.detach().reshape(-1,grad.shape[-1])))
            handles.append(mod.register_forward_hook(hook))
    with torch.set_grad_enabled(gradients):
        result=model(**inputs,labels=inputs['input_ids']); baseline=result.loss.item()
        if gradients: result.loss.backward()
    del result
    model.zero_grad(set_to_none=True)
    for h in handles:h.remove()
    count=0; changed=0; paramcount=0
    with torch.no_grad():
        for name,mod in model.named_modules():
            if not isinstance(mod,nn.Linear) or name=='lm_head':continue
            x,g=captures[name]
            q=transform(mod.weight.detach(),name,x,g)
            assert q.shape==mod.weight.shape and torch.isfinite(q).all(),name
            changed+=int(not torch.equal(q,mod.weight)); mod.weight.copy_(q)
            count+=1; paramcount+=q.numel()
        if activation_bits:
            handles=[m.register_forward_pre_hook(lambda m,args:(activation(args[0],activation_bits),)) for n,m in model.named_modules() if isinstance(m,nn.Linear) and n!='lm_head']
        out=model(**inputs,labels=inputs['input_ids'])
        assert torch.isfinite(out.logits).all() and torch.isfinite(out.loss)
        output=model.generate(**inputs,max_new_tokens=4,do_sample=False,pad_token_id=tok.eos_token_id)
    report=dict(paper=paper,source=source,real_qwen=True,scope='numerical operator diagnostic, not complete paper method',tokens=inputs['input_ids'].numel(),layers=count,changed_layers=changed,weights=paramcount,fp_ce=baseline,quant_ce=out.loss.item(),generated_ids=output[0,-4:].tolist(),activation_bits=activation_bits)
    root=os.environ.get('QUANT_EXPORT_ROOT','/private/tmp/quant_review09')
    report['export_verified_layers']=export_layers(model,Path(root)/paper,report)
    report['seconds']=time.perf_counter()-start
    print('QWEN_RESULT '+json.dumps(report,ensure_ascii=False),flush=True)
    return report
