"""无需 torch 的 RTAQ 小张量单元测试。"""

from __future__ import annotations

import unittest

import numpy as np

from rtaq import (
    allocate_mixed_precision,
    build_codebook_bank,
    exact_weighted_kmeans_dp,
    fisher_sensitivity,
    fit_scalar_output_gain,
    gptq_fixed_codebook,
    recalibrate_swiglu_expert,
    recalibrate_with_gain,
    termination_activation_rates,
)


class TestRTAQ(unittest.TestCase):
    def setUp(self) -> None:
        self.rng = np.random.default_rng(123)

    def test_exact_dp_global_two_cluster_solution(self):
        values = np.array([0.0, 0.1, 2.0, 2.1])
        masses = np.ones(4)
        result = exact_weighted_kmeans_dp(values, masses, max_k=2)
        np.testing.assert_allclose(result[1], [1.05])
        np.testing.assert_allclose(result[2], [0.05, 2.05])

    def test_codebook_bank_and_grid_membership(self):
        w = self.rng.normal(size=(7, 6)) * np.linspace(0.5, 1.5, 7)[:, None]
        x = self.rng.normal(size=(40, 6))
        bank = build_codebook_bank(w, x, histogram_bins=64)
        self.assertEqual(set(bank), set(range(3, 9)))
        for k, entry in bank.items():
            self.assertEqual(entry.k, k)
            self.assertEqual(entry.codes.shape, w.shape)
            self.assertTrue(entry.verify_grid())
            self.assertTrue(np.all(entry.codes < k))
            if k == 3:
                np.testing.assert_allclose(entry.codebook, [-1.0, 0.0, 1.0])

    def test_termination_rates_and_budget_with_pinning(self):
        rates = termination_activation_rates([{0, 1}, {0}, {0, 2}, {0}], 4)
        np.testing.assert_allclose(rates, [1.0, 0.25, 0.25, 0.0])
        costs = {
            e: {3: 1.0 + e, 4: 0.45 + e, 5: 0.2 + e, 6: 0.1 + e}
            for e in range(4)
        }
        result = allocate_mixed_precision(
            costs, rates, target_average_bits=2.0, pin_inside_budget=False
        )
        self.assertEqual(result.protected_experts, (0,))
        self.assertEqual(result.selected_k[0], 8)
        self.assertLessEqual(result.adaptive_average_bits, 2.0 + 1e-10)
        self.assertTrue(all(result.selected_k[e] in (3, 4, 5, 6) for e in (1, 2, 3)))
        expected = (3.0 + 3 * result.adaptive_average_bits) / 4
        self.assertAlmostEqual(result.average_bits, expected)

    def test_fisher_formula(self):
        delta = np.arange(6, dtype=float).reshape(3, 2) / 10
        gradient = np.ones((3, 2)) * 2
        expected = 3 * 0.5 * np.sum((delta * gradient) ** 2)
        self.assertAlmostEqual(fisher_sensitivity(delta, gradient), expected)

    def test_fixed_codebook_gptq_recalibration_and_gain(self):
        rows, columns, tokens = 7, 6, 80
        w = self.rng.normal(size=(rows, columns)) * 0.4
        x = self.rng.normal(size=(tokens, columns))
        correlated = x @ (np.eye(columns) + 0.1 * np.ones((columns, columns)))
        entry = build_codebook_bank(w, correlated, histogram_bins=64)[4]
        codebook_before = entry.codebook.copy()
        corrected = gptq_fixed_codebook(w, entry, correlated, damping=0.1)
        np.testing.assert_allclose(corrected.codebook, codebook_before)
        self.assertTrue(corrected.verify_grid())
        self.assertEqual(corrected.k, 4)

        corrected, gain, metrics = recalibrate_with_gain(
            w, entry, correlated, damping=0.1, minimum_gain_tokens=64
        )
        self.assertTrue(np.isfinite(gain))
        self.assertTrue(np.isfinite(metrics["final_relative_output_error"]))
        # 同一批校准输入上，GPTQ+仿射+增益不应比原始 bank 明显恶化。
        self.assertLessEqual(
            metrics["final_relative_output_error"],
            metrics["bank_relative_output_error"] * 1.05 + 1e-10,
        )

    def test_swiglu_two_matrix_correction_and_down_gain_folding(self):
        tokens, input_dim, hidden_dim, output_dim = 80, 6, 5, 4
        x = self.rng.normal(size=(tokens, input_dim))
        w_gu = self.rng.normal(size=(2 * hidden_dim, input_dim)) * 0.3
        w_down = self.rng.normal(size=(output_dim, hidden_dim)) * 0.3
        bank_gu = build_codebook_bank(w_gu, x, histogram_bins=64)[4]
        gate = x @ w_gu[:hidden_dim].T
        up = x @ w_gu[hidden_dim:].T
        hidden = (gate / (1 + np.exp(-gate))) * up
        bank_down = build_codebook_bank(w_down, hidden, histogram_bins=64)[4]
        corrected_gu, corrected_down, gain, metrics = recalibrate_swiglu_expert(
            w_gu, w_down, bank_gu, bank_down, x, damping=0.1
        )
        self.assertTrue(corrected_gu.verify_grid())
        self.assertTrue(corrected_down.verify_grid())
        self.assertTrue(np.isfinite(gain))
        self.assertIn("final_relative_output_error", metrics)

    def test_scalar_gain_and_token_threshold(self):
        q = np.ones((64, 2))
        r = np.ones((64, 2)) * 1.25
        self.assertAlmostEqual(fit_scalar_output_gain(q, r, 64), 1.25)
        self.assertEqual(fit_scalar_output_gain(q[:10], r[:10], 64), 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
