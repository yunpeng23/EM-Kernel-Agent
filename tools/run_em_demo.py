"""Run the TE2D CPU example, without a GPU or model service."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    task = ROOT / 'projects' / 'te2d' / 'optimization-task.cpu.json'
    subprocess.run([sys.executable, '-B', '-m', 'agent', 'optimize', '--task', str(task)],
                   cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
