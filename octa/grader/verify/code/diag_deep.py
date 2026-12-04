"""Diagnosis only: the colleague's deep rule (his front end and the judge's zone) on the real deep pictures, scored by my measure,
beside my lines inside HIS zone. Shows whether the stated numbers are what his code gives and what the zone finder decides.
Numbers only; nothing per pixel is written."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v
from deep_check import my_zone
sys.path.insert(0, str(v.OCTA / "grader" / "code"))
import grader as gr, rules as R
p = R.params()

def near(m, r):
    return ndi.distance_transform_edt(~m) <= r if m.any() else np.zeros(m.shape, bool)

def f1(lines, centre):
    found = float(near(lines, 3.0)[centre].mean()) if centre.any() else float("nan")
    right = float(near(centre, 3.0)[lines].mean()) if lines.any() else float("nan")
    return dict(found=found, right=right, f1=(2 * found * right / (found + right)) if lines.any() and found + right > 0 else 0.0, length_ratio=float(lines.sum() / max(centre.sum(), 1)))

out = {}
for part in ("train", "val"):
    rows = []
    for s in v.rose1("DVC", part):
        img = 255.0 * s["image"].astype(float)
        valid, centre = s["valid"], s["centre"] & s["valid"]
        ft = gr.front(img, valid)
        zone = R.zone_of(img, ft.v, valid)
        theirs, _ = R.rule_deep(ft, zone, p)
        theirs = theirs & valid
        mz = my_zone(img)
        row = dict(sid=s["sid"], zone_found=bool(zone["found"]), theirs=f1(theirs, centre))
        if zone["found"]:
            d = zone["outside_px"]
            fm = mr.front(img, valid, with_wide=False)
            mine = mr.marked(fm, fm.step >= 1.5) & (d > 0) & (d <= 25.0) & valid
            mine = skeletonize(mine) if mine.any() else mine
            row["my_lines_in_his_zone"] = f1(mine, centre)
            row["zone_radius_px"] = (float(np.sqrt(zone["region"].sum() / np.pi)), float(np.sqrt(mz.sum() / np.pi)) if mz is not None else None)
            row["my_zone_inside_his"] = float(zone["region"][mz].mean()) if mz is not None and mz.any() else None
            row["graders_within_25px_of_his_zone"] = float(((d[centre] > 0) & (d[centre] <= 25)).mean()) if centre.any() else None
        rows.append(row)
    ok = [r for r in rows if r["zone_found"]]
    doc = dict(pictures=len(rows), zone_found=len(ok))
    for k in ("theirs", "my_lines_in_his_zone"):
        doc[k] = {a: float(np.nanmean([r[k][a] for r in ok])) for a in ("found", "right", "f1", "length_ratio")}
    doc["zone_radius_px_his_mine"] = [float(np.mean([r["zone_radius_px"][0] for r in ok])), float(np.mean([r["zone_radius_px"][1] for r in ok if r["zone_radius_px"][1] is not None]))]
    doc["my_zone_inside_his"] = float(np.mean([r["my_zone_inside_his"] for r in ok if r["my_zone_inside_his"] is not None]))
    doc["graders_within_25px_of_his_zone"] = float(np.mean([r["graders_within_25px_of_his_zone"] for r in ok]))
    doc["f1_per_picture_theirs"] = [round(r["theirs"]["f1"], 3) for r in rows]
    out[part] = doc
    print(part, json.dumps({k: ({a: round(b, 3) for a, b in x.items()} if isinstance(x, dict) else x) for k, x in doc.items()}), flush=True)
(v.OUT / "diag_deep.json").write_text(json.dumps(out, indent=1))
