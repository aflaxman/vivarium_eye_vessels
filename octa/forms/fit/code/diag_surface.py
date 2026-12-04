"""How good is a surface? Leave-one-picture-out error of nested polynomial models, the noise between seeds, and
the prediction at the two planted points (which are not design points), per statistic, in SDs between real
pictures.   run.sh diag_surface.py SET KIND"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
import surface as sf  # noqa: E402
from run_design import TRUTHS  # noqa: E402

name, kind = sys.argv[1], sys.argv[2]
whole = name != "giarratano"
device = fl.DEVICE[name]
rows = fl.load_rows(fl.out_dir(name) / f"design__{name}__{kind}.jsonl")
stats = sf.COST[whole] + (("ridge_fwhm_um",) if not whole else ())


def feats(u, level):
    cols = [u]
    if level >= 1:
        cols.append(u * u)
    if level >= 2:
        cols += [(u[:, a] * u[:, b])[:, None] for a, b in combinations(range(u.shape[1]), 2)]
    return np.concatenate(cols, axis=1)


for form in fl.FORMS:
    mine = [r for r in rows if r["form"] == form]
    if not mine:
        continue
    dims = fl.dims_of(form, whole)
    box = fl.box_of(device, form)
    keys = sorted({r["key"] for r in mine})
    idx = {k: i for i, k in enumerate(keys)}
    u = np.array([[2 * (r["theta"][d] - box[d][0]) / (box[d][1] - box[d][0]) - 1 for d in dims] for r in mine])
    pic = np.array([idx[r["key"]] for r in mine])
    print(f"== {name} {kind} {form}: {len(mine)} rows, {len(keys)} pictures, dims {dims}")
    for stat in stats:
        y = np.array([np.nan if r.get(stat) is None else r[stat] for r in mine], dtype=float)
        sd = sf.real_sd(name, stat)
        ok = np.isfinite(y)
        out = []
        for level in (0, 1, 2):
            phi = feats(u, level)
            err = []
            for i in range(len(keys)):
                tr, te = ok & (pic != i), ok & (pic == i)
                if te.sum() < 2:
                    continue
                # within-picture least squares on the others
                pm = np.zeros_like(phi)
                ym = np.zeros_like(y)
                for j in range(len(keys)):
                    m = ok & (pic == j)
                    if m.any():
                        pm[m], ym[m] = phi[m].mean(axis=0), y[m].mean()
                beta = np.linalg.lstsq((phi - pm)[tr], (y - ym)[tr], rcond=None)[0]
                res = (y[te] - y[te].mean()) - (phi[te] - phi[te].mean(axis=0)) @ beta
                err.extend(res.tolist())
            out.append(float(np.sqrt(np.mean(np.square(err))) / sd))
        raw = np.sqrt(np.mean([np.var(y[ok & (pic == i)]) for i in range(len(keys)) if (ok & (pic == i)).sum() > 1])) / sd
        print(f"   {stat:18s} SD_real {sd:.4g}; spread of the design rows within a picture {raw:.2f} SD; left by linear {out[0]:.2f}, + squares {out[1]:.2f}, + products {out[2]:.2f} (leave one picture out)")
# noise between two seeds of a truth (regions have two seeds)
for label in ("A", "B"):
    tr = [r for r in rows if r["form"] == f"truth:{label}"]
    by = {}
    for r in tr:
        by.setdefault(r["key"], []).append(r)
    for stat in stats:
        d = [a[0][stat] - a[1][stat] for a in by.values() if len(a) == 2 and a[0].get(stat) is not None and a[1].get(stat) is not None]
        if d:
            print(f"   truth {label} {stat:18s} SD between two seeds of a picture {np.std(d) / np.sqrt(2) / sf.real_sd(name, stat):.2f} SD")
