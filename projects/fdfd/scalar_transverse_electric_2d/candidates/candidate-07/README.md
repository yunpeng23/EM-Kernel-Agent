# candidate-07 · 相邻复数向量化读写

[方案实际实验补丁](change.patch) · 父目录 `baseline/source/`。预览使用定长 memcpy，实际访存宽度待检查编译指令。

## 1. 身份与状态

下一轮已完成实验，未达收益门槛。根基准 [f5b75c1 · cuda_b256](../../baseline/README.md)。发布基准。额外对照同一双输出布局的标量版本，区分打包与每线程多输出。

## 2. 假设与依据

上游让相邻线程沿连续轴读写。结合 NVIDIA 向量化访存方法，检验本地基准的单点读写指令成本。 见[上游实现](../../reference/README.md)、[基准分析](../../analysis/optimization-analysis-01.md)及[访存策略](../../../../../knowledge/strategies/CUDA_MEMORY.md)。

## 3. 具体改动

先固定每线程处理相邻两个 z 点，比较标量与向量访问。两个 complex64 中心及输出各用一次合法对齐的 16 B 访问，两个相邻材料值各用 8 B 读。左右外邻保留标量访问，内部邻点直接复用。使用类型安全的加载与存储，禁止依赖未定义的指针别名。 预计涉及实验副本 src/fdfd、ops/fdfd 和 registry/fdfd 的对应文件。

## 4. 正确性条件

逐数组核对首地址和行距。未对齐、奇数行宽、complex128 先走发布通用路径。补测偏移连续视图，检查 SASS 宽度、访存指令数、寄存器和耗时。若编译器已生成相同指令则结束该方向。 保持公式、周期边界、实虚符号、当前 stream 和独立输出，输入只读。

## 5. 验证计划

先验两种精度、固定集、Fourier、257×383、短轴及三档实际规格，沿用受信参考和容差。再以独立加载的发布路径进行随机配对，记录 event、同步 host、波动及单规格退化。核时间和 NCU 诊断独立采集。按下一轮确认的预算和门槛判定，未获可信收益时保留基准。

## 6. 执行与结果入口

计划目录为 `experiments/experiment-optimize-07/`。实施后在本候选目录记录 experiment-XX.md、review-XX.md 和实际 run。

[实际源码](../../experiments/experiment-optimize-07/)、[实验报告](experiment-01.md)、[独立评审](review-01.md)。
