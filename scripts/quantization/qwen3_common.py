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

运行环境说明：本机托管 Python 含 numpy，但无 torch/transformers；
--mode qwen 会真实尝试导入依赖并在不可用时返回阻塞原因。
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
        zeros = np.round(wmin / scale).clip(0, qmax)
        q = np.round(g / scale[:, None] - zeros[:, None]).clip(0, qmax)
        dq = (q + zeros[:, None]) * scale[:, None]
    dq = dq.reshape(wp.shape)
    if pad:
        dq = dq[..., :d]
    return dq, scale.reshape(-1), zeros.reshape(-1)


def quant_tensor_rtn(x, bits=8):
    """整张量对称 RTN（用于激活/KV 的逐 tensor 量化基件）。"""
    x = np.asarray(x, dtype=np.float64)
    qmax = 2 ** (bits - 1) - 1
    scale = max(np.abs(x).max() / max(qmax, 1), 1e-8)
    q = np.round(x / scale).clip(-qmax - 1, qmax)
    return q * scale, scale


# ---------------------------------------------------------------------------
# FP4 (E2M1) / NVFP4 风格
# ---------------------------------------------------------------------------

# E2M1 可表示值（含符号）：0, ±0.5, ±1, ±1.5, ±2, ±3, ±4, ±6
FP4_LEVELS = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0])


def fp4_quant_dequant(x, block=16):
    """NVFP4 风格：每 block 个元素共享一个 scale，E2M1 最近邻舍入。

    scale 取 block 内最大绝对值与 FP4 最大值 6 的比值（FP8 尺度近似）。
    """
    x = np.asarray(x, dtype=np.float64)
    shape = x.shape
    pad = (block - x.size % block) % block
    xf = np.pad(x.ravel(), (0, pad))
    g = xf.reshape(-1, block)
    scale = np.maximum(np.abs(g).max(axis=1) / FP4_LEVELS[-1], 1e-8)
    y = g / scale[:, None]
    sign = np.sign(y)
    mag = np.abs(y)
    # 最近邻 E2M1 舍入（0.25/0.75/1.25/... 为临界点）
    idx = np.abs(mag[..., None] - FP4_LEVELS).argmin(axis=-1)
    q = sign * FP4_LEVELS[idx]
    dq = q * scale[:, None]
    return dq.reshape(xf.shape)[: x.size].reshape(shape), scale


def fp4_two_limb(x, block=16):
    """two-limb FP4：primary FP4 + 对舍入残差再做一次 FP4（ZenMargin 思想）。

    返回 (primary_dq, residual_dq, residual_scale)。二者相加即完整重建。
    """
    x = np.asarray(x, dtype=np.float64)
    primary, ps = fp4_quant_dequant(x, block)
    residual_raw = x - primary
    residual, rs = fp4_quant_dequant(residual_raw, block)
    return primary, residual, rs


# ---------------------------------------------------------------------------
# Hadamard 变换（2 的幂维，用于异常值平滑）
# ---------------------------------------------------------------------------

def hadamard_matrix(n):
    """Sylvester 构造的 Hadamard 矩阵，n 必须为 2 的幂。"""
    if n & (n - 1):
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

    w: (d_in, d_out) 待量化权重（行=输入维，与 GPTQ 惯例一致）
    hessian: X^T X（d_in x d_in）校准数据二阶统计
    damp: 对角阻尼比例（CMPQ 复现中会被替换为 divergence 感知阻尼）
    返回量化反量化后的权重。
    """
    w = np.asarray(w, dtype=np.float64).copy()
    d_in, d_out = w.shape
    h = np.asarray(hessian, dtype=np.float64).copy()
    diag = np.diag(h).copy()
    diag[diag <= 0] = 1e-8
    h += np.eye(d_in) * (damp * diag.mean())
    hinv = np.linalg.inv(h)
    qmax = 2 ** bits - 1
    for j in range(d_in):
        col = w[j]
        wmin, wmax = col.min(), col.max()
        scale = max((wmax - wmin) / qmax, 1e-8)
        q = np.round(col / scale).clip(0, qmax)
        dq = q * scale
        err = (col - dq) / max(hinv[j, j], 1e-8)
        if j + 1 < d_in:
            w[j + 1 :, :] -= np.outer(hinv[j + 1 :, j], err)
        w[j] = dq
    return w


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
    q = softmax_np(np.asarray(q_logits, dtype=np.float64) + 1e-12)
    return float(np.mean(np.sum(p * np.log((p + 1e-12) / q), axis=-1)))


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
        mdl = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype="auto")
        import torch
        return True, {"model": mdl, "tokenizer": tok, "torch": torch}
    except Exception as e:
        return False, f"模型权重不可用：加载 {model_id} 失败（{type(e).__name__}: {e}）。可能是网络受限或未登录 HuggingFace。"
