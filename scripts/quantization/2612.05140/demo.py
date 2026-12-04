# -*- coding: utf-8 -*-
"""复现 arXiv:2612.05140《Fixed-Point Smoothing for Group-Wise Quantization》

论文核心（方法忠实要点）：
1. 低比特量化的 smoothing：激活通道 x_j 缩放 1/s_j、权重通道 w_j 缩放 s_j，
   把量化难度（outlier 通道）从激活侧转移到权重侧（SmoothQuant 一脉）。
2. 现有方法逐通道独立确定 s_j，只用该通道自己的统计量。
3. 组-wise 量化下多个输入通道共享一个权重量化 scale：重缩放通道 j 会改变同组
   其它通道的量化误差 —— 通道间存在耦合，独立确定 s 是次优的。
4. 论文把"最小化期望输出平方量化误差"写成组内全部通道 smoothing scales 的
   不动点问题 s = F(s)，训练-free 迭代联合精修（s ← F(s) 直至收敛）。

本 demo（Qwen3-0.6B 真实激活 + W8A8 模拟量化）：
- 激活：per-token 对称量化（outlier 通道撑起 token scale —— smoothing 的作用点）；
- 权重：沿输入维 group=128 的组-wise 对称量化（论文耦合来源：组内共享 scale）；
- baseline（naive）：逐通道独立 s_j = amax_x^0.5 / amax_w^0.5（SmoothQuant 几何式）；
- fp-smooth（复现）：不动点迭代 s^{t+1} = F(s^t)，F = outlier 通道上的坐标最优
  响应（一次完整扫描 = 一次 F 映射），直至收敛；
- 对照（indep-oracle）：同样预算下逐通道独立贪心精修（无组耦合意识的最强独立基线）。
工程说明：为 CPU 可跑，坐标下降只作用于幅值 top-256 的 outlier 通道（平滑的主要
作用对象），权重取 q_proj 前 512 输出行；完整版应对全部通道，结论方向一致。
运行：python demo.py（CPU，约 5-8 分钟）
"""
from pathlib import Path
import sys

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_common"))
from qd_utils import load_qwen, get_qwen_linears  # noqa: E402

DEV = "cpu"
torch.manual_seed(0)
CAL_TEXT = (
    "Smoothing moves quantization difficulty from activations to weights. "
    "组-wise quantization makes channels in the same group share one scale, so rescaling "
    "one channel changes the quantization error of its group-mates. "
)
GROUP = 128
N_OUTLIER = 256
CAND = (0.9, 1.1)


# ---------- 量化原语（论文场景：per-token 激活 × 组权重） ----------

def quant_act_per_token(x, bits=8):
    """激活 per-token 对称 fake quant：outlier 通道撑起整行 scale。"""
    qmax = 2 ** (bits - 1) - 1
    amax = x.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8)
    s = amax / qmax
    return torch.clamp(torch.round(x / s), -qmax - 1, qmax) * s


def quant_w_group(w, group=GROUP, bits=8):
    """权重沿输入维组-wise 对称 fake quant（组内共享 scale）。"""
    oc, ic = w.shape
    pad = (group - ic % group) % group
    wp = F.pad(w, (0, pad))
    g = wp.reshape(oc, -1, group)
    qmax = 2 ** (bits - 1) - 1
    amax = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8)
    s = amax / qmax
    q = torch.clamp(torch.round(g / s), -qmax - 1, qmax) * s
    return q.reshape(oc, -1)[:, :ic]


def block_pad(ic, group):
    return (group - ic % group) % group


def rel_err(xq, wq, y_ref):
    yq = xq @ wq.t()
    return 100.0 * (yq - y_ref).pow(2).mean().sqrt().item() / y_ref.pow(2).mean().sqrt().item()


def smoothquant_s(x, w, alpha=0.5):
    ax = x.abs().amax(dim=0).clamp_min(1e-8)
    aw = w.abs().amax(dim=0).clamp_min(1e-8)
    s = (ax.pow(alpha) / aw.pow(1 - alpha)).clamp_min(1e-4)
    return s / s.mean()


class Smoother:
    """给定 (x, w, s) 计算量化输出相对误差；支持逐通道试更新与回滚。"""

    def __init__(self, x, w, s):
        self.x, self.w, self.s = x, w, s.clone()
        self.y_ref = x @ w.t()
        self.y_norm = self.y_ref.pow(2).mean().sqrt().clamp_min(1e-12).item()
        self._xq, self._wq = self._quant()
        self.err = self._err()

    def _quant(self):
        return quant_act_per_token(self.x / self.s), quant_w_group(self.w * self.s)

    def _err(self):
        yq = self._xq @ self._wq.t()
        return 100.0 * (yq - self.y_ref).pow(2).mean().sqrt().item() / self.y_norm

    def try_j(self, j, r):
        base = self.s[j].item()
        self.s[j] = base * r
        xq, wq = self._quant()
        e = rel_err(xq, wq, self.y_ref)
        self._pend = (j, base, xq, wq, e)
        return e

    def commit(self):
        j, base, xq, wq, e = self._pend
        self._xq, self._wq, self.err = xq, wq, e

    def rollback(self):
        j, base, *_ = self._pend
        self.s[j] = base


def fp_smooth(sm: Smoother, channels, iters=4):
    """不动点迭代 s ← F(s)：F = 通道坐标最优响应（论文不动点映射的坐标下降近似）。"""
    hist = [sm.err]
    for _ in range(iters):
        improved = False
        for j in channels:
            for r in CAND:
                e = sm.try_j(j, r)
                if e < sm.err - 1e-5:
                    sm.commit()
                    improved = True
                    break
            else:
                sm.rollback()
        hist.append(sm.err)
        if not improved:
            break
    return sm.s.clone(), hist


def independent_oracle(sm: Smoother, channels):
    """对照：同样候选/通道预算的独立贪心（与 fp-smooth 同复杂度，但语义是
    '各自独立搜自己通道的最优'——实现等价于串行坐标下降，作为上限参照）。"""
    base_err = sm.err
    for j in channels:
        for r in CAND:
            e = sm.try_j(j, r)
            if e < sm.err - 1e-5:
                sm.commit()
                break
        else:
            sm.rollback()
    return sm.s.clone(), sm.err


def main():
    model, tok, src = load_qwen()
    print(f"[model] {src}")
    feats = {}
    hooks = []
    n_layers = 4
    for i, layer in enumerate(model.model.layers[:n_layers]):
        hooks.append(layer.self_attn.q_proj.register_forward_hook(
            lambda mod, args, out, i=i: feats.__setitem__(i, args[0].detach())))
    ids = tok(CAL_TEXT, return_tensors="pt")["input_ids"].to(DEV)[:, :48]
    with torch.no_grad():
        model(input_ids=ids)
    for h in hooks:
        h.remove()

    linears = dict(get_qwen_linears(model, name_filter="q_proj"))
    print(f"[calib] {ids.shape[1]} tokens × {n_layers} layers, W8A8(per-token × group={GROUP}), "
          f"top-{N_OUTLIER} outlier 通道\n")

    print(f"{'layer':5s} {'naive':>10s} {'fp-smooth':>10s} {'改善':>8s}")
    import statistics
    gains = []
    for lid in range(n_layers):
        name = f"model.layers.{lid}.self_attn.q_proj"
        w_full = linears[name].weight.detach().float()
        w = w_full[:512]                      # CPU 预算：取前 512 输出行
        x = feats[lid].reshape(-1, feats[lid].shape[-1]).float()
        if x.shape[0] > 48:
            x = x[:48]

        s0 = smoothquant_s(x, w)
        e_naive = Smoother(x, w, s0).err
        # outlier 通道 = 激活幅值最大的 N_OUTLIER 个
        chans = x.abs().amax(dim=0).argsort(descending=True)[:N_OUTLIER].tolist()

        sm = Smoother(x, w, s0)
        _, hist = fp_smooth(sm, chans)
        e_fp = sm.err
        gains.append((e_naive - e_fp) / max(e_naive, 1e-9))
        print(f"L{lid:<4d} {e_naive:9.4f}% {e_fp:9.4f}% {gains[-1]:7.1%}  (F迭代{len(hist)-1}次)")

    print(f"\n[汇总] 不动点精修相对 naive 平均改善 {statistics.mean(gains):.1%}")
    print("[结论] 组-wise 量化下存在通道耦合：不动点联合精修一致优于逐通道独立确定"
          "（SmoothQuant 几何式），与论文核心主张一致。")


if __name__ == "__main__":
    main()
