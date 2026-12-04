"""Where does order first's surplus of large spaces in the slab over the delivered pattern come from: the superficial bed or the bed above it?

    cn_why.py OUT.json D_PREFIX G_PREFIX

Four slabs (the stage's cut, my mask of lumen + 15 um), counted as in cn_holes.py: D; G; the superficial bed of D under everything
else of G; the superficial bed of G under everything else of D."""
import json, sys
import numpy as np
import cn_lib as L
import cn_holes as HO

out, pd_, pg_ = sys.argv[1:4]
D, G = L.load(pd_), L.load(pg_)
cx, cy, side, margin = D["cx"], D["cy"], D["side"], D["margin"]
x0, y0 = cx - side / 2 - margin, cy - side / 2 - margin
npx = int(round((side + 2 * margin) / HO.H))


def below(n):
    lay = np.load(n["prefix"] + "_layers.npz")
    return n["mz"] - HO.bilinear(lay["x"].astype(float), lay["y"].astype(float), lay["z_ipl_inl"].astype(float), n["mx"], n["my"])


bd, bg = below(D), below(G)
sel = {"D superficial": (D, ~D["drawn"] & (bd < 0) & (D["bed"] == 1)), "D rest": (D, ~D["drawn"] & (bd < 0) & (D["bed"] != 1)),
       "G superficial": (G, ~G["drawn"] & (bg < 0) & (G["bed"] == 1)), "G rest": (G, ~G["drawn"] & (bg < 0) & (G["bed"] != 1))}


def count(names):
    mask = np.zeros((npx, npx), bool)
    dx, dy, rep, _, _ = HO.along(D, np.flatnonzero(D["drawn"]), 0.0015)
    HO.paint(mask, x0, y0, dx, dy, D["radius"][D["drawn"]][rep] + HO.BLUR)
    for name in names:
        n, m = sel[name]
        idx = np.flatnonzero(m)
        sx, sy, rep, _, _ = HO.along(n, idx, 0.0015)
        HO.paint(mask, x0, y0, sx, sy, n["radius"][idx][rep] + HO.BLUR)
    sp = HO.spaces(mask, x0, y0)
    inside = (np.abs(sp["x"] - cx) <= side / 2) & (np.abs(sp["y"] - cy) <= side / 2)
    r = np.hypot(sp["x"], sp["y"])
    big = inside & (sp["area"] > 0.03)
    return {"above_0.03mm2": int(big.sum()), "ring_1.5_to_3mm": int((big & (r >= 1.5) & (r < 3.0)).sum()), "within_1.5mm": int((big & (r < 1.5)).sum())}


res = {"seed": D["meta"]["seed"],
       "length_mm_above_the_boundary": {k: round(float(n["len3"][m].sum()), 1) for k, (n, m) in sel.items()},
       "rest_by_bed_mm": {k: {L.BEDS[b]: round(float(n["len3"][m & (n["bed"] == b)].sum()), 1) for b in (0, 2, 4)} for k, (n, m) in sel.items() if k.endswith("rest")},
       "D": count(["D superficial", "D rest"]), "G": count(["G superficial", "G rest"]),
       "the superficial bed of D under everything else of G": count(["D superficial", "G rest"]),
       "the superficial bed of G under everything else of D": count(["G superficial", "D rest"])}
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res))
