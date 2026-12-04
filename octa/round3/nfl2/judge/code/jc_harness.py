"""The harness rows of the macula study (AngioVue 3 mm, quick) as the mean of two acquisitions (noise seeds 1 and 2), eyes 6001 to
6004: round 1's bed and the first rebuild from the first judge's files of his runs (nfl/judge/work/harness: before_*, now_*), the
mended bed from my runs (work/harness: mended_*). The numbers and definitions are the harness's; its real values are numbers of
the ROSE-1 training folders.      python jc_harness.py OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
H1 = J.parents[1] / "nfl" / "judge" / "work" / "harness"
H2 = J / "work" / "harness"
ROWS = [("closed share at the cut that leaves 15 mm/mm2 of line", 3), ("share of the line in links at 14 mm/mm2", 3), ("alignment between strands", 3), ("tracer (0.25 W): free ends per mm", 2),
        ("largest piece, share of the line, at 15 mm/mm2", 3), ("length of line at 0.5 W", 1), ("spokes among all crossings on circles", 1), ("straight radial lines among all crossings on circles", 1)]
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
cols = {"round 1's bed": lambda e, s: H1 / f"before_{e}{s}.md", "first rebuild": lambda e, s: H1 / f"now_{e}{s}.md", "mended": lambda e, s: H2 / f"mended_{e}{s}.md"}
out = {}
print("| quantity (the harness's words) | real | round 1's bed, by eye | first rebuild, by eye | mended, by eye | mended less first rebuild (mean) | two acquisitions differ by |")
print("|---|---|---|---|---|---|---|")
for label, dg in ROWS:
    cell, noise, real = {}, [], None
    for col, path in cols.items():
        by = []
        for e in (6001, 6002, 6003, 6004):
            r1, v1 = value(path(e, ""), label); r2, v2 = value(path(e, "_s2"), label)
            real = real or r1 or r2
            if v1 is not None and v2 is not None:
                noise.append(abs(v1 - v2)); by.append(0.5 * (v1 + v2))
            else:
                by.append(None)
        cell[col] = by
    f = lambda v: ", ".join("-" if x is None else f"{x:.{dg}f}" for x in v)
    m = lambda v: float(np.mean([x for x in v if x is not None])) if any(x is not None for x in v) else None
    d = None if m(cell["mended"]) is None or m(cell["first rebuild"]) is None else m(cell["mended"]) - m(cell["first rebuild"])
    nz = float(np.mean(noise)) if noise else None
    out[label] = dict(real=real, **cell, means={k: m(v) for k, v in cell.items()}, mended_less_first=d, two_acquisitions_differ_by=nz)
    print("|", label, "|", real, "|", f(cell["round 1's bed"]), "|", f(cell["first rebuild"]), "|", f(cell["mended"]), "|", "-" if d is None else f"{d:+.{dg}f}", "|", "-" if nz is None else f"{nz:.{dg}f}", "|")
# the check: the first rebuild's network of eye 6001, noise seed 1, run here against the first judge's file of the same run
chk = {}
for label, dg in ROWS:
    a, b = value(H2 / "first_6001.md", label)[1], value(H1 / "now_6001.md", label)[1]
    chk[label] = dict(here=a, first_judge=b)
out["check: first rebuild, eye 6001, noise seed 1: run here against the first judge's file"] = chk
print("check (first rebuild, eye 6001, seed 1): here against the first judge's file:", {k[:28]: (v["here"], v["first_judge"]) for k, v in chk.items()})
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
