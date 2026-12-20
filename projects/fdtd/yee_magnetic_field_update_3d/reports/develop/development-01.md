# 三维 Yee 磁场更新开发交付报告

## 1. 交付结论

用户已审核通过并授权发布。`experiments/experiment-develop-01/` 提供 `fdtd.yee_magnetic_field_update_3d` 的 CUDA 实现、NumPy 入口、注册、测试和框架 benchmark。正式库已发布，基准已建立。无性能收益承诺。

正式库发布提交为 [3e13068](../../baseline/history/3e13068/README.md)。[独立评审](development-review-01.md)与[发布清单](../../baseline/history/3e13068/release.json)可追溯已审核版本。

## 2. 契约与实现

按任务书实现三轴周期前向差分、各向同性绝对磁导率、输入只读和独立输出。每线程更新一个分量点，采用 64 位索引。任务书中指定的两种 dtype 和 SoA 布局均已覆盖。

每次读取整数时刻 E 和前半步 H，返回后半步 H。以 x 分量为例，更新量为 $-\Delta t(D_y^+E_z-D_z^+E_y)/\mu_x$。正向邻点越界时绕回零，轴长为 1 时该导数为零。场和材料位置、SI 单位见[开发契约](../../development-task.md)。

## 3. 源码与环境

开发起点为 EM-Kernel-Lib 提交 `4dc29dada666e1e8e1295a8664d0aca1c1c28024`。实测加载实验路径 `/home/yunpeng/EM-Kernel-Agent/projects/fdtd/yee_magnetic_field_update_3d/experiments/experiment-develop-01`，源码清单身份 `ad0be6a4819c071ea66a3762560e4659c24e41d84a29c0c895fdb1822928ccd3`。完整文件哈希和环境见 [run-07](../../runs/run-07/result.json)。参考见 [reference](../../reference/README.md)。

[gprMax 磁场模板](../../reference/source/gprMax/cuda_opencl/knl_fields_updates.py)用于核对三分量旋度的符号。上游采用材料编号和原位写回，本项目直接读取磁导率并保留旧磁场。测试真值由独立 CPU 切片生成。开发实验、run-07 中的框架清单及发布快照共 40 个文件，交付复查时逐文件哈希一致。

## 4. 正确性与实际入口

[check-07](../../runs/check-07/tests.log) 执行 9 项测试，含真实 CUDA 注册入口、非默认 stream、float32/float64 小网格、前向差分解析正弦、周期脉冲手算、非法输入及已有电场算子回归，全部通过。三档 float32 实际 benchmark 输入分别对照独立 CPU 参考，最大绝对误差见 [run-07](../../runs/run-07/result.json)。标准框架 benchmark 从实验源码加载，命令与输出见 [check-08](../../runs/check-08/benchmark.log)。

公开调用示例使用当前 CUDA 设备上的同精度连续数组，形状为 (3,nx,ny,nz)，z 连续，磁导率已经采样到各分量位置。

```python
import emkernels
step = emkernels.get_operator("fdtd.yee_magnetic_field_update_3d", "cuda")
h_next = step(e, h, mu, (0.7, 1.1, 0.9), 0.04)
```

[绑定](../../baseline/history/3e13068/source/ops/fdtd/yee_magnetic_field_update_3d.py)检查元数据并分配新数组。[CUDA 源码](../../baseline/history/3e13068/source/src/fdtd/yee_magnetic_field_update_3d.cu)按 256 线程一块覆盖 3N 个分量点，以 64 位偏移计算周期邻点。测试文件内的 CPU 参考用 float64 切片处理末端，NumPy 公共实现使用 roll。正式注册与公开函数均支持显式选择实现。

## 5. 验证边界与复现

这是独立单步算子，尚未接入完整 FDTD 求解器。测试输入是合成数据，不证明完整求解器物理精度或长期稳定性。NCU 硬件计数与实际 DRAM 带宽未测。CUPTI 与 Event 为独立测量，设备占用和时钟变化可造成差异，不用于计算加速比。


### 测试矩阵

| 检查 | 实际证据 | 结论边界 |
|---|---|---|
| 双精度与单精度 | [磁场测试](../../baseline/history/3e13068/source/test/fdtd/test_yee_magnetic_field_update_3d.py)对 1×1×1、1×2×3、3×1×5、5×7×1、17×19×23 走非默认流 | 退化轴与尾块通过，未做全尺寸 FP64 性能测量 |
| 符号与周期回绕 | 三轴正弦模式、2³ 网格单点脉冲手算、常量 E | 解析与手算核验前向邻点和负号，未另写全网格逐点循环 |
| 输入契约 | [公共校验](../../baseline/history/3e13068/source/test/validation.py)比较输入指纹，检查别名、有限性、形状及 dtype | 材料值域由调用者保证，热路径不扫描全场 |
| 集成 | [正式库测试](../../runs/check-09/tests.log)及 [Agent 回归](../../runs/check-09/agent-tests-retry.log) | 9 项含磁场 4 项和电场 5 项，公共回归 36 项。首次回归的旧注册清单与二维规格假设已修正 |

[run-02](../../runs/run-02/result.json) 的二维验证规格和 [run-03](../../runs/run-03/result.json) 的参考参数适配错误已修复。run-01 使用专用脚本，run-04 至 run-06 为中间复验。下表采用最终源码对应的 run-07。开发实际进行了多次计时，超出原计划的一次完整计时和一次补验，历史记录没有完整的开发壁钟台账，无法核实总用时。

从 Agent 仓库根目录执行下列命令可复现测试与单版本测量。需要已配置 CUDA 的外部环境。新运行会分配新的编号。

```bash
P=projects/fdtd/yee_magnetic_field_update_3d/experiments/experiment-develop-01
PYTHONPATH="$P" EM_KERNEL_TEST_CUDA=1 ~/envs/em-kernel/bin/python -B -m unittest emkernels.test.fdtd.test_yee_magnetic_field_update_3d
~/envs/em-kernel/bin/python -B "$P/benchmark/fdtd/bench_yee_magnetic_field_update_3d.py" --backend cuda
```

## 6. 基础性能

#从 Agent 仓库根目录执行下列命令可复现测试与单版本测量。需要已配置 CUDA 的外部环境。新运行会分配新的编号。

```bash
P=projects/fdtd/yee_magnetic_field_update_3d/experiments/experiment-develop-01
PYTHONPATH="$P" EM_KERNEL_TEST_CUDA=1 ~/envs/em-kernel/bin/python -B -m unittest emkernels.test.fdtd.test_yee_magnetic_field_update_3d
~/envs/em-kernel/bin/python -B "$P/benchmark/fdtd/bench_yee_magnetic_field_update_3d.py" --backend cuda
```

## 6.1 整算子计时

RTX 4060 Ti，设备 0，BDF 0000:01:00.0，WSL2、Python 3.10.12、NumPy 2.2.6、CuPy 13.6、CUDA runtime 12090。设备独占性未确认。三档种子由 20261219 逐档加一。设备驻留，预热 5 次，9 轮各 10 次。Event 覆盖当前流的批次区间，host 包含调用、输出分配与等待完成。排除首次编译、传输和参考检查。下表均以 µs 计时，范围为九轮最小至最大值。

| FP32 网格 | Event 中位数 | Event 范围 | 同步 host 中位数 | 最大绝对误差 |
|---|---:|---:|---:|---:|
| 64³ | 43.008 | 40.096–193.603 | 52.094 | 1.19e-07 |
| 128³ | 654.198 | 481.485–794.419 | 659.624 | 1.19e-07 |
| 256³ | 4542.259 | 4013.834–5437.757 | 4551.761 | 1.19e-07 |

#从 Agent 仓库根目录执行下列命令可复现测试与单版本测量。需要已配置 CUDA 的外部环境。新运行会分配新的编号。

```bash
P=projects/fdtd/yee_magnetic_field_update_3d/experiments/experiment-develop-01
PYTHONPATH="$P" EM_KERNEL_TEST_CUDA=1 ~/envs/em-kernel/bin/python -B -m unittest emkernels.test.fdtd.test_yee_magnetic_field_update_3d
~/envs/em-kernel/bin/python -B "$P/benchmark/fdtd/bench_yee_magnetic_field_update_3d.py" --backend cuda
```

## 6.2 核函数实测时间与有效性能

[独立 CUPTI 记录](../../runs/check-08/)每档 31 个活动，零丢失。每分量读 4 个 E、1 个 H、1 个 μ 并写一次 H，三分量共 84 B。每分量两次差分、两次除间距、一次旋度相减、乘 dt、除 μ、减回旧值，共 24 FLOP/格点。以核中位时间为分母，峰值比沿用[同机参考值](../../../../fdtd/yee_electric_field_update_3d/reports/develop/development-01.md) 22 TFLOP/s 和 288.032 GB/s。

| 网格 | 核 µs | 有效 GB/s | FLOP/B | GFLOP/s | FP32 峰值比 | 逻辑带宽/峰值 | DRAM GB/s 与硬件利用率 |
|---|---:|---:|---:|---:|---:|---:|---|
| 64³ | 22.975 | 958.44 | 0.286 | 273.84 | 1.24% | 332.75% | 未采集 |
| 128³ | 469.166 | 375.48 | 0.286 | 107.28 | 0.49% | 130.36% | 未采集 |
| 256³ | 5178.357 | 272.15 | 0.286 | 77.76 | 0.35% | 94.49% | 未采集 |

逻辑模型重复计入可复用的读取，缓存命中可使该比值超过 100%。开发未取得 NCU 计数，无法据此判定显存饱和。CUPTI 单独运行，256³ 核中位时间高于另一批 Event 中位时间，二者不能相减估算调度开销。
