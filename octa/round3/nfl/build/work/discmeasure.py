"""The bed of the nerve fibre layer about the nerve head, from the files of a field about the disc (mine, the builder's).

    discmeasure.py PREFIX OUT.json

- length per area of the bed (label 0, not drawn; its ties and links apart) in rings by the distance from the disc
  margin (on the head from 0.55 to 1.0 disc radii; 0 to 0.25, 0.25 to 0.75, 0.75 to 1.25 mm beyond the margin, as far as
  the field holds the whole ring) and by side (nasal = away from the fovea, temporal, superior, inferior), beside the
  mean of the target of rule 2.2 over the same area (layer model of the eye, grid of 10 um);
- the spacing of the capillaries on circles 0.25, 0.5, 0.75 and 1.0 mm beyond the disc margin, in six sectors of 60
  degrees: arc length over the number of pieces of the bed that cross the circle (Yu 2015: a line across the direction
  of the capillaries on the projection of the whole layer, length over number crossed: 30 to 42 um within 1 mm);
- what the record of the build says of the nerve head: places, ties, what the removal took there."""
import json
import sys

import numpy as np

import interchange as ix
import nfl as NF
from beds import PARAMS

prefix, out = sys.argv[1], sys.argv[2]
nodes, seg, meta = ix.load(prefix)
eye = meta["traits"]
(cx, cy), side = meta["field"]["centre"], meta["field"]["side"]
half = side / 2
disc, radius = np.asarray(eye["disc"], float), float(eye["disc_radius"])
model = NF.Model(eye, PARAMS["nfl"])
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
role, bed = seg["role"].to_numpy(), seg["bed"].to_numpy()
names = meta.get("roles", [])
link_role = [i for i, n in enumerate(names) if "nerve fibre bed and the superficial" in n]
length = np.hypot(x[a] - x[b], y[a] - y[b])
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
bed0 = (bed == 0) & (role != 0)
links = np.isin(role, link_role)
drawn = role == 0
g = 0.01
gx, gy = np.meshgrid(np.arange(cx - half + g / 2, cx + half, g), np.arange(cy - half + g / 2, cy + half, g))
gx, gy = gx.ravel(), gy.ravel()
present, per_sheet, nfl = model.target(gx, gy)
expect = per_sheet.sum(axis=0)
sheets_present = present.sum(axis=0)


def side_of(px, py):
    ang = np.degrees(np.arctan2(py - disc[1], px - disc[0]))
    return np.where(np.abs(ang) <= 45, 0, np.where(np.abs(ang) >= 135, 1, np.where(ang > 0, 2, 3)))


SIDES = ("nasal", "temporal", "superior", "inferior")
rp, sp = np.hypot(mx - disc[0], my - disc[1]), side_of(mx, my)
rg, sg = np.hypot(gx - disc[0], gy - disc[1]), side_of(gx, gy)
reach = half - float(np.hypot(disc[0] - cx, disc[1] - cy))  # the largest circle about the disc centre that the field holds
res: dict = dict(prefix=prefix, seed=meta["seed"], field=meta["field"], disc=[float(disc[0]), float(disc[1])], disc_radius_mm=radius,
                 largest_whole_circle_about_the_disc_centre_mm=reach, rings=[])
rings = [("on the nerve head, 0.55 to 1.0 disc radii", 0.55 * radius, radius)] + [
    (f"{lo:.2f} to {hi:.2f} mm beyond the disc margin", radius + lo, radius + hi) for lo, hi in ((0.0, 0.25), (0.25, 0.75), (0.75, 1.25)) if radius + hi <= reach + 1e-9]
for name, lo, hi in rings:
    row: dict = dict(ring=name)
    for k, sname in enumerate(SIDES + ("all sides",)):
        pm = (rp >= lo) & (rp < hi) & ((sp == k) if k < 4 else True)
        gm = (rg >= lo) & (rg < hi) & ((sg == k) if k < 4 else True)
        area = gm.sum() * g * g
        row[sname] = dict(area_mm2=float(area), bed_mm_per_mm2=float(length[pm & bed0].sum() / area), links_mm_per_mm2=float(length[pm & links].sum() / area),
                          drawn_vessels_mm_per_mm2=float(length[pm & drawn].sum() / area), expected_by_rule_2_2_mm_per_mm2=float(expect[gm].mean()),
                          nfl_um_mean=float(nfl[gm].mean()), sheets_present_mean=float(sheets_present[gm].mean()))
    res["rings"].append(row)
# spacing on circles
res["spacing_on_circles"] = []
ra, rb = np.hypot(x[a] - disc[0], y[a] - disc[1]), np.hypot(x[b] - disc[0], y[b] - disc[1])
ang = np.degrees(np.arctan2(my - disc[1], mx - disc[0])) % 360.0
for d in (0.25, 0.5, 0.75, 1.0):
    big = radius + d
    if big > reach:
        continue
    crosses = bed0 & ((ra - big) * (rb - big) < 0)
    row = dict(mm_beyond_the_disc_margin=d, circle_radius_mm=big, crossed=int(crosses.sum()), spacing_um_all_round=float(1e3 * 2 * np.pi * big / max(crosses.sum(), 1)), sectors_of_60_deg={})
    for k in range(6):
        n = int((crosses & (ang >= 60 * k) & (ang < 60 * (k + 1))).sum())
        row["sectors_of_60_deg"][f"{60 * k}-{60 * (k + 1)}"] = dict(crossed=n, spacing_um=float(1e3 * (np.pi / 3) * big / n) if n else None)
    res["spacing_on_circles"].append(row)
record = meta.get("growth", {}).get("nfl", {})
res["record_of_the_build"] = dict(nerve_head=record.get("nerve_head"), removal_on_the_nerve_head=record.get("removal", {}).get("on_the_nerve_head"),
                                  share_of_the_bed_taken_out_in_what_is_saved=record.get("removal", {}).get("share_of_the_bed_taken_out_in_what_is_saved"),
                                  left_standing=record.get("removal", {}).get("left_standing_on_no_way_in_what_is_saved"),
                                  tips_left_bare_by_the_other_beds=meta.get("growth", {}).get("wiring", {}).get("tips_left_bare"))
json.dump(res, open(out, "w"), indent=1, default=str)
print(prefix.split("/")[-1], "disc radius", round(radius, 3), "whole circle to", round(reach, 2))
for row in res["rings"]:
    print(f"  {row['ring']:42s}", " ".join(f"{s[:3]} {row[s]['bed_mm_per_mm2']:5.1f}/{row[s]['expected_by_rule_2_2_mm_per_mm2']:5.1f}" for s in SIDES + ("all sides",)), "| nfl", round(row["all sides"]["nfl_um_mean"]), "um")
for row in res["spacing_on_circles"]:
    print(f"  circle {row['mm_beyond_the_disc_margin']:.2f} mm beyond the margin: crossed {row['crossed']}, spacing {row['spacing_um_all_round']:.1f} um; by sector",
          [None if v["spacing_um"] is None else round(v["spacing_um"], 1) for v in row["sectors_of_60_deg"].values()])
print("  record:", json.dumps(res["record_of_the_build"], default=str)[:900])
