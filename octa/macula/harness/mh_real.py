"""The real values of the picture rows, from the records of the two experiments (no real picture is opened).

    ./py.sh mh_real.py        -> real_reference.json

Every real value is computed here from a record that an experiment wrote when it measured real pictures
with the same code that the harness runs on a rendered picture:

pictures   continuity/real/out/measured__real__rose1.jsonl (ROSE-1, the 30 scans of the training folders,
           AngioVue 3 mm; numbers only) and measured__real__triton_3mm.jsonl (OCTAGON, 36 healthy eyes,
           Triton 3 mm), read with the experiment's own `tables.load` (which joins the beading); whole
           scans (no tile), superficial slab. A cell: median over eyes, SD between eyes, as the
           experiment's tables.
spokes     twigs/work/real_spokes.json (`spokes.measure` on the same two sets): mean per whole circle and
           SD between pictures, as the thin-twigs log gives them.
mycount    twigs/verify/work/measured.jsonl (the verification's own counter on the same two sets).

Development parts only: the ROSE-1 keys are asserted to be the 30 of the training folders; the Giarratano
regions, the ROSE-1 test folders and OCTA-500 are in none of these records' rows that are read here.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

import mh_paths as P
import mh_pictures as MP

OUT = P.HARNESS / "real_reference.json"
SPOKES_SET = {"triton_3mm": "triton_3mm", "angiovue_3mm": "angiovue_3mm"}
MYCOUNT_SET = {"triton_3mm": "real_triton", "angiovue_3mm": "real_angiovue"}


def _mean_sd(values: list) -> dict:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "mean": float(v.mean()), "sd": float(v.std(ddof=1)) if v.size > 1 else float("nan")}


def build() -> dict:
    ct, tm = P.colleague("tables"), P.colleague("tables_m")
    out: dict = {"made": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "pictures": {}, "spokes": {}, "mycount": {}, "files": {}}
    for device, path in P.REAL_RECORDS.items():
        rows = [r for r in ct.load(path.name) if r.get("tile") is None and r["slab"] == "superficial"]
        if device == "angiovue_3mm":
            assert len(rows) == 30 and all(str(r["key"]).startswith("train_") for r in rows), "the ROSE-1 rows are not the 30 scans of the training folders"
        block = {}
        for name, key, _ in MP.PICTURE_ROWS:
            s = ct.stats([tm.value(r, key) for r in rows])
            block[name] = {"n": s["n"], "median": s.get("median"), "sd": s.get("sd"), "mean": s.get("mean")}
        out["pictures"][device] = {"set": P.REAL_SET_NAME[device], "scans": len(rows), "rows": block}
        out["files"][f"pictures {device}"] = str(path)
    spokes = json.loads(P.REAL_SPOKES.read_text())
    for device, name in SPOKES_SET.items():
        per = [MP.spokes_summary(plain) for plain in spokes[name].values()]
        if device == "angiovue_3mm":
            assert len(per) == 30 and all(k.startswith("rose1_training_") for k in spokes[name])
        block = {"pictures": len(per)}
        for quantity in ("stand_out", "spokes", "crossings", "width_um", "share_straight"):
            block[quantity] = {c: _mean_sd([p[quantity][c] for p in per]) for c in MP.CIRCLES}
        block["width_classes_1.2mm"] = {w: _mean_sd([p["width_classes_1.2mm"][w] for p in per if p["width_classes_1.2mm"]]) for w in MP.WIDTH_NAMES}
        block["bed_brightness"] = _mean_sd([p["bed_brightness"] for p in per])
        block["bed_brightness_sd"] = _mean_sd([p["bed_brightness_sd"] for p in per])
        out["spokes"][device] = block
    out["files"]["spokes"] = str(P.REAL_SPOKES)
    records = [json.loads(line) for line in P.REAL_BOTH_COUNTERS.read_text().splitlines()]
    for device, name in MYCOUNT_SET.items():
        mine = [r["mine"] for r in records if r["set"] == name and r["slab"] == "superficial" and "error" not in r]
        if device == "angiovue_3mm":
            assert len(mine) == 30
        block = {"pictures": len(mine)}
        for t in MP.MY_THRESHOLDS:
            block[f"T {t:.2f}"] = {c: _mean_sd([m["counts_T"][c][f"{t:.2f}"] for m in mine]) for c in MP.CIRCLES}
        block["spokes"] = {c: _mean_sd([m["spokes_all"][c] for m in mine]) for c in MP.CIRCLES}
        out["mycount"][device] = block
    out["files"]["mycount"] = str(P.REAL_BOTH_COUNTERS)
    return out


def reference() -> dict:
    """The stored reference (made by `build`)."""
    return json.loads(OUT.read_text())


if __name__ == "__main__":
    ref = build()
    OUT.write_text(json.dumps(ref, indent=1) + "\n")
    for device in ref["pictures"]:
        print(device, ref["pictures"][device]["set"], ref["pictures"][device]["scans"], "scans")
        for name, s in ref["pictures"][device]["rows"].items():
            print(f"   {name}: {s['median']:.3f} ({s['sd']:.3f}; n {s['n']})")
        sp = ref["spokes"][device]
        print("   spokes counter,", sp["pictures"], "pictures: stand out", {c: (round(v["mean"], 1), round(v["sd"], 1)) for c, v in sp["stand_out"].items()}, "spokes", {c: round(v["mean"], 1) for c, v in sp["spokes"].items()})
        print("   width classes on 1.2 mm:", {w: round(v["mean"], 1) for w, v in sp["width_classes_1.2mm"].items()})
        my = ref["mycount"][device]
        print("   my counter,", my["pictures"], "pictures:", {t: {c: round(v["mean"], 1) for c, v in my[t].items()} for t in ("T 0.50", "T 0.60", "spokes")})
