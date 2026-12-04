"""C1 (S2): does every place of the plan find a capillary of its bed within 0.12 mm (5.1, item 4)?

Beds 1 to 3 of the rig in a field away from the fovea; the places of 5.1 (beds 1 and 2: lattice
of 0.25 mm; bed 3: feeding lattice of 0.20 mm, every cell), each existing where its bed exists
(kind 0 or 2; g_b is 1 out here). Usage: c1_places_far.py SEED CX CY SIDE
"""
import json, sys, time
import numpy as np
from scipy.spatial import cKDTree
import speclib as sl
from speclib import P
from tissue import hash01

seed, cx, cy, side = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
t0 = time.time()
eye = sl.Eye(seed)
if sys.argv[2] == "disc":
    pass
reach = side / 2 + 0.4          # field and margin
built = reach + 0.6
box = (cx - built, cx + built, cy - built, cy + built)
ves = eye.vessel_samples((box[0] - 1.0, box[1] + 1.0, box[2] - 1.0, box[3] + 1.0))
out = dict(seed=seed, centre=[cx, cy], side=side, disc=[float(eye.disc[0]), float(eye.disc[1])], disc_radius=eye.disc_radius)

def lattice_places(pitch, stream, alternate):
    angle = 0.5 * np.pi * float(hash01(seed, 900, np.int64(17)))
    span = int(np.ceil((np.hypot(cx, cy) + 2 * built) / pitch)) + 2
    i, j = np.meshgrid(np.arange(-span, span), np.arange(-span, span)); i, j = i.ravel(), j.ravel()
    rad = 0.2 * pitch * np.sqrt(hash01(seed, stream, i, j, np.int64(1))); ang = 2 * np.pi * hash01(seed, stream, i, j, np.int64(2))
    ax, ay = pitch * (i + 0.5), pitch * (j + 0.5)
    q = np.column_stack([ax * np.cos(angle) - ay * np.sin(angle) + rad * np.cos(ang), ax * np.sin(angle) + ay * np.cos(angle) + rad * np.sin(ang)])
    m = (np.abs(q[:, 0] - cx) < reach) & (np.abs(q[:, 1] - cy) < reach)
    return q[m], ((i + j) % 2 == 0)[m] if alternate else np.ones(int(m.sum()), bool)

def to_segments(points, a, b, k=16):
    mid = 0.5 * (a + b); tree = cKDTree(mid)
    k = min(k, len(mid))
    _, cand = tree.query(points, k=k)
    best = np.full(len(points), np.inf)
    for c in range(k):
        s0, s1 = a[cand[:, c]], b[cand[:, c]]
        d = s1 - s0; t = np.clip(((points - s0) * d).sum(1) / np.maximum((d * d).sum(1), 1e-18), 0.0, 1.0)
        best = np.minimum(best, np.hypot(*(points - s0 - d * t[:, None]).T))
    return best

for bed in (1, 2, 3):
    n_fn, axis, stretch, kind, edge_distance = sl.bed_fields(eye, bed, ves if bed == 1 else None)
    mesh = sl.plexus_mesh(seed, sl.S_CELL + 10 * bed, box, n_fn, axis, stretch, kind, None)
    v, e = mesh["vertex"], mesh["edges"]
    alive = np.ones(len(e), bool)
    while True:
        deg = np.bincount(e[alive].ravel(), minlength=len(v))
        bad = alive & ((deg[e[:, 0]] == 1) | (deg[e[:, 1]] == 1))
        if not bad.any(): break
        alive &= ~bad
    length = np.hypot(*(v[e[:, 0]] - v[e[:, 1]]).T)
    mid = 0.5 * (v[e[:, 0]] + v[e[:, 1]])
    infield = (np.abs(mid[:, 0] - cx) < side / 2) & (np.abs(mid[:, 1] - cy) < side / 2)
    g = np.linspace(-side / 2, side / 2, 240); gx, gy = np.meshgrid(cx + g, cy + g)
    target = eye.bed_length(bed, gx.ravel(), gy.ravel())
    q, feeding = lattice_places(0.25 if bed < 3 else 0.20, 901 if bed < 3 else 903, bed < 3)
    k = kind(q)
    exists = np.isin(k, (0, 2)) & (eye.fill_in(bed, q[:, 0], q[:, 1]) >= 0.5)
    row = dict(target_mm_per_mm2_mean_min_max=[float(target.mean()), float(target.min()), float(target.max())],
               made_mm_per_mm2_before_blind_ends=float(length[infield].sum() / side**2), made_after_blind_ends=float(length[infield & alive].sum() / side**2),
               blind_removed_share=float(length[infield & ~alive].sum() / max(length[infield].sum(), 1e-9)),
               lattice_cells=int(len(q)), places_exist=int(exists.sum()), of_them_kind_2=int((exists & (k == 2)).sum()))
    if exists.any() and alive.sum() > 0:
        d = to_segments(q[exists], v[e[alive, 0]], v[e[alive, 1]])
        loc = eye.formula_length(bed, q[exists][:, 0], q[exists][:, 1])
        row.update(no_capillary_within_0_12=int((d > 0.12).sum()), share=float((d > 0.12).mean()),
                   distance_um_median_p95_max=[float(1e3 * np.median(d)), float(1e3 * np.percentile(d, 95)), float(1e3 * d.max())],
                   missed_by_kind={int(kk): int(((d > 0.12) & (k[exists] == kk)).sum()) for kk in (0, 2)},
                   missed_target_length_there=[round(float(x), 1) for x in np.sort(loc[d > 0.12])[:40]])
    out[f"bed{bed}"] = row
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(f"c1_{seed}_{cx}_{cy}_{side}.json", "w"), indent=1)
print(json.dumps(out, indent=1))
