# 候选 32 · 代码与交付评审

## 1. 评审对象与结论

[候选 32](experiment-01.md)通过，已采纳。[父版 05](../candidate-05/README.md)融合三个分量，本次[补丁](change.patch)只改块大小。以实验目录、实现名和源码清单共同识别版本。

## 2. 机制、正确性与报告检查

- [融合核](../../baseline/source/src/fdtd/yee_magnetic_field_update_3d_fused.cu)每线程写 q、q+N、q+2N，尾部先判断 q < N。偏移和乘积使用 long long，轴长为 1 时回绕减零。保持前向旋度符号、运算顺序与分量磁导率。
- [绑定](../../baseline/source/ops/fdtd/yee_magnetic_field_update_3d.py)对 cuda_fused 启动 N 点，对 cuda_b256 启动 3N 点。独立分配输出，无额外同步或 CPU 回退。[补验](../../runs/check-11/final.log)覆盖两条路径。

## 3. 性能证据评审

[初测](../../runs/run-36/result.json)和[复测](../../runs/run-40/result.json)实验源码身份一致，几何平均为 1.187× 和 1.219×，三档均未退化，满足 1.04× 和 3% 要求。64³ 复测相对 IQR 达 25.1%，不保证逐次提速。[与 05 配对](../../runs/run-41/result.json)为 1.002×，95% 区间 0.930–1.086，无法单独确认块大小收益。

## 4. 发现与处理

实验默认仍为 cuda_b256。发布时同步修改注册和调用默认值，并对正式树[核对默认入口与显式选择](../../runs/check-13/release.json)。[交付报告](../../reports/optimize/optimization-01.md)区分实验性能和发布回归。

## 5. 未覆盖范围与后续

未逐一重跑全部设备错误分支，未取得 NCU 硬件计数。其他设备和 FP64 的性能需单独验证。

## 人工审核与采纳

用户审阅后要求追加 44，其小档退化超限。2026-12-20 用户授权发布，已采纳 32 并建立[新基准](../../baseline/README.md)。
