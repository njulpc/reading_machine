"""RTAQ (arXiv:2611.37751) 的可运行 NumPy 实现。

核心对象采用论文的行仿射非均匀码本表示：
    W_hat[i, j] = mu[i] + alpha[i] * codebook[codes[i, j]]

包含 Stage I 的 2048-bin 激活加权直方图与精确一维 DP、Stage II 的终止专家
保护及 Lagrangian 多选背包、Stage III 的固定码本 GPTQ/OBS、仿射重拟合和
标量输出增益。MoE 路由/终止保护必须在真实 routed experts 上使用；对普通
nn.Linear 只能复用通用量化核心，不能复现 MoE 终止专家现象。
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict, Iterable, Mapping, Optional, Sequence, Tuple

import numpy as np


CODEBOOK_SIZES = tuple(range(3, 9))
ADAPTIVE_SIZES = tuple(range(3, 7))
DAMPING_GRID = (0.01, 0.03, 0.1, 0.3, 1.0)


def _as_float_matrix(weight: np.ndarray) -> np.ndarray:
    w = np.asarray(weight, dtype=np.float64)
    if w.ndim != 2:
        raise ValueError(f"weight 必须是二维矩阵，收到 shape={w.shape}")
    if not np.all(np.isfinite(w)):
        raise ValueError("weight 含 NaN 或 Inf")
    return w


def round_bf16(values: np.ndarray) -> np.ndarray:
    """用 float32 位运算模拟 round-to-nearest-even BF16 存储。"""
    x = np.asarray(values, dtype=np.float32)
    bits = x.view(np.uint32).astype(np.uint64)
    bias = np.uint64(0x7FFF) + ((bits >> 16) & np.uint64(1))
    rounded = ((bits + bias) & np.uint64(0xFFFFFFFFFFFF0000)).astype(np.uint32)
    return rounded.view(np.float32).astype(np.float64)


@dataclass
class QuantizedMatrix:
    """固定非均匀码本上的压缩矩阵；codes 从 0 到 K-1。"""

    codes: np.ndarray
    codebook: np.ndarray
    mu: np.ndarray
    alpha: np.ndarray

    def __post_init__(self) -> None:
        self.codes = np.asarray(self.codes, dtype=np.uint8)
        self.codebook = np.asarray(self.codebook, dtype=np.float64)
        self.mu = np.asarray(self.mu, dtype=np.float64).reshape(-1)
        self.alpha = np.asarray(self.alpha, dtype=np.float64).reshape(-1)
        if self.codes.ndim != 2:
            raise ValueError("codes 必须是二维矩阵")
        if self.codebook.ndim != 1 or not 3 <= len(self.codebook) <= 8:
            raise ValueError("RTAQ codebook 大小必须位于 3...8")
        if len(self.mu) != self.codes.shape[0] or len(self.alpha) != self.codes.shape[0]:
            raise ValueError("行仿射参数与 codes 行数不一致")
        if np.any(self.codes >= len(self.codebook)):
            raise ValueError("codes 中存在越界码点")

    @property
    def k(self) -> int:
        return len(self.codebook)

    @property
    def logical_bits(self) -> float:
        return float(math.log2(self.k))

    @property
    def shape(self) -> Tuple[int, int]:
        return self.codes.shape

    def copy(self) -> "QuantizedMatrix":
        return QuantizedMatrix(
            self.codes.copy(), self.codebook.copy(), self.mu.copy(), self.alpha.copy()
        )

    def decode(self) -> np.ndarray:
        return self.mu[:, None] + self.alpha[:, None] * self.codebook[self.codes]

    def fold_output_gain(self, gain: float) -> None:
        """将专家标量增益折叠进 down projection 的行仿射参数。"""
        if not np.isfinite(gain):
            raise ValueError("输出增益必须为有限数")
        self.mu = round_bf16(self.mu * gain)
        self.alpha = round_bf16(self.alpha * gain)

    def verify_grid(self, atol: float = 1e-10) -> bool:
        """数值验证每个重建权值都属于选定码本对应的行仿射网格。"""
        decoded = self.decode()
        grid = self.mu[:, None, None] + self.alpha[:, None, None] * self.codebook[None, None, :]
        distance = np.min(np.abs(decoded[:, :, None] - grid), axis=2)
        return bool(np.all(distance <= atol))


def nearest_codes(
    weight: np.ndarray,
    mu: np.ndarray,
    alpha: np.ndarray,
    codebook: np.ndarray,
    row_chunk: int = 64,
) -> np.ndarray:
    """按真实重建网格（不是均匀网格）找最近码点，支持 alpha 为负。"""
    w = _as_float_matrix(weight)
    result = np.empty(w.shape, dtype=np.uint8)
    c = np.asarray(codebook, dtype=np.float64)
    for start in range(0, w.shape[0], row_chunk):
        stop = min(start + row_chunk, w.shape[0])
        levels = mu[start:stop, None] + alpha[start:stop, None] * c[None, :]
        distances = np.abs(w[start:stop, :, None] - levels[:, None, :])
        result[start:stop] = np.argmin(distances, axis=2).astype(np.uint8)
    return result


def _weighted_histogram(
    z: np.ndarray, mass: np.ndarray, bins: int
) -> Tuple[np.ndarray, np.ndarray]:
    """论文附录 C：在 [1e-4, 1-1e-4] 分位范围内构造质量加权直方图。"""
    values = np.asarray(z, dtype=np.float64).ravel()
    weights = np.asarray(mass, dtype=np.float64).ravel()
    if values.size != weights.size:
        raise ValueError("归一化权值与质量形状不一致")
    positive = weights > 0
    values, weights = values[positive], weights[positive]
    if values.size == 0:
        raise ValueError("校准激活能量全为零，无法构造加权码本")
    lo, hi = np.quantile(values, [1e-4, 1.0 - 1e-4])
    if not np.isfinite(lo) or not np.isfinite(hi) or hi <= lo:
        return np.array([float(np.average(values, weights=weights))]), np.array(
            [float(weights.sum())]
        )
    clipped = np.clip(values, lo, hi)
    indices = np.floor((clipped - lo) / (hi - lo) * bins).astype(np.int64)
    indices = np.clip(indices, 0, bins - 1)
    masses = np.bincount(indices, weights=weights, minlength=bins)
    weighted_values = np.bincount(indices, weights=weights * clipped, minlength=bins)
    keep = masses > 0
    centers = weighted_values[keep] / masses[keep]
    order = np.argsort(centers)
    return centers[order], masses[keep]


def exact_weighted_kmeans_dp(
    values: np.ndarray, masses: np.ndarray, max_k: int = 8
) -> Dict[int, np.ndarray]:
    """精确求解排序标量上的加权 1-D K-means，并一次返回 K=1...max_k。

    对区间 i:j，SSE 可由质量、质量×值、质量×值²的前缀和 O(1) 求得；
    动态规划枚举最后一个簇的起点。该求解对输入直方图是全局最优，而非 Lloyd
    局部最优。时间 O(max_k * B^2)，空间 O(max_k * B)，B 为有效直方图 bin 数。
    """
    x = np.asarray(values, dtype=np.float64).ravel()
    w = np.asarray(masses, dtype=np.float64).ravel()
    if len(x) != len(w) or len(x) == 0 or np.any(w <= 0):
        raise ValueError("DP 需要等长、非空且质量为正的 values/masses")
    order = np.argsort(x)
    x, w = x[order], w[order]
    n = len(x)
    if n < max_k:
        raise ValueError(f"有效直方图点数 {n} 小于 max_k={max_k}")
    sw = np.concatenate([[0.0], np.cumsum(w)])
    sx = np.concatenate([[0.0], np.cumsum(w * x)])
    sxx = np.concatenate([[0.0], np.cumsum(w * x * x)])
    previous = np.full(n + 1, np.inf)
    previous[0] = 0.0
    splits = np.full((max_k + 1, n + 1), -1, dtype=np.int32)

    for k in range(1, max_k + 1):
        current = np.full(n + 1, np.inf)
        for end in range(k, n + 1):
            starts = np.arange(k - 1, end, dtype=np.int64)
            mass = sw[end] - sw[starts]
            sum_x = sx[end] - sx[starts]
            sum_xx = sxx[end] - sxx[starts]
            segment_sse = np.maximum(0.0, sum_xx - sum_x * sum_x / mass)
            candidates = previous[starts] + segment_sse
            best = int(np.argmin(candidates))
            current[end] = candidates[best]
            splits[k, end] = starts[best]
        previous = current

    result: Dict[int, np.ndarray] = {}
    for k in range(1, max_k + 1):
        centers = np.empty(k, dtype=np.float64)
        end = n
        for cluster in range(k - 1, -1, -1):
            # 处理第 cluster+1 个簇后，下一回退步应查 cluster 个簇的 DP 行。
            start = int(splits[cluster + 1, end])
            if start < 0:
                raise RuntimeError("DP 回溯失败")
            centers[cluster] = (sx[end] - sx[start]) / (sw[end] - sw[start])
            end = start
        if end != 0:
            raise RuntimeError("DP 回溯未覆盖全部直方图点")
        result[k] = centers
    return result


def _gauge_fix_codebook(
    centers: np.ndarray, values: np.ndarray, masses: np.ndarray
) -> np.ndarray:
    """按直方图簇先验标准化码本，消除码本与行仿射之间的 gauge 冗余。"""
    c = np.asarray(centers, dtype=np.float64)
    boundaries = (c[:-1] + c[1:]) * 0.5
    assignments = np.searchsorted(boundaries, values)
    priors = np.bincount(assignments, weights=masses, minlength=len(c)).astype(np.float64)
    priors /= priors.sum()
    mean = float(np.dot(priors, c))
    std = float(np.sqrt(np.dot(priors, (c - mean) ** 2)))
    if std > 1e-12:
        c = (c - mean) / std
    return c


def activation_aware_affine_refit(
    weight: np.ndarray,
    codes: np.ndarray,
    codebook: np.ndarray,
    second_moment: np.ndarray,
    old_mu: np.ndarray,
    old_alpha: np.ndarray,
    damping: float = 1e-4,
    require_positive_scale: bool = True,
    bf16_affine: bool = False,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """求论文 Eq.27/39 的 2×2 正规方程，退化行保留旧仿射参数。"""
    w = _as_float_matrix(weight)
    levels = np.asarray(codebook, dtype=np.float64)[codes]
    s = np.asarray(second_moment, dtype=np.float64)
    if s.shape != (w.shape[1], w.shape[1]):
        raise ValueError("second_moment 与输入维度不一致")
    s = (s + s.T) * 0.5
    diagonal_mean = float(np.mean(np.diag(s)))
    h = s + (max(damping, 0.0) * max(diagonal_mean, 1e-12)) * np.eye(s.shape[0])

    sl = levels @ h
    sw = w @ h
    ones = np.ones(w.shape[1], dtype=np.float64)
    s1 = h @ ones
    a11 = np.sum(levels * sl, axis=1)
    a12 = sl @ ones
    a22 = float(ones @ s1)
    b1 = np.sum(levels * sw, axis=1)
    b2 = sw @ ones
    determinant = a11 * a22 - a12 * a12
    threshold = 1e-8 * a11 * a22

    new_alpha = np.array(old_alpha, dtype=np.float64, copy=True)
    new_mu = np.array(old_mu, dtype=np.float64, copy=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        fitted_alpha = (b1 * a22 - a12 * b2) / determinant
        fitted_mu = (a11 * b2 - a12 * b1) / determinant
    valid = (
        (determinant > threshold)
        & np.isfinite(fitted_alpha)
        & np.isfinite(fitted_mu)
        & (threshold > 0)
    )
    if require_positive_scale:
        valid &= fitted_alpha > 0
    new_alpha[valid] = fitted_alpha[valid]
    new_mu[valid] = fitted_mu[valid]
    if bf16_affine:
        new_alpha, new_mu = round_bf16(new_alpha), round_bf16(new_mu)
    return new_mu, new_alpha, h


def build_codebook_bank(
    weight: np.ndarray,
    calibration_inputs: np.ndarray,
    codebook_sizes: Sequence[int] = CODEBOOK_SIZES,
    histogram_bins: int = 2048,
    alternating_iterations: int = 5,
    ternary_iterations: int = 15,
) -> Dict[int, QuantizedMatrix]:
    """Stage I：为一个 expert 矩阵构造 K=3...8 的非均匀码本库。"""
    w = _as_float_matrix(weight)
    x = np.asarray(calibration_inputs, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != w.shape[1]:
        raise ValueError("calibration_inputs 应为 [tokens, in_features]")
    sizes = tuple(codebook_sizes)
    if not sizes or min(sizes) < 3 or max(sizes) > 8:
        raise ValueError("RTAQ 码本大小仅支持 3...8")
    s = x.T @ x
    initial_mu = np.mean(w, axis=1)
    initial_alpha = np.std(w, axis=1)
    safe_alpha = np.where(initial_alpha > 1e-12, initial_alpha, 1.0)
    z = (w - initial_mu[:, None]) / safe_alpha[:, None]
    mass = (initial_alpha[:, None] ** 2) * np.diag(s)[None, :]
    hist_values, hist_masses = _weighted_histogram(z, mass, histogram_bins)

    if len(hist_values) >= max(sizes):
        dp = exact_weighted_kmeans_dp(hist_values, hist_masses, max_k=max(sizes))
    else:
        # 常数/极小张量的退化情形；正常 RTAQ 矩阵走上面的精确 DP。
        dp = {
            k: np.linspace(float(hist_values[0]), float(hist_values[-1]), k)
            for k in sizes
        }

    bank: Dict[int, QuantizedMatrix] = {}
    for k in sizes:
        if k == 3:
            codebook = np.array([-1.0, 0.0, 1.0])
        else:
            codebook = _gauge_fix_codebook(dp[k], hist_values, hist_masses)
        mu = initial_mu.copy()
        alpha = initial_alpha.copy()

        if k == 3:
            for _ in range(ternary_iterations):
                centered = w - mu[:, None]
                threshold = 0.75 * np.mean(np.abs(centered), axis=1)
                ternary = np.sign(centered) * (np.abs(centered) > threshold[:, None])
                denominator = np.sum(np.abs(ternary), axis=1)
                numerator = np.sum(ternary * centered, axis=1)
                valid = denominator > 0
                alpha[valid] = numerator[valid] / denominator[valid]
                mu += np.mean(w - mu[:, None] - alpha[:, None] * ternary, axis=1)
            codes = (ternary + 1).astype(np.uint8)
        else:
            codes = np.zeros(w.shape, dtype=np.uint8)
            for _ in range(alternating_iterations):
                codes = nearest_codes(w, mu, alpha, codebook)
                levels = codebook[codes]
                level_mean = np.mean(levels, axis=1)
                weight_mean = np.mean(w, axis=1)
                centered_level = levels - level_mean[:, None]
                denominator = np.sum(centered_level**2, axis=1)
                numerator = np.sum(centered_level * (w - weight_mean[:, None]), axis=1)
                valid = denominator > 1e-20
                fitted_alpha = np.divide(
                    numerator,
                    denominator,
                    out=alpha.copy(),
                    where=valid,
                )
                valid &= np.isfinite(fitted_alpha) & (fitted_alpha > 0)
                alpha[valid] = fitted_alpha[valid]
                mu = weight_mean - alpha * level_mean

        mu, alpha, _ = activation_aware_affine_refit(
            w,
            codes,
            codebook,
            s,
            mu,
            alpha,
            damping=1e-4,
            require_positive_scale=True,
            bf16_affine=True,
        )
        bank[k] = QuantizedMatrix(codes, codebook, mu, alpha)
    return bank


def termination_activation_rates(
    closing_expert_sets: Iterable[Iterable[int]], num_experts: int
) -> np.ndarray:
    """Eq.7：每个 expert 在 closing positions 集合中的出现比例。"""
    counts = np.zeros(num_experts, dtype=np.float64)
    total = 0
    for experts in closing_expert_sets:
        unique = set(int(e) for e in experts)
        if any(e < 0 or e >= num_experts for e in unique):
            raise ValueError("closing expert id 越界")
        counts[list(unique)] += 1
        total += 1
    if total == 0:
        raise ValueError("没有包含 </think> 的 closing positions")
    return counts / total


def fisher_sensitivity(
    output_delta: np.ndarray,
    output_gradients: np.ndarray,
    sequence_lengths: Optional[Sequence[int]] = None,
) -> float:
    """Eq.10/33：对角经验 Fisher 二阶敏感性。

    二维输入表示一个 [T,D] 序列；三维输入表示 [N,T,D]，返回 N 个序列的均值。
    """
    delta = np.asarray(output_delta, dtype=np.float64)
    grad = np.asarray(output_gradients, dtype=np.float64)
    if delta.shape != grad.shape or delta.ndim not in (2, 3):
        raise ValueError("delta/gradients 需为同形 [T,D] 或 [N,T,D]")
    if delta.ndim == 2:
        return float(delta.shape[0] * 0.5 * np.sum((grad * delta) ** 2))
    lengths = sequence_lengths or [delta.shape[1]] * delta.shape[0]
    if len(lengths) != delta.shape[0]:
        raise ValueError("sequence_lengths 数量不匹配")
    costs = []
    for i, length in enumerate(lengths):
        t = int(length)
        costs.append(t * 0.5 * np.sum((grad[i, :t] * delta[i, :t]) ** 2))
    return float(np.mean(costs))


def output_reconstruction_cost(output_delta: np.ndarray) -> float:
    """Eq.34：Fisher-free routed-output 误差。"""
    delta = np.asarray(output_delta, dtype=np.float64)
    return float(np.sum(delta**2))


@dataclass
class AllocationResult:
    selected_k: Dict[int, int]
    protected_experts: Tuple[int, ...]
    average_bits: float
    adaptive_average_bits: float
    remaining_budget: float
    lagrange_multiplier: float


def allocate_mixed_precision(
    costs: Mapping[int, Mapping[int, float]],
    closing_rates: np.ndarray,
    target_average_bits: float = 2.0,
    tau: float = 0.8,
    pin_k: int = 8,
    pin_inside_budget: bool = False,
    allowed_levels: Optional[Mapping[int, Sequence[int]]] = None,
    bisection_iterations: int = 60,
) -> AllocationResult:
    """Stage II：终止专家固定 K=8，其余专家做 Lagrangian 多选背包。

    主论文 Eq.11 的预算是 log2(K) bit。默认采用附录所述 outside-budget
    pinning：非保护专家达到 target_average_bits，保护专家的 3 bit 另计；若
    pin_inside_budget=True，则全局平均位宽也不得超过 target。
    """
    rates = np.asarray(closing_rates, dtype=np.float64)
    experts = sorted(int(e) for e in costs)
    if not experts or rates.shape != (len(experts),):
        raise ValueError("costs 与 closing_rates 的 expert 数不一致")
    protected = {e for e in experts if rates[e] >= tau}
    adaptive = [e for e in experts if e not in protected]
    pin_bits = math.log2(pin_k)
    if adaptive:
        if pin_inside_budget:
            budget = len(experts) * target_average_bits - len(protected) * pin_bits
        else:
            budget = len(adaptive) * target_average_bits
    else:
        budget = 0.0
    candidates = {
        e: tuple(allowed_levels.get(e, ADAPTIVE_SIZES) if allowed_levels else ADAPTIVE_SIZES)
        for e in adaptive
    }
    for e in adaptive:
        if not candidates[e] or any(k not in costs[e] for k in candidates[e]):
            raise ValueError(f"expert {e} 缺少候选码本成本")
    if adaptive:
        minimum = sum(min(math.log2(k) for k in candidates[e]) for e in adaptive)
        maximum = sum(max(math.log2(k) for k in candidates[e]) for e in adaptive)
        if budget < minimum - 1e-10 or budget > maximum + 1e-10:
            raise ValueError(f"剩余 bit 预算不可行：B={budget}, 可行范围=[{minimum},{maximum}]")

    bits = {k: math.log2(k) for k in CODEBOOK_SIZES}

    def relaxed(multiplier: float) -> Tuple[Dict[int, int], float]:
        selected: Dict[int, int] = {}
        used = 0.0
        for e in adaptive:
            choices = candidates[e]
            objectives = [costs[e][k] + multiplier * bits[k] for k in choices]
            chosen = choices[int(np.argmin(objectives))]
            selected[e] = chosen
            used += bits[chosen]
        return selected, used

    low = 0.0
    high = 1.0
    best: Optional[Dict[int, int]] = None
    best_used = math.inf
    if adaptive:
        for _ in range(100):
            selected, used = relaxed(high)
            if used <= budget + 1e-12:
                best, best_used = selected, used
                break
            high *= 2.0
        if best is None:
            raise RuntimeError("Lagrangian 上界扩张失败")
        for _ in range(bisection_iterations):
            middle = (low + high) * 0.5
            selected, used = relaxed(middle)
            if used <= budget + 1e-12:
                best, best_used, high = selected, used, middle
            else:
                low = middle
    else:
        high = 0.0
        best, best_used = {}, 0.0

    assert best is not None
    selected = dict(best)
    # 离散余量：比较所有可升级目标，以敏感性下降/新增 bit 贪心填充。
    while adaptive:
        remaining = budget - best_used
        moves = []
        for e in adaptive:
            current = selected[e]
            for target in candidates[e]:
                extra = bits[target] - bits[current]
                if extra <= 1e-12 or extra > remaining + 1e-12:
                    continue
                gain = costs[e][current] - costs[e][target]
                if gain > 0:
                    moves.append((gain / extra, gain, -extra, e, target, extra))
        if not moves:
            break
        *_, expert, target, extra = max(moves)
        selected[expert] = target
        best_used += extra

    for e in protected:
        selected[e] = pin_k
    adaptive_bits = sum(bits[selected[e]] for e in adaptive)
    total_bits = adaptive_bits + len(protected) * pin_bits
    average = total_bits / len(experts)
    adaptive_average = adaptive_bits / len(adaptive) if adaptive else 0.0
    if adaptive_bits > budget + 1e-8:
        raise AssertionError("位宽分配越界")
    return AllocationResult(
        selected_k=selected,
        protected_experts=tuple(sorted(protected)),
        average_bits=average,
        adaptive_average_bits=adaptive_average,
        remaining_budget=max(0.0, budget - adaptive_bits),
        lagrange_multiplier=high,
    )


def damped_hessian(
    calibration_inputs: np.ndarray,
    routing_weights: Optional[np.ndarray],
    damping: float,
) -> np.ndarray:
    """构造 routing-weight-squared 二阶矩并加入 eta*mean(diag(H))*I。"""
    x = np.asarray(calibration_inputs, dtype=np.float64)
    if x.ndim != 2:
        raise ValueError("calibration_inputs 必须为二维")
    if routing_weights is not None:
        route = np.asarray(routing_weights, dtype=np.float64).reshape(-1)
        if len(route) != len(x):
            raise ValueError("routing_weights 长度不匹配")
        x = x * route[:, None]
    h = x.T @ x
    h = (h + h.T) * 0.5
    mean_diagonal = max(float(np.mean(np.diag(h))), 1e-12)
    return h + float(damping) * mean_diagonal * np.eye(h.shape[0])


def gptq_fixed_codebook(
    weight: np.ndarray,
    bank_entry: QuantizedMatrix,
    calibration_inputs: np.ndarray,
    routing_weights: Optional[np.ndarray] = None,
    damping: float = 0.1,
) -> QuantizedMatrix:
    """Stage III：固定 codebook/K 的逐列 GPTQ/OBS 补偿，随后仿射重拟合。"""
    w = _as_float_matrix(weight)
    if bank_entry.shape != w.shape:
        raise ValueError("bank_entry 与 weight 形状不一致")
    h = damped_hessian(calibration_inputs, routing_weights, damping)
    try:
        inverse_h = np.linalg.inv(h)
        inverse_h = (inverse_h + inverse_h.T) * 0.5
        upper = np.linalg.cholesky(inverse_h).T
    except np.linalg.LinAlgError as exc:
        raise RuntimeError("Hessian 即使阻尼后仍非正定，请增大 damping") from exc

    compensated = w.copy()
    codes = np.empty(w.shape, dtype=np.uint8)
    c = bank_entry.codebook
    mu, alpha = bank_entry.mu, bank_entry.alpha
    for column in range(w.shape[1]):
        current = compensated[:, column].copy()
        levels = mu[:, None] + alpha[:, None] * c[None, :]
        q = np.argmin(np.abs(current[:, None] - levels), axis=1).astype(np.uint8)
        quantized = mu + alpha * c[q]
        diagonal = upper[column, column]
        if diagonal <= 0 or not np.isfinite(diagonal):
            raise RuntimeError("OBS Cholesky 对角线无效")
        error = (current - quantized) / diagonal
        compensated[:, column:] -= error[:, None] * upper[column, column:][None, :]
        codes[:, column] = q

    new_mu, new_alpha, _ = activation_aware_affine_refit(
        w,
        codes,
        c,
        h,
        mu,
        alpha,
        damping=0.0,
        require_positive_scale=True,
        bf16_affine=True,
    )
    result = QuantizedMatrix(codes, c.copy(), new_mu, new_alpha)
    if not result.verify_grid():
        raise AssertionError("GPTQ 后权值不在固定码本网格上")
    return result


def fit_scalar_output_gain(
    quantized_output: np.ndarray,
    reference_output: np.ndarray,
    minimum_tokens: int = 64,
) -> float:
    """Eq.13：gamma=<q,r>/<q,q>；少于 64 个 routed tokens 时默认为 1。"""
    q = np.asarray(quantized_output, dtype=np.float64)
    r = np.asarray(reference_output, dtype=np.float64)
    if q.shape != r.shape or q.ndim < 2:
        raise ValueError("输出需为同形 [tokens,...,output_dim]")
    if q.shape[0] < minimum_tokens:
        return 1.0
    denominator = float(np.sum(q * q))
    if denominator <= 1e-20:
        return 1.0
    gain = float(np.sum(q * r) / denominator)
    return gain if np.isfinite(gain) else 1.0


def recalibrate_with_gain(
    weight: np.ndarray,
    bank_entry: QuantizedMatrix,
    calibration_inputs: np.ndarray,
    routing_weights: Optional[np.ndarray] = None,
    damping: float = 0.1,
    minimum_gain_tokens: int = 64,
    apply_gain: bool = True,
) -> Tuple[QuantizedMatrix, float, Dict[str, float]]:
    """通用线性层校正；在真实 MoE 中应对 down projection 折叠 gain。"""
    w = _as_float_matrix(weight)
    x = np.asarray(calibration_inputs, dtype=np.float64)
    result = gptq_fixed_codebook(w, bank_entry, x, routing_weights, damping)
    route = (
        np.ones(len(x), dtype=np.float64)
        if routing_weights is None
        else np.asarray(routing_weights, dtype=np.float64).reshape(-1)
    )
    reference = (x @ w.T) * route[:, None]
    before = (x @ bank_entry.decode().T) * route[:, None]
    after = (x @ result.decode().T) * route[:, None]
    gain = fit_scalar_output_gain(after, reference, minimum_gain_tokens) if apply_gain else 1.0
    if apply_gain:
        result.fold_output_gain(gain)
    final = (x @ result.decode().T) * route[:, None]
    denominator = max(float(np.linalg.norm(reference)), 1e-12)
    metrics = {
        "bank_relative_output_error": float(np.linalg.norm(before - reference) / denominator),
        "gptq_relative_output_error": float(np.linalg.norm(after - reference) / denominator),
        "final_relative_output_error": float(np.linalg.norm(final - reference) / denominator),
    }
    return result, gain, metrics


def _swiglu_hidden(inputs: np.ndarray, gate_up_weight: np.ndarray) -> np.ndarray:
    hidden_dim = gate_up_weight.shape[0] // 2
    gate = inputs @ gate_up_weight[:hidden_dim].T
    up = inputs @ gate_up_weight[hidden_dim:].T
    # 等价于 SiLU(gate)*up；clip 只避免极端小例子的 exp 溢出。
    silu = gate / (1.0 + np.exp(-np.clip(gate, -80.0, 80.0)))
    return silu * up


def recalibrate_swiglu_expert(
    gate_up_weight: np.ndarray,
    down_weight: np.ndarray,
    gate_up_bank_entry: QuantizedMatrix,
    down_bank_entry: QuantizedMatrix,
    calibration_inputs: np.ndarray,
    routing_weights: Optional[np.ndarray] = None,
    damping: float = 0.1,
    minimum_gain_tokens: int = 64,
) -> Tuple[QuantizedMatrix, QuantizedMatrix, float, Dict[str, float]]:
    """论文 Algorithm 3 的两矩阵 SwiGLU expert 顺序校正。

    gate_up_weight 为 [2H,P]，down_weight 为 [P,H]。先校正 fused gate/up，
    用校正后的中间激活构造 down 的 Hessian，最后把输出 gain 仅折叠到 down。
    """
    w_gu = _as_float_matrix(gate_up_weight)
    w_d = _as_float_matrix(down_weight)
    if w_gu.shape[0] % 2 or w_gu.shape[0] // 2 != w_d.shape[1]:
        raise ValueError("期望 fused gate/up=[2H,P]，down=[D,H]")
    if gate_up_bank_entry.shape != w_gu.shape or down_bank_entry.shape != w_d.shape:
        raise ValueError("SwiGLU bank entry 形状不匹配")
    x = np.asarray(calibration_inputs, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != w_gu.shape[1]:
        raise ValueError("SwiGLU 校准输入维度不匹配")
    route = (
        np.ones(len(x), dtype=np.float64)
        if routing_weights is None
        else np.asarray(routing_weights, dtype=np.float64).reshape(-1)
    )
    if len(route) != len(x):
        raise ValueError("routing_weights 长度不匹配")

    reference_hidden = _swiglu_hidden(x, w_gu)
    corrected_gu = gptq_fixed_codebook(w_gu, gate_up_bank_entry, x, route, damping)
    corrected_hidden = _swiglu_hidden(x, corrected_gu.decode())
    corrected_down = gptq_fixed_codebook(
        w_d, down_bank_entry, corrected_hidden, route, damping
    )
    reference = (reference_hidden @ w_d.T) * route[:, None]
    bank_hidden = _swiglu_hidden(x, gate_up_bank_entry.decode())
    bank_output = (bank_hidden @ down_bank_entry.decode().T) * route[:, None]
    before_gain = (corrected_hidden @ corrected_down.decode().T) * route[:, None]
    gain = fit_scalar_output_gain(before_gain, reference, minimum_gain_tokens)
    corrected_down.fold_output_gain(gain)
    final = (corrected_hidden @ corrected_down.decode().T) * route[:, None]
    denominator = max(float(np.linalg.norm(reference)), 1e-12)
    metrics = {
        "bank_relative_output_error": float(np.linalg.norm(bank_output - reference) / denominator),
        "gptq_relative_output_error": float(np.linalg.norm(before_gain - reference) / denominator),
        "final_relative_output_error": float(np.linalg.norm(final - reference) / denominator),
    }
    return corrected_gu, corrected_down, gain, metrics


def relative_error(estimate: np.ndarray, reference: np.ndarray) -> float:
    a = np.asarray(estimate, dtype=np.float64)
    b = np.asarray(reference, dtype=np.float64)
    return float(np.linalg.norm(a - b) / max(np.linalg.norm(b), 1e-12))
