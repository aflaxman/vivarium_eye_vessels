"""Response surfaces of the cost statistics, the cost, its minimum and the bootstrap over pictures.

A surface belongs to one set, one kind of layout and one form. For every statistic k of the cost:

    rendered_k(picture i, point theta) - target_k(picture i) = a_ik + phi(theta) . beta_k + noise

with phi the monomials of the first and second degree in the form's free numbers, each scaled to -1 .. 1 over
its box. a_ik and beta_k come from least squares over the rows of the design (within pictures). The miss of the
form at theta is (mean_i a_ik + phi(theta) . beta_k) / SD_k, SD_k the spread of the statistic between the real
pictures of the fit part. The cost is the sum of the squared misses over the statistics and the sets; nothing
is weighted. The target is the real picture, or a planted truth rendered on the same layout.
"""
from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402

COST = {True: ("ridge_over_V", "ridge_beading_cv", "wide_grain_cv", "wide_edge_um", "V_over_W"), False: ("ridge_over_W", "ridge_beading_cv")}  # whole (a scan) or not (a region)
TOOL_OUT = fl.TOOL.parent / "out"


def real_rows(name: str) -> dict:
    """Statistics of the real pictures of a set by key (stage 1's files; AROMA: mine)."""
    path = (TOOL_OUT / "real__giarratano.jsonl") if name == "giarratano" else (fl.out_dir(name) / f"real__{name}.jsonl")  # scans: measured again by real_stats.py (stage 1's files lack wide_edge_um)
    return {r["key"]: r for r in fl.load_rows(path)}


def real_sd(name: str, stat: str) -> float:
    """SD of a statistic between the real pictures of the fit part."""
    values = np.array([r[stat] for r in real_rows(name).values() if r.get("part") == "fit" and r.get(stat) is not None and np.isfinite(r[stat])], dtype=float)
    return float(values.std(ddof=1))


LEVELS = (0, 1, 2)  # 0: first degree; 1: with the squares; 2: with the products as well


def features(u: np.ndarray, level: int = 2) -> np.ndarray:
    u = np.atleast_2d(u)
    cols = [u]
    if level >= 1:
        cols.append(u * u)
    if level >= 2:
        cols += [(u[:, a] * u[:, b])[:, None] for a, b in combinations(range(u.shape[1]), 2)]
    return np.concatenate(cols, axis=1)


def left_out_error(u: np.ndarray, pic: np.ndarray, y: np.ndarray, level: int) -> float:
    """Root mean square of what a polynomial of `level`, fitted within the other pictures, leaves of the rows of
    a picture (about that picture's own mean): the emulator's error on a picture it has not seen."""
    phi = features(u, level)
    ok = np.isfinite(y)
    pm, ym = np.zeros_like(phi), np.zeros_like(y)
    pics = [i for i in np.unique(pic) if (ok & (pic == i)).sum() >= 2]
    for i in pics:
        m = ok & (pic == i)
        pm[m], ym[m] = phi[m].mean(axis=0), y[m].mean()
    use = ok & np.isin(pic, pics)
    err = []
    for i in pics:
        train, test = use & (pic != i), use & (pic == i)
        beta = np.linalg.lstsq((phi - pm)[train], (y - ym)[train], rcond=None)[0]
        err.extend(((y - ym)[test] - (phi - pm)[test] @ beta).tolist())
    return float(np.sqrt(np.mean(np.square(err)))) if err else float("inf")


class Surface:
    def __init__(self, name: str, kind: str, form: str, target: str = "real", stats: tuple | None = None, rows: list | None = None, level: int | None = None):
        self.name, self.kind, self.form, self.target = name, kind, form, target
        self.device = fl.DEVICE[name]
        self.whole = name != "giarratano"
        self.stats = tuple(stats or COST[self.whole])
        self.dims = fl.dims_of(form, self.whole)
        self.box = fl.box_of(self.device, form)
        rows = fl.load_rows(fl.out_dir(name) / f"design__{name}__{kind}.jsonl") if rows is None else rows
        mine = [r for r in rows if r["form"] == form]
        self.keys = sorted({r["key"] for r in mine})
        if target == "real":
            real = real_rows(name)
            goal = {k: real[k] for k in self.keys}
        else:
            by: dict = {}
            for r in rows:
                if r["form"] == f"truth:{target}":
                    by.setdefault(r["key"], []).append(r)
            goal = {k: {s: float(np.mean([r[s] for r in by[k] if r.get(s) is not None])) if any(r.get(s) is not None for r in by[k]) else None for s in self.stats} for k in self.keys}
        self.sd = np.array([real_sd(name, s) for s in self.stats])
        index = {k: i for i, k in enumerate(self.keys)}
        u = np.array([[self.to_unit(d, r["theta"][d]) for d in self.dims] for r in mine])
        pic = np.array([index[r["key"]] for r in mine])
        n = len(self.keys)
        # per statistic: the degree of the polynomial that predicts left-out pictures best (rendered rows only:
        # the choice does not see the target), then the sums that the within-picture least squares needs
        self.level, self.left_out, self.A, self.b, self.phi_mean, self.q = [], [], [], [], [], []
        self.d_mean = np.full((len(self.stats), n), np.nan)
        self.rows_used = np.zeros(len(self.stats), dtype=int)
        self._y = []
        for s, stat in enumerate(self.stats):
            y = np.array([np.nan if r.get(stat) is None else float(r[stat]) for r in mine])
            errors = [left_out_error(u, pic, y, level) for level in LEVELS] if level is None else None
            lv = int(np.argmin(errors)) if level is None else int(level)
            self.level.append(lv)
            self.left_out.append([float(e / self.sd[s]) for e in errors] if errors else None)
            phi = features(u, lv)
            q = phi.shape[1]
            A, b, pmean = np.zeros((n, q, q)), np.zeros((n, q)), np.zeros((n, q))
            t = np.array([np.nan if goal[k].get(stat) is None else float(goal[k][stat]) for k in self.keys])
            d = y - t[pic]
            ok = np.isfinite(d)
            for i in range(n):
                m = ok & (pic == i)
                if m.sum() < 2:
                    continue
                pm, dm = phi[m].mean(axis=0), d[m].mean()
                pc_, dc = phi[m] - pm, d[m] - dm
                A[i], b[i], pmean[i], self.d_mean[s, i] = pc_.T @ pc_, pc_.T @ dc, pm, dm
                self.rows_used[s] += int(m.sum())
            self.A.append(A), self.b.append(b), self.phi_mean.append(pmean), self.q.append(q), self._y.append(y)
        self._rows = (u, pic)

    def to_unit(self, dim: str, value: float) -> float:
        lo, hi = self.box[dim]
        return 2.0 * (float(value) - lo) / (hi - lo) - 1.0

    def coefficients(self, weights: np.ndarray | None = None, ridge: float = 1e-6) -> tuple:
        """(a_bar[S], [beta_s]) under picture weights (None: every picture once)."""
        n = len(self.keys)
        w = np.ones(n) if weights is None else np.asarray(weights, dtype=float)
        a_bar, beta = np.zeros(len(self.stats)), []
        for s in range(len(self.stats)):
            have = np.isfinite(self.d_mean[s]) & (w > 0)
            if not have.any():  # a bootstrap draw without a picture that has this statistic (few scans; no wide vessel found): the statistic says nothing in this draw
                beta.append(np.zeros(self.q[s]))
                continue
            A = np.tensordot(w[have], self.A[s][have], axes=1) + ridge * np.eye(self.q[s])
            bs = np.linalg.solve(A, np.tensordot(w[have], self.b[s][have], axes=1))
            a = self.d_mean[s, have] - self.phi_mean[s][have] @ bs
            a_bar[s] = float((w[have] * a).sum() / w[have].sum())
            beta.append(bs)
        return a_bar, beta

    def miss(self, coef: tuple, theta: dict | np.ndarray, names: tuple | None = None) -> np.ndarray:
        """Misses in SDs between real pictures at the points `theta` (a dict of numbers, or an array (K, len(names))
        of numbers named by `names`): array (K, S)."""
        if isinstance(theta, dict):
            u = np.array([[self.to_unit(d, theta[d]) for d in self.dims]])
        else:
            col = {d: j for j, d in enumerate(names)}
            u = np.stack([2.0 * (theta[:, col[d]] - self.box[d][0]) / (self.box[d][1] - self.box[d][0]) - 1.0 for d in self.dims], axis=1)
        a_bar, beta = coef
        return np.stack([(a_bar[s] + features(u, self.level[s]) @ beta[s]) / self.sd[s] for s in range(len(self.stats))], axis=1)

    def residual_sd(self, coef: tuple) -> np.ndarray:
        """SD of what the surface leaves of the design rows, in SDs between real pictures, per statistic."""
        u, pic = self._rows
        out = []
        for s in range(len(self.stats)):
            y, phi = self._y[s], features(u, self.level[s])
            res = []
            for i in range(len(self.keys)):
                m = (pic == i) & np.isfinite(y) & np.isfinite(self.d_mean[s, i])
                if m.sum() >= 2:
                    res.extend(((y[m] - y[m].mean()) - (phi[m] - phi[m].mean(axis=0)) @ coef[1][s]).tolist())
            dof = max(1, len(res) - self.q[s] - len(self.keys))
            out.append(float(np.sqrt(np.sum(np.square(res)) / dof) / self.sd[s]))
        return np.array(out)


class Fit:
    """The joint fit of one form on one or more surfaces (the sets of a device) that share their numbers."""

    def __init__(self, surfaces: list[Surface], fixed: dict | None = None):
        self.surfaces = surfaces
        self.form = surfaces[0].form
        self.device = surfaces[0].device
        self.fixed = dict(fixed or {})
        dims: list = []
        for sf in surfaces:
            dims += [d for d in sf.dims if d not in dims]
        self.dims = tuple(dims)
        self.box = {d: next(sf.box[d] for sf in surfaces if d in sf.dims) for d in dims}
        self.free = tuple(d for d in dims if d not in self.fixed and d not in ("pairs", "dlum"))
        self.has_pairs = "pairs" in dims and "pairs" not in self.fixed

    def full(self, x: np.ndarray, pairs: float | None) -> tuple:
        """Points over all dims from points over the free ones."""
        x = np.atleast_2d(x)
        cols = []
        for d in self.dims:
            if d in self.free:
                cols.append(x[:, self.free.index(d)])
            elif d == "pairs" and self.has_pairs:
                cols.append(np.full(len(x), float(pairs)))
            elif d == "dlum":
                cols.append(np.full(len(x), float(self.fixed.get("dlum", 0.0))))
            else:
                cols.append(np.full(len(x), float(self.fixed[d])))
        return np.stack(cols, axis=1), self.dims

    def misses(self, coefs: list, x: np.ndarray, pairs: float | None) -> np.ndarray:
        theta, names = self.full(x, pairs)
        return np.concatenate([sf.miss(c, theta, names) for sf, c in zip(self.surfaces, coefs)], axis=1)

    def cost(self, coefs: list, x: np.ndarray, pairs: float | None) -> np.ndarray:
        return np.square(self.misses(coefs, x, pairs)).sum(axis=1)

    def least(self, coefs: list, pairs: float | None, rng: np.random.Generator, tries: int = 20000, polish: int = 3) -> tuple:
        lo = np.array([self.box[d][0] for d in self.free])
        hi = np.array([self.box[d][1] for d in self.free])
        x = lo + rng.random((tries, len(self.free))) * (hi - lo)
        c = self.cost(coefs, x, pairs)
        best_x, best_c = None, np.inf
        span = hi - lo
        for j in np.argsort(c)[:polish]:
            res = minimize(lambda z: float(self.cost(coefs, lo + np.clip(z, 0.0, 1.0) * span, pairs)[0]), (x[j] - lo) / span, method="L-BFGS-B", bounds=[(0.0, 1.0)] * len(self.free))
            if res.fun < best_c:
                best_c, best_x = float(res.fun), lo + np.clip(res.x, 0.0, 1.0) * span
        return best_x, best_c

    def solve(self, weights: list | None = None, rng: np.random.Generator | None = None, tries: int = 20000, polish: int = 3) -> dict:
        """The least cost per P and the P that the rule takes (the start value unless another is lower by more
        than 1)."""
        rng = np.random.default_rng(1) if rng is None else rng
        coefs = [sf.coefficients(None if weights is None else w) for sf, w in zip(self.surfaces, weights or [None] * len(self.surfaces))]
        per = {}
        for pairs in (1.0, 2.0, 3.0) if self.has_pairs else (None,):
            x, c = self.least(coefs, pairs, rng, tries, polish)
            per[pairs] = (x, c)
        if self.has_pairs:
            start = float(fl.START_PAIRS[self.device])
            lowest = min(per, key=lambda p: per[p][1])
            chosen = lowest if per[start][1] - per[lowest][1] > 1.0 else start
        else:
            chosen, lowest = None, None
        x, c = per[chosen]
        theta = {d: float(v) for d, v in zip(self.free, x)}
        if self.has_pairs:
            theta["pairs"] = chosen
        return {"theta": theta, "cost": c, "x": x, "pairs": chosen, "pairs_lowest": lowest, "cost_by_pairs": {str(int(p)): per[p][1] for p in per} if self.has_pairs else None,
                "theta_by_pairs": {str(int(p)): {d: float(v) for d, v in zip(self.free, per[p][0])} for p in per} if self.has_pairs else None, "coefs": coefs}  # fmt: skip

    def report(self, boot: int = 200, seed: int = 7) -> dict:
        best = self.solve()
        coefs = best["coefs"]
        miss = self.misses(coefs, best["x"], best["pairs"])[0]
        names = [f"{sf.name}:{s}" for sf in self.surfaces for s in sf.stats]
        out = {"form": self.form, "device": self.device, "sets": [f"{sf.name} {sf.kind} ({len(sf.keys)} pictures, target {sf.target})" for sf in self.surfaces], "fixed": self.fixed, "free": list(self.free),
               "theta": self.readable(best["theta"]), "cost": best["cost"], "misses_in_sd": dict(zip(names, np.round(miss, 3).tolist())), "cost_by_pairs": best["cost_by_pairs"],
               "theta_by_pairs": {p: self.readable(t) for p, t in best["theta_by_pairs"].items()} if best["theta_by_pairs"] else None,
               "surface_residual_sd": dict(zip(names, np.round(np.concatenate([sf.residual_sd(c) for sf, c in zip(self.surfaces, coefs)]), 3).tolist())),
               "surface_degree": dict(zip(names, [("first degree", "with squares", "with squares and products")[lv] for sf in self.surfaces for lv in sf.level])),
               "surface_left_out_error_sd": dict(zip(names, [e for sf in self.surfaces for e in sf.left_out]))}  # fmt: skip
        if boot:
            rng = np.random.default_rng([20261203, seed])
            draws, pairs_drawn, costs = [], [], []
            for _ in range(boot):
                weights = [np.bincount(rng.integers(0, len(sf.keys), len(sf.keys)), minlength=len(sf.keys)).astype(float) for sf in self.surfaces]
                got = self.solve(weights, rng, tries=3000, polish=1)
                draws.append([self.readable(got["theta"])[d] for d in self.readable_names()])
                pairs_drawn.append(got["pairs_lowest"])
                costs.append(got["cost"])
            draws = np.array(draws)
            out["interval"] = {d: [float(np.percentile(draws[:, j], 2.5)), float(np.percentile(draws[:, j], 97.5))] for j, d in enumerate(self.readable_names())}
            out["interval_68"] = {d: [float(np.percentile(draws[:, j], 16)), float(np.percentile(draws[:, j], 84))] for j, d in enumerate(self.readable_names())}
            out["bootstrap_median"] = {d: float(np.median(draws[:, j])) for j, d in enumerate(self.readable_names())}
            out["at_the_box"] = {}
            for j, d in enumerate(self.readable_names()):
                lo, hi = self.readable_box(d)
                out["at_the_box"][d] = float(np.mean((draws[:, j] <= lo + 0.01 * (hi - lo)) | (draws[:, j] >= hi - 0.01 * (hi - lo))))
            if self.has_pairs:
                out["pairs_lowest_cost_share"] = {str(int(p)): float(np.mean(np.array(pairs_drawn) == p)) for p in (1.0, 2.0, 3.0)}
            out["bootstrap_cost_median"] = float(np.median(costs))
            out["boot"] = boot
        return out

    def readable_names(self) -> list:
        return [("B" if d == "lnb" else d) for d in self.free] + (["pairs"] if self.has_pairs else [])

    def readable(self, theta: dict) -> dict:
        return {("B" if d == "lnb" else d): (float(np.exp(v)) if d == "lnb" else float(v)) for d, v in theta.items()}

    def readable_box(self, name: str) -> tuple:
        if name == "B":
            return float(np.exp(self.box["lnb"][0])), float(np.exp(self.box["lnb"][1]))
        return self.box[name]

    def miss_at(self, theta: dict) -> dict:
        """Misses at a named point (B or lnb; missing numbers: fixed or default), every picture once."""
        t = dict(theta)
        if "B" in t:
            t["lnb"] = float(np.log(t.pop("B")))
        full = {**fl.DEFAULT, "pairs": float(fl.START_PAIRS[self.device]), **self.fixed, **t}
        out = {}
        for sf in self.surfaces:
            m = sf.miss(sf.coefficients(), {d: full[d] for d in sf.dims})[0]
            out.update({f"{sf.name}:{s}": float(v) for s, v in zip(sf.stats, m)})
        return out


def dump(obj: dict, path: Path) -> None:
    path.write_text(json.dumps(obj, indent=1, default=float) + "\n")
