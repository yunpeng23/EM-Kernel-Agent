# 二维标量横电算子开发评审 · 首次交付

## 1. 评审对象与结论

**所列开发范围通过，未发现阻塞正确性或实际调用的问题。** 大网格计时波动与归档可复现性有两项限制，见第 3 节。本次为同一编码助手的独立检查阶段。

| 项目 | 内容 |
| --- | --- |
| 任务与报告 | [任务书 v3](../../development-task.md)、[开发交付报告](development-01.md) |
| 评审对象 | [experiment-develop-01](../../experiments/experiment-develop-01/)，交付实现 cuda_b256 |
| 当前身份 | [run-03](../../runs/run-03/result.json) 组合 SHA-256 为 `8d838a5c702e63b93ea8ccb6dcc313948db4bedbbbe15b8251ae69c576e15545`。已核对实验与正式框架的共用源码字节 |
| 历史评审 | 原组合身份 `e7d3dc2e217b36c0005c1ac7b730d0ee6ef6755c705db8e368411c91a4d0e412` 仅覆盖当时的数值和源码入口。此次复核新增单版本测量路径、三档负载、wheel 及报告 |
| 验证环境 | [WSL、RTX 4060 Ti、CUDA 与 Python 环境](../../runs/check-04/doctor.json)。临时构建后从解压的 wheel 独立导入 |

## 2. 契约、实现与报告检查

| 检查项 | 证据与发现 | 状态 |
| --- | --- | --- |
| 方程与周期边界 | [CUDA 源码](../../experiments/experiment-develop-01/src/fdfd/scalar_transverse_electric_2d.cu) 对应负离散 Laplacian 和正时间因子下的复材料项。两轴独立取模，长度为 1 或 2 时仍计两侧贡献。线性索引使用 64 位整数，尾线程提前返回 | 静态核对通过 |
| 输入输出与注册 | [调用层](../../experiments/experiment-develop-01/ops/fdfd/scalar_transverse_electric_2d.py) 检查当前设备、连续布局、形状与材料精度，独立分配输出。[注册](../../experiments/experiment-develop-01/registry/fdfd/scalar_transverse_electric_2d.py) 默认选择 cuda_b256。材料物理取值仍由调用方保证 | 所测范围通过 |
| 独立参考与解析检查 | [逐点循环](../../experiments/experiment-develop-01/test/fdfd/test_scalar_transverse_electric_2d.py) 与 [Fourier 检查](../../experiments/experiment-develop-01/test/validation.py) 使用不同计算路径。保持原容差，检查别名、输入指纹和有限性 | 通过 |
| 构建与真实入口 | [源码](../../runs/check-04/source.json) 和 [wheel](../../runs/check-04/wheel.json) 各通过六种实现的 66 项数值检查，另核对双精度与单精度默认调用。[回归日志](../../runs/check-04/commands.log) 含 25 项测试与 wheel 哈希。打包的 Python、CUDA 和头文件逐项比对通过 | 原 wheel 覆盖缺口已关闭 |
| 单版本计时 | [执行器](../../../../../agent/workflow.py) 的 benchmark 分支逐规格检查后只计时交付实现。核对三档各 9 轮普通样本及 31 次有效 CUPTI 启动。独立检查计时窗口、单位、分位数与有效工作量口径 | 通过，波动见下 |
| 报告完整性 | [开发报告](development-01.md) 已包含接口、来源、输入输出、实测范围、两张性能表和发布状态。原简版缺项已补齐 | 通过 |

## 3. 发现与处理

| 级别 | 位置、问题与影响 | 证据 | 状态与后续 |
| --- | --- | --- | --- |
| 非阻塞 | 大网格核时间上四分位接近中位数两倍。设备独占性未知，单轮不能支持稳定吞吐结论 | [三档统计](../../runs/run-03/summary.json)、[大网格活动记录](../../runs/run-03/cupti-01/case2.log) | 已保留慢样本。若进入优化，在同等负载下重新配对采集，避免直接沿用本轮中位数 |
| 非阻塞 | 临时运行原编号为 run-01，项目归档为 run-03。仅读原始 JSON 的编号可能误关联历史运行。CUPTI 采集辅助程序位于临时目录，跨机器复测需要重建采集环境 | [原编号和文件哈希](../../runs/run-03/archive.json)、[采集工具身份](../../runs/run-03/cupti-01/environment.txt) | 原件未改，归档按项目相对路径及源码清单定位。迁移前核对依赖与采集工具 |

## 4. 未覆盖范围与后续

本次未覆盖外部求解器、长期物理精度、NCU 硬件计数器及 GPU 独占条件下的持续吞吐。逻辑访存量不能证明实际 DRAM 带宽或缓存命中率。原始记录仅在本机 [runs](../../runs/) 中，默认不随 Git 同步。

## 人工审核与采纳

2026-12-19 用户确认 v3 并授权开发，随后要求归档和评审。用户已审阅代码并明确授权发布本次开发版本。发布记录见[开发报告第 7 节](development-01.md#7-集成与发布记录)。后续优化须单独确认。
