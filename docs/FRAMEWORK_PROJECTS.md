# 本地框架与实验工作区

保留 `frameworks/`、每算子项目、实验工作线与源码清单设计。实验是当前 agent 的本地可编辑副本，不涉及交接。当前真实运行代码位于 `agent/`，布局配置在 `frameworks/configs/em-kernels.json`。

## 1. 目录职责

| 位置 | 内容 |
| --- | --- |
| `frameworks/` | 外部框架/求解器接入说明与配置，不默认内置完整框架 |
| `projects/<算子>/experiments/` | 需要并存的 develop/optimize 工作副本 |
| `analysis/`、`candidates/` | 瓶颈、机制、父版本、实验与结论索引 |
| `bench/` | 算子性能脚本，原始结果不混放这里 |
| `runs/` | 实际被测源码、任务和原始样本 |
| `reports/develop/`、`reports/optimize/` | 阶段汇总、评审和讲解 |

## 2. 创建实验：实际命令

```bash
python tools/prepare_framework_workspace.py --operator te2d --experiment develop-01
python tools/prepare_framework_workspace.py --operator te2d --experiment optimize-01 --source /absolute/path/to/source
```

`--operator` 只接受 csr_spmv/te2d/yee_e；`--experiment` 必须匹配 develop- 或 optimize- 后接至少两位数字。默认 source 是本项目 `agent/`。工具创建：

```text
projects/te2d/experiments/develop-01/
├── source/                  源文件的相对布局
└── source-manifest.json     起始来源、策略和逐文件 SHA256
```

目标已存在直接失败，不覆盖、不自动递增编号；目标不能位于被复制源码之内。复制失败清理此次新目标。工具只复制，不构建、安装、注册、测试或创建 Git 提交。原来的 --project/--stage/--candidate 不是本工具参数。

## 3. 源码清单与修改后的身份

`source-only-v1` 排除 .git、环境、缓存、build/dist、egg-info 和指定编译产物；具体集合见 `agent/source_inventory.py`。清单对文件原始字节做 SHA256，拒绝被纳入的符号链接/越界路径。不声称过滤器能识别所有大文件或敏感内容，提交前仍检查 diff。

起始 manifest 固定复制来源，不随工作树编辑自动更新；测试时另记实际身份。运行器的快照仅覆盖当前 agent，不会自动切换到实验副本。不要把修改副本后运行默认 CLI 当作测到了副本；需先明确接入真实入口、验证实际 import，再采样。

## 4. 工作线、命名与组合

同一工作线的小修继续原目录。独立机制需要并存才新建 develop-02 或 optimize-02。候选文档显式记录父版本、应用顺序和实际代码位置；编号大小不证明先后或优劣。

组合机制要建立独立身份，注明组成候选及顺序，重新验证正确性和配对性能，不能把单独加速直接相乘。可在分析记录使用排序且唯一的候选列表；当前复制工具不支持组合名称或自动合并，不能用不存在的参数伪装已接通。

## 5. 外部框架与 Git 边界

外部框架可单独管理 Git 历史，记录 URL/commit、构建配置和实际加载路径。过滤后的源码副本不等于完整上游仓库和历史；运行所需依赖、子模块、生成文件需明确补齐。

本项目忽略环境、缓存与 runs，但没有整体忽略 experiments/frameworks。新增副本提交前检查是否误纳整份大框架、二进制或嵌套仓库；按任务选择必要源码或引用，不删除用户已有工作。

## 6. 当前未自动化部分

尚无任意框架构建适配、动态候选加载、自动 Git worktree、组合合并或自动设备部署。开发与接入由当前编码助手按 [DEVELOPMENT.md](DEVELOPMENT.md) 完成，测量使用 [KERNEL_MEASUREMENT.md](KERNEL_MEASUREMENT.md)，记录按 [REPORTS.md](REPORTS.md)。
