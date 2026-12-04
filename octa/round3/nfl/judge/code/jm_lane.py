"""Does the nerve fibre bed pile up beside a drawn vessel, or leave a lane? (the judge of round 3's third stage)

    python jm_lane.py PREFIX OUT.json [--least-um 20]

Drawn vessels with a lumen of at least --least-um are taken as points on their axes (the two ends and the middle of every
piece). Every place of the field proper (a grid of 5 um) and every part of the bed (label 0, parts of at most 2 um)
gets its distance to the wall of the nearest such vessel (distance to the axis less the radius). The nearest vessel is
ALONG the fibres when its piece lies within 15 degrees of the fibre axis (specification 2.1) there, ACROSS when
farther than 60 degrees. Per class and per band of 10 um from the wall: length of the bed over the area of the band
(mm/mm2), and the same over the mean of the bands 80 to 150 um from the wall of the same class (1: neither a lane nor
a pile). Only places where the bed is asked for count: within 150 um of such a vessel and where the bed's own density
in the far bands is above 3 mm/mm2 for the class. Links (role 11) are given beside the bed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import jm_bed as B


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("prefix")
    parser.add_argument("out")
    parser.add_argument("--least-um", type=float, default=20.0)
    args = parser.parse_args()
    net = B.load(args.prefix)
    meta = net["meta"]
    centre, side = meta["field"]["centre"], float(meta["field"]["side"])
    disc = np.asarray(meta["anat"]["disc"], float)
    drawn = np.flatnonzero((net["role"] == 0) & (2e3 * net["radius"] >= args.least_um))
    xa, ya, xb, yb = net["x"][net["a"][drawn]], net["y"][net["a"][drawn]], net["x"][net["b"][drawn]], net["y"][net["b"][drawn]]
    length = np.maximum(np.hypot(xb - xa, yb - ya), 1e-12)
    ux, uy = B.fibre_axis(0.5 * (xa + xb), 0.5 * (ya + yb), disc)
    angle = np.degrees(np.arccos(np.clip(np.abs(((xb - xa) * ux + (yb - ya) * uy) / length), 0, 1)))
    cls = np.where(angle < 15.0, 0, np.where(angle > 60.0, 1, 2))  # along, across, between
    pts = np.vstack([np.column_stack([xa, ya]), np.column_stack([xb, yb]), np.column_stack([0.5 * (xa + xb), 0.5 * (ya + yb)])])
    owner = np.r_[np.arange(len(drawn)), np.arange(len(drawn)), np.arange(len(drawn))]
    tree = cKDTree(pts)
    radius = net["radius"][drawn]
    kind = net["kind"][drawn]
    half = side / 2
    g = np.arange(-half + 0.0025, half, 0.005)
    gx, gy = (v.ravel() for v in np.meshgrid(centre[0] + g, centre[1] + g))

    def to_wall(x, y):
        dist, idx = tree.query(np.column_stack([x, y]), distance_upper_bound=0.25)
        ok = np.isfinite(dist)
        o = owner[np.where(ok, idx, 0)]
        return np.where(ok, dist - radius[o], np.inf), cls[o], kind[o], 2e3 * radius[o]

    gw, gc, gk, gd = to_wall(gx, gy)
    edges = np.arange(-10.0, 151.0, 10.0) / 1e3
    out: dict = {"prefix": args.prefix, "least lumen of the drawn vessels taken (um)": args.least_um,
                 "drawn vessel taken, mm in the field proper: along the fibres / across / between": [float(length[(cls == c)].sum()) for c in (0, 1, 2)], "bands_um": [[int(1e3 * a), int(1e3 * b)] for a, b in zip(edges[:-1], edges[1:])]}
    for name, mask in (("bed", (net["bed"] == 0) & (net["role"] != 0)), ("links", net["role"] == B.LINK_ROLE)):
        px, py, pl, _ = B.cut(net, mask)
        inside = (np.abs(px - centre[0]) <= half) & (np.abs(py - centre[1]) <= half)
        px, py, pl = px[inside], py[inside], pl[inside]
        pw, pcl, pk, pd = to_wall(px, py) if len(px) else (np.zeros(0), np.zeros(0, int), np.zeros(0, int), np.zeros(0))
        out[name] = {}
        for label, c in (("along the fibres", 0), ("across the fibres", 1)):
            for vessel, k in (("arteries", 1), ("veins", 2), ("both", None)):
                gm = (gc == c) & ((gk == k) if k else True)
                pm = (pcl == c) & ((pk == k) if k else True)
                area = np.histogram(gw[gm], edges)[0] * 0.005 * 0.005
                mm = np.histogram(pw[pm], edges, weights=pl[pm])[0]
                dens = mm / np.maximum(area, 1e-12)
                far = float(mm[9:].sum() / max(area[9:].sum(), 1e-12))
                out[name][f"{label}, {vessel}"] = {"mm_per_mm2 by band": [round(float(v), 2) for v in dens], "far bands (80 to 150 um), mm_per_mm2": round(far, 2),
                                                   "over the far bands": [round(float(v / far), 3) if far > 0 else None for v in dens], "area of the bands mm2": [round(float(a), 4) for a in area]}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    for label in ("along the fibres, both", "across the fibres, both"):
        r = out["bed"][label]
        print(Path(args.prefix).name, label, "far", r["far bands (80 to 150 um), mm_per_mm2"], "ratio by band from -10 um:", r["over the far bands"][:9])


if __name__ == "__main__":
    main()
