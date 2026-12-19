# FDTD 三维 Yee 电场单步更新开发任务书

## 0. 任务信息与确认状态

v2 · 2026-12-19 · **已确认**。项目 `projects/fdtd/yee_electric_field_update_3d/`，类型 standalone，拟接入 EM-Kernel-Lib。工作线为 `experiments/experiment-develop-01/`。无关联优化任务。

**用户已决定**选用此算子、新建项目与任务书、去除旧版。用户确认第 10 节各项，开发总预算改为 20 分钟，其余建议按本版执行。

## 1. 用户需求与开发目标

全新开发 `fdtd.yee_electric_field_update_3d`。用于三维时域推进中磁场半步已知后的电场更新。一次调用更新三个电场分量，验证独立 Python 接口、注册入口和 GPU 实际调用。分类为 fdtd，计算机制为交错网格旋度与局部材料更新。

不接入完整求解器，不做磁场推进、源、PML、色散、非均匀网格、材料插值、原位更新、优化搜索或发布。不引入其他算子或兼容别名。

## 2. 数学物理模型

SI 制。约定右手坐标系和正向时间推进，无外加电流。以绝对介电常数 $\varepsilon$ 和电导率 $\sigma$ 表示空间可变的线性各向同性介质。电导项采用时间中心平均。

$$
\varepsilon\frac{E_c^{n+1}-E_c^n}{\Delta t}
+\sigma\frac{E_c^{n+1}+E_c^n}{2}
=(\nabla_h\times H^{n+1/2})_c.
$$

均匀正交网格允许 $\Delta x,\Delta y,\Delta z$ 各异。相对整数格点，$E_x,E_y,E_z$ 分别偏移 $(1/2,0,0),(0,1/2,0),(0,0,1/2)$，$H_x,H_y,H_z$ 分别偏移 $(0,1/2,1/2),(1/2,0,1/2),(1/2,1/2,0)$。材料在对应电场边上给定。三轴周期，无重复端点或 ghost 层。

令 $D_a^-f(q)=[f(q)-f(q-\hat a)]/\Delta a$，下标按相应轴长取模。长度为 1 时该方向差分为零。旋度与更新为

$$
C=(D_y^-H_z-D_z^-H_y,\ D_z^-H_x-D_x^-H_z,\ D_x^-H_y-D_y^-H_x),
\quad L_c=\sigma_c\Delta t/2,
\quad E_c^{n+1}=\frac{(\varepsilon_c-L_c)E_c^n+\Delta t C_c}{\varepsilon_c+L_c}.
$$

各输出只读旧场，无跨点归约。GPU 按输入精度计算，允许正常 FMA 舍入，禁用 fast math。示例取常量 H、各分量 E 为 1 V/m、介电常数 2 F/m、电导率 1 S/m、时间步 1 s，输出均为 0.6 V/m。此例只验证单步损耗。

## 3. 输入输出与接口契约

拟定入口 `emkernels.fdtd.yee_electric_field_update_3d(e, h, epsilon, sigma, spacing, dt, *, backend=None, implementation="default")`。无现成同名公开接口。注册入口拟为 `emkernels.get_operator("fdtd.yee_electric_field_update_3d", "cuda")` 返回的函数。

| 参数 | 形状与单位 | 类型、布局和限制 |
| --- | --- | --- |
| e、h | 均为 (3,nx,ny,nz)，V/m、A/m | 同精度 float32 或 float64，分量顺序 x、y、z |
| epsilon、sigma | 同形，F/m、S/m | 与场同精度，前者严格正，后者非负。禁止隐式广播 |
| spacing、dt | (dx,dy,dz) 单位 m，dt 单位 s | 主机实数，有限、严格正且转换到目标精度后有效 |
| 返回 e_next | 同形，V/m | 同精度、同设备、独立分配，四个输入只读 |

数组为 C 连续 SoA，z 最快，标准元素步长为 (nx·ny·nz, ny·nz, nz, 1)。同后端 NumPy 或当前 CUDA 设备的 CuPy 数组。自动选择按输入类型，显式 CUDA 不允许回退。使用当前 stream，正常调用不隐式同步，主机检查前同步。支持非整块尾部、单点轴、自然对齐，无额外向量对齐要求。用 64 位计算偏移并检查范围。

空轴、形状不符、非连续、设备不一致、错误步长或非法实现 ID 拒绝，类型不符报 TypeError，其余契约错误报 ValueError。数组有限、材料合法和中间量可表示作为调用前提，验证入口在计时外检查，公共 GPU 热路径不逐次扫描全场。有效测试输入产生 NaN、Inf 或溢出即失败。无长期稳定性或 CFL 保证。

## 4. 已有实现与参考资料

核对 [EM-Kernel-Lib 33b655c](https://github.com/yunpeng23/EM-Kernel-Lib/tree/33b655c4eb9222969b17281049d17ebf05863ef4) 仅提供二维 FDFD 算子，复用目录、注册与验证设施。新算子按第 2 节独立实现。外部仅静态调研 [gprMax 固定版本](https://github.com/gprMax/gprMax/tree/93d2c2ba558892c6637b15e786cf7894efc9c373/gprMax)，路径相对其 gprMax/，未复制、编译或运行。

| 层次 | 上游源码与入口 | 用途与限制 |
| --- | --- | --- |
| 调用 | solvers.py 中 update_electric_a | 核对电场阶段位置，完整循环不接入 |
| 绑定 | updates/cuda_updates.py 中 knl_fields_updates.update_electric | 核对参数组织，材料 ID 和分立场数组不适用于本接口 |
| kernel | cuda_opencl/knl_fields_updates.py 中 update_electric | 参考分量方向，不沿用上游边界与原位写入 |
| CPU 对照 | updates/cpu_updates.py 中 update_electric_a | 了解调用关系，不作为数值真值。独立参考与新算子测试同文件 |

按上表顺序记录所读文件 SHA-256。版本可在本地 frameworks/gprMax 检出核对，不需要建立项目参考副本。

```text
0759a22cadcdd89fe83abb7e5828d725f276e28660083042476dcc8c3ecffb22
31800c321aaf858b0170606ca178d18cc329fc0eea3f100c4450d2799c88e4d6
f109dd1f58314820a1ded5bf95b6ce8a97cf628015ed77d9b260ebc390fd3fd6
2ba1c5acde2e483daf9ad14f999511603a6efd60b4ff70231b1b23de53d0eb32
```

## 5. 目标硬件与软件环境

目标为本机 WSL Ubuntu 22.04、RTX 4060 Ti 8 GB，历史逻辑设备 0、BDF 0000:01:00.0。外部 venv 为 `~/envs/em-kernel/bin/python`，Python 3.10，NumPy 2.2.6，CuPy 13.6.0。建议固定第 4 节 main 提交作为开发起点。启动时复核工作树、导入位置、包版本、驱动、CUDA runtime、NVRTC、GPU 映射、可用显存及 stream。历史 NCU 缺计数器权限，本项目未测。

## 6. 开发方案与修改范围

确认后在实验框架副本实现，每线程一个分量采样点，一次核启动覆盖三个分量。建议默认 CUDA 实现 ID 为 `cuda_b256`，另提供 NumPy 调用。以下 N 代表 `yee_electric_field_update_3d`，路径相对算子库。

| 层次 | 文件 | 职责与参考 |
| --- | --- | --- |
| 调用 | ops/fdtd/N.py | 输入检查、RawKernel 缓存和启动，沿用 FDFD 调用规范 |
| 注册 | registry/fdtd/N.py | 声明后端、默认实现、参数，沿用现有注册协议 |
| CUDA | src/fdtd/N.cu、按需 include/fdtd/N.cuh | 按第 2 节实现周期索引和三分量更新 |
| 验证 | test/fdtd/test_N.py、test/validation.py | 同文件 cpu_reference、解析验证及公共检查接入 |
| 性能 | benchmark/fdtd/bench_N.py、workloads.py | 独立 bench、三维尺寸、输入和任务校验 |

同步实验包的分类导出、根 __init__.py、emkernels.py、pyproject.toml 和必要的注册路径解析。当前 workloads.py 为二维复数约束，需要按算子隔离规则。主项目 tests/test_operators.py 有单算子清单断言及二维复数输入，拟同步扩展并保留 FDFD 覆盖。必要时更新框架配置与通用加载入口，禁止在 agent/ 写算子逻辑。正式库合入、发布和建立基准另行授权。

## 7. 正确性验证方案

CPU 参考用独立 NumPy 切片显式列出三个旋度分量，逐分量或分块计算，float64 中间量，最终转目标精度。小网格另用逐点模索引和手算核对。禁止与 GPU 共用差分函数。验证源安装与安装包导入、注册调用、公共入口、当前非默认 stream、输入不变性及输出无别名。

- 两种精度覆盖 1×1×1、1×2×3、3×1×5、5×7×1、17×19×23，另测跨周期单点脉冲、非等距、均匀及变化材料、零电导和强损耗。
- 恒定 H 验证损耗衰减，无损且恒定 H 时 E 保持不变。单分量正弦和余弦模式用向后差分符号 $(1-e^{-ik_a\Delta a})/\Delta a$ 分别检查三轴、旋度符号与周期边界。
- 验证非法参数、混合精度、设备及布局错误。全部实际 bench 规格先逐元素对照 CPU 参考。采用受控输入，float32 的 rtol、atol 均为 3e-5，float64 均为 2e-12。记录最大误差、失败位置和非有限值。失败先修复，不调整可信参考或放宽容差。
- 执行命令在确认后按实际实验路径记录，核对 CUDA 编译、测试及真实加载源码哈希。公共入口变动须回归已有 FDFD。

## 8. 验收与交付条件

首版以正确、可调用、目标 GPU 实测为验收依据，不要求加速。建议默认 float32 三档为 64³、128³、256³，种子依次为 20261219、20261220、20261221。使用确定性随机 E、H 取值 [-1,1]，epsilon 取 [1,4]，sigma 取 [0,0.5]，spacing 取 (0.7,1.1,0.9)，dt 取 0.04，按第 2 节单位理解。合成输入只验算子。

仅测交付的 cuda_b256。预热 5 次、9 轮、每批 10 次。设备驻留，计入输出分配和调用，排除上传、首次 JIT、参考及检查。按规格分别记录 CUDA event 与同步 host 中位数及波动。CUPTI 另行预热后记录 31 次目标核活动，NCU 可选。按直接公式每分量 4 次 H 读、E 与两种材料各读一次、一次写回，float32 每网格点逻辑 96 B。按每分量 5 次旋度运算、2 次损耗运算、6 次系数及更新运算计每网格点 39 FLOP，除法计一次，FMA 计两次。记录有效带宽、计算强度、有效算力及峰值占比。未取得硬件计数时不推断实际 DRAM 利用率。无配对、排名或推荐。

实际源码留在实验目录，检查与测量按项目分别递增保存于 runs/check-XX 和 runs/run-XX。交付 reports/develop/development-01.md 和独立 development-review-01.md，附环境、源码身份、真实调用、测试、绝对性能和未验证项。无授权不自动合入或推送实现。

## 9. 预算与停止条件

总壁钟 20 分钟，含准备、编译、验证、采样和整理。单次运行最多 600 秒，一个交付实现、零优化候选，最多 3 轮实现修正与验证、1 次完整计时及 1 次环境补验，CUPTI 每档一次、NCU 最多一次，额外费用 0。各阶段及批次间核算剩余时间，原生调用不可抢占。完成、预算耗尽、环境阻塞或人工停止时记录状态。正确性失败暂停计时，显存不足不静默缩小验收规模。

## 10. 风险、假设与待确认项（已确认）

1. 是否接受 SI 单位、三轴周期、均匀交错网格和预先采样到电场边的绝对材料参数？中心材料需要额外插值，首版不包含。
2. 是否接受第 3 节签名、SoA 同形数组、独立输出和数组值域由调用方保证？原位或自动扫描将改变计时及状态契约。
3. 是否接受第 6–8 节接入范围、双精度覆盖及 float32 三档测量？256³ 的四个输入加一个输出约占 960 MiB，需额外预留参考、暂存和内存池空间。
4. 是否接受第 9 节预算和诊断缺项规则？若 NCU 仍受限，仅报告实测时间、可计算指标及缺口。

## 11. 人工审查与确认记录

| 版本 / 日期 | 审查意见与修订 | 实际确认时间、范围及依据 | 状态 |
| --- | --- | --- | --- |
| v1 / 2026-12-19 | 用户选定新算子并要求新建项目，去除旧版 | 仅建项与任务书，尚未授权开发 | 等待确认 |
| v2 / 2026-12-19 | 总预算由 120 分钟降至 20 分钟，其他建议不变 | 2026-12-19 用户明确要求“开发预算降到20分钟，其他按照你的建议来，然后进行开发” | 已确认 |

本次仅授权开发与验证，不含合入、发布或优化。范围、契约、预算或验收变化时暂停并复审。
