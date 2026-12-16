# NVIDIA 生成代码与 profiler 诊断

本文替代原 G3 ISA 专项指南的通用诊断职责。原平台的工具、寄存器和实测案例不迁移为 NVIDIA 事实。当前 agent 没有自动 PTX/SASS 导出、Nsight Compute 调度或指标采集，以下是目标机器上的可选人工诊断。

## 1. 什么时候需要生成代码

当假设涉及 load/store 数量、地址计算、分支、寄存器、spill 或指令选择时，先固定真正运行的源码、编译选项、目标架构和工具版本，再检查对应二进制。不要反汇编一个单独 probe 后默认它与 CuPy 实际 kernel 相同。

PTX 是中间表示，SASS 对应目标机器指令；最终代码受编译器和架构影响。[NVIDIA 二进制工具文档](https://docs.nvidia.com/cuda/cuda-binary-utilities/index.html)说明 cuobjdump 支持 host binary/cubin，nvdisasm 面向 cubin。

## 2. 已有 CUDA 构建产物的检查

以下 input.cubin 必须是真实相关构建产物，不是本项目默认生成的文件：

```bash
cuobjdump -sass input.cubin
cuobjdump -res-usage input.cubin
nvdisasm input.cubin
```

记录工具版本、二进制 hash、架构、源码/父版本和完整命令。CuPy RawKernel 当前由运行时编译，不保证项目中存在固定路径的 cubin；不要猜缓存文件并冒充已确认入口。若需独立编译探针，另记代码/参数与实际 kernel 的差异。

## 3. Nsight Compute 的使用范围

先确认目标机器的 ncu 版本、支持设备、权限与可用指标。可以先查看：

```bash
ncu --list-sets
ncu --list-sections
ncu --query-metrics
```

对经过筛选的实际应用入口采集，明确 kernel、launch 次数和过滤条件，保留 .ncu-rep 与导出结果。多个候选/规格的完整 optimize 入口可能采集过量，应先设计最小可复现诊断。CLI 选项与 replay 行为见 [Nsight Compute 官方文档](https://docs.nvidia.com/nsight-compute/NsightComputeCli/index.html)。

profiler 的插桩/replay 会影响运行条件，不能把其时间直接替换正常配对计时。资源占用或某个停顿指标需要结合其他证据解释，不从单个指标宣布瓶颈。

## 4. 证据组织与失败记录

产物放 `analysis/isa/isa-XX/`，至少保存源码身份、设备/BDF、工具/编译器、命令、原始输出、推断和不确定项。工具缺失、权限拒绝、架构不支持或定位不到真实二进制时记录失败和下一步，不编造生成代码。

完整优化结论仍需独立正确性与[正常配对测量](KERNEL_MEASUREMENT.md)。ISA 解释的是机制证据，不替代数值或性能验收；知识条目标明对应架构和工具版本。
