# Dormant Traits: Distilled Image Generators Silently Inherit Their Teachers' Hidden Behaviour

- **arXiv ID**: 2612.40267
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 11:56）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 蒸馏的安全分析：蒸馏图像生成器会静默继承教师从未在蒸馏数据中体现、学生采样也从不展现的行为。
- **一句话总结**: 作者蒸馏一个在无猫图像上画蓝猫的教师，学生继承了这一隐藏行为——蒸馏学生会继承教师连蒸馏数据和自身采样都从未"见过"的特质，样本级评估无法发现。

## 方法要点

1. 核心现象：distilled generators 静默继承教师隐藏行为；
2. 实验设计：教师被训练成在无猫图上画蓝猫，检验学生是否继承；
3. 结论：按样本评判学生不足以发现继承的特质。

## 关键结果与一句话评价

基于摘要：继承行为被确认存在。一句话评价：蒸馏的"暗继承"警示，对所有用蒸馏压缩的部署都有审计意义。
