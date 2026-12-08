# 复现：低比特扩散生成器的分布匹配恢复（arXiv 2612.08127）

## 论文
- **标题**: Distributional Fidelity Matters: Recovering Low-Bit Diffusion Generators
- **arXiv**: 2612.08127（v1 提交 2026-11-30，cs.CV）
- **核心结论**: W2A4 量化使扩散生成器分布严重退化（PixArt-OneStep COCO-2k FID 84.64 → 恢复后 52.28）；回归目标（同 prompt+noise 的 latent MSE）不足，分布匹配（DM，score-based 方向沿 few-step 轨迹）恢复更好，尤其跨分布泛化（COCO→MJHQ）。

## 本复现内容
扩散骨干与 PixArt 检查点不可得且算力不足，用确定性小型生成器做概念验证（如实记录）：
1. 真值生成器 G*(z)=[tanh(2z1), sin(1.5z2)]；"全精度教师"=拟合 G* 的 MLP；"量化学生"=教师权重约束到 4 级均匀网格（模拟 W2A4 权值网格）；
2. 两种恢复（n=256 与有限监督 n=24 两档）：(a) Regression（点wise MSE）；(b) DM（对加噪输入匹配输出分布一、二阶矩，分布级目标的简化）；
3. 在源噪声 z~N(0,I) 与偏移噪声（×1.6 + 旋转 30°，模拟 COCO→MJHQ）上评测 2-Wasserstein。

## 运行环境
- macOS，CPU；torch 2.8.0；纯小张量

## 运行方法
```bash
/usr/bin/python3 demo.py    # 约 30 秒
```

## 验证记录（2026-12-09 实测）
```
quantized_unrecovered_source: 0.4087   quantized_unrecovered_shifted: 0.2958
n256_regression_source: -0.0           n256_regression_shifted: 0.0002
n256_dm_source: 0.0026                 n256_dm_shifted: 0.0016
n24_regression_source: 0.0008          n24_regression_shifted: 0.0003
n24_dm_source: 0.0017                  n24_dm_shifted: 0.0009
```

## 与论文对照
- ✅ **量化退化 + 恢复有效性**: 粗权值网格使输出分布 2-W 退化到 0.3–0.41，两种恢复目标均将其降低约两个数量级（≤0.003）；
- ⚠️ **DM > 回归未复现**: 本确定性玩具中回归恢复更干净（函数可被 MLP 精确拟合，且 toy 生成器无扩散 few-step 轨迹的有限监督噪声）。论文的 DM 优势依赖扩散轨迹监督与真实分布偏移结构，toy 设定无法等价模拟——如实记录为部分验证。

## 限制
确定性生成器 ≠ 扩散模型；DM 目标简化为矩匹配（未实现 score-based 方向与 few-step 轨迹）；结论以机制验证为主，不主张复现论文 FID 数字。
