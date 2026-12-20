"""Local, template-bound delivery documents. No model calls or implicit approval."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import sys

from agent.baseline import verify
from agent.report_evidence import diagnostic, evidence, qualified, read, require
from agent.workflow import ROOT, project_lock, write_json

TEMPLATES = ROOT / 'workspace/templates'
KINDS = {
    'development_report': ('development', 'reports/develop/development-{}.md'),
    'development_review': ('review', 'reports/develop/development-review-{}.md'),
    'optimization_analysis': ('analysis', 'analysis/optimization-analysis-{}.md'),
    'optimization_delivery': ('optimization', 'reports/optimize/optimization-{}.md'),
    'candidate': ('optimization', 'candidates/candidate-{}/README.md'),
    'optimization_experiment': ('optimization', 'candidates/candidate-{}/experiment-01.md'),
    'optimization_review': ('review', 'candidates/candidate-{}/review-01.md'),
}
AUTO = re.compile(r'<!-- evidence -->.*?<!-- /evidence -->', re.S)
PLACEHOLDER = re.compile(r'待填|待补充|待注明|待测试|待测量|\b(?:TODO|TBD|FIXME)\b|<[^<>\n]*待[^<>\n]*>', re.I)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def template(kind):
    return TEMPLATES / KINDS[kind][0] / (kind + '_template.md')


def sections(kind):
    text = template(kind).read_text(encoding='utf-8')
    text = re.split(r'^## .*提示词$', text, flags=re.M)[0]
    items = re.findall(r'^(###? .+)\n<!-- fields: (.+?) -->$', text, re.M)
    require(items and len(items) == len(re.findall(r'^###? .+', text, re.M)),
            'unannotated template section: ' + kind)
    return [(title, fields.split('、')) for title, fields in items]


def link(path, target, label):
    return f'[{label}]({Path(os.path.relpath(target, path.parent)).as_posix()})'


def tables(kind):
    """Preserve template headers and named checklist rows, without copying example answers."""
    lines = template(kind).read_text(encoding='utf-8').splitlines()
    current = None
    for i, line in enumerate(lines[:-1]):
        if line.startswith(('## ', '### ')):
            if '提示词' in line:
                break
            current = line
        if not current or not line.startswith('|') or not re.match(r'^\|\s*:?-{2}', lines[i+1]):
            continue
        columns = line.strip().strip('|').split('|')
        # Event/host tables are populated directly from result.json.
        if kind in ('development_report', 'optimization_experiment', 'optimization_delivery') and (
                '整算子' in current or '计时窗口' in line):
            continue
        labels = []
        if columns[0].strip() in ('项目', '用途', '层次', '验证项', '检查项', '对比项'):
            for row in lines[i+2:]:
                if not row.startswith('|'):
                    break
                label = row.split('|')[1].strip()
                if not PLACEHOLDER.search(label):
                    labels.append(label)
        yield current, line, lines[i+1], labels


def skeleton(kind, path, task):
    lines = ['# ' + task.parent.name + ' · ' + template(kind).read_text().splitlines()[0][2:].split('：')[0],
             '', link(path, task, '任务书') + ' · ' + link(path, template(kind), '填写要求'), '']
    for title, fields in sections(kind):
        lines.extend([title, ''])
        for field in fields:
            lines.extend(['**' + field + '**　待填写', ''])
        for heading, header, separator, labels in tables(kind):
            if heading == title:
                lines.extend([header, separator])
                for label in labels or ['待填写']:
                    lines.append('| ' + label + ' |' + ' 待填写 |' * (header.count('|') - 2))
                lines.append('')
    return '\n'.join(lines)


def lint(path, kind, text):
    clean = re.sub(r'<!--.*?-->', '', AUTO.sub('', text), flags=re.S)
    headings = list(re.finditer(r'^###? .+', clean, re.M))
    expected = sections(kind)
    require([h.group() for h in headings] == [t for t, _ in expected], 'section mismatch: ' + str(path))
    values = set()
    for i, (title, fields) in enumerate(expected):
        body = clean[headings[i].end():headings[i+1].start() if i+1 < len(headings) else None]
        for field in fields:
            match = re.search(r'^\*\*' + re.escape(field) + r'\*\*([^\n]*)', body, re.M)
            value = match[1].strip(' ：:　\t') if match else ''
            values.add(value)
            require(value and value not in ('-', '无', '略', '见上', '未测', '未执行', '不适用', '通过', '失败')
                    and not PLACEHOLDER.search(value), f'{path} {title} / {field} requires evidence or reason')
    require(len(values) > 1, 'identical boilerplate across all fields: ' + str(path))
    require(not PLACEHOLDER.search(clean), 'unfilled text: ' + str(path))
    lines = clean.splitlines()
    for heading, header, _, labels in tables(kind):
        start = lines.index(heading)
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(('## ', '### '))), len(lines))
        require(header in lines[start:end], 'missing table: ' + header)
        i = lines.index(header, start) + 2
        rows = []
        while i < end and lines[i].startswith('|'):
            require(lines[i].count('|') == header.count('|'), 'wrong table width: ' + header)
            rows.append(lines[i].split('|')[1].strip())
            i += 1
        require(rows and set(labels) <= set(rows), 'missing table rows: ' + header)
    for line in lines:
        if line.strip().startswith('|'):
            cells = line.strip().strip('|').split('|')
            require(all(c.strip() for c in cells), 'empty table cell: ' + str(path))
    for ref in re.findall(r'\]\(([^)]+)\)', text):
        if not re.match(r'(?:https?://|mailto:|#)', ref):
            require((path.parent / ref.split('#')[0]).exists(), 'missing link: ' + ref)
    require(re.search(r'\]\([^)]*?-task\.md\)', clean), 'missing task link')
    if kind.startswith('development'):
        require(not re.search(r'加速比|配对加速|speedup', clean, re.I), 'development cannot report speedups')


def render_run(project, path, record):
    r = record
    ref = link(path, project / 'runs' / r['run'] / 'result.json', r['run'])
    settings = r['measurement']
    lines = [f"{ref} · {r['action']} · {r['status']} · {r['implementation']} · {r['device']} {r['bus']}",
             f"源码清单 `{r['source']}`。预热 {settings['warmup']}，重复 {settings['repeats']}，批量 {settings['batch']}。"]
    if 'error' in r:
        lines.append(f"运行未通过，详见 {ref} 的错误记录。")
        return lines
    lines.append(f"最大绝对误差 {r['error_max']:.6g}，主计时字段 {r['metric']}。下表时间单位为 µs。")
    if 'speed' in r:
        lo, hi = r['interval']
        lines.extend([f"对照 {r['baseline']}，几何平均 {r['speed']:.4f}×，95% 区间 {lo:.4f}–{hi:.4f}。",
                      '', '|规格|对照|候选|对照 host|候选 host|配对比|耗时变化 %|对照 IQR %|候选 IQR %|'])
    else:
        lines.extend(['', '|规格|主计时|同步 host|'])
    lines.append('|' + '---|' * len(r['rows'][0]))
    for label, *values in r['rows']:
        lines.append('|' + label + '|' + '|'.join(f'{v:.5g}' for v in values) + '|')
    return lines


def block(project, path, state, kind, number, records):
    lines = ['<!-- evidence -->']
    if kind == 'development_report':
        lines.append('交付选择　' + (state.get('decision') or '尚未选择'))
    if state.get('pin'):
        lines.append('冻结对照 `' + state['pin']['commit'] + '`。')
    if kind == 'optimization_delivery':
        for attempt, reason in state['excluded'].items():
            lines.append(f'排除 {attempt}　{reason}')
        lines.append('本轮决定　' + (state.get('decision') or '尚未选择'))
        for code, item in state['items'].items():
            folder = project / 'candidates' / ('candidate-' + code)
            refs = [link(path, folder / file, label) for file, label in
                    [('README.md', code), ('experiment-01.md', '实验'), ('review-01.md', '评审')]]
            labels = '，'.join(x['run'] + ' ' + x['status'] for x in records[code])
            lines.extend(['', ' · '.join(refs) + '　' + (labels or item.get('reason', '未执行'))])
        number = state.get('decision')
    if number in state['items']:
        item = state['items'][number]
        if number != 'development':
            lines.append('直接父版　' + item['parent'])
            if item.get('patch'):
                patch = project / 'candidates' / ('candidate-' + number) / 'change.patch'
                lines.append(link(path, patch, '补丁') + '　' + item['patch'])
        if item.get('reason'):
            lines.append('限制说明　' + item['reason'])
        for record in records[number]:
            lines.append('')
            if kind in ('optimization_experiment', 'optimization_delivery', 'development_report'):
                lines.extend(render_run(project, path, record))
            else:
                lines.append(link(path, project / 'runs' / record['run'] / 'result.json',
                                  record['run']) + '　' + record['status'])
    if kind in ('optimization_analysis', 'optimization_delivery', 'optimization_experiment'):
        for diag in state.get('diagnostics', []):
            if kind != 'optimization_delivery' and diag['candidate'] != number:
                continue
            ref = link(path, project / 'runs' / diag['run'] / 'result.json', diag['run'])
            value = f"{diag['median_us']:.4f} µs" if 'median_us' in diag else diag['status']
            lines.extend(['', f"独立诊断 {ref} · {diag['tool']} · {diag['candidate'] or 'release'}"
                          f" / {diag['implementation']} · {diag['case']} · {value}"])
    lines.append('<!-- /evidence -->')
    return '\n'.join(lines)


def bindings(state):
    kinds = list(KINDS)
    dev = state['stage'] == 'development'
    for kind in kinds[:2] if dev else kinds[2:4]:
        yield kind, 'development' if dev else None, KINDS[kind][1].format(state['round'])
    if not dev:
        for code in state['items']:
            for kind in kinds[4:]:
                yield kind, code, KINDS[kind][1].format(code)


def collect(project, state, final):
    by_code = {}
    used = set()
    for code, item in state['items'].items():
        candidate = None if code == 'development' else code
        rows = []
        for run, checksum in item['runs'].items():
            require(run not in used, 'duplicate run: ' + run)
            used.add(run)
            r = evidence(project, run, candidate, item.get('parent'), state.get('pin'))
            require(not checksum or checksum == r['hash'], 'changed result: ' + run)
            if candidate:
                actual = read(project / 'runs' / run / 'task.json')
                approved = read(project / 'optimization-task.json')
                for config in (actual, approved):
                    config.pop('candidates', None)
                require(actual == approved, 'execution differs from approved configuration: ' + run)
            item['runs'][run] = r['hash']
            rows.append(r)
        by_code[code] = rows
        if not final:
            continue
        require(rows or item.get('reason'), 'no run or failure reason for ' + code)
        if candidate and rows:
            patch = project / 'candidates' / ('candidate-' + code) / 'change.patch'
            require(item.get('patch') == sha(patch) and patch.stat().st_size, 'missing or changed patch: ' + code)
            require(len({(x['source'], x['implementation']) for x in rows}) == 1, 'mixed candidate versions')
            if item['parent'] != 'release':
                require(any(x['action'] == 'parent' for x in rows) or item.get('reason'),
                        'parent comparison or attribution limit required: ' + code)
    if final:
        decision = state.get('decision')
        if state['stage'] == 'development':
            require(decision in ('deliver', 'blocked'), 'choose deliver or blocked')
            if decision == 'deliver':
                completed = [r for r in by_code['development'] if r['status'] == 'completed']
                require(len({(r['source'], r['implementation']) for r in completed}) == 1,
                        'deliver exactly one completed development version')
        else:
            require(decision == 'retain' or qualified(by_code.get(decision, [])),
                    'retain baseline or select a matching initial pass and independent retest')
            ledger = read(project / 'optimization-state.json')
            require(sha(project / 'optimization-state.json') == state.get('ledger'), 'campaign changed, select again')
            require(ledger['status'] == 'closed' and ledger['release'] == state['pin'], 'close matching campaign first')
            attempts = {row.get('run') or row['key'] for row in ledger['history']}
            require(set(state['excluded']) <= attempts, 'unknown excluded attempt')
            for code, records in by_code.items():
                for record in records:
                    matches = [row for row in ledger['history'] if row.get('run') == record['run']]
                    require(len(matches) == 1 and matches[0]['action'] == record['action']
                            and matches[0]['status'] == record['status']
                            and matches[0]['key'].split('/parent/')[0] == code + '/' + record['implementation'],
                            'campaign mismatch: ' + record['run'])
                    if record['action'] == 'parent':
                        require(matches[0]['key'].endswith('/parent/' + state['items'][code]['parent']
                                                          + '/' + record['baseline']), 'parent key mismatch')
            for row in ledger['history']:
                if row['action'] == 'diagnose':
                    continue
                run = row.get('run')
                require((run and run in used) or (run or row['key']) in state['excluded'],
                        'unaccounted campaign attempt: ' + str(run or row['key']))
            require(not used.intersection(state['excluded']), 'excluded run used as evidence')
    return by_code


def update(args):
    project, stage, number = args.project.resolve(), args.stage, args.round
    task = project / (stage + '-task.md')
    require(re.fullmatch(r'[0-9]{2,}', number), 'use a two-digit or longer round number')
    target = project / 'reports' / f'{stage}-delivery-{number}.json'
    dev = stage == 'development'
    templates = {k: sha(template(k)) for k in KINDS if k.startswith('development') == dev}
    templates['task_input'] = sha(TEMPLATES / 'task_input' / (stage + '_task_template.md'))
    if args.mode == 'status':
        state = read(target)
        print('stage', stage, 'round', number, 'last saved state', state['status'])
        print('decision', state.get('decision'), 'exclusions', state['excluded'])
        if not dev:
            print('pin unchanged', read(project / 'baseline/release.json') == state['pin'],
                  'config unchanged', sha(project / 'optimization-task.json') == state['config'])
        print('task unchanged', sha(task) == state['task'], 'templates unchanged', state['templates'] == templates)
        if not dev and (project / 'optimization-state.json').exists():
            ledger = read(project / 'optimization-state.json')
            print('campaign', ledger['status'], ledger.get('pause_reason', ''), 'attempts', len(ledger['history']))
            recorded = {run for x in state['items'].values() for run in x['runs']}
            print('unbound', [r.get('run') or r['key'] for r in ledger['history']
                              if r['action'] != 'diagnose' and (r.get('run') or r['key']) not in recorded | set(state['excluded'])])
        for code, item in state['items'].items():
            print(code, 'parent', item.get('parent'), 'runs', list(item['runs']))
        for kind, _, name in bindings(state):
            path = project / name
            print(name, 'missing' if not path.exists() else 'pending fields ' + str(path.read_text().count('待填写')))
        return
    content = task.read_text()
    headings = list(re.finditer(r'^## (\d+)\. .+', content, re.M))
    require([int(h[1]) for h in headings] == list(range(12)), 'task requires sections 0 through 11')
    for i, heading in enumerate(headings):
        body = content[heading.end():headings[i+1].start() if i < 11 else None]
        require(body.strip() and not PLACEHOLDER.search(body), 'incomplete task: ' + heading.group())
    header = task.read_text().split('## 1.', 1)[0]
    require('已确认' in header and not re.search('等待确认|待重新确认', header), 'confirmed task required')
    if args.mode == 'init':
        require(not target.exists(), 'existing state, use status')
        state = dict(stage=stage, round=number, task=sha(task), templates=templates, status='draft',
                     items={'development': dict(runs={})} if dev else {}, excluded={})
        if not dev:
            state['pin'] = verify(project)[0]
            spec = read(project / 'optimization-task.json')
            require(spec['operator'] == state['pin']['operator'] and spec['baseline'] == state['pin']['implementations']['cuda']
                    and spec['backend'] == 'cuda', 'task does not select current CUDA release')
            state['config'] = sha(project / 'optimization-task.json')
    else:
        state = read(target)
        require((state['stage'], state['round']) == (stage, number), 'wrong handoff')
        require(state['templates'] == templates, 'template changed, compare before migration')
        if not dev:
            require(state['pin'] == verify(project)[0] and state['config'] == sha(project / 'optimization-task.json'),
                    'baseline or execution configuration changed')
        if args.mode == 'rebind':
            require(args.reason and args.reason.strip(), 'record the reviewed task edit')
            state.setdefault('changes', []).append(dict(previous=state['task'], reason=args.reason))
            state['task'] = sha(task)
        require(state['task'] == sha(task), 'task changed, review then rebind')
    final = args.mode in ('check', 'finish')
    if args.mode == 'bind':
        code = 'development' if dev else args.candidate
        require(dev or re.fullmatch(r'[0-9]{2,}(?:\+[0-9]{2,})*(?:-r[0-9]{2,})?', code or ''), 'candidate number required')
        item = state['items'].setdefault(code, dict(parent=args.parent or 'release', runs={}))
        if not dev:
            require(args.parent is None or args.parent == item['parent'], 'parent changed')
            require(item['parent'] == 'release' or (item['parent'] != code and
                    re.fullmatch(r'[0-9]{2,}(?:\+[0-9]{2,})*(?:-r[0-9]{2,})?', item['parent'])), 'bad parent')
            patch = project / 'candidates' / ('candidate-' + code) / 'change.patch'
            if patch.exists() and args.run:
                require(item.setdefault('patch', sha(patch)) == sha(patch), 'changed patch')
        for run in args.run:
            item['runs'].setdefault(run, None)
        if args.reason:
            require(not PLACEHOLDER.search(args.reason) and args.reason.strip(), 'give a concrete reason')
            item['reason'] = args.reason
    if args.mode == 'exclude':
        require(not dev and args.reason and args.reason.strip() and not PLACEHOLDER.search(args.reason)
                and args.attempt, 'provide attempt and exclusion reason')
        state['excluded'][args.attempt] = args.reason
    if args.mode == 'select':
        require(args.decision and (not dev or args.decision in ('deliver', 'blocked')), 'provide valid --decision')
        state['decision'] = args.decision
    if not dev and (args.mode == 'select' or final):
        ledger = read(project / 'optimization-state.json')
        if args.mode == 'select':
            require(ledger['status'] == 'closed', 'close campaign before selecting')
            state['ledger'] = sha(project / 'optimization-state.json')
        diagnostics = [diagnostic(project, row, state['pin']) for row in ledger['history']
                       if row['action'] == 'diagnose' and row.get('run')]
        require(not final or state.get('diagnostics') == diagnostics, 'diagnostics changed, select again')
        state['diagnostics'] = diagnostics
    records = collect(project, state, final)
    if args.mode == 'select' and not dev and args.decision != 'retain':
        require(qualified(records.get(args.decision, [])), 'not qualified for recommendation')
    changes = {}
    for kind, code, name in bindings(state):
        path = project / name
        require(path.resolve() == path, 'symbolic document path')
        content = block(project, path, state, kind, code, records)
        if path.exists():
            text = path.read_text(encoding='utf-8')
            require(args.mode != 'init' and len(AUTO.findall(text)) == 1, 'refusing to overwrite existing prose: ' + name)
            changed = AUTO.sub(lambda _: content, text)
            if final:
                require(changed == text, 'modified evidence block: ' + name)
                lint(path, kind, text)
                if state.get('status') == 'ready' and args.mode == 'check':
                    require(state['documents'][name] == sha(path), 'changed after finish: ' + name)
            elif changed != text:
                changes[path] = changed
        else:
            require(not final and (args.mode == 'init' or
                    (args.mode == 'bind' and args.candidate == code)), 'missing report: ' + name)
            text = skeleton(kind, path, task)
            anchor = {'development_report': '### 6.1 ', 'optimization_experiment': '## 4. ',
                      'optimization_delivery': '### 3.1 '}.get(kind, '## 1. ')
            pos = text.index('\n', text.index(anchor))
            changes[path] = text[:pos] + '\n\n' + content + text[pos:]
    if args.mode != 'check':
        for path, text in changes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix('.md.tmp')
            tmp.write_text(text, encoding='utf-8')
            tmp.replace(path)
        state['status'] = 'ready' if final else 'draft'
        if final:
            state['documents'] = {name: sha(project / name) for _, _, name in bindings(state)}
        else:
            state.pop('documents', None)
        write_json(target, state)
    print(target, 'checked' if args.mode == 'check' else state['status'])


def main(argv):
    parser = argparse.ArgumentParser(prog='python -m agent documents')
    parser.add_argument('mode', choices=('init', 'bind', 'status', 'rebind', 'select', 'exclude', 'check', 'finish'))
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--stage', choices=('development', 'optimization'), required=True)
    parser.add_argument('--round', default='01')
    parser.add_argument('--run', action='append', default=[])
    for field in ('candidate', 'parent', 'decision', 'attempt', 'reason'):
        parser.add_argument('--' + field)
    args = parser.parse_args(argv)
    try:
        require(args.project.is_dir(), 'missing project')
        if args.mode in ('status', 'check'):
            update(args)
        else:
            with project_lock(args.project.resolve()):
                update(args)
    except (ValueError, OSError, RuntimeError, TypeError, KeyError, IndexError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0
