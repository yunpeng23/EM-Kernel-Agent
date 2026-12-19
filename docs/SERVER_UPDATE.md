# 目标机器更新与恢复开发

通过 Git 更新源码，在目标机器检查环境并验证实际任务。仓库地址见 [REPOSITORY.md](REPOSITORY.md)。

## 1. 更新前保护现有工作

确认当前目录和仓库、分支、commit、remote，再看 `git status` 与 diff。已有修改、未跟踪实验、reference、知识、配置和 runs 先保留；按实际情况提交、备份或 stash（注意未跟踪文件），不能用强制 reset/clean 或目录镜像覆盖工作区。

无冲突且已保护工作时可 `git fetch origin`，核对分支后 `git pull --ff-only`。分叉或冲突先按实际修改处理，不自动丢弃。保留现有 .git 和历史运行；遗留锁先查原进程是否结束再处理。跨机器不复制虚拟环境和编译缓存充当新环境。

主项目使用子模块固定算子库版本。先核对 `git -C frameworks/EM-Kernel-Lib status`，确认没有未保存的算子改动后，使用 `git submodule update --init --recursive` 恢复固定版本。

## 2. 本机基础检查

激活仓库外的环境，在项目根执行：

```bash
python --version
python tools/audit_workspace.py
python -B -m unittest discover -s tests -v
python -m agent --help
python tools/prepare_framework_workspace.py --help
python -m agent doctor --backend numpy
```

Python/依赖要求见 [RUNNING.md](RUNNING.md)。记录实际测试数量、跳过项和退出码，不把文档旧数量当本次结果。语法审计与 CPU 通过不等于 CUDA 编译、物理验收或性能验证。

## 3. NVIDIA 目标机器检查

准备匹配的 NumPy/CuPy 与 CUDA 环境后，核对型号、驱动、BDF、CUDA_VISIBLE_DEVICES 映射、进程占用和实际 import：

```bash
nvidia-smi
python -m agent doctor --backend cuda
python -m agent validate --operator fdfd.scalar_transverse_electric_2d --backend cuda
EM_KERNEL_TEST_CUDA=1 python -B -m unittest discover -s tests -v
```

启用 CUDA 测试后，缺依赖或硬件会报错，不是成功跳过。验证哪些算子以任务为准；不要为填报告重复全部已匹配证据，也不要仅测 TE 就宣称所有 GPU 算子通过。

## 4. 选择一个真实任务继续

读取对应开发/优化任务与已有报告，定位未完成阶段和被测版本。先确认契约、workload、设备、预算与窗口，再执行，例如：

```bash
# 单版本开发测量，默认小、中、大三档
python frameworks/EM-Kernel-Lib/benchmark/fdfd/bench_scalar_transverse_electric_2d.py --backend cuda
# 需要独立工作副本时，目标不能已存在
python tools/prepare_framework_workspace.py --operator fdfd.scalar_transverse_electric_2d --experiment optimize-02
```

实验副本不会自动加载；需按 [FRAMEWORK_PROJECTS.md](FRAMEWORK_PROJECTS.md)接入真实入口。CLI 输出目录按 task.name 决定，实际参数与证据以新 run 为准。

## 5. 记录实际结果与恢复点

保存当前 commit、解释器/import、依赖、设备、命令、退出状态、run/log 路径和未完成项。更新原阶段报告对应章节，保留历史证据身份。性能按 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)，报告按 [REPORTS.md](REPORTS.md)。

源码、任务、文档与知识可提交 Git；凭据、环境、缓存和临时 runs 排除。需要共享运行证据时选择必要摘要并说明完整证据位置，不把本机路径写成所有机器可访问。推送与目标数值验收分别记录。
