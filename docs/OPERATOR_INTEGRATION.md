# EM-Kernel-Lib 单算子入库规范

适用于独立算子。以 [二维标量横电算子](../projects/fdfd/scalar_transverse_electric_2d/development-task.md) 为例，框架标识为 `fdfd.scalar_transverse_electric_2d`，项目目录为 `projects/fdfd/scalar_transverse_electric_2d/`，Python 导入名为 `emkernels`。

## 1. 确定名称和契约

按数值方法选择分类，如 fdfd、fdtd、fem。跨方法复用的线性代数算子归入 linalg。算子名使用英文全称和 snake_case，按需加维度后缀。后端、精度和调优参数由接口或实现 ID 表达。

按[开发阶段提示词](../workspace/templates/development/development_prompts.md)第 1 节检索框架、agent 和知识库，先写任务书，列明方程、符号、单位、材料、边界、布局、dtype、调用签名、参考、验收和预算。人工确认本版后按第 2 节 开始实现。

## 2. 文件放置

正式算子源码只放在 `frameworks/EM-Kernel-Lib/`。核函数、头文件、调用、注册、正确性测试与性能入口分别放在 `src/`、`include/`、`ops/`、`registry/`、`test/`、`benchmark/`。工作负载与物理检查也归框架管理。`agent/` 只负责通用流程、设备管理、计时和源码校验，禁止写入算子实现、专用启动逻辑或参考计算。

实验源码放在算子项目的 `experiments/`。手工验证用 `runs/check-01/`，性能运行用 `runs/run-01/`，按项目和类别分别从现有最大编号递增，至少两位。运行目录仅记录实际源码路径与文件哈希、任务、环境、日志和结果，不复制源码，不以时间戳或哈希命名。禁止在 `docs/` 下生成检查目录、原始数据或运行日志。

以下路径相对 [EM-Kernel-Lib](../frameworks/EM-Kernel-Lib/README.md)。以 C 表示分类，N 表示算子名。

| 路径 | 内容 |
| --- | --- |
| src/C/N.cu | CUDA 核函数与按需提供的 C++ launcher |
| include/C/N.cuh 或 N.h | 按需提供设备端定义或公共 C++ 接口声明 |
| ops/C/N.py | 参数校验、设备与 stream、编译加载、调用与输出 |
| registry/C/N.py | 一个算子一份注册文件，登记后端、默认实现、参数和实现说明 |
| test/C/test_N.py | 在同一文件定义独立 cpu_reference 和正确性测试 |
| benchmark/C/bench_N.py | 调用公共测量工具，定位当前框架或受审实验副本 |

CPU 参考独立推导，避免复用候选计算逻辑。受信测试和容差受保护。项目任务、实验、报告与 runs 按[工作区规范](FRAMEWORK_PROJECTS.md)管理。

## 3. 注册与接入

1. 在注册模块暴露 `call`、`defaults[backend]` 和 `implementations(backend)`。后者返回实现 ID 到说明的有序映射，默认 ID 必须存在。公共注册器按文件发现算子，辅助文件以 `_` 开头。参见[注册示例](../frameworks/EM-Kernel-Lib/registry/fdfd/scalar_transverse_electric_2d.py)。
2. 在 `ops/C/__init__.py` 导出算子。新分类同时检查框架根目录的 `__init__.py` 与 `emkernels.py`，确保安装包和源码都支持 `emkernels.C.N(...)`。在[算子库打包配置](../frameworks/EM-Kernel-Lib/pyproject.toml)登记新增 Python 子包并核对 .cu、.cuh、.h 等实际资源。
3. 接入 Agent 时核对 `frameworks/EM-Kernel-Lib/registry/candidates.py` 的算子名、项目路径、候选顺序与参数适配，`workloads.py` 的任务和输入，`test/validation.py` 的参考解析与物理检查。当前执行器取首个候选作计时基线，明确记录其 ID。核对项目索引、执行 JSON、实验复制工具和框架 benchmark 默认路径。
4. 实验副本按阶段选择入口。开发只测单一实现，禁止默认进入配对搜索，具体限制见[计时协议](KERNEL_MEASUREMENT.md#3-正确性与分阶段计时)。使用自身 benchmark 入口时，核对运行记录中的 framework_path、framework_files 与源码清单。发布时按实际授权合入已评审版本。

## 4. 入库检查

- [ ] 在框架 workloads.py 中为算子登记小、中、大三档默认尺寸，显式规格优先。

- [ ] 源码与 wheel 都可导入，按分类列出算子，直接调用与注册调用结果一致。无效后端和实现有明确错误。
- [ ] 测试覆盖受支持精度、典型输入、退化边界、尾块、输入不变性和输出独立性。实际测量规格逐一对照 CPU 参考。
- [ ] 核对目标 GPU、BDF、stream、构建与真实加载路径。缺少设备证据时标明 CUDA 待验证。
- [ ] 按任务范围运行[验证和测量](KERNEL_MEASUREMENT.md)，保存原始样本及源码身份。首版以正确和可调用为验收目标。
- [ ] 交付记录包含版本、已测范围、未覆盖项和复验入口。单独记录评审、人工采纳与发布决定。
