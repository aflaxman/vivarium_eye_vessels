"""Closed circuits of flow: sets of nodes that blood can leave and reach again along the directions
of the flows that the network gives (strongly connected parts of the directed graph with more
than one node). In a flow driven by pressure there is none. Counted with the flows of all vessels,
and with those of the vessels that are not drawn alone. Writes anatomy_work/cycles.json."""

from __future__ import annotations

import json
import sys

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

import netlib as nl
from paths import DESIGNS, WORK


def circuits(net: nl.Net, seg_mask: np.ndarray) -> dict:
    use = seg_mask & np.isfinite(net.flow) & (net.flow != 0)
    idx = np.flatnonzero(use)
    tail = np.where(net.flow[idx] > 0, net.a[idx], net.b[idx])
    head = np.where(net.flow[idx] > 0, net.b[idx], net.a[idx])
    n = net.n_nodes
    graph = sparse.coo_matrix((np.ones(len(idx), np.int8), (tail, head)), shape=(n, n)).tocsr()
    count, label = csgraph.connected_components(graph, directed=True, connection="strong")
    size = np.bincount(label, minlength=count)
    big = size > 1
    on = big[label[tail]] & (label[tail] == label[head])
    cx, cy = net.centre
    half = net.side / 2
    inside = (np.abs((net.x[tail] + net.x[head]) / 2 - cx) <= half) & (np.abs((net.y[tail] + net.y[head]) / 2 - cy) <= half)
    sel = on & inside
    comps = np.unique(label[tail][sel])
    return {
        "closed_circuits": int(len(comps)),
        "nodes_on_them": int(size[comps].sum()) if len(comps) else 0,
        "vessel_length_on_closed_circuits_mm": float(net.length3[idx][sel].sum()),
        "of_which_drawn_mm": float(net.length3[idx][sel & net.tree[idx]].sum()),
        "largest_flow_on_one_pl_s": float(1e6 * np.abs(net.flow[idx][sel]).max()) if sel.any() else 0.0,
    }


def main() -> None:
    result: dict = {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result[design] = {}
        for name in ("fovea3_2001", "fovea3_57"):
            net = nl.load(design, name)
            row = circuits(net, np.ones(net.n_segments, bool))
            row["vessels_not_drawn_alone"] = circuits(net, ~net.tree)
            result[design][name] = row
            print(design, name, json.dumps(nl.rounded(row)))
    (WORK / "cycles.json").write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
