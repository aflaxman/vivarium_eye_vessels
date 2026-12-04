"""Round 3, judge A: the third dimension of each bed (new in round 3; no definition of round 2 is changed).

    python r3third.py DESIGN NAME PREFIX OUT.json

Requirement B2 of round 3 lets capillaries of one bed cross in projection without a junction when they lie at
different depths inside the thickness that the layer model gives the bed, and asks that their lumens then do
not overlap in depth. Three things are measured, per bed (superficial, intermediate, deep), on vessels that
are not drawn:

1. Crossings en face of two vessels of one bed that share no node (the round 2 judge's definition and
   geometry: `r2wiring.crossings_without_junction`; the pairs are found by the same steps here so that every
   crossing can be kept, and the counts are checked against that function in `check_against_round2`): how many
   per mm2 of the field proper, and for each the gap between the two walls in depth (distance of the centres
   in depth less the two radii). Negative: the lumens run through each other ("at one depth", round 2's
   count). 0 to 2 um: the walls nearly touch. Given: counts per mm2 in the classes below 0, 0 to 2, 2 to 5,
   above 5 um; the least gap, its 1 % and 5 % points and median; the distance of the centres.
   Also given in three dimensions: the least distance in space between the two centre lines at a crossing
   less the two radii (a steep vessel can pass nearer than the difference of depths at the crossing point
   says), by the same classes.
2. Is the bed inside the thickness the layer model gives it? From the layer file of the network
   (PREFIX_layers.npz), by the limits of section 2.2 of the specification:
     intermediate: z_gcl_ipl + 0.6 ipl  to  z_ipl_inl + 0.45 inl
     deep:         z_inl_opl - 1 um     to  z_inl_opl + 1 um about its sheet (reported: distance from z_inl_opl)
     superficial:  z_nfl_gcl            to  z_gcl_ipl (the ganglion cell layer)
   Share of the capillary length whose centre lies outside, and whose lumen (centre +- radius) reaches
   outside, in the region where the foveal slope no longer acts (1.5 mm and more from the foveal centre:
   F(r) = 1 in 2.2) and, apart, in the parafoveal ring 0.5 to 1.4 mm (where the specification lets the beds
   converge, so the limits are not binding there). For the intermediate bed also the share of its length on
   the far side of two slab borders of the specification's table for target K1 (Optovue: superficial slab down
   to z_ipl_inl - 9 um; Topcon: superficial slab down to z_ipl_inl + 15.6 um).
3. How the bed fills its thickness: the SD of depth about the local sheet (depth less the mean depth of the
   bed's capillaries within 60 um), the share of the length in pieces steeper than 20 and than 45 degrees,
   the mean inclination (length-weighted, as round 2's r2deep).

The judge's own code. Regions: the field proper; the nasal window of 1 x 1 mm at (2, 0) where the field
holds it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree

import netlib as nl

BED_NAMES = {1: "superficial", 2: "intermediate", 3: "deep"}
CLASSES = ((-np.inf, 0.0, "lumens overlap (gap below 0)"), (0.0, 2.0, "walls 0 to 2 um apart"), (2.0, 5.0, "2 to 5 um"), (5.0, np.inf, "more than 5 um"))


def crossings(net: nl.Net, piece: float = 0.012) -> dict[str, np.ndarray]:
    """Every pair of segments with no node in common that cross en face (round 2's steps, all pairs kept)."""
    cx, cy = net.centre
    half = net.side / 2
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = (np.abs(mx - cx) <= half + 0.05) & (np.abs(my - cy) <= half + 0.05)
    seg = np.flatnonzero(near & (net.length2 > 1e-7))
    count = np.maximum(1, np.ceil(net.length2[seg] / piece).astype(int))
    owner = np.repeat(seg, count)
    k = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
    t0, t1 = k / np.repeat(count, count), (k + 1) / np.repeat(count, count)
    xa, ya, za = net.x[net.a[owner]], net.y[net.a[owner]], net.depth[net.a[owner]]
    dx, dy, dz = net.x[net.b[owner]] - xa, net.y[net.b[owner]] - ya, net.depth[net.b[owner]] - za
    p0 = np.column_stack([xa + t0 * dx, ya + t0 * dy, za + t0 * dz])
    p1 = np.column_stack([xa + t1 * dx, ya + t1 * dy, za + t1 * dz])
    mid = (p0[:, :2] + p1[:, :2]) / 2
    pairs = cKDTree(mid).query_pairs(piece * 1.0001, output_type="ndarray")
    i, j = pairs[:, 0], pairs[:, 1]
    si, sj = owner[i], owner[j]
    share = (net.a[si] == net.a[sj]) | (net.a[si] == net.b[sj]) | (net.b[si] == net.a[sj]) | (net.b[si] == net.b[sj]) | (si == sj)
    i, j, si, sj = i[~share], j[~share], si[~share], sj[~share]
    rx, ry = p1[i, 0] - p0[i, 0], p1[i, 1] - p0[i, 1]
    sx, sy = p1[j, 0] - p0[j, 0], p1[j, 1] - p0[j, 1]
    den = rx * sy - ry * sx
    qx, qy = p0[j, 0] - p0[i, 0], p0[j, 1] - p0[i, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (qx * sy - qy * sx) / den
        u = (qx * ry - qy * rx) / den
    hit = (den != 0) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)
    i, j, si, sj, t, u = i[hit], j[hit], si[hit], sj[hit], t[hit], u[hit]
    px, py = p0[i, 0] + t * (p1[i, 0] - p0[i, 0]), p0[i, 1] + t * (p1[i, 1] - p0[i, 1])
    zi = p0[i, 2] + t * (p1[i, 2] - p0[i, 2])
    zj = p0[j, 2] + u * (p1[j, 2] - p0[j, 2])
    inside = (np.abs(px - cx) <= half) & (np.abs(py - cy) <= half)
    si, sj, zi, zj, px, py = si[inside], sj[inside], zi[inside], zj[inside], px[inside], py[inside]
    gap = np.abs(zi - zj) - net.radius[si] - net.radius[sj]
    # in space: least distance between the two whole segments (not the sub-pieces), less the radii
    d3 = segment_distance(
        np.column_stack([net.x[net.a[si]], net.y[net.a[si]], net.depth[net.a[si]]]), np.column_stack([net.x[net.b[si]], net.y[net.b[si]], net.depth[net.b[si]]]),
        np.column_stack([net.x[net.a[sj]], net.y[net.a[sj]], net.depth[net.a[sj]]]), np.column_stack([net.x[net.b[sj]], net.y[net.b[sj]], net.depth[net.b[sj]]]),
    )
    return dict(si=si, sj=sj, x=px, y=py, zi=zi, zj=zj, gap=gap, gap3=d3 - net.radius[si] - net.radius[sj])


def segment_distance(p1: np.ndarray, q1: np.ndarray, p2: np.ndarray, q2: np.ndarray) -> np.ndarray:
    """Least distance between segments p1-q1 and p2-q2 in space (rows)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
    c, b = (d1 * r).sum(1), (d1 * d2).sum(1)
    den = a * e - b * b
    with np.errstate(divide="ignore", invalid="ignore"):
        s = np.where(den > 1e-18, np.clip((b * f - c * e) / den, 0.0, 1.0), 0.0)
        t = np.where(e > 1e-18, (b * s + f) / e, 0.0)
        s = np.where(t < 0, np.clip(-c / np.maximum(a, 1e-18), 0, 1), np.where(t > 1, np.clip((b - c) / np.maximum(a, 1e-18), 0, 1), s))
        t = np.clip(t, 0.0, 1.0)
    return np.linalg.norm((p1 + d1 * s[:, None]) - (p2 + d2 * t[:, None]), axis=1)


def _classes(gap_um: np.ndarray, area: float) -> dict:
    out = {name: {"count": int(((gap_um >= lo) & (gap_um < hi)).sum()), "per_mm2": float(((gap_um >= lo) & (gap_um < hi)).sum() / area)} for lo, hi, name in CLASSES}
    return out


def _quant(v: np.ndarray) -> dict | None:
    if len(v) == 0:
        return None
    q = np.quantile(v, [0.0, 0.01, 0.05, 0.5])
    return {"least": float(q[0]), "1 %": float(q[1]), "5 %": float(q[2]), "median": float(q[3])}


def part_crossings(net: nl.Net, c: dict[str, np.ndarray], region: tuple[float, float, float, float] | None = None) -> dict:
    cx, cy = net.centre
    half = net.side / 2
    if region is None:
        inside = np.ones(len(c["x"]), bool)
        area = net.side**2
    else:
        inside = (c["x"] >= region[0]) & (c["x"] <= region[2]) & (c["y"] >= region[1]) & (c["y"] <= region[3])
        area = (region[2] - region[0]) * (region[3] - region[1])
    si, sj = c["si"], c["sj"]
    drawn = net.tree[si] | net.tree[sj]
    out: dict = {"area_mm2": float(area)}
    for b, name in BED_NAMES.items():
        m = inside & ~drawn & (net.bed[si] == b) & (net.bed[sj] == b)
        gap = 1000 * c["gap"][m]
        gap3 = 1000 * c["gap3"][m]
        dz = 1000 * np.abs(c["zi"] - c["zj"])[m]
        out[name] = {
            "cross_en_face": int(m.sum()),
            "cross_en_face_per_mm2": float(m.sum() / area),
            "at_one_depth (round 2's count: gap below 0)": int((gap < 0).sum()),
            "at_different_depths_per_mm2 (gap 0 or more)": float((gap >= 0).sum() / area),
            "by_gap_between_the_walls_in_depth": _classes(gap, area),
            "gap_between_the_walls_in_depth_um": _quant(gap),
            "by_gap_in_space (least distance of the two pieces less the radii)": _classes(gap3, area),
            "gap_in_space_um": _quant(gap3),
            "distance_of_the_centres_in_depth_um": _quant(dz) | {"mean": float(dz.mean())} if len(dz) else None,
            "sum_of_the_two_radii_um_median_and_most": [float(np.median(1000 * (net.radius[si[m]] + net.radius[sj[m]]))), float((1000 * (net.radius[si[m]] + net.radius[sj[m]])).max())] if m.any() else None,
        }
        worst = np.flatnonzero(m)[np.argsort(c["gap3"][m])[:6]]
        out[name]["nearest_in_space_examples (x, y mm; gap in depth um; gap in space um)"] = [[round(float(c["x"][q]), 4), round(float(c["y"][q]), 4), round(float(1000 * c["gap"][q]), 2), round(float(1000 * c["gap3"][q]), 2)] for q in worst]
    return out


def part_between_beds(net: nl.Net, c: dict[str, np.ndarray]) -> dict:
    """Crossings without a junction of two vessels that are not drawn and carry DIFFERENT labels (two beds, or a
    bed and a vessel between beds) whose lumens overlap: in depth at the crossing point (round 2's rule) and
    in space. Where they lie: by distance from the foveal centre. Field proper."""
    si, sj = c["si"], c["sj"]
    drawn = net.tree[si] | net.tree[sj]
    bi, bj = net.bed[si], net.bed[sj]
    lo, hi = np.minimum(bi, bj), np.maximum(bi, bj)
    r = np.hypot(c["x"], c["y"])
    edges = [0.0, 0.5, 0.75, 1.0, 1.5, 10.0]
    names = {1: "superficial", 2: "intermediate", 3: "deep", 4: "vessel between beds"}
    out: dict = {"rings_mm_from_the_foveal_centre": edges}
    for a in (1, 2, 3):
        for b in (2, 3, 4):
            if b <= a:
                continue
            m = ~drawn & (lo == a) & (hi == b)
            if not m.any():
                continue
            overlap = m & (c["gap"] < 0)
            overlap3 = m & (c["gap3"] < 0)
            out[f"{names[a]} x {names[b]}"] = {
                "cross_en_face": int(m.sum()),
                "lumens_overlap_in_depth (round 2's rule)": int(overlap.sum()),
                "lumens_overlap_in_space": int(overlap3.sum()),
                "of_those_in_depth_by_ring": np.histogram(r[overlap], bins=edges)[0].tolist(),
                "examples (x, y mm, gap in depth um)": [[round(float(c["x"][q]), 4), round(float(c["y"][q]), 4), round(float(1000 * c["gap"][q]), 2)] for q in np.flatnonzero(overlap)[:6]],
            }
    return out


class Layers:
    def __init__(self, prefix: Path):
        z = np.load(f"{prefix}_layers.npz")
        self.names = [k for k in z.files if k.startswith("z_")]
        # the file holds z[name][iy, ix] or [ix, iy]: found from the description of the kit (rows are y)
        self.x, self.y = z["x"].astype(float), z["y"].astype(float)
        self.f = {k: RegularGridInterpolator((self.y, self.x), z[k].astype(float), bounds_error=False, fill_value=None) for k in self.names}

    def at(self, name: str, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return self.f[name](np.column_stack([y, x]))


def part_thickness(net: nl.Net, layers: Layers) -> dict:
    p = nl.pieces(net, ~net.tree & (net.diameter_um < nl.CAPILLARY_BELOW_UM) & np.isin(net.bed, (1, 2, 3)), step=0.004)
    seg = p.seg
    r = np.hypot(p.x, p.y)
    cx, cy = net.centre
    half = net.side / 2
    field = (np.abs(p.x - cx) <= half) & (np.abs(p.y - cy) <= half)
    z = p.depth
    rad = net.radius[seg]
    surf = {k: layers.at(k, p.x, p.y) for k in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl")}
    ipl = surf["z_ipl_inl"] - surf["z_gcl_ipl"]
    inl = surf["z_inl_opl"] - surf["z_ipl_inl"]
    limits = {
        1: (surf["z_nfl_gcl"], surf["z_gcl_ipl"]),
        2: (surf["z_gcl_ipl"] + 0.6 * ipl, surf["z_ipl_inl"] + 0.45 * inl),
        3: (surf["z_ipl_inl"] + 0.45 * inl, surf["z_opl_onl"]),
    }
    regions = {"1.5 mm and more from the foveal centre (the slope no longer acts)": field & (r >= 1.5), "parafoveal ring 0.5 to 1.4 mm": field & (r >= 0.5) & (r < 1.4)}
    if net.centre[0] + half >= 2.5 - 1e-9 and abs(net.centre[1]) < 1e-9:
        regions["window of 1 x 1 mm at (2, 0)"] = (np.abs(p.x - 2.0) <= 0.5) & (np.abs(p.y) <= 0.5)
    out: dict = {"limits": {"superficial": "z_nfl_gcl to z_gcl_ipl (the ganglion cell layer)", "intermediate": "z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl (specification 2.2)", "deep": "z_ipl_inl + 0.45 inl to z_opl_onl (below the intermediate bed's lower limit, above the outer nuclear layer)"}}
    for rname, rmask in regions.items():
        out[rname] = {}
        for b, name in BED_NAMES.items():
            m = rmask & (net.bed[seg] == b)
            if not m.any():
                continue
            w = p.len3[m]
            lo, hi = limits[b][0][m], limits[b][1][m]
            zc, rr = z[m], rad[m]
            centre_out = (zc < lo) | (zc > hi)
            lumen_out = (zc - rr < lo) | (zc + rr > hi)
            above, below = np.maximum(lo - (zc - rr), 0.0), np.maximum((zc + rr) - hi, 0.0)
            rel = zc - surf["z_ipl_inl"][m] if b == 2 else (zc - surf["z_inl_opl"][m] if b == 3 else zc - surf["z_nfl_gcl"][m])
            order = np.argsort(rel)
            cw = np.cumsum(w[order]) / w.sum()
            q = [float(1000 * rel[order][np.searchsorted(cw, v)]) for v in (0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99)]
            out[rname][name] = {
                "capillary_length_mm": float(w.sum()),
                "thickness_allowed_um_mean": float(1000 * np.average(hi - lo, weights=w)),
                "share_of_length_with_the_centre_outside": float(w[centre_out].sum() / w.sum()),
                "share_of_length_with_the_lumen_reaching_outside": float(w[lumen_out].sum() / w.sum()),
                "farthest_a_lumen_reaches_outside_um (above, below)": [float(1000 * above.max()), float(1000 * below.max())],
                "depth_relative_to (z_ipl_inl for the intermediate, z_inl_opl for the deep, z_nfl_gcl for the superficial bed) um: 1, 5, 25, 50, 75, 95, 99 % of length": q,
            }
            if b == 2:  # the slab borders of the specification's table for K1, about z_ipl_inl
                out[rname][name]["share_of_length_above_z_ipl_inl_less_9um (Optovue: in the superficial slab)"] = float(w[rel < -0.009].sum() / w.sum())
                out[rname][name]["share_of_length_below_z_ipl_inl_plus_15.6um (Topcon: in the deep slab)"] = float(w[rel > 0.0156].sum() / w.sum())
    return out


def part_fill(net: nl.Net) -> dict:
    out: dict = {}
    r_mid = np.hypot((net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2)
    cx, cy = net.centre
    half = net.side / 2
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    field = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    regions = {"parafoveal ring 0.5 to 1.4 mm": field & (r_mid >= 0.5) & (r_mid < 1.4)}
    if net.centre[0] + half >= 2.5 - 1e-9 and abs(net.centre[1]) < 1e-9:
        regions["window of 1 x 1 mm at (2, 0)"] = (np.abs(mx - 2.0) <= 0.5) & (np.abs(my) <= 0.5)
    zmid = (net.depth[net.a] + net.depth[net.b]) / 2
    for rname, rmask in regions.items():
        out[rname] = {}
        for b, name in BED_NAMES.items():
            cap = rmask & ~net.tree & (net.bed == b) & (net.diameter_um < 10)
            if not cap.any():
                continue
            w = net.length3[cap]
            dz = np.abs(net.depth[net.a] - net.depth[net.b])[cap]
            incl = np.degrees(np.arctan2(dz, np.maximum(net.length2[cap], 1e-9)))
            # depth about the local sheet: less the length-weighted mean depth of the bed's capillaries within 60 um
            pts = np.column_stack([mx[cap], my[cap]])
            tree = cKDTree(pts)
            near = tree.query_ball_point(pts, 0.06)
            zc = zmid[cap]
            local = np.array([np.average(zc[n_], weights=w[n_]) for n_ in near])
            dev = 1000 * (zc - local)
            out[rname][name] = {
                "inclination_deg_mean (length-weighted, round 2's number)": float(np.average(incl, weights=w)),
                "share_of_length_steeper_than_20deg": float(w[incl > 20].sum() / w.sum()),
                "share_of_length_steeper_than_45deg": float(w[incl > 45].sum() / w.sum()),
                "sd_of_depth_about_the_local_sheet_um (within 60 um)": float(np.sqrt(np.average(dev**2, weights=w))),
                "range_of_depth_about_the_local_sheet_um (5 % to 95 % of length)": [float(np.quantile(dev, 0.05)), float(np.quantile(dev, 0.95))],
            }
    return out


def check_against_round2(net: nl.Net, c: dict[str, np.ndarray]) -> dict:
    """The counts of this module against the round 2 function on the same network."""
    import r2wiring

    r2 = r2wiring.crossings_without_junction(net)
    si, sj = c["si"], c["sj"]
    drawn = net.tree[si] | net.tree[sj]
    same = ~drawn & (net.bed[si] == net.bed[sj]) & (net.bed[si] <= 3)
    mine = int((same & (c["gap"] < 0)).sum())
    return {"round2_same_bed_at_one_depth": int(r2["same_bed_at_one_depth"]), "this_module": mine, "agree": bool(mine == int(r2["same_bed_at_one_depth"])),
            "round2_same_bed_cross_en_face_per_mm2": float(r2["same_bed_cross_en_face_per_mm2"]), "this_module_per_mm2": float(same.sum() / net.side**2)}


def main() -> None:
    design, name, prefix, out_path = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    net = nl.load(design, name, prefix)
    c = crossings(net)
    result: dict = {"design": design, "name": name, "field": net.meta["field"]}
    result["check_against_round2"] = check_against_round2(net, c)
    result["crossings_in_the_field_proper"] = part_crossings(net, c)
    result["crossings_of_vessels_with_different_labels"] = part_between_beds(net, c)
    half = net.side / 2
    if net.centre[0] + half >= 2.5 - 1e-9 and abs(net.centre[1]) < 1e-9:
        result["crossings_in_the_window_at_2mm_nasal"] = part_crossings(net, c, (1.5, -0.5, 2.5, 0.5))
    if Path(f"{prefix}_layers.npz").exists():
        result["inside_the_thickness_of_the_layer_model"] = part_thickness(net, Layers(prefix))
    result["how_the_bed_fills_its_thickness"] = part_fill(net)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["check_against_round2"]))
    for b in BED_NAMES.values():
        r = result["crossings_in_the_field_proper"][b]
        print(b, "en face per mm2", round(r["cross_en_face_per_mm2"], 2), "at one depth", r["at_one_depth (round 2's count: gap below 0)"], "gap um", r["gap_between_the_walls_in_depth_um"], "in space", r["gap_in_space_um"])


if __name__ == "__main__":
    main()
