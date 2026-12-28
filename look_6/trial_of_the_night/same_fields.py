"""same_fields.py TREE SEED ... : are the fields of 3 mm at the fovea that were measured and shown to readers what TREE builds now? The stored networks of the frozen candidate against new ones, piece by piece."""
import glob, os, pickle, sys, time
TREE, SEEDS = sys.argv[1], [int(s) for s in sys.argv[2:]]
sys.path.insert(0, TREE + "/src")
import numpy as np
from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus, wiring


def pieces(nodes, seg):
    x, y, z = (nodes[c].to_numpy() for c in ("x", "y", "depth"))
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    r = seg["radius"].to_numpy() if "radius" in seg else np.zeros(len(seg))
    lo = np.column_stack([x[a], y[a], z[a], x[b], y[b], z[b]])
    hi = np.column_stack([x[b], y[b], z[b], x[a], y[a], z[a]])
    swap = (lo[:, 0] > hi[:, 0]) | ((lo[:, 0] == hi[:, 0]) & (lo[:, 1] > hi[:, 1]))
    p = np.where(swap[:, None], hi, lo)
    return np.column_stack([p, r])


def compare(old, new, what):
    p, q = pieces(*old), pieces(*new)
    P, Q = set(map(bytes, np.ascontiguousarray(p))), set(map(bytes, np.ascontiguousarray(q)))
    print(f"  {what}: {len(p)} and {len(q)} pieces, {len(P - Q)} and {len(Q - P)} alone", flush=True)


for seed in SEEDS:
    t = time.time()
    state = plexus.run(seed)
    table = network.vessel_network(state, seed)
    layers = capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS)
    plan = wiring.eye_plan(state, table, {"side_trees": 1}, layers)
    g = np.linspace(-1.5, 1.5, 61)
    x, y = np.meshgrid(g, g)
    asked = layers.bed_length(1, x.ravel(), y.ravel())
    r = np.hypot(x, y).ravel()
    print(f"eye {seed}: asked by the layer model at .8 mm and more from the fovea {asked[r > 0.8].min():.1f} to {asked[r > 0.8].max():.1f} mm per mm2 ({time.time() - t:.0f} s)", flush=True)
    stored = []
    stem = f"/dev/shm/larger_f/camera/nets/{seed}_f3"
    if os.path.exists(stem + "_nodes.parquet"):
        got = interchange.load(stem)
        stored.append(("measured", got[0], got[1], got[2]))
    for f in (f"/dev/shm/look2/cl/s17/F3_{seed}.pkl", f"/dev/shm/look2/f3n/pk_{seed}.pkl"):
        if os.path.exists(f):
            n = pickle.load(open(f, "rb"))
            stored.append((os.path.basename(f), n[0], n[1], n[2]))
    done = {}
    for what, nodes, seg, meta in stored:
        c = tuple(float(v) for v in meta["field"]["centre"])
        side = float(meta["field"]["side"]) if "side" in meta["field"] else 3.0
        if (c, side) not in done:
            done[c, side] = capillaries.network(state, table, c, side, {"side_trees": 1}, plan=plan)
        n = done[c, side]
        compare((nodes, seg), (n[0], n[1]), f"{what} at ({c[0]:.3f}, {c[1]:.3f}), {side:g} mm")
print("END")
