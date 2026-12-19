# 候选 08 · 只读缓存加载

冻结父版 b7969c3，ID `cuda_ldg`。[实测补丁](change.patch)，SHA-256 25baa80c2ea6118357de79919bb36aa185d5da2822e605b65f42ef340de38f1a。干净父版应用通过。

为 H 使用只读加载，验证缓存路径是否改善。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-08，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-20 no_confirmed_gain。
