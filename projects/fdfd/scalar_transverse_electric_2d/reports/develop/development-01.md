# 二维标量横电算子开发交付报告

## 1. 交付信息

| 项目 | 内容 |
| --- | --- |
| 算子与任务 | `fdfd.scalar_transverse_electric_2d`，首次开发，[任务书 v3](../../development-task.md) |
| 框架与交付实现 | EM-Kernel-Lib，CUDA 默认实现为 `cuda_b256` |
| 版本 | [run-03](../../runs/run-03/result.json) 的执行器与实验组合 SHA-256 为 `8d838a5c702e63b93ea8ccb6dcc313948db4bedbbbe15b8251ae69c576e15545`。正式框架与打包输入见 [check-04](../../runs/check-04/sources.json) |
| 实验 | [experiment-develop-01](../../experiments/experiment-develop-01/) 与[初始清单](../../experiments/experiment-develop-01/source-manifest.json) |
| 状态 | 所列 CPU、CUDA 与调用检查通过。[独立评审](development-review-01.md)覆盖本次归档、源码和 wheel，所列范围通过。用户已审阅并批准发布 |

首次开发的 CPU 检查、GPU 补验、wheel 验证与性能测量合并记录在本报告。迁移前无法追溯版本的早期 CPU 样本已移出项目。下列证据仅对应各次运行的源码，原始日志内保留当时的目录名。check-01 至 check-03 为早期验证，当前复核以 check-04 为准。运行目录默认不随 Git 同步。

## 2. 算子做什么

在周期、两轴分别等距的二维网格上，以二阶中心差分计算 $Au=-\nabla_h^2u+(i\omega\mu\sigma-\omega^2\mu\epsilon)u$。取 $u=E_y(x,z)$、时间因子 $e^{+i\omega t}$、恒定正磁导率和各向同性材料。样本使用归一化参数，SI 单位见[任务书第 2 节](../../development-task.md)。常量场 $u=1$ 且 $\sigma=0$、$\epsilon=\mu=\omega=1$ 时，输出恒为 $-1$。

输入是非空、同形、C 连续的二维数组。场为 complex64 或 complex128，材料分别为 float32 或 float64。输出独立分配，保持场的形状与精度。长度为 1 或 2 的轴保留两个周期邻点贡献。直接接口拒绝空轴、布局或精度不匹配，CUDA 不可用时报错。

## 3. 参考代码与来源

| 用途 | 来源 | 版本与使用方式 |
| --- | --- | --- |
| 数值参考 | [测试内的 cpu_reference](../../experiments/experiment-develop-01/test/fdfd/test_scalar_transverse_electric_2d.py) | check-02 独立 CPU 循环，对照固定用例和实际规格 |
| 解析检查 | [当前实验的验证入口](../../experiments/experiment-develop-01/test/validation.py)，历史身份见 check-02 清单 | 用离散 Fourier 本征值交叉核对符号与周期差分 |
| 实现来源 | [实验源码](../../experiments/experiment-develop-01/) | 复用已有数组与融合实现，未接入外部求解器 |

## 4. 实现与接入

调用 `emkernels.fdfd.scalar_transverse_electric_2d(u, sigma, epsilon, spacing, omega, mu, *, backend=None, implementation="default")`。输入已驻留目标设备，按当前 stream 读取中心和四邻点，计算差分与材料项，写入新数组。NumPy 默认用 roll，CuPy 默认用每块 256 线程的融合核，尾块越界线程直接返回。

| 层次 | 框架内路径 | 作用 |
| --- | --- | --- |
| 调用 | `ops/fdfd/scalar_transverse_electric_2d.py` | 参数检查、数组实现与 CUDA 启动 |
| 注册 | `registry/fdfd/scalar_transverse_electric_2d.py` | 分派 roll、切片及四种 block 配置 |
| 核函数 | `src/fdfd/scalar_transverse_electric_2d.cu` 和同名的 `include/fdfd/` 头文件 | 单点融合计算，标量按场精度转换 |
| 测试与测量 | `test/fdfd/test_scalar_transverse_electric_2d.py`、`benchmark/fdfd/bench_scalar_transverse_electric_2d.py` | 独立参考、接口回归和计时 |

## 5. 正确性和集成验证

WSL，RTX 4060 Ti，BDF `0000:01:00.0`，计算能力 8.9。GPU 补验复用 `~/envs/em-kernel`，Python 3.10.12、NumPy 2.2.6、CuPy 13.6.0、CUDA runtime 12.9、NVRTC 12.6。当前环境与命令见 [doctor](../../runs/check-04/doctor.json) 和[执行日志](../../runs/check-04/commands.log)。

| 验证项 | 证据 | 结果及边界 |
| --- | --- | --- |
| 当前源码及 CUDA 入口 | [check-04 源码](../../runs/check-04/source.json)、[CLI](../../runs/check-04/validate.json) | 六种实现各 6 组固定、3 组 Fourier、2 组任务规格，共 66 项通过。默认与显式 cuda_b256 在两种精度下结果一致 |
| 当前 wheel | [独立加载结果](../../runs/check-04/wheel.json) | 解压后从 wheel 目录导入，重复 66 项和两种精度的直接调用，均通过 |
| 回归与打包 | [执行日志](../../runs/check-04/commands.log) | 25 项流程、算子及接口测试通过。已核对 wheel 内 Python、CUDA 源码及头文件 |
| 三档性能输入 | [run-03](../../runs/run-03/result.json) | 每档计时前均用独立 CPU 参考对照默认实现 |
| 历史验证 | [check-01](../../runs/check-01/commands.jsonl)、[check-02](../../runs/check-02/actual.out)、[check-03](../../runs/check-03/result.txt) | 保留原版本证据，历史 wheel 的单一常量场检查已由本次完整复验补齐 |

各例核对输入不变、输出独立、有限性、形状与精度。单精度相对及绝对容差均为 $3\times10^{-5}$，双精度均为 $2\times10^{-12}$。未验证完整求解器集成及长期物理稳定性。

## 6. 基础性能

RTX 4060 Ti（BDF `0000:01:00.0`），仅测 `cuda_b256`。本次将临时工作区的单版本测量原样归档为 [run-03](../../runs/run-03/result.json)。其原始编号为临时项目的 run-01，[归档清单](../../runs/run-03/archive.json)保留原路径、编号和文件哈希，与本项目旧 run-01 分开。已逐文件核对执行器、实验目录与 bench 工具，未混用历史样本。

### 6.1 整算子计时

[任务](../../runs/run-03/task.json)使用常驻设备的 complex64 输入，各档种子依次为 20261216、20261217、20261218。预热 5 次，采样 9 轮，每轮 10 次调用。计时包含输出分配，排除上传、首次 JIT 和参考验证。分位数使用线性插值，见[统计汇总](../../runs/run-03/summary.json)。

| 网格 | CUDA event 中位数 µs（Q1–Q3） | 同步 host 中位数 µs |
| --- | ---: | ---: |
| 512×512 | 36.864（28.275–45.773） | 38.463 |
| 2048×2048 | 405.814（404.275–415.610） | 412.769 |
| 4096×4096 | 1973.862（1624.163–1983.898） | 1938.048 |

GPU 独占性未确认。512² 的 event 最大样本为 231.834 µs，已保留。host 和 event 的起止位置不同，两个中位数不可相减推算启动开销。

### 6.2 默认融合核的实测时间与有效性能

以下为 `cuda_b256` 的 complex64 结果。核时间取 CUPTI 实测中位数，其余列按算法工作量计算。第 6.1 节的整算子时间包含调用及分配，不用作这里的分母。

| 网格 | 核时间 µs（Q1–Q3） | 有效带宽 GB/s | 算法强度 FLOP/B | 有效算力 GFLOP/s | 有效算力利用率 | 逻辑带宽／显存峰值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [512×512](../../runs/run-03/cupti-01/case0.log) | 7.808（7.776–7.840） | 1880.13 | 0.50 | 940.07 | 4.27% | 652.75% |
| [2048×2048](../../runs/run-03/cupti-01/case1.log) | 399.481（397.592–401.001） | 587.97 | 0.50 | 293.98 | 1.34% | 204.13% |
| [4096×4096](../../runs/run-03/cupti-01/case2.log) | 1672.190（1616.927–3241.439） | 561.85 | 0.50 | 280.93 | 1.28% | 195.07% |

**每个输出点的计数约定**

- 逻辑访存为 56 B。读取中心与四邻点的 5 个复数、2 个实数材料参数，写出 1 个复数。中心点在各项间复用，不扣除相邻输出之间的缓存复用。
- 有效运算为 28 FLOP。两轴二阶差分各 8，合并两轴 2，材料系数与两个材料场相乘 2，复乘 6，复加 2。固定网格与频率因子视为常数，实数除法按一次运算计，忽略取负和索引。该约定统计有用工作量，未统计实际指令。
- 对 $N=n_x n_z$ 个点，核时间 $t$ 以秒计，有效带宽为 $56N/(10^9t)$ GB/s，有效算力为 $28N/(10^9t)$ GFLOP/s，算法强度为 $28/56=0.50$ FLOP/B。
- 算力分母取 [NVIDIA RTX 4060 Ti 标称着色器峰值](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4060-4060ti/) 22 TFLOP/s。显存峰值按本机 CuPy 设备属性 `memoryClockRate=9001000` kHz、`memoryBusWidth=128` bit 和双倍数据率计算，为 288.032 GB/s。两者均为参考峰值。

**逻辑带宽比超过 100% 不表示显存超出峰值。** 五点模板重复访问相邻场值，逻辑字节可以多次计算同一份数据。实际 DRAM 流量、硬件利用率和缓存命中率没有计数器证据，本表不能据此判断瓶颈。

CUPTI 13.3.75 在当前实验目录独立采集 GPU 活动时间戳。每块 256 线程，三档分别启动 1024、16384、65536 个块。每档排除一次参考对照调用和五次预热，保留 31 次目标核启动，丢失记录为零。4096² 的核时间上四分位达到 3241.439 µs，最大值为 4782.815 µs，暂不将其作为稳定性能承诺。

本次未采集 NCU 硬件计数器，[历史权限检查](../../runs/run-02/ncu-03/case0.log)曾返回 `ERR_NVGPUCTRPERM`。

## 7. 集成与发布记录

| 项目 | 实际记录 |
| --- | --- |
| 算子仓与目标分支 | `yunpeng23/EM-Kernel-Lib`，main |
| 框架集成 | 已验证源码与 wheel 入口，证据见第 5 节 |
| 人工审核 | 用户已审阅并批准以 `cuda_b256` 作为首版 CUDA 默认实现发布。按后续指示，拆仓后只推送独立算子库 |
| 发布前复验 | 从 Git 暂存区导出干净工作树，25 项测试、6 个 CUDA 实现的 CLI 验证和工作区审计通过 |
| 拆仓前 Agent 历史记录 | [a3d1456](https://github.com/yunpeng23/EM-Kernel-Agent/commit/a3d14568e5e3480815266bb79bf9686ffbba416f)，从 e512090 快进推送至 origin/main，已核对远端完整 SHA。原始 runs 仅保存在本机 |
| 算子仓发布基线 | [EM-Kernel-Lib f5b75c1](https://github.com/yunpeng23/EM-Kernel-Lib/commit/f5b75c1cb63dd00b36c2842244533e40e18d707d)，已核对远端 main。初始提交 efa7644 的目录树与 a3d1456 中的算子库完全一致，拆仓后新增独立打包与独立测量入口。算子数值代码未改动 |
| 拆仓复验 | 从远端重新克隆算子库，独立 CPU 与 CUDA 入口通过检查。两个 wheel 分别构建后联合安装，CLI 的六项 CUDA 实现验证通过。工作区回归 25 项通过 |

## 开发报告提示词

```text
读取当前任务书、源码清单及实际运行证据，按开发交付模板更新 development-01.md。
同一工作线的补验和复测归入对应章节。第 6 节按表格记录指标口径、采集状态与证据链接。
评审独立成文。只记录实际发生的验证、采纳与发布。
```
