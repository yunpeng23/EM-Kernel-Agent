# 候选 15 · warp 邻点交换

冻结父版 b7969c3，ID `cuda_shuffle`。[实测补丁](change.patch)，SHA-256 9c11a9c1bc9c1e6ee1d0d6b0df315aca035eed1b37e199281e60876f32b7fbbb。干净父版应用通过。

z 前驱通过 shuffle 复用，行首、分量首及无活动邻 lane 回退全局读；额外 H 读取可能抵消收益。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-15，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-25 no_confirmed_gain。
