# 二维标量横电算子 初始优化分析

目标硬件 NVIDIA，型号待实际 doctor 检测。当前没有 NVIDIA 性能证据，不判断已被带宽或计算限制。

当前可试机制与反例见 [知识策略](../../../../knowledge/strategies/EM_OPTIMIZATION.md)。先运行独立参考及实际规格校验，再按任务采样。性能基线使用数组/库实现而非慢速循环 oracle。

初版候选为去除 array roll 临时数组或融合 CUDA 操作，并搜索 launch 参数。CPU 结果仅证明本机范围。进一步共享内存、warp-per-row、系数缓存需各自独立验证与消融。
