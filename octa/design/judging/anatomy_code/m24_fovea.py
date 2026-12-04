"""Measurements 2 and 4. Capillary length per area about the fovea, and the avascular zone.

Targets (plexuses_verified.md): length per area 30.3 to 34.0 per mm in a band of 0.15 degrees
(45 um) at the edge of the zone (Tam 2010, one layer); 35 at 300 to 400 um and 46 at 400 to
800 um from the centre, 42.0 +- 4.2 over 300 to 800 um (Pinhas 2014, one superficial focus);
38.0 and 36.4 from the edge to 500 and 750 um from the centre (Popovic 2011). Zone: area
0.278 +- 0.101 mm2 (median 0.270, 0.073 to 0.659), acircularity 1.19 +- 0.095 (manual) and
1.13 to 1.14 (device), axis ratio 1.19 +- 0.12 (Linderman 2018); effective diameter 614 to
633 um; by bed, largest fitting circle 515, 522, 740 um (Bonnin 2024); ring densities from
the edge in 200 um rings, the first 0.78 of the plateau (Rosen 2019).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import fovea as fv
import netlib as nl
from paths import DESIGN, DESIGNS, WORK

BANDS = [(0, 45), (0, 100), (0, 200), (200, 400), (400, 600), (600, 800), (800, 1000)]
RINGS = [(300, 400), (400, 800), (300, 800), (0, 500), (0, 750), (500, 1000), (1000, 1400)]


def measure(net: nl.Net) -> dict:
    out: dict = {}
    near = nl.in_box((net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2, (0.0, 0.0), 2 * fv.HALF + 0.9)
    everything = near.copy()
    region, info = fv.zone_region(net, everything)
    out["zone_all_vessels"] = info
    if region is None:
        region, info = fv.zone_region(net, everything, gap=0.02)
        out["zone_all_vessels_gaps_under_20um_closed"] = info
        if region is None:
            return out
        out["zone_all_vessels_gaps_under_20um_closed"] |= fv.zone_measures(region)
    else:
        out["zone_all_vessels"] |= fv.zone_measures(region)
        region20, info20 = fv.zone_region(net, everything, gap=0.02)
        out["zone_all_vessels_gaps_under_20um_closed"] = info20 | (fv.zone_measures(region20) if region20 is not None else {})
    # the nearest vessel to the foveal centre
    p = nl.pieces(net, near)
    r = np.hypot(p.x, p.y)
    k = int(np.argmin(r))
    out["nearest_vessel_to_foveal_centre"] = {
        "distance_um": float(1000 * r[k]),
        "bed": int(net.bed[p.seg[k]]),
        "kind": int(net.kind[p.seg[k]]),
        "lumen_um": float(net.diameter_um[p.seg[k]]),
        "drawn_vessel": bool(net.tree[p.seg[k]]),
    }
    # zones of the single beds (largest circle that fits, Bonnin 2024)
    by_bed = {}
    for name, chosen in {
        "superficial (beds 0 and 1 with the drawn vessels)": near & np.isin(net.bed, (0, 1)),
        "intermediate": near & (net.bed == 2),
        "deep": near & (net.bed == 3),
        "superficial capillaries only (no drawn vessel)": near & np.isin(net.bed, (0, 1)) & ~net.tree,
        "capillaries by label of all beds (kind 3)": near & (net.kind == 3),
    }.items():
        reg, inf = fv.zone_region(net, chosen)
        if reg is None:
            reg, inf = fv.zone_region(net, chosen, gap=0.02)
        row = dict(inf)
        if reg is not None:
            m = fv.zone_measures(reg)
            row |= {key: m[key] for key in ("area_mm2", "effective_diameter_um", "largest_inscribed_circle_um", "axis_ratio")}
            row["acircularity_2um"] = m["outline_2um"].get("acircularity")
        by_bed[name] = row
    out["zones_by_bed"] = by_bed
    # which bed makes the outline: bed of the vessels within 6 um of the zone
    from scipy import ndimage

    d_out = ndimage.distance_transform_edt(~region) * fv.PX
    n = region.shape[0]
    i = np.clip(np.floor((p.x + fv.HALF) / fv.PX).astype(int), 0, n - 1)
    j = np.clip(np.floor((p.y + fv.HALF) / fv.PX).astype(int), 0, n - 1)
    inside_raster = (np.abs(p.x) < fv.HALF) & (np.abs(p.y) < fv.HALF)
    on_ring = inside_raster & (d_out[j, i] <= 0.004)
    ring_len = p.len2[on_ring].sum()
    out["terminal_ring"] = {
        "length_mm": float(ring_len),
        "share_by_bed": {nl.BEDS[b]: float(p.len2[on_ring & (net.bed[p.seg] == b)].sum() / max(ring_len, 1e-12)) for b in range(5)},
        "share_drawn_vessels": float(p.len2[on_ring & net.tree[p.seg]].sum() / max(ring_len, 1e-12)),
        "lumen_um": nl.weighted_stats(net.diameter_um[p.seg][on_ring], p.len2[on_ring]),
        "depth_um": {key: 1000 * v for key, v in nl.weighted_stats(p.depth[on_ring], p.len2[on_ring]).items()},
    }
    # densities
    cap = net.capillary[p.seg]
    bed = net.bed[p.seg]
    weights = {
        "all_vessels": p.len2,
        "capillaries_all_beds": np.where(cap, p.len2, 0.0),
        "capillaries_by_label_all_beds": np.where(net.kind[p.seg] == 3, p.len2, 0.0),
        "drawn_vessels": np.where(net.tree[p.seg], p.len2, 0.0),
    } | {f"capillaries_{nl.BEDS[b]}": np.where(cap & (bed == b), p.len2, 0.0) for b in range(5)}
    weights["superficial_slab_all_vessels (beds 0, 1 and drawn)"] = np.where(np.isin(bed, (0, 1)), p.len2, 0.0)
    out["bands_from_the_outline"] = fv.band_density(net, region, p, weights, BANDS)
    out["rings_about_the_centre"] = fv.annulus_density(p, weights, RINGS)
    # edge to 500 and 750 um from the centre (Popovic 2011)
    yy, xx = np.mgrid[0:n, 0:n]
    rr = np.hypot((xx + 0.5) * fv.PX - fv.HALF, (yy + 0.5) * fv.PX - fv.HALF)
    piece_in_zone = np.zeros(len(p.x), bool)
    piece_in_zone[inside_raster] = region[j[inside_raster], i[inside_raster]]
    edge = {}
    for limit in (0.5, 0.75):
        area = ((rr < limit) & ~region).sum() * fv.PX**2
        pick = (r < limit) & ~piece_in_zone
        edge[f"edge_to_{int(1000 * limit)}um"] = {"area_mm2": float(area)} | {name: float(w[pick].sum() / area) for name, w in weights.items()}
    out["from_the_outline_to_a_radius"] = edge
    # the outline that the design declares
    polygon = fv.polygon_from_meta(net.meta)
    if polygon is not None:
        inside = fv.points_in_polygon(p.x, p.y, polygon)
        depth_in = np.zeros(len(p.x))
        depth_in[inside] = fv.distance_inside_polygon(p.x[inside], p.y[inside], polygon)
        deep = inside & (depth_in > 0.003)
        declared_area = fv.polygon_area(polygon)
        out["declared_outline"] = {
            "area_mm2": declared_area,
            "points": int(len(polygon)),
            "measured_over_declared_area": float(out.get("zone_all_vessels", {}).get("area_mm2", np.nan) / declared_area) if out.get("zone_all_vessels", {}).get("area_mm2") else None,
            "vessel_length_inside_mm": float(p.len2[inside].sum()),
            "vessel_length_more_than_3um_inside_mm": float(p.len2[deep].sum()),
            "deepest_vessel_inside_um": float(1000 * depth_in.max()),
            "capillary_length_more_than_3um_inside_mm": float(p.len2[deep & cap].sum()),
            "by_bed_more_than_3um_inside_mm": {nl.BEDS[b]: float(p.len2[deep & (bed == b)].sum()) for b in range(5)},
            "drawn_vessel_length_more_than_3um_inside_mm": float(p.len2[deep & net.tree[p.seg]].sum()),
        }
    return out


def main() -> None:
    path = WORK / "m24.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    args = sys.argv[1:]
    designs = [a for a in args if a in DESIGNS] or DESIGNS
    for design in designs:
        result.setdefault(design, {})
        for name in ("fovea3_2001", "fovea3_57", "fovea6_2001"):
            net = nl.load(design, name)
            result[design][name] = measure(net)
            z = result[design][name].get("zone_all_vessels", {})
            z20 = result[design][name].get("zone_all_vessels_gaps_under_20um_closed", {})
            print(design, name, "closed", z.get("closed"), "area", z.get("area_mm2"), "acirc", z.get("outline_2um", {}).get("acircularity"), z.get("outline_10um", {}).get("acircularity"), "axis", z.get("axis_ratio"), "| gaps closed: area", z20.get("area_mm2"))
            print("    declared", result[design][name].get("declared_outline"))
            print("    ring", result[design][name].get("terminal_ring"))
            for key, row in result[design][name].get("bands_from_the_outline", {}).items():
                print("    band", key, {k: round(v, 1) for k, v in row.items() if k != "area_mm2"})
            for key, row in result[design][name].get("rings_about_the_centre", {}).items():
                print("    ring", key, {k: round(v, 1) for k, v in row.items()})
    path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
