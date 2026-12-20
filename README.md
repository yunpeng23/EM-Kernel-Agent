# EM-Kernel-Agent

面向 NVIDIA CUDA 的电磁算子开发与优化工作区。一个编码助手负责组织实现、验证、实验和评审，用户确认任务范围、决定采纳并授权发布。正式算子保存在独立仓库 [EM-Kernel-Lib](https://github.com/yunpeng23/EM-Kernel-Lib)。

首次安装请看[环境准备](#首次安装与环境检查)。环境已就绪可直接看[使用方式](#使用方式)，查阅规范或已有算子请看[文档与案例导航](#文档与案例导航)。

第一次了解项目可先读[技术报告](docs/TECHNICAL_REPORT.md)，其中包含系统架构、数学模型、执行流程、三个算子案例和验收依据。

## 首次安装与环境检查

首次使用或更换机器时，先安装工作区和算子库，确认 Python 能找到已注册算子。**只想起草任务书时可以跳过安装**，在已有仓库中启动编码助手即可。

在仓库外激活 Python 3.9 及以上的虚拟环境，随后获取主仓库和算子库子模块。

```bash
git clone --recurse-submodules https://github.com/yunpeng23/EM-Kernel-Agent.git
cd EM-Kernel-Agent
python -m pip install -e ./frameworks/EM-Kernel-Lib -e .
python -m agent list
python -m agent doctor --backend numpy
```

`list` 列出已注册算子，`doctor --backend numpy` 检查 CPU 环境。准备执行 GPU 任务时，按[运行指南](docs/RUNNING.md#nvidia-cuda)配置匹配的 CuPy，再检查 CUDA 能否识别目标设备。

```bash
python -m agent doctor --backend cuda
```

这些命令只做安装和环境检查，不会生成任务书或启动实验。CUDA 检查失败时先排查环境，执行器不会自动切换到 CPU。

## 使用方式

### 1. 选择开发或优化，生成任务书

在仓库根目录启动编码助手，复制下面一段提示词。**只需填写算子名称**，把尖括号里的内容换成你的选择。可选行留空或删除即可使用默认值，已有任务沿用已确认的决定。

**开发新算子** · [完整开发提示词](workspace/templates/development/development_prompts.md)

```text
开发算子：<例如 yee_magnetic_field_update_3d>
算子分类：<自动判断 / FDTD / FDFD / FEM / 其他>
算子描述或方程：<可补充计算目标、边界条件或公式>
参考代码、文献：<自动检索 / 指定源码路径、链接或论文>
目标硬件：<自动检测本机 NVIDIA GPU / 指定型号，如 RTX 4060 Ti 或 RTX 5090>
精度与布局：<沿用参考实现 / 指定精度和数据布局>
测试负载：<小、中、大三档 / 指定网格尺寸>
正确性要求：<独立 CPU 参考与物理检查 / 补充容差或检查项>
开发预算：<20 分钟 / 自定义>
其他参数默认，仅生成开发任务书，等待我确认。
```

**优化已有算子** · [完整优化提示词](workspace/templates/optimization/optimization_prompts.md)

```text
优化算子：<例如 fdtd/yee_electric_field_update_3d>
优化基准：<当前发布版 / 指定提交>
参考代码：<自动检索 / 指定源码路径或链接>
目标硬件：<自动检测本机 NVIDIA GPU / 指定型号，如 RTX 4060 Ti 或 RTX 5090>
测试负载：<继承基准 / 指定网格尺寸>
正确性要求：<继承基准 / 指定更严格的要求>
初始候选数：<10 / 自定义>
组合优化：<允许 / 禁止>
动态追加候选：<允许 / 禁止>
整轮预算：<30 分钟 / 自定义>
最低加速比：<1.05× / 自定义>
单规格最大耗时退化：<3% / 自定义>
NCU 性能诊断：<自动 / 必须 / 关闭>
其他参数默认，仅生成优化任务书，等待我确认。
```

助手会返回任务书路径，并在“等待确认”处停下。开发任务写入 `projects/<分类>/<算子全名>/development-task.md`，优化任务写入同一目录的 `optimization-task.md`。

### 2. 打开任务书，核对参数并回复

先看第 0 节的参数确认表，核对参考代码、设备、负载、正确性要求和预算。开发还要确认方程、边界、精度与调用接口。优化还要确认基准版本、候选计划、收益和退化门槛。若有未决问题，先回复具体决定。

| 你的决定 | 可以直接回复 |
|---|---|
| 修改后想再看一遍 | 请把预算改为 45 分钟，更新原任务书给我复审，暂不执行。 |
| 开发任务书已核对 | 确认，开始开发。 |
| 优化任务书已核对 | 确认，开始优化。 |
| 调整参数并直接授权 | 初始候选改为 15 个，预算改为 45 分钟，其余不变，确认开始优化。 |

### 3. 等待执行完成，审核交付报告

确认后，助手在原任务书记录决定，按对应提示词第 2 段连续执行到交付。无需逐次发送分析、生成候选或运行实验的指令。遇到阻塞或需要超出已确认范围、预算时，助手会说明原因并暂停相关工作。

| 任务 | 在算子项目中打开 | 重点审核 |
|---|---|---|
| 开发 | `reports/develop/development-01.md` | 正确性、实际调用、首版性能和未验证项 |
| 优化 | `reports/optimize/optimization-XX.md` | 推荐版本、具体改动、各负载相对基准的收益与退化、独立复测结果 |

交付前助手按[文档生成与审核规则](docs/DELIVERY.md)检查模板、真实样本、源码和结论。切换模型后从交接清单和台账续跑。程序校验通过后，仍由你审核报告并决定是否采纳。

### 4. 决定是否发布

交付后可以选择“讲解当前实现”或“继续后续流程”。需要修改时直接指出问题。**确认任务书只授权执行到交付，发布需要单独授权。**

- 开发审核通过后可回复“审核通过，授权发布开发版本并建立基准。”
- 优化审核通过后可回复“采纳报告中的推荐版本，授权发布并更新基准。”也可回复“保留当前基准，不发布。”

### 阶段顺序与完整提示词

| 目标 | 阶段顺序 | 提示词文档 |
| --- | --- | --- |
| 开发新算子 | 起草任务书 → 人工确认 → 复用与接口设计 → 实现 → 构建、正确性与集成验证 → 首版测量 → 独立评审 → 交付报告 → 人工审核 → 讲解（可选） → 授权发布 → 建立基准 | [开发阶段提示词](workspace/templates/development/development_prompts.md) |
| 优化已有实现 | 当前基准 → 起草任务书 → 人工确认 → 基准验证与分析 → 候选排序 → 实现、验证、配对测量与复测 → 独立评审 → 汇总与推荐 → 人工审核 → 讲解（可选） → 采纳并授权发布 → 更新基准 | [优化阶段提示词](workspace/templates/optimization/optimization_prompts.md) |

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
            D7 --> DA{人工审核开发交付}
            DA -->|修复| D4
            DA -->|按授权| D8[发布开发版本]
        end
        D8 -->|发布成功并核对提交| Base[(当前基准 baseline<br/>发布清单与源码快照)]
        Base -->|启动一轮优化| O1
        subgraph OPT[优化]
            O1[基于当前基准起草优化任务书] --> O2[人工确认优化任务书]
            O2 --> O3[建立累计预算，冻结并验证基准]
            O3 -->|未通过| Stop[记录阻塞，暂停实验]
            O3 -->|通过| O4[编写基准分析报告]
            O4 --> O5[依据证据动态排序与组合]
            O5 --> O6[逐项实现与正确性验证]
            O6 -->|通过| O7[配对性能实验]
            O6 -->|失败| O8[记录候选实现与实验结果]
            O7 -->|初测达标| R[同条件独立复测]
            R --> O8
            O7 -->|未达标| O8
            O8 -->|预算内还有方向，更新分析| O4
            O8 -->|达到性能上限或其他停止条件| O9[独立评审]
            O9 --> O10[汇总全部候选与推荐意见]
            O10 --> OA{人工审核优化交付}
            OA -->|采纳并授权| O11[发布优化版本]
            OA -->|未采纳或未授权| Keep[保留当前基准]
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
├── optimization-task.cpu.json     可选 CPU 检查配置
├── optimization-state.json        campaign begin 后生成的累计状态
├── reference/                     按需建立，外部实现仅供分析
│   ├── README.md                   来源、版本与适用范围
│   └── source/                     参考源码
├── baseline/                      当前发布基准
│   ├── README.md                   版本说明与证据索引
│   ├── release.json                发布提交、清单摘要与实现 ID
│   ├── source/                     经核对的发布源码快照
│   └── history/                    历史发布快照
├── analysis/
│   └── optimization-analysis-01.md  基准分析、瓶颈假设与候选排序
├── candidates/
│   ├── README.md                   可选候选索引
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
│       ├── optimization-01.md      同一基准所有批次及最优版本
│       └── history/                已关闭的执行台账与配置
└── runs/                          本机生成，默认不随 Git 同步
    ├── check-01/                  手工检查、回归与审计证据
    └── run-01/                    计时或独立诊断的配置、日志与原始数据
```

`reference/source/` 提供调研材料。正式实验从 `baseline/source/` 加载可信参考和发布实现，从 `experiments/` 加载候选。运行记录保存实际路径和文件哈希，不复制源码。`check-XX` 和 `run-XX` 分别递增，编号与候选编号独立。

## 常用命令

在仓库根目录执行 `python -m agent <命令> --help` 查看参数。开发由编码助手按任务书推进，没有 `develop` 子命令。

| 命令 | 用途 |
| --- | --- |
| `defaults development`、`defaults optimization` | 只读预览新任务默认参数 |
| `list`、`doctor`、`validate` | 查看算子、环境和已登记实现的正确性 |
| `campaign` | 准备新基准、建账、查状态、暂停、恢复、扩容与关闭 |
| `experiment` | 按实验号执行冻结基准对照、父版对照或独立复测 |
| `optimize` | 在活动任务内依次测量已登记的 CUDA 参数候选 |
| `diagnose` | 单独采集 CUPTI、NCU 或微基准数据 |
| `evidence` | 导出或恢复本地运行证据，拒绝覆盖已有编号 |

正式优化按[冻结基准实验入口](docs/RUNNING.md#冻结基准实验入口)执行。工程回放 `--replay` 不参与推荐。跨机器查看报告中的原始数据需另行[迁移运行证据](docs/RUNNING.md#诊断和证据迁移)。

## 适用范围

这是电磁 kernel 开发和优化起点，未实现完整 MT/RMT 正反演、FEM 装配、PML、完整 FDTD 推进、各向异性或预条件器。当前 CLI 使用归一化生成 workload，不直接导入真实矩阵或网格。正式地球物理问题接入前需补实际求解器、单位和物理验收。

## 文档与案例导航

### 按用途查找文档

| 想了解什么 | 文档入口 |
|---|---|
| 了解项目设计与实测结论 | [项目技术报告](docs/TECHNICAL_REPORT.md) · [文档生成、交接与审核](docs/DELIVERY.md) |
| 项目结构与职责 | [文档总览](docs/README.md) · [目录详解](docs/DIRECTORY.md) · [仓库与发布边界](docs/REPOSITORY.md) |
| 怎么填写和确认任务 | [任务输入](docs/TASK_INPUT.md) · [参数优先级](docs/WORKFLOW.md#任务参数) · [默认值与执行配置](docs/RUNNING.md#预览任务默认值) |
| 开发、优化分别怎么做 | [完整流程](docs/WORKFLOW.md) · [开发规范](docs/DEVELOPMENT.md) · [优化规范](docs/OPTIMIZATION.md) |
| 怎么运行、暂停与续跑 | [运行指南](docs/RUNNING.md) · [预算管理和基准切换](docs/RUNNING.md#预算管理和基准切换) |
| 怎么看性能与验证证据 | [计时口径](docs/KERNEL_MEASUREMENT.md) · [报告规范](docs/REPORTS.md) · [实现与证据定位](docs/IMPLEMENTATION.md) |
| 查找算子契约和优化经验 | [算子契约](knowledge/OPERATORS.md) · [知识库索引](knowledge/index.md) |

### 已完成的算子案例

| 算子与结果 | 开发与基准 | 分析与优化 |
|---|---|---|
| [FDFD 二维标量横电](projects/fdfd/scalar_transverse_electric_2d/README.md)在 RTX 4060 Ti 上验证了 21 个候选，均未通过联合验收，保留 `cuda_b256` | [开发报告](projects/fdfd/scalar_transverse_electric_2d/reports/develop/development-01.md) · [当前基准](projects/fdfd/scalar_transverse_electric_2d/baseline/README.md) | [瓶颈分析](projects/fdfd/scalar_transverse_electric_2d/analysis/optimization-analysis-01.md) · [第一批](projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-01.md) · [第二批](projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-02.md) · [第三批](projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-03.md) · [实测经验](knowledge/strategies/TE2D_RTX4060TI.md) |
| [FDTD 三维 Yee 电场更新](projects/fdtd/yee_electric_field_update_3d/README.md)完成组合优化并发布 `cuda_opt20` | [开发报告](projects/fdtd/yee_electric_field_update_3d/reports/develop/development-01.md) · [当前基准](projects/fdtd/yee_electric_field_update_3d/baseline/README.md) | [基准分析](projects/fdtd/yee_electric_field_update_3d/analysis/optimization-analysis-01.md) · [优化交付报告](projects/fdtd/yee_electric_field_update_3d/reports/optimize/optimization-01.md) |
| [FDTD 三维 Yee 磁场更新](projects/fdtd/yee_magnetic_field_update_3d/README.md)完成三分量融合并发布 `cuda_fused` | [开发报告](projects/fdtd/yee_magnetic_field_update_3d/reports/develop/development-01.md) · [当前基准](projects/fdtd/yee_magnetic_field_update_3d/baseline/README.md) | [优化交付](projects/fdtd/yee_magnetic_field_update_3d/reports/optimize/optimization-01.md) · [流程复盘](projects/fdtd/yee_magnetic_field_update_3d/reports/project-review-01.md) |
