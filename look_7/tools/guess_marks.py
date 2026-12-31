"""guess_marks.py NAME=STATS.npz ... : the marks (mean of leaning and of the fine vessels, 0 to 100) that a model learned from the strict tests of the deep layer expects for new versions, from the numbers of all_stats.py. A guide for the
choice of what is tested next, never a result. Four models; a test that was left out was told with a rank correlation of about .8 and an error of 6 (30 Dec, 19 tests, marks 16 to 45)."""
import os, sys, warnings; sys.path[:0] = ["SCRATCH/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
import marks
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def table():
    data, names, R, ok, saved = marks.load(); mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); X, y, t = [], [], []
    for n, (rows, by, _) in data.items():
        per = {}
        for f, kind, rd, call, lean, fine in rows:
            if kind != "real": per.setdefault(f, []).append((lean + fine) / 2)
        for f, v in per.items(): X.append((by[f] - mu) / sd); y.append(np.mean(v)); t.append(n)
    X = np.clip(np.array(X), -6, 6); X[:, ~ok] = 0; return X, np.array(y), np.array(t), names, mu, sd, ok, R


def models():
    ridge = lambda: make_pipeline(StandardScaler(), RidgeCV(np.logspace(1, 6, 21)))
    return {"ridge abs": (ridge, np.abs), "ridge logq": (ridge, lambda z: np.log1p(z ** 2)), "ridge both": (ridge, lambda z: np.hstack([z, np.abs(z)])), "trees": (lambda: ExtraTreesRegressor(600, min_samples_leaf=3, max_features=.3, n_jobs=3, random_state=0), lambda z: z)}


if __name__ == "__main__":
    X, y, t, names, mu, sd, ok, R = table(); fitted = {m: (make().fit(f(X), y), f) for m, (make, f) in models().items()}; print(f"{'':14s}" + "".join(f"{m:>12s}" for m in fitted) + "        mean   distance"); out = []
    for a in ["saved=/dev/shm/d/fit/all_saved.npz"] + sys.argv[1:]:
        n, p = a.split("=", 1); s = np.load(p, allow_pickle=True); d = dict(zip(s["names"].tolist(), range(len(s["names"])))); z = np.clip((s["v"][:, [d[k] for k in names]] - mu) / sd, -6, 6); z[:, ~ok] = 0; g = [m.predict(f(z)).mean() for m, f in fitted.values()]
        out.append((n, g, np.sqrt((z.mean(0)[ok] ** 2).mean())))
    for n, g, q in ([out[0]] + sorted(out[1:], key=lambda x: -np.mean(x[1]))): print(f"{n:14s}" + "".join(f"{x:12.1f}" for x in g) + f"{np.mean(g):12.1f}{q:11.2f}")
