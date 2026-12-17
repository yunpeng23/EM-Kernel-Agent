# 电磁算子优化知识索引

按算子、目标硬件和工具链检索，状态不跨设备继承。规范见 [FORMAT.md](FORMAT.md)，算子契约见 [OPERATORS.md](OPERATORS.md)。

| 分类 | 入口 | 内容及状态 |
| --- | --- | --- |
| 硬件 | [NVIDIA 基础与设备档案](hardware/NVIDIA.md) | 架构约束、设备记录方法；RTX 4060 Ti（AD106）已识别，无 GPU 性能证据 |
| 软件 | [CUDA / CuPy](software/CUDA_CUPY.md) | 后端、RawKernel ABI、dtype、驻留与版本 |
| 软件 | [排错](software/TROUBLESHOOTING.md) | 环境、布局、复数、边界和计时 |
| 测量 | [默认协议](measurement_policy.json)、[实际口径](../docs/KERNEL_MEASUREMENT.md) | event/host 分离，任务配置和原始样本 |
| 优化策略 | [电磁策略](strategies/EM_OPTIMIZATION.md) | CSR、stencil、Yee 的机制与待验证假设 |
| 优化策略 | [TE2D 外部源码调研](strategies/TE2D_UPSTREAM.md) | gprMax 与 Meep 的实现方法、适用条件和反例，待本机实测 |
| 参考 | [电磁与数值来源](references/ELECTROMAGNETICS.md) | Yee、CSR 和项目独立 reference 的用途与限制 |

原始实验保存在 runs，未经复核不把单次结果变成通用策略。硬件档案可按实际型号新增，不预填未知规格。
