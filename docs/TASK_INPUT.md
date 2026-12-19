# 任务输入与执行配置

任务交给当前工作区的同一个编码助手。先区分开发与优化，再读对应任务书。完整模板见[模板索引](../workspace/templates/README.md)。

## 1. 任务书与 JSON 的职责

| 文件 | 职责 | 当前执行器是否解析 |
| --- | --- | --- |
| `development-task.md` | 方程、接口、参考、实现范围与验收 | 由编码助手读取 |
| 开发模板 `development-task.json` | 结构化开发规划记录 | 否，无 develop 子命令 |
| `optimization-task.md` | 优化范围、物理不变量、基线与解释 | 由编码助手读取 |
| `optimization-task.json` | NVIDIA 优化的严格执行规格 | 是 |
| `optimization-task.cpu.json` | CPU 检查/优化规格 | 是 |
| direction/result 模板 JSON | 方向、假设与结果记录 | 否，不调度代码 |

任务书与执行 JSON 必须一致。JSON 校验通过只说明结构和参数合法，不代表电磁模型、参考或用户验收得到确认。优化 CLI 不解析 Markdown 中的额外要求，编码助手必须落实并核对。

## 2. 每个算子一份详细任务书

开发用[开发模板](../workspace/templates/task_input/development_task_template.md)，优化用[优化模板](../workspace/templates/task_input/optimization_task_template.md)。至少包括：

- 方程、时间符号、单位、材料、离散和边界；实际物理问题与局部 kernel 的关系。
- 输入输出、shape、dtype、布局、索引、别名、设备、stream 与非法输入。
- 来源和版本、独立 reference、解析/物理检查、误差预算。
- 实际调用方、现有实现/库、需改范围、回退和不支持项。
- 开发验收或优化门槛、workload、计时窗口、预算、产物与已有授权。

任务书生成与启动统一使用 [开发阶段提示词](../workspace/templates/development/development_prompts.md)或[优化阶段提示词](../workspace/templates/optimization/optimization_prompts.md)。编写后停止，人工确认本版再执行。旧项目可供查阅，但不能把周期边界或归一化参数自动套到真实地球物理求解器。

## 3. 正确性参考与性能基线

`projects/<算子>/reference/` 记录来源、用途和版本，独立 CPU 参考放在 `frameworks/EM-Kernel-Lib/test/` 对应测试中。性能 baseline 在 `frameworks/EM-Kernel-Lib/registry/candidates.py` 登记，项目 `baseline/` 说明其语义。二者分开固定。

独立 reference 不和候选共享核心数值逻辑。修改参考意味着改变可信依据，需要明确理由、独立检查和相关复验；禁止迁就候选。实际 benchmark 规格也要验证，不只检查几组小输入。

## 4. 当前执行 JSON 的精确字段

顶层只允许下表字段，未知或缺失字段拒绝。完整可运行示例见 [TE CUDA 配置](../projects/fdfd/scalar_transverse_electric_2d/optimization-task.json)与[CPU 配置](../projects/fdfd/scalar_transverse_electric_2d/optimization-task.cpu.json)。

| 字段 | 要求 |
| --- | --- |
| `name` | 必填；首位字母/数字，后续字母/数字/下划线/连字符，总长 1–64；决定输出项目目录 |
| `operator` | 必填；`csr_spmv`、`fdfd.scalar_transverse_electric_2d`、`yee_e` |
| `backend` | 必填；`numpy` 或 `cuda`，CUDA 不静默回退 |
| `dtype` | 必填；CSR/TE 为 complex64/complex128，Yee 为 float32/float64 |
| `cases` | 必填；1–8 个规格，每维正整数不超过 1000000，每规格维度乘积不超过 2000000 |
| `seed` | 必填；整数 0 到 2**32-1 |
| `budget` | 必填；恰含 max_candidates（1–32 整数）、max_seconds（正有限数，≤86400） |
| `measurement` | 必填；恰含 warmup（1–100）、repeats（5–101）、batch（1–1000），均整数 |
| `acceptance` | 必填；恰含 min_speedup（有限且 >1）、max_regression（有限且在 [0,1)） |
| `parameters` | 可选；仅该算子支持的物理参数 |
| `candidates` | 可选；非空、唯一的已登记候选 ID 列表；不包含基线 |
| `device` | 可选；非负整数，默认逻辑设备 0 |

TE 规格为 `[nx, ny]`，Yee 为 `[nx, ny, nz]`。CSR 的 `[rows, average]` 是生成参数，不是矩阵行列尺寸；列数为 rows+3，每行非零数在 0 到 2*average 随机生成，可有空行、重复和无序列。当前不直接加载用户矩阵或真实网格。

TE 可覆盖 `spacing`（两个正数）、`omega`（非负）、`mu`（正数）；Yee 可覆盖 `spacing`（三个正数）、`dt`（正数）；CSR 无物理参数。默认参数与生成方式以 `frameworks/EM-Kernel-Lib/workloads.py` 为准。

未指定 candidates 时搜索登记候选；指定后按 ID 匹配，并受 max_candidates 截断。`mode`、`kind`、`source`、`contract`、`task_type`、`max_runs` 及任意 shell 命令都不是支持的顶层字段。不要把规划 JSON 直接传给优化 CLI。

## 5. 本地执行与 bench 覆盖

在项目根目录运行：

```bash
python -m agent list
python -m agent doctor --backend numpy
python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend numpy
python -m agent optimize --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.cpu.json
# NVIDIA 环境
python -m agent doctor --backend cuda
python -m agent campaign status --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.json
python frameworks/EM-Kernel-Lib/benchmark/fdfd/bench_scalar_transverse_electric_2d.py --backend cuda --repeats 21 --warmup 3 --batch 1
```

框架 benchmark 通过 `tools/bench_operator.py` 调用 `agent.workflow.benchmark`，只测注册的默认实现或 `--implementation` 指定的一个实现。规格优先级为重复传入的 `--shape`、`--task` 文件的 `cases`、框架默认三档。`--profile` 仅用于独立诊断。优化任务确认后按[正式实验入口](RUNNING.md#冻结基准实验入口)建立累计预算并执行配对测量。 开发 bench 的二维标量横电规格上限为 4096² 个点，优化 JSON 仍使用原有上限。

## 6. 身份、锁与停止恢复

当前实现不自动 fetch、创建 worktree 或解析 fixed/latest/source 协议。需要特定版本时先用 Git 定位，再运行并记录版本；每 run 固定 `agent/` 和实际加载框架的文件哈希及任务。外部框架/依赖版本另记。

输出是 `projects/<name>/runs/run-XX/`；分类算子的 name 取限定名最后一段，目录使用完整分类路径。正式实验必须使用项目内 optimization-task.json，普通开发规格覆盖不适用于正式配对。项目 `.run.lock` 防止同名任务重叠控制，不保证跨项目 GPU 独占。删除遗留锁前先确认原进程已经结束。

预算协作检查不能终止正在运行的调用；停止结果不是完整性能结论。没有 resume 命令，后续根据已有证据调整任务后新建 run，不能覆盖旧 run 冒充续跑。严格限制和统计规则见 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)。

## 7. 能力边界

开发、新机制和分析由当前编码助手完成，执行器只运行登记候选和生成 workload。没有额外模型 API、任意源码插件、队列服务、签名、自动采纳或自动 profiler。Git 发布按用户实际授权执行，与数值验收分别记录。
