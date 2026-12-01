#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""量化复现测试入口：对 10 篇论文 demo 执行 synthetic 模式验证。

用法：python scripts/quantization/test_quantization_reproductions.py
"""
import re
import subprocess
import sys
import unittest
import importlib.util
import numpy as np
import qwen3_common as qc
from pathlib import Path

QUANT_DIR = Path(__file__).resolve().parent
PAPER_IDS = [
    "2611.38968", "2611.39003", "2611.39032", "2611.39103", "2611.39144",
    "2611.39190", "2611.39201", "2611.39696", "2611.40586", "2611.40827",
]


def load_demo(pid):
    spec=importlib.util.spec_from_file_location('p'+pid.replace('.','_'),QUANT_DIR/pid/'demo.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod


class CoreTests(unittest.TestCase):
    def test_signed_affine_and_padding(self):
        w=np.array([[-3.,-1.,0.,2.,4.],[2.,3.,4.,5.,6.]])
        q,s,z=qc.quant_rtn_group(w,8,4)
        self.assertTrue((q[0,:2]<0).all())
        self.assertEqual(q.shape,w.shape)
        self.assertLess(np.max(abs(w-q)),.04)
        np.testing.assert_array_equal(qc.quant_rtn_group(w,16,4)[0],w)
    def test_gptq_diagonal_reference(self):
        w=np.random.default_rng(0).normal(size=(137,3))
        actual=qc.gptq_lite(w,np.eye(137),4,64)
        expected=qc.quant_rtn_group(w.T,4,64)[0].T
        np.testing.assert_allclose(actual,expected,atol=1e-10)
    def test_cmpq_full_noise_covariance(self):
        m=load_demo('2611.39190');x=np.array([[1.,2.],[3.,5.]])
        h=qc.hessian_from_acts(x);v=qc.hessian_from_acts(x*.1)
        np.testing.assert_allclose(m.noise_augmented_hessian(x,x*.9),h+np.trace(h)/(np.trace(v)+1e-12)*v)
        np.testing.assert_allclose(m.noise_augmented_hessian(x,x),h)
    def test_budget_constraints(self):
        w=[np.ones((4,4))]*3;x=[np.ones((4,4))]*3
        m=load_demo('2611.39003')
        with self.assertRaises(ValueError):m.search_layers(w,x,1)
        picks=m.search_layers(w,x,3*16*2*8)
        self.assertLessEqual(sum(p[4] for p in picks),3*16*2*8)
        m=load_demo('2611.40586')
        with self.assertRaises(ValueError):m.greedy_alloc(w,x,1)
        with self.assertRaises(ValueError):m.greedy_alloc([np.ones((1,1))],[np.ones((1,1))],0)
    def test_nested_signed_prefix_rectangular(self):
        m=load_demo('2611.39201');w=np.arange(-15.,15.).reshape(3,10)
        scale,z=m._group_params(w,8,64)
        q=np.round(w/scale).clip(-128,127).astype(int)
        np.testing.assert_allclose(m._nested_dequant(w,4,64,scale,z),scale*(16*(q//16)+7.5))
    def test_qat_rectangular_odd_groups(self):
        m=load_demo('2611.39696');rng=np.random.default_rng(0)
        w=rng.normal(size=(7,11));x=rng.normal(size=(5,7))
        out,loss=m.qat_self_distill(w,x,group=4,iters=3)
        self.assertEqual(out.shape,w.shape);self.assertTrue(np.isfinite(out).all())
    def test_weighted_lowrank_full_activation_rank(self):
        m=load_demo('2611.39103');rng=np.random.default_rng(4)
        x=rng.normal(size=(5,8));w=rng.normal(size=(8,6))
        _,q=m.activation_weighted_compensation(w,x,rank=5)
        np.testing.assert_allclose(x@q,x@w,atol=1e-9)
    def test_nvfp4_two_limb(self):
        x=np.linspace(-4,4,128).reshape(8,16)
        p,r,_=qc.fp4_two_limb(x)
        self.assertLess(np.linalg.norm(x-p-r),np.linalg.norm(x-p))
    def test_kli_bypass_does_not_return_full_weight(self):
        m=load_demo('2611.40827');rng=np.random.default_rng(7)
        w=rng.normal(size=(13,11));x=rng.normal(size=(17,13))
        residual,total,_=m.weighted_quant(w,x,rank=3)
        self.assertLessEqual(np.linalg.matrix_rank(total-residual,tol=1e-8),3)
        self.assertGreater(np.linalg.norm(total-w),1e-4)
        self.assertTrue(np.isfinite(qc.fp4_quant_dequant(x)[0]@residual+x@(total-residual)).all())
    def test_zen_common_shift_preserves_softmax(self):
        m=load_demo('2611.39144');rng=np.random.default_rng(5)
        k=rng.normal(size=(17,8));q=rng.normal(size=(3,8))
        np.testing.assert_allclose(qc.softmax_np(q@k.T),qc.softmax_np(q@m.causal_center(k).T),atol=1e-12)
    def test_qnp_formula(self):
        m=load_demo("2611.39003")
        self.assertEqual(m.qnp_score([np.array([1.,2.])],[np.array([2.,4.])],[3.]),15.)
    def test_stable_kl(self):
        self.assertTrue(np.isfinite(qc.kl_proxy(np.array([[1000.,-1000.]]),np.array([[-1000.,1000.]]))))


def run_one(pid):
    demo = QUANT_DIR / pid / "demo.py"
    if not demo.exists():
        return pid, False, "missing demo.py"
    proc = subprocess.run(
        [sys.executable, str(demo), "--mode", "synthetic"],
        capture_output=True, text=True, timeout=180,
    )
    ok = proc.returncode == 0 and bool(proc.stdout.strip()) and not re.search(r"(?i)\b(nan|inf)\b",proc.stdout)
    return pid, ok, proc.stdout.strip() + ("\n" + proc.stderr.strip() if proc.stderr.strip() else "")


def main():
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(CoreTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        sys.exit(1)
    results = []
    for pid in PAPER_IDS:
        pid_, ok, out = run_one(pid)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {pid_}")
        print(out)
        print("-" * 60)
        results.append(bool(ok))
    print(f"total={len(results)}, pass={sum(results)}")
    if not all(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
