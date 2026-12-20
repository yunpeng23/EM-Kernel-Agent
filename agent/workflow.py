"""One agent, one workspace: validate, measure, search and report; no handoff queue."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np
from agent.backends import Backend
from agent.device_lock import gpu_lock
from agent.measurement import BudgetExpired, deadline_check, paired, summarize, timed
from emkernels.registry.candidates import OPERATORS, candidates, canonical, project_path
import emkernels
from agent.source_inventory import inventory
from emkernels.test.validation import check, fingerprint, resolve, validate
from emkernels.workloads import load_task, make_case, validate_task

ROOT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path = Path(path)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    temporary.replace(path)


@contextmanager
def project_lock(project):
    project.mkdir(parents=True, exist_ok=True)
    lock = project / '.run.lock'
    try:
        with lock.open('x', encoding='utf-8') as handle:
            handle.write('Single optimization controller. Remove only after confirming no process is active.\n')
    except FileExistsError as exc:
        raise RuntimeError('another run is active or a stale .run.lock remains in ' + str(project)) from exc
    try:
        yield
    finally:
        lock.unlink()


def report(run_dir, result):
    rows = ['# 电磁算子自动优化运行记录', '',
            '- 状态：' + result['status'],
            '- 算子：`' + result['task']['operator'] + '`；后端：`' + result['task']['backend'] + '`',
            '- 保留基准 `' + result.get('recommended', 'none') + '`，候选推荐由独立评审决定。',
            '- 源码身份：`' + result['source_identity'] + '`',
            '- 原始数据与文件清单：[result.json](result.json)',
            '- 框架工具路径 `' + result['framework_path'] + '`',
            '- 对照路径 `' + result.get('parent_path', result.get('baseline_path', result['framework_path'])) + '`',
            '- 候选路径 `' + result.get('experiment_path', result.get('baseline_path', result['framework_path'])) + '`', '',
            '| 候选 | 状态 | 几何平均加速比 | 95% bootstrap 区间 |',
            '| --- | --- | --- | --- |']
    for item in result['trials']:
        summary = item.get('summary', {})
        speed = summary.get('geometric_mean_speedup')
        interval = summary.get('bootstrap_95_interval')
        rows.append('| ' + item['candidate'] + ' | ' + item['status'] + ' | ' +
                    (f'{speed:.3f}' if speed is not None else '未测') + ' | ' +
                    (f'{interval[0]:.3f}–{interval[1]:.3f}' if interval else '未测') + ' |')
    rows += ['', '计时口径：CPU 为同步 host 耗时；CUDA 为当前 stream 的 device event 窗口，另存 host 耗时。',
             '包含返回数组分配与算子调用，不含输入传输、首次 JIT 编译、参考实现及正确性检查。',
             '核时间另用 CUPTI 或 NCU 采集，DRAM 指标需另用 NCU 采集。GPU 空闲性须在目标设备检查。',
             '时间预算在阶段及采样之间检查，不抢占正在执行的 Python / CUDA 调用。',
             '独立代码评审、用户理解、人工批准、正式采纳及发布：均未由执行器确认。', '',
             '停止原因：' + result.get('stop_reason', result['status']), '']
    (run_dir / 'report.md').write_text('\n'.join(rows), encoding='utf-8')


def start_run(project, spec, backend, kind, experiment=None):
    runs = project / 'runs'
    numbers = (int(p.name[4:]) for p in runs.glob('run-*')
               if p.name[4:].isascii() and p.name[4:].isdigit())
    run_id = f'run-{max(numbers, default=0) + 1:02d}'
    run_dir = runs / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    framework = Path(emkernels.__file__).resolve().parent
    sources = {'agent': ROOT / 'agent', 'frameworks/EM-Kernel-Lib': framework}
    if experiment:
        sources.update(experiment.paths)
    manifests = {key: inventory(folder) for key, folder in sources.items()}
    identity = hashlib.sha256(json.dumps(manifests, sort_keys=True).encode()).hexdigest()
    result = dict(format=kind, run_id=run_id, task=spec, status="running",
                  environment=backend.environment(), agent_path=str(sources['agent']),
                  source_files=manifests['agent'], source_identity=identity,
                  framework_path=str(framework), framework_files=manifests['frameworks/EM-Kernel-Lib'])
    if experiment:
        result.update(release=experiment.pin, reference_path=str(experiment.source),
                      experiment_identity=experiment.identity)
        for role, path in experiment.paths.items():
            result[role + '_path'] = str(path)
            result[role + '_files'] = manifests[role]
    return run_dir, result, sources, manifests


def benchmark(spec, implementation, root):
    """Time one implementation without ranking alternatives."""
    validate_task(spec, development=True)
    with gpu_lock(spec['backend'], spec.get('device', 0)):
        return _benchmark(spec, implementation, root)


def _benchmark(spec, implementation, root):
    backend = Backend(spec['backend'], spec.get('device', 0))
    backend.operator = spec['operator']
    options = {c.name: c for c in candidates(backend.operator, backend)}
    if implementation not in options:
        raise ValueError('unknown implementation: ' + implementation)
    target = options[implementation]
    project = task_project(root, spec)
    with project_lock(project):
        directory, result, sources, manifests = start_run(project, spec, backend, 'em-development-run-v1')
        result.update(implementation=implementation, measurements=[])
        write_json(directory / 'task.json', spec)
        write_json(directory / 'result.json', result)
        settings = spec['measurement']
        start = time.monotonic()
        deadline = start + spec['budget']['max_seconds']
        try:
            result['validation'] = validate(target, backend.operator, backend)
            for i, shape in enumerate(spec['cases']):
                deadline_check(deadline)
                case = make_case(backend.operator, shape, spec['dtype'], spec['seed'] + i, spec.get('parameters'))
                row = dict(case=case.name, validation=check(target, case, backend), samples=[])
                result['measurements'].append(row)
                deadline_check(deadline)
                arrays = backend.prepare(case.arrays)
                before = fingerprint(arrays, backend)
                for _ in range(settings['warmup']):
                    deadline_check(deadline)
                    target.run(arrays, case.params)
                backend.sync()
                for _ in range(settings['repeats']):
                    deadline_check(deadline)
                    row['samples'].append(timed(target, arrays, case.params, backend, settings['batch']))
                if fingerprint(arrays, backend) != before:
                    raise ValueError('timed implementation mutated inputs')
                row['median_ms'] = {}
                for metric in row['samples'][0]:
                    values = np.array([x[metric] for x in row['samples']])
                    if not np.all(np.isfinite(values) & (values > 0)):
                        raise ValueError('invalid timing sample')
                    row['median_ms'][metric] = float(np.median(values))
                del arrays, case
                write_json(directory / 'result.json', result)
            result['status'] = 'completed'
        except (Exception, KeyboardInterrupt) as exc:
            result.update(status='failed', stop_reason=type(exc).__name__ + ': ' + str(exc))
        finally:
            if any(inventory(folder) != manifests[key] for key, folder in sources.items()):
                result.update(status='failed', stop_reason='source changed during execution')
            result['elapsed_seconds'] = time.monotonic() - start
            write_json(directory / 'result.json', result)
            lines = ['# 开发性能测量', '', implementation + ' · ' + result['status'], '',
                     '[样本与源码清单](result.json)', '']
            if result['status'] == 'completed':
                lines.extend(['| 规格 | CUDA event 中位数 µs | 同步 host 中位数 µs |', '| --- | ---: | ---: |'])
                for row in result['measurements']:
                    m = row['median_ms']
                    event = format(m['device_event_ms'] * 1000, '.3f') if 'device_event_ms' in m else '不适用'
                    lines.append(f"| {row['case']} | {event} | {m['host_sync_ms'] * 1000:.3f} |")
            else:
                lines.append(result['stop_reason'])
            (directory / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        return directory, result


def task_project(root, spec):
    # A registered qualified name maps to its category, including future families.
    parts = spec['operator'].split('.')
    if len(parts) > 1 and spec['name'] == parts[-1] and all(p.isidentifier() for p in parts):
        return Path(root).resolve() / 'projects' / Path(*parts)
    return Path(root).resolve() / 'projects' / project_path(spec['name'])


def optimize(spec, root=None, *, experiment=None, ledger=None, action='screen', key=None):
    validate_task(spec)
    project = task_project(Path.cwd() if root is None else root, spec)
    with project_lock(project), gpu_lock(spec["backend"], spec.get("device", 0)):
        if experiment and experiment.project != project:
            raise ValueError('task project mismatch')
        if spec['backend'] == 'cuda' and not ledger and action != 'replay':
            raise ValueError('CUDA optimization requires a campaign or explicit replay')
        if action == 'retest' and not ledger:
            raise ValueError('retest requires campaign state')
        if not experiment and spec['backend'] == 'cuda':
            from agent.experiment import Experiment
            experiment = Experiment(project, spec)
        if experiment and not experiment.unchanged():
            raise ValueError('source changed before execution')
        if experiment and action not in ('screen', 'parent', 'replay', 'retest'):
            raise ValueError('unknown action')
        if ledger:
            from agent.baseline import digest
            if len(experiment.options) != 1:
                raise ValueError('one mechanism per reservation')
            env = Backend(spec['backend'], spec.get('device', 0)).environment()
            fields = ('backend', 'logical_device', 'gpu_name', 'pci_bus_id', 'driver', 'runtime', 'cupy', 'numpy')
            device = {k: env.get(k) for k in fields}
            source = digest(experiment.manifests.get('experiment', experiment.manifests['baseline']))
            parent = digest(experiment.manifests.get('parent', experiment.manifests['baseline']))
            identity = digest([experiment.identity, inventory(ROOT / 'agent'), device,
                               inventory(Path(emkernels.__file__).resolve().parent)])
            left = ledger.reserve(action, key, identity, source=source, parent=parent)
            limit = time.monotonic() + left
        else:
            limit = float('inf')
        try:
            path, result = _execute(spec, project, experiment, action, limit)
        except BaseException:
            if ledger:
                ledger.finish('failed')
            raise
        if ledger:
            status = result['status']
            if status == 'completed':
                status = result['trials'][0]['status']
            ledger.finish(status, path.name)
        return path, result


def _execute(spec, project, experiment, action, limit):
    validate_task(spec)
    # Resolve and fail early: a CUDA request must never become a CPU performance run.
    backend = Backend(spec['backend'], spec.get('device', 0))
    backend.operator = spec['operator']
    if experiment:
        available = [experiment.baseline] + experiment.options
        checks = experiment.checks
        create_case = experiment.make_case
    else:
        available = candidates(spec['operator'], backend)
        checks = sys.modules[__name__]
        create_case = make_case
    baseline_id = experiment.baseline.name if experiment else spec.get("baseline", available[0].name)
    baseline = next((c for c in available if c.name == baseline_id), None)
    if baseline is None:
        raise ValueError("unavailable baseline: " + baseline_id)
    options = [c for c in available if c.name != baseline_id]
    if 'candidates' in spec:
        by_name = {c.name: c for c in options}
        if any(name not in by_name for name in spec['candidates']):
            raise ValueError('unavailable candidate; choose from ' + ', '.join(by_name))
        options = [by_name[name] for name in spec['candidates']]
    options = options[:spec['budget']['max_candidates']]
    run_dir, result, sources, manifests = start_run(project, spec, backend, 'em-kernel-run-v3', experiment)
    result.update(action=action, baseline=baseline.name, trials=[], recommended=baseline.name,
                  scope='registered local implementations and parameter search; no model API invoked',
                  adoption='not performed')
    write_json(run_dir / 'task.json', spec)
    write_json(run_dir / 'result.json', result)
    deadline = min(limit, time.monotonic() + spec['budget']['max_seconds'])
    started = time.monotonic()
    try:
        deadline_check(deadline)
        result['baseline_validation'] = checks.validate(baseline, spec['operator'], backend)
        if experiment and backend.name == 'cuda':
            from emkernels.test.validation import validate_routes
            result['baseline_routes'] = validate_routes(
                experiment.parent_registry or experiment.trusted.registry,
                spec['operator'], backend, baseline.name)
        result['baseline_workload_validation'] = []
        if experiment and not experiment.unchanged():
            raise ValueError('experiment changed during load')
        # Pin actual benchmark expectations once, separately from all candidate code.
        workloads = []
        for i, shape in enumerate(spec['cases']):
            deadline_check(deadline)
            case = create_case(spec['operator'], shape, spec['dtype'], spec['seed'] + i, spec.get('parameters'))
            expected = checks.resolve(spec['operator'])(case.arrays, case.params)
            result['baseline_workload_validation'].append(checks.check(baseline, case, backend, expected))
            workloads.append((case, expected))
        extras = []
        for shape in (experiment.pin.get('extra_cases', []) if experiment else []):
            case = create_case(spec['operator'], shape, spec['dtype'], spec['seed'], spec.get('parameters'))
            expected = checks.resolve(spec['operator'])(case.arrays, case.params)
            result['baseline_workload_validation'].append(checks.check(baseline, case, backend, expected))
            extras.append((case, expected))
        for index, candidate in enumerate(options):
            deadline_check(deadline)
            trial = dict(candidate=candidate.name, mechanism=candidate.mechanism, status='validating')
            result['trials'].append(trial)
            try:
                trial['validation'] = checks.validate(candidate, spec['operator'], backend)
                if experiment and backend.name == 'cuda':
                    trial['routes'] = validate_routes(experiment.registry, spec['operator'], backend, candidate.name)
                trial['workload_validation'] = []
                trial['measurements'] = []
                for case, expected in extras + workloads:
                    deadline_check(deadline)
                    trial['workload_validation'].append(checks.check(candidate, case, backend, expected))
                for case, expected in workloads:
                    deadline_check(deadline)
                    arrays = backend.prepare(case.arrays)
                    before = fingerprint(arrays, backend)
                    samples = paired(baseline, candidate, arrays, case.params, backend,
                                     spec['measurement'], np.random.default_rng(spec['seed'] + index), deadline)
                    if fingerprint(arrays, backend) != before:
                        raise ValueError('timed candidate mutated inputs')
                    trial['measurements'].append(dict(case=case.name, samples=samples))
                trial['summary'] = summarize(trial['measurements'], backend.name, spec['acceptance'], spec['seed'])
                eligible = trial['summary']['eligible_for_recommendation']
                deadline_check(deadline)
                trial['status'] = 'no_confirmed_gain'
                if action == 'parent':
                    trial['status'] = 'parent_comparison'
                elif eligible:
                    trial['status'] = {'retest': 'ready_for_review', 'replay': 'replay_only'}.get(action, 'initial_pass')
            except BudgetExpired:
                trial['status'] = 'incomplete_budget'
                raise
            except Exception as exc:
                trial.update(status='rejected', error=type(exc).__name__ + ': ' + str(exc))
            write_json(run_dir / 'result.json', result)
        deadline_check(deadline)
        result.update(status='completed', stop_reason='registered candidate search completed')
    except BudgetExpired as exc:
        result.update(status='budget_exhausted', stop_reason=str(exc))
    except KeyboardInterrupt:
        result.update(status='interrupted', stop_reason='user interrupt')
    except Exception as exc:
        result.update(status='failed', stop_reason=type(exc).__name__ + ': ' + str(exc))
    finally:
        try:
            changed = any(inventory(folder) != manifests[key] for key, folder in sources.items())
            if experiment:
                changed |= json.loads((project / 'baseline/release.json').read_text()) != experiment.pin
        except (ValueError, OSError):
            changed = True
        if changed:
            result.update(status='failed', stop_reason='source changed during execution', recommended=baseline.name)
            for trial in result['trials']:
                trial.update(status='invalid_source')
                trial.pop('summary', None)
        result['elapsed_seconds'] = time.monotonic() - started
        write_json(run_dir / 'result.json', result)
        report(run_dir, result)
    return run_dir, result


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == 'gpu-check':
        from agent.device_lock import main as manual
        return manual(argv[1:])
    if argv and argv[0] == 'documents':
        from agent.documents import main as documents
        return documents(argv[1:])
    if argv and argv[0] in ('experiment', 'diagnose', 'campaign', 'evidence'):
        from agent.controller import main as control
        return control(argv)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for entry in ('documents', 'gpu-check', 'campaign', 'experiment', 'diagnose', 'evidence'):
        sub.add_parser(entry, help='see ' + entry + ' --help')
    preview = sub.add_parser('defaults', help='preview new task defaults without starting a run')
    preview.add_argument('stage', choices=('development', 'optimization'))
    sub.add_parser('list', help='list supported electromagnetic operators')
    for command in ('doctor', 'validate'):
        p = sub.add_parser(command)
        p.add_argument('--backend', choices=('numpy', 'cuda'), default='numpy')
        p.add_argument('--device', type=int, default=0)
        if command == 'validate':
            p.add_argument('--operator', type=canonical, choices=OPERATORS, required=True)
    p = sub.add_parser('optimize')
    p.add_argument('--task', required=True)
    p.add_argument('--backend', choices=('numpy', 'cuda'))
    p.add_argument('--device', type=int)
    args = parser.parse_args(argv)
    try:
        if args.command == 'defaults':
            path = Path('workspace/defaults') / (args.stage + '.json')
            values = json.loads(path.read_text())
            minutes = values.get('budget_minutes')
            if type(minutes) is not int or minutes <= 0:
                raise ValueError('invalid default budget')
            result = dict(defaults=values, total_seconds=minutes * 60)
            if args.stage == 'optimization':
                count = values.get('initial_candidates')
                gain, loss = values.get('min_improvement'), values.get('max_case_regression')
                if (type(count) is not int or count <= 0 or
                        any(type(x) not in (float, int) or not 0 <= x < 1 for x in (gain, loss))):
                    raise ValueError('invalid candidate count or acceptance defaults')
                result['acceptance'] = dict(min_speedup=1 + gain, max_regression=loss)
            print(json.dumps(result, indent=2))
        elif args.command == 'list':
            print(json.dumps(dict(operators=OPERATORS, backends=['numpy', 'cuda']), indent=2))
        elif args.command == 'doctor':
            with gpu_lock(args.backend, args.device):
                print(json.dumps(Backend(args.backend, args.device).environment(), indent=2))
        elif args.command == 'validate':
            with gpu_lock(args.backend, args.device):
                backend = Backend(args.backend, args.device)
                values = []
                for candidate in candidates(args.operator, backend):
                    try:
                        values.append(dict(candidate=candidate.name, passed=True,
                                           checks=validate(candidate, args.operator, backend)))
                    except Exception as exc:
                        values.append(dict(candidate=candidate.name, passed=False, error=str(exc)))
                print(json.dumps(values, indent=2))
                return 0 if all(item['passed'] for item in values) else 1
        else:
            spec = load_task(args.task)
            if args.backend:
                spec['backend'] = args.backend
            if args.device is not None:
                spec['device'] = args.device
            if spec['backend'] == 'cuda':
                if args.backend or args.device is not None:
                    raise ValueError('use confirmed device and backend in task JSON')
                from agent.controller import main as control
                names = spec.get('candidates', [])[:spec['budget']['max_candidates']]
                if not names:
                    raise ValueError('specify approved candidate IDs')
                for name in names:
                    code = control(['experiment', '--task', args.task, '--implementation', name])
                    if code:
                        return code
                return 0
            path, result = optimize(spec)
            print(json.dumps(dict(run=str(path), status=result['status'], recommended=result['recommended']), indent=2))
            return 1 if result['status'] in ('failed', 'interrupted') else 0
    except (ValueError, RuntimeError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
