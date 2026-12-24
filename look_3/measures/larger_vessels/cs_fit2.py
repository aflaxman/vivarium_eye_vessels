"""What the camera runs say of both pictures: python cs_fit.py DESIGN.json FOLDER OUT.json [most=1.2] [ring=W] [fix:NAME=VALUE] [quiet]"""
import json, os, sys, warnings; warnings.filterwarnings("ignore")
os.environ.setdefault("OMP_NUM_THREADS", "1"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
import deep_fit, deep_more
from fit14_parts import coded, plain
from ring_table import row, C
UP = [C + "/look10_reader_kit/real/real_1.png", C + "/look10_reader_kit/real/real_2.png", C + "/controls_19/terheyden.png", C + "/controls_19/zheng.png", C + "/controls_19/kawai_panel_a.png"]; DEEP = [C + f"/controls_deep/{n}.png" for n in ("sacconi", "singer", "zheng", "terheyden")]


def rings(p, k):
    """The level of the grain, its rise from ring to ring against that level, and the way it lies."""
    r = np.array(row(p, k), float); v, lie = r[:-1], r[-1]; mean = np.nanmean(v[:4]); return np.concatenate([[np.log(mean)], v / mean, [lie]])


def ring_targets(k, floor):
    keep = Path(f"/dev/shm/look2/ring_targets_{k}.json")
    if not keep.exists():
        R = np.array([rings(p, k) for p in (UP if k == "up" else DEEP)]); keep.write_text(json.dumps([np.nanmean(R, 0).tolist(), np.maximum(np.nanstd(R, 0, ddof=1), floor).tolist()]))
    return [np.array(v) for v in json.loads(keep.read_text())]


def load(folder):
    f = Path(folder); runs = []
    for p in sorted(f.glob("r*_*.x.txt"), key=lambda p: int(p.name.split("_")[0][1:])):
        n = p.name[: -len(".x.txt")]; d = Path(str(f) + "_deep") / f"{n}.json"
        if not d.exists(): continue
        r = f / f"{n}.more2.json"
        if not r.exists(): r.write_text(json.dumps({"rings": rings(f / f"{n}_deep.png", "deep").tolist(), **deep_more.more(str(f / f"{n}.png"), str(f / f"{n}_deep.png"))}))
        runs.append({"k": int(n.split("_")[0][1:]), "eye": n.split("_")[1], "x": json.loads(p.read_text()), "deep": {**json.loads(d.read_text())["numbers"], **json.loads(r.read_text())}})
    return runs


def targets():
    M, S, G = deep_fit.targets(); G = [q for q in G if q != "length"]; M["rings"], S["rings"] = ring_targets("deep", 0.03)
    for g, (a, b) in deep_more.targets().items(): M[g], S[g] = a, b; G.append(g)
    return {"deep": (M, S, G + ["rings"])}


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); vary, names = design["vary"], list(design["vary"]); o = sys.argv[4:]; limit = float(next((q[5:] for q in o if q.startswith("most=")), 1.2)); w_ring = float(next((q[5:] for q in o if q.startswith("ring=")), 2.0)); fixed = {k: float(v) for k, v in (q[4:].split("=") for q in o if q.startswith("fix:"))}
    runs = load(sys.argv[2]); T = targets(); eyes = sorted({r["eye"] for r in runs}); X = np.column_stack([coded(vary[n], [r["x"][n] for r in runs]) for n in names]); E = np.array([[float(r["eye"] == e) for e in eyes] for r in runs]); Y, at = [], {}
    for k in ("deep",):
        m, s, groups = T[k]
        for g in groups:
            y = (np.array([r[k].get(g, [np.nan] * len(m[g])) for r in runs], float) - m[g]) / s[g]; y = np.where(np.isfinite(y), y, np.nanmean(y, axis=0)); y = np.where(np.isfinite(y), y, 0.0); i = sum(a.shape[1] for a in Y); at[k, g] = slice(i, i + y.shape[1]); Y.append(np.clip(y, -10, 10))
    Y = np.concatenate(Y, 1); base = Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]; f = np.random.default_rng(0).permutation(len(runs)) % 8; best = None
    for lam in (1.0, 3.0, 10.0, 30.0):
        for sq in (10.0, 30.0, 100.0, 1000.0):
            A = np.concatenate([E, X, X**2 - 1.0], 1); pen = np.diag([1e-6] * len(eyes) + [lam] * len(names) + [sq] * len(names)); left = np.zeros_like(Y)
            for i in range(8): t = f == i; left[t] = Y[t] - A[t] @ np.linalg.solve(A[~t].T @ A[~t] + pen, A[~t].T @ Y[~t])
            s = 1 - (left**2).sum() / (base**2).sum()
            if best is None or s > best[0]: best = (s, lam, sq, np.linalg.solve(A.T @ A + pen, A.T @ Y))
    s, lam, sq, B = best; n = len(names); a, b, q = B[: len(eyes)].mean(0), B[len(eyes) : len(eyes) + n], B[len(eyes) + n :]; z = lambda x: a + x @ b + (x**2 - 1.0) @ q; weight = lambda g: w_ring if g[1] in ("rings", "under", "by r") else 1.0; share = {"up": 1.0, "deep": 1.0}
    cost = lambda x: sum(share[g[0]] * weight(g) * np.sqrt(np.mean(np.clip(z(x)[i], -8, 8) ** 2) + 1e-4) for g, i in at.items()) + 0.15 * float((x**2).sum())
    lo, hi = [], []
    for j, nm in enumerate(names):
        q5 = vary[nm]; l, h = (float(coded(q5, max(e, 1e-9) if q5[0] == "log" else e)) for e in q5[3:5]); l, h = max(l, -limit), min(h, limit)
        if nm in fixed: l = h = float(coded(q5, fixed[nm]))
        lo.append(l); hi.append(h)
    x = min((minimize(cost, np.clip(st, lo, hi), bounds=list(zip(lo, hi)), method="L-BFGS-B") for st in [np.zeros(n)] + [np.random.default_rng(i).normal(size=n) * 0.6 for i in range(4)]), key=lambda r: r.fun).x
    print(f"{len(runs)} runs; ridge {lam}, squares {sq}: {100 * s:.1f} % of the spread explained, left out"); r_ = lambda x, i: float(np.sqrt(np.mean(np.clip(z(x)[i], -8, 8) ** 2)))
    if "quiet" not in o:
        for (k, g), i in at.items(): print(f"{k:5s}{g:14s}{r_(np.zeros(n), i):7.2f}{r_(x, i):7.2f}")
    for k in ("deep",): v = [(r_(np.zeros(n), i), r_(x, i)) for g, i in at.items() if g[0] == k]; print(k, "mean", np.round(np.mean(v, 0), 3))
    slope = np.sqrt(np.mean(b**2, axis=1)); [print(f"{nm:12s}{x[j]:+6.2f}{plain(vary[nm], 0.0):10.4f}{plain(vary[nm], x[j]):10.4f}   strength {slope[j]:.2f}") for j, nm in enumerate(names)]
    Path(sys.argv[3]).write_text(json.dumps({nm: plain(vary[nm], x[j]) for j, nm in enumerate(names)}))
