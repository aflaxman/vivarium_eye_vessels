"""few_numbers.py NAME=STATS.npz [GROUP,...] : which few of the measured numbers of a group tell a version from the saved scans: forward choice by the distance between the two families in spreads of the pooled scatter (squared, with the bias of few pictures taken off), up to MAX (4) numbers; the area under the curve with whole eyes left out; and the direction (weights in spreads). /opt/vml -B."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from layout_answer import groups_of
from texture import AGAIN
real = np.load("/dev/shm/d/fit/all_saved.npz", allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], real["names"]
n0, p0 = sys.argv[1].split("="); z = np.load(p0, allow_pickle=True); M = z["v"]; e = np.array([str(f).split("/")[-1].split("_")[1] for f in z["files"]]); u = np.unique(e)
ok = np.isfinite(R).all(0) & np.isfinite(M).all(0) & (R.std(0, ddof=1) > 1e-9); G = {g: k & ok for g, k in groups_of(names).items()}; only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(G); MAX = int(os.environ.get("MAX", 4))
mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); A, B = np.clip((R - mu) / sd, -6, 6), np.clip((M - mu) / sd, -6, 6); fr = np.random.default_rng(5).permutation(len(R)) % 6; fm = np.array([dict(zip(u, np.random.default_rng(3).permutation(len(u)) % 6))[k] for k in e])
def d2(a, b, r=.05):
    S = ((a - a.mean(0)).T @ (a - a.mean(0)) + (b - b.mean(0)).T @ (b - b.mean(0))) / (len(a) + len(b) - 2) + r * np.eye(a.shape[1]); d = a.mean(0) - b.mean(0); return d @ np.linalg.solve(S, d), np.linalg.solve(S, d)
def auc(a, b): return np.mean([(x > b).mean() + 0.5 * (x == b).mean() for x in a])
def cv(I):
    sa, sb = np.zeros(len(A)), np.zeros(len(B))
    for f in range(6): _, w = d2(A[fr != f][:, I], B[fm != f][:, I]); m = (A[fr != f][:, I].mean(0) + B[fm != f][:, I].mean(0)) / 2; sa[fr == f] = (A[fr == f][:, I] - m) @ w; sb[fm == f] = (B[fm == f][:, I] - m) @ w
    return auc(sa, sb)
for g in only:
    idx = np.flatnonzero(G[g]); pick = []; line = f"{g:12s}"
    # the best pair is searched whole (a law between two numbers is seen in no single one)
    Sall = ((A[:, idx] - A[:, idx].mean(0)).T @ (A[:, idx] - A[:, idx].mean(0)) + (B[:, idx] - B[:, idx].mean(0)).T @ (B[:, idx] - B[:, idx].mean(0))) / (len(A) + len(B) - 2) + .05 * np.eye(len(idx)); d = A[:, idx].mean(0) - B[:, idx].mean(0); a = np.diag(Sall); det = a[:, None] * a[None, :] - Sall ** 2; q = (d[:, None] ** 2 * a[None, :] + d[None, :] ** 2 * a[:, None] - 2 * d[:, None] * d[None, :] * Sall) / np.maximum(det, 1e-9); np.fill_diagonal(q, 0)
    one = int(np.argmax(d ** 2 / a)); line += f" 1: {names[idx[one]]} {np.sqrt((d ** 2 / a)[one]):.1f}, auc {cv([idx[one]]):.2f}"; i, j = np.unravel_index(q.argmax(), q.shape); pick = [idx[i], idx[j]]
    print(line); 
    while True:
        D, w = d2(A[:, pick], B[:, pick]); print(f"      {len(pick)} numbers: distance {np.sqrt(D):.1f}, auc {cv(pick):.2f}: " + "; ".join(f"{names[k]} {-v:+.1f} ({mu[k]:.3g} : {M[:, k].mean():.3g}, {(B[:, k].mean()):+.1f})" for k, v in zip(pick, w)))
        if len(pick) >= MAX: break
        best = max((k for k in idx if k not in pick), key=lambda k: d2(A[:, pick + [k]], B[:, pick + [k]])[0]); pick.append(best)
