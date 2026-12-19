# 算子优化

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

算子发布的目标是独立仓库 `frameworks/EM-Kernel-Lib`，远端为 `yunpeng23/EM-Kernel-Lib`。发布前核对仓库根目录、推送地址和已审源码身份，使用 `git -C frameworks/EM-Kernel-Lib` 提交及推送。同步 Agent 项目或其子模块指针需要单独授权推送。

按 README 4A 起草任务书，人工确认本版后按 4B 启动。按[测量协议](KERNEL_MEASUREMENT.md)分开执行普通配对计时与 NCU 诊断，跨运行累计预算。

优化从已发布的正确版本出发，保持契约，在明确设备和 workload 上验证性能收益。完整流程在开发版本发布后进入本阶段；已有正确发布版本可直接作为优化起点。完整流程与失败回路见 [WORKFLOW.md](WORKFLOW.md) 第 3 节，测量协议见 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)。

入口为 projects/<算子>/optimization-task.md；optimization-task.json 是 NVIDIA 执行配置，optimization-task.cpu.json 是 CPU 检查配置。固定基线、参考、源码、实际调用、dtype、边界、参数、计时范围、预算和验收。基线无效时返回开发，不在错误基线上判定收益。

先检索 hardware/software/strategies/references，分析已有库与数据流，按证据提出瓶颈假设、反证和候选顺序。一个主要机制一个候选；launch 参数属于该机制的搜索空间。组合版本独立验证，不能拼接收益。

正式算子源码只放在 `frameworks/EM-Kernel-Lib/`。核函数、头文件、调用、注册、正确性测试与性能入口分别放在 `src/`、`include/`、`ops/`、`registry/`、`test/`、`benchmark/`。工作负载与物理检查也归框架管理。`agent/` 只负责通用流程、设备管理、计时和源码校验，禁止写入算子实现、专用启动逻辑或参考计算。

实验源码放在算子项目的 `experiments/`。手工验证用 `runs/check-01/`，性能运行用 `runs/run-01/`，按项目和类别分别从现有最大编号递增，至少两位。运行目录仅记录实际源码路径与文件哈希、任务、环境、日志和结果，不复制源码，不以时间戳或哈希命名。禁止在 `docs/` 下生成检查目录、原始数据或运行日志。

`agent/workflow.py` 负责检查任务和设备、验证候选、配对采样与收益判定。

```bash
python -m agent doctor --backend cuda
python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend cuda
python -m agent optimize --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.json
```

当前 CUDA 搜索 block size 64/128/256/512，CSR 每线程一行，TE/Yee 每线程一个输出。未实现自动 profiler、共享内存搜索、warp-per-row、FEM 装配或完整求解器优化。CUDA 不可用明确失败，不用 CPU 冒充 GPU。

正确性不通过拒绝候选；无可靠收益、退化或波动过大则保留基线。预算耗尽保留完整与部分证据。新增方向、代码评审和知识提炼由同一 agent 在任务授权内继续；正式采纳和发布依据实际用户决定。

每次运行写 projects/<任务名>/runs/run-XX/，保存 task.json、result.json、report.md，文件清单保存在 result.json 中。已完成结果不覆盖。临时 runs 默认不随 Git，同步给其他机器的摘要与证据位置应明确说明；源码、任务和知识库随仓库同步。

## 算子性能脚本

配对测量使用 `python -m agent optimize --task <任务文件>`，从已确认的 JSON 读取规格、候选和采样参数。框架 bench 仅提供单版本计时或独立诊断。tests/ 保存正确性与流程用例。性能结果仍在实际 runs/<run>/，与脚本源码分开保存。

## 分析、候选与证据管理

完整分析见 [KERNEL_ANALYSIS.md](KERNEL_ANALYSIS.md)，需要上限或生成代码证据时分别使用 [MICROBENCHMARK.md](MICROBENCHMARK.md) 和 [CUDA_ISA.md](CUDA_ISA.md)。这些诊断不是当前执行器自动完成的步骤。

每个机制记录观察、假设、预计减少的成本、语义保持方式、反证实验、风险和预算；launch 参数可以属于同一机制。组合机制需要独立身份与复验，不能将各自加速直接相乘。保留无收益和退化证据，避免重复搜索已被相同条件否定的方向。

执行 JSON 的字段和限制见 [TASK_INPUT.md](TASK_INPUT.md)。实际优化任务以 run 内 task.json 为准。运行按任务名加锁，不能因此推断 GPU 独占。优化程序只推荐，不自动修改默认基线。

## 停止、复验与阶段交付

完整搜索、预算停止、候选拒绝和用户中断是不同结果。预算停止可以保留已经完成的候选证据，未完成规格不能填成通过；没有 resume 子命令，下一轮建立新 run 并关联已有结果。当前 CLI 的退出码不能代替读取 result.json 的候选状态。

改 kernel、接口、参数或计时逻辑后按影响重新验证，旧结果不改标新版本。仅在设备、源码、workload 和窗口仍匹配时复用旧证据。选择候选后，视噪声和搜索偏差在独立配置复验。

按完整候选、实验、评审和交付模板保存机制与结论，规则见 [REPORTS.md](REPORTS.md)。自动运行摘要不是独立代码评审。知识归档记录适用条件和反例；采纳与发布按实际任务授权执行。

仅在优化任务确认后，固定基线与候选的源码身份，在相同设备、输入和计时窗口下采集配对样本。加速比只列在优化报告的性能测试部分。整算子和核函数分别比较，禁止跨窗口相除。缺少可比样本时标记未测，不使用历史单版本中位数拼算。按规格列出两版耗时和证据链接。
