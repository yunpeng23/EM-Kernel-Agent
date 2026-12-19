# 框架配置与本地接入

[EM-Kernel-Lib 独立算子框架](EM-Kernel-Lib/README.md)是独立 Git 子模块，按数值方法与算子全名组织调用、源码、测试和注册。算子发布的目标是独立仓库 `frameworks/EM-Kernel-Lib`，远端为 `yunpeng23/EM-Kernel-Lib`。发布前核对仓库根目录、推送地址和已审源码身份，使用 `git -C frameworks/EM-Kernel-Lib` 提交及推送。同步 Agent 项目或其子模块指针需要单独授权推送。

frameworks/configs/em-kernels.json 描述本地算子实现，不触发克隆、环境创建或远端执行。后续接入真实 FEM/FDTD 求解器时，可在此登记源码、版本、接口与测试入口，由同一 agent 显式接入。

实验布局、实际命令、源码清单与 Git 边界见 [FRAMEWORK_PROJECTS.md](../docs/FRAMEWORK_PROJECTS.md)。

## TE2D 外部源码参考

本地独立 Git 浅克隆，保留各自的 LICENSE 与历史身份。主仓库忽略工作树，仅记录来源与固定版本。仅用于静态阅读，未作为依赖安装、构建、运行或接入任务执行器。跨机器按下表恢复。

| 本地目录 | 上游与版本 | 入口 |
| --- | --- | --- |
| gprMax | [gprMax/gprMax](https://github.com/gprMax/gprMax/tree/93d2c2ba558892c6637b15e786cf7894efc9c373) | gprMax/cuda_opencl/ |
| meep | [NanoComp/meep](https://github.com/NanoComp/meep/tree/d577ae17f863c519e4600f674c1935738ecd2ebd) | src/step_generic.cpp、src/structure.cpp |

在主仓库根目录、目标目录不存在时，使用下列 Bash 函数只取指定提交。上游版本变更需重新核对[策略与适用条件](../knowledge/strategies/TE2D_UPSTREAM.md)。

```bash
checkout_em_reference() {
    local dir="frameworks/$1"
    test ! -e "$dir" &&
    git init "$dir" &&
    git -C "$dir" remote add origin "https://github.com/$2.git" &&
    git -C "$dir" fetch --depth 1 origin "$3" &&
    git -C "$dir" checkout --detach "$3"
}
checkout_em_reference gprMax gprMax/gprMax 93d2c2ba558892c6637b15e786cf7894efc9c373
checkout_em_reference meep NanoComp/meep d577ae17f863c519e4600f674c1935738ecd2ebd
```
