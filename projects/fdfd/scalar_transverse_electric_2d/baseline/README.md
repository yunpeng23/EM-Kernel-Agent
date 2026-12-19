# 二维标量横电算子性能基线

开发首版于 2026-12-19 经人工审阅并授权发布。[优化任务书 v3](../optimization-task.md) 已确认以该版本的 **cuda_b256** 作为本轮固定 CUDA 性能基线。

| 项目 | 冻结值 |
| --- | --- |
| 算子 | `fdfd.scalar_transverse_electric_2d` |
| 算子库 | [yunpeng23/EM-Kernel-Lib · f5b75c1](https://github.com/yunpeng23/EM-Kernel-Lib/tree/f5b75c1cb63dd00b36c2842244533e40e18d707d) |
| 发布提交 | `f5b75c1cb63dd00b36c2842244533e40e18d707d` |
| Git 目录树 | `45d50fb8a9bfabb5cf8a5dcffa997475177011f7` |
| 调用 | `emkernels.fdfd.scalar_transverse_electric_2d`，CUDA，显式选择 `cuda_b256`，每块 256 线程 |
| 目标负载 | RTX 4060 Ti，complex64，512²、2048²、4096²，种子依次为 20261216、20261217、20261218 |

[source/](source/) 保存该提交中本算子的源码和公共依赖，沿用算子库目录结构。其他算子的专用实现已排除。

- [CUDA 核函数](source/src/fdfd/scalar_transverse_electric_2d.cu) 和 [头文件](source/include/fdfd/scalar_transverse_electric_2d.cuh)
- [调用入口](source/ops/fdfd/scalar_transverse_electric_2d.py) 和 [注册配置](source/registry/fdfd/scalar_transverse_electric_2d.py)
- [正确性测试与 CPU 参考](source/test/fdfd/test_scalar_transverse_electric_2d.py) 和 [性能入口](source/benchmark/fdfd/bench_scalar_transverse_electric_2d.py)

[机器可读发布清单](release.json)绑定发布提交、快照摘要、基准实现和额外校验规格。关键文件 SHA-256 见[任务书第 2 节](../optimization-task.md)。版本依据见[开发报告第 7 节](../reports/develop/development-01.md#7-集成与发布记录)和[开发评审](../reports/develop/development-review-01.md)。

[check-04](../runs/check-04/) 记录开发正确性检查，[run-03](../runs/run-03/) 记录开发阶段单版本计时。独立 CPU 参考为框架测试中的 `cpu_reference`。优化时须同条件重新配对，核对每次 result.json 的 baseline 为 `cuda_b256`，并核对实际加载的核函数和调用源码身份。若执行器选中旧注册首项 `array_roll`，该次结果不能用于本轮验收。
