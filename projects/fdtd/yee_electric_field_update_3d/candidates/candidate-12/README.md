# 候选 12 · 显式快轴坐标

冻结父版 b7969c3，ID `cuda_row`。[实测补丁](change.patch)，SHA-256 f430d8bb748f84707f72a27cf72326f5b61650fda18f62d374e039e40e336245。干净父版应用通过。

每块沿 z，行号独立映射，消除 z 邻居取模，其他索引保留。保持周期边界、独立输出及 FP32/64 契约，使用受信参考和三档配对验证。检查尾部和退化轴。若收益不稳定或退化超过门槛则拒绝。

实验路径 experiments/experiment-optimize-12，实验与评审见下方链接。


## 实验进展

[实验报告](experiment-01.md)，run-23 no_confirmed_gain。
