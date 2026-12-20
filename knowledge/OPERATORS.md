# 首批电磁算子契约

默认归一化测试参数、随机材料与周期边界用于可复现微基准；尚未接入实测 MT/RMT 数据、完整地球模型、源项、求解器或反演链。

## 复数 CSR SpMV（仅保留数学资料，未注册）

$$
y_i=\sum_{k=p_i}^{p_{i+1}-1}a_k x_{j_k}.
$$

complex64/complex128，连续 int64 索引与行指针。允许空行、未排序与重复列，重复贡献累加。输出独立。

## 二维标量 TE：fdfd.scalar_transverse_electric_2d

固定 $y$ 为不变方向，$u=E_y(x,z)$；采用 $e^{+i\omega t}$，空间恒定标量 $\mu$，标量各向同性电导率与介电常数。此处明确将 TE 定义为该极化。

$$
Au=-\Delta_hu+(i\omega\mu\sigma-\omega^2\mu\epsilon)u.
$$

关键表达：负离散 Laplacian 加复数材料质量项。两个轴周期边界，二阶中心差分，非等距轴 spacing，轴长可为 1 或 2。complex64/complex128；材料为对应实数精度。不支持变化 $\mu$、非均匀网格、PML、PEC 或三维各向异性。

Fourier 验证使用离散本征值，不能用连续 $k^2$：

$$
\lambda_h=4\sum_{q\in\{x,z\}}\frac{\sin^2(\pi m_q/N_q)}{h_q^2}.
$$

## 三维 Yee 电场单步更新（已发布）

确认的单步契约见 [fdtd.yee_electric_field_update_3d 开发任务书](../projects/fdtd/yee_electric_field_update_3d/development-task.md)。[开发报告](../projects/fdtd/yee_electric_field_update_3d/reports/develop/development-01.md)记录实验包的注册、数值与调用验证。首版 b7969c3 已归档，当前发布版 4dc29da 默认 cuda_opt20。

## 共用验证

双精度 `rtol=atol=2e-12`，单精度 `3e-5`；独立循环、Fourier/常量、退化维度、不规则尾块；输出 shape/dtype/有限性/独立性与输入不变性。容差适用于内置受限规模；极长行、高动态范围、强相消和真实地球材料须另定误差预算，不能借放宽容差掩盖错误。

## 三维 Yee 磁场单步更新（已发布）

契约见 [开发任务书](../projects/fdtd/yee_magnetic_field_update_3d/development-task.md)，发布提交与源码见 [当前基准](../projects/fdtd/yee_magnetic_field_update_3d/baseline/README.md)。
