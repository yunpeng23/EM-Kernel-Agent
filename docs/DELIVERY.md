# 从模板到可审核的交付

本页给执行任务的编码助手和维护者使用。用户仍按 README 的两次审核操作。任务书草拟阶段只允许写任务书。下列操作从用户确认后开始，执行时位于 Agent 仓库根目录。

## 1. 状态与文件

- 任务书须保留模板第 0 至 11 节、参数表、实际确认与修订记录。第 0 节明确写“已确认”。执行器检查编号、非空正文、常见占位符和确认状态。人工仍须检查数学、单位、预算等语义。
- 每个阶段每轮有一份交接清单 `reports/<stage>-delivery-XX.json`。它保存任务、模板、执行配置与基准身份，候选、父版、补丁、运行和排除原因。它不保存样本，不替代任务书或 campaign 台账。
- `init` 创建交付所需的 Markdown 草稿。二、三级标题、表头、具名检查行和必填字段来自模板。模板内的 `<!-- fields: ... -->` 定义最少手写项。正文仍须满足链接模板的完整要求。表格行可增加，保留必填表头、检查项和粗体字段，在同一行填写具体答案。
- `bind` 只更新标明 evidence 的程序区，任何手写评审、公式、表格和决定写在区域外。程序区禁止手改。未测项目写原因与复测条件，不能以 0 代替。失败项写复现步骤、失败位置与影响。生成骨架、通过脚本、独立评审、用户采纳与发布是不同事件。
- `status` 和 `check` 只读。前者用于交接，后者复核完整性。`finish` 成功才写入 ready 和文档摘要。ready 表示记录可供人工审阅，具体结果可能为 blocked 或 retain。只有 finish 可以标记完成。修订后重新检查和封存。

## 2. 开发示例

以下 P 应指向实际新项目。编号和 run 使用本轮真实值。已有交接记录先 status，禁止在已有报告上重新 init。

```bash
P=projects/fdtd/example_operator
D=(--project "$P" --stage development --round 01)
python -m agent documents init "${D[@]}"
# 完成实验开发、正确性、真实入口和单版本测量后
python -m agent documents bind "${D[@]}" --run run-01
python -m agent documents select "${D[@]}" --decision deliver
# 按模板完成人工分析、独立代码评审和未测项说明
python -m agent documents check "${D[@]}"
python -m agent documents finish "${D[@]}"
python tools/audit_workspace.py --delivery "$P" --stage development --round 01
```

开发证据必须来自 `experiment-develop-XX` 的单实现运行。程序重算各档中位数、核对验证与样本数量，只接受一个完成的源码和实现组合。补充测量继续 bind。构建失败没有 run 时用 `bind --reason '具体阻塞及 check 路径'` 和 `select --decision blocked`。失败后修订源码已改变原清单时，旧失败记录用正文链接单独说明，不能充当现版本证据。

## 3. 优化示例

先按[运行指南](RUNNING.md)核对发布快照和执行 JSON，按已确认预算建立台账。轮号对应分析和汇总编号。候选编号在整个项目唯一，后续轮次递增，避免重用旧目录。以下命令演示已确认任务中的操作顺序，省略实际分析、实现与实验过程。

```bash
P=projects/fdtd/example_operator
T="$P/optimization-task.json"
O=(--project "$P" --stage optimization --round 01)
python -m agent documents init "${O[@]}"
# 写完基准分析，登记候选并填写假设与风险
python -m agent documents bind "${O[@]}" --candidate 01 --parent release
# 生成 change.patch，执行正确性、初测和符合条件的独立复测
python -m agent documents bind "${O[@]}" --candidate 01 --run run-02 --run run-03
# 以 01 为直接父版，再对冻结版和父版分别测量
python -m agent documents bind "${O[@]}" --candidate 02 --parent 01
python -m agent documents bind "${O[@]}" --candidate 02 --run run-04 --run run-05
# 结束本轮并确认无未归档尝试
python -m agent campaign close --task "$T"
python -m agent documents select "${O[@]}" --decision 01
python -m agent documents status "${O[@]}"
# 补齐交付摘要、逐项代码评审、诊断、反证与知识归档
python -m agent documents check "${O[@]}"
python -m agent documents finish "${O[@]}"
python tools/audit_workspace.py --delivery "$P" --stage optimization --round 01
```

- 每个优化候选自动生成说明、实验、评审三份文档。绑定时从 run 中读取真实实现、对照、设备、样本、时间与变化，重算统计量和联合门槛。程序区在实验记录中显示全部对照，在交付报告中详细显示选定版本。组合版与父版、与冻结版的不同作用写清楚。
- 比较双方实现 ID 必须不同。同名需要另建可追溯的实验别名并单独登记，不能把不同源码摘要合在同一候选里。父版实验仅用于归因。没有直接父版测量时通过 bind 的 `--reason` 说明为什么缺测及不能归因的部分。
- 无可靠收益时 `select --decision retain`。未执行方案仍用 bind 登记候选及 `--reason`。已排除的污染测量通过 `exclude --attempt run-08 --reason '与手工检查重叠，见对应日志'` 记录。未生成 run 的中断用台账 key。禁止删除台账、重复绑定或用排除项作为推荐证据。
- select 汇入本轮独立诊断，CUPTI 校验原始活动时长的中位数，NCU 失败显示状态。诊断缺失原因、核级加速比、工作量模型及计数器解读仍按模板填写。不同窗口不能混算。
- 必须有同一正式台账中匹配的初测和复测，均通过才可选择候选。finish 核对台账关闭、正式运行归属、配置、源码清单与结果摘要。分析报告、候选说明、评审和交付汇总均须符合模板。脚本不判断自然语言的技术真实性，不授予发布权限。

## 4. 交接、等待和恢复

1. 切换模型时先运行 `documents status`，读取任务书、模板、已有正文和未绑定 run。若存在 campaign，再读 `campaign status`。不要重新开始台账或把旧实验当成新候选。
2. 必须等待人工或外部输入时，待运行结束立即执行 `python -m agent campaign wait --task "$T" --reason '说明等待事项'`。已暂停或已关闭时不重复执行。记录暂停原因并核对剩余额度。收到回复后核对授权、来源与预算，执行 `campaign resume`。程序无法感知聊天窗口是否空闲。
3. 同一已确认范围内的任务书编辑可用 `documents rebind` 配合 `--reason` 记录此前摘要与理由。范围或预算改变仍要复审。配置、模板或发布基准漂移会阻止继续写入。先核对版本，禁止通过删除清单解除检查。
4. 审计需要本地 runs。迁移时按运行指南恢复证据。完成态审计要在发布换基准之前完成，换版后依靠归档快照、报告及原始 run 复核历史。旧项目不套用新轮编号或虚构历史审批。此版本自动校验面向单轮、单活动台账。跨多个旧台账的历史汇总仍要逐段核对。

## 5. 防止并发污染

正式 CUDA benchmark、开发诊断、experiment、diagnose、validate 和 doctor 使用同一用户下的 PCI BDF 文件锁。手工测试用以下入口，子命令直接运行测试工具，避免再嵌套带锁的 Agent 命令。

```bash
EM_KERNEL_TEST_CUDA=1 python -m agent gpu-check --device 0 -- python -m unittest discover -s tests
```

设备参数用于选择锁，子命令须自行选择同一设备。锁冲突直接失败，退出自动释放。该锁只能协调使用本入口且共享锁目录的进程。外部程序、其他用户或 Windows 端活动仍应另查。项目级 .run.lock 继续防止同项目双控制端。
