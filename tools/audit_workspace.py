"""Read-only agent syntax and skill metadata audit; not operator validation."""
import ast
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def main():
    syntax = 0
    for folder in ('agent', 'tools', 'tests'):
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
                         scope='agent syntax and simple skill metadata; no GPU or source provenance validation'), indent=2))

if __name__ == '__main__':
    main()
