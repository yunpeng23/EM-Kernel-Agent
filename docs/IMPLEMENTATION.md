# 实现与验证记录

日期：2026-12-16。直接改造原展开目录，原始 ZIP 保持不变。

## 改造结果

保留原项目顶层目录、按算子组织的分析/基线/候选/实验/参考/报告/运行区，以及阶段技能、模板和分类知识库。阶段技能属于同一个 agent。流程见 [WORKFLOW.md](WORKFLOW.md)。

移除原任务队列、传输信封、内外网逻辑、邮件交接、MoE/RMSNorm 和 G3/HIP 专项。`tools/run_vector_add_demo.py` 改由电磁示例 `tools/run_em_demo.py` 替代；`tools/prepare_framework_workspace.py` 改为本地实验副本准备。

复用原 `agent/source_inventory.py` 的源码过滤与身份机制、`tools/audit_workspace.py` 的基础审计。原文件哈希在 [来源清单](../original_source_manifest.json)。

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

未执行包安装、真实求解器集成、FEM 装配、PML、完整时间推进、各向异性、反演、代码发布或人工采纳。内置工作负载采用归一化参数，当前 CLI 不导入用户矩阵或网格。

自动 report 是执行记录，未完成独立逐文件代码评审；数值容差仅覆盖内置规模。时间预算在阶段与采样间检查，不提供抢占式硬超时。

## 文档补充

参考用户提供的上级 README 表达方式，当前 README 直接列出完整目录树、用途表、阶段提示词，以及开发/优化两条流程。新增开发任务入口与开发模板，开发和优化的详细失败回路及验收边界见 WORKFLOW.md；本次没有修改 agent 运行时代码或既有运行结果。Git 发布状态独立记录于 REPOSITORY.md。

## 性能脚本与模板恢复

每个算子已增加 bench/benchmark.py，复用独立参考和配对计时；三类 CPU 脚本均跑通，证据见 [bench-smoke.txt](checks/bench-smoke.txt)。README 的克隆同步流程节点已按用户要求删除，保留开发、优化与发布阶段。

已从原 ZIP 恢复 13 份完整 Markdown 模板与 4 份 JSON，排除交接模板；各 Markdown 原有章节均保留，见 [模板索引](../workspace/templates/README.md) 和 [逐文件对照](checks/template-restoration.json)。三份现有开发报告按完整八节补齐，只引用实际 CPU 证据，明确 GPU、独立代码评审和正式采纳未完成。

## 项目目录改名

项目现名与根目录为 EM-Kernel-Agent。检查摘要中的历史绝对路径保留原始日志字节，其中 fant-kernel-agent-release/ 对应当前 EM-Kernel-Agent/；原始 ZIP 文件名和来源清单中的原路径保持不变。运行源码身份未因目录改名改变。
