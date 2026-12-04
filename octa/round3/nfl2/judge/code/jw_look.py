"""Look at what my count calls 'on no way' in a network: every group of dead pieces that hang together (the round's rule,
cut ends as both), with its bed, length, where it lies against the saved edge, the nodes by which it hangs on the rest and
what stands at those nodes. python jw_look.py PREFIX [role ...]   (roles to list: default 9 and 11, the bed and its links)"""
import sys, json
import numpy as np, networkx as nx
import interchange as ix
from scipy import sparse
from scipy.sparse import csgraph

prefix = sys.argv[1]; want = [int(v) for v in sys.argv[2:]] or [9, 11]
nodes, seg, meta = ix.load(prefix)[:3]
x, y, z = (nodes[c].to_numpy() for c in ("x", "y", "depth"))
a, b = seg["a"].to_numpy().astype(np.int64), seg["b"].to_numpy().astype(np.int64)
role, kind, bed = seg["role"].to_numpy(), seg["kind"].to_numpy(), seg["bed"].to_numpy()
n, m = len(nodes), len(seg)
cx, cy = meta["field"]["centre"]; half = meta["field"]["side"] / 2; margin = meta["field"]["margin"]
edge = np.minimum(half + margin - np.abs(x - cx), half + margin - np.abs(y - cy))
drawn = role == 0
deg = np.bincount(np.r_[a, b], minlength=n)
cut = (deg == 1) & (edge <= 0.025)
art = np.zeros(n, bool); vein = np.zeros(n, bool)
for arr in (a, b):
    art[arr[drawn & (kind == 1)]] = True; vein[arr[drawn & (kind == 2)]] = True
nd = np.flatnonzero(~drawn)
S, T = n, n + 1
g = nx.Graph(); g.add_edge(S, T)
tn = np.zeros(n, bool); tn[a[nd]] = True; tn[b[nd]] = True
g.add_edges_from((S, int(v)) for v in np.flatnonzero(art & tn)); g.add_edges_from((T, int(v)) for v in np.flatnonzero(vein & tn))
g.add_edges_from(zip(a[nd].tolist(), b[nd].tolist()))
for c in np.flatnonzero(cut & tn & ~art & ~vein).tolist():
    g.add_edge(c, S); g.add_edge(c, T)
alive = set()
for block in nx.biconnected_component_edges(g):
    block = list(block)
    if any({u, v} == {S, T} for u, v in block):
        alive = {(min(u, v), max(u, v)) for u, v in block}; break
dead = np.zeros(m, bool)
dead[nd] = [ (min(u, v), max(u, v)) not in alive for u, v in zip(a[nd].tolist(), b[nd].tolist()) ]
length = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (z[a]-z[b])**2)
print("dead pieces", int(dead.sum()), "mm", round(float(length[dead].sum()), 4), "by role", {int(r): int((dead & (role == r)).sum()) for r in np.unique(role[dead])})
sub = sparse.coo_matrix((np.ones(int(dead.sum())), (a[dead], b[dead])), shape=(n, n))
_, comp = csgraph.connected_components(sub, directed=False)
groups = {}
for i in np.flatnonzero(dead):
    groups.setdefault(int(comp[a[i]]), []).append(int(i))
live_deg = np.bincount(np.r_[a[~dead], b[~dead]], minlength=n)
for c, pcs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    pcs = np.array(pcs)
    if not np.isin(role[pcs], want).any():
        continue
    nn = np.unique(np.r_[a[pcs], b[pcs]])
    hang = nn[live_deg[nn] > 0]
    ddeg = np.bincount(np.r_[a[pcs], b[pcs]], minlength=n)[nn]
    print("group of", len(pcs), "pieces,", round(float(length[pcs].sum()), 4), "mm; roles", {int(r): int((role[pcs] == r).sum()) for r in np.unique(role[pcs])},
          "| x", round(float(x[nn].min()), 4), "to", round(float(x[nn].max()), 4), "y", round(float(y[nn].min()), 4), "to", round(float(y[nn].max()), 4),
          "| nearest to the saved edge um", round(float(1e3 * edge[nn].min()), 1), "| nodes", len(nn), "ends (one dead piece, nothing else)", int(((ddeg == 1) & (live_deg[nn] == 0)).sum()),
          "| hangs on the rest at", [(int(h), round(float(x[h]), 4), round(float(y[h]), 4), "edge um", round(float(1e3 * edge[h]), 1), "live pieces", int(live_deg[h]), "drawn" if (art[h] or vein[h]) else "") for h in hang][:6],
          "| nodes with degree one in the whole graph", [(round(float(x[v]), 4), round(float(y[v]), 4), round(float(1e3 * edge[v]), 1)) for v in nn[deg[nn] == 1]][:6])
