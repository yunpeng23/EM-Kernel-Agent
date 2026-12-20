# 算子性能测量协议

结论绑定实际源码、设备、workload 和窗口。测量需完成设备识别、预热、重复采样和异常检查，主指标采用 host/CUDA event。

## 1. 固定条件与设备

记录源码、任务、dtype、shape、参数、布局、种子、基线/候选、Python/NumPy/CuPy、驱动和 runtime。固定逻辑设备、型号、BDF、可见性映射和 stream。换设备两者均重测。

`doctor` 记录设备信息，不保证 GPU 空闲或独占；用 `nvidia-smi` 核对进程、占用和映射，不假定逻辑 1 是空闲物理 GPU。竞争、温度或频率变化无法排除时说明限制并调查噪声。

## 2. 当前计时窗口

| 后端 | 主指标 | 另存指标 | 含义 |
| --- | --- | --- | --- |
| NumPy | `host_sync_ms` | 无 | 同步后的 host 调用窗口，含 Python/系统开销 |
| CUDA | `device_event_ms` | `host_sync_ms` | 当前 stream 的 event 窗口；host 另含调用及等待 |

窗口前先同步。CUDA 记录 start event，发射 batch 次调用，记录 end 并等待；host 从 start 记录后到同步结束。两窗口不同，不能简单相减得到精确 launch 成本。event 可能含 Python 发射间隙，单个核函数耗时另用 CUPTI 活动记录或独立 NCU 采集。

CUDA 优化默认以整算子 CUDA event 的普通配对样本作为收益验收、退化约束和版本排名依据。CUPTI 记录目标核函数 GPU 活动的起止时间，NCU 提供独立诊断核时间；用于分析核本体及按核时间计算有效带宽和有效算力。同步 host 时间辅助反映调用到完成的延迟。三类测量分别标注范围和来源，独立核时间不得代替整算子配对验收，也不得用不同采样窗口的中位数相减估算精确开销。优化报告可在 CUPTI 或 NCU 诊断表列核时间加速比。同条件核级配对优先；若独立采集两版，在设备、输入、精度、目标核范围及采集方式可比时，使用基准核时间中位数除以候选核时间中位数，明确标为独立核时间中位数比，不能作为配对置信区间、收益验收或版本排名依据。

输入准备/上传、reference、正确性、首次 JIT 排除；正常调用的输出分配包含。CSR 库矩阵在 warmup 建立复用。总耗时除 batch 是该重复模式平均，不是独立冷启动。

当前不含整求解器、端到端传输、网格生成和 I/O。需要时另做实验。实现见 `agent/measurement.py` 和 `agent/backends.py`。

## 3. 正确性与分阶段计时

开发阶段只对本次交付的一个实现计时。独立参考只用于正确性验证。禁止启动基线与候选的配对测量、计算加速比或生成候选排名和推荐。该约束覆盖开发任务、计时、自动摘要和交付报告。

未指定测试负载时，开发 bench 默认按小、中、大三档分别验证和计时。各算子在框架内定义适合自身的尺寸，二维标量横电算子依次为 512×512、2048×2048、4096×4096。明确指定的规格优先，不自动补齐其他档位。

框架 benchmark 通过 `tools/bench_operator.py` 调用 `agent.workflow.benchmark`，只测注册的默认实现或 `--implementation` 指定的一个实现。规格优先级为重复传入的 `--shape`、`--task` 文件的 `cases`、框架默认三档。`--profile` 仅用于独立诊断。优化任务确认后通过 `python -m agent optimize` 执行配对搜索。

仅在优化任务确认后，固定基线与候选的源码身份，在相同设备、输入和计时窗口下采集配对样本。加速比只列在优化报告的性能测试部分。整算子和核函数分别比较，禁止跨窗口相除。缺少可比样本时标记未测，不使用历史单版本中位数拼算。

开发只测交付实现，优化依次测基线和候选。分别验证固定检查集、物理检查和实际 benchmark 输入；失败候选拒绝，不采性能判收益。

任务显式规定 warmup/repeats/batch。开发阶段预热后重复采样单一版本。优化阶段每 case 两者预热后同步；每 repeat 随机选择基线/候选先后，顺序和两套耗时存 JSON。固定种子复现安排，不保证系统调度一致。

不能只挑最快一次或有收益规格。更改 batch、缓存或工作集后另作比较，首次与稳态分开；重复小 batch 不等同实际调用分布。

## 4. 优化阶段的加速比与推荐

规格 $i$ 的配对耗时为 $b_{ij}$、$c_{ij}$：

$$
\ell_{ij}=\log(b_{ij}/c_{ij}),\quad s_i=\exp(\operatorname{median}_j\ell_{ij}),\quad
S=\exp\left(\frac1N\sum_i\operatorname{median}_j\ell_{ij}\right).
$$

基线/候选中位耗时之比未必等于配对比的中位数。当前每规格内对对数比有放回抽样，固定种子生成 500 个汇总值，2.5%/97.5% 分位形成描述性 95% 区间。

单次统计达标同时要求 `S >= min_speedup`、区间下界严格大于 1、每规格 `s_i >= 1/(1+max_regression)`。后者限制候选相对基线的耗时退化。推荐不等于采纳，无可信收益保留基线。

区间不覆盖输入选择偏差、多候选的多重比较、非独立噪声或未来 workload。初测达标后须在相同条件下独立复测，保留两次记录。

## 5. 异常与额外指标

零、负数、非有限时间不可用于收益。突跳、顺序效应、驱动错误、热节流或进程干扰需保存样本调查，不能隐去规则删除慢样本或将失败 run 改成功。

### 5.1 基础测量与计算

开发阶段只汇总单一交付版本各规格的 event、同步 host 时间和离散程度，再用 CUPTI 活动时间戳或独立 NCU 测核时间，注明采样范围与来源。按核时间中位数 $t$（秒）、算法有效运算量 $F$（FLOP）和逻辑访存量 $B$（字节）计算以下指标。

| 指标 | 计算与限制 |
| --- | --- |
| 有效带宽 | $B/(10^9 t)$ GB/s |
| 算法计算强度 | $F/B$ FLOP/B |
| 有效算力 | $F/(10^9 t)$ GFLOP/s |
| 有效算力利用率 | 有效算力除以同精度参考算力峰值，按百分比表示 |
| 逻辑带宽／显存峰值 | 有效带宽除以显存峰值，按百分比表示。缓存复用时可超过 100%，不能当作实际 DRAM 利用率 |

说明复数运算、常数项、索引和重复访问的计数约定，记录峰值来源。分子与计时范围必须一致，缺失输入则不计算。多核算子若按整算子 event 推导，必须单列口径。基础测量不依赖计数器权限。

#### 可选硬件计数器指标

普通运行按第 2–4 节判断整次算子收益。另起进程用 NVIDIA Nsight Compute（NCU）诊断每个核函数。独立命令及归档位置见[运行指南](RUNNING.md#诊断和证据迁移)。两次实验绑定相同设备、源码身份、实现 ID、输入、精度、布局和 launch 参数。

| 指标 | 数据源与计算 | 解释 |
| --- | --- | --- |
| 算子时间 | CUDA event，另列同步 host，ms/调用 | 包含组成该算子的全部 launch |
| 核函数时间 | `gpu__time_duration.sum`，换算为 µs | 单次 launch；下式 $t$ 用秒 |
| DRAM 带宽 | $B/(10^9 t)$ GB/s | $B$ 为 `dram__bytes_read.sum` 和 `dram__bytes_write.sum` 合计字节 |
| 计算强度 | $F/B$ FLOP/B | 同一 launch 的实执行浮点运算与 DRAM 流量 |
| 算力吞吐与利用率 | $P=F/(10^9 t)$ GFLOP/s，$100P/P_{peak}$ % | 分母为同设备、同精度、同指令路径的峰值 GFLOP/s，附来源和时钟条件 |
| DRAM 吞吐利用率 | `dram__throughput.avg.pct_of_peak_sustained_elapsed` | NCU 对持续峰值的百分比；另算字节带宽利用率时写出 $100 BW/BW_{peak}$ 及基准来源 |
| SM 吞吐利用率 | `sm__throughput.avg.pct_of_peak_sustained_elapsed` | 反映 SM 吞吐管线繁忙程度，不能据此推算 FLOP/s 或占用率 |

FP32 标量指令计数取下方三个 pred-on 指标，$F=N_{FADD}+N_{FMUL}+2N_{FFMA}$。复数按实际实数指令计。FP64 另查 DADD、DMUL、DFMA。混合精度、Tensor Core、特殊函数或除法不在该公式覆盖范围内，单列方法或标部分覆盖。按算法推算的有用 FLOP 与逻辑字节另列为估算。整算子有效算力利用率可用每次调用的有用 FLOP 除以 event 秒数和同单位峰值，注明算法约定。缺分母、流量为零或计数不完整时对应比例填不可计算。

### 5.2 NCU 独立采集

此项为可选的硬件诊断。

确认任务和预算后，先核对工具、GPU 映射和权限。下例为本机 WSL 的 CUDA 12.6 路径，其他环境按实际安装替换。

```bash
NCU=$(command -v ncu || echo /usr/local/cuda-12.6/bin/ncu)
"$NCU" --version
nvidia-smi
"$NCU" --query-metrics --query-metrics-mode all
# 离线核对 AD106 指标名，不能证明有计数器权限
"$NCU" --query-metrics --chips ad106 --query-metrics-mode all
```

以下示例只运行单实现 NCU 诊断。在仓库根目录激活环境，设置 RUN 指向已核对的普通计时目录，确认 task.json 符合当前入口的输入格式。核对设备、实现、源码与输入，禁止为生成诊断配置而启动优化搜索。

```bash
PROJECT=projects/fdfd/scalar_transverse_electric_2d
BENCH="$PROJECT/experiments/experiment-develop-01/benchmark/fdfd/bench_scalar_transverse_electric_2d.py"
: "${RUN:?请设置已核对的运行目录}"
OUT="$RUN/ncu-01"
mkdir "$OUT" || exit 1
NCU=$(command -v ncu)
metrics=gpu__time_duration.sum,dram__bytes_read.sum,dram__bytes_write.sum
metrics+=,dram__throughput.avg.pct_of_peak_sustained_elapsed,sm__throughput.avg.pct_of_peak_sustained_elapsed
metrics+=,smsp__sass_thread_inst_executed_op_fadd_pred_on.sum,smsp__sass_thread_inst_executed_op_fmul_pred_on.sum,smsp__sass_thread_inst_executed_op_ffma_pred_on.sum
for i in 0 1; do
  for repeat in 1 2 3; do
    file="$OUT/case$i-$repeat"
    "$NCU" --nvtx --nvtx-include 'op/' --metrics "$metrics" --clock-control none \
      --cache-control all --export "$file" python "$BENCH" --backend cuda \
      --task "$RUN/task.json" --profile cuda_b256 --case-index "$i" > "$file.log" 2>&1 || exit 1
    "$NCU" --import "$file.ncu-rep" --page raw --csv --print-units base > "$file.csv" || exit 1
  done
done
```

`--profile` 使用零基规格下标，先执行独立参考检查、预热和同步，然后在 NVTX `op` 中只标记目标实现，默认一次调用。独立采集时替换实现 ID 和规格范围。重试另建递增的诊断子目录。若 NCU 无权限，可用 CUPTI 活动记录的 GPU 起止时间测核时间，使用 `--profile-calls` 指定重复数，核实实际启动数并排除验证与预热。该方法不提供 DRAM 和指令计数。普通计时与诊断时间不得混算。

检查范围内的 kernel 名、launch 数、grid/block、stream 和单位。保存命令、版本、报告、CSV、重放次数、缓存控制与频率状态。NCU 重放和缓存刷新会改变负载，短 kernel 应独立重复并报告离散程度。多 kernel 的串行范围可汇总同口径字节和 FLOP 后再求比值，禁止直接平均百分比；存在并发时分 kernel 展示，时间之和不能代表算子延迟。无匹配 launch、指标缺失或权限错误须报告具体原因，禁止填零或纳入正常配对样本。

出现 `ERR_NVGPUCTRPERM` 时记录未采集，由设备管理员按 [NVIDIA 权限说明](https://developer.nvidia.com/ERR_NVGPUCTRPERM) 核查宿主机设置。若任务要求实测硬件计数，保持该项待验。查阅 [NCU CLI](https://docs.nvidia.com/nsight-compute/NsightComputeCli/index.html) 和 [指标与重放说明](https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html)。

理论带宽、逻辑字节估算有效带宽、实采 DRAM 流量是不同量，需说明公式、缓存和读写口径。见 [MICROBENCHMARK.md](MICROBENCHMARK.md) 与 [CUDA_ISA.md](CUDA_ISA.md)。

## 6. 预算、记录与边界

预算在设备准备、源码清单、环境收集之后开始；验证/reference、预热、采样消耗预算。在阶段和样本间检查，不能抢占当前 native 调用、kernel 或 JIT，不是硬超时、显存限额或隔离。候选和输入规模另有限制。

每 run 保存任务、源码路径及哈希、环境、验证、样本和汇总，期间源码变化使本次失效。锁按任务名生效，不同项目锁不保证共享 GPU 独占。`knowledge/measurement_policy.json` 不自动合并到任务，实际以归档 task.json 为准。

设备验证状态以实际算子的开发报告和运行证据为准。API 依据：[CuPy 性能说明](https://docs.cupy.dev/en/stable/user_guide/performance.html)、[RawKernel](https://docs.cupy.dev/en/stable/reference/generated/cupy.RawKernel.html)。

## 统计通过与评审

`summary.eligible_for_recommendation` 是兼容历史格式的单次统计判据。必须同时检查 run 完成、候选状态和源码校验。初测通过只标记 `initial_pass`，独立复测再次达标标记 `ready_for_review`。父版对照、工程回放、校准、诊断都不能替代复测。正式推荐由评审记录。

## 采样与工作量

最优版本须对照冻结版说明瓶颈、关键代码与补丁、线程映射、访存与数据复用、理论工作量变化、实测反证和回退。按规格展示 event、host、核时间、配对收益与波动。区分固定算法字节、当前实现源码逻辑字节及硬件实测 DRAM 字节，分别计算带宽和强度，标明分母、来源及缺项。

短采样仅用于确定正式重复次数和 batch。任务书预先固定噪声容限、复测和决选规则。跨批次改变采样量时按批次列示，保留修改依据。

配对输出逐规格保存 baseline_relative_iqr 与 candidate_relative_iqr（四分位距除以中位数）及 paired_time_change（配对时间变化率，正值表示变慢）。历史记录可从原始样本复算。

## 交接与证据校验

手工 CUDA 测量前使用 gpu-check 按物理设备互斥。已带锁的正式入口直接执行。排查其他用户和 Windows 侧负载。执行步骤见[交付指南](DELIVERY.md)。
