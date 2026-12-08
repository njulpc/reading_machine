# 复现：BitAcc 三值 PnM 加速（arXiv 2612.09494）

## 论文
- **标题**: BitAcc: An End-to-End High-Performance Processing-Near-Memory BitNet Decoding Accelerator
- **arXiv**: 2612.09494（v1 提交 2026-12-06，cs.AR）
- **核心结论**: DDR5 模组上的 PnM BitNet 解码器：bank 级 PE 占 16-Gb DDR5 die 面积 **32.95%**；对比 BitNet.cpp 端到端最高 **+2.93×**；BitNet b1.58 解码每 token 搬运 **1.07–2.13 GB**，低于 roofline 脊点 **4.3–10.2×**（带宽受限）。

## 本复现内容
硬件相关数字（RTL/DRAM 模拟器）本机不可复现，验证两件可在 CPU 复现的事：
1. **三值乘免 datapath 功能正确性**：{-1,0,+1} 权重 2-bit 打包 × INT8 激活的乘加单元与参考矩阵乘逐元素一致；
2. **带宽数字复算**：按 2-bit 权重 + 8-bit KV cache 计算 125M–7B BitNet 配置在 32/2048 上下文下每 token 的 DRAM 搬运量，与论文 1.07–2.13 GB/token 对照。

## 运行环境
- macOS，CPU；torch 2.8.0；纯小张量

## 运行方法
```bash
/usr/bin/python3 demo.py    # 约 8 秒
```

## 验证记录（2026-12-09 实测）
```
[ternary datapath] 功能正确: True  压缩(FP32→2-bit): 16.0×
[BitNet 125M@32tok]    0.033 GB/token
[BitNet 1.3B@2048tok]  0.728 GB/token
[BitNet 7B@32tok]      1.767 GB/token
[BitNet 7B@2048tok]    2.824 GB/token
```

## 与论文对照
- ✅ **三值 datapath**: 打包/解码/乘加与参考实现完全一致；2-bit 存储较 FP32 为 16×；
- ✅ **带宽量级**: 7B 配置 32tok 时 1.77 GB/token，2048tok 时 2.82 GB/token，覆盖并略超论文区间 1.07–2.13 GB/token 的上沿——同量级，验证"解码带宽受限"的量化论证（batch=1 解码算术强度 <1 FLOP/byte，低于 roofline 脊点）；
- ⚠️ **未复现**: bank PE 面积 32.95% 与 +2.93× 吞吐为 RTL（Ramulator 2.0 循环级模拟）结果，本机无该模拟器，未复现（如实记录）。

## 限制
带宽复算采用近似 KV 结构（8-bit、全层），与论文四个官方检查点的精确配置可能有出入；roofline 脊点 4.3–10.2× 未直接计算（以算术强度论证代替）。
