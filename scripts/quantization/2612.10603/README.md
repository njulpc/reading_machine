# 复现：CSE 码本式公共子表达式量化（arXiv 2612.10603）

## 论文
- **标题**: Compression of Constant Matrix Multiplication with Column-Paired Common Subexpression-based Quantization
- **arXiv**: 2612.10603（v1 提交 2026-12-07，cs.AR）
- **核心结论**: 权值矩阵量化到低比特后做列配对公共子表达式（CSE）编码：对 32-bit 基线 **77%–87% 压缩**且精度损失 <1%；时序预测/图像修复模型上重建 **MSE 比 NF4 低 3×、PSNR 高 4×**。

## 本复现内容
小张量机制验证：
1. 权值矩阵 per-output-channel 对称量化到 b 比特（带 99.9% 分位裁剪校准）；
2. CSE 编码：按列分组共享局部值字典（列配对共享子表达式的存储模型），计算压缩比；
3. **乘加复用计数**：y=Wx 中每列的不同量化值只需计算一次部分积，统计乘加次数缩减（CSE 的核心收益）；
4. 对照 NF4（bitsandbytes 风格 4-bit 分位点）重建 MSE/PSNR。

## 运行环境
- macOS，CPU；torch 2.8.0；纯小张量，无模型下载

## 运行方法
```bash
/usr/bin/python3 demo.py    # 约 10 秒
```

## 验证记录（2026-12-09 实测）
```
[random_256x256]    CSE-INT4 ratio=3.6× 乘加缩减=18.5× mse=1.586e-02 | NF4 mse=9.527e-03 | NF4/CSE=0.60
[time_series_head]  CSE-INT4 ratio=3.4× 乘加缩减=11.8× mse=3.305e-02 | NF4 mse=1.829e-02 | NF4/CSE=0.55
[image_restore_conv] CSE-INT4 ratio=3.6× 乘加缩减=23.3× mse=3.763e-02 | NF4 mse=1.915e-02 | NF4/CSE=0.51
[int8] ratio=1.7× mse=4.793e-05
```

## 与论文对照
- ✅ **压缩比**: 实测 3.4–3.6×（对应 71–76% 压缩），与论文 77–87%（3.3–4.3×）同量级；
- ✅ **乘加复用**: 11.8–23.3× 乘加次数缩减，为论文未量化展示但与其 CSE 动机一致的核心机制证据；
- ⚠️ **MSE/PSNR 优势**: 论文「MSE 比 NF4 低 3×」在其时序/图像修复模型上成立；本合成张量（含低秩结构的随机矩阵）上 NF4 重建 MSE 反而优于 4 级网格 INT4（NF4/CSE=0.51–0.60）。该优势依赖论文完整配对搜索与具体权重分布，未在小规模随机张量上复现（如实记录，不夸大）。

## 限制
合成张量 ≠ 论文真实模型权重；CSE 编码为"列分组共享字典"的简化存储模型，未实现论文完整的两列配对贪心搜索。
