"""An experiment uses a released oracle, independent baseline and scoped local candidate."""
import re
from pathlib import Path
from agent.baseline import digest, load_package, verify
from agent.source_inventory import inventory
from agent.dispatch import implementation


def directory(project, code):
    if not re.fullmatch(r'[0-9]{2,}(?:\+[0-9]{2,})*(?:-r[0-9]{2,})?', code):
        raise ValueError('invalid experiment number')
    path = project / 'experiments' / ('experiment-optimize-' + code)
    if not path.is_dir() or path.resolve() != path:
        raise ValueError('missing or symbolic experiment')
    return path


class Experiment:
    def __init__(self, project, task, code=None, parent=None, *, diagnostic=False):
        self.project = Path(project).resolve()
        self.pin, files = verify(self.project)
        self.source = self.project / 'baseline/source'
        self.paths = {'baseline': self.source}
        self.manifests = {'baseline': files}
        operator, backend = task['operator'], task['backend']
        if operator != self.pin['operator'] or task.get('baseline') != self.pin['implementations'][backend]:
            raise ValueError('task must select the pinned operator and baseline')
        self.trusted = load_package(self.source, trusted=True)
        self.checks = self.trusted.checks
        self.make_case = self.trusted.workloads.make_case
        self.baseline = implementation(self.trusted, operator, backend, task['baseline'])
        if parent:
            parent_package = self.add('parent', parent[0])
            self.baseline = implementation(parent_package, operator, backend, parent[1])
        package = self.add('experiment', code) if code else self.trusted
        self.registry = package.registry
        self.parent_registry = parent_package.registry if parent else None
        keys = [] if diagnostic else task['candidates']
        self.options = [implementation(package, operator, backend, key) for key in keys]
        if not diagnostic and (not self.options or self.baseline.name in keys):
            raise ValueError('specify distinct candidate implementations')
        self.identity = digest([self.pin, self.manifests])

    def add(self, role, code):
        path = directory(self.project, code)
        self.paths[role] = path
        self.manifests[role] = inventory(path)
        return load_package(path)

    def unchanged(self):
        return (self.pin == verify(self.project)[0] and
                all(inventory(path) == self.manifests[key] for key, path in self.paths.items()))
