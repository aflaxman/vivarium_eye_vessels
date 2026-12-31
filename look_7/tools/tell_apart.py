"""tell_apart.py NAME=STATS.npz ... : how well can the measured numbers of whole deep pictures (all_stats.py) tell a version from the 68 saved scans, and by which groups? A linear rule with shrinkage (LDA on standardised numbers, the covariance of both families pooled about their own means), judged on eyes that were left out (eyes of mine in
groups, saved scans in 6 folds): the area under the curve, for all numbers and for every group alone. A diagnostic for finding faults, no measure of realism, and in no document. env SHRINK (0.3)."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from layout_answer import groups_of
from texture import AGAIN
def loaded(p):  # the numbers of all_stats.py, with those of more_stats.py (NAME.more.npz beside it) where env MORE is set
    z = np.load(p, allow_pickle=True); f, n, v = z["files"], z["names"], z["v"]
    if os.environ.get("MORE"):
        q = np.load(p[:-4] + ".more.npz", allow_pickle=True); at = {os.path.basename(os.path.dirname(str(k))) + "/" + os.path.basename(str(k)): i for i, k in enumerate(q["files"])}; v = np.hstack([v, q["v"][[at[os.path.basename(os.path.dirname(str(k))) + "/" + os.path.basename(str(k))] for k in f]]]); n = np.r_[n, q["names"]]
    return {"files": f, "names": n, "v": v}
def all_groups(names):
    g = groups_of(names)
    if os.environ.get("MORE"): g.update({k: np.array([str(x).startswith(k + " ") for x in names]) for k in ("ring", "hist", "curl")})
    return g
real = loaded("/dev/shm/d/fit/all_saved.npz"); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], real["names"]; LAM = float(os.environ.get("SHRINK", 0.3))
def auc(a, b): return np.mean([(x > b).mean() + 0.5 * (x == b).mean() for x in a])
def scores(X, y, fold):
    out = np.zeros(len(y))
    for f in np.unique(fold):
        t = fold != f; A, B = X[t & (y == 1)], X[t & (y == 0)]; mu, sd = X[t & (y == 1)].mean(0), X[t & (y == 1)].std(0) + 1e-9; A, B, Z = (np.clip((q - mu) / sd, -6, 6) for q in (A, B, X[~t])); a, b = A.mean(0), B.mean(0); W = np.vstack([A - a, B - b]); n, p = W.shape
        # (lam I + (1-lam) W'W/n)^-1 (a-b) by the Woodbury identity
        d = a - b; c = (1 - LAM) / n; K = np.linalg.solve(np.eye(n) + c / LAM * W @ W.T, W @ d); w = (d - c / LAM * W.T @ K) / LAM; out[~t] = Z @ w - (a + b) @ w / 2
    return out
V = {a.split("=")[0]: loaded(a.split("=")[1]) for a in sys.argv[1:]}; ok = np.isfinite(R).all(0) & (R.std(0, ddof=1) > 1e-9)
for v in V.values(): ok &= np.isfinite(v["v"]).all(0)
G = {g: k & ok for g, k in all_groups(names).items()}; print(f"{'':12s}{'all':>7s}" + "".join(f"{g[:7]:>8s}" for g in G))
rng = np.random.default_rng(5); fr = rng.permutation(len(R)) % 6
for n, z in V.items():
    M = z["v"]; e = np.array([str(f).split("/")[-1].split("_")[1] if "pk_" in str(f) else str(i) for i, f in enumerate(z["files"])]); u = np.unique(e); fm = np.array([dict(zip(u, np.random.default_rng(3).permutation(len(u)) % 6))[k] for k in e]); X = np.vstack([R, M]); y = np.r_[np.ones(len(R)), np.zeros(len(M))]; fold = np.r_[fr, fm]
    s = scores(X[:, ok], y, fold); print(f"{n:12s}{auc(s[y == 1], s[y == 0]):7.2f}" + "".join(f"{auc(t[y == 1], t[y == 0]):8.2f}" for t in (scores(X[:, k], y, fold) for k in G.values())))
