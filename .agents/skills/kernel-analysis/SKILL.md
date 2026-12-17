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

1. 按测量协议第 5 节执行。记录 ncu 版本、设备和权限。离线芯片查询仅确认名称，遇 ERR_NVGPUCTRPERM 记录缺口，不修改系统设置。
2. 核对基线和候选已通过实际规格验证，选取同一输入。独立进程预热后只圈定一次调用，检查 NVTX 范围、kernel 名称、数量、grid、block 和 stream。若缺少采集入口，先核对任务是否允许增补 bench。
3. 保存每次采集的 .ncu-rep、原始 CSV、命令和重放配置。按 CSV 单位归一化时间与字节，逐 launch 核对读写量、精度及 FMA 计数，记录峰值来源。多 launch 不直接平均百分比。
4. 对照普通 event 结果，用实测流量、吞吐与 SM 指标检验瓶颈假设。缓存、并发和短核函数重放偏差要给出反证或复测方法。
