"""line_light.py IN_PATTERN OUT EYES NAME=WHAT ... : traced networks (retrace.py) whose lumens go by whole lines (whole_lines.py), the courses as they are.
 own        every line has the mean of its own
 swapped    every line has the mean of another line of about the same length (classes at 50, 100, 200, 300, 500 um), by lot
The same lumens again by rank (exp(normal), spread .30 about 8 um)."""
import os, pickle, sys
import numpy as np
from multiprocessing import Pool
from scipy.special import ndtri
sys.path[:0] = ["SCRATCH/tools_real"]
from whole_lines import paths_of, whole


def one(job):
    e, pattern, out, versions = job; net = pickle.load(open(pattern.replace("*", str(e)), "rb")); nd_, sg, meta, grid = net; P = paths_of(net); lab, _, _ = whole(P); L = np.array([p["step"].sum() for p in P]); n = lab.max() + 1; ll = np.bincount(lab, L, n); lz = np.bincount(lab, [float((p["z"] * p["step"]).sum()) for p in P], n) / np.maximum(ll, 1e-9); rng = np.random.default_rng([92, int(e)])
    for v in versions:
        name, what = v.split("="); z = lz.copy()
        if what == "swapped":
            cl = np.digitize(ll, (50, 100, 200, 300, 500))
            for c in range(6): k = np.flatnonzero(cl == c); z[k] = z[rng.permutation(k)]
        r = sg.radius.to_numpy(float).copy(); rows = np.concatenate([p["rows"] for p in P]); q = np.concatenate([np.full(len(p["rows"]), z[lab[i]]) for i, p in enumerate(P)]) + 1e-6 * rng.normal(size=len(rows)); r[rows] = 4e-3 * np.exp(0.30 * ndtri((np.argsort(np.argsort(q)) + 0.5) / len(q))); s2 = sg.copy(); s2["radius"] = r.astype(sg.radius.dtype)
        os.makedirs(f"{out}/{name}", exist_ok=True); f = f"{out}/{name}/pk_{e}.pkl"; pickle.dump((nd_, s2, meta, grid), open(f + ".tmp", "wb")); os.replace(f + ".tmp", f)
    print(e, n, "lines", flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(e, pattern, out, sys.argv[4:]) for e in eyes.split(",")], chunksize=1)
