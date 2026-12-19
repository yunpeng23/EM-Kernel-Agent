# 三维 Yee 电场单步更新 · 首版开发交付

## 1. 交付信息

**已通过人工审核并发布，见[基准与合入回归](../../baseline/README.md)。** [任务书 v2](../../development-task.md) 在 2026-12-19 获确认，总预算 20 分钟。交付 [experiment-develop-01](../../experiments/experiment-develop-01/) 中的 `fdtd.yee_electric_field_update_3d`。本次只对 CUDA 默认实现 `cuda_b256` 计时。见[独立评审](development-review-01.md)。

- 算子库父提交 [33b655c4eb9222969b17281049d17ebf05863ef4](https://github.com/yunpeng23/EM-Kernel-Lib/tree/33b655c4eb9222969b17281049d17ebf05863ef4)，主项目起点 `4ae08e985e76680c0dfb26254f7e0babbbb0cf39`。实验包与通用执行器均有本地改动。
- 实测组合源码身份 `d88253fb92b0bd3647b317d90cf948ab7f900c30b7138bc2882c2f889a20c434`。实际路径与逐文件 SHA-256 见 [run-01](../../runs/run-01/result.json)，公共 bench 工具和回归脚本哈希见[最终检查](../../runs/check-03/commands.log)。归档证据存于本机 runs。

2026-12-19 开发用时约 7 分 25 秒，完成两轮实现验证，授权发布为 [b7969c3](../../baseline/history/b7969c3/README.md)。

## 2. 算子做什么

输入整数时刻的 E、半步磁场 H 和采样在各电场边的绝对介电常数与电导率，在三轴周期 Yee 网格上计算下一个整数时刻的电场。三分量共用一次核启动。按右手系循环置换分量，采用向后周期差分，电导项取时间中心值。

$$
E_c^{n+1}=\frac{(\epsilon_c-\sigma_c\Delta t/2)E_c^n+\Delta t(\nabla_h\times H^{n+1/2})_c}{\epsilon_c+\sigma_c\Delta t/2}.
$$

采用 SI 单位，数组同形 `(3,nx,ny,nz)`，C 连续，z 轴最快。四个数组同精度 float32 或 float64，输出另行分配。例取恒定 H、E 各分量为 1、介电常数 2、电导率 1、时间步 1，输出为 0.6。仅负责一次 E 更新，不含 H 更新、源、PML、插值及完整求解器时间循环。

## 3. 参考代码与来源

| 来源 | 用途 |
| --- | --- |
| [任务书第 2、4 节](../../development-task.md) | 依据方程独立实现。gprMax 提交 `93d2c2b` 仅用于静态核对更新阶段与场分量，路径及哈希见任务书，未复制或执行上游代码 |
| [cpu_reference 与测试](../../experiments/experiment-develop-01/test/fdtd/test_yee_electric_field_update_3d.py) | 用 NumPy 切片和 float64 中间量计算旋度，以增量形式更新并转换到目标精度。小网格用逐点取模公式交叉核对，另测离散 Fourier 和损耗规律。文件 SHA-256 为 `0359b3e29b771aa8d4a20b48f886a9e1c3417819c4ad275e4b825ed362c0c436` |

## 4. 实现与接入

| 层次 | 交付内容 |
| --- | --- |
| [公开接口与启动](../../experiments/experiment-develop-01/ops/fdtd/yee_electric_field_update_3d.py) | 自动判断 NumPy 或 CuPy，支持指定后端。检查形状、布局、设备、精度、正步长和类型转换。CUDA 在当前 stream 发射，按精度缓存 RawKernel |
| [注册](../../experiments/experiment-develop-01/registry/fdtd/yee_electric_field_update_3d.py) | 默认 CUDA 实现 cuda_b256，NumPy 实现 numpy_roll。实验包根导出和打包清单加入 fdtd 分类 |
| [CUDA 实现](../../experiments/experiment-develop-01/src/fdtd/yee_electric_field_update_3d.cu) 与 [头文件](../../experiments/experiment-develop-01/include/fdtd/yee_electric_field_update_3d.cuh) | 每个线程更新一条电场边，按分量读取四个磁场样本，使用 64 位索引，越界尾线程退出。单点轴的前邻点为自身 |
| [工作负载](../../experiments/experiment-develop-01/workloads.py) 与 [验证入口](../../experiments/experiment-develop-01/test/validation.py) | 按算子选择维度、精度、参数、参考和物理检查。数组合法性在验证入口扫描，调用方保证材料与场有限且介电常数正、电导率非负 |
| [bench](../../experiments/experiment-develop-01/benchmark/fdtd/bench_yee_electric_field_update_3d.py) | 显式加载本次实验包。公共工具支持三维形状和独立 CUPTI 采集，开发测试时使用实验副本 |

在实验目录或临时安装本版 wheel 后调用。下面的数组需满足第 2 节契约。

```python
import emkernels

step = emkernels.fdtd.yee_electric_field_update_3d
e_next = step(e, h, epsilon, sigma, (0.7, 1.1, 0.9), 0.04, backend="cuda")
```

注册入口为 `emkernels.get_operator("fdtd.yee_electric_field_update_3d", "cuda")`。CUDA 请求不可回退。对非法布局、空输入、非正步长等拒绝调用。实际数组范围及中间量可表示性由调用方保证，热路径不扫描全场。

## 5. 正确性和集成验证

WSL、外部 venv `~/envs/em-kernel`，Python 3.10.12、NumPy 2.2.6、CuPy 13.6.0、CUDA driver API 13030、runtime 12090、NVRTC 12.6。设备 0 为 RTX 4060 Ti，BDF `0000:01:00.0`，计算能力 8.9。见[设备与加载路径](../../runs/check-02/inputs.log)。wheel 仅安装在临时目录。

| 项目 | 结果与证据 |
| --- | --- |
| 构建与真实调用 | [构建命令](../../runs/check-02/commands.log)，[源码](../../runs/check-02/source.log)与[临时 wheel](../../runs/check-02/wheel.log)各 7 项通过，含 FDFD、公开与注册接口、非默认 stream、输入不变和输出独立 |
| 数值与物理验证 | [28 项 CUDA 检查](../../runs/run-01/result.json)全部通过。10 项随机网格检查覆盖两种 dtype，另有 18 项常场和 Fourier 检查。float32 最大绝对误差 4.77e-7，float64 为 1.33e-15，rtol 与 atol 分别按精度取 3e-5 和 2e-12 |
| 实际规格 | [计时前独立检查](../../runs/check-02/inputs.log)和 bench 内逐元素 CPU 对照均通过，三档最大绝对误差均为 2.38e-7 |
| 公共回归 | [实验包](../../runs/check-03/experiment-regression.log)和[正式库](../../runs/check-03/release-regression.log)下各 31 项通过。正式库测试只覆盖其已发布算子和公共工具。另见[工作区审计](../../runs/check-03/audit.json) |

## 6. 基础性能

RTX 4060 Ti，float32，三档种子依次为 20261219、20261220、20261221。步长 (0.7,1.1,0.9)，时间步 0.04。输入均为确定性合成数据。性能测量前 GPU 利用率为 29%，未建立独占环境，数据只描述本次运行。

### 6.1 整算子计时

[命令](../../runs/run-01/command.log) · [配置](../../runs/run-01/task.json) · [原始样本](../../runs/run-01/result.json)。预热 5 次，9 轮，每批 10 次取单次均摊时间。输入常驻设备，窗口含调用与输出分配，排除上传、首次编译及参考校验。表中为中位数（Q1–Q3）。

| 网格 | 实现 | CUDA event µs | 同步 host µs |
| --- | --- | ---: | ---: |
| 64³ | cuda_b256 | 52.211（43.213–80.918） | 53.889（47.329–83.296） |
| 128³ | cuda_b256 | 573.242（568.320–612.250） | 576.409（570.724–611.917） |
| 256³ | cuda_b256 | 5197.721（4841.347–5206.425） | 5218.774（4861.273–5227.146） |

### 6.2 核函数实测时间与有效性能

独立进程使用同一 bench 的 `--profile cuda_b256 --profile-calls 31 --cupti`，按顺序指定 `--case-index 0`、1、2。各档在验证和预热后采集 31 条目标核活动，均未掉记录。核时间与整算子时间来自不同窗口，不直接相减。

| 网格 / cuda_b256 | 核时间 µs（Q1–Q3） | 有效 GB/s | FLOP/B | 有效 GFLOP/s | 有效算力 / 峰值 | 逻辑带宽 / 显存峰值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [64³](../../runs/run-02/diagnostic.log) | 20.287（19.532–20.319） | 1240.490 | 0.40625 | 503.949 | 2.291% | 430.68% |
| [128³](../../runs/run-03/diagnostic.log) | 562.992（562.815–584.979） | 357.601 | 0.40625 | 145.275 | 0.660% | 124.15% |
| [256³](../../runs/run-04/diagnostic.log) | 4447.044（4444.777–4490.830） | 362.176 | 0.40625 | 147.134 | 0.669% | 125.74% |

每点按 3 个分量、96 个逻辑字节、39 次有效浮点运算折算。每分量的 4 个 H 读取会重复计数，缓存复用可使逻辑带宽高于显存理论峰值。沿用[同设备峰值口径](../../../../fdfd/scalar_transverse_electric_2d/reports/develop/development-01.md)的 FP32 22 TFLOP/s 和显存 288.032 GB/s。64³ 的少数样本达到 235.994 µs，未剔除。该表不代表实际硬件利用率。

[NCU 2024.3.2 中档尝试](../../runs/run-05/diagnostic.log)返回 `ERR_NVGPUCTRPERM`，未取得实际 DRAM、SM 或缓存计数。未修改权限。实际硬件带宽及长时稳定性未验证。
