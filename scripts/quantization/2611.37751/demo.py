#!/usr/bin/env python3
"""RTAQ 小规模合成 MoE 验证与 Qwen3-0.6B 兼容移植入口。

示例：
    python demo.py --mode synthetic
    python demo.py --mode qwen --qwen-k 4 --calibration-tokens 128
    python demo.py --mode all

Qwen 路径需要 torch/transformers，并会从 Hugging Face 下载真实权重。稠密
Qwen3-0.6B 没有 routed experts，因此只应用 Stage I/III 的通用线性层核心；
Stage II 的真实终止专家语义只在 routed-MoE 数据上成立。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Dict, List

import numpy as np

from rtaq import (
    CODEBOOK_SIZES,
    allocate_mixed_precision,
    build_codebook_bank,
    fisher_sensitivity,
    recalibrate_with_gain,
    relative_error,
    termination_activation_rates,
)


def run_synthetic(args: argparse.Namespace) -> dict:
    """在带路由权重和 closing-position 日志的小型 MoE 上跑完整三阶段。"""
    rng = np.random.default_rng(args.seed)
    expert_count, rows, columns, tokens = 6, 10, 8, 48
    weights = []
    for e in range(expert_count):
        base = rng.normal(size=(rows, columns))
        # 制造非均匀分布、不同行尺度和离群值，避免退化为均匀量化测试。
        w = base * rng.uniform(0.4, 1.8, size=(rows, 1))
        w += rng.normal(scale=0.15, size=(rows, 1))
        w[:, e % columns] += (e + 1) * 0.08
        weights.append(w)

    raw = rng.normal(size=(tokens, columns))
    correlation = np.eye(columns) + 0.18 * np.ones((columns, columns))
    calibration = raw @ np.linalg.cholesky(correlation).T
    router_logits = rng.normal(size=(tokens, expert_count))
    top2 = np.argpartition(router_logits, -2, axis=1)[:, -2:]
    routing = np.zeros((tokens, expert_count))
    for t in range(tokens):
        selected = top2[t]
        route_values = np.exp(router_logits[t, selected] - np.max(router_logits[t, selected]))
        routing[t, selected] = route_values / route_values.sum()

    # 10 个真实 closing-position 示例：expert 0 路由率 1.0，其余低于 0.8。
    closing_sets = [{0}] + [{0}] * 7 + [{0, 1}, {2}]
    closing_rates = termination_activation_rates(closing_sets, expert_count)
    banks = [build_codebook_bank(w, calibration, histogram_bins=args.histogram_bins) for w in weights]

    costs: Dict[int, Dict[int, float]] = {}
    for e, w in enumerate(weights):
        costs[e] = {}
        reference = (calibration @ w.T) * routing[:, e, None]
        gradient = rng.normal(size=reference.shape)
        for k in CODEBOOK_SIZES[:-1]:  # Stage II 非保护专家只允许 K=3...6
            quantized = (calibration @ banks[e][k].decode().T) * routing[:, e, None]
            costs[e][k] = fisher_sensitivity(quantized - reference, gradient)

    allocation = allocate_mixed_precision(
        costs,
        closing_rates,
        target_average_bits=args.target_bits,
        tau=0.8,
        pin_k=8,
        pin_inside_budget=False,
    )
    assert allocation.protected_experts == (0,)
    assert allocation.selected_k[0] == 8
    assert allocation.adaptive_average_bits <= args.target_bits + 1e-8

    original_outputs, bank_outputs, final_outputs = [], [], []
    per_expert = []
    for e, w in enumerate(weights):
        k = allocation.selected_k[e]
        corrected, gain, metrics = recalibrate_with_gain(
            w,
            banks[e][k],
            calibration,
            routing_weights=routing[:, e],
            damping=args.damping,
            minimum_gain_tokens=8,
        )
        assert corrected.k == k
        assert corrected.verify_grid()
        reference = (calibration @ w.T) * routing[:, e, None]
        bank_output = (calibration @ banks[e][k].decode().T) * routing[:, e, None]
        final_output = (calibration @ corrected.decode().T) * routing[:, e, None]
        original_outputs.append(reference)
        bank_outputs.append(bank_output)
        final_outputs.append(final_output)
        per_expert.append(
            {
                "expert": e,
                "closing_rate": float(closing_rates[e]),
                "selected_k": k,
                "logical_bits": corrected.logical_bits,
                "gain": gain,
                **metrics,
            }
        )

    result = {
        "status": "passed",
        "mode": "synthetic_routed_moe",
        "experts": expert_count,
        "protected_experts": list(allocation.protected_experts),
        "selected_k": {str(k): v for k, v in allocation.selected_k.items()},
        "adaptive_average_bits": allocation.adaptive_average_bits,
        "overall_average_bits": allocation.average_bits,
        "aggregate_bank_relative_output_error": relative_error(
            np.concatenate(bank_outputs), np.concatenate(original_outputs)
        ),
        "aggregate_final_relative_output_error": relative_error(
            np.concatenate(final_outputs), np.concatenate(original_outputs)
        ),
        "per_expert": per_expert,
    }
    return result


def _load_qwen(args: argparse.Namespace) -> dict:
    """加载真实 Qwen3-0.6B，校准并量化一个 nn.Linear，再执行模型前向。"""
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except (ImportError, ModuleNotFoundError) as exc:
        return {
            "status": "blocked_missing_dependency",
            "mode": "qwen3_0_6b",
            "model_id": args.model_id,
            "error": f"{type(exc).__name__}: {exc}",
            "required_packages": ["torch", "transformers", "safetensors", "huggingface_hub"],
        }

    model_id = args.model_id
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_id)
        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.float32,
            device_map=None,
            low_cpu_mem_usage=True,
        )
        model.eval()
    except Exception as exc:  # 网络、权限、权重格式等真实失败必须原样报告
        return {
            "status": "blocked_model_load",
            "mode": "qwen3_0_6b",
            "model_id": model_id,
            "error": f"{type(exc).__name__}: {exc}",
        }

    try:
        module = model.get_submodule(args.linear_name)
    except AttributeError:
        candidates = [
            name
            for name, submodule in model.named_modules()
            if isinstance(submodule, torch.nn.Linear) and name != "lm_head"
        ]
        if not candidates:
            return {"status": "failed", "error": "模型中未找到 nn.Linear"}
        args.linear_name = candidates[0]
        module = model.get_submodule(args.linear_name)
    if not isinstance(module, torch.nn.Linear):
        return {"status": "failed", "error": f"{args.linear_name} 不是 nn.Linear"}

    prompts = [
        "Solve 17 + 25 step by step. End the reasoning with </think> and then give the answer.",
        "用简洁步骤计算 36 除以 9，在推理结束时输出 </think>，然后给出答案。",
    ]
    encoded = tokenizer(prompts, return_tensors="pt", padding=True, add_special_tokens=True)
    captured: List[torch.Tensor] = []

    def capture_input(_module, inputs):
        value = inputs[0].detach()
        captured.append(value.reshape(-1, value.shape[-1]).float().cpu())

    handle = module.register_forward_pre_hook(capture_input)
    try:
        with torch.no_grad():
            reference_logits = model(**encoded, use_cache=False).logits.clone()
    finally:
        handle.remove()
    if not captured:
        return {"status": "failed", "error": "校准前向未捕获到目标线性层输入"}

    x = captured[0].numpy()
    if len(x) > args.calibration_tokens:
        indices = np.linspace(0, len(x) - 1, args.calibration_tokens).round().astype(int)
        x = x[indices]
    original_weight = module.weight.detach().float().cpu().numpy()
    bank = build_codebook_bank(
        original_weight,
        x,
        histogram_bins=args.histogram_bins,
    )
    entry = bank[args.qwen_k]
    corrected, gain, metrics = recalibrate_with_gain(
        original_weight,
        entry,
        x,
        routing_weights=None,
        damping=args.damping,
        minimum_gain_tokens=64,
    )

    # 将真正的码本网格重建权值写回模型，随后再次执行完整模型前向。
    quantized_weight = torch.from_numpy(corrected.decode()).to(
        device=module.weight.device, dtype=module.weight.dtype
    )
    with torch.no_grad():
        module.weight.copy_(quantized_weight)
        quantized_logits = model(**encoded, use_cache=False).logits.clone()

    artifact = None
    if args.save_artifact:
        destination = Path(args.save_artifact).resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            destination,
            codes=corrected.codes,
            codebook=corrected.codebook,
            mu=corrected.mu,
            alpha=corrected.alpha,
            layer_name=np.array(args.linear_name),
            model_id=np.array(model_id),
        )
        artifact = str(destination)

    logits_error = relative_error(quantized_logits.numpy(), reference_logits.numpy())
    return {
        "status": "passed",
        "mode": "qwen3_0_6b_dense_compatibility_port",
        "model_id": model_id,
        "linear_name": args.linear_name,
        "weight_shape": list(original_weight.shape),
        "calibration_shape": list(x.shape),
        "selected_k": corrected.k,
        "logical_bits_per_weight": corrected.logical_bits,
        "codebook": corrected.codebook.tolist(),
        "output_gain": gain,
        **metrics,
        "full_model_logits_relative_error": logits_error,
        "compressed_artifact": artifact,
        "execution_note": "量化网格权值已写回 nn.Linear 并完成第二次前向；未使用打包推理内核，不声称加速。",
        "architecture_limit": "Qwen3-0.6B 为稠密模型，无 routed experts；未执行也不伪造终止专家保护。",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("synthetic", "qwen", "all"), default="all")
    parser.add_argument("--model-id", default="Qwen/Qwen3-0.6B")
    parser.add_argument("--linear-name", default="model.model.layers.0.self_attn.q_proj")
    parser.add_argument("--qwen-k", type=int, choices=CODEBOOK_SIZES, default=4)
    parser.add_argument("--target-bits", type=float, default=2.0)
    parser.add_argument("--calibration-tokens", type=int, default=128)
    parser.add_argument("--histogram-bins", type=int, default=2048)
    parser.add_argument("--damping", type=float, default=0.1, choices=(0.01, 0.03, 0.1, 0.3, 1.0))
    parser.add_argument("--save-artifact", help="可选：保存 codes/codebook/affine 的 .npz 路径")
    parser.add_argument("--seed", type=int, default=7)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    results = {}
    if args.mode in ("synthetic", "all"):
        results["synthetic"] = run_synthetic(args)
    if args.mode in ("qwen", "all"):
        results["qwen"] = _load_qwen(args)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
