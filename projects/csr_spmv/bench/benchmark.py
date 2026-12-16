"""Performance benchmark for csr_spmv: baseline/candidate paired timing."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.bench_operator import main

if __name__ == '__main__':
    raise SystemExit(main('csr_spmv'))
