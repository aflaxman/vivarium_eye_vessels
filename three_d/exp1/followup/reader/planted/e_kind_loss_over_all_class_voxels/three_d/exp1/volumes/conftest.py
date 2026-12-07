"""What the tests of the volume maker share: one opened eye of the prototype networks.

Run with the instrument's Python:
PYTHONPATH=.../exp1/src_octa/src /opt/vev/bin/python -B -m pytest -p no:cacheprovider volumes
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
NETWORKS = HERE.parents[2] / "octa" / "round3" / "combined" / "networks"
EYE = 6001


@pytest.fixture(scope="session")
def prefix() -> Path:
    path = NETWORKS / f"eye{EYE}_3mm_fovea"
    if not Path(str(path) + ".json").exists():
        pytest.skip("the prototype networks are not on this machine")
    return path


@pytest.fixture(scope="session")
def eye(prefix: Path):  # type: ignore[no-untyped-def]
    import volumes

    return volumes.open_eye(prefix)
