"""X3b: how much of the lattice is left in the places as they are drawn: first peak of the
lattice in the pattern of the feeding places of bed 1 at three stages: the jittered lattice
points; after the move out of sleeves and bands; after the place is put on a junction."""
import sys
import numpy as np
from scipy.spatial import cKDTree
import rig2
from rig2 import OPT, sl
from tissue import hash01
for seed in (4242, 3011, 3001, 3004):
    eye = sl.Eye(seed)
    box = (-2.2, 2.2, -2.2, 2.2)
    ves = eye.vessel_samples((-3.2, 3.2, -3.2, 3.2))
    rig2.install_ring(eye, ves)
    n_fn, axis, stretch, kind, edge_distance, target = rig2.bed_fields(eye, 1, ves)
    mesh = sl.plexus_mesh(seed, sl.S_CELL + 10, box, n_fn, axis, stretch, kind, rig2.ring_centres_arc(eye))
    v, e = mesh["vertex"], mesh["edges"]; alive = rig2.prune(v, e); e = e[alive]
    deg = np.bincount(e.ravel(), minlength=len(v)); three = np.flatnonzero(deg == 3)
    angle = 0.5 * np.pi * float(hash01(seed, 900, np.int64(17)))
    out = []
    for jitter in (0.2, 0.3):
        q, ci, cj = rig2.lattice(seed, 0.25, jitter, (-1.9, 1.9, -1.9, 1.9))
        feeding = (ci + cj) % 2 == 0
        q2, ok, moved = rig2.move_to_kind0(seed, q, ci, cj, kind, target, OPT["place_least"])
        d, j = cKDTree(v[three]).query(q2)
        final = v[three][j]
        k = 2 * np.pi / 0.25 * np.array([0.5 * np.cos(angle) - 0.5 * np.sin(angle), 0.5 * np.sin(angle) + 0.5 * np.cos(angle)])
        peak = lambda P: float(np.abs(np.exp(1j * (P @ k)).sum()) ** 2 / len(P) ** 2)
        m = feeding & ok
        out.append(f"jitter {jitter}: lattice points {peak(q[m]):.2f}, moved out of sleeves {peak(q2[m]):.2f}, on junctions {peak(final[m]):.2f} (moved {100 * (moved[m] > 0).mean():.0f} %, to the junction {1e3 * np.median(d[m]):.0f} um)")
    print(seed, " | ".join(out))
