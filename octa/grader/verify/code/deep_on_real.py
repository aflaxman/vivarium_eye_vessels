"""Task 2, added after the restart: my own reading of the deep rule on the real deep pictures of ROSE-1 (train folder 01 to 25 and,
for the one reading, 26 to 30). Numbers only; nothing per pixel is written.

    python -I -B deep_on_real.py -> out/deep_on_real.json
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v
from deep_check import my_zone

def near(m, r):
    return ndi.distance_transform_edt(~m) <= r if m.any() else np.zeros(m.shape, bool)

out = {}
for part in ("train", "val"):
    rows = []
    for s in v.rose1("DVC", part):
        img = 255.0 * s["image"].astype(float)
        valid, centre = s["valid"], s["centre"] & s["valid"]
        zone = my_zone(img)
        row = dict(sid=s["sid"], zone_found=zone is not None, graders_line_px=int(centre.sum()))
        if zone is not None:
            d = ndi.distance_transform_edt(~zone)
            f = mr.front(img, valid, with_wide=False)
            for ring in (20.0, 25.0, 30.0):
                lines = mr.marked(f, f.step >= 1.5) & (d > 0) & (d <= ring) & valid
                lines = skeletonize(lines) if lines.any() else lines
                found = float(near(lines, 3.0)[centre].mean()) if centre.any() else float("nan")
                right = float(near(centre, 3.0)[lines].mean()) if lines.any() else float("nan")
                row[f"ring{int(ring)}"] = dict(found=found, right=right, f1=2 * found * right / (found + right) if found + right > 0 else 0.0,
                                               length_ratio=float(lines.sum() / max(centre.sum(), 1)))
            row.update(zone_radius_px=float(np.sqrt(zone.sum() / np.pi)), graders_inside_my_zone=float(zone[centre].mean()),
                       graders_within_25px=float(((d[centre] > 0) & (d[centre] <= 25)).mean()), graders_farthest_px=float(d[centre].max()))
        rows.append(row)
    doc = dict(pictures=len(rows), zone_found=int(sum(r["zone_found"] for r in rows)))
    ok = [r for r in rows if r["zone_found"]]
    for ring in ("ring20", "ring25", "ring30"):
        doc[ring] = {k: float(np.mean([r[ring][k] for r in ok])) for k in ("found", "right", "f1", "length_ratio")}
    for k in ("zone_radius_px", "graders_inside_my_zone", "graders_within_25px", "graders_farthest_px"):
        doc[k] = float(np.mean([r[k] for r in ok]))
    doc["f1_per_picture_ring25"] = [round(r["ring25"]["f1"], 3) for r in ok]
    out[part] = doc
    print(part, json.dumps({k: ({a: round(b, 3) for a, b in x.items()} if isinstance(x, dict) else (round(x, 3) if isinstance(x, float) else x)) for k, x in doc.items()}), flush=True)
(v.OUT / "deep_on_real.json").write_text(json.dumps(out, indent=1))
