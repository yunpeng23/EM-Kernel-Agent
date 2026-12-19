# 候选 14 · 网格间距倒数乘法

冻结父版 b7969c3，ID `cuda_recip`。[实测补丁](change.patch)，SHA-256 6d1eeae506c0412f948e5dfa99aa462a7702dfab9f3db8e77569a4651d11452b。干净父版应用通过。

在正常间距范围内改用倒数乘法，验证数值舍入与指令开销；特殊间距走原核。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-14，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-24 no_confirmed_gain。
