# csr_spmv 算子项目

单 agent 在此维护任务、分析、基线、候选、实验、参考、报告和运行证据，保留原项目按算子组织的目录结构。

- [开发任务](development-task.md)
- [NVIDIA 优化任务](optimization-task.json)、[CPU 检查任务](optimization-task.cpu.json)、[任务说明](optimization-task.md)
- [分析](analysis/optimization-analysis-01.md)、[基线](baseline/README.md)、[候选](candidates/README.md)
- [性能测试脚本](bench/README.md)
- [实验目录](experiments/README.md)、[参考](reference/README.md)、[开发报告](reports/develop/development-01.md)
- [优化结果入口](reports/optimize/README.md)、[原始运行](runs/)

命令在仓库根目录执行：

```bash
python -m agent optimize --task projects/csr_spmv/optimization-task.json
```
