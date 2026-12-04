"""Checks of a saved network: no blind ends, no islands, every capillary joined to an arterial and a venous side,
junctions of three vessels, collecting venules of the deep bed.

A blind end is a node with one piece that is not an end of a drawn vessel and lies more than 15 um inside the saved
box. A part of the graph (connected through pieces inside the saved box) counts as joined to both sides if it holds
drawn arterial and drawn venous vessels; parts cut by the edge of the box are listed apart.

usage: python check_network.py PREFIX [PREFIX ...]"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def check(prefix: str) -> dict:
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    seg = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.loads(open(prefix + ".json").read())
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    role, kind, bed = seg["role"].to_numpy(), seg["kind"].to_numpy(), seg["bed"].to_numpy()
    n = len(nodes)
    degree = np.bincount(np.r_[a, b], minlength=n)
    drawn = np.zeros(n, bool)
    drawn[a[role == 0]] = True
    drawn[b[role == 0]] = True
    cx, cy = meta["field"]["centre"]
    half = 0.5 * float(meta["field"]["side"]) + float(meta["field"]["margin"])
    inside = (np.abs(x - cx) < half - 0.015) & (np.abs(y - cy) < half - 0.015)
    blind = (degree == 1) & ~drawn & inside
    _, comp = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    used = degree > 0
    has_a = np.zeros(comp.max() + 1, bool)
    has_v = np.zeros(comp.max() + 1, bool)
    has_a[comp[a[(role == 0) & (kind == 1)]]] = True
    has_v[comp[a[(role == 0) & (kind == 2)]]] = True
    touches_edge = np.zeros(comp.max() + 1, bool)
    touches_edge[comp[used & ~inside]] = True
    piece_comp = comp[a]
    grown = role != 0
    both = has_a[piece_comp] & has_v[piece_comp]
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    junction = degree[used]
    area = (2 * half) ** 2
    collecting = seg[role == 5]
    out = dict(
        pieces=int(len(a)), pieces_not_drawn=int(grown.sum()),
        blind_ends_inside=int(blind.sum()),
        length_share_of_grown_vessels_joined_to_drawn_arteries_and_veins=float(length[grown & both].sum() / length[grown].sum()),
        grown_pieces_in_parts_without_both_sides_that_do_not_touch_the_edge=int((grown & ~both & ~touches_edge[piece_comp]).sum()),
        grown_pieces_in_parts_without_both_sides_cut_by_the_edge=int((grown & ~both & touches_edge[piece_comp]).sum()),
        nodes_with_three_vessels=int((junction == 3).sum()), nodes_with_four_or_more=int((junction >= 4).sum()),
        share_of_junctions_with_four_or_more=float((junction >= 4).sum() / max((junction >= 3).sum(), 1)),
        doubled_pieces=int(len(a) - len(np.unique(np.minimum(a, b) * np.int64(n + 1) + np.maximum(a, b)))),
        capillary_lumen_um_mean_sd=[float(2000 * seg["radius"][(kind == 3) & (bed >= 1) & (bed <= 3)].mean()), float(2000 * seg["radius"][(kind == 3) & (bed >= 1) & (bed <= 3)].std())],
        collecting_venule_lumen_um_mean=float(2000 * collecting["radius"].mean()) if len(collecting) else None,
        ascending_venule_lumen_um_mean=float(2000 * seg["radius"][role == 7].mean()) if (role == 7).any() else None,
        collecting_venules_per_mm2=float(len(np.unique(collecting["unit"])) / area) if len(collecting) else 0.0,
    )
    return out


if __name__ == "__main__":
    results = {prefix.split("/")[-1]: check(prefix) for prefix in sys.argv[1:] if not prefix.endswith(".json")}
    for name, r in results.items():
        print(name, json.dumps(r))
    if sys.argv[-1].endswith(".json"):
        json.dump(results, open(sys.argv[-1], "w"), indent=1)
