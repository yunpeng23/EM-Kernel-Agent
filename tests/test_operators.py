import os
import unittest
import numpy as np
from agent.backends import Backend
from emkernels.registry.candidates import Candidate, OPERATORS, candidates
from emkernels.test.validation import check, validate
from emkernels.workloads import make_case


class OperatorTests(unittest.TestCase):
    def test_registered_operator_scope(self):
        from emkernels.registry import list_operators
        from emkernels.workloads import development_task
        from emkernels import ops
        expected = ['fdfd.scalar_transverse_electric_2d']
        if hasattr(ops, 'fdtd'):
            expected.append('fdtd.yee_electric_field_update_3d')
            expected.append('fdtd.yee_magnetic_field_update_3d')
        self.assertEqual(list(OPERATORS), expected)
        self.assertEqual(list_operators(), list(OPERATORS))
        for old in ('csr_spmv', 'yee_e'):
            with self.assertRaises(ValueError):
                candidates(old, Backend('numpy'))
            with self.assertRaises(ValueError):
                development_task(old, 'numpy', {'cases': [[3, 5]]})

    def test_all_cpu_candidates_against_reference_and_physics(self):
        backend = Backend('numpy')
        for operator in OPERATORS:
            for candidate in candidates(operator, backend):
                with self.subTest(operator=operator, candidate=candidate.name):
                    self.assertTrue(all(x['passed'] for x in validate(candidate, operator, backend)))

    def test_wrong_conductivity_sign_is_rejected(self):
        backend = Backend('numpy')
        baseline = candidates('te2d', backend)[0]
        def wrong(a, p):
            return baseline.run(a, dict(p, omega=-p['omega']))
        with self.assertRaises(AssertionError):
            validate(Candidate('bad_sign', 'wrong physics', wrong), 'te2d', backend)

    def test_input_mutation_is_rejected(self):
        backend = Backend('numpy')
        def mutate(a, p):
            a['u'][:] = 0
            return a['u'].copy()
        with self.assertRaises(ValueError):
            validate(Candidate('mutate', 'invalid', mutate), 'te2d', backend)

    def test_alias_wrong_dtype_and_nonfinite_rejected(self):
        backend = Backend('numpy')
        backend.operator = 'te2d'
        case = make_case('te2d', (3, 5), 'complex64', 12)
        baseline = candidates('te2d', backend)[0]
        functions = [lambda a, p: a['u'],
                     lambda a, p: baseline.run(a, p).astype('complex128'),
                     lambda a, p: np.full_like(a['u'], np.nan)]
        for fn in functions:
            with self.assertRaises(ValueError):
                check(Candidate('bad', 'bad', fn), case, backend)

    def test_input_layout_normalized_without_mutation(self):
        backend = Backend('numpy')
        original = np.arange(35).reshape(5, 7).T[:, ::2]
        prepared = backend.prepare({'x': original})['x']
        self.assertTrue(prepared.flags.c_contiguous)
        self.assertFalse(prepared.flags.writeable)
        np.testing.assert_array_equal(prepared, original)

    def test_cuda_never_falls_back_to_cpu(self):
        from unittest.mock import patch
        with patch.dict('sys.modules', {'cupy': None}):
            with self.assertRaisesRegex(RuntimeError, 'CUDA backend unavailable'):
                Backend('cuda')


@unittest.skipUnless(os.environ.get('EM_KERNEL_TEST_CUDA') == '1', 'requires explicit NVIDIA test run')
class CUDAOperatorTests(unittest.TestCase):
    def test_all_registered_cuda_candidates(self):
        backend = Backend('cuda')
        for operator in OPERATORS:
            for candidate in candidates(operator, backend):
                with self.subTest(operator=operator, candidate=candidate.name):
                    validate(candidate, operator, backend)
                    # Additional actual launch-boundary sizes.
                    for size in (63, 64, 65, 255, 256, 257):
                        if operator in ('fdtd.yee_electric_field_update_3d', 'fdtd.yee_magnetic_field_update_3d'):
                            shape, dtype = (size, 1, 1), 'float32'
                        else:
                            shape, dtype = (size, 3), 'complex64'
                        check(candidate, make_case(operator, shape, dtype, size), backend)
