# 完整阶段模板索引

以用户提供 ZIP 中的同名完整模板为底稿，恢复 13 份 Markdown 和 4 份 JSON，保留章节、字段、表格、检查表和阶段启动提示词。排除原跨环境 handoff 模板，调整原 G3/内外网/队列设定，加入当前电磁和 NVIDIA 契约。逐文件来源与章节对照见 [恢复记录](../../docs/checks/template-restoration.json)。

| 阶段 | 模板 | 主要内容 |
| --- | --- | --- |
| 开发任务 | [完整任务书](task_input/development_task_template.md) | 类型、范围、公式和数据流、分层参考、I/O、设备、职责、验证、预算、启动提示 |
| 开发规划 JSON | [development-task.json](task_input/development-task.json) | 给当前 agent 的结构化规划，不是 develop CLI，也不是 optimize 输入 |
| 优化任务 | [完整任务书](task_input/optimization_task_template.md) | 已验证起点、目标、相似项目、变更范围、测量验收、产物和授权 |
| 优化执行 JSON | [optimization-task.json](task_input/optimization-task.json) | 与当前 agent/workloads.py 的严格 schema 一致，可复制后调整运行 |
| 基线分析 | [分析模板](analysis/optimization_analysis_template.md) | 实测性能、按需 ISA、Roofline、诊断、相似实现、假设排序及反证 |
| 开发报告 | [开发交付](development/development_report_template.md) | 身份、语义、来源、分层接入、正确性与集成、性能、评审、发布 |
| 候选方案 | [候选模板](optimization/candidate_template.md) | 父版本、主要机制、正确性条件、风险和实验入口 |
| 方向记录 | [方向](optimization/direction_template.json)、[结果](optimization/direction_result_template.json) | 本地分析记录，不是恢复原任务队列或远端协议 |
| 优化实验 | [实验模板](optimization/optimization_experiment_template.md) | 身份、实际 diff、正确性、配对性能、噪声、结论和发布 |
| 优化汇总 | [交付汇总](optimization/optimization_delivery_template.md) | 各候选与证据、推荐范围、文件清单、问题和实际决定 |
| 开发评审 | [评审模板](review/development_review_template.md) | 契约和报告逐项检查、具体发现、复验、未知与真实人工决定 |
| 优化评审 | [评审模板](review/optimization_review_template.md) | 机制、依赖、正确性、性能可比性、原始证据和回退 |
| 开发讲解 | [Teach](teach/development_teach_template.md) | 具体输入输出、源码推演、边界、自测、进度及用户真实反馈 |
| 优化讲解 | [Teach](teach/optimization_teach_template.md)、[汇总](teach/optimization_teach_summary_template.md) | 前置知识、原/候选数据流、实测、进度与续讲位置 |
| PR / MR | [发布模板](release/merge_request_template.md) | 背景、行为变化、真实自测、影响风险与发布上下文 |

填写时保留相应模板要求的字段。未知、未执行、不适用分别写清，不用空标题或一句“通过”替代证据。开发/优化报告、独立代码评审与讲解记录分开，自动 report.md 不是独立代码评审。

当前性能主口径为 CUDA event 与同步 host 时间。cycles、频率、ISA、硬件带宽等仍保留为有价值的可选字段，未实采须标未采集，不假称执行器已有这些能力。脚本配置的实际字段与模板的人工分析字段不能混用。
