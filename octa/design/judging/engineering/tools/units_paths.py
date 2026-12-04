"""Where the units prototype parts ways on another code path of numpy: the outlines along which
its beds begin, the marks of their points and the marks of the edges between them."""
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "units" / "proto"))
import layers as L
import tissue as T
from beds import PARAMS, _hash01
from field import outline

out = HERE / "units" / "logs" / "sin"
if sys.argv[1] != "compare":
    with open(HERE / "eyes" / "eye3011_full.pkl", "rb") as handle:
        state, table = pickle.load(handle)
    eye = L.eye_traits(3011, state["anat"])
    store = {}
    for name, extra, spacing in (("ring", 0.0, PARAMS["ring_spacing"]), ("icp_edge", PARAMS["icp_from_um"], 0.040), ("dcp_edge", PARAMS["dcp_from_um"], 0.042)):
        pts = outline(eye, 3011, extra, spacing, PARAMS["ring_wobble"])
        marks = _hash01(pts[:, 0], pts[:, 1], 5.0)
        store[name] = pts
        store[name + "_marks"] = marks
        store[name + "_edge_marks"] = T.edge_mark(marks, np.roll(marks, -1))
    theta = np.linspace(0, 2 * np.pi, 721)[:-1]
    store["inner_thickness"] = L.inner_thickness(0.5 * np.cos(theta), 0.5 * np.sin(theta), eye)
    np.savez(out / f"units_{sys.argv[1]}.npz", **store)
else:
    a, b = np.load(out / "units_avx512.npz"), np.load(out / "units_avx2.npz")
    for k in a.files:
        d = np.abs(a[k] - b[k])
        if k.endswith("marks"):
            d = np.minimum(d, 1 - d)
        print(f"{k:20s} values {d.size:5d}  that differ {int((d > 0).sum()):5d}  largest difference {d.max():.3e}  median of those that differ {np.median(d[d > 0]) if (d > 0).any() else 0:.3e}")
