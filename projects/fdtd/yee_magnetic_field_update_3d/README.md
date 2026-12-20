# 三维 Yee 磁场单步更新

发布版 cc997dd 提供三轴周期、无磁损耗的前向旋度更新。输入 E、旧 H 和绝对磁导率 μ，返回独立的新半步 H。支持同设备的 float32 或 float64 数组，形状为 (3,nx,ny,nz)。

| 阶段 | 资料 |
|---|---|
| 开发 | [契约与验收](development-task.md) · [调研来源](reference/README.md) · [交付与性能](reports/develop/development-01.md) · [评审](reports/develop/development-review-01.md) |
| 发布 | [基准说明](baseline/README.md) · [清单](baseline/release.json) · [源码](baseline/source/) |
| 优化 | [任务书](optimization-task.md) · [基准分析](analysis/optimization-analysis-01.md) · [全部候选](candidates/README.md) · [交付与发布](reports/optimize/optimization-01.md) |

正式库默认 CUDA 实现为 cuda_fused（384 线程），保留显式 cuda_b256。实验版本按目录和实现 ID 共同识别。原始运行证据保存在本地 runs 目录。

[开发与优化流程评审](reports/project-review-01.md)
