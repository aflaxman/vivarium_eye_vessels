# COPY for the bounded experiment. Source: octa/macula/engine_verify/code/macula.py, unchanged but for this line.
"""The counts near the macula, on node tables, by my own code (nothing imported from the study or from the
earlier verification; their definitions were read and are followed where a name says so).

    measure(nodes) -> dict of numbers of one eye

Lumen is the lumen the eye has: 2000 x radius of the row (um). The fovea is the origin. A "row" is a segment
of the node table (parent -> node).

- rows across a circle: every intersection of a segment with the circle (a segment that cuts it twice counts
  twice: the study's definition); `net_...`: segments with one end inside and one outside (my second reading);
- straight rows aimed at the fovea: a crossing whose segment lies within 20 degrees of the radius there and
  whose course, 100 um towards the root and 100 um towards the leaves along the child of the largest flow,
  is at most 1.03 times its chord (the study's definition); `straight_rms`: the same with a course that lies
  at most 3 um rms off its fitted line (my second reading);
- supplying vessels: rows of 20 um and more whose parent end lies outside the circle of 1.5 mm and whose own
  end lies on or inside it; each is followed along the child of the largest flow for 1.2 mm of path, and every
  other child on the way is a side branch (the study's definition, both systems; here also arteries alone);
- round the fovea: length of rows of 20 um (25 um) and more whose direction lies more than 60 degrees off the
  radius at their middle, by the distance of the middle from the fovea;
- nearest approach: the least distance from the fovea of any point of a row of that lumen (the study takes
  the nodes; both are given).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CIRCLES = (0.45, 0.6, 0.8, 1.0, 1.2, 1.5, 1.8, 2.1, 2.4, 2.7, 3.0)
CLASSES = (("all", 0.0), ("ge15", 15.0), ("ge20", 20.0), ("ge25", 25.0), ("ge30", 30.0))


def arrays(nodes: pd.DataFrame) -> dict:
    x = nodes["x"].to_numpy(float)
    y = nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(np.int64)
    flow = nodes["flow"].to_numpy(float)
    n = len(nodes)
    rows = np.flatnonzero(parent >= 0)
    # the child of the largest flow of every node (ties: the lower row), and the children of every node
    order = rows[np.lexsort((rows, -flow[rows], parent[rows]))]
    first = np.r_[True, parent[order][1:] != parent[order][:-1]]
    main = np.full(n, -1, np.int64)
    main[parent[order][first]] = order[first]
    kids = np.bincount(parent[rows], minlength=n)
    return dict(
        x=x,
        y=y,
        parent=parent,
        vtype=nodes["vtype"].to_numpy().astype(int),
        lumen=2000.0 * nodes["radius"].to_numpy(float),
        flow=flow,
        rows=rows,
        main=main,
        kids=kids,
        n=n,
    )


def circle_crossings(a: dict, radius: float) -> list[tuple[int, float]]:
    """(row, t) of every intersection of the segment parent -> row with the circle, 0 <= t < 1."""
    rows = a["rows"]
    px, py = a["x"][a["parent"][rows]], a["y"][a["parent"][rows]]
    dx, dy = a["x"][rows] - px, a["y"][rows] - py
    dd = dx * dx + dy * dy
    ok = dd > 0
    t0 = np.where(ok, -(px * dx + py * dy) / np.where(ok, dd, 1.0), 0.0)
    h2 = (px + t0 * dx) ** 2 + (py + t0 * dy) ** 2
    hit = ok & (h2 < radius * radius)
    half = np.sqrt(np.where(hit, (radius * radius - h2) / np.where(ok, dd, 1.0), 0.0))
    out = []
    for t in (t0 - half, t0 + half):
        for i in np.flatnonzero(hit & (t >= 0.0) & (t < 1.0)):
            out.append((int(rows[i]), float(t[i])))
    return out


def course(a: dict, row: int, t: float, reach: float = 0.1) -> np.ndarray | None:
    """The points of the course through the crossing: `reach` mm towards the root and `reach` mm towards the
    leaves along the child of the largest flow. None when the vessel ends before either."""
    x, y, parent, main = a["x"], a["y"], a["parent"], a["main"]
    p = parent[row]
    start = np.array([x[p] + t * (x[row] - x[p]), y[p] + t * (y[row] - y[p])])

    def walk(node: int, step) -> list[np.ndarray] | None:
        points, left, here = [start], reach, start
        while node >= 0:
            nxt = np.array([x[node], y[node]])
            seg = float(np.hypot(*(nxt - here)))
            if seg >= left:
                points.append(here + (nxt - here) * (left / max(seg, 1e-15)))
                return points
            points.append(nxt)
            left -= seg
            here = nxt
            node = step(node)
        return None

    up = walk(int(p), lambda k: int(parent[k]))
    down = walk(int(row), lambda k: int(main[k]))
    if up is None or down is None:
        return None
    return np.array(up[::-1] + down[1:])


def rms_off_line(path: np.ndarray) -> float:
    """Root mean square distance (um) of a course from its fitted straight line, sampled every 5 um."""
    s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
    u = np.linspace(0.0, s[-1], int(round(s[-1] / 0.005)) + 1)
    pts = np.c_[np.interp(u, s, path[:, 0]), np.interp(u, s, path[:, 1])]
    pts = pts - pts.mean(axis=0)
    cov = pts.T @ pts / len(pts)
    return float(np.sqrt(max(np.linalg.eigvalsh(cov)[0], 0.0)) * 1000.0)


def supplying(a: dict, entry: float = 1.5, least_um: float = 20.0, follow: float = 1.2) -> list[dict]:
    x, y, parent, main, kids, lumen = a["x"], a["y"], a["parent"], a["main"], a["kids"], a["lumen"]
    r = np.hypot(x, y)
    rows = a["rows"]
    start = rows[(r[parent[rows]] > entry) & (r[rows] <= entry) & (lumen[rows] >= least_um)]
    out = []
    children: dict[int, list[int]] = {}
    for i in rows:
        children.setdefault(int(parent[i]), []).append(int(i))
    for i in start:
        here, done, branches, side = int(i), 0.0, 0, []
        while done < follow and kids[here] > 0:
            nxt = int(main[here])
            others = [k for k in children[here] if k != nxt]
            branches += len(others)
            side += [float(lumen[k]) for k in others]
            done += float(np.hypot(x[nxt] - x[here], y[nxt] - y[here]))
            here = nxt
        out.append(
            dict(
                vtype=int(a["vtype"][i]),
                lumen_start=float(lumen[i]),
                lumen_end=float(lumen[here]),
                length=done,
                side_branches=branches,
                side_lumens=side,
                whole=bool(done >= follow),
            )
        )
    return out


def measure(nodes: pd.DataFrame) -> dict:
    a = arrays(nodes)
    x, y, parent, lumen, vtype, rows = a["x"], a["y"], a["parent"], a["lumen"], a["vtype"], a["rows"]
    out: dict = {"rows": int(len(rows))}
    r = np.hypot(x, y)
    for radius in CIRCLES:
        key = f"{radius:g}"
        hits = circle_crossings(a, radius)
        lum = np.array([lumen[row] for row, _ in hits])
        for name, cut in CLASSES:
            out[f"across_{key}_{name}"] = int((lum >= cut).sum())
        net = (r[parent[rows]] > radius) != (r[rows] > radius)
        out[f"net_across_{key}_all"] = int(net.sum())
        out[f"net_across_{key}_ge15"] = int((net & (lumen[rows] >= 15)).sum())
        if radius > 1.2 or radius < 0.6:
            continue
        straight = straight_15 = straight_rms = radial = followed = 0
        wide = wide_radial = wide_followed = wide_straight = 0
        for row, t in hits:
            p = parent[row]
            c = np.array([x[p] + t * (x[row] - x[p]), y[p] + t * (y[row] - y[p])])
            d = np.array([x[row] - x[p], y[row] - y[p]])
            cos = abs(float(d @ c)) / max(float(np.hypot(*d)) * float(np.hypot(*c)), 1e-15)
            aimed = np.degrees(np.arccos(min(cos, 1.0))) <= 20.0
            radial += aimed
            path = course(a, row, t)
            is_wide = lumen[row] >= 20.0 and radius >= 0.8
            wide += is_wide
            wide_radial += bool(is_wide and aimed)
            if path is None:
                continue
            followed += 1
            wide_followed += is_wide
            chord = float(np.hypot(*(path[-1] - path[0])))
            is_straight = 0.2 / max(chord, 1e-12) <= 1.03
            wide_straight += bool(is_wide and is_straight)
            if aimed and is_straight:
                straight += 1
                straight_15 += lumen[row] >= 15.0
            if aimed and rms_off_line(path) <= 3.0:
                straight_rms += 1
        out[f"straight_radial_{key}"] = int(straight)
        out[f"straight_radial_{key}_ge15"] = int(straight_15)
        out[f"straight_rms_radial_{key}"] = int(straight_rms)
        out[f"radial_{key}"] = int(radial)
        out[f"followed_{key}"] = int(followed)
        out[f"wide_{key}"] = int(wide)
        out[f"wide_radial_{key}"] = int(wide_radial)
        out[f"wide_followed_{key}"] = int(wide_followed)
        out[f"wide_straight_{key}"] = int(wide_straight)
    sup = supplying(a)
    out["supplying"] = len(sup)
    out["supplying_arterial"] = sum(s["vtype"] == 1 for s in sup)
    for name, chosen in (("", sup), ("_arterial", [s for s in sup if s["vtype"] == 1])):
        out[f"supplying_side_branches{name}"] = int(sum(s["side_branches"] for s in chosen))
        out[f"supplying_length{name}"] = float(sum(s["length"] for s in chosen))
    out["supplying_lumen_start"] = [s["lumen_start"] for s in sup]
    out["supplying_lumen_end_whole"] = [s["lumen_end"] for s in sup if s["whole"]]
    out["supplying_side_lumens"] = [v for s in sup for v in s["side_lumens"]]
    # round the fovea
    px, py = x[parent[rows]], y[parent[rows]]
    qx, qy = x[rows], y[rows]
    mx, my = 0.5 * (px + qx), 0.5 * (py + qy)
    length = np.hypot(qx - px, qy - py)
    dist = np.hypot(mx, my)
    cos = np.abs((qx - px) * mx + (qy - py) * my) / np.maximum(length * dist, 1e-15)
    for name, lo, hi in (("within_0.8", 0.0, 0.8), ("0.8_to_1.5", 0.8, 1.5), ("1.5_to_2.4", 1.5, 2.4), ("2.4_to_3.5", 2.4, 3.5)):
        zone = (dist >= lo) & (dist < hi)
        for cut in (20.0, 25.0):
            sel = zone & (lumen[rows] >= cut)
            out[f"length_{name}_ge{cut:.0f}"] = float(length[sel].sum())
            out[f"round_{name}_ge{cut:.0f}"] = float(length[sel & (cos < 0.5)].sum())
        out[f"length_{name}_all"] = float(length[zone].sum())
        out[f"length_{name}_lt15"] = float(length[zone & (lumen[rows] < 15)].sum())
        out[f"length_{name}_15to20"] = float(length[zone & (lumen[rows] >= 15) & (lumen[rows] < 20)].sum())
    # nearest approach: any point of a row (the nearest point of the segment), and the nodes
    t = np.clip(-(px * (qx - px) + py * (qy - py)) / np.maximum(length**2, 1e-30), 0.0, 1.0)
    nearest = np.hypot(px + t * (qx - px), py + t * (qy - py))
    for cut in (20.0, 25.0, 30.0, 40.0):
        sel = lumen[rows] >= cut
        out[f"nearest_ge{cut:.0f}"] = float(nearest[sel].min()) if sel.any() else float("nan")
        out[f"nearest_node_ge{cut:.0f}"] = float(r[rows][sel].min()) if sel.any() else float("nan")
    out["nearest_any"] = float(nearest.min())
    # ends and forks within 1.5 mm
    inside = r[rows] <= 1.5
    out["terminals_within_1.5"] = int((inside & (a["kids"][rows] == 0)).sum())
    out["forks_within_1.5"] = int(((r <= 1.5) & (a["kids"] >= 2)).sum())
    return out
