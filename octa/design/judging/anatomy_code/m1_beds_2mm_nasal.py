"""Measurement 1. The beds at 2 mm nasal of the fovea (6 mm field of seed 2001).

Target and definitions: Chan 2012 as checked in plexuses_verified.md (rows 6, 8, 11, 44):
projected area fraction of the capillaries of one network (17.4, 22.3, 19.6, 18.0 % for the
nerve fibre layer, superficial, intermediate and deep networks; capillary = no smooth muscle
and below 10 um, mean 8.3 um), from which the length per area is area fraction over 8.3 um
(21.0, 26.9, 23.6, 21.7 mm/mm2), and the areas of the loops that the capillaries of one
network enclose on the projection (4940, 3954, 5424, 6867 um2).

Here, per bed label:
- length per area of the capillaries by calibre (not a drawn vessel, lumen below 10 um), of the
  capillaries by label (kind 3), and of every vessel of the bed that is not a drawn vessel;
- lumen area fraction: the union of the lumens of the capillaries by calibre, projected, over
  the window, at the model's lumens and with every one of them drawn 8.3 um wide (0.25 um pixels);
- loops: regions enclosed by the projected centrelines of the vessels with that bed label
  (not the drawn vessels; for the superficial bed also with them), not touching the window;
  and the same regions from wall to wall (the lumen-free area inside a loop, at the model's lumens
  and with every vessel drawn 8.3 um wide), which is what Chan 2012 traced: "the area circumscribed
  within visually enclosed capillary loops" on the z projection of all slices of one network.
  Chan measured 6 to 9 loops per specimen, chosen by eye; here every enclosed loop counts;
- the same by depth instead of by label: every vessel, drawn or not, whose middle lies in a
  layer of the design's own layer model (Chan's networks are slabs in depth);
- lumen: length-weighted distribution of 2 x radius.
The window is 0.64 mm (the field of the sister papers) and 1.0 mm, centred on (2.0, 0.0).
"""

from __future__ import annotations

import json
import sys

import numpy as np

import netlib as nl
from paths import DESIGNS, WORK

CENTRE = (2.0, 0.0)
WINDOWS = (0.64, 1.0)
PX_AREA = 0.00025
PX_LOOP = 0.0005
TARGET_LOOPS = {0: 4940, 1: 3954, 2: 5424, 3: 6867}


def face_stats(areas_mm2: np.ndarray, share: float) -> dict:
    um2 = areas_mm2 * 1e6
    real = um2[um2 >= 100.0]
    out = {
        "loops": int(len(um2)),
        "loops_under_100um2": int((um2 < 100.0).sum()),
        "share_of_window_in_closed_loops": share,
    }
    if len(real):
        out.update(
            mean_um2=float(real.mean()),
            median_um2=float(np.median(real)),
            p10_um2=float(np.quantile(real, 0.1)),
            p90_um2=float(np.quantile(real, 0.9)),
            cv=float(real.std() / real.mean()),
            loops_counted=int(len(real)),
            loops_per_mm2_of_window=None,
        )
    return out


def lumen_faces(net: nl.Net, seg_mask: np.ndarray, box: tuple[float, float, float, float], width_mm: float | None) -> dict:
    """Enclosed regions from wall to wall: background of the projected lumens (the model's, or
    every vessel `width_mm` wide) that does not touch the window."""
    from scipy import ndimage

    lumen = nl.raster(net, seg_mask, box, PX_LOOP, half_width=None if width_mm is None else np.maximum(width_mm / 2, 0.75 * PX_LOOP))
    labels, count = ndimage.label(~lumen)
    if count == 0:
        return {"loops": 0}
    border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    area = np.bincount(labels.ravel(), minlength=count + 1).astype(float) * PX_LOOP * PX_LOOP
    closed = np.ones(count + 1, dtype=bool)
    closed[border] = False
    closed[0] = False
    return face_stats(area[closed], float(area[closed].sum() / (lumen.size * PX_LOOP * PX_LOOP)))


def measure(net: nl.Net, side: float, bounds=None) -> dict:
    box = (CENTRE[0] - side / 2, CENTRE[1] - side / 2, CENTRE[0] + side / 2, CENTRE[1] + side / 2)
    near = nl.in_box((net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2, CENTRE, side + 0.1)
    p = nl.pieces(net, near)
    inside = nl.in_box(p.x, p.y, CENTRE, side)
    seg = p.seg[inside]
    len2, len3, depth = p.len2[inside], p.len3[inside], p.depth[inside]
    area = side * side
    tree, cap, kind, bed, diam = net.tree[seg], net.capillary[seg], net.kind[seg], net.bed[seg], net.diameter_um[seg]
    out: dict = {"window_mm": side, "beds": {}}
    for b in (0, 1, 2, 3, 4):
        here = bed == b
        row = {
            "capillaries_by_calibre_mm_per_mm2": float(len2[here & cap].sum() / area),
            "capillaries_by_calibre_length_in_space_mm_per_mm2": float(len3[here & cap].sum() / area),
            "capillaries_by_label_mm_per_mm2": float(len2[here & (kind == 3)].sum() / area),
            "capillaries_under_8um_mm_per_mm2": float(len2[here & ~tree & (diam < 8.0)].sum() / area),
            "all_vessels_not_drawn_mm_per_mm2": float(len2[here & ~tree].sum() / area),
            "labelled_artery_not_drawn_mm_per_mm2": float(len2[here & ~tree & (kind == 1)].sum() / area),
            "labelled_vein_not_drawn_mm_per_mm2": float(len2[here & ~tree & (kind == 2)].sum() / area),
            "drawn_vessels_mm_per_mm2": float(len2[here & tree].sum() / area),
            "lumen_um_capillaries_by_calibre": nl.weighted_stats(diam[here & cap], len3[here & cap]),
            "lumen_um_capillaries_by_label": nl.weighted_stats(diam[here & (kind == 3)], len3[here & (kind == 3)]),
            "lumen_um_all_not_drawn": nl.weighted_stats(diam[here & ~tree], len3[here & ~tree]),
            "share_of_labelled_capillary_length_10um_or_wider": float(len3[here & (kind == 3) & (diam >= 10)].sum() / max(len3[here & (kind == 3)].sum(), 1e-12)),
            "depth_um_capillaries": {k: 1000 * v for k, v in nl.weighted_stats(depth[here & cap], len3[here & cap]).items()},
        }
        if b < 4:
            chosen = np.zeros(net.n_segments, bool)
            chosen[np.unique(seg[here & cap])] = True
            nxy = int(round(side / PX_AREA))
            lumen = nl.raster(net, chosen, box, PX_AREA)
            wide = nl.raster(net, chosen, box, PX_AREA, half_width=0.00415)
            row["lumen_area_fraction_model_lumens"] = float(lumen.mean())
            row["lumen_area_fraction_drawn_8p3um"] = float(wide.mean())
            row["length_times_mean_lumen"] = float(len2[here & cap].sum() / area * np.average(diam[here & cap], weights=len2[here & cap]) / 1000) if (here & cap).any() else 0.0
            del lumen, wide
            bed_vessels = np.zeros(net.n_segments, bool)
            bed_vessels[np.unique(seg[here & ~tree])] = True
            lines = nl.raster(net, bed_vessels, box, PX_LOOP, half_width=0.75 * PX_LOOP)
            areas, share = nl.closed_faces(lines, PX_LOOP)
            row["loops"] = face_stats(areas, share)
            row["loops"]["target_mean_um2"] = TARGET_LOOPS[b]
            row["loops_wall_to_wall_model_lumens"] = lumen_faces(net, bed_vessels, box, None)
            row["loops_wall_to_wall_8p3um"] = lumen_faces(net, bed_vessels, box, 0.0083)
            if b == 1:
                with_trees = np.zeros(net.n_segments, bool)
                with_trees[np.unique(seg[here])] = True
                lines = nl.raster(net, with_trees, box, PX_LOOP, half_width=0.75 * PX_LOOP)
                areas, share = nl.closed_faces(lines, PX_LOOP)
                row["loops_with_drawn_vessels"] = face_stats(areas, share)
                row["loops_with_drawn_vessels_wall_to_wall_model_lumens"] = lumen_faces(net, with_trees, box, None)
            capillaries_only = np.zeros(net.n_segments, bool)
            capillaries_only[np.unique(seg[here & cap])] = True
            lines = nl.raster(net, capillaries_only, box, PX_LOOP, half_width=0.75 * PX_LOOP)
            areas, share = nl.closed_faces(lines, PX_LOOP)
            row["loops_of_capillaries_by_calibre_only"] = face_stats(areas, share)
        out["beds"][nl.BEDS[b]] = row
    cap_all = cap & (bed <= 3)
    out["all_beds_capillaries_by_calibre_mm_per_mm2"] = float(len2[cap_all].sum() / area)
    out["all_vessels_mm_per_mm2"] = float(len2.sum() / area)
    out["drawn_vessels_mm_per_mm2"] = float(len2[tree].sum() / area)
    # the histogram of capillary length against depth, 4 um bins: are the labels layers in depth?
    edges = np.arange(0.0, 0.30001, 0.004)
    hist = {}
    for b in (0, 1, 2, 3):
        h, _ = np.histogram(depth[(bed == b) & cap], bins=edges, weights=len3[(bed == b) & cap])
        hist[nl.BEDS[b]] = (h / area).round(3).tolist()
    out["depth_histogram_4um_bins_mm_per_mm2"] = hist
    order = [b for b in (0, 1, 2, 3) if ((bed == b) & cap).any()]
    overlaps = {}
    for upper, lower in zip(order[:-1], order[1:]):
        du, dl = depth[(bed == upper) & cap], depth[(bed == lower) & cap]
        wu, wl = len3[(bed == upper) & cap], len3[(bed == lower) & cap]
        overlaps[f"{nl.BEDS[upper]} below the 5th percentile of {nl.BEDS[lower]}"] = float(wu[du > nl.weighted_quantile(dl, wl, 0.05)[0]].sum() / wu.sum())
    out["share_of_a_bed_that_lies_in_the_depth_range_of_the_next"] = overlaps
    if bounds is not None:
        # the networks of Chan 2012 are layers in depth: the nerve fibre layer; the ganglion cell layer with the
        # superficial half of the inner plexiform layer; its deep half with the superficial half of the inner
        # nuclear layer; the deep half of the inner nuclear layer (here down to the outer border of the outer
        # plexiform layer, so that a deep bed drawn on the border counts). Boundaries are the design's own.
        b = bounds(p.x[inside], p.y[inside])
        lowered = net.extra.get("node_lowered")
        d_eff = depth if lowered is None else depth - (lowered[net.a[seg]] + lowered[net.b[seg]]) / 2
        mid_ipl, mid_inl = (b["gcl"] + b["ipl"]) / 2, (b["ipl"] + b["inl"]) / 2
        layer = np.full(len(depth), 4)
        layer[d_eff <= b["opl"]] = 3
        layer[d_eff < mid_inl] = 2
        layer[d_eff < mid_ipl] = 1
        layer[d_eff < b["nfl"]] = 0
        names = ["nerve fibre layer", "ganglion cell and superficial inner plexiform", "deep inner plexiform and superficial inner nuclear", "deep inner nuclear (to the outer border of the outer plexiform)", "deeper"]
        out["by_depth_layer_of_the_design"] = {
            names[k]: {
                "capillaries_by_calibre_mm_per_mm2": float(len2[(layer == k) & ~tree & (diam < 10)].sum() / area),
                "all_vessels_not_drawn_mm_per_mm2": float(len2[(layer == k) & ~tree].sum() / area),
                "share_by_bed_label": {nl.BEDS[bb]: float(len2[(layer == k) & ~tree & (bed == bb)].sum() / max(len2[(layer == k) & ~tree].sum(), 1e-12)) for bb in range(5)},
            }
            for k in range(5)
        }
        out["design_boundaries_um_at_the_centre_of_the_window"] = {key: float(1000 * np.nanmedian(v)) for key, v in b.items()}
        # loops of all the vessels of a layer (drawn or not), the segment given to the layer of its middle
        seg_layer = np.full(net.n_segments, -1)
        ids = np.flatnonzero(near)
        mx, my = (net.x[net.a[ids]] + net.x[net.b[ids]]) / 2, (net.y[net.a[ids]] + net.y[net.b[ids]]) / 2
        bm = bounds(mx, my)
        dm = (net.depth[net.a[ids]] + net.depth[net.b[ids]]) / 2
        if lowered is not None:
            dm = dm - (lowered[net.a[ids]] + lowered[net.b[ids]]) / 2
        lay = np.full(len(ids), 4)
        lay[dm <= bm["opl"]] = 3
        lay[dm < (bm["ipl"] + bm["inl"]) / 2] = 2
        lay[dm < (bm["gcl"] + bm["ipl"]) / 2] = 1
        lay[dm < bm["nfl"]] = 0
        seg_layer[ids] = lay
        for k in range(4):
            chosen = seg_layer == k
            lines = nl.raster(net, chosen, box, PX_LOOP, half_width=0.75 * PX_LOOP)
            areas, share = nl.closed_faces(lines, PX_LOOP)
            row = out["by_depth_layer_of_the_design"][names[k]]
            row["loops_between_centrelines"] = face_stats(areas, share)
            row["loops_wall_to_wall_model_lumens"] = lumen_faces(net, chosen, box, None)
            row["loops_wall_to_wall_8p3um"] = lumen_faces(net, chosen & (net.diameter_um < 10), box, 0.0083) | {"note": "vessels under 10 um only, each drawn 8.3 um wide"}
            cap_layer = chosen & ~net.tree & (net.diameter_um < 10)
            row["lumen_area_fraction_capillaries_model_lumens"] = float(nl.raster(net, cap_layer, box, PX_AREA).mean())
            row["lumen_area_fraction_capillaries_drawn_8p3um"] = float(nl.raster(net, cap_layer, box, PX_AREA, half_width=0.00415).mean())
    return out


def main() -> None:
    designs = sys.argv[1:] or DESIGNS
    path = WORK / "m1.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for design in designs:
        net = nl.load(design, "fovea6_2001")
        import design_layers

        bounds = design_layers.boundaries(design, "fovea6_2001")
        result[design] = {f"{side:g}mm": measure(net, side, bounds) for side in WINDOWS}
        for side in WINDOWS:
            r = result[design][f"{side:g}mm"]
            print(design, side, "all capillaries", round(r["all_beds_capillaries_by_calibre_mm_per_mm2"], 1))
            for name, row in r["beds"].items():
                loops = row.get("loops", {})
                print(
                    f"   {name:18s} cal {row['capillaries_by_calibre_mm_per_mm2']:6.2f} label {row['capillaries_by_label_mm_per_mm2']:6.2f} all {row['all_vessels_not_drawn_mm_per_mm2']:6.2f}"
                    f" | area {100 * row.get('lumen_area_fraction_model_lumens', 0):5.1f}% at8.3 {100 * row.get('lumen_area_fraction_drawn_8p3um', 0):5.1f}%"
                    f" | lumen {row['lumen_um_capillaries_by_calibre']['mean']:.2f}+-{row['lumen_um_capillaries_by_calibre']['sd']:.2f}"
                    f" | loops n {loops.get('loops_counted', 0)} mean {loops.get('mean_um2', float('nan')):.0f} med {loops.get('median_um2', float('nan')):.0f} share {loops.get('share_of_window_in_closed_loops', 0):.2f}"
                    f" | depth {row['depth_um_capillaries']['mean']:.0f}+-{row['depth_um_capillaries']['sd']:.0f}"
                )
    path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
