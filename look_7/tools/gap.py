"""gap.py : how much of the gap between the marks of my pictures and of the saved scans do the numbers explain? A ridge model of the mark on all numbers, fitted on the differences WITHIN reader and kind (views.py), foretells the gap between the kinds in every test; by group: the part of the gap that comes through its numbers. env LAM (ridge), KIND=both|mine|saved (whose views the model learns from)."""
import os, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from views import views
from more import all_groups
rows, X, names = views(); t = np.array([r[0] for r in rows]); real = np.array([r[1] for r in rows]); who = np.array([f"{r[0]}{r[2]}{r[1]}" for r in rows]); y = np.array([(r[4] + r[5]) / 2 for r in rows], float); ok = np.isfinite(X).all(0); X = X[:, ok]; nm = [n for n, k in zip(names, ok) if k]; G = {g: k[ok] for g, k in all_groups(names).items()}
zy, Z = y.copy(), X.copy()
for u in np.unique(who): k = who == u; zy[k] -= zy[k].mean(); Z[k] -= Z[k].mean(0)
kind = os.environ.get("KIND", "both"); use = np.ones(len(y), bool) if kind == "both" else (real if kind == "saved" else ~real); lam = float(os.environ.get("LAM", 3000))
# every group the same say: divided by the root of its size
w8 = np.zeros(len(nm)); 
for g, k in G.items(): w8[k] = 1 / np.sqrt(k.sum())
A = Z * w8 * np.sqrt(40); tests = list(dict.fromkeys(t)); print("test".ljust(6) + "gap".rjust(6) + "foretold".rjust(9) + "".join(g[:7].rjust(8) for g in G)); tot = []
for f in tests:
    h = (t != f) & use; B = A[h]; W = B.T @ np.linalg.solve(B @ B.T + lam * np.eye(len(B)), zy[h]); m = t == f; d = (X[m & ~real].mean(0) - X[m & real].mean(0)) * w8 * np.sqrt(40); part = W * d; gap = y[m & ~real].mean() - y[m & real].mean(); tot.append((gap, part.sum())); print(f.ljust(6) + f"{gap:6.0f}{part.sum():9.1f}" + "".join(f"{part[k].sum():8.1f}" for k in G.values()))
tot = np.array(tot); print("correlation over tests of the gap with the foretold one", round(np.corrcoef(tot.T)[0, 1], 2))
