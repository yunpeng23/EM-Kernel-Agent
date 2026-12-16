# csr_spmv 优化任务

契约：[knowledge/OPERATORS.md](../../knowledge/OPERATORS.md)。目标为 NVIDIA，本机 NumPy 只作开发和受限性能检查。固定周期边界/CSR 格式、精度和输入不变性，先验证再测量。

预算、workload、种子与验收以本目录 optimization-task.json（CUDA）或 optimization-task.cpu.json（CPU）为唯一执行配置。候选数和协作时间预算不等于硬超时。当前默认归一化材料和测试单位，不代表实际地球数据。

单 agent 先检索知识库，运行 baseline/reference 与解析检查，再在预算内搜索当前实现和 launch 参数。新机制由同一 agent 本地修改，保存实验源码、对应身份和证据。不涉及交接或远端任务。

启动提示：读取本任务、AGENTS.md 和 .agents/skills/em-optimize/SKILL.md，在约束内执行优化并分析原始样本，未验证项如实标明。
