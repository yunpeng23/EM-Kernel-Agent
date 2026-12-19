#include "fdfd/scalar_transverse_electric_2d.cuh"

extern "C" __global__ void scalar_transverse_electric_2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long nx, long long nz, R dx, R dz, R omega, R mu) {
    long long q = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (q >= nx * nz) return;
    long long i = q / nz, k = q % nz;
    long long im = q - nz, ip = q + nz, km = q - 1, kp = q + 1;
    if (i == 0 || i + 1 == nx || k == 0 || k + 1 == nz) {
        if (!i) im = q + (nx - 1) * nz;
        if (i + 1 == nx) ip = k;
        if (!k) km = q + nz - 1;
        if (k + 1 == nz) kp = q - nz + 1;
    }
    C lap = (u[im] - R(2) * u[q] + u[ip]) / (dx * dx)
          + (u[km] - R(2) * u[q] + u[kp]) / (dz * dz);
    out[q] = -lap + C(-omega * omega * mu * eps[q], omega * mu * sigma[q]) * u[q];
}
