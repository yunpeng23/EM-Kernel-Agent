# 优化交付汇总 · optimization-01

## 1. 任务与状态

任务书 v3，根基准 f5b75c1 · cuda_b256。RTX 4060 Ti，三档 complex64。六轮配对结束，七个不同变体，另对共享内存做一次父版本对照。五个方向均未达到冻结基准验收门槛，保留原基准。

## 2. 全部候选与证据

| 方向 | 主要改动 | 实验 | 实际记录 | 结论 |
| --- | --- | --- | --- | --- |
| candidate-01 | **线程块大小**。同一融合核测试每块 64、128、512 线程，对照 256 线程 | [实验报告](../../candidates/candidate-01/experiment-01.md) / [评审](../../candidates/candidate-01/review-01.md) | [run-05](../../runs/run-05/result.json) | 无可信收益 |
| candidate-02 | **二维线程索引**。用 32×8 二维线程块直接定位行列，减少线性索引商余 | [实验报告](../../candidates/candidate-02/experiment-01.md) / [评审](../../candidates/candidate-02/review-01.md) | [run-06](../../runs/run-06/result.json) | 无可信收益 |
| candidate-03 | **输出无别名声明**。为独立输出指针增加 __restrict__，辅助编译器优化 | [实验报告](../../candidates/candidate-03/experiment-01.md) / [评审](../../candidates/candidate-03/review-01.md) | [run-07](../../runs/run-07/result.json) | 无可信收益 |
| candidate-04 | **网格系数预计算**。调用前计算间距倒数平方，用乘法替换核内除法 | [实验报告](../../candidates/candidate-04/experiment-01.md) / [评审](../../candidates/candidate-04/review-01.md) | [run-08](../../runs/run-08/result.json) | 无可信收益 |
| candidate-05 | **共享内存分块**。基于二维映射协作加载中心与 halo，块内复用邻点 | [实验报告](../../candidates/candidate-05/experiment-01.md) / [评审](../../candidates/candidate-05/review-01.md) | [run-09](../../runs/run-09/result.json) | 无可信收益 |

[共享内存父版本对照](../../candidates/candidate-05/experiment-02.md) 使用 [run-10](../../runs/run-10/result.json)。其根基准仍为 f5b75c1。

## 3. 性能测试汇总

| 候选 | 512² 配对加速比 | 2048² | 4096² | 几何平均 | 95% 区间 |
| --- | ---: | ---: | ---: | ---: | --- |
| cuda_b64 | 0.992 | 1.006 | 0.990 | 0.996 | 0.888–1.038 |
| cuda_b128 | 1.028 | 1.007 | 0.969 | 1.001 | 0.963–1.025 |
| cuda_b512 | 1.000 | 0.987 | 0.989 | 0.992 | 0.970–1.010 |
| cuda_opt02 | 0.732 | 1.001 | 1.033 | 0.911 | 0.834–1.023 |
| cuda_opt03 | 0.929 | 0.782 | 0.934 | 0.879 | 0.737–1.030 |
| cuda_opt04 | 0.739 | 0.992 | 1.106 | 0.932 | 0.750–1.088 |
| cuda_opt05 | 0.761 | 0.987 | 0.920 | 0.884 | 0.808–1.052 |
| cuda_opt05（父版对照） | 0.943 | 1.019 | 1.219 | 1.054 | 0.852–1.100 |

核时间及有效性能见各候选报告及 [check-06](../../runs/check-06/)。独立诊断只选中档，NCU 权限受限。

## 4. 预算与停止

六轮执行器合计 319.40 秒，承接基准测量 51.87 秒。按工作区实际时间约 20 分钟以内含准备与整理，分析阶段此前的完整累计壁钟未精确记账。六次诊断和六轮配对均已用完。

## 5. 验证与评审

[回归 22 项通过、1 项跳过](../../runs/check-07/regression.log)，[审计](../../runs/check-07/audit.json)。各候选固定、解析、真实负载和非方形检查通过。
共用调用封装与发布版本存在分支差异，予以保留并明确短负载比较局限。未采纳、发布或更新冻结基准。
