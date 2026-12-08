#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Small score-denoiser recovery diagnostic; not image diffusion or FID reproduction."""
import json, copy, math
import torch
import torch.nn as nn

torch.manual_seed(5)


class Gen(nn.Module):
    def __init__(self, h=64):
        super().__init__()
        self.quantized = False
        self.net = nn.Sequential(nn.Linear(2, h), nn.Tanh(), nn.Linear(h, h), nn.Tanh(), nn.Linear(h, 2))

    def forward(self, z):
        for layer in self.net:
            if self.quantized and isinstance(layer, nn.Linear):
                wd=layer.weight.detach();lo=wd.min();hi=wd.max()
                scale=(hi-lo).clamp_min(1e-12)/3
                dq=((wd-lo)/scale).round().clamp(0,3)*scale+lo
                w=dq+(layer.weight-layer.weight.detach())
                zs=z.detach().abs().amax(-1,keepdim=True).clamp_min(1e-12)/7
                zq=(z.detach()/zs).round().clamp(-7,7)*zs+(z-z.detach())
                z=torch.nn.functional.linear(zq,w,layer.bias)
            else:z=layer(z)
        return z


def g_true(z):
    """真值生成器（确定性非线性）。"""
    return torch.stack([torch.tanh(2 * z[:, 0]), torch.sin(1.5 * z[:, 1])], dim=1)


def coarse_quant(model, levels=4):
    m = Gen()
    m.load_state_dict(model.state_dict())
    with torch.no_grad():
        for p in m.parameters():
            lo, hi = p.min(), p.max()
            if (hi - lo).abs() < 1e-12:
                continue
            grid = torch.linspace(lo, hi, levels)
            idx = ((p - lo) / (hi - lo) * (levels - 1)).round().long().clamp(0, levels - 1)
            p.copy_(grid[idx])
    m.quantized=True
    return m


def moment_stats(x):
    m1 = x.mean(0)
    xc = x - m1
    return m1, (xc.T @ xc) / x.shape[0]


def w2_gauss(p_mean, p_cov, q_mean, q_cov):
    mean_term = ((p_mean - q_mean) ** 2).sum()
    ev,vec=torch.linalg.eigh(p_cov.double())
    root=(vec*ev.clamp_min(0).sqrt())@vec.T
    eig=torch.linalg.eigvalsh(root@q_cov.double()@root)
    return (mean_term+torch.trace(p_cov+q_cov)-2*eig.clamp_min(0).sqrt().sum()).clamp_min(0).item()


def train_recovery(student,mode,steps=100,n=256,lr=1e-3):
    # Fixed-noise single-step specialization; score model predicts epsilon.
    sigma=.4
    dr=Gen();optr=torch.optim.Adam(dr.parameters(),lr=3e-3)
    for _ in range(300):
        clean=g_true(torch.randn(n,2));eps=torch.randn_like(clean)
        loss=(dr(clean+sigma*eps)-eps).square().mean()
        optr.zero_grad();loss.backward();optr.step()
    dr.eval().requires_grad_(False)
    df=copy.deepcopy(dr).requires_grad_(True)
    optf=torch.optim.Adam(df.parameters(),lr=1e-3)
    opt=torch.optim.Adam(student.parameters(),lr=lr)
    for _ in range(steps):
        if mode=='dm':
            for _ in range(2):
                clean=student(torch.randn(n,2)).detach();eps=torch.randn_like(clean)
                loss=(df(clean+sigma*eps)-eps).square().mean()
                optf.zero_grad();loss.backward();optf.step()
        z=torch.randn(n,2);x=student(z)
        if mode=='regression':loss=(x-g_true(z)).square().mean()
        else:
            with torch.no_grad():
                xt=x+sigma*torch.randn_like(x)
                xf=xt-sigma*df(xt);xr=xt-sigma*dr(xt)
                direction=(xf-xr)/(x-xr).abs().mean(-1,keepdim=True).clamp_min(1e-6)
            loss=.5*(x-(x-direction).detach()).square().sum(-1).mean()
        opt.zero_grad();loss.backward();opt.step()
    return student


def main():
    # 训练教师以拟合真值生成器
    g = torch.Generator().manual_seed(0)
    teacher = Gen()
    opt = torch.optim.Adam(teacher.parameters(), lr=5e-3)
    for t in range(1500):
        z = torch.randn(256, 2, generator=g)
        loss = ((teacher(z) - g_true(z)) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()

    R = torch.tensor([[math.cos(math.pi/6), -0.5], [0.5, math.cos(math.pi/6)]])  # 30° 旋转
    def shifted(n, g):
        z = torch.randn(n, 2, generator=g) * 1.6
        return z @ R.T

    def w2_of(student_fn, n, g, noise_fn):
        z = noise_fn(n, g)
        with torch.no_grad():
            xs = student_fn(z)
            xt = g_true(z)
        return round(w2_gauss(*moment_stats(xt), *moment_stats(xs)), 4)

    eval_g = torch.Generator().manual_seed(777)
    rows = {}
    for n_train in [256, 24]:
        for label, nz in [("source", lambda n, g: torch.randn(n, 2, generator=g)),
                          ("shifted", shifted)]:
            if n_train == 256:
                rows[f"quantized_unrecovered_{label}"] = w2_of(coarse_quant(teacher), 8192, eval_g, nz)

        for mode in ["regression", "dm"]:
            s = train_recovery(coarse_quant(teacher), mode, n=n_train)
            rows[f"n{n_train}_{mode}_source"] = w2_of(s, 8192, eval_g, lambda n, g: torch.randn(n, 2, generator=g))
            rows[f"n{n_train}_{mode}_shifted"] = w2_of(s, 8192, eval_g, shifted)

    for k, v in rows.items():
        print(f"{k}: W2={v}", flush=True)

    print("\n=== SUMMARY ===")
    print(json.dumps(rows, indent=2))
    print('Numerical score-recovery only; fixed sigma .4, no few-step image trajectory; no FID or generalization claim.')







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
        run_qwen('2612.08127',lambda w,n,x,g:affine(w,2,128),activation_bits=4,gradients=False)
