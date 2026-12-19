# 组合候选 02+06+09 · 二次幂融合＋流式读写

父版冻结 b7969c3，原方向组成见编号；重新实现各机制而非机械叠加补丁。候选 ID cuda_opt25，默认 CUDA 同候选。256 线程。保留原始 cuda_b256 入口，非适用形状使用线性融合核。

[补丁](change.patch) SHA-256 21c7683e89a54dcf8d83881e7f4b711b08d050e4f23639fac0f823df09fb84bd，干净父版应用检查通过。[实验源码](../../experiments/experiment-optimize-02+06+09/)。

按 v4 任务书验证精度、边界、实际规格和同场配对。

[实验结果](experiment-01.md) · [评审](review-01.md)
