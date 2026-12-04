"""My planted pictures given to the colleague's own code (so that a planted result is a statement about their rule, not about my reading)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v
sys.path.insert(0, str(v.OCTA / "grader" / "code"))
import grader as gr, rules as R
p = R.params()
out = {}

def width_across(mask, row, reach=12):
    band = mask[int(row) - reach:int(row) + reach + 1, 10:-10]
    return float(band.sum() / band.shape[1])

rws, fw = (40, 90, 140, 190), (2.0, 3.0, 5.0, 8.0)
rows = []
for label, heights, noise, ground in (("lines 120 high, ground 40, noise 10", (120,) * 4, 10.0, 40.0), ("lines 60 high, ground 40, noise 10", (60,) * 4, 10.0, 40.0),
                                      ("lines 150 high on a bed: ground 40 with noise 25 (a picture with a busy ground)", (150,) * 4, 25.0, 40.0)):
    img, _ = mr.planted([dict(row=r, fwhm=w, height=h) for r, w, h in zip(rws, fw, heights)], shape=(230, 230), ground=ground, noise_sd=noise, seed=2)
    f = gr.front(img)
    thick, lines, _ = R.rule_svc(img, f, p)
    mine_thick, _ = mr.rule_svc(img, mr.front(img))
    far = np.ones(img.shape, bool)
    for r in rws:
        far[r - 12:r + 13] = False
    rows.append(dict(scene=label, planted_fwhm=fw, thick_width_theirs=[round(width_across(thick, r), 2) for r in rws], thick_width_mine=[round(width_across(mine_thick, r), 2) for r in rws],
                     ground_thick_theirs=float(thick[far].mean()), ground_lines_theirs=float(lines[far].mean()), picture_mean=f.mean, picture_sd=f.sd,
                     level_above_ground_in_line_heights=[round((f.mean + p["LEVEL_THICK"] * f.sd - ground) / h, 3) for h in heights]))
out["thick"] = rows
rows = []
for label, heights, noise in (("lines 150 high, noise 8", (150,) * 4, 8.0), ("lines 60 high, noise 8", (60,) * 4, 8.0)):
    img, _ = mr.planted([dict(row=r, fwhm=w, height=h) for r, w, h in zip(rws, fw, heights)], shape=(230, 230), ground=40.0, noise_sd=noise, seed=4)
    m, info = R.rule_large(img)
    rows.append(dict(scene=label, planted_fwhm=fw, asked_stroke=[w - 0.51 for w in fw], stroke_theirs=[round(width_across(m, r), 2) for r in rws],
                     stroke_mine=[round(width_across(mr.rule_large(img), r), 2) for r in rws], axis=[float(m[r, 10:-10].mean()) for r in rws]))
out["large"] = rows
# all: their rule on the five grey scales of one scene
rows = []
for name, ground, height, noise in (("ground 30, 70 high, noise 8", 30, 70, 8), ("ground 56", 56, 70, 8), ("dim: ground 10, 45 high, noise 5", 10, 45, 5), ("gain 0.6", 18, 42, 4.8), ("gain 1.5", 45, 105, 12)):
    img, _ = mr.planted([dict(row=80, fwhm=3.0, height=height)], ground=ground, noise_sd=noise, seed=1)
    m = R.rule_all(img, p)
    far = np.ones(img.shape, bool); far[70:91] = False
    rows.append(dict(case=name, axis=float(m[80, 10:-10].mean()), width=round(width_across(m, 80, 9), 2), ground=float(m[far].mean())))
out["all"] = rows
(v.OUT / "planted_theirs.json").write_text(json.dumps(out, indent=1))
for k, rs in out.items():
    print(k)
    for r in rs:
        print("  ", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items()})
