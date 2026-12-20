# 44 · 相邻 x 平面成对更新

父版为 [32](../candidate-32/README.md)。将 [change.patch](change.patch) 应用于父版根目录的干净副本，已检验补丁与[实验源码](../../experiments/experiment-optimize-44/)逐文件一致。显式选择 cuda_pair，保留 cuda_b256 和 cuda_fused。

[实验结果](experiment-01.md) · [评审](review-01.md) · [核函数](../../experiments/experiment-optimize-44/src/fdtd/yee_magnetic_field_update_3d_pair.cu)
