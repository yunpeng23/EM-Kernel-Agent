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

仓库包含源码、任务、完整流程与规范、模板、分类知识库和必要检查摘要。排除凭据、环境、缓存、原始 ZIP 和临时 runs；原项目来源保留在 original_source_manifest.json，运行不依赖上级原 ZIP。

当前 CPU 测试通过；CUDA 测试需要显式启用且本机跳过，NVIDIA 编译、数值与性能仍待目标机器验证。源码发布、独立评审、人工采纳和 GPU 验证是不同事实，不从推送推断验收。

完整本机 runs 不随 Git；docs/checks/ 保存选定 CPU JSON 与检查摘要，历史路径说明见 [IMPLEMENTATION.md](IMPLEMENTATION.md)。其他机器准备独立环境后按 [SERVER_UPDATE.md](SERVER_UPDATE.md)核对真实任务与目标设备。
