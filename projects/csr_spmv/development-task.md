# csr_spmv 开发任务与当前状态

## 目标与契约

开发可独立验证和真实调用的 csr_spmv 算子，目标 NVIDIA；精确定义见 [算子契约](../../knowledge/OPERATORS.md)。默认生成 workload 为归一化测试参数，未连接完整 MT/RMT 求解器。

## 已有实现与来源

现有实现共用 agent/reference.py、operators.py、backends.py 与 cuda_kernels.cu。独立 CPU reference 仅作正确性参考，性能 baseline 单独登记；资料来源见 knowledge/references/。

## 开发验收

核对实际入口、构建/加载、dtype、边界、独立 reference、物理解析检查、输入不变性及必要回归。CPU 范围与执行流程已有记录；NVIDIA NVRTC 编译、设备正确性和性能尚未执行，不能登记为目标设备开发验收全部完成。

## 产物与当前工作线

当前共享源码在 agent/；独立方案按需使用 experiments/develop-XX/，同工作线小修不复制。开发报告见 [development-01.md](reports/develop/development-01.md)，本机检查摘要见 [实现记录](../../docs/IMPLEMENTATION.md)。未知和未执行按实际状态更新，不假造用户确认。

## 优化与发布

需要优化时使用本项目 optimization-task.md 和对应 JSON，固定实际版本、workload、设备与预算。当前已有优化入口只覆盖已登记候选；发布记录须保留 GPU 待验证范围。跨机器通过 Git 同步任务、源码和文档，环境单独准备。

## 开发启动提示

读取 AGENTS.md、docs/DEVELOPMENT.md、kernel-develop 技能和本任务，检索已有实现，按授权继续第一个未完成开发步骤。先验证正确性与调用，首版不要求必须加速。
