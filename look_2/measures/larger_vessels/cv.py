import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from pathlib import Path
import numpy as np
from fit16 import targets_15
from fit14_parts import coded
design = json.loads(Path("design21.json").read_text()); vary, names = design["vary"], list(design["vary"]); F = Path("/dev/shm/look2/s21"); beside = json.loads((F / "threads.json").read_text()); mean, sd, groups = targets_15(); groups = [g for g in groups if g != "zone"]
files = [p for p in sorted(F.glob("*_0.json")) if p.stem in beside]; runs = [json.loads(p.read_text()) for p in files]; [r["numbers"].update({"threads about": beside[p.stem][4:]}) for r, p in zip(runs, files)]
eyes = sorted({r["eye"] for r in runs}); X = np.column_stack([coded(vary[n], [r["x"][n] for r in runs]) for n in names]); E = np.array([[r["eye"] == e for e in eyes] for r in runs], float); print(X.shape, np.abs(X).max(0).round(1).max(), {n: round(float(np.abs(X[:, j]).max()), 2) for j, n in enumerate(names) if np.abs(X[:, j]).max() > 1.9})
Y = []
for g in groups:
    y = (np.array([r["numbers"].get(g, [np.nan] * len(mean[g])) for r in runs], float) - mean[g]) / sd[g]; bad = ~np.isfinite(y); y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0)); Y.append(np.clip(y, -12, 12))
Y = np.concatenate(Y, 1); base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]; print("any nan", np.isnan(Y).sum(), "groups with nan", [g for g in groups if np.isnan(np.concatenate([(np.array([r["numbers"].get(g, [np.nan] * len(mean[g])) for r in runs], float))], 1)).any()])
idx = np.random.default_rng(0).permutation(len(runs)); folds = [np.isin(np.arange(len(runs)), idx[i::8]) for i in range(8)]
for lam in (10, 30, 100, 300, 1000, 1e4):
    row = []
    for sq in (300, 1000, 1e4, 1e6):
        A = np.concatenate([E, X, X**2 - 1], 1); pen = np.array([1e-6] * len(eyes) + [lam] * X.shape[1] + [sq] * X.shape[1]); left = np.zeros_like(Y)
        for f in folds:
            left[f] = Y[f] - A[f] @ np.linalg.solve(A[~f].T @ A[~f] + np.diag(pen), A[~f].T @ Y[~f])
        row.append(1 - (left**2).sum() / (base**2).sum())
    print(lam, np.round(row, 3))
