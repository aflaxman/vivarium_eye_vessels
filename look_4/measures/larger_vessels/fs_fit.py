"""What the joint runs say (bed and camera): python tw_fit.py DESIGN.json FOLDER OUT.json [limit=1.2] [w:GROUP=WEIGHT ...] [fix:NAME=VALUE ...] [without:GROUP,GROUP]"""
import json, os, sys, warnings; warnings.filterwarnings("ignore")
os.environ.setdefault("OMP_NUM_THREADS", "1"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, "/dev/shm/look2"]
from es import targets as fast_targets  # first: it sets which package is read
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from fit14_parts import coded, plain
from cs_fit2 import targets
from veil_score import two_targets
design = json.loads(Path(sys.argv[1]).read_text()); vary, names = design["vary"], list(design["vary"]); o = sys.argv[4:]; PULL = float(next((q[5:] for q in o if q.startswith('pull=')), 0.06)); limit = float(next((q[6:] for q in o if q.startswith("limit=")), 1.2)); W = {q[2:].split("=")[0]: float(q.split("=")[1]) for q in o if q.startswith("w:")}; fix = {q[4:].split("=")[0]: float(q.split("=")[1]) for q in o if q.startswith("fix:")}; out = next((q[8:].split(",") for q in o if q.startswith("without:")), [])
M, S, G = targets()["deep"]; T = two_targets(); T.update({g: [v[0], v[1]] for g, v in fast_targets().items() if g in ("bands", "scales", "greys")}); M, S = {**M, **{g: v[0] for g, v in T.items()}}, {**S, **{g: v[1] for g, v in T.items()}}; G = [g for g in G + ["veil", "middle", "bands", "scales", "greys"] if g not in out]
runs = [json.loads(p.read_text()) for p in Path(sys.argv[2]).glob("b*_n*_c*.json")]; eyes = sorted({r["eye"] for r in runs}); X = np.column_stack([coded(vary[n], [r["x"][n] for r in runs]) for n in names]); E = np.array([[float(r["eye"] == e) for e in eyes] for r in runs]); Y, at = [], {}
for g in G:
    y = (np.array([r["numbers"].get(g, [np.nan] * len(M[g])) for r in runs], float) - M[g]) / S[g]; y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0)); y = np.clip(np.where(np.isfinite(y), y, 0.0), -8, 8); i = sum(a.shape[1] for a in Y); at[g] = slice(i, i + y.shape[1]); Y.append(y)
Y = np.concatenate(Y, 1); base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]; f = np.random.default_rng(0).permutation(len(runs)) % 8; best = None
for lam in (1.0, 3.0, 10.0, 30.0):
    for sq in (10.0, 30.0, 100.0, 1000.0):
        A = np.concatenate([E, X, X**2 - 1.0], 1); pen = np.diag([1e-6] * len(eyes) + [lam] * len(names) + [sq] * len(names)); left = np.zeros_like(Y)
        for i in range(8): t = f == i; left[t] = Y[t] - A[t] @ np.linalg.solve(A[~t].T @ A[~t] + pen, A[~t].T @ Y[~t])
        s = 1 - (left**2).sum() / (base**2).sum()
        if best is None or s > best[0]: best = (s, lam, sq, np.linalg.solve(A.T @ A + pen, A.T @ Y))
s, lam, sq, B = best; n = len(names); a, b, q = B[: len(eyes)].mean(0), B[len(eyes) : len(eyes) + n], B[len(eyes) + n :]; z = lambda x: a + x @ b + (x**2 - 1.0) @ q
rms = lambda v: np.sqrt(np.mean(np.clip(v, -8, 8) ** 2) + 1e-4); w = {g: W.get(g, 1.0) for g in G}; cost = lambda x: sum(w[g] * rms(z(x)[i]) for g, i in at.items()) / sum(w.values()) + PULL * float((x**2).sum()) / n
lo, hi = [], []
for nm in names:
    how, c, wd, l, h = vary[nm]; k = [float(coded(vary[nm], max(e, 1e-9) if how == "log" else e)) for e in (l, h)]; lo.append(max(k[0], -limit)); hi.append(min(k[1], limit))
    if nm in fix: v = float(coded(vary[nm], fix[nm])); lo[-1] = hi[-1] = v
rng = np.random.default_rng(1); res = min((minimize(cost, np.clip(rng.normal(size=n) * .5, lo, hi), method="L-BFGS-B", bounds=list(zip(lo, hi))) for _ in range(8)), key=lambda r: r.fun); x0 = np.zeros(n)
print(f"{len(runs)} runs, {len(eyes)} eyes; explained out of the fold {s:.2f} (lam {lam}, squares {sq}); cost {cost(x0):.3f} -> {res.fun:.3f}"); ans = {nm: plain(vary[nm], v) for nm, v in zip(names, res.x)}
for nm, v in zip(names, res.x): print(f"  {nm:9s} {vary[nm][1]:8.4g} -> {ans[nm]:8.4g}  ({v:+.2f})")
print("  " + "  ".join(f"{g}: {rms(z(x0)[i]):.2f}>{rms(z(res.x)[i]):.2f}" for g, i in at.items())); Path(sys.argv[3]).write_text(json.dumps(ans, indent=1))
