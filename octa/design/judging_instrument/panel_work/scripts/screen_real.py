"""Line screen on every real 3 mm candidate (python -I -B screen_real.py). Adds to real_scan.json -> real_screen.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import quality
W = Path(__file__).resolve().parent.parent
d = json.load(open(W / "real_scan.json"))
out = {"octagon": [], "aroma": []}
for e in d["octagon"]:
    q = quality.line_excess(np.asarray(Image.open(e["path"]).convert("L")))
    out["octagon"].append({**{k: e[k] for k in ("age", "subject", "eye", "slab", "format", "path", "mean")}, **q})
for a in d["aroma"]:
    if "superficial" not in a:
        continue
    rec = {"part": a["part"], "folder": a["folder"], "eye_in_name": a["eye_in_name"], "quality": (a["grades"] or {}).get("N"), "grades": {k: (a["grades"] or {}).get(k) for k in "BCDEFGHIJ"}}
    for slab in ("superficial", "deep"):
        rec[slab] = {"path": a[slab]["path"], "mean": a[slab]["mean"], **quality.line_excess(np.asarray(Image.open(a[slab]["path"]).convert("L")))}
    out["aroma"].append(rec)
(W / "real_screen.json").write_text(json.dumps(out, indent=1))
print("OCTAGON: largest line excess per file (grey levels), sorted")
v = sorted(((e["largest"], e["age"], e["subject"], e["eye"], e["slab"], e["row_bright"], e["row_dark"], e["col_bright"], e["col_dark"]) for e in out["octagon"]), reverse=True)
for row in v[:26]:
    print("  %6.1f  %s %s %-14s %-11s rows %+6.1f %+6.1f cols %+6.1f %+6.1f" % row)
print("  ... smallest", [round(r[0], 1) for r in v[-10:]])
for quality_grade in ("Good", "Sufficient", "Poor"):
    for slab in ("superficial", "deep"):
        vals = sorted(a[slab]["largest"] for a in out["aroma"] if a["quality"] == quality_grade)
        print(f"AROMA {quality_grade} {slab}: n {len(vals)} median {np.median(vals):.1f} p90 {np.percentile(vals, 90):.1f} max {vals[-1]:.1f}; above 8: {sum(x > 8 for x in vals)}, above 12: {sum(x > 12 for x in vals)}")
