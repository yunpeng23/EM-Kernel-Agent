# 三维 Yee 电场更新 · 优化交付报告

## 0. 最终结论与当前进度

**本轮最优版本为 candidate-01+02-r02（cuda_opt20），已采纳、发布并设为正式库默认 CUDA 实现。** 开发及两批优化已完成，当前发布基准已建立。第一批 15 个单机制候选均未通过联合收益验收，第二批 10 个组合中 8 个通过独立复测，最终采用保守排名第一的版本。

| 项目 | 最终结果 |
|---|---|
| 最优候选 | [candidate-01+02-r02](../../candidates/candidate-01+02-r02/README.md) |
| 正式实现 ID | cuda_opt20 |
| 核心改动 | 三维显式坐标计算周期前驱，每线程融合 Ex/Ey/Ez，复用中心 H；32×4×1 线程块 |
| 对照基准 | b7969c3 / cuda_b256 |
| 初测整算子几何平均加速比 | 1.175×（95% bootstrap 区间 1.114–1.199） |
| 独立复测整算子几何平均加速比 | 1.149×（95% bootstrap 区间 1.107–1.191） |
| 联合验收 | 两次正确性、收益和单规格退化条件均通过 |
| 采纳及发布 | 已发布至 [EM-Kernel-Lib main / 4dc29da](https://github.com/yunpeng23/EM-Kernel-Lib/commit/4dc29dada666e1e8e1295a8664d0aca1c1c28024) |
| 当前基准 | [release.json](../../baseline/release.json)，已核对源码快照 |
| 最优版本详细性能 | [第 3 节](#3-最终最优版本与详细性能) |

## 1. 任务和范围

组合批 v4，RTX 4060 Ti，冻结 b7969c3，float32 64³/128³/256³，21 组随机配对，每组 30 次，5 次预热。输入驻留、含输出分配，排除 JIT 与上传。依据用户自由组合和发布授权，联合验收沿用 1.05 几何平均、区间下界 >1、各档 ≤5% 退化。[台账](history/campaign-04.json) · [分析](../../analysis/optimization-analysis-01.md)。

## 2. 全部 25 项候选

### 第一批 · 15 个单机制候选

本批使用 9 组配对、每组 10 次。15 项均通过正确性，联合收益门槛均未通过。03 额外对照融合父版 02。[首批台账](history/campaign-03.json)



| 候选 | 主要改动 | 结果 | 评审 |
|---|---|---|---|
| [01](../../candidates/candidate-01/README.md) | 显式三维块映射消除取模 | [no_confirmed_gain](../../candidates/candidate-01/experiment-01.md) | [评审](../../candidates/candidate-01/review-01.md)，未达标 |
| [02](../../candidates/candidate-02/README.md) | 单线程计算三分量并复用中心 H | [no_confirmed_gain](../../candidates/candidate-02/experiment-01.md) | [评审](../../candidates/candidate-02/review-01.md)，未达标 |
| [03](../../candidates/candidate-03/README.md) | 基于 02 沿 x 分段推进和寄存器复用 | [no_confirmed_gain / parent_comparison](../../candidates/candidate-03/experiment-01.md) | [评审](../../candidates/candidate-03/review-01.md)，未达标 |
| [04](../../candidates/candidate-04/README.md) | 可表示时使用 32 位余数 | [no_confirmed_gain](../../candidates/candidate-04/experiment-01.md) | [评审](../../candidates/candidate-04/review-01.md)，未达标 |
| [05](../../candidates/candidate-05/README.md) | 分量区间减法替代公共取模 | [no_confirmed_gain](../../candidates/candidate-05/experiment-01.md) | [评审](../../candidates/candidate-05/review-01.md)，未达标 |
| [06](../../candidates/candidate-06/README.md) | 二次幂掩码与通用回退 | [no_confirmed_gain](../../candidates/candidate-06/experiment-01.md) | [评审](../../candidates/candidate-06/review-01.md)，未达标 |
| [07](../../candidates/candidate-07/README.md) | 输出指针 restrict | [no_confirmed_gain](../../candidates/candidate-07/experiment-01.md) | [评审](../../candidates/candidate-07/review-01.md)，未达标 |
| [08](../../candidates/candidate-08/README.md) | H 只读缓存访问 | [no_confirmed_gain](../../candidates/candidate-08/experiment-01.md) | [评审](../../candidates/candidate-08/review-01.md)，未达标 |
| [09](../../candidates/candidate-09/README.md) | E 与材料流式读写提示 | [no_confirmed_gain](../../candidates/candidate-09/experiment-01.md) | [评审](../../candidates/candidate-09/review-01.md)，未达标 |
| [10](../../candidates/candidate-10/README.md) | 同空间区域分量块交错 | [no_confirmed_gain](../../candidates/candidate-10/experiment-01.md) | [评审](../../candidates/candidate-10/review-01.md)，未达标 |
| [11](../../candidates/candidate-11/README.md) | 每线程处理两条相邻块的边 | [no_confirmed_gain](../../candidates/candidate-11/experiment-01.md) | [评审](../../candidates/candidate-11/review-01.md)，未达标 |
| [12](../../candidates/candidate-12/README.md) | 快轴显式坐标，超 grid 限额回退 | [no_confirmed_gain](../../candidates/candidate-12/experiment-01.md) | [评审](../../candidates/candidate-12/review-01.md)，未达标 |
| [13](../../candidates/candidate-13/README.md) | 慢轴周期边界比较 | [no_confirmed_gain](../../candidates/candidate-13/experiment-01.md) | [评审](../../candidates/candidate-13/review-01.md)，未达标 |
| [14](../../candidates/candidate-14/README.md) | 正常间距范围乘倒数 | [no_confirmed_gain](../../candidates/candidate-14/experiment-01.md) | [评审](../../candidates/candidate-14/review-01.md)，未达标 |
| [15](../../candidates/candidate-15/README.md) | warp shuffle 复用 z 邻点 | [no_confirmed_gain](../../candidates/candidate-15/experiment-01.md) | [评审](../../candidates/candidate-15/review-01.md)，未达标 |

#### 第一批性能测试

| 候选 / run | 三档配对 event 加速比 | 几何平均 | 95% 区间 | 单档退化条件 |
|---|---|---:|---|---|
| 01 / [run-10](../../runs/run-10/result.json) (screen) | 1.293 / 0.887 / 0.997 | 1.046 | 0.899–1.240 | False |
| 06 / [run-11](../../runs/run-11/result.json) (screen) | 1.087 / 1.015 / 0.966 | 1.022 | 0.919–1.107 | True |
| 02 / [run-12](../../runs/run-12/result.json) (screen) | 1.033 / 1.196 / 1.290 | 1.168 | 0.985–1.211 | True |
| 10 / [run-13](../../runs/run-13/result.json) (screen) | 0.957 / 1.146 / 1.227 | 1.104 | 0.908–1.187 | True |
| 04 / [run-14](../../runs/run-14/result.json) (screen) | 0.975 / 1.041 / 1.052 | 1.022 | 0.942–1.138 | True |
| 03 / [run-15](../../runs/run-15/result.json) (screen) | 0.963 / 1.641 / 1.175 | 1.229 | 0.963–1.313 | True |
| 03 / [run-16](../../runs/run-16/result.json) (parent) | 0.991 / 0.931 / 1.007 | 0.976 | 0.898–1.033 | False |
| 13 / [run-17](../../runs/run-17/result.json) (screen) | 1.034 / 1.009 / 1.012 | 1.018 | 0.969–1.136 | True |
| 05 / [run-18](../../runs/run-18/result.json) (screen) | 0.974 / 0.991 / 1.047 | 1.003 | 0.880–1.107 | True |
| 07 / [run-19](../../runs/run-19/result.json) (screen) | 1.042 / 0.993 / 1.042 | 1.025 | 0.841–1.195 | True |
| 08 / [run-20](../../runs/run-20/result.json) (screen) | 1.012 / 1.196 / 1.001 | 1.066 | 0.997–1.143 | True |
| 09 / [run-21](../../runs/run-21/result.json) (screen) | 1.155 / 1.196 / 1.045 | 1.130 | 0.896–1.237 | True |
| 11 / [run-22](../../runs/run-22/result.json) (screen) | 0.975 / 1.155 / 1.051 | 1.058 | 0.865–1.119 | True |
| 12 / [run-23](../../runs/run-23/result.json) (screen) | 0.952 / 0.998 / 1.048 | 0.998 | 0.874–1.130 | False |
| 14 / [run-24](../../runs/run-24/result.json) (screen) | 0.961 / 1.004 / 0.961 | 0.975 | 0.885–1.007 | True |
| 15 / [run-25](../../runs/run-25/result.json) (screen) | 1.040 / 0.898 / 0.862 | 0.930 | 0.856–1.066 | False |

各档 event/host 绝对中位数、噪声和样本见各候选实验报告。

| 网格 | 实现 / run | 核 µs 中位（Q1–Q3） | 有效 GB/s | FLOP/B | GFLOP/s | 有效算力/峰值 | 有效带宽/峰值 |
|---|---|---:|---:|---:|---:|---:|---:|
| 64³ | [基准 run-26](../../runs/run-26/diagnostic.log) | 21.464 (21.226–21.543) | 1172.467 | 0.40625 | 476.315 | 2.17% | 407.06% |
| 64³ | [02 run-27](../../runs/run-27/diagnostic.log) | 12.969 (12.683–13.238) | 1940.460 | 0.40625 | 788.312 | 3.58% | 673.70% |
| 128³ | [基准 run-28](../../runs/run-28/diagnostic.log) | 578.738 (556.585–604.428) | 347.872 | 0.40625 | 141.323 | 0.64% | 120.78% |
| 128³ | [02 run-29](../../runs/run-29/diagnostic.log) | 464.109 (464.030–464.268) | 433.792 | 0.40625 | 176.228 | 0.80% | 150.61% |
| 256³ | [基准 run-30](../../runs/run-30/diagnostic.log) | 4487.181 (4484.942–5185.569) | 358.936 | 0.40625 | 145.818 | 0.66% | 124.62% |
| 256³ | [02 run-31](../../runs/run-31/diagnostic.log) | 3423.730 (3423.245–3583.832) | 470.426 | 0.40625 | 191.111 | 0.87% | 163.32% |

上表为独立核时间诊断，有效性能按相同 96 B / 39 FLOP 每点口径折算。每档 31 条活动、零丢失。无硬件利用率实测。

### 第二批 · 10 个组合候选


| 候选 | 主要改动 | 实验 | 评审 | 最终决定 |
|---|---|---|---|---|
| [01+02](../../candidates/candidate-01+02/README.md) | 显式坐标＋三分量融合 | [initial_pass / ready_for_review](../../candidates/candidate-01+02/experiment-01.md) | [评审](../../candidates/candidate-01+02/review-01.md) | 复测通过，保留实验版本 |
| [01+02+03](../../candidates/candidate-01+02+03/README.md) | 三分量融合＋显式坐标＋x 推进四层 | [initial_pass / ready_for_review](../../candidates/candidate-01+02+03/experiment-01.md) | [评审](../../candidates/candidate-01+02+03/review-01.md) | 复测通过，保留实验版本 |
| [01+02+03-r02](../../candidates/candidate-01+02+03-r02/README.md) | 显式坐标融合＋x 推进两层 | [initial_pass / ready_for_review](../../candidates/candidate-01+02+03-r02/experiment-01.md) | [评审](../../candidates/candidate-01+02+03-r02/review-01.md) | 复测通过，保留实验版本 |
| [01+02+09](../../candidates/candidate-01+02+09/README.md) | 三分量融合＋显式坐标＋流式读写 | [initial_pass / ready_for_review](../../candidates/candidate-01+02+09/experiment-01.md) | [评审](../../candidates/candidate-01+02+09/review-01.md) | 复测通过，保留实验版本 |
| [01+02-r02](../../candidates/candidate-01+02-r02/README.md) | 显式坐标融合，128 线程块 | [initial_pass / ready_for_review](../../candidates/candidate-01+02-r02/experiment-01.md) | [评审](../../candidates/candidate-01+02-r02/review-01.md) | **排名第 1，已采纳并发布** |
| [01+02-r03](../../candidates/candidate-01+02-r03/README.md) | 按负载选择融合映射（小档线性融合、大档显式融合） | [initial_pass / ready_for_review](../../candidates/candidate-01+02-r03/experiment-01.md) | [评审](../../candidates/candidate-01+02-r03/review-01.md) | 复测通过，保留实验版本 |
| [02+06](../../candidates/candidate-02+06/README.md) | 三分量融合＋二次幂索引 | [no_confirmed_gain](../../candidates/candidate-02+06/experiment-01.md) | [评审](../../candidates/candidate-02+06/review-01.md) | 未通过联合验收 |
| [02+06+09](../../candidates/candidate-02+06+09/README.md) | 二次幂融合＋流式读写 | [initial_pass / ready_for_review](../../candidates/candidate-02+06+09/experiment-01.md) | [评审](../../candidates/candidate-02+06+09/review-01.md) | 复测通过，保留实验版本 |
| [02+06-r02](../../candidates/candidate-02+06-r02/README.md) | 二次幂融合，128 线程块 | [no_confirmed_gain](../../candidates/candidate-02+06-r02/experiment-01.md) | [评审](../../candidates/candidate-02+06-r02/review-01.md) | 未通过联合验收 |
| [02+09](../../candidates/candidate-02+09/README.md) | 三分量融合＋流式读写 | [initial_pass / ready_for_review](../../candidates/candidate-02+09/experiment-01.md) | [评审](../../candidates/candidate-02+09/review-01.md) | 复测通过，保留实验版本 |

#### 第二批性能测试

| 候选 | run | 三档配对加速比 | 几何平均 | 95% 区间 | 单档条件 |
|---|---|---|---:|---|---|
| 01+02 | [run-32](../../runs/run-32/result.json) screen | 0.977 / 1.289 / 1.226 | 1.156 | 1.049–1.188 | True |
| 01+02 | [run-33](../../runs/run-33/result.json) retest | 0.981 / 1.200 / 1.166 | 1.111 | 1.055–1.207 | True |
| 02+06 | [run-34](../../runs/run-34/result.json) screen | 0.948 / 1.332 / 1.191 | 1.146 | 1.084–1.197 | False |
| 01+02+09 | [run-35](../../runs/run-35/result.json) screen | 0.991 / 1.216 / 1.166 | 1.120 | 1.079–1.183 | True |
| 01+02+09 | [run-36](../../runs/run-36/result.json) retest | 0.959 / 1.253 / 1.182 | 1.124 | 1.017–1.169 | True |
| 01+02+03 | [run-37](../../runs/run-37/result.json) screen | 0.975 / 1.166 / 1.211 | 1.112 | 1.066–1.155 | True |
| 01+02+03 | [run-38](../../runs/run-38/result.json) retest | 0.987 / 1.230 / 1.210 | 1.137 | 1.107–1.181 | True |
| 01+02-r02 | [run-39](../../runs/run-39/result.json) screen | 1.005 / 1.346 / 1.200 | 1.175 | 1.114–1.199 | True |
| 01+02-r02 | [run-40](../../runs/run-40/result.json) retest | 1.023 / 1.234 / 1.203 | 1.149 | 1.107–1.191 | True |
| 02+06-r02 | [run-41](../../runs/run-41/result.json) screen | 0.934 / 1.179 / 1.182 | 1.092 | 1.070–1.139 | False |
| 02+09 | [run-42](../../runs/run-42/result.json) screen | 1.009 / 1.337 / 1.203 | 1.175 | 1.110–1.198 | True |
| 02+09 | [run-43](../../runs/run-43/result.json) retest | 1.002 / 1.196 / 1.205 | 1.130 | 1.078–1.190 | True |
| 01+02-r03 | [run-44](../../runs/run-44/result.json) screen | 0.985 / 1.104 / 1.199 | 1.093 | 1.038–1.147 | True |
| 01+02-r03 | [run-45](../../runs/run-45/result.json) retest | 0.954 / 1.180 / 1.201 | 1.106 | 1.083–1.164 | True |
| 01+02+03-r02 | [run-46](../../runs/run-46/result.json) screen | 0.976 / 1.302 / 1.197 | 1.150 | 1.112–1.173 | True |
| 01+02+03-r02 | [run-47](../../runs/run-47/result.json) retest | 0.977 / 1.173 / 1.188 | 1.109 | 1.010–1.225 | True |
| 02+06+09 | [run-48](../../runs/run-48/result.json) screen | 1.054 / 1.186 / 1.216 | 1.150 | 1.101–1.194 | True |
| 02+06+09 | [run-49](../../runs/run-49/result.json) retest | 0.970 / 1.190 / 1.209 | 1.118 | 1.060–1.169 | True |

各档绝对 event/host 时间及 IQR 见候选实验报告。

## 3. 最终最优版本与详细性能

**最终采用 cuda_opt20（candidate-01+02-r02）。** 以两次验证中较低的几何平均作为保守排序指标，候选排序为 01+02-r02 (1.149), 02+09 (1.130), 01+02+09 (1.120), 02+06+09 (1.118), 01+02+03 (1.112), 01+02 (1.111), 01+02+03-r02 (1.109), 01+02-r03 (1.093)。

显式坐标消除线性坐标取模，单线程计算三个分量减少中心 H 重读。针对超出 grid.y/z 限制的形状采用线性融合回退，原 cuda_b256 仍可显式调用。

### 技术改动与数据流

| 项目 | b7969c3 · cuda_b256 | 4dc29da · cuda_opt20 |
|---|---|---|
| 每线程工作 | 更新一条电场边 | 同时更新三个电场分量 |
| 线程块与有效线程 | 256×1，3N | 32×4，N |
| 前驱定位 | 线性边号与 64 位取模 | 由块号、线程号定位 i、j、k，周期首点用偏移回绕 |
| 每格点 H 标量读取 | 6 个中心值和 6 个邻点 | 3 个中心值和 6 个邻点 |
| FP32 源码逻辑流量 | 96 B/点 | 84 B/点 |
| 源码逻辑计算强度 | 39/96 ≈ 0.406 FLOP/B | 39/84 ≈ 0.464 FLOP/B |

以 256³ 为例，旧核启动 196608 个块，新核启动 8×64×256 个块。每个 warp 沿 z 连续访问，线程读取 Hx、Hy、Hz 后各用于两项旋度。三个输出仍按原 SoA 偏移写回。前驱由首坐标判断，长度一时回到自身。grid.y 或 grid.z 超限时由线性融合核接管。对照 [原核](../../baseline/history/b7969c3/source/src/fdtd/yee_electric_field_update_3d.cu)、[新核](../../experiments/experiment-optimize-01+02-r02/src/fdtd/yee_electric_field_update_3d_xyz128.cu)和[完整补丁](../../candidates/candidate-01+02-r02/change.patch)。

每点源码流量减少 12.5%。按下表 CUPTI 中位数及 84 B 计算，新实现三档源码逻辑带宽依次为 1700.39、364.98、365.23 GB/s。固定算法带宽采用 96 B 以便跨版本比较。缓存命中和并发调度影响实际 DRAM 访问。小档整算子收效有限，单次核时间下降无法等比例转化为整算子收益。各批采样数不同，各组合分别对照冻结版，缺少前两名同场对照，排序仅适用于本轮样本。

### 3.1 最优版本整算子配对性能

RTX 4060 Ti，FP32、64³/128³/256³。每次预热 5 次，21 组随机配对，每组 30 次。event 和同步 host 分别统计中位数。配对加速比按每组 event 时间之比的中位数计算。IQR 为四分位距除以中位数。

**初测（[run-39](../../runs/run-39/result.json)）**

| 负载 | 旧基准 event µs | 最优 event µs | 配对加速比 | 旧基准 host µs | 最优 host µs | event 相对 IQR 基准 / 最优 |
|---|---:|---:|---:|---:|---:|---:|
| 64³ | 42.940 | 41.711 | 1.005× | 44.161 | 42.978 | 12.5% / 11.5% |
| 128³ | 656.852 | 552.141 | 1.346× | 667.148 | 560.921 | 14.1% / 15.8% |
| 256³ | 4908.233 | 4068.479 | 1.200× | 4907.591 | 4103.343 | 7.3% / 8.6% |

几何平均 **1.175×**，95% bootstrap 区间 1.114–1.199，单规格退化门槛通过。

**独立复测（[run-40](../../runs/run-40/result.json)）**

| 负载 | 旧基准 event µs | 最优 event µs | 配对加速比 | 旧基准 host µs | 最优 host µs | event 相对 IQR 基准 / 最优 |
|---|---:|---:|---:|---:|---:|---:|
| 64³ | 43.418 | 42.871 | 1.023× | 44.256 | 43.693 | 11.7% / 11.3% |
| 128³ | 653.714 | 534.323 | 1.234× | 656.471 | 538.337 | 15.7% / 14.9% |
| 256³ | 4924.544 | 4084.453 | 1.203× | 5042.706 | 4128.759 | 7.9% / 6.8% |

几何平均 **1.149×**，95% bootstrap 区间 1.107–1.191，单规格退化门槛通过。

### 3.2 最优版本核函数与有效性能

本节采用 CUPTI 独立采集的单次 kernel GPU 活动起止时间，用于核本体诊断和有效性能折算。第 3.1 节的普通配对 CUDA event 时间是优化验收和最终排名依据；同步 host 时间用于辅助评价调用开销。核函数与整算子的计时窗口不同，均应保留，不能跨窗口相减或相除判定收益。

| 网格 | 实现 / run | 核时间 µs 中位（Q1–Q3） | 有效 GB/s | FLOP/B | GFLOP/s | 有效算力/峰值 | 有效带宽/峰值 | 核时间加速比（独立中位数比） |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 64³ | 旧基准 [run-50](../../runs/run-50/diagnostic.log) | 20.351 (19.922–20.526) | 1236.589 | 0.40625 | 502.364 | 2.28% | 429.32% | 1.000× |
| 64³ | cuda_opt20 [run-51](../../runs/run-51/diagnostic.log) | 12.950 (12.918–13.029) | 1943.307 | 0.40625 | 789.468 | 3.59% | 674.68% | 1.572× |
| 128³ | 旧基准 [run-52](../../runs/run-52/diagnostic.log) | 559.057 (558.786–571.224) | 360.118 | 0.40625 | 146.298 | 0.66% | 125.03% | 1.000× |
| 128³ | cuda_opt20 [run-53](../../runs/run-53/diagnostic.log) | 482.656 (466.289–497.065) | 417.122 | 0.40625 | 169.456 | 0.77% | 144.82% | 1.158× |
| 256³ | 旧基准 [run-54](../../runs/run-54/diagnostic.log) | 5774.659 (4731.325–7256.132) | 278.910 | 0.40625 | 113.307 | 0.52% | 96.83% | 1.000× |
| 256³ | cuda_opt20 [run-55](../../runs/run-55/diagnostic.log) | 3858.611 (3736.210–5743.947) | 417.407 | 0.40625 | 169.572 | 0.77% | 144.92% | 1.497× |


核时间加速比 = 同规格旧基准 CUPTI 核时间中位数 / 候选 CUPTI 核时间中位数。两版各独立采集 31 次核活动，属于核级诊断比值，普通配对 CUDA event 仍为验收和排名依据。


按相同 96 B、39 FLOP 每格点的有效计算口径，31 个 CUPTI 活动/规格，零丢失。融合实际源码逻辑读取量减少，表内采用统一算法工作量口径。NCU 权限不足，实际 DRAM GB/s、DRAM 强度和硬件利用率未采集。

### 3.3 正确性、适用范围与性能瓶颈

两轮各 32 项正确性检查通过，最大绝对误差 4.76837e-7。正式库与隔离安装各 7 项测试、32 项公共回归及 8 项超 grid 限制/退化尺寸的 FP32/64 检查均通过。性能收益范围为 RTX 4060 Ti 的上述 FP32 规格。实际 DRAM 流量、SM 利用率缺少 NCU 计数证据，256³ 独立核时间样本波动明显，尚未确认硬件性能瓶颈。

[最优版本实验报告](../../candidates/candidate-01+02-r02/experiment-01.md) · [独立评审](../../candidates/candidate-01+02-r02/review-01.md) · [正式库验证](../../runs/check-07/library.log) · [回退检查](../../runs/check-07/fallback.log)。

## 4. 证据与交付

最终发布 01+02-r02 / cuda_opt20，远端提交 [4dc29da](https://github.com/yunpeng23/EM-Kernel-Lib/commit/4dc29dada666e1e8e1295a8664d0aca1c1c28024)。经原始清单复核，33 个源码文件与 run-39/40 完全一致。正式库及隔离安装各 7 项、公共 32 项、超 grid 限制回退 8 项均通过。见[新基准](../../baseline/README.md)。[旧基准](../../baseline/history/b7969c3/README.md)保留。用户本次授权选择最优并发布，实际执行已完成。

## 5. 停止原因

组合批 10 个组合完成初测，8 项独立复测通过。18 次配对、6 次诊断，累计候选及诊断额度用尽，组合批约 6 分 39 秒结束测量阶段，30 分钟内完成。硬件性能瓶颈仍未确认。以通过两次验收中较低几何平均排序，选择 01+02-r02，初测 1.175×、复测 1.149×。
