# 二维标量横电算子 算子项目

单 agent 在此维护任务、分析、基线、候选、实验、参考、报告和运行证据。

- [NVIDIA 优化实现参考](reference/README.md)
- [开发任务](development-task.md)
- [NVIDIA 优化任务](optimization-task.json)、[CPU 检查任务](optimization-task.cpu.json)、[任务说明](optimization-task.md)
- [分析](analysis/optimization-analysis-01.md)、[基线](baseline/README.md)、[候选](candidates/README.md)
- [性能测试脚本](../../../frameworks/EM-Kernel-Lib/benchmark/fdfd/bench_scalar_transverse_electric_2d.py)
- [实验目录](experiments/)、[参考](../../../frameworks/EM-Kernel-Lib/test/fdfd/test_scalar_transverse_electric_2d.py)、[开发报告](reports/develop/development-01.md)
- [优化结果入口](reports/optimize/)、原始运行按需生成在 `runs/`

外部源码的[策略与反例](../../../knowledge/strategies/TE2D_UPSTREAM.md)供调研，未纳入当前执行范围。

[正式实验与归档命令](../../../docs/RUNNING.md#冻结基准实验入口)说明如何核对发布清单、建立预算和复测。已结束的优化批次只用于查询。新优化需按[主流程](../../../README.md)单独确认。已验证的[候选 07 流程回放](reports/optimize/optimization-02.md#22-候选-07-工程回放)不参与采纳。

```bash
python -m agent campaign status --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.json
```
