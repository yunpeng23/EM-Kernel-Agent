# 完整阶段模板索引

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

提供 13 份 Markdown 模板和 4 份 JSON，覆盖电磁算子的任务、分析、开发、实验、评审、可选讲解与发布。按实际阶段填写字段、表格和检查表，按需选择提示词。

[开发阶段提示词](development/development_prompts.md) · [优化阶段提示词](optimization/optimization_prompts.md)

| 阶段 | 模板 | 主要内容 |
| --- | --- | --- |
| 开发任务 | [完整任务书](task_input/development_task_template.md) | 类型、范围、公式和数据流、分层参考、I/O、设备、职责、验证、预算、人工确认 |
| 开发规划 JSON | [development-task.json](task_input/development-task.json) | 给当前 agent 的结构化规划，不是 develop CLI，也不是 optimize 输入 |
| 优化任务 | [完整任务书](task_input/optimization_task_template.md) | 已验证起点、目标、相似项目、变更范围、测量验收、产物和授权 |
| 优化执行 JSON | [optimization-task.json](task_input/optimization-task.json) | 与当前 frameworks/EM-Kernel-Lib/workloads.py 的严格 schema 一致，可复制后调整运行 |
| 基线分析 | [分析模板](analysis/optimization_analysis_template.md) | 实测性能、按需 ISA、Roofline、诊断、相似实现、假设排序及反证 |
| 开发报告 | [开发交付](development/development_report_template.md) | 身份、语义、来源、分层接入、正确性与集成、性能、评审、发布 |
| 候选方案 | [候选模板](optimization/candidate_template.md) | 父版本、主要机制、正确性条件、风险和实验入口 |
| 方向记录 | [方向](optimization/direction_template.json)、[结果](optimization/direction_result_template.json) | 记录候选方向、假设与实际结果 |
| 优化实验 | [实验模板](optimization/optimization_experiment_template.md) | 身份、实际 diff、正确性、配对性能、噪声、结论和发布 |
| 优化汇总 | [交付汇总](optimization/optimization_delivery_template.md) | 各候选与证据、推荐范围、文件清单、问题和实际决定 |
| 开发评审 | [评审模板](review/development_review_template.md) | 契约和报告逐项检查、具体发现、复验、未知与真实人工决定 |
| 优化评审 | [评审模板](review/optimization_review_template.md) | 机制、依赖、正确性、性能可比性、原始证据和回退 |
| 开发讲解（可选） | [Teach](teach/development_teach_template.md) | 具体输入输出、源码推演、边界、自测、进度及用户真实反馈 |
| 优化讲解（可选） | [Teach](teach/optimization_teach_template.md)、[汇总](teach/optimization_teach_summary_template.md) | 前置知识、原/候选数据流、实测、进度与续讲位置 |
| PR / MR | [发布模板](release/merge_request_template.md) | 背景、行为变化、真实自测、影响风险与发布上下文 |

填写时保留相应模板要求的字段。未知、未执行、不适用分别写清，不用空标题或一句“通过”替代证据。开发/优化报告、独立代码评审与可选讲解记录分开，自动 report.md 不是独立代码评审。

当前性能主口径为 CUDA event 与同步 host 时间。NCU 单独诊断核函数、带宽、计算强度与利用率，未实采须标未采集，不假称执行器已有这些能力。脚本配置的实际字段与模板的人工分析字段不能混用。
