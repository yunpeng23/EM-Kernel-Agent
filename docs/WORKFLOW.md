# 单 agent 的开发与优化流程

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

算子发布的目标是独立仓库 `frameworks/EM-Kernel-Lib`，远端为 `yunpeng23/EM-Kernel-Lib`。发布前核对仓库根目录、推送地址和已审源码身份，使用 `git -C frameworks/EM-Kernel-Lib` 提交及推送。同步 Agent 项目或其子模块指针需要单独授权推送。

开发回答“怎样得到满足电磁契约的正确实现”，优化回答“怎样在不改变契约的前提下，让已有正确实现更快”。两者使用不同任务书、实验工作线和验收标准，由同一个编码助手执行。已有正确发布版本可以直接起草优化任务书；新算子先完成开发验证与评审，发布开发版本后，再以该版本为基线进入优化。

## 1. 总入口与阶段衔接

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
            D1 --> DCHECK["人工审查确认本版任务书后继续"] --> D2 --> D3 --> D4 --> DP["通过后测首版性能<br/>单版本计时、核时间与有效性能"] --> D5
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
            O1 --> OCHECK["人工审查确认本版任务书后继续"] --> O2 --> O3 --> O4 --> O5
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

固定版本用于比较和追溯，不等于正式封存、人工批准或主线采纳。开发发布版本的 Git 身份作为优化基线。开发转优化沿用已经给出的授权，不额外制造一次确认步骤；缺少目标设备证据时，不把 CPU 检查写成 GPU 验收。

## 2. 开发流程：先得到正确、可调用的实现

```mermaid
flowchart TD
    D0["开发任务：功能、调用场景、验收与预算"] --> D1["建立电磁契约：方程与时间符号<br/>单位、材料、网格、边界、dtype 与布局"]
    D1 --> DCHECK["人工审查确认本版任务书后继续"] --> D2["检索完整框架、已有算子和分类知识库"]
    D2 --> D3{"已有兼容实现可直接复用？"}
    D3 -->|是| D4["复用库或已有实现<br/>补充接口适配与来源记录"]
    D3 -->|否或不足| D5["设计数据流与算子接口<br/>划分 reference、CPU / CUDA 与调用封装"]
    D4 --> D6["建立独立可信参考与解析检查<br/>定义误差、边界和非法输入要求"]
    D5 --> D6
    D6 --> D7["在 experiments/experiment-develop-XX 实现首版<br/>按 EM-Kernel-Lib 分类布局接入"]
    D7 --> D8["构建与加载检查<br/>解释器、依赖、设备和实际源码路径"]
    D8 --> D9{"构建与真实调用入口可用？"}
    D9 -->|不可用| D10["定位接口、环境或构建问题<br/>修复当前开发工作线"]
    D10 --> D7
    D9 -->|可用| D11["正确性检查<br/>reference、解析解 / 离散恒等式、精度、边界、输入不变性"]
    D11 --> D12{"数值与契约是否通过？"}
    D12 -->|不通过| D13["记录失败并定位实现问题<br/>禁止放宽契约或修改 reference 迁就实现"]
    D13 --> D7
    D12 -->|通过| D14["目标设备与相关集成验证<br/>实际调用、关联回归、必要的物理基准"]
    D14 --> D15{"证据是否覆盖本次验收？"}
    D15 -->|设备缺失或覆盖不足| D16["保存开发证据与待验证项<br/>不宣称目标环境验收完成"]
    D16 -->|条件具备后续验| D14
    D15 -->|覆盖充分| D17["首版实测与开发报告第 6 节<br/>CUDA event、同步 host、核时间及有效性能"]
    D17 --> D18["开发代码评审<br/>接口、来源、实现、测试与报告完整性"]
    D18 --> D19{"有阻塞问题？"}
    D19 -->|有| D7
    D19 -->|无| D20["开发报告、具体版本与验证证据<br/>记录交付范围和遗留问题"]
    D20 -->|选择讲解| DT1["开发讲解（可选）"] --> D21
    D20 -->|直接继续| D21["发布开发版本<br/>按授权提交 / 推送，记录 Git 版本与验证范围"]
    D21 --> D22["进入优化阶段，建立优化任务<br/>以开发发布版本固定基线、workload、设备和收益门槛"]
    D20 --> D24["复核后的接口、参考与排错知识入库"]
```

失败回路均受任务预算约束。预算耗尽、用户中断或环境不可用时，保存已有源码与证据、说明停止位置，不能无限重试。开发改变了方程或边界等契约时，应返回任务书和参考定义重新核对，而不是沿用旧验收结论。

开发任务的产物对应 `development-task.md`、`reference/`、`experiments/experiment-develop-XX/`、`reports/develop/`。新独立实现需要工作副本时使用实验目录；正式算子统一位于 `frameworks/EM-Kernel-Lib/`。开发运行证据统一存入算子项目的 `runs/`，见[运行证据归档](DEVELOPMENT.md#运行证据归档)。手工检查按 `runs/check-XX/` 保存，性能运行按 `runs/run-XX/` 保存，由当前 agent 组织；这不是已实现的 `develop` 自动执行命令。

## 3. 优化流程：在正确版本上寻找可信收益

```mermaid
flowchart TD
    O0["优化任务：目标、预算与验收门槛"] --> O1["固定基线源码、契约和参考<br/>workload、dtype、设备及计时范围"]
    O1 --> OCHECK["人工审查确认本版任务书后继续"] --> O2["检查目标环境<br/>GPU 型号、BDF、映射、占用和依赖"]
    O2 --> O3{"目标设备能实际执行？"}
    O3 -->|否| O4["记录环境缺口<br/>不回退 CPU 冒充 GPU 测量"]
    O3 -->|是| O5["验证基线正确性与实际调用入口"]
    O5 --> O6{"基线是否有效？"}
    O6 -->|否| O7["返回开发修复或补验<br/>停止本轮收益比较"]
    O6 -->|是| O8["检索硬件、软件、策略与参考知识<br/>分析数据流、已有库和实际测量证据"]
    O8 --> O9["提出瓶颈假设、候选机制与优先级<br/>记录反例、父版本和回退条件"]
    O9 --> O10["一个主要机制一个候选<br/>实现源码或选择已登记 launch 参数"]
    O10 --> O11["候选构建与加载检查"]
    O11 --> O12["reference、物理、边界、精度<br/>以及实际 benchmark 规格逐一验证"]
    O12 --> O13{"候选正确性通过？"}
    O13 -->|否| O14["拒绝候选并记录失败<br/>不生成性能收益结论"]
    O13 -->|是| O15["warmup 后做同条件配对测量<br/>随机顺序、原始样本、event / host 分开"]
    O15 --> O16["分析每规格退化、几何平均收益与波动<br/>核对来源身份和测量可比性"]
    O16 --> O17{"满足收益及回退约束？"}
    O17 -->|是| O18["保留为推荐候选<br/>说明收益适用范围"]
    O17 -->|否| O19["记录无收益、退化或证据不足<br/>保留基线和失败经验"]
    O14 --> O20["同一 agent 读取实验结果<br/>按需独立代码评审与修订"]
    O18 --> O20
    O19 --> O20
    O20 --> O21{"预算内是否还有有效方向？"}
    O21 -->|有，需新机制| O9
    O21 -->|有，仅搜索下一参数| O10
    O21 -->|无或达到停止条件| O22["汇总：推荐具体源码版本或保留基线<br/>链接原始样本、失败和未验证项"]
    O22 -->|选择讲解| OT1["优化讲解（可选）"] --> O23
    O22 -->|直接继续| O23["沉淀经复核的知识<br/>正式采纳与集成依据实际用户决定"]
    O23 --> O24{"有已采纳的合格优化版本？"}
    O24 -->|有| O25["发布优化版本<br/>按授权提交 / 推送，记录新基线与验证范围"]
    O24 -->|无| O26["保留基线与已有证据"]
    O25 -->|下一轮任务使用新基线| O1
```

`optimize` 命令自动处理已登记候选的基线/候选验证、参数循环、配对测量、收益判断与运行记录。新的瓶颈假设、代码机制、独立代码评审、结果解释及知识提炼由当前编码助手完成。流程图没有表示执行器已经能自动调用 profiler、生成任意 CUDA 程序或完成正式采纳。

每个候选保存父版本和主要机制。block size 参数属于同一机制，不冒充多个独立算法；组合机制必须单独验证，不能拼接各自收益。时间预算是协作检查，不抢占正在运行的原生调用。

## 4. 两条流程的产物与验收

| 环节 | 开发 | 优化 |
| --- | --- | --- |
| 任务入口 | `development-task.md` | `optimization-task.md`；执行配置 `optimization-task.json` / `optimization-task.cpu.json` |
| 核心目标 | 正确实现、明确接口、真实调用可用 | 固定契约下获得可信性能收益 |
| 参考与基线 | 建立可信参考，形成可追溯正确版本 | 复用已验证参考，固定性能基线 |
| 工作源码 | `experiments/experiment-develop-XX/`；正式实现位于 `frameworks/EM-Kernel-Lib/` | `experiments/experiment-optimize-XX/`；登记实现和 launch 参数由执行器调用 |
| 分析与候选 | 实现方案、接口与复用理由 | `analysis/`、`candidates/` 中的假设、机制、依赖与回退 |
| 正确性 | 必须满足开发契约和本次验收范围 | 必须与固定参考及实际 workload 一致 |
| 性能 | 按[开发流程](DEVELOPMENT.md#首版性能测量)实测并记录缺项，只测一个交付实现，禁止配对、排名和推荐 | 加速比、同条件配对、波动与每规格退化参与验收 |
| 报告 | `reports/develop/development-XX.md`；独立开发评审 | 单次原始结果 `runs/<run>/result.json` / `report.md`；按需在 `reports/optimize/` 汇总 |
| 停止状态 | 已覆盖验收范围 / 待验证 / 失败 / 预算停止 | 推荐候选 / 保留基线 / 环境缺口 / 预算停止 |
| 阶段技能 | `kernel-develop`、按需 `kernel-review` / `kernel-teach` | `kernel-analysis`、`kernel-optimize`、按需评审与讲解 |

现有命令 `list`、`doctor`、`validate`、`optimize` 的能力以 `agent/workflow.py` 为准。当前没有 `develop` 子命令，也没有自动开发任务解析器；新算子由编码助手先完成开发接入，才能使用已登记算子的验证和搜索。开发任务模板是给同一 agent 的工作说明，不应传给优化 JSON 解析器。

## 5. 共用知识与目录

两条流程均先检索知识，运行证据先留在项目内，复核后的可复用结论再进入知识库：硬件约束进入 `hardware/`，接口和排错进入 `software/`，优化方法及反例进入 `strategies/`，参考来源与证据边界进入 `references/`，同步更新 `index.md`。开发正确性、GPU 加速、AI 评审和真实用户决定分别记录。

```text
EM-Kernel-Agent/
  .agents/skills/             同一 agent 的阶段技能
  agent/                     通用流程、设备管理、计时和源码校验
  frameworks/                框架与求解器接入
  knowledge/
    hardware/                硬件知识
    software/                软件知识
    strategies/              优化策略
    references/              参考资料
  projects/<算子>/
    project.json             项目索引
    development-task.md      开发任务
    optimization-task.md     优化任务
    optimization-task*.json  运行配置
    reference/ baseline/     正确性参考与性能基线
    analysis/ candidates/    分析与候选
    experiments/             工作副本
    reports/
      develop/ optimize/     阶段报告
    runs/                    实际运行证据
  tools/                     辅助工具
  tests/                     测试
  docs/                      流程与规范
  workspace/templates/       阶段模板
```

详细开发说明见 [DEVELOPMENT.md](DEVELOPMENT.md)，优化说明见 [OPTIMIZATION.md](OPTIMIZATION.md)，报告及目录规则见 [REPORTS.md](REPORTS.md)。
