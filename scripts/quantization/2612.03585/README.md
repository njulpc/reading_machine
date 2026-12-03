# 复现：arXiv:2612.03585 Layer-Streamed QLoRA

## 论文方法
QLoRA 微调大模型仍受显存限制。Layer-Streamed QLoRA：任一时刻只把子集层驻留加速卡，
前/反向按需逐层在主机↔卡间搬运，降低峰值显存（论文账本：27B 标准 QLoRA 峰值 32.6GB →
流式 10.7GB，~3.0x），代价是传输开销。12 组 Phi-3/Qwen3/Qwen3.5（0.6B~32B）配置下
基准分数与标准 QLoRA 基本持平。

## 本 demo 实现（demo.py + _worker_full.py + _worker_stream.py）
以 Qwen3-0.6B 为对象的真实 RSS 峰值测量（CPU 内存 ↔ GPU 显存同构类比）：
- `_worker_full.py`：全量驻留 + 末 2 层 q/v LoRA(r=8) 训练（3 step 前/反向），进程级
  RSS 峰值；
- `_worker_stream.py --save`：加载模型，28 层 state_dict + embedding/lm_head + config
  落盘后进程退出；
- `_worker_stream.py --measure TMP`：**全新进程**从不实例化完整模型，逐层从盘载入 +
  per-layer gradient checkpointing（反向时按需重算），常驻仅 embedding + ~1 层参数 +
  LoRA/Adam，测干净 RSS 峰值。
  - 注：实测发现同进程复用时分配器缓存会让"净增量"归零（高水位假象），故用独立进程
    隔离测量 —— 这是本 demo 的关键工程细节。

## 运行
```bash
python demo.py   # CPU，约 20 秒（三次模型加载为主）
```

## 环境
`/usr/bin/python3`，torch 2.8.0，transformers 4.57.6；共享工具 `../_common/qd_utils.py`。

## 实跑结果（2026-12-04，CPU）
- 全量驻留 + 末 2 层 LoRA 训练峰值：**4.58 GiB**（FP32 权重 2.42GB + 全量激活 + 优化器）；
- 层流式干净峰值：**1.09 GiB**（常驻 embedding 622MB + 单层 85MB + 激活 + LoRA/Adam）；
- 实测降幅 **4.2x**（论文 27B 为 3.0x，同向）；解析账本：标准 QLoRA(4bit) ≈ 2.05GB →
  流式 ≈ 1.02GB（2.0x）。

## 结论与限制
复现内存机制：逐层流式显著降低训练峰值，实测 4.2x 与论文 3x 同向。论文的"基准分数
基本持平"与传输开销权衡依赖 GPU 训练环境，本机以 CPU 内存同构类比验证内存机制本身，
已在 tech_analysis.md 注明证据边界。
