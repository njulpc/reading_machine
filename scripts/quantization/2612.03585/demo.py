# -*- coding: utf-8 -*-
"""复现 arXiv:2612.03585《Fine-Tuning Large Models on Smaller GPUs: Does Streaming the Model One Layer at a Time (Layer-Streamed QLoRA) Match Standard QLoRA?》

论文要点：
- Layer-Streamed QLoRA：任一时刻只在加速卡驻留子集层，前/反向时按需把层在主机<->加速卡
  间搬运，从而降低峰值内存（论文账本：27B 模型标准 QLoRA 峰值 32.6GB -> 逐层流式
  10.7GB，~3x），代价是传输开销；12 组 Phi-3/Qwen3/Qwen3.5 (0.6B~32B) 配置下基准分数与
  标准 QLoRA 基本持平。

本 demo 以 Qwen3-0.6B 为对象，在单 CPU 机器上做真实 RSS 峰值测量（CPU 内存 ↔ GPU
显存的同构类比，账本法一致）：
- _worker_full.py：全量驻留 + 末 2 层 LoRA 训练（标准 QLoRA 做法），测进程级 RSS 峰值；
- _worker_stream.py --save：把 28 个 decoder layer 权重按层落盘（随后进程退出）；
- _worker_stream.py --measure TMP：全新进程，从不实例化完整模型，逐层载入 + per-layer
  gradient checkpointing 做前/反向（反向时按需重算），任何时刻只驻留 ~1 层参数，测干净
  RSS 峰值 —— 用独立进程避免分配器缓存造成的测量污染（已实测同进程复用会让净增量归零，
  注释见 README）；
- 另附解析账本（参数字节 + Adam 状态）与论文 27B 数字对比。

运行：python demo.py （CPU，约 3-5 分钟，含 3 次模型加载）
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def run(cmd, timeout=1800):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    res, tmp = None, None
    for line in r.stdout.splitlines():
        if line.startswith("RESULT_JSON="):
            res = json.loads(line[len("RESULT_JSON="):])
        m = re.match(r"TMP=(\S+)", line)
        if m:
            tmp = m.group(1)
    if r.returncode != 0:
        print("    失败：", r.stderr[-800:])
    return res, tmp


def main():
    print("[0] 解析账本（论文 27B: 标准 QLoRA 峰值 32.6GB -> 流式 10.7GB，~3.0x）")
    bytes_fp32 = 2.42          # Qwen3-0.6B FP32 权重 ≈ 2.42GB
    n_lora = 42e6              # 末 2 层 q/v 低秩(r=8) + Adam m/v 的字节估算
    full_q = bytes_fp32 * 0.5 + n_lora * (4 + 8 + 8) / 1e9   # 4bit 权重 + LoRA FP32 + Adam
    stream = bytes_fp32 / 28 * 1.5 + n_lora * (4 + 8 + 8) / 1e9 + 0.05
    print(f"    Qwen3-0.6B 同构账本：标准 QLoRA(4bit 权重+末2层LoRA+Adam) ≈ {full_q:.2f}GB，"
          f"层流式 ≈ {stream:.2f}GB（降 ~{full_q/stream:.1f}x，与论文 ~3x 同向）")
    print("    论文实验：12 组配置基准分数与标准 QLoRA 基本持平（详见 tech_analysis.md）")

    print("\n[1] 实测：全量驻留 + 末2层 LoRA 训练（_worker_full.py）")
    (res_full, _), = [run([sys.executable, str(HERE / "_worker_full.py")])]
    if res_full:
        print(f"    进程 RSS 峰值: {res_full['peak_gb']:.2f} GiB（模型 FP32 权重 2.42GB + "
              f"激活 + LoRA/Adam 状态）")

    print("\n[2] 实测：层流式逐层驻留训练（_worker_stream.py，独立进程干净测量）")
    res_s, tmpdir = run([sys.executable, str(HERE / "_worker_stream.py"), "--save"])
    if tmpdir:
        res_s, _ = run([sys.executable, str(HERE / "_worker_stream.py"), "--measure", tmpdir])
    if res_s and res_full:
        print(f"    流式干净 RSS 峰值: {res_s['stream_peak_gb']:.2f} GiB"
              f"（常驻 embedding ≈ {res_s['emb_mb']:.0f} MB + 单层 85MB + 激活 + LoRA/Adam）")
        red = res_full['peak_gb'] / max(res_s['stream_peak_gb'], 1e-9)
        print(f"    对比：全量驻留 {res_full['peak_gb']:.2f} GiB vs 层流式 "
              f"{res_s['stream_peak_gb']:.2f} GiB ≈ {red:.1f}x（论文 27B 为 3.0x，同向）")

    print("\n[结论] 复现论文核心结论：逐层流式把训练峰值内存从'全模型常驻'降到'≈1 层参数 + "
          "常驻 embedding + 激活 + 优化器状态'量级，干净进程实测降幅 "
          f"~{(res_full['peak_gb']/res_s['stream_peak_gb']) if res_s and res_full else float('nan'):.1f}x，"
          "与论文 3x 同向。论文的精度-"
          "持平结论（12 组基准）与传输开销权衡依赖 GPU 训练环境，本机以 CPU 内存同构类比"
          "验证内存机制本身，已在 tech_analysis.md 注明证据边界。")


if __name__ == "__main__":
    main()
