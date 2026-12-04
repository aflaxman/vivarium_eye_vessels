"""F1 (S7, S2): what the generator of 3.1 delivers for a uniform target, from thin to dense.

Target length L (with no excess, no noise): n = (L / 1.945)^2 cells per mm2; made length per
area in the central 2 x 2 mm of a 3 x 3 mm box, straight edges; blind ends removed; share of
lattice places (pitch 0.25) farther than 0.12 mm from any capillary; share of junctions with
three vessels; with and without the limit of 0.5 mm on a sound triangle.
"""
import json
import numpy as np
from scipy.spatial import cKDTree
import speclib as sl

def measure(L, seed, radius_most=0.5, passes=2):
    n0 = (L / sl.P["foam_length"]) ** 2
    mesh = sl.plexus_mesh(seed, 700, (-1.5, 1.5, -1.5, 1.5), lambda xy: np.full(len(xy), n0), lambda xy: np.zeros(len(xy)), lambda xy: np.ones(len(xy)),
                          lambda xy: np.zeros(len(xy), np.int64), radius_most=radius_most, passes=passes)
    v, e = mesh["vertex"], mesh["edges"]
    alive = np.ones(len(e), bool)
    while True:
        deg = np.bincount(e[alive].ravel(), minlength=len(v))
        bad = alive & ((deg[e[:, 0]] == 1) | (deg[e[:, 1]] == 1))
        if not bad.any(): break
        alive &= ~bad
    length = np.hypot(*(v[e[:, 0]] - v[e[:, 1]]).T); mid = 0.5 * (v[e[:, 0]] + v[e[:, 1]])
    core = (np.abs(mid) < 1.0).all(axis=1)
    centres = mesh["centres"]; cc = (np.abs(centres) < 1.0).all(axis=1)
    deg = np.bincount(e[alive].ravel(), minlength=len(v)); vin = (np.abs(v) < 1.0).all(axis=1) & (deg > 0)
    g = np.arange(-0.875, 1.0, 0.25); gx, gy = np.meshgrid(g, g); q = np.column_stack([gx.ravel(), gy.ravel()])
    q = np.vstack([q + np.array([dx, dy]) for dx in (0.0, 0.06, 0.12) for dy in (0.0, 0.06, 0.12)])
    a, b = v[e[alive, 0]], v[e[alive, 1]]
    best = np.full(len(q), np.inf)
    k = min(24, len(a))
    if k:
        tree = cKDTree(0.5 * (a + b)); _, cand = tree.query(q, k=k)
        cand = cand.reshape(len(q), -1)
    for c in range(k):
        s0, s1 = a[cand[:, c]], b[cand[:, c]]; d = s1 - s0
        t = np.clip(((q - s0) * d).sum(1) / np.maximum((d * d).sum(1), 1e-18), 0, 1)
        best = np.minimum(best, np.hypot(*(q - s0 - d * t[:, None]).T))
    return dict(cells_per_mm2=float(cc.sum() / 4.0), made_before=float(length[core].sum() / 4.0), made=float(length[core & alive].sum() / 4.0),
                blind_share=float(length[core & ~alive].sum() / max(length[core].sum(), 1e-9)), three_way=float((deg[vin] == 3).mean()) if vin.any() else 0.0,
                two_way=float((deg[vin] == 2).mean()) if vin.any() else 0.0,
                places_beyond_0_12=float((best > 0.12).mean()), places_beyond_0_06=float((best > 0.06).mean()))
out = {}
for L in (2.0, 3.7, 5.0, 7.0, 9.0, 11.0, 14.0, 20.0, 26.0, 30.0, 34.0, 38.0, 44.0, 52.0, 60.0):
    runs = [measure(L, 6000 + s) for s in range(2)]
    row = {k: float(np.mean([r[k] for r in runs])) for k in runs[0]}
    row["made_over_target"] = row["made"] / L
    if L <= 14:
        nolim = [measure(L, 6000 + s, radius_most=None) for s in range(2)]
        row["made_without_the_0_5_mm_limit"] = float(np.mean([r["made"] for r in nolim]))
    out[L] = row
    print(f"target {L:5.1f}: cells {row['cells_per_mm2']:7.1f} (asked {(L/1.945)**2:7.1f}) made {row['made']:5.2f} = {row['made_over_target']:.3f} of target | blind ends {100*row['blind_share']:.1f} % | 3-way {100*row['three_way']:.0f} % 2-way {100*row['two_way']:.0f} % | places > 0.12 mm from a capillary {100*row['places_beyond_0_12']:.1f} % (> 0.06: {100*row['places_beyond_0_06']:.0f} %)" + (f" | without limit: {row['made_without_the_0_5_mm_limit']:.2f}" if 'made_without_the_0_5_mm_limit' in row else ""))
json.dump(out, open("f1_saturation.json", "w"), indent=1)
