"""The fundus picture: do the vessels that a fundus photograph shows (rows of the node table of 23.5 um of
average lumen and more) keep course and lumen in the plan of an eye and in a written network, and does the
network draw anything else of that calibre?

    protos/py_<design>.sh code/fundus.py plan DESIGN SEED [SEED ...]      (whole eye, by the design's own plan)
    harness/py.sh code/fundus.py network NAME [NAME ...]                 (written networks: networks/<design>_eye<seed>)
    harness/py.sh code/fundus.py sheet SEED                              (sheets/fundus_scale_eye<seed>.png)

"Average lumen" is 2000 x radius over the calibre trait (a vein's also over vein-to-artery). Everything is
compared with the node table as the judge grew it (harness/work/eyes), not with a table a prototype holds.
"""
from __future__ import annotations

import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

J = Path(__file__).resolve().parents[1]
EYES = J / "harness" / "work" / "eyes"
FUNDUS_UM = 23.5
UM_PER_PX = 5.2  # the image scale of the fundus observation model (vnv/observation.py, UM_PER_NATIVE_PX)


def eye(seed: int):
    with open(EYES / f"eye{seed}.pkl", "rb") as handle:
        state, table = pickle.load(handle)
    parent = table["parent"].to_numpy().astype(np.int64)
    vtype = table["vtype"].to_numpy().astype(int)
    radius = table["radius"].to_numpy(float)
    e = state["anat"]["eye"]
    trait = np.where(vtype == 2, e["caliber"] * e["vein_to_artery"], e["caliber"])
    average = np.where(parent >= 0, 2000.0 * radius / trait, np.nan)
    return state, table, dict(x=table["x"].to_numpy(float), y=table["y"].to_numpy(float), parent=parent, vtype=vtype, radius=radius, average=average, flow=table["flow"].to_numpy(float), trait=trait)


def table_digest(table: pd.DataFrame) -> str:
    h = hashlib.md5()
    for column in ("x", "y", "parent", "radius", "vtype", "flow", "site"):
        h.update(np.ascontiguousarray(table[column].to_numpy()).tobytes())
    return h.hexdigest()


def point_segment(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    d = b - a
    t = np.clip(((p - a) * d).sum(axis=1) / np.maximum((d * d).sum(axis=1), 1e-30), 0.0, 1.0)
    return np.hypot(*(a + t[:, None] * d - p).T)


def plan_check(design: str, seed: int) -> dict:
    sys.path.insert(0, str(J / "protos" / design))
    import grow

    grow.CACHE = EYES
    state, table, t = eye(seed)
    before = table_digest(table)
    fundus = np.flatnonzero((t["parent"] >= 0) & (t["average"] >= FUNDUS_UM))
    out: dict = {"design": design, "seed": seed, "rows of the node table": int(len(table)), "rows of 23.5 um and more": int(len(fundus))}
    if design == "dissolve":
        import plan as PL

        p = PL.eye_plan(seed)
        out["the plan's node table is the grown one"] = table_digest(p["node_table"]) == before
        stem, origin = np.asarray(p["stem"], bool), np.asarray(p["origin"]).astype(np.int64)
        row_of = np.full(len(table), -1, np.int64)
        kept = np.flatnonzero(~stem)
        row_of[origin[kept]] = kept
        j = row_of[fundus]
        there = j >= 0
        same = there.copy()
        jj = j[there]
        ok = (p["x"][jj] == t["x"][fundus[there]]) & (p["y"][jj] == t["y"][fundus[there]]) & (p["radius"][jj] == t["radius"][fundus[there]]) & (p["vtype"][jj] == t["vtype"][fundus[there]])
        ok &= origin[np.maximum(p["parent"][jj], 0)] == t["parent"][fundus[there]]
        ok &= ~stem[np.maximum(p["parent"][jj], 0)]
        same[there] = ok
        out["of them in the plan as kept rows with the same place, radius, type and parent (bit for bit)"] = int(same.sum())
        trait = np.where(p["vtype"] == 2, state["anat"]["eye"]["caliber"] * state["anat"]["eye"]["vein_to_artery"], state["anat"]["eye"]["caliber"])
        avg = 2000.0 * p["radius"] / trait
        out["rows of the plan that are stems"] = int(stem.sum())
        out["widest stem piece (um, average eye)"] = float(np.nanmax(avg[stem])) if stem.any() else None
        out["stem pieces of 23.5 um and more"] = int((avg[stem] >= FUNDUS_UM).sum())
        s = np.flatnonzero(stem)
        o = origin[s]
        a = np.column_stack([t["x"][t["parent"][o]], t["y"][t["parent"][o]]])
        b = np.column_stack([t["x"][o], t["y"][o]])
        d = point_segment(np.column_stack([p["x"][s], p["y"][s]]), a, b)
        out["largest distance of a stem node from the segment of the node table it lies on (mm)"] = float(d.max())
        out["stem pieces wider than the row of the node table they lie on"] = int((p["radius"][s] > t["radius"][o] + 1e-15).sum())
        out["stems of the eye"] = int(p["table"].attrs["dissolve"]["stems"])
        kept_all = np.zeros(len(table), bool)
        kept_all[origin[kept]] = True
        out["kept rows of the node table (any calibre)"] = int(kept_all.sum())
        out["kept rows under 23.5 um (near the fovea)"] = int((kept_all & (t["parent"] >= 0) & (t["average"] < FUNDUS_UM)).sum())
    elif design == "branches":
        import branches as BR

        p = BR.branch_plan(seed)
        out["the plan's node table is the grown one"] = table_digest(p["table"]) == before
        is_branch, old = np.asarray(p["is_branch"], bool), np.asarray(p["old_row"]).astype(np.int64)
        nk = int(np.flatnonzero(is_branch | (np.arange(len(old)) > 0) & (old < 0)).min()) if is_branch.any() else len(old)
        # kept rows come first and carry the row of the node table; rows that a branch cut carry the row they were cut from
        first_of = {}
        for k in range(len(old)):
            if not is_branch[k] and old[k] >= 0 and old[k] not in first_of:
                first_of[int(old[k])] = k
        good = 0
        worst_off, cut_rows = 0.0, 0
        P_, X, Y, R, K = p["parent"], p["x"], p["y"], p["radius"], p["vtype"]
        for i in fundus:
            k = first_of.get(int(i), -1)
            if k < 0 or X[k] != t["x"][i] or Y[k] != t["y"][i] or R[k] != t["radius"][i] or K[k] != t["vtype"][i]:
                continue
            # up the plan to the row of the table's parent, through the nodes at which branches cut the row
            a = np.array([t["x"][t["parent"][i]], t["y"][t["parent"][i]]])
            b = np.array([t["x"][i], t["y"][i]])
            node, fine, steps = P_[k], True, 0
            while node >= 0 and old[node] == i and not is_branch[node]:
                steps += 1
                off = float(point_segment(np.array([[X[node], Y[node]]]), a[None], b[None])[0])
                worst_off = max(worst_off, off)
                fine &= off < 1e-9 and R[node] == t["radius"][i] and K[node] == t["vtype"][i]
                node = P_[node]
            fine &= node >= 0 and old[node] == t["parent"][i] and not is_branch[node] and X[node] == a[0] and Y[node] == a[1]
            cut_rows += steps > 0
            good += bool(fine)
        out["of them in the plan with the same place, radius and type, hanging on the row of their parent (through the points where branches leave)"] = int(good)
        out["rows of 23.5 um and more that a branch cuts"] = int(cut_rows)
        out["largest distance of such a point from the straight row (mm)"] = worst_off
        e = state["anat"]["eye"]
        trait = np.where(K == 2, e["caliber"] * e["vein_to_artery"], e["caliber"])
        avg = 2000.0 * R / trait
        out["rows of the plan that are branch pieces"] = int(is_branch.sum())
        out["widest branch piece (um, average eye)"] = float(np.nanmax(avg[is_branch]))
        out["branch pieces of 23.5 um and more"] = int((avg[is_branch] >= FUNDUS_UM).sum())
        keep = ~is_branch & (old >= 0)
        kept_rows = np.unique(old[keep])
        out["kept rows of the node table (any calibre)"] = int(len(kept_rows))
        out["kept rows under 23.5 um"] = int(((t["average"][kept_rows] < FUNDUS_UM) & (t["parent"][kept_rows] >= 0)).sum())
        # what the kept rows carry now against the node table (the design's own flow labels)
        f_now, f_table = np.asarray(p["engine_flow"], float), np.asarray(p["table_flow"], float)
        rows = np.flatnonzero(keep & np.isfinite(f_table) & (f_table > 0) & (P_ >= 0))
        r = np.hypot(X[rows], Y[rows])
        for name, pick in (("within 1.5 mm of the fovea", r < 1.5), ("within 3 mm", r < 3.0), ("whole eye", np.ones(len(rows), bool))):
            q = f_now[rows[pick]] / f_table[rows[pick]]
            out[f"flow of a kept row now over its flow in the node table, {name}: median, 5 %, 95 %"] = [float(np.median(q)), float(np.quantile(q, 0.05)), float(np.quantile(q, 0.95))]
    out["the node table has the same checksum afterwards"] = table_digest(table) == before
    return out


def network_check(name: str) -> dict:
    design, seed = name.split("_")
    seed = int(seed)
    prefix = J / "networks" / f"{design}_eye{seed}"
    return _network_check(prefix, seed)


def _network_check(prefix: Path, seed: int) -> dict:
    state, table, t = eye(seed)
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    xyz = nodes[["x", "y"]].to_numpy(float)
    a, b = seg["a"].to_numpy(int), seg["b"].to_numpy(int)
    role, kind, radius = seg["role"].to_numpy(int), seg["kind"].to_numpy(int), seg["radius"].to_numpy(float)
    names = meta["roles"]
    added_roles = [k for k, n in enumerate(names) if n in set(meta.get("tree_roles") or [])]
    e = meta["anat"]["eye"]
    average = 2000.0 * radius / np.where(kind == 2, e["caliber"] * e["vein_to_artery"], e["caliber"])
    (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2 + meta["field"].get("margin", 0.0)
    fundus = np.flatnonzero((t["parent"] >= 0) & (t["average"] >= FUNDUS_UM))
    fa = np.column_stack([t["x"][t["parent"][fundus]], t["y"][t["parent"][fundus]]])
    fb = np.column_stack([t["x"][fundus], t["y"][fundus]])
    flen = np.hypot(*(fb - fa).T)
    tree = cKDTree(0.5 * (fa + fb))
    reach = float(flen.max()) / 2 + 1e-6
    drawn0 = np.flatnonzero(role == 0)
    out: dict = {"network": prefix.name, "pieces of role 0": int(len(drawn0)), "pieces of the design's own role": int(np.isin(role, added_roles).sum())}
    # every piece of role 0 of 23.5 um and more lies on a row of that lumen of the node table
    covered = np.zeros(len(fundus))
    off_row = wrong_radius = 0
    wide0 = drawn0[average[drawn0] >= FUNDUS_UM]
    pa, pb = xyz[a[wide0]], xyz[b[wide0]]
    mids = 0.5 * (pa + pb)
    near = tree.query_ball_point(mids, reach)
    worst = 0.0
    for k, cands in enumerate(near):
        hit = -1
        best = np.inf
        if cands:
            c = np.asarray(cands)
            d = np.maximum(point_segment(np.repeat(pa[k][None], len(c), 0), fa[c], fb[c]), point_segment(np.repeat(pb[k][None], len(c), 0), fa[c], fb[c]))
            same = (t["vtype"][fundus[c]] == kind[wide0[k]])
            d = np.where(same, d, np.inf)
            j = int(np.argmin(d))
            best, hit = float(d[j]), int(c[j])
        if best > 1e-7:
            off_row += 1
            continue
        worst = max(worst, best)
        if abs(radius[wide0[k]] - t["radius"][fundus[hit]]) > 1e-12:
            wrong_radius += 1
        covered[hit] += float(np.hypot(*(pb[k] - pa[k])))
    out["pieces of role 0 of 23.5 um and more"] = int(len(wide0))
    out["of them not on a row of the node table of that calibre and type"] = int(off_row)
    out["of them with another radius than the row"] = int(wrong_radius)
    out["largest distance of such a piece from its row (mm)"] = worst
    # every such row that lies wholly inside what is saved is there over its whole length
    inside = (np.abs(fa[:, 0] - cx) < half - 1e-6) & (np.abs(fa[:, 1] - cy) < half - 1e-6) & (np.abs(fb[:, 0] - cx) < half - 1e-6) & (np.abs(fb[:, 1] - cy) < half - 1e-6)
    out["rows of 23.5 um and more wholly inside field and margin"] = int(inside.sum())
    out["of them not covered over their whole length by pieces of role 0"] = int((np.abs(covered[inside] - flen[inside]) > 1e-7).sum())
    out["their length (mm) in the node table / in the network"] = [float(flen[inside].sum()), float(covered[inside].sum())]
    # the design's own pieces: none at fundus calibre
    own = np.isin(role, added_roles)
    out["pieces of the design's own role of 23.5 um and more"] = int((own & (average >= FUNDUS_UM)).sum())
    out["widest piece of the design's own role (um, average eye)"] = float(average[own].max()) if own.any() else None
    # role 0 below fundus calibre: what else of the node table is drawn
    thin0 = drawn0[average[drawn0] < FUNDUS_UM]
    out["length of role 0 under 23.5 um in the field proper (mm/mm2)"] = float(np.hypot(*(xyz[a[thin0]] - xyz[b[thin0]]).T)[(np.abs(0.5 * (xyz[a[thin0], 0] + xyz[b[thin0], 0]) - cx) <= meta["field"]["side"] / 2) & (np.abs(0.5 * (xyz[a[thin0], 1] + xyz[b[thin0], 1]) - cy) <= meta["field"]["side"] / 2)].sum() / meta["field"]["side"] ** 2)
    return out


def raster(pa: np.ndarray, pb: np.ndarray, radius: np.ndarray, centre: tuple, side: float) -> np.ndarray:
    """Pixels (5.2 um) whose centre lies in a lumen: row 0 is superior."""
    n = int(round(side * 1000.0 / UM_PER_PX))
    px = side / n
    img = np.zeros((n, n), bool)
    x0, y1 = centre[0] - side / 2, centre[1] + side / 2
    for a, b, r in zip(pa, pb, radius):
        lo_c, hi_c = int(np.floor((min(a[0], b[0]) - r - x0) / px)), int(np.ceil((max(a[0], b[0]) + r - x0) / px))
        lo_r, hi_r = int(np.floor((y1 - max(a[1], b[1]) - r) / px)), int(np.ceil((y1 - min(a[1], b[1]) + r) / px))
        lo_c, hi_c, lo_r, hi_r = max(lo_c, 0), min(hi_c, n), max(lo_r, 0), min(hi_r, n)
        if hi_c <= lo_c or hi_r <= lo_r:
            continue
        xs = x0 + (np.arange(lo_c, hi_c) + 0.5) * px
        ys = y1 - (np.arange(lo_r, hi_r) + 0.5) * px
        gx, gy = np.meshgrid(xs, ys)
        d = b - a
        l2 = float(d @ d)
        tt = np.clip(((gx - a[0]) * d[0] + (gy - a[1]) * d[1]) / max(l2, 1e-30), 0.0, 1.0)
        img[lo_r:hi_r, lo_c:hi_c] |= np.hypot(gx - a[0] - tt * d[0], gy - a[1] - tt * d[1]) <= r
    return img


def sheet(seed: int, prefixes: dict[str, Path], out_png: Path) -> dict:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    state, table, t = eye(seed)
    record: dict = {}
    panels = []
    first_meta = json.loads(Path(f"{next(iter(prefixes.values()))}.json").read_text())
    centre, side = tuple(first_meta["field"]["centre"]), float(first_meta["field"]["side"])
    rows = np.flatnonzero(t["parent"] >= 0)
    ta, tb = np.column_stack([t["x"][t["parent"][rows]], t["y"][t["parent"][rows]]]), np.column_stack([t["x"][rows], t["y"][rows]])
    wide = t["average"][rows] >= FUNDUS_UM
    table_wide = raster(ta[wide], tb[wide], t["radius"][rows][wide], centre, side)
    table_all = raster(ta, tb, t["radius"][rows], centre, side)
    panels.append(("node table: rows of 23.5 um and more", table_wide))
    panels_all = [("node table: every row", table_all)]
    for name, prefix in prefixes.items():
        nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
        seg = pd.read_parquet(f"{prefix}_segments.parquet")
        meta = json.loads(Path(f"{prefix}.json").read_text())
        xy = nodes[["x", "y"]].to_numpy(float)
        a, b = seg["a"].to_numpy(int), seg["b"].to_numpy(int)
        role, kind, radius = seg["role"].to_numpy(int), seg["kind"].to_numpy(int), seg["radius"].to_numpy(float)
        tree_roles = [0] + [k for k, n in enumerate(meta["roles"]) if n in set(meta.get("tree_roles") or [])]
        e = meta["anat"]["eye"]
        average = 2000.0 * radius / np.where(kind == 2, e["caliber"] * e["vein_to_artery"], e["caliber"])
        drawn = np.isin(role, tree_roles)
        w = drawn & (average >= FUNDUS_UM)
        net_wide = raster(xy[a[w]], xy[b[w]], radius[w], centre, side)
        net_all = raster(xy[a[drawn]], xy[b[drawn]], radius[drawn], centre, side)
        record[name] = {"pixels of the node table's rows of 23.5 um and more": int(table_wide.sum()), "pixels of the network's drawn vessels of 23.5 um and more": int(net_wide.sum()),
                        "pixels that differ": int((net_wide ^ table_wide).sum()), "pixels of every drawn vessel: node table / network": [int(table_all.sum()), int(net_all.sum())],
                        "pixels of any drawn vessel that the node table has and the network has not / the network has and the node table has not": [int((table_all & ~net_all).sum()), int((net_all & ~table_all).sum())]}  # fmt: skip
        panels.append((f"{name}: drawn vessels of 23.5 um and more ({int((net_wide ^ table_wide).sum())} pixels differ)", net_wide))
        panels_all.append((f"{name}: every drawn vessel", net_all))
    fig, axes = plt.subplots(2, len(panels), figsize=(4.6 * len(panels), 9.6), dpi=110)
    for row, group in enumerate((panels, panels_all)):
        for ax, (title, img) in zip(axes[row], group):
            ax.imshow(~img, cmap="gray", vmin=0, vmax=1, interpolation="nearest")
            ax.set_title(title, fontsize=8)
            ax.set_xticks([]), ax.set_yticks([])
    fig.suptitle(f"Eye {seed}, {side:g} mm about {centre}, at the scale of the fundus drawing (5.2 um per pixel): lumens of the node table and of the networks' drawn vessels", fontsize=10)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png)
    return record


if __name__ == "__main__":
    what = sys.argv[1]
    out_path = J / "out" / "fundus.json"
    done = json.loads(out_path.read_text()) if out_path.exists() else {}
    if what == "plan":
        design = sys.argv[2]
        for s in sys.argv[3:]:
            done[f"plan {design} {s}"] = plan_check(design, int(s))
            print(json.dumps(done[f"plan {design} {s}"], indent=1), flush=True)
    elif what == "network":
        for name in sys.argv[2:]:
            done[f"network {name}"] = network_check(name)
            print(json.dumps(done[f"network {name}"], indent=1), flush=True)
    elif what == "prefix":
        done[f"network {Path(sys.argv[2]).name}"] = _network_check(Path(sys.argv[2]), int(sys.argv[3]))
        print(json.dumps(done[f"network {Path(sys.argv[2]).name}"], indent=1), flush=True)
    elif what == "sheet":
        seed = int(sys.argv[2])
        prefixes = {d: J / "networks" / f"{d}_eye{seed}" for d in ("spec", "dissolve", "branches")}
        done[f"sheet {seed}"] = sheet(seed, prefixes, J / "sheets" / f"fundus_scale_eye{seed}.png")
        print(json.dumps(done[f"sheet {seed}"], indent=1), flush=True)
    out_path.write_text(json.dumps(done, indent=1) + "\n")
