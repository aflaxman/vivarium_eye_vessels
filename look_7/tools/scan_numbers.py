"""scan_numbers.py RESPONSE.npz OUT.json [LAMBDA] : by how much do numbers of the camera have to differ from scan to scan, so that drawn pictures differ among themselves as saved scans do?
Every saved scan's distance from the mean scan is written as a sum of the answers of a picture to the numbers of respond.py (ridge regression in the principal axes of the saved scans, every group of statistics with the same weight);
printed: the spread of every number over the scans in steps, how much of the variance of the saved scans the numbers explain, how the numbers go together, and the mean offset of my base from the saved scans in steps."""
import glob, json, os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from multiprocessing import Pool
import texture, evenness
from texture_table import GROUPS
KEEP = "/dev/shm/d/fit/saved_stats.npz"; S = "SCRATCH"


def both(f): t = texture.one(f); return np.concatenate([t[1].mean(0), list(evenness.one(f).values())])


def saved():
    if not os.path.exists(KEEP):
        files = [f for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png")) if not any(k in f for k in texture.AGAIN)]
        with Pool(3, initializer=os.setsid) as pool: np.savez(KEEP, v=np.array(pool.map(both, files, chunksize=4)))
    return np.load(KEEP)["v"]


if __name__ == "__main__":
    z = np.load(sys.argv[1]); stats, names = z["stats"], z["names"]; R = saved(); lam = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    mu, sd = R.mean(0), R.std(0, ddof=1); ok = (sd > 1e-9) & np.isfinite(R).all(0) & np.isfinite(z["base"]).all(0) & np.isfinite(z["plus"]).all((0, 1)) & np.isfinite(z["minus"]).all((0, 1)); w = np.zeros(len(stats)); groups = {**{g: np.array([(not s.startswith("even ")) and f(s) for s in stats]) for g, f in GROUPS.items()}, "even": np.array([s.startswith("even ") for s in stats])}
    for g, k in groups.items(): k = k & ok; w[k] = np.maximum(w[k], 1 / np.sqrt(max(k.sum(), 1)))
    X = (R - mu) / np.where(ok, sd, 1) * w; J = ((z["plus"] - z["minus"]).mean(1) / 2) / np.where(ok, sd, 1) * w; off = (z["base"].mean(0) - mu) / np.where(ok, sd, 1) * w; X, J, off = X[:, ok], J[:, ok], off[ok]; ok0, w0 = ok, w
    U, s, Vt = np.linalg.svd(X, full_matrices=False); k = int((np.cumsum(s ** 2) / (s ** 2).sum() < .9).sum()) + 1; share = np.cumsum(s ** 2) / (s ** 2).sum(); print(f"saved scans {len(R)}, statistics {ok.sum()}, axes for 90 % of the variance {k}; first axes {np.round(share[:6], 2)}")
    noise = 0.15  # what one step has to move, as a share of the total spread, to be believed
    A = J @ J.T; b = X @ J.T; T = np.linalg.solve(A + lam * noise ** 2 * (X ** 2).sum(1).mean() * np.eye(len(names)), b.T).T; rest = X - T @ J; print(f"explained by the numbers: {1 - (rest ** 2).sum() / (X ** 2).sum():.2f} of the variance")
    print(f"{'number':10s}  size of a step in spreads   spread over scans, steps    5 %    95 %   offset of my base, steps"); O = np.linalg.solve(A + lam * noise ** 2 * (X ** 2).sum(1).mean() * np.eye(len(names)), J @ off)
    for i, n in enumerate(names): print(f"{n:10s}  {np.sqrt((J[i] ** 2).sum() / (X ** 2).sum(1).mean()):10.2f} {T[:, i].std(ddof=1):25.2f} {np.percentile(T[:, i], 5):14.2f} {np.percentile(T[:, i], 95):7.2f} {O[i]:12.2f}")
    C = np.corrcoef(T.T); print("go together (over .4):", "; ".join(f"{names[i]}/{names[j]} {C[i, j]:+.2f}" for i in range(len(names)) for j in range(i) if abs(C[i, j]) > .4))
    B = ((z["base"] - z["base"].mean(0)) / np.where(ok0, sd, 1) * w0)[:, ok0]; TB = np.linalg.solve(A + lam * noise ** 2 * (X ** 2).sum(1).mean() * np.eye(len(names)), J @ B.T).T; own = np.cov(TB.T); left = np.cov(T.T) - own; ev, V = np.linalg.eigh(left); left = (V * np.maximum(ev, 0)) @ V.T
    print("what eyes of mine under one camera spread by themselves, steps: " + "  ".join(f"{n} {v:.2f}" for n, v in zip(names, np.sqrt(np.diag(own))))); print("left for the camera, steps: " + "  ".join(f"{n} {v:.2f}" for n, v in zip(names, np.sqrt(np.diag(left)))))
    json.dump({"names": list(map(str, names)), "sd": T.std(0, ddof=1).tolist(), "cov": np.cov(T.T).tolist(), "left": left.tolist(), "offset": O.tolist()}, open(sys.argv[2], "w"))
