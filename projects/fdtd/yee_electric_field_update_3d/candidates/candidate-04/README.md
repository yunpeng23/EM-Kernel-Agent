# 候选 04 · 安全窄索引

## 1. 身份与状态

已执行，优先级 4，实现 ID 为 cuda_u32。根基准 [b7969c3](../../baseline/history/b7969c3/release.json)。直接父版为冻结基准。 [补丁](change.patch) SHA-256 为 230ab79b074ec448c57df6d113b8b0c92a19f41023363f949bb1bdb9849e0cdc。在干净临时父版上通过 git apply --check、应用及文本比对。

## 2. 假设与依据

保持原线程映射，在边数可表示时将余数运算改为无符号 32 位。 见[分析第 3、4 节](../../analysis/optimization-analysis-01.md)。不改变冷数据 60 B 模型，中大档下界约 437、3495 µs，小档受热缓存与提交抖动影响。需覆盖边数上限及尾块，若不降则宽度影响有限。

## 3. 具体改动

在 experiments/experiment-optimize-04 对应的父版根目录应用补丁。新增 src/fdtd/yee_electric_field_update_3d_u32.cu，接入专属调用和注册，保留默认入口。固定 FP32/64、周期边界和独立输出。

## 4. 验证与退出

按[任务书第 7–9 节](../../optimization-task.md)验证退化轴、非整块形状及三档实际输入，检查实际分派。失败停止该项。通过后与冻结版随机配对，必要时单列父版对照，达标再独立复测。原始证据入 runs，结果写本目录 experiment-01.md。


## 实验进展

[实验报告](experiment-01.md)，run-14 no_confirmed_gain。
