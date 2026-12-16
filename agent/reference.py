"""Independent, deliberately simple CPU correctness oracles; never timed."""
import numpy as np


def csr_spmv(a, p):
    out = np.zeros(len(a['indptr']) - 1, dtype=a['data'].dtype)
    for row in range(out.size):
        for k in range(int(a['indptr'][row]), int(a['indptr'][row + 1])):
            out[row] += a['data'][k] * a['x'][a['indices'][k]]
    return out


def te2d(a, p):
    u, sigma, epsilon = a['u'], a['sigma'], a['epsilon']
    nx, nz = u.shape
    dx, dz = p['spacing']
    omega, mu = p['omega'], p['mu']
    out = np.empty_like(u)
    for i in range(nx):
        for k in range(nz):
            lap = (u[(i + 1) % nx, k] - 2 * u[i, k] + u[(i - 1) % nx, k]) / dx**2
            lap += (u[i, (k + 1) % nz] - 2 * u[i, k] + u[i, (k - 1) % nz]) / dz**2
            out[i, k] = -lap + (1j * omega * mu * sigma[i, k] - omega**2 * mu * epsilon[i, k]) * u[i, k]
    return out


def yee_e(a, p):
    e, h = a['e'], a['h']
    out = np.empty_like(e)
    shape = e.shape[1:]
    for c in range(3):
        b, d = (c + 1) % 3, (c + 2) % 3
        for pos in np.ndindex(shape):
            prev_b, prev_d = list(pos), list(pos)
            prev_b[b] = (prev_b[b] - 1) % shape[b]
            prev_d[d] = (prev_d[d] - 1) % shape[d]
            curl = (h[(d,) + pos] - h[(d,) + tuple(prev_b)]) / p['spacing'][b]
            curl -= (h[(b,) + pos] - h[(b,) + tuple(prev_d)]) / p['spacing'][d]
            index = (c,) + pos
            eps, loss = a['epsilon'][index], a['sigma'][index] * p['dt'] / 2
            out[index] = ((eps - loss) * e[index] + p['dt'] * curl) / (eps + loss)
    return out
