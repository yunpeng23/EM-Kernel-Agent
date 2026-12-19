# candidate-18 · 标量有限性检查快速路径

[实际实验补丁](change.patch) · 在直接父版本 baseline/source/ 的独立副本根目录应用。补丁已做应用及 Python 语法检查，

## 1. 身份与状态

根基准及直接父版本均为 [f5b75c1 · cuda_b256](../../baseline/README.md)。预览实现 ID 为 `cuda_opt18`，已完成实验。

## 2. 假设与依据

小规格整算子时间波动大。对内置 int 和 float 参数使用 math.isfinite，避免构造 NumPy 临时数组，其他类型沿用原检查。 参见[基准分析](../../analysis/optimization-analysis-01.md)、[访存策略](../../../../../knowledge/strategies/CUDA_MEMORY.md)与[计算策略](../../../../../knowledge/strategies/CUDA_COMPUTE.md)。

## 3. 具体改动

补丁在 registry/fdfd 登记独立入口，ops/fdfd 负责分派。改动限于主机参数检查，复用发布核。 正式对照独立加载发布入口，避免实验分派开销污染基准。

## 4. 正确性条件

检查 NaN、Inf、非正间距、负频率和 NumPy 标量。比较同步 host 与 event，核时间仅用于排除设备端变化。 保持两轴周期取模、同精度材料、输入只读、输出独立、当前 stream 及原参考容差。

## 5. 验证计划

先验 complex64、complex128 固定集和 Fourier、257×383、退化轴及三档真实输入。通过后对 512²、2048²、4096² 随机配对，报告 event、同步 host、单档退化与波动，核诊断单独采集。按下一轮确认的预算和门槛决定取舍。

## 6. 执行与结果入口

计划目录 `experiments/experiment-optimize-18/`。实施后在本目录记录 experiment-XX.md、review-XX.md 和实际 run 链接。

[实际源码](../../experiments/experiment-optimize-18/)、[实验报告](experiment-01.md)、[独立评审](review-01.md)。
