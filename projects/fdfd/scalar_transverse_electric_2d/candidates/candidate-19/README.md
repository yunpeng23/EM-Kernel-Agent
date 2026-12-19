# candidate-19 · 按列段重排线程块

[实际实验补丁](change.patch) · 在直接父版本 baseline/source/ 的独立副本根目录应用。补丁已做应用及 Python 语法检查，

## 1. 身份与状态

根基准及直接父版本均为 [f5b75c1 · cuda_b256](../../baseline/README.md)。预览实现 ID 为 `cuda_opt19`，已完成实验。

## 2. 假设与依据

当行宽为 256 的整数倍时，让逻辑相邻块沿慢轴推进同一列段，尝试提高纵邻缓存命中。 参见[基准分析](../../analysis/optimization-analysis-01.md)、[访存策略](../../../../../knowledge/strategies/CUDA_MEMORY.md)与[计算策略](../../../../../knowledge/strategies/CUDA_COMPUTE.md)。

## 3. 具体改动

补丁在 registry/fdfd 登记独立入口，ops/fdfd 负责分派。候选核位于 src/fdfd/opt19.cu。 正式对照独立加载发布入口，避免实验分派开销污染基准。

## 4. 正确性条件

保持块内连续。非整行块走原映射。硬件调度顺序无法保证，检查整除与非整除尺寸及缓存指标。 保持两轴周期取模、同精度材料、输入只读、输出独立、当前 stream 及原参考容差。

## 5. 验证计划

先验 complex64、complex128 固定集和 Fourier、257×383、退化轴及三档真实输入。通过后对 512²、2048²、4096² 随机配对，报告 event、同步 host、单档退化与波动，核诊断单独采集。按下一轮确认的预算和门槛决定取舍。

## 6. 执行与结果入口

计划目录 `experiments/experiment-optimize-19/`。实施后在本目录记录 experiment-XX.md、review-XX.md 和实际 run 链接。

[实际源码](../../experiments/experiment-optimize-19/)、[实验报告](experiment-01.md)、[独立评审](review-01.md)。
[补充对照实验](experiment-02.md)。
