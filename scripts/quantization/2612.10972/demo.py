#!/usr/bin/env python3
"""CoSR Eq.7/11 paired FP8 writeback diagnostic; not full actor-critic training."""
import hashlib
import torch

def fp8_e4m3_grid():
    vals=[0.]+[m*2**-9 for m in range(1,8)]
    for e in range(1,16):
        for m in range(7 if e==15 else 8):vals.append((1+m/8)*2**(e-7))
    return torch.tensor(sorted([-v for v in vals[1:]]+vals),dtype=torch.float32)
GRID=fp8_e4m3_grid()

def sr(z,u,scale=1.):
    x=(z/scale).clamp(-448,448)
    idx=torch.searchsorted(GRID,x.contiguous()).clamp(1,len(GRID)-1)
    lo,hi=GRID[idx-1],GRID[idx]
    p=(x-lo)/(hi-lo)
    return torch.where(u<p,hi,lo)*scale

def uniforms(shape,x,g,seed=0):
    # W layout [input,output], X and cotangent G [tokens,channels].
    rows,cols=shape
    if rows%2 or cols%2:raise ValueError('even dimensions required for 2x2 coupling')
    fr=(x[:,::2]*x[:,1::2]).sum(0)>=0
    fc=(g[:,::2]*g[:,1::2]).sum(0)>=0
    base=torch.rand(rows//2,cols//2,generator=torch.Generator().manual_seed(seed))
    field=torch.empty(rows,cols)
    for i in range(2):
        for j in range(2):
            flip=(fr[:,None] & bool(i)) ^ (fc[None,:] & bool(j))
            field[i::2,j::2]=torch.where(flip,1-base,base)
    return field

def coupled(z,x,g,seed=0):
    u=uniforms(z.shape,x,g,seed)
    scale=z.abs().max().clamp_min(1e-12)/448 # engineering per-tensor scale
    return sr(z,u,scale)

def moment_round(m,v,u):
    sm=m.abs().max().clamp_min(1e-12)/448
    sv=v.abs().max().clamp_min(1e-12)/448
    return sr(m,u,sm),sr(v,torch.where(m>=0,u,1-u),sv)

def adam_writeback(w,m,v,lag,grad,x,g,step,lr=1e-3,tau=.01):
    mc=.9*m+.1*grad;vc=.999*v+.001*grad.square()
    direction=(mc/(1-.9**step))/((vc/(1-.999**step)).sqrt()+1e-8)
    candidate=w-lr*direction
    wnew=coupled(candidate,x,g,seed=step)
    field=uniforms(w.shape,x,g,seed=step+1000)
    mnew,vnew=moment_round(mc,vc,field)
    # Relative target uses actual post-writeback displacement, Eq.(14).
    lc=(1-tau)*(lag-(wnew-w))
    scale=lc.abs().max().clamp_min(1e-12)/448
    lnew=sr(lc,torch.rand(lc.shape,generator=torch.Generator().manual_seed(step+2000)),scale)
    return wnew,mnew,vnew,lnew

def main():
    # A two-dimensional operator test exposes covariance, unlike scalar SR walk.
    x=torch.ones(4,2);g=torch.ones(4,2);z=torch.full((2,2),1.0625)
    risks={k:[] for k in ['SR','CoSR']}
    for seed in range(1000):
        u=uniforms(z.shape,x,g,seed)
        for name,field in [('SR',torch.rand(z.shape,generator=torch.Generator().manual_seed(seed))),('CoSR',u)]:
            err=sr(z,field)-z
            risks[name].append(float((x@err).square().sum()+(g@err.T).square().sum()))
    print({k:sum(v)/len(v) for k,v in risks.items()})
    m=torch.tensor([[.12,-.11],[.04,-.02]]);v=torch.ones_like(m)*.003
    mq,vq=moment_round(m,v,uniforms(m.shape,x,g))
    assert torch.isfinite(mq).all() and (vq>=0).all()
    w=torch.full((2,2),.1);m=torch.zeros_like(w);v=torch.zeros_like(w);lag=torch.zeros_like(w)
    for step in range(1,33):
        g=x@w;grad=x.T@g
        w,m,v,lag=adam_writeback(w,m,v,lag,grad,x,g,step)
        assert all(torch.isfinite(a).all() for a in [w,m,v,lag])
    print('E4M3FN max',GRID.max().item(),'unique',len(GRID),'32 Adam/weight/moment/LAG steps finite; no RL task benchmark')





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
        run_qwen('2612.10972',lambda w,n,x,g:coupled(w.T,x,g,seed=int(hashlib.sha256(n.encode()).hexdigest()[:8],16)).T,activation_bits=None,gradients=True)
