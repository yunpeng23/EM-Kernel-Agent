"""Create a local editable experiment copy. No transport, remote or queue logic."""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent.source_inventory import inventory, POLICY


def prepare(source, operator, experiment):
    if operator not in ('csr_spmv', 'te2d', 'yee_e'):
        raise ValueError('unknown operator')
    if not re.fullmatch(r'(develop|optimize)-[0-9]{2,}', experiment):
        raise ValueError('use develop-01 or optimize-01 style experiment ID')
    source = Path(source).resolve()
    target = ROOT / 'projects' / operator / 'experiments' / experiment
    if target.resolve().is_relative_to(source):
        raise ValueError('destination must not be inside copied source')
    files = inventory(source)
    if not files:
        raise ValueError('empty source')
    target.mkdir(parents=True, exist_ok=False)
    try:
        for name in files:
            dest = target / 'source' / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, dest)
        (target / 'source-manifest.json').write_text(json.dumps(
            dict(policy=POLICY, source=str(source), files=files,
                 purpose='local editable experiment; not a release approval'), indent=2) + '\n')
    except BaseException:
        shutil.rmtree(target)
        raise
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', default=str(ROOT / 'agent'))
    parser.add_argument('--operator', choices=('csr_spmv', 'te2d', 'yee_e'), required=True)
    parser.add_argument('--experiment', required=True)
    args = parser.parse_args()
    print(prepare(args.source, args.operator, args.experiment))


if __name__ == '__main__':
    main()
