
using Real = REAL_TYPE;
using Index = long long;
__device__ Index forward(Index q, Index stride, Index length) {
    return ((q / stride) % length == length - 1) ? q - (length - 1) * stride : q + stride;
}
extern "C" __global__ void yee_magnetic_field_update_3d(
    const Real* e, const Real* h, const Real* mu, Real* out,
    Index nx, Index ny, Index nz, Real dx, Real dy, Real dz, Real dt) {
    Index i = Index(blockIdx.x) * blockDim.x + threadIdx.x;
    Index n = nx * ny * nz;
    if (i >= 3*n) return;
    Index q = i % n;
    const Index z=q%nz, y=(q/nz)%ny, x=q/(ny*nz);
    const Index qx=(x+1==nx)?q-(nx-1)*ny*nz:q+ny*nz;
    const Index qy=(y+1==ny)?q-(ny-1)*nz:q+nz;
    const Index qz=(z+1==nz)?q-(nz-1):q+1;
    const Real *ex=e, *ey=e+n, *ez=e+2*n;
    Real curl;
    if (i < n)
        curl=(ez[qy]-ez[q])/dy-(ey[qz]-ey[q])/dz;
    else if (i < 2*n)
        curl=(ex[qz]-ex[q])/dz-(ez[qx]-ez[q])/dx;
    else
        curl=(ey[qx]-ey[q])/dx-(ex[qy]-ex[q])/dy;
    out[i]=h[i]-dt*curl/mu[i];
}
