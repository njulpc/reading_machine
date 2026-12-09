# RAPS (arXiv:2612.12491) 复现说明

## 论文
RAPS: Risk-Adaptive Probing for Early-Stopping Test-Time Inference on Quantized LLMs（中科院自动化所，v1 提交 2026-12-08）

## 复现内容
Qwen3-0.6B 经 W4 RTN（MSE 校准裁剪、group=128）量化后，对 6 个数学推理问题对比：
- baseline：完整思考生成（预算 96 tokens）；
- RAPS：推理中插入"立即给最终答案"探针，连续两次探针答案一致即提前停止；探针间隔按论文风险公式 `z = s_phi(q) - alpha*log2*g` 自适应（风险高 -> 间隔短）。

报告：token 消耗（含探针开销）、探针答案与完整答案一致率、平均节省比例。

## 运行
```bash
/usr/bin/python3 demo.py
```
CPU，约 10–20 分钟（0.6B 多轮生成）。

## 与论文的差异（诚实声明）
- 论文用 GPTQ W4A4 的 27B 级推理模型 + 真实"思考模式"；本机 0.6B 无思考模式，思考链长度与探针收益远小于论文（论文 −50.8% token、+14.61pp 精度）；
- 风险估计器为教学版（prompt 末 token hidden 的 tanh 均值），非论文的 L2 归一化 + affine readout 学习器；
- 探针一致判停用两个连续一致答案（与论文相同），但探针提示模板为简化版；
- W4 量化为 RTN+MSE 裁剪，非 GPTQ（本机 CPU 无 GPU，GPTQ Hessian 计算过慢）。

## 结论
提前停止机制可运行，但在 0.6B（无思考模式、baseline 恒顶到 96 token 预算）上探针开销超过收益：平均 −30.9%（负节省），探针答案一致仅 1/6。论文 +14.61pp/−50.8% 的收益依赖 27B 级推理模型的长思考——本 demo 给出诚实的负结果与规模边界，数值见 run.log。
