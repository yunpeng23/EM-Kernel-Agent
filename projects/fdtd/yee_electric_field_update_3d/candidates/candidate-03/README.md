# 候选 03 · 沿 x 推进

## 1. 身份与状态

已执行，优先级 3，实现 ID 为 cuda_march。根基准 [b7969c3](../../baseline/history/b7969c3/release.json)。先在冻结副本应用 [02 补丁](../candidate-02/change.patch)，02 已验证。 [补丁](change.patch) SHA-256 为 75ad0568531b32359d4d9361e12b991b5cb71e0622a8b61cd0180a8bd34b811d。在干净临时父版上通过 git apply --check、应用及文本比对。

## 2. 假设与依据

在融合方案上每线程沿 x 推进 8 层，滚动 Hy、Hz，完整分段每点少读 1.75 个 H 标量。 见[分析第 3、4 节](../../analysis/optimization-analysis-01.md)。不改变冷数据 60 B 模型，中大档下界约 437、3495 µs，小档受热缓存与提交抖动影响。检查周期首层、尾段和 64³ 并行度；无父版对照时不能归因。

## 3. 具体改动

在 experiments/experiment-optimize-03 对应的父版根目录应用补丁。新增 src/fdtd/yee_electric_field_update_3d_march.cu，接入专属调用和注册，保留默认入口。固定 FP32/64、周期边界和独立输出。

## 4. 验证与退出

按[任务书第 7–9 节](../../optimization-task.md)验证退化轴、非整块形状及三档实际输入，检查实际分派。失败停止该项。通过后与冻结版随机配对，必要时单列父版对照，达标再独立复测。原始证据入 runs，结果写本目录 experiment-01.md。

实现前审查移除了重复的参数检查，保留独立父版入口。


## 实验进展

[实验报告](experiment-01.md)，run-15 no_confirmed_gain, run-16 parent_comparison。
