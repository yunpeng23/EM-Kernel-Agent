// Fused CUDA candidates. REAL_TYPE is substituted with float or double by RawKernel.
#include <cupy/complex.cuh>
typedef REAL_TYPE R;
typedef complex<R> C;

extern "C" __global__ void csr_spmv(
    const C* data, const long long* indices, const long long* indptr,
    const C* x, C* out, long long rows) {
    long long row = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (row >= rows) return;
    C sum(0, 0);
    for (long long k = indptr[row]; k < indptr[row + 1]; ++k)
        sum += data[k] * x[indices[k]];
    out[row] = sum;
}

extern "C" __global__ void te2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long nx, long long nz, R dx, R dz, R omega, R mu) {
    long long q = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= nx * nz) return;
    long long i = q / nz, k = q % nz;
    long long im = (i == 0 ? nx - 1 : i - 1) * nz + k;
    long long ip = (i + 1 == nx ? 0 : i + 1) * nz + k;
    long long km = i * nz + (k == 0 ? nz - 1 : k - 1);
    long long kp = i * nz + (k + 1 == nz ? 0 : k + 1);
    C lap = (u[im] - R(2) * u[q] + u[ip]) / (dx * dx)
          + (u[km] - R(2) * u[q] + u[kp]) / (dz * dz);
    out[q] = -lap + C(-omega * omega * mu * eps[q], omega * mu * sigma[q]) * u[q];
}

__device__ long long prev(long long q, int axis, long long nx, long long ny, long long nz) {
    long long stride = axis == 0 ? ny * nz : (axis == 1 ? nz : 1);
    long long length = axis == 0 ? nx : (axis == 1 ? ny : nz);
    return (q / stride) % length == 0 ? q + (length - 1) * stride : q - stride;
}

extern "C" __global__ void yee_e(
    const R* e, const R* h, const R* sigma, const R* eps, R* out,
    long long nx, long long ny, long long nz, R dx, R dy, R dz, R dt) {
    long long id = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    long long volume = nx * ny * nz;
    if (id >= 3 * volume) return;
    int c = id / volume, b = (c + 1) % 3, d = (c + 2) % 3;
    long long q = id % volume;
    R spacing[3] = {dx, dy, dz};
    R curl = (h[d * volume + q] - h[d * volume + prev(q, b, nx, ny, nz)]) / spacing[b]
           - (h[b * volume + q] - h[b * volume + prev(q, d, nx, ny, nz)]) / spacing[d];
    R loss = sigma[id] * dt / R(2);
    out[id] = ((eps[id] - loss) * e[id] + dt * curl) / (eps[id] + loss);
}
