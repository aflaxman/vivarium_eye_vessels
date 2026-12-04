"""The flow rows of judge B's solve (flow_solve.py, case A, unchanged) as mean +- SD over the eyes, three columns, from
work/flow_three.json (code/jc_flow.py).      python jc_flow_summary.py"""
import json
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parent.parent / "work"
d = json.loads((W / "flow_three.json").read_text())
eyes = sorted(d)
cols = ["round 1's bed", "first rebuild", "mended"]
names = []
for e in eyes:
    for c in cols:
        for k in d[e].get(c, {}):
            if k not in names:
                names.append(k)
lines = ["| row (judge B's solve; eyes " + ", ".join(eyes) + ") | round 1's bed | first rebuild | mended | mended by eye |", "|---|---|---|---|---|"]
out = {}
for k in names:
    cells, by = [], None
    for c in cols:
        v = [d[e][c][k] for e in eyes if isinstance(d[e].get(c, {}).get(k), (int, float))]
        if not v:
            cells.append("-"); continue
        cells.append(f"{np.mean(v):.4g} +- {np.std(v, ddof=1) if len(v) > 1 else 0:.2g}")
        out.setdefault(k, {})[c] = dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, by_eye=v)
        if c == "mended":
            by = ", ".join(f"{x:.3g}" for x in v)
    if any(c != "-" for c in cells):
        lines.append(f"| {k} | " + " | ".join(cells) + f" | {by or '-'} |")
(W / "flow_summary.md").write_text("\n".join(lines) + "\n"); (W / "flow_summary.json").write_text(json.dumps(out, indent=1) + "\n")
print("\n".join(lines))
