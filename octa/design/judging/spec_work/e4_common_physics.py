"""E4: the beds of one delivered network under one physics, the same for every design.

    python e4_common_physics.py DESIGN PREFIX OUT_JSON

Taken from the network: the geometry and topology of every vessel that is not a row of the
node table (role != 0), its saved lumen, and the places where such vessels meet the drawn
trees. Not taken: the design's flow, its boundary conditions, its viscosity.

One physics: Poiseuille flow with the in vivo viscosity law of Pries and Secomb (discharge
haematocrit 0.40, plasma 1.2 cP). Blood enters at the places where bed vessels meet drawn
arteries (flow given), leaves where they meet drawn veins (pressure 0). Flow given per place:
  "area": the same perfusion per area for every design, each place taking the tissue nearest to it;
  "own" : what the design's own saved flows send into the beds at that place.
Lumens:
  "saved"  : as saved by the design;
  "uniform": 6.5 um in every vessel of the beds (topology alone);
  "follow" : from "uniform", the lumen follows the flow by a rule, solved again until it stands.
Measured in the central 2.4 mm of the 3 mm field, on vessels between two junctions whose saved
lumen is below 10 um (the capillaries of the anatomy judge).
"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

design, prefix, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
PLASMA = 1.2e-3  # Pa s
MMHG = 133.322
PERFUSION = 2.667e-3  # mm^3/s per mm^2 of field (0.16 uL/min per mm^2), the same for every design
BASE_UM = 6.5
CELL_FREE = 0.0009  # mm


def relative_viscosity(d_um: np.ndarray, h: float = 0.40) -> np.ndarray:
    d = np.maximum(np.asarray(d_um, float), 3.0)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    tail = 1.0 / (1.0 + 1e-11 * d**12)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + tail) + tail
    shape = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * ((1.0 - h) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0) * shape) * shape


nodes = pd.read_parquet(prefix + "_nodes.parquet")
segs = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
idx = pd.Index(nodes.index)
a_all, b_all = idx.get_indexer(segs["a"].to_numpy()), idx.get_indexer(segs["b"].to_numpy())
x, y, z = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float), nodes["depth"].to_numpy(float)
n = len(nodes)
role = segs["role"].to_numpy(int)
kind = segs["kind"].to_numpy(int)
tree = role == 0
bed = ~tree
a, b = a_all[bed], b_all[bed]
r_saved = segs["radius"].to_numpy(float)[bed]
flow_saved = segs["flow"].to_numpy(float)[bed]
length = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
length = np.maximum(length, 1e-7)
m = len(a)

# places where the beds meet the trees
on_art, on_vein = np.zeros(n, bool), np.zeros(n, bool)
for flag, k in ((on_art, 1), (on_vein, 2)):
    sel = tree & (kind == k)
    flag[a_all[sel]] = True
    flag[b_all[sel]] = True
in_bed = np.zeros(n, bool)
in_bed[a] = True
in_bed[b] = True
feed = in_bed & on_art & ~on_vein
drain = in_bed & on_vein
both = int((in_bed & on_art & on_vein).sum())

centre = np.array(meta["field"]["centre"], float)
side, margin = float(meta["field"]["side"]), float(meta["field"].get("margin", 0.0))
half = side / 2 + margin

# flow given per feeding place
grid = np.arange(-half + 0.01, half, 0.02)
gx, gy = np.meshgrid(centre[0] + grid, centre[1] + grid)
feed_ids = np.flatnonzero(feed)
_, nearest = cKDTree(np.column_stack([x[feed_ids], y[feed_ids]])).query(np.column_stack([gx.ravel(), gy.ravel()]))
inflow_area = np.zeros(n)
np.add.at(inflow_area, feed_ids[nearest], PERFUSION * 0.02 * 0.02)
net_out = np.zeros(n)  # what the design's own flows send out of each node through bed vessels
ok = np.isfinite(flow_saved)
np.add.at(net_out, a[ok], flow_saved[ok])
np.add.at(net_out, b[ok], -flow_saved[ok])
inflow_own = np.where(feed, np.maximum(net_out, 0.0), 0.0)
own_total = float(inflow_own.sum())
own_elsewhere = float(np.maximum(net_out[~feed & ~drain], 0.0).sum())  # blood that appears off the trees

# components of the bed graph that hold a drain
graph = sparse.coo_matrix((np.ones(m), (a, b)), shape=(n, n))
_, label = csgraph.connected_components(graph, directed=False)
has_drain = np.zeros(label.max() + 1, bool)
has_drain[label[drain]] = True
solvable = in_bed & has_drain[label]
unknown = solvable & ~drain
index = np.full(n, -1)
index[unknown] = np.arange(unknown.sum())
seg_ok = solvable[a] & solvable[b]


def solve(radius: np.ndarray, inflow: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    g = np.pi * radius**4 / (8.0 * PLASMA * relative_viscosity(2e3 * radius) * length)
    ia, ib, gg = index[a[seg_ok]], index[b[seg_ok]], g[seg_ok]
    k = int(unknown.sum())
    diag = np.zeros(k)
    rows, cols, vals = [], [], []
    for i, j in ((ia, ib), (ib, ia)):
        live = i >= 0
        np.add.at(diag, i[live], gg[live])
        bothk = live & (j >= 0)
        rows.append(i[bothk])
        cols.append(j[bothk])
        vals.append(-gg[bothk])
    mat = sparse.csr_matrix(
        (np.concatenate([diag] + vals), (np.concatenate([np.arange(k)] + rows), np.concatenate([np.arange(k)] + cols))), shape=(k, k)
    )
    p = np.zeros(n)
    p[unknown] = spsolve(mat.tocsc(), inflow[unknown])
    q = np.zeros(m)
    q[seg_ok] = g[seg_ok] * (p[a[seg_ok]] - p[b[seg_ok]])
    return p, q


# vessels between two junctions (the definition of the anatomy judge: chains through nodes at
# which exactly two bed vessels meet); places on the trees break a chain
deg = np.bincount(np.concatenate([a, b]), minlength=n)
ends = np.concatenate([a, b])
which = np.concatenate([np.arange(m), np.arange(m)])
through = (deg[ends] == 2) & ~(feed | drain)[ends]
e2, w2 = ends[through], which[through]
order = np.argsort(e2, kind="stable")
e2, w2 = e2[order], w2[order]
pa, pb = w2[0::2], w2[1::2]
_, strand = csgraph.connected_components(sparse.coo_matrix((np.ones(len(pa)), (pa, pb)), shape=(m, m)), directed=False)
n_strand = strand.max() + 1
s_len = np.bincount(strand, length, n_strand)
s_r_saved = np.bincount(strand, r_saved * length, n_strand) / s_len
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
s_x = np.bincount(strand, mx * length, n_strand) / s_len
s_y = np.bincount(strand, my * length, n_strand) / s_len
inner = (np.abs(s_x - centre[0]) <= 1.2) & (np.abs(s_y - centre[1]) <= 1.2)
cap = inner & (2e3 * s_r_saved < 10.0)
junction = (deg >= 3) & ~(feed | drain)
jn_inner = junction & (np.abs(x - centre[0]) <= 1.2) & (np.abs(y - centre[1]) <= 1.2)


def measures(radius: np.ndarray, q: np.ndarray, p: np.ndarray, inflow: np.ndarray) -> dict:
    aq = np.abs(q)
    s_q = np.bincount(strand, aq * length, n_strand) / s_len
    speed = aq / (np.pi * radius**2)
    rbc = aq / (np.pi * np.maximum(radius - CELL_FREE, 0.25 * radius) ** 2)
    s_v = np.bincount(strand, speed * length, n_strand) / s_len
    s_rbc = np.bincount(strand, rbc * length, n_strand) / s_len
    v, L, qq, vr = s_v[cap], s_len[cap], s_q[cap], s_rbc[cap]
    mean_lw = float(np.average(v, weights=L))
    fed = inflow > 0
    return {
        "capillaries": int(cap.sum()),
        "capillary_mm_per_mm2": float(L.sum() / 2.4**2),
        "flow_pl_s_mean": float(1e6 * qq.mean()),
        "flow_pl_s_median": float(1e6 * np.median(qq)),
        "speed_mean_mm_s": float(v.mean()),
        "speed_rbc_mean_mm_s": float(vr.mean()),
        "cv_speed_per_vessel": float(v.std() / v.mean()),
        "cv_speed_by_length": float(np.sqrt(np.average((v - mean_lw) ** 2, weights=L)) / mean_lw),
        "cv_flow_per_vessel": float(qq.std() / qq.mean()),
        "share_length_below_0.1_of_mean_speed": float(L[v < 0.1 * mean_lw].sum() / L.sum()),
        "share_length_below_0.25_of_mean_speed": float(L[v < 0.25 * mean_lw].sum() / L.sum()),
        "share_length_below_0.5_of_mean_speed": float(L[v < 0.5 * mean_lw].sum() / L.sum()),
        "share_length_rbc_below_0.05_mm_s": float(L[vr < 0.05].sum() / L.sum()),
        "share_length_rbc_below_0.3_mm_s": float(L[vr < 0.3].sum() / L.sum()),
        "pressure_at_feeding_places_mmhg_flow_weighted": float(np.average(p[fed], weights=inflow[fed]) / MMHG),
        "pressure_at_feeding_places_mmhg_max": float(p[fed].max() / MMHG),
        "lumen_um_capillaries_mean": float(2e3 * np.average(np.bincount(strand, radius * length, n_strand)[cap] / s_len[cap], weights=L)),
    }


def follow(q: np.ndarray, rule: str) -> np.ndarray:
    """Lumen (radius, mm) of every bed vessel from the flow of its vessel between junctions."""
    s_q = 1e6 * np.bincount(strand, np.abs(q) * length, n_strand) / s_len  # pL/s
    if rule == "units":  # wider above 40 pL/s by the junction law, a little narrower below 6
        f = np.where(s_q > 40, (s_q / 40) ** (1 / 2.15), np.where(s_q < 6, (np.maximum(s_q, 1e-9) / 6) ** 0.25, 1.0))
        f = np.clip(f, 0.65, 2.7)
    elif rule == "widen":  # wider above 40 pL/s, never narrower
        f = np.clip(np.where(s_q > 40, (s_q / 40) ** (1 / 2.15), 1.0), 1.0, 2.7)
    elif rule == "area":  # cross-section in proportion to flow over the whole range (speed even), within 4.5 to 17 um
        f = np.clip((np.maximum(s_q, 1e-9) / 20) ** 0.5, 4.5 / BASE_UM, 17 / BASE_UM)
    else:
        raise ValueError(rule)
    return (0.5e-3 * BASE_UM * f)[strand]


res: dict = {
    "design": design,
    "network": prefix,
    "bed_segments": int(m),
    "feeding_places": int(feed.sum()),
    "draining_places": int(drain.sum()),
    "places_on_both_an_artery_and_a_vein": both,
    "feeding_places_per_mm2": float(feed.sum() / (2 * half) ** 2),
    "draining_places_per_mm2": float(drain.sum() / (2 * half) ** 2),
    "bed_length_not_joined_to_a_drain_share": float(length[~seg_ok].sum() / length.sum()),
    "own_inflow_off_the_trees_share": own_elsewhere / max(own_total + own_elsewhere, 1e-30),
    "vessels_between_junctions_in_centre": int(inner.sum()),
    "length_between_junctions_um_mean_capillaries": float(1e3 * s_len[cap].mean()),
    "junctions_per_mm2": float(jn_inner.sum() / 2.4**2),
    "share_of_junctions_with_four_or_more": float((deg[jn_inner] >= 4).mean()),
    "runs": {},
}
uniform = np.full(m, 0.5e-3 * BASE_UM)
for bc_name, inflow in (("area", inflow_area), ("own", inflow_own * (inflow_area.sum() / max(own_total, 1e-30)))):
    inflow = np.where(solvable, inflow, 0.0)
    for lum_name, radius in (("saved", r_saved), ("uniform", uniform)):
        p, q = solve(radius, inflow)
        res["runs"][f"{bc_name}|{lum_name}"] = measures(radius, q, p, inflow)
    if bc_name == "area":
        for rule in ("units", "widen", "area"):
            p, q = solve(uniform, inflow)
            radius = follow(q, rule)
            # as the units prototype does it: lumens from the first solve, flow not solved again
            res["runs"][f"area|follow_{rule}_not_solved_again"] = measures(radius, q, p, inflow)
            change = np.inf
            for it in range(1, 41):
                p, q = solve(radius, inflow)
                new = follow(q, rule)
                change = float(np.abs(new / radius - 1).max())
                moved = float((np.abs(new / radius - 1) > 0.01).mean())
                radius = 0.5 * (radius + new) if it > 20 else new  # damp if it has not settled by then
                if change < 1e-4:
                    break
            p, q = solve(radius, inflow)
            out = measures(radius, q, p, inflow)
            out.update(iterations=it, largest_last_change=change, share_still_moving_by_1_percent=moved)
            res["runs"][f"area|follow_{rule}_solved_until_it_stands"] = out
json.dump(res, open(out_path, "w"), indent=1)
keys = ("capillaries", "flow_pl_s_mean", "speed_rbc_mean_mm_s", "cv_speed_per_vessel", "cv_speed_by_length", "share_length_below_0.1_of_mean_speed", "share_length_below_0.25_of_mean_speed", "pressure_at_feeding_places_mmhg_flow_weighted")
print(design, prefix.split("/")[-1], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items() if k not in ("runs", "network")})
for name, r in res["runs"].items():
    print(f"  {name:45s}", {k: round(r[k], 3) for k in keys}, {k: r[k] for k in ("iterations", "largest_last_change") if k in r})
