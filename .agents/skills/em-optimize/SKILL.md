---
name: em-optimize
description: 在单一工作区开发和自动优化电磁算子，执行参考验证、CUDA 参数搜索和性能评审。
---

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

正式算子源码只放在 `frameworks/EM-Kernel-Lib/`。核函数、头文件、调用、注册、正确性测试与性能入口分别放在 `src/`、`include/`、`ops/`、`registry/`、`test/`、`benchmark/`。工作负载与物理检查也归框架管理。`agent/` 只负责通用流程、设备管理、计时和源码校验，禁止写入算子实现、专用启动逻辑或参考计算。

实验源码放在算子项目的 `experiments/`。手工验证用 `runs/check-01/`，性能运行用 `runs/run-01/`，按项目和类别分别从现有最大编号递增，至少两位。运行目录仅记录实际源码路径与文件哈希、任务、环境、日志和结果，不复制源码，不以时间戳或哈希命名。禁止在 `docs/` 下生成检查目录、原始数据或运行日志。交付前运行 `python tools/audit_workspace.py`，并核对 run 的任务、实际加载路径和源码身份。

任务书草拟阶段只读调研，仅写任务书后停止。按 README 确认本版优化任务后才执行下列步骤，范围或预算变化先复审。

读取 AGENTS.md、README.md、knowledge/index.md、knowledge/OPERATORS.md 与本次 projects/<算子>/optimization-task*.json。一个 agent 完成全部步骤，无交接包和内外网任务。

1. 明确算子、方程符号、网格边界、材料单位、dtype、硬件和预算。先检索分类知识库及已有实现；CSR 优先与 CuPy/cuSPARSE 对比，不用慢速 oracle 当性能基线。
2. `python -m agent doctor --backend cuda` 检查环境、型号和 BDF。无 NVIDIA 时可用 numpy 做开发检查，GPU 明确未验证。
3. 先完成下文规定的基准分析和多候选方案，再在授权的框架实验副本修改对应分类的 src/、ops/ 和 registry/，每轮一个主要机制。新算子补知识契约、工作负载、独立参考和解析检查；不要让参考与候选共用核心逻辑。
4. `python -m agent validate --operator <name> --backend <backend>`，通过后用 experiment 按实验号执行。
5. 执行器搜索已登记机制与 block size；新机制仍由当前 agent 在本地实现。读取 result.json 的验证、原始样本、每规格退化、噪声和身份，再决定下一轮；不声称自动生成任意 CUDA 或全局最优。
6. 失败或预算中止保留证据。新运行新目录，不篡改历史。需要独立代码评审时按 workspace/templates/review/optimization_review_template.md 另写 review-XX.md，自动 report.md 不是代码评审。
7. 有复用价值的结论按 knowledge/FORMAT.md 进入相应分类并更新索引；假设与实测分开，CPU 结论不可升级为 GPU 事实。
8. 解释实际收益和范围。外部求解器基线替换与发布依据用户明确指令，不自动记录用户理解或采纳。

按 docs/KERNEL_MEASUREMENT.md 核对整轮预算。普通配对计时与 NCU 独立采集，按规格和 launch 记录核函数时间、DRAM 带宽、计算强度、算力与带宽利用率、SM 吞吐利用率。保留原始报告和计数口径，缺权限标未采集，不用重放耗时判收益。

仅在优化任务确认后，固定基线与候选的源码身份，在相同设备、输入和计时窗口下采集配对样本。加速比只列在优化报告的性能测试部分。整算子和核函数分别比较，禁止跨窗口相除。缺少可比样本时标记未测，不使用历史单版本中位数拼算。

## 基准分析与候选归档

优化任务确认后，冻结并验证当前基准。基准可来自开发发布版，也可来自上次已采纳并发布的优化版。实现候选前先按分析模板完成 `analysis/optimization-analysis-XX.md`，列明证据、瓶颈假设和反证。基于证据提出多个候选，按优先级分别写入 `candidates/candidate-XX/README.md`。同一机制的参数变体归入同一方案。证据不足时记录缺口。

逐项实施，每个候选的实现与实验报告放在其目录的 `experiment-XX.md`，独立评审放在同目录的 `review-XX.md`。在 `reports/optimize/optimization-XX.md` 汇总本次任务全部候选，链接各方案及已生成的报告，列明通过、失败、无收益、阻塞或未执行的原因。原始样本归入 `runs/`。

同一任务保持基准冻结，候选可作为后续方案的直接父版本。优化版本经人工采纳、授权发布并核对提交后，更新 `baseline/README.md` 与 `baseline/source/`，保留旧提交和报告索引。新基准另起分析编号，同一基准持续更新原分析。

## 理论与硬件性能停止条件

按 docs/OPTIMIZATION.md 的“停止、复验与阶段交付”逐规格判定理论上限或硬件可持续瓶颈。明确模型前提、误差、反证、实际持续水平及缺失项。禁止仅凭逻辑带宽或连续无收益认定饱和。

按 docs/RUNNING.md 使用 campaign、experiment 和 diagnose。确认后在分析前建账，核对 release.json、可信参考和发布提交。每轮只验证一个主要机制，依据工作量、收益上限、风险、成本和已有反例重排候选。初测达标必须独立复测，通过后提交评审。工程回放不得计入推荐。按 knowledge/FORMAT.md 归档经验及反例。
