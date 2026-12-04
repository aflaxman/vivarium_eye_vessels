"""A4 (S9): E10's alternating places on the generator of 3.1, with the draining places held at
the pressures of a real venous tree instead of at one pressure.

C3 measured, on four eyes, the pressure of the venous tree (5.4: nominal flows, Poiseuille from
18 mmHg at the disc) at the roots of the draining ties: a root and its four nearest differ by
3.4 to 7.5 mmHg in the median (5.2 to 12.3 at the 90th percentile). Independent normal numbers
with SD 2.1 mmHg have a range over five of 4.9 mmHg in the mean: sigma 1.5 to 3.2 covers the four eyes.
Physical units: lumen 6.5 um, in vivo viscosity (growth's hemo.py, haematocrit 0.36), 121 pL/s
per feeding place (bed 1's share of a feeding cell in the macula), draining ties of 9.8 um
with lengths as measured in C3 (median 80 um, 90th percentile 190 um).
"""
import json
import numpy as np
from scipy.spatial import cKDTree
import speclib as sl
import hemo

HALF, INNER = 2.0, 1.2
out = {}
for trial in range(3):
    rng = np.random.default_rng(2020 + trial)
    n0 = (26.0 / sl.P["foam_length"]) ** 2
    mesh = sl.plexus_mesh(5000 + trial, 500, (-HALF, HALF, -HALF, HALF), lambda xy: np.full(len(xy), n0), lambda xy: np.zeros(len(xy)),
                          lambda xy: np.ones(len(xy)), lambda xy: np.zeros(len(xy), np.int64))
    V, R = mesh["vertex"], mesh["edges"]
    used = np.unique(R); remap = np.full(len(V), -1); remap[used] = np.arange(len(used)); MV = V[used]; a, b = remap[R[:, 0]], remap[R[:, 1]]
    length = np.hypot(*(MV[a] - MV[b]).T) * 1.10
    mid = 0.5 * (MV[a] + MV[b]); inner = (np.abs(mid) <= INNER).all(axis=1)
    g = np.arange(-HALF + 0.125, HALF, 0.25); X, Y = np.meshgrid(g, g); I, J = np.meshgrid(np.arange(len(g)), np.arange(len(g)))
    P = np.column_stack([X.ravel(), Y.ravel()]) + rng.uniform(-0.2, 0.2, (X.size, 2)) * 0.25
    par = ((I + J) % 2).ravel()
    tree = cKDTree(MV)
    feed = np.unique(tree.query(P[par == 0])[1]); drain = np.setdiff1d(np.unique(tree.query(P[par == 1])[1]), feed)
    nm = len(MV)
    # a draining tie from each draining junction to a root on the venous tree
    tie_len = np.exp(rng.normal(np.log(0.080), 0.67, len(drain)))
    tie_len = np.clip(tie_len, 0.02, 0.30)
    root = nm + np.arange(len(drain))
    for sigma in (0.0, 1.0, 2.1, 3.2):
        for with_tie in (False, True):
            pv = rng.normal(0.0, sigma, len(drain)) * hemo.MMHG if sigma > 0 else np.zeros(len(drain))
            if with_tie:
                ea, eb = np.r_[a, drain], np.r_[b, root]
                rad = np.r_[np.full(len(a), 0.00325), np.full(len(drain), 0.0049)]; ln = np.r_[length, tie_len]
                n_all = nm + len(drain); fixed = np.zeros(n_all, bool); fixed[root] = True; value = np.zeros(n_all); value[root] = pv
            else:
                ea, eb, rad, ln, n_all = a, b, np.full(len(a), 0.00325), length, nm
                fixed = np.zeros(n_all, bool); fixed[drain] = True; value = np.zeros(n_all); value[drain] = pv
            cond = hemo.conductance(rad, ln, 0.36)
            source = np.zeros(n_all); source[feed] = 121e-6
            p, solved = hemo.solve(n_all, ea, eb, cond, source, fixed, value)
            q = cond * (p[ea] - p[eb])
            cap = np.arange(len(a))
            v = np.abs(q[cap][inner]) / (np.pi * 0.00325**2); L = length[inner]; m = float(np.average(v, weights=L))
            # blood that each draining place takes from the bed (positive) or gives to it (negative)
            if with_tie:
                taken = q[len(a):]                    # from the bed junction to the root
            else:
                taken = np.zeros(len(drain))
                for k, d in enumerate(drain):
                    taken[k] = q[cap][b == d].sum() - q[cap][a == d].sum()
            central = (np.abs(MV[drain]) <= INNER).all(axis=1)
            gives = taken[central] < 0
            key = f"sigma {sigma} mmHg, {'with draining ties of 9.8 um' if with_tie else 'places held directly'}"
            out.setdefault(key, []).append(dict(
                cv_per_vessel=float(v.std() / v.mean()), below_tenth=float(L[v < 0.1 * m].sum() / L.sum()), flow_pl_s=float(np.average(np.abs(q[cap][inner]), weights=L) * 1e6),
                feeding_pressure_above_mean_drain_mmHg=float((p[feed].mean() - pv.mean()) / hemo.MMHG),
                draining_places_that_give_blood=float(gives.mean()), blood_from_veins_over_inflow=float(-taken[central][gives].sum() / (121e-6 * (np.abs(MV[feed]) <= INNER).all(axis=1).sum()))))
summary = {k: {kk: [round(float(np.mean([r[kk] for r in v])), 3), round(float(np.std([r[kk] for r in v])), 3)] for kk in v[0]} for k, v in out.items()}
json.dump(dict(runs=out, mean_and_sd_of_three=summary), open("a4_venous_pressure.json", "w"), indent=1)
for k, v in summary.items():
    print(f"{k:55s}", {kk: vv[0] for kk, vv in v.items()})
