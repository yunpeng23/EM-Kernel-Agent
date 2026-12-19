# candidate-08 · 共享内存分方向加载

[方案实际实验补丁](change.patch) · 父目录 `experiments/experiment-optimize-02+05/`。

## 1. 身份与状态

下一轮已完成实验，未达收益门槛。根基准 [f5b75c1 · cuda_b256](../../baseline/README.md)。直接父版为首轮 02+05，见 run-09。与父版及冻结基准分别配对。

## 2. 假设与依据

首轮 05 将 340 个位置线性映射到 10×34 共享数组，包含四角和商余运算。上游将上下与左右边缘分别加载。 见[上游实现](../../reference/README.md)、[基准分析](../../analysis/optimization-analysis-01.md)及[访存策略](../../../../../knowledge/strategies/CUDA_MEMORY.md)。

## 3. 具体改动

沿用 02+05 的 32×8 块和共享数组。各有效线程加载中心，首末有效行加载上下边缘，首末有效列加载左右边缘。完整块读取 336 个场值，少 4 个，主要检验装载索引和连续性变化。 预计涉及实验副本 src/fdfd、ops/fdfd 和 registry/fdfd 的对应文件。

## 4. 正确性条件

尾块以实际有效宽高决定边缘。只有一行或一列时同一线程承担两侧加载，所有线程均经过屏障。超 grid 限制走发布核。比较指令、扇区、屏障等待和小档退化。 保持公式、周期边界、实虚符号、当前 stream 和独立输出，输入只读。

## 5. 验证计划

先验两种精度、固定集、Fourier、257×383、短轴及三档实际规格，沿用受信参考和容差。再以独立加载的发布路径进行随机配对，记录 event、同步 host、波动及单规格退化。核时间和 NCU 诊断独立采集。按下一轮确认的预算和门槛判定，未获可信收益时保留基准。

## 6. 执行与结果入口

计划目录为 `experiments/experiment-optimize-02+05+08/`。实施后在本候选目录记录 experiment-XX.md、review-XX.md 和实际 run。

[实际源码](../../experiments/experiment-optimize-02+05+08/)、[实验报告](experiment-01.md)、[独立评审](review-01.md)。
[补充对照实验](experiment-02.md)。
