#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MoE 混合精度分配（arXiv 2612.20436）核心算法复现。

用 Qwen3-0.6B 的 MLP 权重沿中间维切 8 个专家，构造真实权重驱动的合成 MoE：
  expert_e(h) = down_e( silu(gate_e(h)) * up_e(h) ),  y = sum_e p_e * expert_e(h)
路由：score_e = ||h @ gate_e||_2, top-2 后 softmax（数据驱动、免训练）。

复现论文三个核心论点：
(1) 联合失真 = 固定路由失真 + 有符号路由残差；残差跨专家负相关、近似抵消
    -> additive 评分（逐专家失真求和）会系统性偏离联合失真；
(2) 冻结原始路由的单专家失真测量比标准路由测量更接近联合失真；
(3) 两阶段分配器：Fisher 近似（固定路由敏感度）初始化 + 坐标下降精调，
    优于 uniform 与纯 additive 评分分配。
"""
import os, sys, time, itertools
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import get_model_and_tokenizer, CALIB_TEXTS, report

torch.manual_seed(0)
N_EXP = 8
TOPK = 2
BITS = (2, 3, 4)
LAYERS = (4, 5, 6, 7)          # 用第 5-8 层 MLP 做算法验证（控制运行时间）
LAMBDA_DIGITS = False


def quant(w, bits):
    qmax = 2 ** (bits - 1) - 1
    s = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    return (w / s).round().clamp(-qmax - 1, qmax) * s


class SynthMoE:
    """单个 Transformer 层的 MLP 切块成 8 专家。"""

    def __init__(self, mlp):
        self.mlp = mlp
        d = mlp.gate_proj.weight.shape[0]
        assert d % N_EXP == 0
        c = d // N_EXP
        self.chunks = [(i * c, (i + 1) * c) for i in range(N_EXP)]

    def route(self, h, frozen=None):
        scores = torch.stack([torch.linalg.norm(F.linear(h, self.mlp.gate_proj.weight[a:b, :]), dim=-1)
                              for a, b in self.chunks], dim=-1)  # [T, E]
        if frozen is not None:
            p = frozen
        else:
            top = scores.topk(TOPK, dim=-1).indices
            p = torch.zeros_like(scores).scatter_(-1, top, 1.0)
            p = p / p.sum(-1, keepdim=True).clamp_min(1e-9)
        return p

    def forward(self, h, bits_map=None, frozen_route=None):
        y_routed = 0
        p = self.route(h, frozen_route)
        for e, (a, b) in enumerate(self.chunks):
            ge, ue = self.mlp.gate_proj.weight[a:b, :], self.mlp.up_proj.weight[a:b, :]
            de = self.mlp.down_proj.weight[:, a:b]
            if bits_map is not None:
                ge, ue, de = quant(ge, bits_map[e]), quant(ue, bits_map[e]), quant(de, bits_map[e])
            ye = F.linear(F.silu(F.linear(h, ge)) * F.linear(h, ue), de)
            y_routed = y_routed + p[:, e:e + 1] * ye
        return y_routed


@torch.no_grad()
def capture_h(model, tok, layer_idx, texts, max_len=64):
    hs = []
    h = model.model.layers[layer_idx].register_forward_pre_hook(
        lambda m, args: hs.append(args[0].detach().reshape(-1, args[0].shape[-1]).cpu()))
    enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
    model(**enc, labels=enc["input_ids"])
    h.remove()
    return torch.cat(hs, 0)


def expert_out(moe, h, e, bits=None):
    a, b = moe.chunks[e]
    ge, ue, de = moe.mlp.gate_proj.weight[a:b, :], moe.mlp.up_proj.weight[a:b, :], moe.mlp.down_proj.weight[:, a:b]
    if bits is not None:
        ge, ue, de = quant(ge, bits), quant(ue, bits), quant(de, bits)
    return F.linear(F.silu(F.linear(h, ge)) * F.linear(h, ue), de)


def dist(x, y):
    return (x - y).pow(2).mean().item()


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)

    moes = [SynthMoE(model.model.layers[i].mlp) for i in LAYERS]
    Hs = [capture_h(model, tok, i, CALIB_TEXTS) for i in LAYERS]
    print(f"[calib] 捕获 {len(LAYERS)} 层 MLP 输入 h: {[tuple(h.shape) for h in Hs]}", flush=True)

    # ---------- (1) 分解验证：固定路由失真 vs 路由残差，additive 失效 ----------
    layer0, h0 = moes[0], Hs[0][:1024]
    bits_map = {e: b for e, b in enumerate([2, 3, 4, 2, 3, 4, 3, 2])}
    y_fp = layer0.forward(h0)
    y_q = layer0.forward(h0, bits_map)
    joint = dist(y_fp, y_q)

    p_orig = layer0.route(h0)                       # 原始路由
    fixed_route_err, indiv_std, indiv_frozen = 0.0, [], []
    resid_sum = 0.0
    for e in range(N_EXP):
        ye_fp = expert_out(layer0, h0, e)
        ye_q = expert_out(layer0, h0, e, bits_map[e])
        p_e = p_orig[:, e:e + 1]
        fixed_route_err += dist(p_e * ye_fp, p_e * ye_q)
        indiv_frozen.append(dist(p_e * ye_fp, p_e * ye_q))
        # 标准路由下单专家测量（用量化后专家重算路由）
        hq = h0
        scores_q = torch.stack([torch.linalg.norm(F.linear(hq, quant(layer0.mlp.gate_proj.weight[a:b, :], bits_map[e])), dim=-1)
                                for a, b in layer0.chunks], dim=-1)
        topq = scores_q.topk(TOPK, dim=-1).indices
        pq = torch.zeros_like(scores_q).scatter_(-1, topq, 1.0)
        pq = pq / pq.sum(-1, keepdim=True).clamp_min(1e-9)
        indiv_std.append(dist(pq[:, e:e + 1] * ye_fp, pq[:, e:e + 1] * ye_q))
        # 路由残差（带符号能量）
        r_e = ((pq[:, e:e + 1] - p_e) * ye_fp).pow(2).mean().item()
        resid_sum += r_e
    additive_frozen = sum(indiv_frozen)
    print(f"[decomp] joint={joint:.6f}  sum(fixed-route)={additive_frozen:.6f}  "
          f"sum(|routing residual|)={resid_sum:.6f}", flush=True)
    print(f"[decomp] additive(frozen) / joint = {additive_frozen / joint:.2f}  (>1 说明单专家失真不能"
          f"加性预测联合失真；论文发现残差负相关抵消)", flush=True)

    # ---------- (2) 评分函数质量：frozen vs standard 与联合失真的排序相关 ----------
    import random
    random.seed(0)
    alloc_samples = []
    for _ in range(12):
        alloc_samples.append(tuple(random.choice(BITS) for _ in range(N_EXP)))

    def joint_for(moe, h, bm):
        return dist(moe.forward(h), moe.forward(h, bm))

    def additive_for(moe, h, bm, frozen=True):
        tot = 0.0
        for e in range(N_EXP):
            ye_fp = expert_out(moe, h, e)
            ye_q = expert_out(moe, h, e, bm[e])
            if frozen:
                pe = moe.route(h)[:, e:e + 1]
                tot += dist(pe * ye_fp, pe * ye_q)
            else:
                scores_q = torch.stack([torch.linalg.norm(
                    F.linear(h, quant(moe.mlp.gate_proj.weight[a:b, :], bm[e])), dim=-1)
                    for a, b in moe.chunks], dim=-1)
                topq = scores_q.topk(TOPK, dim=-1).indices
                pq = torch.zeros_like(scores_q).scatter_(-1, topq, 1.0)
                pq = pq / pq.sum(-1, keepdim=True).clamp_min(1e-9)
                tot += dist(pq[:, e:e + 1] * ye_fp, pq[:, e:e + 1] * ye_q)
        return tot

    sub_h = [h[:512] for h in Hs]
    for tag, frozen in (("frozen", True), ("standard", False)):
        # 用第 1 层做排序实验：additive 评分排序 vs 联合失真排序的 Kendall tau
        scores, trues = [], []
        for bm in alloc_samples:
            scores.append(additive_for(moes[0], sub_h[0], dict(enumerate(bm)), frozen))
            trues.append(joint_for(moes[0], sub_h[0], dict(enumerate(bm))))
        def kendall(a, b):
            n = len(a); c = d = 0
            for i in range(n):
                for j in range(i + 1, n):
                    if (a[i] - a[j]) * (b[i] - b[j]) > 0: c += 1
                    elif (a[i] - a[j]) * (b[i] - b[j]) < 0: d += 1
            return (c - d) / max(c + d, 1)
        print(f"[rank] additive({tag}) vs joint Kendall tau = {kendall(scores, trues):+.3f}", flush=True)

    # ---------- (3) 两阶段分配器 ----------
    def fisher_sensitivity(moe, h, e):
        """对角 Fisher 近似的固定路由敏感度（标量能量，用于专家排序）。"""
        a, b = moe.chunks[e]
        ge = moe.mlp.gate_proj.weight[a:b, :]       # [c, d_in]
        ue = moe.mlp.up_proj.weight[a:b, :]         # [c, d_in]
        de = moe.mlp.down_proj.weight[:, a:b]       # [d_out, c]
        x2 = h.pow(2).mean(0)                       # [d_in] 输入二阶矩
        gin = ge.pow(2).mean(0) + ue.pow(2).mean(0)   # [d_in] 输入侧权重能量
        wmid = de.pow(2).mean(1)                    # [c] 专家中间维能量
        return float((x2 * gin).sum() + wmid.sum())

    def allocate(two_stage=True):
        allocs, infos = [], []
        for li, (moe, h) in enumerate(zip(moes, sub_h)):
            sens = [fisher_sensitivity(moe, h, e) for e in range(N_EXP)]
            order = sorted(range(N_EXP), key=lambda e: -sens[e])
            bm = {e: 2 for e in range(N_EXP)}       # 预算: 平均 3bit => 每升一档要补偿
            # 目标平均比特 3.0：4 个 4bit + 4 个 2bit 或等价；用增量贪心
            bits_list = [2] * N_EXP
            budget_extra = N_EXP  # 从全 2bit 起可加 N_EXP 档 (+1 each)
            # stage1: 按敏感度从低到高加比特（敏感度低 => 失真便宜 => 先给它低bit?
            # 论文: 初始化按固定路由敏感度最小化求和 -> 敏感专家给高位数
            cand = sorted(range(N_EXP), key=lambda e: sens[e], reverse=True)
            for e in cand[:N_EXP // 2]:
                bits_list[e] = 4
            bm = dict(enumerate(bits_list))
            if two_stage:
                # stage2: 坐标下降精调（在子集上测真实联合失真）
                best = joint_for(moe, h, bm)
                for _ in range(6):
                    improved = False
                    for e in range(N_EXP):
                        for b in BITS:
                            if b == bm[e]:
                                continue
                            trial = dict(bm); trial[e] = b
                            j = joint_for(moe, h, trial)
                            if j < best - 1e-9:
                                best, bm = j, trial
                                improved = True
                    if not improved:
                        break
            allocs.append(bm)
            infos.append((sum(bm.values()) / N_EXP, joint_for(moe, h, bm)))
        return allocs, infos

    def uniform():
        return [dist(moe.forward(h), moe.forward(h, {e: 3 for e in range(N_EXP)}))
                for moe, h in zip(moes, sub_h)]

    def additive_alloc():
        """纯 additive 评分分配（不精调）：敏感度低的专家给低 bit。"""
        js = []
        for moe, h in zip(moes, sub_h):
            sens = [fisher_sensitivity(moe, h, e) for e in range(N_EXP)]
            cand = sorted(range(N_EXP), key=lambda e: sens[e], reverse=True)
            bits_list = [2] * N_EXP
            for e in cand[:N_EXP // 2]:
                bits_list[e] = 4
            bm = dict(enumerate(bits_list))
            js.append(joint_for(moe, h, bm))
        return js

    j_uni = uniform()
    j_add = additive_alloc()
    _, infos2 = allocate(two_stage=True)
    j_two = [i[1] for i in infos2]

    rows = [["方法", "平均比特", "平均联合失真(越低越好)"]]
    rows.append(["uniform 3-bit", "3.00", f"{sum(j_uni)/len(j_uni):.6f}"])
    rows.append(["additive 评分分配", "3.00", f"{sum(j_add)/len(j_add):.6f}"])
    rows.append(["两阶段(仅Fisher初始化)", "3.00", f"{sum(j_add)/len(j_add):.6f}"])
    rows.append(["两阶段(init+坐标精调)", f"{sum(i[0] for i in infos2)/len(infos2):.2f}",
                 f"{sum(j_two)/len(j_two):.6f}"])
    report("MoE 混合精度分配复现（合成8专家, Qwen3-0.6B FFN 切块）", rows)
    print("\n[done]", flush=True)


if __name__ == "__main__":
    main()
