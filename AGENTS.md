# EM-Kernel-Agent

基于 fant-kernel-agent-release 改造的电磁算子优化项目。一个编码助手在当前工作区完成分析、开发、验证和优化，无内外网区分、远端控制器或交接阶段。先读 README.md 与 docs/WORKFLOW.md。开发读取 docs/DEVELOPMENT.md 和 kernel-develop 技能；优化读取 docs/OPTIMIZATION.md 和 em-optimize 技能。

- 优先复用现有算子、库和工具。新增算子前检索 agent/ 与知识库；接入用户求解器时检索完整求解器。
- 先固定方程符号、离散方式、网格、边界、单位、材料模型、dtype 和参考实现，再修改候选。禁止放宽容差、修改可信参考或删测试让候选通过。
- 首批算子：复数 CSR SpMV、周期二维标量 TE、周期三维 Yee 电场单步更新。它们不是完整 MT/RMT 求解器，契约见 knowledge/OPERATORS.md。
- NVIDIA 是目标设备。CPU 检查不代表 CUDA 验证，CUDA 请求不可静默回退 CPU。没有真实 NVIDIA 运行证据时明确标为未验证。
- 当前编码助手是唯一 agent。Python 执行器搜索已登记实现和 launch 参数；新代码由当前助手分析实现。不调用未配置模型 API，不执行任务 JSON 内的命令。
- 正确性优先。实际 benchmark 规格也对照独立 reference。多规格配对计时，保存原始样本、噪声和退化，不承诺所有候选都有收益。
- CUDA event 和同步 host 时间分别记录，不冒充硬件 cycles。检查 GPU 型号、BDF、映射、占用和 stream。CSR 库矩阵在 warmup 构造后复用。
- 时间预算在阶段和采样之间检查，无法抢占正在执行的调用。未经隔离与资源约束，不执行任意第三方候选。
- 每次运行保存独立源码快照、任务、环境、验证与原始测量；已完成 runs 不覆盖。源码运行期间变化则本次失效。同项目只允许一个活动控制端。
- 脚本验证、独立代码评审、推荐、用户理解、人工批准、采纳和发布分别记录，不自动推断用户同意。
- 知识库保留 hardware/、software/、strategies/、references/ 分类，入口 knowledge/index.md，格式 knowledge/FORMAT.md。策略结论绑定设备、工具链、workload、源码和证据；未知及假设显式标明。
- 算子性能脚本放 projects/<算子>/bench/，功能正确性测试放 tests/；计时与验证复用现有工具，原始样本仍放 runs/。
- 只测试受影响算子与依赖。公共执行器或参考变化时扩大到受影响模块；不运行无关框架全量测试。
- 环境放源码外，不主动安装大型 GPU 依赖。项目修改留在本目录。原始 ZIP 只读，身份见 original_source_manifest.json。
- Markdown 数学用 `$...$` 和 `$$...$$`。文档反映当前实现，不维护无实际事件的空报告。
