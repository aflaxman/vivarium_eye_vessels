import json, sys, numpy as np
from pathlib import Path
out = Path("/dev/shm/d/rows_new"); fit = range(2001, 2009); old3 = (11, 12, 6001); nine = (355, 357, 369, 377, 382, 384, 387, 393, 399)
def rows(eyes, preset="plex_3mm_export", drawn=False): return [r for e in eyes for r in json.loads((out / f"rows_{e}.json").read_text()) if r["preset"] == preset and bool(r["drawn"]) == drawn]
r0 = rows(fit)[0]; print([k for k in r0 if "lines" in str(k)] or list(r0)[:8]);
def find(r, slab, key):
    for a in (r, r.get(slab, {}), r.get("rows", {}).get(slab, {}) if isinstance(r.get("rows"), dict) else {}):
        if isinstance(a, dict) and key in a: return a[key]
    raise KeyError(key)
sys.path.insert(0, "m_docs")
from rows_now import value
for name, eyes in (("fit", fit), ("11 12 6001", old3), ("nine", nine), ("twelve", (*old3, *nine)), ("all 60", (*fit, *old3, *nine))):
    R = rows(eyes); print(f"{name:12}{len(R):4} scans", {k: [round(float(np.mean([value(r, s, k) for r in R])), 3) for s in ("superficial", "retina", "deep")] for k in ("lines_rows_events", "lines_cols_events")})
print("per eye, rows of the superficial slab:", {e: [int(value(r, "superficial", "lines_rows_events")) for r in rows((e,))] for e in (*fit, *old3, *nine)})
