#!/usr/bin/env python3
"""Paper §5.2: QR rotation and scalar Gaussian Lloyd-Max; no REACH/channel simulator."""
import hashlib, math
from functools import lru_cache
import torch

@lru_cache(None)
def codebook(bits):
    # Deterministic quadrature Lloyd-Max on N(0,1); no training-data calibration.
    x=torch.linspace(-8,8,16001,dtype=torch.float64)
    density=torch.exp(-x*x/2)
    centers=torch.linspace(-3,3,2**bits,dtype=torch.float64)
    for _ in range(150):
        ids=torch.bucketize(x,(centers[:-1]+centers[1:])/2)
        den=torch.zeros_like(centers).scatter_add_(0,ids,density)
        num=torch.zeros_like(centers).scatter_add_(0,ids,x*density)
        new=torch.where(den>0,num/den.clamp_min(1e-30),centers)
        if (new-centers).abs().max()<1e-9:break
        centers=new
    return centers.float()

def rotation(d,name):
    seed=int.from_bytes(hashlib.sha256(name.encode()).digest()[:8],'little')%(2**63-1)
    a=torch.randn(d,d,generator=torch.Generator().manual_seed(seed))
    q,r=torch.linalg.qr(a)
    return q * torch.where(r.diag()<0,-1.,1.)

def quantize(w,bits=4,name='layer'):
    d=w.shape[-1]; norm=w.norm(dim=-1,keepdim=True)
    v=w/norm.clamp_min(1e-12)
    rot=rotation(d,name)
    y=(v@rot.T)*math.sqrt(d)
    c=codebook(bits).to(w)
    idx=torch.bucketize(y.contiguous(),(c[:-1]+c[1:])/2)
    # No per-subvector or reconstructed-vector normalization: preserve radial information.
    return ((c[idx]/math.sqrt(d))@rot)*norm

def main():
    torch.manual_seed(3)
    w=torch.randn(128,64);w=w/w.norm(dim=1,keepdim=True)
    for b in [2,3,4]:
        q=quantize(w,b);err=(w-q).square().mean().item()
        print(dict(bits=b,mse_per_coord=err,ratio_to_asymptotic_reference=err/(2**(-2*b)/64)))
    print('Only rotation/quantizer tested. No empirical worst-case guarantee, REACH, BER, or channel dataset.')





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
        run_qwen('2612.10893',lambda w,n,x,g:quantize(w,4,n),activation_bits=None,gradients=False)
