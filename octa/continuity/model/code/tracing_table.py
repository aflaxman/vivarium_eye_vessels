"""The hand tracings of real regions rendered through the chain, beside the real regions under them
(the colleague's measures of a region, one row per quantity; medians over the regions beside the fovea;
SD between regions in brackets). -> out/tracing_table.md"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables_m as tm  # noqa: E402

real = {r["key"]: r for r in tm.ct.load("measured__real__giarratano.jsonl")}
mine = [json.loads(line) for line in (HERE / "out" / "tracing__angiovue_3mm.jsonl").read_text().splitlines()]
variants = sorted({r["variant"] for r in mine})
beside = [k for k, r in real.items() if r.get("tile") == "beside"]
ROWS = [(label, key, digits) for _, label, key, digits in tm.TARGETS if not label.startswith("judge")] + [("closed share at 0.4 W (native grid)", ("cc_closed", 0.4), 3), ("closed share at 0.4 W after a 3 x 3 closing", ("cc_closed_close1", 0.4), 3)]
cols = {"real regions": [real[k] for k in beside]}
for v in variants:
    for seed in sorted({r["seed"] for r in mine if r["variant"] == v}):
        cols[f"{v}, seed {seed}"] = [r for r in mine if r["variant"] == v and r["seed"] == seed and r["key"] in beside]
tm.ct.matched_cut(cols, "real regions")
text = [f"Regions beside the fovea: {len(beside)} (Giarratano, development part). The traced network: 24 to 25 mm/mm2 of centre line.", "", "| quantity | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
data = {}
for label, key, digits in ROWS:
    cells = []
    for name, rows in cols.items():
        s = tm.ct.stats([tm.value(r, key) for r in rows])
        cells.append(f"{s['median']:.{digits}f} ({s['sd']:.{digits}f})" if s["n"] > 1 else "-")
        data.setdefault(label, {})[name] = s
    if any(c != "-" for c in cells):
        text.append(f"| {label} | " + " | ".join(cells) + " |")
# region by region: does the rendered tracing follow the real region?
pairs = {}
for v in variants:
    for label, key, digits in ROWS[:12]:
        x, y = [], []
        for r in mine:
            if r["variant"] == v and r["seed"] == 1 and r["key"] in beside:
                a, b = tm.value(real[r["key"]], key), tm.value(r, key)
                if a is not None and b is not None and np.isfinite(a) and np.isfinite(b):
                    x.append(a)
                    y.append(b)
        if len(x) > 5:
            pairs.setdefault(v, {})[label] = float(np.corrcoef(x, y)[0, 1])
text += ["", "Correlation over the regions of the real value with the value of the rendered tracing of the same region (seed 1):", ""]
for v, d in pairs.items():
    text.append(f"- {v}: " + "; ".join(f"{k}: {c:.2f}" for k, c in d.items()))
(HERE / "out" / "tracing_table.md").write_text("\n".join(text) + "\n")
(HERE / "out" / "tracing_table.json").write_text(json.dumps({"table": data, "correlation": pairs}, indent=1, default=float) + "\n")
print("\n".join(text))
