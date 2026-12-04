"""Refinement of the superficial fit by the same cost (training part only): finer grids round the first optimum, and a second
form of the stroke of thick (the bright pixels beside a chosen centre line instead of a band of one width per piece).
-> out/fit_svc_refine.json"""
import itertools, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
import gpaths as g
import grader as gr
import rules as R
import fit_rules as F

lm = F.lm
pictures = F.svc_pictures("train")
samples = F.load("rose1_svc", "train")
for d, s in zip(pictures, samples):
    d["img"] = 255.0 * s.image.astype(float)
start = time.time()
out = {}

# stage 1, finer
graders_len = float(np.mean([lm.line_measures(d["centre_of_thick"], d["valid"])["length_mm_per_mm2"] for d in pictures]))
rows = []
for z_hi, z_lo, least in itertools.product((1.375, 1.5, 1.625), (0.75, 0.875, 1.0, 1.125, 1.25), (0, 4, 6)):
    p = dict(Z_HI=z_hi, Z_LO=z_lo, L_THICK=least)
    found, length, precision = [], [], []
    for d in pictures:
        lines = gr.marked_pixels(d["f"], R.pick_thick(d["f"], p)) & d["valid"]
        found.append(gr.found_share(d["centre_of_thick"], lines, 2)); precision.append(gr.found_share(lines, d["centre_of_thick"], 2)); length.append(lm.line_measures(lines, d["valid"])["length_mm_per_mm2"])
    miss, ln = 1.0 - float(np.mean(found)), abs(np.log(np.mean(length) / graders_len))
    rows.append(dict(p, cost=miss + ln, miss=miss, length_term=ln, L=float(np.mean(length)), precision=float(np.mean(precision))))
rows.sort(key=lambda r: r["cost"])
out["stage1"] = rows
print(f"stage 1 finer ({time.time() - start:.0f} s)")
for r in rows[:6]:
    print(f"  Z_HI {r['Z_HI']:.3f} Z_LO {r['Z_LO']:.3f} L {r['L_THICK']}: cost {r['cost']:.4f} = miss {r['miss']:.3f} + length {r['length_term']:.3f} (L {r['L']:.2f}); precision {r['precision']:.3f}")
best = {k: rows[0][k] for k in ("Z_HI", "Z_LO", "L_THICK")}

# stage 2: the stroke, two forms
graders = F.mean_rows([F.pixel_terms(d["thick"], d["thick"], d["valid"]) for d in pictures])
picks = [R.pick_thick(d["f"], best) for d in pictures]
rows = []
for margin in (0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55):
    p = dict(best, M_THICK=margin)
    m = F.mean_rows([F.pixel_terms(gr.draw_strokes(d["f"], pick, R.stroke_thick(d["f"], p)), d["thick"], d["valid"]) for d, pick in zip(pictures, picks)])
    c = F.cost_of(m, graders, True)
    rows.append(dict(form="band", M_THICK=margin, cost=c["miss"] + c["fraction"] + c["width"], miss=c["miss"], fraction=c["fraction"], width=c["width"], found=m["found"], precision=m["precision"], F=m["F"], dice=m["dice"]))
centre = [gr.marked_pixels(d["f"], pick) for d, pick in zip(pictures, picks)]
dist = [ndi.distance_transform_edt(~c) for c in centre]
for sigma in (0.5, 0.7, 1.0):
    zs = [(ndi.gaussian_filter(d["img"], sigma) - d["f"].mean) / d["f"].sd for d in pictures]
    for reach, level in itertools.product((1.5, 2.0, 2.5, 3.0), (0.4, 0.6, 0.8, 1.0, 1.2)):
        m = F.mean_rows([F.pixel_terms(((z >= level) & (dd <= reach)) | c, d["thick"], d["valid"]) for d, z, dd, c in zip(pictures, zs, dist, centre)])
        cst = F.cost_of(m, graders, True)
        rows.append(dict(form="bright pixels beside the line", sigma=sigma, reach=reach, level=level, cost=cst["miss"] + cst["fraction"] + cst["width"], miss=cst["miss"], fraction=cst["fraction"], width=cst["width"],
                         found=m["found"], precision=m["precision"], F=m["F"], dice=m["dice"]))
rows.sort(key=lambda r: r["cost"])
out["stage2"] = rows
print(f"stage 2 ({time.time() - start:.0f} s): graders F {graders['F']:.4f}")
for r in rows[:10]:
    print("  ", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
print("   best band:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in min((r for r in rows if r["form"] == "band"), key=lambda r: r["cost"]).items()})
print("   best Dice:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in max(rows, key=lambda r: r["dice"]).items()})
(g.OUT / "fit_svc_refine.json").write_text(json.dumps(out, indent=1))
