# 三维 Yee 磁场更新发布基准

算子库 `yunpeng23/EM-Kernel-Lib`，提交 `3e130683ec75fedef546edb6838c3bd97a52f5b9`。CUDA 默认实现为 `cuda_b256`，NumPy 默认实现为 `numpy_roll`。用户已审核开发交付并授权发布、建立基准。

基准采用周期边界、float32 三档 64³、128³、256³，输入、精度和参数详见 [开发任务书](../../../development-task.md)。相同提交的源码和必要公共依赖位于 [source](source/)，清单见 [release.json](release.json)。

开发正确性与性能记录见 [开发报告](../../../reports/develop/development-01.md)，评审见 [开发评审](../../../reports/develop/development-review-01.md)。此快照是第一轮优化的冻结对照。

## 复现本轮对照

使用 [绑定](source/ops/fdtd/yee_magnetic_field_update_3d.py)、[CUDA 核](source/src/fdtd/yee_magnetic_field_update_3d.cu)、[独立参考](source/test/fdtd/test_yee_magnetic_field_update_3d.py)和[输入生成器](source/workloads.py)。清单摘要为 `5264fb0738753cbd458aa6cef8434b477c5ec87bbe4ede55d138ab3d59d78d3e`。已对照 Git 提交和开发 run-07 的 40 个框架文件。

三档 FP32 网格按 20261219、20261220、20261221 生成。E、H 取 [-1,1)，μ 取 [1,4)，步长 (0.7,1.1,0.9) m，dt 0.04 s。后续实验通过冻结包按实现 ID 显式加载。性能诊断和配对结果见[本轮分析](../../../analysis/optimization-analysis-01.md)及[交付报告](../../../reports/optimize/optimization-01.md)。
