from types import MappingProxyType

from ...ops.fdtd import yee_electric_field_update_3d as call

defaults = {'numpy': 'numpy_roll', 'cuda': 'cuda_opt23'}
blocks = {'cuda_b256': 256, 'cuda_opt23': 256}
_OPTIONS = {
    'numpy': MappingProxyType({'numpy_roll': 'Periodic finite differences with NumPy'}),
    'cuda': MappingProxyType({'cuda_opt23': '按负载选择融合映射（小档线性融合、大档显式融合）', 'cuda_b256': 'One thread per electric edge, 256 threads per block'}),
}


def implementations(backend):
    if backend not in _OPTIONS:
        raise ValueError('Unknown backend')
    return _OPTIONS[backend]
