"""Regression tests for the 2026-12-08 review; no model download."""
import importlib.util
from pathlib import Path
import unittest
import torch
ROOT=Path(__file__).parent

def load(p):
    spec=importlib.util.spec_from_file_location('paper'+p,ROOT/p/'demo.py')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

b=load('2612.06337'); e=load('2612.06673')
class Review(unittest.TestCase):
    def test_literal_equations_and_ste(self):
        w=torch.tensor([[-3.,-1.,0.,4.],[2.,2.,2.,2.],[0.,0.,0.,0.]],requires_grad=True)
        q=b.ternarize(w)
        # Centered first row equals original, absmean=2; scale=2/128.
        expected=torch.tensor([[-2/128,0.,0.,2/128],[0.,0.,0.,0.],[0.,0.,0.,0.]])
        torch.testing.assert_close(q,expected)
        q.sum().backward(); torch.testing.assert_close(w.grad,torch.ones_like(w))
    def test_activation_position_axis(self):
        x=torch.tensor([[[1.,100.],[2.,200.],[-4.,-400.]]])
        q=b.activation_int8(x,1)
        torch.testing.assert_close(q[:,:,1],100*q[:,:,0])
        self.assertTrue(torch.isfinite(b.activation_int8(torch.zeros_like(x))).all())
    def test_split_all_classes_disjoint(self):
        y=torch.arange(4).repeat_interleave(64)
        tr,te=b.stratified_split(y)
        self.assertFalse(set(tr.tolist()) & set(te.tolist()))
        self.assertEqual(y[te].bincount().tolist(),[13]*4)
        self.assertEqual(y[tr].bincount().tolist(),[51]*4)
    def test_conv_activation_and_subln(self):
        net=b.BitECGNet(); out=net(torch.randn(3,1,128))
        self.assertEqual(out.shape,(3,4)); self.assertTrue(torch.isfinite(out).all())
        out.sum().backward()
        self.assertIsNotNone(net.conv2.weight.grad)
    def test_quantizer_grid_and_zero(self):
        w=torch.tensor([[-1.,-.2,0.,.5,1.],[0.,0.,0.,0.,0.]])
        for bits in (2,4,8):
            q=e.quantize_perchannel(w,bits); limit=2**(bits-1)-1
            torch.testing.assert_close(q[0]*limit,(q[0]*limit).round())
            self.assertTrue(torch.isfinite(q).all())
        self.assertLessEqual(e.quantize_perchannel(w,2).unique().numel(),3)
    def test_forced_a_contains_edit_and_separate_adapter(self):
        w=torch.tensor([[1.,-.5],[.2,.8]])
        u=torch.tensor([1.,0.]); v=torch.tensor([1.,-1.]); delta=2*torch.outer(v,u)
        a,base=e.route_weights(w,delta,2)
        self.assertFalse(torch.equal(a,e.quantize_perchannel(w,2)))
        x=torch.tensor([[2.,3.]])
        torch.testing.assert_close(x@(base+delta).T,x@base.T+e.adapter_output(x,u,v,2))
if __name__=='__main__':
    torch.set_num_threads(2)
    unittest.main()
