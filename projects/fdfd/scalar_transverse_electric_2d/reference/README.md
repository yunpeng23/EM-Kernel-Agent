# NVIDIA FDTD3d 优化实现参考

2026-12-19。来源为 [NVIDIA CUDA Samples v12.5](https://github.com/NVIDIA/cuda-samples/tree/9c688d7ff78455ed42e345124d1495aad6bf66de/Samples/5_Domain_Specific/FDTD3d)，保留源文件版权和许可。纳入核心核函数及其局部依赖。使用 NVCC 12.6.85 以 sm_89 编译为目标文件通过，未执行上游应用或测量上游性能。

| 文件 | SHA-256 |
| --- | --- |
| [FDTD3dGPUKernel.cuh](source/FDTD3dGPUKernel.cuh) | d47f31c6b40a395ec49bdd1ccef065a5492e907e67c860002e4a80b5a6288e3e |
| [FDTD3dGPU.h](source/FDTD3dGPU.h) | 974cd561c4213941daad2bf79aac707659969c92368166ba770665c0cf3c9a6d |

## 如何迁移

上游 FiniteDifferencesKernel 用二维线程块推进第三维，半径 4，实数场，外部提供 halo。第 65–110 行保存前后切片并移动窗口，第 111–135 行协作装载各方向边缘并同步，随后展开固定半径循环。可对照[本地基准核](../baseline/source/src/fdfd/scalar_transverse_electric_2d.cu)。

本地为半径 1 的二维复数周期 FDFD，末轴 z 连续，沿 x 推进时保持 warp 内 z 连续。回绕按实际 nx、nz 处理，材料按点读取。保留独立 [CPU 数值参考](../baseline/source/test/fdfd/test_scalar_transverse_electric_2d.py) 及 Fourier 检查。外部实现仅作为优化设计依据。

[候选 06](../candidates/candidate-06/README.md) 迁移滚动窗口，[候选 07](../candidates/candidate-07/README.md) 将连续访问扩展到向量打包，[候选 08](../candidates/candidate-08/README.md) 迁移分方向边缘加载。
