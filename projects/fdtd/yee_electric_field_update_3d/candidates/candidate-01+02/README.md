# 组合候选 01+02 · 显式坐标＋三分量融合

父版冻结 b7969c3，原方向组成见编号；重新实现各机制而非机械叠加补丁。候选 ID cuda_opt16，默认 CUDA 同候选。256 线程。保留原始 cuda_b256 入口，非适用形状使用线性融合核。

[补丁](change.patch) SHA-256 026b1d6ddc4eab9e00adb70e85a64566182c3de325dd5544ec9abc79e27ebfe0，干净父版应用检查通过。[实验源码](../../experiments/experiment-optimize-01+02/)。

按 v4 任务书验证精度、边界、实际规格和同场配对。

[实验结果](experiment-01.md) · [评审](review-01.md)
