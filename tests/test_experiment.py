import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from agent.baseline import verify
from agent.budget import Ledger
from agent.evidence import transfer
from agent.experiment import Experiment, directory
from agent.workflow import optimize

ROOT = Path(__file__).resolve().parents[1]
OP = Path('projects/fdfd/scalar_transverse_electric_2d')


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / OP
        shutil.copytree(ROOT / OP / 'baseline', self.project / 'baseline')
        (self.project / 'optimization-task.md').write_text('状态：已确认')
        self.task = json.loads((ROOT / OP / 'optimization-task.cpu.json').read_text())
        self.task.update(baseline='array_roll', candidates=['array_slices'])
        self.pin, _ = verify(self.project)

    def ledger(self):
        return Ledger(self.project, self.task, self.pin)

    def test_isolation_and_actual_cpu_experiment(self):
        path = self.project / 'experiments/experiment-optimize-07'
        shutil.copytree(ROOT / OP / 'experiments/experiment-optimize-07', path)
        (path / 'test/validation.py').write_text('raise RuntimeError("untrusted oracle")')
        exp = Experiment(self.project, self.task, '07')
        self.assertTrue(Path(exp.checks.__file__).is_relative_to(exp.source))
        ledger = self.ledger()
        ledger.begin(60, 3, 2, 1)
        with patch('agent.workflow.summarize', return_value={'eligible_for_recommendation': True}):
            for action, status in [('screen', 'initial_pass'), ('retest', 'ready_for_review')]:
                _, result = optimize(self.task, self.root, experiment=exp, ledger=self.ledger(),
                                     key='07', action=action)
                self.assertEqual(result['trials'][0]['status'], status)
                self.assertEqual(result['recommended'], 'array_roll')
                self.assertEqual(len(result['baseline_workload_validation']), 3)
        with self.assertRaises(ValueError):
            self.ledger().reserve('retest', '07', exp.identity)

    def test_changed_release_and_unsafe_path(self):
        (self.project / 'baseline/source/workloads.py').write_text('changed')
        with self.assertRaises(ValueError):
            verify(self.project)
        with self.assertRaises(ValueError):
            directory(self.project, '../07')

    def test_pause_extend_resume_and_editorial_changes(self):
        ledger = self.ledger()
        ledger.begin(60, 3, 1, 0)
        start = ledger.data['started']
        with patch('agent.budget.time.time', return_value=start + 10):
            ledger.reserve('screen', '01', 'a')
            with self.assertRaises(ValueError):
                ledger.change('pause')
            ledger.finish('no_confirmed_gain')
            ledger.change('pause')
        ledger.task_path.write_text('状态：已确认\n## 1. 补充说明')
        ledger = self.ledger()
        with patch('agent.budget.time.time', return_value=start + 110):
            self.assertEqual(ledger.snapshot()['remaining']['seconds'], 50)
            with self.assertRaises(ValueError):
                ledger.reserve('screen', '02', 'b')
            ledger.change('extend', seconds=90, candidates=2)
            ledger.change('resume')
            self.assertEqual(ledger.remaining(), 80)
            self.assertEqual(ledger.snapshot()['remaining']['candidates'], 1)
            ledger.change('close')
        self.assertEqual(self.ledger().snapshot()['remaining']['seconds'], 80)

    def test_closed_status_and_prepare_after_release(self):
        from agent.controller import main
        task = self.project / 'optimization-task.json'
        spec = json.loads((ROOT / OP / task.name).read_text())
        spec['baseline'] = 'old_cuda'
        task.write_text(json.dumps(spec))
        old = dict(self.pin, implementations={'cuda': 'old_cuda'})
        ledger = Ledger(self.project, spec, old)
        ledger.begin(60, 3, 1, 0)
        ledger.change('close')
        with patch('agent.controller.task_project', return_value=self.project), patch('builtins.print'):
            for mode in ('status', 'prepare'):
                self.assertEqual(main(['campaign', mode, '--task', str(task)]), 0)
        self.assertEqual(json.loads(task.read_text())['baseline'], self.pin['implementations']['cuda'])
        self.assertFalse(ledger.path.exists())
        archive, = (self.project / 'reports/optimize/history').glob('*.json')
        self.assertEqual(json.loads(archive.read_text())['release'], old)

    def test_unconfirmed_and_stale_state(self):
        book = self.project / 'optimization-task.md'
        book.write_text('等待确认\n## 1. 历史\n已确认')
        with self.assertRaises(ValueError):
            self.ledger().begin(30, 2, 2, 0)
        book.write_text('已确认')
        ledger = self.ledger()
        ledger.begin(30, 2, 2, 0)
        stale = self.ledger()
        ledger.reserve('screen', '07', 'a')
        with self.assertRaises(ValueError):
            stale.reserve('screen', '08', 'b')
        ledger.finish('interrupted')
        self.assertEqual(self.ledger().snapshot()['remaining']['rounds'], 1)
        with self.assertRaises(ValueError):
            self.ledger().reserve('retest', '07', 'a')

    def test_registry_late_import_uses_candidate_package(self):
        path = self.project / 'experiments/experiment-optimize-07'
        shutil.copytree(ROOT / OP / 'experiments/experiment-optimize-07', path)
        gpu = dict(self.task, backend='cuda', baseline='cuda_b256', candidates=['cuda_opt07'])
        exp = Experiment(self.project, gpu, '07')
        self.assertNotIn('cuda_opt07', exp.trusted.entries[gpu['operator']].implementations('cuda'))
        self.assertEqual(exp.options[0].name, 'cuda_opt07')
        self.assertTrue(exp.unchanged())
        (path / 'workloads.py').write_text('changed')
        self.assertFalse(exp.unchanged())

    def test_budget_and_task_change(self):
        ledger = self.ledger()
        ledger.begin(10, 2, 1, 1)
        ledger.reserve('screen', '07', 'a')
        ledger.finish('initial_pass')
        for args in [('screen', '08', 'a'), ('retest', '07', 'b')]:
            with self.assertRaises(ValueError):
                self.ledger().reserve(*args)
        ledger.reserve('diagnose', 'memory', 'a')
        ledger.finish('failed')
        with self.assertRaises(ValueError):
            self.ledger().reserve('diagnose', 'memory', 'a')
        with patch('agent.budget.time.time', return_value=ledger.data['started'] + 11):
            with self.assertRaises(ValueError):
                self.ledger().remaining()
        self.task['seed'] += 1
        with self.assertRaises(ValueError):
            self.ledger()

    def test_parent_comparison_counts_as_round_not_new_candidate(self):
        ledger = self.ledger()
        ledger.begin(30, 3, 2, 0)
        ledger.reserve('screen', '07/cuda_a', 'a')
        ledger.finish('no_confirmed_gain')
        ledger.reserve('parent', '07/cuda_a/parent/06/cuda_b', 'b')
        ledger.finish('parent_comparison')
        self.assertEqual(ledger.snapshot()['remaining']['candidates'], 1)
        self.assertEqual(ledger.snapshot()['remaining']['rounds'], 1)
        ledger.reserve('screen', '08/cuda_c', 'c')
        ledger.finish('no_confirmed_gain')
        self.assertEqual(ledger.snapshot()['remaining']['candidates'], 0)

    def test_restore_is_checked_and_never_overwrites(self):
        archive = self.root / 'e.zip'
        folder = self.project / 'runs/run-01'
        folder.mkdir(parents=True)
        (folder / 'result.json').write_text('{}')
        transfer(self.project, archive)
        shutil.rmtree(folder)
        transfer(self.project, archive, True)
        self.assertEqual((folder / 'result.json').read_text(), '{}')
        with self.assertRaises(ValueError):
            transfer(self.project, archive, True)
        bad = self.root / 'bad.zip'
        with ZipFile(bad, 'w') as z:
            z.writestr('run-02/../evil', 'bad')
            z.writestr('manifest.json', json.dumps(dict(project=self.project.name, files={'run-02/../evil': 'x'})))
        with self.assertRaises(ValueError):
            transfer(self.project, bad, True)
