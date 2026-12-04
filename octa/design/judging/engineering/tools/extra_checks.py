"""Three further questions to a network, the same for every design.

    python extra_checks.py DESIGN NAME [NAME ...]

1. Drawn terminals: of the twigs of the node table that end inside the field, how many end blind
   in the network (no capillary and no connecting vessel leaves their tip)?
2. Blood from nowhere: how much flow appears at (or vanishes from) nodes that are not nodes of the
   node table, as a share of the flow that enters the beds from the drawn arteries?
3. Traces of a grid: capillary length folded modulo a period along x and along y. A model that
   works tile by tile must not show its tiles; periods 0.25 and 0.5 mm are those of the tiles in
   use, 0.37 and 0.61 mm are controls that no design uses.
Writes <design>/logs/NAME.extra.json.
"""

from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np

import interchange as ix

HERE = Path(__file__).resolve().parent.parent
ARTERY, VEIN, CAPILLARY = 1, 2, 3


def extra(design: str, name: str) -> dict:
    nodes, segs, meta = ix.load(HERE / design / "networks" / name)
    seed = int(meta["seed"])
    with open(HERE / "eyes" / f"eye{seed}_full.pkl", "rb") as handle:
        _, table = pickle.load(handle)
    (cx, cy), side = meta["field"]["centre"], float(meta["field"]["side"])
    half = side / 2
    x, y, depth = (nodes[k].to_numpy(dtype=float) for k in ("x", "y", "depth"))
    xyz = np.column_stack([x, y, depth])
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    kind, role = segs["kind"].to_numpy(), segs["role"].to_numpy()
    flow = segs["flow"].to_numpy(dtype=float)
    n = len(nodes)
    tree = role == 0
    degree = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    tree_node = np.zeros(n, bool)
    tree_node[a[tree]] = True
    tree_node[b[tree]] = True
    inner = half - 0.1
    node_inside = (np.abs(x - cx) <= inner) & (np.abs(y - cy) <= inner)

    # 1. drawn terminals
    parent = table["parent"].to_numpy()
    has_child = np.zeros(len(table), bool)
    has_child[parent[parent >= 0]] = True
    tx, ty = table["x"].to_numpy(), table["y"].to_numpy()
    leaf = ~has_child & (parent >= 0) & (np.abs(tx - cx) <= inner) & (np.abs(ty - cy) <= inner)
    disc = np.asarray(meta["anat"]["disc"], dtype=float)
    disc_radius = float(meta["anat"]["disc_radius"])
    leaf_off_disc = leaf & (np.hypot(tx - disc[0], ty - disc[1]) > disc_radius)
    blind_tree = tree_node & (degree == 1) & node_inside
    blind_off_disc = blind_tree & (np.hypot(x - disc[0], y - disc[1]) > disc_radius)
    node_kind = np.zeros(n, dtype=np.int64)
    node_kind[a[tree]] = kind[tree]
    node_kind[b[tree]] = kind[tree]
    terminals = dict(
        twigs_of_the_node_table_that_end_in_the_field=int(leaf.sum()),
        of_them_arterial=int((leaf & (table["vtype"].to_numpy() == ARTERY)).sum()),
        ends_blind_in_the_network=int(blind_tree.sum()),
        ends_blind_arterial=int((blind_tree & (node_kind == ARTERY)).sum()),
        ends_blind_venous=int((blind_tree & (node_kind == VEIN)).sum()),
        blind_share=float(blind_tree.sum() / max(leaf.sum(), 1)),
        off_the_disc=dict(twigs=int(leaf_off_disc.sum()), blind=int(blind_off_disc.sum()), blind_share=float(blind_off_disc.sum() / max(leaf_off_disc.sum(), 1))),
    )

    # 2. flow that appears at nodes which are not of the node table
    finite = np.isfinite(flow)
    signed = np.where(finite, flow, 0.0)
    net = np.zeros(n)  # what leaves a node minus what arrives
    np.add.at(net, a, signed)
    np.add.at(net, b, -signed)
    through = np.zeros(n)
    np.add.at(through, a, np.abs(signed))
    np.add.at(through, b, np.abs(signed))
    solved_node = np.ones(n, bool)
    solved_node[a[~finite]] = False
    solved_node[b[~finite]] = False
    own = ~tree_node & node_inside & solved_node & (degree >= 2)
    out_of_balance = own & (np.abs(net) > 1e-6 * np.maximum(0.5 * through, 1e-30))
    appears = float(net[out_of_balance & (net > 0)].sum())
    vanishes = float(-net[out_of_balance & (net < 0)].sum())
    # flow that leaves drawn arteries into vessels that are not drawn
    art_node = tree_node & (node_kind == ARTERY) & node_inside
    leaving = ~tree & (art_node[a] | art_node[b]) & finite
    from_arteries = float(np.abs(flow[leaving]).sum())
    blood = dict(
        nodes_checked=int(own.sum()),
        nodes_out_of_balance=int(out_of_balance.sum()),
        flow_appearing_mm3_s=appears,
        flow_vanishing_mm3_s=vanishes,
        flow_leaving_drawn_arteries_into_the_beds_mm3_s=from_arteries,
        appearing_over_all_inflow=float(appears / max(appears + from_arteries, 1e-30)),
        vanishing_over_all_inflow=float(vanishes / max(appears + from_arteries, 1e-30)),
    )

    # 3. traces of a grid
    mid = 0.5 * (xyz[a, :2] + xyz[b, :2])
    length = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    cap = (kind == CAPILLARY) & (np.abs(mid[:, 0] - cx) <= half) & (np.abs(mid[:, 1] - cy) <= half)
    grid: dict = {}
    bins = 20
    for period in (0.25, 0.5, 0.37, 0.61):
        entry = {}
        for axis, label in ((0, "x"), (1, "y")):
            # only whole periods of the field count, so that every phase has the same area
            lo = np.ceil((([cx, cy][axis]) - half) / period) * period
            whole = np.floor((([cx, cy][axis]) + half - lo) / period)
            use = cap & (mid[:, axis] >= lo) & (mid[:, axis] < lo + whole * period)
            phase = np.floor(((mid[use, axis] - lo) % period) / period * bins).astype(int).clip(0, bins - 1)
            profile = np.bincount(phase, weights=length[use], minlength=bins)
            mean = profile.mean()
            # first harmonic of the folded profile: what a tile leaves if it leaves anything
            angle = 2 * np.pi * (np.arange(bins) + 0.5) / bins
            first = float(np.hypot((profile * np.cos(angle)).sum(), (profile * np.sin(angle)).sum()) * 2 / profile.sum())
            entry[label] = dict(
                relative_range=float((profile.max() - profile.min()) / mean),
                relative_sd=float(profile.std() / mean),
                first_harmonic=first,
                lowest_bin=int(profile.argmin()),
                highest_bin=int(profile.argmax()),
                profile=[round(float(v / mean), 4) for v in profile],
            )
        grid[str(period)] = entry
    return dict(design=design, name=name, drawn_terminals=terminals, blood_from_nowhere=blood, grid=grid)


if __name__ == "__main__":
    design = sys.argv[1]
    for name in sys.argv[2:]:
        result = extra(design, name)
        (HERE / design / "logs" / f"{name}.extra.json").write_text(json.dumps(result, indent=1) + "\n")
        brief = dict(result)
        brief["grid"] = {p: {ax: {k: round(v, 4) for k, v in e.items() if k in ("relative_range", "relative_sd", "first_harmonic")} for ax, e in g.items()} for p, g in result["grid"].items()}
        print(json.dumps(brief, indent=1))
