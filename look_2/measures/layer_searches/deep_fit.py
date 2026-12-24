"""What the runs of deep_search.py say: python deep_fit.py DESIGN.json FOLDER OUT.json [most=1.5] [quiet] [table] [fix:NAME=VALUE ...] [weight:GROUP=W ...]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.append(str(Path(__file__).resolve().parent.parent / "tiles" / "port"))
import numpy as np
from PIL import Image
from scipy.optimize import minimize
from deep_numbers import deep_numbers
from whorls import whorls
from numbers10 import newer
from deep_ring import ring
from ranks import ranks
from patches import patches
C = Path(__file__).resolve().parent.parent / "controls_deep"; G = lambda n: np.asarray(Image.open(C / f"{n}.png").convert("L"))
LEAST = {"radius": [35.0], "grey": [.015] * 7, "vessel": [.012] * 7, "grain": [.006, .004, .05, .012, .02], "grain along": [.04, .04, .05, .05], "grain across": [.04, .04, .05, .05], "tones": [.005, .008, .015, .02, .025, .025], "spectrum": [.7, .35, .3, .3, .3, .25, .3, .4],
         "cells": [.10, .03], "strand": [.02, .012, .03, .02, .03, .04], "stream": [.010, .010, .011, .02, .018, .018], "far alike": [.015, .018], "holes": [.08, .14, .25, 2.0], "rim grey": [5.0, 8.0, 8.0, 8.0, 8.0, 8.0, 7.0], "rim holes": [.2, .3, 5.0], "whorls": [.03, .9, .8, .03, 1.0, .8, .008], "patches": [.018, .015, .014, .014, .014, .014, .05], "ranks": [.5, .02, .025, .25, .03, .03, .15, .02, .01, .12, .02, .01, .006, .012, .015], "ring": [.010, .008, .006, .006, .006, .006, .006, .03, .025, .02, .02, .015, .015, .015]}


def targets():
    keep = Path(__file__).with_name("deep_targets.json")
    if not keep.exists():
        a = [deep_numbers(G(n)) for n in ("sacconi", "singer", "terheyden")]; b = []
        for n in ("sacconi", "singer", "terheyden", "zheng"):
            v = {k: [float(q) for q in w] for k, w in newer(str(C / f"{n}.png")).items() if k not in ("grain", "rim along")}; v["whorls"] = whorls(G(n))[0]; v["ring"] = ring(G(n)); v["ranks"] = ranks(G(n)); v["patches"] = patches(G(n)); b.append(v)
        t = {g: {"mean": np.nanmean([v[g] for v in w], 0).tolist(), "sd": np.maximum(np.nanstd([v[g] for v in w], axis=0, ddof=1), LEAST[g]).tolist()} for w in (a, b) for g in w[0]}; keep.write_text(json.dumps(t, indent=1))
    t = json.loads(keep.read_text()); t["length"] = {"mean": [21.7], "sd": [2.6]}; return {g: np.array(v["mean"]) for g, v in t.items()}, {g: np.array(v["sd"]) for g, v in t.items()}, list(t)


def coded(of, v):
    how, centre, width, _, _ = of; return (np.asarray(v, float) - centre) / width if how == "lin" else np.log(np.asarray(v, float) / centre) / width


def plain(of, c):
    how, centre, width, least, most = of; return float(np.clip(centre + width * c if how == "lin" else centre * float(np.exp(width * c)), least, most))


rms = lambda z: float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); vary, names = design["vary"], list(design["vary"]); options = sys.argv[4:]; limit = float(next((o[5:] for o in options if o.startswith("most=")), 1.5))
    fixed = dict(o[4:].split("=") for o in options if o.startswith("fix:")); weight = {k: float(v) for k, v in (o[7:].split("=") for o in options if o.startswith("weight:"))}; mean, sd, groups = targets()
    runs = []
    for p in sorted(Path(sys.argv[2]).glob("*.json")):
        v = json.loads(p.read_text())
        if "ring" not in v["numbers"]:
            v["numbers"]["ring"] = ring(np.asarray(Image.open(p.with_suffix(".png")).convert("L"))); p.write_text(json.dumps(v))
        runs.append(v)
    eyes = sorted({r["eye"] for r in runs}); X = np.column_stack([coded(vary[n], [r["x"][n] for r in runs]) for n in names]); E = np.array([[r["eye"] == e for e in eyes] for r in runs], float); Y, at = [], {}
    for g in groups:
        y = (np.array([r["numbers"].get(g, [np.nan] * len(mean[g])) for r in runs], float) - mean[g]) / sd[g]; y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0)); first = sum(a.shape[1] for a in Y); at[g] = slice(first, first + y.shape[1]); Y.append(np.clip(y, -12, 12))
    Y = np.concatenate(Y, 1); base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]; folds = [np.arange(len(runs)) % 8 == i for i in range(8)]
    if "table" in options:
        some = [i for i, r in enumerate(runs) if r["k"] < len(design["eyes"])] or list(range(len(runs)))
        for g in groups:
            y = np.nanmean([runs[i]["numbers"][g] for i in some], 0); print(f"{g:13s} rms {rms((y - mean[g]) / sd[g]):.2f}\n    prints {np.round(mean[g], 3)}\n    centre {np.round(y, 3)}")
        raise SystemExit
    best = None
    for lam in (3.0, 10.0, 30.0, 100.0):
        for sq in (None, 100.0, 300.0, 1000.0):
            A = np.concatenate([E, X] + ([] if sq is None else [X**2 - 1.0]), 1); pen = np.array([1e-6] * len(eyes) + [lam] * len(names) + ([] if sq is None else [sq] * len(names))); rest = 0.0
            for f in folds:
                B = np.linalg.solve(A[~f].T @ A[~f] + np.diag(pen), A[~f].T @ Y[~f]); rest += ((Y[f] - A[f] @ B) ** 2).sum()
            s = 1 - rest / (base**2).sum()
            if best is None or s > best[0]:
                best = (s, lam, sq, np.linalg.solve(A.T @ A + np.diag(pen), A.T @ Y))
    s, lam, sq, B = best; print(f"{len(runs)} runs; ridge {lam}, squares {sq}: {100 * s:.1f} % of the spread explained, left out"); a, b = B[: len(eyes)].mean(0), B[len(eyes) : len(eyes) + len(names)]; q = np.zeros_like(b) if sq is None else B[len(eyes) + len(names) :]; z_at = lambda x: a + x @ b + (x**2 - 1.0) @ q
    use = [g for g in groups if weight.get(g, 1.0) > 0]

    def cost(x):
        z = z_at(x); total, grad = 0.0, np.zeros(len(names))
        for g in use:
            part, w = z[at[g]], weight.get(g, 1.0); r = np.sqrt(np.mean(part**2) + 1e-6); total += w * r; grad += w * ((b[:, at[g]] + 2 * x[:, None] * q[:, at[g]]) @ part) / (len(part) * r)
        return total + 0.05 * float((x**2).sum()), grad + 0.10 * x

    bounds, start = [], np.zeros(len(names))
    for j, n in enumerate(names):
        if n in fixed:
            v = float(coded(vary[n], float(fixed[n]))); bounds.append((v, v)); start[j] = v; continue
        low, high = (float(coded(vary[n], max(e, 1e-9) if vary[n][0] == "log" else e)) for e in vary[n][3:5]); bounds.append((max(low, -limit), min(high, limit)))
    x = minimize(cost, start, jac=True, bounds=bounds, method="L-BFGS-B").x; zero, z = z_at(np.zeros(len(names))), z_at(x)
    print(f"{'group':14s}{'centre':>8s}{'best':>8s}"); [print(f"{g:14s}{rms(zero[at[g]]):8.2f}{rms(z[at[g]]):8.2f}") for g in groups]; print(f"{'mean':14s}{np.mean([rms(zero[at[g]]) for g in use]):8.2f}{np.mean([rms(z[at[g]]) for g in use]):8.2f}")
    slope = np.sqrt(np.mean(b**2, axis=1))
    if "quiet" not in options:
        print(f"\n{'setting':16s}{'steps':>7s}{'from':>9s}{'to':>9s}{'strength':>10s}")
        for j in np.argsort(-np.abs(x)):
            print(f"{names[j]:16s}{x[j]:+7.2f}{vary[names[j]][1]:9.4f}{plain(vary[names[j]], x[j]):9.4f}{slope[j]:10.2f}")
    Path(sys.argv[3]).write_text(json.dumps({n: plain(vary[n], x[j]) for j, n in enumerate(names)}, indent=1))
