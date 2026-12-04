"""Task 2: the holes, with a counter and a rasteriser of my own (nothing of gaps.py, jd_holes.py or jb_holes.py is imported).

    cn_holes.py OUT.json NAME=PREFIX [NAME=PREFIX ...]            (one 6 mm field in the states D, A, G)

LARGEST CIRCLE: the largest circle with its centre in a window that holds no centre line of the superficial bed (pieces that
are not drawn, bed 1), no drawn lumen and no barred place (the inside of the declared outline of the avascular zone, the
nerve head). Distances are true distances to the pieces (points every 1 um along them; for a lumen the points of its wall),
taken on a grid of 6 um and refined about the best place on a grid of 0.5 um. Windows: the 6 x 6 mm square; the ring 1.5 to
3 mm from the fovea; within 1.5 mm; the corners (beyond 3 mm, in the square).
SLAB: every drawn vessel, and every piece that is not drawn whose middle lies above the boundary of the inner plexiform and
the inner nuclear layer of the layer file of its own network (bilinear between the points of its 20 um grid): the stage's
cut ("slab"). And the same cut 10 um higher ("slab10"), which leaves the intermediate bed out.
DRAWN MASK: a pixel of 4 um (over what the field saves) is vessel when its centre lies within (lumen radius + 7.5 um) of the
axis of a piece of the view: every vessel 15 um wider than ITS OWN lumen ("own"); and, as the stage drew it, every vessel
that is not drawn 21 um wide whatever its lumen ("21um"). A CLOSED SPACE is a 4-connected set of pixels that are not vessel
and that does not reach the edge of what is saved; the space that holds the fovea is left out. Counted: closed spaces above
0.03 mm2 with their centre of area in the 6 x 6 mm square, and by distance of that centre from the fovea."""
import json
import sys

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

import cn_lib as L

H = 0.004
BLUR = 0.0075


def along(n: dict, idx: np.ndarray, step: float):
    a, b = n["a"][idx], n["b"][idx]
    xa, ya, xb, yb = n["x"][a], n["y"][a], n["x"][b], n["y"][b]
    ln = np.hypot(xb - xa, yb - ya)
    cnt = np.maximum(1, np.ceil(ln / step).astype(np.int64)) + 1
    rep = np.repeat(np.arange(len(idx)), cnt)
    t = (np.arange(len(rep)) - np.repeat(np.cumsum(cnt) - cnt, cnt)) / np.repeat(cnt - 1, cnt)
    return xa[rep] + t * (xb - xa)[rep], ya[rep] + t * (yb - ya)[rep], rep, (xb - xa)[rep] / np.maximum(ln[rep], 1e-12), (yb - ya)[rep] / np.maximum(ln[rep], 1e-12)


def inside_polygon(px: np.ndarray, py: np.ndarray, poly: np.ndarray) -> np.ndarray:
    """Crossing number, vectorised over the points."""
    inside = np.zeros(px.shape, bool)
    x0, y0 = poly[:, 0], poly[:, 1]
    x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    for k in range(len(poly)):
        if y0[k] == y1[k]:
            continue
        cond = (y0[k] > py) != (y1[k] > py)
        xi = x0[k] + (py - y0[k]) * (x1[k] - x0[k]) / (y1[k] - y0[k])
        inside ^= cond & (px < xi)
    return inside


def free_distance(n: dict, px: np.ndarray, py: np.ndarray, bed1_tree: cKDTree, shared: dict) -> np.ndarray:
    p = np.column_stack([px.ravel(), py.ravel()])
    d = bed1_tree.query(p)[0]
    d = np.minimum(d, shared["wall"].query(p)[0])
    dc, k = shared["axis"].query(p)
    d[dc <= shared["axis_r"][k]] = 0.0
    d = np.minimum(d, shared["zone_edge"].query(p)[0])
    d[inside_polygon(p[:, 0], p[:, 1], shared["zone"])] = 0.0
    d = np.minimum(d, np.maximum(np.hypot(p[:, 0] - shared["disc"][0], p[:, 1] - shared["disc"][1]) - shared["disc_r"], 0.0))
    return d.reshape(px.shape)


def bilinear(grid_x: np.ndarray, grid_y: np.ndarray, z: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    hx, hy = grid_x[1] - grid_x[0], grid_y[1] - grid_y[0]
    fx = np.clip((x - grid_x[0]) / hx, 0, len(grid_x) - 1.000001)
    fy = np.clip((y - grid_y[0]) / hy, 0, len(grid_y) - 1.000001)
    j, i = np.floor(fx).astype(int), np.floor(fy).astype(int)
    tx, ty = fx - j, fy - i
    return (z[i, j] * (1 - tx) * (1 - ty) + z[i, j + 1] * tx * (1 - ty) + z[i + 1, j] * (1 - tx) * ty + z[i + 1, j + 1] * tx * ty)


def paint(mask: np.ndarray, x0: float, y0: float, px: np.ndarray, py: np.ndarray, w: np.ndarray) -> None:
    """Every pixel whose centre lies within w of a point (the points lie 1.5 um apart along the axes)."""
    n = mask.shape[0]
    m_all = np.ceil(w / H).astype(int)
    for m in np.unique(m_all):
        s = m_all == m
        qx, qy, qw2 = px[s], py[s], w[s] ** 2
        j0, i0 = np.floor((qx - x0) / H).astype(np.int64), np.floor((qy - y0) / H).astype(np.int64)
        for di in range(-m, m + 1):
            ci = i0 + di
            cy = y0 + (ci + 0.5) * H
            dy2 = (cy - qy) ** 2
            for dj in range(-m, m + 1):
                cj = j0 + dj
                cx = x0 + (cj + 0.5) * H
                ok = (dy2 + (cx - qx) ** 2 <= qw2) & (ci >= 0) & (ci < n) & (cj >= 0) & (cj < n)
                mask[ci[ok], cj[ok]] = True


def spaces(mask: np.ndarray, x0: float, y0: float) -> dict:
    n = mask.shape[0]
    free = ~mask
    ident = np.arange(n * n).reshape(n, n)
    h = free[:, :-1] & free[:, 1:]
    v = free[:-1, :] & free[1:, :]
    rows = np.r_[ident[:, :-1][h], ident[:-1, :][v]]
    cols = np.r_[ident[:, 1:][h], ident[1:, :][v]]
    count, lab = csgraph.connected_components(sparse.coo_matrix((np.ones(len(rows), np.int8), (rows, cols)), shape=(n * n, n * n)), directed=False)
    lab = lab.reshape(n, n)
    lab_free = lab[free]
    size = np.bincount(lab_free, minlength=count)
    ii, jj = np.nonzero(free)
    sx = np.bincount(lab_free, weights=x0 + (jj + 0.5) * H, minlength=count) / np.maximum(size, 1)
    sy = np.bincount(lab_free, weights=y0 + (ii + 0.5) * H, minlength=count) / np.maximum(size, 1)
    is_free = np.zeros(count, bool)
    is_free[np.unique(lab_free)] = True
    open_ = np.zeros(count, bool)
    for line, fr in ((lab[0], free[0]), (lab[-1], free[-1]), (lab[:, 0], free[:, 0]), (lab[:, -1], free[:, -1])):
        open_[np.unique(line[fr])] = True
    keep = is_free & ~open_
    ci, cj = int(np.floor((0.0 - y0) / H)), int(np.floor((0.0 - x0) / H))
    zone_area = None
    if free[ci, cj]:
        keep[lab[ci, cj]] = False
        zone_area = float(size[lab[ci, cj]] * H * H)
    return dict(area=size[keep] * H * H, x=sx[keep], y=sy[keep], zone_area=zone_area)


def main() -> None:
    out = sys.argv[1]
    pairs = [a.split("=", 1) for a in sys.argv[2:]]
    nets = {k: L.load(v) for k, v in pairs}
    order = [k for k, _ in pairs]
    first = nets[order[0]]
    meta = first["meta"]
    res: dict = {"seed": meta["seed"], "field": meta["field"], "states": order, "largest_circle": {}, "slab": {}}
    # ---- what every state shares: the drawn vessels, the barred places
    dr = np.flatnonzero(first["drawn"])
    for k in order[1:]:
        o = nets[k]
        od = np.flatnonzero(o["drawn"])
        same = len(od) == len(dr) and np.array_equal(o["nkey"][o["a"][od]], first["nkey"][first["a"][dr]]) and np.array_equal(o["radius"][od], first["radius"][dr])
        res.setdefault("drawn_vessels_the_same_as_in_" + order[0], {})[k] = bool(same)
    ax, ay, rep, ux, uy = along(first, dr, 0.001)
    ar = first["radius"][dr][rep]
    wall_x = np.r_[ax - ar * uy, ax + ar * uy]
    wall_y = np.r_[ay + ar * ux, ay - ar * ux]
    ang = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    for end in ("a", "b"):
        e = first[end][dr]
        wall_x = np.r_[wall_x, (first["x"][e][:, None] + first["radius"][dr][:, None] * np.cos(ang)).ravel()]
        wall_y = np.r_[wall_y, (first["y"][e][:, None] + first["radius"][dr][:, None] * np.sin(ang)).ravel()]
    zone = np.asarray(meta["avascular_zone_outline_mm"], float)
    zx = np.r_[zone[:, 0], zone[0, 0]]
    zy = np.r_[zone[:, 1], zone[0, 1]]
    seg_len = np.hypot(np.diff(zx), np.diff(zy))
    cnt = np.maximum(1, np.ceil(seg_len / 0.001).astype(int)) + 1
    rep_z = np.repeat(np.arange(len(seg_len)), cnt)
    tz = (np.arange(len(rep_z)) - np.repeat(np.cumsum(cnt) - cnt, cnt)) / np.repeat(cnt - 1, cnt)
    shared = dict(wall=cKDTree(np.column_stack([wall_x, wall_y])), axis=cKDTree(np.column_stack([ax, ay])), axis_r=ar, zone=zone,
                  zone_edge=cKDTree(np.column_stack([zx[rep_z] + tz * np.diff(zx)[rep_z], zy[rep_z] + tz * np.diff(zy)[rep_z]])),
                  disc=np.asarray(meta["anat"]["disc"], float), disc_r=float(meta["anat"]["disc_radius"]))
    cx, cy, side, margin = first["cx"], first["cy"], first["side"], first["margin"]
    g = 0.006
    centres = np.arange(-side / 2 + g / 2, side / 2, g)
    gx, gy = np.meshgrid(cx + centres, cy + centres)
    rr = np.hypot(gx, gy)
    windows = {"the 6 x 6 mm square": np.ones(gx.shape, bool), "ring 1.5 to 3 mm": (rr >= 1.5) & (rr < 3.0), "within 1.5 mm": rr < 1.5, "corners (beyond 3 mm)": rr >= 3.0}
    trees, fields = {}, {}
    for k in order:
        n = nets[k]
        sx, sy, _, _, _ = along(n, np.flatnonzero(~n["drawn"] & (n["bed"] == 1)), 0.001)
        trees[k] = cKDTree(np.column_stack([sx, sy]))
        fields[k] = free_distance(n, gx, gy, trees[k], shared)

    def refine(k: str, x: float, y: float, window: str) -> tuple[float, float, float]:
        fine = np.arange(-0.008, 0.0081, 0.0005)
        fx, fy = np.meshgrid(x + fine, y + fine)
        d = free_distance(nets[k], fx, fy, trees[k], shared)
        r = np.hypot(fx, fy)
        ok = (np.abs(fx - cx) <= side / 2) & (np.abs(fy - cy) <= side / 2)
        if window == "ring 1.5 to 3 mm":
            ok &= (r >= 1.5) & (r < 3.0)
        elif window == "within 1.5 mm":
            ok &= r < 1.5
        elif window.startswith("corners"):
            ok &= r >= 3.0
        d = np.where(ok, d, -1.0)
        at = np.unravel_index(int(np.argmax(d)), d.shape)
        return float(d[at]), float(fx[at]), float(fy[at])

    for k in order:
        block = {}
        for wname, w in windows.items():
            d = np.where(w, fields[k], -1.0)
            at = np.unravel_index(int(np.argmax(d)), d.shape)
            rad, x, y = refine(k, float(gx[at]), float(gy[at]), wname)
            row = {"um_across": round(2000 * rad, 1), "x": round(x, 3), "y": round(y, 3), "mm_from_the_fovea": round(float(np.hypot(x, y)), 3)}
            others = {}
            for o in order:
                if o == k:
                    continue
                here = float(free_distance(nets[o], np.array([[x]]), np.array([[y]]), trees[o], shared)[0, 0])
                inside = trees[o].query_ball_point([x, y], rad - 1e-9, return_length=True)
                others[o] = {"um_across_about_the_same_centre": round(2000 * here, 1), "mm_of_its_superficial_bed_inside_this_circle (about)": round(0.001 * float(inside), 3)}
            row["the_same_place_in"] = others
            block[wname] = row
        res["largest_circle"][k] = block
    # ---- the slab, the drawn mask, the closed spaces
    x0, y0 = cx - side / 2 - margin, cy - side / 2 - margin
    npx = int(round((side + 2 * margin) / H))
    for k in order:
        n = nets[k]
        lay = np.load(n["prefix"] + "_layers.npz")
        below = n["mz"] - bilinear(lay["x"].astype(float), lay["y"].astype(float), lay["z_ipl_inl"].astype(float), n["mx"], n["my"])
        nd = ~n["drawn"]
        row = {"share_of_each_bed_above_the_boundary (length, what is saved)": {L.BEDS[b]: round(float(n["len3"][nd & (n["bed"] == b) & (below < 0)].sum() / max(n["len3"][nd & (n["bed"] == b)].sum(), 1e-12)), 4) for b in range(5)},
               "share_of_each_bed_above_10um_over_it": {L.BEDS[b]: round(float(n["len3"][nd & (n["bed"] == b) & (below < -0.010)].sum() / max(n["len3"][nd & (n["bed"] == b)].sum(), 1e-12)), 4) for b in range(5)}}
        dx_, dy_, drep, _, _ = along(n, np.flatnonzero(n["drawn"]), 0.0015)
        dw = n["radius"][n["drawn"]][drep] + BLUR
        for view, cut in (("slab", 0.0), ("slab10", -0.010), ("superficial bed alone", None)):
            idx = np.flatnonzero(nd & ((below < cut) if cut is not None else (n["bed"] == 1)))
            sx, sy, srep, _, _ = along(n, idx, 0.0015)
            for mname, sw in (("own", n["radius"][idx][srep] + BLUR), ("21um", np.full(len(srep), 0.0105))):
                if view != "slab" and mname == "21um":
                    continue
                mask = np.zeros((npx, npx), bool)
                paint(mask, x0, y0, dx_, dy_, dw)
                paint(mask, x0, y0, sx, sy, sw)
                sp = spaces(mask, x0, y0)
                inside = (np.abs(sp["x"] - cx) <= side / 2) & (np.abs(sp["y"] - cy) <= side / 2)
                r = np.hypot(sp["x"], sp["y"])
                big = inside & (sp["area"] > 0.03)
                o = np.argsort(-np.where(big, sp["area"], 0))[: int(big.sum())]
                row[f"{view} | mask {mname}"] = {
                    "vessel_share_of_the_pixels_in_the_square": round(float(mask[int(margin / H) : npx - int(margin / H), int(margin / H) : npx - int(margin / H)].mean()), 4),
                    "closed_spaces_in_the_square": int(inside.sum()), "above_0.03mm2": int(big.sum()), "above_0.03mm2_within_1mm": int((big & (r < 1.0)).sum()), "above_0.03mm2_within_1.5mm": int((big & (r < 1.5)).sum()),
                    "above_0.03mm2_ring_1.5_to_3mm": int((big & (r >= 1.5) & (r < 3.0)).sum()), "above_0.03mm2_corners": int((big & (r >= 3.0)).sum()), "above_0.05mm2": int((inside & (sp["area"] > 0.05)).sum()),
                    "above_0.02mm2": int((inside & (sp["area"] > 0.02)).sum()), "largest_mm2": round(float(sp["area"][inside].max()), 4) if inside.any() else None,
                    "space_of_the_fovea_mm2": None if sp["zone_area"] is None else round(sp["zone_area"], 4),
                    "the_spaces_above_0.03mm2 (mm2, x, y)": [[round(float(sp["area"][i]), 4), round(float(sp["x"][i]), 2), round(float(sp["y"][i]), 2)] for i in o[:40]]}
        res["slab"][k] = row
    json.dump(res, open(out, "w"), indent=1)
    for k in order:
        c = res["largest_circle"][k]
        s = res["slab"][k]
        print(k, "| circle: square", c["the 6 x 6 mm square"]["um_across"], "ring", c["ring 1.5 to 3 mm"]["um_across"], "inner", c["within 1.5 mm"]["um_across"], "corner", c["corners (beyond 3 mm)"]["um_across"],
              "| slab own >0.03:", s["slab | mask own"]["above_0.03mm2"], "(within 1 mm", s["slab | mask own"]["above_0.03mm2_within_1mm"], "ring", s["slab | mask own"]["above_0.03mm2_ring_1.5_to_3mm"], ") 21um:", s["slab | mask 21um"]["above_0.03mm2"],
              "| slab10 own:", s["slab10 | mask own"]["above_0.03mm2"], "| bed1 alone own:", s["superficial bed alone | mask own"]["above_0.03mm2"])


if __name__ == "__main__":
    main()
