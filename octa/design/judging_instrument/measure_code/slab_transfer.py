"""How the grey level of the combined slab follows the grey level of a single slab where that slab
is clearly the brighter of the two (ROSE-1 scans; numbers only), and the same in the renderings.

    python -I slab_transfer.py OUT.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import realdata as rd

WORK = HERE.parent / "work"
EDGES = np.arange(20, 261, 20)


def curves(triples) -> dict:
    acc = {"superficial": [[] for _ in EDGES[:-1]], "deep": [[] for _ in EDGES[:-1]]}
    for sup, deep, both, valid in triples:
        s, d, a = (ndi.gaussian_filter(x, 0.7) for x in (sup, deep, both))
        for name, lead, other in (("superficial", s, d), ("deep", d, s)):
            pick = valid & (lead > 1.5 * other + 10)
            idx = np.digitize(lead[pick], EDGES) - 1
            for i in range(len(EDGES) - 1):
                acc[name][i].append(a[pick][idx == i])
    out = {}
    for name, bins in acc.items():
        row = []
        for i, parts in enumerate(bins):
            v = np.concatenate(parts) if parts else np.array([])
            row.append({"single_from": int(EDGES[i]), "single_to": int(EDGES[i + 1]), "pixels": int(v.size), "combined_median": float(np.median(v)) if v.size > 200 else None})
        out[name] = row
    return out


real = []
for item in rd.scans("angiovue_3mm"):
    pics = {s: rd.read_grey(item["slabs"][s]).astype(float) for s in ("superficial", "deep", "all")}
    real.append((pics["superficial"], pics["deep"], pics["all"], rd.valid_mask("angiovue_3mm", pics["superficial"].shape)))
out = {"real ROSE-1": curves(real)}
for proto in ("physics", "export"):
    triples = []
    for net in ("mesh_2001_3", "units_2001_3", "growth_2001_3"):
        for seed in (1, 2, 3):
            stem = WORK / "renders/nominal" / proto / "angiovue_3mm" / f"{net}__asis__s{seed}"
            pics = {s: rd.read_grey(Path(f"{stem}__{s}.png")).astype(float) for s in ("superficial", "deep", "all")}
            triples.append((pics["superficial"], pics["deep"], pics["all"], np.ones(pics["superficial"].shape, bool)))
    out[proto] = curves(triples)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
for name, e in out.items():
    for lead in ("superficial", "deep"):
        print(name.ljust(12), lead.ljust(11), " ".join(f"{(r['single_from'] + r['single_to']) // 2}:{'-' if r['combined_median'] is None else format(r['combined_median'], '.0f')}" for r in e[lead]))
