# 第二批优化实验汇总 · optimization-02

**交付结论：保留发布基准 `f5b75c1`，建议结束当前单核优化。** 中、大规格很可能受显存带宽限制，小规格结论未定。现有数据不足以认定硬件饱和，详见第 3.1 节。

## 1. 任务和范围

用户授权候选 06–20。冻结基准 f5b75c1/cuda_b256，RTX 4060 Ti，complex64 三档，沿用 5/9/10 配对和验收门槛。独立加载冻结包，基准文件清单额外写入每次 result.json。此次主实验 15 次，另有 19 复测和 08 父版对照。

## 2. 全部候选与证据

| 候选 | 主要改动 | 实验与评审 | 结论 |
| --- | --- | --- | --- |
| candidate-06 | **寄存器滚动窗口**。每线程计算相邻两行的两个输出，展开并复用纵向场值 | [实验](../../candidates/candidate-06/experiment-01.md) · [评审](../../candidates/candidate-06/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-07 | **向量化与数据打包**。每线程处理相邻两个复数，使用定长 memcpy 搬运成对场值与材料 | [实验](../../candidates/candidate-07/experiment-01.md) · [评审](../../candidates/candidate-07/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-08 | **共享内存分方向加载**。将中心、上下及左右 halo 分开加载，省去四角及装载商余 | [实验](../../candidates/candidate-08/experiment-01.md) · [评审](../../candidates/candidate-08/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-09 | **32 位局部索引**。安全尺寸内用 32 位整数计算局部索引，超限回退 | [实验](../../candidates/candidate-09/experiment-01.md) · [评审](../../candidates/candidate-09/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-10 | **二次幂行宽快速路径**。行宽为二次幂时用移位及掩码恢复坐标 | [实验](../../candidates/candidate-10/experiment-01.md) · [评审](../../candidates/candidate-10/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-11 | **Warp Shuffle**。在线程束内交换中心值获取横邻点，跨边界仍全局读取 | [实验](../../candidates/candidate-11/experiment-01.md) · [评审](../../candidates/candidate-11/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-12 | **内部点直接偏移**。内部点使用固定地址偏移，集中处理周期边界 | [实验](../../candidates/candidate-12/experiment-01.md) · [评审](../../candidates/candidate-12/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-13 | **显式实虚计算**。展开材料复乘为实数乘加，保持差分表达式 | [实验](../../candidates/candidate-13/experiment-01.md) · [评审](../../candidates/candidate-13/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-14 | **材料只读加载**。使用 __ldg 读取两个材料数组 | [实验](../../candidates/candidate-14/experiment-01.md) · [评审](../../candidates/candidate-14/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-15 | **Grid-stride Loop**。限制网格块数至 1024，线程跨步处理多个输出 | [实验](../../candidates/candidate-15/experiment-01.md) · [评审](../../candidates/candidate-15/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-16 | **一维共享内存缓存**。缓存块内中心值并复用横邻点，跨块直接读取 | [实验](../../candidates/candidate-16/experiment-01.md) · [评审](../../candidates/candidate-16/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-17 | **L2 预取**。提前发出下一行场值的 L2 预取提示 | [实验](../../candidates/candidate-17/experiment-01.md) · [评审](../../candidates/candidate-17/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-18 | **主机参数检查**。内置数值使用 math.isfinite，减少 NumPy 临时数组准备 | [实验](../../candidates/candidate-18/experiment-01.md) · [评审](../../candidates/candidate-18/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-19 | **线程块重排**。整行可分块时沿慢轴推进同一列段，尝试提高纵向缓存复用 | [实验](../../candidates/candidate-19/experiment-01.md) · [评审](../../candidates/candidate-19/review-01.md) | 正确性通过，未达收益门槛 |
| candidate-20 | **编译期行宽特化**。将 512、2048、4096 行宽设为编译常量，其余宽度回退 | [实验](../../candidates/candidate-20/experiment-01.md) · [评审](../../candidates/candidate-20/review-01.md) | 正确性通过，未达收益门槛 |

候选 19 补充冻结基准复测，候选 08 补充直接父版本对照。两项均未满足验收条件。详细时间及区间见下一节。

### 2.1 性能测试

| 候选 | 512² | 2048² | 4096² | 几何平均 | 95% 区间 | 实验与证据 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| 06 | 1.046 | 1.010 | 1.031 | 1.029 | 0.926–1.198 | [实验](../../candidates/candidate-06/experiment-01.md) · [run-11](../../runs/run-11/result.json) |
| 07 | 0.810 | 1.014 | 1.259 | 1.011 | 0.666–1.247 | [实验](../../candidates/candidate-07/experiment-01.md) · [run-12](../../runs/run-12/result.json) |
| 08 | 0.705 | 1.243 | 0.955 | 0.942 | 0.770–1.156 | [实验](../../candidates/candidate-08/experiment-01.md) · [run-13](../../runs/run-13/result.json) |
| 09 | 0.993 | 0.954 | 1.190 | 1.041 | 0.767–1.219 | [实验](../../candidates/candidate-09/experiment-01.md) · [run-14](../../runs/run-14/result.json) |
| 10 | 1.090 | 1.003 | 1.036 | 1.043 | 0.934–1.284 | [实验](../../candidates/candidate-10/experiment-01.md) · [run-15](../../runs/run-15/result.json) |
| 11 | 1.014 | 1.038 | 1.073 | 1.041 | 0.950–1.216 | [实验](../../candidates/candidate-11/experiment-01.md) · [run-16](../../runs/run-16/result.json) |
| 12 | 0.970 | 0.993 | 1.016 | 0.993 | 0.949–1.018 | [实验](../../candidates/candidate-12/experiment-01.md) · [run-17](../../runs/run-17/result.json) |
| 13 | 0.934 | 0.977 | 0.929 | 0.946 | 0.811–1.075 | [实验](../../candidates/candidate-13/experiment-01.md) · [run-18](../../runs/run-18/result.json) |
| 14 | 0.987 | 1.003 | 0.824 | 0.934 | 0.875–1.043 | [实验](../../candidates/candidate-14/experiment-01.md) · [run-19](../../runs/run-19/result.json) |
| 15 | 1.066 | 0.990 | 0.966 | 1.007 | 0.804–1.081 | [实验](../../candidates/candidate-15/experiment-01.md) · [run-20](../../runs/run-20/result.json) |
| 16 | 0.945 | 1.043 | 1.007 | 0.998 | 0.820–1.083 | [实验](../../candidates/candidate-16/experiment-01.md) · [run-21](../../runs/run-21/result.json) |
| 17 | 1.046 | 1.000 | 0.842 | 0.959 | 0.822–1.227 | [实验](../../candidates/candidate-17/experiment-01.md) · [run-22](../../runs/run-22/result.json) |
| 18 | 1.127 | 1.009 | 0.923 | 1.016 | 0.923–1.049 | [实验](../../candidates/candidate-18/experiment-01.md) · [run-23](../../runs/run-23/result.json) |
| 19 | 0.994 | 1.046 | 1.144 | 1.060 | 0.824–1.302 | [实验](../../candidates/candidate-19/experiment-01.md) · [run-24](../../runs/run-24/result.json) |
| 20 | 0.996 | 1.010 | 0.938 | 0.981 | 0.930–1.110 | [实验](../../candidates/candidate-20/experiment-01.md) · [run-25](../../runs/run-25/result.json) |
| 19 补充 | 1.044 | 1.016 | 0.949 | 1.002 | 0.924–1.104 | [实验](../../candidates/candidate-19/experiment-02.md) |
| 8 补充 | 1.039 | 0.999 | 1.045 | 1.028 | 0.923–1.169 | [实验](../../candidates/candidate-08/experiment-02.md) |

### 2.2 候选 07 工程回放

正式入口 `experiment --experiment 07 --implementation cuda_opt07 --replay` 独立加载冻结基准、可信参考和实验包。三次回放均通过物理检查、257×383 额外验证和三档实际输入验证。使用原任务的 CUDA event 配对口径。三次均有小规格退化，综合区间跨过 1，未达到联合门槛。

| 运行 | 512² | 2048² | 4096² | 综合加速比 | 描述性 95% 区间 |
| --- | ---: | ---: | ---: | ---: | --- |
| [入口初验](../../runs/run-34/result.json) | 0.863 | 1.038 | 1.157 | 1.012 | 0.882–1.063 |
| [更新后回放](../../runs/run-35/result.json) | 0.706 | 1.050 | 1.150 | 0.948 | 0.845–1.104 |
| [最终回放](../../runs/run-38/result.json) | 0.848 | 1.114 | 0.910 | 0.951 | 0.808–1.366 |

这些记录只验证执行器及可复现性，不计入原批次预算或推荐。各版本中位数之比与逐对比值的对数中位数可能不同。实际身份见各 run 的 agent、baseline、experiment 文件清单。最终版本的 [CUDA 回归](../../runs/check-10/regression.log) 29 项通过，[工作区检查](../../runs/check-10/audit.json)通过。

## 3. 核函数诊断

| 实现 | 2048² 核时间 µs | 有效带宽 GB/s | FLOP/B | 有效 GFLOP/s | 有效算力/峰值 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [cuda_opt10](../../runs/check-09/cuda_opt10.log) | 399.034 | 588.62 | 0.50 | 294.31 | 1.34% |
| [cuda_b256](../../runs/check-09/cuda_b256.log) | 401.302 | 585.30 | 0.50 | 292.65 | 1.33% |
| [cuda_opt09](../../runs/check-09/cuda_opt09.log) | 398.263 | 589.76 | 0.50 | 294.88 | 1.34% |
| [cuda_opt19](../../runs/check-09/cuda_opt19.log) | 408.598 | 574.85 | 0.50 | 287.42 | 1.31% |
| [cuda_opt06](../../runs/check-09/cuda_opt06.log) | 394.552 | 595.31 | 0.50 | 297.66 | 1.35% |
| [cuda_opt07](../../runs/check-09/cuda_opt07.log) | 390.136 | 602.05 | 0.50 | 301.02 | 1.37% |

NCU 依然缺权限，实际 DRAM、SM 利用率未采集。六次独立诊断额度用完。

### 3.1 分规格瓶颈判断

RTX 4060 Ti，complex64，当前单核接口与布局。上表的有效带宽按源码 56 B/点统计，包含邻点重复读取。下表按输入和输出各传输一次的 24 B/点模型折算，以 288.032 GB/s 为理论峰值。**两表均未测得实际 DRAM 利用率。**

| 规格与实现 | CUPTI 核时间中位数 µs | 模型带宽 GB/s | 占理论峰值 | 判断 |
| --- | ---: | ---: | ---: | --- |
| 512² 基准 | 7.808 | 805.77 | 279.8% | 模型不适用，需区分缓存、提交和调度影响 |
| 2048² 基准 | 401.302 | 250.84 | 87.1% | 显存带宽很可能是主要限制 |
| 2048² 候选 07 | 390.136 | 258.02 | 89.6% | 独立诊断中核时间较短，小规格配对测试退化 |
| 4096² 基准 | 1672.190 | 240.79 | 83.6% | 有较强带宽限制迹象，尚无饱和证据 |

小、大档取自[开发历史测量](../../runs/run-03/summary.json)，中档取自[本批独立诊断](../../runs/check-09/)各自最后 31 次核活动。核时间用于分析原因，验收使用第 2.1 节的整算子配对结果。[回放校准](../../analysis/optimization-analysis-01.md#42-执行器回放与校准复核)波动较大，未建立可靠持续上限，仍缺实际 DRAM 读写计数，无法将剩余空间限定为 3%–8%。详见[基准分析第 4.1 节](../../analysis/optimization-analysis-01.md#41-两轮优化后的硬件性能上限判断)。

## 4. 预算与结论

本批 17 次配对执行器累计 896.09 秒，含校验及计时。十五个待测候选均已完成，第一批证据见 [optimization-01](optimization-01.md)。本批总壁钟约 20 分钟，未超过 120 分钟。
19 初测几何平均 1.060，区间下界 0.824，复测 1.002。07 大规格初测有明显改善，小规格退化。所有方案未达到联合验收门槛。保留 f5b75c1。
[公共回归](../../runs/check-08/regression.log) 22 通过、1 跳过，[审计](../../runs/check-08/audit.json)。全部实际补丁重新生成并检查应用。用户采纳及发布未执行。


本批已完成授权候选及复测，诊断额度已用完。两批共 20 个候选均未通过联合验收，未触发经验证的硬件或理论上限停止条件。若重启，优先校准中、大档同读写模式的持续带宽，分离小档核时间和整算子调用开销。材料压缩或与求解器融合涉及数据表示或接口变化，需另行评审。
