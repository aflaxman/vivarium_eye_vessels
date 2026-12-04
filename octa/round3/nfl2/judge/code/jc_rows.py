"""Judge B's rows (measure_net.py, unchanged) in three columns: round 1's bed (judge B's own files of the delivered refined
prototype), the first rebuild (the first judge's files of his builds) and the mended bed (my files of my builds); eyes 6001 to
6008; mean +- SD over the eyes. The row definitions are the first judge's jm_rows.py (ROWS3, ROWS4), used as they are.
    python jc_rows.py OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
import jm_rows as JR

J = Path(__file__).resolve().parent.parent
R3 = J.parents[1]
FOLDERS = {"round 1's bed": R3 / "judging" / "anatomy_b" / "work" / "m" / "combined", "first rebuild": R3 / "nfl" / "judge" / "work" / "m" / "nfl", "mended": J / "work" / "m" / "nfl"}
out = {}
for title, rows, suffix in (("3 mm fields at the fovea", JR.ROWS3, "fovea3"), ("4 mm fields about (0.5, 0): the window at 2 mm nasal", JR.ROWS4, "m4")):
    data = {name: {s: json.loads((folder / f"{s}_{suffix}.json").read_text()) for s in range(6001, 6009) if (folder / f"{s}_{suffix}.json").exists()} for name, folder in FOLDERS.items()}
    out[title] = {"eyes": {name: sorted(d) for name, d in data.items()}, "rows": {}}
    print("##", title, {name: len(d) for name, d in data.items()})
    for name, f in rows.items():
        cells = {col: JR.cell([f(d[s]) for s in sorted(d)]) for col, d in data.items()}
        out[title]["rows"][name] = cells
        fmt = lambda c: "-" if c is None else f"{c['mean']:.4g} +- {c['sd']:.3g} (n {c['n']})"
        print(f"{name} | {fmt(cells[chr(114) + 'ound 1' + chr(39) + 's bed'])} | {fmt(cells['first rebuild'])} | {fmt(cells['mended'])}")
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
