# 三维 Yee 磁场单步更新 · 当前发布基准

2026-12-20 用户授权发布[候选 32](../candidates/candidate-32/experiment-01.md)。独立算子库提交 [cc997dda29a9717a84fbccda251ad17b8b68f762](https://github.com/yunpeng23/EM-Kernel-Lib/commit/cc997dda29a9717a84fbccda251ad17b8b68f762)，已核对远端 main。默认 CUDA 实现为 `cuda_fused`，每块 384 线程，每个线程更新一个格点的三个分量。可显式指定 `cuda_b256`，CPU 默认仍为 `numpy_roll`。

[发布清单](release.json)和[冻结源码](source/)覆盖 41 个文件，逐项对照提交和[发布验证](../runs/check-13/release.json)，清单摘要为 `9fc0dab01e030bf78c880eb008418ffb0ed580db147e936f90f8b911e2bbe4e1`。入口见[注册](source/registry/fdtd/yee_magnetic_field_update_3d.py)、[调用](source/ops/fdtd/yee_magnetic_field_update_3d.py)和[融合核](source/src/fdtd/yee_magnetic_field_update_3d_fused.cu)。

沿用[开发契约](../development-task.md)，三轴周期，逐分量变磁导率。FP32 三档 64³、128³、256³ 的输入与种子见[原基准](history/3e13068/README.md)。[首轮优化](../reports/optimize/optimization-01.md)的分母固定为旧提交 3e13068。下轮从当前清单建立新任务与台账，勿复用旧配置作为新任务。
