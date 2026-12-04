"""All measurements of the anatomy judge of round 2 on one network.

    python measure_net.py DESIGN NAME PREFIX OUT.json [--parts a,b,...] [--force]

A network is a prefix in the exchange format (PREFIX_nodes.parquet, PREFIX_segments.parquet,
PREFIX.json). The result is one JSON file with one entry per part; a part that is there is not
measured again (--force measures it again), so the script can be stopped and started.

Parts, and where they are measured
  basic      length per area of each bed in rings about the foveal centre and in the parafoveal
             ring of 0.5 to 1.4 mm, lumens (by bed, by role, shares by calibre), variation over
             tiles of 0.3 mm                                   (fields that hold the fovea)
  nasal      the window of 1 x 1 mm at (2, 0): length, lumens, loops with round 1's rule and with
             the padded raster, closedness                     (fields that hold that window)
  loops      loops of each bed in two windows of 0.8 mm at (+-1.05, 0)   (3 mm fields at the fovea)
  strands    vessels between junctions, junctions and their angles, through vessels, the angle at
             which vessels leave drawn vessels: in the parafoveal ring (fovea fields) and in the
             nasal window where the field holds it
  zone       the avascular zone, the ring round it, densities and directions behind it
  directions direction of the capillaries to the radius, to the way from artery to vein, to the
             axes of the nearest drawn artery and vein
  deep       collecting venules, lobules, inlets of the deep bed, the intermediate bed against it
  free       the capillary-free zone beside drawn vessels by calibre (raw rings, for pooling)
  wiring     blind ends, islands, vessels on no way from an artery to a vein, crossings without a
             junction
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

import netlib as nl
import r2deep
import r2fields as rf
import r2free
import r2graph as rg
import r2wiring
import r2zone
import wiring as wr

NASAL = (2.0, 0.0)
RING = (0.5, 1.4)
ALL_PARTS = ("basic", "nasal", "loops", "strands", "zone", "directions", "deep", "free", "wiring")


def holds(net: nl.Net, x0: float, y0: float, x1: float, y1: float) -> bool:
    cx, cy = net.centre
    half = net.side / 2 + 1e-9
    return (x0 >= cx - half) and (x1 <= cx + half) and (y0 >= cy - half) and (y1 <= cy + half)


def holds_fovea(net: nl.Net) -> bool:
    # the parafoveal ring of 1.4 mm must lie in the field proper
    return holds(net, -RING[1], -RING[1], RING[1], RING[1])


def holds_nasal(net: nl.Net) -> bool:
    return holds(net, NASAL[0] - 0.5, NASAL[1] - 0.5, NASAL[0] + 0.5, NASAL[1] + 0.5)


# ----------------------------------------------------------------------------- basic


def part_basic(net: nl.Net) -> dict:
    out: dict = {}
    p = nl.pieces(net)
    r = np.hypot(p.x, p.y)
    ring = (r >= RING[0]) & (r < RING[1])
    area = np.pi * (RING[1] ** 2 - RING[0] ** 2)
    seg = p.seg
    tree, cap, kind, bed, diam, role = net.tree[seg], net.capillary[seg], net.kind[seg], net.bed[seg], net.diameter_um[seg], net.role[seg]
    beds = {}
    for b in range(5):
        here = ring & (bed == b)
        beds[nl.BEDS[b]] = {
            "capillaries_by_calibre_mm_per_mm2": float(p.len2[here & cap].sum() / area),
            "capillaries_by_label_mm_per_mm2": float(p.len2[here & (kind == 3)].sum() / area),
            "all_vessels_not_drawn_mm_per_mm2": float(p.len2[here & ~tree].sum() / area),
            "lumen_um_capillaries_by_calibre": nl.weighted_stats(diam[here & cap], p.len3[here & cap]),
            "lumen_um_all_not_drawn": nl.weighted_stats(diam[here & ~tree], p.len3[here & ~tree]),
        }
    out["parafoveal_ring_0.5_to_1.4mm"] = {
        "beds": beds,
        "drawn_vessels_mm_per_mm2": float(p.len2[ring & tree].sum() / area),
        "drawn_vessels_under_15um_mm_per_mm2": float(p.len2[ring & tree & (diam < 15)].sum() / area),
        "drawn_vessels_15_to_25um_mm_per_mm2": float(p.len2[ring & tree & (diam >= 15) & (diam < 25)].sum() / area),
        "drawn_vessels_25um_and_more_mm_per_mm2": float(p.len2[ring & tree & (diam >= 25)].sum() / area),
        "all_beds_capillaries_by_calibre_mm_per_mm2": float(p.len2[ring & cap & (bed <= 3)].sum() / area),
    }
    # lumens of everything that is not drawn: what lies between twig and capillary?
    nd = ring & ~tree
    total = p.len3[nd].sum()
    classes = [(0, 5), (5, 6), (6, 7), (7, 8), (8, 10), (10, 12), (12, 15), (15, 20), (20, 100)]
    out["lumen_classes_of_vessels_not_drawn (share of their length, ring)"] = {f"{lo}-{hi}um": float(p.len3[nd & (diam >= lo) & (diam < hi)].sum() / total) for lo, hi in classes}
    out["lumen_classes_of_drawn_vessels (mm per mm2, ring)"] = {f"{lo}-{hi}um": float(p.len2[ring & tree & (diam >= lo) & (diam < hi)].sum() / area) for lo, hi in classes}
    roles = net.meta.get("roles") or []
    by_role = {}
    for k in np.unique(role[ring]):
        m = ring & (role == k)
        name = roles[int(k)] if 0 <= int(k) < len(roles) else str(int(k))
        by_role[name] = {"mm_per_mm2": float(p.len2[m].sum() / area), "length_in_space_mm_per_mm2": float(p.len3[m].sum() / area), "lumen_um": nl.weighted_stats(diam[m], p.len3[m]), "beds": sorted(int(v) for v in np.unique(bed[m])), "kinds": sorted(int(v) for v in np.unique(kind[m]))}
    out["by_role (ring)"] = by_role
    # one lumen along a vessel between junctions? spread of the lumen within a strand over its mean
    del p
    out["rings_about_the_centre"] = rf.radial_profile(net, np.array([0, 100, 200, 300, 400, 500, 600, 800, 1000, 1200, 1400, 1500], float))
    out["tiles_of_0.3mm"] = rf.tile_variation(net, 0.3)
    out["tiles_of_0.15mm"] = rf.tile_variation(net, 0.15)
    return out


# ----------------------------------------------------------------------------- nasal window


def part_nasal(net: nl.Net) -> dict:
    out = {"1mm": rf.window_density(net, NASAL, 1.0), "0.64mm": rf.window_density(net, NASAL, 0.64)}
    window = (NASAL[0] - 0.5, NASAL[1] - 0.5, NASAL[0] + 0.5, NASAL[1] + 0.5)
    out["loops_1mm"] = rf.bed_loops(net, window, beds=(0, 1, 2, 3), radial_from=(0.0, 0.0), round1=True)
    return out


def part_loops(net: nl.Net) -> dict:
    out = {}
    for name, cx in (("nasal of the fovea (0.65 to 1.45 mm)", 1.05), ("temporal of the fovea (-1.45 to -0.65 mm)", -1.05)):
        window = (cx - 0.4, -0.4, cx + 0.4, 0.4)
        out[name] = rf.bed_loops(net, window, beds=(1, 2, 3), radial_from=(0.0, 0.0))
    return out


# ----------------------------------------------------------------------------- strands and junctions


def strand_block(net: nl.Net, st: rg.Strands, jn: rg.Junctions, th: rg.Through, node_bed: np.ndarray, region, area: float) -> dict:
    out: dict = {"beds": {}}
    in_region = region(st.x, st.y)
    capillary = st.lumen_um < 10.0
    for b in (0, 1, 2, 3):
        sel = in_region & capillary & st.whole & ~st.loop & (st.bed == b)
        row: dict = {"vessels_between_junctions": int(sel.sum())}
        if sel.sum() >= 5:
            ok2 = sel & (st.chord2 > 0.005)
            ok3 = sel & (st.chord3 > 0.005)
            tort2 = st.len2[ok2] / st.chord2[ok2]
            tort3 = st.len3[ok3] / st.chord3[ok3]
            row |= {
                "length_um": rg.stats(1000 * st.len3[sel]),
                "share_longer_than_100um": float((st.len3[sel] > 0.1).mean()),
                "share_longer_than_150um": float((st.len3[sel] > 0.15).mean()),
                "share_shorter_than_25um": float((st.len3[sel] < 0.025).mean()),
                "length_over_chord_en_face": rg.stats(tort2),
                "length_over_chord_in_space (round 1's number)": rg.stats(tort3),
                "share_with_length_over_chord_above_1.2": float((tort2 > 1.2).mean()),
                "farthest_point_from_the_chord_um": rg.stats(1000 * st.sag[ok2]),
                "farthest_point_over_chord": rg.stats(st.sag[ok2] / st.chord2[ok2]),
                "turn_deg_per_100um (sum of turns between pieces over length)": float(st.turn[sel].sum() / max(st.len2[sel].sum(), 1e-12) * 0.1),
                "pieces_per_vessel_mean": float(st.pieces[sel].mean()),
            }
        # loops on one node and vessels cut or blind are not in the statistics above
        row["loops_on_one_node"] = int((in_region & (st.bed == b) & st.loop).sum())
        # through vessels of this bed
        tv = th.whole & ~th.closed & (th.bed == b) & (th.lumen_um < 10.0) & region(th.x, th.y)
        if tv.sum() >= 5:
            okc = tv & (th.chord2 > 0.005)
            row["through_vessels"] = {
                "count": int(tv.sum()),
                "length_um": rg.stats(1000 * th.len3[tv]),
                "length_um_weighted_by_length (the vessel a random place lies on)": rg.stats(1000 * th.len3[tv], th.len3[tv]),
                "vessels_between_junctions_in_one": rg.stats(th.strands[tv]),
                "share_of_length_in_through_vessels_longer_than_200um": float(th.len3[tv & (th.len3 > 0.2)].sum() / max(th.len3[tv].sum(), 1e-12)),
                "length_over_chord": rg.stats(th.len3[okc] / th.chord2[okc]),
            }
        out["beds"][nl.BEDS[b]] = row
    # all vessels that are not drawn, as round 1 took them
    sel = in_region & st.whole & ~st.loop
    ok3 = sel & (st.chord3 > 0.005)
    out["all_vessels_not_drawn"] = {
        "vessels_between_junctions": int(sel.sum()),
        "length_um": rg.stats(1000 * st.len3[sel]),
        "length_over_chord_in_space_mean": float((st.len3[ok3] / st.chord3[ok3]).mean()) if ok3.any() else None,
    }
    # junctions
    jx, jy = net.x[jn.node], net.y[jn.node]
    jr = region(jx, jy)
    jbed = node_bed[jn.node]
    rows: dict = {}
    for name, pick in (("all", jr), ("superficial", jr & (jbed == 1)), ("intermediate", jr & (jbed == 2)), ("deep", jr & (jbed == 3)), ("nerve fibre layer", jr & (jbed == 0)), ("where labels meet", jr & (jbed < 0))):
        if pick.sum() < 5:
            rows[name] = {"junctions": int(pick.sum())}
            continue
        three = pick & (jn.degree == 3) & np.isfinite(jn.largest)
        rows[name] = {
            "junctions": int(pick.sum()),
            "per_mm2": float(pick.sum() / area),
            "share_with_four_or_more_vessels": float((jn.degree[pick] >= 4).mean()),
            "share_with_five_or_more_vessels": float((jn.degree[pick] >= 5).mean()),
            "of_three: widest_angle_deg": rg.stats(jn.largest[three]),
            "of_three: share_with_two_branches_straight_on (150 deg or more)": float((jn.largest[three] >= 150).mean()) if three.any() else None,
            "of_three: smallest_angle_deg": rg.stats(jn.smallest[three]),
            "of_three: share_with_a_branch_at_less_than_45deg": float((jn.smallest[three] < 45).mean()) if three.any() else None,
            "of_three: share_like_a_Y (no angle above 150 and none below 60)": float(((jn.largest[three] < 150) & (jn.smallest[three] >= 60)).mean()) if three.any() else None,
        }
    out["junctions_off_the_drawn_vessels"] = rows
    # vessels that leave drawn vessels
    lx, ly = net.x[jn.leave_node], net.y[jn.leave_node]
    lr = region(lx, ly)
    leave: dict = {}
    for name, pick in (
        ("arteries under 15 um", lr & (jn.leave_kind == 1) & (jn.leave_lumen_um < 15)),
        ("arteries of 15 um and more", lr & (jn.leave_kind == 1) & (jn.leave_lumen_um >= 15)),
        ("veins under 15 um", lr & (jn.leave_kind == 2) & (jn.leave_lumen_um < 15)),
        ("veins of 15 um and more", lr & (jn.leave_kind == 2) & (jn.leave_lumen_um >= 15)),
    ):
        leave[name] = {"vessels_per_mm2": float(pick.sum() / area), "angle_to_the_axis_deg": rg.stats(jn.leave_angle[pick]), "share_under_60deg": float((jn.leave_angle[pick] < 60).mean()) if pick.any() else None}
    out["vessels_that_leave_a_drawn_vessel (angle en face to its axis, 0 along, 90 across)"] = leave
    # nodes of drawn vessels at which two or more vessels hang at one point
    on_tree = jn_on_tree_counts(net)
    hx = region(net.x, net.y)
    out["places_on_drawn_vessels"] = {"with_one_vessel_per_mm2": float((hx & (on_tree == 1)).sum() / area), "with_two_or_more_at_one_point_per_mm2": float((hx & (on_tree >= 2)).sum() / area)}
    return out


def jn_on_tree_counts(net: nl.Net) -> np.ndarray:
    """Per node of a drawn vessel: how many segments that are not drawn hang on it (0 elsewhere)."""
    tree_degree = np.bincount(np.concatenate([net.a[net.tree], net.b[net.tree]]), minlength=net.n_nodes)
    other = ~net.tree
    other_degree = np.bincount(np.concatenate([net.a[other], net.b[other]]), minlength=net.n_nodes)
    return np.where(tree_degree > 0, other_degree, 0)


def part_strands(net: nl.Net) -> dict:
    w = wr.read(net)
    inc = rg.Incidence(net)
    st = rg.strand_table(net, w, inc)
    cx, cy = net.centre
    half = net.side / 2
    node_in = (np.abs(net.x - cx) <= half) & (np.abs(net.y - cy) <= half)
    jn = rg.junction_table(net, w, inc, node_mask=node_in)
    th = rg.through_vessels(net, st, jn, inc)
    lo = np.full(net.n_nodes, 9)
    hi = np.full(net.n_nodes, -1)
    for end in (net.a, net.b):
        np.minimum.at(lo, end, net.bed)
        np.maximum.at(hi, end, net.bed)
    node_bed = np.where(lo == hi, lo, -1)
    out: dict = {}
    if holds_fovea(net):
        region = lambda x, y: (np.hypot(x, y) >= RING[0]) & (np.hypot(x, y) < RING[1])  # noqa: E731
        out["parafoveal_ring_0.5_to_1.4mm"] = strand_block(net, st, jn, th, node_bed, region, np.pi * (RING[1] ** 2 - RING[0] ** 2))
    if holds_nasal(net):
        region = lambda x, y: (np.abs(x - NASAL[0]) <= 0.5) & (np.abs(y - NASAL[1]) <= 0.5)  # noqa: E731
        out["nasal_window_1mm"] = strand_block(net, st, jn, th, node_bed, region, 1.0)
    # lumen along a vessel between junctions: spread within a vessel over the spread between vessels
    seg = np.flatnonzero(~net.tree)
    row = st.row_of_segment[seg]
    weight = net.length3[seg]
    mean = st.lumen_um[row]
    within = np.bincount(row, weight * (net.diameter_um[seg] - mean) ** 2, len(st.ids)) / np.maximum(st.len3, 1e-12)
    capillary = (st.lumen_um < 10) & st.whole & np.isin(st.bed, (1, 2, 3)) & (np.abs(st.x - cx) <= half) & (np.abs(st.y - cy) <= half)
    out["lumen_along_a_vessel_between_junctions (capillaries of beds 1 to 3, field proper)"] = {
        "sd_within_a_vessel_um (root mean square)": float(np.sqrt(np.average(within[capillary], weights=st.len3[capillary]))),
        "sd_between_vessels_um": float(np.sqrt(np.average((st.lumen_um[capillary] - np.average(st.lumen_um[capillary], weights=st.len3[capillary])) ** 2, weights=st.len3[capillary]))),
        "share_of_vessels_with_one_lumen_throughout": float((within[capillary] < 1e-10).mean()),
    }
    return out


# ----------------------------------------------------------------------------- the rest


def part_zone(net: nl.Net) -> dict:
    w = wr.read(net)
    st = rg.strand_table(net, w)
    out = r2zone.measure(net, st)
    out.pop("_region", None)
    return out


def part_directions(net: nl.Net) -> dict:
    zone_distance = None
    if holds_fovea(net):
        import fovea as fv

        mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
        near = nl.in_box(mx, my, (0.0, 0.0), 2 * fv.HALF + 0.9)
        region, _ = fv.zone_region(net, near)
        if region is not None:
            zone_distance = r2zone.zone_distance_function(region)
    out = rf.directions(net, (0.0, 0.0), zone_distance)
    st = rg.strand_table(net, wr.read(net))
    out["local_order"] = rf.local_order(net, st.row_of_segment)
    return out


def part_deep(net: nl.Net) -> dict:
    return r2deep.measure(net)


def part_free(net: nl.Net) -> dict:
    return r2free.measure(net, ((0.0, 0.0), 0.7) if holds_fovea(net) else None)


def part_wiring(net: nl.Net) -> dict:
    w = wr.read(net)
    st = rg.strand_table(net, w)
    return {
        "ends_and_islands": r2wiring.ends_and_islands(net),
        "both_sides": r2wiring.both_sides(net, st),
        "crossings_without_a_junction": r2wiring.crossings_without_junction(net),
        "lumens_side_by_side": r2wiring.lumens_side_by_side(net, st),
    }


PARTS = {
    "basic": (part_basic, holds_fovea),
    "nasal": (part_nasal, holds_nasal),
    "loops": (part_loops, lambda net: holds_fovea(net) and holds(net, -1.45, -0.4, 1.45, 0.4)),
    "strands": (part_strands, lambda net: holds_fovea(net) or holds_nasal(net)),
    "zone": (part_zone, holds_fovea),
    "directions": (part_directions, holds_fovea),
    "deep": (part_deep, holds_fovea),
    "free": (part_free, lambda net: True),
    "wiring": (part_wiring, lambda net: True),
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("design")
    parser.add_argument("name")
    parser.add_argument("prefix")
    parser.add_argument("out")
    parser.add_argument("--parts", default=",".join(ALL_PARTS))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    path = Path(args.out)
    result = json.loads(path.read_text()) if path.exists() else {}
    net = nl.load(args.design, args.name, args.prefix)
    result["network"] = {"design": args.design, "name": args.name, "prefix": str(args.prefix), "seed": net.meta.get("seed"), "field": net.meta.get("field"), "nodes": net.n_nodes, "segments": net.n_segments}
    for part in args.parts.split(","):
        function, applies = PARTS[part]
        if part in result and not args.force:
            continue
        if not applies(net):
            result[part] = {"not_measured": "the field does not hold the region of this part"}
            continue
        start = time.time()
        result[part] = nl.rounded(function(net), 5)
        result[part]["seconds"] = round(time.time() - start, 1)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, indent=1) + "\n")
        print(f"{args.design} {args.name} {part}: {result[part]['seconds']} s", flush=True)
    path.write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
