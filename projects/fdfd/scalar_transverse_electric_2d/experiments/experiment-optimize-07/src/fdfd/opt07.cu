#include "fdfd/scalar_transverse_electric_2d.cuh"

extern "C" __global__ void scalar_transverse_electric_2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long nx, long long nz, R dx, R dz, R omega, R mu) {
    static_assert(sizeof(C) == 8 && sizeof(R) == 4, "complex64 only");
    const long long q = 2 * ((long long)blockIdx.x * blockDim.x + threadIdx.x);
    if (q >= nx * nz) return;
    const long long i = q / nz, k = q % nz;
    const long long up = (i ? i - 1 : nx - 1) * nz + k;
    const long long down = (i + 1 == nx ? 0 : i + 1) * nz + k;
    alignas(16) C center[2], result[2];
    alignas(8) R conductivity[2], permittivity[2];
    memcpy(center, u + q, sizeof(center));
    memcpy(conductivity, sigma + q, sizeof(conductivity));
    memcpy(permittivity, eps + q, sizeof(permittivity));
    C left = u[k ? q - 1 : q + nz - 1];
    C right = u[k + 2 == nz ? q - k : q + 2];
    #pragma unroll
    for (int j = 0; j < 2; ++j) {
        C c = center[j];
        C lap = (u[up + j] - R(2) * c + u[down + j]) / (dx * dx)
              + ((j ? center[0] : left) - R(2) * c + (j ? right : center[1])) / (dz * dz);
        result[j] = -lap + C(-omega * omega * mu * permittivity[j],
                              omega * mu * conductivity[j]) * c;
    }
    memcpy(out + q, result, sizeof(result));
}
