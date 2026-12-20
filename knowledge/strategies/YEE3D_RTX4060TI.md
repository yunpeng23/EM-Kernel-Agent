# 三维 Yee 更新的分量融合与索引优化

2026-12-19，RTX 4060 Ti（AD106，WSL），CuPy 13.6、CUDA runtime 12090，FP32 SoA 周期单步电场更新。基准 b7969c3e81b6e99097c6f7e39e8668603996d76f。

## 实测未达标及可复用观察

每边独立线程存在长整数余数路径。直接消除索引（显式坐标、二次幂掩码、32 位余数）未确认整算子联合收益。每格点融合三分量，中心 H 从六次源码访问减至三次，保持独立输出与原方程；同档独立 CUPTI 核中位时间分别为 12.969、464.109、3423.730 µs，基准为 21.464、578.738、4487.181 µs。每档 31 次活动，零丢失。整算子配对初测置信区间跨 1，证据等级为实测未达标。沿 x 寄存器推进相对融合父版没有稳定增量。

## 适用条件与反例

实际 64³ 工作集 15 MiB，可驻留 32 MiB L2，128³ 和 256³ 超 L2。单分量 64 MiB 的大档有跨分量重读风险。流量模型与有效带宽均不能替代实际 DRAM 字节。缺 NCU 计数器及独占环境，融合收益待独立配对复验。warp shuffle 增加中心读/控制成本，中大档退化。材料 LUT 或原位写回须新的接口契约。

[分析及原始证据索引](../../projects/fdtd/yee_electric_field_update_3d/analysis/optimization-analysis-01.md) · [交付](../../projects/fdtd/yee_electric_field_update_3d/reports/optimize/optimization-01.md) · [融合源码及补丁](../../projects/fdtd/yee_electric_field_update_3d/candidates/candidate-02/README.md)。

## 2026-12-20 组合复验与发布（实测有效）

冻结 b7969c3，组合显式坐标＋三分量融合，32×4 block，21×30 随机 event 配对，FP32 64³/128³/256³。在初测 run-39 及复测 run-40 均通过原联合验收，几何平均配对收益分别为 1.175×、1.149×，每档退化限制通过。原始样本和噪声见[交付报告](../../projects/fdtd/yee_electric_field_update_3d/reports/optimize/optimization-01.md)。正式发布 4dc29dada666e1e8e1295a8664d0aca1c1c28024，默认 cuda_opt20。超 grid 上限走线性融合，CPU 参考与 FP64 on GPU 测试通过。其他硬件和完整求解器未验证。

## 磁场更新 · 2026-12-20 · 独立复测通过，已发布 cc997dd

RTX 4060 Ti，WSL2、CuPy 13.6、CUDA runtime 12090，FP32 SoA，周期前向旋度。冻结发布版 3e13068 的 cuda_b256 与[候选 32](../../projects/fdtd/yee_magnetic_field_update_3d/candidates/candidate-32/README.md) 同输入 Event 配对 21×30。融合三个分量复用中心 E，源码访问从 84 降至 72 B/点，保留独立输出。初测 1.187×，复测 1.219×（95% 区间 1.152–1.262）。64³、128³、256³ 复测分别为 1.044×、1.389×、1.249×。小档实验相对 IQR 25%，另一个融合版 05 再测曾退化 3.68%。优先尝试复用，块大小需重新选择，不能断定 384 比 256 稳定更快。独立参考与附加 FP64 小网格检查通过；缺 NCU 计数，未证明硬件饱和。异常时保留发布版。详见[配对、反证与原始样本入口](../../projects/fdtd/yee_magnetic_field_update_3d/reports/optimize/optimization-01.md)。
