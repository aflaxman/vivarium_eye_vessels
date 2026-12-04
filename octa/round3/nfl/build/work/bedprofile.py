"""How much bed of the nerve fibre layer a field holds, by ring and by side, beside what rule 2.2 gives by itself.

    profile.py PREFIX OUT.json [--rings 0.25] [--to 1.5]

Mine (the builder's), not a judge's. Length: projected length of the pieces that are not drawn and carry bed label 0
(and, apart, the links: role "capillary between the nerve fibre bed and the superficial bed"), a piece counted where
its middle lies, per area of the part of the ring sector that lies in the field proper. Sides: nasal (within 45
degrees of +x), temporal, superior, inferior. Expected: the mean over the same area of the target of rule 2.2,
30 x density traits x (1 - exp(-(nfl - 17.9) / 24)) where the bed is present (nfl >= 17.9 um, outside the cup and the
zone), 0 elsewhere, from the layer model of the eye (the prototype's layers.py) on a grid of 10 um. Also: the window of
1 x 1 mm at (2, 0) where the field holds it; the ring 0.5 to 1.4 mm; the share of the bed's length inside the
superficial slab of the AngioVue and Triton cut (middle of a piece above z_ipl_inl - 9 um)."""
import json, sys
import numpy as np
import interchange as ix
import layers as L
import nfl as NF
from beds import PARAMS

prefix, out = sys.argv[1], sys.argv[2]
ring_step = float(sys.argv[sys.argv.index("--rings") + 1]) if "--rings" in sys.argv else 0.25
nodes, seg, meta = ix.load(prefix)
eye = meta["traits"]
(cx, cy), side = meta["field"]["centre"], meta["field"]["side"]
half = side / 2
to = float(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else half
model = NF.Model(eye, PARAMS["nfl"])
x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
role, bed = seg["role"].to_numpy(), seg["bed"].to_numpy()
names = meta.get("roles", [])
link_role = [i for i, n in enumerate(names) if "nerve fibre bed and the superficial" in n]
length = np.hypot(x[a] - x[b], y[a] - y[b])
mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
in_field = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
bed0 = (bed == 0) & (role != 0)
links = np.isin(role, link_role)
# the grid of the expectation
g = 0.01
gx, gy = np.meshgrid(np.arange(cx - half + g / 2, cx + half, g), np.arange(cy - half + g / 2, cy + half, g))
gx, gy = gx.ravel(), gy.ravel()
present, per_sheet, nfl = model.target(gx, gy)
expect = per_sheet.sum(axis=0)


def side_of(px, py):
    ang = np.degrees(np.arctan2(py, px))
    return np.where(np.abs(ang) <= 45, 0, np.where(np.abs(ang) >= 135, 1, np.where(ang > 0, 2, 3)))


SIDES = ("nasal", "temporal", "superior", "inferior")
r_piece, s_piece = np.hypot(mx, my), side_of(mx, my)
r_grid, s_grid = np.hypot(gx, gy), side_of(gx, gy)
res = dict(prefix=prefix, seed=meta["seed"], field=meta["field"], traits=dict(density=eye["density"], density_bed0=eye["density_bed"][0], nfl_scale=eye["nfl_scale"]),
           rings_mm=[], whole=dict(), by_side={k: [] for k in SIDES})
edges = np.arange(0.0, to + 1e-9, ring_step)
for lo, hi in zip(edges[:-1], edges[1:]):
    res["rings_mm"].append([round(float(lo), 3), round(float(hi), 3)])
    for k, name in enumerate(SIDES + ("all",)):
        pm = in_field & (r_piece >= lo) & (r_piece < hi) & ((s_piece == k) if k < 4 else True)
        gm = (r_grid >= lo) & (r_grid < hi) & ((s_grid == k) if k < 4 else True)
        area = gm.sum() * g * g
        row = dict(area_mm2=round(float(area), 4), bed_mm_per_mm2=float(length[pm & bed0].sum() / area) if area > 0 else None,
                   links_mm_per_mm2=float(length[pm & links].sum() / area) if area > 0 else None,
                   expected_by_rule_mm_per_mm2=float(expect[gm].mean()) if area > 0 else None, nfl_um_mean=float(nfl[gm].mean()) if area > 0 else None)
        (res["by_side"][name] if k < 4 else res.setdefault("all_sides", [])).append(row)


def region(pm, gm, label):
    area = gm.sum() * g * g
    if area <= 0:
        return
    res["whole"][label] = dict(area_mm2=round(float(area), 4), bed_mm_per_mm2=float(length[pm & bed0].sum() / area), links_mm_per_mm2=float(length[pm & links].sum() / area),
                               expected_by_rule_mm_per_mm2=float(expect[gm].mean()), nfl_um_mean=float(nfl[gm].mean()),
                               share_of_the_area_where_the_bed_is_present=float(present.any(axis=0)[gm].mean()))


region(in_field, np.ones(len(gx), bool), "field proper")
region(in_field & (r_piece >= 0.5) & (r_piece < 1.4), (r_grid >= 0.5) & (r_grid < 1.4), "ring 0.5 to 1.4 mm")
for k, name in enumerate(SIDES):
    region(in_field & (r_piece >= 0.5) & (r_piece < 1.4) & (s_piece == k), (r_grid >= 0.5) & (r_grid < 1.4) & (s_grid == k), f"ring 0.5 to 1.4 mm, {name}")
if cx - half <= 1.5 and cx + half >= 2.5 and cy - half <= -0.5 and cy + half >= 0.5:
    region((np.abs(mx - 2.0) <= 0.5) & (np.abs(my) <= 0.5), (np.abs(gx - 2.0) <= 0.5) & (np.abs(gy) <= 0.5), "window 1 x 1 mm at (2, 0)")
# the slab of the AngioVue and Triton cut
lay = np.load(prefix + "_layers.npz")
lx, ly = lay["x"], lay["y"]
ixx = np.clip(np.round((mx - lx[0]) / (lx[1] - lx[0])).astype(int), 0, len(lx) - 1)
iyy = np.clip(np.round((my - ly[0]) / (ly[1] - ly[0])).astype(int), 0, len(ly) - 1)
in_slab = mz < lay["z_ipl_inl"][iyy, ixx] - 0.009
below_nfl = mz > lay["z_nfl_gcl"][iyy, ixx]
ring = in_field & (r_piece >= 0.5) & (r_piece < 1.4)
ring_area = ((r_grid >= 0.5) & (r_grid < 1.4)).sum() * g * g
res["slab"] = dict(bed_in_the_superficial_slab_ring_mm_per_mm2=float(length[ring & bed0 & in_slab].sum() / ring_area) if ring_area > 0 else None,
                   links_in_the_superficial_slab_ring_mm_per_mm2=float(length[ring & links & in_slab].sum() / ring_area) if ring_area > 0 else None,
                   share_of_the_bed_below_the_nfl_gcl_border_field=float(length[in_field & bed0 & below_nfl].sum() / max(length[in_field & bed0].sum(), 1e-12)))
json.dump(res, open(out, "w"), indent=1)
w = res["whole"]
print(prefix.split("/")[-1], "| density", round(eye["density"] * eye["density_bed"][0], 3), "nfl_scale", round(eye["nfl_scale"], 3))
for k, v in w.items():
    print(f"  {k:34s} bed {v['bed_mm_per_mm2']:6.2f}  links {v['links_mm_per_mm2']:5.2f}  expected by rule {v['expected_by_rule_mm_per_mm2']:6.2f}  nfl {v['nfl_um_mean']:5.1f} um  present on {v['share_of_the_area_where_the_bed_is_present']:.2f}")
print("  rings:", " ".join(f"{r[0]:.2f}-{r[1]:.2f}: {v['bed_mm_per_mm2']:.1f}/{v['expected_by_rule_mm_per_mm2']:.1f}" for r, v in zip(res["rings_mm"], res["all_sides"])))
print("  slab:", {k: round(v, 3) for k, v in res["slab"].items()})
