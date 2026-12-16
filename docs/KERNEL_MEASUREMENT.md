# 算子性能测量协议

结论绑定实际源码、设备、workload 和窗口。保留设备识别、预热、重复采样、异常检查和证据要求，主指标采用实际实现的 host/CUDA event，不沿用原硬件 cycles 或固定 GPU 编号。

## 1. 固定条件与设备

记录源码、任务、dtype、shape、参数、布局、种子、基线/候选、Python/NumPy/CuPy、驱动和 runtime。固定逻辑设备、型号、BDF、可见性映射和 stream。换设备两者均重测。

`doctor` 记录设备信息，不保证 GPU 空闲或独占；用 `nvidia-smi` 核对进程、占用和映射，不假定逻辑 1 是空闲物理 GPU。竞争、温度或频率变化无法排除时说明限制并调查噪声。

## 2. 当前计时窗口

| 后端 | 主指标 | 另存指标 | 含义 |
| --- | --- | --- | --- |
| NumPy | `host_sync_ms` | 无 | 同步后的 host 调用窗口，含 Python/系统开销 |
| CUDA | `device_event_ms` | `host_sync_ms` | 当前 stream 的 event 窗口；host 另含调用及等待 |

窗口前先同步。CUDA 记录 start event，发射 batch 次调用，记录 end 并等待；host 从 start 记录后到同步结束。两窗口不同，不能简单相减得到精确 launch 成本。event 可能含 Python 发射间隙，不是纯 kernel 硬件 cycles。

输入准备/上传、reference、正确性、首次 JIT 排除；正常调用的输出分配包含。CSR 库矩阵在 warmup 建立复用。总耗时除 batch 是该重复模式平均，不是独立冷启动。

当前不含整求解器、端到端传输、网格生成和 I/O。需要时另做实验。实现见 `agent/measurement.py` 和 `agent/backends.py`。

## 3. 正确性、预热和配对

先验证基线，再验证候选的固定检查集、物理检查和实际 benchmark 输入；失败候选拒绝，不采性能判收益。

任务显式规定 warmup/repeats/batch。每 case 两者预热后同步；每 repeat 随机选择基线/候选先后，顺序和两套耗时存 JSON。固定种子复现安排，不保证系统调度一致。

不能只挑最快一次或有收益规格。更改 batch、缓存或工作集后另作比较，首次与稳态分开；重复小 batch 不等同实际调用分布。

## 4. 汇总公式与推荐

规格 $i$ 的配对耗时为 $b_{ij}$、$c_{ij}$：

$$
\ell_{ij}=\log(b_{ij}/c_{ij}),\quad s_i=\exp(\operatorname{median}_j\ell_{ij}),\quad
S=\exp\left(\frac1N\sum_i\operatorname{median}_j\ell_{ij}\right).
$$

基线/候选中位耗时之比未必等于配对比的中位数。当前每规格内对对数比有放回抽样，固定种子生成 500 个汇总值，2.5%/97.5% 分位形成描述性 95% 区间。

推荐资格同时要求：`S >= min_speedup`、区间下界严格大于 1、每规格 `s_i >= 1/(1+max_regression)`。后者限制候选相对基线的耗时退化。推荐不等于采纳，无可信收益保留基线。

区间不覆盖输入选择偏差、多候选的多重比较、非独立噪声或未来 workload。必要时在独立配置复验，不能仅保留偶然胜出的样本。

## 5. 异常与额外指标

零、负数、非有限时间不可用于收益。突跳、顺序效应、驱动错误、热节流或进程干扰需保存样本调查，不能隐去规则删除慢样本或将失败 run 改成功。

当前不采硬件 cycles、频率、带宽、显存峰值。新增计数器实验要记录工具、权限、域、单位、空载/负载响应、窗口和溢出；未知频率不能从 cycles 伪造时间，32 位计数器不能猜测多次回绕。profiler replay 和正常计时分开保存。

理论带宽、逻辑字节估算有效带宽、实采 DRAM 流量是不同量，需说明公式、缓存和读写口径。见 [MICROBENCHMARK.md](MICROBENCHMARK.md) 与 [CUDA_ISA.md](CUDA_ISA.md)。

## 6. 预算、记录与边界

预算在设备准备、源码快照、环境收集之后开始；验证/reference、预热、采样消耗预算。在阶段和样本间检查，不能抢占当前 native 调用、kernel 或 JIT，不是硬超时、显存限额或隔离。候选和输入规模另有限制。

每 run 保存任务、源码、环境、验证、样本和汇总，期间源码变化使本次失效。锁按任务名生效，不同项目锁不保证共享 GPU 独占。`knowledge/measurement_policy.json` 不自动合并到任务，实际以归档 task.json 为准。

本机 CPU 已运行，NVIDIA 编译/数值/性能仍待目标设备。API 依据：[CuPy 性能说明](https://docs.cupy.dev/en/stable/user_guide/performance.html)、[RawKernel](https://docs.cupy.dev/en/stable/reference/generated/cupy.RawKernel.html)。
