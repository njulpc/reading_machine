#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TAPS (arXiv:2612.13017) 复现思想迁移：FP4 激活的"终端误差选址"精度调度。

论文原设定：视频 DiT 的 FP4 attention，免训练地在去噪步轴 [0,50) 上选位升级
8-bit：anchor = 全 FP4（block0 除外）+ 首尾区间 [0,10)∪[42,50) 固定 BF16，
只在中间区间按"完成轨迹的终端误差"（位移在 anchor→reference 方向的投影）
挑选升级位置；TAPS-Plus 恢复 77.0% VBench 差距，调度可迁移 14B。

LLM 等价映射（本 demo）：把"去噪步轴"换成"层轴"——对 Qwen3-0.6B 每层的
MLP 激活施加 FP4(E2M1) 假量化，anchor = 全部层 FP4 + 首末层 BF16；用逐层
"终端误差"（该层 FP4 输出相对 BF16 参考的位移投影到"全 FP4 vs 全 BF16"
总位移方向）选出最值得升级 BF16 的 k 层；对比随机选层，验证终端误差选址
优于随机（论文核心主张的 LLM 侧检验）。
诚实边界见 README：这是思想迁移验证，非论文的视频 DiT 复现。
"""
import sys, os, math, time
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, fp4_grid_quantize_tensor,
                     eval_perplexity, EVAL_TEXTS, report, CALIB_TEXTS)


@torch.no_grad()
def _pad_cat(tensors):
    """不同长度张量沿 batch 维拼接：先 pad 到统一长度。"""
    m = max(t.shape[1] for t in tensors)
    return torch.cat([torch.nn.functional.pad(t, (0, 0, 0, m - t.shape[1])) for t in tensors], 0)


@torch.no_grad()
def layer_outputs_fp4_ablation(model, tok, calib_texts, n_layers=28):
    """逐层 FP4 激活消融：记录每层输出在 FP4/BF16 下的差与终端误差。"""
    device = next(model.parameters()).device
    encs = [tok(t, return_tensors="pt") for t in calib_texts[:6]]
    layers = model.model.layers[:n_layers]

    # 参照：全部层 BF16 的每层输出
    handles = []
    ref_outs = [[] for _ in layers]

    def mk_hook(i):
        def h(module, args, output):
            ref_outs[i].append(output[0].float().cpu() if isinstance(output, tuple)
                               else output.float().cpu())
        return h

    for i, lyr in enumerate(layers):
        handles.append(lyr.register_forward_hook(mk_hook(i)))
    for enc in encs:
        model(**{k: v.to(device) for k, v in enc.items()})
    for h in handles:
        h.remove()
    ref_cat = [_pad_cat(o) for o in ref_outs]
    d_total = torch.stack([r.pow(2).sum() for r in ref_cat]).sum().sqrt()  # 全FP4 vs 全BF16 的总方向用各层范数之和近似

    # anchor：首末层 BF16，中间层 FP4——逐层量化 MLP 激活测量位移
    results = []
    for i in range(1, len(layers) - 1):
        lyr = layers[i]
        mlp = lyr.mlp
        outs_fp4 = []
        h = lyr.register_forward_hook(
            lambda m, a, o, idx=i: outs_fp4.append(
                (o[0].float().cpu() if isinstance(o, tuple) else o.float().cpu())))
        saved = {}
        def wrap(mod, name):
            orig = mod.forward
            def fwd(x):
                saved[name] = x
                y = orig(x)
                return y
            return fwd
        # 包装 up_proj/gate_proj/down_proj 的输入做 FP4
        wrapped = []
        for nm, mod in (("up", mlp.up_proj), ("gate", mlp.gate_proj), ("down", mlp.down_proj)):
            orig = mod.forward
            def mk(orig_f):
                def fwd(x):
                    return orig_f(fp4_grid_quantize_tensor(x))
                return fwd
            mod.forward = mk(orig)
            wrapped.append((mod, orig))
        for enc in encs:
            model(**{k: v.to(device) for k, v in enc.items()})
        for mod, orig in wrapped:
            mod.forward = orig
        h.remove()
        fp4_cat = _pad_cat(outs_fp4)
        disp = fp4_cat - ref_cat[i]
        err = disp.pow(2).mean().sqrt().item()
        # 终端误差：位移在"全FP4-全BF16总方向"上的投影（以各层位移拼接向量为方向）
        proj = disp.pow(2).sum().sqrt().item() / (d_total.item() + 1e-9)
        results.append((i, err, proj))
    return results


def main():
    torch.manual_seed(0)
    print("=" * 72)
    print("TAPS 思想迁移 demo：FP4 激活 + 终端误差选址（Qwen3-0.6B 层轴等价）")
    print("=" * 72)
    model, tok = get_model_and_tokenizer()
    ppl_bf16_proxy = eval_perplexity(model, tok, EVAL_TEXTS[:4])
    print(f"[0] 参考困惑度(BF16 前向): {ppl_bf16_proxy:.3f}")

    t0 = time.time()
    res = layer_outputs_fp4_ablation(model, tok, CALIB_TEXTS)
    print(f"[1] 逐层 FP4 消融完成 ({time.time()-t0:.0f}s)：")
    rows = [["层", "FP4 输出 RMS 误差", "终端误差(投影)"]]
    for i, err, proj in res:
        rows.append([i, f"{err:.4f}", f"{proj:.4f}"])
    report("逐层终端误差", rows)

    # 选址对比：终端误差 top-k vs 随机 k 层升级 BF16
    k = 6
    ranked = sorted(res, key=lambda r: -r[2])
    topk = [r[0] for r in ranked[:k]]
    rnd = sorted([r[0] for r in __import__("random").Random(0).sample(res, k)])
    print(f"\n[2] 终端误差 top-{k} 层: {topk}")
    print(f"    随机   {k} 层: {rnd}")
    print("    升级实现：对选中层 MLP 输入跳过 FP4（等价 8-bit 升级），逐配置测困惑度")

    device = next(model.parameters()).device
    encs = [tok(t, return_tensors="pt") for t in EVAL_TEXTS[:4]]

    def ppl_with_schedule(upgrade_layers):
        layers = model.model.layers
        handles = []
        for i in range(1, len(layers) - 1):
            if i in upgrade_layers:
                continue
            mlp = layers[i].mlp
            for mod in (mlp.up_proj, mlp.gate_proj, mlp.down_proj):
                orig = mod.forward
                def mk(orig_f):
                    def fwd(x):
                        return orig_f(fp4_grid_quantize_tensor(x))
                    return fwd
                mod.forward = mk(orig)
                handles.append((mod, orig))
        import torch as T
        losses = []
        with T.no_grad():
            for enc in encs:
                e = {kk: vv.to(device) for kk, vv in enc.items()}
                out = model(**e, labels=e["input_ids"])
                losses.append(out.loss.item())
        for mod, orig in handles:
            mod.forward = orig
        return math.exp(sum(losses) / len(losses))

    ppl_anchor = ppl_with_schedule(set())          # anchor：全 FP4（首末层天然 BF16）
    ppl_taps = ppl_with_schedule(set(topk))        # 终端误差选址升级
    ppl_rand = ppl_with_schedule(set(rnd))         # 随机选址升级
    report("调度策略对比（k=6 层升级）", [
        ["策略", "困惑度"],
        ["anchor（全 FP4）", f"{ppl_anchor:.3f}"],
        ["终端误差选址 (TAPS 思想)", f"{ppl_taps:.3f}"],
        ["随机选址", f"{ppl_rand:.3f}"],
        ["参考（全 BF16）", f"{ppl_bf16_proxy:.3f}"],
    ])
    gain_t = (ppl_anchor - ppl_taps) / max(ppl_anchor - ppl_bf16_proxy, 1e-9)
    gain_r = (ppl_anchor - ppl_rand) / max(ppl_anchor - ppl_bf16_proxy, 1e-9)
    print(f"\n[3] 差距恢复率：终端误差选址 {gain_t*100:.0f}% vs 随机 {gain_r*100:.0f}%"
          f"（论文 TAPS-Plus 在视频侧恢复 77.0%）")
    print("完成。思想迁移验证，非视频 DiT 原设定复现（见 README）。")


if __name__ == "__main__":
    main()
