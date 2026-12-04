"""Is the slab of both complexes the pixel-wise maximum of the superficial and the deep slab?
Real ROSE-1 scans (numbers only) and the renderings of both prototypes (AngioVue 3 mm, nominal).

    python -I slab_union.py OUT.json

Per scan, with the fixed-rule mask of each slab (0.35 of the superficial plateau V): the shares of
pixels in the masks, the share in both single masks, the share that is in the mask of the combined
slab but in neither single mask, and the reverse; the correlation of the combined picture with the
maximum of the two single pictures and the mean of their ratio on vessel pixels.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measures as ms
import realdata as rd

WORK = HERE.parent / "work"


def one(sup, deep, both, valid, v) -> dict:
    ms_, md, ma = (ms.vessel_mask(x, valid, v) & valid for x in (sup, deep, both))
    n = valid.sum()
    top = np.maximum(sup, deep)
    bright = valid & (top > 0.35 * v)
    return {
        "p_sup": ms_.sum() / n, "p_deep": md.sum() / n, "p_both_slab": ma.sum() / n, "p_in_sup_and_deep": (ms_ & md).sum() / n,
        "p_union": (ms_ | md).sum() / n, "p_combined_only": (ma & ~(ms_ | md)).sum() / n, "p_single_only": ((ms_ | md) & ~ma).sum() / n,
        "correlation_combined_with_maximum": float(np.corrcoef(both[valid], top[valid])[0, 1]),
        "correlation_combined_with_sup": float(np.corrcoef(both[valid], sup[valid])[0, 1]), "correlation_combined_with_deep": float(np.corrcoef(both[valid], deep[valid])[0, 1]),
        "combined_over_maximum_on_vessels": float(np.median(both[bright] / top[bright])), "mean_combined_minus_maximum_over_v": float((both[valid] - top[valid]).mean() / v),
    }  # fmt: skip


def summarise(rows: list[dict]) -> dict:
    return {k: float(np.median([r[k] for r in rows])) for k in rows[0]} | {"scans": len(rows)}


out = {}
sup_rows = {r["key"]: r for r in map(json.loads, open(WORK / "measured/real__angiovue_3mm.jsonl")) if r["slab"] == "superficial"}
rows = []
for item in rd.scans("angiovue_3mm"):
    pics = {s: rd.read_grey(item["slabs"][s]).astype(float) for s in ("superficial", "deep", "all")}
    valid = rd.valid_mask("angiovue_3mm", pics["superficial"].shape)
    rows.append(one(pics["superficial"], pics["deep"], pics["all"], valid, sup_rows[item["key"]]["V"]))
out["real ROSE-1"] = summarise(rows)
for proto in ("physics", "export"):
    measured = {r["key"]: r for r in map(json.loads, open(WORK / f"measured/nominal__{proto}.jsonl")) if r["slab"] == "superficial" and r["device"] == "angiovue_3mm"}
    for design in ("standin", "mesh", "units", "growth"):
        rows = []
        for key, r in measured.items():
            if r["design"] != design or r["variant"] != "asis":
                continue
            stem = WORK / "renders/nominal" / proto / "angiovue_3mm" / f"{r['net']}__asis__{r['seed']}"
            pics = {s: rd.read_grey(Path(f"{stem}__{s}.png")).astype(float) for s in ("superficial", "deep", "all")}
            valid = np.ones(pics["superficial"].shape, bool)
            rows.append(one(pics["superficial"], pics["deep"], pics["all"], valid, r["V"]))
        if rows:
            out[f"{proto}, {design}"] = summarise(rows)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
keys = [k for k in next(iter(out.values())) if k != "scans"]
print("set".ljust(18), " ".join(k[:14].rjust(15) for k in keys))
for name, e in out.items():
    print(name.ljust(18), " ".join(f"{e[k]:15.3f}" for k in keys), e["scans"])
