"""The holes in the terms of the papers of the coordinator's note of 12:34, measured on the networks (6 mm at the fovea).

    python jd_holes.py EYE OUT.json OUT.npz NAME=PREFIX [NAME=PREFIX ...]     NAME: delivered, bedfirst (order B), after (order A)

The papers measure pictures; here two things are measured and both are given: THE GRAPH (centre lines one pixel of
4 um wide, drawn vessels as wide as their lumen) and A DRAWN MASK in which every vessel is as wide as a picture would
show it (lumen + 15 um: every vessel that is not drawn 21 um wide, a drawn vessel its lumen + 15 um). No instrument, no
noise, no threshold, no capillary left out for slow blood. I read none of the papers: their numbers and rules are the
coordinator's.

VIEWS, by depth (the middle of a piece against the layer file of the network):
  bed1   the superficial bed alone (pieces that are not drawn, bed 1) and the drawn vessels
  slab   a device's superficial slab, inner limiting membrane to the boundary of the inner plexiform and the inner
         nuclear layer: every vessel above that boundary (bed 0 where the network has one, bed 1, the upper level of
         the intermediate bed, the upper parts of vessels between beds, the drawn vessels)
  slab15 the same to 15 um below that boundary (the slab of Krawitz and others): bed 0, bed 1, nearly all of the
         intermediate bed
  all    every vessel (one projection through all beds)
For ORDER A, which has no bed of the nerve fibre layer yet, each slab is also given with the pieces of round 1's bed
0 of the order-B network laid over it ("after+bed0": a PROBE, no model: an upper limit of what a bed laid afterwards
could add; the mended bed is another bed).

MEASURES
  deficits (Jeremic and others 2025): connected regions farther than 30 um from the nearest centre line; the lumens of
    drawn vessels of 25 um and more left out of the area; the avascular zone is IN. By region (circles of 1, 3 and 6 mm
    diameter about the fovea, four quadrants; nasal is towards the nerve head) and for the 6 x 6 mm square: the share
    beyond 30 um, deficits per mm2, the mean of the ten largest (a deficit that lies in two regions counts in each with
    the part it has there).
  spaces (Terada and others 2022): closed spaces between vessels with their centre within 1 mm of the fovea, the space
    of the avascular zone left out: number, mean area, the largest, how many above 0.03 mm2.
  by distance (Krawitz and others 2018): mean area and mean width (minor axis of the ellipse of equal moments) of the
    spaces by the distance of their centre from the margin of the space of the avascular zone, in rings of 100 um.
  ten largest (Schottenhamml and others 2016): the mean of the ten and of the twenty largest spaces with their centre
    within 0.75 mm of the fovea, the space of the zone left out.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.interpolate import RegularGridInterpolator

import jd_gaps as G

H = G.H
CAP_HALF = 0.0105  # mm: half the width of a vessel that is not drawn in the mask "as a picture would show it" (6 um of lumen + 15 um)
BLUR_HALF = 0.0075  # mm: what the picture adds on either side of a drawn lumen


def load(prefix: str) -> dict:
    net = G.load(prefix)
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet", columns=["depth"])
    seg = pd.read_parquet(f"{prefix}_segments.parquet", columns=["a", "b"])
    depth = nodes["depth"].to_numpy(float)
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    net["depth"] = 0.5 * (depth[a] + depth[b])
    layers = np.load(f"{prefix}_layers.npz")
    f = RegularGridInterpolator((layers["y"].astype(float), layers["x"].astype(float)), layers["z_ipl_inl"].astype(float), bounds_error=False, fill_value=None)
    mx, my = 0.5 * (net["xa"] + net["xb"]), 0.5 * (net["ya"] + net["yb"])
    net["below_ipl"] = net["depth"] - f(np.column_stack([my, mx]))  # mm below the boundary of IPL and INL (negative: above)
    return net


def labelled(free: np.ndarray, grid: G.Grid, moments: bool) -> dict:
    """The closed spaces of a mask: area, centre, minor axis; the label image is returned too."""
    label, count = ndimage.label(free)
    index = np.arange(1, count + 1)
    edge = np.zeros(count + 1, bool)
    for line in (label[0], label[-1], label[:, 0], label[:, -1]):
        edge[np.unique(line)] = True
    size = np.bincount(label.ravel(), minlength=count + 1)[1:].astype(float)
    sx = ndimage.sum_labels(grid.px, label, index) / np.maximum(size, 1)
    sy = ndimage.sum_labels(grid.py, label, index) / np.maximum(size, 1)
    out = dict(label=label, area=size * H * H, x=sx, y=sy, open=edge[1:])
    if moments:
        sxx = ndimage.sum_labels(grid.px**2, label, index) / np.maximum(size, 1) - sx**2 + H * H / 12
        syy = ndimage.sum_labels(grid.py**2, label, index) / np.maximum(size, 1) - sy**2 + H * H / 12
        sxy = ndimage.sum_labels(grid.px * grid.py, label, index) / np.maximum(size, 1) - sx * sy
        low = 0.5 * (sxx + syy) - np.sqrt(np.maximum(0.25 * (sxx - syy) ** 2 + sxy**2, 0.0))
        out["minor"] = 4.0 * np.sqrt(np.maximum(low, 0.0))
    return out


def main() -> None:
    eye, out_json, out_npz = sys.argv[1], sys.argv[2], sys.argv[3]
    prefixes = dict(arg.split("=", 1) for arg in sys.argv[4:] if "=" in arg)
    order = [k for k in ("delivered", "bedfirst", "after") if k in prefixes]
    nets = {k: load(prefixes[k]) for k in order}
    meta = nets["after"]["meta"]
    grid = G.Grid(meta)
    r = np.hypot(grid.px, grid.py)
    angle = np.arctan2(grid.py, grid.px)
    quadrant = {"nasal": np.abs(angle) <= np.pi / 4, "temporal": np.abs(angle) >= 3 * np.pi / 4, "superior": (angle > np.pi / 4) & (angle < 3 * np.pi / 4), "inferior": (angle < -np.pi / 4) & (angle > -3 * np.pi / 4)}
    regions = {"whole image (6 x 6 mm)": grid.window(0.0, 0.0, 6.0), "centre (1 mm circle)": r < 0.5}
    for name, lo, hi in (("inner ring", 0.5, 1.5), ("outer ring", 1.5, 3.0)):
        for q, mask in quadrant.items():
            regions[f"{name} {q}"] = (r >= lo) & (r < hi) & mask
    after = nets["after"]
    drawn = after["role"] == 0
    lumen = grid.lumens(after, drawn)
    lumen_large = grid.lumens(after, drawn & (2000 * after["radius"] >= G.LARGE_UM))
    drawn_lines = grid.lines(after, drawn)
    d_drawn_lines = ndimage.distance_transform_edt(~drawn_lines) * H
    wide_drawn = (ndimage.distance_transform_edt(~lumen) * H) <= BLUR_HALF
    centre_pixel = (int((0.0 - grid.y0) / H), int((0.0 - grid.x0) / H))

    def pieces(net: dict, view: str) -> np.ndarray:
        nd = net["role"] != 0
        if view == "bed1":
            return nd & (net["bed"] == 1)
        if view == "slab":
            return nd & (net["below_ipl"] < 0.0)
        if view == "slab15":
            return nd & (net["below_ipl"] < 0.015)
        return nd

    bed0 = None
    if "bedfirst" in nets:
        nb = nets["bedfirst"]
        bed0 = grid.lines(nb, (nb["role"] != 0) & (nb["bed"] == 0))
    result: dict = {"eye": int(eye), "states": order, "grid_um": 1000 * H, "views": {}}
    tables: dict[str, np.ndarray] = {}
    for view in ("bed1", "slab", "slab15", "all"):
        block: dict = {}
        states = [(k, grid.lines(nets[k], pieces(nets[k], view))) for k in order]
        if view != "bed1" and bed0 is not None:
            states.append(("after+bed0", dict(states)["after"] | bed0))
        for state, lines in states:
            row: dict = {"mm_of_centre_line_in_the_6mm_field (about)": round(float((lines & regions["whole image (6 x 6 mm)"]).sum() * H), 1)}
            d_lines = ndimage.distance_transform_edt(~lines) * H
            if view in ("bed1", "slab", "slab15"):
                # ---- deficits: farther than 30 um from every centre line
                deficit = (np.minimum(d_lines, d_drawn_lines) > 0.030) & ~lumen_large
                label, count = ndimage.label(deficit)
                table = {}
                for rname, region in regions.items():
                    area = float((region & ~lumen_large).sum() * H * H)
                    sizes = np.bincount(label[region & deficit], minlength=count + 1)[1:] * H * H
                    sizes = np.sort(sizes[sizes > 0])[::-1]
                    table[rname] = {"share_beyond_30um_%": round(100 * float(sizes.sum() / area), 3), "deficits_per_mm2": round(float(len(sizes) / area), 2),
                                    "mean_of_the_ten_largest_um2": round(1e6 * float(sizes[:10].mean()), 0) if len(sizes) else 0.0, "largest_um2": round(1e6 * float(sizes[0]), 0) if len(sizes) else 0.0,
                                    "deficits_above_28000um2": int((sizes > 0.028).sum())}
                row["deficits"] = table
                # the largest deficits outside the centre, with their place (whole image)
                sizes_all = np.bincount(label.ravel(), minlength=count + 1)[1:] * H * H
                cx_ = ndimage.sum_labels(grid.px, label, np.arange(1, count + 1)) / np.maximum(sizes_all / (H * H), 1)
                cy_ = ndimage.sum_labels(grid.py, label, np.arange(1, count + 1)) / np.maximum(sizes_all / (H * H), 1)
                outside = (np.hypot(cx_, cy_) >= 0.5) & (np.abs(cx_) <= 3.0) & (np.abs(cy_) <= 3.0)
                top = np.argsort(-np.where(outside, sizes_all, 0.0))[:5]
                row["five_largest_deficits_outside_the_centre (um2, x, y)"] = [[round(1e6 * float(sizes_all[i])), round(float(cx_[i]), 2), round(float(cy_[i]), 2)] for i in top if outside[i]]
            for mask_name, vessels in (("graph", lines | lumen), ("picture", (d_lines <= CAP_HALF) | wide_drawn)):
                sp = labelled(~vessels, grid, moments=view in ("bed1", "slab15"))
                zone_label = int(sp["label"][centre_pixel])
                keep = ~sp["open"]
                if zone_label > 0:
                    keep[zone_label - 1] = False
                    to_zone = ndimage.distance_transform_edt(sp["label"] != zone_label) * H
                    dist = ndimage.mean(to_zone, sp["label"], np.arange(1, len(sp["area"]) + 1))
                else:
                    dist = np.hypot(sp["x"], sp["y"])
                rr = np.hypot(sp["x"], sp["y"])
                item: dict = {"space_of_the_zone_mm2": round(float(sp["area"][zone_label - 1]), 4) if zone_label > 0 else None}
                m = keep & (rr < 1.0)
                item["within_1mm_of_the_fovea"] = {"spaces": int(m.sum()), "mean_area_um2": round(1e6 * float(sp["area"][m].mean())) if m.any() else None, "largest_mm2": round(float(sp["area"][m].max()), 4) if m.any() else None,
                                                   "next_three_mm2": np.sort(sp["area"][m])[::-1][1:4].round(4).tolist(), "above_0.03mm2": int((sp["area"][m] > 0.03).sum()), "above_0.02mm2": int((sp["area"][m] > 0.02).sum())}
                m = keep & (rr < 0.75)
                big = np.sort(sp["area"][m])[::-1]
                item["within_0.75mm"] = {"mean_of_the_ten_largest_mm2": round(float(big[:10].mean()), 4) if len(big) else None, "mean_of_the_twenty_largest_mm2": round(float(big[:20].mean()), 4) if len(big) else None, "largest_mm2": round(float(big[0]), 4) if len(big) else None}
                m6 = keep & (np.abs(sp["x"]) <= 3.0) & (np.abs(sp["y"]) <= 3.0)
                item["in_the_6mm_field"] = {"spaces": int(m6.sum()), "above_0.03mm2": int((sp["area"][m6] > 0.03).sum()), "above_0.05mm2": int((sp["area"][m6] > 0.05).sum()), "largest_mm2": round(float(sp["area"][m6].max()), 4) if m6.any() else None,
                                            "mean_of_the_ten_largest_mm2": round(float(np.sort(sp["area"][m6])[::-1][:10].mean()), 4) if m6.any() else None}
                if "minor" in sp:
                    rings = {}
                    for lo in range(0, 1000, 100):
                        mk = keep & (dist >= lo / 1000) & (dist < (lo + 100) / 1000)
                        if mk.sum() >= 3:
                            rings[f"{lo}-{lo + 100}um"] = [int(mk.sum()), round(1e6 * float(sp["area"][mk].mean())), round(1e3 * float(sp["minor"][mk].mean()), 1)]
                    mk = keep & (dist >= 0.6) & (dist < 1.0)
                    item["by_distance_from_the_margin (spaces, mean area um2, mean width um)"] = rings
                    item["600_to_1000um"] = [int(mk.sum()), round(1e6 * float(sp["area"][mk].mean())) if mk.any() else None, round(1e3 * float(sp["minor"][mk].mean()), 1) if mk.any() else None]
                    sel = keep & (dist < 1.0)
                    for column, values in (("area", sp["area"]), ("minor", sp["minor"]), ("dist", dist)):
                        tables[f"{view}|{state}|{mask_name}|{column}"] = values[sel].astype(np.float32)
                row[mask_name] = item
            block[state] = row
        result["views"][view] = block
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(json.dumps(result, indent=1) + "\n")
    np.savez_compressed(out_npz, **tables)
    for view in ("bed1", "slab"):
        for state, row in result["views"][view].items():
            d = row["deficits"]
            print("holes eye", eye, view, state, "| whole", d["whole image (6 x 6 mm)"]["share_beyond_30um_%"], "% ten largest", d["whole image (6 x 6 mm)"]["mean_of_the_ten_largest_um2"], "| outer temporal", d["outer ring temporal"]["share_beyond_30um_%"],
                  d["outer ring temporal"]["mean_of_the_ten_largest_um2"], "| inner nasal", d["inner ring nasal"]["share_beyond_30um_%"], "| picture, within 1 mm:", row["picture"]["within_1mm_of_the_fovea"])


if __name__ == "__main__":
    main()
