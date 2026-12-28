"""What drains through one piece of a built deep bed, in the two builds of a field: the pieces
upstream of it, those of them that only one build has, and how far they lie from it.

The ways are computed as drains.shares computes them, by a second statement of its rule."""
import pickle
import sys

import fields_of as f
import numpy as np
from part3 import once
from part4 import inside
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra


def ways(bed):
    """For every node the node before it on its way to a foot, and the pieces that were
    reckoned (one between two nodes)."""
    keep = once(bed)
    a, b = bed["a"][keep], bed["b"][keep]
    long = np.maximum(np.hypot(bed["x"][a] - bed["x"][b], bed["y"][a] - bed["y"][b]), 1e-6)
    cost = long / np.clip(2.0 * bed["before"][keep] / bed["lumen"], 0.3, 3.0)
    n = len(bed["x"])
    graph = coo_matrix((cost, (np.minimum(a, b), np.maximum(a, b))), shape=(n, n)).tocsr()
    far, before, _ = dijkstra(graph, directed=False, indices=np.unique(bed["feet"]), min_only=True, return_predecessors=True)
    return a, b, long, far, before


def upstream(bed, x, y):
    """The pieces that drain through the piece whose middle is the nearest to a place: their
    middles, lengths (a piece on no way counts by its half), and the share."""
    a, b, long, far, before = ways(bed)
    mx, my = 0.5 * (bed["x"][a] + bed["x"][b]), 0.5 * (bed["y"][a] + bed["y"][b])
    k = int(np.argmin(np.hypot(mx - x, my - y)))
    onto = before.astype(np.int64)
    child = a[k] if onto[a[k]] == b[k] else b[k]
    assert onto[child] == (b[k] if child == a[k] else a[k]), "the piece lies on no way"
    # all nodes whose way leads through child
    order = np.argsort(far)
    under = np.zeros(len(far), dtype=bool)
    under[child] = True
    for node in order.tolist():
        if onto[node] >= 0 and under[onto[node]]:
            under[node] = True
    on_way = (onto[a] == b) | (onto[b] == a)
    of_a, of_b = under[a], under[b]
    weight = np.where(on_way, np.where(of_a & of_b, 1.0, 0.0), 0.5 * of_a + 0.5 * of_b)
    weight[k] = 1.0
    some = np.flatnonzero(weight > 0)
    return dict(
        x=mx[some], y=my[some], long=(weight * long)[some], share=float((weight * long).sum()),
        at=(mx[k], my[k]), ends=np.column_stack([bed["x"][a[some]], bed["y"][a[some]], bed["x"][b[some]], bed["y"][b[some]]]),
        way=float(far[child]), foot=foot_of(onto, child, bed),
    )


def foot_of(onto, node, bed):
    while onto[node] >= 0:
        node = onto[node]
    return float(bed["x"][node]), float(bed["y"][node])


def named(u):
    e = np.rint(u["ends"] * 1e9).astype(np.int64)
    swap = (e[:, 0] > e[:, 2]) | ((e[:, 0] == e[:, 2]) & (e[:, 1] > e[:, 3]))
    e[swap] = e[swap][:, [2, 3, 0, 1]]
    return {tuple(r): k for k, r in enumerate(e.tolist())}


if __name__ == "__main__":
    name, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    done = [pickle.load(open(f"{f.OUT}/{name}_h{h}.pkl", "rb")) for h in ("1.5", "2")]
    box = done[0]["laid_in"]
    two = [upstream(d["drains"], x, y) for d in done]
    for h, u in zip(("1.5", "2.0"), two):
        away = np.maximum(np.abs(u["x"] - u["at"][0]), np.abs(u["y"] - u["at"][1]))
        print(f"halo {h}: the piece at {u['at'][0]:.4f}, {u['at'][1]:.4f}: {u['share']:.4f} mm drain through it, factor {np.clip((u['share'] / 0.1) ** 0.18, 0.55, 1.9):.5f}; upstream as far as {away.max():.3f} mm; to the foot at {u['foot'][0]:.3f}, {u['foot'][1]:.3f} a cost of {u['way']:.3f}")
    p, q = named(two[0]), named(two[1])
    for tag, u, some in (("only with 1.5", two[0], [k for v, k in p.items() if v not in q]), ("only with 2.0", two[1], [k for v, k in q.items() if v not in p])):
        if some:
            some = np.array(some)
            off = inside(u["x"][some], u["y"][some], box)
            away = np.maximum(np.abs(u["x"][some] - u["at"][0]), np.abs(u["y"][some] - u["at"][1]))
            print(f"   {tag}: {len(some)} pieces upstream, {u['long'][some].sum():.4f} mm, {away.min():.3f} to {away.max():.3f} mm away, {off.min():.3f} to {off.max():.3f} mm inside the narrower box, about ({u['x'][some].mean():.3f}, {u['y'][some].mean():.3f})")
