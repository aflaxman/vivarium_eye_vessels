"""What the tests of the harness share. The tests that need no PyTorch run with pytest
under the instrument's Python (the environment that holds PyTorch has no pytest):

    PYTHONPATH=../src_octa/src /opt/vev/bin/python -B -m pytest -p no:cacheprovider .

``test_torch.py`` holds the tests of the networks and of the training loop; it is run by
``run_torch_tests.py`` with the Python that holds PyTorch.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
FEW = HERE / "cache_few"
os.environ.setdefault("EXP3D_CACHE", str(FEW))

collect_ignore = ["test_torch.py"]
