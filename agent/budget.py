"""Persistent wall-clock ledger. Reserve before execution, including failed attempts."""
import json
import time
from agent.baseline import digest


class Ledger:
    def __init__(self, project, task, pin):
        self.path = project / 'optimization-state.json'
        self.task_path = project / 'optimization-task.md'
        self.task_hash = digest(self.task_path.read_text())
        self.task = task.copy()
        self.pin = pin
        self.identity = digest([task, pin])
        self.data = json.loads(self.path.read_text()) if self.path.exists() else None
        if self.data and self.data['identity'] not in (self.identity, digest([task, pin, self.task_hash])):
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
                         history=[], status='active', release=self.pin, task=self.task,
                         confirmed_text=self.task_path.read_text(), changes=[])
        self.save()

    def elapsed(self):
        end = self.data.get('closed_at', self.data.get('paused_at'))
        if end is None:
            end = time.time()
        return max(0, end - self.data['started'] - self.data.get('paused_seconds', 0))

    def change(self, mode, **limits):
        data = self.data
        if data and json.loads(self.path.read_text()) != data:
            raise ValueError('campaign changed, reload state')
        if not data or data['status'] == 'closed' or any(
                row['status'] == 'running' for row in data['history']):
            raise ValueError('expected an open campaign without running reservations')
        now = time.time()
        if mode == 'pause' and data['status'] == 'active':
            self.remaining()
            data.update(status='paused', paused_at=now, pause_reason=limits.get('reason', 'manual pause'))
        elif mode == 'resume' and data['status'] == 'paused':
            data['paused_seconds'] = data.get('paused_seconds', 0) + now - data.pop('paused_at')
            data['status'] = 'active'
            data.pop('pause_reason', None)
        elif mode == 'extend' and limits:
            allowed = {'rounds', 'seconds', 'candidates', 'diagnostics'}
            if any(k not in allowed or type(v) is not int or v < data[k]
                   for k, v in limits.items()):
                raise ValueError('provide increased absolute limits')
            if limits.get('seconds', data['seconds']) <= self.elapsed():
                raise ValueError('new time limit already consumed')
            data.update(limits)
            if data['status'] == 'wall_budget_exhausted':
                data['status'] = 'active'
        elif mode == 'close':
            data.update(status='closed', closed_at=data.get('paused_at', now))
        else:
            raise ValueError('invalid campaign transition')
        data.setdefault('changes', []).append(dict(action=mode, at=now, limits=limits))
        self.save()

    def remaining(self):
        if not self.data or self.data['status'] != 'active':
            raise ValueError('start a confirmed campaign first')
        left = self.data['seconds'] - self.elapsed()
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
        remaining = dict(seconds=max(0, self.data['seconds'] - self.elapsed()),
                         candidates=self.data['candidates'] - len({row['key'].split('/parent/', 1)[0] for row in tests}),
                         rounds=self.data['rounds'] - len(tests),
                         diagnostics=self.data['diagnostics'] - (len(history) - len(tests)))
        counts = {action: sum(r['action'] == action for r in history)
                  for action in ('screen', 'parent', 'retest', 'diagnose')}
        counts['unique_sources'] = len({r['source'] for r in tests if r.get('source')})
        counts['untracked_sources'] = sum(not r.get('source') for r in tests)
        return dict(self.data, remaining=remaining, counts=counts)

    def reserve(self, action, key, identity, *, source=None, parent=None):
        current = json.loads(self.path.read_text()) if self.path.exists() else None
        if current != self.data or digest(self.task_path.read_text()) != self.task_hash:
            raise ValueError("campaign changed, reload state")
        header = self.task_path.read_text().split('## 1.', 1)[0]
        if '已确认' not in header or '等待确认' in header or '待重新确认' in header:
            raise ValueError('confirmed task required')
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
            else:
                used = {row['key'].split('/parent/', 1)[0] for row in tests}
                new = key.split('/parent/', 1)[0] not in used
                if previous or (new and len(used) >= self.data['candidates']):
                    raise ValueError('duplicate or candidate budget exhausted')
        history.append(dict(action=action, key=key, identity=identity,
                            source=source, parent=parent, started=time.time(), status='running'))
        self.save()
        return left

    def finish(self, status, run=None):
        self.data['history'][-1].update(status=status, run=run, ended=time.time())
        self.save()
