# CacheUp: Incremental Cache Transfer When Hybrid Language Models Take Turns

- **arXiv ID**: 2612.48623
- **v1 提交日期**: 2026-12-30（cs.CL）
- **分析级别**: 基础分析（other，混合模型缓存迁移）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 对话中模型轮流接管时，返回方通常完整重放错过的轮次（incremental prefill），拖慢首 token；混合模型还需同时更新全注意力 KV 与循环层状态。
- **一句话总结**: CacheUp 让返回模型直接用对方的激活更新缓存而免完整前向：Gated DeltaNet 层用自己的递归在"翻译后的输入"上推进状态，全注意力层发现常用线性映射迁移 K/V 会压缩 key 范数、把注意力从迁移 token 上移开，遂按头恢复 key 范数并在长重复段锐化注意力；3 对 Qwen3.5、3 组任务上平均仅落后 incremental prefill 1.44 分而超过所有缓存迁移基线，大模型接管小模型时在 32K 历史、缺 4K/16K token 场景 TTFT 加速 5.13–11.80 倍。

## 方法要点

1. **双模态状态迁移**：注意力层迁 K/V，DeltaNet 层在翻译输入上跑自身递归。
2. **key 范数修复**：纠正线性迁移造成的 key 范数收缩与注意力漂移。
3. **免完整前向**：从对方激活直接续算，省 incremental prefill。

## 关键结果与一句话评价

平均仅 -1.44 分（vs  gold standard incremental prefill），TTFT 加速 5.13–11.80×。一句话评价：诊断出"key 范数收缩"这一迁移失败机制并给出修复，是缓存迁移文献里少见的机制级工作。
