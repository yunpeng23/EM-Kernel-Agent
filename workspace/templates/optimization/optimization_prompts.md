# 优化阶段提示词

在项目根目录使用。每次只发送当前步骤的提示词。将 `<算子>` 替换为实际目录名，例如 `fdfd/scalar_transverse_electric_2d`。

第 1 段只需填写算子名称。其余在冒号后填写，留空采用[项目默认值](../../defaults/optimization.json)，括号内首项为默认选择。已有任务保留已确认值。由助手解析名称和目录，后续可直接回复“确认，开始优化”，也可同时明确修改项并授权执行。

## 1. 生成优化任务书，等待人工审查

首次只发送下面这一段。开发任务的确认和版本发布均不代表已批准优化。

```text
算子名称（必填）：
优化基准（当前发布版 / 指定提交）：
参考代码（自动检索 / 路径或链接）：
目标硬件（本机 NVIDIA GPU / 指定设备）：
负载（继承基准 / 指定尺寸）：
正确性（继承基准 / 更严格要求）：
目标（CUDA Event 整算子耗时）：
范围（保持接口、布局、精度、物理契约）：
初始候选数（10）：
组合优化（是 / 否）：
动态追加（是 / 否）：
整轮预算（30 分钟）：
最低加速比（1.05×）：
单规格最大耗时退化（3%）：
NCU（自动 / 必须 / 关闭）：
额外约束（无）：

从仓库根目录读取 workspace/defaults/optimization.json，按 docs/WORKFLOW.md 的参数规则补全。
解析唯一的 projects/<算子> 路径，在第 0 节逐项列出实际值、来源和待确认问题。
本次只编写优化任务书。读取 AGENTS.md、docs/OPTIMIZATION.md、knowledge/index.md，
只读核对算子契约、已发布基线、现有实现、执行配置与已有验证证据。
按 workspace/templates/task_input/optimization_task_template.md 生成或修订
projects/<算子>/optimization-task.md，保留已有事实与历史确认记录。
明确基线版本、目标设备、工作负载、允许修改的范围、正确性要求、计时口径、
收益门槛、单规格退化限制、预算和停止条件（理论性能上限、硬件可持续瓶颈及证据判据）。区分已有证据、建议和待确认项。
将本版状态标为“等待确认”，列出任务书路径、关键决定、配置差异与待确认问题后停止。
只允许写入任务书，不改 JSON 或源码，不创建实验副本，不运行验证、性能分析或优化。
本次不启动优化。
```

## 2. 确认任务书，连续执行到交付

```text
按确认表及本次明确修改原位更新任务书，记录确认依据，执行前核对实际配置。
我已审阅并确认 projects/<算子>/optimization-task.md 当前版本，授权连续完成优化直至交付。
读取 AGENTS.md、docs/OPTIMIZATION.md、docs/KERNEL_ANALYSIS.md、docs/KERNEL_MEASUREMENT.md、
knowledge/index.md 和 kernel-analysis 技能。若基准、范围或验收仍有未决事项，先停下确认。
记录本版确认，状态更新为“已确认”。核对 baseline/README.md、baseline/source/ 和发布提交，
核对 release.json，按 docs/RUNNING.md 建立或承接 campaign 累计预算。冻结当前基准，检查实际调用、设备、精度、工作负载、执行配置与剩余预算。
在授权内验证基准及实际规格，按需补测单版本性能，独立采集诊断数据，原始证据保存到 runs/。
若基准身份或正确性验证失败，记录阻塞与恢复位置后停止。

按 workspace/templates/analysis/optimization_analysis_template.md 编写或更新
projects/<算子>/analysis/optimization-analysis-XX.md。同一基准持续更新，新基准递增编号。
逐规格列出整算子计时、核函数时间与有效性能、硬件计数器三张摘要表，附 run 链接。
注明本次实测、历史数据、计算依据及缺项原因，解释线程映射、访存、工作量与 Roofline 假设。
检索已有实现、相似项目和知识库，列出瓶颈假设、支持证据、其他解释和反证实验。
按 workspace/templates/optimization/candidate_template.md 提出多个有依据的候选，
分别写入 projects/<算子>/candidates/candidate-XX/README.md，标注父版本、优先级、
单一主要机制、理论收益空间、成本、反例、风险和验证计划。同一机制的参数变体归入同一方案。
每个候选目录同时生成 change.patch，README 链接补丁并注明直接父版本、应用目录及预览状态。
在临时父版本副本上检查并应用补丁，核对改动。
记录分析报告、候选目录、配置差异和剩余预算，直接继续实施。
按已确认的 projects/<算子>/optimization-task.md 和本轮基准分析报告开始候选实验。
读取 AGENTS.md、docs/OPTIMIZATION.md、kernel-analysis、kernel-optimize 和 em-optimize 技能。
核对当前基准和分析报告的版本一致，复用有效证据，承接分析阶段已消耗的预算。
按任务书准备执行 JSON，确认实际选择的基准、设备、工作负载、计时和预算一致。
按 docs/RUNNING.md 用 campaign status 核对累计预算，使用 experiment 独立加载发布基准、可信参考和候选。
遵守确认的初始数量、组合和追加开关，保留独立复测预算。按优先级逐项实施，按实际实验源码更新对应 change.patch，在 candidates/candidate-XX/experiment-XX.md 记录实现、验证及结果，
链接实验源码及 runs/ 原始证据。
按 docs/KERNEL_MEASUREMENT.md 分开采集普通配对时间和 NCU 诊断数据，核对整轮剩余预算。
每轮只实现一个主要机制，保持方程、边界和精度，核对父版本。先正确性，后同条件配对测量。
运行对应配置，读取 result.json 的原始样本和每规格退化，记录结果并更新瓶颈假设和剩余方向排序。初测通过后同身份独立复测，回放不能替代复测。
在同一优化阶段内固定发布基线，跨轮累计预算。只要还有可验证方向且未触发停止条件，
就继续分析、实现、验证与配对测量。按 docs/OPTIMIZATION.md 判断是否达到理论性能上限或硬件可持续性能瓶颈，记录模型、实测与剩余空间。
确认对应范围达到上限后停止探索。预算耗尽、达到任务约定目标、方向用尽或人工停止时同样汇总证据，进入评审，并分别记录停止原因。
失败不判收益，无可信收益则保留已验证基线。若需变更范围或预算，停止并重新提交任务书审查。
读取 kernel-review 技能、任务书、实际源码和原始验证证据。
评审 projects/<算子> 的优化候选，核对接口、物理和数值语义、
边界、来源、调用链、测试和报告。检查配对条件、噪声和回退。核对独立复测，按 knowledge/FORMAT.md 分级提炼可复用经验和反例。
按 workspace/templates/review/ 对应模板独立记录具体问题、位置和复验要求。
在各候选目录保存 review-XX.md，在 reports/optimize/optimization-XX.md 汇总全部候选，含失败和未执行项及原因。
将静态判断、实测与真实人工决定分开，不把自动运行报告当成代码评审。
在范围内自行修复并复验，完成知识检查和交付后提交人工审核。
在一份交付报告汇总同一冻结基准下的所有批次，详解最优版改动与性能。
按 docs/DELIVERY.md 管理文档。确认后初始化本轮骨架，已有清单先 status，绑定真实运行并补齐评审。
需要等待人工时暂停活动台账。交付前执行 documents check、finish 和完成态审计，失败项如实记录。
```

## 3. 可选讲解

由用户选择讲解当前实现或继续后续流程。选择讲解时才发送本段。

```text
读取 kernel-teach 技能与实际被测源码。讲解 projects/<算子> 的<版本或机制>，
先说明它在电磁计算中的位置，再用小输入和布局示意解释计算与代码。
开发说明如何实现和验证；优化对照原始与候选数据流、正确性、收益与限制。
一次展开一个机制，记录真实反馈，不替我判断已理解或已采纳。
```

## 4. 人工审核后授权发布

```text
我已审阅并授权发布本次优化版本。核对本轮优化源码身份、验证、评审与未覆盖项，更新对应 reports 目录。
按 kernel-release 技能仅向已确认的 EM-Kernel-Lib 算子仓提交并推送，排除凭据、环境、缓存
和临时 runs；记录仓库地址、提交与实际验证范围，不把推送当成 GPU 验证。
```
