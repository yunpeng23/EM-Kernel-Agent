---
name: kernel-workflow
description: 单 agent 电磁算子工作流的 kernel-workflow 阶段。
---

讲解默认跳过。仅当用户明确表示不理解或主动要求讲解时，才针对相关问题启动 `kernel-teach`。未触发时不创建讲解文档、不安排自测、不等待理解确认。讲解不影响评审、交付、优化或发布的推进，人工批准与发布授权仍须单独记录。

读取单 agent 任务、知识库索引和 docs/WORKFLOW.md，调度当前本地开发、验证、测量与评审阶段。无任务传输和远端执行。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。
