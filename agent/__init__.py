"""Single-workspace electromagnetic operator optimization agent."""

from pathlib import Path
import sys

# A source checkout can run without a package installation.
_frameworks = Path(__file__).resolve().parents[1] / 'frameworks' / 'EM-Kernel-Lib'
if (_frameworks / 'emkernels.py').is_file():
    sys.path.insert(0, str(_frameworks))

__version__ = "0.1.0"
