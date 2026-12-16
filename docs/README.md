# 文档导航

文档按开发、任务、实验、分析、测量和报告等职责组织。主流程图见 [WORKFLOW.md](WORKFLOW.md)，根目录介绍见[项目 README](../README.md)。

| 文档 | 解决的问题 |
| --- | --- |
| [RUNNING.md](RUNNING.md) | 环境准备、CPU 检查、NVIDIA 运行与继续开发 |
| [WORKFLOW.md](WORKFLOW.md) | 开发与优化两条详细流程、失败回路、阶段衔接和产物 |
| [TASK_INPUT.md](TASK_INPUT.md) | 任务书、开发规划与可执行 JSON 的区别、精确字段和限制 |
| [DEVELOPMENT.md](DEVELOPMENT.md) | 复用、工作线修订、环境、实现接入、验证、封存与开发交付 |
| [FRAMEWORK_PROJECTS.md](FRAMEWORK_PROJECTS.md) | 本地源码副本、manifest、Git 边界和实际工具参数 |
| [OPTIMIZATION.md](OPTIMIZATION.md) | 基线、候选机制、搜索、停止与推荐 |
| [KERNEL_ANALYSIS.md](KERNEL_ANALYSIS.md) | 从调用与数据流到可反驳瓶颈假设和候选排序 |
| [MICROBENCHMARK.md](MICROBENCHMARK.md) | 按问题设计设备能力校准并记录可比条件 |
| [CUDA_ISA.md](CUDA_ISA.md) | NVIDIA PTX/SASS 和 Nsight Compute 的可选诊断 |
| [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md) | 计时窗口、预热配对、统计公式、推荐门槛、噪声与预算 |
| [REPORTS.md](REPORTS.md) | 完整模板、阶段目录、按事件更新、评审复验和证据身份 |
| [SERVER_UPDATE.md](SERVER_UPDATE.md) | 目标机器安全更新、环境/GPU 检查与继续实际任务 |
| [IMPLEMENTATION.md](IMPLEMENTATION.md) | 当前实现范围、实际 CPU 检查与 NVIDIA 未验证项 |
| [REPOSITORY.md](REPOSITORY.md) | GitHub 仓库、分支和发布范围 |

模板保留完整表格、检查表和阶段提示词，见[模板索引](../workspace/templates/README.md)。知识保留[硬件、软件、策略、参考](../knowledge/index.md)分类。`checks/` 是实际验证摘要与选定示例，不是 GPU 全部通过的证明。

当前自动化与人工步骤的界限：Python CLI 运行已登记候选；开发、诊断工具使用、独立评审、讲解和知识提炼由当前编码助手完成。任何文档都不能替代真实执行证据。
