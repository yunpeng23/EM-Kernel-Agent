# 首批电磁算子契约

默认归一化测试参数、随机材料与周期边界用于可复现微基准；尚未接入实测 MT/RMT 数据、完整地球模型、源项、求解器或反演链。

## 复数 CSR SpMV：csr_spmv

$$
y_i=\sum_{k=p_i}^{p_{i+1}-1}a_k x_{j_k}.
$$

complex64/complex128，连续 int64 索引与行指针。允许空行、未排序与重复列，重复贡献累加。输出独立。CLI 目前仅接受受约束生成的工作负载，不导入任意矩阵文件。适用于已装配电磁 FEM/FDFD 系统的矩阵应用阶段，未实现 FEM 装配。CPU 基线逐行归约；CUDA 基线为 CuPy 稀疏库，矩阵 warmup 时构造复用。

格式依据：[SciPy CSR 官方定义](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html)。当前实际验证调用独立循环 reference，未运行 SciPy。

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

## 三维 Yee 电场更新：yee_e

E 分量位于电场边，H 位于磁场面；数组均为 `(3,nx,ny,nz)` 的周期表示。例如 $E_x(i+\tfrac12,j,k)$ 使用 $H_z$ 沿 $y$ 与 $H_y$ 沿 $z$ 的向后差分，其余循环置换。材料系数分别采样于各电场分量位置，不隐式平均。

$$
\mathbf E^{n+1}=c_a\mathbf E^n+c_b(\nabla_h\times\mathbf H^{n+1/2}),\quad
c_a=\frac{\epsilon-\sigma\Delta t/2}{\epsilon+\sigma\Delta t/2},\quad
c_b=\frac{\Delta t}{\epsilon+\sigma\Delta t/2}.
$$

float32/float64，正介电系数、非负电导率和正时间步长。一次只更新 E，时间增量为完整 $\Delta t$，H 已在交错时刻。未更新 H，无源项、PML 或色散；单步检查不证明长时间稳定性或 CFL 条件。

空间排列依据：[Meep Yee 网格](https://meep.readthedocs.io/en/latest/Yee_Lattice/)。本项目独立实现，未调用 Meep。解析检查包括恒定 H 的损耗衰减与向后差分 Fourier 符号 $(1-e^{-ikh})/h$。

## 共用验证

双精度 `rtol=atol=2e-12`，单精度 `3e-5`；独立循环、Fourier/常量、退化维度、不规则尾块、CSR 空行/重复列；输出 shape/dtype/有限性/独立性与输入不变性。容差适用于内置受限规模；极长行、高动态范围、强相消和真实地球材料须另定误差预算，不能借放宽容差掩盖错误。
