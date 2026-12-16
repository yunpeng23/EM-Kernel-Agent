---
name: kernel-analysis
description: 单 agent 电磁算子工作流的 kernel-analysis 阶段。
---

读取算子契约、实际基线、硬件和原始样本，形成有证据的瓶颈假设与候选排序。未知写待确认，不凭直觉宣称带宽或计算瓶颈。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。

详细分析流程、校准和生成代码证据要求见 docs/KERNEL_ANALYSIS.md，按 workspace/templates/analysis/optimization_analysis_template.md 记录。
