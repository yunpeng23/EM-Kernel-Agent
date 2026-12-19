# 三维 Yee 电场更新发布基准

2026-12-19 经人工采纳后发布到 [EM-Kernel-Lib main](https://github.com/yunpeng23/EM-Kernel-Lib/commit/b7969c3e81b6e99097c6f7e39e8668603996d76f)。远端提交为 `b7969c3e81b6e99097c6f7e39e8668603996d76f`。[清单](release.json)与[源码](source/)冻结本轮基准。包共享注册和验证依赖，保留两类算子，排除仓库 README 与 .gitignore。31 个文件与[开发实测清单](../../../runs/run-01/result.json)及 Git 对象逐一匹配，agent.baseline.verify 和隔离加载通过。

调用 `emkernels.fdtd.yee_electric_field_update_3d(e,h,epsilon,sigma,spacing,dt,backend="cuda",implementation="cuda_b256")`。NumPy 对照实现 ID 为 `numpy_roll`，独立参考见[测试](source/test/fdtd/test_yee_electric_field_update_3d.py)。仅限三轴周期、同精度实数 SoA 的电场单步更新，见[契约](../../../development-task.md)。

[交付](../../../reports/develop/development-01.md) · [评审](../../../reports/develop/development-review-01.md) · [正式库测试 7 项](../../../runs/check-04/cuda.log) · [隔离安装测试 7 项](../../../runs/check-04/install.log) · [公共回归 31 项](../../../runs/check-04/cuda-regression.log)。均显式启用 CUDA 并通过。原始证据保存在本机。
