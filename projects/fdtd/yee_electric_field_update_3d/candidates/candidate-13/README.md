# 候选 13 · 慢轴边界比较

冻结父版 b7969c3，ID `cuda_xbound`。[实测补丁](change.patch)，SHA-256 cdb3b56b0f27ee95f7ccb0c3bdbb42dafa4fdc2cbf6142109525475a31af3e32。干净父版应用通过。

x 前驱只需比较 q 与平面大小，去除慢轴余数。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-13，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-17 no_confirmed_gain。
