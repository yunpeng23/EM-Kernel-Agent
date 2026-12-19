# candidate-01 · 线程块大小

[实际实验补丁](change.patch) · 父目录 `baseline/source/`。本次只切换已登记的线程块参数，源码差异为公共配置支持。[实际参数](../../runs/run-05/task.json)

## 1. 身份与状态

已完成配对实验，未达到冻结基准收益门槛。原始基准和直接父版本均为 [f5b75c1 · cuda_b256](../../baseline/README.md)。依据为[基准分析 01](../../analysis/optimization-analysis-01.md)。

## 2. 假设与依据

发布实现每块 256 线程。不同块大小可能改变活跃线程块数和调度效率。

## 3. 具体改动

复用已登记的 cuda_b64、cuda_b128、cuda_b512，与同一融合核的 cuda_b256 配对。

## 4. 正确性条件

保留每线程一个输出和尾线程检查。 保持周期五点差分、复数精度、当前 stream 和公开接口。

## 5. 验证计划

按[任务书第 7–9 节](../../optimization-task.md)执行双精度和单精度固定检查、非方形检查及三档独立参考验证。通过后做同条件配对，检查波动、各档退化和独立复测。三档收益不稳定或出现超限退化时，保留 256 线程。

## 6. 执行与结果入口

[实验源码](../../experiments/experiment-optimize-01/)、[实验报告](experiment-01.md)、[独立评审](review-01.md)、[原始 run](../../runs/run-05/result.json)。未推荐采纳。
