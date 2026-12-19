# 周期二维标量横电算子的优化经验

2026-12-19，RTX 4060 Ti，Python 3.10.12，CuPy 13.6.0。适用于 C 连续 complex64 场、float32 材料、独立输出和双轴周期五点模板。证据为[第一批](../../projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-01.md)和[第二批](../../projects/fdfd/scalar_transverse_electric_2d/reports/optimize/optimization-02.md)共 20 个候选。当前配置下没有通过联合验收的替代实现，保留[发布基准](../../projects/fdfd/scalar_transverse_electric_2d/baseline/source/) `f5b75c1/cuda_b256`。不外推至其他 GPU、精度或求解器。

**证据等级**　20 个候选在本轮联合验收中实测未达标。显存带宽饱和属于待验证假设。

## 下一次遇到同类算子时

| 决策 | 本次观察 | 建议 |
| --- | --- | --- |
| 是否优先做共享内存分块 | 五点模板每点逻辑访问 56 B。若邻点完全复用且每份数组经过显存一次，读场和两份材料、写输出合计 24 B。512² 按后一模型折算已超过理论峰值 | 先区分缓存复用和显存流量。用同读写比例的微基准校准，再检查分块能否减少实际读写，计入 halo 和同步成本 |
| 是否全规格启用向量化 | [07 成对处理复数](../../projects/fdfd/scalar_transverse_electric_2d/runs/run-12/result.json)正确性通过，4096² 初测改善，512² 退化，综合区间跨过无变化点 | 分规格检查，不能只看最大网格。若尝试按尺寸分派，保留标量回退，验证对齐、奇数尾部和周期边界，重新测完整入口 |
| 是否采纳线程块重排 | 19 正确性通过，[初测](../../projects/fdfd/scalar_transverse_electric_2d/runs/run-24/result.json)综合点估计达到目标，但区间覆盖退化，[独立复测](../../projects/fdfd/scalar_transverse_electric_2d/runs/run-26/result.json)接近持平 | 独立复测并检查每档退化。不能从一次点估计推断缓存命中率改善 |
| 如何判断分块改动的贡献 | [08 的父版对照](../../projects/fdfd/scalar_transverse_electric_2d/candidates/candidate-08/experiment-02.md)与发布基准对照回答不同问题 | 用直接父版隔离本次改动，用固定发布版判断是否值得替换。不要把组合变化归功于单个机制 |

## 证据边界

[任务书](../../projects/fdfd/scalar_transverse_electric_2d/optimization-task.md)规定每版预热 5 次，随机配对 9 轮，每轮每版 10 次。用包含输出分配的整算子 CUDA event 验收，同步 host 单列。独立 CUPTI 核时间用于诊断。各规格时间、区间和源码身份见上方实验记录及第二批报告第 2.1 节。

[瓶颈分析](../../projects/fdfd/scalar_transverse_electric_2d/analysis/optimization-analysis-01.md)支持优先调查 2048² 和 4096² 的显存带宽。缺少实际 DRAM 计数和同机持续带宽校准，硬件饱和程度未知。512² 需单独检查缓存和提交间隙。若接口、负载与证据均未变化，降低重复搜索同类参数的优先级。
