# 本地实验源码

保留原 experiments/ 设计。需要并存对照的独立机制可放 optimize-01/ 等工作副本；同机制小修继续原目录。使用 tools/prepare_framework_workspace.py 创建不覆盖旧目录的本地源码副本。

首批共用实现目前直接位于 agent/，执行器运行时在 runs/<ID>/source/agent/ 保存被测快照。实验副本不会被动态执行，需由 agent 评审后显式接入 operators.py；避免将任意目录作为可执行插件。没有交接包或传输阶段。
