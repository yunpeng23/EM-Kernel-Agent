"""Portable baselines and registered candidate mechanisms (NumPy or CuPy)."""
from dataclasses import dataclass


@dataclass
class Candidate:
    name: str
    mechanism: str
    run: object


def backward(x, axis, spacing, xp, sliced=False):
    if not sliced:
        return (x - xp.roll(x, 1, axis=axis)) / spacing
    out = xp.empty_like(x)
    now, before = [slice(None)] * x.ndim, [slice(None)] * x.ndim
    now[axis], before[axis] = slice(1, None), slice(None, -1)
    out[tuple(now)] = (x[tuple(now)] - x[tuple(before)]) / spacing
    now[axis], before[axis] = 0, -1
    out[tuple(now)] = (x[tuple(now)] - x[tuple(before)]) / spacing
    return out


def te(a, p, xp, sliced=False):
    u = a['u']
    out = (1j * p['omega'] * p['mu'] * a['sigma'] - p['omega']**2 * p['mu'] * a['epsilon']) * u
    for axis, spacing in enumerate(p['spacing']):
        if sliced:
            # Scatter both directions, including length-one/two periodic axes.
            out += 2 * u / spacing**2
            lo, hi = [slice(None)] * 2, [slice(None)] * 2
            lo[axis], hi[axis] = slice(None, -1), slice(1, None)
            out[tuple(lo)] -= u[tuple(hi)] / spacing**2
            out[tuple(hi)] -= u[tuple(lo)] / spacing**2
            lo[axis], hi[axis] = 0, -1
            out[tuple(lo)] -= u[tuple(hi)] / spacing**2
            out[tuple(hi)] -= u[tuple(lo)] / spacing**2
        else:
            out -= (xp.roll(u, 1, axis) - 2 * u + xp.roll(u, -1, axis)) / spacing**2
    return out.astype(u.dtype, copy=False)


def yee(a, p, xp, sliced=False):
    out = xp.empty_like(a['e'])
    loss = a['sigma'] * p['dt'] / 2
    for c in range(3):
        b, d = (c + 1) % 3, (c + 2) % 3
        curl = backward(a['h'][d], b, p['spacing'][b], xp, sliced)
        curl -= backward(a['h'][b], d, p['spacing'][d], xp, sliced)
        out[c] = ((a['epsilon'][c] - loss[c]) * a['e'][c] + p['dt'] * curl) / (a['epsilon'][c] + loss[c])
    return out


def csr_rows(a, p, xp):
    out = xp.zeros(len(a['indptr']) - 1, dtype=a['data'].dtype)
    # Row boundaries are CPU metadata; no per-row device->host transfer.
    for row, (start, end) in enumerate(zip(p['rowptr'][:-1], p['rowptr'][1:])):
        out[row] = xp.sum(a['data'][start:end] * a['x'][a['indices'][start:end]])
    return out


def csr_segmented(a, p, xp):
    out = xp.zeros(len(a['indptr']) - 1, dtype=a['data'].dtype)
    if a['data'].size:
        rows = xp.asarray(p['nonempty_rows'])
        starts = a['indptr'][rows]
        out[rows] = xp.add.reduceat(a['data'] * a['x'][a['indices']], starts)
    return out


def candidates(operator, backend):
    xp = backend.xp
    if operator == 'te2d':
        items = [Candidate('array_roll', 'Periodic array stencil baseline', lambda a, p: te(a, p, xp)),
                 Candidate('array_slices', 'Replace roll copies with periodic slices', lambda a, p: te(a, p, xp, True))]
    elif operator == 'yee_e':
        items = [Candidate('array_roll', 'Component-wise backward curl baseline', lambda a, p: yee(a, p, xp)),
                 Candidate('array_slices', 'Backward differences through slices', lambda a, p: yee(a, p, xp, True))]
    elif operator == 'csr_spmv':
        if backend.name == 'cuda':
            from cupyx.scipy.sparse import csr_matrix
            cached = {'arrays': None, 'matrix': None}

            def sparse_library(a, p):
                if cached['arrays'] is not a:
                    cached['matrix'] = csr_matrix((a['data'], a['indices'], a['indptr']), shape=p['shape'])
                    cached['arrays'] = a
                return cached['matrix'].dot(a['x'])

            items = [Candidate('cusparse', 'CuPy sparse library baseline; resident matrix prepared during warmup', sparse_library)]
        else:
            items = [Candidate('row_dot', 'Per-row array reduction baseline', lambda a, p: csr_rows(a, p, xp)),
                     Candidate('segmented', 'Gather and segmented sum, skipping empty rows', lambda a, p: csr_segmented(a, p, xp))]
    else:
        raise ValueError('unknown operator: ' + operator)
    if backend.name == 'cuda':
        for block in (64, 128, 256, 512):
            items.append(Candidate('cuda_b' + str(block), 'Fused CUDA kernel; block size ' + str(block),
                                   backend.raw_candidate(operator, block)))
    return items


OPERATORS = ('csr_spmv', 'te2d', 'yee_e')
