---
name: kernel-workflow
description: 单 agent 电磁算子工作流的 kernel-workflow 阶段。
---

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

读取单 agent 任务、知识库索引和 docs/WORKFLOW.md，调度当前本地开发、验证、测量与评审阶段。无任务传输和远端执行。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。

开发和优化分别维护一份任务书，原位修订并追加修订原因、确认依据和实际决定。默认只在任务书确认和最终交付审核时等待人工。确认后由当前 Agent 连续完成分析、实施、验证、评审、修复复验、知识检查和交付。用户指定分步、发生真实阻塞或需超出授权时才中断。讲解可选，发布按实际授权执行。

简短请求按 workspace/templates/ 对应阶段提示词处理。起草时读取 workspace/defaults/ 对应 JSON，按 docs/WORKFLOW.md「任务参数」补全第 0 节确认表，集中列出未决问题。确认后按 docs/RUNNING.md 核对实际执行参数，遵守候选数量、组合与追加开关以及累计预算。已有确认值不随默认配置变化。

## 交付约束

按 [docs/DELIVERY.md](../../../docs/DELIVERY.md) 执行。切换模型先 documents status，恢复模板、证据和预算。需要等待人工时先对活动台账执行 campaign wait --reason，明确恢复时再 resume。交付前完成 documents check、finish 和完成态审计。手工 GPU 检查用 gpu-check。
