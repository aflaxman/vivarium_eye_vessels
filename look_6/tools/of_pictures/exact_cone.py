"""How often the way round the cut of the cone was measured the longer way in the trial: the costs of the trial's rule and of the exact one, by hand with the law of cosines, on crowns taken from a network."""
import importlib.util, pickle, sys, time
import numpy as np
S = "SCRATCH"
sys.path.insert(0, S + "/mend/src")
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
old = load(S + "/edits/downhill_before_exact.py", "old_downhill"); new = load(S + "/mend/src/vivarium_eye_vessels/retina/downhill.py", "new_downhill")
for eye in sys.argv[1:]:
    nd, sg, meta, grid = pickle.load(open(f"/dev/shm/d/next/L6/pk_{eye}.pkl", "rb"))
    x, y = nd.x.to_numpy(), nd.y.to_numpy(); c = sg[(sg.kind == 2) & (sg.bed == 3)]; a, b = c.a.to_numpy(), c.b.to_numpy()
    ids, at = np.unique(np.r_[a, b], return_inverse=True); n = len(ids); a, b = at[:len(a)], at[len(a):]
    # any forest of them: a spanning tree from the node of each part that is nearest a foot is not needed, the first will do
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components, breadth_first_order
    g = coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)).tocsr(); _, part = connected_components(g, directed=False); parent = np.full(n, -1)
    for p in np.unique(part):
        root = np.flatnonzero(part == p)[0]; order, before = breadth_first_order(g, root, directed=False); keep = before[order] >= 0; parent[order[keep]] = before[order[keep]]
    X, Y = x[ids], y[ids]; s = 0.02; u = (np.arange(-95, 95) + .5) * s; gx, gy = np.meshgrid(u, u, indexing="ij"); places = np.c_[gx.ravel(), gy.ravel()]
    for around in (0.75, 0.45):
        t = time.time(); c0, n0 = old._costs(X, Y, parent, places, old.Rule(), around); t0 = time.time() - t; t = time.time(); c1, n1 = new._costs(X, Y, parent, places, new.Rule(), around); t1 = time.time() - t
        d = c0 - c1; r = np.hypot(*places.T)
        print(eye, around, "nodes", n, "places", len(places), "differ by more than 1 um:", int((np.abs(d) > 1e-3).sum()), "outside .2 mm:", int(((np.abs(d) > 1e-3) & (r > .2)).sum()), "largest", d.max().round(4), d.min().round(6), "at r", r[np.argmax(d)].round(3), "reach differs", int((n0 != n1).sum()), "s", round(t0, 2), round(t1, 2))
