"""CLI for frozen experiments, campaign accounting and offline evidence."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import zipfile

from agent.baseline import verify
from agent.budget import Ledger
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
        parser.add_argument('mode', choices=['begin', 'status', 'recover', 'close'])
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
        pin, _ = verify(project)
        if args.task.name != 'optimization-task.json' or task['backend'] != 'cuda':
            raise ValueError('use the confirmed CUDA optimization-task.json')
        if task.get('baseline') != pin['implementations']['cuda'] or task['operator'] != pin['operator']:
            raise ValueError('release and task mismatch')
        if command == 'campaign':
            with project_lock(project):
                ledger = Ledger(project, task, pin)
                if args.mode == 'begin':
                    if None in (args.seconds, args.rounds, args.candidates, args.diagnostics):
                        parser.error('provide all four confirmed limits')
                    ledger.begin(args.seconds, args.rounds, args.candidates, args.diagnostics)
                elif args.mode == 'close' and ledger.data:
                    ledger.data.update(status='closed')
                    ledger.save()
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
            with project_lock(project):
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
