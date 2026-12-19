# 本地框架与实验工作区

`frameworks/` 组织框架接入配置，每个算子项目分别管理实验工作线与源码清单。实验是当前 agent 的本地可编辑副本。二维标量横电算子由 `frameworks/EM-Kernel-Lib/` 提供，公共执行器位于 `agent/`，布局配置在 `frameworks/configs/em-kernels.json`。

## 1. 目录职责

| 位置 | 内容 |
| --- | --- |
| `frameworks/` | 外部框架/求解器接入说明与配置，不默认内置完整框架 |
| `projects/<算子>/experiments/` | 需要并存的 develop/optimize 工作副本 |
| `analysis/`、`candidates/` | 瓶颈、机制、父版本、实验与结论索引 |
| `frameworks/EM-Kernel-Lib/benchmark/` | 算子性能脚本，原始结果不混放这里 |
| `runs/` | 被测源码位置与文件哈希、任务和原始样本，不保存源码副本 |
| `reports/develop/`、`reports/optimize/` | 阶段汇总、评审及可选讲解 |

## 2. 创建实验：实际命令

```bash
python tools/prepare_framework_workspace.py --operator fdfd.scalar_transverse_electric_2d --experiment experiment-develop-01
python tools/prepare_framework_workspace.py --operator fdfd.scalar_transverse_electric_2d --experiment experiment-optimize-01 --source /absolute/path/to/source
```

二维标量横电算子默认复制 `frameworks/EM-Kernel-Lib/`，支持旧名称 te2d。工具创建：

```text
projects/fdfd/scalar_transverse_electric_2d/experiments/experiment-develop-01/
├── src/、ops/、test/ 等    框架源码与接口
└── source-manifest.json     起始来源、策略和逐文件 SHA256
```

experiments/ 及各实验目录不需要额外的 README。来源与初始哈希保存在实验根目录的 source-manifest.json，运行证据及实验关系由任务和报告记录。

目标已存在直接失败，不覆盖、不自动递增编号；目标不能位于被复制源码之内。复制失败清理此次新目标。工具只复制，不构建、安装、注册、测试或创建 Git 提交。

## 3. 源码清单与修改后的身份

`source-only-v1` 排除 .git、环境、缓存、build/dist、egg-info 和指定编译产物；具体集合见 `agent/source_inventory.py`。清单对文件原始字节做 SHA256，拒绝被纳入的符号链接/越界路径。不声称过滤器能识别所有大文件或敏感内容，提交前仍检查 diff。

起始 manifest 固定复制来源，不随工作树编辑自动更新；测试时另记实际身份。根目录 CLI 使用正式框架。测试已审阅的实验副本时，从仓库根目录启动独立进程，入口根据自身路径加载副本。运行结果的 framework_path 应指向对应实验根目录，result.json 中的 framework_files 与 source_files 分别记录框架和执行器的文件哈希。

```bash
python projects/fdfd/scalar_transverse_electric_2d/experiments/experiment-develop-01/benchmark/fdfd/bench_scalar_transverse_electric_2d.py --backend numpy
```

## 4. 工作线、命名与组合

同一工作线的小修继续原目录。独立机制需要并存才新建 develop-02 或 optimize-02。候选文档显式记录父版本、应用顺序和实际代码位置；编号大小不证明先后或优劣。

组合机制要建立独立身份，注明组成候选及顺序，重新验证正确性和配对性能，不能把单独加速直接相乘。可在分析记录使用排序且唯一的候选列表；当前复制工具不支持组合名称或自动合并，不能用不存在的参数伪装已接通。

## 5. 外部框架与 Git 边界

`frameworks/EM-Kernel-Lib` 是独立仓库，Agent 通过 Git 子模块固定其提交。算子版本以子模块中的提交哈希为准。实验目录仅供工作区开发和验证，发布时按授权将通过评审的改动合入算子库，核对独立仓库的 origin 和目标分支。详见[仓库与发布范围](REPOSITORY.md)。

外部框架可单独管理 Git 历史，记录 URL/commit、构建配置和实际加载路径。过滤后的源码副本不等于完整上游仓库和历史；运行所需依赖、子模块、生成文件需明确补齐。

本项目忽略环境、缓存与 runs，但没有整体忽略 experiments/frameworks。新增副本提交前检查是否误纳整份大框架、二进制或嵌套仓库；按任务选择必要源码或引用，不删除用户已有工作。

## 6. 当前未自动化部分

尚无任意框架构建适配、动态候选加载、自动 Git worktree、组合合并或自动设备部署。开发与接入由当前编码助手按 [DEVELOPMENT.md](DEVELOPMENT.md) 完成，测量使用 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)，记录按 [REPORTS.md](REPORTS.md)。
