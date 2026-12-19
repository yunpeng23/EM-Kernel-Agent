"""Explicit NumPy CPU and NVIDIA CUDA execution; never silently fall back."""
import os
import platform
import sys
import numpy as np


class Backend:
    def __init__(self, name='numpy', device=0):
        self.name = name
        self.device = device
        self.xp = np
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
            out.update(stream=cp.cuda.get_current_stream().ptr, cupy=cp.__version__, cupy_path=cp.__file__, logical_device=self.device,
                       gpu_name=name.decode() if isinstance(name, bytes) else str(name),
                       pci_bus_id=bdf.decode() if isinstance(bdf, bytes) else str(bdf),
                       cuda_visible_devices=os.environ.get('CUDA_VISIBLE_DEVICES'),
                       driver=cp.cuda.runtime.driverGetVersion(), runtime=cp.cuda.runtime.runtimeGetVersion(),
                       compute_capability=cp.cuda.Device().compute_capability,
                       free_total_memory=list(cp.cuda.runtime.memGetInfo()),
                       gpu_exclusivity='not established; verify on the target before interpreting performance')
        return out
