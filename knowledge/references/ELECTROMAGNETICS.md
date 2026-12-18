# 电磁与数值参考

整理日期 2026-12-16。状态：已读取官方资料并形成明确项目契约，未以外部大型求解器执行交叉验证。

| 来源 | 用途 | 项目使用及限制 |
| --- | --- | --- |
| [Meep Yee 网格](https://meep.readthedocs.io/en/latest/Yee_Lattice/) | 分量交错的空间概念 | 确定 E/H 位置，未运行 Meep |
| [SciPy CSR](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html) | CSR 布局与矩阵向量乘 | 定义行指针/列索引语义，CPU oracle 独立，未运行 SciPy |
| [CuPy 自定义 kernel](https://docs.cupy.dev/en/stable/user_guide/kernel.html) | RawKernel 与复数 ABI | 形成 CUDA 候选，尚待 NVIDIA 编译验证 |
| [CUDA 最佳实践](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/) | 访存与参数搜索背景 | 优化方向来源，不是本项目性能证据 |
| [项目参考](../../frameworks/EM-Kernel-Lib/test/validation.py) | 三类独立循环 oracle | 实际本机对照入口，与候选不共用核心数值逻辑 |
| [解析检查](../../frameworks/EM-Kernel-Lib/test/validation.py) | Fourier、常量和材料损耗 | 独立离散预期，有限范围，不证明完整求解器物理精度 |

公式、方向和边界约定见 ../OPERATORS.md。对真实 MT/RMT 正演接入时，应追加实际框架来源、固定版本、解析层状地球基准及实际求解器对照，不能把本微基准称为论文结果复现。
