"""Shared CLI for each operator's bench/ scripts; reuse trusted paired measurement."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agent.operators import OPERATORS
from agent.workflow import optimize
from agent.workloads import load_task, validate_task


def main(operator=None, argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    if operator is None:
        parser.add_argument('--operator', choices=OPERATORS, required=True)
    parser.add_argument('--backend', choices=('numpy', 'cuda'), default='cuda')
    parser.add_argument('--device', type=int)
    parser.add_argument('--task', type=Path, help='custom workload task JSON')
    parser.add_argument('--candidates', nargs='+', help='registered candidate IDs; omit to compare all')
    parser.add_argument('--repeats', type=int)
    parser.add_argument('--warmup', type=int)
    parser.add_argument('--batch', type=int)
    parser.add_argument('--max-seconds', type=float)
    args = parser.parse_args(argv)
    operator = operator or args.operator
    if operator not in OPERATORS:
        parser.error('unknown operator')
    filename = 'optimization-task.cpu.json' if args.backend == 'numpy' else 'optimization-task.json'
    task_path = args.task or ROOT / 'projects' / operator / filename
    try:
        task = load_task(task_path)
        if task['operator'] != operator:
            raise ValueError('benchmark task belongs to a different operator')
        task['backend'] = args.backend
        if args.device is not None:
            task['device'] = args.device
        if args.candidates:
            task['candidates'] = args.candidates
        for key in ('repeats', 'warmup', 'batch'):
            if getattr(args, key) is not None:
                task['measurement'][key] = getattr(args, key)
        if args.max_seconds is not None:
            task['budget']['max_seconds'] = args.max_seconds
        validate_task(task)
        directory, result = optimize(task, root=ROOT)
    except (ValueError, RuntimeError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print('operator:', operator, '| backend:', args.backend, '| baseline:', result['baseline'])
    print('status:', result['status'])
    for trial in result['trials']:
        summary = trial.get('summary')
        if summary:
            print(trial['candidate'], trial['status'], 'speedup=%.3fx' % summary['geometric_mean_speedup'])
            for case in summary['cases']:
                print(' ', case['case'], 'baseline=%.6f ms' % case['baseline_median_ms'],
                      'candidate=%.6f ms' % case['candidate_median_ms'])
        else:
            print(trial['candidate'], trial['status'], trial.get('error', 'incomplete measurement'))
    print('raw samples:', directory / 'result.json')
    print('report:', directory / 'report.md')
    return 1 if result['status'] in ('failed', 'interrupted') else 0


if __name__ == '__main__':
    raise SystemExit(main())
