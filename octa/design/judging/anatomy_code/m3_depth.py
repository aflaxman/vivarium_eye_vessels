"""Measurement 3. Depth of the beds, their separations against eccentricity, where the
intermediate bed ends, and the bed of the nerve fibre layer against the layer's thickness.

Targets (depth_flow_verified.md rows 8 to 13, 15, 16; plexuses_verified.md rows 3, 4, 12, 17, 47):
flow peaks 67, 115, 157 um below the ILM at 1 mm temporal (10 eyes, 6 um bins; absolute depths
carry 10 to 20 um of error); separations superficial to intermediate 48 um at 1 mm and 36 at
7 mm, intermediate to deep 42 at 1 mm, 30, 24, 18 at 6, 7, 8 mm, superficial to deep about 100
(or 90) at 1 mm, 70 at 5 mm, about 50 at 8 to 11 mm, all on the temporal meridian. Intermediate
slab below 5 % at 5.6 mm temporal and 6.5 mm superior, below 2 % from 7.9 and 8.5 mm; its
plateau is 19.0 % at 2 mm, so these are 26 % and 10 % of the plateau (my arithmetic). Nerve
fibre layer bed: none where the layer is thinner than 17.9 um; spacing across the fibres 30 to
42 um within 1 mm of the disc edge, by -0.065 um per um of layer thickness.

On the graph: the depth of a bed in a patch is the length-weighted mean depth of its
capillaries (by calibre) in a patch of 0.3 mm (0.4 mm beyond 4 mm).

Two further readings of the same patch, added because labels and wide vessels can mislead:
- away from wide vessels: only capillaries farther than 0.1 mm (in projection) from every drawn
  vessel of 30 um or more. The design 'growth' lowers every bed under a wide vessel by what the
  vessel takes (node column `lowered`); for it the depth less that lowering is given as well.
- without labels, as Lavia 2020 found the beds: the profile along depth of all vessels that are
  not drawn (length times lumen, 1 um bins), blurred to the axial resolution of the instrument
  (6.3 um full width at half maximum); its maxima, those nearer than 9 um counted as one.
"""

from __future__ import annotations

import json
import sys

import numpy as np

import design_layers
import netlib as nl
from paths import DESIGNS, WORK

LAVIA_TEMPORAL = {"superficial": {1: 33.0, 2: 32.7, 4: 25.5, 8: 15.9, 10: 11.7}, "intermediate": {1: 17.2, 2: 19.0, 4: 12.0, 8: 1.9, 10: 0.4}, "deep": {1: 18.7, 2: 18.4, 4: 17.7, 8: 15.2, 10: 11.8}}


def profile_peaks(depth_mm: np.ndarray, weight: np.ndarray, fwhm_um: float = 6.3, least_apart_um: float = 9.0, floor: float = 0.05) -> list[dict]:
    """Maxima of the blurred profile along depth; a maximum nearer than `least_apart_um` to a higher one is dropped."""
    from scipy.ndimage import gaussian_filter1d

    if len(depth_mm) == 0 or weight.sum() <= 0:
        return []
    h, _ = np.histogram(1000 * depth_mm, bins=np.arange(0.0, 351.0, 1.0), weights=weight)
    smooth = gaussian_filter1d(h, fwhm_um / 2.355, mode="constant")
    idx = np.flatnonzero((smooth[1:-1] > smooth[:-2]) & (smooth[1:-1] >= smooth[2:])) + 1
    idx = idx[smooth[idx] > floor * smooth.max()]
    kept: list[int] = []
    for i in idx[np.argsort(-smooth[idx])]:
        if all(abs(int(i) - k) >= least_apart_um for k in kept):
            kept.append(int(i))
    return [{"depth_um": float(i + 0.5), "height_over_highest": float(smooth[i] / smooth.max())} for i in sorted(kept)]


def patch_depths(net: nl.Net, p: nl.Pieces, centre: tuple[float, float], side: float, bounds=None) -> dict:
    inside = nl.in_box(p.x, p.y, centre, side)
    seg = p.seg[inside]
    cap, bed = net.capillary[seg], net.bed[seg]
    depth, w = p.depth[inside], p.len3[inside]
    out: dict = {"centre": list(centre), "side_mm": side}
    # away from wide vessels, and less the lowering that a design declares
    from scipy.spatial import cKDTree

    around = nl.in_box(p.x, p.y, centre, side + 0.3) & net.tree[p.seg] & (net.diameter_um[p.seg] >= 30.0)
    if around.any():
        far = cKDTree(np.column_stack([p.x[around], p.y[around]])).query(np.column_stack([p.x[inside], p.y[inside]]))[0] > 0.1
    else:
        far = np.ones(int(inside.sum()), bool)
    lowered_nodes = net.extra.get("node_lowered")
    lowering = None if lowered_nodes is None else (lowered_nodes[net.a[seg]] + lowered_nodes[net.b[seg]]) / 2
    not_drawn = ~net.tree[seg]
    out["widest_drawn_vessel_within_0.15mm_um"] = float(net.diameter_um[p.seg][nl.in_box(p.x, p.y, centre, side + 0.3) & net.tree[p.seg]].max(initial=0.0))
    out["share_of_patch_capillary_length_away_from_wide_vessels"] = float(w[cap & far].sum() / max(w[cap].sum(), 1e-12))
    away: dict = {}
    less: dict = {}
    for b in (0, 1, 2, 3):
        pick = cap & (bed == b) & far
        if pick.sum() > 20:
            s = nl.weighted_stats(depth[pick], w[pick])
            away[nl.BEDS[b]] = {"depth_um": 1000 * s["mean"], "sd_um": 1000 * s["sd"]}
        pick = cap & (bed == b)
        if lowering is not None and pick.sum() > 20:
            s = nl.weighted_stats(depth[pick] - lowering[pick], w[pick])
            less[nl.BEDS[b]] = {"depth_um": 1000 * s["mean"], "sd_um": 1000 * s["sd"], "mean_lowering_um": float(1000 * np.average(lowering[pick], weights=w[pick]))}

    def separations(table: dict) -> dict:
        get = lambda name: table.get(name, {}).get("depth_um")  # noqa: E731
        s_, i_, d_ = get("superficial"), get("intermediate"), get("deep")
        return {
            "superficial_to_intermediate": i_ - s_ if s_ is not None and i_ is not None else None,
            "intermediate_to_deep": d_ - i_ if i_ is not None and d_ is not None else None,
            "superficial_to_deep": d_ - s_ if s_ is not None and d_ is not None else None,
        }

    out["away_from_wide_vessels"] = away | {"separation_um": separations(away)}
    if lowering is not None:
        out["less_the_declared_lowering"] = less | {"separation_um": separations(less)}
    weight = w * net.diameter_um[seg]
    out["profile_peaks_without_labels"] = profile_peaks(depth[not_drawn], weight[not_drawn])
    out["profile_peaks_without_labels_away_from_wide_vessels"] = profile_peaks(depth[not_drawn & far], weight[not_drawn & far])
    means = {}
    for b in (0, 1, 2, 3):
        pick = cap & (bed == b)
        length = float(p.len2[inside][pick].sum() / side**2)
        row = {"capillary_mm_per_mm2": length}
        if pick.sum() > 20 and length > 0.5:
            s = nl.weighted_stats(depth[pick], w[pick])
            row |= {"depth_um": 1000 * s["mean"], "sd_um": 1000 * s["sd"], "p5_um": 1000 * s["p5"], "p95_um": 1000 * s["p95"]}
            means[b] = 1000 * s["mean"]
        out[nl.BEDS[b]] = row
    out["separation_um"] = {
        "superficial_to_intermediate": means[2] - means[1] if 1 in means and 2 in means else None,
        "intermediate_to_deep": means[3] - means[2] if 2 in means and 3 in means else None,
        "superficial_to_deep": means[3] - means[1] if 1 in means and 3 in means else None,
    }
    if bounds is not None:
        b = bounds(np.array([centre[0]]), np.array([centre[1]]))
        out["design_boundaries_um"] = {k: float(1000 * v[0]) for k, v in b.items()}
        nfl, gcl, ipl, inl = (out["design_boundaries_um"][k] for k in ("nfl", "gcl", "ipl", "inl"))
        if 1 in means and gcl > nfl:
            out["superficial_share_of_gcl_below_its_inner_border"] = (means[1] - nfl) / (gcl - nfl)
        if 2 in means:
            out["intermediate_um_below_ipl_inl_border"] = means[2] - ipl
        if 3 in means:
            out["deep_um_below_inl_opl_border"] = means[3] - inl
    return out


def depth_part(design: str) -> dict:
    out: dict = {}
    for name in ("fovea3_2001", "fovea3_57"):
        net = nl.load(design, name)
        p = nl.pieces(net)
        bounds = design_layers.boundaries(design, name)
        out[name] = {"1mm_temporal": patch_depths(net, p, (-1.0, 0.0), 0.3, bounds)}
        for label, centre in {"1mm_nasal": (1.0, 0.0), "1mm_superior": (0.0, 1.0), "1mm_inferior": (0.0, -1.0)}.items():
            out[name][label] = patch_depths(net, p, centre, 0.3, bounds)
        # large vessels at 1 mm: depth of the drawn vessels by calibre in the annulus 0.8 to 1.2 mm
        r = np.hypot(p.x, p.y)
        ring = (r > 0.8) & (r < 1.2) & net.tree[p.seg]
        rows = {}
        for kind, kname in ((1, "arteries"), (2, "veins")):
            for lo, hi in ((0, 15), (15, 30), (30, 100)):
                pick = ring & (net.kind[p.seg] == kind) & (net.diameter_um[p.seg] >= lo) & (net.diameter_um[p.seg] < hi)
                if pick.sum() > 5:
                    s = nl.weighted_stats(p.depth[pick], p.len3[pick])
                    rows[f"{kname}_{lo}-{hi}um"] = {"centre_depth_um": 1000 * s["mean"], "sd_um": 1000 * s["sd"], "shallowest_um": float(1000 * p.depth[pick].min()), "deepest_um": float(1000 * p.depth[pick].max())}
        out[name]["drawn_vessels_0.8_to_1.2mm"] = rows
        # vessels above the inner limiting membrane or with the wall above it
        top = p.depth - net.radius[p.seg]
        out[name]["lumen_reaches_above_the_ilm_mm"] = float(p.len3[top < 0].sum())
        out[name]["least_cover_um"] = float(1000 * top.min())
    net = nl.load(design, "fovea6_2001")
    p = nl.pieces(net)
    bounds = design_layers.boundaries(design, "fovea6_2001")
    out["fovea6_2001_temporal_meridian"] = {f"{e:g}mm": patch_depths(net, p, (-e, 0.0), 0.3, bounds) for e in (0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0)}
    out["fovea6_2001_nasal_meridian"] = {f"{e:g}mm": patch_depths(net, p, (e, 0.0), 0.3, bounds) for e in (1.0, 2.0, 3.0)}
    net_ts = nl.load(design, "temporal_2001")
    p_ts = nl.pieces(net_ts)
    bounds_ts = design_layers.boundaries(design, "temporal_2001")
    out["temporal_superior_diagonal"] = {f"{e:g}mm": patch_depths(net_ts, p_ts, (-e / np.sqrt(2), e / np.sqrt(2)), 0.4, bounds_ts) for e in (4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5)}
    # densities against eccentricity, relative to the plateau at 1.0 to 2.5 mm in the same quadrant
    r6 = np.hypot(p.x, p.y)
    quadrant = (p.x < 0) & (p.y > 0) & (r6 >= 1.0) & (r6 < 2.5)
    area_plateau = np.pi * (2.5**2 - 1.0**2) / 4
    plateau = {b: float(p.len2[quadrant & net.capillary[p.seg] & (net.bed[p.seg] == b)].sum() / area_plateau) for b in (0, 1, 2, 3)}
    cx, cy = net_ts.centre
    half = net_ts.side / 2
    in_field = (np.abs(p_ts.x - cx) <= half) & (np.abs(p_ts.y - cy) <= half)
    e_ts = np.hypot(p_ts.x, p_ts.y)
    # area of the field in each ring of eccentricity, by sampling the field
    gx, gy = np.meshgrid(np.arange(cx - half + 0.0025, cx + half, 0.005), np.arange(cy - half + 0.0025, cy + half, 0.005))
    ge = np.hypot(gx, gy).ravel()
    edges = np.arange(4.0, 8.01, 0.5)
    profile = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        area = ((ge >= lo) & (ge < hi)).sum() * 0.005**2
        if area < 0.2:
            continue
        pick = in_field & (e_ts >= lo) & (e_ts < hi) & net_ts.capillary[p_ts.seg]
        row = {"from_mm": float(lo), "to_mm": float(hi), "area_mm2": float(area)}
        for b in (0, 1, 2, 3):
            density = float(p_ts.len2[pick & (net_ts.bed[p_ts.seg] == b)].sum() / area)
            row[nl.BEDS[b]] = {"mm_per_mm2": density, "of_plateau": density / plateau[b] if plateau[b] > 0 else None}
        profile.append(row)
    centres = np.array([(r_["from_mm"] + r_["to_mm"]) / 2 for r_ in profile])
    ratio = np.array([r_["intermediate"]["of_plateau"] for r_ in profile])
    crossing = {}
    for level in (0.26, 0.10):
        below = np.flatnonzero(ratio < level)
        if len(below) == 0:
            crossing[f"falls_below_{level:g}_of_plateau_at_mm"] = None
            crossing[f"note_{level:g}"] = f"still {ratio[-1]:.2f} of the plateau at {centres[-1]:.2f} mm"
        elif below[0] == 0:
            crossing[f"falls_below_{level:g}_of_plateau_at_mm"] = float(centres[0])
            crossing[f"note_{level:g}"] = "already below at the innermost ring of the field"
        else:
            k = below[0]
            crossing[f"falls_below_{level:g}_of_plateau_at_mm"] = float(np.interp(level, [ratio[k], ratio[k - 1]], [centres[k], centres[k - 1]]))
    out["density_against_eccentricity_temporal_superior"] = {
        "plateau_1.0_to_2.5mm_same_quadrant_mm_per_mm2": {nl.BEDS[b]: plateau[b] for b in plateau},
        "profile": profile,
        "intermediate_bed": crossing,
        "target_on_this_diagonal": "26 % of the plateau between 5.6 mm (temporal) and 6.5 mm (superior); 10 % between 7.9 and 8.5 mm (Lavia 2020)",
        "lavia_temporal_ratio_to_2mm": {bed: {str(k): v / table[2] for k, v in table.items()} for bed, table in LAVIA_TEMPORAL.items()},
    }
    # beds present in the temporal-superior field and beyond the end of the intermediate bed
    seg_field = in_field
    out["temporal_superior_field"] = {
        "capillary_mm_per_mm2_by_bed": {nl.BEDS[b]: float(p_ts.len2[seg_field & net_ts.capillary[p_ts.seg] & (net_ts.bed[p_ts.seg] == b)].sum() / net_ts.side**2) for b in range(5)},
        "all_vessels_mm_per_mm2": float(p_ts.len2[seg_field].sum() / net_ts.side**2),
        "drawn_vessels_mm_per_mm2": float(p_ts.len2[seg_field & net_ts.tree[p_ts.seg]].sum() / net_ts.side**2),
    }
    return out


def nfl_part(design: str) -> dict:
    net = nl.load(design, "disc_57")
    bounds = design_layers.boundaries(design, "disc_57")
    p = nl.pieces(net)
    cx, cy = net.centre
    half = net.side / 2
    disc = np.asarray(net.meta["anat"]["disc"], float)
    disc_radius = float(net.meta["anat"]["disc_radius"])
    in_field = (np.abs(p.x - cx) <= half) & (np.abs(p.y - cy) <= half)
    nfl_bed = net.capillary[p.seg] & (net.bed[p.seg] == 0)
    thickness_at = bounds(p.x, p.y)["nfl"] * 1000  # um
    gx, gy = np.meshgrid(np.arange(cx - half + 0.005, cx + half, 0.01), np.arange(cy - half + 0.005, cy + half, 0.01))
    grid_t = bounds(gx, gy)["nfl"] * 1000
    grid_r = np.hypot(gx - disc[0], gy - disc[1])
    out: dict = {"disc": disc.tolist(), "disc_radius_mm": disc_radius}
    out["layer_thickness_um_in_field"] = {"min": float(np.nanmin(grid_t)), "median": float(np.nanmedian(grid_t)), "max": float(np.nanmax(grid_t)), "at_1.7mm_from_disc_centre_mean": float(np.nanmean(grid_t[np.abs(grid_r - 1.7) < 0.03]))}
    bins = [(0, 17.9), (17.9, 27), (27, 40), (40, 60), (60, 90), (90, 130), (130, 400)]
    rows = []
    off_disc = grid_r > disc_radius
    for lo, hi in bins:
        cells = off_disc & (grid_t >= lo) & (grid_t < hi)
        area = float(cells.sum() * 0.01**2)
        pick = in_field & nfl_bed & (thickness_at >= lo) & (thickness_at < hi) & (np.hypot(p.x - disc[0], p.y - disc[1]) > disc_radius)
        length = float(p.len2[pick].sum())
        mean_t = float(np.nanmean(grid_t[cells])) if cells.any() else None
        rows.append({
            "layer_um": [lo, hi],
            "area_mm2": area,
            "mean_layer_um": mean_t,
            "bed_mm_per_mm2": length / area if area > 0.02 else None,
            "bed_mm_per_mm3_of_layer": length / area / (mean_t / 1000) if area > 0.02 and mean_t else None,
            "share_of_area_with_a_capillary_within_50um": None,
        })
    out["bed_against_layer_thickness"] = rows
    # how much of the tissue of each class has a capillary of the bed within 50 um
    from scipy.spatial import cKDTree

    bed_points = np.column_stack([p.x[in_field & nfl_bed], p.y[in_field & nfl_bed]])
    if len(bed_points):
        tree = cKDTree(bed_points)
        d, _ = tree.query(np.column_stack([gx.ravel(), gy.ravel()]), k=1)
        d = d.reshape(gx.shape)
        for row, (lo, hi) in zip(rows, bins):
            cells = off_disc & (grid_t >= lo) & (grid_t < hi)
            row["share_of_area_with_a_capillary_within_50um"] = float((d[cells] < 0.05).mean()) if cells.any() else None
    jia = lambda t: 0.84 * (1 - (1 - 0.19) ** (np.maximum(t - 17.9, 0) / 9.0))  # noqa: E731
    out["jia_2017_device_density_at_bin_means"] = [float(jia(r["mean_layer_um"])) if r["mean_layer_um"] else None for r in rows]
    # where the bed lies in the layer
    pick = in_field & nfl_bed
    if pick.any():
        rel = p.depth[pick] * 1000 / np.maximum(thickness_at[pick], 1e-6)
        out["position_in_layer"] = {
            "share_of_bed_length_below_the_layer": float(p.len2[pick][rel > 1.0].sum() / p.len2[pick].sum()),
            "share_of_bed_length_within_10um_of_the_ilm": float(p.len2[pick][p.depth[pick] < 0.010].sum() / p.len2[pick].sum()),
            "relative_depth": nl.weighted_stats(rel, p.len2[pick]),
            "depth_um": {k: 1000 * v for k, v in nl.weighted_stats(p.depth[pick], p.len2[pick]).items()},
        }
    out["bed_on_the_disc_mm_per_mm2"] = float(p.len2[nfl_bed & (np.hypot(p.x - disc[0], p.y - disc[1]) < disc_radius)].sum() / (np.pi * disc_radius**2))
    out["all_capillaries_on_the_disc_mm_per_mm2"] = float(p.len2[net.capillary[p.seg] & (np.hypot(p.x - disc[0], p.y - disc[1]) < disc_radius)].sum() / (np.pi * disc_radius**2))
    # spacing across the fibres: capillaries of the bed that cross circles about the disc
    seg_bed = np.flatnonzero(net.capillary & (net.bed == 0))
    ra = np.hypot(net.x[net.a[seg_bed]] - disc[0], net.y[net.a[seg_bed]] - disc[1])
    rb = np.hypot(net.x[net.b[seg_bed]] - disc[0], net.y[net.b[seg_bed]] - disc[1])
    xm = (net.x[net.a[seg_bed]] + net.x[net.b[seg_bed]]) / 2 - disc[0]
    ym = (net.y[net.a[seg_bed]] + net.y[net.b[seg_bed]]) / 2 - disc[1]
    angle = np.degrees(np.arctan2(ym, xm)) % 360
    spacing = {}
    for extra in (0.25, 0.5, 0.75, 1.0):
        radius = disc_radius + extra
        crosses = (np.minimum(ra, rb) < radius) & (np.maximum(ra, rb) >= radius)
        sectors = {}
        samples_t = []
        for k in range(6):
            lo = 60 * k
            mid = np.radians(lo + 30)
            inside_field = abs(disc[0] + radius * np.cos(mid) - cx) <= half and abs(disc[1] + radius * np.sin(mid) - cy) <= half
            n = int((crosses & (angle >= lo) & (angle < lo + 60)).sum())
            arc = radius * np.pi / 3
            theta = np.radians(np.linspace(lo, lo + 60, 61))
            t_arc = bounds(disc[0] + radius * np.cos(theta), disc[1] + radius * np.sin(theta))["nfl"] * 1000
            sectors[f"{lo}-{lo + 60}deg"] = {"crossed": n, "spacing_um": 1000 * arc / n if n else None, "layer_um": float(np.nanmean(t_arc)), "arc_in_field": bool(inside_field)}
            if n and inside_field:
                samples_t.append((float(np.nanmean(t_arc)), 1000 * arc / n))
        total = int(crosses.sum())
        row = {"radius_mm": radius, "crossed": total, "mean_spacing_um": 1000 * 2 * np.pi * radius / total if total else None, "sectors": sectors}
        if len(samples_t) >= 3:
            tt, ss = np.array(samples_t).T
            row["spacing_per_um_of_layer"] = float(np.polyfit(tt, ss, 1)[0])
        spacing[f"{extra:g}mm_beyond_the_disc_edge"] = row
    out["spacing_across_the_fibres"] = spacing
    # nearest capillary of the bed to the fovea, and its reach along the arcades (in this field only)
    if pick.any():
        out["nearest_to_fovea_in_this_field_mm"] = float(np.hypot(p.x[pick], p.y[pick]).min())
        out["farthest_from_disc_centre_in_this_field_mm"] = float(np.hypot(p.x[pick] - disc[0], p.y[pick] - disc[1]).max())
    # lumen and loops of the bed
    out["lumen_um"] = nl.weighted_stats(net.diameter_um[p.seg][pick], p.len2[pick]) if pick.any() else None
    return out


def main() -> None:
    path = WORK / "m3.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result[design] = {"depth": depth_part(design), "nerve_fibre_layer_bed": nfl_part(design)}
        d = result[design]["depth"]
        for name in ("fovea3_2001", "fovea3_57"):
            t = d[name]["1mm_temporal"]
            print(design, name, "1 mm temporal:", {b: (round(t[b].get("depth_um", float("nan")), 1), round(t[b].get("sd_um", float("nan")), 1)) for b in ("superficial", "intermediate", "deep")}, {k: (round(v, 1) if v else v) for k, v in t["separation_um"].items()}, {k: round(v, 1) for k, v in t.get("design_boundaries_um", {}).items()})
            print("    drawn:", {k: (round(v["centre_depth_um"], 1), round(v["shallowest_um"], 1), round(v["deepest_um"], 1)) for k, v in d[name]["drawn_vessels_0.8_to_1.2mm"].items()}, "above ILM mm", d[name]["lumen_reaches_above_the_ilm_mm"], "least cover", round(d[name]["least_cover_um"], 1))
        for key in ("fovea6_2001_temporal_meridian", "temporal_superior_diagonal"):
            for e, t in d[key].items():
                print("   ", key[:20], e, {b[:5]: (round(t[b].get("depth_um", float("nan")), 1), round(t[b]["capillary_mm_per_mm2"], 1)) for b in ("nerve fibre layer", "superficial", "intermediate", "deep")}, {k[:14]: (round(v, 1) if v else v) for k, v in t["separation_um"].items()})
        dens = d["density_against_eccentricity_temporal_superior"]
        print("    plateau", {k: round(v, 1) for k, v in dens["plateau_1.0_to_2.5mm_same_quadrant_mm_per_mm2"].items()}, dens["intermediate_bed"])
        for row in dens["profile"]:
            print("      ", row["from_mm"], row["to_mm"], {b[:5]: (round(row[b]["mm_per_mm2"], 1), round(row[b]["of_plateau"], 2) if row[b]["of_plateau"] is not None else None) for b in ("nerve fibre layer", "superficial", "intermediate", "deep")})
        n = result[design]["nerve_fibre_layer_bed"]
        print("    NFL:", n["layer_thickness_um_in_field"])
        for row, j in zip(n["bed_against_layer_thickness"], n["jia_2017_device_density_at_bin_means"]):
            print("      ", row["layer_um"], "area", round(row["area_mm2"], 2), "bed", None if row["bed_mm_per_mm2"] is None else round(row["bed_mm_per_mm2"], 1), "per mm3", None if row["bed_mm_per_mm3_of_layer"] is None else round(row["bed_mm_per_mm3_of_layer"]), "within50", row["share_of_area_with_a_capillary_within_50um"], "jia", j)
        print("      position", n.get("position_in_layer"), "on disc", n["bed_on_the_disc_mm_per_mm2"], n["all_capillaries_on_the_disc_mm_per_mm2"])
        for k, v in n["spacing_across_the_fibres"].items():
            print("      spacing", k, v["crossed"], v["mean_spacing_um"], v.get("spacing_per_um_of_layer"), {s: (c["crossed"], None if c["spacing_um"] is None else round(c["spacing_um"], 1), round(c["layer_um"], 0), c["arc_in_field"]) for s, c in v["sectors"].items()})
    path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
