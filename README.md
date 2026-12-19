# EM-Kernel-Agent

面向 NVIDIA CUDA 的电磁算子开发与优化工作区。一个编码助手负责组织实现、验证、实验和评审，用户确认任务范围、决定采纳并授权发布。正式算子保存在独立仓库 [EM-Kernel-Lib](https://github.com/yunpeng23/EM-Kernel-Lib)。

当前算子库仅提供 FDFD [二维标量横电算子](projects/fdfd/scalar_transverse_electric_2d/README.md)。已在 RTX 4060 Ti 上完成开发验证和三批优化实验。21 个候选均未通过联合验收，保留已发布的 `cuda_b256`。

[开发交付](projects/fdfd/scalar_transverse_electric_2d/reports/develop/development-01.md) · [当前基准](projects/fdfd/scalar_transverse_electric_2d/baseline/README.md) · [瓶颈分析](projects/fdfd/scalar_transverse_electric_2d/analysis/optimization-analysis-01.md) · [第一批优化](projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-01.md) · [第二批优化](projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-02.md) · [第三批优化](projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-03.md) · [实测经验](knowledge/strategies/TE2D_RTX4060TI.md)

下一项 [FDTD 三维 Yee 电场单步更新](projects/fdtd/yee_electric_field_update_3d/README.md) 已建项，[开发任务书](projects/fdtd/yee_electric_field_update_3d/development-task.md)等待确认。

## 快速开始

在仓库外激活 Python 3.9 及以上的虚拟环境，随后获取主仓库和算子库子模块。

```bash
git clone --recurse-submodules https://github.com/yunpeng23/EM-Kernel-Agent.git
cd EM-Kernel-Agent
python -m pip install -e ./frameworks/EM-Kernel-Lib -e .
python -m agent list
python -m agent doctor --backend numpy
```

上面只检查安装与 CPU 环境。按[运行指南](docs/RUNNING.md)配置匹配的 CuPy 后，执行 `python -m agent doctor --backend cuda` 核对目标设备。CUDA 请求失败时不会回退到 CPU。

## 使用方式

在仓库根目录启动编码助手，先读取 [AGENTS.md](AGENTS.md) 和[完整工作流](docs/WORKFLOW.md)。选择下表中的提示词文档，**首次只发送第 1 段生成任务书**。人工确认后再发送下一段。提示词中的 `<算子>` 包含分类，例如 `fdfd/scalar_transverse_electric_2d`。

| 目标 | 阶段顺序 | 提示词文档 |
| --- | --- | --- |
| 开发新算子 | 起草任务书 → 人工确认 → 复用与接口设计 → 实现 → 构建、正确性与集成验证 → 首版测量 → 独立评审 → 交付报告 → 讲解（可选） → 授权发布 → 建立基准 | [开发阶段提示词](workspace/templates/development/development_prompts.md) |
| 优化已有实现 | 当前基准 → 起草任务书 → 人工确认 → 基准验证与分析 → 候选排序 → 实现、验证、配对测量与复测 → 独立评审 → 汇总与推荐 → 讲解（可选） → 采纳并授权发布 → 更新基准 | [优化阶段提示词](workspace/templates/optimization/optimization_prompts.md) |

开发只测交付版本，验收以正确、可调用为先。优化在同一轮预算内反复分析和实验。初测达标后须独立复测，通过后才能提交推荐评审。讲解由用户选择，不影响交付或发布授权。

## 工作流程

```mermaid
flowchart TD
    subgraph FLOW[" "]
        subgraph DEV[开发]
            D1[起草开发任务书] --> D2[人工确认开发任务书]
            D2 --> D3[复用与接口设计]
            D3 --> D4[实验实现]
            D4 --> D5[正确性、集成验证与首版测量]
            D5 -->|未通过，修复实现| D4
            D5 -->|通过| D6[独立代码评审]
            D6 -->|未通过，修复后重新验证| D4
            D6 -->|通过| D7[交付开发报告]
            D7 -->|按授权| D8[发布开发版本]
        end
        D8 -->|发布成功并核对提交| Base[(当前基准 baseline<br/>发布清单与源码快照)]
        Base -->|启动一轮优化| O1
        subgraph OPT[优化]
            O1[基于当前基准起草优化任务书] --> O2[人工确认优化任务书]
            O2 --> O3[建立累计预算，冻结并验证基准]
            O3 -->|未通过| Stop[记录阻塞，暂停实验]
            O3 -->|通过| O4[编写基准分析报告]
            O4 --> O5[提出多个候选并排序]
            O5 --> O6[逐项实现与正确性验证]
            O6 -->|通过| O7[配对性能实验]
            O6 -->|失败| O8[记录候选实现与实验结果]
            O7 -->|初测达标| R[同条件独立复测]
            R --> O8
            O7 -->|未达标| O8
            O8 -->|预算内还有方向，更新分析| O4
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
    O9 -.->|可复用的实测经验与反例| KB
    style FLOW fill:transparent,stroke:transparent
    style Base fill:#fef3c7,stroke:#b45309,stroke-width:2px
    style KB fill:#dcfce7,stroke:#15803d
```

开发版本发布并核对提交后，建立首个基准。每轮优化固定同一发布快照，候选之间可另做父版本对照。只有新版本经人工采纳、授权发布并核对提交后，才更新下一轮的基准。算子库发布与 Agent 仓库同步分别授权，详见[仓库边界](docs/REPOSITORY.md)。

## 目录结构与用途

- **Agent 工作区**负责调度实验、管理预算和采集性能数据。
- **[EM-Kernel-Lib](frameworks/EM-Kernel-Lib/README.md)** 按数值方法和算子全名管理正式源码、注册、测试与性能入口。
- **[知识库](knowledge/index.md)** 提供硬件、软件、优化策略和参考资料，收录经复核的经验与反例。

其他目录及文件职责见[项目目录详解](docs/DIRECTORY.md)。

### 单算子项目的目录示意

每个算子在 `projects/<分类>/<算子全名>/` 下独立管理任务与实验。以下以 [FDFD 二维标量横电算子](projects/fdfd/scalar_transverse_electric_2d/README.md)为例。

```text
projects/fdfd/scalar_transverse_electric_2d/
├── README.md                      本算子入口
├── project.json                   契约、参考与任务索引
├── development-task.md            开发任务书与确认记录
├── optimization-task.md           优化任务书与确认记录
├── optimization-task.json         正式 CUDA 执行配置
├── optimization-task.cpu.json     CPU 检查配置
├── optimization-state.json        campaign begin 后生成的累计状态
├── reference/                     外部成熟实现，仅供分析
│   ├── README.md                   来源、版本与适用范围
│   └── source/                     参考源码
├── baseline/                      当前发布基准
│   ├── README.md                   版本说明与证据索引
│   ├── release.json                发布提交、清单摘要与实现 ID
│   └── source/                     经核对的发布源码快照
├── analysis/
│   └── optimization-analysis-01.md  基准分析、瓶颈假设与候选排序
├── candidates/
│   ├── README.md                   候选索引
│   └── candidate-07/               以第 7 个候选为例
│       ├── README.md               方案、父版本与风险
│       ├── change.patch            相对直接父版本的改动
│       ├── experiment-01.md        实现、验证与测量结论
│       └── review-01.md            独立评审
├── experiments/                   目录内直接沿用算子库布局
│   ├── experiment-develop-01/      开发源码
│   ├── experiment-optimize-07/     单候选源码
│   └── experiment-optimize-02+05/  组合候选源码
├── reports/
│   ├── develop/
│   │   ├── development-01.md       首版交付与补验
│   │   └── development-review-01.md  开发评审
│   └── optimize/
│       └── optimization-02.md      第二批全部候选汇总
└── runs/                          本机生成，默认不随 Git 同步
    ├── check-01/                  手工检查、回归与审计证据
    └── run-01/                    计时或独立诊断的配置、日志与原始数据
```

`reference/source/` 提供调研材料。正式实验从 `baseline/source/` 加载可信参考和发布实现，从 `experiments/` 加载候选。运行记录保存实际路径和文件哈希，不复制源码。`check-XX` 和 `run-XX` 分别递增，编号与候选编号独立。

## 常用命令

在仓库根目录执行 `python -m agent <命令> --help` 查看参数。开发由编码助手按任务书推进，没有 `develop` 子命令。

| 命令 | 用途 |
| --- | --- |
| `list`、`doctor`、`validate` | 查看算子、环境和已登记实现的正确性 |
| `campaign` | 确认后建立预算，查看状态、恢复中断预留或关闭任务 |
| `experiment` | 按实验号执行冻结基准对照、父版对照或独立复测 |
| `optimize` | 在活动任务内依次测量已登记的 CUDA 参数候选 |
| `diagnose` | 单独采集 CUPTI、NCU 或微基准数据 |
| `evidence` | 导出或恢复本地运行证据，拒绝覆盖已有编号 |

正式优化按[冻结基准实验入口](docs/RUNNING.md#冻结基准实验入口)执行。工程回放 `--replay` 不参与推荐。跨机器查看报告中的原始数据需另行[迁移运行证据](docs/RUNNING.md#诊断和证据迁移)。

## 适用范围

这是电磁 kernel 开发和优化起点，未实现完整 MT/RMT 正反演、FEM 装配、PML、完整 FDTD 推进、各向异性或预条件器。当前 CLI 使用归一化生成 workload，不直接导入真实矩阵或网格。正式地球物理问题接入前需补实际求解器、单位和物理验收。

[文档导航](docs/README.md) · [任务输入](docs/TASK_INPUT.md) · [开发](docs/DEVELOPMENT.md) · [优化](docs/OPTIMIZATION.md) · [完整流程](docs/WORKFLOW.md) · [计时](docs/KERNEL_MEASUREMENT.md) · [报告](docs/REPORTS.md) · [知识索引](knowledge/index.md) · [实现与证据定位](docs/IMPLEMENTATION.md)
