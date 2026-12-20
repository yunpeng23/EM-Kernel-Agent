"""Read archived results without importing experimental code or running a task."""
import json
import math
from pathlib import Path
import re
from statistics import median

from agent.baseline import digest
from agent.measurement import summarize
from agent.source_inventory import inventory


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def manifest(project, row, role):
    name = Path(row[role + '_path']).name
    require(name.startswith('experiment-'), 'expected experiment directory for ' + role)
    path = project / 'experiments' / name
    files = row[role + '_files']
    require(files and path.is_dir() and not path.is_symlink() and inventory(path) == files,
            'source mismatch: ' + str(path))
    return name, digest(files)


def verify_samples(rows, task):
    require(len(rows) == len(task['cases']), 'incomplete cases')
    for index, (row, shape) in enumerate(zip(rows, task['cases'])):
        require(row['case'] == f"{tuple(shape)}/{task['dtype']}/seed={task['seed'] + index}",
                'workload identity mismatch')
        require(len(row['samples']) == task['measurement']['repeats'], 'incomplete samples')


def median_us(samples, metric, side=None):
    values = [(x[side] if side else x)[metric] for x in samples]
    require(all(math.isfinite(v) and v > 0 for v in values), 'invalid timing')
    return median(values) * 1000


def passed(rows):
    require(rows and all(x['passed'] is True and math.isfinite(x['max_abs_error']) for x in rows),
            'missing or failed validation')
    return max(x['max_abs_error'] for x in rows)


def evidence(project, run, candidate=None, parent=None, pin=None):
    require(re.fullmatch(r'run-[0-9]{2,}', run), 'invalid run name')
    folder = project / 'runs' / run
    r = read(folder / 'result.json')
    task, env = r['task'], r['environment']
    require(r['run_id'] == run and task == read(folder / 'task.json'), 'run/task mismatch')
    require(task['operator'] == project.parent.name + '.' + project.name, 'operator mismatch')
    require(task['backend'] == env['backend'], 'backend mismatch')
    if task['backend'] == 'cuda':
        require(env['logical_device'] == task.get('device', 0) and env['pci_bus_id'] and env['gpu_name'],
                'missing or mismatched GPU identity')
    sources = {'agent': r['source_files'], 'frameworks/EM-Kernel-Lib': r['framework_files']}
    sources.update({role: r[role + '_files'] for role in ('baseline', 'experiment', 'parent')
                    if role + '_files' in r})
    require(digest(sources) == r['source_identity'], 'source inventory identity mismatch')
    opt = candidate is not None
    expected = 'em-kernel-run-v3' if opt else 'em-development-run-v1'
    require(r['format'] == expected and r['status'] != 'running', 'wrong stage or unfinished run')
    action = r.get('action', 'development')
    rows = []
    result = dict(run=run, action=action, hash=digest(r), rows=rows,
                  device=env.get('gpu_name', env['backend']), bus=env.get('pci_bus_id', 'CPU'),
                  measurement=task['measurement'], status=r['status'], eligible=False)
    if opt:
        require(action in ('screen', 'parent', 'retest'), 'diagnostics/replay cannot count as paired evidence')
        require(r['release'] == pin and digest(r['baseline_files']) == pin['inventory_sha256'],
                'frozen release mismatch')
        require(task['baseline'] == pin['implementations'][task['backend']], 'wrong baseline')
        name, source = manifest(project, r, 'experiment')
        require(name == 'experiment-optimize-' + candidate, 'wrong candidate directory')
        roles = {'baseline': r['baseline_files'], 'experiment': r['experiment_files']}
        if action == 'parent':
            parent_name, result['parent_source'] = manifest(project, r, 'parent')
            require(parent_name == 'experiment-optimize-' + str(parent), 'wrong direct parent')
            roles['parent'] = r['parent_files']
        else:
            require('parent_files' not in r and r['baseline'] == task['baseline'], 'mixed comparison')
        require(digest([pin, roles]) == r['experiment_identity'], 'experiment identity mismatch')
        require(len(task['candidates']) == 1 and len(r['trials']) <= 1, 'one candidate per run')
        trial = r['trials'][0] if r['trials'] else {}
        key = task['candidates'][0]
        require(trial.get('candidate', key) == key, 'candidate implementation mismatch')
        result.update(source=source, implementation=key, baseline=r['baseline'],
                      comparison=digest([task, source, r['source_files'], r['framework_files'],
                                         {k: env.get(k) for k in ('gpu_name', 'pci_bus_id', 'driver',
                                                                  'runtime', 'cupy', 'numpy', 'logical_device')}]))
    else:
        trial = r
        name, source = manifest(project, r, 'framework')
        require(name.startswith('experiment-develop-'), 'expected development source')
        result.update(source=source, implementation=r['implementation'])
    if r['status'] != 'completed' or trial.get('status') == 'rejected':
        result.update(status=trial.get('status') if r['status'] == 'completed' else r['status'],
                      error=trial.get('error') or r.get('stop_reason') or r.get('error') or r['status'])
        return result
    measurements = trial['measurements']
    verify_samples(measurements, task)
    metric = 'device_event_ms' if task['backend'] == 'cuda' else 'host_sync_ms'
    result['metric'] = metric
    result['error_max'] = passed(trial['validation'])
    if opt:
        passed(r['baseline_validation'])
        for checks in (r['baseline_workload_validation'], trial['workload_validation']):
            require({x['case'] for x in measurements} <= {x['case'] for x in checks}, 'missing workload check')
            result['error_max'] = max(result['error_max'], passed(checks))
        summary = summarize(measurements, task['backend'], task['acceptance'], task['seed'])
        require(summary == trial['summary'], 'summary differs from raw samples')
        eligible = summary['eligible_for_recommendation'] and action != 'parent'
        status = ('parent_comparison' if action == 'parent' else 'no_confirmed_gain' if not eligible
                  else 'initial_pass' if action == 'screen' else 'ready_for_review')
        require(status == trial['status'], 'threshold/status mismatch')
        for xs in [r.get('baseline_routes'), trial.get('routes')]:
            if xs:
                result['error_max'] = max(result['error_max'], passed(xs))
        result.update(eligible=eligible, status=status, speed=summary['geometric_mean_speedup'],
                      interval=summary['bootstrap_95_interval'], thresholds=task['acceptance'])
    for i, measurement in enumerate(measurements):
        samples = measurement['samples']
        if opt:
            require(all(sorted(s['order']) == ['baseline', 'candidate'] and s['repeat'] == j
                        for j, s in enumerate(samples)), 'bad pair order')
            detail = summary['cases'][i]
            rows.append([measurement['case'], *(median_us(samples, m, side)
                         for m in (metric, 'host_sync_ms') for side in ('baseline', 'candidate')),
                         detail['paired_speedup'], 100 * detail['paired_time_change'],
                         100 * detail['baseline_relative_iqr'], 100 * detail['candidate_relative_iqr']])
        else:
            check = measurement['validation']
            require(check['case'] == measurement['case'], 'workload validation mismatch')
            result['error_max'] = max(result['error_max'], passed([check]))
            for m in (metric, 'host_sync_ms'):
                require(math.isclose(measurement['median_ms'][m] * 1000, median_us(samples, m)), 'wrong median')
            rows.append([measurement['case'], median_us(samples, metric), median_us(samples, 'host_sync_ms')])
    return result


def qualified(records):
    """A parent comparison can never substitute for the two release comparisons."""
    return any(a['action'] == 'screen' and b['action'] == 'retest' and a['eligible'] and b['eligible']
               and int(a['run'][4:]) < int(b['run'][4:]) and a['comparison'] == b['comparison']
               for a in records for b in records)


def diagnostic(project, attempt, pin):
    run = attempt['run']
    require(re.fullmatch(r'run-[0-9]{2,}', run), 'invalid diagnostic path')
    path = project / 'runs' / run
    r = read(path / 'result.json')
    req = r['request']
    require(r['format'] == 'em-diagnostic-v1' and r['run_id'] == run and r['release'] == pin
            and r['status'] == attempt['status'] and not req['replay']
            and req['identity'] == r['experiment_identity'] == attempt['identity']
            and r['task'] == read(path / 'task.json'), 'diagnostic mismatch: ' + run)
    info = dict(run=run, hash=digest(r), tool=req['tool'], status=r['status'],
                case=r['task']['cases'][req['case']], candidate=req['experiment'],
                implementation=req['implementation'])
    if req['experiment']:
        require(manifest(project, r, 'experiment')[0] == 'experiment-optimize-' + req['experiment'],
                'diagnostic candidate mismatch')
    if r['status'] == 'completed' and req['tool'] == 'cupti':
        require(len(r['kernel_us']) == req['count'] and all(v > 0 and math.isfinite(v) for v in r['kernel_us'])
                and math.isclose(median(r['kernel_us']), r['median_us']), 'bad CUPTI samples')
        info['median_us'] = r['median_us']
    return info
