"""Benchmark one registered implementation. Use agent optimize for comparisons."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import agent  # Bootstrap the framework path for source checkouts.
from emkernels.registry.candidates import OPERATORS, canonical, project_path
from agent.workflow import benchmark, project_lock
from emkernels.registry import registration
from emkernels.workloads import development_task, validate_task


def profile_case(task, name, index, count, *, trace=None):
    """Validate and warm up outside NVTX. No profiler time enters paired results."""
    from agent.backends import Backend
    from emkernels.registry.candidates import candidates
    from emkernels.test.validation import check
    from emkernels.workloads import make_case

    if task['backend'] != 'cuda' or not 0 <= index < len(task['cases']) or not 1 <= count <= 100:
        raise ValueError('profiling requires CUDA, a valid zero-based case and 1..100 calls')
    from agent.device_lock import gpu_lock
    with gpu_lock('cuda', task.get('device', 0)):
        backend = Backend('cuda', task.get('device', 0))
        backend.operator = task['operator']
        options = {c.name: c for c in candidates(backend.operator, backend)}
        if name not in options:
            raise ValueError('unknown profiling implementation')
        candidate = options[name]
        case = make_case(backend.operator, task['cases'][index], task['dtype'],
                         task['seed'] + index, task.get('parameters'))
        print(name, check(candidate, case, backend), flush=True)
        arrays = backend.prepare(case.arrays)
        for _ in range(task['measurement']['warmup']):
            candidate.run(arrays, case.params)
        backend.sync()
        cp = backend.xp
        print(backend.environment(), 'stream', cp.cuda.get_current_stream().ptr, flush=True)
        if trace is not None:
            trace.begin_trace()
        cp.cuda.nvtx.RangePush('op')
        try:
            for _ in range(count):
                candidate.run(arrays, case.params)
            backend.sync()
        finally:
            cp.cuda.nvtx.RangePop()
            if trace is not None:
                trace.end_trace()


def main(operator=None, argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    if operator is None:
        parser.add_argument('--operator', type=canonical, choices=OPERATORS, required=True)
    parser.add_argument('--backend', choices=('numpy', 'cuda'), default='cuda')
    parser.add_argument('--device', type=int)
    parser.add_argument('--task', type=Path, help='custom workload task JSON')
    parser.add_argument('--shape', nargs='+', type=int, action='append', help='override cases, e.g. --shape 512 512')
    parser.add_argument('--implementation', help='one implementation, default from the operator registry')
    parser.add_argument('--repeats', type=int)
    parser.add_argument('--warmup', type=int)
    parser.add_argument('--batch', type=int)
    parser.add_argument('--max-seconds', type=float)
    parser.add_argument('--profile', metavar='IMPLEMENTATION', help='validate then mark CUDA calls with NVTX op')
    parser.add_argument('--case-index', type=int, default=0)
    parser.add_argument('--cupti', action='store_true', help='capture only the marked calls with CUPTI')
    parser.add_argument('--profile-calls', type=int, default=1)
    args = parser.parse_args(argv)
    if args.cupti and not args.profile:
        parser.error('--cupti requires --profile')
    operator = operator or args.operator
    if operator not in OPERATORS:
        parser.error('unknown operator')
    try:
        data = json.loads(args.task.read_text(encoding='utf-8')) if args.task else {}
        if not isinstance(data, dict):
            raise ValueError('task must be a JSON object')
        if args.shape:
            data['cases'] = args.shape
        task = development_task(operator, args.backend, data)
        if args.device is not None:
            task['device'] = args.device
        for key in ('repeats', 'warmup', 'batch'):
            if getattr(args, key) is not None:
                task['measurement'][key] = getattr(args, key)
        if args.max_seconds is not None:
            task['budget']['max_seconds'] = args.max_seconds
        validate_task(task, development=True)
        if args.profile:
            with project_lock(ROOT / 'projects' / project_path(task['name'])):
                if args.cupti:
                    import ctypes
                    import tempfile
                    from agent.profiler import build_activity
                    with tempfile.TemporaryDirectory() as tmp:
                        metadata = {}
                        binary = build_activity(tmp, metadata, sys.stderr, task['budget']['max_seconds'])
                        print(json.dumps(metadata), flush=True)
                        profile_case(task, args.profile, args.case_index, args.profile_calls,
                                     trace=ctypes.CDLL(str(binary)))
                else:
                    profile_case(task, args.profile, args.case_index, args.profile_calls)
            return 0
        name = args.implementation or registration(operator).defaults[args.backend]
        directory, result = benchmark(task, name, root=ROOT)
    except (ValueError, RuntimeError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print((directory / 'report.md').read_text(encoding='utf-8'))
    print('run:', directory)
    return 0 if result['status'] == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
