"""flow_net.py IN_PATTERN OUT EYES NAME=P,LO,HI,M,ITER[,BEDS] ... : finished networks whose fine vessels of the deeper beds (capillaries, crowns, capillaries between beds) get lumens by the blood that runs through them (a trial of
looks, never a network of the package). The kept segments are held at 35 (arteries) and 18 mmHg (veins); Poiseuille with the haematocrit .35; the lumen of a piece = M um x (flow / the median flow over the length of the deep bed) ^ P,
held in [LO, HI] um; solved again with the new lumens ITER times. BEDS: 23 (default) or 3. JOBS processes."""
import os, pickle, sys
S = "SCRATCH"; sys.path[:0] = [S + "/wt/src"]
import numpy as np
from multiprocessing import Pool


def flows(nd, sg, r):
    from vivarium_eye_vessels.retina import hemo
    x, y, d = (nd[k].to_numpy() for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); L = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (d[a] - d[b]) ** 2)
    role, kind = sg["role"].to_numpy(), sg["kind"].to_numpy(); g = hemo.conductance(r, L, .35) * 133.322; fixed = np.zeros(len(nd), bool); p = np.zeros(len(nd))
    for k, mm in ((1, 35.0), (2, 18.0)): z = (role == 0) & (kind == k); fixed[a[z]] = fixed[b[z]] = True; p[a[z]] = p[b[z]] = mm
    P, ok = hemo.solve(len(nd), a, b, g, np.zeros(len(nd)), fixed, p); q = np.abs(g * (P[a] - P[b])); q[~np.isfinite(q)] = 0.0; return q, L, P


def one(job):
    e, pattern, out, versions = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); role, bed = sg["role"].to_numpy(), sg["bed"].to_numpy(); r0 = sg["radius"].to_numpy().copy(); text = []
    for name, v in versions:
        P, lo, hi, m, n = v[:5]; beds = [int(c) for c in str(int(v[5]))] if len(v) > 5 else [2, 3]; fine = ((role == 7) & np.isin(bed, beds)) | ((role == 3) & (bed == 3)) | (role == 11) | ((role == 9) & np.isin(bed, beds)); deep = (role == 7) & (bed == 3); r = r0.copy()
        for _ in range(int(n)):
            q, L, pr = flows(nd, sg, r); o = np.argsort(q[deep]); c = np.cumsum(L[deep][o]); med = q[deep][o][np.searchsorted(c, c[-1] / 2)]; r[fine] = np.clip(m * (np.maximum(q[fine], 1e-30) / med) ** P, lo, hi) / 2000.0
        s2 = sg.copy(); s2["radius"] = r; os.makedirs(f"{out}/{name}", exist_ok=True); pickle.dump((nd, s2, meta, grid), open(f"{out}/{name}/pk_{e}.pkl", "wb"), protocol=5); o = np.argsort(r[deep]); c = np.cumsum(L[deep][o]) / L[deep].sum()
        text.append(f"{e} {name}: lumens of the deep bed (5 25 50 75 95 % of the length) " + " ".join(f"{2000 * r[deep][o][np.searchsorted(c, u)]:.1f}" for u in (.05, .25, .5, .75, .95)))
    return "\n".join(text)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; versions = [(a.split("=")[0], [float(t) for t in a.split("=")[1].split(",")]) for a in sys.argv[4:]]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for t in pool.imap(one, [(int(e), pattern, out, versions) for e in eyes.split(",")]): print(t, flush=True)
