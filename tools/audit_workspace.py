"""Read-only agent syntax and skill metadata audit; not operator validation."""
import argparse
import ast
import sys
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--delivery', type=Path, help='project containing a finished delivery')
    parser.add_argument('--stage', choices=['development', 'optimization'])
    parser.add_argument('--round', default='01')
    args = parser.parse_args()
    if args.delivery:
        if not args.stage or not re.fullmatch('[0-9]{2,}', args.round):
            parser.error('supply --stage and a valid --round')
        sys.path.insert(0, str(ROOT))
        from agent.documents import main as documents
        state = args.delivery / 'reports' / f'{args.stage}-delivery-{args.round}.json'
        if not state.exists() or json.loads(state.read_text())['status'] != 'ready':
            parser.error('run documents finish first')
        if documents(['check', '--stage', args.stage, '--project', str(args.delivery), '--round', args.round]):
            parser.error('delivery evidence audit failed')
    syntax = 0
    if (ROOT / 'docs/checks').exists():
        raise ValueError('Archive execution evidence in project runs/, outside docs/')
    for path in (ROOT / 'agent').rglob('*'):
        if path.suffix in {'.cu', '.cuh'} or path.name in {
                'operators.py', 'reference.py', 'validation.py', 'workloads.py'}:
            raise ValueError(f'Move operator code to frameworks/EM-Kernel-Lib: {path}')
    for folder in ('agent', 'frameworks/EM-Kernel-Lib', 'tools', 'tests'):
        for path in (ROOT / folder).rglob('*.py'):
            ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
            syntax += 1
    skills = 0
    for path in (ROOT / '.agents/skills').glob('*/SKILL.md'):
        text = path.read_text(encoding='utf-8-sig')
        assert text.startswith('---\n'), f'missing frontmatter: {path}'
        values = dict(line.split(': ', 1) for line in text.split('---', 2)[1].strip().splitlines())
        assert values['name'] == path.parent.name
        assert re.fullmatch(r'[a-z0-9-]{1,64}', values['name'])
        assert 0 < len(values['description']) < 1024
        skills += 1
    print(json.dumps(dict(python_files_parsed=syntax, skills_checked=skills,
                         delivery_checked=bool(args.delivery),
                         scope='layout, syntax, skills and optional delivery evidence; no GPU execution'), indent=2))

if __name__ == '__main__':
    main()
