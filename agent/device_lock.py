"""Advisory per-user GPU exclusion for cooperating local controllers."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess


@contextmanager
def exclusive(name):
    folder = Path.home() / '.cache' / 'em-kernel-agent' / 'locks'
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / (name + '.lock')).open('a+b') as handle:
        try:
            if os.name == 'nt':
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError(f'cannot lock GPU {name}, check active measurements') from exc
        yield  # closing releases the kernel lock even on abnormal process exit


@contextmanager
def gpu_lock(backend, device=0):
    if backend != 'cuda':
        yield
        return
    try:
        import cupy as cp
        bus = cp.cuda.runtime.deviceGetPCIBusId(device)
    except Exception as exc:
        raise RuntimeError(f'CUDA device {device} unavailable: {exc}') from exc
    if isinstance(bus, bytes):
        bus = bus.decode('ascii')
    with exclusive(bus.lower().replace(':', '-')):
        yield


def main(argv):
    parser = argparse.ArgumentParser(prog='python -m agent gpu-check')
    parser.add_argument('--device', type=int, default=0)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command:
        parser.error('supply a trusted local command after --')
    try:
        with gpu_lock('cuda', args.device):
            return subprocess.run(command, check=False).returncode
    except (OSError, RuntimeError) as exc:
        parser.error(str(exc))
