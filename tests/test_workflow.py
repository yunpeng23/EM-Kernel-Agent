import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from tools import prepare_framework_workspace as copy_tool
from agent import workflow
from agent.backends import Backend
from agent.measurement import summarize
from agent.operators import Candidate, candidates
from agent.source_inventory import inventory
from agent.workloads import load_task, validate_task


ROOT = Path(__file__).resolve().parents[1]


def spec():
    return dict(name='test_te', operator='te2d', backend='numpy', dtype='complex64',
                cases=[[3, 5]], seed=123, budget=dict(max_candidates=1, max_seconds=30),
                measurement=dict(warmup=1, repeats=5, batch=1),
                acceptance=dict(min_speedup=1.05, max_regression=0.05))


class WorkflowTests(unittest.TestCase):
    def test_all_task_files_load(self):
        paths = list((ROOT / 'projects').glob('*/optimization-task*.json'))
        self.assertEqual(len(paths), 6)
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

    def test_run_keeps_raw_samples_task_and_exact_source(self):
        with tempfile.TemporaryDirectory() as directory:
            path, result = workflow.optimize(spec(), root=directory)
            self.assertEqual(result['status'], 'completed')
            self.assertEqual(result['adoption'], 'not performed')
            self.assertEqual(inventory(path / 'source/agent'), result['source_files'])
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
            self.assertNotEqual(again, path)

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
                target = copy_tool.prepare(source, 'te2d', 'optimize-01')
                self.assertEqual(inventory(target / 'source'), inventory(source))
                with self.assertRaises(FileExistsError):
                    copy_tool.prepare(source, 'te2d', 'optimize-01')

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
