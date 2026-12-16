# 环境准备与运行

在项目根目录执行以下命令。环境放在源码目录之外。

## CPU 检查

CPU 需要 Python 3.9+ 与 NumPy：

```bash
python -m agent list
python -m agent doctor --backend numpy
python -B tools/run_em_demo.py
python -B -m unittest discover -s tests -v
```

## NVIDIA CUDA

NVIDIA 建议 Python 3.11+，环境建在源码外并先激活。按 [CuPy 官方兼容说明](https://docs.cupy.dev/en/stable/install.html) 选择一个包，例如 CUDA 12 使用 `numpy cupy-cuda12x`，不要同时安装多个 CuPy 变体。

```bash
python -m agent doctor --backend cuda
python -m agent validate --operator te2d --backend cuda
python -m agent optimize --task projects/te2d/optimization-task.json
python -m agent optimize --task projects/csr_spmv/optimization-task.json
python -m agent optimize --task projects/yee_e/optimization-task.json
```

`--device 1` 是逻辑设备编号，先用 nvidia-smi 核对映射与占用。设置 `EM_KERNEL_TEST_CUDA=1` 才尝试 CUDA 测试；启用后缺环境会报错。CUDA 请求不会静默回退 CPU。任务可设置 dtype、网格、参数、种子、候选、预算、warmup/repeats/batch 和收益门槛；时间预算是协作检查，不能抢占当前原生调用。

## 算子性能脚本

性能测试入口位于 `projects/<算子>/bench/`，可指定设备、候选与采样参数。实际配置、原始样本与推荐依据归档到对应 run，参数说明见 [TASK_INPUT.md](TASK_INPUT.md)，测量规则见 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)。

## 更新与继续开发

继续已有任务前读取任务书和报告，核对当前 commit、源码身份和目标设备。更新时先保护本地修改，不覆盖实验与历史运行；检查步骤见 [SERVER_UPDATE.md](SERVER_UPDATE.md)。仓库地址、分支和发布范围见 [REPOSITORY.md](REPOSITORY.md)。
