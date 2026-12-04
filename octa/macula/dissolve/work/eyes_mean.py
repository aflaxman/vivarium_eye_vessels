"""Chosen rows of a variant on several eyes: every eye and the mean (my reading aid; one acquisition per eye).

    ../py.sh work/eyes_mean.py r3_A r3_B r3_C r3_id --seeds 6001,6002,6003,6004
"""
import json, sys
from pathlib import Path
import numpy as np

out = Path(__file__).resolve().parent / "out"
if "--dir" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--dir") + 1]).resolve()
    del sys.argv[sys.argv.index("--dir"):sys.argv.index("--dir") + 2]
args = [a for a in sys.argv[1:] if not a.startswith("--") and not a[0].isdigit()]
seeds = [int(s) for s in (sys.argv[sys.argv.index("--seeds") + 1].split(",") if "--seeds" in sys.argv else "6001,6002,6003,6004".split(","))]
REAL = {"closed15": 0.089, "links14": 0.312, "largest15": 0.110, "align": 0.187, "line0.5W": 7.6, "standout 0.6": 5.3, "standout 0.8": 10.1, "standout 1.0": 12.4, "standout 1.2": 13.7,
        "spokes 0.6": 0.8, "spokes 0.8": 1.7, "spokes 1.0": 2.7, "spokes 1.2": 4.0, "T0.60 0.6": 5.6, "T0.60 0.8": 10.4, "T0.60 1.0": 12.7, "T0.60 1.2": 14.9,
        "straight 0.6": 0.5, "straight 0.8": 0.7, "straight 1.0": 1.6, "straight 1.2": 2.1, "kept mm/mm2": 4.4, "crossings": 17.2, "wide26+ on 1.2": 9.6, "under26 on 1.2": 4.0}

def one(name):
    col = {}
    qf, ff = out / f"{name}.json", out / f"{name}_flow.json"
    q = json.loads(qf.read_text()) if qf.exists() else {}
    f = json.loads(ff.read_text()) if ff.exists() else {}
    acq = (((q.get("pictures") or {}).get("devices") or {}).get("angiovue_3mm") or {}).get("VL") or []
    if acq:
        r = acq[0]["rows"]
        col["closed15"] = r["closed share at the cut that leaves 15 mm/mm2 of line"]
        col["links14"] = r["share of the line in links at 14 mm/mm2"]
        col["largest15"] = r["largest piece, share of the line, at 15 mm/mm2"]
        col["align"] = r["alignment between strands (300 um blocks, 0.3 W)"]
        col["line0.5W"] = r["length of line at 0.5 W (mm/mm2)"]
        for c, lab in (("0.60", "0.6"), ("0.80", "0.8"), ("1.00", "1.0"), ("1.20", "1.2")):
            col[f"standout {lab}"] = acq[0]["spokes"]["stand_out"][c]
        for c, lab in (("0.60", "0.6"), ("0.80", "0.8"), ("1.00", "1.0"), ("1.20", "1.2")):
            col[f"spokes {lab}"] = acq[0]["spokes"]["spokes"][c]
        for c, lab in (("0.60", "0.6"), ("0.80", "0.8"), ("1.00", "1.0"), ("1.20", "1.2")):
            col[f"T0.60 {lab}"] = acq[0]["mycount"]["T 0.60"][c]
        for c, lab in (("0.60", "0.6"), ("0.80", "0.8"), ("1.00", "1.0"), ("1.20", "1.2")):
            col[f"straight {lab}"] = acq[0]["mycount"]["spokes"][c]
        w = acq[0]["spokes"]["width_classes_1.2mm"]
        col["under26 on 1.2"] = w["under 22"] + w["22 to 26"]
        col["wide26+ on 1.2"] = w["26 to 30"] + w["30 to 36"] + w["36 and more"]
    nw = (f or q).get("network") or {}
    if nw:
        col["caps slab"] = nw["slab"]["capillaries_mm_per_mm2"]
        col["drawn slab"] = nw["slab"]["drawn_mm_per_mm2"]
        col["kept mm/mm2"] = nw["labels"]["kept_length_mm_per_mm2"]
        col["crossings"] = nw["labels"]["crossings_among_kept"]
        col["bifurcations parent kept"] = nw["labels"]["bifurcations_parent_kept"]
        col["pathways art"] = nw["labels"]["pathways_per_mm2_arterial"]
        col["pathways ven"] = nw["labels"]["pathways_per_mm2_venous"]
        col["supplying >=20"] = nw["branching"]["both"]["vessels_of_20um_and_more_into_the_field"]
        col[">=20 across 1.2"] = nw["circles"]["1.20"]["of 20 um and more"]
        col["all across 1.2"] = nw["circles"]["1.20"]["all"]
    fl = (f.get("flow") or {}).get("rows") or {}
    if fl:
        col["F3 mean"] = fl["F3 speed of red cells there (mm/s): mean"]
        col["F3 median"] = fl["F3 speed of red cells there (mm/s): median"]
        col["F4 svp"] = fl["F4 SD over mean of capillary speed per vessel, superficial bed"]
        col["F4 icp"] = fl["F4 SD over mean of capillary speed per vessel, intermediate bed"]
        col["F4 dcp"] = fl["F4 SD over mean of capillary speed per vessel, deep bed"]
        col["F5 svp"] = fl["F5 share of the capillary length below a tenth of the mean speed, superficial bed"]
        col["F6"] = fl["F6 speed in the deep bed over that in the two beds above"]
        col["F7 need"] = fl["F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean"]
        col["F7 highest"] = fl["F7 the same: highest"]
        col["F7 tree has"] = fl["F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean"]
        col["F7 need less tree"] = col["F7 need"] - col["F7 tree has"]
        col["F8"] = fl["F8 share of venous roots that give blood to the beds"]
        col["way median mm"] = f["flow"]["ways"]["median_mm"]
    return col

tables = {v: [one(f"{v}_{s}") for s in seeds] for v in args}
keys = []
for v in args:
    for c in tables[v]:
        for k in c:
            if k not in keys:
                keys.append(k)
print("rows: mean over eyes " + ",".join(map(str, seeds)) + " [each eye]")
print("".ljust(26) + "real".ljust(8) + "".join(v.ljust(44) for v in args))
for k in keys:
    line = k.ljust(26) + (f"{REAL[k]:g}" if k in REAL else "").ljust(8)
    for v in args:
        vals = [c.get(k) for c in tables[v]]
        have = [x for x in vals if x is not None]
        if not have:
            line += "-".ljust(44)
            continue
        cell = f"{np.mean(have):.3g} [" + " ".join("-" if x is None else f"{x:.3g}" for x in vals) + "]"
        line += cell.ljust(44)
    print(line)
