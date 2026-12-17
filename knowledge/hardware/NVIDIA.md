# NVIDIA 硬件知识与设备档案

适用：本项目 CUDA 后端；整理日期 2026-12-16。状态：官方文档与代码约束，本机型号见下，性能尚未验证。

执行 `python -m agent doctor --backend cuda` 取得型号、逻辑编号、PCI BDF、compute capability、驱动/运行时、CuPy 路径和可用内存。结合 nvidia-smi 核对 CUDA_VISIBLE_DEVICES 映射、占用和其他进程。程序不会保证独占或自动选择空闲设备。

CUDA 候选 block size 64/128/256/512 只是待搜索参数，不是所有设备的最优值。寄存器压力、访存合并、调度与工作负载形状都会影响收益，当前没有 occupancy 或硬件 counter 数据。

真实型号档案应补：设备/BDF、架构/compute capability、显存容量、理论带宽来源、驱动/toolkit、频率状态、被测源码与工作负载、实际测量证据。理论规格不得写成实测。

依据：[NVIDIA CUDA 最佳实践](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/)。不从其他厂商或型号继承参数。

2026-12-17 本地 WSL 观察：RTX 4060 Ti（AD106），nvidia-smi 曾报告 8188 MiB 和 BDF 00000000:01:00.0。NCU 2024.3.2 在线计数器查询遇 ERR_NVGPUCTRPERM，离线指标目录不代表已实测。运行时重新确认设备和映射。
