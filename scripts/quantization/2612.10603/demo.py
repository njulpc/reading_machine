#!/usr/bin/env python3
"""Polar angle/radius clustering + L1 greedy column pairing (Alg.1/2).
Lloyd local optima; Qwen uses adjacent-only candidates to bound quadratic search.
"""
import torch

def polar_pairs(pairs,angles=8,radii=4,iters=15):
    # rows, pairs, 2. Batched Lloyd. Uniform angular initialization, radius quantiles.
    a=torch.atan2(pairs[...,1],pairs[...,0]); r=pairs.norm(dim=-1)
    ca=torch.linspace(-torch.pi,torch.pi,angles+1)[:-1].expand(a.shape[1],-1).clone()
    cr=torch.quantile(r,torch.linspace(0,1,radii),dim=0).T.contiguous()
    for _ in range(iters):
        distance=torch.atan2(torch.sin(a[...,None]-ca),torch.cos(a[...,None]-ca)).abs()
        ia=distance.argmin(-1);ir=(r[...,None]-cr).abs().argmin(-1)
        for k in range(angles):
            mask=(ia==k); ss=(a.sin()*mask).sum(0);cc=(a.cos()*mask).sum(0)
            ca[:,k]=torch.where(mask.any(0),torch.atan2(ss,cc),ca[:,k])
        for k in range(radii):
            mask=ir==k;cr[:,k]=torch.where(mask.any(0),(r*mask).sum(0)/mask.sum(0).clamp_min(1),cr[:,k])
    ia=torch.atan2(torch.sin(a[...,None]-ca),torch.cos(a[...,None]-ca)).abs().argmin(-1)
    ir=(r[...,None]-cr).abs().argmin(-1)
    aq=ca.T.gather(0,ia);rq=cr.T.gather(0,ir)
    return torch.stack([rq*aq.cos(),rq*aq.sin()],-1)

def quantize(w,all_pairs=True):
    n=w.shape[1]
    if n%2:raise ValueError('even number of columns required')
    if not all_pairs:
        # Explicitly restricted engineering variant for large LLM matrices.
        return polar_pairs(w.reshape(w.shape[0],n//2,2),iters=8).reshape_as(w)
    candidates=torch.combinations(torch.arange(n),r=2)
    q=polar_pairs(w[:,candidates])
    errors=(q-w[:,candidates]).abs().sum((0,2))
    used=set();out=torch.empty_like(w);selected=[]
    for k in errors.argsort().tolist():
        i,j=candidates[k].tolist()
        if i in used or j in used:continue
        out[:,i]=q[:,k,0];out[:,j]=q[:,k,1]
        used.update([i,j]);selected.append((i,j))
    assert len(used)==n
    return out,selected

def main():
    torch.manual_seed(0)
    w=torch.randn(64,12)
    q,pairs=quantize(w)
    print(dict(pairs=pairs,mse=(w-q).square().mean().item(),finite=bool(torch.isfinite(q).all())))
    print('Polar CSE numeric reconstruction only; no invented MAC savings or storage ratio. No NF4 comparison.')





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
        run_qwen('2612.10603',lambda w,n,x,g:quantize(w,all_pairs=False),activation_bits=None,gradients=False)
