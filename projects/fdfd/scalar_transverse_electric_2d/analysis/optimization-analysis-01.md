# 二维标量横电算子基准分析 · 01

**结论（2026-12-19）**　RTX 4060 Ti 上的冻结基准通过本轮数值复验。当前最影响收益判断的是小、中规格的计时波动。优先用现成的线程块变体检验调度敏感性，再分别验证二维索引和输出无别名声明。实际 DRAM 流量和指令成本仍缺证据。

## 1. 分析对象与证据

[优化任务书 v3](../optimization-task.md) 已获用户确认并授权启动。当前基准来自 EM-Kernel-Lib 的开发发布提交 `f5b75c1cb63dd00b36c2842244533e40e18d707d`，实现 ID 为 `cuda_b256`。本次逐文件核对 [基准快照](../baseline/source/) 的 21 个文件，均与发布提交一致。运行时组合 SHA-256 为 `cf4ca02a49a3ef4bd8f327b2b71e3657a03d08f722c44b9c2caef30e241d81a9`，覆盖执行器与实际加载的框架。详见 [run-04 清单及原始样本](../runs/run-04/result.json)。

| 证据 | 适用范围 |
| --- | --- |
| [本次 run-04](../runs/run-04/report.md) | 从冻结快照显式调用 cuda_b256。6 项固定输入、3 项 Fourier 模式及三档性能输入全部通过。三档最大绝对误差均小于 7.7e-6 |
| [本次 check-05](../runs/check-05/check.json) | 257×383 非方形尾块对照通过，另记录当前 stream 与编译核资源属性 |
| [历史开发交付](../reports/develop/development-01.md)、[开发评审](../reports/develop/development-review-01.md) | 接口、wheel、发布身份及拆仓复验。历史 [run-03](../runs/run-03/summary.json) 提供单版本计时与 CUPTI 核时间 |

环境为 WSL2、RTX 4060 Ti（逻辑设备 0，BDF 0000:01:00.0，计算能力 8.9），Python 3.10.12、NumPy 2.2.6、CuPy 13.6.0、CUDA runtime 12.9，长期环境 ~/envs/em-kernel。补验使用 stream 0。[设备快照](../runs/check-05/device.log) 只反映采集时刻，运行期间独占性未知。

## 2. 当前执行过程与性能现状

固定两轴周期的二阶五点负 Laplacian，叠加 $(i\omega\mu\sigma-\omega^2\mu\epsilon)u$，归一化间距 (0.7,1.3)，角频率 0.8，磁导率 1.2。输入为 C 连续 complex64 场和两个 float32 材料数组。双精度契约由固定检查覆盖。独立 [CPU 逐点参考](../baseline/source/test/fdfd/test_scalar_transverse_electric_2d.py) 和 Fourier 本征值分别核对数值与符号。单、双精度的相对及绝对容差分别为 3e-5、2e-12。

[调用层](../baseline/source/ops/fdfd/scalar_transverse_electric_2d.py) 检查设备、形状、布局、精度及标量，按精度缓存 RawKernel，每次分配新输出，在当前 stream 发射一次[融合核](../baseline/source/src/fdfd/scalar_transverse_electric_2d.cu)。输入常驻设备，差分和材料项均在线程内计算，无全网格临时数组、跨线程归约或块内屏障。

以 2048² 为例，16384 个块各含 256 个线程。线性索引 $q=2048$ 对应 $(1,0)$，两轴邻点地址为 0、4096、4095、2049。末轴左邻点回绕到同一行末端。相邻线程沿末轴连续，邻点读取存在跨线程复用机会。三档行宽均能整除 256，257×383 另覆盖非整块尾部。长度 1 或 2 的轴仍保留两侧贡献。

### 2.1 性能指标

[本轮任务](../runs/run-04/task.json) 按小、中、大依次使用 seed 20261216–20261218。每档预热 5 次，9 轮，每轮 10 次。CUDA event 测批次设备时间，同步 host 覆盖主机调用到完成等待，均按调用次数折算。窗口包含输出分配路径，排除输入上传、首次 JIT 和参考计算。批次结束后同步。复现入口从工作区根目录执行：

```bash
~/envs/em-kernel/bin/python -B projects/fdfd/scalar_transverse_electric_2d/baseline/source/benchmark/fdfd/bench_scalar_transverse_electric_2d.py --implementation cuda_b256 --device 0 --max-seconds 600
```

#### 整算子耗时 · 本次 run-04

| 网格 | CUDA event µs（中位数，Q1–Q3） | 同步 host µs（中位数，Q1–Q3） | event 相对四分位距 |
| --- | ---: | ---: | ---: |
| 512×512 | 51.712（42.595–64.195） | 55.661（46.201–69.104） | 41.8% |
| 2048×2048 | 759.990（491.616–808.858） | 774.215（504.120–824.081） | 41.7% |
| 4096×4096 | 1970.278（1829.290–2100.810） | 1977.475（1842.387–2106.838） | 13.8% |

每个样本为一批调用的平均耗时。相对四分位距为 (Q3 − Q1) / 中位数。小、中档的离散程度均超过 40%，后续应检查配对顺序与独立复测结果。[原始样本](../runs/run-04/result.json)

#### 核函数时间与有效性能 · 开发阶段 run-03

CUPTI（CUDA Profiling Tools Interface）是 NVIDIA 提供的 CUDA 性能分析接口。这里的核函数时间取 GPU 活动记录中同一次融合核执行的结束时间减开始时间，范围从 GPU 开始执行该核到执行完成，排除 Python 参数检查、输出分配和启动前排队。CUPTI 13.3.75 每档排除一次校验及五次预热，统计 31 次目标核启动。该数据来自开发实验的 cuda_b256，与本次整算子计时分批采集，不能相减推算启动开销。[历史统计](../runs/run-03/summary.json)

| 网格 | 核函数 µs（中位数，Q1–Q3） | 有效带宽 GB/s | 算法强度 FLOP/B | 有效算力 GFLOP/s | 有效算力 / FP32 峰值 | 有效带宽 / 显存峰值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [512×512](../runs/run-03/cupti-01/case0.log) | 7.808（7.776–7.840） | 1880.13 | 0.50 | 940.07 | 4.27% | 652.75% |
| [2048×2048](../runs/run-03/cupti-01/case1.log) | 399.481（397.592–401.001） | 587.97 | 0.50 | 293.98 | 1.34% | 204.13% |
| [4096×4096](../runs/run-03/cupti-01/case2.log) | 1672.190（1616.927–3241.439） | 561.85 | 0.50 | 280.93 | 1.28% | 195.07% |

取点数 N、核时间中位数 t（秒）。有效带宽为 56N/t/10⁹，有效算力为 28N/t/10⁹，算法强度为 28/56。参考峰值分别为 288.032 GB/s 和 22,000 GFLOP/s。逻辑字节重复计入邻点访问，因此有效带宽与显存峰值之比可以超过 100%。4096² 的核时间上四分位接近中位数两倍，需保留慢样本并复查负载条件。[开发计数依据](../reports/develop/development-01.md)

#### 硬件计数器 · 本次 check-05

| 网格 | DRAM 读 / 写 GB | DRAM 带宽 GB/s | DRAM 强度 FLOP/B | DRAM 带宽利用率 | 硬件算力利用率 | SM 吞吐利用率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512×512 | 未采集 | 未采集 | 未采集 | 未采集 | 未采集 | 未采集 |
| 2048×2048 | 未采集 | 未采集 | 未采集 | 未采集 | 未采集 | 未采集 |
| 4096×4096 | 未采集 | 未采集 | 未采集 | 未采集 | 未采集 | 未采集 |

NCU 2024.3.2 查询返回 ERR_NVGPUCTRPERM。DRAM 带宽需要同一测量窗口的实际读写字节与设备时间，DRAM 强度需要对应运算量与实际字节数。硬件利用率需注明计数器和峰值口径。上述缺项均保留为未采集。[权限记录](../runs/check-05/ncu.log)

### 2.2 ISA 静态分析

未采集 ISA。

## 3. 理论分析与 Roofline

令 $N=n_x n_z$。沿用开发口径，每点两轴差分 16 FLOP、合并 2、材料系数 2、复乘 6、复加 2，共 $F=28N$。乘加按两次实运算计，除法按一次计。忽略索引、符号翻转与固定标量准备。每点源码读取五个复数和两个实数，写出一个复数，$Q_{逻辑}=56N$ B。若每个输入只读一次、输出只写一次，唯一数据量为 $Q_{唯一}=24N$ B，包含输入 16 B、输出 8 B。下表为单次调用模型，未计内存池、上一输出仍存活时的额外空间和验证副本。

| 网格 | 块数 | 有效工作量 FLOP | 单份输入与输出 | 源码逻辑访问 | 假设唯一数据均经过 DRAM 的传输时间下界 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 512² | 1,024 | 7,340,032 | 6 MiB | 14 MiB | 21.84 µs |
| 2048² | 16,384 | 117,440,512 | 96 MiB | 224 MiB | 349.49 µs |
| 4096² | 65,536 | 469,762,048 | 384 MiB | 896 MiB | 1,397.95 µs |

按[开发报告第 6.2 节](../reports/develop/development-01.md)的 FP32 标称参考峰值 22 TFLOP/s 和理论显存带宽 288.032 GB/s，模型为

$$
AI=F/Q,\qquad P_{roof}=\min(P_{peak},B\,AI),\qquad t_{min}=\max(F/P_{peak},Q/B).
$$

源码逻辑强度为 0.50 FLOP/B。若 DRAM 每次恰好搬运唯一数据量，则强度为 1.167 FLOP/B，对应约 336 GFLOP/s 的理论上界。历史小规格核时间低于表中传输时间，说明该条件模型无法解释其稳态访问，需考察缓存驻留及写回时点。中、大档与模型相容，仍可能受索引、并行度或调度影响。缺少同口径持续带宽微基准及实际 DRAM 字节数，无法由此判定带宽饱和。

## 4. 实测与瓶颈诊断

按 [run-04 原始样本](../runs/run-04/result.json) 对每档九个 event 样本取线性插值四分位，以下用四分位距除以中位数描述离散程度。保留所有慢样本。

| 范围 | 观测 | 假设与证伪 |
| --- | --- | --- |
| 512² | 相对四分位距约 42%，历史独立核时间也明显短于整算子时间 | 调用间隙或主机调度可能掩盖核改进。若独立核时间和配对 event 同步稳定改善，应降低该解释的权重 |
| 2048² | 相对四分位距约 42%，本轮中位数偏离历史单次测量 | 设备竞争或频率变化均可能影响结果。复测时核对设备负载、顺序和慢样本分布，历史结果只作背景 |
| 4096² | 相对四分位距约 14%，工作集最大 | 优先检验数据复用与并行度。若块大小改变后效果稳定而实际流量相近，应继续检查调度和指令开销 |
| 全部规格 | [RawKernel 属性](../runs/check-05/check.json) 显示每线程 32 个寄存器、静态共享内存和 local memory 均为 0 B | 资源属性无法直接给出实测占用率。源码中的 64 位商余可能被编译器合并，需结合生成指令与同块大小实验判断 |

### 4.1 两轮优化后的硬件性能上限判断

**当前证据支持中、大规格可能受显存带宽限制，尚不足以确认达到硬件极限。** 两轮共 20 个候选未满足联合收益门槛，说明已尝试的局部机制和当前调用条件下缺少稳定综合收益。须结合测量噪声、硬件流量及工作量模型判断。

沿用第 3 节的标称 FP32 峰值 22 TFLOP/s、显存理论带宽 288.032 GB/s。Roofline 转折强度约为 $22000/288.032=76.38$ FLOP/B，远高于本算子源码逻辑强度 0.50 FLOP/B，以及假设唯一数据均经过 DRAM 时的 1.167 FLOP/B。因此内存层级是优先调查方向。FP32 峰值模型未包含整数索引、指令依赖、除法成本及并行度限制。

| 网格 | 基准实测核时间 µs | 假设 24 B/点经过 DRAM 的模型下界 µs | 假设流量折算带宽 GB/s | 折算带宽/理论峰值 | 达到模型下界的数学加速比 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 512² | 7.808 | 21.84 | 805.77 | 279.8% | 模型不适用 |
| 2048² | 401.302 | 349.49 | 250.84 | 87.1% | 1.148 |
| 4096² | 1672.190 | 1397.95 | 240.79 | 83.6% | 1.196 |

512²、4096² 核时间来自开发阶段 run-03，2048² 来自第二批 check-09 冻结基准诊断。表中带宽以假设字节数除以实测中位核时间得到，未通过计数器测量 DRAM 流量。最后一列只表示固定流量及峰值条件下的数学空间，缓存驻留、实际流量、持续带宽和时间窗变化都会影响该模型。512² 已超过此条件模型的性能上限，不能用该模型评估其剩余空间。

| 可能的限制 | 证据 | 当前判断 |
| --- | --- | --- |
| 显存带宽及数据复用 | 2048²、4096² 的模型折算带宽接近理论带宽。第二批中档 CUPTI 基准 401.302 µs，滚动窗口 394.552 µs，向量化 390.136 µs，核时间改善幅度有限 | 对中、大档有较强的带宽限制迹象。实际 DRAM 流量不明，尚待验证 |
| 小规模调用与测量噪声 | 历史 512² 核时间 7.808 µs，整算子 event 51.712 µs 来自另一次测量。候选 19 初测综合 1.060，复测 1.002 | 核外准备、提交间隙和设备调度值得调查。独立窗口不能相减归因 |
| FP32 峰值 | 中档有效算力 292.65 GFLOP/s，仅为参考峰值的 1.33% | 缺少证据支持 FP32 算力饱和。有效 FLOP 口径未包括所有实际指令 |
| 指令、资源与缓存限制 | 已测试窄索引、移位、shuffle、共享内存、预取等机制，未取得稳定综合收益 | 它们的局部贡献或相互抵消尚未分离，缺实际 ISA、占用、等待与缓存指标 |

验证硬件上限需要在相同 GPU、频率状态、数据规模和读写模式下测量持续显存带宽基准（例如独立常驻数组的两读一写或等字节量复制），区分冷缓存和稳态。再使用 NCU 独立获取 DRAM 实际读写字节、吞吐、缓存和 SM 指标，并对照基准核时间。若实际流量已接近必要字节且持续带宽接近可持续实测上限，才可认定当前精度、接口和负载下的显存优化空间很小。NCU 当前权限受限，微基准尚未执行。本次不新增性能运行，保留为下一次分析任务的证据缺口。

证据：[历史核时间](../runs/run-03/summary.json)、[第二批中档诊断](../runs/check-09/)、[第一批实验汇总](../reports/optimize/optimization-01.md)、[第二批实验汇总](../reports/optimize/optimization-02.md)。

## 5. 相似项目与可借鉴内容

依据[现有上游源码调研及固定版本链接](../../../../knowledge/strategies/TE2D_UPSTREAM.md)复核可迁移机制。

| 参考 | 适用范围与约束 |
| --- | --- |
| gprMax 93d2c2b，knl_fields_updates.py | 借鉴末轴连续映射和只读输入、独立输出的访问约束。该项目使用时域分量更新，本算子需单独检查周期回绕和退化轴 |
| Meep d577ae1，step_generic.cpp、structure.cpp | 条件分派和系数复用依赖材料有效期及准备成本。当前频率非零，连续随机材料没有版本缓存契约，暂缓这两项 |

## 6. 瓶颈假设与候选排序

| 顺序及方案 | 单一变量与优先理由 | 反证与风险 | 状态 |
| --- | --- | --- | --- |
| 1 [块大小](../candidates/candidate-01/README.md) | 已登记 64、128、512 线程，复用同一核，先测调度敏感性 | 若变化淹没在噪声中或出现不可接受的单档退化，保留 256 | 已实验，无可信收益 |
| 2 [二维索引](../candidates/candidate-02/README.md) | 32×8 保持总线程数，降低线性地址还原行列的成本 | 检查尾块、grid 上限及访问顺序改变。若指令减少而时间无改善，索引收益有限 | 已实验，无可信收益 |
| 3 [输出无别名](../candidates/candidate-03/README.md) | 独立分配支持限定输出指针。写入已在核末尾，预期可消除的重读较少 | 若生成指令一致或寄存器压力抵消收益，放弃该变化 | 已实验，无可信收益 |
| 4 [网格系数复用](../candidates/candidate-04/README.md) | 两轴间距全网格恒定，按调用计算倒数平方，检验逐点除法成本 | 倒数乘法改变舍入，准备成本可能抵消收益 | 已实验，无可信收益 |
| 5 [共享内存分块](../candidates/candidate-05/README.md) | 五点模板有跨线程复用机会，使用 32×8 分块协作加载场值 | 缓存已命中时屏障与边缘加载可能更慢，需与相同映射对照 | 已实验，无可信收益 |

五个方向按验证成本与依赖排序。前三项沿用原计划。候选 04 只依赖发布基准。候选 05 依赖候选 02 的二维映射通过正确性复验，需额外对照 02 以区分映射与共享内存的影响。计划共 7 个变体（01 三种，其余各一种），在任务书的 12 个变体上限内。

## 7. 待补数据与下一步

### 实验后分析修订

[全部候选汇总](../reports/optimize/optimization-01.md) 表明块大小、二维映射、restrict、系数预计算与共享内存均未达冻结基准验收门槛。共享内存相对二维索引父版在大规格有改善迹象，但小规格退化且区间下界未达标。中档独立 CUPTI 结果已归入各候选实验报告，真实 DRAM 流量仍未知。达到六轮预算，保留冻结基准。

### 下一轮候选依据

结合 [NVIDIA FDTD3d](../reference/README.md) 和首轮结果，先检验相邻输出复用，再验证向量访问，最后重新评估共享内存装载。上一轮的共用调用封装可能影响小规格，下一轮须核对独立发布路径。三项方案均待新预算确认。

- [candidate-06 · 寄存器滚动窗口](../candidates/candidate-06/README.md)
- [candidate-07 · 相邻复数向量化读写](../candidates/candidate-07/README.md)
- [candidate-08 · 共享内存分方向加载](../candidates/candidate-08/README.md)

## 新增候选 09–20

- [candidate-09 · 32 位局部索引](../candidates/candidate-09/README.md) · [change.patch](../candidates/candidate-09/change.patch)
- [candidate-10 · 二次幂行宽快速路径](../candidates/candidate-10/README.md) · [change.patch](../candidates/candidate-10/change.patch)
- [candidate-11 · Warp 内交换横邻点](../candidates/candidate-11/README.md) · [change.patch](../candidates/candidate-11/change.patch)
- [candidate-12 · 内部点直接偏移](../candidates/candidate-12/README.md) · [change.patch](../candidates/candidate-12/change.patch)
- [candidate-13 · 显式实虚分量计算](../candidates/candidate-13/README.md) · [change.patch](../candidates/candidate-13/change.patch)
- [candidate-14 · 材料只读加载](../candidates/candidate-14/README.md) · [change.patch](../candidates/candidate-14/change.patch)
- [candidate-15 · 有限网格跨步遍历](../candidates/candidate-15/README.md) · [change.patch](../candidates/candidate-15/change.patch)
- [candidate-16 · 块内一维中心缓存](../candidates/candidate-16/README.md) · [change.patch](../candidates/candidate-16/change.patch)
- [candidate-17 · 下一行 L2 预取](../candidates/candidate-17/README.md) · [change.patch](../candidates/candidate-17/change.patch)
- [candidate-18 · 标量有限性检查快速路径](../candidates/candidate-18/README.md) · [change.patch](../candidates/candidate-18/change.patch)
- [candidate-19 · 按列段重排线程块](../candidates/candidate-19/README.md) · [change.patch](../candidates/candidate-19/change.patch)
- [candidate-20 · 编译期行宽特化](../candidates/candidate-20/README.md) · [change.patch](../candidates/candidate-20/change.patch)

## 第二批实验分析

[optimization-02](../reports/optimize/optimization-02.md) 覆盖候选 06–20。所有方案数值通过，均未满足联合收益条件。19 初测达到平均门槛但区间不足，复测回到持平。07 大规格有改善迹象，小规格退化。六次中档 CUPTI 诊断支持核级耗时分析，但缺实际 DRAM 流量与 ISA，因此无法确定单项机制的因果收益。当前基准保持冻结。
