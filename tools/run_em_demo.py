"""Run the three local CPU examples sequentially, without a GPU or model service."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    for name in ('te2d', 'csr_spmv', 'yee_e'):
        subprocess.run([sys.executable, '-B', '-m', 'agent', 'optimize', '--task',
                        str(ROOT / 'projects' / name / 'optimization-task.cpu.json')],
                       cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
