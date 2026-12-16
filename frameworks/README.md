# 框架配置与本地接入

保留原 frameworks/configs/ 结构。em-kernels.json 描述当前本地算子实现，不触发克隆、环境创建或远端执行。后续接入真实 FEM/FDTD 求解器时，可在此登记源码、版本、接口与测试入口，由同一 agent 显式接入。

实验布局、实际命令、源码清单与 Git 边界见 [FRAMEWORK_PROJECTS.md](../docs/FRAMEWORK_PROJECTS.md)。
