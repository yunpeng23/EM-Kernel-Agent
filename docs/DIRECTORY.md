# 项目目录详解

[返回项目首页](../README.md) · [完整工作流](WORKFLOW.md) · [运行指南](RUNNING.md)

以下列出主要入口。单算子项目以二维标量横电算子为例，状态文件和运行证据按需生成。

## Agent 工作区

```text
EM-Kernel-Agent/
├── README.md                  项目入口与流程
├── AGENTS.md                  工作区规则
├── pyproject.toml             Python 依赖与命令入口
├── .agents/skills/            同一助手使用的阶段技能
├── agent/                     通用执行器
│   ├── workflow.py            开发计时、验证与配对执行
│   ├── controller.py          任务状态、实验、诊断和归档命令
│   ├── baseline.py            核对发布提交、文件哈希及冻结包
│   ├── experiment.py          加载基准、可信参考、父版与候选
│   ├── dispatch.py            解析注册的调用入口
│   ├── backends.py            NumPy 与 CUDA 设备管理
│   ├── measurement.py         计时、配对统计与退化判定
│   ├── budget.py              跨轮预算、预留与复测状态
│   ├── profiler.py            CUPTI 与 NCU 独立诊断
│   ├── activity.cpp           CUPTI 核活动采集
│   ├── source_inventory.py    源码清单与哈希
│   └── evidence.py            运行证据导出与恢复
├── frameworks/
│   ├── EM-Kernel-Lib/         独立算子库，Git 子模块
│   └── configs/               框架接入配置
├── projects/                  <分类>/<算子全名>/ 下的任务与实验
├── knowledge/                 从 index.md 检索
│   ├── hardware/              设备、架构与资源限制
│   ├── software/              工具链、接口与排错
│   ├── strategies/            方法、实测经验与反例
│   └── references/            方程、离散方法与资料来源
├── tools/
│   ├── audit_workspace.py     布局、语法和技能元数据检查
│   ├── prepare_framework_workspace.py  准备实验工作副本
│   ├── bench_operator.py      单版本测量与诊断入口
│   └── microbenchmark/
│       └── calibrate.py       显存、缓存、计算和空核校准
├── tests/                     公共流程、实验隔离与算子回归测试
├── docs/                      流程与技术规范
├── workspace/defaults/        新开发与优化任务的默认参数
└── workspace/templates/       任务书、阶段提示词、实验和报告模板
```

[外部参考仓库](../frameworks/README.md) gprMax 和 Meep 是可选的本地调研副本，克隆主仓库不会自动下载它们。

## 正式算子库

以 `fdfd` 分类为例，库根目录直接组织各类文件。CUDA 实现放在 `.cu` 中，CPU 参考与正确性测试放在同一个测试文件中。

```text
frameworks/EM-Kernel-Lib/
├── include/fdfd/              CUDA 头文件与公共定义
├── src/fdfd/                  CUDA 核函数实现
├── ops/fdfd/                  Python 调用接口与启动逻辑
├── registry/fdfd/             按算子独立注册
├── test/fdfd/                 算子测试与独立 CPU 参考
├── test/validation.py         数值契约与物理检查
├── benchmark/fdfd/            单算子性能入口
├── workloads.py               输入生成、默认尺寸与任务校验
└── emkernels.py               源码检出时的导入入口
```

新增算子按[算子入库规范](OPERATOR_INTEGRATION.md)接入。项目侧复用框架的 benchmark，默认按小、中、大三档验证和计时。当前案例对应 512²、2048²、4096²，明确指定规格时以任务为准。

## 单算子项目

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

## 交接与证据校验

reports 下的 development-delivery-XX.json 或 optimization-delivery-XX.json 保存交接清单和摘要。样本仍只归 runs 管理。执行步骤见[交付指南](DELIVERY.md)。
