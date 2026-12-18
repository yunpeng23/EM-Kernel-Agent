---
name: kernel-review
description: 单 agent 电磁算子工作流的 kernel-review 阶段。
---

讲解默认跳过。仅当用户明确表示不理解或主动要求讲解时，才针对相关问题启动 `kernel-teach`。未触发时不创建讲解文档、不安排自测、不等待理解确认。讲解不影响评审、交付、优化或发布的推进，人工批准与发布授权仍须单独记录。

核对实际源码、契约、独立 reference、原始样本与未验证项，按 workspace/templates/review/development_review_template.md 写独立代码评审。自动运行报告不是代码评审。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。

检查开发报告第 6 节和实际执行命令。新开发运行只能计时一个交付实现，禁止配对搜索和相对收益。历史混合运行须说明来源，开发报告只提取交付实现的绝对指标。优化评审另查基线、候选、配对条件及计时窗口。
