#include "fdtd/yee_electric_field_update_3d.cuh"

using Real = REAL_TYPE;
using Index = long long;

extern "C" __global__ void yee_electric_field_update_3d(
    const Real* e, const Real* h, const Real* epsilon, const Real* sigma,
    Real* next, Index nx, Index ny, Index nz, Real dx, Real dy, Real dz, Real dt) {
    const Index id = Index(blockIdx.x)*blockDim.x + threadIdx.x;
    const Index plane = ny*nz, count = nx*plane;
    const Real *hx=h, *hy=h+count, *hz=h+2*count;
    if (id >= count) return;
    const Index q=id;
    const Index xm=(q<plane ? q+(nx-1)*plane : q-plane);
    const Real py=hy[xm], pz=hz[xm];
    const Index ym=((q&(plane-1))<nz ? q+(ny-1)*nz : q-nz), zm=((q&(nz-1))==0 ? q+nz-1 : q-1);
    const Real x=hx[q], y=hy[q], z=hz[q];
    const Real curls[3] = {(z-hz[ym])/dy-(y-hy[zm])/dz,
                           (x-hx[zm])/dz-(z-pz)/dx,
                           (y-py)/dx-(x-hx[ym])/dy};
    #pragma unroll
    for (int c=0; c<3; ++c) {
        const Index edge=q+c*count;
        const Real eps=__ldcs(epsilon+edge), loss=__ldcs(sigma+edge)*dt*Real(0.5);
        __stcs(next+edge, ((eps-loss)*__ldcs(e+edge)+dt*curls[c])/(eps+loss));
    }
}
