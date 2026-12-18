# TE2D 的外部电磁代码调研

2026-12-17。目标为 RTX 4060 Ti、CuPy RawKernel、C 连续 complex64、257×383 与 512×512。来源为上游 FDTD 源码静态阅读。本项目采用频域周期五点差分，借鉴实现方法，方程与正确性依据仍为[本地契约](../OPERATORS.md)。未编译上游项目，未取得性能样本。以下均为待验证假设。

## Meep · 按条件选择计算路径

[step_generic.cpp 第 78–110 行](https://github.com/NanoComp/meep/blob/d577ae17f863c519e4600f674c1935738ecd2ebd/src/step_generic.cpp#L78-L110) 在进入更新循环前判断 PML、导电项和第二个差分输入是否存在。常见路径只执行必要的更新。这里观察到的是 C++ 循环组织方法，没有 CUDA 加速证据。

对 TE2D，若任务明确给出 $\omega=0$，材料质量项恒为零，可以在调用端选择纯 Laplacian 实现，省去两个材料数组的读取。对一般频率保留原路径。不能用近零阈值替代零，也不要每次扫描全网格判定材料类型。**当前默认 $\omega=0.8$ 不满足这一条件**，不得用零频特例替换正式规格。新增特例需另行确认。

## Meep · 预计算与失效

[structure.cpp 第 693–707 行](https://github.com/NanoComp/meep/blob/d577ae17f863c519e4600f674c1935738ecd2ebd/src/structure.cpp#L693-L707) 的 update_condinv 只在本地块且缓存失效时更新导电系数的倒数，按需分配及释放存储。[更新循环](https://github.com/NanoComp/meep/blob/d577ae17f863c519e4600f674c1935738ecd2ebd/src/step_generic.cpp#L87-L99) 再使用这些系数。

对固定频率和材料、反复更换输入场的 TE2D，可研究缓存 $m=i\omega\mu\sigma-\omega^2\mu\epsilon$。材料版本、频率、磁导率、精度、设备或布局变化均须重建；数组地址不足以识别原地修改。complex64 每点读取一个复数与读取两个 float32 同为 8 B，预计算不会自动减少这部分逻辑字节，还要额外存储系数。

分别测准备时间 $T_p$、原调用 $T_b$ 和缓存调用 $T_c$。仅当 $T_c<T_b$ 且重复次数 $N>T_p/(T_b-T_c)$ 才能抵消准备成本。加入更换材料与频率后的正确性检查。单次调用或没有可靠版本信息时使用原实现。

## gprMax · 明确无别名约束

[knl_fields_updates.py 第 20–33 行](https://github.com/gprMax/gprMax/blob/93d2c2ba558892c6637b15e786cf7894efc9c373/gprMax/cuda_opencl/knl_fields_updates.py#L20-L33) 在 CUDA 入口区分只读输入和可写场，使用 `__restrict__` 声明访问约束。编译器据此有机会复用加载值。保留更多值也可能增大寄存器压力。

本地 [te2d 核函数](../../frameworks/EM-Kernel-Lib/src/fdfd/scalar_transverse_electric_2d.cu) 输入已有 const，输出由 raw_candidate 单独分配。建议最先单独验证对独立输出增加无别名声明的价值。先核查所有真实调用方，禁止对可能重叠的写路径作此承诺。对照相同 block、输入和精度的原融合核，检查编译后加载、寄存器与溢出，再看 event 和 NCU 时间。若生成指令相同或无可靠收益，保留当前声明。

## gprMax · 固定布局下的索引与差分融合

[同文件第 72–110 行](https://github.com/gprMax/gprMax/blob/93d2c2ba558892c6637b15e786cf7894efc9c373/gprMax/cuda_opencl/knl_fields_updates.py#L72-L110) 用模板维度分解线性索引，末轴 z 变化最快，并在同一个 kernel 内用相邻场差值和材料系数更新多个分量。不能直接移植其分量边界到周期 TE2D。

本地已经融合差分和材料项、按 z 连续映射。可单独验证固定 nz 的编译特化是否减少运行时整数除法。对 383 与 512 两个行宽分别检查生成指令和尾块；以设备、源码、精度和特化行宽区分编译缓存。频繁换形状可能被 JIT 成本抵消，保留通用版本并分别报告首次和稳态耗时。

## gprMax · 材料 ID 查表

同一段代码按材料 ID 访问 updatecoeffsE。若实际介质由少量精确重复的材料组成，可比较逐点材料加载与材料 ID 加小型复数系数表。核查 ID 界限、频率更新、间接访问及预处理开销。当前随机连续材料不适合此策略，禁止量化材料来制造重复值。

## 验证顺序

先完成[开发验收](../../projects/fdfd/scalar_transverse_electric_2d/development-task.md)，再按[已拟定的优化范围](../../projects/fdfd/scalar_transverse_electric_2d/optimization-task.md)建立对照。以上新机制均需另行确认。每次只变一个因素，保留退化维度、周期边界、复数精度、独立 reference 与 Fourier 检查。[测量协议](../../docs/KERNEL_MEASUREMENT.md)中的普通配对与 NCU 诊断分别留证。相对原融合核的消融结果与相对 array_roll 的总收益分开记录。
