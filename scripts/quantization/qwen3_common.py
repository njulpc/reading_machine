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
