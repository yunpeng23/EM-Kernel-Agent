# 二维标量横电算子 开发任务书

## 0. 任务信息与确认状态

v3 · 2026-12-18 · **已确认**。项目 `projects/fdfd/scalar_transverse_electric_2d`，develop / standalone，优先级默认 0。工作线为 EM-Kernel-Lib 现有实现补验，关联[项目索引](project.json)。

**本次授权**为第 6–10 节现有实现补验。用户另行同意在 /tmp 安装 CuPy 与必要小型依赖，复用系统 CUDA。

## 1. 用户需求与开发目标

用户指定本机 RTX 4060 Ti，只做 `fdfd.scalar_transverse_electric_2d`。应用场景为频域有限差分（FDFD）中一次矩阵无关的 $Au$ 求值。建议从已有周期二维频域标量 stencil 的 CUDA 补验开始，验证独立调用及数值正确性。范围不包括优化、发布、完整 MT/RMT 求解、源项、PML、非均匀网格或变化磁导率。

## 2. 数学物理模型

按[算子契约](../../../knowledge/OPERATORS.md)，场沿 $y$ 不变，$u=E_y(x,z)$，时间因子 $e^{+i\omega t}$。使用归一化参数，空间恒定标量 $\mu>0$、各向同性 $\sigma\ge0$、$\epsilon>0$。若映射到 SI，场为 V/m，间距为 m，角频率为 rad/s，磁导率为 H/m，电导率为 S/m，介电常数为 F/m，$Au$ 为 V/m³。默认样本无实际地质单位标定。

$$
(Au)_{i,k}=-\frac{u_{i-1,k}-2u_{i,k}+u_{i+1,k}}{\Delta x^2}
-\frac{u_{i,k-1}-2u_{i,k}+u_{i,k+1}}{\Delta z^2}
+(i\omega\mu\sigma_{i,k}-\omega^2\mu\epsilon_{i,k})u_{i,k}.
$$

两轴分别等距、周期取模，二阶中心差分。轴长 1 或 2 时保留两个邻点贡献。常量 $u=1$、$\sigma=0$、$\epsilon=\mu=\omega=1$ 时结果恒为 $-1$。每个输出读取中心点及四邻点，计算负离散 Laplacian，再叠加中心点的复数材料项。无全局归约。融合核按场精度转换标量、计算并写回，数组实现的运算顺序可有差异，统一按第 7 节容差判断。

## 3. 输入输出与接口契约

公开入口 `emkernels.fdfd.scalar_transverse_electric_2d(u, sigma, epsilon, spacing, omega, mu, *, backend=None, implementation="default")`，执行器通过 `candidate.run(arrays, params)` 转发。通过 Agent 调用时由 `Backend.prepare` 复制为 C 连续数组，末轴连续，CUDA 数据驻留目标卡。

| 参数 | 形状 | dtype 与限制 |
| --- | --- | --- |
| u | (nx,nz) | complex64 或 complex128，正尺寸 |
| sigma、epsilon | 同 u | 分别匹配场精度的 float32 或 float64 |
| spacing、omega、mu | 两个正间距及两个标量 | 默认 (0.7,1.3)、0.8、1.2，角频率非负，RawKernel 标量按场精度转换 |
| Au | 同 u | 同 dtype，独立分配、输入不变、结果有限 |

- 直接调用要求同形、同后端、C 连续数组，常规元素步长为 (nz, 1)。NumPy 输入默认走 array_roll，CuPy 输入默认走 cuda_b256。显式 CUDA 要求所有数组位于当前设备，使用当前 stream，主机读取前同步。
- 直接接口拒绝空轴、形状不符、非连续布局和精度不匹配。融合核使用 64 位线性索引，尾块越界线程提前返回。按 dtype 自然对齐准备数组。
- 任务层要求有限标量、正间距、正磁导率、非负角频率。直接接口允许有限负频率，现有符号反例利用这一行为。材料非负电导率、正介电常数和有限数组由调用方保证。非有限输入、极端溢出超出本轮范围，正常输入产生 NaN 或 Inf 判失败。

## 4. 已有实现与参考资料

| 层次 | 仓库入口与用途 |
| --- | --- |
| 调用 | agent/workflow.py 的 validate 分支 → frameworks/EM-Kernel-Lib/registry/candidates.py 的 candidates → frameworks/EM-Kernel-Lib/test/validation.py 的 validate 和 check → 注册调用 |
| 注册与绑定 | frameworks/EM-Kernel-Lib/registry/fdfd/scalar_transverse_electric_2d.py 与同名 ops/fdfd 模块 |
| 实现 | array_roll、array_slices 和 frameworks/EM-Kernel-Lib/src/fdfd/scalar_transverse_electric_2d.cu，CuPy RawKernel 按精度编译 |
| 参考与测试 | frameworks/EM-Kernel-Lib/test/fdfd/test_scalar_transverse_electric_2d.py 的独立 CPU 循环、frameworks/EM-Kernel-Lib/test/validation.py 的离散 Fourier、tests/test_operators.py |

[框架测试](../../../frameworks/EM-Kernel-Lib/test/fdfd/test_scalar_transverse_electric_2d.py)内的 cpu_reference 逐点取模计算。frameworks/EM-Kernel-Lib/test/validation.py 负责解析该函数，另用离散 Fourier 本征值交叉检查。性能基线 array_roll 仅用于后续计时。外部 [Meep 与 gprMax 调研](../../../knowledge/strategies/TE2D_UPSTREAM.md)用于借鉴实现方法。

含 cpu_reference 的测试文件 SHA-256 为 `c7195519eef7604d3a5d4d29c6e3347755cef3272fed58591984b0cf0898e44e`。已有[开发记录](reports/develop/development-01.md)只支持所列历史范围，无外部求解器调用证据。

## 5. 目标硬件与软件环境

**源码事实**：main 的 HEAD 为 `e512090ee4287235cf8188a3bd0f97df85234f7b`，框架迁移包含工作区改动。起草时 CUDA 源文件 SHA-256 为 `7301acc41747d32602c0c4c7c91af291162b932870f746732d0a9739b55cbcd5`，Python 调用文件为 `daf64c0d1b4f959e659760a1760f904c8625bc38be758a4c580ee746bad97808`。正式验收按实际文件清单追溯。

[历史设备记录](../../../knowledge/hardware/NVIDIA.md)显示 WSL Ubuntu 22.04，RTX 4060 Ti 8 GB，曾观察到 BDF 00000000:01:00.0。执行前核对解释器、包路径、CuPy、驱动、runtime、NVRTC、可见设备映射、stream 和占用。当前没有本版 CUDA 验证证据。NCU 历史计数器权限受限，本轮建议只做正确性检查。当前环境类型、解释器和库版本待执行阶段核实。

## 6. 开发方案与修改范围

建议先复用第 4 节全部入口，在现有工作线只验证。若出现错误，记录失败实现、输入和差异，另列修订范围后复审。禁止改弱受信参考、测试或容差，不改其他算子。

沿用框架的 emkernels.py 与 __init__.py 导出、根 pyproject.toml 打包、include/fdfd 下同名 .cuh 及 src/fdfd 下 .cu。保留旧 CLI 别名 te2d。框架 benchmark 入口仅供后续优化使用，本轮只复用[配置](optimization-task.json)中的规格和种子。

## 7. 正确性验证方案

- 核对源码与 wheel 的实际加载路径和打包资源。通过框架 test/fdfd 测试直接接口、注册接口、未知实现与常量场。另用设备数组比较直接默认调用和显式 cuda_b256，均对照独立 CPU 结果。

- 确认后用 `python -m agent doctor --backend cuda` 核对设备，运行 `python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend cuda`，核对 CUDA 下 array_roll、array_slices 及 cuda_b64、cuda_b128、cuda_b256、cuda_b512 六项。核查 RawKernel 两种精度的 NVRTC 编译及真实 launch。
- Agent 固定检查集按两种精度覆盖 (1,1)、(2,7)、(9,5)，seed 719–721。complex128 另验 (8,10) 的 (0,0)、(2,3)、(4,5) 离散 Fourier 模式，固定 $\sigma=0.25$、$\epsilon=2$，以 $4\sum_{q=x,z}\sin^2(\pi m_q/N_q)/h_q^2$ 加复数材料项为本征值。
- 另外以 make_case 和 check 对照 (257,383)、(512,512) 的 complex64 输入，seed 分别为 20261216、20261217。普通 validate 未包含这两项。按 frameworks/EM-Kernel-Lib/workloads.py 生成复正态场、电导率 [0, 0.5) 和介电常数 [1, 4) 的均匀样本。每个实现共 6 组固定输入、3 组 Fourier 和 2 组实际规格，六个实现合计 66 项，另计接口检查。
- 检查 shape、dtype、有限性、输入指纹与别名。rtol 和 atol 单精度均为 3e-5，双精度均为 2e-12。

## 8. 验收与交付条件

第 7 节全部通过并有真实设备证据方可确认 CUDA 范围。建议在项目独立 runs 子目录归档任务、agent 与框架源码清单、环境、命令、退出码、逐例最大绝对误差和日志。validate 输出需另行保存。运行期间源码变动则该次作废，独立记录开发报告、评审和未覆盖项。讲解仅在用户有疑问并提出时启动。首版不设加速门槛。无自动采纳、提交或发布授权。

## 9. 预算与停止条件

**已确认预算**。整轮 30 分钟，单条命令 10 分钟，含环境核对、构建、验证与证据整理。一次完整补验，允许对环境或加载问题补验一次，计入总时限。新增候选 0，外部付费 0，沿用现有环境并临时补齐 CuPy 依赖。每阶段记录已用和剩余时间。开发预算由助手跟踪，优化 JSON 的 600 秒仅适用于优化执行器。

完成、数值失败、环境阻塞、预算耗尽或人工停止时记录结果和恢复位置。阶段间检查预算，原生调用可能超时返回。

## 10. 风险、假设与待确认项

1. 是否接受本轮只补验已有实现，遇到需要改代码的问题先提交修订范围？
2. 是否接受第 7 节六个 CUDA 实现的 66 项检查及额外接口、打包检查？
3. 是否接受第 9 节的时间与复验预算？

若 CuPy、NVRTC 或设备不可用，记录缺口，CUDA 保持待验证。恢复时从设备与加载路径核查继续。

## 11. 人工审查与确认记录

| 版本 / 日期 | 审查意见与修订 | 实际确认时间、范围及依据 | 状态 |
| --- | --- | --- | --- |
| v1 / 2026-12-17 | 按模板重整已有说明 | 尚未确认 | 等待确认 |
| v2 / 2026-12-18 | 迁移至 EM-Kernel-Lib 分类目录，核对新调用路径 | 尚未确认 | 等待确认 |
| v3 / 2026-12-18 | 核对框架源码与参考身份，细化接口、验收矩阵和预算建议 | 2026-12-18，用户回复“是的”确认第 10 节三项，另确认临时安装。2026-12-19 用户再次明确确认 v3 并授权开发 | 已确认 |
