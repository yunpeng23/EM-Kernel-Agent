#include "fdfd/scalar_transverse_electric_2d.cuh"

extern "C" __global__ void scalar_transverse_electric_2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long nx, long long nz, R dx, R dz, R omega, R mu) {
    const long long lane = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    const long long first = 2 * (lane / nz), k = lane % nz;
    if (first >= nx) return;
    C prev = u[(first ? first - 1 : nx - 1) * nz + k];
    C center = u[first * nz + k];
    #pragma unroll
    for (int step = 0; step < 2; ++step) {
        const long long i = first + step;
        if (i >= nx) break;
        const long long q = i * nz + k;
        C next = u[(i + 1 == nx ? 0 : i + 1) * nz + k];
        C left = u[k ? q - 1 : q + nz - 1];
        C right = u[k + 1 == nz ? q - nz + 1 : q + 1];
        C lap = (prev - R(2) * center + next) / (dx * dx)
              + (left - R(2) * center + right) / (dz * dz);
        out[q] = -lap + C(-omega * omega * mu * eps[q], omega * mu * sigma[q]) * center;
        prev = center;
        center = next;
    }
}
