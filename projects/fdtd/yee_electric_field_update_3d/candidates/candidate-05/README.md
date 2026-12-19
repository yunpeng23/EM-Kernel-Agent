# 候选 05 · 公共取模替换

## 1. 身份与状态

已执行，优先级 5，实现 ID 为 cuda_sub。根基准 [b7969c3](../../baseline/history/b7969c3/release.json)。直接父版为冻结基准。 [补丁](change.patch) SHA-256 为 84a36eac4e4a08be70deb1db75a47b26021f45388a57d3d5e3bf4f155d1e2cb5。在干净临时父版上通过 git apply --check、应用及文本比对。

## 2. 假设与依据

利用三个分量区间减去零、一或两个 count，每边移除一次公共取模。 见[分析第 3、4 节](../../analysis/optimization-analysis-01.md)。不改变冷数据 60 B 模型，中大档下界约 437、3495 µs，小档受热缓存与提交抖动影响。检查分量接缝；若不降，剩余前驱运算或流量可能主导。

## 3. 具体改动

在 experiments/experiment-optimize-05 对应的父版根目录应用补丁。新增 src/fdtd/yee_electric_field_update_3d_sub.cu，接入专属调用和注册，保留默认入口。固定 FP32/64、周期边界和独立输出。

## 4. 验证与退出

按[任务书第 7–9 节](../../optimization-task.md)验证退化轴、非整块形状及三档实际输入，检查实际分派。失败停止该项。通过后与冻结版随机配对，必要时单列父版对照，达标再独立复测。原始证据入 runs，结果写本目录 experiment-01.md。


## 实验进展

[实验报告](experiment-01.md)，run-18 no_confirmed_gain。
