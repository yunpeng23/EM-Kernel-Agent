# csr_spmv 性能基准

此目录专门保存本算子的性能测试脚本，功能正确性测试仍在仓库 tests/。benchmark.py 复用现有独立参考验证、配对计时、原始样本与报告；先正确性，后性能。

在仓库根目录执行：

```bash
python projects/csr_spmv/bench/benchmark.py --backend cuda
python projects/csr_spmv/bench/benchmark.py --backend numpy
```

可用参数：`--device`、`--candidates`、`--repeats`、`--warmup`、`--batch`、`--max-seconds`，以及 `--task <JSON>` 选择自定义 workload。默认加载本项目的 CUDA / CPU 优化执行配置，覆盖参数后会再次校验；跨算子任务被拒绝。repeats 至少 5 次。

结果保存到本项目 runs/<run>/ 的 result.json 和 report.md；终端列出各规格基线/候选中位耗时和整体加速比。CPU 使用 host 时间，CUDA 使用 event 窗口并另存 host 时间，传输、JIT 与正确性检查不计入正式采样。脚本不会自动修改正式基线。

具体方法与限制见 [测量协议](../../../docs/KERNEL_MEASUREMENT.md)。CUDA 环境缺失时明确报错，不回退 CPU。共享参数解析在 [bench_operator.py](../../../tools/bench_operator.py)，当前算子的专用 benchmark 留在此目录。
