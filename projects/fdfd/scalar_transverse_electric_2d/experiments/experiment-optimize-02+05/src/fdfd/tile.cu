#include "fdfd/scalar_transverse_electric_2d.cuh"

extern "C" __global__ void scalar_transverse_electric_2d(
    const C* u, const R* sigma, const R* eps, C* out,
    long long nx, long long nz, R dx, R dz, R omega, R mu) {
    __shared__ C tile[340];
    int x=threadIdx.x, y=threadIdx.y;
    long long row=(long long)blockIdx.y*8, col=(long long)blockIdx.x*32;
    int h=(int)min(8LL,nx-row), w=(int)min(32LL,nz-col);
    for(int a=y*32+x;a<(h+2)*(w+2);a+=256) {
        int r=a/(w+2), c=a%(w+2);
        long long i=row+r-1,k=col+c-1;
        if(i<0)i+=nx; if(i>=nx)i-=nx;
        if(k<0)k+=nz; if(k>=nz)k-=nz;
        tile[r*34+c]=u[i*nz+k];
    }
    __syncthreads();
    if(y>=h || x>=w)return;
    long long q=(row+y)*nz+col+x;
    int a=(y+1)*34+x+1;
    C lap=(tile[a-34]-R(2)*tile[a]+tile[a+34])/(dx*dx)
         +(tile[a-1]-R(2)*tile[a]+tile[a+1])/(dz*dz);
    out[q]=-lap+C(-omega*omega*mu*eps[q],omega*mu*sigma[q])*tile[a];
}
