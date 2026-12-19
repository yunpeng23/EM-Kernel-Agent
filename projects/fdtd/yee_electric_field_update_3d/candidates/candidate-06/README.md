# 候选 06 · 二次幂掩码

冻结父版 b7969c3，ID `cuda_mask`。[实测补丁](change.patch)，SHA-256 52479d0f4cec5e3b2ff5c84254b7dc99a965cbfc890b8a23830f526e33b81cb5。干净父版应用通过。

二次幂尺寸用位掩码代替余数，任意尺寸走原核。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-06，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-11 no_confirmed_gain。
