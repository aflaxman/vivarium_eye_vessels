"""The holes of a 6 mm field in the terms of the published numbers (the coordinator's notes of 11:16 and 12:34 in octa/round3/dead),
for up to four networks of one field, with the bed of the nerve fibre layer IN every view by depth (the judge of stage "both").

    python jb_holes.py EYE OUT.json OUT.npz [--draw DIR] NAME=PREFIX [NAME=PREFIX ...]      e.g. D=... A=... F=...

The rasteriser (jd_gaps.Grid: a grid of 4 um over what the field saves), the reader with the depth against the layer file
(jd_holes.load) and the labeller of closed spaces (jd_holes.labelled) are those of the judge of the removal, imported unchanged
from my snapshot of its code (code_d), so that a number here and a number there are the same measurement. What is mine: the
views with bed 0, the view "slab10", the largest circles, the places of the large holes, the cuts counted, the drawing.

VIEWS (the middle of a piece against the layer file; the drawn vessels are in every view with their lumen):
  bed1    the superficial bed alone: pieces that are not drawn and carry the label bed 1
  slab10  inner limiting membrane to 10 um ABOVE the boundary of the inner plexiform and the inner nuclear layer
  slab    ... to that boundary (the device's superficial slab of Jeremic and of Terada as the note gives them)
  slab15  ... to 15 um below it (Krawitz)
  all     every vessel (one projection: Schottenhamml)
TWO MASKS: "graph" (centre lines one pixel wide, drawn vessels their lumen) and "picture" (every vessel that is not drawn 21 um
wide = 6 um of lumen + 15 um, a drawn vessel its lumen + 15 um). No instrument, no noise, no threshold, no capillary lost to slow blood.

MEASURES
  gap        the largest circle with its centre in the 6 x 6 mm field that holds no vessel of the view and no barred place (the inside
             of the declared outline of the avascular zone; the nerve head). Sleeves are not barred. The three largest that do not overlap.
  deficits   (Jeremic 2025; Chen 2021) regions farther than 30 um from the nearest centre line (drawn centre lines too); the lumens of
             drawn vessels of 25 um and more left out of the area; the zone is IN. Nine regions and the square.
  spaces     (Terada 2022) closed spaces between vessels, the space of the zone left out: within 1 mm of the fovea and in the whole
             field; how many above 0.03 mm2 and where.
  by distance from the margin of the space of the zone (Krawitz 2018): per space area, minor axis, distance (saved to the npz).
  ten largest within 0.75 mm (Schottenhamml 2016)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import jd_gaps as G
import jd_holes as HH

H = G.H
CAP_HALF, BLUR_HALF = HH.CAP_HALF, HH.BLUR_HALF
VIEWS = ("bed1", "slab10", "slab", "slab15", "all")


def where(x: float, y: float) -> str:
    r = float(np.hypot(x, y))
    ang = np.arctan2(y, x)
    q = "nasal" if abs(ang) <= np.pi / 4 else "temporal" if abs(ang) >= 3 * np.pi / 4 else "superior" if ang > 0 else "inferior"
    ring = "centre" if r < 0.5 else "inner ring" if r < 1.5 else "outer ring" if r < 3.0 else "corner"
    return f"{ring} {q}"


def pieces(net: dict, view: str) -> np.ndarray:
    nd = net["role"] != 0
    if view == "bed1":
        return nd & (net["bed"] == 1)
    if view == "slab10":
        return nd & (net["below_ipl"] < -0.010)
    if view == "slab":
        return nd & (net["below_ipl"] < 0.0)
    if view == "slab15":
        return nd & (net["below_ipl"] < 0.015)
    return nd


def circles(dist: np.ndarray, window: np.ndarray, grid: G.Grid, count: int = 3) -> list[list[float]]:
    d = np.where(window, dist, -1.0)
    out = []
    for _ in range(count):
        at = np.unravel_index(int(np.argmax(d)), d.shape)
        rad = float(d[at])
        if rad <= 0:
            break
        x, y = float(grid.px[at]), float(grid.py[at])
        out.append([round(2000 * rad, 1), round(x, 3), round(y, 3), where(x, y)])
        d[np.hypot(grid.px - x, grid.py - y) <= 2 * rad] = -1.0  # the next one does not overlap this one
    return out


def draw(path: Path, nets: dict, names: list[str], centre: tuple[float, float], title: str, half: float = 0.6) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    colours = {0: "#7048e8", 1: "#e8590c", 2: "#2f9e44", 3: "#1c7ed6", 4: "#868e96"}
    fig, axes = plt.subplots(2, len(names), figsize=(4.4 * len(names), 9.0), dpi=80, squeeze=False)
    for col, name in enumerate(names):
        net = nets[name]
        mx, my = 0.5 * (net["xa"] + net["xb"]), 0.5 * (net["ya"] + net["yb"])
        near = (np.abs(mx - centre[0]) <= half + 0.05) & (np.abs(my - centre[1]) <= half + 0.05)
        for row, what in enumerate(("slab", "below")):
            ax = axes[row, col]
            for bed in (4, 3, 2, 0, 1):
                sel = near & (net["role"] != 0) & (net["bed"] == bed) & ((net["below_ipl"] < 0.0) if what == "slab" else (net["below_ipl"] >= 0.0))
                segs = np.stack([np.column_stack([net["xa"][sel], net["ya"][sel]]), np.column_stack([net["xb"][sel], net["yb"][sel]])], axis=1)
                ax.add_collection(LineCollection(segs, colors=colours[bed], linewidths=1.1 if bed in (0, 1) else 0.7))
            for kind, colour in ((1, "#a51111"), (2, "#1b2a8a")):
                sel = near & (net["role"] == 0) & (net["kind"] == kind)
                segs = np.stack([np.column_stack([net["xa"][sel], net["ya"][sel]]), np.column_stack([net["xb"][sel], net["yb"][sel]])], axis=1)
                widths = np.maximum(2 * net["radius"][sel] / (2 * half) * 4.4 * 72 * 0.8, 0.8)
                ax.add_collection(LineCollection(segs, colors=colour, linewidths=widths, capstyle="round"))
            ax.set_xlim(centre[0] - half, centre[0] + half)
            ax.set_ylim(centre[1] - half, centre[1] + half)
            ax.set_aspect("equal")
            ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(f"{name}: " + ("above the IPL/INL boundary (the slab)" if what == "slab" else "below it"), fontsize=9)
    fig.suptitle(title + "\norange: superficial bed; violet: bed of the nerve fibre layer; green/blue: intermediate/deep; grey: between beds; red/dark blue: drawn artery/vein", fontsize=8)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def main() -> None:
    args = sys.argv[1:]
    draw_dir = None
    if "--draw" in args:
        k = args.index("--draw")
        draw_dir = Path(args[k + 1])
        del args[k : k + 2]
    eye, out_json, out_npz = args[0], args[1], args[2]
    pairs = [a.split("=", 1) for a in args[3:] if "=" in a]
    order = [k for k, _ in pairs]
    nets = {k: HH.load(v) for k, v in pairs}
    first = nets[order[0]]
    meta = first["meta"]
    grid = G.Grid(meta)
    r = np.hypot(grid.px, grid.py)
    angle = np.arctan2(grid.py, grid.px)
    quadrant = {"nasal": np.abs(angle) <= np.pi / 4, "temporal": np.abs(angle) >= 3 * np.pi / 4, "superior": (angle > np.pi / 4) & (angle < 3 * np.pi / 4), "inferior": (angle < -np.pi / 4) & (angle > -3 * np.pi / 4)}
    square = grid.window(0.0, 0.0, 6.0)
    regions = {"whole image (6 x 6 mm)": square, "centre (1 mm circle)": r < 0.5}
    for name, lo, hi in (("inner ring", 0.5, 1.5), ("outer ring", 1.5, 3.0)):
        for q, mask in quadrant.items():
            regions[f"{name} {q}"] = (r >= lo) & (r < hi) & mask
    regions["ring 0.5 to 1.5 mm"] = (r >= 0.5) & (r < 1.5)
    drawn = first["role"] == 0
    lumen = grid.lumens(first, drawn)
    lumen_large = grid.lumens(first, drawn & (2000 * first["radius"] >= G.LARGE_UM))
    drawn_lines = grid.lines(first, drawn)
    d_drawn_lines = ndimage.distance_transform_edt(~drawn_lines) * H
    wide_drawn = (ndimage.distance_transform_edt(~lumen) * H) <= BLUR_HALF
    centre_pixel = (int((0.0 - grid.y0) / H), int((0.0 - grid.x0) / H))
    zone = grid.polygon(np.asarray(meta["avascular_zone_outline_mm"], float))
    disc = np.asarray(meta["anat"]["disc"], float)
    head = np.hypot(grid.px - disc[0], grid.py - disc[1]) <= float(meta["anat"]["disc_radius"])
    barred = zone | head
    result: dict = {"eye": int(eye), "states": order, "grid_um": 1000 * H, "views": {}, "length_mm_in_the_6mm_field": {}}
    for k in order:
        net = nets[k]
        mx, my = 0.5 * (net["xa"] + net["xb"]), 0.5 * (net["ya"] + net["yb"])
        inside = (np.abs(mx) <= 3.0) & (np.abs(my) <= 3.0) & (net["role"] != 0)
        seg = np.hypot(net["xb"] - net["xa"], net["yb"] - net["ya"])
        row = {}
        for bed, label in ((0, "bed 0"), (1, "bed 1"), (2, "bed 2"), (3, "bed 3"), (4, "between beds")):
            m = inside & (net["bed"] == bed)
            row[label] = dict(mm=round(float(seg[m].sum()), 1), share_above_the_boundary=round(float(seg[m & (net["below_ipl"] < 0)].sum() / max(seg[m].sum(), 1e-9)), 3),
                              share_above_10um_over_it=round(float(seg[m & (net["below_ipl"] < -0.010)].sum() / max(seg[m].sum(), 1e-9)), 3),
                              share_above_15um_under_it=round(float(seg[m & (net["below_ipl"] < 0.015)].sum() / max(seg[m].sum(), 1e-9)), 3))
        result["length_mm_in_the_6mm_field"][k] = row
    tables: dict[str, np.ndarray] = {}
    dist_at: dict[tuple[str, str], np.ndarray] = {}
    for view in VIEWS:
        block: dict = {}
        for state in order:
            lines = grid.lines(nets[state], pieces(nets[state], view))
            row: dict = {}
            d_lines = ndimage.distance_transform_edt(~lines) * H
            # ---- the largest circles
            d_any = ndimage.distance_transform_edt(~(lines | lumen | barred)) * H
            dist_at[(view, state)] = d_any.astype(np.float32)
            row["three_largest_circles (um across, x, y, where)"] = circles(d_any, square, grid)
            if view != "all":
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
                sizes_all = np.bincount(label.ravel(), minlength=count + 1)[1:] * H * H
                idx = np.arange(1, count + 1)
                cx_ = ndimage.sum_labels(grid.px, label, idx) / np.maximum(sizes_all / (H * H), 1)
                cy_ = ndimage.sum_labels(grid.py, label, idx) / np.maximum(sizes_all / (H * H), 1)
                outside = (np.hypot(cx_, cy_) >= 0.5) & (np.abs(cx_) <= 3.0) & (np.abs(cy_) <= 3.0)
                big = np.flatnonzero(outside & (sizes_all > 0.028))
                big = big[np.argsort(-sizes_all[big])]
                row["deficits_above_28000um2_outside_the_centre (um2, x, y, where)"] = [[round(1e6 * float(sizes_all[i])), round(float(cx_[i]), 2), round(float(cy_[i]), 2), where(cx_[i], cy_[i])] for i in big[:40]]
            for mask_name, vessels in (("graph", lines | lumen), ("picture", (d_lines <= CAP_HALF) | wide_drawn)):
                sp = HH.labelled(~vessels, grid, moments=True)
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
                                                   "next_three_mm2": np.sort(sp["area"][m])[::-1][1:4].round(4).tolist(), "above_0.03mm2": int((sp["area"][m] > 0.03).sum()), "above_0.02mm2": int((sp["area"][m] > 0.02).sum()),
                                                   "mean_minor_axis_um": round(1e3 * float(sp["minor"][m].mean()), 1) if m.any() else None}
                m = keep & (rr < 0.75)
                big = np.sort(sp["area"][m])[::-1]
                item["within_0.75mm"] = {"mean_of_the_ten_largest_mm2": round(float(big[:10].mean()), 4) if len(big) else None, "mean_of_the_twenty_largest_mm2": round(float(big[:20].mean()), 4) if len(big) else None, "largest_mm2": round(float(big[0]), 4) if len(big) else None}
                m6 = keep & (np.abs(sp["x"]) <= 3.0) & (np.abs(sp["y"]) <= 3.0)
                large = np.flatnonzero(m6 & (sp["area"] > 0.03))
                large = large[np.argsort(-sp["area"][large])]
                item["in_the_6mm_field"] = {"spaces": int(m6.sum()), "above_0.03mm2": int(len(large)), "above_0.05mm2": int((sp["area"][m6] > 0.05).sum()), "largest_mm2": round(float(sp["area"][m6].max()), 4) if m6.any() else None,
                                            "mean_of_the_ten_largest_mm2": round(float(np.sort(sp["area"][m6])[::-1][:10].mean()), 4) if m6.any() else None,
                                            "above_0.03mm2 (mm2, x, y, where, minor axis um)": [[round(float(sp["area"][i]), 4), round(float(sp["x"][i]), 2), round(float(sp["y"][i]), 2), where(sp["x"][i], sp["y"][i]), round(1e3 * float(sp["minor"][i]), 1)] for i in large[:40]]}
                rings = {}
                for lo in range(0, 1000, 100):
                    mk = keep & (dist >= lo / 1000) & (dist < (lo + 100) / 1000)
                    if mk.sum() >= 3:
                        rings[f"{lo}-{lo + 100}um"] = [int(mk.sum()), round(1e6 * float(sp["area"][mk].mean())), round(1e3 * float(sp["minor"][mk].mean()), 1)]
                item["by_distance_from_the_margin (spaces, mean area um2, mean width um)"] = rings
                sel = keep & (dist < 1.0)
                if view in ("bed1", "slab", "slab15"):
                    for column, values in (("area", sp["area"]), ("minor", sp["minor"]), ("dist", dist)):
                        tables[f"{view}|{state}|{mask_name}|{column}"] = values[sel].astype(np.float32)
                row[mask_name] = item
            block[state] = row
        result["views"][view] = block
    # ---- a large circle of one state: what the other states have at the same place (the circle about the same centre)
    cross = {}
    for view in ("bed1", "slab", "all"):
        for state in order:
            top = result["views"][view][state]["three_largest_circles (um across, x, y, where)"]
            rows = []
            for across, x, y, place in top:
                at = (int((y - grid.y0) / H), int((x - grid.x0) / H))
                rows.append({"um": across, "x": x, "y": y, "where": place, "the_same_place_in": {o: round(2000 * float(dist_at[(view, o)][at]), 1) for o in order if o != state}})
            cross[f"{view}|{state}"] = rows
    result["largest_circles_and_the_same_place_in_the_other_states"] = cross
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(json.dumps(result, indent=1) + "\n")
    np.savez_compressed(out_npz, **tables)
    if draw_dir is not None:
        for view in ("bed1", "slab"):
            worst = max(order, key=lambda s: result["views"][view][s]["three_largest_circles (um across, x, y, where)"][0][0])
            across, x, y, place = result["views"][view][worst]["three_largest_circles (um across, x, y, where)"][0]
            draw(draw_dir / f"e{eye}_{view}_largest.png", nets, order, (x, y), f"eye {eye}: the largest circle of the view '{view}' ({across} um across, in state {worst}) at ({x}, {y}) mm, {place}")
    for view in ("bed1", "slab"):
        for state in order:
            row = result["views"][view][state]
            d = row["deficits"]
            print("holes eye", eye, view, state, "| circles", [c[0] for c in row["three_largest_circles (um across, x, y, where)"]], "| beyond 30 um: whole", d["whole image (6 x 6 mm)"]["share_beyond_30um_%"], "ring", d["ring 0.5 to 1.5 mm"]["share_beyond_30um_%"],
                  "| ten largest whole", d["whole image (6 x 6 mm)"]["mean_of_the_ten_largest_um2"], "| picture: spaces >0.03 in field", row["picture"]["in_the_6mm_field"]["above_0.03mm2"], "within 1 mm", row["picture"]["within_1mm_of_the_fovea"]["above_0.03mm2"],
                  "| graph: >0.03 in field", row["graph"]["in_the_6mm_field"]["above_0.03mm2"])


if __name__ == "__main__":
    main()
