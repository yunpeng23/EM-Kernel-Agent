# 开发与测量排错

适用：本项目；整理日期 2026-12-16。以下为排查步骤，不代表所有问题已复现。

| 现象 | 优先核对 | 验证方式 |
| --- | --- | --- |
| 找不到 agent | 当前目录是否项目根目录，Python 是否所选环境 | python -m agent list |
| CUDA unavailable | 是否实际 NVIDIA 机器、驱动和匹配 CuPy | doctor --backend cuda；不会回退 CPU |
| 首次候选慢 | JIT、稀疏库初始化是否 warmup 后再计时 | 原始样本和 measurement 配置 |
| TE 虚部符号错 | 时间约定与 sigma 质量项 | 常量/Fourier 解析检查 |
| Yee 边界错 | 分量交错、向后差分、轴顺序及长度 1/2 | 独立 reference 与 Fourier curl |
| CSR 空行异常 | reduceat 的非空行起点与最后空行 | all-empty 和 duplicate-empty 用例 |
| 性能接近噪声 | 设备占用、每规格配对差异与区间 | 保留 baseline 或补充测量 |
| 残留 .run.lock | 先确认旧控制端已结束 | 确认后手动清锁，不强制抢占 |

修复后记录实际环境、根因或尚未证实的假设、改动、复验和原始证据；不要将临时绕过写成已解决的通用结论。
