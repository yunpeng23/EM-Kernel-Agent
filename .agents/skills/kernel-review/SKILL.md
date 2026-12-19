---
name: kernel-review
description: 单 agent 电磁算子工作流的 kernel-review 阶段。
---

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

核对实际源码、契约、独立 reference、原始样本与未验证项，按 workspace/templates/review/development_review_template.md 写独立代码评审。自动运行报告不是代码评审。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。

检查开发报告第 6 节和实际执行命令。新开发运行只能计时一个交付实现，禁止配对搜索和相对收益。历史混合运行须说明来源，开发报告只提取交付实现的绝对指标。优化评审另查基线、候选、配对条件及计时窗口。
