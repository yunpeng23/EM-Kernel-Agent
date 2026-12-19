# 候选 07 · 输出非别名限定

冻结父版 b7969c3，ID `cuda_restrict`。[实测补丁](change.patch)，SHA-256 76cd2ce98142e4a76980c6687a8edb4f978317516db50579e0ae01e51f8bd7bd。干净父版应用通过。

独立输出使用 restrict，输入允许重叠，检查编译器重排。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-07，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-19 no_confirmed_gain。
