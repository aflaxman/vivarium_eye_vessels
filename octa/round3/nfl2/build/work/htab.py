"""htab.py: the rows of the macula study's harness (AngioVue 3 mm, quick) as the mean of two acquisitions, eyes 6001 to 6004:
round 1's bed ("before"), the first rebuild ("now") and a PROBE without the bed, read from the second judge's files
(octa/round3/nfl/judge/work/harness; read, never written), and the mended bed (work/harness/mended_*). The reading of a
row is the second judge's (jm_harness_two.py); the numbers and definitions are the harness's."""
import json
import sys
from pathlib import Path

import numpy as np

B = Path(__file__).resolve().parent.parent
JUDGE = B.parent.parent / "nfl" / "judge" / "work" / "harness"
MINE = B / "work" / "harness"
ROWS = [("closed share at the cut that leaves 15 mm/mm2 of line", 3), ("rater's closed share", 3), ("share of the line in links at 14 mm/mm2", 3), ("alignment between strands", 3),
        ("tracer (0.25 W): free ends per mm", 2), ("largest piece, share of the line, at 15 mm/mm2", 3), ("length of line at 0.5 W", 1), ("the cut that leaves 15 mm/mm2 of line", 3)]
SEEDS = (6001, 6002, 6003, 6004)


def value(path, label):
    if not path.exists():
        return None, None
    for line in path.read_text().splitlines():
        if line.startswith("| " + label):
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            try:
                return parts[1], float(sum(float(x) for x in parts[2].split("/")))
            except ValueError:
                return parts[1], None
    return None, None


out = {}
for label, digits in ROWS:
    cells, real, noise = {}, None, {}
    for design, folder, name in (("round1", JUDGE, "before"), ("first", JUDGE, "now"), ("nobed (PROBE)", JUDGE, "nobed"), ("mended", MINE, "mended")):
        by, differ = [], []
        for seed in SEEDS:
            r1, v1 = value(folder / f"{name}_{seed}.md", label)
            _, v2 = value(folder / f"{name}_{seed}_s2.md", label)
            real = real or r1
            by.append(None if v1 is None or v2 is None else 0.5 * (v1 + v2))
            if v1 is not None and v2 is not None:
                differ.append(abs(v1 - v2))
        cells[design], noise[design] = by, (float(np.mean(differ)) if differ else None)
    out[label] = dict(real_or_published=real, by_eye=cells, two_acquisitions_differ_by=noise)
    print(label, "| real or published:", real)
    for design, by in cells.items():
        good = [x for x in by if x is not None]
        extra = ""
        if design == "mended" and good:
            for ref in ("round1", "first"):
                d = [b - a for a, b in zip(cells[ref], by) if a is not None and b is not None]
                extra += f" | less {ref}: {np.mean(d):+.{digits}f}" if d else ""
        print(f"    {design:14s} " + ", ".join("-" if x is None else f"{x:.{digits}f}" for x in by) + (f"; mean {np.mean(good):.{digits}f}" if good else "") + extra + ("" if noise[design] is None else f" | two acquisitions differ by {noise[design]:.{digits}f}"))
if "--json" in sys.argv:
    Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(out, indent=1) + "\n")
