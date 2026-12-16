# EM-Kernel-Agent：电磁算子开发与自动优化

基于 fant-kernel-agent-release 改造。一个编码助手在同一工作区依次完成**开发、分析、优化、评审、讲解与发布**，共用源码、环境和证据。知识库保持硬件、软件、策略、参考四类。没有内外网和交接操作，也不需要额外常驻模型服务。

目标为 **NVIDIA CUDA**。当前提供复数 CSR SpMV、二维频域标量 TE、三维 Yee 电场单步更新，均有独立 CPU reference 与 NumPy 实现；CUDA 路径有 CuPy/cuSPARSE 基线和融合 kernel，支持 block size 参数搜索。契约见 [OPERATORS.md](knowledge/OPERATORS.md)。**本机 CPU 已验证，NVIDIA 编译与实测仍待目标机器执行。**

## 从这里开始

1. 在包含本 README 和 AGENTS.md 的目录启动编码助手，先读取项目规则和 [完整工作流](docs/WORKFLOW.md)。
2. **开发新算子或修改功能**：使用 `projects/<算子>/development-task.md`，先核对契约、参考和验收，再实现与验证。
3. **优化已有正确实现**：使用 `optimization-task.md`，固定基线和 workload；执行配置为 `optimization-task.json`（CUDA）或 `optimization-task.cpu.json`（CPU）。
4. 代码修改在同一项目工作线继续；跨机器通过 Git 克隆和同步源码，环境在各机器单独准备。

| 目标           | 阶段顺序                                                                                            |
| -------------- | --------------------------------------------------------------------------------------------------- |
| 开发新算子     | 开发任务 → 复用与接口设计 → 实现 → 构建 / 正确性 / 集成 → 开发评审 → 讲解 → 按授权发布        |
| 优化已有实现   | 优化任务和固定基线 → 瓶颈分析 → 候选 → 正确性与配对实验 → 优化评审 → 讲解 / 推荐 → 按授权发布 |
| 开发后继续优化 | 开发验证形成具体版本 → 在任务授权内建立优化任务；正式采纳的基线绑定实际发布身份                    |
| 另一机器继续   | 克隆仓库 → 准备本机环境和设备 → 读取任务及已有证据 → 从未完成阶段续跑                            |

## 工作流程

```mermaid
flowchart TB
    U["用户目标、任务范围与预算"] --> TYPE{"开发还是优化？"}
    subgraph DEV["开发：得到正确、可调用的实现"]
        D1["开发任务书与电磁契约"] --> D2["检索已有实现与参考<br/>设计接口和数据流"]
        D2 --> D3["开发工作线：实现与接入"]
        D3 --> D4["构建、独立参考、物理和边界检查<br/>目标设备与真实调用验证"]
        D4 --> D5{"验收范围是否通过？"}
        D5 -->|失败并修复| D3
        D5 -->|缺少环境证据| DW["记录待验证项与恢复点"]
        D5 -->|通过| D6["独立开发评审与修订复验"]
        D6 --> D7["开发讲解、结果记录与具体版本"]
    end
    subgraph OPT["优化：保持契约，取得可信收益"]
        O1["优化任务、基线身份与计时范围"] --> O2["基线验证、数据流和瓶颈分析"]
        O2 --> O3["候选方案、单一机制与参数搜索"]
        O3 --> O4["bench 性能脚本：候选正确性与配对测量"]
        O4 --> O5{"正确性、收益和退化是否合格？"}
        O5 -->|失败或无收益，预算内继续| O2
        O5 -->|通过| O6["优化评审、讲解与推荐"]
        O5 -->|预算停止| O7["汇总已有结果，必要时保留基线"]
        O6 --> O7
    end
    TYPE -->|开发| D1
    TYPE -->|已有正确版本| O1
    D7 -->|任务包括继续优化| O1
    D7 --> REL["按本次授权提交 / 推送 / 发布<br/>记录 Git 版本与已验证范围"]
    O7 --> REL
    REL -->|版本已采纳，作为下一轮基线| O1
    subgraph KB["分类知识库"]
        K["hardware / software / strategies / references"]
    end
    K -.-> D2
    K -.-> O2
    D6 -.->|经复核的接口和排错经验| K
    O6 -.->|经验证的机制、反例与范围| K
```

两条详细流程的失败回路、阶段衔接和产物映射见 [docs/WORKFLOW.md](docs/WORKFLOW.md)。源码发布与“目标 GPU 已验证”是不同事实，发布记录必须保留未验证范围。单 agent 的评审阶段与编码阶段分开记录，不意味着多个 agent 进程。

## 目录结构与用途

```text
EM-Kernel-Agent/          项目根目录；命令在这里执行
├── AGENTS.md                      agent 总规则和阶段入口
├── README.md                      入门、流程、目录与常用指令
├── pyproject.toml                 Python 依赖、打包和 CLI 入口
├── original_source_manifest.json  原项目来源及文件哈希
├── .agents/skills/                同一 agent 按阶段读取的操作说明
│   ├── kernel-workflow/           识别开发 / 优化任务与续跑阶段
│   ├── kernel-develop/            首版开发与功能修订
│   ├── kernel-analysis/           基线与瓶颈分析
│   ├── kernel-optimize/           候选机制与优化实验
│   ├── kernel-review/             独立代码评审
│   ├── kernel-teach/              按机制解释与记录真实反馈
│   ├── kernel-release/            按授权集成、提交和发布
│   └── em-optimize/               当前电磁自动搜索的具体用法
├── agent/                         可执行的本地算子工具
│   ├── workflow.py / __main__.py  list、doctor、validate、optimize
│   ├── reference.py              独立 CPU 正确性参考
│   ├── operators.py              性能基线和候选登记
│   ├── cuda_kernels.cu           NVIDIA 融合 CUDA 候选
│   ├── backends.py               NumPy / CUDA 设备与启动
│   ├── workloads.py              任务校验和可复现工作负载
│   ├── validation.py             参考、物理、精度与边界检查
│   ├── measurement.py            配对计时、波动与收益判定
│   └── source_inventory.py       源码清单、缓存排除和身份
├── frameworks/                    本地框架或求解器接入入口
│   └── configs/em-kernels.json    当前内置算子的布局说明
├── knowledge/                     可复用知识，保留原分类设计
│   ├── hardware/                 NVIDIA 资源约束和设备档案
│   ├── software/                 CUDA/CuPy、测量和排错
│   ├── strategies/               优化机制、前提、收益与反例
│   ├── references/               电磁离散与实现来源
│   ├── index.md                  知识索引
│   ├── FORMAT.md                 来源、证据与适用范围规范
│   └── measurement_policy.json   机器可读的默认测量协议说明
├── projects/                      每个算子一个项目
│   ├── csr_spmv/                  复数稀疏矩阵向量乘
│   ├── te2d/                      二维频域标量 TE
│   └── yee_e/                     三维 Yee 电场单步更新
│       ├── project.json           算子、reference 和任务入口
│       ├── development-task.md    开发范围、验收与当前状态
│       ├── optimization-task.md   优化目标与约束
│       ├── optimization-task.json      NVIDIA 执行配置
│       ├── optimization-task.cpu.json  CPU 检查配置
│       ├── bench/                 本算子性能测试脚本与运行说明
│       │   └── benchmark.py       基线与候选的配对计时入口
│       ├── analysis/              数据流、瓶颈假设和方向排序
│       ├── baseline/              基线语义和版本入口
│       ├── reference/             正确性来源与实际用途
│       ├── candidates/            候选机制、父版本、证据索引
│       ├── experiments/           develop-XX / optimize-XX 工作副本
│       ├── reports/develop/       开发、开发评审与讲解记录
│       ├── reports/optimize/      多次优化的汇总与推荐
│       └── runs/                  本机原始运行；Git 默认忽略
├── tools/                         本地辅助工具
│   ├── prepare_framework_workspace.py  创建不覆盖旧实验的源码副本
│   ├── bench_operator.py          各算子 bench 脚本复用的参数和报告逻辑
│   ├── run_em_demo.py             串行运行三类 CPU 示例
│   └── audit_workspace.py         Python 语法和技能元数据审计
├── tests/                         数值契约、流程与可选 CUDA 测试
├── docs/                          完整规范；入口 docs/README.md
│   ├── TASK_INPUT.md              任务书和严格执行 JSON
│   ├── DEVELOPMENT.md             开发、修订、环境与分层验证
│   ├── FRAMEWORK_PROJECTS.md      框架接入、实验副本与源码身份
│   ├── KERNEL_ANALYSIS.md         数据流、瓶颈证据与候选排序
│   ├── KERNEL_MEASUREMENT.md      计时窗口、配对统计与推荐门槛
│   ├── MICROBENCHMARK.md          设备能力校准设计
│   ├── CUDA_ISA.md                NVIDIA 生成代码与 profiler 诊断
│   ├── REPORTS.md                 阶段文档、修订与评审复验
│   └── SERVER_UPDATE.md           目标机器更新与实际任务检查
└── workspace/templates/           阶段文档模板
    ├── task_input/                开发 / 优化任务书
    ├── analysis/                  基线分析
    ├── development/               开发报告
    ├── optimization/              方案、实验与汇总
    ├── review/                    开发 / 优化评审
    ├── teach/                     开发 / 优化讲解
    └── release/                   实际集成和发布记录
```

三个算子使用相同子目录结构，树中仅展开一次。`experiments/` 保存需要并存的可编辑方案，`runs/` 保存某次实际被测版本与样本；首批共享实现仍在 `agent/`，每次运行自动保存其源码快照。不要将实验副本、运行结果和正式 Git 版本当成同一种身份。

| 要找什么                       | 位置                                                                    |
| ------------------------------ | ----------------------------------------------------------------------- |
| 开发需求和验收                 | `projects/<算子>/development-task.md`                                 |
| 优化范围与预算                 | `optimization-task.md` 和对应 JSON                                    |
| 实际执行的源码                 | 当前 `agent/`；历史被测副本在 `runs/<run>/source/agent/`            |
| 一次优化的原始结果             | `runs/<run>/task.json`、`result.json`、`report.md`                |
| 分析、候选和工作副本           | `analysis/`、`candidates/`、`experiments/`                        |
| 开发 / 优化的汇总和评审        | `reports/develop/`、`reports/optimize/`；单次执行报告仍以 runs 为准 |
| 跨机器可读的项目说明和检查摘要 | Git 中的任务、源码、文档和 `docs/checks/`                             |

完整模板保留原 ZIP 的表格、检查表和启动提示词，按 [模板索引](workspace/templates/README.md) 使用；不是只有章节标题的简版。

## 阶段提示词

在项目根目录选择当前阶段使用，替换算子和版本；已有任务从当前未完成步骤继续，不重复建立工作线。

### 1. 整理开发任务并实现

```text
读取 AGENTS.md、docs/DEVELOPMENT.md、knowledge/index.md 和 kernel-develop 技能。
按 workspace/templates/task_input/development_task_template.md 核对
projects/<算子>/development-task.md，检索已有实现，明确方程、符号、单位、
网格边界、dtype、布局、参考、实际调用和本次验收范围。
在任务授权内完成实现、相关测试和真实入口验证，记录源码身份与未验证项。
首版以正确和可调用为目标，不以必须加速作为开发验收条件。
```

### 2. 开发或优化代码评审

```text
读取 kernel-review 技能、任务书、实际源码和原始验证证据。
评审 projects/<算子> 的<开发版本或优化候选>，核对接口、物理和数值语义、
边界、来源、调用链、测试和报告；优化还需检查配对条件、噪声和回退。
按 workspace/templates/review/ 对应模板独立记录具体问题、位置和复验要求。
将静态判断、实测与真实人工决定分开，不把自动运行报告当成代码评审。
```

### 3. 讲解当前机制

```text
读取 kernel-teach 技能与实际被测源码。讲解 projects/<算子> 的<版本或机制>，
先说明它在电磁计算中的位置，再用小输入和布局示意解释计算与代码。
开发说明如何实现和验证；优化对照原始与候选数据流、正确性、收益与限制。
一次展开一个机制，记录真实反馈，不替我判断已理解或已采纳。
```

### 4. 分析优化任务

```text
读取 kernel-analysis 技能、算子契约、知识索引和已有基线证据。
核对 projects/<算子>/optimization-task.md 与 JSON 指定的基线、设备、workload、
预算、计时和回退约束。分析已有实现与库，提出瓶颈假设、反证和候选优先级。
缺少测量证据时说明缺口，不把理论推导写成已测瓶颈。
```

### 5. 实施并自动验证优化

```text
读取 kernel-optimize、em-optimize 技能和项目任务。每轮只实现一个主要机制，
保持固定方程、边界和精度，核对父版本和预算。先正确性，后同条件配对测量。
运行对应 optimization-task.json，读取 result.json 的原始样本和每规格退化，
在授权预算内决定下一轮；失败不判收益，无可信收益则保留基线。
```

### 6. 汇总、发布与跨机器继续

```text
核对本轮开发/优化源码身份、验证、评审与未覆盖项，更新对应 reports 目录。
按 kernel-release 技能在已经授权的范围内提交并推送，排除凭据、环境、缓存
和临时 runs；记录仓库地址、提交与实际验证范围，不把推送当成 GPU 验证。
在其他机器克隆后，读取任务和发布状态，准备本机环境并从未完成阶段继续。
```

当前 `list`、`doctor`、`validate`、`optimize` 是实际 CLI。**开发流程由当前编码助手执行，没有 `develop` 子命令或自动开发任务解析器**；新算子接入 reference、候选、工作负载和验证后，才能使用对应自动搜索。Python 执行器不自行调用额外模型 API。

## 本机 CPU 与 NVIDIA 运行

CPU Python 3.9+ 与 NumPy 即可：

```bash
python -m agent list
python -m agent doctor --backend numpy
python -B tools/run_em_demo.py
python -B -m unittest discover -s tests -v
```

NVIDIA 建议 Python 3.11+，环境建在源码外并先激活。按 [CuPy 官方兼容说明](https://docs.cupy.dev/en/stable/install.html) 选择一个包，例如 CUDA 12 使用 `numpy cupy-cuda12x`，不要同时安装多个 CuPy 变体。

```bash
python -m agent doctor --backend cuda
python -m agent validate --operator te2d --backend cuda
python -m agent optimize --task projects/te2d/optimization-task.json
python -m agent optimize --task projects/csr_spmv/optimization-task.json
python -m agent optimize --task projects/yee_e/optimization-task.json
```

`--device 1` 是逻辑设备编号，先用 nvidia-smi 核对映射与占用。设置 `EM_KERNEL_TEST_CUDA=1` 才尝试 CUDA 测试；启用后缺环境会报错。CUDA 请求不会静默回退 CPU。任务可设置 dtype、网格、参数、种子、候选、预算、warmup/repeats/batch 和收益门槛；时间预算是协作检查，不能抢占当前原生调用。

## 发布与其他机器继续开发

使用 Git 同步源码、任务、阶段文档和知识库；本机环境、凭据、缓存与临时运行目录保持在仓库之外。发布后的仓库和提交信息见 [发布状态](docs/REPOSITORY.md)。

```bash
git clone <发布状态中记录的仓库地址>
cd EM-Kernel-Agent
# 激活或创建仓库外的 Python 环境，按机器准备 NumPy / CuPy
python -m agent doctor --backend numpy
python -m agent list
```

继续开发前读取对应任务和报告，核对当前 commit 与本机目标设备。提交之前查看 `git status`、`git diff` 和受影响检查结果；同步他人修改时先保存本地工作，不覆盖已有实验或历史运行。

## 范围与来源

保留原项目的目录、阶段说明与知识库设计，去除 MoE/RMSNorm、G3/HIP 专项和任务传输队列。原始 ZIP 在上级本机目录保留不变，来源身份见 [original_source_manifest.json](original_source_manifest.json)；新机器不需要原 ZIP 才能运行本项目。

这是电磁 kernel 开发和优化起点，未实现完整 MT/RMT 正反演、FEM 装配、PML、完整 FDTD 推进、各向异性或预条件器。当前 CLI 使用归一化生成 workload，不直接导入真实矩阵或网格。正式地球物理问题接入前需补实际求解器、单位和物理验收。

[文档导航](docs/README.md) · [任务输入](docs/TASK_INPUT.md) · [开发](docs/DEVELOPMENT.md) · [优化](docs/OPTIMIZATION.md) · [完整流程](docs/WORKFLOW.md) · [计时](docs/KERNEL_MEASUREMENT.md) · [报告](docs/REPORTS.md) · [知识索引](knowledge/index.md) · [实际验证](docs/IMPLEMENTATION.md)
