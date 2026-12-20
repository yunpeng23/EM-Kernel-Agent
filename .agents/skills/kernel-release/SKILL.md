---
name: kernel-release
description: 单 agent 电磁算子工作流的 kernel-release 阶段。
---

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

算子发布的目标是独立仓库 `frameworks/EM-Kernel-Lib`，远端为 `yunpeng23/EM-Kernel-Lib`。发布前核对仓库根目录、推送地址和已审源码身份，使用 `git -C frameworks/EM-Kernel-Lib` 提交及推送。同步 Agent 项目或其子模块指针需要单独授权推送。

仅在用户已授权集成或发布时，将已审候选接入实际求解器，验证调用入口和受影响模块。记录实际操作，不因测试通过自动提交、推送或替换基线。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。

## 发布后的基线归档

发布经人工确认的版本后，在项目 `baseline/README.md` 记录算子库、完整提交、实现 ID、调用参数、适用范围及开发或优化报告和验证证据链接。从独立算子库的固定提交提取本算子源码及必要公共依赖，按框架原目录结构存入项目的 `baseline/source/`，逐文件核对发布版本。优化实验在 `experiments/` 中进行，保持基线快照冻结。启动优化前核对任务书、执行配置及实际选择的基线，发现差异先修正。进行中的优化任务沿用已冻结的发布基线。

同一任务保持基准冻结，候选可作为后续方案的直接父版本。优化版本经人工采纳、授权发布并核对提交后，更新 `baseline/README.md` 与 `baseline/source/`，保留旧提交和报告索引。新基准另起分析编号，同一基准持续更新原分析。

发布后按 docs/DEVELOPMENT.md 的发布清单规范保存 baseline/release.json，调用 agent.baseline.verify 核对发布提交和快照后再交接优化。

发布前关闭台账，保存原发布清单、源码与历史引用。发布后核对新清单和旧状态查询。下一轮确认后使用 campaign prepare 归档并切换执行配置。

## 交付约束

按 [docs/DELIVERY.md](../../../docs/DELIVERY.md) 执行。切换模型先 documents status，恢复模板、证据和预算。新轮发布前核对完成态审计、实际评审和人工授权。blocked 与 retain 不得作为可发布实现。发布后归档旧快照。手工 GPU 检查用 gpu-check。
