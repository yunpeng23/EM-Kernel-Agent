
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
    const Real *ex=e, *ey=e+n, *ez=e+2*n;
    Real ix=Real(1)/dx, iy=Real(1)/dy, iz=Real(1)/dz;
    Real curl;
    if (i < n)
        curl=(ez[forward(q,nz,ny)]-ez[q])*iy-(ey[forward(q,1,nz)]-ey[q])*iz;
    else if (i < 2*n)
        curl=(ex[forward(q,1,nz)]-ex[q])*iz-(ez[forward(q,ny*nz,nx)]-ez[q])*ix;
    else
        curl=(ey[forward(q,ny*nz,nx)]-ey[q])*ix-(ex[forward(q,nz,ny)]-ex[q])*iy;
    out[i]=h[i]-dt*curl/mu[i];
}
