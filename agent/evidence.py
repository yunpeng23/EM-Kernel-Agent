"""Portable evidence bundles. Restore only missing run/check directories."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import zipfile


def evidence_files(folder):
    for path in folder.rglob('*'):
        if path.is_symlink():
            raise ValueError('symbolic evidence path')
        if path.is_file():
            yield path.relative_to(folder).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()


def transfer(project, archive, restore=False):
    root = project / 'runs'
    if root.is_symlink() or root.resolve() in archive.resolve().parents:
        raise ValueError('use an archive outside runs and a real runs directory')
    pattern = r'(?:run|check)-[0-9]{2,}'
    if not restore:
        files = {}
        for folder in sorted(root.iterdir()):
            if re.fullmatch(pattern, folder.name) and folder.is_dir():
                if folder.is_symlink():
                    raise ValueError('symbolic run')
                for name, sha in evidence_files(folder):
                    files[folder.name + '/' + name] = sha
        if not files:
            raise ValueError('no evidence')
        with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as z:
            for key, sha in files.items():
                data = (root / key).read_bytes()
                if hashlib.sha256(data).hexdigest() != sha:
                    raise ValueError('evidence changed')
                z.writestr(key, data)
            z.writestr('manifest.json', json.dumps(dict(project=project.name, files=files)))
        return len(files)
    root.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory(dir=root) as temp:
        manifest = json.loads(z.read('manifest.json'))
        files = manifest['files']
        if manifest['project'] != project.name or sorted(z.namelist()) != sorted([*files, 'manifest.json']):
            raise ValueError('archive identity mismatch')
        for name, sha in files.items():
            folder, *parts = name.split('/')
            if (not re.fullmatch(pattern, folder) or not parts or '\\' in name
                    or any(x in ('', '.', '..') for x in parts)):
                raise ValueError('invalid evidence path')
            dest = root / folder
            if dest.exists() or dest.is_symlink():
                raise ValueError('refusing to overwrite ' + folder)
            path = Path(temp) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as src, path.open('xb') as out:
                shutil.copyfileobj(src, out)
            if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
                raise ValueError('evidence checksum mismatch')
        for folder in Path(temp).iterdir():
            folder.rename(root / folder.name)
        return len(files)
