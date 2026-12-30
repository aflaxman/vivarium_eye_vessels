"""events_of_the_table.py : how many events of motion the 60 nominal scans of the table of 7.11 have, beside the breaks that the line detector finds in them."""
import json, sys
import numpy as np
from pathlib import Path
from vivarium_eye_vessels.octa import motion, presets
sys.path.insert(0, "SCRATCH/m_docs")
from rows_now import value
OUT = Path("/dev/shm/d/rows_l")
fit = range(2001, 2009); old3 = (11, 12, 6001); nine = (355, 357, 369, 377, 382, 384, 387, 393, 399)
for name in ("plex_3mm_export", "plex_3mm_matched"):
    p = presets.PRESETS[name]
    for title, eyes in (("2001-2008", fit), ("the twelve", (*old3, *nine)), ("all", (*fit, *old3, *nine))):
        n_events, n_breaks, scans, retina = 0, 0, 0, 0
        for e in eyes:
            for r in json.loads((OUT / f"rows_{e}.json").read_text()):
                if r["preset"] != name or r["drawn"]:
                    continue
                n_events += len(motion.plan(p, 10 * e + r["scan"], 0, 1.0, 0).events)
                n_breaks += value(r, "superficial", "lines_rows_events")
                retina += value(r, "retina", "lines_rows_events")
                scans += 1
        print(f"{name:18} {title:12} {scans} scans, {n_events} events, {n_breaks:.0f} line events along rows of the superficial picture, {retina:.0f} of the whole retina")
