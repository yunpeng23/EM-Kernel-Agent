#include "fdfd/scalar_transverse_electric_2d.cuh"

extern "C" __global__ void scalar_transverse_electric_2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long rows, long long cols, R dx, R dz, R omega, R mu) {
    const unsigned int nx = rows, nz = cols;
    unsigned int q = (unsigned int)blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= nx * nz) return;
    unsigned int i = q / nz, k = q % nz;
    unsigned int im = (i == 0 ? nx - 1 : i - 1) * nz + k;
    unsigned int ip = (i + 1 == nx ? 0 : i + 1) * nz + k;
    unsigned int km = i * nz + (k == 0 ? nz - 1 : k - 1);
    unsigned int kp = i * nz + (k + 1 == nz ? 0 : k + 1);
    C lap = (u[im] - R(2) * u[q] + u[ip]) / (dx * dx)
          + (u[km] - R(2) * u[q] + u[kp]) / (dz * dz);
    out[q] = -lap + C(-omega * omega * mu * eps[q], omega * mu * sigma[q]) * u[q];
}
