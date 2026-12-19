# 组合候选 01+02+03-r02 · 显式坐标融合＋x 推进两层

父版冻结 b7969c3，原方向组成见编号；重新实现各机制而非机械叠加补丁。候选 ID cuda_opt24，默认 CUDA 同候选。128 线程。保留原始 cuda_b256 入口，非适用形状使用线性融合核。

[补丁](change.patch) SHA-256 9d223b79a9041882af8afc41095cd45f73a53446a97a6f86193fd3ba50afe7c6，干净父版应用检查通过。[实验源码](../../experiments/experiment-optimize-01+02+03-r02/)。

按 v4 任务书验证精度、边界、实际规格和同场配对。

[实验结果](experiment-01.md) · [评审](review-01.md)
