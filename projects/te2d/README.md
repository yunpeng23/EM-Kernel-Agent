# te2d 算子项目

单 agent 在此维护任务、分析、基线、候选、实验、参考、报告和运行证据。

- [开发任务](development-task.md)
- [NVIDIA 优化任务](optimization-task.json)、[CPU 检查任务](optimization-task.cpu.json)、[任务说明](optimization-task.md)
- [分析](analysis/optimization-analysis-01.md)、[基线](baseline/README.md)、[候选](candidates/README.md)
- [性能测试脚本](bench/README.md)
- [实验目录](experiments/README.md)、[参考](reference/README.md)、[开发报告](reports/develop/development-01.md)
- [优化结果入口](reports/optimize/README.md)、原始运行按需生成在 `runs/`

外部源码的[策略与反例](../../knowledge/strategies/TE2D_UPSTREAM.md)供调研，未纳入当前执行范围。

先按[主流程](../../README.md)确认开发任务与验收。单独确认优化任务后才在仓库根目录执行以下命令。

```bash
python -m agent optimize --task projects/te2d/optimization-task.json
```
