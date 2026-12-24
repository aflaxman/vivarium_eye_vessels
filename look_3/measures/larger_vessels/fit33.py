"""The linear answer of the runs with every group: python fit33.py DESIGN.json FOLDER[,FOLDER] OUT.json [only=c:] [most=1.2] [fix:NAME=VALUE ...] [weight:GROUP=W ...] [quiet] [table]
Groups of numbers14, "cells about" and those of measure_runs.py."""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from fit18 import targets_15
from fit19 import Fit
from fit14_parts import coded, plain, rms


def targets_33():
    m, sd, groups = targets_15(); m, sd, groups = dict(m), dict(sd), [g for g in groups if g != "zone"]; t = json.load(open("/dev/shm/look2/prints_groups33.json"))
    for g in t: m[g], sd[g] = np.array(t[g]["mean"]), np.array(t[g]["sd"]); groups.append(g)
    if os.environ.get("SHIFT"):  # what a later step adds to every number is taken off the targets
        for g, v in json.load(open(os.environ["SHIFT"])).items():
            if g in m: m[g] = np.array(m[g], float) - np.array(v)
    return m, sd, groups


def load(folders):
    runs = []
    for i, f in enumerate(folders):
        for p in sorted(Path(f).glob("*_0.json")):
            q = p.with_name(p.stem + ".more.json")
            if not q.exists(): continue
            r, b = json.loads(p.read_text()), json.loads(q.read_text())
            if "failed" in b: continue
            th = p.with_name(p.stem + ".threads.json")
            if th.exists(): v = json.loads(th.read_text()); b["run on"] = v[1:7] + v[9:11]; b["at walls"] = v[11:14]
            r["numbers"].update(b); r["set"] = i; r["net"] = (i, r["k"]); runs.append(r)
    return runs


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folders = sys.argv[2].split(","); o = sys.argv[4:]; limit = float(next((q[5:] for q in o if q.startswith("most=")), 1.2)); only = next((q[5:] for q in o if q.startswith("only=")), None); fixed = dict(q[4:].split("=") for q in o if q.startswith("fix:")); weight = {k: float(v) for k, v in (q[7:].split("=") for q in o if q.startswith("weight:"))}
    if only: design = {**design, "vary": {n: v for n, v in design["vary"].items() if n.startswith(only)}}
    runs = load(folders); fit = Fit(design, runs, len(folders), False, targets_33()); x = fit.best(limit, fixed, weight); t = fit.table(x); print(f"{len(fit.runs)} pictures of {fit.nets} runs; ridge {fit.lam}, squares {fit.sq}: {100 * fit.s:.1f} % of the spread explained, runs left out")
    if "quiet" not in o: print(f"{'group':14s}{'centre':>8s}{'best':>8s}{'expected':>10s}"); [print(f"{g:14s}{a:8.2f}{b:8.2f}{c:10.2f}") for g, (a, b, c) in t.items()]
    print(f"{'mean':14s}" + "".join(f"{np.mean([v[i] for v in t.values()]):{w}.2f}" for i, w in ((0, 8), (1, 8), (2, 10))))
    if "quiet" not in o:
        slope = np.sqrt(np.mean(fit.B[fit.ne : fit.ne + fit.n] ** 2, axis=1)); print(f"\n{'setting':32s}{'steps':>8s}{'from':>10s}{'to':>10s}{'strength':>10s}")
        for j in np.argsort(-np.abs(x)): q = fit.vary[fit.names[j]]; print(f"{fit.names[j]:32s}{x[j]:+8.2f}{plain(q, 0.0):10.4f}{plain(q, x[j]):10.4f}{slope[j]:10.2f}")
    Path(sys.argv[3]).write_text(json.dumps({n: plain(fit.vary[n], x[j]) for j, n in enumerate(fit.names)}))
