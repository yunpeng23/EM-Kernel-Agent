"""Explicit NumPy CPU and NVIDIA CUDA execution; never silently fall back."""
import os
import platform
from pathlib import Path
import sys
import numpy as np


class Backend:
    def __init__(self, name='numpy', device=0):
        self.name = name
        self.device = device
        self.xp = np
        self._kernels = {}
        if name == 'cuda':
            try:
                import cupy as cp
                cp.cuda.Device(device).use()
                cp.zeros(1).sum().item()
                self.xp = cp
            except Exception as exc:
                raise RuntimeError('NVIDIA CUDA backend unavailable. Install matching CuPy on the NVIDIA machine; run doctor. ' + str(exc)) from exc
        elif name != 'numpy':
            raise ValueError('backend must be numpy or cuda')

    def to_host(self, value):
        return np.asarray(value) if self.name == 'numpy' else self.xp.asnumpy(value)

    def prepare(self, arrays):
        result = {k: self.xp.asarray(np.array(v, copy=True, order='C')) for k, v in arrays.items()}
        if self.name == 'numpy':
            for value in result.values():
                value.flags.writeable = False
        return result

    def sync(self):
        if self.name == 'cuda':
            self.xp.cuda.get_current_stream().synchronize()

    def environment(self):
        out = dict(backend=self.name, python=sys.version, executable=sys.executable,
                   platform=platform.platform(), numpy=np.__version__, numpy_path=np.__file__)
        if self.name == 'cuda':
            cp = self.xp
            props = cp.cuda.runtime.getDeviceProperties(self.device)
            name = props['name']
            bdf = cp.cuda.runtime.deviceGetPCIBusId(self.device)
            out.update(cupy=cp.__version__, cupy_path=cp.__file__, logical_device=self.device,
                       gpu_name=name.decode() if isinstance(name, bytes) else str(name),
                       pci_bus_id=bdf.decode() if isinstance(bdf, bytes) else str(bdf),
                       cuda_visible_devices=os.environ.get('CUDA_VISIBLE_DEVICES'),
                       driver=cp.cuda.runtime.driverGetVersion(), runtime=cp.cuda.runtime.runtimeGetVersion(),
                       compute_capability=cp.cuda.Device().compute_capability,
                       free_total_memory=list(cp.cuda.runtime.memGetInfo()),
                       gpu_exclusivity='not established; verify on the target before interpreting performance')
        return out

    def raw_candidate(self, operator, block):
        def run(a, p):
            cp = self.xp
            primary = a[{'csr_spmv': 'data', 'te2d': 'u', 'yee_e': 'e'}[operator]]
            precision = 'float' if primary.dtype in (np.dtype('float32'), np.dtype('complex64')) else 'double'
            key = (operator, precision)
            if key not in self._kernels:
                source = Path(__file__).with_name('cuda_kernels.cu').read_text(encoding='utf-8')
                source = source.replace('REAL_TYPE', precision)
                self._kernels[key] = cp.RawKernel(source, operator, options=('--std=c++17',))
            scalar = np.float32 if precision == 'float' else np.float64
            if operator == 'csr_spmv':
                n = len(a['indptr']) - 1
                out = cp.empty(n, dtype=primary.dtype)
                args = (a['data'], a['indices'], a['indptr'], a['x'], out, np.int64(n))
            elif operator == 'te2d':
                nx, nz = a['u'].shape
                n = nx * nz
                out = cp.empty_like(primary)
                args = (a['u'], a['sigma'], a['epsilon'], out, np.int64(nx), np.int64(nz),
                        scalar(p['spacing'][0]), scalar(p['spacing'][1]), scalar(p['omega']), scalar(p['mu']))
            else:
                nx, ny, nz = a['e'].shape[1:]
                n = 3 * nx * ny * nz
                out = cp.empty_like(primary)
                args = (a['e'], a['h'], a['sigma'], a['epsilon'], out,
                        np.int64(nx), np.int64(ny), np.int64(nz),
                        *(scalar(s) for s in p['spacing']), scalar(p['dt']))
            if n:
                self._kernels[key](((n + block - 1) // block,), (block,), args)
            return out
        return run
