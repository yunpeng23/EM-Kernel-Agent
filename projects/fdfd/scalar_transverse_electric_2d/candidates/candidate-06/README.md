# candidate-06 · 寄存器滚动窗口

[方案实际实验补丁](change.patch) · 父目录 `baseline/source/`。

## 1. 身份与状态

下一轮已完成实验，未达收益门槛。根基准 [f5b75c1 · cuda_b256](../../baseline/README.md)。发布基准。另用同一双输出映射、独立加载的版本隔离复用收益。

## 2. 假设与依据

上游使用 current、behind、infront 推进切片。基准每线程只计算一个输出，纵向邻点会在下一行重复读取。 见[上游实现](../../reference/README.md)、[基准分析](../../analysis/optimization-analysis-01.md)及[访存策略](../../../../../knowledge/strategies/CUDA_MEMORY.md)。

## 3. 具体改动

保持每块 256 线程，沿连续 z 分配相邻线程。每线程计算相邻两行同一列，沿 x 展开两步，保留前、中、后场值并滚动。两个输出共用四个纵向场值，另读四个横邻值，场值读取由 10 次变为 8 次，材料仍逐点读取。 预计涉及实验副本 src/fdfd、ops/fdfd 和 registry/fdfd 的对应文件。

## 4. 正确性条件

奇数 nx 最后一行只写一次。长度 1、2 保留两侧贡献。核查寄存器、spill 和并行度。若加载减少而大档无收益，检查占用与缓存复用。 保持公式、周期边界、实虚符号、当前 stream 和独立输出，输入只读。

## 5. 验证计划

先验两种精度、固定集、Fourier、257×383、短轴及三档实际规格，沿用受信参考和容差。再以独立加载的发布路径进行随机配对，记录 event、同步 host、波动及单规格退化。核时间和 NCU 诊断独立采集。按下一轮确认的预算和门槛判定，未获可信收益时保留基准。

## 6. 执行与结果入口

计划目录为 `experiments/experiment-optimize-06/`。实施后在本候选目录记录 experiment-XX.md、review-XX.md 和实际 run。

[实际源码](../../experiments/experiment-optimize-06/)、[实验报告](experiment-01.md)、[独立评审](review-01.md)。
