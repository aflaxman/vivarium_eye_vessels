"""How many voxels hold lumen by the chords as computed and none after the rounding of the chord
ends to whole steps (R3.4 of the draft). One simulated prototype eye on plex_3mm.

Usage: probe_rounding.py EYE OUT_JSON
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_numbers as pn  # noqa: E402

tb, pr = pn.tb, pn.pr


def main(eye: str, out: str) -> None:
    made, _ = pn.read_scene(eye, "plex_3mm")
    tubes, plane = tb.of_scene(made, 4)
    found: dict[str, object] = {"network": f"{eye}_3mm_fovea", "preset": "plex_3mm", "cells": [pn.FIRST_CELL, pn.CELLS]}
    held = {}
    for name, on in (("as_computed", False), ("rounded", True)):
        pr.ROUND["on"] = on
        store = tb.draw(tubes, plane, lines=False)
        held[name] = tb.voxels(store, 5.0 * pn.FIRST_CELL, 5.0, pn.CELLS)["lumen"] > 0
        found[f"voxels_with_lumen_{name}"] = int(held[name].sum())
        del store
    found["lumen_as_computed_and_none_after_the_rounding"] = int((held["as_computed"] & ~held["rounded"]).sum())
    found["lumen_after_the_rounding_and_none_as_computed"] = int((~held["as_computed"] & held["rounded"]).sum())
    found["script"] = "attack_numbers/probe_rounding.py"
    found["made_utc"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    Path(out).write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
