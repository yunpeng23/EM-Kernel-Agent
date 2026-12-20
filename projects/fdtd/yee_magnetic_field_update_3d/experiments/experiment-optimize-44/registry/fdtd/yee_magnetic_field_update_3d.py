from types import MappingProxyType
from ...ops.fdtd import yee_magnetic_field_update_3d as call
defaults = {'numpy': 'numpy_roll', 'cuda': 'cuda_b256'}
blocks = {'cuda_b256': 256, 'cuda_fused': 384, 'cuda_pair': 128}
_OPTIONS = {'numpy': MappingProxyType({'numpy_roll': 'periodic forward differences'}), 'cuda': MappingProxyType({'cuda_pair': 'two x planes per thread, reciprocal spacing', 'cuda_b256': 'one thread per component', 'cuda_fused': 'fuse three components per point'})}
def implementations(backend):
    if backend not in _OPTIONS:
        raise ValueError('Unknown backend')
    return _OPTIONS[backend]
