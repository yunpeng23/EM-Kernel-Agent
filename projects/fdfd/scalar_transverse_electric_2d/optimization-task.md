# 二维标量横电算子优化任务书

## 0. 任务信息与确认状态

v3 · 2026-12-19 · **已确认**。项目 `projects/fdfd/scalar_transverse_electric_2d`，optimize / standalone，优先级 0。关联 [开发任务书 v3](development-task.md)、[开发交付](reports/develop/development-01.md) 和 [开发评审](reports/develop/development-review-01.md)。

用户要求仅编写本版任务书。以下明确区分已有事实、建议方案和待确认事项。优化、最终采纳及发布分别授权。

## 1. 优化目标与范围

建议在本机 RTX 4060 Ti 上改善已发布的周期二维频域标量 TE 算子稳态调用性能，覆盖与开发 bench 一致的小、中、大三档。

| 规格 | shape (nx,nz) | dtype | seed |
| --- | --- | --- | --- |
| 小 | 512×512 | complex64 | 20261216 |
| 中 | 2048×2048 | complex64 | 20261217 |
| 大 | 4096×4096 | complex64 | 20261218 |

C 连续、设备常驻，按框架 workloads.py 生成复正态场、均匀随机电导率 [0,0.5) 及介电系数 [1,4)。spacing=(0.7,1.3)，omega=0.8，mu=1.2。保持 complex128 接口及其正确性，性能验收限定 complex64。收益及退化见第 8 节。瓶颈尚待分析，分析报告在获准执行后生成。

## 2. 已验证版本与基线

| 身份 | 依据 |
| --- | --- |
| 原始发布基线 | 独立仓库 yunpeng23/EM-Kernel-Lib，main，提交 f5b75c1cb63dd00b36c2842244533e40e18d707d，CUDA 默认实现 cuda_b256 |
| 源码位置 | ../../../frameworks/EM-Kernel-Lib/，本地 HEAD 与 origin/main 跟踪引用一致，工作树干净。远端发布事实来自开发报告第 7 节 |
| 独立 reference | 框架 test/fdfd/test_scalar_transverse_electric_2d.py 中 cpu_reference，test/validation.py 的 Fourier 检查 |
| 首轮父版本 | 固定上述发布版本及 cuda_b256。后续父版本可以是通过验证的候选，但原始发布基线整个任务保持冻结 |
| 候选 | 已登记 cuda_b64、cuda_b128、cuda_b512，及经确认范围内的新机制。具体候选 ID 待分析后建立 |

关键文件当前 SHA-256（相对算子库根目录）：

| 文件 | SHA-256 |
| --- | --- |
| src/fdfd/scalar_transverse_electric_2d.cu | 7301acc41747d32602c0c4c7c91af291162b932870f746732d0a9739b55cbcd5 |
| ops/fdfd/scalar_transverse_electric_2d.py | daf64c0d1b4f959e659760a1760f904c8625bc38be758a4c580ee746bad97808 |
| test/fdfd/test_scalar_transverse_electric_2d.py | c7195519eef7604d3a5d4d29c6e3347755cef3272fed58591984b0cf0898e44e |
| registry/fdfd/scalar_transverse_electric_2d.py | 81ec07f2b3426df587631c240b0c172b9215756a2c36defb9c0f1715a5f3c920 |

已有 [check-04](runs/check-04/) 和拆仓复验支持开发正确性。执行前重新固定完整文件清单、实际导入路径并验证冻结基线。当前 agent/workflow.py 取登记首项 array_roll 作为基线，与发布默认实现不一致，详见第 6、10 节。

## 3. 固定数学与接口契约

沿用开发任务书第 2–3 节及 [算子契约](../../../knowledge/OPERATORS.md)。场沿 y 不变，$u=E_y(x,z)$，时间因子 $e^{+i\omega t}$，各向同性材料且磁导率恒定为正。

$$
(Au)_{i,k}=-\frac{u_{i-1,k}-2u_{i,k}+u_{i+1,k}}{\Delta x^2}
-\frac{u_{i,k-1}-2u_{i,k}+u_{i,k+1}}{\Delta z^2}
+(i\omega\mu\sigma_{i,k}-\omega^2\mu\epsilon_{i,k})u_{i,k}.
$$

两轴分别等距、周期取模，轴长 1 或 2 时仍计入两个邻点。样本归一化。SI 下 u 为 V/m，网格 m，omega 为 rad/s，mu 为 H/m，sigma 为 S/m，epsilon 为 F/m，Au 为 V/m³。调用方保证有限材料、电导率非负及介电常数为正。

公开入口 `emkernels.fdfd.scalar_transverse_electric_2d(u, sigma, epsilon, spacing, omega, mu, *, backend=None, implementation="default")`。输入同形、非空、C 连续，末轴连续，同设备，complex64 对应 float32 材料、complex128 对应 float64。输出同形同精度且独立分配，输入不变。当前 stream，主机读取前同步。保留原错误检查、有限负频率的直接接口行为及任务层非负频率要求。显式 CUDA 不回退 CPU。正常输入产生非有限结果判失败。容差见第 7 节。

## 4. 已有实现与性能证据

- array_roll、array_slices 为数组实现，cuda_b64/128/256/512 共用融合五点差分核，每线程一个输出，64 位线性索引，周期邻点与材料项融合。
- 开发 [run-03](runs/run-03/) 对 cuda_b256 的三档输入进行了参考校验、单版本 CUDA event、同步 host 和 CUPTI 核时间采样。详细指标见开发报告第 6 节，历史样本仅用于了解量级。优化收益需要重新配对。
- 小规格普通计时有离群慢样本，大规格核时间波动明显。GPU 独占性未确认。逻辑访存带宽超过显存峰值可以源于重复计算邻点字节，实际 DRAM 流量、缓存命中率及硬件利用率缺乏计数器证据。
- NCU 历史返回 ERR_NVGPUCTRPERM。尚未证明内存、索引、launch、寄存器或计算吞吐是主要瓶颈。

### 相似项目与参考资料

| 项目 / 文档 | 版本 / 证据位置 | 借鉴方向 | 适用差异 |
| --- | --- | --- | --- |
| gprMax | 93d2c2ba558892c6637b15e786cf7894efc9c373，[静态调研](../../../knowledge/strategies/TE2D_UPSTREAM.md) | 无别名约束、连续索引及编译特化 | FDTD 更新，周期 FDFD 需独立验证 |
| Meep | d577ae17f863c519e4600f674c1935738ecd2ebd，同上 | 条件分派与预计算成本分析 | 默认频率非零、材料连续随机，零频和材料表特例不适用 |
| 本地策略与测量规范 | [知识索引](../../../knowledge/index.md)、[测量协议](../../../docs/KERNEL_MEASUREMENT.md) | 可证伪瓶颈假设、配对计时 | 上游机制尚无本机收益证据 |

## 5. 目标硬件与软件环境

历史实际环境见 [doctor](runs/check-04/doctor.json)。WSL Ubuntu 22.04，RTX 4060 Ti 8 GB，AD106，计算能力 8.9，BDF 0000:01:00.0，逻辑设备 0。长期 venv 为 /home/yunpeng/envs/em-kernel，Python 3.10.12、NumPy 2.2.6、CuPy 13.6.0、driver API 13030、runtime 12090、NVRTC 12.6。历史 NCU 2024.3.2，CUPTI 13.3.75。执行阶段复核实际包来源、editable 或 wheel、驱动、设备映射、空闲显存、占用、stream 与计数器权限。沿用现有环境。

## 6. 优化方向与修改范围

**建议授权范围**：

- 依次分析 block size、索引计算及边界分派、无别名访问声明、常量计算复用、访存与缓存复用（包括共享内存 tile）。按实测与反证排序，每轮一个主要机制，组合版本独立验证。保留任意合法尺寸的通用路径及两种精度。
- 只在实验框架副本的同名 src/fdfd、include/fdfd、ops/fdfd、registry/fdfd 中修改本算子，可增加针对性测试与测量入口。保持独立参考及原容差；正式发布库待采纳与发布授权后更新。
- 当前通用执行器固定首项基线。建议允许最小范围修改 agent/workflow.py 与 frameworks/EM-Kernel-Lib/workloads.py 的通用配置和基线选择逻辑，增加显式 baseline 字段并保留旧任务默认行为，同时回归受影响的公共流程测试。该字段当前 schema 不支持，须先实现并验证后写入 JSON。不得把 cuda_b256 写死在通用 agent 中。
- 不改变物理模型、公开签名、输出分配契约或其他算子。材料预处理缓存、新接口、跨算子融合、精度降低及特殊材料模型须另行复审。

候选方案在 candidates/candidate-XX/README.md，实验源码在 experiments/experiment-optimize-XX/，组合编号升序去重，修订后缀同步。实验与评审使用候选目录内 experiment-XX.md、review-XX.md。实际运行证据按 runs/check-XX、runs/run-XX 独立递增，运行目录记录实际源码身份，不复制源码。

## 7. 正确性与性能验证方案

- 每个基线、父版本和候选先运行固定集及真实入口检查。两种精度覆盖 (1,1)、(2,7)、(9,5)，seed 719–721；complex128 再验 (8,10) 的 (0,0)、(2,3)、(4,5) Fourier 模式。补充非整块、非方形尺寸 (257,383) 及原有接口回归。三档实际性能规格逐一和独立 CPU 参考比较。校验 shape、dtype、有限性、输入不变及输出独立。单精度 rtol=atol=3e-5，双精度均为 2e-12。
- 通过后按相同输入、设备、stream、分配和计时窗口配对。每版预热 5 次，随机顺序 9 轮，每轮每版 batch=10；保存原始顺序、样本及波动。CUDA event 为主指标，同步 host 单列，包含输出分配，排除上传、首次 JIT 与正确性验证。
- 获准后使用 python -m agent optimize --task projects/fdfd/scalar_transverse_electric_2d/optimization-task.json，先确保显式发布基线设置生效。框架 benchmark/fdfd/bench_scalar_transverse_electric_2d.py 用于单版本诊断。
- 独立 CUPTI 或 NCU 采集核时间；多核调用记录完整 launch 序列与同口径成本。普通配对时间与 profiler 时间分别保存。记录有效带宽、有效计算强度、有效算力及参考峰值比。延续开发约定 complex64 每点 56 B、28 FLOP，算法强度 0.5 FLOP/B；统一有用工作量分子。实际 DRAM 带宽、硬件计算强度及算力、带宽、SM 利用率在 NCU 可用时采集，不用逻辑带宽推导真实硬件利用率。计数器受限时注明未测。
- 记录源码路径、哈希、任务、环境、测试、构建及原始样本。最终核对真实公开调用及打包路径。核函数与整算子分别比较，禁止跨窗口计算收益。

## 8. 收益与退化验收条件

建议沿用 JSON 门槛，三档等权。CUDA event 配对比值的对数中位数取指数作为各规格加速比，三档几何平均至少 1.05，500 次 bootstrap 的描述性 95% 区间下界大于 1；每规格配对耗时退化至多 5%（配对加速比至少 1/1.05）。同步 host 及核时间辅助解释，保留各规格基线和候选耗时、波动与原始样本。最终推荐前独立复测一次，同样满足门槛。证据不足、正确性失败、无收益分别记录；没有合格候选则保留发布基线。

分析集中在 analysis/optimization-analysis-01.md；使用模板记录候选、独立评审及 reports/optimize/ 汇总，性能测试部分列配对加速比。正式采纳、讲解（可选）和发布按用户实际决定。原始 runs 默认不随 Git；源码、任务及证据索引可供恢复。

## 9. 预算与停止条件

**建议** 整轮 120 分钟，包含准备、分析、实现、验证、采样、诊断、复验和整理。每次执行器调用最多 600 秒，最多 5 个候选；整轮最多 12 个候选变体（含参数与组合），最多 6 轮，每个候选最多一次完整检查，允许一次因环境问题的补验，最终入选版本独立复测一次。NCU/CUPTI 诊断最多 6 次独立采集，费用 0。

同一份确认任务书内持续循环分析、实现及配对实验。达到验收门槛后仍可在剩余预算内探索；连续三个主要机制无可信收益且无新的有依据方向、方向用尽、预算耗尽或用户停止时汇总评审。冻结基线验证失败或环境阻塞时暂停相关工作并保存恢复位置。阶段间检查剩余预算，原生调用不能抢占。每次新 run 关联上一轮证据。

## 10. 风险、配置差异与待确认项

当前 JSON 保留原样，以下为已确认的变更方案，在启动优化后执行。

| 项目 | 当前 CUDA JSON / 执行器 | 建议 |
| --- | --- | --- |
| 基线 | 首项 array_roll，schema 无显式 baseline | 增加通用 baseline 字段并指定 cuda_b256，核对实际结果 identity |
| cases | [257,383]、[512,512] | [512,512]、[2048,2048]、[4096,4096]，原非方形规格保留正确性检查 |
| candidates | 未指定，默认遍历登记项 | 首轮显式 cuda_b64、cuda_b128、cuda_b512，后续按实际候选更新 |
| dtype、seed、采样 | complex64、20261216、5/9/10 | 保留 |
| acceptance | 1.05、0.05 | 保留，独立复测另计 |
| budget | 单次 5 候选、600 秒 | 保留，另按第 9 节累计整轮预算 |
| device | 未指定 | 复核逻辑设备 0 对应目标 BDF 后固定 |
| CPU JSON | numpy、17×23 和 32×31 | 原样供辅助检查，不作为 GPU 收益证据 |

人工确认事项（2026-12-19 用户回复“这四项都确认”）：

1. 是否接受发布融合核 cuda_b256 作为固定基线，及显式基线选择所需的最小公共执行器/schema 修改和回归范围？
2. 是否接受三档负载、保持两种精度正确性及第 6 节自主探索范围？
3. 是否接受 5% 几何平均收益目标、单规格至多 5% 退化、独立复测及整轮预算/停止条件？
4. 若 NCU 权限仍受限，是否接受普通配对计时和 CUPTI 核时间及有效性能计算作为本次性能证据，真实硬件指标保留未测？

风险包括大规格显存占用、计时波动、索引特化适用范围与寄存器压力。按候选实际检查资源、正确性、尾块及非方形规格；无法满足时回退父版本或冻结基线。未覆盖完整求解器、非周期边界、非均匀网格、真实地质材料、变磁导率或长期物理稳定性。

## 11. 人工审查与确认记录

| 版本 / 日期 | 审查意见与修订 | 实际确认时间、范围及依据 | 状态 |
| --- | --- | --- | --- |
| v1 / 2026-12-17 | 按模板重整，移除无关 CSR 格式约束 | 尚未确认 | 历史草稿 |
| v2 / 2026-12-18 | 迁移至 EM-Kernel-Lib 分类目录，核对新调用路径 | 尚未确认 | 历史草稿 |
| v3 / 2026-12-19 | 依据已发布开发版本重写，更新基线、负载、连续迭代范围、验收与预算 | 2026-12-19，用户明确回复“这四项都确认”，确认第 10 节全部四项及对应范围、验收和预算 | 已确认 |

本版任务书已获人工确认。按 [优化阶段提示词](../../../workspace/templates/optimization/optimization_prompts.md)第 2 节单独启动。范围、契约、基线、预算或验收变化时暂停相关工作，保留历史记录并提交新版复审。

## 12. 后续候选实验授权

2026-12-19 用户明确要求“执行完新的候选”，本批范围为 candidate-06 至 candidate-20。承接原数值契约、冻结发布基准及验收门槛，按十五个候选逐项完成；六轮旧预算已结束，本批按原每次 600 秒及 120 分钟总预算执行，候选数扩展为 15，必要的父版本对照和入选独立复测另行记录。采用独立发布包加载基准，记录双方源码文件哈希。
