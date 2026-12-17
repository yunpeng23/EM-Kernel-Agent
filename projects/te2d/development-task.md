# TE2D 开发任务书

## 0. 任务信息与确认状态

v1 · 2026-12-17 · **等待确认**。项目 `projects/te2d`，develop / standalone，优先级默认 0。基于 main 的 `7347fcca2b32311d29c70cf9403b268b58af9b5b` 和当前工作区。此次只整理任务书，历史结果不代表本版验收。

## 1. 用户需求与开发目标

用户指定本机 RTX 4060 Ti，只做 TE2D。建议从已有周期二维频域标量 stencil 的 CUDA 补验开始，验证独立调用及数值正确性。范围不包括优化、发布、完整 MT/RMT 求解、源项、PML、非均匀网格或变化磁导率。

## 2. 数学物理模型

按[算子契约](../../knowledge/OPERATORS.md)，场沿 $y$ 不变，$u=E_y(x,z)$，时间因子 $e^{+i\omega t}$。使用归一化参数，空间恒定标量 $\mu>0$、各向同性 $\sigma\ge0$、$\epsilon>0$。若映射到 SI，场为 V/m，间距为 m，角频率为 rad/s，材料依次为 H/m、S/m、F/m。默认样本无实际地质单位标定。

$$
(Au)_{i,k}=-\frac{u_{i-1,k}-2u_{i,k}+u_{i+1,k}}{\Delta x^2}
-\frac{u_{i,k-1}-2u_{i,k}+u_{i,k+1}}{\Delta z^2}
+(i\omega\mu\sigma_{i,k}-\omega^2\mu\epsilon_{i,k})u_{i,k}.
$$

两轴分别等距、周期取模，二阶中心差分。轴长 1 或 2 时保留两个邻点贡献。常量 $u=1$、$\sigma=0$、$\epsilon=\mu=\omega=1$ 时结果恒为 $-1$。逐点计算，无全局归约，允许舍入差异但不得改变容差。

## 3. 输入输出与接口契约

入口 `candidate.run(arrays, params)`。先由 `Backend.prepare` 复制为 C 连续数组，末轴连续，CUDA 数据驻留目标卡。

| 参数 | 形状 | dtype 与限制 |
| --- | --- | --- |
| u | (nx,nz) | complex64 或 complex128，正尺寸 |
| sigma、epsilon | 同 u | 分别匹配场精度的 float32 或 float64 |
| spacing、omega、mu | 两个正间距及两个标量 | 默认 (0.7,1.3)、0.8、1.2，角频率非负，RawKernel 标量按场精度转换 |
| Au | 同 u | 同 dtype，独立分配、输入不变、结果有限 |

CUDA 使用当前 stream，调用方在读取结果前同步。任务校验拒绝空轴和非法物理参数。裸 kernel 不承诺校验任意 stride、错误类型或非有限外部输入。

## 4. 已有实现与参考资料

| 层次 | 仓库入口与用途 |
| --- | --- |
| 调用 | agent/workflow.py 的 validate → agent/validation.py 的 validate 和 check |
| 注册与绑定 | agent/operators.py 的 candidates、agent/backends.py 的 raw_candidate |
| 实现 | array_roll、array_slices 和 agent/cuda_kernels.cu 的 te2d，CuPy RawKernel 按精度编译 |
| 参考与测试 | agent/reference.py 的 te2d 独立 CPU 循环、agent/validation.py 的离散 Fourier、tests/test_operators.py |

reference 文件 SHA-256 为 `0eaa8cc27599a1a14df727640178f262bec4413033c35b1060e9e2180eb53bf4`。已有[开发记录](reports/develop/development-01.md)只支持所列历史范围，无外部求解器调用证据。

## 5. 目标硬件与软件环境

WSL Ubuntu 22.04，RTX 4060 Ti 8 GB，曾观察到 BDF 00000000:01:00.0。执行前核对解释器、包路径、CuPy、驱动、runtime、NVRTC、可见设备映射、stream 和占用。当前没有本版 CUDA 验证证据。NCU 权限不影响普通正确性检查。

## 6. 开发方案与修改范围

建议先复用第 4 节全部入口，在现有工作线只验证。若出现错误，记录失败实现、输入和差异，另列修订范围后复审。禁止改弱受信参考、测试或容差，不改其他算子。

## 7. 正确性验证方案

- 确认后用 `python -m agent doctor --backend cuda` 核对设备，运行 `python -m agent validate --operator te2d --backend cuda`，核对所有登记实现真实加载及返回值。
- 两种精度覆盖 (1,1)、(2,7)、(9,5)，seed 719–721。complex128 另验 (8,10) 的 (0,0)、(2,3)、(4,5) 离散 Fourier 模式。
- 另外以 make_case 和 check 对照 (257,383)、(512,512) 的 complex64 输入，seed 分别为 20261216、20261217。普通 validate 未包含这两项。
- 检查 shape、dtype、有限性、输入指纹与别名。rtol 和 atol 单精度均为 3e-5，双精度均为 2e-12。

## 8. 验收与交付条件

第 7 节全部通过并有真实设备证据方可确认 CUDA 范围。保留源码快照、环境、命令、逐例误差和日志，独立记录开发报告、评审、讲解和未覆盖项。首版不设加速门槛。无自动采纳、提交或发布授权。

## 9. 预算与停止条件

建议一次完整补验，零新增候选，不改环境。总时限、单次时限和复验次数待确认。失败、环境阻塞、超预算或人工停止时保存进度；协作检查无法抢占原生调用。

## 10. 风险、假设与待确认项

需确认是否只补验、是否接受上述范围及预算。若 CuPy 或 NVRTC 不可用，记录环境缺口并从设备核查恢复。CPU 结果不可替代 GPU 验收。

## 11. 人工审查与确认记录

| 版本 / 日期 | 审查意见与修订 | 实际确认时间、范围及依据 | 状态 |
| --- | --- | --- | --- |
| v1 / 2026-12-17 | 按模板重整已有说明 | 尚未确认 | 等待确认 |
