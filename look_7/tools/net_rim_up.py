"""net_rim_up.py IN_PATTERN OUT EYES E_NEW [E_OLD=0.5 MM=0.5 RING=1.0] : finished networks whose fine SUPERFICIAL lines (bed 1, role 7) are wider at the rim of the avascular zone by E_NEW instead of E_OLD (line_edge_lumen, a bell of MM), and whose terminal ring (role 8) has RING times its lumen. The rim: by direction, the innermost pieces of bed 1 (net_vessels2.rim_of). A trial on pickles."""
import os, pickle, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool


def rim_of(x, y, n=72):
    r, t = np.hypot(x, y), np.arctan2(y, x); near = r < 1.2; k = ((t + np.pi) / (2 * np.pi) * n).astype(int) % n; edge = np.array([np.quantile(r[near & ((k - j) % n <= 1)], .02) if (near & ((k - j) % n <= 1)).sum() > 10 else np.nan for j in range(n)]); edge = np.where(np.isfinite(edge), edge, np.nanmedian(edge))
    for _ in range(3): edge = (np.roll(edge, 1) + 2 * edge + np.roll(edge, -1)) / 4
    return r - np.interp((t + np.pi) / (2 * np.pi) * n, np.arange(-1, n + 1) + 0.5, np.r_[edge[-1], edge, edge[0]])


def one(job):
    e, pattern, out, new, old, mm, ring = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); bed, role, A, B = (sg[c].to_numpy() for c in ("bed", "role", "a", "b")); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); mx, my = (x[A] + x[B]) / 2, (y[A] + y[B]) / 2
    up = (bed == 1) & np.isin(role, (7, 8)); far = np.maximum(rim_of(mx[up], my[up]), 0); w = np.exp(-((far / mm) ** 2)); f = (1 + new * w) / (1 + old * w); r = sg["radius"].to_numpy(float).copy(); q = role[up] == 8; f = np.where(q, ring, f); r[up] *= f
    sg = sg.copy(); sg["radius"] = r.astype(sg["radius"].dtype); pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl", "wb")); print(e, "fine superficial", int(up.sum()), "ring", int(q.sum()), "median lumen at the rim, um", round(2000 * float(np.median(r[up][(far < .1) & ~q])), 2), "outer", round(2000 * float(np.median(r[up][far > .8])), 2), flush=True)


if __name__ == "__main__":
    pattern, out, eyes, new = sys.argv[1:5]; old, mm, ring = (float(v) for v in (sys.argv[5:] + ["0.5", "0.5", "1.0"][len(sys.argv) - 5:])); os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, float(new), old, mm, ring) for e in eyes.split(",")], chunksize=1)
