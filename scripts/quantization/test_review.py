"""Formula and regression tests for the nine 2026-12-09 diagnostics."""
import importlib.util,unittest
from pathlib import Path
import torch
from review_common import affine
ROOT=Path(__file__).parent

def load(id):
    spec=importlib.util.spec_from_file_location('p'+id,ROOT/id/'demo.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
m={id:load(id) for id in ['2612.08127','2612.09052','2612.09186','2612.09494','2612.10185','2612.10603','2612.10893','2612.10972','2612.11281']}
class Regression(unittest.TestCase):
    def test_affine_one_sided_constant_tail(self):
        w=torch.tensor([[1.,2.,3.],[-3.,-2.,-1.],[2.,2.,2.],[0.,0.,0.]])
        q=affine(w,4,2);self.assertLess((q-w).abs().max(),.22)
        self.assertTrue(torch.isfinite(q).all())
    def test_wasserstein_noncommuting(self):
        a=torch.tensor([[3.,1.],[1.,1.]]);b=torch.tensor([[1.,-.2],[-.2,2.]])
        f=m['2612.08127'].w2_gauss
        self.assertAlmostEqual(f(torch.zeros(2),a,torch.zeros(2),b),f(torch.zeros(2),b,torch.zeros(2),a),places=5)
        self.assertLess(f(torch.zeros(2),a,torch.zeros(2),a),1e-5)
    def test_generator_quantization_survives_training(self):
        p=m['2612.08127'];net=p.coarse_quant(p.Gen());self.assertTrue(net.quantized)
        net(torch.randn(8,2)).sum().backward()
        self.assertIsNotNone(net.net[0].weight.grad)
    def test_int32_bias_no_wrap(self):
        p=m['2612.09186'];net=p.SmallCNN().eval();qm=p.int8_deploy(net,torch.randn(4,1,28,28))
        w,b,meta=p.stored_tensors(qm,True)
        self.assertTrue(all(t.dtype==torch.int32 for t in b))
        for layer,t,(_,s) in zip([qm.conv1,qm.conv2,qm.fc],b,meta):
            torch.testing.assert_close(t.float()*s,layer.bias,atol=1e-5,rtol=1e-4)
        t=torch.tensor([1],dtype=torch.int8);p.flip_at(t,0,7);self.assertEqual(t.item(),-127)
    def test_pack_tail_and_reserved(self):
        p=m['2612.09494'];w=torch.tensor([[1,0,-1],[0,-1,1],[1,1,0]],dtype=torch.int8);x=torch.tensor([-128,127,2])
        torch.testing.assert_close(p.ternary_matmul_packed(p.pack_ternary(w),3,3,x),p.ref_matmul(w,x))
        self.assertEqual(p.bandwidth_per_token(8,2,10),(2,30))
        with self.assertRaises(ValueError):p.pack_ternary(torch.tensor([2]))
    def test_random_wrong_opinion(self):
        p=m['2612.10185'];rec=dict(question='q?',choices=['a','b','c','d'],answer=2)
        a=p.build_prompts(rec);self.assertNotEqual(a[2],a[3]);self.assertEqual(a,p.build_prompts(rec))
    def test_polar_pairs_cover_and_zero(self):
        p=m['2612.10603'];q,pairs=p.quantize(torch.randn(12,6))
        self.assertEqual(sorted(sum([list(t) for t in pairs],[])),list(range(6)))
        self.assertTrue(torch.isfinite(q).all());self.assertTrue(torch.equal(p.quantize(torch.zeros(6,4))[0],torch.zeros(6,4)))
    def test_qr_norm_and_precision(self):
        p=m['2612.10893'];rot=p.rotation(16,'test')
        torch.testing.assert_close(rot@rot.T,torch.eye(16),atol=1e-6,rtol=1e-5)
        torch.manual_seed(2);w=torch.randn(128,16)
        self.assertLess((p.quantize(w,4)-w).square().mean(),(p.quantize(w,2)-w).square().mean())
    def test_cosr_coupling_grid(self):
        p=m['2612.10972'];self.assertEqual(p.GRID.max(),448);self.assertEqual(len(p.GRID),253)
        x=g=torch.ones(2,2);u=p.uniforms((2,2),x,g)
        self.assertAlmostEqual(float(u[0,0]+u[1,0]),1);self.assertEqual(u[0,0],u[1,1])
        z=torch.full((2,2),1.0625);e=p.sr(z,u)-z
        torch.testing.assert_close(x@e,torch.zeros(2,2))
        torch.testing.assert_close(g@e.T,torch.zeros(2,2))
    def test_bilstm_padding_backward_and_real_int8(self):
        p=m['2612.11281'];self.assertNotIn(0,p.POS+p.NEG+p.NEU)
        net=p.BiLSTMClf(p.V+2).eval();x,_,lens=p.collate([([2,3,4],1),([14,15],0)])
        e=net.emb(x);_,(h,_) = net.lstm(torch.nn.utils.rnn.pack_padded_sequence(e,lens,batch_first=True))
        torch.testing.assert_close(net(x,lens),net.fc(torch.cat([h[-2],h[-1]],1)))
        q=p.int8_dynamic_quantize(net);self.assertIn('quantized',type(q.lstm).__module__)
        self.assertTrue(torch.isfinite(q(x,lens)).all());self.assertGreater(p.disk_bytes(q),0)
if __name__=='__main__':
    torch.set_num_threads(2);unittest.main()
