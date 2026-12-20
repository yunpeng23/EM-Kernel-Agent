# 环境准备与运行

当前只开展 TE2D。按 README 确认相应任务后，在项目根目录执行对应阶段的命令。环境放在源码目录之外。

## 安装

从 Agent 根目录安装两个独立包。先初始化子模块，激活工作区外的 Python 环境，执行 `python -m pip install -e ./frameworks/EM-Kernel-Lib -e .`。只使用算子时可在算子库仓库执行 `python -m pip install .`。

## CPU 检查

CPU 需要 Python 3.9+ 与 NumPy：

```bash
python -m agent list
python -m agent doctor --backend numpy
python -B frameworks/EM-Kernel-Lib/benchmark/fdfd/bench_scalar_transverse_electric_2d.py --backend numpy --shape 17 23
python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend numpy
```

## NVIDIA CUDA

NVIDIA 建议 Python 3.11+，环境建在源码外并先激活。按 [CuPy 官方兼容说明](https://docs.cupy.dev/en/stable/install.html) 选择一个包，例如 CUDA 12 使用 `numpy cupy-cuda12x`，不要同时安装多个 CuPy 变体。

```bash
python -m agent doctor --backend cuda
python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend cuda
# 核对冻结版本与累计状态
python -m agent campaign status --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.json
```

`--device 1` 是逻辑设备编号，先用 nvidia-smi 核对映射与占用。设置 `EM_KERNEL_TEST_CUDA=1` 才尝试 CUDA 测试；启用后缺环境会报错。CUDA 请求不会静默回退 CPU。任务可设置 dtype、网格、参数、种子、候选、预算、warmup/repeats/batch 和收益门槛；时间预算是协作检查，不能抢占当前原生调用。

## 算子性能脚本

未指定测试负载时，开发 bench 默认按小、中、大三档分别验证和计时。各算子在框架内定义适合自身的尺寸，二维标量横电算子依次为 512×512、2048×2048、4096×4096。明确指定的规格优先，不自动补齐其他档位。

框架 benchmark 通过 `tools/bench_operator.py` 调用 `agent.workflow.benchmark`，只测注册的默认实现或 `--implementation` 指定的一个实现。规格优先级为重复传入的 `--shape`、`--task` 文件的 `cases`、框架默认三档。`--profile` 仅用于独立诊断。优化按下节使用 `experiment`。仅对已在发布包登记的参数候选，可在活动任务内用 `optimize` 顺序调度，每个实现独立预留并保存 run。

开发性能入口位于 `frameworks/EM-Kernel-Lib/benchmark/<分类>/`。实际配置、原始样本与绝对耗时归档到对应 run，参数说明见 [TASK_INPUT.md](TASK_INPUT.md)，测量规则见 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)。

## 更新与继续开发

继续已有任务前读取任务书和报告，核对当前 commit、源码身份和目标设备。更新时先保护本地修改，不覆盖实验与历史运行；检查步骤见 [SERVER_UPDATE.md](SERVER_UPDATE.md)。仓库地址、分支和发布范围见 [REPOSITORY.md](REPOSITORY.md)。

## 冻结基准实验入口

使用仓库根目录、已初始化的算子库子模块和外部 Python 环境。基准版本必须存在于算子库的本地 Git 历史。只加载经过审阅的本地实验源码。包名隔离用于分离注册、调用和参考，无法沙箱化任意代码。任务 JSON 只提供数据，不能传入执行命令。

先确认任务书、设备和预算。任务书第 0 节应明确单一状态“已确认”，删除模板中的可选状态列表。下例使用已有候选 07 演示，不能据此重新开启已结束的优化任务。

```bash
T=projects/fdfd/scalar_transverse_electric_2d/optimization-task.json
python -m agent campaign status --task "$T"
# 完成确认后、开始分析前执行一次，四个值采用本轮获批限额
python -m agent campaign begin --task "$T" --seconds "$SECONDS_LIMIT" --rounds "$ROUNDS" --candidates "$CANDIDATES" --diagnostics "$DIAGNOSTICS"
python -m agent diagnose --task "$T" --tool cupti --implementation cuda_b256 --case 1
python -m agent experiment --task "$T" --experiment 07 --implementation cuda_opt07
# 仅初测通过后使用相同身份独立复测
python -m agent experiment --task "$T" --experiment 07 --implementation cuda_opt07 --retest
python -m agent campaign close --task "$T"
```

- `baseline/release.json` 包含完整提交、源码清单摘要、算子名、各后端基准和额外验证尺寸。加载时核对发布提交逐文件内容。冻结包提供参考、工作负载和物理检查。独立实验包只提供被测实现。框架新增算子应通过分类注册表、工作负载生成器、参考和验证入口接入，按算子建立发布清单，通用控制器不内置算子名、形状或候选 ID。
- `--experiment 02+05+08 --implementation cuda_opt08 --parent 02+05 cuda_opt05` 测直接父版本。正式验收必须另对冻结发布版。已在发布版登记的参数候选可省略实验号。使用 `--replay` 单独做工程回放，不计入优化轮次、不参与推荐，不能代替正式实验或复测。
- `optimization-state.json` 保留确认任务和发布身份、启动时间与已预留记录。活动壁钟累计分析、准备与执行时间。显式暂停期间冻结余额。每次配对调用占一轮，父版对照单列，复测不增加候选数。失败也占额度。正常中断后读取状态继续未执行项。进程崩溃后确认没有活动控制端，核对遗留锁和 run，再清理失效锁，使用 `campaign recover` 将未完成预留记为中断。禁止覆盖已完成 run。新任务开始前归档关闭的状态文件，变更范围需复审。
- `initial_pass` 仅为单次统计通过。相同任务、相同候选源码复测再次达标才进入 `ready_for_review`。执行器保留发布基准，实际推荐、采纳、发布与新基准分别由评审和授权决定。状态不代替真实授权。

## 诊断和证据迁移

`diagnose` 的 `--case` 从 0 计数。CUPTI 使用 g++ 和 CUDA 12 的头文件、libcupti，在系统临时目录编译，独立进程预热后采集 31 次活动。NCU 使用 `--tool ncu`，仅圈定 NVTX op 范围内一次调用，保留原生报告、CSV 或失败日志。不同设备及版本的指标需逐项检查。微基准选项见 [MICROBENCHMARK.md](MICROBENCHMARK.md)。所有诊断单独保存到项目 runs/run-XX，禁止用 profiler 重放结果判断收益。

```bash
python -m agent evidence export --task "$T" /tmp/te-evidence.zip
# 在已同步相应源码和任务、目标编号均不存在的机器上恢复
python -m agent evidence restore --task "$T" /tmp/te-evidence.zip
```

归档只迁移项目 runs 下的编号目录。只接收可信归档，检查可用空间，按文件核对 SHA-256，遇同名目录拒绝恢复。原始运行路径保留历史值。归档包含本机环境信息，分享前检查隐私，默认不提交 Git。

## 预算管理和基准切换

令 T 指向项目 optimization-task.json。以下命令按场景单独使用。

| 命令 | 场景 |
|---|---|
| `python -m agent campaign status --task "$T"` | 查询当前台账，已关闭时可跨发布查看历史身份 |
| `python -m agent campaign pause --task "$T"` | 等待人工或环境恢复，须先结束在途调用 |
| `python -m agent campaign resume --task "$T"` | 恢复累计计时 |
| `python -m agent campaign extend --task "$T" --seconds 1800` | 用户授权后将总上限增至 1800 秒，保留已用额度。候选、轮次及诊断上限也支持同名参数 |
| `python -m agent campaign prepare --task "$T"` | 新轮确认后，归档已关闭台账到 reports/optimize/history，读取最新 release.json 更新 baseline 并清除旧候选列表；再核对新配置和 begin |

普通文字修订保留台账，数学契约、范围、采样及验收实质变更必须先复审。执行 JSON 与发布身份在活动期间锁定。初测、复测、父版对照、诊断分别计数。复测和父版对照占配对轮次，同一候选只占一次候选额度。历史台账按 release.commit 定位 baseline/history 下的发布快照。旧格式缺少发布身份时先核对历史提交并归档。

## 预览任务默认值

从仓库根目录只读预览新任务的起点。未安装运行依赖时可直接读 workspace/defaults/ 下的 JSON。

```bash
python -m agent defaults development
python -m agent defaults optimization
```

预览不写任务、不启动实验。Agent 根据[参数优先级](WORKFLOW.md#任务参数)解析覆盖项和继承项，将结果写入确认表。确认后按实际采用值转换并逐项对照。执行器继续读取显式执行配置，已有任务不自动套用新默认值。

- 开发由 Agent 追踪总时间。优化的 total_seconds 对应 campaign begin 的 --seconds，单次执行的 budget.max_seconds 单独配置。
- initial_candidates 仅决定首批计划。根据组合、追加、独立复测和父版对照计划，在确认表提出整轮 --candidates、--rounds、--diagnostics 上限。关闭追加时不超出确认清单，关闭组合时只探索单机制。不得将首批数量直接当作整轮或单次执行上限。
- 优化执行 JSON 使用 acceptance.min_speedup = 1 + min_improvement 和 acceptance.max_regression = max_case_regression。默认 1.05× 指基准时间除以候选时间，单规格候选时间最多为基准的 1.03 倍。CUDA 使用整算子 Event 配对计时，保留置信区间与独立复测要求。
- NCU 自动模式在可用时独立采集，缺权限注明未测。必须模式不可用时报告阻塞，关闭时跳过 NCU。指定提交必须与本轮冻结发布身份一致，切换前先解决差异。

## 交接与证据校验

活动台账等待人工时使用 campaign wait --reason，收到回复后核对额度再 resume。手工 CUDA 检查通过 gpu-check 和正式命令共用设备锁。执行步骤见[交付指南](DELIVERY.md)。
