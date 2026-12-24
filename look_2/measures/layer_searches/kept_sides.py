"""The drawn vessels of an eye at the border of the 3 mm field and in rings about the fovea, by the lean of the rule that keeps them.
python kept_sides.py LEAN[:TURNED[:KEEP]] ..."""
import importlib, os, pickle, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, os.environ.get("LOOK2_SRC", "/dev/shm/look2/src_b"))
import numpy as np
from vivarium_eye_vessels.retina import bed_params, wiring
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look")
wiring.MEND_TURN, wiring.LEAVES_MOST_DEG, wiring.STEP_UM_PER_MM = 1, 125.0, 12.0
eyes = {}
for p in [*sorted((C / "look3_my" / "eyes").glob("eye_*.pkl")), C / "slice_b_kit" / "reference" / "eye_6001.pkl"]:
    d = pickle.loads(p.read_bytes()); eyes[p.stem[4:]] = (d["state"], d["nodes"])


def crossed(d, h, least):
    x, y, r, q = d["x"].to_numpy(), d["y"].to_numpy(), 2000 * d["radius"].to_numpy(), d["parent"].to_numpy(); at = np.flatnonzero(q >= 0); a = q[at]; w = r[at] >= least; out = []
    for u, v, s in ((y, x, h), (y, x, -h), (x, y, h), (x, y, -h)):
        c = (u[at] - s) * (u[a] - s) < 0; t = (s - u[a][c]) / (u[at][c] - u[a][c]); z = v[a][c] + t * (v[at][c] - v[a][c]); out.append(int(np.sum((np.abs(z) <= h) & w[c])))
    return out


def rings(d, least, edges=(0.5, 0.8, 1.1, 1.4)):
    x, y, r, q = d["x"].to_numpy(), d["y"].to_numpy(), 2000 * d["radius"].to_numpy(), d["parent"].to_numpy(); at = np.flatnonzero((q >= 0) & (r >= least)); a = q[at]
    m = np.hypot(0.5 * (x[at] + x[a]), 0.5 * (y[at] + y[a])); return np.histogram(m, edges, weights=np.hypot(x[at] - x[a], y[at] - y[a]))[0] / (np.pi * np.diff(np.square(edges)))


for g in sys.argv[1:]:
    v = [float(t) for t in g.split(":")]; wiring.KEEP_LEAN = v[0]; wiring.KEEP_LEAN_MM = 2.0; wiring.TURNED = v[1] if len(v) > 1 else 0.0; keep = v[2] if len(v) > 2 else 19.2
    s, t, z = [], [], []
    for e, (state, nodes) in eyes.items():
        plan = wiring.eye_plan(state, nodes, {"side_trees": 1, "side_tree_keep_um": keep}) if "plan" not in os.environ else None
        d = plan.table; s.append(crossed(d, 1.5, 17.0)); t.append(crossed(d, 1.5, 21.0)); z.append(rings(d, 17.0))
    s, t, z = map(np.array, (s, t, z)); a, b = s.mean(0), t.mean(0)
    print(f"lean {g:12s} over 17 um: sup {a[0]:.1f} inf {a[1]:.1f} nas {a[2]:.1f} tem {a[3]:.1f} up+down {a[:2].sum():.1f} sides {a[2:].sum():.1f} | over 21 um: up+down {b[:2].sum():.1f} sides {b[2:].sum():.1f} | mm/mm2 in rings {np.round(z.mean(0), 2)}")
