"""Collect the numbers of the design into ../measured.json and the table of design.md (../work/table.md).

    python write_measured.py

Reads the nine networks, the build records, and what measure_matched.py, same_place.py and
work/calibrate_length.py wrote under ../work. Every number of the table comes from here.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import interchange as ix

ROOT = Path(__file__).resolve().parent.parent
WORK, NET = ROOT / "work", ROOT / "networks"
SEEDS = list(range(6001, 6009))


def load(name: str):
    path = WORK / name
    return json.loads(path.read_text()) if path.exists() else None


def radius_at(polygon: np.ndarray, theta: np.ndarray) -> np.ndarray:
    ang = np.arctan2(polygon[:, 1], polygon[:, 0])
    order = np.argsort(ang)
    a, r = ang[order], np.hypot(polygon[order, 0], polygon[order, 1])
    return np.interp(theta, np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[r[-1], r, r[0]])


def field_numbers(prefix: Path) -> dict:
    nodes, seg, meta = ix.load(prefix)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    role, bed, radius = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["radius"].to_numpy()
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    half = meta["field"]["side"] / 2
    inside = (np.abs(mx) < half) & (np.abs(my) < half)
    tree = role == 0
    cap = ~tree & (2e3 * radius < 10.0)
    # blind ends: nodes inside the field (0.05 mm off its edge) with one piece, that no drawn vessel touches
    degree = np.bincount(np.r_[a, b], minlength=len(x))
    on_tree = np.zeros(len(x), bool)
    on_tree[a[tree]] = True
    on_tree[b[tree]] = True
    inner = (np.abs(x) < half - 0.05) & (np.abs(y) < half - 0.05)
    blind = int(((degree == 1) & ~on_tree & inner).sum())
    # the ring and the zone
    planned = np.array(meta.get("avascular_zone_planned_mm", meta["avascular_zone_outline_mm"]))
    ring = np.array(meta["avascular_zone_outline_mm"])
    px, py = ring[:, 0], ring[:, 1]
    area = 0.5 * abs(float((px * np.roll(py, -1) - np.roll(px, -1) * py).sum()))
    perimeter = float(np.hypot(np.diff(np.r_[px, px[:1]]), np.diff(np.r_[py, py[:1]])).sum())
    r_node = np.hypot(x, y)
    out_node = r_node - radius_at(planned, np.arctan2(y, x))
    used = degree > 0
    deepest_inside = float(-out_node[used].min() * 1e3)
    out_mid = np.hypot(mx, my) - radius_at(planned, np.arctan2(my, mx))
    r_mid = np.hypot(mx, my)

    def density(sel, lo, hi, by_outline=True):
        d = out_mid if by_outline else r_mid
        band = (d >= lo) & (d < hi)
        # area of the band by counting points of a fine grid
        g = np.linspace(-half, half, 601)
        gx, gy = np.meshgrid(g, g)
        gd = (np.hypot(gx, gy) - radius_at(planned, np.arctan2(gy, gx))) if by_outline else np.hypot(gx, gy)
        band_area = ((gd >= lo) & (gd < hi)).mean() * (2 * half) ** 2
        return float(length[sel & band & inside].sum() / max(band_area, 1e-9))

    svp_cap, icp_cap = cap & (bed == 1), cap & (bed == 2)
    b1 = density(svp_cap, 0.0, 0.045)
    first = density(svp_cap | icp_cap, 0.0, 0.2)
    plateau = density(svp_cap | icp_cap, 0.4, 1.0)
    # capillary-free zone beside drawn arteries of 20 to 70 um
    kind = seg["kind"].to_numpy()
    art = tree & (kind == 1) & (2e3 * radius >= 20.0) & (2e3 * radius < 70.0)
    free = None
    if art.any() and svp_cap.any():
        pts = np.column_stack([mx[art], my[art]])
        d, j = cKDTree(pts).query(np.column_stack([mx[svp_cap], my[svp_cap]]))
        wall = d - radius[art][j]
        cap_len = length[svp_cap]
        # area of the bands beside these arteries from a grid of points
        g = np.linspace(-half, half, 751)
        gx, gy = np.meshgrid(g, g)
        gd, gj = cKDTree(pts).query(np.column_stack([gx.ravel(), gy.ravel()]))
        gwall = gd - radius[art][gj]
        cell = (g[1] - g[0]) ** 2
        near = cap_len[(wall >= 0) & (wall < 0.02)].sum() / max(((gwall >= 0) & (gwall < 0.02)).sum() * cell, 1e-9)
        far = cap_len[(wall >= 0.08) & (wall < 0.14)].sum() / max(((gwall >= 0.08) & (gwall < 0.14)).sum() * cell, 1e-9)
        nearest = np.sort(wall[wall >= 0])
        free = dict(within_20um_over_plateau=float(near / max(far, 1e-9)), plateau_mm_per_mm2=float(far))
    # collecting venules: venous pathways that drain the deep bed, in the ring 0.5 to 1.4 mm
    feet = [u for u in meta["units"] if u["vessel"] == 2 and "D" in u["pattern"] and 0.5 <= np.hypot(u["x"], u["y"]) < 1.4]
    stems = (role == 5) & inside
    up = (role == 7) & inside
    return dict(
        segments=int(len(seg)),
        blind_ends_inside=blind,
        zone_area_mm2=area,
        zone_acircularity=float(perimeter / (2 * np.sqrt(np.pi * area))),
        ring_pieces=int((role == 4).sum()),
        deepest_vessel_inside_planned_outline_um=deepest_inside,
        superficial_length_first_45um_mm_per_mm2=b1,
        beds_1_2_first_200um_over_plateau=float(first / max(plateau, 1e-9)),
        free_zone=free,
        collecting_venules_per_mm2=float(len(feet) / (np.pi * (1.4**2 - 0.5**2))),
        collecting_venule_lumen_um=dict(stem_mean=float(2e3 * (radius * length)[stems].sum() / max(length[stems].sum(), 1e-12)),
                                        ascending_widest=float(2e3 * radius[up].max()) if up.any() else None),
        capillary_length_mm_per_mm2_by_bed={str(k): float(length[cap & inside & (bed == k)].sum() / (2 * half) ** 2) for k in range(5)},
        drawn_vessels_mm_per_mm2=float(length[tree & inside].sum() / (2 * half) ** 2),
    )


def pm(values, digits=1) -> str:
    v = np.array([x for x in values if x is not None], float)
    return f"{v.mean():.{digits}f} ± {v.std():.{digits}f}" if len(v) else "-"


def main() -> None:
    fields = {seed: field_numbers(NET / f"{seed}_fovea3mm") for seed in SEEDS}
    builds = {p.name.replace(".build.json", ""): json.loads(p.read_text()) for p in sorted(NET.glob("*.build.json"))}
    units_field = field_numbers(WORK / "units_ref" / "networks" / "6001_fovea3mm") if (WORK / "units_ref" / "networks" / "6001_fovea3mm.json").exists() else None
    cal = load("calibration_2mm_nasal.json")
    beds_f, beds_u = load("m/beds_fitted.json"), load("m/beds_units.json")
    real_tr = load("giarratano_dev_stats.json")
    if real_tr and "loop_alignment" not in real_tr["plain"]:
        real_tr["plain"]["loop_alignment"] = real_tr["loop_alignment"]  # (over all 30 regions)
    tr = {k: load(f"m/trace_{k}.json") for k in ("fitted_0", "fitted_40", "units_0", "units_20")}
    pic = {k: load(f"m/pic_{k}.json") for k in ("real", "fitted_0", "fitted_60", "units_0", "units_35", "units_60")}
    same = load("m/same_place.json")
    out = dict(
        what="design 'fitted' (round 2): the pattern of the superficial, intermediate and deep bed and of the terminal ring; numbers by matched measurement",
        eyes=SEEDS,
        definitions=dict(
            capillary="a piece that is no drawn vessel (role 0) with a lumen under 10 um (the anatomy judge's definition)",
            tracing="superficial slab (beds 0 and 1 with the drawn vessels) drawn as binary lines of at least 15 um on a 9.9 um grid, measured with proto/graphstats.py; "
                    "real: the hand tracings of Giarratano et al., regions 1 to 30 only",
            pictures="OCTAGON 3 mm slabs and renderings through the instrument copy, binarised by Otsu's threshold after a Gaussian of 0.5 pixel, measured with proto/graphstats.py",
            crude_loss="proto/see.crude_loss: runs of 55 um of vessels under 10 um that are not drawn are dropped by a hash, thin ones first; the share is the share of capillary length",
        ),
        cost=builds,
        fields_3mm=fields,
        units_round1_field_6001=units_field,
        calibration_at_2mm_nasal=cal,
        beds_at_2mm_nasal_eye_6001=dict(fitted=beds_f, units_round1=beds_u),
        tracing=dict(real_regions_1_to_30=real_tr, **tr),
        pictures=pic,
        same_place_3mm_in_6mm=same,
    )
    (ROOT / "measured.json").write_text(json.dumps(out, indent=1, default=float) + "\n")

    # ---- the table of design.md
    def f_(key, digits=1):
        return pm([fields[s][key] for s in SEEDS], digits)

    rows = []
    add = lambda *r: rows.append("| " + " | ".join(str(v) for v in r) + " |")  # noqa: E731
    add("quantity", "real or target", "fitted", "units (round 1), eye 6001", "verdict")
    add("---", "---", "---", "---", "---")
    m, sd = cal["mean"], cal["sd"]
    ub = beds_u["beds"] if beds_u else None
    fb = beds_f["beds"]
    add("capillary length per area at 2 mm nasal, beds 1 / 2 / 3 (8 eyes, mean ± SD between eyes)", "26.9 / 23.6 / 21.7 mm/mm2 (Chan 2012)",
        f"{m[1]:.1f} ± {sd[1]:.1f} / {m[2]:.1f} ± {sd[2]:.1f} / {m[3]:.1f} ± {sd[3]:.1f}",
        " / ".join(f"{ub[k]['capillary_length_mm_per_mm2']:.1f}" for k in "123") if ub else "-", "meets (calibrated)")
    add("same, bed 0 (units' bed, unchanged)", "21.0", f"{m[0]:.1f} ± {sd[0]:.1f}", f"{ub['0']['capillary_length_mm_per_mm2']:.1f}" if ub else "-", "misses (not this round's bed)")
    add("capillary lumen, length-weighted mean; SD within the window", "6.5; 0.9 um", f"{m[5]:.2f}; {m[6]:.2f}", "-", "near")
    add("loop area wall to wall, beds 1 / 2 / 3, eye 6001 (bed 1 with the drawn vessels)", "3,954 / 5,424 / 6,867 um2 (Chan 2012; ± 25 %)",
        " / ".join(f"{fb[k]['loop_area_mean_um2']:.0f}" for k in "123") + f" (lengths there {fb['1']['capillary_length_mm_per_mm2']:.1f} / {fb['2']['capillary_length_mm_per_mm2']:.1f} / {fb['3']['capillary_length_mm_per_mm2']:.1f})",
        " / ".join(f"{ub[k]['loop_area_mean_um2']:.0f}" for k in "123") if ub else "-", "misses / meets / misses")
    add("junctions with four or more vessels, beds 1 / 2 / 3", "three-way (at most 0.10)", " / ".join(f"{fb[k]['junction_share_four_or_more']:.2f}" for k in "123"),
        " / ".join(f"{ub[k]['junction_share_four_or_more']:.2f}" for k in "123") if ub else "-", "meets")
    add("capillary length between junctions, mean, beds 1 / 2 / 3", "40 to 230 um", " / ".join(f"{fb[k]['length_between_junctions_um']['mean']:.0f}" for k in "123"),
        " / ".join(f"{ub[k]['length_between_junctions_um']['mean']:.0f}" for k in "123") if ub else "-", "near / meets / meets")
    add("length over chord between junctions, mean, beds 1 / 2 / 3", "at least 1.10 (1.31 ± 0.40 on chosen segments)", " / ".join(f"{fb[k]['length_over_chord']['mean']:.2f}" for k in "123"),
        " / ".join(f"{ub[k]['length_over_chord']['mean']:.2f}" for k in "123") if ub else "-", "near / meets / meets")
    add("blind ends inside a 3 mm field (8 eyes)", "0", f"{sum(fields[s]['blind_ends_inside'] for s in SEEDS)} in all", units_field["blind_ends_inside"] if units_field else "-", "meets")
    add("zone area of the ring as written (8 eyes)", "0.278 ± 0.101 mm2 (Linderman 2018)", f_("zone_area_mm2", 3), f"{units_field['zone_area_mm2']:.3f}" if units_field else "-", "meets (units' outline)")
    add("acircularity of the ring polygon", "1.13 to 1.19", f_("zone_acircularity", 2), f"{units_field['zone_acircularity']:.2f}" if units_field else "-", "near")
    add("deepest vessel inside the planned outline", "0 (at most 3 um)", f_("deepest_vessel_inside_planned_outline_um", 1) + " um", f"{units_field['deepest_vessel_inside_planned_outline_um']:.1f}" if units_field else "-", "see text")
    add("superficial capillary length in the first 45 um outside the outline", "30.3 to 34.0 per mm (Tam 2010)", f_("superficial_length_first_45um_mm_per_mm2"), f"{units_field['superficial_length_first_45um_mm_per_mm2']:.1f}" if units_field else "-", "see text")
    add("beds 1 and 2: first 200 um outside the outline over the plateau at 400 to 1000 um", "0.78 ± 0.08 (Rosen 2019)", f_("beds_1_2_first_200um_over_plateau", 2), f"{units_field['beds_1_2_first_200um_over_plateau']:.2f}" if units_field else "-", "see text")
    add("beside drawn arteries of 20 to 70 um: superficial capillary length within 20 um of the wall over that at 80 to 140 um", "near 0 (at most 0.10)",
        pm([fields[s]["free_zone"]["within_20um_over_plateau"] for s in SEEDS if fields[s]["free_zone"]], 2),
        f"{units_field['free_zone']['within_20um_over_plateau']:.2f}" if units_field and units_field["free_zone"] else "-", "see text")
    add("collecting venules per mm2 (ring 0.5 to 1.4 mm); lumen at the foot", "3 to 9; about 19 um", f_("collecting_venules_per_mm2") + f"; {np.mean([fields[s]['collecting_venule_lumen_um']['ascending_widest'] for s in SEEDS]):.1f} um",
        f"{units_field['collecting_venules_per_mm2']:.1f}" if units_field else "-", "meets")
    if same:
        add("3 mm field in the 6 mm field: pieces of beds 1 / 2 / 3 / between beds that are the same (1 nm, lumen, labels)", "all",
            " / ".join(f"{100 * same['by_bed'][k]:.2f} %" for k in "1234") + f"; bed 0 (units'): {100 * same['by_bed']['0']:.2f} %", "99.956 % of places, 66 % of lumens (engineering judge, eye 3011)", "meets for the new beds")
    b3 = builds.get("6001_fovea3mm", {})
    times = [builds[f"{s}_fovea3mm"]["seconds_network"] for s in SEEDS if f"{s}_fovea3mm" in builds]
    mem = [builds[f"{s}_fovea3mm"]["peak_memory_mb"] for s in SEEDS if f"{s}_fovea3mm" in builds]
    b6 = builds.get("6001_fovea6mm", {})
    add("cost of a 3 mm field (8 eyes); of the 6 mm field", "seconds; under 2 GB", f"{min(times):.1f} to {max(times):.1f} s, {min(mem):.0f} to {max(mem):.0f} MB; {b6.get('seconds_network', '-')} s, {b6.get('peak_memory_mb', '-')} MB", "1.5 to 1.7 s, 308 MB; 4.6 s, 408 MB (engineering judge)", "meets")
    # matched tracing statistics
    if real_tr and tr["fitted_0"] and tr["fitted_40"]:
        rp, f0, f4 = real_tr["plain"], tr["fitted_0"]["plain"], tr["fitted_40"]["plain"]
        u0 = tr["units_0"]["plain"] if tr["units_0"] else None
        def trio(get, digits=2):
            return (f"{get(rp):.{digits}f}", f"{get(f0):.{digits}f} ({get(f4):.{digits}f} with loss 0.4)", f"{get(u0):.{digits}f}" if u0 else "-")
        for name, get, digits, verdict in (
            ("TRACING skeleton length (mm/mm2)", lambda s: s["skeleton_mm_per_mm2"]["mean"], 1, "meets with the loss"),
            ("TRACING loops per mm2", lambda s: s["loops_per_mm2"]["mean"], 0, "meets with the loss"),
            ("TRACING loop area, mean (um2)", lambda s: s["loop_area_um2"]["mean"], 0, "near with the loss"),
            ("TRACING loop area, median (um2)", lambda s: s["loop_area_um2"]["median"], 0, "misses (too many small loops)"),
            ("TRACING loop elongation, median", lambda s: s["loop_elongation_400"]["median"], 2, "meets"),
            ("TRACING neighbouring loops share a direction (0 none, 1 all)", lambda s: s["loop_alignment"]["mean"], 2, "near"),
            ("TRACING largest angle at a three-way junction, median (degrees)", lambda s: s["angle_largest_deg"]["median"], 0, "near"),
            ("TRACING tortuosity of a branch, median", lambda s: s["tortuosity_40"]["median"], 3, "meets"),
            ("TRACING length per area between windows of 300 um, SD over mean", lambda s: s["density_windows_mm_per_mm2"]["cv"], 2, "near (patchier)"),
            ("TRACING share of the dark ground in closed loops", lambda s: s["share_of_background_in_loops"]["mean"], 2, "near"),
        ):
            a_, b_, c_ = trio(get, digits)
            add(name, a_ + " (regions 1 to 30)", b_, c_, verdict)
        z_r, z_f = real_tr["direction_to_zone"], tr["fitted_0"]["direction_to_zone"]
        z_u = tr["units_0"]["direction_to_zone"] if tr["units_0"] else None
        bands = ("0-60", "60-120", "120-200", "200-300")
        add("TRACING direction of thin vessels round the zone (-1 round it, +1 towards it), 0-60 / 60-120 / 120-200 / 200-300 um from its border",
            " / ".join(f"{z_r[k]['value']:+.2f}" for k in bands), " / ".join(f"{z_f[k]['value']:+.2f}" for k in bands),
            " / ".join(f"{z_u[k]['value']:+.2f}" for k in bands) if z_u else "-", "near")
    if pic["real"] and pic["fitted_0"] and pic["fitted_60"]:
        rd, f0, f6 = pic["real"]["deep"], pic["fitted_0"]["deep"], pic["fitted_60"]["deep"]
        u6 = pic["units_60"]["deep"] if pic["units_60"] else None
        for name, get, digits, verdict in (
            ("DEEP PICTURE skeleton length (mm/mm2)", lambda s: s["skeleton_mm_per_mm2"]["mean"], 1, "matched by the loss"),
            ("DEEP PICTURE share of the dark ground in closed loops", lambda s: s["share_of_background_in_loops"]["mean"], 2, "meets with the loss"),
            ("DEEP PICTURE share of the skeleton in branches with a free end", lambda s: s["free_end_share_of_length"]["mean"], 2, "meets with the loss"),
            ("DEEP PICTURE direction order in windows of 150 um", lambda s: s["order_windows"]["mean"], 2, "near (less order)"),
            ("DEEP PICTURE loop elongation, median", lambda s: s["loop_elongation_400"]["median"], 2, "near"),
            ("DEEP PICTURE neighbouring loops share a direction", lambda s: s["loop_alignment"]["mean"], 2, "meets with the loss"),
            ("DEEP PICTURE length per area between windows of 150 um, SD over mean", lambda s: s["density_windows_mm_per_mm2"]["cv"], 2, "near (less patchy)"),
        ):
            add(name, f"{get(rd):.{digits}f} (OCTAGON, 36 eyes)", f"{get(f0):.{digits}f} ({get(f6):.{digits}f} with loss 0.6)", f"{get(u6):.{digits}f} with loss 0.6" if u6 else "-", verdict)
    (WORK / "table.md").write_text("\n".join(rows) + "\n")
    print("measured.json and work/table.md written;", len(rows) - 2, "rows")


if __name__ == "__main__":
    main()
