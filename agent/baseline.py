"""Pin a released subset and load its reference with legacy absolute imports isolated."""
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
from types import SimpleNamespace

from agent.source_inventory import inventory


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def verify(project):
    folder = project / 'baseline'
    pin = json.loads((folder / 'release.json').read_text())
    source = folder / 'source'
    if folder.is_symlink() or source.is_symlink() or not re.fullmatch('[0-9a-f]{40}', pin['commit']):
        raise ValueError('invalid release pin')
    files = inventory(source)
    if not files or digest(files) != pin['inventory_sha256']:
        raise ValueError('frozen source differs from release inventory')
    repo = Path(__file__).resolve().parents[1] / 'frameworks/EM-Kernel-Lib'
    for path, sha in files.items():
        data = subprocess.check_output(['git', '-C', str(repo), 'show', pin['commit'] + ':' + path])
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError('release mismatch: ' + path)
    return pin, files


def load_package(folder, trusted=False):
    # Single controller. Import legacy emkernels.* only inside this package.
    def bindings():
        return {k: v for k, v in sys.modules.items() if k == 'emkernels' or k.startswith('emkernels.')}

    saved = bindings()
    for name in saved:
        del sys.modules[name]
    try:
        alias = '_em_' + digest([str(folder), inventory(folder)])
        spec = importlib.util.spec_from_file_location(alias, folder / '__init__.py')
        package = importlib.util.module_from_spec(spec)
        sys.modules[alias] = sys.modules['emkernels'] = package
        spec.loader.exec_module(package)
        registry = package.registry
        if trusted:
            checks = importlib.import_module(alias + '.test.validation')
            workloads = importlib.import_module('emkernels.workloads')
        # Resolve registration modules before restoring the host namespace.
        entries = {key: registry.registration(key) for key in registry.list_operators()}
        return SimpleNamespace(entries=entries, checks=checks if trusted else None,
                               workloads=workloads if trusted else None, registry=registry)
    finally:
        for name in bindings():
            del sys.modules[name]
        sys.modules.update(saved)
