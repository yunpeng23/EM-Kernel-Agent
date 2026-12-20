import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import documents as docs
from agent.baseline import digest
from agent.budget import Ledger
from agent.device_lock import exclusive
from agent.measurement import summarize
from agent.report_evidence import evidence, qualified
from agent.source_inventory import inventory
from agent.workflow import write_json


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / 'family' / 'operator'
        self.project.mkdir(parents=True)
        self.task = self.project / 'development-task.md'
        self.task.write_text(''.join(f'## {n}. section\n状态：已确认\n' for n in range(12)))
        (self.project / 'optimization-task.md').write_text(self.task.read_text())

    def command(self, mode, *args, expected=0):
        output = io.StringIO()
        with contextlib.redirect_stderr(output), contextlib.redirect_stdout(output):
            result = docs.main([mode, '--project', str(self.project), '--stage', 'development', *args])
        self.assertEqual(result, expected, output.getvalue())

    def fill(self, text):
        return text.replace('待填写', 'CPU 对照范围', 1).replace('待填写', '未测，测试机无硬件计数器权限')

    def test_templates_and_missing_sections(self):
        for kind in docs.KINDS:
            path = self.project / 'report.md'
            text = docs.skeleton(kind, path, self.task)
            self.assertNotIn('提示词', text)
            with self.assertRaises(ValueError):
                docs.lint(path, kind, text)
            text = self.fill(text)
            docs.lint(path, kind, text)
            for bad in [text.replace('## 1.', '## 8.'), text + '\n[run](missing.json)',
                        text + '\n| item | |', text.replace('CPU 对照范围', '未测')]:
                with self.assertRaises(ValueError):
                    docs.lint(path, kind, bad)

    def test_gate_resume_and_drift(self):
        self.command('init')
        self.command('init', expected=2)
        self.command('bind', '--reason', '设备不可用，构建中止')
        self.command('status')
        self.command('select', '--decision', 'deliver')
        self.command('finish', expected=2)
        self.command('select', '--decision', 'blocked')
        self.command('finish', expected=2)
        for f in self.project.glob('reports/develop/*.md'):
            f.write_text(self.fill(f.read_text()))
        self.command('finish')
        self.command('check')
        f.write_text(f.read_text() + 'changed')
        self.command('check', expected=2)
        self.task.write_text(self.task.read_text() + 'editorial')
        self.command('finish', expected=2)
        self.command('rebind', '--reason', '仅修订标题')
        self.command('finish')

    def test_empty_physics_fails(self):
        from emkernels.test.validation import required_physics
        with patch('emkernels.test.validation.physical_cases', return_value=[]):
            with self.assertRaises(ValueError):
                required_physics('missing')

    def test_device_lock_contention_and_release(self):
        with patch('agent.device_lock.Path.home', return_value=self.project):
            with exclusive('test'):
                with self.assertRaises(RuntimeError), exclusive('test'):
                    pass
                with exclusive('other'):
                    pass
            with exclusive('test'):
                pass

    def test_wait_and_accounting(self):
        ledger = Ledger(self.project, {}, {})
        ledger.begin(90, 3, 2, 0)
        start = ledger.data['started']
        with patch('agent.budget.time.time', return_value=start + 5):
            ledger.change('pause', reason='review')
        with patch('agent.budget.time.time', return_value=start + 300):
            self.assertEqual(ledger.snapshot()['remaining']['seconds'], 85)
            ledger.change('resume')
            for key in ('01', '02'):
                ledger.reserve('screen', key, 'id', source='same', parent='root')
                ledger.finish('failed')
            self.assertEqual(ledger.snapshot()['counts']['unique_sources'], 1)
            self.assertEqual(ledger.snapshot()['remaining']['candidates'], 0)

    def make_result(self, speed):
        source = self.project / 'experiments/experiment-optimize-01'
        source.mkdir(parents=True, exist_ok=True)
        (source / 'config').write_text('abc')
        files = inventory(source)
        pin = dict(inventory_sha256=digest(files), implementations={'cuda': 'old'})
        task = dict(operator='family.operator', backend='cuda', candidates=['new'], baseline='old',
                    seed=1, cases=[[2], [3]], dtype='float32', measurement=dict(repeats=3),
                    acceptance=dict(min_speedup=1.04, max_regression=.03))
        measurements = []
        for i, ratio in enumerate((speed, 1.5)):
            a = dict(device_event_ms=ratio, host_sync_ms=2)
            b = dict(device_event_ms=1, host_sync_ms=2)
            measurements.append(dict(case=f'({i+2},)/float32/seed={i+1}',
                                     samples=[dict(baseline=a, candidate=b, order=['baseline', 'candidate'],
                                                   repeat=j) for j in range(3)]))
        summary = summarize(measurements, 'cuda', task['acceptance'], 1)
        checks = [dict(case=m['case'], passed=True, max_abs_error=0) for m in measurements]
        trial = dict(candidate='new', status='initial_pass', validation=checks,
                     workload_validation=checks, measurements=measurements, summary=summary)
        result = dict(run_id='run-01', format='em-kernel-run-v3', action='screen', task=task, release=pin,
                      baseline_files=files, baseline='old', baseline_validation=checks, source_files=files,
                      framework_files=files, baseline_workload_validation=checks, experiment_files=files,
                      experiment_path=str(source), status='completed', environment=dict(backend='cuda', logical_device=0,
                                                                             pci_bus_id='test', gpu_name='test'),
                      experiment_identity=digest([pin, dict(baseline=files, experiment=files)]), trials=[trial])
        result['source_identity'] = digest({'agent': files, 'frameworks/EM-Kernel-Lib': files,
                                            'experiment': files, 'baseline': files})
        folder = self.project / 'runs/run-01'
        folder.mkdir(parents=True, exist_ok=True)
        write_json(folder / 'task.json', task)
        write_json(folder / 'result.json', result)
        return pin, result

    def test_regression_cannot_pass_on_average(self):
        pin, result = self.make_result(.95)
        with self.assertRaisesRegex(ValueError, 'threshold'):
            evidence(self.project, 'run-01', '01', 'release', pin)
        result['trials'][0]['status'] = 'no_confirmed_gain'
        write_json(self.project / 'runs/run-01/result.json', result)
        self.assertFalse(evidence(self.project, 'run-01', '01', 'release', pin)['eligible'])

    def test_parent_mixed_summary_and_source(self):
        pin, result = self.make_result(1.15)
        a = evidence(self.project, 'run-01', '01', 'release', pin)
        b = dict(a, run='run-02', action='retest')
        self.assertTrue(qualified([a, b]))
        self.assertFalse(qualified([a, dict(b, action='parent')]))
        self.assertFalse(qualified([a, dict(b, comparison='other')]))
        result['trials'][0]['summary']['geometric_mean_speedup'] = 2
        write_json(self.project / 'runs/run-01/result.json', result)
        with self.assertRaisesRegex(ValueError, 'summary'):
            evidence(self.project, 'run-01', '01', 'release', pin)
        (self.project / 'experiments/experiment-optimize-01/config').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'source mismatch'):
            evidence(self.project, 'run-01', '01', 'release', pin)


class MagneticIntegrationTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('EM_KERNEL_TEST_CUDA') == '1', 'requires NVIDIA')
    def test_default_legacy_fused_routes(self):
        from emkernels import registry
        from emkernels.registry.candidates import MAG
        from emkernels.test.validation import validate_routes
        from agent.backends import Backend
        results = validate_routes(registry, MAG, Backend('cuda'), 'cuda_fused')
        self.assertEqual(len(results), 45)
        self.assertEqual({row['route'] for row in results}, {'default', 'cuda_b256', 'cuda_fused'})
        self.assertTrue(all(row['passed'] for row in results))
