# EM-Kernel-Agent：电磁算子开发与自动优化

一个编码助手在同一工作区依次完成**开发、分析、优化、评审、讲解与发布**，共用源码、环境和证据。知识库分为硬件、软件、策略、参考四类。

目标为 **NVIDIA CUDA**。当前提供复数 CSR SpMV、二维频域标量 TE、三维 Yee 电场单步更新，均有独立 CPU reference 与 NumPy 实现；CUDA 路径有 CuPy/cuSPARSE 基线和融合 kernel，支持 block size 参数搜索。契约见 [OPERATORS.md](knowledge/OPERATORS.md)。**本机 CPU 已验证，NVIDIA 编译与实测仍待目标机器执行。**

## 快速开始

获取项目：

```bash
git clone https://github.com/yunpeng23/EM-Kernel-Agent.git
cd EM-Kernel-Agent
```

准备运行环境后，在项目根目录启动编码助手，读取 `AGENTS.md`，根据任务进入开发或优化阶段。环境安装、CPU 检查和 NVIDIA 运行命令见 [环境与运行指南](docs/RUNNING.md)。

## 使用方式

1. 在包含本 README 和 AGENTS.md 的目录启动编码助手，先读取项目规则和 [完整工作流](docs/WORKFLOW.md)。
2. **开发新算子或修改功能**：使用 `projects/<算子>/development-task.md`，先核对契约、参考和验收，再实现与验证。
3. **优化已有正确实现**：使用 `optimization-task.md`，固定基线和 workload；执行配置为 `optimization-task.json`（CUDA）或 `optimization-task.cpu.json`（CPU）。
4. 代码修改在同一项目工作线继续；跨机器通过 Git 克隆和同步源码，环境在各机器单独准备。

| 目标           | 阶段顺序                                                                                            |
| -------------- | --------------------------------------------------------------------------------------------------- |
| 开发新算子     | 开发任务 → 复用与接口设计 → 实现 → 构建 / 正确性 / 集成 → 开发评审 → 讲解 → 按授权发布        |
| 优化已有实现   | 优化任务和固定基线 → 瓶颈分析 → 候选 → 正确性与配对实验 → 优化评审 → 讲解 / 推荐 → 按授权发布 |
| 开发后继续优化 | 开发验收、评审与讲解 → 发布开发版本 → 固定发布基线 → 进入优化                    |

## 工作流程

```mermaid
%%{init: {"layout": "dagre", "flowchart": {"defaultRenderer": "dagre-wrapper", "rankSpacing": 24, "nodeSpacing": 28}}}%%
flowchart LR
    subgraph MAIN["开发 → 开发发布 → 优化 → 优化发布"]
        direction TB
        U["用户目标、任务范围与预算"] --> TYPE{"新建 / 修改功能<br/>还是优化已有版本？"}
        subgraph DEV["开发阶段：正确实现与版本发布"]
            direction TB
            D1["开发任务与电磁契约<br/>方程、边界、接口与验收"]
            D2["检索已有实现与参考<br/>设计接口和数据流"]
            D3["开发工作线<br/>实现与框架接入"]
            D4["构建与正确性验证<br/>参考、物理、边界与实际调用"]
            D5{"本次开发验收<br/>是否通过？"}
            DW["记录环境或证据缺口<br/>条件具备后补验"]
            D6{"开发代码评审<br/>是否通过？"}
            D7["开发讲解与报告<br/>固定源码和验证范围"]
            DPUB["发布开发版本<br/>按授权提交 / 推送，记录 Git 版本"]
            D1 --> D2 --> D3 --> D4 --> D5
            D5 -->|失败，修复| D3
            D5 -->|证据不足| DW
            DW -->|补验| D4
            D5 -->|通过| D6
            D6 -->|修订后复验| D3
            D6 -->|通过| D7 --> DPUB
        end
        subgraph OPT["优化阶段：保持契约，验证收益"]
            direction TB
            O1["建立优化任务，固定已发布基线<br/>workload、设备、计时范围与预算"]
            O2["基线验证与数据流分析<br/>瓶颈假设、反证与方向排序"]
            O3["优化候选<br/>单一机制与参数搜索"]
            O4["先正确性，后配对测量<br/>bench 脚本、原始样本与波动"]
            O5{"正确性、收益<br/>与退化是否合格？"}
            OC{"预算内还有<br/>有效优化方向？"}
            O6{"优化代码评审<br/>是否通过？"}
            O7["优化讲解与结果汇总<br/>记录推荐、退化与未验证项"]
            OS{"本轮有已采纳的<br/>合格优化版本？"}
            OPUB["发布优化版本<br/>按授权提交 / 推送，记录新基线"]
            KEEP["保留基线<br/>保存无收益或预算停止的证据"]
            O1 --> O2 --> O3 --> O4 --> O5
            O5 -->|失败或无可信收益| OC
            OC -->|有| O2
            OC -->|无或预算停止| O7
            O5 -->|通过| O6
            O6 -->|修订后复验| O3
            O6 -->|通过| O7
            O7 --> OS
            OS -->|有| OPUB
            OS -->|无| KEEP
            OPUB -->|下一轮任务使用新基线| O1
        end
        TYPE -->|需要开发| D1
        TYPE -->|已有正确发布版本| O1
        DPUB -->|以开发发布版本为基线，进入优化| O1
    end
    subgraph KB["分类知识库"]
        direction TB
        KH["hardware<br/>硬件架构与设备约束"]
        KS["software<br/>工具链、接口与排错"]
        KO["strategies<br/>优化机制、前提与反例"]
        KR["references<br/>方程、离散与参考来源"]
        KH ~~~ KS ~~~ KO ~~~ KR
    end
    MAIN <-.->|各阶段检索 · 复核后归档| KB
    style MAIN fill:transparent,stroke:transparent
    style DEV fill:#eff6ff,stroke:#93c5fd
    style OPT fill:#f0fdf4,stroke:#86efac
    style DPUB fill:#dbeafe,stroke:#60a5fa
    style OPUB fill:#dcfce7,stroke:#4ade80
    style KB fill:#fffbeb,stroke:#fcd34d
```

完整流程先开发并发布正确版本，再以该发布版本为基线进入优化；已有正确发布版本可直接进入优化。优化版本经验证、评审并采纳后发布，供下一轮任务更新基线。

两条详细流程的失败回路、阶段衔接和产物映射见 [docs/WORKFLOW.md](docs/WORKFLOW.md)。源码发布与“目标 GPU 已验证”是不同事实，发布记录必须保留未验证范围。单 agent 的评审阶段与编码阶段分开记录，不意味着多个 agent 进程。

## 目录结构与用途

```text
EM-Kernel-Agent/
├── AGENTS.md                  agent 工作规则与阶段入口
├── README.md                  项目介绍、流程与使用入口
├── pyproject.toml             依赖、打包与命令入口
├── .agents/skills/            开发、分析、优化、评审等阶段技能
├── agent/                     工作流、算子接入、验证与测量实现
├── frameworks/                框架或求解器的接入配置
├── knowledge/                 分类知识库
│   ├── hardware/              硬件架构、设备与资源约束
│   ├── software/              工具链、接口、测量与排错
│   ├── strategies/            优化机制、适用条件与反例
│   └── references/            方程、离散方法与参考资料
├── projects/                  按算子组织的独立项目
│   └── <算子>/
│       ├── project.json       项目信息与入口索引
│       ├── development-task.md    开发范围与验收要求
│       ├── optimization-task.md   优化目标与约束
│       ├── optimization-task*.json  按运行环境划分的执行配置
│       ├── reference/         正确性参考与来源
│       ├── baseline/          性能基线与版本信息
│       ├── analysis/          数据流、瓶颈与方向分析
│       ├── candidates/        候选机制、依赖与证据索引
│       ├── experiments/       开发或优化的工作副本
│       ├── bench/             算子性能测试脚本
│       ├── reports/           开发与优化的阶段报告
│       │   ├── develop/
│       │   └── optimize/
│       └── runs/              每次运行的配置、源码与原始结果
├── tools/                     工作区、检查与实验辅助工具
├── tests/                     正确性、接口与流程测试
├── docs/                      工作流、规范与验证说明
└── workspace/templates/       各阶段任务与报告模板
```

`<算子>` 表示按任务创建的算子项目，各项目使用相同的职责划分。`experiments/` 保存可编辑工作副本，`runs/` 保存某次实际运行的源码和证据，`reports/` 组织阶段结论。具体入口与配置由各项目的任务书和索引说明。

分类知识从 [knowledge/index.md](knowledge/index.md) 进入，详细规范见 [文档导航](docs/README.md)，任务和报告按 [模板索引](workspace/templates/README.md) 使用。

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

### 6. 结果整理与发布

```text
核对本轮开发/优化源码身份、验证、评审与未覆盖项，更新对应 reports 目录。
按 kernel-release 技能在已经授权的范围内提交并推送，排除凭据、环境、缓存
和临时 runs；记录仓库地址、提交与实际验证范围，不把推送当成 GPU 验证。
```

当前 `list`、`doctor`、`validate`、`optimize` 是实际 CLI。**开发流程由当前编码助手执行，没有 `develop` 子命令或自动开发任务解析器**；新算子接入 reference、候选、工作负载和验证后，才能使用对应自动搜索。Python 执行器不自行调用额外模型 API。

## 适用范围

这是电磁 kernel 开发和优化起点，未实现完整 MT/RMT 正反演、FEM 装配、PML、完整 FDTD 推进、各向异性或预条件器。当前 CLI 使用归一化生成 workload，不直接导入真实矩阵或网格。正式地球物理问题接入前需补实际求解器、单位和物理验收。

[文档导航](docs/README.md) · [任务输入](docs/TASK_INPUT.md) · [开发](docs/DEVELOPMENT.md) · [优化](docs/OPTIMIZATION.md) · [完整流程](docs/WORKFLOW.md) · [计时](docs/KERNEL_MEASUREMENT.md) · [报告](docs/REPORTS.md) · [知识索引](knowledge/index.md) · [实际验证](docs/IMPLEMENTATION.md)
