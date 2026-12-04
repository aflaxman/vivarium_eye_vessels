"""What the mesh maker of the units prototype is given on two code paths of numpy: the points of
each bed and their marks (the arguments of beds.forest), and what it gives back."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "units" / "proto"))
out = HERE / "units" / "logs" / "sin"
if sys.argv[1] != "compare":
    import assemble as A
    import field
    import tissue as T

    store = {}
    original = field.forest
    calls = []

    def forest(xy, marks, spacing, drains, sources, limit, forbidden, noise_sd, extra, *args, **kwargs):
        res = original(xy, marks, spacing, drains, sources, limit, forbidden, noise_sd, extra, *args, **kwargs)
        k = len(calls)
        calls.append(k)
        store[f"bed{k}_xy"], store[f"bed{k}_marks"] = np.array(xy), np.array(marks)
        store[f"bed{k}_special"] = np.asarray(drains | sources | (limit < 0))
        store[f"bed{k}_links"] = np.column_stack([res["a"], res["b"]])
        return res

    field.forest = forest
    A.make(3011, (0.0, 0.0), 3.0, 0.6)
    np.savez(out / f"forest_{sys.argv[1]}.npz", **store)
else:
    import tissue as T

    a, b = np.load(out / "forest_avx512.npz"), np.load(out / "forest_avx2.npz")
    for k, bed in enumerate(("superficial", "intermediate", "deep")):
        xa, xb = a[f"bed{k}_xy"], b[f"bed{k}_xy"]
        ma, mb = a[f"bed{k}_marks"], b[f"bed{k}_marks"]
        sp = a[f"bed{k}_special"]
        same_shape = xa.shape == xb.shape
        print(f"{bed}: points {len(xa)} and {len(xb)}; special points {int(sp.sum())}")
        if not same_shape:
            continue
        dx = np.abs(xa - xb).max(axis=1)
        dm = np.abs(ma - mb)
        dm = np.minimum(dm, 1 - dm)
        print(f"   places that differ: {int((dx > 0).sum())} (special: {int(((dx > 0) & sp).sum())}), largest {dx.max():.2e} mm")
        print(f"   marks that differ: {int((dm > 0).sum())} (special: {int(((dm > 0) & sp).sum())}), largest {dm.max():.2e}")
        # the mark of an edge between a point whose mark differs and any other point
        changed = np.flatnonzero(dm > 0)
        if len(changed):
            other = np.arange(len(changed)) * 7 % len(ma)
            ea, eb = T.edge_mark(ma[changed], ma[other]), T.edge_mark(mb[changed], mb[other])
            de = np.abs(ea - eb)
            de = np.minimum(de, 1 - de)
            print(f"   marks of edges at those points: median change {np.median(de):.3f}, largest {de.max():.3f} (a mark is a number between 0 and 1)")
        la, lb = a[f"bed{k}_links"], b[f"bed{k}_links"]
        sa, sb = {tuple(sorted(r)) for r in la.tolist()}, {tuple(sorted(r)) for r in lb.tolist()}
        print(f"   links {len(sa)} and {len(sb)}; only in one: {len(sa - sb)} and {len(sb - sa)}")
