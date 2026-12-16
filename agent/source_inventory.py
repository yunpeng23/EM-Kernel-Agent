"""Source-only inventory shared by new snapshots and framework copies."""
import hashlib
import os
from pathlib import Path

POLICY = 'source-only-v1'
EXCLUDED = {'.git', '.conda', '.cache', '.venv', '__pycache__',
            '.pytest_cache', '.ruff_cache', '.shaders', 'build', 'dist'}
BINARY = {'.pyc', '.so', '.pyd', '.o', '.obj', '.dll'}


def inventory(source):
    source = Path(source).resolve()
    files = {}
    for directory, dirs, names in os.walk(source, followlinks=False):
        dirs[:] = sorted(d for d in dirs
                         if d not in EXCLUDED and not d.endswith('.egg-info'))
        for name in dirs + names:
            path = Path(directory) / name
            if name in EXCLUDED or name.endswith('.egg-info') or path.suffix.lower() in BINARY:
                continue
            if path.is_symlink() or not path.resolve().is_relative_to(source):
                raise ValueError(f'external or symbolic source path: {path}')
        for name in sorted(names):
            path = Path(directory) / name
            if name in EXCLUDED or name.endswith('.egg-info') or path.suffix.lower() in BINARY:
                continue
            if path.is_file():
                files[path.relative_to(source).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return dict(sorted(files.items()))
