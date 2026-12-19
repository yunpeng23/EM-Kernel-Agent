"""Persistent wall-clock ledger. Reserve before execution, including failed attempts."""
import json
import time
from agent.baseline import digest


class Ledger:
    def __init__(self, project, task, pin):
        self.path = project / 'optimization-state.json'
        self.task_path = project / 'optimization-task.md'
        self.task_hash = digest(self.task_path.read_text())
        self.identity = digest([task, pin, self.task_hash])
        self.data = json.loads(self.path.read_text()) if self.path.exists() else None
        if self.data and self.data['identity'] != self.identity:
            raise ValueError('task or release changed, review and archive the previous state')

    def save(self):
        from agent.workflow import write_json
        write_json(self.path, self.data)

    def begin(self, seconds, rounds, candidates, diagnostics):
        header = self.task_path.read_text().split('## 1.', 1)[0]
        if '已确认' not in header or '等待确认' in header or '待重新确认' in header:
            raise ValueError('confirmed task header required')
        if self.data is not None or min(seconds, rounds, candidates) < 1 or diagnostics < 0:
            raise ValueError('state exists or invalid budget')
        self.data = dict(identity=self.identity, started=time.time(), seconds=seconds,
                         rounds=rounds, candidates=candidates, diagnostics=diagnostics,
                         history=[], status='active')
        self.save()

    def remaining(self):
        if not self.data or self.data['status'] != 'active':
            raise ValueError('start a confirmed campaign first')
        left = self.data['started'] + self.data['seconds'] - time.time()
        if left <= 0:
            self.data.update(status='wall_budget_exhausted')
            self.save()
            raise ValueError('wall budget exhausted')
        return left

    def snapshot(self):
        if not self.data:
            return None
        history = self.data['history']
        tests = [row for row in history if row['action'] != 'diagnose']
        remaining = dict(seconds=max(0, self.data['started'] + self.data['seconds'] - time.time()),
                         candidates=self.data['candidates'] - len({row['key'] for row in tests}),
                         rounds=self.data['rounds'] - len(tests),
                         diagnostics=self.data['diagnostics'] - (len(history) - len(tests)))
        return dict(self.data, remaining=remaining)

    def reserve(self, action, key, identity):
        current = json.loads(self.path.read_text()) if self.path.exists() else None
        if current != self.data or digest(self.task_path.read_text()) != self.task_hash:
            raise ValueError("campaign changed, reload state")
        left = self.remaining()
        history = self.data['history']
        if any(row['status'] == 'running' for row in history):
            raise ValueError('unfinished reservation, inspect run before recovery')
        if action == 'diagnose':
            if sum(r['action'] == action for r in history) >= self.data['diagnostics']:
                raise ValueError('diagnostic budget exhausted')
        else:
            tests = [r for r in history if r['action'] != 'diagnose']
            if len(tests) >= self.data['rounds']:
                raise ValueError('round budget exhausted')
            previous = [r for r in tests if r['key'] == key]
            if action == 'retest':
                if (len(previous) != 1 or previous[0]['status'] != 'initial_pass'
                        or previous[0]['identity'] != identity):
                    raise ValueError('retest requires a matching initial pass')
            elif previous or len({r['key'] for r in tests}) >= self.data['candidates']:
                raise ValueError('duplicate or candidate budget exhausted')
        history.append(dict(action=action, key=key, identity=identity,
                            started=time.time(), status='running'))
        self.save()
        return left

    def finish(self, status, run=None):
        self.data['history'][-1].update(status=status, run=run, ended=time.time())
        self.save()
