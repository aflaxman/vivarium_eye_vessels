"""What the runs of several searches say together: a linear answer with squares of every number, one level for every eye and every search, and the settings at which the numbers are expected to lie nearest to the prints.
python fit19.py DESIGN.json FOLDER[,FOLDER...] OUT.json [most=1.2] [fix:NAME=VALUE ...] [weight:GROUP=W ...] [cross] [quiet]   (the design's centre and widths are the scale; the last folder is the one whose level counts)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.optimize import minimize
from fit18 import targets_15
from fit14_parts import coded, plain, rms
MISSING = {"s:line_uneven_lengths": 1.0, "c:motion.drift_um": 1.97, "p:line_steer_edge": 5.6, "p:line_edge_mm": 0.105}


def load(folders):
    runs = []
    for i, f in enumerate(folders):
        t = json.loads((f / "threads.json").read_text())
        for p in sorted(f.glob("*_?.json")):
            if p.stem in t and len(t[p.stem]) == 25:
                r = json.loads(p.read_text()); b = t[p.stem]; r["numbers"].update({"threads about": b[4:12], "wander": b[12:17], "voids": b[17:25]}); r["set"] = i; r["net"] = (i, r["k"]); [r["x"].setdefault(n, v) for n, v in MISSING.items()]; runs.append(r)
    return runs


class Fit:
    def __init__(self, design, runs, sets, crossed=True, targets=None):
        self.vary, self.names = design["vary"], list(design["vary"]); names, vary = self.names, self.vary; mean, sd, groups = targets or targets_15(); self.groups = [g for g in groups if g != "zone"]; self.eyes = sorted({r["eye"] for r in runs}); self.runs = runs
        X = np.column_stack([coded(vary[n], [r["x"][n] for r in runs]) for n in names]); E = np.array([[float(r["eye"] == e) for e in self.eyes] + [float(r["set"] == s) for s in range(sets - 1)] for r in runs]); self.ne = E.shape[1]; Y, self.at = [], {}
        for g in self.groups:
            y = (np.array([r["numbers"].get(g, [np.nan] * len(mean[g])) for r in runs], float) - mean[g]) / sd[g]; y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0)); i = sum(a.shape[1] for a in Y); self.at[g] = slice(i, i + y.shape[1]); Y.append(np.clip(y, -12, 12))
        Y = np.concatenate(Y, 1); self.cross = [(names.index("c:border"), names.index(q)) for q in ("p:line_amount", "c:noise.0.offset", "p:line_uneven", "p:line_level") if q in names] + [(names.index("p:line_amount"), names.index(q)) for q in ("p:line_level", "p:line_uneven", "c:display.local_background.0", "c:noise.0.offset", "p:line_distance_sd") if q in names] if crossed else []
        nets = sorted({r["net"] for r in runs}); of = {n: i % 8 for i, n in enumerate([nets[j] for j in np.random.default_rng(0).permutation(len(nets))])}; f = np.array([of[r["net"]] for r in runs]); base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]; best = None
        w = 1.0 / np.sqrt(np.array([sum(q["net"] == r["net"] for q in runs) for r in runs], float)); C = lambda X: np.concatenate([X, X**2 - 1.0, *([X[:, [i]] * X[:, [j]] for i, j in self.cross])], 1); A = np.concatenate([E, C(X)], 1); Aw, Yw = A * w[:, None], Y * w[:, None]
        for lam in (3.0, 10.0, 20.0, 40.0, 80.0):
            for sq in (100.0, 300.0, 1000.0, 1e4):
                pen = np.array([1e-3] * self.ne + [lam] * len(names) + [sq] * (len(names) + len(self.cross))); left = np.zeros_like(Y)
                for k in range(8):
                    o = f == k; left[o] = Y[o] - A[o] @ np.linalg.solve(Aw[~o].T @ Aw[~o] + np.diag(pen), Aw[~o].T @ Yw[~o])
                s = 1 - ((left * w[:, None]) ** 2).sum() / ((base * w[:, None]) ** 2).sum()
                if best is None or s > best[0]:
                    best = (s, lam, sq, pen, ((left * w[:, None]) ** 2).sum(0) / (w**2).sum())
        self.s, self.lam, self.sq, pen, noise = best; self.K = np.linalg.inv(Aw.T @ Aw + np.diag(pen)); self.B = self.K @ (Aw.T @ Yw); self.own = noise; self.n = len(names); self.nets = len(nets)

    def row(self, x):
        e = np.zeros(self.ne); e[: len(self.eyes)] = 1.0 / len(self.eyes); return np.concatenate([e, x, x**2 - 1.0, np.array([x[i] * x[j] for i, j in self.cross])])

    def cost(self, x, weight):
        n, ne = self.n, self.ne; a = self.row(x); z = a @ self.B; Ka = self.K @ a; var = float(a @ Ka) * self.own; da = np.zeros((n, len(a))); da[np.arange(n), ne + np.arange(n)] = 1.0; da[np.arange(n), ne + n + np.arange(n)] = 2 * x
        for q, (i, j) in enumerate(self.cross):
            da[i, ne + 2 * n + q] += x[j]; da[j, ne + 2 * n + q] += x[i]
        dv, dz = 2 * (da @ Ka), da @ self.B; total, grad = 0.0, np.zeros(n)
        for g in self.groups:
            w = weight.get(g, 1.0)
            if w <= 0:
                continue
            i = self.at[g]; r = np.sqrt(np.mean(z[i] ** 2 + var[i]) + 1e-6); total += w * r; grad += w * ((dz[:, i] @ z[i]) + 0.5 * dv * self.own[i].sum()) / (len(z[i]) * r)
        return total, grad

    def best(self, limit, fixed, weight):
        bounds, start = [], np.zeros(self.n)
        for j, name in enumerate(self.names):
            q = self.vary[name]
            if name in fixed:
                v = float(coded(q, float(fixed[name]))); bounds.append((v, v)); start[j] = v; continue
            low, high = (float(coded(q, max(e, 1e-9) if q[0] == "log" else e)) for e in q[3:5]); bounds.append((max(low, -limit), min(high, limit)))
        return minimize(self.cost, start, args=(weight,), jac=True, bounds=bounds, method="L-BFGS-B").x

    def table(self, x):
        exp = lambda x, g: (rms((self.row(x) @ self.B)[self.at[g]]), float(np.sqrt(np.mean((self.row(x) @ self.B)[self.at[g]] ** 2 + float(self.row(x) @ self.K @ self.row(x)) * self.own[self.at[g]])))); o = np.zeros(self.n); return {g: (exp(o, g)[0], *exp(x, g)) for g in self.groups}


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folders = [Path(f) for f in sys.argv[2].split(",")]; o = sys.argv[4:]; limit = float(next((q[5:] for q in o if q.startswith("most=")), 1.2)); fixed = dict(q[4:].split("=") for q in o if q.startswith("fix:")); weight = {k: float(v) for k, v in (q[7:].split("=") for q in o if q.startswith("weight:"))}
    fit = Fit(design, load(folders), len(folders), "cross" in o); x = fit.best(limit, fixed, weight); t = fit.table(x); print(f"{len(fit.runs)} pictures of {fit.nets} nets; ridge {fit.lam}, squares {fit.sq}: {100 * fit.s:.1f} % of the spread explained, whole nets left out")
    if "quiet" not in o:
        print(f"{'group':14s}{'centre':>8s}{'best':>8s}{'expected':>10s}"); [print(f"{g:14s}{a:8.2f}{b:8.2f}{c:10.2f}") for g, (a, b, c) in t.items()]
    print(f"{'mean':14s}" + "".join(f"{np.mean([v[i] for v in t.values()]):{w}.2f}" for i, w in ((0, 8), (1, 8), (2, 10))))
    if "quiet" not in o:
        slope = np.sqrt(np.mean(fit.B[fit.ne : fit.ne + fit.n] ** 2, axis=1)); print(f"\n{'setting':32s}{'steps':>8s}{'from':>10s}{'to':>10s}{'strength':>10s}")
        for j in np.argsort(-np.abs(x)):
            q = fit.vary[fit.names[j]]; print(f"{fit.names[j]:32s}{x[j]:+8.2f}{plain(q, 0.0):10.4f}{plain(q, x[j]):10.4f}{slope[j]:10.2f}")
    Path(sys.argv[3]).write_text(json.dumps({n: plain(fit.vary[n], x[j]) for j, n in enumerate(fit.names)}))
