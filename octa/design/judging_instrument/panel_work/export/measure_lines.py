"""Line artifacts in all real images (cheap, every image): python -I measure_lines.py OUT.json"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import analysis as an
import realdata as rd

records = []
for e in rd.everything():
    if e.dataset == "giarratano":
        continue
    img = rd.read(e)
    valid = an.icon_mask(img.shape, e.device, e.dataset in ("ut_fsocta", "edmond", "rose1"))
    record = {"device": e.device, "field": e.field, "slab": e.slab, "dataset": e.dataset, "key": e.key, "note": e.note, "pixels": img.shape[0]}
    record["lines"] = an.line_statistics(img, valid)
    records.append(record)
Path(sys.argv[1]).write_text(json.dumps(records, default=float))
groups: dict = {}
for r in records:
    groups.setdefault((r["device"], r["field"], r["slab"], r["dataset"]), []).append(r)
for g in sorted(groups):
    rs = groups[g]
    f = lambda a, b: np.array([r["lines"][a][b] for r in rs], float)
    print(
        f"{str(g):56s} n {len(rs):3d}: bright rows {f('rows','bright').mean():.2f} (any {np.mean(f('rows','bright') > 0):.2f}) cols {f('columns','bright').mean():.2f}; "
        f"dark rows {f('rows','dark').mean():.2f} cols {f('columns','dark').mean():.2f}; width {f('rows','bright_width')[f('rows','bright') > 0].mean() if (f('rows','bright') > 0).any() else 0:.2f}; "
        f"step {np.median(f('rows','bright_step')[f('rows','bright') > 0]) if (f('rows','bright') > 0).any() else 0:.0f}; Li lines rows {f('rows','lines_below_0.4').mean():.2f} cols {f('columns','lines_below_0.4').mean():.2f}; pairs rows {f('rows','pairs_below_0.4').mean():.2f}"
    )
