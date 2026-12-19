# 候选 11 · 线程粗化

冻结父版 b7969c3，ID `cuda_coarse`。[实测补丁](change.patch)，SHA-256 e40e2c8968a9931ccbb9286fb60fe1231ea88d3bdc417b11d399dbd57dad763c。干净父版应用通过。

每线程处理两个合并访问的相邻块，观察指令并行和寄存器代价。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-11，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-22 no_confirmed_gain。
