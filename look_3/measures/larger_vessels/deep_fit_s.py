"""The deep search with the new groups, several folders together: python deep_fit_s.py DESIGN.json FOLDER[,FOLDER] OUT.json [most=1.2] [weight:GROUP=W] [fix:NAME=V] [show=GROUP,GROUP] [quiet]   the last folder's level counts"""
import json, os, sys, warnings; warnings.filterwarnings("ignore")
os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from deep_fit import coded, plain, rms
from cs_fit2 import targets
MISSING = {"s:deep_edge_lengths": 1.0}
design = json.loads(Path(sys.argv[1]).read_text()); vary = design["vary"]; names = list(vary); folders = sys.argv[2].split(","); o = sys.argv[4:]; limit = float(next((q[5:] for q in o if q.startswith("most=")), 1.2)); weight = {k: float(v) for k, v in (q[7:].split("=") for q in o if q.startswith("weight:"))}; fixed = dict(q[4:].split("=") for q in o if q.startswith("fix:")); shown = next((q[5:].split(",") for q in o if q.startswith("show=")), [])
m, sd, groups = targets()["deep"]; runs = []
for i, f in enumerate(folders):
    for p in sorted(Path(f).glob("*.json"), key=lambda p: int(p.stem)): r = json.loads(p.read_text()); r["set"] = i; runs.append(r)
X = np.column_stack([coded(vary[n], [r["x"].get(n, MISSING.get(n, vary[n][1])) for r in runs]) for n in names]); X = np.clip(X, -4, 4); keys = sorted({(r["set"], r["eye"]) for r in runs}); E = np.array([[float((r["set"], r["eye"]) == k) for k in keys] for r in runs]); last = np.array([float(k[0] == len(folders) - 1) for k in keys]); last /= last.sum(); fold = np.random.default_rng(0).permutation(len(runs)) % 8; got, S = {}, [0.0, 0.0]
def solve(A, Y, pen): return np.linalg.solve(A.T @ A + pen, A.T @ Y)
for lam_try in [(10.0, 100.0), (20.0, 300.0), (40.0, 1000.0), (80.0, 1e4)]:
    s = [0.0, 0.0]; B = {}
    for g in groups:
        Y = (np.array([r["numbers"].get(g, [np.nan] * len(m[g])) for r in runs], float) - m[g]) / sd[g]; ok = np.isfinite(Y).mean(1) > 0.5; Y = np.where(np.isfinite(Y), Y, np.nanmean(Y, 0)); Y = np.clip(Y, -10, 10); used = E[ok].sum(0) > 0; A = np.concatenate([E, X, X**2 - 1.0], 1); pen = np.diag([1e-3] * len(keys) + [lam_try[0]] * len(names) + [lam_try[1]] * len(names)); base = Y[ok] - E[ok] @ np.linalg.lstsq(E[ok], Y[ok], rcond=None)[0]
        for i in range(8): t = ok & (fold == i); q = ok & (fold != i); s[0] += ((Y[t] - A[t] @ solve(A[q], Y[q], pen)) ** 2).sum() if t.any() else 0.0
        s[1] += (base**2).sum(); B[g] = solve(A[ok], Y[ok], pen)
    if not got or s[0] / s[1] < S[0] / S[1]: got, S, lam = B, s, lam_try
ne, n = len(keys), len(names)
def z(x, g): b = got[g]; return last @ b[:ne] + x @ b[ne : ne + n] + (x**2 - 1.0) @ b[ne + n :]
cost = lambda x: sum(weight.get(g, 1.0) * np.sqrt(np.mean(np.clip(z(x, g), -8, 8) ** 2) + 1e-4) for g in groups) + 0.1 * float((x**2).sum())
lo, hi = [], []
for nm in names:
    q = vary[nm]; l, h = (float(coded(q, max(e, 1e-9) if q[0] == "log" else e)) for e in q[3:5]); l, h = max(l, -limit), min(h, limit)
    if nm in fixed: l = h = float(coded(q, float(fixed[nm])))
    lo.append(l); hi.append(h)
x = min((minimize(cost, np.clip(st, lo, hi), bounds=list(zip(lo, hi)), method="L-BFGS-B") for st in [np.zeros(n)] + [np.random.default_rng(i).normal(size=n) * 0.5 for i in range(3)]), key=lambda r: r.fun).x; zero = np.zeros(n)
print(f"{len(runs)} runs of {folders}; ridge {lam}: {100 * (1 - S[0] / S[1]):.1f} % of the spread explained, left out"); [print(f"{g:14s}{rms(z(zero, g)):8.2f}{rms(z(x, g)):8.2f}") for g in groups]; print(f"{'mean':14s}{np.mean([rms(z(zero, g)) for g in groups]):8.2f}{np.mean([rms(z(x, g)) for g in groups]):8.2f}")
if "quiet" not in o:
    st = np.array([np.sqrt(np.mean([np.mean(got[g][ne + j] ** 2) for g in groups])) for j in range(n)]); print(f"\n{'setting':30s}{'steps':>7s}{'from':>9s}{'to':>9s}{'strength':>10s}"); [print(f"{names[j]:30s}{x[j]:+7.2f}{vary[names[j]][1]:9.4f}{plain(vary[names[j]], x[j]):9.4f}{st[j]:10.2f}") for j in np.argsort(-np.abs(x))]
for g in shown:
    b = got[g]; print("\n" + g, "prints", np.round(m[g], 3).tolist()); print("  now", np.round(z(zero, g) * sd[g] + m[g], 3).tolist()); print("  then", np.round(z(x, g) * sd[g] + m[g], 3).tolist())
    for j in np.argsort(-np.sqrt(np.mean(b[ne : ne + n] ** 2, axis=1)))[:7]: print(f"  {names[j]:28s}", np.round(b[ne + j] * sd[g], 3).tolist())
Path(sys.argv[3]).write_text(json.dumps({nm: plain(vary[nm], x[j]) for j, nm in enumerate(names)}, indent=1))
