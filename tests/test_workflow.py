import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from tools import prepare_framework_workspace as copy_tool
from agent import workflow
from tools import bench_operator
from agent.backends import Backend
from agent.measurement import summarize
from emkernels.registry.candidates import Candidate, candidates
from agent.source_inventory import inventory
from emkernels.workloads import development_task, load_task, validate_task


ROOT = Path(__file__).resolve().parents[1]


def spec():
    return dict(name='test_te', operator='te2d', backend='numpy', dtype='complex64',
                cases=[[3, 5]], seed=123, budget=dict(max_candidates=1, max_seconds=30),
                measurement=dict(warmup=1, repeats=5, batch=1),
                acceptance=dict(min_speedup=1.05, max_regression=0.05))


class WorkflowTests(unittest.TestCase):
    def test_three_default_sizes_and_explicit_overrides(self):
        for backend in ('numpy', 'cuda'):
            task = development_task('te2d', backend)
            self.assertEqual(task['cases'], [[512, 512], [2048, 2048], [4096, 4096]])
            self.assertNotIn('acceptance', task)
            self.assertNotIn('max_candidates', task['budget'])
            self.assertEqual(development_task('te2d', backend, spec())['cases'], [[3, 5]])
        for shapes in ([], [[4097, 4096]], [[0, 7]]):
            with self.assertRaises(ValueError):
                development_task('te2d', 'cuda', dict(cases=shapes))

    def test_development_bench_runs_one_version(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(bench_operator, 'ROOT', root), patch.object(workflow, 'paired') as paired, \
                    patch.object(workflow, 'optimize') as search, patch('builtins.print'):
                status = bench_operator.main('fdfd.scalar_transverse_electric_2d',
                                             ['--backend', 'numpy', '--shape', '7', '9', '--repeats', '5'])
            self.assertEqual(status, 0)
            search.assert_not_called()
            paired.assert_not_called()
            path, = root.rglob('run-01')
            result = json.loads((path / 'result.json').read_text())
            self.assertEqual(result['implementation'], 'array_roll')
            self.assertEqual(result['task']['cases'], [[7, 9]])
            self.assertEqual(len(result['measurements'][0]['samples']), 5)
            self.assertNotIn('speedup', json.dumps(result))
            self.assertNotIn('加速比', (path / 'report.md').read_text())

    def test_profile_rejects_invalid_ranges_before_gpu_initialization(self):
        for backend, index, calls in [('numpy', 0, 1), ('cuda', -1, 1), ('cuda', 1, 1),
                                      ('cuda', 0, 0), ('cuda', 0, 101)]:
            with self.subTest(backend=backend, index=index, calls=calls):
                with self.assertRaisesRegex(ValueError, 'profiling requires'):
                    bench_operator.profile_case(dict(spec(), backend=backend), 'cuda_b256', index, calls)

    def test_profile_uses_validated_task_without_running_search(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'task.json'
            path.write_text(json.dumps(spec()))
            with patch.object(bench_operator, 'ROOT', Path(directory)), \
                    patch.object(bench_operator, 'profile_case') as profile, \
                    patch.object(workflow, 'optimize') as search:
                status = bench_operator.main('fdfd.scalar_transverse_electric_2d', ['--task', str(path), '--backend', 'cuda',
                                                      '--profile', 'cuda_b256', '--profile-calls', '3'])
            self.assertEqual(status, 0)
            search.assert_not_called()
            profile.assert_called_once()
            self.assertEqual(profile.call_args.args[1:], ('cuda_b256', 0, 3))
            self.assertEqual(profile.call_args.args[0]['backend'], 'cuda')
            self.assertFalse(list(Path(directory).rglob('.run.lock')))

    def test_cupti_collects_only_inside_profile_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'task.json'
            path.write_text(json.dumps(spec()))
            with patch.object(bench_operator, 'ROOT', Path(directory)), \
                    patch.object(bench_operator, 'profile_case') as profile, \
                    patch('agent.profiler.build_activity', return_value='collector.so'), \
                    patch('ctypes.CDLL') as load, patch.object(bench_operator, 'benchmark') as bench, \
                    patch('builtins.print'):
                status = bench_operator.main('fdfd.scalar_transverse_electric_2d', [
                    '--task', str(path), '--backend', 'cuda', '--profile', 'cuda_b256',
                    '--profile-calls', '31', '--cupti'])
            self.assertEqual(status, 0)
            self.assertIs(profile.call_args.kwargs['trace'], load.return_value)
            self.assertEqual(profile.call_args.args[-1], 31)
            bench.assert_not_called()
            self.assertFalse(list(Path(directory).rglob('.run.lock')))

    def test_all_task_files_load(self):
        project = ROOT / 'projects/fdfd/scalar_transverse_electric_2d'
        paths = [project / 'optimization-task.json', project / 'optimization-task.cpu.json']
        for path in paths:
            with self.subTest(path=path):
                load_task(path)

    def test_invalid_tasks_rejected_before_execution(self):
        for field, value in [('name', '../escape'), ('dtype', 'float32'), ('backend', 'auto'),
                             ('cases', [[1000000, 1000000]]), ('seed', -1)]:
            value_spec = spec()
            value_spec[field] = value
            with self.assertRaises(ValueError):
                validate_task(value_spec)
        for group, key, value in [('budget', 'max_candidates', 0), ('budget', 'max_seconds', float('inf')),
                                  ('measurement', 'repeats', 1), ('acceptance', 'min_speedup', 1)]:
            value_spec = spec()
            value_spec[group][key] = value
            with self.assertRaises(ValueError):
                validate_task(value_spec)
        value_spec = spec()
        value_spec['shell'] = 'do not execute'
        with self.assertRaises(ValueError):
            validate_task(value_spec)

    def test_run_keeps_raw_samples_task_and_source_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path, result = workflow.optimize(spec(), root=directory)
            self.assertEqual(result['status'], 'completed')
            self.assertEqual(result['adoption'], 'not performed')
            self.assertFalse((path / 'source').exists())
            self.assertEqual(inventory(result['agent_path']), result['source_files'])
            self.assertEqual(inventory(result['framework_path']), result['framework_files'])
            self.assertEqual(json.loads((path / 'task.json').read_text()), spec())
            self.assertTrue((path / 'report.md').is_file())
            self.assertEqual(len(result['trials']), 1)
            samples = result['trials'][0]['measurements'][0]['samples']
            self.assertEqual(len(samples), 5)
            self.assertEqual(set(samples[0]['order']), {'baseline', 'candidate'})
            self.assertIn('host_sync_ms', samples[0]['candidate'])
            self.assertNotIn('device_event_ms', samples[0]['candidate'])
            self.assertFalse((path.parents[1] / '.run.lock').exists())
            again, _ = workflow.optimize(spec(), root=directory)
            self.assertEqual(path.name, 'run-01')
            self.assertEqual(result['run_id'], path.name)
            self.assertEqual(again.name, 'run-02')

    def test_source_change_invalidates_run_without_copying_code(self):
        def changed(folder):
            files = inventory(folder)
            if (Path(folder).name == 'agent' and
                    any(Path(directory).rglob('result.json'))):
                files['workflow.py'] = 'changed'
            return files

        with tempfile.TemporaryDirectory() as directory, patch.object(workflow, 'inventory', changed):
            path, result = workflow.optimize(spec(), root=directory)
            self.assertEqual(result['status'], 'failed')
            self.assertEqual(result['stop_reason'], 'source changed during execution')
            self.assertFalse((path / 'source').exists())

    def test_run_number_skips_gaps_and_ignores_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            runs = Path(directory) / 'projects' / spec()['name'] / 'runs'
            for name in ('run-01', 'run-99', 'run-old', 'check-150'):
                (runs / name).mkdir(parents=True)
            path, result = workflow.optimize(spec(), root=directory)
            self.assertEqual(path, runs / 'run-100')
            self.assertEqual(result['run_id'], path.name)

    def test_invalid_candidate_excluded_before_timing(self):
        baseline = candidates('te2d', Backend('numpy'))[0]
        bad = Candidate('invalid', 'returns zero', lambda a, p: np.zeros_like(a['u']))
        with tempfile.TemporaryDirectory() as directory, patch.object(workflow, 'candidates', return_value=[baseline, bad]):
            _, result = workflow.optimize(spec(), root=directory)
            self.assertEqual(result['trials'][0]['status'], 'rejected')
            self.assertNotIn('measurements', result['trials'][0])
            self.assertEqual(result['recommended'], baseline.name)

    def test_budget_stop_retains_evidence_and_releases_lock(self):
        value_spec = spec()
        value_spec['budget']['max_seconds'] = 1e-10
        with tempfile.TemporaryDirectory() as directory:
            path, result = workflow.optimize(value_spec, root=directory)
            self.assertEqual(result['status'], 'budget_exhausted')
            self.assertTrue((path / 'result.json').is_file())
            self.assertFalse((path.parents[1] / '.run.lock').exists())

    def test_only_one_controller_per_project(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'project'
            with workflow.project_lock(project):
                with self.assertRaises(RuntimeError):
                    with workflow.project_lock(project):
                        self.fail('must not acquire second lock')
            self.assertFalse((project / '.run.lock').exists())

    def test_summary_rejects_noise_and_per_case_regression(self):
        def measured(baseline, candidate):
            return dict(case='x', samples=[dict(baseline={'host_sync_ms': baseline},
                                               candidate={'host_sync_ms': candidate}) for _ in range(9)])
        acceptance = spec()['acceptance']
        case = summarize([measured(1, 1.2)], 'numpy', acceptance, 1)['cases'][0]
        self.assertAlmostEqual(case['paired_time_change'], 0.2)
        self.assertEqual(case['candidate_relative_iqr'], 0)
        self.assertFalse(summarize([measured(1, 1)], 'numpy', acceptance, 1)['eligible_for_recommendation'])
        self.assertTrue(summarize([measured(2, 1)], 'numpy', acceptance, 1)['eligible_for_recommendation'])
        self.assertFalse(summarize([measured(2, 1), measured(1, 1.2)], 'numpy', acceptance, 1)['eligible_for_recommendation'])


class SourceInventoryTests(unittest.TestCase):
    def test_local_experiment_copy_excludes_cache_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'source'
            source.mkdir()
            (source / 'op.py').write_text('x=1')
            (source / '.cache').mkdir()
            (source / '.cache/generated').write_text('cache')
            with patch.object(copy_tool, 'ROOT', root):
                target = copy_tool.prepare(source, 'te2d', 'experiment-optimize-01')
                self.assertEqual({k: v for k, v in inventory(target).items() if k != 'source-manifest.json'}, inventory(source))
                with self.assertRaises(FileExistsError):
                    copy_tool.prepare(source, 'te2d', 'experiment-optimize-01')

    def test_source_only_inventory_excludes_generated_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('op.py', 'kernel.cu', '.venv/dep.py', '__pycache__/op.pyc', 'build/op.cpp', 'lib.so'):
                p = root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('test')
            self.assertEqual(set(inventory(root)), {'op.py', 'kernel.cu'})

    def test_symlinks_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'op.py').write_text('x=1')
            (root / 'link.py').symlink_to(root / 'op.py')
            with self.assertRaises(ValueError):
                inventory(root)
