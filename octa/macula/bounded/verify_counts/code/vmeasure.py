"""The checker's own measurements on the eyes that vgrow.py kept (nothing of the colleague's code or of the
earlier check's is imported; the anatomy card is the package's own function).

    vmeasure.py SEED [SEED ...]      -> work/measure/SEED.json (every variant of the eye that is kept)

Definitions, as the task and the study word them:
  row            a node of the node table with its parent: the straight piece between them, lumen 2000 * radius
  tail           nearest point of a row of 40 um and more (60 um and more) to the fovea; the widest row with a
                 point within 0.8 mm
  held channel   a site with a parent whose channel carries 0.485 mm2 or more in the UNCHANGED eye (state)
  thin rows      rows under 15 um whose middle lies 0.8 to 1.5 mm from the fovea; angle of the row to the radius
                 through its middle; shares of their length
  drawn length   length of the rows inside a ring (rows cut at the ring, pieces of 5 um or less) over its area
  bare tissue    share of the ring farther than 150 um from the axis of any drawn vessel (grid of 10 um)
  supplying      rows of 20 um and more that cross the 1.5 mm circle inwards (parent outside, node inside)
  rows across    hits of rows on the circles of 0.8, 1.0 and 1.2 mm; straight and aimed at the fovea: the row lies
                 within 20 degrees of the radius and its course of 200 um (100 um towards the root, 100 um along
                 the child of the larger flow) is at most 1.03 times its chord
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent.parent
EYES = HERE / "work" / "eyes"
OUT = HERE / "work" / "measure"
VARIANTS = ("U", "S", "S0", "Bm", "B0", "Bs")
PHOTO = 0.485  # mm2: the flow of the thinnest vessel a fundus photograph shows (refine_below, q_vessel)
ROW = 0.07  # mm2: q_min of the geometry: a channel below it is no row
REACH = 2.4


class Eye:
    """What vgrow.py kept of one eye under one variant."""

    def __init__(self, seed: int, variant: str, engine: str = "bounded", folder: Path = EYES) -> None:
        stem = folder / f"{engine}_{seed}_{variant}"
        z = np.load(str(stem) + ".npz")
        self.report = json.loads(Path(str(stem) + ".json").read_text())
        self.seed, self.variant = seed, variant
        self.pts = z["pts"]
        self.weight = z["weight"]
        self.nbr = z["nbr"]
        self.r_site = np.hypot(self.pts[:, 0], self.pts[:, 1])
        self.trees = {}
        for kind, name in ((1, "a"), (2, "v")):
            self.trees[kind] = dict(
                par=z[f"{name}_par"],
                pk=z[f"{name}_pk"],
                flow=z[f"{name}_flow"],
                attached=z[f"{name}_attached"],
                fixed=z[f"{name}_fixed"],
                root=int(z[f"{name}_root"]),
            )
        index = z["node_index"]
        assert np.array_equal(index, np.arange(len(index))), "node ids are not row numbers"
        self.xy = np.c_[z["n_x"], z["n_y"]].astype(float)
        self.parent = z["n_parent"].astype(np.int64)
        self.radius = z["n_radius"].astype(float)
        self.vtype = z["n_vtype"].astype(np.int64)
        self.nflow = z["n_flow"].astype(float)
        self.site = z["n_site"].astype(np.int64)
        self.columns = {k[2:]: z[k] for k in z.files if k.startswith("n_")}
        self.anat = self.report["anat"]
        assert abs(self.anat["fovea"][0]) < 1e-12 and abs(self.anat["fovea"][1]) < 1e-12
        self.rows = np.flatnonzero(self.parent >= 0)
        self.P = self.xy[self.parent[self.rows]]
        self.Q = self.xy[self.rows]
        self.lumen = 2000.0 * self.radius[self.rows]
        self.length = np.hypot(*(self.Q - self.P).T)

    def dataframe(self):
        import pandas as pd

        frame = pd.DataFrame({k: v for k, v in self.columns.items()})
        frame.attrs["anat"] = self.anat
        return frame


# ---------------------------------------------------------------------------------------------- the tail
def nearest_point_distance(P: np.ndarray, Q: np.ndarray) -> np.ndarray:
    """Distance from the origin to the nearest point of every piece P-Q."""
    d = Q - P
    l2 = (d * d).sum(1)
    t = np.clip(-(P * d).sum(1) / np.where(l2 > 0, l2, 1.0), 0.0, 1.0)
    c = P + t[:, None] * d
    return np.hypot(c[:, 0], c[:, 1])


def tail(eye: Eye) -> dict:
    dist = nearest_point_distance(eye.P, eye.Q)
    out = {}
    for cut in (40.0, 60.0):
        sel = eye.lumen >= cut
        out[f"nearest_ge{cut:.0f}_mm"] = float(dist[sel].min()) if sel.any() else float("nan")
    near = dist <= 0.8
    out["widest_within_0.8_um"] = float(eye.lumen[near].max()) if near.any() else float("nan")
    out["ge40_within_0.6"] = bool(out["nearest_ge40_mm"] < 0.6)
    out["ge40_within_0.85"] = bool(out["nearest_ge40_mm"] < 0.85)
    out["ge60_within_0.6"] = bool(out["nearest_ge60_mm"] < 0.6)
    out["ge60_within_0.85"] = bool(out["nearest_ge60_mm"] < 0.85)
    i = int(np.argmin(np.where(eye.lumen >= 40.0, dist, np.inf)))
    out["nearest_ge40_row"] = dict(
        lumen_um=float(eye.lumen[i]), vtype=int(eye.vtype[eye.rows[i]]), site=int(eye.site[eye.rows[i]])
    )
    return out


def card(eye: Eye) -> dict:
    """The package's own card quantity: distance from the fovea to the edge of the nearest labelled vessel
    whose label is wider than 40 (60) um, in disc-fovea distances, against the package's target."""
    from vivarium_eye_vessels.vnv import anatomy

    np.seterr(all="warn")
    network = anatomy.read_network(eye.dataframe())
    targets = anatomy.targets()
    out = {"dfd_mm": float(network.dfd)}
    for limit in (40, 60):
        name = f"fovea_to_vessel_gt{limit}um_dfd"
        value = anatomy.fovea_clearance(network, float(limit)) / network.dfd
        target = targets[name]
        out[name] = float(value)
        out[name + "_tolerances"] = float((value - target.value) / target.tolerance)
        out[name + "_target"] = [float(target.value), float(target.tolerance)]
    return out


# ------------------------------------------------------------------------------------- the held vessels
def first_held(par: np.ndarray, held: np.ndarray) -> np.ndarray:
    """For every site the first site on its way to the root, itself included, that is held; -1 if none."""
    n = len(par)
    label = np.full(n, -2, dtype=np.int64)
    for start in range(n):
        if label[start] != -2:
            continue
        path = []
        here = start
        while True:
            if label[here] != -2:
                found = label[here]
                break
            if held[here]:
                found = here
                break
            if par[here] < 0:
                found = -1
                break
            path.append(here)
            here = par[here]
        if label[here] == -2:
            label[here] = found
        for site in path:
            label[site] = found
    return label


def subtree_sum(par: np.ndarray, attached: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """The demand that hangs on every site: its own and that of every site perfused through it; summed by my
    own walk from the leaves (children before parents), each sum taken with math.fsum."""
    n = len(par)
    children: list[list[int]] = [[] for _ in range(n)]
    for i in np.flatnonzero(par >= 0).tolist():
        children[par[i]].append(i)
    total = np.zeros(n)
    order: list[int] = []
    stack = [i for i in range(n) if par[i] < 0]
    while stack:
        i = stack.pop()
        order.append(i)
        stack.extend(children[i])
    assert len(order) == n, "a cycle: not every site is reached from a site without a parent"
    for i in reversed(order):
        own = float(weight[i]) if attached[i] else 0.0
        total[i] = math.fsum([own] + [total[c] for c in children[i]])
    return total


def held(unchanged: Eye, eye: Eye) -> dict:
    out: dict = {}
    counts = dict(
        channels=0, same_parent=0, flow_bit=0, flow_1e9=0, within_1pct=0, within_10pct=0, below_photo=0,
        below_row=0, new_photo=0, thin_sites=0, thin_on_another_held=0, thin_other_parent=0,
        thin_parent_held=0, thin_held_beyond_reach=0, thin_on_no_held=0,
    )
    whole = dict(channels=0, same_parent=0, flow_bit=0, within_1pct=0, new_photo=0, lost_photo=0,
                 label_changed_sites=0, other_parent_beyond_reach=0)
    largest_ratio, least_ratio, largest_rel = 0.0, np.inf, 0.0
    worst_new = 0.0
    for kind in (1, 2):
        u, x = unchanged.trees[kind], eye.trees[kind]
        channel_u = u["attached"] & (u["par"] >= 0)
        channel_x = x["attached"] & (x["par"] >= 0)
        held_u = channel_u & (u["flow"] >= PHOTO)
        near = unchanged.r_site < REACH
        sel = held_u & near
        ratio = np.where(held_u, x["flow"] / np.where(held_u, u["flow"], 1.0), 1.0)
        counts["channels"] += int(sel.sum())
        counts["same_parent"] += int((sel & (x["par"] == u["par"])).sum())
        counts["flow_bit"] += int((sel & (x["flow"] == u["flow"])).sum())
        counts["flow_1e9"] += int((sel & (np.abs(ratio - 1.0) <= 1e-9)).sum())
        counts["within_1pct"] += int((sel & (np.abs(ratio - 1.0) <= 0.01)).sum())
        counts["within_10pct"] += int((sel & (np.abs(ratio - 1.0) <= 0.10)).sum())
        counts["below_photo"] += int((sel & (x["flow"] < PHOTO)).sum())
        counts["below_row"] += int((sel & (x["flow"] < ROW)).sum())
        new = channel_x & (x["flow"] >= PHOTO) & ~held_u
        counts["new_photo"] += int((new & near).sum())
        if new.any():
            worst_new = max(worst_new, float(x["flow"][new].max()))
        whole["channels"] += int(held_u.sum())
        whole["same_parent"] += int((held_u & (x["par"] == u["par"])).sum())
        whole["flow_bit"] += int((held_u & (x["flow"] == u["flow"])).sum())
        whole["within_1pct"] += int((held_u & (np.abs(ratio - 1.0) <= 0.01)).sum())
        whole["new_photo"] += int(new.sum())
        whole["lost_photo"] += int((held_u & ~(channel_x & (x["flow"] >= PHOTO))).sum())
        whole["other_parent_beyond_reach"] += int((~near & (x["par"] != u["par"])).sum())
        if held_u.any():
            largest_ratio = max(largest_ratio, float(ratio[held_u].max()))
            least_ratio = min(least_ratio, float(ratio[held_u].min()))
            largest_rel = max(largest_rel, float(np.abs(ratio[held_u] - 1.0).max()))
        # the territories: the held channel (of the unchanged eye) on which every site hangs, before and after
        label_u = first_held(u["par"], held_u)
        label_x = first_held(x["par"], held_u)
        thin = channel_u & ~held_u & near
        counts["thin_sites"] += int(thin.sum())
        counts["thin_on_another_held"] += int((thin & (label_u != label_x)).sum())
        counts["thin_other_parent"] += int((thin & (x["par"] != u["par"])).sum())
        counts["thin_parent_held"] += int((thin & held_u[np.where(u["par"] >= 0, u["par"], 0)]).sum())
        counts["thin_on_no_held"] += int((thin & (label_u < 0)).sum())
        counts["thin_held_beyond_reach"] += int(
            (thin & (label_u >= 0) & (unchanged.r_site[np.maximum(label_u, 0)] >= REACH)).sum()
        )
        whole["label_changed_sites"] += int(((label_u != label_x) & channel_u).sum())
    out["within_2.4"] = counts
    out["whole_eye"] = whole
    out["held_largest_flow_ratio"] = largest_ratio
    out["held_least_flow_ratio"] = float(least_ratio)
    out["held_largest_relative_change"] = largest_rel
    out["new_photo_largest_flow"] = worst_new
    return out


def held_rows(unchanged: Eye, eye: Eye) -> dict:
    """The ROWS of the node table that stand for the held channels within 2.4 mm (rows with that site and
    type), unchanged table against the variant's: is the lumen a photograph shows still there?"""

    def by_site(e: Eye) -> dict[tuple[int, int], int]:
        rows = np.flatnonzero((e.site >= 0) & (e.parent >= 0))
        return {(int(e.vtype[r]), int(e.site[r])): int(r) for r in rows}

    mu, mx = by_site(unchanged), by_site(eye)
    n = gone = off1 = off10 = moved10 = moved50 = moved100 = fell = 0
    largest = 0.0
    largest_move = dict(um=0.0, lumen_um=0.0, vtype=0, site=-1, r_mm=0.0)
    largest_move_30 = 0.0
    length_u = length_x = 0.0
    for kind in (1, 2):
        u = unchanged.trees[kind]
        sel = np.flatnonzero(u["attached"] & (u["par"] >= 0) & (u["flow"] >= PHOTO) & (unchanged.r_site < REACH))
        for site in sel.tolist():
            ru = mu.get((kind, site))
            if ru is None:
                continue
            n += 1
            rx = mx.get((kind, site))
            if rx is None:
                gone += 1
                continue
            a, b = unchanged.radius[ru], eye.radius[rx]
            change = abs(b / a - 1.0)
            largest = max(largest, change)
            off1 += change > 0.01
            off10 += change > 0.10
            move = float(np.hypot(*(unchanged.xy[ru] - eye.xy[rx])))
            moved10 += move > 0.010
            moved50 += move > 0.050
            moved100 += move > 0.100
            if 1000.0 * move > largest_move["um"]:
                largest_move = dict(um=1000.0 * move, lumen_um=2000.0 * float(a), vtype=kind, site=site,
                                    r_mm=float(unchanged.r_site[site]))
            if 2000.0 * a >= 30.0:
                largest_move_30 = max(largest_move_30, 1000.0 * move)
            # a row that was photograph-wide in the table (the flow of the ROW at 0.485 or more) and is not now
            fell += bool(unchanged.nflow[ru] >= PHOTO and eye.nflow[rx] < PHOTO)
    # length of rows whose own flow in the TABLE is photograph-wide, within 2.4 mm (middle of the row)
    for e, name in ((unchanged, "u"), (eye, "x")):
        mid = 0.5 * (e.P + e.Q)
        sel = (e.nflow[e.rows] >= PHOTO) & (np.hypot(*mid.T) < REACH)
        if name == "u":
            length_u = float(e.length[sel].sum())
        else:
            length_x = float(e.length[sel].sum())
    # the WIDE rows near the fovea (30 um and more in the unchanged table, the site within 1.5 mm): the rows of
    # which the tail is made. How far does their lumen move, and does one cross 40 um?
    wide = dict(rows=0, off_1pct=0, largest_change=0.0, crossed_40_up=0, crossed_40_down=0, gone=0)
    for (kind, site), ru in mu.items():
        lum_u = 2000.0 * unchanged.radius[ru]
        if lum_u < 30.0 or unchanged.r_site[site] >= 1.5:
            continue
        wide["rows"] += 1
        rx = mx.get((kind, site))
        if rx is None:
            wide["gone"] += 1
            continue
        lum_x = 2000.0 * eye.radius[rx]
        change = abs(lum_x / lum_u - 1.0)
        wide["off_1pct"] += change > 0.01
        wide["largest_change"] = max(wide["largest_change"], float(change))
        wide["crossed_40_up"] += bool(lum_u < 40.0 <= lum_x)
        wide["crossed_40_down"] += bool(lum_x < 40.0 <= lum_u)
    wide = {k: (float(v) if k == "largest_change" else int(v)) for k, v in wide.items()}
    return dict(wide_rows_within_1_5=wide, rows=n, gone=int(gone), lumen_off_1pct=int(off1), lumen_off_10pct=int(off10),
                largest_lumen_change=float(largest), moved_over_10um=int(moved10), moved_over_50um=int(moved50),
                moved_over_100um=int(moved100), largest_move=largest_move, largest_move_of_a_row_of_30um_um=float(largest_move_30),
                table_flow_fell_below_photo=int(fell), photo_wide_row_mm_unchanged=length_u,
                photo_wide_row_mm_variant=length_x)


# ---------------------------------------------------------------- directions, drawn length, bare tissue
def thin_directions(eye: Eye) -> dict:
    mid = 0.5 * (eye.P + eye.Q)
    r = np.hypot(*mid.T)
    sel = (eye.lumen < 15.0) & (r >= 0.8) & (r < 1.5) & (eye.length > 0)
    d = (eye.Q - eye.P)[sel] / eye.length[sel][:, None]
    radial = mid[sel] / r[sel][:, None]
    cos = np.abs((d * radial).sum(1))
    w = eye.length[sel]
    return dict(
        length_mm=float(w.sum()),
        within_30=float(w[cos >= math.cos(math.radians(30.0))].sum() / w.sum()),
        beyond_60=float(w[cos < math.cos(math.radians(60.0))].sum() / w.sum()),
    )


def pieces(eye: Eye, step: float = 0.005, within: float = 2.6):
    """The rows cut into pieces of `step` or less: middles and lengths (rows with a point within `within`)."""
    near = nearest_point_distance(eye.P, eye.Q) < within
    P, Q, L = eye.P[near], eye.Q[near], eye.length[near]
    k = np.maximum(np.ceil(L / step).astype(int), 1)
    which = np.repeat(np.arange(len(L)), k)
    start = np.cumsum(k) - k
    j = np.arange(k.sum()) - np.repeat(start, k)
    t = (j + 0.5) / k[which]
    mids = P[which] + t[:, None] * (Q - P)[which]
    return mids, (L / k)[which]


RINGS = ((0.8, 1.5), (1.5, 2.0))


def density_and_bare(eye: Eye) -> dict:
    mids, lens = pieces(eye)
    r = np.hypot(*mids.T)
    out = {}
    tree = cKDTree(mids)
    g = np.arange(-2.2 + 0.005, 2.2, 0.01)
    gx, gy = np.meshgrid(g, g)
    grid = np.c_[gx.ravel(), gy.ravel()]
    gr = np.hypot(*grid.T)
    grid = grid[gr < 2.05]
    gr = gr[gr < 2.05]
    dist, _ = tree.query(grid)
    for lo, hi in RINGS:
        area = math.pi * (hi * hi - lo * lo)
        out[f"mm_per_mm2_{lo}_to_{hi}"] = float(lens[(r >= lo) & (r < hi)].sum() / area)
        ring = (gr >= lo) & (gr < hi)
        out[f"bare_150um_{lo}_to_{hi}"] = float((dist[ring] > 0.150).mean())
    return out


# -------------------------------------------------------------------- what the stage was built for
def children_of(eye: Eye) -> list[list[int]]:
    kids: list[list[int]] = [[] for _ in range(len(eye.parent))]
    for i in eye.rows.tolist():
        kids[eye.parent[i]].append(i)
    return kids


def built_for(eye: Eye) -> dict:
    out: dict = {}
    rn = np.hypot(*eye.xy.T)
    lumen_node = 2000.0 * eye.radius
    kids = children_of(eye)
    # the child of the larger flow of every node (ties: the lower row)
    main = np.full(len(eye.parent), -1, dtype=np.int64)
    for i, ks in enumerate(kids):
        if ks:
            main[i] = min(ks, key=lambda k: (-eye.nflow[k], k))
    # supplying vessels and their side branches over 1.2 mm of their course
    starts = [int(i) for i in eye.rows if rn[eye.parent[i]] > 1.5 >= rn[i] and lumen_node[i] >= 20.0]
    branches, followed = 0, 0.0
    for i in starts:
        here, done = i, 0.0
        while done < 1.2 and kids[here]:
            branches += len(kids[here]) - 1
            nxt = int(main[here])
            done += float(np.hypot(*(eye.xy[nxt] - eye.xy[here])))
            here = nxt
        followed += done
    out["supplying"] = len(starts)
    out["supplying_arterial"] = int(sum(eye.vtype[i] == 1 for i in starts))
    out["side_branches"] = int(branches)
    out["supplying_length_mm"] = float(followed)
    out["side_branches_per_mm"] = float(branches / followed) if followed > 0 else float("nan")

    def course(point: np.ndarray, first: int, step, reach: float = 0.1):
        """Walk `reach` mm from `point` through node `first` and on by `step`; the end point, or None."""
        here, at, left = first, point, reach
        while here >= 0:
            nxt = eye.xy[here]
            seg = float(np.hypot(*(nxt - at)))
            if seg >= left:
                return at + (nxt - at) * (left / max(seg, 1e-15))
            left -= seg
            at = nxt
            here = int(step(here))
        return None

    for radius in (0.8, 1.0, 1.2):
        d = eye.Q - eye.P
        a = (d * d).sum(1)
        b = 2.0 * (eye.P * d).sum(1)
        c = (eye.P * eye.P).sum(1) - radius * radius
        disc = b * b - 4.0 * a * c
        ok = (disc > 0) & (a > 0)
        root = np.sqrt(np.where(ok, disc, 0.0))
        hits = []
        for sign in (-1.0, 1.0):
            t = np.where(ok, (-b + sign * root) / np.where(a > 0, 2.0 * a, 1.0), np.nan)
            with np.errstate(invalid="ignore"):
                good = ok & (t >= 0.0) & (t < 1.0)
            hits += [(int(i), float(t[i])) for i in np.flatnonzero(good)]
        key = f"{radius:.1f}"
        out[f"rows_on_{key}"] = len(hits)
        out[f"rows_on_{key}_ge15"] = int(sum(eye.lumen[i] >= 15.0 for i, _ in hits))
        straight = 0
        for i, t in hits:
            row = int(eye.rows[i])
            point = eye.P[i] + t * d[i]
            cos = abs(float(d[i] @ point)) / (float(np.hypot(*d[i])) * float(np.hypot(*point)))
            if math.degrees(math.acos(min(cos, 1.0))) > 20.0:
                continue
            up = course(point, int(eye.parent[row]), lambda k: eye.parent[k])
            down = course(point, row, lambda k: main[k])
            if up is None or down is None:
                continue
            if 0.2 / max(float(np.hypot(*(up - down))), 1e-12) <= 1.03:
                straight += 1
        out[f"straight_radial_on_{key}"] = straight
    return out


# -------------------------------------------------------------------------------------- invariants
def crossings_of_own_type(eye: Eye, kind: int, cell: float = 0.08) -> tuple[int, int]:
    """Pairs of rows of one type that cross properly (interiors meet), rows with a common node excepted;
    and pairs that touch without crossing (an end of one on the other). Candidates by a grid of cells."""
    rows = eye.rows[eye.vtype[eye.rows] == kind]
    A, B = eye.xy[eye.parent[rows]], eye.xy[rows]
    pa, pb = eye.parent[rows], rows
    lo = np.minimum(A, B)
    hi = np.maximum(A, B)
    origin = lo.min(0)
    c0 = np.floor((lo - origin) / cell).astype(np.int64)
    c1 = np.floor((hi - origin) / cell).astype(np.int64)
    buckets: dict[tuple[int, int], list[int]] = {}
    for i in range(len(rows)):
        for cx in range(c0[i, 0], c1[i, 0] + 1):
            for cy in range(c0[i, 1], c1[i, 1] + 1):
                buckets.setdefault((cx, cy), []).append(i)
    first, second = [], []
    for members in buckets.values():
        if len(members) < 2:
            continue
        m = np.array(members)
        i, j = np.triu_indices(len(m), 1)
        first.append(m[i])
        second.append(m[j])
    if not first:
        return 0, 0
    i = np.concatenate(first)
    j = np.concatenate(second)
    pair = np.unique(i * len(rows) + j)
    i, j = pair // len(rows), pair % len(rows)
    common = (pa[i] == pa[j]) | (pa[i] == pb[j]) | (pb[i] == pa[j]) | (pb[i] == pb[j])
    i, j = i[~common], j[~common]

    def orient(p, q, r):
        return (q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r[:, 0] - p[:, 0])

    o1, o2 = orient(A[i], B[i], A[j]), orient(A[i], B[i], B[j])
    o3, o4 = orient(A[j], B[j], A[i]), orient(A[j], B[j], B[i])
    proper = (o1 * o2 < 0) & (o3 * o4 < 0)
    # touching: one end exactly on the other piece (zero orientation and inside its box)
    touch = ((o1 * o2 <= 0) & (o3 * o4 <= 0)) & ~proper
    boxes = (
        (np.maximum(lo[i, 0], lo[j, 0]) <= np.minimum(hi[i, 0], hi[j, 0]))
        & (np.maximum(lo[i, 1], lo[j, 1]) <= np.minimum(hi[i, 1], hi[j, 1]))
    )
    return int(proper.sum()), int((touch & boxes).sum())


def invariants(eye: Eye) -> dict:
    out: dict = {}
    # --- the state: each system one tree with one root; flow is the demand that hangs on the channel
    q_vessel = PHOTO
    worst = 0.0
    state_tree = True
    for kind in (1, 2):
        t = eye.trees[kind]
        par, attached = t["par"], t["attached"]
        n = len(par)
        roots = np.flatnonzero(attached & (par < 0))
        ok = len(roots) == 1 and int(roots[0]) == t["root"]
        ok &= bool((par[~attached] < 0).all())
        ok &= bool(attached[par[attached & (par >= 0)]].all())
        idx = np.flatnonzero(par >= 0)
        ok &= bool((eye.nbr[idx, t["pk"][idx]] == par[idx]).all())
        # every attached site reaches the root (no cycle): pointer jumping
        up = np.where(par >= 0, par, np.arange(n))
        for _ in range(64):
            nxt = up[up]
            if np.array_equal(nxt, up):
                break
            up = nxt
        else:
            ok = False
        ok &= bool((up[attached] == t["root"]).all())
        state_tree &= bool(ok)
        mine = subtree_sum(par, attached, eye.weight)
        sel = attached
        worst = max(worst, float(np.abs(mine[sel] - t["flow"][sel]).max() / max(mine[sel].max(), 1e-300)))
        rel = np.abs(mine[sel] - t["flow"][sel]) / np.maximum(mine[sel], 1e-300)
        out[f"flow_largest_relative_error_{kind}"] = float(rel.max())
        out[f"unattached_sites_{kind}"] = int((~attached).sum())
    out["state_one_tree_one_root"] = bool(state_tree)
    out["flow_largest_relative_error"] = max(out["flow_largest_relative_error_1"], out["flow_largest_relative_error_2"])
    # venous vessels in the plexus edge of an arterial vessel (channels of q_vessel and more), my count
    a, v = eye.trees[1], eye.trees[2]
    n = len(a["par"])

    def edges(t, least):
        idx = np.flatnonzero(t["attached"] & (t["par"] >= 0) & (t["flow"] >= least))
        return set((np.minimum(idx, t["par"][idx]) * n + np.maximum(idx, t["par"][idx])).tolist()), idx

    ea, _ = edges(a, q_vessel)
    ev, _ = edges(v, q_vessel)
    out["shared_edges_mine"] = len(ea & ev)
    out["shared_edges_left_engine"] = int(eye.report["shared_edges_left"])
    # the same for everything that is drawn (0.07 mm2 and more), and with one of the two a vessel
    da, ia = edges(a, ROW)
    dv, iv = edges(v, ROW)
    both = da & dv
    out["drawn_edges_with_both_systems"] = len(both)
    out["drawn_edges_with_both_one_a_vessel"] = len((ea & dv) | (ev & da))
    # the same within the reach (both ends within 2.4 mm)
    if both:
        arr = np.array(sorted(both))
        i, j = arr // n, arr % n
        inside = (eye.r_site[i] < REACH) & (eye.r_site[j] < REACH)
        out["drawn_edges_with_both_systems_within_2.4"] = int(inside.sum())
        one = np.array(sorted((ea & dv) | (ev & da)), dtype=np.int64)
        out["drawn_edges_with_both_one_a_vessel_within_2.4"] = int(
            ((eye.r_site[one // n] < REACH) & (eye.r_site[one % n] < REACH)).sum()
        ) if len(one) else 0
    else:
        out["drawn_edges_with_both_systems_within_2.4"] = 0
        out["drawn_edges_with_both_one_a_vessel_within_2.4"] = 0
    # --- the node table
    table_tree = True
    for kind in (1, 2):
        of = eye.vtype == kind
        roots = np.flatnonzero(of & (eye.parent < 0))
        ok = len(roots) == 1
        r = eye.rows[eye.vtype[eye.rows] == kind]
        ok &= bool((eye.vtype[eye.parent[r]] == kind).all())
        n_nodes = len(eye.parent)
        up = np.where(eye.parent >= 0, eye.parent, np.arange(n_nodes))
        for _ in range(64):
            nxt = up[up]
            if np.array_equal(nxt, up):
                break
            up = nxt
        else:
            ok = False
        ok &= bool(len(roots) == 1 and (up[of] == roots[0]).all())
        table_tree &= bool(ok)
    out["table_one_tree_one_root"] = bool(table_tree)
    out["arteries_first"] = bool((np.diff(eye.vtype) >= 0).all())
    # no row wider than its parent (the parent row is the piece that ends in the parent node)
    r = eye.rows
    has_grand = eye.parent[eye.parent[r]] >= 0
    wider = eye.radius[r[has_grand]] > eye.radius[eye.parent[r[has_grand]]] * (1.0 + 1e-12)
    out["rows_wider_than_parent"] = int(wider.sum())
    out["largest_excess_over_parent"] = float(
        (eye.radius[r[has_grand]] / eye.radius[eye.parent[r[has_grand]]]).max() - 1.0
    )
    # the radius a function of flow and type alone, and rising with the flow
    function, rising = True, True
    for kind in (1, 2):
        rk = eye.rows[eye.vtype[eye.rows] == kind]
        order = np.lexsort((eye.radius[rk], eye.nflow[rk]))
        f, rad = eye.nflow[rk][order], eye.radius[rk][order]
        same = np.diff(f) == 0
        function &= bool((np.diff(rad)[same] == 0).all())
        rising &= bool((np.diff(rad) >= -1e-15).all())
    out["radius_function_of_flow_and_type"] = bool(function)
    out["radius_rises_with_flow"] = bool(rising)
    out["roots_radius"] = [float(eye.radius[i]) for i in np.flatnonzero(eye.parent < 0)]
    for kind in (1, 2):
        proper, touch = crossings_of_own_type(eye, kind)
        out[f"crossings_of_own_type_{kind}"] = proper
        out[f"touchings_of_own_type_{kind}"] = touch
    # rows of sites whose flow in the table is not the flow of their site in the state
    other = other_1e9 = 0
    site_rows = 0
    for kind in (1, 2):
        rk = np.flatnonzero((eye.vtype == kind) & (eye.site >= 0) & (eye.parent >= 0))
        site_rows += len(rk)
        of_state = eye.trees[kind]["flow"][eye.site[rk]]
        other += int((eye.nflow[rk] != of_state).sum())
        other_1e9 += int((np.abs(eye.nflow[rk] - of_state) > 1e-9 * of_state).sum())
    out["site_rows"] = site_rows
    out["site_rows_with_other_flow_than_state"] = other
    out["site_rows_with_flow_off_by_1e9_from_state"] = other_1e9
    out["holds"] = bool(
        state_tree and table_tree and out["flow_largest_relative_error"] < 1e-12
        and out["rows_wider_than_parent"] == 0 and function and rising
        and out["crossings_of_own_type_1"] == 0 and out["crossings_of_own_type_2"] == 0
        and out["shared_edges_mine"] == out["shared_edges_left_engine"]
    )
    return out


def demand_facts(eye: Eye) -> dict:
    near = eye.r_site < REACH
    w = eye.weight[near]
    return dict(
        sites_within_2_4=int(near.sum()),
        demand_min=float(w.min()),
        demand_max=float(w.max()),
        demand_distinct=int(len(np.unique(w))),
        demand_within_1_5_distinct=int(len(np.unique(eye.weight[eye.r_site < 1.5]))),
    )


def measure(seed: int, with_card: bool = True) -> dict:
    result: dict = {}
    unchanged = Eye(seed, "U")
    for variant in VARIANTS:
        if not (EYES / f"bounded_{seed}_{variant}.npz").exists():
            continue
        eye = unchanged if variant == "U" else Eye(seed, variant)
        rec = dict(
            seed=seed, variant=variant, rows=int(len(eye.rows)), nodes=int(len(eye.parent)), sites=int(len(eye.pts)),
            caliber=eye.anat["eye"]["caliber"], vein_to_artery=eye.anat["eye"]["vein_to_artery"],
            stage=dict(moved=eye.report.get("refine_moved"), taken_back=eye.report.get("refine_taken_back"),
                       new_in_shared=eye.report.get("refine_new_vessels_in_shared_edges"),
                       cpu_growth_s=eye.report["cpu_growth_s"], steps=eye.report["step"]),
            tail=tail(eye),
            thin_directions=thin_directions(eye),
            density=density_and_bare(eye),
            built_for=built_for(eye),
            invariants=invariants(eye),
        )
        if variant == "U":
            rec["demand"] = demand_facts(eye)
        else:
            rec["held"] = held(unchanged, eye)
            rec["held_rows"] = held_rows(unchanged, eye)
        if with_card:
            rec["card"] = card(eye)
        result[variant] = rec
    return result


if __name__ == "__main__":
    sys.path.insert(0, str(HERE / "eng" / "bounded" / "src"))
    OUT.mkdir(parents=True, exist_ok=True)
    for arg in sys.argv[1:]:
        seed = int(arg)
        res = measure(seed)
        (OUT / f"{seed}.json").write_text(json.dumps(res, indent=1))
        u = res["U"]
        print(seed, "variants", list(res), "U near40 %.3f" % u["tail"]["nearest_ge40_mm"],
              "holds", {v: r["invariants"]["holds"] for v, r in res.items()}, flush=True)
