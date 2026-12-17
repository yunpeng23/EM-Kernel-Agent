---
name: kernel-optimize
description: 单 agent 电磁算子工作流的 kernel-optimize 阶段。
---

任务书草拟阶段只读调研，仅写任务书后停止。按 README 确认本版优化任务后才执行下列步骤，范围或预算变化先复审。

读取项目 optimization-task.json 与 .agents/skills/em-optimize/SKILL.md，执行本地验证及配对测量；每轮一个主要机制，预算内继续。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。

按 docs/KERNEL_MEASUREMENT.md 核对整轮预算。普通配对计时与 NCU 独立采集，按规格和 launch 记录核函数时间、DRAM 带宽、计算强度、算力与带宽利用率、SM 吞吐利用率。保留原始报告和计数口径，缺权限标未采集，不用重放耗时判收益。
