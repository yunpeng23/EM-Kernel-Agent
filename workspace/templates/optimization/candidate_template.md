# 优化候选方案：<项目> / candidate-XX

优化源码目录必须与项目候选对应：candidate-01 → experiments/experiment-optimize-01；candidate-01+02+09 → experiments/experiment-optimize-01+02+09。组合编号升序去重，修订后缀 -r02 同步；记录实际组成身份及应用顺序，组合独立验证。命名及创建命令见 docs/DEVELOPMENT.md。

优化实验报告使用项目 `candidates/candidate-XX/experiment-XX.md`，独立评审使用 `candidates/candidate-XX/review-XX.md`；源码在 experiments/，手工证据在 runs/optimize/，当前执行器证据在实际 runs/<run>/，不在框架 results/ 写 Agent 报告。

生成每个候选方案时，在对应的 `candidates/candidate-XX/` 下同时写入 `README.md` 和 `change.patch`。补丁使用相对直接父版本源码根目录的 Git diff，覆盖新增文件。README 链接补丁并标明父版本、应用目录、预览或实测状态。纯参数候选附实际参数差异。每次在干净的临时父版本副本上运行 `git apply --check` 并应用核对。实验后按实际源码刷新补丁，保留已归档版本和运行身份。

## 1. 身份与状态

- 根基准、实际父版本及源码身份、依赖候选及其验证状态：
- 方案待验证 / 已实现待测试 / 结果见实验报告；目录编号、实现 ID、run ID 和源码身份分别记录：

## 2. 假设与依据

- 链接分析报告，预计减少什么工作、依据与不确定性；不预设收益：

## 3. 具体改动

- 用具体输入对比原方案与新方案；单一主要机制及随之变化的因素：
- 修改文件、[改动补丁](change.patch) 或实现路径、版本及哈希；预览不等于已构建实现：

## 4. 正确性条件

- 接口、数值、布局、边界、同步、适用范围和回退：
- 风险与依赖失效条件；保持受信 reference 和容差：

## 5. 验证计划

- 测试矩阵、构建及实际加载路径、父版本与根基准对照：
- workload、测量协议、ISA / profiler / 资源采集计划：
- 成功条件、噪声及无收益处理、退出条件：

## 6. 执行与结果入口

- 实际源码、方向 ID、run、实验报告、独立评审和交付链接；未产生填未产生。
- 仅维护状态和链接，不复制完整实验结果；不自动确认理解或采纳。

## 候选执行提示词

```text
读取 AGENTS.md、项目 optimization-task.md、分析及本候选，核对父版本、授权和进度。
按 kernel-optimize skill 在约定环境实施，先正确性后性能对照。
结果按优化实验模板独立记录，本文件仅更新状态和链接；不覆盖封存代码或自动采纳。
```
