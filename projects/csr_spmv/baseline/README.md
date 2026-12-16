# 基线

数值参考：agent/reference.py 的 csr_spmv；性能基线由 agent/operators.py 的 candidates() 选择。独立 reference 仅作正确性检查，不是性能对照。

当前源码在仓库 agent/，每次运行在 runs/<ID>/source/agent/ 固定实际被测版本，文件哈希和基线 ID 在 result.json。此目录维护基线语义入口，不复制不断变化的源码冒充冻结基准。独立基线升级需重新验证。
