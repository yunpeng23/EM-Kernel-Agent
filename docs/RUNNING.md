# 环境准备与运行

当前只开展 TE2D。按 README 确认相应任务后，在项目根目录执行对应阶段的命令。环境放在源码目录之外。

## 安装

从 Agent 根目录安装两个独立包。先初始化子模块，激活工作区外的 Python 环境，执行 `python -m pip install -e ./frameworks/EM-Kernel-Lib -e .`。只使用算子时可在算子库仓库执行 `python -m pip install .`。

## CPU 检查

CPU 需要 Python 3.9+ 与 NumPy：

```bash
python -m agent list
python -m agent doctor --backend numpy
python -B frameworks/EM-Kernel-Lib/benchmark/fdfd/bench_scalar_transverse_electric_2d.py --backend numpy --shape 17 23
python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend numpy
```

## NVIDIA CUDA

NVIDIA 建议 Python 3.11+，环境建在源码外并先激活。按 [CuPy 官方兼容说明](https://docs.cupy.dev/en/stable/install.html) 选择一个包，例如 CUDA 12 使用 `numpy cupy-cuda12x`，不要同时安装多个 CuPy 变体。

```bash
python -m agent doctor --backend cuda
python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend cuda
# 仅在优化任务确认后执行
python -m agent optimize --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.json
```

`--device 1` 是逻辑设备编号，先用 nvidia-smi 核对映射与占用。设置 `EM_KERNEL_TEST_CUDA=1` 才尝试 CUDA 测试；启用后缺环境会报错。CUDA 请求不会静默回退 CPU。任务可设置 dtype、网格、参数、种子、候选、预算、warmup/repeats/batch 和收益门槛；时间预算是协作检查，不能抢占当前原生调用。

## 算子性能脚本

未指定测试负载时，开发 bench 默认按小、中、大三档分别验证和计时。各算子在框架内定义适合自身的尺寸，二维标量横电算子依次为 512×512、2048×2048、4096×4096。明确指定的规格优先，不自动补齐其他档位。

框架 benchmark 通过 `tools/bench_operator.py` 调用 `agent.workflow.benchmark`，只测注册的默认实现或 `--implementation` 指定的一个实现。规格优先级为重复传入的 `--shape`、`--task` 文件的 `cases`、框架默认三档。`--profile` 仅用于独立诊断。优化任务确认后通过 `python -m agent optimize` 执行配对搜索。

开发性能入口位于 `frameworks/EM-Kernel-Lib/benchmark/<分类>/`。实际配置、原始样本与绝对耗时归档到对应 run，参数说明见 [TASK_INPUT.md](TASK_INPUT.md)，测量规则见 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)。

## 更新与继续开发

继续已有任务前读取任务书和报告，核对当前 commit、源码身份和目标设备。更新时先保护本地修改，不覆盖实验与历史运行；检查步骤见 [SERVER_UPDATE.md](SERVER_UPDATE.md)。仓库地址、分支和发布范围见 [REPOSITORY.md](REPOSITORY.md)。
