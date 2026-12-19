# 阶段文档、证据与修订规则

讲解是开发和优化流程中的可选项。交付时提供“讲解当前实现”和“继续后续流程”两个选项，由用户选择，不预选、不推断。用户选择讲解时使用 `kernel-teach`，仅记录实际发生的内容。讲解与人工采纳、发布授权分别处理。

报告让后续检查能定位实际源码、任务、测量和结论。开发报告第 6 节只列首版绝对性能，优化报告的性能测试部分按规格列基线、候选及同口径配对加速比。其他章节只写结论、范围、状态、未验证项和 run 链接。归档步骤见[开发流程](DEVELOPMENT.md#运行证据归档)。本文规定阶段顺序、完整模板、版本身份和复验要求。见[模板索引](../workspace/templates/README.md)和[工作流](WORKFLOW.md)。

## 1. 按实际事件形成文档

开发：任务 → 复用与接口 → 实现和验证 → 开发报告 → 独立评审 → 可选讲解 → 按授权发布。优化：任务与基线 → 分析 → 候选机制 → 正确性和实验 → 评审 → 汇总 → 可选讲解 → 按授权发布。失败返回前一阶段，不能跳过检查后补“通过”。

实现前先形成基准分析报告，按优先级建立多个候选方案。优化汇总覆盖全部候选，含未执行项及原因。 优化汇总表包含“主要改动”列，每个候选用一至两句话描述实际机制、代码或参数变化及关键适用条件，链接详细实验与评审。方向未定不填造候选；实验、评审、讲解和发布在实际发生时记录，不建立一排空报告，不用计划冒充结果。

## 2. 阶段目录与模板对应

下列路径在 `projects/<算子>/` 内，模板在 `workspace/templates/` 内。各类编号独立，显式关联对象。

| 产物 | 建议位置 | 模板 |
| --- | --- | --- |
| 开发任务 | `development-task.md` | `task_input/development_task_template.md` |
| 优化任务 | `optimization-task.md` 和执行 JSON | `task_input/optimization_task_template.md` |
| 开发报告 | `reports/develop/development-XX.md` | `development/development_report_template.md` |
| 开发评审 | `reports/develop/development-review-XX.md` | `review/development_review_template.md` |
| 开发讲解（可选） | `reports/develop/development-teach-XX.md` | `teach/development_teach_template.md` |
| 优化分析 | `analysis/optimization-analysis-XX.md` | `analysis/optimization_analysis_template.md` |
| 候选机制 | `candidates/<候选>/README.md` | `optimization/candidate_template.md` |
| 候选实现与实验报告 | `candidates/<候选>/experiment-XX.md` | `optimization/optimization_experiment_template.md` |
| 优化评审 | `candidates/<候选>/review-XX.md` | `review/optimization_review_template.md` |
| 优化讲解（可选） | `candidates/<候选>/teach-XX.md` | `teach/optimization_teach_template.md` |
| 讲解汇总（可选） | `reports/optimize/optimization-teach-summary.md` | `teach/optimization_teach_summary_template.md` |
| 优化汇总 | `reports/optimize/optimization-XX.md` | `optimization/optimization_delivery_template.md` |
| 集成发布 | 报告发布章节或仓库变更说明 | `release/merge_request_template.md` |

开发阶段只对本次交付的一个实现计时。独立参考只用于正确性验证。禁止启动基线与候选的配对测量、计算加速比或生成候选排名和推荐。该约束覆盖开发任务、计时、自动摘要和交付报告。历史 run 保留原始内容和身份。引用历史混合测量时只摘录交付实现的绝对指标并注明采样方式，不将原优化摘要作为开发报告。

手工检查使用 `runs/check-XX/`。优化执行器实际生成 `runs/run-XX/task.json`、`result.json` 和 `report.md`，文件清单在 `result.json` 内。自动 `report.md` 是执行摘要，不是完整实验模板或独立评审。人工报告链接原始 JSON，不宣称 CLI 自动完成所有阶段文档。

方向 JSON 是分析记录，不是队列消息；开发 JSON 是规划记录，严格可执行的优化 JSON 见 [TASK_INPUT.md](TASK_INPUT.md)。

## 3. 完整报告的交付要求

| 方面 | 应能核对的证据 |
| --- | --- |
| 身份 | 算子、工作线/候选、父版本、Git 或源码清单、run ID |
| 语义来源 | 方程、离散、单位、边界、dtype、接口、可信参考和复用版本 |
| 实现接入 | 实际差异、入口、加载路径、依赖、兼容与回退 |
| 正确性 | 命令、环境、输入、容差、结果、失败和未覆盖项 |
| 性能 | run 链接、适用范围、结论及未验证项，逐次样本、日志与工具输出保存在 run |
| 结论 | 实测范围、假设、推荐理由、反例和不适用条件 |
| 后续 | 评审修复、复验要求、真实反馈、采纳/发布依据 |

保留完整模板表格、检查表和最后的阶段提示词，不用“测试通过”代替正文。不适用字段说明原因，缺证据标未执行或待验证。文档完整性不能代替代码与原始证据检查。

## 4. 同一工作线按章节更新

小修继续原报告，独立并存实现才新增开发报告。定位原章节，避免文末不断追加矛盾结论。

| 变化 | 更新位置 |
| --- | --- |
| 源码或父版本 | 交付身份及简短修订关系 |
| 来源、语义、接口 | 对应章节及受影响验收 |
| 新构建/正确性结果 | 验证章节及新 run 链接 |
| 新性能结果 | 性能章节，说明与旧结果可比性 |
| 评审修复 | 问题状态、修订身份和复验 |
| 实际提交/推送 | 发布章节、仓库/分支、实际验证范围 |

结果发生才替换“待执行”。旧 run 和日志不覆盖，旧证据保持旧身份。源码改变后不能将旧结果改标新版本通过；可复用证据写明适用原因。提示词只留当前有效版本。

## 5. 评审修订与复验

先审实际源码、任务和原始证据，再核对报告。纯评审按范围记录问题；已授权修复继续原工作线。被审和修订版本分别绑定，记录影响、修复和关闭依据。

| 修改 | 必要复验 |
| --- | --- |
| 文档 | 事实、命令、链接和一致性 |
| 测试 | 实际执行及断言能检测目标错误 |
| 框架 benchmark 与任务 | 入口、最终参数、正确性和计时范围 |
| kernel/接口/构建 | 目标构建、相关正确性/调用，开发复测绝对性能，优化补配对测量 |
| 公共执行器/测量/reference | 受影响流程和数值回归，旧结论适用性 |

缺 NVIDIA 时 GPU 项继续待复验，CPU 不能关闭 GPU 问题。脚本通过、AI 评审、用户理解、人工批准、采纳和发布分别记录。同一 agent 的评审阶段不构成外部独立审计。

## 6. 源码身份和原始证据

SHA256 对应原始字节，换行变化也可能改变身份。可临时比较换行定位原因，不能重写历史哈希或用忽略空白的相似证明同一被测源码。源码策略见 [FRAMEWORK_PROJECTS.md](FRAMEWORK_PROJECTS.md)。

当前文件清单覆盖 `agent/` 与实际加载的算子库，不是完整仓库、依赖或外部求解器；额外实验另记工具、配置和调用方版本。运行期间该范围源码改变，本次失效。复验前核对文件清单，哈希本身无法恢复源码。

优化运行的 `result.json` 保留环境、验证、原始配对样本和推荐依据，拒绝候选及预算停止也保留可用事实。错误候选不获得性能结论。不同源码/设备/workload/窗口不能拼成同组收益。

## 7. 发布与知识归档

`runs/` 默认不进 Git。原始数据只保存在对应项目 runs/，需要跨机器共享时单独复制完整 run；历史缺失内容明确标记。说明证据可见范围，不让读者误以为克隆即得到所有本机日志。

发布前核对干净检出中源码、任务、模板、依赖和摘要可定位，排除凭据、环境、缓存和无关大文件。历史路径保留时说明当前定位。发布状态见 [REPOSITORY.md](REPOSITORY.md)和实际 Git，推送成功不等于目标 GPU 验证；同一提交不填写尚未产生的自身 SHA。

知识按 [FORMAT.md](../knowledge/FORMAT.md)分硬件、软件、策略、参考，绑定设备、工具链、输入、源码、证据和反例。无实测的机制写假设，不将 CPU 示例泛化为 NVIDIA 通用收益。
