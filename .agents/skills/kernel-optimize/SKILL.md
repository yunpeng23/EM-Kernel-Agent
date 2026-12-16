---
name: kernel-optimize
description: 单 agent 电磁算子工作流的 kernel-optimize 阶段。
---

读取项目 optimization-task.json 与 .agents/skills/em-optimize/SKILL.md，执行本地验证及配对测量；每轮一个主要机制，预算内继续。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。
