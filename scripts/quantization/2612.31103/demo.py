#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.31103 —— 端侧 MoE 推理"专家数 × 逐专家精度"运行时联合优化。

论文要点：在共享平均位预算下，按 token/层联合决定激活专家数量与各专家精度；
用校准感知误差预测免执行评估候选配置，结合相位敏感度与在线预算控制。

本复现（单卡 CPU，Qwen3-0.6B）：
1. 把 Qwen3-0.6B 前 2 个 decoder 层的 MLP 中间维切分为 8 个"合成专家"（模拟 MoE 专家）。
2. 校准阶段：在前向中捕获 MLP 输入激活，测量
   (a) 逐专家路由分数 r_e（校准集上的平均激活幅度，模拟 router 打分）；
   (b) 逐专家逐位宽误差表 err(e,b)：量化该专家的 gate/up/down 权重后，
       在校准激活上测相对输出误差 —— 这是论文"校准感知误差预测"的替代实现；
   (c) 层敏感度 s_l（MLP 输出相对残差流的范数比，相位感知的替代）。
3. 预测器：候选配置（专家子集 S + 位宽分配）的误差 ≈ s_l * Σ_{e∈S} err(e,b_e)，
   全程不执行组合配置 —— 与论文"免执行评估候选配置"一致。
4. 在平均 4-bit 预算（每层总预算 32 bit）下搜索联合配置（枚举 位宽多重集 ×
   路由 top-k 选择），与两个基线比较：
   - uniform4：全部 8 个专家 4-bit（= 统一量化基线）
   - fixed-top4-8bit：固定专家数 top-4、8-bit（= "动态精度 + 固定专家数"基线）
   - joint：预算内联合优化（本文方法）
5. 预测器校验：随机抽 20 个可行配置，比较"预测误差排序"与"实测 MLP 输出误差排序"
   （Kendall tau）。
6. 端到端评估：三种配置真实作用于模型权重（假量化），评测困惑度。

与论文差异（如实声明）：Qwen3-0.6B 非 MoE，专家为中间维切分的合成专家；
误差预测用校准实测误差表替代论文的回归预测器；无真实 router、无设备 I/O 模型，
故不报告解码提速/能耗，只验证"联合优化 > 固定专家数分配"的核心论点与预测器有效性。
"""
import json
import os
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # scripts/quantization
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, report, quantize_tensor_rtn)

torch.manual_seed(0)
DEV = "cpu"
N_LAYERS_USED = 4   # 对前 4 层做实验，平衡信号强度与 CPU 运行时间
E = 8               # 合成专家数
BUDGET = 4 * E    # 每层平均 4-bit 的总位预算（32 bit）
BIT_CHOICES = (2, 3, 4, 8)
GROUP = 64
MAX_CALIB_TOKENS = 1500


def synth_experts(mlp, inter):
    """把 gate_proj / up_proj 行与 down_proj 列切成 E 个专家切片。"""
    ie = inter // E
    parts = {}
    for e in range(E):
        rows = slice(e * ie, (e + 1) * ie)
        d_cols = slice(e * ie, (e + 1) * ie)
        parts[e] = (rows, d_cols)   # (gate/up 行切片, down 列切片)
    return parts, ie


def quant_slice(w, rows=None, cols=None, bits=4):
    """量化 w 的指定行/列切片（其余保持原值），返回新张量。"""
    wq = w.clone()
    if rows is not None:
        q, _ = quantize_tensor_rtn(w[rows, :], bits, GROUP, True, "mse")
        wq[rows, :] = q
    if cols is not None:
        q, _ = quantize_tensor_rtn(w[:, cols], bits, GROUP, True, "mse")
        wq[:, cols] = q
    return wq


def main():
    t0 = time.time()
    print("[1/6] 加载 Qwen3-0.6B ...", flush=True)
    model, tok = get_model_and_tokenizer()
    layers = model.model.layers[:N_LAYERS_USED]

    saved = {}  # (l, 'gate'/'up'/'down') -> fp32 原始权重
    for l, lyr in enumerate(layers):
        saved[(l, 'gate')] = lyr.mlp.gate_proj.weight.data.clone()
        saved[(l, 'up')] = lyr.mlp.up_proj.weight.data.clone()
        saved[(l, 'down')] = lyr.mlp.down_proj.weight.data.clone()

    inter = layers[0].mlp.down_proj.weight.shape[1]
    parts, ie = synth_experts(layers[0].mlp, inter)
    print(f"  模型加载 {time.time()-t0:.1f}s；MLP inter={inter}，每专家 {ie} 通道", flush=True)

    # ---------- [2/6] 校准：捕获 MLP 输入/输出激活 ----------
    print("[2/6] 校准前向（捕获 MLP 输入/输出激活）...", flush=True)
    captured = {l: {"x": [], "out": [], "res": []} for l in range(N_LAYERS_USED)}

    hooks = []
    for l, lyr in enumerate(layers):
        def mk(l):
            def hook(mod, inp, out):
                captured[l]["x"].append(inp[0].detach().reshape(-1, inp[0].shape[-1]))
                captured[l]["out"].append(out.detach().reshape(-1, out.shape[-1]))
            return hook
        hooks.append(lyr.mlp.register_forward_hook(mk(l)))
        def mk2(l):
            def hook(mod, inp, out):
                captured[l]["res"].append(inp[0].detach().reshape(-1, inp[0].shape[-1]))
            return hook
        hooks.append(lyr.register_forward_hook(mk2(l)))

    with torch.no_grad():
        for t in CALIB_TEXTS[:10]:
            enc = tok(t, return_tensors="pt", truncation=True, max_length=48)
            model(**enc)
    for h in hooks:
        h.remove()
    calib = {}
    for l in range(N_LAYERS_USED):
        x = torch.cat(captured[l]["x"])[:MAX_CALIB_TOKENS]
        out = torch.cat(captured[l]["out"])[:MAX_CALIB_TOKENS]
        res = torch.cat(captured[l]["res"])[:MAX_CALIB_TOKENS]
        calib[l] = {"x": x, "out": out, "res": res}
        print(f"  layer{l}: calib tokens x={tuple(x.shape)} out_norm/res_norm="
              f"{out.norm().item()/res.norm().item():.3f}", flush=True)

    # ---------- [3/6] 校准感知误差表 err(e,b) + 路由分数 r_e + 敏感度 s_l ----------
    print("[3/6] 构建逐专家误差表 err(e,b)、路由分数、层敏感度 ...", flush=True)
    err_tbl, route, sens = {}, {}, {}
    for l, lyr in enumerate(layers):
        g_w, u_w, d_w = saved[(l, 'gate')], saved[(l, 'up')], saved[(l, 'down')]
        x = calib[l]["x"]
        act = lyr.mlp.act_fn  # SiLU
        # fp 参考：逐专家输出 y_e = (silu(x G_e^T) * x U_e^T) D_e^T
        y_ref_parts, r_e = [], {}
        for e in range(E):
            rows, d_cols = parts[e]
            G = g_w[rows, :]
            U = u_w[rows, :]
            D = d_w[:, d_cols]
            h = act(x @ G.T) * (x @ U.T)               # [n, ie]
            y = h @ D.T                                # [n, hidden]
            y_ref_parts.append(y)
            r_e[e] = h.abs().mean().item()
        y_ref = torch.stack(y_ref_parts, 1).sum(1)     # [n, hidden]
        s_l = (calib[l]["out"].norm() / calib[l]["res"].norm().clamp_min(1e-8)).item()
        sens[l] = s_l
        route[l] = r_e
        err_tbl[l] = {}
        for e in range(E):
            rows, d_cols = parts[e]
            G = g_w[rows, :]
            U = u_w[rows, :]
            D = d_w[:, d_cols]
            errs = {}
            for b in BIT_CHOICES:
                Gq = quantize_tensor_rtn(G, b, GROUP, True, "mse")[0]
                Uq = quantize_tensor_rtn(U, b, GROUP, True, "mse")[0]
                Dq = quantize_tensor_rtn(D, b, GROUP, True, "mse")[0]
                hq = act(x @ Gq.T) * (x @ Uq.T)
                yq = hq @ Dq.T
                errs[b] = ((yq - y_ref_parts[e]).norm() / y_ref_parts[e].norm().clamp_min(1e-8)).item() ** 2
            rem = (y_ref_parts[e].norm() / y_ref.norm().clamp_min(1e-8)).item() ** 2
            err_tbl[l][e] = {"err": errs, "rem": rem}
        print(f"  layer{l}: sens={s_l:.3f}  err(e,4bit)={[round(err_tbl[l][e]['err'][4],5) for e in range(E)]}",
              flush=True)

    # ---------- [4/6] 免执行预测器 + 联合搜索 ----------
    print("[4/6] 免执行误差预测 + 预算内联合搜索 ...", flush=True)

    def predict(l, sel):  # sel: {e: bits}；跳过专家计入移除误差（模拟 expert skipping）
        q_err = sum(err_tbl[l][e]["err"][b] for e, b in sel.items())
        rem = sum(err_tbl[l][e]["rem"] for e in range(E) if e not in sel)
        return sens[l] * (q_err + rem)

    def multisets(total, k, choices):
        """把 total 拆成 k 个 choices 元素的有序非增序列。"""
        if k == 0:
            if total == 0:
                yield ()
            return
        if k == 1:
            if total in choices:
                yield (total,)
            return
        for c in choices:
            if c * k < total or c > total - (k - 1) * min(choices):
                continue
            for rest in multisets(total - c, k - 1, tuple(x for x in choices if x <= c)):
                if rest and rest[0] <= c:
                    yield (c,) + rest

    def best_joint(l):
        """预算 BUDGET 内枚举 (k, 位宽多重集)，位宽按误差敏感度降序分配给路由 top-k 专家。"""
        ranked = sorted(range(E), key=lambda e: -route[l][e])
        best = None
        for k in range(1, E + 1):
            for ms in multisets(BUDGET, k, BIT_CHOICES):
                sel_e = ranked[:k]
                # 误差对位宽的敏感度：用 err(e,2)-err(e,8) 降序分配高位宽
                sens_order = sorted(sel_e, key=lambda e: -(err_tbl[l][e]['err'][2] - err_tbl[l][e]['err'][8]))
                sel = {e: b for e, b in zip(sens_order, ms)}
                pred = predict(l, sel)
                if best is None or pred < best[0]:
                    best = (pred, dict(sel), k, ms)
        return best

    joint_sel = {}
    for l in range(N_LAYERS_USED):
        pred, sel, k, ms = best_joint(l)
        joint_sel[l] = sel
        print(f"  layer{l}: 联合搜索 -> 专家数 k={k}, 位宽={sorted(ms, reverse=True)}, "
              f"预测误差={pred:.6f}", flush=True)

    # 基线配置
    def baseline_uniform(l):
        return {e: 4 for e in range(E)}

    def baseline_fixed_top(l):
        ranked = sorted(range(E), key=lambda e: -route[l][e])
        return {e: 8 for e in ranked[:4]}

    configs = {
        "uniform4-8experts": {l: baseline_uniform(l) for l in range(N_LAYERS_USED)},
        "fixed-top4-8bit": {l: baseline_fixed_top(l) for l in range(N_LAYERS_USED)},
        "joint(ours)": joint_sel,
    }

    # ---------- [5/6] 预测器校验：随机配置预测 vs 实测（MLP 子网络） ----------
    print("[5/6] 预测器校验：随机 20 个可行配置的预测 vs 实测 ...", flush=True)
    import random
    random.seed(1)

    def measure_mlp_err(l, sel):
        """真实执行配置：量化切片后在校准输入上测 MLP 输出相对误差。"""
        act = layers[l].mlp.act_fn
        g_w, u_w, d_w = saved[(l, 'gate')], saved[(l, 'up')], saved[(l, 'down')]
        g_q, u_q, d_q = g_w.clone(), u_w.clone(), d_w.clone()
        for e in range(E):
            rows, d_cols = parts[e]
            if e not in sel:
                # 跳过该专家：输出置零（expert skipping）
                g_q[rows, :] = 0.0
                u_q[rows, :] = 0.0
                d_q[:, d_cols] = 0.0
                continue
            b = sel[e]
            g_q[rows, :] = quantize_tensor_rtn(g_w[rows, :], b, GROUP, True, "mse")[0]
            u_q[rows, :] = quantize_tensor_rtn(u_w[rows, :], b, GROUP, True, "mse")[0]
            d_q[:, d_cols] = quantize_tensor_rtn(d_w[:, d_cols], b, GROUP, True, "mse")[0]
        x = calib[l]["x"]
        y_q = (act(x @ g_q.T) * (x @ u_q.T)) @ d_q.T
        y_fp = calib[l]["out"]
        return ((y_q - y_fp).norm() / y_fp.norm().clamp_min(1e-8)).item() ** 2

    def rand_config(l):
        k = random.randint(3, E)
        ranked = sorted(range(E), key=lambda e: -route[l][e])
        chosen = ranked[:k]
        bits = [random.choice(BIT_CHOICES) for _ in range(k)]
        scale = BUDGET / sum(bits)
        # 吸附到合法位宽集合（误差表仅覆盖 BIT_CHOICES）
        allowed = sorted(BIT_CHOICES)
        bits = [min(allowed, key=lambda a: abs(a - b * scale)) for b in bits]
        return {e: b for e, b in zip(chosen, bits)}

    def kendall_tau(xs, ys):
        n = len(xs)
        c, d = 0, 0
        for i in range(n):
            for j in range(i + 1, n):
                s = (xs[i] - xs[j]) * (ys[i] - ys[j])
                c += s > 0
                d += s < 0
        return (c - d) / max(c + d, 1)

    taus = []
    for l in range(N_LAYERS_USED):
        preds, meas = [], []
        for _ in range(20):
            sel = rand_config(l)
            preds.append(predict(l, sel))
            meas.append(measure_mlp_err(l, sel))
        tau = kendall_tau(preds, meas)
        taus.append(tau)
        print(f"  layer{l}: Kendall tau(预测, 实测) = {tau:.3f}", flush=True)

    # ---------- [6/6] 端到端：三种配置真实量化，评测困惑度 ----------
    print("[6/6] 端到端评估（假量化作用于模型权重，评测困惑度）...", flush=True)
    ppl_fp = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"  FP32 基线 PPL = {ppl_fp:.4f}", flush=True)

    rows = [["配置", "存储(bit/权重)", "预测误差(Σ层)", "实测MLP误差", "PPL"]]
    results = {"fp32_ppl": ppl_fp, "kendall_tau": taus}
    for name, sel_map in configs.items():
        for l, lyr in enumerate(layers):
            g_q = saved[(l, 'gate')].clone()
            u_q = saved[(l, 'up')].clone()
            d_q = saved[(l, 'down')].clone()
            for e in range(E):
                erows, d_cols = parts[e]
                if e not in sel_map[l]:
                    # 跳过专家：权重置零（输出置零），不占位预算
                    g_q[erows, :] = 0.0
                    u_q[erows, :] = 0.0
                    d_q[:, d_cols] = 0.0
                    continue
                b = sel_map[l][e]
                g_q[erows, :] = quantize_tensor_rtn(saved[(l, 'gate')][erows, :], b, GROUP, True, "mse")[0]
                u_q[erows, :] = quantize_tensor_rtn(saved[(l, 'up')][erows, :], b, GROUP, True, "mse")[0]
                d_q[:, d_cols] = quantize_tensor_rtn(saved[(l, 'down')][:, d_cols], b, GROUP, True, "mse")[0]
            lyr.mlp.gate_proj.weight.data.copy_(g_q)
            lyr.mlp.up_proj.weight.data.copy_(u_q)
            lyr.mlp.down_proj.weight.data.copy_(d_q)
        ppl = eval_perplexity(model, tok, EVAL_TEXTS)
        # 还原
        for l, lyr in enumerate(layers):
            lyr.mlp.gate_proj.weight.data.copy_(saved[(l, 'gate')])
            lyr.mlp.up_proj.weight.data.copy_(saved[(l, 'up')])
            lyr.mlp.down_proj.weight.data.copy_(saved[(l, 'down')])
        bits_used = sum(b for l in sel_map for b in sel_map[l].values()) / (N_LAYERS_USED * E)
        pred_sum = sum(predict(l, sel_map[l]) for l in range(N_LAYERS_USED))
        meas_sum = sum(measure_mlp_err(l, sel_map[l]) for l in range(N_LAYERS_USED))
        rows.append([name, f"{bits_used:.2f}", f"{pred_sum:.6f}", f"{meas_sum:.6f}", f"{ppl:.4f}"])
        results[name] = {"ppl": ppl, "bits": bits_used, "pred_err": pred_sum, "meas_err": meas_sum}
        print(f"  {name}: PPL={ppl:.4f}", flush=True)

    report("结果汇总（窗口论文 2612.31103 复现）", rows)
    print(f"\n总耗时 {time.time()-t0:.1f}s")
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1))
    print(f"结果已写入 {out}")


if __name__ == "__main__":
    main()
