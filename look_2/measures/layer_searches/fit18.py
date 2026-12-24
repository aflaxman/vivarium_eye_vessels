"""What the runs of search15.py say, with what is not known of it held against a setting: a linear answer (with squares) of every number, and the settings at which the numbers are expected to lie nearest to the prints (the square of the mean and the variance of the answer there).
python fit15.py DESIGN.json FOLDER OUT.json [most=1.5] [table] [fix:NAME=VALUE ...] [weight:GROUP=W ...]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.optimize import minimize
from numbers14 import targets_14
from fit14_parts import coded, plain, rms
HERE = Path(__file__).resolve().parent; KEEP = HERE / "targets_cells.json"
if not KEEP.exists():
    from rim_cells import about_the_middle
    from PIL import Image
    C = HERE.parent; v = np.array([about_the_middle(np.asarray(Image.open(C / p).convert("L"))) for p in ("look10_reader_kit/real/real_1.png", "look10_reader_kit/real/real_2.png", "controls_19/terheyden.png", "controls_19/zheng.png")]); least = [1.5, 1.5, 1.5, .35, .35, .35, .25, .25, .3, .12, .14, .14, .03, .03, .025]; KEEP.write_text(json.dumps({"mean": v.mean(0).tolist(), "sd": np.maximum(v.std(0, ddof=1), least).tolist()}))


def targets_15():
    m, d, g = targets_14(); m, d, g = dict(m), dict(d), list(g); t = json.loads(KEEP.read_text()); m["cells about"], d["cells about"] = np.array(t["mean"]), np.array(t["sd"]); m["threads about"], d["threads about"] = np.array([15.0, 3.89, 26.3, 93.0, 16.4, 7.18, 21.95, 85.0]), np.array([1.5, 1.06, 5.3, 14.0, 1.3, 0.8, 2.9, 10.0]); m["wander"], d["wander"] = np.array([0.067, 0.0764, 0.0794, 0.1254, 0.1241]), np.array([0.015, 0.03, 0.026, 0.033, 0.03]); m["voids"], d["voids"] = np.array([78.6, 0.166, 13.5, 0.0385, 1.42, 0.0062, 0.03, 0.0004]), np.array([5.0, 0.0085, 2.0, 0.0055, 0.55, 0.0025, 0.10, 0.0007]); return m, d, g + ["cells about", "threads about", "wander", "voids"]


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); vary, names = design["vary"], list(design["vary"]); options = sys.argv[4:]; limit = float(next((o[5:] for o in options if o.startswith("most=")), 1.5)); fixed = dict(o[4:].split("=") for o in options if o.startswith("fix:")); weight = {k: float(v) for k, v in (o[7:].split("=") for o in options if o.startswith("weight:"))}
    mean, sd, groups = targets_15(); groups = [g for g in groups if g != "zone"]; runs = [json.loads(p.read_text()) for p in sorted(Path(sys.argv[2]).glob("*_?.json"))]; [r["x"].setdefault(n, v) for r in runs for n, v in (("p:line_steer_edge", 5.6), ("p:line_edge_mm", 0.105)) if n in names]; beside = json.loads((Path(sys.argv[2]) / "threads.json").read_text()); runs = [r for r, p in zip(runs, sorted(Path(sys.argv[2]).glob("*_?.json"))) if p.stem in beside and not r["numbers"].update({"threads about": beside[p.stem][4:12], "wander": beside[p.stem][12:17], "voids": beside[p.stem][17:25]})]
    if "table" in options:
        np.set_printoptions(linewidth=200, suppress=True); some = [r for r in runs if r["k"] < len(design["eyes"]) and all(abs(coded(vary[n], r["x"][n])) < 1e-6 for n in names)]; print(len(some), "pictures at the centre")
        for g in groups:
            y = np.nanmean([r["numbers"][g] for r in some], 0); print(f"{g:13s} rms {rms((y - mean[g]) / sd[g]):.2f}"); print("    prints ", np.round(mean[g], 3)) if len(y) < 16 else None; print("    centre ", np.round(y, 3)) if len(y) < 16 else None
        raise SystemExit
    eyes = sorted({r["eye"] for r in runs}); nets = np.array([r["k"] for r in runs]); X = np.column_stack([coded(vary[n], [r["x"][n] for r in runs]) for n in names]); E = np.array([[r["eye"] == e for e in eyes] for r in runs], float); Y, at = [], {}
    for g in groups:
        y = (np.array([r["numbers"].get(g, [np.nan] * len(mean[g])) for r in runs], float) - mean[g]) / sd[g]; y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0)); first = sum(a.shape[1] for a in Y); at[g] = slice(first, first + y.shape[1]); Y.append(np.clip(y, -12, 12))
    Y = np.concatenate(Y, 1); cross = [(names.index('c:border'), names.index(q)) for q in ('p:line_amount', 'c:noise.0.offset') if 'c:border' in names and q in names]; base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]; folds = [np.isin(nets, np.random.default_rng(0).permutation(np.unique(nets))[i::8]) for i in range(8)]; best = None
    for lam in (3.0, 10.0, 20.0, 40.0, 80.0):
        for sq in (30.0, 100.0, 300.0, 1000.0, 1e4):
            A = np.concatenate([E, X, X**2 - 1.0, *([X[:, [i]] * X[:, [j]] for i, j in cross])], 1); pen = np.array([1e-6] * len(eyes) + [lam] * len(names) + [sq] * len(names) + [sq] * len(cross)); left = np.zeros_like(Y)
            for f in folds:
                left[f] = Y[f] - A[f] @ np.linalg.solve(A[~f].T @ A[~f] + np.diag(pen), A[~f].T @ Y[~f])
            s = 1 - (left**2).sum() / (base**2).sum()
            if best is None or s > best[0]:
                best = (s, lam, sq, A, pen, (left**2).mean(0))
    s, lam, sq, A, pen, noise = best; K = np.linalg.inv(A.T @ A + np.diag(pen)); B = K @ (A.T @ Y); n = len(names); ne = len(eyes); print(f"{len(runs)} pictures of {len(np.unique(nets))} nets; ridge {lam}, squares {sq}: {100 * s:.1f} % of the spread explained, whole nets left out")
    cameras = len(runs) / len(np.unique(nets)); own = noise * np.where(True, cameras, 1.0)  # pictures of one net are not independent
    row = lambda x: np.concatenate([np.full(ne, 1.0 / ne), x, x**2 - 1.0, np.array([x[i] * x[j] for i, j in cross])]); use = [g for g in groups if weight.get(g, 1.0) > 0]

    def said(x):
        a = row(x); z = a @ B; v = float(a @ K @ a) * own; return z, v

    def cost(x):
        a = row(x); z = a @ B; Ka = K @ a; var = float(a @ Ka) * own; da = np.zeros((n, len(a))); da[np.arange(n), ne + np.arange(n)] = 1.0; da[np.arange(n), ne + n + np.arange(n)] = 2 * x
        for q, (i, j) in enumerate(cross):
            da[i, ne + 2 * n + q] += x[j]; da[j, ne + 2 * n + q] += x[i]
        dv = 2 * (da @ Ka); dz = da @ B; total, grad = 0.0, np.zeros(n)
        for g in use:
            i = at[g]; w = weight.get(g, 1.0); r = np.sqrt(np.mean(z[i] ** 2 + var[i]) + 1e-6); total += w * r; grad += w * ((dz[:, i] @ z[i]) + 0.5 * dv * own[i].sum()) / (len(z[i]) * r)
        return total, grad

    bounds, start = [], np.zeros(n)
    for j, name in enumerate(names):
        if name in fixed:
            v = float(coded(vary[name], float(fixed[name]))); bounds.append((v, v)); start[j] = v; continue
        low, high = (float(coded(vary[name], max(e, 1e-9) if vary[name][0] == "log" else e)) for e in vary[name][3:5]); bounds.append((max(low, -limit), min(high, limit)))
    x = minimize(cost, start, jac=True, bounds=bounds, method="L-BFGS-B").x; (z0, v0), (z1, v1) = said(np.zeros(n)), said(x); exp = lambda z, v, g: float(np.sqrt(np.mean(z[at[g]] ** 2 + v[at[g]])))
    print(f"{'group':14s}{'centre':>8s}{'best':>8s}{'expected':>10s}"); [print(f"{g:14s}{rms(z0[at[g]]):8.2f}{rms(z1[at[g]]):8.2f}{exp(z1, v1, g):10.2f}") for g in groups]; print(f"{'mean':14s}{np.mean([rms(z0[at[g]]) for g in use]):8.2f}{np.mean([rms(z1[at[g]]) for g in use]):8.2f}{np.mean([exp(z1, v1, g) for g in use]):10.2f}")
    slope = np.sqrt(np.mean(B[ne : ne + n] ** 2, axis=1)); print(f"\n{'setting':32s}{'steps':>8s}{'from':>10s}{'to':>10s}{'strength':>10s}")
    for j in np.argsort(-np.abs(x)):
        print(f"{names[j]:32s}{x[j]:+8.2f}{plain(vary[names[j]], 0.0):10.4f}{plain(vary[names[j]], x[j]):10.4f}{slope[j]:10.2f}")
    Path(sys.argv[3]).write_text(json.dumps({name: plain(vary[name], x[j]) for j, name in enumerate(names)}))
