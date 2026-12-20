
using Real = REAL_TYPE;
using Index = long long;
__device__ Index forward(Index q, Index stride, Index length) {
    return ((q / stride) % length == length - 1) ? q - (length - 1) * stride : q + stride;
}
extern "C" __global__ void yee_magnetic_field_update_3d(
    const Real* e,const Real* h,const Real* mu,Real* out,
    Index nx,Index ny,Index nz,Real dx,Real dy,Real dz,Real dt) {
    Index iz=Index(blockIdx.x)*blockDim.x+threadIdx.x;
    Index iy=Index(blockIdx.y)*blockDim.y+threadIdx.y;
    Index ix=blockIdx.z, n=nx*ny*nz;
    if(iz>=nz || iy>=ny || ix>=nx) return;
    Index q=(ix*ny+iy)*nz+iz;
    Index x=(ix+1==nx)?q-(nx-1)*ny*nz:q+ny*nz;
    Index y=(iy+1==ny)?q-(ny-1)*nz:q+nz;
    Index z=(iz+1==nz)?q-(nz-1):q+1;
    const Real *ex=e,*ey=e+n,*ez=e+2*n;
    Real ex0=ex[q],ey0=ey[q],ez0=ez[q];
    out[q]=h[q]-dt*((ez[y]-ez0)/dy-(ey[z]-ey0)/dz)/mu[q];
    out[q+n]=h[q+n]-dt*((ex[z]-ex0)/dz-(ez[x]-ez0)/dx)/mu[q+n];
    out[q+2*n]=h[q+2*n]-dt*((ey[x]-ey0)/dx-(ex[y]-ex0)/dy)/mu[q+2*n];
}
