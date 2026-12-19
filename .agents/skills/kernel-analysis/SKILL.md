---
name: kernel-analysis
description: 单 agent 电磁算子工作流的 kernel-analysis 阶段。
---

任务书草拟阶段只读调研，仅写任务书后停止。按 README 确认本版优化任务后才执行下列步骤，范围或预算变化先复审。

读取算子契约、实际基线、硬件和原始样本，形成有证据的瓶颈假设与候选排序。未知写待确认，不凭直觉宣称带宽或计算瓶颈。

这些技能是同一个 agent 的工作阶段，不是多个 agent 进程。先遵守 AGENTS.md，参考 knowledge/index.md 与对应项目目录，区分假设、代码观察、实测、AI 判断与实际用户决定。没有新事实时不建立空报告。

详细分析流程、校准和生成代码证据要求见 docs/KERNEL_ANALYSIS.md，按 workspace/templates/analysis/optimization_analysis_template.md 记录。

按 docs/KERNEL_MEASUREMENT.md 核对整轮预算。普通配对计时与 NCU 独立采集，按规格和 launch 记录核函数时间、DRAM 带宽、计算强度、算力与带宽利用率、SM 吞吐利用率。保留原始报告和计数口径，缺权限标未采集，不用重放耗时判收益。

### NCU 采集与判读

基准分析报告第 2.1 节必须按规格直接列出整算子计时、核函数时间与有效性能、硬件计数器三张摘要表。标明来源 run、实现、样本数、时间窗口、统计量及单位，区分历史与本次采集。每张表附证据链接，原始样本和日志保存在 runs/。

1. 按测量协议第 5 节执行。记录 ncu 版本、设备和权限。离线芯片查询仅确认名称，遇 ERR_NVGPUCTRPERM 记录缺口，不修改系统设置。
2. 核对基线和候选已通过实际规格验证，选取同一输入。独立进程预热后只圈定一次调用，检查 NVTX 范围、kernel 名称、数量、grid、block 和 stream。若缺少采集入口，先核对任务是否允许增补 bench。
3. 保存每次采集的 .ncu-rep、原始 CSV、命令和重放配置。按 CSV 单位归一化时间与字节，逐 launch 核对读写量、精度及 FMA 计数，记录峰值来源。多 launch 不直接平均百分比。
4. 对照普通 event 结果，用实测流量、吞吐与 SM 指标检验瓶颈假设。缓存、并发和短核函数重放偏差要给出反证或复测方法。

优化任务确认后，冻结并验证当前基准。基准可来自开发发布版，也可来自上次已采纳并发布的优化版。实现候选前先按分析模板完成 `analysis/optimization-analysis-XX.md`，列明证据、瓶颈假设和反证。基于证据提出多个候选，按优先级分别写入 `candidates/candidate-XX/README.md`。同一机制的参数变体归入同一方案。证据不足时记录缺口。

## 候选补丁

生成每个候选方案时，在对应的 `candidates/candidate-XX/` 下同时写入 `README.md` 和 `change.patch`。补丁使用相对直接父版本源码根目录的 Git diff，覆盖新增文件。README 链接补丁并标明父版本、应用目录、预览或实测状态。纯参数候选附实际参数差异。每次在干净的临时父版本副本上运行 `git apply --check` 并应用核对。实验后按实际源码刷新补丁，保留已归档版本和运行身份。

## 理论与硬件性能停止条件

按 docs/OPTIMIZATION.md 的“停止、复验与阶段交付”逐规格判定理论上限或硬件可持续瓶颈。明确模型前提、误差、反证、实际持续水平及缺失项。禁止仅凭逻辑带宽或连续无收益认定饱和。

按 docs/RUNNING.md 使用 campaign、experiment 和 diagnose。确认后在分析前建账，核对 release.json、可信参考和发布提交。每轮只验证一个主要机制，依据工作量、收益上限、风险、成本和已有反例重排候选。初测达标必须独立复测，通过后提交评审。工程回放不得计入推荐。按 knowledge/FORMAT.md 归档经验及反例。
