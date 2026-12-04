"""The closed share "at the cut that leaves 15 mm/mm2 of line" is tabulated by the colleague and the model
part as a straight-line reading of a curve given at nine cuts (0.05 W apart, 0.1 above 0.5). Here it is computed
at that very cut on the picture itself (the verifier's closed_share; the cut is the stored one), for every real
picture of OCTAGON and of the ROSE-1 training folders and for the twelve networks of the closing table.

    python equal_length_direct.py -> out/equal_length_direct.json (numbers only)
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import vm
import realdata as rd
MODEL = OCTA / "continuity" / "model"; REALOUT = OCTA / "continuity" / "real" / "out"

def read(path):
    im = Image.open(path)
    if im.mode != "L": im = im.convert("RGB").convert("L")
    return np.asarray(im).astype(np.float32)

def one(img, um, row):
    cuts, curve, c15 = row["cuts"], row["cc_closed"], row.get("cut_for_15mm")
    if c15 is None or not np.isfinite(c15): return None
    w = vm.white(img)
    return {"cut15": c15, "interpolated": float(np.interp(c15, cuts, curve)), "direct": vm.closed_share(img, um, c15, w),
            "direct_rater_grid": vm.closed_of(vm.enlarge2(img) >= c15 * vm.white(vm.enlarge2(img)), um / 2.0)}

out = {}
for slab in ("superficial", "deep"):
    for label, device, file, items in (("OCTAGON", "triton_3mm", "measured__real__triton_3mm.jsonl", {s["key"]: s for s in rd.scans("triton_3mm")}),
                                       ("ROSE-1 training", "angiovue_3mm", "measured__real__rose1.jsonl", {s["key"]: s for s in rd.scans("angiovue_3mm") if s["key"].startswith("train_")})):
        vals = []
        for line in (REALOUT / file).read_text().splitlines():
            r = json.loads(line)
            if r["slab"] != slab or r.get("tile") is not None or r["key"] not in items: continue
            v = one(read(items[r["key"]]["slabs"][slab]), rd.UM[device], r)
            if v: vals.append(v)
        out[f"real {label} {slab}"] = vals
    for device in ("triton_3mm", "angiovue_3mm"):
        rows = {}
        for line in (MODEL / "out" / f"models__{device}.jsonl").read_text().splitlines():
            r = json.loads(line)
            if r["slab"] == slab and r["variant"] in ("A0", "VLB", "D20_VLB", "FD15_VLB") and r["design"] in ("lobules", "sprouts", "units") and r["eye"] in ("6001", "6002", "6003", "6004"):
                rows[(r["variant"], r["net"])] = r
        for (variant, net), r in rows.items():
            f = MODEL / "work" / "renders" / device / variant / f"{net}__s1__{slab}.png"
            if not f.exists(): continue
            v = one(read(f), rd.UM[device], r)
            if v: out.setdefault(f"rendered {variant} {device} {slab}", []).append(v)
summary = {}
for k, vals in out.items():
    d = np.array([v["direct"] for v in vals]); i = np.array([v["interpolated"] for v in vals]); g = np.array([v["direct_rater_grid"] for v in vals])
    summary[k] = {"n": len(vals), "interpolated_median": float(np.median(i)), "interpolated_sd": float(i.std(ddof=1)) if len(i) > 1 else None, "direct_median": float(np.median(d)), "direct_sd": float(d.std(ddof=1)) if len(d) > 1 else None,
                  "direct_on_the_enlarged_picture_median": float(np.median(g)), "median_ratio_interpolated_over_direct": float(np.median(i / np.maximum(d, 1e-9)))}
    s = summary[k]
    print(f"{k:45s} n {s['n']:2d}  interpolated {s['interpolated_median']:.3f} ({(s['interpolated_sd'] or 0):.3f})  direct {s['direct_median']:.3f} ({(s['direct_sd'] or 0):.3f})  enlarged {s['direct_on_the_enlarged_picture_median']:.3f}  ratio {s['median_ratio_interpolated_over_direct']:.2f}")
(HERE.parent / "out" / "equal_length_direct.json").write_text(json.dumps({"summary": summary, "pictures": out}, indent=1))
