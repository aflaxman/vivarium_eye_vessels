"""Stage "dead": the gaps of the capillary beds in one field, before and after the mend (note of the coordinator, 10:35).

    python gaps.py SEED CX CY SIDE OUT.json [--after PREFIX] [--draw DIR]

Three networks of the same field: "before" is the delivered prototype (the mended copy with its two switches back:
bed0 "before", dead_wide "leave"), built here; "order" is the copy with bed 0 out of the graph of the removal and the
bound as delivered (dead_wide "leave": 0.5 mm), built here; "after" is the mended copy as frozen (bed 0 out of the
graph, bound 1.0 mm), read from PREFIX or built here. So what the mend takes has two parts: what the ORDER takes (before
to order: what lay on a way only through round 1's bed 0) and what the BOUND takes (order to after: the dead branches
between 0.5 and 1.0 mm across). Everything is measured in the plane, on a grid of 4 um over what the field saves.

ONE DEFINITION. The gap at a place is the radius of the largest circle about it that holds no vessel and no place
where the pattern lets no capillary be. The largest gap of a field is the largest such circle whose centre lies in the
field proper.
  view "superficial": vessels are the pieces of bed 1 that are not drawn and the lumens of the drawn vessels; barred
      places are those where the prototype's own barrier of the superficial bed is whole (its avascular zone, the nerve
      head, the sleeves of arteries: ``svp_barrier`` >= 1).
  view "all beds": vessels are the pieces of beds 1 to 3 and of the capillaries between beds and to the drawn vessels
      (bed 4) and the drawn lumens; barred are the places that the barriers of all three beds bar (the zone of the
      innermost bed, the nerve head). Bed 0 is left out in both networks (the mended copy lays none); for the
      delivered network the same is given once more with its bed 0.
A gap "that the mend made" is one whose circle holds a place where the delivered network had a piece of the view and
the mended one has none; it is the order's when the network "order" has none there either, and the bound's otherwise. The loop about a gap is the set of pixels free of vessels and barred places that are joined
to its centre (4-neighbours), as an area.
"""

from __future__ import annotations

import argparse
import gc
import json
import resource
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage

import assemble as A
import wire

PX = 0.004

parser = argparse.ArgumentParser()
parser.add_argument("seed", type=int)
parser.add_argument("cx", type=float)
parser.add_argument("cy", type=float)
parser.add_argument("side", type=float)
parser.add_argument("out")
parser.add_argument("--after", default=None)
parser.add_argument("--draw", default=None)
parser.add_argument("--far30", default=None, help="(note of the coordinator, 11:16) write the share of tissue farther than 30 um from the nearest centre line to this file")
parser.add_argument("--skip-gaps", action="store_true")
args = parser.parse_args()

MARGIN = 0.4
half = args.side / 2 + MARGIN
x0, y0 = args.cx - half, args.cy - half
n = int(round(2 * half / PX))
xs = x0 + (np.arange(n) + 0.5) * PX
ys = y0 + (np.arange(n) + 0.5) * PX

captured: dict = {}
original = wire.prune_dead


def watched(net, *a, **k):
    """The barriers of the three beds on the grid, read while the build has them."""
    if "svp" not in captured and k.get("barriers"):
        barriers = k["barriers"]
        keys = sorted(barriers)

        def whole(fn, px, py, chunk=250000):
            fx, fy = px.ravel(), py.ravel()
            out = np.empty(fx.size, bool)
            for s in range(0, fx.size, chunk):
                out[s:s + chunk] = np.asarray(fn(fx[s:s + chunk], fy[s:s + chunk])[0]) >= 1.0
            return out.reshape(px.shape)

        gx, gy = np.meshgrid(xs, ys)
        captured["svp"] = whole(barriers[keys[0]], gx, gy)
        cx_, cy_ = np.meshgrid(xs[1::4], ys[1::4])
        coarse = whole(barriers[keys[0]], cx_, cy_) & whole(barriers[keys[1]], cx_, cy_) & whole(barriers[keys[2]], cx_, cy_)
        up = np.repeat(np.repeat(coarse, 4, 0), 4, 1)
        if up.shape[0] < n:
            up = np.pad(up, ((0, n - up.shape[0]), (0, n - up.shape[1])), mode="edge")
        captured["all"] = up[:n, :n]
        del gx, gy
    return original(net, *a, **k)


wire.prune_dead = watched


def stamp(xa, ya, xb, yb) -> np.ndarray:
    img = np.zeros((n, n), bool)
    if len(xa) == 0:
        return img
    length = np.hypot(xb - xa, yb - ya)
    count = np.maximum(np.ceil(length / (0.5 * PX)).astype(np.int64), 1) + 1
    seg = np.repeat(np.arange(len(xa)), count)
    first = np.cumsum(count) - count
    t = (np.arange(int(count.sum())) - first[seg]) / (count[seg] - 1)
    i = np.floor((xa[seg] + t * (xb - xa)[seg] - x0) / PX).astype(np.int64)
    j = np.floor((ya[seg] + t * (yb - ya)[seg] - y0) / PX).astype(np.int64)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    img[j[ok], i[ok]] = True
    return img


def lumen(xa, ya, xb, yb, r) -> np.ndarray:
    img = np.zeros((n, n), bool)
    length = np.hypot(xb - xa, yb - ya)
    keep = length > 0
    xa, ya, xb, yb, r, length = xa[keep], ya[keep], xb[keep], yb[keep], r[keep], length[keep]
    if len(xa) == 0:
        return img
    ux, uy = (xb - xa) / length, (yb - ya) / length
    n_al = np.maximum(np.ceil(length / (0.5 * PX)).astype(np.int64), 1) + 1
    n_ac = 2 * np.ceil(r / (0.5 * PX)).astype(np.int64) + 1
    tot = n_al * n_ac
    seg = np.repeat(np.arange(len(xa)), tot)
    first = np.cumsum(tot) - tot
    local = np.arange(int(tot.sum())) - first[seg]
    al, ac = local // n_ac[seg], local % n_ac[seg]
    t = al / (n_al[seg] - 1)
    off = (2.0 * ac / np.maximum(n_ac[seg] - 1, 1) - 1.0) * r[seg]
    i = np.floor((xa[seg] + t * (xb - xa)[seg] - uy[seg] * off - x0) / PX).astype(np.int64)
    j = np.floor((ya[seg] + t * (yb - ya)[seg] + ux[seg] * off - y0) / PX).astype(np.int64)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    img[j[ok], i[ok]] = True
    return img


def masks(nodes: pd.DataFrame, segments: pd.DataFrame) -> dict[str, np.ndarray]:
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    role, bed, kind, radius = segments["role"].to_numpy(), segments["bed"].to_numpy(), segments["kind"].to_numpy(), segments["radius"].to_numpy()
    out = {}
    for k in range(5):
        sel = (role != 0) & (bed == k)
        out[f"bed{k}"] = stamp(x[a[sel]], y[a[sel]], x[b[sel]], y[b[sel]])
    for name, code in (("artery", 1), ("vein", 2)):
        sel = (role == 0) & (kind == code)
        out[name] = lumen(x[a[sel]], y[a[sel]], x[b[sel]], y[b[sel]], radius[sel])
    sel = role == 0
    out["axis"] = stamp(x[a[sel]], y[a[sel]], x[b[sel]], y[b[sel]])
    sel = (role == 0) & (radius >= 0.0125)
    out["wide"] = lumen(x[a[sel]], y[a[sel]], x[b[sel]], y[b[sel]], radius[sel])
    return out


t0 = time.time()
res = A.make(args.seed, (args.cx, args.cy), args.side, MARGIN, prefix=None, params={"bed0": "before", "dead_wide": "leave"})
before = masks(res["nodes"], res["segments"])
left_before = res["meta"]["growth"]["wiring"]
del res
gc.collect()
t_before = time.time() - t0
res = A.make(args.seed, (args.cx, args.cy), args.side, MARGIN, prefix=None, params={"dead_wide": "leave"})
middle = masks(res["nodes"], res["segments"])
del res
gc.collect()
t_before = time.time() - t0
if args.after:
    after = masks(pd.read_parquet(f"{args.after}_nodes.parquet"), pd.read_parquet(f"{args.after}_segments.parquet"))
else:
    res = A.make(args.seed, (args.cx, args.cy), args.side, MARGIN, prefix=None)
    after = masks(res["nodes"], res["segments"])
    del res
    gc.collect()
t_after = time.time() - t0 - t_before

gx, gy = np.meshgrid(xs, ys)
if args.far30:
    # The share of the tissue that lies more than 30 um from the nearest centre line, as a graph gives it (no picture, no blur, no skeleton of a picture):
    # centre lines of the pieces of the view that are not drawn and of every drawn vessel; the tissue is the region less the places barred to all three
    # beds (the avascular zone, the nerve head) and less the lumens of the drawn vessels of 25 um and more ("large vessels left out").
    rho = np.hypot(gx, gy)
    regions = {"ring 0.5 to 1.5 mm from the fovea": (rho >= 0.5) & (rho <= 1.5), "the 6 mm field": (np.abs(gx - args.cx) <= args.side / 2) & (np.abs(gy - args.cy) <= args.side / 2),
               "ring 1.5 to 3.0 mm from the fovea": (rho > 1.5) & (rho <= 3.0)}
    far: dict = dict(seed=args.seed, field=dict(centre=[args.cx, args.cy], side=args.side), pixel_um=1e3 * PX,
                     definition="share of the tissue farther than 30 um (and 50 um) from the nearest centre line of a vessel, measured on the graph: centre lines of the pieces of the view "
                                "that are not drawn and of every drawn vessel; tissue = the region less the places barred to all three beds (avascular zone, nerve head) and less the lumens of "
                                "drawn vessels of 25 um and more. Views: superficial = bed 1; all beds = beds 1 to 3 and the capillaries between beds (no bed 0).", views={})
    for view, beds_ in (("superficial", ("bed1",)), ("all beds", ("bed1", "bed2", "bed3", "bed4"))):
        far["views"][view] = {}
        for state, m in (("before", before), ("order", middle), ("after", after)):
            skeleton = m["axis"].copy()
            for name in beds_:
                skeleton |= m[name]
            dist = ndimage.distance_transform_edt(~skeleton) * PX
            tissue = ~captured["all"] & ~m["wide"]
            far["views"][view][state] = {name: dict(tissue_mm2=round(float((reg & tissue).sum()) * PX * PX, 3), share_beyond_30um=round(float((dist[reg & tissue] > 0.030).mean()), 5),
                                                    share_beyond_50um=round(float((dist[reg & tissue] > 0.050).mean()), 5), share_beyond_75um=round(float((dist[reg & tissue] > 0.075).mean()), 6))
                                         for name, reg in regions.items()}
            del dist
    Path(args.far30).write_text(json.dumps(far, indent=1))
    del rho
    gc.collect()
if args.skip_gaps:
    print(json.dumps(dict(seconds=round(time.time() - t0, 1), peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1))))
    raise SystemExit(0)
SUBS = [(f"{args.side:g} mm about ({args.cx:g}, {args.cy:g})", args.cx, args.cy, args.side)]
if args.side == 6.0 and args.cx == 0.0 and args.cy == 0.0:
    SUBS = [("6 mm at the fovea", 0.0, 0.0, 6.0), ("4 mm about (0.5, 0)", 0.5, 0.0, 4.0), ("3 mm at the fovea", 0.0, 0.0, 3.0)]
VIEWS = {"superficial": (("bed1",), "svp"), "all beds": (("bed1", "bed2", "bed3", "bed4"), "all")}


def union(m: dict[str, np.ndarray], names: tuple[str, ...]) -> np.ndarray:
    out = m[names[0]].copy()
    for name in names[1:]:
        out |= m[name]
    return out


def circles(edt: np.ndarray, allowed: np.ndarray, count: int = 3) -> list[tuple[int, int, float]]:
    work = np.where(allowed, edt, 0.0)
    found = []
    for _ in range(count):
        j, i = np.unravel_index(int(np.argmax(work)), work.shape)
        r = float(work[j, i])
        if r <= 0:
            break
        found.append((int(j), int(i), r))
        w = int(2 * r / PX) + 2
        j0, j1, i0, i1 = max(0, j - w), min(n, j + w + 1), max(0, i - w), min(n, i + w + 1)
        jj, ii = np.mgrid[j0:j1, i0:i1]
        work[j0:j1, i0:i1][np.hypot(jj - j, ii - i) * PX <= 2 * r] = 0.0
    return found


def row(j: int, i: int, r: float) -> dict:
    return dict(x=round(float(xs[i]), 3), y=round(float(ys[j]), 3), radius_um=round(1e3 * r, 1), diameter_um=round(2e3 * r, 1), circle_mm2=round(float(np.pi * r * r), 4),
                from_the_fovea_mm=round(float(np.hypot(xs[i], ys[j])), 3))


record: dict = dict(seed=args.seed, field=dict(centre=[args.cx, args.cy], side=args.side, margin=MARGIN), pixel_um=1e3 * PX, definition=__doc__.split("ONE DEFINITION.")[1].strip(),
                    before="the delivered prototype: the mended copy with bed0 'before' and dead_wide 'leave'", after="the mended copy as frozen" + (f" ({args.after})" if args.after else " (built here)"),
                    left_standing_before=dict(pieces_in_what_is_saved=left_before.get("left_standing_on_no_way_in_what_is_saved")), views={})
keep_for_drawing: dict = {}
for view, (beds, barred_name) in VIEWS.items():
    barred = captured[barred_name]
    lum = before["artery"] | before["vein"]
    vb, va = union(before, beds), union(after, beds)
    vm = union(middle, beds)
    states = {"before": vb, "order": vm, "after": va}
    if view == "all beds":
        states["before with its bed 0"] = vb | before["bed0"]
    square = np.ones((3, 3), bool)
    removed = vb & ~ndimage.binary_dilation(va, square)
    by_bound = vm & ~ndimage.binary_dilation(va, square)
    by_order = vb & ~ndimage.binary_dilation(vm, square)
    added = va & ~ndimage.binary_dilation(vb, square)
    to_removed = ndimage.distance_transform_edt(~removed) * PX if removed.any() else np.full((n, n), np.inf)
    to_bound = ndimage.distance_transform_edt(~by_bound) * PX if by_bound.any() else np.full((n, n), np.inf)
    edt = {}
    faces = {}
    for name, vessels in states.items():
        occupied = vessels | lum | barred
        edt[name] = ndimage.distance_transform_edt(~occupied) * PX
        faces[name] = ndimage.label(~occupied)[0] if name in ("before", "after") else None
    view_rec: dict = dict(removed_pixels=int(removed.sum()), removed_by_the_order_pixels=int(by_order.sum()), removed_by_the_bound_pixels=int(by_bound.sum()), added_pixels=int(added.sum()), fields={})
    for sub, sx, sy, side in SUBS:
        inside = (np.abs(gx - sx) <= side / 2) & (np.abs(gy - sy) <= side / 2) & ~barred
        sub_rec: dict = dict(tissue_mm2=round(float(inside.sum()) * PX * PX, 3), removed_mm=round(float((removed & inside).sum()) * PX, 2),
                             removed_by_the_order_mm=round(float((by_order & inside).sum()) * PX, 2), removed_by_the_bound_mm=round(float((by_bound & inside).sum()) * PX, 2))
        for name in states:
            found = circles(edt[name], inside)
            rows = [row(*c) for c in found]
            values = edt[name][inside & (edt[name] > 0)]
            entry = dict(largest=rows, far_from_every_vessel=dict(median_um=round(1e3 * float(np.median(values)), 1), p90_um=round(1e3 * float(np.percentile(values, 90)), 1),
                                                                  p99_um=round(1e3 * float(np.percentile(values, 99)), 1), p999_um=round(1e3 * float(np.percentile(values, 99.9)), 1),
                                                                  share_beyond_50um=round(float((values > 0.05).mean()), 5), share_beyond_75um=round(float((values > 0.075).mean()), 5),
                                                                  share_beyond_100um=round(float((values > 0.1).mean()), 6)))
            if faces[name] is not None and found:
                j, i, r = found[0]
                entry["loop_about_the_largest_mm2"] = round(float((faces[name] == faces[name][j, i]).sum()) * PX * PX, 4)
            if name == "after":
                for (j, i, r), one in zip(found, rows):
                    one["holds_a_place_that_the_mend_emptied"] = bool(to_removed[j, i] < r)
                    one["holds_a_place_that_the_bound_emptied"] = bool(to_bound[j, i] < r)
                    one["radius_before_at_this_place_um"] = round(1e3 * float(edt["before"][j, i]), 1)
                    one["radius_with_the_order_alone_at_this_place_um"] = round(1e3 * float(edt["order"][j, i]), 1)
                    one["loop_before_at_this_place_mm2"] = round(float((faces["before"] == faces["before"][j, i]).sum()) * PX * PX, 4) if faces["before"][j, i] else 0.0
                for key, emptied in (("largest_about_a_place_that_the_mend_emptied", removed), ("largest_about_a_place_that_the_bound_emptied", by_bound),
                                     ("largest_about_a_place_that_the_order_emptied", by_order)):
                    on = emptied & inside
                    if not on.any():
                        continue
                    work = np.where(on, edt["after"], 0.0)
                    j, i = np.unravel_index(int(np.argmax(work)), work.shape)
                    j, i = int(j), int(i)
                    # the gap about an emptied place: the largest circle that holds that place
                    reach = int(2 * work[j, i] / PX) + 60
                    j0, j1, i0, i1 = max(0, j - reach), min(n, j + reach + 1), max(0, i - reach), min(n, i + reach + 1)
                    jj, ii = np.mgrid[j0:j1, i0:i1]
                    near = (np.hypot(jj - j, ii - i) * PX < edt["after"][j0:j1, i0:i1]) & inside[j0:j1, i0:i1]
                    local = np.where(near, edt["after"][j0:j1, i0:i1], 0.0)
                    lj, li = np.unravel_index(int(np.argmax(local)), local.shape)
                    j2, i2 = int(j0 + lj), int(i0 + li)
                    one = row(j2, i2, float(edt["after"][j2, i2]))
                    one["radius_before_at_this_place_um"] = round(1e3 * float(edt["before"][j2, i2]), 1)
                    one["radius_with_the_order_alone_at_this_place_um"] = round(1e3 * float(edt["order"][j2, i2]), 1)
                    one["loop_after_mm2"] = round(float((faces["after"] == faces["after"][j2, i2]).sum()) * PX * PX, 4)
                    entry[key] = one
            sub_rec[name] = entry
        view_rec["fields"][sub] = sub_rec
    record["views"][view] = view_rec
    keep_for_drawing[view] = dict(barred=barred)
    del edt, faces, to_removed, to_bound
    gc.collect()

record["seconds"] = dict(before=round(t_before, 1), after=round(t_after, 1), all=round(time.time() - t0, 1))
record["peak_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
Path(args.out).write_text(json.dumps(record, indent=1))

if args.draw:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    COLOURS = dict(bed1=(0.85, 0.10, 0.10), bed2=(0.10, 0.60, 0.20), bed3=(0.15, 0.30, 0.90), bed4=(0.45, 0.45, 0.45), bed0=(1.0, 0.62, 0.0), artery=(0.45, 0.0, 0.0), vein=(0.0, 0.0, 0.45))

    def picture(m: dict[str, np.ndarray], names: tuple[str, ...], barred_view: np.ndarray, window: tuple[slice, slice]) -> np.ndarray:
        img = np.ones((window[0].stop - window[0].start, window[1].stop - window[1].start, 3))
        img[captured["svp"][window] & ~captured["all"][window]] = (1.0, 0.90, 0.90)
        img[captured["all"][window]] = (0.86, 0.86, 0.86)
        if barred_view is captured["all"]:
            img[captured["svp"][window] & ~captured["all"][window]] = (1.0, 1.0, 1.0)
        for name in names:
            img[ndimage.binary_dilation(m[name][window]) if name.startswith("bed") else m[name][window]] = COLOURS[name]
        return img

    main = SUBS[0][0]
    todo = []
    top = record["views"]["superficial"]["fields"][main]["after"]["largest"]
    if top:
        todo.append(("largest", "superficial", top[0]))
    for tag, key in (("bound", "largest_about_a_place_that_the_bound_emptied"), ("order", "largest_about_a_place_that_the_order_emptied")):
        made = record["views"]["superficial"]["fields"][main]["after"].get(key)
        if made and all(np.hypot(made["x"] - t[2]["x"], made["y"] - t[2]["y"]) > 0.25 for t in todo):
            todo.append((tag, "superficial", made))
    top_all = record["views"]["all beds"]["fields"][main]["after"]["largest"]
    if top_all and all(np.hypot(top_all[0]["x"] - t[2]["x"], top_all[0]["y"] - t[2]["y"]) > 0.25 for t in todo):
        todo.append(("largest_all_beds", "all beds", top_all[0]))
    for tag, view, gap in todo:
        w = 0.6
        i0, i1 = max(0, int((gap["x"] - w - x0) / PX)), min(n, int((gap["x"] + w - x0) / PX))
        j0, j1 = max(0, int((gap["y"] - w - y0) / PX)), min(n, int((gap["y"] + w - y0) / PX))
        window = (slice(j0, j1), slice(i0, i1))
        extent = (x0 + i0 * PX, x0 + i1 * PX, y0 + j0 * PX, y0 + j1 * PX)
        fig, axes = plt.subplots(2, 2, figsize=(11, 11.4), dpi=90)
        panels = [("before (delivered): superficial bed", before, ("bed1", "artery", "vein"), captured["svp"]),
                  ("before (delivered): all beds, with its bed 0", before, ("bed3", "bed2", "bed4", "bed0", "bed1", "artery", "vein"), captured["all"]),
                  ("after the mend: superficial bed", after, ("bed1", "artery", "vein"), captured["svp"]),
                  ("after the mend: all beds (no bed 0 laid)", after, ("bed3", "bed2", "bed4", "bed1", "artery", "vein"), captured["all"])]
        gap_names = dict(largest="the largest gap of the field", bound="the largest gap about a place that the BOUND emptied", order="the largest gap about a place that the ORDER emptied",
                         largest_all_beds="the largest gap of the field seen through all beds")
        for ax, (title, m, names, barred_view) in zip(axes.ravel(), panels):
            ax.imshow(picture(m, names, barred_view, window), origin="lower", extent=extent, interpolation="nearest")
            ax.add_patch(Circle((gap["x"], gap["y"]), 1e-3 * gap["radius_um"], fill=False, color="black", lw=1.2))
            ax.set_title(title, fontsize=10)
            ax.tick_params(labelsize=7)
        fig.suptitle(f"simulated eye {args.seed}, {main}: {gap_names[tag]} after the mend, view '{view}': circle of {gap['diameter_um']:.0f} um at ({gap['x']}, {gap['y']}) mm\n"
                     "red superficial, green intermediate, blue deep bed, grey between beds, orange round 1's bed 0; dark red artery, dark blue vein\n"
                     "pink: barred to the superficial bed (sleeve of an artery, zone); grey: barred to all three beds. Lines are drawn 12 um wide.", fontsize=9)
        fig.tight_layout(rect=(0, 0, 1, 0.94))
        fig.savefig(Path(args.draw) / f"e{args.seed}_{tag}.png")
        plt.close(fig)
print(json.dumps({k: v for k, v in record.items() if k in ("seconds", "peak_mb")}))
