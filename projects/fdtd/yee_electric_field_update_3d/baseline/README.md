# 三维 Yee 电场更新发布基准

2026-12-20 用户授权自由组合后选择最优合格版本发布。远端 EM-Kernel-Lib main 提交 [4dc29da](https://github.com/yunpeng23/EM-Kernel-Lib/commit/4dc29dada666e1e8e1295a8664d0aca1c1c28024)，完整提交 `4dc29dada666e1e8e1295a8664d0aca1c1c28024`。[发布清单](release.json)与[源码快照](source/)已逐文件核对发布 Git 对象及 run-39/40 实测清单，33 文件一致。隔离加载成功。

默认 CUDA 实现 `cuda_opt20` 为 32×4 线程块的三维坐标三分量融合。调用接口维持 `emkernels.fdtd.yee_electric_field_update_3d(e,h,epsilon,sigma,spacing,dt,backend="cuda")`。原实现 `cuda_b256` 可显式调用，NumPy 默认 `numpy_roll`。超 grid.y/z 限制走线性融合。支持 FP32/64、周期边界、独立输出与当前 stream。

[优化交付](../reports/optimize/optimization-01.md) · [获选方案](../candidates/candidate-01+02-r02/README.md) · [独立评审](../candidates/candidate-01+02-r02/review-01.md) · [初测 run-39](../runs/run-39/result.json) · [复测 run-40](../runs/run-40/result.json) · [正式库测试](../runs/check-07/library.log) · [公共回归](../runs/check-07/regression.log) · [隔离安装](../runs/check-07/install.log) · [超 grid 限制回退测试](../runs/check-07/fallback.log)。

历史基准 [b7969c3](history/b7969c3/README.md) 的源码及发布清单完整保留。在此前 run 中记录的 baseline/source 路径对应历史快照，以文件哈希和提交恢复。下轮优化从本次发布基准开始。
