"""The superficial fit, last steps by the same cost (training part only), with the choice of thick fixed at the optimum of the finer
grid (Z_HI 1.375, Z_LO 1.25, L_THICK 0): the stroke of thick in its second form (bright pixels beside the chosen centre lines) on a grid
round the first optimum, then the capillary lines. -> out/fit_svc_final.json"""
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
best = dict(Z_HI=1.375, Z_LO=1.25, L_THICK=0)
start = time.time()
graders = F.mean_rows([F.pixel_terms(d["thick"], d["thick"], d["valid"]) for d in pictures])
picks = [R.pick_thick(d["f"], best) for d in pictures]
centre = [gr.marked_pixels(d["f"], pick) for d, pick in zip(pictures, picks)]
dist = [ndi.distance_transform_edt(~c) for c in centre]
rows = []
for sigma in (0.0, 0.35, 0.5):
    zs = [((ndi.gaussian_filter(255.0 * s.image.astype(float), sigma) if sigma > 0 else 255.0 * s.image.astype(float)) - d["f"].mean) / d["f"].sd for d, s in zip(pictures, samples)]
    for reach, level in itertools.product((2.0, 2.25, 2.85), (0.1, 0.2, 0.3, 0.4, 0.5)):
        m = F.mean_rows([F.pixel_terms(((z >= level) & (dd <= reach)) | c, d["thick"], d["valid"]) for d, z, dd, c in zip(pictures, zs, dist, centre)])
        cst = F.cost_of(m, graders, True)
        rows.append(dict(SIGMA_THICK=sigma, REACH_THICK=reach, LEVEL_THICK=level, cost=cst["miss"] + cst["fraction"] + cst["width"], miss=cst["miss"], fraction=cst["fraction"], width=cst["width"],
                         found=m["found"], precision=m["precision"], F=m["F"], dice=m["dice"], width_px=m["width_px"]))
rows.sort(key=lambda r: r["cost"])
print(f"stroke ({time.time() - start:.0f} s): graders F {graders['F']:.4f} width {graders['width_px']:.2f}")
for r in rows[:6]:
    print("  ", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
stroke = {k: rows[0][k] for k in ("SIGMA_THICK", "REACH_THICK", "LEVEL_THICK")}
best.update(stroke)
zs = [((ndi.gaussian_filter(255.0 * s.image.astype(float), stroke["SIGMA_THICK"]) if stroke["SIGMA_THICK"] > 0 else 255.0 * s.image.astype(float)) - d["f"].mean) / d["f"].sd for d, s in zip(pictures, samples)]
masks = [((z >= stroke["LEVEL_THICK"]) & (dd <= stroke["REACH_THICK"])) | c for z, dd, c in zip(zs, dist, centre)]
graders_thin = F.mean_rows([dict(F.line_terms(d["thin"], d["thin"], d["valid"]), on_thick=float((d["thin"] & d["thick"]).sum() / max(d["thin"].sum(), 1))) for d in pictures])
rows3 = []
for s_thin, least in itertools.product((0.875, 1.0, 1.125, 1.25, 1.375, 1.5, 1.75), (0, 3, 4, 5, 6, 8, 12)):
    p = dict(best, S_THIN=s_thin, L_THIN=least)
    per = []
    for d, mask, pick in zip(pictures, masks, picks):
        f = d["f"]
        lines = gr.centre_lines(f, pick | R.pick_capillaries(f, p, pick))
        comps = ndi.label(lines & d["valid"], structure=np.ones((3, 3), bool))[1]
        per.append(dict(F.line_terms(lines, d["thin"], d["valid"]), on_thick=float((lines & mask & d["valid"]).sum() / max((lines & d["valid"]).sum(), 1)), components=float(comps)))
    m = F.mean_rows(per)
    c = F.cost_of(m, graders_thin, False, abs(m["on_thick"] - graders_thin["on_thick"]))
    rows3.append(dict(S_THIN=s_thin, L_THIN=least, **c, found=m["found"], precision=m["precision"], L=m["L"], on_thick=m["on_thick"], cl_f1_at_3=m["cl_f1_at_3"], components=m["components"]))
rows3.sort(key=lambda r: r["cost"])
gc = float(np.mean([ndi.label(d["thin"], structure=np.ones((3, 3), bool))[1] for d in pictures]))
print(f"lines ({time.time() - start:.0f} s): graders {graders_thin['L']:.2f} mm/mm2, on thick {graders_thin['on_thick']:.3f}, connected lines per picture {gc:.0f}")
for r in rows3[:10]:
    print(f"  S_THIN {r['S_THIN']:.3f} L_THIN {r['L_THIN']}: cost {r['cost']:.4f} = miss {r['miss']:.3f} + length {r['length']:.3f} + class {r.get('class', 0):.3f} | found {r['found']:.3f} precision {r['precision']:.3f} "
          f"L {r['L']:.2f} on thick {r['on_thick']:.3f} cl-F1@3 {r['cl_f1_at_3']:.3f} connected lines {r['components']:.0f}")
best.update(S_THIN=rows3[0]["S_THIN"], L_THIN=rows3[0]["L_THIN"])
(g.OUT / "fit_svc_final.json").write_text(json.dumps(dict(best=best, stroke=rows, capillary_lines=rows3, graders_thick=graders, graders_thin=dict(graders_thin, connected_lines_per_picture=gc)), indent=1))
print("best:", best)
