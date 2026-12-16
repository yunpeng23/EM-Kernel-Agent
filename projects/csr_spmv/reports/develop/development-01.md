# 算子开发交付报告：csr_spmv

## 1. 交付信息

| 项目 | 内容 |
| --- | --- |
| 算子 / 任务 ID | csr_spmv；未使用自动开发登记器或独立数字任务 ID |
| 关联任务书及契约 | [development-task.md](../../development-task.md)、[算子契约](../../../../knowledge/OPERATORS.md) |
| 框架及基线 | 当前本地 em-kernels；来源 ZIP 身份见 [来源清单](../../../../original_source_manifest.json) |
| 候选及实际源码身份 | 当前共用实现，未正式采纳；被测 agent 源码身份 `ec2930ec49573c57e882c2fb538305dd6ddca15d439a387ca54456352e77fa1d` |
| 实验目录 / 改动与测试 | 当前共用源码 agent/；未创建独立 develop-XX 副本；tests/ 与本项目 bench/ |
| 当前状态 | 已通过所列 CPU 范围验证；NVIDIA 编译、数值与性能待验证 |

## 2. 算子做什么

复数 CSR 矩阵向量乘；每行累加非零项，重复列逐项累加，允许空行。

具体例子：两行依次含系数 1+1j 与 2，列索引为 0 与 2，x=[1,0,3] 时输出 [1+1j,6]。

complex64 / complex128 数据，连续 int64 索引与行指针，返回独立复向量。 默认材料与参数采用归一化测试单位，方程、符号、网格和边界以知识契约为准，不代表完整 MT/RMT 求解器。输入准备转连续 C 布局，传输和准备不计入算子性能。

独立参考检查双精度 rtol/atol=2e-12、单精度 3e-5，限于内置受约束规模。验证输出 shape/dtype/有限性与独立存储，输入不得改变；包含不规则边界、退化维度或 CSR 空行/重复列。未支持范围见契约；CLI 不导入任意矩阵文件，不静默回退 CUDA 为 CPU。

## 3. 参考代码与来源

| 用途 | 来源与位置 | 版本 / 身份 | 实际用途与范围 |
| --- | --- | --- | --- |
| 正确性参考 | agent/reference.py::csr_spmv | 文件 SHA-256 `0eaa8cc27599a1a14df727640178f262bec4413033c35b1060e9e2180eb53bf4` | 独立 CPU 循环，实际用于内置验证和 benchmark workload 对照 |
| 物理 / 离散检查 | agent/validation.py | 同次 result.json 的 source_files | Fourier 或常量、材料损耗等适用检查；不等于完整求解器验证 |
| 开发基础 | 原 ZIP 的 source_inventory 和审计工具 | original_source_manifest.json | 复用源码过滤、身份与基础审计；原框架未提供本项目电磁算子 |
| 数值 / API 文档 | knowledge/references/ELECTROMAGNETICS.md | 已列出实际来源及限制 | 参考 Yee、CSR 与 CUDA API；未执行 Meep 或 SciPy 交叉验证 |

项目 reference/ 保存入口和来源说明，共用实际参考在 agent/，没有复制多个含糊版本。实际命令与 CPU 证据见下节；NVIDIA 编译器、设备和外部电磁求解器未在本机验证。

## 4. 实现与接入

输入与任务参数 → 连续布局和设备准备 → 已登记 baseline / candidate → 独立输出 → 正确性对照与配对计时。

主要实现：NumPy 逐行归约基线和 segmented 候选；CUDA 复用 CuPy 稀疏库作为基线，融合候选每线程一行。 性能对照使用登记的数组/库基线，不使用慢速循环 oracle。CLI 通过 `python -m agent` 调用，统一候选内部接口为 `run(arrays, params)`，不承诺外部求解器接口兼容。

| 层次 | 实际文件 | 作用 | 参考及限制 |
| --- | --- | --- | --- |
| 调用 | agent/workflow.py、projects/csr_spmv/bench/benchmark.py | 任务执行与本算子性能脚本 | 仅内置生成 workload |
| 注册 / 绑定 | agent/operators.py、backends.py、workloads.py | baseline/candidate、参数校验、布局、设备和 launch | 显式 NumPy / CUDA，不加载任意插件 |
| kernel | agent/operators.py、cuda_kernels.cu | CPU 数组与 CUDA 候选 | CUDA 目标机待验证 |
| 测试 | tests/test_operators.py、test_workflow.py、validation.py | 数值、物理、错误与流程 | CUDA 测试默认跳过，需目标机显式启用 |
| benchmark / 包入口 | bench/benchmark.py、tools/bench_operator.py、pyproject.toml | 配对计时复用与 Python 包入口 | 未执行包安装或外部模型/求解器集成 |

依赖、调用示例见项目 README 和 bench/README.md。源码与修订记录见仓库 Git 历史；仓库地址和发布范围见 docs/REPOSITORY.md。

## 5. 正确性和集成验证

| 验证项 | 命令 / 证据 | 结果 | 未覆盖项 |
| --- | --- | --- | --- |
| CPU 实际导入 / 入口 | python -m agent 与 bench/benchmark.py --backend numpy | 已通过实际运行 | 未执行 pip 安装；没有 NVIDIA NVRTC 编译 |
| 独立 reference 与物理 | [CPU 归档结果](../../../../docs/checks/cpu-examples/csr_spmv/result.json) 的 baseline_validation / trial validation | 所列用例通过 | 非完整地球物理求解器对照 |
| 边界、dtype、布局和错误 | [unittest.txt](../../../../docs/checks/unittest.txt) | 总体 16 通过、1 CUDA 项跳过 | 极长行、高动态范围与实际材料需追加验收 |
| 真实调用和回归 | 内置 CLI / [bench-smoke](../../../../docs/checks/bench-smoke.txt) | 三类算子 CPU 入口完整跑通 | 外部 FEM/FDTD 框架入口未接入 |
| NVIDIA 环境 | [cuda-doctor.txt](../../../../docs/checks/cuda-doctor.txt) | 明确报告不可用 | GPU/BDF、驱动、NVRTC、正确性和性能未测 |

实际复用本机现有 Python：`/Library/Developer/CommandLineTools/usr/bin/python3`；NumPy `2.0.2`，实际路径 `/Users/yunpeng/Library/Python/3.9/lib/python/site-packages/numpy/__init__.py`。未创建新 Python 环境，未执行 editable 安装；没有可记录的本机 CUDA 动态库或物理 GPU 映射。

## 6. 基础性能

以下只引用已归档 CPU 串行运行，单位 ms，具体 seed、shape、dtype、warmup、repeats、batch、随机顺序与原始样本均在 [result.json](../../../../docs/checks/cpu-examples/csr_spmv/result.json)。小规模 CPU 结果不能外推 NVIDIA 收益。

| workload | 候选 | baseline 中位 host ms | candidate 中位 host ms |
| --- | --- | ---: | ---: |
| (129, 7)/complex64/seed=20261216 | segmented | 0.173597 | 0.004792 |
| (257, 11)/complex64/seed=20261217 | segmented | 0.356319 | 0.009528 |

| 指标 | 数值 / 证据 | 状态与范围 |
| --- | --- | --- |
| 同步 host 时间 | 上表及原始 samples | CPU 已测；包含输出分配和正常调用，不含 reference 与准备 |
| CUDA event 时间 | 无 | NVIDIA 未执行 |
| cycles / 实际频率 / 换算时间 | 无 | 未采集，不从 host 时间换算 |
| 硬件带宽 / 显存峰值 | 无 | 未采集 |
| AI / 逻辑流量 / 工作集 | 无 | 本次未量化，不冒充硬件测量 |

原样本、波动和收益约束以实际记录为准。独占性和目标 GPU 占用未在本机确认，不能据本表宣称 GPU 加速；首版未达到某一加速门槛也不等于正确性失败。

## 7. 评审、讲解与后续

- 独立逐文件开发代码评审：未执行；脚本验证和报告自查不替代独立代码评审，暂无独立 review 报告可引用。
- 讲解 / 用户理解：未进行本算子的逐机制讲解，未记录用户理解确认。
- 正式采纳：未记录；CPU 搜索推荐不是正式基线批准。
- 后续：目标 NVIDIA 环境完成编译、数值与配对性能，接入实际求解器时补物理和调用验收；未知设备型号由目标机 doctor 检测。
- 原始完整运行留本机 runs/；Git 保留所选 CPU JSON 与检查摘要，未伪装成完整 GPU 证据。

## 8. 集成与发布记录

| 项目 | 实际记录 / 证据 |
| --- | --- |
| 仓库 / remote / 目标分支 | yunpeng23/EM-Kernel-Agent，origin 指向同名私有仓库，分支 main；见 docs/REPOSITORY.md |
| 已审核候选身份 / main 起点 | 未正式采纳；源码身份见第 1 节，首次仓库无既有 main 提交 |
| 正式仓编译 / 包和动态库 | 未执行 NVIDIA 编译或真实求解器集成 |
| 模块单测 / 性能复核 | 17 项中 16 通过、1 CUDA 跳过；bench CPU smoke 通过；链接见第 5 节 |
| pre-commit / 格式检查 | 当前无 pre-commit 配置；AST 审计及暂存差异检查完成，不冒充编译 |
| 提交 / rebase / 冲突 | 初始开发版本纳入本仓库 Git 历史；无已有上游需 rebase |
| 最终 commit / push | 精确版本与推送状态以实际 Git 历史和远端 main 引用为准；本报告不填写自身提交 SHA |
| 合并 / 正式基线 | 未执行 |

用户已授权将项目发布到本人仓库，此授权不等于 NVIDIA 验证通过；发布时保留上述未验证范围。阶段与版本事实以实际发布记录为准。

## 开发报告提示词

```text
整理 projects/csr_spmv/reports/develop/development-01.md 时，读取开发任务、实际源码和对应原始证据。
按完整开发报告模板更新原章节，保留来源、版本、接口、验证、性能、独立评审与发布范围。
不得把 CPU 检查、脚本报告或仓库推送写成 NVIDIA 已验证；只有实际执行或真实决定发生后才更新相应状态。
```
