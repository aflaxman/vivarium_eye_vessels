"""net_vessels2.py IN_PATTERN OUT EYES WAVE_UM LEAST L0_UM L1_UM RIM_LEAST RIM_UM [ROUNDS=600] : as net_vessels.py (the capillaries of the deep bed as vessels that run through their junctions, smoothed along themselves; one no longer than L0 keeps the share LEAST of its area, one of L1 all), and beside the dark middle every
capillary and crown of the deep bed keeps the share RIM_LEAST of its area, rising to all of it RIM_UM outside the rim (the rim: by direction about the middle of the field's dark middle, the innermost pieces). A trial on finished networks (pickles)."""
import os, pickle, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from net_smooth import smoothed
from net_vessels import vessels


def rim_of(x, y, n=72):
    """The distance outside the rim of the dark middle for places x, y (mm about the fovea, which is the origin): the rim by direction = the 2nd centile of the distances in a sector, smoothed round."""
    r, t = np.hypot(x, y), np.arctan2(y, x); near = r < 1.4; k = ((t + np.pi) / (2 * np.pi) * n).astype(int) % n; edge = np.array([np.quantile(r[near & ((k - j) % n <= 1)], .02) if (near & ((k - j) % n <= 1)).sum() > 20 else np.nan for j in range(n)]); edge = np.where(np.isfinite(edge), edge, np.nanmedian(edge))
    for _ in range(3): edge = (np.roll(edge, 1) + 2 * edge + np.roll(edge, -1)) / 4
    return r - np.interp((t + np.pi) / (2 * np.pi) * n, np.arange(-1, n + 1) + 0.5, np.r_[edge[-1], edge, edge[0]])


def one(job):
    e, pattern, out, wave, least, l0, l1, rim_least, rim_um, rounds = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); said = {}
    if wave > 0: nd, sg, said = smoothed(nd, sg, wave / 1000, rounds)
    bed, role, A, B = (sg[c].to_numpy() for c in ("bed", "role", "a", "b")); pick = np.flatnonzero((bed == 3) & (role == 7) & (A != B)); a, b = A[pick], B[pick]; x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); of, L, ends = vessels(x, y, a, b); L = 1000 * L; t = np.clip((L - l0) / max(l1 - l0, 1e-9), 0, 1); f = least + (1 - least) * t * t * (3 - 2 * t); sg = sg.copy()
    r = sg["radius"].to_numpy(float).copy(); r[pick] *= np.sqrt(f[of]); s = sg["strand"].to_numpy().copy(); s[pick] = s.max() + 1 + of; sg["strand"] = s
    if rim_least < 1:
        deep = np.flatnonzero((bed == 3) & np.isin(role, (3, 7))); mx, my = (x[A[deep]] + x[B[deep]]) / 2, (y[A[deep]] + y[B[deep]]) / 2; far = 1000 * rim_of(mx, my); u = np.clip(far / rim_um, 0, 1); g = rim_least + (1 - rim_least) * u * u * (3 - 2 * u); r[deep] *= np.sqrt(g)
    sg["radius"] = r.astype(sg["radius"].dtype); pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl", "wb")); w = 1000 * np.hypot(x[a] - x[b], y[a] - y[b])
    print(e, {k: round(v, 1) for k, v in said.items()}, "vessels", len(L), "mean share of area", round(float((f[of] * w).sum() / w.sum()), 2), flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; wave, least, l0, l1, rim_least, rim_um = map(float, sys.argv[4:10]); rounds = int(sys.argv[10]) if len(sys.argv) > 10 else 600; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, wave, least, l0, l1, rim_least, rim_um, rounds) for e in eyes.split(",")], chunksize=1)
