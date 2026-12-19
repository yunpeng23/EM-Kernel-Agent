# candidate-07 实验报告 · run-12

## 1. 实验身份与状态

- 根基准 f5b75c1，本次对照 cuda_b256。实际组合身份 `776b0af2de76d28c9508df3c09a8e81fd02abbbaa06e7165c1a73636dac0775e`。
- [实验源码](../../experiments/experiment-optimize-07/)、[执行配置](../../runs/run-12/task.json)、[原始记录](../../runs/run-12/result.json)。
- 状态 completed，执行器耗时 55.82 秒。

## 2. 实现与正确性

先固定每线程处理相邻两个 z 点，比较标量与向量访问。两个 complex64 中心及输出各用一次合法对齐的 16 B 访问，两个相邻材料值各用 8 B 读。左右外邻保留标量访问，内部邻点直接复用。使用类型安全的加载与存储，禁止依赖未定义的指针别名。 预计涉及实验副本 src/fdfd、ops/fdfd 和 registry/fdfd 的对应文件。

## 4. 正确性条件

逐数组核对首地址和行距。未对齐、奇数行宽、complex128 先走发布通用路径。补测偏移连续视图，检查 SASS 宽度、访存指令数、寄存器和耗时。若编译器已生成相同指令则结束该方向。 保持公式、周期边界、实虚符号、当前 stream 和独立输出，输入只读。

固定基准检查 10 项。候选验证如下。

| 实现 | 固定及解析检查数 | 实际规格检查数 | 状态 |
| --- | ---: | ---: | --- |
| cuda_opt07 | 10 | 3 | no_confirmed_gain  |

## 3. 性能测试

RTX 4060 Ti，complex64，三档输入，预热 5 次、9 轮随机配对，每批 10 次。event 和同步 host 分别统计，单位 µs。

| 候选 | 规格 | 基准 event | 候选 event | 基准 host | 候选 host | 配对加速比 | 耗时变化 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cuda_opt07 | (512, 512)/complex64/seed=20261216 | 32.563 | 86.016 | 43.984 | 89.810 | 0.810 | +23.5% |
| cuda_opt07 | (2048, 2048)/complex64/seed=20261217 | 476.262 | 397.414 | 479.980 | 401.047 | 1.014 | -1.3% |
| cuda_opt07 | (4096, 4096)/complex64/seed=20261218 | 1934.643 | 1534.054 | 1939.528 | 1537.411 | 1.259 | -20.6% |

| 候选 | 几何平均加速比 | 95% 区间 | 满足退化限制 | 判定 |
| --- | ---: | --- | --- | --- |
| cuda_opt07 | 1.011 | 0.666–1.247 | False | no_confirmed_gain |



## 4. 结论与后续

执行器推荐 `cuda_b256`。若无可信收益则保留基准。未达到验收条件，保留发布基准。

## 5. 独立核级诊断

中档 2048²，CUPTI 活动记录排除一次校验及五次预热，统计 31 次目标启动。

| 实现 | 核函数 µs | 有效带宽 GB/s | FLOP/B | 有效算力 GFLOP/s | 算力峰值比 | DRAM GB/s |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [cuda_b256](../../runs/check-09/cuda_b256.log) | 401.302 | 585.30 | 0.50 | 292.65 | 1.33% | 未采集 |
| [cuda_opt07](../../runs/check-09/cuda_opt07.log) | 390.136 | 602.05 | 0.50 | 301.02 | 1.37% | 未采集 |

本批六次诊断额度内选择基准与候选 06、07、09、10、19。其余规格未采集。NCU 权限受限，见 [check-08](../../runs/check-08/ncu.log)。有效指标按统一算法工作量折算。

[独立评审](review-01.md)。

## 6. 仓库执行器工程回放

候选[实验源码](../../experiments/experiment-optimize-07/)与发布基准未改动。以 [release.json](../../baseline/release.json) 核对基准，使用冻结包内参考和工作负载。工程验证见 [run-34](../../runs/run-34/result.json)、[run-35](../../runs/run-35/result.json) 和 [run-38](../../runs/run-38/result.json)。三次均通过正确性和实际入口验证，未达联合收益门槛。三档结果和波动见[交付报告第 2.2 节](../../reports/optimize/optimization-02.md#22-候选-07-工程回放)。该回放不替代正式独立复测，不改变原评审。

```bash
python -B -m agent experiment --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.json --experiment 07 --implementation cuda_opt07 --replay
```
