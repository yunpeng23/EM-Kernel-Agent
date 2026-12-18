# Git 仓库与发布范围

项目名称与本地根目录：`EM-Kernel-Agent`。GitHub 账号：`yunpeng23`。

- 仓库：[yunpeng23/EM-Kernel-Agent](https://github.com/yunpeng23/EM-Kernel-Agent)
- 可见性：私有；目标分支：`main`。
- origin：`https://github.com/yunpeng23/EM-Kernel-Agent.git`。
- 精确源码版本以实际 Git 提交和远端 main 引用为准，可用下列命令核对。

```bash
git clone https://github.com/yunpeng23/EM-Kernel-Agent.git
cd EM-Kernel-Agent
git rev-parse HEAD
git log -1 --oneline
git ls-remote origin refs/heads/main
```

仓库包含源码、任务、完整流程与规范、模板、分类知识库和必要检查摘要。排除凭据、环境、缓存、无关归档和临时 runs。

二维标量横电算子已在 RTX 4060 Ti 上完成 CUDA 数值验证和单版本性能测量，范围及限制见[开发报告](../projects/fdfd/scalar_transverse_electric_2d/reports/develop/development-01.md)。源码发布、独立评审、人工采纳和 GPU 验证是不同事实，不从推送推断验收。

完整本机 runs 不随 Git；文档中仅引用证据位置，归档规则见 [IMPLEMENTATION.md](IMPLEMENTATION.md)。其他机器准备独立环境后按 [SERVER_UPDATE.md](SERVER_UPDATE.md)核对真实任务与目标设备。
