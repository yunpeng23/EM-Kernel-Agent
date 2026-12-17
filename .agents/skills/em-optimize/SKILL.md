---
name: em-optimize
description: 在单一工作区开发和自动优化电磁算子，执行参考验证、CUDA 参数搜索和性能评审。
---

任务书草拟阶段只读调研，仅写任务书后停止。按 README 确认本版优化任务后才执行下列步骤，范围或预算变化先复审。

读取 AGENTS.md、README.md、knowledge/index.md、knowledge/OPERATORS.md 与本次 projects/<算子>/optimization-task*.json。一个 agent 完成全部步骤，无交接包和内外网任务。

1. 明确算子、方程符号、网格边界、材料单位、dtype、硬件和预算。先检索分类知识库及已有实现；CSR 优先与 CuPy/cuSPARSE 对比，不用慢速 oracle 当性能基线。
2. `python -m agent doctor --backend cuda` 检查环境、型号和 BDF。无 NVIDIA 时可用 numpy 做开发检查，GPU 明确未验证。
3. 修改 agent/operators.py 或 agent/cuda_kernels.cu，每轮一个主要机制。新算子补知识契约、工作负载、独立参考和解析检查；不要让参考与候选共用核心逻辑。
4. `python -m agent validate --operator <name> --backend <backend>`，通过后运行 `python -m agent optimize --task projects/<name>/optimization-task.json`。
5. 执行器搜索已登记机制与 block size；新机制仍由当前 agent 在本地实现。读取 result.json 的验证、原始样本、每规格退化、噪声和身份，再决定下一轮；不声称自动生成任意 CUDA 或全局最优。
6. 失败或预算中止保留证据。新运行新目录，不篡改历史。需要独立代码评审时按 workspace/templates/review/optimization_review_template.md 另写 review.md，自动 report.md 不是代码评审。
7. 有复用价值的结论按 knowledge/FORMAT.md 进入相应分类并更新索引；假设与实测分开，CPU 结论不可升级为 GPU 事实。
8. 解释实际收益和范围。外部求解器基线替换与发布依据用户明确指令，不自动记录用户理解或采纳。

按 docs/KERNEL_MEASUREMENT.md 核对整轮预算。普通配对计时与 NCU 独立采集，按规格和 launch 记录核函数时间、DRAM 带宽、计算强度、算力与带宽利用率、SM 吞吐利用率。保留原始报告和计数口径，缺权限标未采集，不用重放耗时判收益。
