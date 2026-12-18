# CUDA / CuPy 软件接口

适用：NVIDIA 后端和三个首批算子；整理日期 2026-12-16。状态：实现与官方 API 记录，CUDA 路径待真实设备验证。

`Backend('cuda')` 显式要求可用 CuPy/CUDA，无设备时报错。RawKernel 从 frameworks/EM-Kernel-Lib/src/ 下对应的 .cu 文件 编译，float/double 与 complex<float>/complex<double> 对应；索引和尺寸传 np.int64，实系数传匹配精度的 NumPy scalar。不开 fast math。

输入准备转为连续 C 布局；CUDA kernel 不接收任意 stride。传输、布局准备不计入性能。CSR 数组保持 int64，CuPy 库矩阵首次调用建立后复用；库内部可能采用兼容的索引表示。

同一当前 CUDA stream 上记录 event。首次编译和 warmup 在正式计时前，输出分配包含在计时内。不能把 event 窗口当单个核函数耗时，细节见 ../../docs/KERNEL_MEASUREMENT.md。

依赖包按 CUDA 版本选择 cupy-cuda12x 或 cupy-cuda13x。实际支持的 Python/CUDA 组合以所装版本和官方文档为准，不同时安装冲突包。

来源：[安装](https://docs.cupy.dev/en/stable/install.html)、[自定义 kernel 与 complex.cuh](https://docs.cupy.dev/en/stable/user_guide/kernel.html)、[性能测量](https://docs.cupy.dev/en/stable/user_guide/performance.html)。阅读文档不等于已在本项目 NVIDIA 环境运行。
