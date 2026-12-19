"""Synthetic CUDA calibration, independent of any operator registration."""
import statistics
import numpy as np

SOURCE = r"""
extern "C" __global__ void stream24(const float2* x,const float* a,const float* b,float2* y,int n) {
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i<n) y[i]=make_float2(x[i].x+a[i],x[i].y+b[i]);
}
extern "C" __global__ void arithmetic(const float2* x,float2* y,int n) {
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i>=n) return;
    float a=x[i].x,b=x[i].y;
    #pragma unroll 16
    for(int j=0;j<256;j++) {
        a=fmaf(a,1.0001f,0.001f);
        b=fmaf(b,1.0001f,0.002f);
    }
    y[i]=make_float2(a,b);
}
extern "C" __global__ void empty_launch() {}
"""


def calibrate(cp, mode, shape, settings):
    n = int(np.prod(shape))
    l2 = cp.cuda.Device().attributes['L2CacheSize']
    if mode == 'cache':
        n = min(n, l2 // 48)
    if not 0 < n < 2**31:
        raise ValueError('unsupported calibration size')
    args, work, unit = (), None, 'us'
    name, grid, block = 'empty_launch', (1,), (1,)
    if mode != 'launch':
        grid, block = ((n + 255) // 256,), (256,)
        x = cp.random.RandomState(42).random_sample((n, 2), dtype=cp.float32)
        y = cp.empty_like(x)
        if mode == 'compute':
            name, work, unit = 'arithmetic', n * 1024, 'GFLOP/s'
            args = (x, y, np.int32(n))
        else:
            name, work, unit = 'stream24', n * 24, 'GB/s'
            a, b = x[:, 0].copy(), x[:, 1].copy()
            args = (x, a, b, y, np.int32(n))
    kernel = cp.RawKernel(SOURCE, name)
    for _ in range(settings['warmup']):
        kernel(grid, block, args)
    if mode == 'compute':
        expected = cp.asnumpy(x[:128]).astype(np.float64)
        for _ in range(256):
            expected = expected * float(np.float32(1.0001)) + [0.001, 0.002]
        np.testing.assert_allclose(cp.asnumpy(y[:128]), expected, rtol=3e-5)
    elif mode != 'launch':
        if not cp.array_equal(y, x * 2):
            raise ValueError('invalid memory calibration')
    times = []
    for _ in range(settings['repeats']):
        start, end = cp.cuda.Event(), cp.cuda.Event()
        start.record()
        for _ in range(settings['batch']):
            kernel(grid, block, args)
        end.record()
        end.synchronize()
        times.append(cp.cuda.get_elapsed_time(start, end) * 1000 / settings['batch'])
    median = statistics.median(times)
    return dict(mode=mode, kernel=name, points=n if work else None, l2_bytes=l2,
                grid=grid, block=block, event_us=times, median_us=median,
                rate=work / median / 1000 if work else median, unit=unit,
                scope='warm batch event, effective rate only')
