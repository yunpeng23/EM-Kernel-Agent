#include "fdfd/scalar_transverse_electric_2d.cuh"

extern "C" __global__ void scalar_transverse_electric_2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long nx, long long nz, R dx, R dz, R omega, R mu) {
    __shared__ C tile[340];
    int x=threadIdx.x, y=threadIdx.y;
    long long row=(long long)blockIdx.y*8, col=(long long)blockIdx.x*32;
    int h=(int)min(8LL,nx-row), w=(int)min(32LL,nz-col);
    if (x < w && y < h) {
        const long long i = row + y, k = col + x;
        const int t = (y + 1) * 34 + x + 1;
        tile[t] = u[i * nz + k];
        if (y == 0) tile[t - 34] = u[(i ? i - 1 : nx - 1) * nz + k];
        if (y == h - 1) tile[t + 34] = u[(i + 1 == nx ? 0 : i + 1) * nz + k];
        if (x == 0) tile[t - 1] = u[i * nz + (k ? k - 1 : nz - 1)];
        if (x == w - 1) tile[t + 1] = u[i * nz + (k + 1 == nz ? 0 : k + 1)];
    }
    __syncthreads();
    if(y>=h || x>=w)return;
    long long q=(row+y)*nz+col+x;
    int a=(y+1)*34+x+1;
    C lap=(tile[a-34]-R(2)*tile[a]+tile[a+34])/(dx*dx)
         +(tile[a-1]-R(2)*tile[a]+tile[a+1])/(dz*dz);
    out[q]=-lap+C(-omega*omega*mu*eps[q],omega*mu*sigma[q])*tile[a];
}
