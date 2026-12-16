"""Reference comparisons and independent discrete-physics checks."""
import hashlib
import numpy as np
from agent import reference
from agent.workloads import make_case, validation_cases


def fingerprint(arrays, backend):
    return {k: hashlib.sha256(backend.to_host(v).tobytes()).hexdigest() for k, v in arrays.items()}


def check(candidate, case, backend, expected=None):
    arrays = backend.prepare(case.arrays)
    before = fingerprint(arrays, backend)
    if expected is None:
        expected = getattr(reference, backend.operator)(case.arrays, case.params)
    out = candidate.run(arrays, case.params)
    backend.sync()
    actual = backend.to_host(out)
    if fingerprint(arrays, backend) != before:
        raise ValueError('candidate mutated its inputs')
    for array in arrays.values():
        if backend.xp.may_share_memory(out, array):
            raise ValueError('output aliases input')
    if actual.shape != expected.shape or actual.dtype != expected.dtype or not np.isfinite(actual).all():
        raise ValueError('output shape, dtype or finiteness violated')
    low = actual.dtype in (np.dtype('float32'), np.dtype('complex64'))
    rtol, atol = (3e-5, 3e-5) if low else (2e-12, 2e-12)
    np.testing.assert_allclose(actual, expected, rtol=rtol, atol=atol)
    return dict(case=case.name, passed=True, max_abs_error=float(np.max(np.abs(actual - expected), initial=0)),
                rtol=rtol, atol=atol)


def physical_cases(operator):
    if operator == 'te2d':
        for mode in ((0, 0), (2, 3), (4, 5)):
            case = make_case(operator, (8, 10), 'complex128', 801)
            i, k = np.indices((8, 10))
            case.arrays['u'][:] = np.exp(2j * np.pi * (mode[0] * i / 8 + mode[1] * k / 10))
            case.arrays['sigma'][:] = 0.25
            case.arrays['epsilon'][:] = 2
            p = case.params
            eigen = 4 * (np.sin(np.pi * mode[0] / 8)**2 / p['spacing'][0]**2 +
                         np.sin(np.pi * mode[1] / 10)**2 / p['spacing'][1]**2)
            mass = 1j * p['omega'] * p['mu'] * 0.25 - p['omega']**2 * p['mu'] * 2
            case.name = 'discrete-Fourier-' + str(mode)
            yield case, (eigen + mass) * case.arrays['u']
    elif operator == 'yee_e':
        case = make_case(operator, (4, 5, 7), 'float64', 802)
        case.arrays['h'][:] = 3
        case.name = 'constant-H-conductivity-decay'
        loss = case.arrays['sigma'] * case.params['dt'] / 2
        yield case, (case.arrays['epsilon'] - loss) / (case.arrays['epsilon'] + loss) * case.arrays['e']
        case = make_case(operator, (5, 7, 9), 'float64', 803)
        case.arrays['e'][:] = 0
        case.arrays['sigma'][:] = 0
        case.arrays['epsilon'][:] = 2
        i, j, k = np.indices((5, 7, 9))
        phase = 2 * np.pi * (i / 5 + 2 * j / 7 + 3 * k / 9)
        amp = [0.5, 1.3, -0.7]
        symbols = [(1 - np.exp(-2j * np.pi * m / n)) / h
                   for m, n, h in zip((1, 2, 3), (5, 7, 9), case.params['spacing'])]
        out = np.empty_like(case.arrays['e'])
        for c in range(3):
            case.arrays['h'][c] = amp[c] * np.cos(phase)
            b, d = (c + 1) % 3, (c + 2) % 3
            out[c] = case.params['dt'] / 2 * np.real((symbols[b] * amp[d] - symbols[d] * amp[b]) * np.exp(1j * phase))
        case.name = 'backward-curl-Fourier'
        yield case, out


def validate(candidate, operator, backend):
    backend.operator = operator
    results = [check(candidate, case, backend) for case in validation_cases(operator)]
    results.extend(check(candidate, case, backend, expected) for case, expected in physical_cases(operator))
    return results
