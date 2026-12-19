#include "fdfd/scalar_transverse_electric_2d.cuh"

extern "C" __global__ void scalar_transverse_electric_2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long nx, long long nz, R dx, R dz, R omega, R mu) {
    long long q = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    __shared__ C row[256];
    const int t = threadIdx.x;
    if (q < nx * nz) row[t] = u[q];
    __syncthreads();
    if (q >= nx * nz) return;
    long long i = q / nz, k = q % nz;
    long long im = (i == 0 ? nx - 1 : i - 1) * nz + k;
    long long ip = (i + 1 == nx ? 0 : i + 1) * nz + k;
    long long km = i * nz + (k == 0 ? nz - 1 : k - 1);
    long long kp = i * nz + (k + 1 == nz ? 0 : k + 1);
    const C center = row[t];
    const C left = t && km == q - 1 ? row[t - 1] : u[km];
    const C right = t < 255 && kp == q + 1 ? row[t + 1] : u[kp];
    C lap = (u[im] - R(2) * center + u[ip]) / (dx * dx)
          + (left - R(2) * center + right) / (dz * dz);
    out[q] = -lap + C(-omega * omega * mu * eps[q], omega * mu * sigma[q]) * center;
}
