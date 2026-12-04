"""Self-test of jm_bed.py on a network drawn by hand whose answers are known: two capillaries traced along the fibre axis,
0.40 mm long each, 30 um apart, three rungs square to them, one link, in a flat layer of 30 um."""
import json, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd
import jm_bed as B

disc = np.array([4.4, 0.5])
def trace(x, y, n):
    pts = [(x, y)]
    for _ in range(n):
        ux, uy = B.fibre_axis(np.array([x]), np.array([y]), disc)
        x, y = x + 0.01 * ux[0], y + 0.01 * uy[0]
        pts.append((x, y))
    return np.array(pts)
c1 = trace(2.25, 0.0, 40)
ux, uy = B.fibre_axis(c1[:1, 0], c1[:1, 1], disc)
c2 = trace(2.25 - 0.03 * uy[0], 0.0 + 0.03 * ux[0], 40)
xs, ys, zs, a, b, bed, role, kind = [], [], [], [], [], [], [], []
def add_chain(pts, z, bed_, role_):
    first = len(xs)
    for p in pts:
        xs.append(p[0]); ys.append(p[1]); zs.append(z)
    for i in range(len(pts) - 1):
        a.append(first + i); b.append(first + i + 1); bed.append(bed_); role.append(role_); kind.append(3)
    return first
f1 = add_chain(c1, 0.015, 0, 9)
f2 = add_chain(c2, 0.015, 0, 9)
for k in (5, 20, 35):  # rungs of three pieces between point k of the two capillaries
    p, q = c1[k], c2[k]
    mids = [p + (q - p) * t for t in (1 / 3, 2 / 3)]
    m = len(xs)
    for mid in mids:
        xs.append(mid[0]); ys.append(mid[1]); zs.append(0.015)
    for u, v in ((f1 + k, m), (m, m + 1), (m + 1, f2 + k)):
        a.append(u); b.append(v); bed.append(0); role.append(9); kind.append(3)
# one link from the end of capillary 1 down to a node 40 um below, 30 um aside
m = len(xs)
xs.append(c1[-1, 0] + 0.03); ys.append(c1[-1, 1]); zs.append(0.055)
a.append(f1 + 40); b.append(m); bed.append(4); role.append(11); kind.append(3)
nodes = pd.DataFrame(dict(x=xs, y=ys, depth=zs, pressure=np.nan))
seg = pd.DataFrame(dict(a=a, b=b, radius=0.00325, kind=kind, bed=bed, flow=np.nan, speed=np.nan, role=role))
tmp = Path(tempfile.mkdtemp())
prefix = str(tmp / "hand")
nodes.to_parquet(prefix + "_nodes.parquet"); seg.to_parquet(prefix + "_segments.parquet")
Path(prefix + ".json").write_text(json.dumps(dict(field=dict(centre=[2.0, 0.0], side=1.0, margin=0.4), anat=dict(disc=disc.tolist()))))
g = np.arange(1.0, 3.0, 0.02)
np.savez(prefix + "_layers.npz", x=g, y=g - 2.0, z_nfl_gcl=np.full((len(g), len(g)), 0.030))
r = B.measure(prefix, (2.0, 0.0))
c, w, d = r["courses"], r["where the bed meets other vessels"], r["depth"]
checks = [
    ("length per area of the bed", r["length per area (mm/mm2)"]["bed"]["field proper"], 0.4 + 0.4 + float(sum(np.hypot(*(c1[k] - c2[k])) for k in (5, 20, 35)))),
    ("capillaries", c["capillaries: length between ends (um)"]["n"], 2),
    ("capillary length um", c["capillaries: length between ends (um)"]["mean"], 400.0),
    ("joins", c["joins: number"], 3),
    ("join length um", c["joins: length (um)"]["mean"], 1e3 * float(np.mean([np.hypot(*(c1[k] - c2[k])) for k in (5, 20, 35)]))),
    ("angle of capillaries", c["capillaries: angle to the fibre axis, mean weighted by length (degrees)"], 0.0),
    ("angle of joins", c["joins: angle to the fibre axis, mean weighted by length (degrees)"], 90.0),
    ("length over chord", c["capillaries: length over chord, mean over capillaries with two ends"], 1.0),
    ("joins per mm", c["joins per mm of capillary"], 3 / 0.8),
    ("links", w["links (role 11) by their point on the bed: number"], 1),
    ("link length um", w["link: length in space, mean (um)"], 50.0),
    ("capillaries without a link", w["capillaries without a link: share by number"], 0.5),
    ("below the border", d["share of length with the centre below the border to the ganglion cell layer"], 0.0),
    ("nearer than 4 um", d["share of length nearer than 4 um above the border (0.3 um allowed for the grid of the layer file)"], 0.0),
    ("step of depth", d["largest step of depth over two pieces in a row (um)"], 0.0),
    ("link length per area", r["length per area (mm/mm2)"]["links"]["field proper"], 0.03),
]
bad = 0
for name, got, want in checks:
    ok = abs(float(got) - float(want)) <= 0.02 * max(abs(want), 1.0) + (1.5 if "angle" in name else 0.0)
    bad += not ok
    print(("ok  " if ok else "FAIL"), name, got, "expected", want)
print("self-test of jm_bed.py:", "passed" if bad == 0 else f"{bad} FAILED")
sys.exit(1 if bad else 0)
