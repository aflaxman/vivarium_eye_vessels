"""Where things are on this machine. Everything else in the harness takes paths from here.

The data folders are untrusted input: files in them are opened as images or tables with code of this
folder only, and Python is started with -I so that nothing is imported from them.
"""
from __future__ import annotations

import os
from pathlib import Path

OCTA = Path(
    os.environ.get(
        "OCTA_EVAL_ROOT",
        "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa",
    )
)
EVAL = OCTA / "eval"
CODE = EVAL / "code"
RUNS = EVAL / "runs"  # one JSON record per run that was scored on a TEST part (and the pilots and extras)
RUNS_DEV = EVAL / "runs_dev"  # records of the development mode: scored on real training and validation parts, never on a test part
DEV_PREFIX = "dev__"  # every record of the development mode has this prefix and lies in RUNS_DEV; no other record has it
CACHE = EVAL / "cache"  # derived arrays of the open data (nothing of ROSE)
WEIGHTS = EVAL / "weights"  # networks trained on synthetic images only
SIMSETS = EVAL / "simsets"  # simulated training sets in the layout of simset.py
SHEETS = EVAL / "sheets"  # pictures without any ROSE content
RESTRICTED = OCTA / "restricted"
RESTRICTED_SHEETS = RESTRICTED / "_sheets" / "eval"  # the only place for pictures that show ROSE
RESTRICTED_WORK = RESTRICTED / "_eval_work"  # weights and caches that come from ROSE stay here

GIARRATANO = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
ROSE1 = RESTRICTED / "rose" / "unpacked" / "ROSE" / "ROSE-1"
ROSE2 = RESTRICTED / "rose" / "unpacked" / "ROSE" / "ROSE-2"
ROSE_O = RESTRICTED / "rose_o" / "unpacked" / "ROSE-O"
OCTA500_3M = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
OCTA500_6M = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_6M"
KREITNER = OCTA / "data" / "kreitner_synthetic" / "raw" / "OCTA-seg" / "datasets"
OCTAGON = OCTA / "data" / "octagon" / "unpacked" / "OCTAGON2.0"

for _d in (RUNS, RUNS_DEV, CACHE, WEIGHTS, SIMSETS, SHEETS):
    _d.mkdir(parents=True, exist_ok=True)
