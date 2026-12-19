# Git 仓库与发布范围

算子发布的目标是独立仓库 `frameworks/EM-Kernel-Lib`，远端为 `yunpeng23/EM-Kernel-Lib`。发布前核对仓库根目录、推送地址和已审源码身份，使用 `git -C frameworks/EM-Kernel-Lib` 提交及推送。同步 Agent 项目或其子模块指针需要单独授权推送。

| 仓库 | 维护范围 | 分支 |
| --- | --- | --- |
| [EM-Kernel-Lib](https://github.com/yunpeng23/EM-Kernel-Lib) | 正式算子、调用、注册、测试、测量入口及独立打包 | main |
| [EM-Kernel-Agent](https://github.com/yunpeng23/EM-Kernel-Agent) | 工作流程、执行器、实验、报告、知识库及算子库子模块指针 | main |

两个仓库均为私有仓库。使用子模块的 Agent 版本可通过以下命令恢复，需同时具备两个仓库的读取权限。

```bash
git clone --recurse-submodules https://github.com/yunpeng23/EM-Kernel-Agent.git
cd EM-Kernel-Agent
git submodule status
git -C frameworks/EM-Kernel-Lib remote get-url --push origin
git -C frameworks/EM-Kernel-Lib rev-parse HEAD
git -C frameworks/EM-Kernel-Lib ls-remote origin refs/heads/main
```

单独使用算子时直接克隆 EM-Kernel-Lib。子模块更新后可能处于分离 HEAD 状态，开发前核对工作分支，保护已有改动。发布记录写明算子仓提交与远端分支，Agent 提交仅作工作区追溯。

二维标量横电算子已在 RTX 4060 Ti 上完成 CUDA 数值验证和单版本性能测量，范围及限制见[开发报告](../projects/fdfd/scalar_transverse_electric_2d/reports/develop/development-01.md)。源码发布、独立评审、人工采纳和 GPU 验证是不同事实，不从推送推断验收。

完整本机 runs 不随 Git；文档中仅引用证据位置，归档规则见 [IMPLEMENTATION.md](IMPLEMENTATION.md)。其他机器准备独立环境后按 [SERVER_UPDATE.md](SERVER_UPDATE.md)核对真实任务与目标设备。
