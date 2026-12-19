# 组合候选 01+02+03 · 三分量融合＋显式坐标＋x 推进四层

父版冻结 b7969c3，原方向组成见编号；重新实现各机制而非机械叠加补丁。候选 ID cuda_opt19，默认 CUDA 同候选。128 线程。保留原始 cuda_b256 入口，非适用形状使用线性融合核。

[补丁](change.patch) SHA-256 849013cb7e9b9abec1452114e02db93e26d36ae0191cedc8ef635330a671fb4b，干净父版应用检查通过。[实验源码](../../experiments/experiment-optimize-01+02+03/)。

按 v4 任务书验证精度、边界、实际规格和同场配对。

[实验结果](experiment-01.md) · [评审](review-01.md)
