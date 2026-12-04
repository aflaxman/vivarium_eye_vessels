"""Statistics of a vessel bed as a planar graph, taken from a binary drawing.

One code for a hand tracing of a real picture and for a drawing of a simulated bed: both are
binary masks at a known pixel size. Everything is computed from the mask: its skeleton, the
branches of the skeleton between junctions, the junctions, and the enclosed pieces of
background (loops).

    stats = measure_mask(mask, um)      a dict of scalars and of arrays (per loop, per branch ...)

Definitions
    skeleton     skimage.morphology.skeletonize of the mask
    length       of a skeleton: steps along rows and columns count 1 pixel, diagonal steps sqrt 2
    loop         a 4-connected piece of background that does not touch the border of the mask
                 and holds at least LOOP_LEAST_PX pixels; area in um^2 (wall to wall, as drawn)
    elongation   of a loop: sqrt of the ratio of the principal second moments of its pixels
    branch       the skeleton between two junctions, or between a junction and a free end
    junction     a connected group of skeleton pixels with three or more skeleton neighbours
    tortuosity   of a branch: its length over the distance between its ends
    order        of a window: | mean of exp(2 i angle) | over the skeleton steps in it, weighted
                 by length: 1 when all capillaries are parallel, 0 when they have no direction
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

LOOP_LEAST_PX = 2
EIGHT = np.ones((3, 3), bool)
FOUR = ndi.generate_binary_structure(2, 1)


def skeleton_graph(skeleton: np.ndarray) -> dict:
    """Junction groups, branches (ordered pixel paths with the junction group or -1 at each end)."""
    s = np.asarray(skeleton, bool)
    neighbours = ndi.convolve(s.astype(np.int16), np.ones((3, 3), np.int16), mode="constant") - 1
    junction = s & (neighbours >= 3)
    jlabel, njunction = ndi.label(junction, structure=EIGHT)
    rest = s & ~junction
    blabel, nbranch = ndi.label(rest, structure=EIGHT)
    branches = []
    slices = ndi.find_objects(blabel)
    h, w = s.shape
    for b in range(1, nbranch + 1):
        sl = slices[b - 1]
        r0, c0 = sl[0].start, sl[1].start
        sub = blabel[sl] == b
        rows, cols = np.nonzero(sub)
        rows, cols = rows + r0, cols + c0
        n = len(rows)
        index = {(int(r), int(c)): k for k, (r, c) in enumerate(zip(rows, cols))}
        adj = [[] for _ in range(n)]
        for k, (r, c) in enumerate(zip(rows, cols)):
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and (r + dr, c + dc) in index:
                        adj[k].append(index[(r + dr, c + dc)])
        ends = [k for k in range(n) if len(adj[k]) <= 1]
        start = ends[0] if ends else 0
        order, seen, here = [start], {start}, start
        while True:
            # prefer a 4-neighbour so that staircase pixels are walked in order
            step = [q for q in adj[here] if q not in seen]
            if not step:
                break
            step.sort(key=lambda q: abs(rows[q] - rows[here]) + abs(cols[q] - cols[here]))
            here = step[0]
            seen.add(here)
            order.append(here)
        path = np.column_stack([rows[order], cols[order]])
        # which junction group touches each end of the path
        touch = []
        for r, c in (path[0], path[-1]):
            window = jlabel[max(r - 1, 0): r + 2, max(c - 1, 0): c + 2]
            found = window[window > 0]
            touch.append(int(found[0]) if len(found) else -1)
        if n == 1:
            window = jlabel[max(path[0, 0] - 1, 0): path[0, 0] + 2, max(path[0, 1] - 1, 0): path[0, 1] + 2]
            found = np.unique(window[window > 0])
            touch = [int(found[0]) if len(found) else -1, int(found[1]) if len(found) > 1 else (-1)]
        at_border = bool((path[:, 0].min() <= 0) or (path[:, 1].min() <= 0) or (path[:, 0].max() >= h - 1) or (path[:, 1].max() >= w - 1))
        branches.append(dict(path=path, a=touch[0], b=touch[1], border=at_border))
    centres = np.array(ndi.center_of_mass(junction, jlabel, np.arange(1, njunction + 1))).reshape(-1, 2)
    return dict(junction_label=jlabel, junction_count=njunction, junction_xy=centres, branches=branches)


def _path_length(path: np.ndarray) -> float:
    if len(path) < 2:
        return 0.0
    d = np.diff(path.astype(float), axis=0)
    return float(np.hypot(d[:, 0], d[:, 1]).sum())


def measure_mask(mask: np.ndarray, um: float, order_window_um: float = 300.0, wide_um: float = 28.0) -> dict:
    mask = np.asarray(mask, bool)
    h, w = mask.shape
    area_mm2 = h * w * (um * 1e-3) ** 2
    skeleton = skeletonize(mask)
    graph = skeleton_graph(skeleton)
    jxy = graph["junction_xy"]
    # the apparent width of the vessel at each skeleton pixel
    width_um = 2.0 * ndi.distance_transform_edt(mask) * um
    # ---- loops
    lab, count = ndi.label(~mask, structure=FOUR)
    border = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    sizes = ndi.sum(np.ones_like(lab), lab, np.arange(1, count + 1))
    keep = np.setdiff1d(np.arange(1, count + 1)[sizes >= LOOP_LEAST_PX], border)
    loop_area, loop_elong, loop_angle, loop_xy, loop_compact = [], [], [], [], []
    slices = ndi.find_objects(lab)
    for k in keep:
        sl = slices[k - 1]
        sub = lab[sl] == k
        rr, cc = np.nonzero(sub)
        n = len(rr)
        loop_area.append(n * um * um)
        loop_xy.append((rr.mean() + sl[0].start, cc.mean() + sl[1].start))
        if n >= 3:
            y, x = rr - rr.mean(), cc - cc.mean()
            sxx, syy, sxy = (x * x).mean() + 1 / 12, (y * y).mean() + 1 / 12, (x * y).mean()
            common = np.hypot(0.5 * (sxx - syy), sxy)
            hi, lo = 0.5 * (sxx + syy) + common, 0.5 * (sxx + syy) - common
            loop_elong.append(float(np.sqrt(hi / max(lo, 1e-9))))
            loop_angle.append(float(0.5 * np.arctan2(-2 * sxy, sxx - syy)))  # image rows run down: angle from +x towards up
        else:
            loop_elong.append(1.0)
            loop_angle.append(0.0)
        # perimeter by the count of pixel edges that face the mask
        pad = np.pad(sub, 1)
        perimeter = ((pad[1:, :] != pad[:-1, :]).sum() + (pad[:, 1:] != pad[:, :-1]).sum()) * um
        loop_compact.append(float(4 * np.pi * n * um * um / max(perimeter * perimeter * (np.pi / 4) ** 2, 1e-9)))
    loop_area = np.array(loop_area)
    in_loops = float(loop_area.sum() / 1e6 / area_mm2) if len(loop_area) else 0.0
    background = float((~mask).mean())
    # ---- branches
    lengths, chords, kinds, widths, angles = [], [], [], [], []
    seg_angle, seg_len, seg_r, seg_c = [], [], [], []
    for br in graph["branches"]:
        path = br["path"]
        ends = []
        for idx, which in ((0, br["a"]), (-1, br["b"])):
            ends.append(jxy[which - 1] if which > 0 else path[idx].astype(float))
        full = np.vstack([ends[0][None, :], path, ends[1][None, :]]) if len(path) else np.vstack(ends)
        length = _path_length(full) * um
        chord = float(np.hypot(*(ends[1] - ends[0]))) * um
        lengths.append(length)
        chords.append(chord)
        both = (br["a"] > 0) and (br["b"] > 0)
        kinds.append(0 if both else (2 if br["border"] else 1))  # 0 between junctions, 1 a free end, 2 cut by the border
        widths.append(float(np.median(width_um[path[:, 0], path[:, 1]])))
        d = np.diff(full, axis=0)
        seg_angle.append(np.arctan2(-d[:, 0], d[:, 1]))
        seg_len.append(np.hypot(d[:, 0], d[:, 1]) * um)
        mid = 0.5 * (full[1:] + full[:-1])
        seg_r.append(mid[:, 0])
        seg_c.append(mid[:, 1])
    lengths, chords, kinds, widths = np.array(lengths), np.array(chords), np.array(kinds), np.array(widths)
    seg_angle = np.concatenate(seg_angle) if seg_angle else np.zeros(0)
    seg_len = np.concatenate(seg_len) if seg_len else np.zeros(0)
    seg_r = np.concatenate(seg_r) if seg_r else np.zeros(0)
    seg_c = np.concatenate(seg_c) if seg_c else np.zeros(0)
    # ---- junctions: degree and angles between the branches of three-way junctions
    degree = np.zeros(graph["junction_count"] + 1, int)
    arms: dict[int, list[np.ndarray]] = {}
    reach = max(3.0, 30.0 / um)
    for br in graph["branches"]:
        path = br["path"].astype(float)
        for which, pts in ((br["a"], path), (br["b"], path[::-1])):
            if which > 0:
                degree[which] += 1
                centre = jxy[which - 1]
                far = pts[min(len(pts) - 1, int(round(reach)) - 1)]
                arms.setdefault(which, []).append(np.arctan2(-(far[0] - centre[0]), far[1] - centre[1]))
    degree = degree[1:]
    inner = np.ones(len(jxy), bool)
    if len(jxy):
        edge = 3
        inner = (jxy[:, 0] > edge) & (jxy[:, 0] < h - 1 - edge) & (jxy[:, 1] > edge) & (jxy[:, 1] < w - 1 - edge)
    largest, smallest = [], []
    for which, dirs in arms.items():
        if len(dirs) == 3 and inner[which - 1]:
            a = np.sort(np.mod(dirs, 2 * np.pi))
            gaps = np.diff(np.r_[a, a[0] + 2 * np.pi])
            largest.append(np.degrees(gaps.max()))
            smallest.append(np.degrees(gaps.min()))
    # ---- direction
    win = max(4, int(round(order_window_um / um)))
    orders, dens = [], []
    for r0 in range(0, h - win + 1, win):
        for c0 in range(0, w - win + 1, win):
            sel = (seg_r >= r0) & (seg_r < r0 + win) & (seg_c >= c0) & (seg_c < c0 + win)
            total = seg_len[sel].sum()
            dens.append(total * 1e-3 / (win * um * 1e-3) ** 2)
            if total > 0:
                orders.append(float(np.abs((seg_len[sel] * np.exp(2j * seg_angle[sel])).sum()) / total))
    whole = float(np.abs((seg_len * np.exp(2j * seg_angle)).sum()) / max(seg_len.sum(), 1e-9))
    skeleton_mm = float(seg_len.sum() * 1e-3)
    free = (kinds == 1)
    between = (kinds == 0)
    thin = widths < wide_um
    out = dict(
        area_mm2=area_mm2,
        vessel_fraction=float(mask.mean()),
        skeleton_mm_per_mm2=skeleton_mm / area_mm2,
        mean_width_um=float(mask.sum() * um * um * 1e-3 / max(skeleton_mm, 1e-9)),
        loops_per_mm2=float(len(loop_area) / area_mm2),
        loop_area_um2=loop_area,
        loop_elongation=np.array(loop_elong),
        loop_angle=np.array(loop_angle),
        loop_compactness=np.array(loop_compact),
        loop_xy=np.array(loop_xy).reshape(-1, 2),
        share_of_background_in_loops=in_loops / max(background, 1e-9),
        branch_length_um=lengths,
        branch_chord_um=chords,
        branch_kind=kinds,
        branch_width_um=widths,
        junctions_per_mm2=float(inner.sum() / area_mm2),
        junction_degree=degree[inner],
        free_ends_per_mm2=float(free.sum() / area_mm2),
        free_end_share_of_length=float(lengths[free].sum() / max(lengths.sum(), 1e-9)),
        angle_largest_deg=np.array(largest),
        angle_smallest_deg=np.array(smallest),
        order_windows=np.array(orders),
        density_windows=np.array(dens),
        order_whole=whole,
        thin_between_length_um=lengths[between & thin],
        thin_between_tortuosity=(lengths[between & thin] / np.maximum(chords[between & thin], um)),
        segment_angle=seg_angle, segment_length_um=seg_len, segment_r=seg_r, segment_c=seg_c,
    )
    return out


def summary(stats: list[dict]) -> dict:
    """Pooled numbers over several masks: scalars as mean and SD between masks, arrays pooled."""
    def pooled(name):
        return np.concatenate([np.atleast_1d(s[name]) for s in stats]) if stats else np.zeros(0)

    def q(a, p):
        return float(np.percentile(a, p)) if len(a) else float("nan")

    out = {}
    for name in ("vessel_fraction", "skeleton_mm_per_mm2", "mean_width_um", "loops_per_mm2", "share_of_background_in_loops",
                 "junctions_per_mm2", "free_ends_per_mm2", "free_end_share_of_length", "order_whole"):
        v = np.array([s[name] for s in stats], float)
        out[name] = dict(mean=float(v.mean()), sd=float(v.std()), n=int(len(v)))
    la = pooled("loop_area_um2")
    out["loop_area_um2"] = dict(mean=float(la.mean()), median=q(la, 50), p10=q(la, 10), p90=q(la, 90), cv=float(la.std() / la.mean()), n=int(len(la)))
    big = la >= 400.0
    el = pooled("loop_elongation")
    out["loop_elongation_400"] = dict(mean=float(el[big].mean()), median=q(el[big], 50), p90=q(el[big], 90), share_over_2=float((el[big] > 2).mean()), n=int(big.sum()))
    out["loop_compactness_400"] = dict(mean=float(pooled("loop_compactness")[big].mean()))
    bl, bk = pooled("branch_length_um"), pooled("branch_kind")
    out["branch_length_between_um"] = dict(mean=float(bl[bk == 0].mean()), median=q(bl[bk == 0], 50), p90=q(bl[bk == 0], 90), n=int((bk == 0).sum()))
    tl, tt = pooled("thin_between_length_um"), pooled("thin_between_tortuosity")
    long_ = tl >= 40.0
    out["thin_branch_length_um"] = dict(mean=float(tl.mean()), median=q(tl, 50), p90=q(tl, 90), n=int(len(tl)))
    out["tortuosity_40"] = dict(mean=float(tt[long_].mean()), median=q(tt[long_], 50), p90=q(tt[long_], 90), n=int(long_.sum()))
    deg = pooled("junction_degree")
    out["junction_degree"] = dict(share_3=float((deg == 3).mean()), share_4_or_more=float((deg >= 4).mean()), n=int(len(deg)))
    out["angle_largest_deg"] = dict(mean=float(pooled("angle_largest_deg").mean()), median=q(pooled("angle_largest_deg"), 50), p10=q(pooled("angle_largest_deg"), 10), p90=q(pooled("angle_largest_deg"), 90))
    out["angle_smallest_deg"] = dict(mean=float(pooled("angle_smallest_deg").mean()), median=q(pooled("angle_smallest_deg"), 50), p10=q(pooled("angle_smallest_deg"), 10), p90=q(pooled("angle_smallest_deg"), 90))
    ow = pooled("order_windows")
    out["order_windows"] = dict(mean=float(ow.mean()), median=q(ow, 50), p90=q(ow, 90), n=int(len(ow)))
    dw = pooled("density_windows")
    out["density_windows_mm_per_mm2"] = dict(mean=float(dw.mean()), cv=float(dw.std() / dw.mean()), n=int(len(dw)))
    return out


# ------------------------------------------------------------------------------------------
# direction of the capillaries relative to the avascular zone and to the wide vessels
# ------------------------------------------------------------------------------------------
ZONE_LEAST_UM2 = 3.0e4
BANDS_UM = (0.0, 60.0, 120.0, 200.0, 300.0, 450.0)
VESSEL_BANDS_UM = (0.0, 40.0, 80.0, 140.0, 220.0)


def zone_of(mask: np.ndarray, um: float) -> np.ndarray | None:
    """The largest piece of background if it is larger than ZONE_LEAST_UM2 (the avascular zone,
    or the part of it that the region holds), else None."""
    lab, count = ndi.label(~np.asarray(mask, bool), structure=FOUR)
    if count == 0:
        return None
    sizes = ndi.sum(np.ones_like(lab), lab, np.arange(1, count + 1))
    k = int(np.argmax(sizes))
    return (lab == k + 1) if sizes[k] * um * um >= ZONE_LEAST_UM2 else None


def direction_to_zone(stats: dict, mask: np.ndarray, um: float) -> dict | None:
    """Mean of cos(2 (direction of the skeleton - radial direction about the centre of the zone)),
    weighted by length, in bands of distance from the border of the zone: +1 capillaries run
    towards the zone, -1 they run round it, 0 no preference. Only thin vessels count."""
    zone = zone_of(mask, um)
    if zone is None:
        return None
    rr, cc = np.nonzero(zone)
    centre = (rr.mean(), cc.mean())
    distance = ndi.distance_transform_edt(~zone) * um
    r, c = stats["segment_r"], stats["segment_c"]
    ri, ci = np.clip(np.round(r).astype(int), 0, mask.shape[0] - 1), np.clip(np.round(c).astype(int), 0, mask.shape[1] - 1)
    d = distance[ri, ci]
    radial = np.arctan2(-(r - centre[0]), c - centre[1])
    value = np.cos(2.0 * (stats["segment_angle"] - radial))
    width = 2.0 * ndi.distance_transform_edt(mask)[ri, ci] * um
    thin = width < 28.0
    out = {}
    for lo, hi in zip(BANDS_UM[:-1], BANDS_UM[1:]):
        sel = (d >= lo) & (d < hi) & thin
        w = stats["segment_length_um"][sel]
        out[f"{int(lo)}-{int(hi)}"] = (float((w * value[sel]).sum()), float(w.sum()))
    return out


def direction_to_wide_vessels(stats: dict, mask: np.ndarray, um: float, wide_um: float = 28.0, least_um: float = 200.0) -> dict | None:
    """Mean of cos(2 (direction of a thin vessel - direction of the nearest wide vessel)), weighted
    by length, in bands of distance from the wall of that vessel: +1 capillaries run along the
    vessel, -1 they leave it at right angles. A wide vessel: the mask opened with a disc of
    wide_um, pieces with a skeleton of at least least_um."""
    mask = np.asarray(mask, bool)
    radius = 0.5 * wide_um / um
    core = ndi.distance_transform_edt(mask) > radius - 0.01
    if not core.any():
        return None
    wide = (ndi.distance_transform_edt(~core) <= radius) & mask
    lab, count = ndi.label(wide, structure=EIGHT)
    keep = np.zeros(count + 1, bool)
    skel = skeletonize(wide)
    for k in range(1, count + 1):
        keep[k] = (skel & (lab == k)).sum() * um >= least_um
    wide = keep[lab]
    if not wide.any():
        return None
    skel = skel & wide
    # direction of the wide vessel at each of its skeleton pixels: principal axis of the skeleton within 5 pixels
    rows, cols = np.nonzero(skel)
    if len(rows) < 8:
        return None
    from scipy.spatial import cKDTree

    pts = np.column_stack([rows, cols]).astype(float)
    tree = cKDTree(pts)
    near = tree.query_ball_point(pts, 5.0)
    theta = np.zeros(len(pts))
    for k, idx in enumerate(near):
        q = pts[idx] - pts[idx].mean(axis=0)
        sxx, syy, sxy = (q[:, 1] ** 2).mean(), (q[:, 0] ** 2).mean(), -(q[:, 1] * q[:, 0]).mean()
        theta[k] = 0.5 * np.arctan2(2 * sxy, sxx - syy)
    distance = ndi.distance_transform_edt(~wide) * um
    r, c = stats["segment_r"], stats["segment_c"]
    ri, ci = np.clip(np.round(r).astype(int), 0, mask.shape[0] - 1), np.clip(np.round(c).astype(int), 0, mask.shape[1] - 1)
    d = distance[ri, ci]
    _, j = tree.query(np.column_stack([r, c]))
    value = np.cos(2.0 * (stats["segment_angle"] - theta[j]))
    thin = ~wide[ri, ci] & (2.0 * ndi.distance_transform_edt(mask)[ri, ci] * um < wide_um)
    out = {}
    for lo, hi in zip(VESSEL_BANDS_UM[:-1], VESSEL_BANDS_UM[1:]):
        sel = (d > lo) & (d <= hi) & thin
        w = stats["segment_length_um"][sel]
        out[f"{int(lo)}-{int(hi)}"] = (float((w * value[sel]).sum()), float(w.sum()))
    return out


def pool_bands(parts: list[dict | None]) -> dict:
    out: dict[str, list[float]] = {}
    for part in parts:
        if part is None:
            continue
        for key, (num, den) in part.items():
            acc = out.setdefault(key, [0.0, 0.0])
            acc[0] += num
            acc[1] += den
    return {key: dict(value=(num / den if den > 0 else float("nan")), length_mm=den * 1e-3) for key, (num, den) in out.items()}


def loop_alignment(stats: dict, um: float, reach_um: float = 120.0) -> float:
    """How far neighbouring loops share a direction: mean of cos(2 (angle_i - angle_j)) over pairs
    of loops of at least 400 um^2 and elongation over 1.3 whose centres are nearer than reach_um."""
    from scipy.spatial import cKDTree

    sel = (stats["loop_area_um2"] >= 400.0) & (stats["loop_elongation"] > 1.3)
    xy, ang = stats["loop_xy"][sel], stats["loop_angle"][sel]
    if len(xy) < 4:
        return float("nan")
    pairs = cKDTree(xy).query_pairs(reach_um / um, output_type="ndarray")
    if len(pairs) == 0:
        return float("nan")
    return float(np.cos(2.0 * (ang[pairs[:, 0]] - ang[pairs[:, 1]])).mean())
