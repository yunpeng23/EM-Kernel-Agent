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

| 目标 | 阶段顺序 | 提示词文档 |
| --- | --- | --- |
| 开发新算子 | 任务书草稿 → 人工确认 → 复用与接口设计 → 实现 → 构建 / 正确性 / 集成 → 开发评审 → 交付报告 → 讲解（可选） → 按授权发布 → 确定并归档基准 | [开发阶段提示词](workspace/templates/development/development_prompts.md) |
| 优化已有实现 | 当前基准 → 优化任务书草稿 → 人工确认 → 基准验证与分析报告 → 多个候选方案 → 逐项实现、验证与配对实验 → 评审与全量汇总 → 推荐 → 讲解（可选） → 按授权发布 → 更新基准 | [优化阶段提示词](workspace/templates/optimization/optimization_prompts.md) |

优化阶段在同一份已确认任务书的预算内循环分析、实现候选、验证和配对测量，达到理论性能上限、硬件可持续瓶颈或任务约定的其他停止条件后统一评审。

## 工作流程

```mermaid
flowchart TD
    subgraph FLOW[" "]
        subgraph DEV[开发]
            D1[起草开发任务书] --> D2[人工确认开发任务书]
            D2 --> D3[复用与接口设计]
            D3 --> D4[实验实现]
            D4 --> D5[正确性、集成验证与首版测量]
            D5 -->|通过| D6[独立代码评审]
            D6 -->|未通过，修复后重新验证| D4
            D6 -->|通过| D7[交付开发报告]
            D7 -->|按授权| D8[发布开发版本]
        end
        D8 -->|发布成功并核对提交| Base[(当前基准 baseline<br/>版本说明与源码快照)]
        Base -->|启动一轮优化| O1
        subgraph OPT[优化]
            O1[基于当前基准起草优化任务书] --> O2[人工确认优化任务书]
            O2 --> O3[冻结并验证本轮基准]
            O3 -->|通过| O4[编写基准分析报告]
            O4 --> O5[提出多个候选并排序]
            O5 --> O6[逐项实现与正确性验证]
            O6 -->|通过| O7[配对性能实验]
            O6 -->|失败| O8[记录候选实现与实验结果]
            O7 --> O8
            O8 -->|预算内还有方向| O5
            O8 -->|达到性能上限或其他停止条件| O9[独立评审]
            O9 --> O10[汇总全部候选与推荐意见]
            O10 -->|人工采纳并授权| O11[发布优化版本]
            O10 -->|未采纳或未授权| Keep[保留当前基准]
        end
        O11 -->|发布成功并核对提交后更新| Base
    end
    KB[(知识库<br/>硬件、软件、优化策略、参考资料)]
    KB -.->|参考已有实现与契约| D3
    KB -.->|参考策略与反例| O4
    O9 -.->|已验证且可复用的优化经验| KB
    style FLOW fill:transparent,stroke:transparent
    style Base fill:#fef3c7,stroke:#b45309,stroke-width:2px
    style KB fill:#dcfce7,stroke:#15803d
```

**当前基准是开发的交付成果，也是每轮优化的起点。** 开发版本发布后建立首个基准。每轮优化从 `baseline/README.md` 和 `baseline/source/` 读取当前版本，轮内各候选共享同一冻结基准。获采纳的优化版本发布并核对成功后更新基准，下一轮从更新后的版本开始。其余情况沿用原基准。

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
│       ├── optimization-state.json  活动任务累计预算与状态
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

[运行指南](docs/RUNNING.md#冻结基准实验入口)覆盖环境检查、冻结实验、累计预算、独立诊断和证据迁移。**开发流程由当前编码助手执行，没有 `develop` 子命令或自动开发任务解析器**；新算子接入 reference、候选、工作负载和验证后，才能使用对应自动搜索。Python 执行器不自行调用额外模型 API。

## 适用范围

这是电磁 kernel 开发和优化起点，未实现完整 MT/RMT 正反演、FEM 装配、PML、完整 FDTD 推进、各向异性或预条件器。当前 CLI 使用归一化生成 workload，不直接导入真实矩阵或网格。正式地球物理问题接入前需补实际求解器、单位和物理验收。

[文档导航](docs/README.md) · [任务输入](docs/TASK_INPUT.md) · [开发](docs/DEVELOPMENT.md) · [优化](docs/OPTIMIZATION.md) · [完整流程](docs/WORKFLOW.md) · [计时](docs/KERNEL_MEASUREMENT.md) · [报告](docs/REPORTS.md) · [知识索引](knowledge/index.md) · [实际验证](docs/IMPLEMENTATION.md)
