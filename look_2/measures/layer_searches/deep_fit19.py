"""The same for the deep layer: python deep_fit19.py DESIGN.json FOLDER OUT.json [most=1.2] [fix:NAME=VALUE ...] [weight:GROUP=W ...] [quiet]"""
import json, sys
from pathlib import Path
import numpy as np
import fit19
from fit19 import Fit
from fit14_parts import plain
from deep_fit import targets
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); o = sys.argv[4:]; limit = float(next((q[5:] for q in o if q.startswith("most=")), 1.2)); fixed = dict(q[4:].split("=") for q in o if q.startswith("fix:")); weight = {k: float(v) for k, v in (q[7:].split("=") for q in o if q.startswith("weight:"))}
    runs = []
    for p in sorted(Path(sys.argv[2]).glob("[0-9]*.json")):
        r = json.loads(p.read_text()); r["set"] = 0; r["net"] = (0, r["k"]); runs.append(r)
    names = list(design["vary"]); sys.modules["fit19"].coded.__doc__; fit = Fit({"vary": design["vary"]}, runs, 1, False, targets()); x = fit.best(limit, fixed, weight); t = fit.table(x); print(f"{len(runs)} runs; ridge {fit.lam}, squares {fit.sq}: {100 * fit.s:.1f} % explained")
    if "quiet" not in o:
        [print(f"{g:14s}{a:8.2f}{b:8.2f}{c:10.2f}") for g, (a, b, c) in t.items()]
    print(f"{'mean':14s}" + "".join(f"{np.mean([v[i] for v in t.values()]):{w}.2f}" for i, w in ((0, 8), (1, 8), (2, 10))))
    if "quiet" not in o:
        slope = np.sqrt(np.mean(fit.B[fit.ne : fit.ne + fit.n] ** 2, axis=1))
        for j in np.argsort(-np.abs(x)):
            q = fit.vary[fit.names[j]]; print(f"{fit.names[j]:32s}{x[j]:+8.2f}{plain(q, 0.0):10.4f}{plain(q, x[j]):10.4f}{slope[j]:10.2f}")
    Path(sys.argv[3]).write_text(json.dumps({n: plain(fit.vary[n], x[j]) for j, n in enumerate(fit.names)}))
