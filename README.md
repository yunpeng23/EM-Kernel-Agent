# EM-Kernel-Agent：电磁算子开发与自动优化

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

算子发布的目标是独立仓库 `frameworks/EM-Kernel-Lib`，远端为 `yunpeng23/EM-Kernel-Lib`。发布前核对仓库根目录、推送地址和已审源码身份，使用 `git -C frameworks/EM-Kernel-Lib` 提交及推送。同步 Agent 项目或其子模块指针需要单独授权推送。

一个编码助手在同一工作区依次完成**开发、分析、优化、评审与发布**，共用源码、环境和证据。知识库分为硬件、软件、策略、参考四类。

目标为 **NVIDIA CUDA**。当前提供复数 CSR SpMV、二维频域标量 TE、三维 Yee 电场单步更新，均有独立 CPU reference 与 NumPy 实现；CUDA 路径有 CuPy/cuSPARSE 基线和融合 kernel，支持 block size 参数搜索。契约见 [OPERATORS.md](knowledge/OPERATORS.md)。二维标量横电算子已完成 RTX 4060 Ti 数值与调用验证。

当前仅推进 [EM-Kernel-Lib 框架](frameworks/EM-Kernel-Lib/README.md)中的[二维标量横电算子](projects/fdfd/scalar_transverse_electric_2d/README.md)，先跑通开发与优化流程。CSR 和 Yee 的项目工作暂停，共享实现、测试与历史证据保留。外部源码仅用于[策略调研](frameworks/README.md)。

## 快速开始

获取项目：

```bash
git clone --recurse-submodules https://github.com/yunpeng23/EM-Kernel-Agent.git
cd EM-Kernel-Agent
```

准备运行环境后，在项目根目录启动编码助手，读取 `AGENTS.md`，根据任务进入开发或优化阶段。环境安装、CPU 检查和 NVIDIA 运行命令见 [环境与运行指南](docs/RUNNING.md)。

## 使用方式

1. 在包含本 README 和 AGENTS.md 的目录启动编码助手，先读取项目规则和 [完整工作流](docs/WORKFLOW.md)。
2. **开发新算子或修改功能**：使用 `projects/<算子>/development-task.md`，先生成任务书，待人工审查确认后再开发与验证。
3. **优化已有正确实现**：先生成 `optimization-task.md`，待人工审查确认后再分析和执行。执行配置为 `optimization-task.json`（CUDA）或 `optimization-task.cpu.json`（CPU）。
4. 代码修改在同一项目工作线继续；跨机器通过 Git 克隆和同步源码，环境在各机器单独准备。

| 目标           | 阶段顺序                                                                                            |
| -------------- | --------------------------------------------------------------------------------------------------- |
| 开发新算子     | 任务书草稿 → 人工确认 → 复用与接口设计 → 实现 → 构建 / 正确性 / 集成 → 开发评审 → 交付报告 → 可选讲解 → 按授权发布        |
| 优化已有实现   | 优化任务书草稿 → 人工确认 → 瓶颈分析 → 候选 → 正确性与配对实验 → 优化评审 → 推荐 → 可选讲解 → 按授权发布 |
| 开发后继续优化 | 开发验收与评审 → 发布开发版本 → 固定发布基线 → 起草优化任务书 → 人工确认后优化                    |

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
            D7["开发交付报告<br/>固定源码和验证范围"]
            DPUB["发布开发版本<br/>按授权提交 / 推送，记录 Git 版本"]
            D1 --> DC{"人工审查确认任务书？"}
            DC -->|需修订| D1
            DC -->|已确认| D2 --> D3 --> D4 --> DP["通过后测首版性能<br/>单版本计时、核时间与有效性能"] --> D5
            D5 -->|失败，修复| D3
            D5 -->|证据不足| DW
            DW -->|补验| D4
            D5 -->|通过| D6
            D6 -->|修订后复验| D3
            D6 -->|通过| D7
            D7 -->|选择讲解| DT["开发讲解（可选）"] --> DPUB
            D7 -->|直接继续| DPUB
        end
        subgraph OPT["优化阶段：保持契约，验证收益"]
            direction TB
            O1["建立优化任务，固定已发布基线<br/>workload、设备、计时范围与预算"]
            O2["基线验证与数据流分析<br/>瓶颈假设、反证与方向排序"]
            O3["优化候选<br/>单一机制与参数搜索"]
            O4["先正确性，后配对测量<br/>框架 benchmark 脚本、原始样本与波动"]
            O5{"正确性、收益<br/>与退化是否合格？"}
            OC{"预算内还有<br/>有效优化方向？"}
            O6{"优化代码评审<br/>是否通过？"}
            O7["优化结果汇总<br/>记录推荐、退化与未验证项"]
            OS{"本轮有已采纳的<br/>合格优化版本？"}
            OPUB["发布优化版本<br/>按授权提交 / 推送，记录新基线"]
            KEEP["保留基线<br/>保存无收益或预算停止的证据"]
            O1 --> OA{"人工审查确认优化任务书？"}
            OA -->|需修订| O1
            OA -->|已确认| O2 --> O3 --> O4 --> O5
            O5 -->|失败或无可信收益| OC
            OC -->|有| O2
            OC -->|无或预算停止| O7
            O5 -->|通过| O6
            O6 -->|修订后复验| O3
            O6 -->|通过| O7
            O7 -->|选择讲解| OT["优化讲解（可选）"] --> OS
            O7 -->|直接继续| OS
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

完整流程先开发并发布正确版本，再以该发布版本为基线进入优化；已有正确发布版本可直接起草优化任务书。两条路径都需人工确认优化任务书后再开始优化。优化版本经验证、评审并采纳后发布，供下一轮任务更新基线。

两条详细流程的失败回路、阶段衔接和产物映射见 [docs/WORKFLOW.md](docs/WORKFLOW.md)。源码发布与“目标 GPU 已验证”是不同事实，发布记录必须保留未验证范围。单 agent 的评审阶段与编码阶段分开记录，不意味着多个 agent 进程。

## 目录结构与用途

```text
EM-Kernel-Agent/
├── AGENTS.md                  agent 工作规则与阶段入口
├── README.md                  项目介绍、流程与使用入口
├── pyproject.toml             依赖、打包与命令入口
├── .agents/skills/            开发、分析、优化、评审等阶段技能
├── agent/                     通用流程、设备管理、计时和源码校验
├── frameworks/                框架及求解器
│   ├── EM-Kernel-Lib/         独立电磁算子库，按方法和算子名组织
│   └── configs/               框架接入配置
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
│       ├── baseline/          性能基线与版本信息
│       ├── analysis/          数据流、瓶颈与方向分析
│       ├── candidates/        候选机制、依赖与证据索引
│       ├── experiments/       开发或优化的工作副本
│       ├── reports/           开发与优化的阶段报告
│       │   ├── develop/
│       │   └── optimize/
│       └── runs/              每次运行的配置、源码清单与原始结果
├── tools/                     工作区、检查与实验辅助工具
├── tests/                     正确性、接口与流程测试
├── docs/                      工作流、规范与验证说明
└── workspace/templates/       各阶段任务与报告模板
```

`<算子>` 表示按任务创建的算子项目，各项目使用相同的职责划分。`experiments/` 保存可编辑工作副本，`runs/` 按 `check-01/`、`run-01/` 分别保存验证和测量证据，仅记录实际源码路径和哈希，`reports/` 组织阶段结论。具体入口与配置由各项目的任务书和索引说明。

分类知识从 [knowledge/index.md](knowledge/index.md) 进入，详细规范见 [文档导航](docs/README.md)，任务和报告按 [模板索引](workspace/templates/README.md) 使用。

## 阶段提示词

在项目根目录选择当前阶段使用，替换算子和版本；已有任务从当前未完成步骤继续，不重复建立工作线。

### 1A. 生成开发任务书，等待人工审查

首次只发送下面这一段。将 `<算子>` 替换为实际目录名，例如 `fdfd/scalar_transverse_electric_2d`。

```text
本次只编写任务书。读取 AGENTS.md、docs/DEVELOPMENT.md、knowledge/index.md
和 kernel-develop 技能，只读检索已有实现与参考资料。
按 workspace/templates/task_input/development_task_template.md 生成或修订
projects/<算子>/development-task.md，保留已有事实与历史确认记录。
明确方程、符号、单位、材料、网格与边界、dtype、布局、参考实现、
实际调用入口、开发范围、交付实现与测量规格、采样预算及可选 NCU 计划、验收条件。区分已知事实、建议和待确认项。
将本版状态标为“等待确认”，列出任务书路径、关键决定和待确认问题后停止。
只允许写入任务书，不修改源码、不创建实验副本、不运行构建、测试或性能测量。
本次不启动开发。
```

### 1B. 人工确认后启动开发

审阅任务书全文。如需修改，继续使用 1A 修订并重新审阅。**确认当前版本后，再单独发送以下提示词。**

```text
我已审阅并确认 projects/<算子>/development-task.md 当前版本，授权按该版本开始开发。
读取 AGENTS.md、docs/DEVELOPMENT.md、kernel-develop 技能和任务书。
若仍有影响实现或验收的未决事项，先停下向我确认。否则记录本次确认并将状态更新为“已确认”。
若需改变已确认范围、契约、预算或验收条件，暂停相关工作并提交新版复审。
在任务授权内完成实现、相关测试和真实入口验证，记录源码身份与未验证项。
正确性通过后执行首版单版本计时、核时间测量及有效性能计算。在开发报告第 6 节填写分规格实测摘要、缺项及 run 链接。
未指定负载时按小、中、大三档测量，列出实际尺寸。首版只记录单一实现的绝对性能，禁止调用优化搜索或配对计时。加速比仅用于已确认的优化任务。
```

### 2. 开发或优化代码评审

```text
读取 kernel-review 技能、任务书、实际源码和原始验证证据。
评审 projects/<算子> 的<开发版本或优化候选>，核对接口、物理和数值语义、
边界、来源、调用链、测试和报告；优化还需检查配对条件、噪声和回退。
按 workspace/templates/review/ 对应模板独立记录具体问题、位置和复验要求。
将静态判断、实测与真实人工决定分开，不把自动运行报告当成代码评审。
```

### 3. 可选讲解

```text
读取 kernel-teach 技能与实际被测源码。讲解 projects/<算子> 的<版本或机制>，
先说明它在电磁计算中的位置，再用小输入和布局示意解释计算与代码。
开发说明如何实现和验证；优化对照原始与候选数据流、正确性、收益与限制。
一次展开一个机制，记录真实反馈，不替我判断已理解或已采纳。
```

### 4A. 生成优化任务书，等待人工审查

首次只发送下面这一段。开发任务的确认和版本发布均不代表已批准优化。

```text
本次只编写优化任务书。读取 AGENTS.md、docs/OPTIMIZATION.md、knowledge/index.md，
只读核对算子契约、已发布基线、现有实现、执行配置与已有验证证据。
按 workspace/templates/task_input/optimization_task_template.md 生成或修订
projects/<算子>/optimization-task.md，保留已有事实与历史确认记录。
明确基线版本、目标设备、工作负载、允许修改的范围、正确性要求、计时口径、
收益门槛、单规格退化限制、预算和停止条件。区分已有证据、建议和待确认项。
将本版状态标为“等待确认”，列出任务书路径、关键决定、配置差异与待确认问题后停止。
只允许写入任务书，不改 JSON 或源码，不创建实验副本，不运行验证、性能分析或优化。
本次不启动优化。
```

### 4B. 人工确认后启动优化

如需修改，继续使用 4A 修订并重新审阅。**确认当前版本后，再单独发送以下提示词。**

```text
我已审阅并确认 projects/<算子>/optimization-task.md 当前版本，授权按该版本开始优化。
读取 AGENTS.md、docs/OPTIMIZATION.md、kernel-analysis、kernel-optimize 和 em-optimize 技能。
若基线、范围或验收条件仍有未决事项，先停下向我确认。否则记录本次确认并更新为“已确认”。
按确认的任务书准备并核对执行 JSON，确保基线、设备、工作负载、计时和预算一致。
验证基线，分析已有实现与库，提出瓶颈假设、反证和候选优先级。区分推测和实测。
按 docs/KERNEL_MEASUREMENT.md 分开采集普通配对时间和 NCU 诊断数据，核对整轮剩余预算。
每轮只实现一个主要机制，保持方程、边界和精度，核对父版本。先正确性，后同条件配对测量。
运行对应配置，读取 result.json 的原始样本和每规格退化，在授权预算内决定下一轮。
失败不判收益，无可信收益则保留已验证基线。若需变更范围或预算，停止并重新提交任务书审查。
```

### 5. 结果整理与发布

```text
核对本轮开发/优化源码身份、验证、评审与未覆盖项，更新对应 reports 目录。
按 kernel-release 技能仅向已确认的 EM-Kernel-Lib 算子仓提交并推送，排除凭据、环境、缓存
和临时 runs；记录仓库地址、提交与实际验证范围，不把推送当成 GPU 验证。
```

当前 `list`、`doctor`、`validate`、`optimize` 是实际 CLI。**开发流程由当前编码助手执行，没有 `develop` 子命令或自动开发任务解析器**；新算子接入 reference、候选、工作负载和验证后，才能使用对应自动搜索。Python 执行器不自行调用额外模型 API。

## 适用范围

这是电磁 kernel 开发和优化起点，未实现完整 MT/RMT 正反演、FEM 装配、PML、完整 FDTD 推进、各向异性或预条件器。当前 CLI 使用归一化生成 workload，不直接导入真实矩阵或网格。正式地球物理问题接入前需补实际求解器、单位和物理验收。

[文档导航](docs/README.md) · [任务输入](docs/TASK_INPUT.md) · [开发](docs/DEVELOPMENT.md) · [优化](docs/OPTIMIZATION.md) · [完整流程](docs/WORKFLOW.md) · [计时](docs/KERNEL_MEASUREMENT.md) · [报告](docs/REPORTS.md) · [知识索引](knowledge/index.md) · [实际验证](docs/IMPLEMENTATION.md)
