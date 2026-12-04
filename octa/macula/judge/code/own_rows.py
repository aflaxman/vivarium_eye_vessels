"""The judge's own code for three rows of the harness (one network count, one flow row, one picture measure).

Nothing of the harness or of a colleague is imported here: pandas, numpy, scipy and Pillow only. The
definitions are those of the harness's README (sections 2, 4.1, 4.3, 4.4), written again from the words.

    python own_rows.py network PREFIX
    python own_rows.py flow PREFIX FLOW.npz EYE.pkl
    python own_rows.py picture PICTURE.png UM_PER_PIXEL CUT_W
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve

RING = (0.5, 1.4)
RING_AREA = np.pi * (RING[1] ** 2 - RING[0] ** 2)


def read(prefix: str) -> dict:
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    assert np.array_equal(np.asarray(nodes.index), np.arange(len(nodes))), "node ids are not 0 .. n-1"
    with np.load(f"{prefix}_layers.npz") as z:
        layers = {k: z[k] for k in z.files}
    xyz = nodes[["x", "y", "depth"]].to_numpy(float)
    a, b = seg["a"].to_numpy(int), seg["b"].to_numpy(int)
    role, kind, bed = seg["role"].to_numpy(int), seg["kind"].to_numpy(int), seg["bed"].to_numpy(int)
    radius = seg["radius"].to_numpy(float)
    names = list(meta["roles"])
    tree_names = {"drawn vessel"} | set(meta.get("tree_roles") or [])
    drawn = np.isin(role, [k for k, n in enumerate(names) if n in tree_names])
    added = np.isin(role, [k for k, n in enumerate(names) if n in set(meta.get("tree_roles") or [])])
    eye = meta["anat"]["eye"]
    lumen = 2000.0 * radius
    average = lumen / np.where(kind == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    mid = 0.5 * (xyz[a] + xyz[b])
    # the superficial slab: the middle of a piece lies above the IPL/INL border less 9 um (bilinear in the layer grid)
    gx, gy, grid = layers["x"].astype(float), layers["y"].astype(float), layers["z_ipl_inl"].astype(float)
    fx = (mid[:, 0] - gx[0]) / (gx[1] - gx[0])
    fy = (mid[:, 1] - gy[0]) / (gy[1] - gy[0])
    border = ndi.map_coordinates(grid, [fy, fx], order=1, mode="nearest")
    slab = mid[:, 2] < border - 0.009
    (cx, cy), side = meta["field"]["centre"], float(meta["field"]["side"])
    in_field = (np.abs(mid[:, 0] - cx) <= side / 2) & (np.abs(mid[:, 1] - cy) <= side / 2)
    r_mid = np.hypot(mid[:, 0], mid[:, 1])
    ring = (r_mid >= RING[0]) & (r_mid <= RING[1])
    len2 = np.hypot(*(xyz[a, :2] - xyz[b, :2]).T)
    len3 = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    return dict(xyz=xyz, a=a, b=b, role=role, kind=kind, bed=bed, radius=radius, drawn=drawn, added=added, lumen=lumen, average=average, mid=mid, slab=slab, in_field=in_field, ring=ring,
                len2=len2, len3=len3, meta=meta, side=side, names=names)  # fmt: skip


def crossings(p1: np.ndarray, p2: np.ndarray, q1: np.ndarray, q2: np.ndarray) -> tuple[int, int]:
    """Pairs (one piece of each set) that cross: strictly inside both pieces; and with the first end of a piece
    counted and the second not (a crossing through a node between two pieces of a vessel then counts once)."""
    strict = half = 0
    for i in range(0, len(p1), 400):
        a1, a2 = p1[i : i + 400, None, :], p2[i : i + 400, None, :]
        d = a2 - a1
        e = q2[None] - q1[None]
        w = q1[None] - a1
        den = d[..., 0] * e[..., 1] - d[..., 1] * e[..., 0]
        ok = np.abs(den) > 1e-18
        den = np.where(ok, den, 1.0)
        t = (w[..., 0] * e[..., 1] - w[..., 1] * e[..., 0]) / den
        u = (w[..., 0] * d[..., 1] - w[..., 1] * d[..., 0]) / den
        strict += int((ok & (t > 0) & (t < 1) & (u > 0) & (u < 1)).sum())
        half += int((ok & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)).sum())
    return strict, half


def network(prefix: str) -> dict:
    n = read(prefix)
    xy = n["xyz"][:, :2]
    kept = n["drawn"] & (n["average"] >= 15.0)
    out: dict = {}
    pick = kept & n["slab"] & n["in_field"]
    out["kept length in the 3 mm field, slab (mm/mm2)"] = float(n["len2"][pick].sum() / n["side"] ** 2)
    ka, kv = pick & (n["kind"] == 1), pick & (n["kind"] == 2)
    out["artery-vein crossings among kept pieces (strict, half-open)"] = list(crossings(xy[n["a"][ka]], xy[n["b"][ka]], xy[n["a"][kv]], xy[n["b"][kv]]))
    wide = pick & (n["average"] >= 20.0)
    out["kept length at 20 um (mm/mm2)"] = float(n["len2"][wide].sum() / n["side"] ** 2)
    out["crossings at 20 um (strict, half-open)"] = list(crossings(xy[n["a"][wide & (n["kind"] == 1)]], xy[n["b"][wide & (n["kind"] == 1)]], xy[n["a"][wide & (n["kind"] == 2)]], xy[n["b"][wide & (n["kind"] == 2)]]))
    r = np.hypot(xy[:, 0], xy[:, 1])
    for radius in (0.6, 0.8, 1.0, 1.2):
        over = n["drawn"] & n["slab"] & ((r[n["a"]] - radius) * (r[n["b"]] - radius) < 0)
        out[f"drawn pieces across the {radius:g} mm circle: all, 15, 20, 25 um and more"] = [int(over.sum())] + [int((over & (n["lumen"] >= c)).sum()) for c in (15, 20, 25)]
    over = kept & n["slab"] & ((r[n["a"]] - 1.2) * (r[n["b"]] - 1.2) < 0)
    out["kept arteries, veins across the 1.2 mm circle"] = [int((over & (n["kind"] == 1)).sum()), int((over & (n["kind"] == 2)).sum())]
    here = n["ring"] & n["slab"]
    classes = ((0, 12), (12, 15), (15, 20), (20, 25), (25, 1e9))
    out["drawn length in the slab, ring, by lumen under 12 / 12-15 / 15-20 / 20-25 / 25+ (mm/mm2)"] = [float(n["len2"][here & n["drawn"] & (n["lumen"] >= lo) & (n["lumen"] < hi)].sum() / RING_AREA) for lo, hi in classes]
    out["drawn length in the slab, ring (mm/mm2)"] = float(n["len2"][here & n["drawn"]].sum() / RING_AREA)
    out["of it on pieces the design adds (stems or branches)"] = float(n["len2"][here & n["added"]].sum() / RING_AREA)
    out["capillaries of the three beds in the slab, ring (mm/mm2)"] = float(n["len2"][here & ~n["drawn"] & (n["bed"] != 0) & (n["kind"] == 3)].sum() / RING_AREA)
    out["nerve fibre bed in the slab, ring (mm/mm2)"] = float(n["len2"][here & ~n["drawn"] & (n["bed"] == 0)].sum() / RING_AREA)
    out["capillaries by bed label 1 / 2 / 3, ring, any depth (mm/mm2)"] = [float(n["len2"][n["ring"] & ~n["drawn"] & (n["bed"] == k) & (n["kind"] == 3)].sum() / RING_AREA) for k in (1, 2, 3)]
    # places: nodes of drawn pieces in the field at which a piece that is not drawn hangs
    count = len(n["xyz"])
    other_at = np.bincount(np.r_[n["a"][~n["drawn"]], n["b"][~n["drawn"]]], minlength=count)
    node_in = (np.abs(n["xyz"][:, 0] - n["meta"]["field"]["centre"][0]) <= n["side"] / 2) & (np.abs(n["xyz"][:, 1] - n["meta"]["field"]["centre"][1]) <= n["side"] / 2)
    for kind, name in ((1, "arteries"), (2, "veins")):
        d = n["drawn"] & (n["kind"] == kind)
        widest = np.zeros(count)
        np.maximum.at(widest, n["a"][d], n["average"][d])
        np.maximum.at(widest, n["b"][d], n["average"][d])
        at = (np.bincount(np.r_[n["a"][d], n["b"][d]], minlength=count) > 0) & (other_at > 0) & node_in
        k_at = (np.bincount(np.r_[n["a"][d & (n["average"] >= 15)], n["b"][d & (n["average"] >= 15)]], minlength=count) > 0)
        r0 = (np.bincount(np.r_[n["a"][d & ~n["added"]], n["b"][d & ~n["added"]]], minlength=count) > 0)
        out[f"places on drawn {name}: per mm2; share under 15 um; under 20 um; share on rows of the node table (not on a stem or branch)"] = [float(at.sum() / n["side"] ** 2), float((at & (widest < 15)).sum() / max(at.sum(), 1)), float((at & (widest < 20)).sum() / max(at.sum(), 1)), float((at & r0).sum() / max(at.sum(), 1))]
    return out


# ------------------------------------------------------------------------------------------- flow


def relative_viscosity(d_um: np.ndarray, h: float) -> np.ndarray:
    """Pries and Secomb, in vivo (Secomb and Pries 2013, equations 5 to 7), written from the formulas."""
    d = np.maximum(d_um, 3.2)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + 1.0 / (1.0 + 1e-11 * d**12)) + 1.0 / (1.0 + 1e-11 * d**12)
    f = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * (((1.0 - h) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0)) * f) * f


def conductance_mmhg(radius: np.ndarray, length: np.ndarray, h: float) -> np.ndarray:
    """mm3/s per mmHg (Poiseuille, plasma 1.2 cP)."""
    mu = 1.2e-3 * relative_viscosity(2000.0 * radius, h)  # Pa s
    return np.pi * radius**4 / (8.0 * mu * np.maximum(length, 1e-6)) * 133.322  # mm^4 / (Pa s mm) = mm3/s/Pa


def strands_of(n: dict, solved: np.ndarray) -> dict:
    """Vessels between junctions among the pieces `solved` (indices): a junction is a node at which three or more
    such pieces meet or which lies on a piece of role index 0."""
    count = len(n["xyz"])
    a, b = n["a"][solved], n["b"][solved]
    deg = np.bincount(np.r_[a, b], minlength=count)
    on_tree = np.zeros(count, bool)
    t = n["role"] == 0
    on_tree[n["a"][t]] = on_tree[n["b"][t]] = True
    inner = (deg == 2) & ~on_tree
    # link the two pieces of every inner node
    order = np.argsort(np.r_[a, b], kind="stable")
    node_sorted = np.r_[a, b][order]
    piece_sorted = np.r_[np.arange(len(a)), np.arange(len(a))][order]
    first = np.searchsorted(node_sorted, np.flatnonzero(inner))
    i, j = piece_sorted[first], piece_sorted[first + 1]
    _, lab = csgraph.connected_components(sparse.coo_matrix((np.ones(len(i)), (i, j)), shape=(len(a), len(a))), directed=False)
    junction = (deg >= 3) | on_tree
    bad = np.zeros(lab.max() + 1, bool)  # a strand with an end that is no junction, or with no end at all
    for end in (a, b):
        loose = ~inner[end] & ~junction[end]
        bad[lab[loose]] = True
    ends = np.bincount(lab, (~inner[a]).astype(float), lab.max() + 1) + np.bincount(lab, (~inner[b]).astype(float), lab.max() + 1)
    bad |= ends < 2
    return {"label": lab, "whole": ~bad}


def flow(prefix: str, flow_npz: str, eye_pkl: str) -> dict:
    n = read(prefix)
    with np.load(flow_npz) as z:
        seg, q, pressure = z["segment"], z["flow"], z["pressure"]
    a, b, radius, length = n["a"][seg], n["b"][seg], n["radius"][seg], np.maximum(n["len3"][seg], 1e-6)
    assert (n["role"][seg] != 0).all() and len(seg) == int((n["role"] != 0).sum()), "the solved pieces are not exactly the pieces of another role index than 0"
    out: dict = {"solved pieces": int(len(seg)), "of them pieces the design adds (stems or branches)": int(n["added"][seg].sum())}
    ok = np.isfinite(q)
    # 1. the law: Poiseuille with the in vivo viscosity at haematocrit 0.36 gives the saved flows from the saved pressures
    g = conductance_mmhg(radius, length, 0.36)
    mine = g * (pressure[a] - pressure[b])
    scale = np.abs(q[ok]).max()
    out["largest difference between the saved flow and my Poiseuille flow from the saved pressures, over the largest flow"] = float(np.abs(mine[ok] - q[ok]).max() / scale)
    # 2. the solve: my own solution of the linear system with the same boundary conditions (pressures at the venous roots, inflows at the arterial roots as saved)
    count = len(n["xyz"])
    art = np.zeros(count, bool)
    vein = np.zeros(count, bool)
    t = n["role"] == 0
    for end in (n["a"], n["b"]):
        art[end[t & (n["kind"] == 1)]] = True
        vein[end[t & (n["kind"] == 2)]] = True
    touched = np.zeros(count, bool)
    touched[a] = touched[b] = True
    a_root, v_root = touched & art & ~vein, touched & vein
    net_out = np.bincount(a[ok], q[ok], count) - np.bincount(b[ok], q[ok], count)
    inflow = np.where(a_root, net_out, 0.0)
    free = touched & ~v_root & np.isfinite(pressure)
    index = np.full(count, -1)
    index[free] = np.arange(int(free.sum()))
    use = ok
    rows, cols, vals = [], [], []
    rhs = inflow[free].copy()
    for x, y in ((a[use], b[use]), (b[use], a[use])):
        fx, fy = free[x], free[y]
        rows.append(index[x[fx]]); cols.append(index[x[fx]]); vals.append(g[use][fx])
        both = fx & fy
        rows.append(index[x[both]]); cols.append(index[y[both]]); vals.append(-g[use][both])
        fixed = fx & ~fy
        np.add.at(rhs, index[x[fixed]], g[use][fixed] * pressure[y[fixed]])
    matrix = sparse.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(int(free.sum()), int(free.sum()))).tocsc()
    solved = spsolve(matrix, rhs)
    out["largest difference between my solved pressures and the saved ones (mmHg)"] = float(np.abs(solved - pressure[free]).max())
    out["arterial roots, venous roots (nodes)"] = [int(a_root.sum()), int(v_root.sum())]
    w = inflow[a_root & np.isfinite(pressure)]
    p = pressure[a_root & np.isfinite(pressure)]
    out["F7 pressure the solve needs at the arterial roots, weighted by inflow (mmHg): mean; highest"] = [float((w * p).sum() / w.sum()), float(p.max())]
    out["F7 the same with my own solve"] = float((w * solved[index[a_root & np.isfinite(pressure)]]).sum() / w.sum())
    out["total inflow (uL/min)"] = float(60 * w.sum())
    taken = -net_out[v_root]
    out["F8 share of venous roots that give blood"] = float((taken < -1e-9 * np.abs(taken).max()).mean())
    # 3. the pressure the arterial tree has at the roots: my own sum along the node table (nearest node of the table)
    with open(eye_pkl, "rb") as handle:
        state, table = pickle.load(handle)
    parent = table["parent"].to_numpy().astype(int)
    txy = table[["x", "y"]].to_numpy(float)
    tr, tv, tf = table["radius"].to_numpy(float), table["vtype"].to_numpy(), table["flow"].to_numpy(float)
    traits = n["meta"].get("traits") or {}
    blood = float(traits["blood_flow_ul_min"]) / 60.0 if "blood_flow_ul_min" in traits else 44.0 / 60.0 * float(state["anat"]["eye"]["caliber"]) ** 3
    per = blood / tf[(parent < 0) & (tv == 1)].sum()
    tlen = np.where(parent >= 0, np.hypot(*(txy - txy[np.maximum(parent, 0)]).T), 0.0)
    drop = np.where(parent >= 0, tf * per / conductance_mmhg(tr, np.maximum(tlen, 1e-5), 0.42), 0.0)
    fall = np.zeros(len(table))
    order = np.argsort(_depth(parent))
    for k in order:
        if parent[k] >= 0:
            fall[k] = fall[parent[k]] + drop[k]
    from scipy.spatial import cKDTree

    arterial = np.flatnonzero(tv == 1)
    roots = np.flatnonzero(a_root & np.isfinite(pressure))
    dist, near = cKDTree(txy[arterial]).query(n["xyz"][roots, :2])
    tree_p = 62.0 - fall[arterial[near]]
    out["F7 pressure the arterial tree has at the roots, weighted by inflow (mmHg; nearest node of the node table)"] = float((w * tree_p).sum() / w.sum())
    out["largest distance of an arterial root from a node of the node table (um)"] = float(1000 * dist.max())
    # 4. the rows of the capillaries: vessels between junctions, by my own chains
    st = strands_of(n, seg)
    lab, whole = st["label"], st["whole"]
    m = lab.max() + 1
    s_len = np.bincount(lab, length, m)
    v_rbc = np.abs(q) / (np.pi * np.maximum(radius - 0.0009, 0.25 * radius) ** 2)
    s_ok = np.bincount(lab, (~ok).astype(float), m) == 0
    s_v = np.bincount(lab, np.where(ok, v_rbc * length, 0.0), m) / s_len
    s_q = np.bincount(lab, np.where(ok, np.abs(q) * length, 0.0), m) / s_len
    s_lumen = np.bincount(lab, 2000 * radius * length, m) / s_len
    mid = n["mid"][seg]
    s_x, s_y = np.bincount(lab, mid[:, 0] * length, m) / s_len, np.bincount(lab, mid[:, 1] * length, m) / s_len
    s_r = np.hypot(s_x, s_y)
    bed_len = np.stack([np.bincount(lab, np.where(n["bed"][seg] == k, length, 0.0), m) for k in range(5)])
    s_bed = bed_len.argmax(axis=0)
    s_added = np.bincount(lab, n["added"][seg].astype(float), m) > 0
    for name, cap in (("capillary = under 10 um, any role but index 0 (the judge's rule)", (s_lumen < 10.0) & s_ok & whole), ("capillary = under 10 um and no stem or branch", (s_lumen < 10.0) & s_ok & whole & ~s_added)):
        block: dict = {}
        near = cap & (s_r < 0.75) & np.isin(s_bed, (1, 2, 3))
        block["F3 within 0.75 mm, three beds: vessels; flow per vessel (pL/s); speed mean; median (mm/s)"] = [int(near.sum()), float(1e6 * s_q[near].mean()), float(s_v[near].mean()), float(np.median(s_v[near]))]
        ring = cap & (s_r >= 0.5) & (s_r < 1.4)
        f4, f5 = [], []
        for k in (1, 2, 3):
            sel = ring & (s_bed == k)
            v, L = s_v[sel], s_len[sel]
            mean_lw = float(np.average(v, weights=L))
            f4.append(float(v.std() / v.mean()))
            f5.append(float(L[v < 0.1 * mean_lw].sum() / L.sum()))
        block["F4 SD over mean of speed per vessel: superficial, intermediate, deep"] = f4
        block["F5 share of length below a tenth of the mean speed"] = f5
        deep, above = ring & (s_bed == 3), ring & np.isin(s_bed, (1, 2))
        block["F6 deep over the two above (means by length)"] = float(np.average(s_v[deep], weights=s_len[deep]) / np.average(s_v[above], weights=s_len[above]))
        block["stems or branches counted as capillaries in the ring: vessels; mm; their mean speed (mm/s)"] = [int((ring & s_added).sum()), float(s_len[ring & s_added].sum()), float(s_v[ring & s_added].mean()) if (ring & s_added).any() else None]
        out[name] = block
    # where the pressure goes: share of sum(q dp) by class of piece
    power = np.where(ok, np.abs(q * (pressure[a] - pressure[b])), 0.0)
    names = n["names"]
    out["share of the pressure work by role"] = {names[k]: float(power[n["role"][seg] == k].sum() / power.sum()) for k in np.unique(n["role"][seg])}
    return out


def _depth(parent: np.ndarray) -> np.ndarray:
    depth = np.zeros(len(parent), int)
    todo = np.flatnonzero(parent >= 0)
    current = parent.copy()
    while len(todo):
        depth[todo] += 1
        current[todo] = parent[current[todo]]
        todo = todo[current[todo] >= 0]
    return depth


# ------------------------------------------------------------------------------------------- picture


def closed_share(bright: np.ndarray, um: float) -> float:
    """Of the dark ground, the share in closed cells: 4-connected dark parts of 265 to 66,000 um2 that do not touch the frame."""
    ground = ~bright
    lab, count = ndi.label(ground)
    if count == 0:
        return 0.0
    size = np.bincount(lab.ravel(), minlength=count + 1).astype(float)
    edge = np.zeros(count + 1, bool)
    for line in (lab[0], lab[-1], lab[:, 0], lab[:, -1]):
        edge[line] = True
    area = size * um * um
    closed = (area >= 265.0) & (area <= 66000.0) & ~edge
    closed[0] = False
    return float(size[closed].sum() / ground.sum())


def picture(path: str, um: float, cut: float) -> dict:
    from PIL import Image

    img = np.asarray(Image.open(path), float)
    w = float(np.percentile(img, 99.0))
    cuts = np.array([0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7])
    curve = np.array([closed_share(img >= c * w, um) for c in cuts])
    k = int(np.searchsorted(cuts, cut)) - 1
    k = min(max(k, 0), len(cuts) - 2)
    between = curve[k] + (curve[k + 1] - curve[k]) * (cut - cuts[k]) / (cuts[k + 1] - cuts[k])
    out = {"W": w, "closed share at the cuts 0.2 .. 0.7 W": [round(float(v), 4) for v in curve], "closed share at the harness's cut, read between the two tabulated cuts": float(between), "computed at the cut itself": closed_share(img >= cut * w, um)}
    big = np.clip(np.asarray(Image.fromarray(img.astype(np.float32), mode="F").resize((2 * img.shape[1], 2 * img.shape[0]), Image.BICUBIC), float), 0, 255)
    out["rater's closed share (enlarged twice by Pillow's bicubic, 0.4 W)"] = closed_share(big >= 0.4 * np.percentile(big, 99.0), um / 2)
    big2 = np.clip(ndi.zoom(img, 2, order=3), 0, 255)
    out["rater's closed share (enlarged twice by a cubic spline of scipy)"] = closed_share(big2 >= 0.4 * np.percentile(big2, 99.0), um / 2)
    return out


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "network":
        result = network(sys.argv[2])
    elif what == "flow":
        result = flow(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        result = picture(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
    print(json.dumps(result, indent=1))
