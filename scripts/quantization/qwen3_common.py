#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Qwen3-0.6B 量化复现共享工具（纯 NumPy 实现）。

本模块为 scripts/quantization/ 下各论文复现 demo 提供公共算法基件：

- group-wise affine RTN 量化/反量化（2/3/4/8/16 bit，对称/非对称）
- FP4 (E2M1) 与 NVFP4 风格块共享 scale 编码/解码
- Hadamard 正交变换（2 的幂维）
- 截断 SVD 低秩补偿
- GPTQ 风格 Hessian 补偿量化（OBS/OBQ 思想的 NumPy 简化实现）
- softmax KL 代理指标与合成校准数据生成
- Qwen3-0.6B 真实模型加载入口（依赖缺失时如实报错，不伪造结果）

运行环境由实际导入决定；--mode qwen 加载真实权重，失败返回非零退出码。
真实模型诊断为CPU浮点模拟，不等于完整论文或打包量化部署。
"""
from __future__ import annotations

import math
import numpy as np

# ---------------------------------------------------------------------------
# 基础 RTN group-wise 量化
# ---------------------------------------------------------------------------

def quant_rtn_group(w, bits=4, group_size=64, sym=False):
    """沿最后一维按 group_size 分组的 affine RTN 量化。

    返回 (dequant 权重, scales, zeros)。与 GPTQ/AWQ 常用的 per-group
    int 量化一致：每个 group 独立求 scale/zero。
    """
    w = np.asarray(w, dtype=np.float64)
    if bits == 16:
        return w.copy(), np.ones(1), np.zeros(1)
    if bits < 2 or group_size < 1:
        raise ValueError("invalid bits/group size")
    shape = w.shape
    d = shape[-1]
    pad = (group_size - d % group_size) % group_size
    wp = np.pad(w, [(0, 0)] * (len(shape) - 1) + [(0, pad)])
    g = wp.reshape(-1, group_size)
    if sym:
        qmax = 2 ** (bits - 1) - 1
        scale = np.maximum(np.abs(g).max(axis=1) / max(qmax, 1), 1e-8)
        q = np.round(g / scale[:, None]).clip(-qmax - 1, qmax)
        dq = q * scale[:, None]
        zeros = np.zeros_like(scale)
    else:
        qmax = 2 ** bits - 1
        wmin = g.min(axis=1)
        wmax = g.max(axis=1)
        scale = np.maximum((wmax - wmin) / qmax, 1e-8)
        zeros = np.round(-wmin / scale)
        q = np.round(g / scale[:, None] + zeros[:, None]).clip(0, qmax)
        dq = (q - zeros[:, None]) * scale[:, None]
    dq = dq.reshape(wp.shape)
    if pad:
        dq = dq[..., :d]
    return dq, scale.reshape(-1), zeros.reshape(-1)


def quant_tensor_rtn(x, bits=8):
    """整张量对称 RTN（用于激活/KV 的逐 tensor 量化基件）。"""
    x = np.asarray(x, dtype=np.float64)
    if bits == 16:
        return x.copy(), 1.0
    qmax = 2 ** (bits - 1) - 1
    scale = max(np.abs(x).max() / max(qmax, 1), 1e-8)
    q = np.round(x / scale).clip(-qmax - 1, qmax)
    return q * scale, scale


# ---------------------------------------------------------------------------
# FP4 (E2M1) / NVFP4 风格
# ---------------------------------------------------------------------------

# E2M1 可表示值（含符号）：0, ±0.5, ±1, ±1.5, ±2, ±3, ±4, ±6
FP4_LEVELS = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0])


def fp4_quant_dequant(x, block=16, global_scale=None):
    """Numerical NVFP4: E2M1 + E4M3 block scales + FP32 global scale; no packed kernel."""
    x=np.asarray(x,dtype=np.float64)
    gscale=max(float(np.abs(x).max())/(6*448),1e-12) if global_scale is None else global_scale
    pad=(-x.size)%block; flat=np.pad(x.ravel(),(0,pad)); g=flat.reshape(-1,block)
    levels=np.unique(np.concatenate([np.arange(8)*2.**-9]+[
        (1+np.arange(8)/8)*2.**e for e in range(-6,9)]))
    levels=levels[levels<=448]
    raw=np.minimum(np.abs(g).max(1)/(6*gscale),448)
    ix=np.searchsorted(levels,raw).clip(1,len(levels)-1)
    ix-= (raw-levels[ix-1] <= levels[ix]-raw)
    scales=np.maximum(levels[ix]*gscale,1e-12)
    y=g/scales[:,None]
    idx=np.abs(np.abs(y)[...,None]-FP4_LEVELS).argmin(-1)
    dq=np.sign(y)*FP4_LEVELS[idx]*scales[:,None]
    return dq.ravel()[:x.size].reshape(x.shape),scales


def fp4_two_limb(x, block=16):
    """Eq.6: limbs share global FP32 scale, each has its own E4M3 block scales."""
    global_scale=max(float(np.abs(x).max())/(6*448),1e-12)
    primary,_=fp4_quant_dequant(x,block,global_scale)
    residual,rs=fp4_quant_dequant(x-primary,block,global_scale)
    return primary,residual,rs


# ---------------------------------------------------------------------------
# Hadamard 变换（2 的幂维，用于异常值平滑）
# ---------------------------------------------------------------------------

def hadamard_matrix(n):
    """Sylvester 构造的 Hadamard 矩阵，n 必须为 2 的幂。"""
    if n < 1 or n & (n - 1):
        raise ValueError("n must be power of 2")
    h = np.array([[1.0]])
    while h.shape[0] < n:
        h = np.block([[h, h], [h, -h]])
    return h


def apply_hadamard(x, n=None):
    """对最后一维做归一化 Hadamard 变换；维数非 2 的幂时按最大 2 幂分块。"""
    x = np.asarray(x, dtype=np.float64)
    d = x.shape[-1]
    k = n or (1 << int(math.floor(math.log2(max(d, 1)))))
    k = min(k, 1 << int(math.floor(math.log2(d))))
    tail = d % k
    h = hadamard_matrix(k) / math.sqrt(k)
    main = x[..., : d - tail].reshape(-1, k) @ h.T
    out = np.concatenate([main.reshape(x.shape[:-1] + (d - tail,)), x[..., d - tail :]], axis=-1)
    return out


# ---------------------------------------------------------------------------
# 低秩补偿
# ---------------------------------------------------------------------------

def svd_low_rank(w, rank):
    """截断 SVD：返回 (低秩近似, 残差)。"""
    w = np.asarray(w, dtype=np.float64)
    u, s, vt = np.linalg.svd(w, full_matrices=False)
    r = min(rank, len(s))
    lr = (u[:, :r] * s[:r]) @ vt[:r, :]
    return lr, w - lr


# ---------------------------------------------------------------------------
# GPTQ 风格 Hessian 补偿量化（OBS 简化实现，小规模可运行）
# ---------------------------------------------------------------------------

def gptq_lite(w, hessian, bits=4, group_size=64, damp=0.01):
    """GPTQ 的 OBS 补偿量化（按列量化、未量化列补偿）。

    w: (d_in, d_out) 待量化权重（行=输入维，内部转成GPTQ的输出行布局）
    hessian: X^T X（d_in x d_in）校准数据二阶统计
    damp: GPTQ数值稳定用对角阻尼；CMPQ先在调用处构造完整增强Hessian
    返回量化反量化后的权重。
    """
    w = np.asarray(w, dtype=np.float64).T.copy()  # [output,input]
    h = np.asarray(hessian, dtype=np.float64).copy()
    h = (h+h.T)/2
    h += np.eye(len(h)) * max(damp * np.diag(h).mean(), 1e-8)
    inv = np.linalg.inv(h)
    upper = np.linalg.cholesky((inv+inv.T)/2).T
    result = np.empty_like(w)
    qmax = 2**bits-1
    scales, zeros = [], []
    for start in range(0,w.shape[1],group_size):
        g=w[:,start:start+group_size]
        lo=np.minimum(g.min(1),0); hi=np.maximum(g.max(1),0)
        scale=np.maximum((hi-lo)/qmax,1e-8)
        scales.append(scale); zeros.append(np.round(-lo/scale))
    for start in range(0,w.shape[1],128):
        stop=min(start+128,w.shape[1]); errors=np.zeros((len(w),stop-start))
        for j in range(start,stop):
            scale,zero=scales[j//group_size],zeros[j//group_size]
            q=np.clip(np.round(w[:,j]/scale)+zero,0,qmax)
            dq=(q-zero)*scale
            err=(w[:,j]-dq)/upper[j,j]
            w[:,j:stop]-=err[:,None]*upper[j,j:stop]
            errors[:,j-start]=err; result[:,j]=dq
        w[:,stop:]-=errors@upper[start:stop,stop:]
    return result.T


def hessian_from_acts(x):
    """校准激活的 Hessian 代理：H = X^T X（GPTQ 标准定义）。"""
    x = np.asarray(x, dtype=np.float64)
    return x.T @ x / max(len(x), 1)


# ---------------------------------------------------------------------------
# 指标与合成数据
# ---------------------------------------------------------------------------

def softmax_np(z):
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def kl_proxy(ref_logits, q_logits):
    """参考输出与量化输出的平均 softmax KL 散度（SelfQuant 等用作搜索代理）。"""
    p = softmax_np(np.asarray(ref_logits, dtype=np.float64))
    q = softmax_np(np.asarray(q_logits, dtype=np.float64))
    return float(np.mean(np.sum(p * (np.log(np.maximum(p,1e-300)) - np.log(np.maximum(q,1e-300))), axis=-1)))


def rel_err(ref, approx):
    ref = np.asarray(ref, dtype=np.float64)
    approx = np.asarray(approx, dtype=np.float64)
    return float(np.linalg.norm(ref - approx) / max(np.linalg.norm(ref), 1e-12))


def make_outlier_weights(d_in=64, d_out=64, seed=0, outlier_channels=4, outlier_gain=8.0):
    """带异常通道的合成权重（模拟 LLM 权重分布）。"""
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((d_in, d_out)) * 0.05
    idx = rng.choice(d_out, size=min(outlier_channels, d_out), replace=False)
    w[:, idx] *= outlier_gain
    return w


def make_calib_acts(n=128, d_in=64, seed=0, outlier_channels=4, outlier_gain=8.0):
    """带异常通道的合成校准激活（模拟 LLM 激活分布）。"""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((n, d_in))
    idx = rng.choice(d_in, size=min(outlier_channels, d_in), replace=False)
    x[:, idx] *= outlier_gain
    return x


def mem_ratio_bits(bits_list, base_bits=16):
    """相对 base_bits 的内存占比估计（bit 预算线性近似）。"""
    return [b / base_bits for b in bits_list]


# ---------------------------------------------------------------------------
# Qwen3-0.6B 真实模型入口（缺依赖时如实报告阻塞）
# ---------------------------------------------------------------------------

def try_load_qwen(model_id="Qwen/Qwen3-0.6B"):
    """尝试加载 Qwen3-0.6B。返回 (ok, payload_or_reason)。

    ok=True 时 payload 为 dict(model=..., tokenizer=..., torch=...)；
    ok=False 时 payload 为真实失败原因字符串。绝不伪造模型输出。
    """
    import os
    model_id = os.environ.get("QWEN_MODEL_PATH", model_id)
    try:
        import torch  # noqa: F401
    except Exception as e:
        return False, f"依赖不可用：import torch 失败（{type(e).__name__}: {e}）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。"
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except Exception as e:
        return False, f"依赖不可用：import transformers 失败（{type(e).__name__}: {e}）。"
    try:
        tok = AutoTokenizer.from_pretrained(model_id)
        mdl = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype="float32")
        mdl.eval()
        torch.set_num_threads(4)
        return True, {"model": mdl, "tokenizer": tok, "torch": torch}
    except Exception as e:
        return False, f"模型权重不可用：加载 {model_id} 失败（{type(e).__name__}: {e}）。可能是网络受限或未登录 HuggingFace。"


def run_model_validation(paper_id, algorithm):
    """Real-model diagnostic port, explicitly NOT a complete paper reproduction.

    CPU FP32, two short prompts. Embedding and output head are untouched.
    Diagnostic exports contain dequantized float arrays, not packed checkpoints.
    """
    import json, os, time, sys
    from pathlib import Path
    started=time.perf_counter()
    ok,payload=try_load_qwen()
    if not ok:
        print('QWEN_BLOCKED:',payload)
        raise SystemExit(1)
    torch=payload['torch']; model=payload['model']; tok=payload['tokenizer']
    model.config._attn_implementation='eager'
    texts=['Solve 17 + 25 step by step.', 'Explain why the sky is blue.']
    batch=tok(texts,return_tensors='pt',padding=True)
    mask=batch['attention_mask'].bool()
    modules={n:m for n,m in model.named_modules() if isinstance(m,torch.nn.Linear) and n!='lm_head'}
    inputs={}; handles=[]
    def capture(name):
        def hook(module,args):
            inputs[name]=args[0].detach()[mask][:32].float().cpu().numpy().copy()
        return hook
    for n,m in modules.items(): handles.append(m.register_forward_pre_hook(capture(n)))
    try:
        with torch.no_grad(): ref=model(**batch,use_cache=False).logits.float().cpu()
    finally:
        for h in handles: h.remove()
    destination=Path(os.environ.get('QUANT_EXPORT_ROOT','/private/tmp/quant_review_20261202'))/paper_id
    destination.mkdir(parents=True,exist_ok=True)
    records=[]; activation_hooks=[]; cache_calls=[]; lowrank_hooks=[]
    if paper_id in ('2611.38968','2611.39144'):
        # Store-time interception after RoPE at the cache append, never projection weights.
        from transformers.cache_utils import DynamicCache
        class QuantCache(DynamicCache):
            def update(self,key_states,value_states,layer_idx,cache_kwargs=None):
                converted=[]
                for tensor in (key_states,value_states):
                    array=tensor.detach().float().cpu().numpy()
                    if paper_id=='2611.38968':
                        q=quant_rtn_group(array,4,128)[0]
                    else:
                        primary,residual,_=fp4_two_limb(array)
                        q=primary+residual
                    converted.append(torch.from_numpy(q).to(tensor))
                cache_calls.append(layer_idx)
                return super().update(*converted,layer_idx,cache_kwargs)
        cache=QuantCache(config=model.config)
        with torch.no_grad():
            out=model(**batch,past_key_values=cache,use_cache=True)
            logits=out.logits.float().cpu()
            prompt=tok(texts[0],return_tensors='pt')
            generation=model.generate(**prompt,past_key_values=QuantCache(config=model.config),max_new_tokens=4,do_sample=False)
        np.savez_compressed(destination/'cache_sample.npz',key=cache.layers[0].keys.float().numpy(),value=cache.layers[0].values.float().numpy())
        with np.load(destination/'cache_sample.npz') as saved:
            assert np.isfinite(saved['key']).all() and np.isfinite(saved['value']).all()
        scope='All 28 attention caches; weights unchanged. No recurrent state in Qwen; Zen uses all-refined limbs, no online gate/kernel.'
    else:
        # Global assignment is a deterministic baseline, not SelfQuant's model-written search.
        allocation=None
        if paper_id in ('2611.39003','2611.40586'):
            # Uniform baseline within the stated logical budget; per-layer search is exercised
            # by synthetic demos. Do not label this full architecture/self-programming search.
            allocation={n:4 for n in modules}
        for index,(name,module) in enumerate(modules.items()):
            w=module.weight.detach().float().cpu().numpy().T.copy()  # x@w convention
            x=inputs.pop(name)
            if paper_id=='2611.39190':
                current=[]
                def current_hook(mod,args): current.append(args[0].detach()[mask].float().numpy().copy())
                handle=module.register_forward_pre_hook(current_hook)
                with torch.no_grad(): model(**batch,use_cache=False)
                handle.remove()
                xq=current[0][:len(x)]
                wq=algorithm['gptq_div_damped'](w,[x,xq],bits=4,alpha=1.0)
            elif paper_id=='2611.39103':
                _,wq=algorithm['activation_weighted_compensation'](w,x,rank=8)
            elif paper_id=='2611.39201':
                scale,zero=algorithm['_group_params'](w,8,128)
                wq=algorithm['_nested_dequant'](w,4,128,scale,zero)
            elif paper_id=='2611.39696':
                wq,losses=algorithm['qat_self_distill'](w,x,iters=10,group=32)
            elif paper_id=='2611.40827':
                residual,total,_=algorithm['weighted_quant'](w,x,rank=4)
                low=total-residual
                residual=algorithm['two_stage_calibrate'](w-low,x,residual)
                wq=residual+low
                # Keep bypass on original activations: add (x-x4)@L after the
                # merged float projection. Store thin factors, not a dense extra W.
                rng=np.random.default_rng(0)
                left,_=np.linalg.qr(low@rng.normal(size=(low.shape[1],4)))
                right=left.T@low
                left_t=torch.from_numpy(left.astype(np.float32))
                right_t=torch.from_numpy(right.astype(np.float32))
                state={}
                def remember(mod,args,state=state): state['input']=args[0]
                def compensate(mod,args,out,state=state,left=left_t,right=right_t):
                    original=state.pop('input')
                    quantized=args[0]
                    return out+((original-quantized)@left)@right
                lowrank_hooks.append(module.register_forward_pre_hook(remember))
                lowrank_hooks.append(module.register_forward_hook(compensate))
            elif paper_id=='2611.39032':
                wq=fp4_quant_dequant(w.T)[0].T
            else:
                wq=quant_rtn_group(w.T,bits=allocation[name],group_size=64)[0].T
            if not np.isfinite(wq).all(): raise RuntimeError('nonfinite weights '+name)
            with torch.no_grad(): module.weight.copy_(torch.from_numpy(wq.T.copy()).to(module.weight))
            # Verify exported deployed float weights, never claim packed compression.
            deployed=module.weight.detach().cpu().numpy()
            path=destination/(name+'.npz')
            np.savez_compressed(path,weight=deployed)
            with np.load(path) as saved: np.testing.assert_array_equal(saved['weight'],deployed)
            records.append({'layer':name,'parameters':w.size,'tokens':len(x),'relative_weight_error':rel_err(w,wq)})
            if (index+1)%7==0: print(f'{paper_id}: {index+1}/{len(modules)} layers',file=sys.stderr,flush=True)
            if paper_id in ('2611.39032','2611.39201','2611.40827'):
                def activation_hook(mod,args):
                    t=args[0]
                    array=t.detach().float().numpy()
                    q=(quant_tensor_rtn(array,4)[0] if paper_id=='2611.39201' else fp4_quant_dequant(array)[0])
                    # STE retains gradients for diagnostic backward checks.
                    return (t+(torch.from_numpy(q).to(t)-t).detach(),)+args[1:]
                activation_hooks.append(module.register_forward_pre_hook(activation_hook))
        with torch.no_grad():
            logits=model(**batch,use_cache=False).logits.float().cpu()
            generation=model.generate(**tok(texts[0],return_tensors='pt'),max_new_tokens=4,do_sample=False)
        scope='196 decoder Linear numerical diagnostic port; not complete paper algorithm or packed inference.'
    if not torch.isfinite(logits).all(): raise RuntimeError('nonfinite logits')
    result={'paper':paper_id,'status':'passed_diagnostic_only','seconds':time.perf_counter()-started,
            'quantized_linear_layers':len(records),'quantized_parameters':sum(r['parameters'] for r in records),
            'cache_update_calls':len(cache_calls),'logits_relative_error':rel_err(ref.numpy(),logits.numpy()),
            'generated_ids':generation[0].tolist(),'scope':scope,'layers':records,
            'export_directory':str(destination),'real_Qwen_full_paper_reproduction':False}
    (destination/'validation.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({k:v for k,v in result.items() if k!='layers'},indent=2,allow_nan=False))
    for h in activation_hooks+lowrank_hooks: h.remove()
    return result

# ---------------------------------------------------------------------------
# 2026-12-03 新增：今日 10 篇量化论文复现的算法基件与通用验证入口
# ---------------------------------------------------------------------------

def channel_offset(x):
    """SealKV 的 per-channel 共享偏移（邻近 token 共享的中位通道偏移）。

    论文观察：邻近 token 共享一个 per-channel offset，旋转无法去除；
    减去后显著平坦化，且可迁移到其他量化器。这里用 channel-wise median
    作为偏移估计（与论文 BMS 的均值/中位思想一致）。
    """
    x = np.asarray(x, dtype=np.float64)
    return np.median(x, axis=0)


def subtract_offset_quant(x, bits=4, group_size=64, rotate=True):
    """偏移减法 + （可选）Hadamard 旋转 + RTN 量化，返回反量化结果。"""
    off = channel_offset(x)
    y = np.asarray(x, dtype=np.float64) - off[None, :]
    if rotate:
        y = apply_hadamard(y)
    dq, _, _ = quant_rtn_group(y, bits, group_size)
    if rotate:
        dq = apply_hadamard(dq)  # 归一化变换自逆（h/√k 对称正交）
    return dq + off[None, :]


def ternary_quant(w, block=32, learn_scale=True, iters=30):
    """TriSpark 风格三值量化：{-1,0,+1} × 块级可学习缩放。

    learn_scale=True 时用梯度下降拟合每块 scale（对应论文 block-wise
    learnable scaling），否则用均值绝对值作固定 scale。返回反量化权重。
    """
    w = np.asarray(w, dtype=np.float64)
    d = w.shape[-1]
    pad = (block - d % block) % block
    wp = np.pad(w, [(0, 0)] * (len(w.shape) - 1) + [(0, pad)])
    g = wp.reshape(-1, block)
    if learn_scale:
        # 拟合 alpha 使 ||g - alpha*sign(g)||^2 最小：闭式解 alpha=|g|.mean()
        alpha = np.abs(g).mean(axis=1)
        # 少量迭代微调（论文用可学习缩放提升精度 +0.46%）
        for _ in range(iters):
            q = np.sign(g) * alpha[:, None]
            grad = (q - g) * np.sign(g)
            alpha -= 0.1 * grad.mean(axis=1)
            alpha = np.maximum(alpha, 1e-6)
    else:
        alpha = np.abs(g).mean(axis=1)
    q = np.sign(g) * alpha[:, None]
    dq = q.reshape(wp.shape)
    if pad:
        dq = dq[..., :d]
    return dq.reshape(w.shape)


def mask_8_to_16(w, block=16, keep=8):
    """RIA 风格 8:16 半结构化稀疏：每 16 列保留幅度最大的 8 列。"""
    w = np.asarray(w, dtype=np.float64)
    out = np.zeros_like(w)
    d = w.shape[-1]
    n_full = d // block
    for i in range(n_full):
        seg = w[..., i * block:(i + 1) * block]
        idx = np.argpartition(np.abs(seg), -keep, axis=-1)[..., -keep:]
        mask = np.zeros_like(seg, dtype=bool)
        np.put_along_axis(mask, idx, True, axis=-1)
        out[..., i * block:(i + 1) * block] = np.where(mask, seg, 0.0)
    if d % block:
        out[..., n_full * block:] = w[..., n_full * block:]
    return out


def greedy_sign_pattern(x_pool, flat_target=True):
    """GHA：从校准代表激活贪心构建符号-置换预处理器。

    论文三要素：池化代表激活 + 平坦目标贪心搜索 + 固定目标后解析对齐。
    简化实现：以 pooled median 方向为锚，贪心选择符号使 |Hadamard 变换后|
    分布最平坦（最小化变换后 max/median 比）。非 2 幂维与 apply_hadamard
    一致地使用最大 2 幂分块并保留尾块；翻转坐标用 O(d) 增量更新，避免
    在 Qwen 的 2048/3072 维激活上反复做完整矩阵乘法。返回符号向量。
    """
    x = np.asarray(x_pool, dtype=np.float64)
    d = x.shape[-1]
    if d < 1:
        raise ValueError("GHA input dimension must be positive")
    k = 1 << int(math.floor(math.log2(d)))
    tail = d % k
    H = np.zeros((d, d), dtype=np.float64)
    h = hadamard_matrix(k) / math.sqrt(k)
    for off in range(0, d - tail, k):
        H[off:off + k, off:off + k] = h
    if tail:
        H[d - tail:, d - tail:] = np.eye(tail)
    sign = np.ones(d)
    # Qwen hook 输入为 [batch, sequence, channels]；所有前导维都是校准样本，
    # 必须池化成单个 channel 锚点，不能把 batch 维误当作特征维。
    anchor = np.median(x.reshape(-1, d), axis=0)
    transformed = anchor @ H
    best_score = np.abs(transformed).max() / (np.median(np.abs(transformed)) + 1e-12)
    order = np.argsort(-np.abs(anchor))
    for idx in order:
        flipped = transformed - 2.0 * anchor[idx] * sign[idx] * H[idx]
        score = np.abs(flipped).max() / (np.median(np.abs(flipped)) + 1e-12)
        if score < best_score:
            sign[idx] *= -1.0
            transformed = flipped
            best_score = score
    return sign, best_score


def gha_quant(x, bits=4, group_size=64, sign=None):
    """GHA 预处理 + Hadamard + RTN 量化（KV/hidden states 路径）。"""
    x = np.asarray(x, dtype=np.float64)
    if sign is None:
        sign, _ = greedy_sign_pattern(x)
    y = x * sign[None, :]
    y = apply_hadamard(y)
    dq, _, _ = quant_rtn_group(y, bits, group_size)
    dq = apply_hadamard(dq)  # 归一化变换自逆
    return dq / sign[None, :], sign


def gptq_kl_weighted(w, x, kl_weights, bits=3, group_size=64, damp=0.01):
    """QWER：按 token 级 KL 分歧加权的 GPTQ Hessian（H=Σ kl_i x_i x_i^T）。

    论文：用量化/全精度模型在推理轨迹上的 token KL 作为 Hessian 权重；
    单次 retry 纯 KL 加权使 holdout KL 降 6.7%/7.3%。这里逐 token 加权
    构建 Hessian（真正区分 token 贡献），再调用 gptq_lite。
    """
    w = np.asarray(w, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    kl = np.asarray(kl_weights, dtype=np.float64)
    kl = kl / (kl.sum() + 1e-12) * len(kl)  # 归一到均值 1
    xw = x * np.sqrt(np.maximum(kl, 1e-12))[:, None]
    hw = xw.T @ xw / max(len(x), 1)
    return gptq_lite(w, hw, bits=bits, group_size=group_size, damp=damp)


def rfs_grad(v, M=2, kmax=8):
    """RFS（Rotated Fourier Surrogate）梯度：截断 Fourier 级数的量化器梯度。

    论文用截断 Fourier 级数替代 STE 的阶跃梯度：round(x) 的梯度近似为
    sum_{m=1..M} sin(2π m x)/(π m) 的导数项之和。返回 d(round)/dx 的代理。
    """
    g = np.ones_like(v) * 0.0
    for m in range(1, kmax + 1):
        if m <= M:
            g += np.cos(2 * np.pi * m * v) * 2.0
    return np.clip(1.0 + g / (2 * kmax), 0.0, 2.0)


def lsq_scales_rfs(w, bits=4, group=32, iters=25, M=2, use_rfs=True, lr=0.05):
    """LSQ 风格 per-group scale 学习；use_rfs 选择 RFS 梯度或 STE 梯度。

    返回 (dequant 权重, scales, 最终重建误差)。梯度路径：
    STE: d q/d w ≈ clip 区间外为 0；RFS: 截断 Fourier 代理梯度。
    """
    w = np.asarray(w, dtype=np.float64)
    d = w.shape[-1]
    pad = (group - d % group) % group
    wp = np.pad(w, [(0, 0)] * (len(w.shape) - 1) + [(0, pad)])
    g = wp.reshape(-1, group)
    qmax = 2 ** (bits - 1) - 1
    s = np.abs(g).max(axis=1) / max(qmax, 1) + 1e-8
    for _ in range(iters):
        v = g / s[:, None]
        q = np.round(np.clip(v, -qmax - 1, qmax))
        dq = q * s[:, None]
        err = dq - g
        inside = ((v > -qmax - 1) & (v < qmax)).astype(np.float64)
        gg = rfs_grad(v, M=M) * inside if use_rfs else inside  # 区间外梯度为 0
        ds = (err * (q - v * gg)).mean(axis=1)
        s -= lr * ds
        s = np.maximum(s, 1e-6)
    dq = np.round(np.clip(g / s[:, None], -qmax - 1, qmax)) * s[:, None]
    dqw = dq.reshape(wp.shape)[..., :d].reshape(w.shape) if pad else dq.reshape(w.shape)
    return dqw, s, rel_err(w, dqw)


def fit_mean_correction(x_fp, x_q):
    """SCORE 的位宽条件流匹配校正的轻量实现：最小二乘平均校正向量。

    论文用 flow matching 学 bitwidth-conditioned 校正场；这里用
    mean drift 向量（量化表示→全精度表示的平均输运方向）作为一阶近似。
    """
    drift = (np.asarray(x_fp) - np.asarray(x_q)).mean(axis=0)
    return drift


def layer_bit_allocation(err_curve, budget_bits=4.0, choices=(2, 3, 4, 6, 8)):
    """按测量敏感度在平均预算约束下做逐层位宽分配（SCORE/Scaling-Law 共用）。

    err_curve: {name: {bits: rel_err}}。贪心：从最低位起步，按边际误差
    减少最大者升位，直到平均位宽达到预算。返回 {name: bits}。
    """
    names = list(err_curve)
    alloc = {n: choices[0] for n in names}
    def avg():
        return sum(alloc.values()) / len(alloc)
    while avg() < budget_bits:
        best_gain, best_name = -1e9, None
        for n in names:
            cur = alloc[n]
            higher = [b for b in choices if b > cur]
            if not higher:
                continue
            nxt = min(higher)
            gain = err_curve[n].get(cur, 0.0) - err_curve[n].get(nxt, 0.0)
            if gain > best_gain:
                best_gain, best_name = gain, n
        if best_name is None:
            break
        alloc[best_name] = min(b for b in choices if b > alloc[best_name])
        if avg() > budget_bits + 1.0:
            break
    return alloc


def run_generic_validation(paper_id, quantize_weight=None, activation_quant=None,
                           allocation=None, correction_fit=None, cache_quant=None,
                           bits=4, scope=""):
    """通用真实 Qwen3-0.6B 数值诊断入口（2026-12-03 十篇量化论文用）。

    - quantize_weight(w, x, name)：逐层权重变换（x 为该层捕获激活）
    - activation_quant(array)：激活量化（经 forward pre-hook STE 注入）
    - allocation：{name: bits} 逐层位宽（quantize_weight 缺省时生效）
    - correction_fit(x_fp, x_q)：返回校正向量，经 forward hook 注入输出端
    - cache_quant(array)：KV cache 写入量化（SealKV 路径）
    CPU FP32、两条短 prompt、embedding/lm_head 不动；诊断导出为浮点数组，
    不是打包 checkpoint，也不声称完整论文复现或实测压缩加速。
    """
    import json, os, time, sys
    from pathlib import Path
    started = time.perf_counter()
    ok, payload = try_load_qwen()
    if not ok:
        print('QWEN_BLOCKED:', payload)
        raise SystemExit(1)
    torch = payload['torch']; model = payload['model']; tok = payload['tokenizer']
    model.config._attn_implementation = 'eager'
    texts = ['Solve 17 + 25 step by step.', 'Explain why the sky is blue.']
    batch = tok(texts, return_tensors='pt', padding=True)
    mask = batch['attention_mask'].bool()
    modules = {n: m for n, m in model.named_modules() if isinstance(m, torch.nn.Linear) and n != 'lm_head'}
    inputs = {}; handles = []
    def capture(name):
        def hook(module, args):
            inputs[name] = args[0].detach()[mask][:32].float().cpu().numpy().copy()
        return hook
    for n, m in modules.items():
        handles.append(m.register_forward_pre_hook(capture(n)))
    try:
        with torch.no_grad():
            ref = model(**batch, use_cache=False).logits.float().cpu()
    finally:
        for h in handles:
            h.remove()
    destination = Path(os.environ.get('QUANT_EXPORT_ROOT', '/private/tmp/quant_review_20261203')) / paper_id
    destination.mkdir(parents=True, exist_ok=True)
    records = []; hooks = []
    if cache_quant is not None:
        from transformers.cache_utils import DynamicCache
        class QuantCache(DynamicCache):
            def update(self, key_states, value_states, layer_idx, cache_kwargs=None):
                conv = []
                for t in (key_states, value_states):
                    a = t.detach().float().cpu().numpy()
                    conv.append(torch.from_numpy(cache_quant(a)).to(t))
                records.append({'cache_layer': layer_idx})
                return super().update(*conv, layer_idx, cache_kwargs)
        cache = QuantCache(config=model.config)
        with torch.no_grad():
            logits = model(**batch, past_key_values=cache, use_cache=True).logits.float().cpu()
            generation = model.generate(**tok(texts[0], return_tensors='pt'),
                                        past_key_values=QuantCache(config=model.config),
                                        max_new_tokens=4, do_sample=False)
        np.savez_compressed(destination / 'cache_sample.npz',
                            key=cache.layers[0].keys.float().numpy(),
                            value=cache.layers[0].values.float().numpy())
        with np.load(destination / 'cache_sample.npz') as saved:
            assert np.isfinite(saved['key']).all() and np.isfinite(saved['value']).all()
        quant_scope = f"KV cache interception on all {len(model.layers) if hasattr(model,'layers') else 28} layers via {paper_id} cache_quant; weights unchanged."
    else:
        for index, (name, module) in enumerate(modules.items()):
            w = module.weight.detach().float().cpu().numpy().T.copy()
            x = inputs.pop(name)
            if quantize_weight is not None:
                wq = quantize_weight(w, x, name)
            elif allocation is not None:
                wq = quant_rtn_group(w.T, bits=allocation.get(name, bits), group_size=64)[0].T
            else:
                wq = quant_rtn_group(w.T, bits=bits, group_size=64)[0].T
            if not np.isfinite(wq).all():
                raise RuntimeError('nonfinite weights ' + name)
            correction = None
            if correction_fit is not None:
                # SCORE 的漂移定义在输出语义空间：分别计算校准输入经过
                # FP/量化权重与激活的输出，再拟合 output_dim 向量。不能在
                # input_dim 上拟合，否则 K/V 等非方形投影会发生维度错误。
                xa = activation_quant(x) if activation_quant else quant_tensor_rtn(x, 4)[0]
                correction = correction_fit(x @ w, xa @ wq)
                correction = np.asarray(correction, dtype=np.float64)
                if correction.shape != (w.shape[1],) or not np.isfinite(correction).all():
                    raise RuntimeError('invalid output correction ' + name)
            with torch.no_grad():
                module.weight.copy_(torch.from_numpy(wq.T.copy()).to(module.weight))
            deployed = module.weight.detach().cpu().numpy()
            path = destination / (name + '.npz')
            np.savez_compressed(path, weight=deployed)
            with np.load(path) as saved:
                np.testing.assert_array_equal(saved['weight'], deployed)
            records.append({'layer': name, 'parameters': int(w.size), 'tokens': int(len(x)),
                            'relative_weight_error': rel_err(w, wq)})
            if (index + 1) % 7 == 0:
                print(f'{paper_id}: {index+1}/{len(modules)} layers', file=sys.stderr, flush=True)
            if activation_quant is not None:
                def activation_hook(mod, args, _aq=activation_quant):
                    t = args[0]
                    q = _aq(t.detach().float().numpy())
                    return (t + (torch.from_numpy(q).to(t) - t).detach(),) + args[1:]
                hooks.append(module.register_forward_pre_hook(activation_hook))
            if correction is not None:
                def corr_hook(mod, args, out, _drift=correction):
                    return out + torch.from_numpy(_drift.astype(np.float32)).to(out)
                hooks.append(module.register_forward_hook(corr_hook))
        with torch.no_grad():
            logits = model(**batch, use_cache=False).logits.float().cpu()
            generation = model.generate(**tok(texts[0], return_tensors='pt'), max_new_tokens=4, do_sample=False)
        quant_scope = scope or '196 decoder Linear numerical diagnostic port.'
    if not torch.isfinite(logits).all():
        raise RuntimeError('nonfinite logits')
    result = {'paper': paper_id, 'status': 'passed_diagnostic_only',
              'seconds': time.perf_counter() - started,
              'quantized_linear_layers': len(records) if cache_quant is None else 0,
              'quantized_parameters': sum(r.get('parameters', 0) for r in records),
              'cache_update_calls': len(records) if cache_quant is not None else 0,
              'logits_relative_error': rel_err(ref.numpy(), logits.numpy()),
              'generated_ids': generation[0].tolist(), 'scope': quant_scope,
              'layers': records if cache_quant is None else [],
              'export_directory': str(destination),
              'real_Qwen_full_paper_reproduction': False}
    (destination / 'validation.json').write_text(json.dumps(result, indent=2, allow_nan=False))
    print(json.dumps({k: v for k, v in result.items() if k != 'layers'}, indent=2, allow_nan=False))
    for h in hooks:
        h.remove()
    return result
