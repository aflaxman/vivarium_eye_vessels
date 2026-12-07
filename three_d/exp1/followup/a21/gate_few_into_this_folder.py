"""Run the harness's gate on a few volumes (``harness/gate.py --few``) with its place of
output set to ``followup/a21/gate_few``.

    ../../../../octa/eval/venv/bin/python -B gate_few_into_this_folder.py

``gate.py --few`` writes ``gate/gate_few.json`` and ``gate/report_few.md`` and removes
and makes again ``gate/trial_few``. The build for amendments A21 to A23 moves and
removes no folder and keeps its logs under ``followup/a21``, so the gate's own code is
run as it stands with ``places.GATE`` set to a folder here. Nothing else is changed: the
steps, the cache of a few volumes (``harness/cache_few``) and the processes that the
gate starts are those of ``gate.py --few``.
"""

from __future__ import annotations

import sys
from pathlib import Path

EXP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EXP / "harness"))

import places  # noqa: E402

places.GATE = Path(__file__).resolve().parent / "gate_few"
places.GATE.mkdir(exist_ok=True)

import gate  # noqa: E402

sys.argv = ["gate.py", "--few"]
sys.exit(gate.main())
