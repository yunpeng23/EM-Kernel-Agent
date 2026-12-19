# FDTD 三维 Yee 电场单步更新

**优化版已发布（cuda_opt20）。** [组合优化交付](reports/optimize/optimization-01.md)。 [发布基准](baseline/README.md) · [优化任务书](optimization-task.md)。提供 NumPy 与 CUDA 接口。输入整数时刻的电场和半步磁场，一次更新三个电场分量，返回独立输出。三轴周期，支持 float32 与 float64。

[任务书 v2](development-task.md) · [实验包](experiments/experiment-develop-01/) · [CUDA 核](experiments/experiment-develop-01/src/fdtd/yee_electric_field_update_3d.cu) · [CPU 参考和测试](experiments/experiment-develop-01/test/fdtd/test_yee_electric_field_update_3d.py) · [交付报告](reports/develop/development-01.md) · [独立评审](reports/develop/development-review-01.md)

## 在正式库中调用

在仓库根目录激活含 NumPy、CuPy 的 Python 环境，进入算子库目录运行以下示例。

```bash
cd frameworks/EM-Kernel-Lib
python - <<'PY'
import cupy as cp
import emkernels
e = cp.ones((3, 5, 7, 9), dtype=cp.float32)
h = cp.zeros_like(e)
epsilon = cp.full_like(e, 2)
sigma = cp.ones_like(e)
out = emkernels.fdtd.yee_electric_field_update_3d(
    e, h, epsilon, sigma, (1., 1., 1.), 1., backend="cuda")
cp.testing.assert_allclose(out, 0.6, rtol=3e-5, atol=3e-5)
print(out.shape, out.dtype)
PY
```
