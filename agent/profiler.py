"""Separate diagnostic process. Never feed profiler timings to paired statistics."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

from agent.backends import Backend
from agent.experiment import Experiment
from agent.workflow import start_run, write_json, inventory


def target(project, task, code, name):
    baseline = name == task['baseline']
    if baseline and code:
        raise ValueError('omit --experiment for the frozen baseline')
    spec = dict(task, candidates=[name])
    experiment = Experiment(project, spec, code, diagnostic=baseline)
    return experiment, experiment.baseline if baseline else experiment.options[0]


def worker(path):
    request = json.loads((path / 'request.json').read_text())
    task = json.loads((path / 'task.json').read_text())
    exp, candidate = target(path.parents[1], task, request['experiment'], request['implementation'])
    if exp.identity != request['identity']:
        raise ValueError('source mismatch')
    backend = Backend('cuda', task.get('device', 0))
    backend.operator = task['operator']
    index = request['case']
    case = exp.make_case(task['operator'], task['cases'][index], task['dtype'],
                         task['seed'] + index, task.get('parameters'))
    print(exp.checks.check(candidate, case, backend), flush=True)
    arrays = backend.prepare(case.arrays)
    cp = backend.xp
    for _ in range(task['measurement']['warmup']):
        candidate.run(arrays, case.params)
    backend.sync()
    trace = None
    if request['tool'] == 'cupti':
        trace = ctypes.CDLL(sys.argv[2])
        trace.begin_trace()
    cp.cuda.nvtx.RangePush('op')
    try:
        for _ in range(request['count']):
            candidate.run(arrays, case.params)
        backend.sync()
    finally:
        cp.cuda.nvtx.RangePop()
        if trace:
            trace.end_trace()


def build_activity(tmp, result, log, timeout):
    """Build the common activity collector for development or frozen diagnostics."""
    cuda = Path(os.getenv('CUDA_HOME', '/usr/local/cuda'))
    lib = Path(os.getenv('CUPTI_LIB_DIR', cuda / 'lib64'))
    binary = Path(tmp) / 'activity.so'
    build = ['g++', '-shared', '-fPIC', str(Path(__file__).with_name('activity.cpp')),
             '-I' + str(cuda / 'include'), '-L' + str(lib), '-Wl,-rpath,' + str(lib),
             '-lcupti', '-o', str(binary)]
    result['build'] = build
    result['cupti_library'] = str((lib / 'libcupti.so').resolve())
    subprocess.run(build, check=True, stdout=log, stderr=log, timeout=timeout)
    result['binary_sha256'] = hashlib.sha256(binary.read_bytes()).hexdigest()
    return binary


def profile(path, request, result, timeout):
    command = [sys.executable, '-B', '-m', 'agent.profiler', str(path)]
    with tempfile.TemporaryDirectory() as tmp, (path / 'diagnostic.log').open('w') as log:
        if request['tool'] == 'cupti':
            binary = build_activity(tmp, result, log, timeout)
            command.append(str(binary))
        else:
            result['ncu_version'] = subprocess.check_output(['ncu', '--version'], text=True)
            metrics = ('gpu__time_duration.sum,dram__bytes_read.sum,dram__bytes_write.sum,'
                       'dram__throughput.avg.pct_of_peak_sustained_elapsed,'
                       'lts__t_sector_hit_rate.pct,sm__throughput.avg.pct_of_peak_sustained_elapsed')
            command = ['ncu', '--nvtx', '--nvtx-include', 'op/', '--replay-mode', 'kernel',
                       '--metrics', metrics, '--export', str(path / 'profile')] + command
        result['command'] = command
        subprocess.run(command, stdout=log, stderr=log, check=True, timeout=timeout)
    if request['tool'] == 'ncu':
        with (path / 'metrics.csv').open('w') as out:
            subprocess.run(['ncu', '--import', str(path / 'profile.ncu-rep'), '--csv', '--page', 'raw'],
                           stdout=out, check=True, timeout=timeout)
        return
    lines = (path / 'diagnostic.log').read_text().splitlines()
    rows = [line.split(',', 11) for line in lines if line.startswith('kernel,')]
    if not rows or any(line.startswith('dropped,') and line != 'dropped,0' for line in lines):
        raise ValueError('missing or dropped CUPTI records')
    result['launches'] = len(rows)
    if len(rows) == request['count'] and len({tuple(r[1:9] + r[11:]) for r in rows}) == 1:
        samples = [(int(r[10]) - int(r[9])) / 1000 for r in rows]
        if min(samples) <= 0:
            raise ValueError('invalid CUPTI timestamp')
        result.update(kernel=rows[0][11], kernel_us=samples, median_us=statistics.median(samples))


def diagnose(project, task, args, ledger):
    if task['backend'] != 'cuda' or not 0 <= args.case < len(task['cases']):
        raise ValueError('expected CUDA task and valid case')
    if args.tool not in ('cupti', 'ncu') and (args.experiment or args.implementation != task['baseline']):
        raise ValueError('synthetic calibration uses only the baseline workload')
    exp, _ = target(project, task, args.experiment, args.implementation)
    timeout = task['budget']['max_seconds']
    if ledger:
        timeout = min(timeout, ledger.reserve('diagnose', args.tool, exp.identity))
    start = time.monotonic()
    path = None
    status = 'failed'
    try:
        backend = Backend('cuda', task.get('device', 0))
        path, result, sources, snapshots = start_run(project, task, backend, 'em-diagnostic-v1', exp)
        request = dict(tool=args.tool, case=args.case, implementation=args.implementation,
                       experiment=args.experiment, count=31 if args.tool == 'cupti' else 1,
                       identity=exp.identity, replay=args.replay)
        write_json(path / 'task.json', task)
        write_json(path / 'request.json', request)
        result.update(request=request)
        try:
            if args.tool in ('ncu', 'cupti'):
                profile(path, request, result, timeout)
            else:
                from tools.microbenchmark.calibrate import calibrate
                sources['microbenchmark'] = Path(__file__).resolve().parents[1] / 'tools/microbenchmark'
                snapshots['microbenchmark'] = inventory(sources['microbenchmark'])
                result['calibration_files'] = snapshots['microbenchmark']
                result['calibration_path'] = str(sources['microbenchmark'])
                result['calibration'] = calibrate(backend.xp, args.tool, task['cases'][args.case], task['measurement'])
            if time.monotonic() - start > timeout:
                raise ValueError('diagnostic budget exhausted')
            if not exp.unchanged() or any(inventory(v) != snapshots[k] for k, v in sources.items()):
                raise ValueError('diagnostic source changed')
            status = 'completed'
        except Exception as exc:
            result['error'] = str(exc)
            log = path / 'diagnostic.log'
            if log.exists() and 'ERR_NVGPUCTRPERM' in log.read_text(errors='replace'):
                result['error'] = 'ERR_NVGPUCTRPERM: counters unavailable'
        finally:
            result.update(status=status, elapsed_seconds=time.monotonic() - start)
            write_json(path / 'result.json', result)
        return path, result
    finally:
        if ledger:
            ledger.finish(status, path.name if path else None)


if __name__ == '__main__':
    worker(Path(sys.argv[1]))
