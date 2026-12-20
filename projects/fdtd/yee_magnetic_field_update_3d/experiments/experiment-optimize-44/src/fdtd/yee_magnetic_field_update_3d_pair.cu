using Real = REAL_TYPE;
using Index = long long;

// Adjacent lanes follow z. Carry Ey and Ez across two consecutive x planes.
extern "C" __global__ void yee_magnetic_field_update_3d(
    const Real* e, const Real* h, const Real* mu, Real* __restrict__ out,
    Index nx, Index ny, Index nz, Real rx, Real ry, Real rz, Real dt) {
    const Index z = Index(blockIdx.x) * blockDim.x + threadIdx.x;
    const Index y = Index(blockIdx.y) * blockDim.y + threadIdx.y;
    const Index x0 = Index(blockIdx.z) * 2;
    if (z >= nz || y >= ny) return;

    const Index plane = ny * nz, n = nx * plane;
    const Index dy = y + 1 == ny ? nz - plane : nz;
    const Index dz = z + 1 == nz ? 1 - nz : 1;
    const Real *ex = e, *ey = e + n, *ez = e + 2 * n;
    Index q = x0 * plane + y * nz + z;
    Real ey0 = ey[q], ez0 = ez[q];
    #pragma unroll
    for (int j = 0; j < 2; ++j, q += plane) {
        if (x0 + j >= nx) break;
        const Index next = x0 + j + 1 == nx ? q - (n - plane) : q + plane;
        const Real ey1 = ey[next], ez1 = ez[next], ex0 = ex[q];
        const Real cx = (ez[q + dy] - ez0) * ry - (ey[q + dz] - ey0) * rz;
        const Real cy = (ex[q + dz] - ex0) * rz - (ez1 - ez0) * rx;
        const Real cz = (ey1 - ey0) * rx - (ex[q + dy] - ex0) * ry;
        const Real hx = h[q] - dt * cx / mu[q];
        const Real hy = h[q + n] - dt * cy / mu[q + n];
        const Real hz = h[q + 2*n] - dt * cz / mu[q + 2*n];
        out[q] = hx;
        out[q + n] = hy;
        out[q + 2*n] = hz;
        ey0 = ey1;
        ez0 = ez1;
    }
}
