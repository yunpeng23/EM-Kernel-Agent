# 候选机制

实际候选 ID 与机制以 agent/operators.py 和每次 result.json 为准。CPU 为切片差分或 segmented；CUDA 为融合 kernel 的 block 64/128/256/512。CSR GPU 基线优先复用 CuPy 稀疏库。

每个新主要机制可建立 candidate-01/README.md，链接 experiments/ 中实际源码、父版本和 runs/ 证据。多个 block size 是同一机制的参数搜索，不伪装成多个独立算法。尚未独立审查的机制不记录为用户采纳。
