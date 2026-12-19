#include "fdtd/yee_electric_field_update_3d.cuh"

using Real = REAL_TYPE;
using Index = long long;

extern "C" __global__ void yee_electric_field_update_3d(
    const Real* e, const Real* h, const Real* epsilon, const Real* sigma,
    Real* next, Index nx, Index ny, Index nz, Real dx, Real dy, Real dz, Real dt) {
    const Index id = Index(blockIdx.x)*blockDim.x + threadIdx.x;
    const Index plane = ny*nz, count = nx*plane;
    const Real *hx=h, *hy=h+count, *hz=h+2*count;
    if (id >= ((nx+7)/8)*plane) return;
    const Index first = id + 7*(id/plane)*plane;
    const Index xm=previous_edge(first,plane,nx);
    Real py=hy[xm], pz=hz[xm];
    for (Index q=first; q<count && q<first+8*plane; q+=plane) {
        const Index ym=previous_edge(q,nz,ny), zm=previous_edge(q,1,nz);
        const Real x=hx[q], y=hy[q], z=hz[q];
        const Real curls[3] = {(z-hz[ym])/dy-(y-hy[zm])/dz,
                               (x-hx[zm])/dz-(z-pz)/dx,
                               (y-py)/dx-(x-hx[ym])/dy};
        #pragma unroll
        for (int c=0; c<3; ++c) {
            const Index edge=q+c*count;
            const Real eps=epsilon[edge], loss=sigma[edge]*dt*Real(0.5);
            next[edge]=((eps-loss)*e[edge]+dt*curls[c])/(eps+loss);
        }
        py=y; pz=z;
    }
}
