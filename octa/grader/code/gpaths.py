"""Where things are, for every script of the grader model. Nothing here imports the harness or PyTorch."""
from __future__ import annotations

import sys
from pathlib import Path

SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
OCTA = SCRATCH / "octa"
HOME = OCTA / "grader"  # everything of this task is written under here ...
CODE, OUT, SHEETS, SETS, WORK = HOME / "code", HOME / "out", HOME / "sheets", HOME / "sets", HOME / "work"
RESTRICTED = OCTA / "restricted" / "grader"  # ... but for whatever is an image or a per-pixel array derived from ROSE
EVAL = OCTA / "eval"
R2SETS = OCTA / "round2" / "judging" / "sets"  # the simulated sets of round 2 (read only)
KEPT = R2SETS / "work" / "kept"
UM = 3000.0 / 304.0  # micrometres per pixel of every picture here


def harness_datasets():
    """The harness's loaders (datasets.py imports numpy, PIL and scipy only: no PyTorch)."""
    if str(EVAL / "code") not in sys.path:
        sys.path.insert(0, str(EVAL / "code"))
    import datasets

    return datasets


def set_maker(name: str):
    """A module of the set maker's code folder, as it stands (read only)."""
    if str(R2SETS / "code") not in sys.path:
        sys.path.insert(0, str(R2SETS / "code"))
    return __import__(name)
