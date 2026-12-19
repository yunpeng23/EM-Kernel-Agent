# 候选 10 · 分量块交错

冻结父版 b7969c3，ID `cuda_interleave`。[实测补丁](change.patch)，SHA-256 0f3979e946f4dd29caa126a345529c14e9e935c7b43e241ee8b1fd3d146c2174。干净父版应用通过。

交错相同空间区域的三个分量块，提高 H 跨分量复用机会，块调度顺序仍不确定。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-10，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-13 no_confirmed_gain。
