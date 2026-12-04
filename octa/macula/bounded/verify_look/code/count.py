"""What I saw on the sheets, counted on the node tables: my own code, on my own node tables.

    py.sh code/count.py [SEED ...]      -> work/counts/SEED.json   (every eye of common.EYES by default)
    py.sh code/count.py --selftest      -> a table drawn by hand whose answers are known

A ROW is a row of the node table with a parent: the straight piece from its parent to itself, with the lumen
the eye has (2000 x radius, um). "From the fovea" is the distance of the nearest point of the piece.
The RIM is the planned outline of the avascular zone of the eye (static zone_radius); a row is "at the rim"
when its middle lies less than 0.15 mm outside the outline (or inside it).

a  wide vessel at the rim   nearest row of 40 / 30 / 25 um and more (mm from the fovea); the widest row
                            within 0.6 and 0.8 mm; the widest row at the rim; rows of 30 and of 40 um: the
                            least distance of their middle from the outline
b  rails along the rim      length of rows of 20 um (25 um) and more whose middle lies less than 0.3 mm outside
                            the outline and which run more than 60 degrees off the radius
c  rings of thin vessels    rows under 15 um with their middle 0.8 to 1.5 mm from the fovea: share of their
                            length within 30 degrees of the radius / more than 60 degrees off it
d  twigs at right angles,   every side branch (a child of a fork that is not the child with the most flow)
   combs                    of a fork within 2.4 mm (and within 1.5 mm) whose course is at least 80 um long:
                            the angle between the first 80 um of its course and the course of its trunk from
                            80 um before the fork to 80 um after it; "at a right angle" is 70 to 110 degrees.
                            A comb: four or more such twigs on 0.5 mm of one trunk
e  artery and vein side by  length of arterial rows of 20 um and more within 2 mm whose middle has the middle
   side; braids             of a venous row of 20 um and more within 0.1 mm that runs within 30 degrees of
                            it; a braid: two proper crossings of rows of 12 um and more, less than 0.4 mm
                            apart, of one arterial course with one venous course (within 1.8 mm)
f  bare patches             share of the tissue farther than 0.15 mm from every row (rings 0.8 to 1.5, 1.5 to
                            2, 2 to 2.4, 2.4 to 3 mm); the largest patch of such tissue between 0.8 and 2.4 mm
                            (mm2); the greatest distance from every row there (mm)
g  an emptier macula        drawn length per area (mm/mm2) in the rings 0.5 to 0.8, 0.8 to 1.5, 1.5 to 2,
                            2 to 2.4, 2.4 to 3, 3 to 4 mm; and the ring 0.8 to 2 mm over the ring 2.4 to 4 mm
h  the sunburst             rows across the circles of 0.8, 1.0 and 1.2 mm: all, of 15 um and of 20 um and
                            more; spokes on each: crossings whose course of 200 um (100 um towards the root,
                            100 um along the child with the most flow) is straight (length over chord at most
                            1.03) and within 20 degrees of the radius (the harness's definition of a spoke of
                            a picture, on the node table)
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.spatial import cKDTree

from common import EYES, ORDER, WORK, load_nodes, load_static


class Table:
    """The node table as arrays over its rows in table order."""

    def __init__(self, nodes: pd.DataFrame) -> None:
        index = nodes.index.to_numpy()
        position = np.full(int(index.max()) + 2, -1, dtype=np.int64)
        position[index] = np.arange(len(index))
        parent = nodes["parent"].to_numpy()
        self.par = np.where(parent >= 0, position[np.maximum(parent, 0)], -1)
        self.x, self.y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
        self.lumen = 2000.0 * nodes["radius"].to_numpy(float)
        self.kind = nodes["vtype"].to_numpy()
        self.flow = nodes["flow"].to_numpy(float)
        self.has = self.par >= 0
        n = len(index)
        order = np.argsort(np.where(self.has, self.par, n), kind="stable")
        counts = np.bincount(self.par[self.has], minlength=n)
        self.child_start = np.concatenate([[0], np.cumsum(counts)])
        self.child_list = order[: int(counts.sum())]
        p = np.maximum(self.par, 0)
        self.ax, self.ay = self.x[p], self.y[p]
        self.length = np.where(self.has, np.hypot(self.x - self.ax, self.y - self.ay), 0.0)
        self.mx, self.my = (self.x + self.ax) / 2, (self.y + self.ay) / 2
        self.mr = np.hypot(self.mx, self.my)
        # nearest point of the piece to the fovea
        dx, dy = self.x - self.ax, self.y - self.ay
        t = np.clip(-(self.ax * dx + self.ay * dy) / np.maximum(dx * dx + dy * dy, 1e-30), 0.0, 1.0)
        self.near = np.hypot(self.ax + t * dx, self.ay + t * dy)
        # main child: the one with the most flow (then the widest)
        self.main = np.full(n, -1, dtype=np.int64)
        for node in np.flatnonzero(counts > 0):
            kids = self.children(node)
            self.main[node] = kids[np.lexsort((self.lumen[kids], self.flow[kids]))[-1]]

    def children(self, node: int) -> np.ndarray:
        return self.child_list[self.child_start[node] : self.child_start[node + 1]]

    def down(self, node: int, reach: float) -> tuple[np.ndarray, float]:
        """The point `reach` mm along the main course below `node` (or its end), and the length walked."""
        walked, here = 0.0, node
        while walked < reach and self.main[here] >= 0:
            nxt = self.main[here]
            step = self.length[nxt]
            if walked + step >= reach and step > 0:
                f = (reach - walked) / step
                return np.array([self.x[here] + f * (self.x[nxt] - self.x[here]), self.y[here] + f * (self.y[nxt] - self.y[here])]), reach
            walked, here = walked + step, nxt
        return np.array([self.x[here], self.y[here]]), walked

    def up(self, node: int, reach: float) -> tuple[np.ndarray, float]:
        walked, here = 0.0, node
        while walked < reach and self.par[here] >= 0:
            nxt = self.par[here]
            step = self.length[here]
            if walked + step >= reach and step > 0:
                f = (reach - walked) / step
                return np.array([self.x[here] + f * (self.x[nxt] - self.x[here]), self.y[here] + f * (self.y[nxt] - self.y[here])]), reach
            walked, here = walked + step, nxt
        return np.array([self.x[here], self.y[here]]), walked


def off_radius(dx: np.ndarray, dy: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """Angle (degrees, 0 to 90) between a direction and the radius at a place."""
    a = np.abs(dx * px + dy * py) / np.maximum(np.hypot(dx, dy) * np.hypot(px, py), 1e-30)
    return np.degrees(np.arccos(np.clip(a, 0.0, 1.0)))


def zone_radius_at(static: dict, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    theta = np.mod(np.arctan2(y, x), 2 * np.pi)
    return np.interp(theta, static["zone_theta"], static["zone_radius"])


def proper_crossings(t: Table, rows_a: np.ndarray, rows_b: np.ndarray) -> list[tuple[int, int, float, float]]:
    """Pairs (row of a, row of b, x, y) whose pieces cross properly."""
    if len(rows_a) == 0 or len(rows_b) == 0:
        return []
    out = []
    tree = cKDTree(np.c_[t.mx[rows_b], t.my[rows_b]])
    reach = float(t.length[rows_a].max() + t.length[rows_b].max()) / 2 + 1e-9
    for i, near in zip(rows_a, tree.query_ball_point(np.c_[t.mx[rows_a], t.my[rows_a]], reach)):
        if not near:
            continue
        j = rows_b[np.asarray(near)]
        p, r = np.array([t.ax[i], t.ay[i]]), np.array([t.x[i] - t.ax[i], t.y[i] - t.ay[i]])
        qx, qy, sx, sy = t.ax[j], t.ay[j], t.x[j] - t.ax[j], t.y[j] - t.ay[j]
        denom = r[0] * sy - r[1] * sx
        with np.errstate(divide="ignore", invalid="ignore"):
            u = ((qx - p[0]) * sy - (qy - p[1]) * sx) / denom
            w = ((qx - p[0]) * r[1] - (qy - p[1]) * r[0]) / denom
        hit = (np.abs(denom) > 1e-18) & (u > 1e-9) & (u < 1 - 1e-9) & (w > 1e-9) & (w < 1 - 1e-9)
        for jj, uu in zip(j[hit], u[hit]):
            out.append((int(i), int(jj), float(p[0] + uu * r[0]), float(p[1] + uu * r[1])))
    return out


def same_course(t: Table, a: int, b: int, steps: int = 80) -> bool:
    """Whether one row lies towards the root from the other (within `steps` rows)."""
    for first, second in ((a, b), (b, a)):
        here = first
        for _ in range(steps):
            if here == second:
                return True
            here = t.par[here]
            if here < 0:
                break
    return False


def count(nodes: pd.DataFrame, static: dict) -> dict:
    t = Table(nodes)
    has = t.has
    out: dict = {"rows": int(has.sum())}
    # a ------------------------------------------------------------------ wide vessel at the rim
    for cut in (25, 30, 40, 60):
        sel = has & (t.lumen >= cut)
        out[f"nearest_{cut}"] = float(t.near[sel].min()) if sel.any() else float("nan")
    for reach in (0.6, 0.8):
        sel = has & (t.near < reach)
        out[f"widest_within_{reach}"] = float(t.lumen[sel].max()) if sel.any() else float("nan")
    rim = t.mr - zone_radius_at(static, t.mx, t.my)
    sel = has & (rim < 0.15)
    out["widest_at_rim"] = float(t.lumen[sel].max()) if sel.any() else float("nan")
    for cut in (30, 40):
        sel = has & (t.lumen >= cut)
        out[f"rim_distance_{cut}"] = float(rim[sel].min()) if sel.any() else float("nan")
    out["rows_inside_outline_mm"] = float(t.length[has & (rim < 0)].sum())
    # b ------------------------------------------------------------------ rails along the rim
    angle = off_radius(t.x - t.ax, t.y - t.ay, t.mx, t.my)
    for cut in (20, 25, 30):
        sel = has & (t.lumen >= cut) & (rim < 0.3) & (angle > 60)
        out[f"along_rim_mm_{cut}"] = float(t.length[sel].sum())
    # c ------------------------------------------------------------------ direction of thin rows
    for name, lo, hi in (("0.8_1.5", 0.8, 1.5), ("1.5_2.0", 1.5, 2.0)):
        sel = has & (t.lumen < 15) & (t.mr >= lo) & (t.mr < hi)
        total = float(t.length[sel].sum())
        out[f"thin_mm_{name}"] = total
        out[f"thin_radial_{name}"] = float(t.length[sel & (angle < 30)].sum() / total) if total else float("nan")
        out[f"thin_round_{name}"] = float(t.length[sel & (angle > 60)].sum() / total) if total else float("nan")
    # d ------------------------------------------------------------------ twigs at right angles, combs
    counts = t.child_start[1:] - t.child_start[:-1]
    forks = np.flatnonzero((counts >= 2) & (np.hypot(t.x, t.y) < 2.4))
    twig_angle, twig_fork, twig_thin, twig_trunk = [], [], [], []
    for fork in forks:
        before, walked_up = t.up(fork, 0.08)
        after, walked_down = t.down(fork, 0.08)
        if walked_up < 0.04 or walked_down < 0.04:
            continue
        trunk = after - before
        here = np.array([t.x[fork], t.y[fork]])
        for child in t.children(fork):
            if child == t.main[fork]:
                continue
            end, walked = t.down(child, 0.08 - min(t.length[child], 0.08))
            walked += t.length[child]
            if walked < 0.08 - 1e-9:
                continue
            twig = end - here
            cosine = float(np.dot(twig, trunk) / max(np.hypot(*twig) * np.hypot(*trunk), 1e-30))
            twig_angle.append(np.degrees(np.arccos(np.clip(cosine, -1, 1))))
            twig_fork.append(fork)
            twig_thin.append(t.lumen[child] < 15)
            twig_trunk.append(t.lumen[t.main[fork]])
    twig_angle, twig_fork, twig_thin, twig_trunk = np.array(twig_angle), np.array(twig_fork, dtype=np.int64), np.array(twig_thin, dtype=bool), np.array(twig_trunk)
    right = (twig_angle >= 70) & (twig_angle <= 110) if len(twig_angle) else np.zeros(0, bool)
    fork_r = np.hypot(t.x[twig_fork], t.y[twig_fork]) if len(twig_fork) else np.zeros(0)
    for name, sel in (("2.4", np.ones(len(right), bool)), ("1.5", fork_r < 1.5)):
        out[f"twigs_{name}"] = int(sel.sum())
        out[f"twigs_right_{name}"] = int((right & sel).sum())
        out[f"twigs_right_share_{name}"] = float((right & sel).sum() / max(int(sel.sum()), 1))
        out[f"twigs_back_{name}"] = int(((twig_angle > 110) & sel).sum())
        out[f"twig_angle_median_{name}"] = float(np.median(twig_angle[sel])) if sel.any() else float("nan")
    # combs: four or more right-angle twigs on 0.5 mm of one trunk (the trunk: main courses)
    is_right_fork = np.zeros(len(t.x), dtype=np.int64)
    np.add.at(is_right_fork, twig_fork[right], 1)
    combs, in_combs, visited = 0, 0, np.zeros(len(t.x), bool)
    heads = np.flatnonzero((t.par < 0) | (has & (t.main[np.maximum(t.par, 0)] != np.arange(len(t.x)))))
    for head in heads:
        places, s, here = [], 0.0, head
        while here >= 0 and not visited[here]:
            visited[here] = True
            places += [s] * int(is_right_fork[here])
            nxt = t.main[here]
            if nxt < 0:
                break
            s += t.length[nxt]
            here = nxt
        i = 0
        while i < len(places):
            j = i
            while j + 1 < len(places) and places[j + 1] - places[i] <= 0.5:
                j += 1
            if j - i + 1 >= 4:
                combs += 1
                in_combs += j - i + 1
                i = j + 1
            else:
                i += 1
    out["combs"] = combs
    out["twigs_in_combs"] = in_combs
    # e ------------------------------------------------------------------ artery and vein side by side; braids
    art = np.flatnonzero(has & (t.kind == 1) & (t.lumen >= 20) & (t.mr < 2.0))
    ven = np.flatnonzero(has & (t.kind == 2) & (t.lumen >= 20) & (t.mr < 2.2))
    side = 0.0
    if len(art) and len(ven):
        tree = cKDTree(np.c_[t.mx[ven], t.my[ven]])
        dist, near = tree.query(np.c_[t.mx[art], t.my[art]])
        v = ven[near]
        cosine = np.abs((t.x[art] - t.ax[art]) * (t.x[v] - t.ax[v]) + (t.y[art] - t.ay[art]) * (t.y[v] - t.ay[v])) / np.maximum(t.length[art] * t.length[v], 1e-30)
        side = float(t.length[art][(dist < 0.1) & (cosine > np.cos(np.radians(30)))].sum())
    out["artery_beside_vein_mm"] = side
    art = np.flatnonzero(has & (t.kind == 1) & (t.lumen >= 12) & (t.mr < 1.8))
    ven = np.flatnonzero(has & (t.kind == 2) & (t.lumen >= 12) & (t.mr < 1.8))
    crossings = proper_crossings(t, art, ven)
    out["av_crossings_1.8"] = len(crossings)
    braids = 0
    for i in range(len(crossings)):
        for j in range(i + 1, len(crossings)):
            a1, v1, x1, y1 = crossings[i]
            a2, v2, x2, y2 = crossings[j]
            if np.hypot(x1 - x2, y1 - y2) < 0.4 and same_course(t, a1, a2) and same_course(t, v1, v2):
                braids += 1
    out["braids"] = braids
    # f ------------------------------------------------------------------ bare patches
    px = 0.01
    half = 3.3
    size = int(round(2 * half / px))
    mask = np.zeros((size, size), bool)
    sel = np.flatnonzero(has & (np.minimum(np.abs(t.mx), np.abs(t.my)) < half + 0.2) & (t.mr < 1.5 * half))
    steps = np.maximum(np.ceil(t.length[sel] / 0.004).astype(int), 1)
    for k in range(int(steps.max()) + 1):
        f = np.minimum(k / steps, 1.0)
        cx = ((t.ax[sel] + f * (t.x[sel] - t.ax[sel]) + half) / px).astype(int)
        cy = ((t.ay[sel] + f * (t.y[sel] - t.ay[sel]) + half) / px).astype(int)
        ok = (cx >= 0) & (cx < size) & (cy >= 0) & (cy < size)
        mask[cy[ok], cx[ok]] = True
    far = ndimage.distance_transform_edt(~mask) * px
    gy, gx = np.indices(mask.shape)
    gr = np.hypot((gx + 0.5) * px - half, (gy + 0.5) * px - half)
    for name, lo, hi in (("0.8_1.5", 0.8, 1.5), ("1.5_2.0", 1.5, 2.0), ("2.0_2.4", 2.0, 2.4), ("2.4_3.0", 2.4, 3.0)):
        ring = (gr >= lo) & (gr < hi)
        out[f"far_share_{name}"] = float((far[ring] > 0.15).mean())
    ring = (gr >= 0.8) & (gr < 2.4)
    out["greatest_distance_0.8_2.4"] = float(far[ring].max())
    labels, n_patches = ndimage.label((far > 0.15) & ring)
    out["largest_patch_mm2"] = float(np.bincount(labels.ravel())[1:].max() * px * px) if n_patches else 0.0
    out["patches_over_0.05mm2"] = int((np.bincount(labels.ravel())[1:] * px * px > 0.05).sum()) if n_patches else 0
    # g ------------------------------------------------------------------ density
    for name, lo, hi in (("0.5_0.8", 0.5, 0.8), ("0.8_1.5", 0.8, 1.5), ("1.5_2.0", 1.5, 2.0), ("2.0_2.4", 2.0, 2.4), ("2.4_3.0", 2.4, 3.0), ("3.0_4.0", 3.0, 4.0), ("0.8_2.0", 0.8, 2.0), ("2.4_4.0", 2.4, 4.0)):
        sel = has & (t.mr >= lo) & (t.mr < hi)
        out[f"density_{name}"] = float(t.length[sel].sum() / (np.pi * (hi * hi - lo * lo)))
    out["density_macula_over_surround"] = out["density_0.8_2.0"] / out["density_2.4_4.0"] if out["density_2.4_4.0"] > 0 else float("nan")
    # h ------------------------------------------------------------------ the sunburst
    ra, rb = np.hypot(t.ax, t.ay), np.hypot(t.x, t.y)
    for circle in (0.8, 1.0, 1.2):
        cross = np.flatnonzero(has & ((ra - circle) * (rb - circle) < 0))
        out[f"across_{circle}"] = int(len(cross))
        out[f"across_{circle}_15"] = int((t.lumen[cross] >= 15).sum())
        out[f"across_{circle}_20"] = int((t.lumen[cross] >= 20).sum())
        spokes = spokes15 = 0
        for row in cross:
            top, walked_up = t.up(row, 0.1)
            bottom, walked_down = t.down(row, 0.1)
            if walked_up + walked_down < 0.2 - 1e-9:
                continue
            # length of the course: the chord against what was walked
            chord = float(np.hypot(*(bottom - top)))
            straight = (walked_up + walked_down) / max(chord, 1e-30) <= 1.03
            radial = off_radius(np.array([bottom[0] - top[0]]), np.array([bottom[1] - top[1]]), np.array([t.mx[row]]), np.array([t.my[row]]))[0] <= 20
            if straight and radial:
                spokes += 1
                spokes15 += int(t.lumen[row] >= 15)
        out[f"spokes_{circle}"] = spokes
        out[f"spokes_{circle}_15"] = spokes15
    return out


def selftest() -> None:
    """A table drawn by hand: a straight radial artery of 40 um from (2.013, 0) to (0.513, 0) with four thin
    twigs at right angles 0.1 mm apart (a comb), and a vein of 30 um that crosses the artery twice 0.3 mm
    apart. (The 0.013 keeps every node off the circles and off the crossings.)"""
    rows = []

    def add(x, y, parent, lumen, kind, flow):
        rows.append(dict(x=x, y=y, z=0.0, parent=parent, radius=lumen / 2000.0, vtype=kind, layer=0, link=-1, flow=flow, site=-1))
        return len(rows) - 1

    node = add(2.013, 0.0, -1, 40, 1, 10.0)
    trunk = [node]
    for k in range(1, 31):  # pieces of 0.05 mm down to x = 0.513
        node = add(2.013 - 0.05 * k, 0.0, node, 40, 1, 10.0 - 0.1 * k)
        trunk.append(node)
    for k in (14, 16, 18, 20):  # twigs at x = 1.313, 1.213, 1.113, 1.013, each 0.15 mm long, at a right angle
        tip = trunk[k]
        for j in range(1, 4):
            tip = add(rows[trunk[k]]["x"], 0.05 * j, tip, 10, 1, 0.05)
    vein = add(1.75, -0.5, -1, 30, 2, 5.0)
    for x, y in ((1.75, -0.1), (1.75, 0.1), (1.6, 0.2), (1.45, 0.1), (1.45, -0.1), (1.45, -0.5)):
        vein = add(x, y, vein, 30, 2, 4.0)
    nodes = pd.DataFrame(rows)
    theta = np.linspace(0, 2 * np.pi, 721)
    static = dict(zone_theta=theta, zone_radius=np.full(721, 0.4))
    got = count(nodes, static)
    want = {"nearest_40": 0.513, "nearest_30": 0.513, "widest_within_0.6": 40.0, "widest_at_rim": 40.0, "rim_distance_40": 0.138, "twigs_2.4": 4, "twigs_right_2.4": 4, "combs": 1, "twigs_in_combs": 4,
            "av_crossings_1.8": 2, "braids": 1, "across_1.2": 1, "across_1.2_20": 1, "spokes_1.2": 1, "spokes_1.0": 1, "across_0.8": 1, "thin_round_0.8_1.5": 1.0, "thin_radial_0.8_1.5": 0.0, "along_rim_mm_20": 0.0}
    bad = {k: (got[k], v) for k, v in want.items() if not np.isclose(got[k], v, atol=1e-9)}
    # the thin twigs: 4 x 0.15 mm at 1.0 to 1.3 mm, all at right angles to the radius at their foot
    assert np.isclose(got["thin_mm_0.8_1.5"], 0.6), got["thin_mm_0.8_1.5"]
    # density of the ring 0.5 to 0.8: 0.3 mm of trunk (pieces with their middle in the ring)
    assert np.isclose(got["density_0.5_0.8"], 0.3 / (np.pi * (0.64 - 0.25))), got["density_0.5_0.8"]
    print("selftest:", "passed" if not bad else f"FAILED {bad}", f"({len(want) + 2} checks)")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        raise SystemExit(0)
    seeds = [int(a) for a in sys.argv[1:]] or EYES
    (WORK / "counts").mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        static = load_static(seed)
        result = {name: count(load_nodes(seed, name), static) for name in ORDER}
        (WORK / "counts" / f"{seed}.json").write_text(json.dumps(result, indent=1))
        print(seed, {name: (round(result[name]["nearest_40"], 2), round(result[name]["thin_round_0.8_1.5"], 2), result[name]["combs"], result[name]["across_1.2"], result[name]["spokes_1.2"]) for name in ORDER}, flush=True)
