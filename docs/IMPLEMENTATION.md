# 实现与验证记录

日期：2026-12-16。

## 当前实现

每个算子分别组织任务、分析、基线、候选、实验、参考、报告与运行证据。同一个 agent 按阶段执行开发、分析、优化、评审、讲解与发布，流程见 [WORKFLOW.md](WORKFLOW.md)。

`tools/run_em_demo.py` 仅运行 TE2D 的 CPU 示例，`tools/prepare_framework_workspace.py` 准备本地实验源码副本，`agent/source_inventory.py` 记录源码身份，`tools/audit_workspace.py` 执行基础审计。

实现 NumPy/CUDA 后端、三类独立 reference、周期边界与物理解析检查、融合 CUDA 候选、launch 参数搜索、协作预算、运行锁、配对测量、结果推荐及源码快照。执行器不调用模型 API；当前编码助手实现和分析新机制。

## 实际检查

- [单元与流程检查](checks/unittest.txt)：17 项，16 通过，1 项 CUDA 测试因未显式启用而跳过。
- [审计](checks/audit.json)：Python AST 与技能元数据通过，不代表 CUDA 编译。
- [电磁示例完整运行](checks/demo.txt)：三类 CPU 任务串行执行完成。
- [CUDA 环境检查](checks/cuda-doctor.txt)：本机未安装 CuPy，不具备此处 NVIDIA 实测环境；明确报错退出，不静默回退。
- [最终源码和检查身份](checks/source-identity.json)：实际运行快照与当前 agent 源码哈希一致。

| 算子 | 串行运行报告 | 当前 CPU 推荐 |
| --- | --- | --- |
| csr_spmv | [验证与原始样本](checks/cpu-examples/csr_spmv/result.json) | segmented |
| te2d | [验证与原始样本](checks/cpu-examples/te2d/result.json) | array_slices |
| yee_e | [验证与原始样本](checks/cpu-examples/yee_e/result.json) | array_slices |

首轮并发运行仅作功能 smoke 检查，不作为性能结论；上表在仓库保留后续串行运行的验证与原始样本 JSON，源码文件哈希可与当前 agent/ 核对；完整本机 runs 不随 Git 同步。旧运行仅移动到对应算子目录，其任务、结果与源码字节保持不变。CPU 小规模结果仅用于流程验证，不外推 NVIDIA 收益。

## 未验证及实际边界

NVIDIA NVRTC 编译、真实设备正确性、性能和实际 GPU 空闲性尚未验证，具体型号待目标机器检测。C++ 算术代码曾在替换 CUDA 关键字与复数头后通过本机语法检查，这不是 CUDA 编译或设备测试。

未执行包安装、真实求解器集成、FEM 装配、PML、完整时间推进、各向异性、反演或人工采纳。源码已发布至 [GitHub 仓库](REPOSITORY.md)。内置工作负载采用归一化参数，当前 CLI 不导入用户矩阵或网格。

自动 report 是执行记录，未完成独立逐文件代码评审；数值容差仅覆盖内置规模。时间预算在阶段与采样间检查，不提供抢占式硬超时。

## 文档、模板与性能脚本

README 列出目录树、用途表、阶段提示词与开发/优化流程。完整规范见 [文档导航](README.md)，Git 仓库与发布范围见 [REPOSITORY.md](REPOSITORY.md)。

当前 TE2D 提供 bench/benchmark.py，复用独立参考和配对计时；历史三类 CPU 脚本均已跑通，见 [bench-smoke.txt](checks/bench-smoke.txt)。

13 份 Markdown 模板和 4 份 JSON 覆盖任务、分析、开发、实验、评审、讲解与发布，见 [模板索引](../workspace/templates/README.md)。现有开发报告引用实际 CPU 证据，明确 GPU、独立代码评审和正式采纳的完成状态。

## 历史证据定位

检查摘要中的绝对路径为运行时记录。工作区移动后，按 projects/<算子>/runs/<runID>/ 定位本机完整运行；Git 内选定样本位于 docs/checks/cpu-examples/。历史任务、结果和源码字节不改写。
