"""X3 (fault 20): evenness of flow against the jitter of the lattice of places.

The attacker's A3 setting (generator of 3.1 at 26 mm/mm2 on 4 x 4 mm, one lumen, equal inflow
per feeding place, pressure 0 at draining places, places snapped to the nearest junction,
central 2.4 mm), places displaced uniformly in a disc of `jitter` pitches (the rule of 5.1),
five trials each. Beside it the strength of the first peak of the lattice in the pattern of
the places (1 for a perfect lattice), measured, not computed.
"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "attack_work"))
import a3_e10_on_generator as a3   # runs A3 once on import (its own output goes to this folder); its functions are reused
import speclib as sl

HALF = a3.HALF
def places(rng, pitch, jitter):
    g = np.arange(-HALF + pitch / 2, HALF, pitch)
    X, Y = np.meshgrid(g, g); I, J = np.meshgrid(np.arange(len(g)), np.arange(len(g)))
    rad = jitter * pitch * np.sqrt(rng.random(X.size)); ang = 2 * np.pi * rng.random(X.size)
    P = np.column_stack([X.ravel() + rad * np.cos(ang), Y.ravel() + rad * np.sin(ang)])
    par = ((I + J) % 2).ravel()
    return P[par == 0], P[par == 1]

def peak(P, pitch, alternate):
    """Structure factor at the first reciprocal vector of the lattice of these points, over the number of points: 1 for a perfect lattice."""
    k = 2 * np.pi / pitch * (np.array([0.5, 0.5]) if alternate else np.array([1.0, 0.0]))
    return float(np.abs(np.exp(1j * (P @ k)).sum()) ** 2 / len(P) ** 2)

out = {}
for pitch in (0.25,):
    for jitter in (0.0, 0.2, 0.3, 0.35, 0.45, 0.6):
        runs = []
        for trial in range(5):
            rng = np.random.default_rng(2020 + trial)
            V, R = a3.generator(5000 + trial, 26.0, True)
            MV, a, b, length, inner = a3.prepare(V, R)
            tree = cKDTree(MV)
            A, Vn = places(rng, pitch, jitter)
            snap = lambda P: np.unique(tree.query(P)[1])
            fa = snap(A); fv = np.setdiff1d(snap(Vn), fa)
            r = a3.solve(MV, a, b, length, inner, fa, fv)
            r["peak_feeding"] = peak(A, pitch, True); r["peak_all"] = peak(np.vstack([A, Vn]), pitch, False)
            nn = cKDTree(A).query(Vn)[0]
            r["nearest_feeding_to_draining_um_p5"] = float(1e3 * np.percentile(nn, 5))
            runs.append(r)
        out[jitter] = {k: [float(np.mean([r[k] for r in runs])), float(np.std([r[k] for r in runs]))] for k in runs[0]}
        o = out[jitter]
        print(f"jitter {jitter:.2f}: SD/mean {o['cv_per_vessel'][0]:.3f} +- {o['cv_per_vessel'][1]:.3f} | below a tenth {100*o['below_tenth'][0]:.1f} % a quarter {100*o['below_quarter'][0]:.1f} % | first peak: feeding cells {o['peak_feeding'][0]:.2f}, all cells {o['peak_all'][0]:.2f} | nearest feeding to a draining place, 5th percentile {o['nearest_feeding_to_draining_um_p5'][0]:.0f} um")
json.dump(out, open("x3_jitter.json", "w"), indent=1)
