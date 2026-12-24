"""What the runs of search14 say: a linear answer (with squares) of every number to the settings, and the settings at which the numbers lie nearest to the prints.
python fit14.py DESIGN.json FOLDER OUT.json [most=1.5] [quiet] [fix:NAME=VALUE ...] [weight:GROUP=W ...]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.optimize import minimize
from numbers14 import targets_14


def coded(of, v):
    how, centre, width, _, _ = of
    return (np.asarray(v, float) - centre) / width if how == "lin" else np.log(np.asarray(v, float) / centre) / width


def plain(of, c):
    how, centre, width, least, most = of
    v = centre + width * c if how == "lin" else centre * float(np.exp(width * c))
    return float(np.clip(v, least, most))


rms = lambda z: float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
design = json.loads(Path(sys.argv[1]).read_text()); vary, names = design["vary"], list(design["vary"]); options = sys.argv[4:]
limit = float(next((o[5:] for o in options if o.startswith("most=")), 1.5))
fixed = dict(o[4:].split("=") for o in options if o.startswith("fix:")); weight = {k: float(v) for k, v in (o[7:].split("=") for o in options if o.startswith("weight:"))}
mean, sd, groups = targets_14()
runs = [json.loads(p.read_text()) for p in sorted(Path(sys.argv[2]).glob("*_?.json"))]
eyes = sorted({r["eye"] for r in runs}); nets = np.array([r["k"] for r in runs])
X = np.column_stack([coded(vary[n], [r["x"][n] if n in r["x"] else design["were"][n] for r in runs]) for n in names]); E = np.array([[r["eye"] == e for e in eyes] for r in runs], float)
Y, at = [], {}
for g in groups:
    y = (np.array([r["numbers"].get(g, [np.nan] * len(mean[g])) for r in runs], float) - mean[g]) / sd[g]; y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0)); first = sum(a.shape[1] for a in Y); at[g] = slice(first, first + y.shape[1]); Y.append(np.clip(y, -12, 12))
Y = np.concatenate(Y, 1); base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]
folds = [np.isin(nets, np.unique(nets)[i::8]) for i in range(8)]


def tried(A, penalty):
    """Share of the spread explained with whole nets left out."""
    rest = 0.0
    for f in folds:
        B = np.linalg.solve(A[~f].T @ A[~f] + np.diag(penalty), A[~f].T @ Y[~f]); rest += ((Y[f] - A[f] @ B) ** 2).sum()
    return 1.0 - rest / (base**2).sum()


best = None
for lam in (3.0, 10.0, 30.0, 100.0):
    for sq in (None, 100.0, 300.0, 1000.0):
        A = np.concatenate([E, X] + ([] if sq is None else [X**2 - 1.0]), 1); pen = np.array([1e-6] * len(eyes) + [lam] * len(names) + ([] if sq is None else [sq] * len(names))); s = tried(A, pen)
        if best is None or s > best[0]:
            best = (s, lam, sq, np.linalg.solve(A.T @ A + np.diag(pen), A.T @ Y))
s, lam, sq, B = best
print(f"{len(runs)} pictures of {len(np.unique(nets))} nets; ridge {lam}, squares {sq}: {100 * s:.1f} % of the spread explained, whole nets left out")
a, b = B[: len(eyes)].mean(0), B[len(eyes) : len(eyes) + len(names)]; q = np.zeros_like(b) if sq is None else B[len(eyes) + len(names) :]
z_at = lambda x: a + x @ b + (x**2 - 1.0) @ q
use = [g for g in groups if weight.get(g, 0.0 if g == "zone" else 1.0) > 0]


def cost(x):
    z = z_at(x); total, grad = 0.0, np.zeros(len(names))
    for g in use:
        part, w = z[at[g]], weight.get(g, 1.0); r = np.sqrt(np.mean(part**2) + 1e-6); total += w * r; grad += w * ((b[:, at[g]] + 2 * x[:, None] * q[:, at[g]]) @ part) / (len(part) * r)
    return total + 0.06 * float((x**2).sum()), grad + 0.12 * x


bounds, start = [], np.zeros(len(names))
for j, n in enumerate(names):
    if n in fixed:
        v = float(coded(vary[n], float(fixed[n]))); bounds.append((v, v)); start[j] = v; continue
    low, high = (float(coded(vary[n], max(e, 1e-9) if vary[n][0] == "log" else e)) for e in vary[n][3:5]); bounds.append((max(low, -limit), min(high, limit)))
x = minimize(cost, start, jac=True, bounds=bounds, method="L-BFGS-B").x; zero = z_at(np.zeros(len(names))); z = z_at(x)
print(f"{'group':18s}{'centre':>10s}{'best':>10s}"); [print(f"{g:18s}{rms(zero[at[g]]):10.2f}{rms(z[at[g]]):10.2f}") for g in groups]
print(f"{'mean':18s}{np.mean([rms(zero[at[g]]) for g in use]):10.2f}{np.mean([rms(z[at[g]]) for g in use]):10.2f}")
slope = np.sqrt(np.mean(b**2, axis=1))
if "quiet" not in options:
    print(f"\n{'setting':34s}{'steps':>7s}{'from':>9s}{'to':>9s}{'strength':>10s}")
    for j in np.argsort(-np.abs(x)):
        print(f"{names[j]:34s}{x[j]:+7.2f}{vary[names[j]][1]:9.4f}{plain(vary[names[j]], x[j]):9.4f}{slope[j]:10.2f}")
Path(sys.argv[3]).write_text(json.dumps({n: plain(vary[n], x[j]) for j, n in enumerate(names)}, indent=1))
