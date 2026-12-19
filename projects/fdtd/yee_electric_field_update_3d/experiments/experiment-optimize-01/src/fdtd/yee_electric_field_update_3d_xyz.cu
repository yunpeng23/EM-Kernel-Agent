#include "fdtd/yee_electric_field_update_3d.cuh"

using Real = REAL_TYPE;
using Index = long long;

extern "C" __global__ void yee_electric_field_update_3d(
    const Real* e, const Real* h, const Real* epsilon, const Real* sigma,
    Real* next, Index nx, Index ny, Index nz, Real dx, Real dy, Real dz, Real dt) {
    const Index k = Index(blockIdx.x)*32 + threadIdx.x;
    const Index j = Index(blockIdx.y)*8 + threadIdx.y;
    if (j >= ny || k >= nz) return;
    const Index b = blockIdx.z;
    const Index x = b < nx ? b : b < 2*nx ? b-nx : b-2*nx;
    const Index plane = ny*nz, count = nx*plane;
    const Index q = (x*ny+j)*nz+k, edge = (b*ny+j)*nz+k;
    const Index xm = x ? q-plane : q+(nx-1)*plane;
    const Index ym = j ? q-nz : q+(ny-1)*nz;
    const Index zm = k ? q-1 : q+nz-1;
    const Real *hx = h, *hy = h + count, *hz = h + 2 * count;
    Real curl;
    if (edge < count) {
        curl = (hz[q] - hz[ym]) / dy
             - (hy[q] - hy[zm]) / dz;
    } else if (edge < 2 * count) {
        curl = (hx[q] - hx[zm]) / dz
             - (hz[q] - hz[xm]) / dx;
    } else {
        curl = (hy[q] - hy[xm]) / dx
             - (hx[q] - hx[ym]) / dy;
    }
    const Real loss = sigma[edge] * dt * Real(0.5);
    const Real eps = epsilon[edge];
    next[edge] = ((eps - loss) * e[edge] + dt * curl) / (eps + loss);
}
