"""CLI for frozen experiments, campaign accounting and offline evidence."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import zipfile

from agent.baseline import verify
from agent.budget import Ledger
from agent.device_lock import gpu_lock
from agent.evidence import transfer
from agent.experiment import Experiment
from agent.workflow import load_task, optimize, project_lock, task_project, validate_task


def main(argv):
    parser = argparse.ArgumentParser(prog='python -m agent ' + argv[0])
    parser.add_argument('--task', type=Path, required=True)
    command = argv[0]
    if command == 'evidence':
        parser.add_argument('mode', choices=['export', 'restore'])
        parser.add_argument('archive', type=Path)
    elif command == 'campaign':
        parser.add_argument('mode', choices=['begin', 'status', 'recover', 'close', 'pause', 'resume', 'extend', 'prepare', 'wait'])
        parser.add_argument('--reason')
        for field in ('seconds', 'rounds', 'candidates', 'diagnostics'):
            parser.add_argument('--' + field, type=int)
    else:
        parser.add_argument('--experiment')
        parser.add_argument('--implementation', required=True)
        parser.add_argument('--replay', action='store_true')
        if command == 'experiment':
            parser.add_argument('--parent', nargs=2, metavar=('NUMBER', 'IMPLEMENTATION'))
            parser.add_argument('--retest', action='store_true')
        else:
            parser.add_argument('--tool', choices=['cupti', 'ncu', 'memory', 'cache', 'compute', 'launch'], required=True)
            parser.add_argument('--case', type=int, default=0)
    args = parser.parse_args(argv[1:])
    try:
        task = load_task(args.task)
        project = args.task.resolve().parent
        if project != task_project(Path.cwd(), task):
            raise ValueError('run from the repository root with the project task')
        if command == 'evidence':
            with project_lock(project):
                print('files:', transfer(project, args.archive, args.mode == 'restore'))
            return 0
        if args.task.name != 'optimization-task.json' or task['backend'] != 'cuda':
            raise ValueError('use the confirmed CUDA optimization-task.json')
        if command == 'campaign' and args.mode in ('status', 'prepare'):
            with project_lock(project):
                path = project / 'optimization-state.json'
                state = json.loads(path.read_text()) if path.exists() else None
                if args.mode == 'status' and state and state['status'] == 'closed':
                    print(json.dumps(state, indent=2, ensure_ascii=False))
                    return 0
                if args.mode == 'prepare':
                    from agent.workflow import write_json
                    pin, _ = verify(project)
                    if task['operator'] != pin['operator'] or (state and state['status'] != 'closed'):
                        raise ValueError('prepare requires matching operator and no open campaign')
                    if state:
                        if not state.get('release'):
                            raise ValueError('archive legacy state with its original release first')
                        folder = project / 'reports/optimize/history'
                        folder.mkdir(parents=True, exist_ok=True)
                        archives = list(folder.glob('campaign-*.json'))
                        if not any(json.loads(f.read_text()) == state for f in archives):
                            numbers = [int(f.stem.split('-')[-1]) for f in archives]
                            number = max(numbers, default=0) + 1
                            write_json(folder / f'campaign-{number:02}.json', state)
                    task['baseline'] = pin['implementations']['cuda']
                    task.pop('candidates', None)
                    validate_task(task)
                    write_json(args.task, task)
                    if state:
                        path.unlink()
                    print('prepared', pin['commit'], task['baseline'])
                    return 0
        pin, _ = verify(project)
        if task.get('baseline') != pin['implementations']['cuda'] or task['operator'] != pin['operator']:
            raise ValueError('release and task mismatch')
        if command == 'campaign':
            with project_lock(project):
                ledger = Ledger(project, task, pin)
                if args.mode == 'begin':
                    if None in (args.seconds, args.rounds, args.candidates, args.diagnostics):
                        parser.error('provide all four confirmed limits')
                    ledger.begin(args.seconds, args.rounds, args.candidates, args.diagnostics)
                elif args.mode == 'wait':
                    if not args.reason or not args.reason.strip():
                        parser.error('wait requires --reason')
                    ledger.change('pause', reason=args.reason)
                elif args.mode in ('close', 'pause', 'resume'):
                    ledger.change(args.mode)
                elif args.mode == 'extend':
                    limits = {k: getattr(args, k) for k in ('seconds', 'rounds', 'candidates', 'diagnostics')
                              if getattr(args, k) is not None}
                    ledger.change('extend', **limits)
                elif args.mode == 'recover':
                    if not ledger.data or not ledger.data['history'] or ledger.data['history'][-1]['status'] != 'running':
                        raise ValueError('no interrupted reservation')
                    ledger.finish('interrupted')
                print(json.dumps(ledger.snapshot(), indent=2))
            return 0
        ledger = None if args.replay else Ledger(project, task, pin)
        if ledger and not ledger.data:
            raise ValueError('start a confirmed campaign first')
        key = (args.experiment or 'release') + '/' + args.implementation
        if command == 'diagnose':
            from agent.profiler import diagnose
            with project_lock(project), gpu_lock("cuda", task.get("device", 0)):
                path, result = diagnose(project, task, args, ledger)
        else:
            if args.retest and (args.replay or args.parent):
                raise ValueError('retest requires the original release comparison')
            task['candidates'] = [args.implementation]
            validate_task(task)
            experiment = Experiment(project, task, args.experiment, args.parent)
            action = 'replay' if args.replay else 'retest' if args.retest else 'parent' if args.parent else 'screen'
            if args.parent:
                key += '/parent/' + '/'.join(args.parent)
            path, result = optimize(task, experiment=experiment, ledger=ledger, action=action, key=key)
        print(path, result['status'], [t['status'] for t in result.get('trials', [])])
        return int(result['status'] != 'completed' or any(
            t['status'] == 'rejected' for t in result.get('trials', [])))
    except (ValueError, RuntimeError, OSError, TypeError, KeyError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print(exc, file=sys.stderr)
        return 2
