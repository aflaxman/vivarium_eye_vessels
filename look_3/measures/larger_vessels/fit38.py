"""The fit of fit33.py with the five groups of five_more.py and the neighbours: python fit38.py DESIGN.json FOLDER[,FOLDER] OUT.json [as fit33.py]"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from fit19 import Fit
from fit14_parts import coded, plain, rms
import fit33


def targets():
    m, sd, groups = fit33.targets_33(); groups = [g for g in groups if g not in ("run on", "at walls")]
    for g, v in json.load(open("/dev/shm/look2/prints_five.json")).items(): m[g], sd[g] = np.array(v["mean"]), np.array(v["sd"]); groups.append(g)
    t = json.load(open("/dev/shm/look2/prints_nb.json"))["neighbours"]; m["neighbours"], sd["neighbours"] = np.array(t["mean"]), np.array(t["sd"]); groups.append("neighbours")
    return m, sd, groups


def load(folders):
    runs = []
    for i, f in enumerate(folders):
        for p in sorted(Path(f).glob("*_0.json")):
            q, h = p.with_name(p.stem + ".more.json"), p.with_name(p.stem + ".five.json")
            nb = p.with_name(p.stem + ".nb.json")
            if not (q.exists() and h.exists() and nb.exists()): continue
            r, b = json.loads(p.read_text()), json.loads(q.read_text())
            if "failed" in b: continue
            r["numbers"].update(b); r["numbers"].update(json.loads(h.read_text())); r["numbers"].update(json.loads(nb.read_text())); r["set"] = i; r["net"] = (i, r["k"]); runs.append(r)
    return runs


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folders = sys.argv[2].split(","); o = sys.argv[4:]; limit = float(next((q[5:] for q in o if q.startswith("most=")), 1.2)); only = next((q[5:] for q in o if q.startswith("only=")), None); fixed = {k: float(v) for k, v in (q[4:].split("=") for q in o if q.startswith("fix:"))}; weight = {k: float(v) for k, v in (q[7:].split("=") for q in o if q.startswith("weight:"))}
    if only: design = {**design, "vary": {n: v for n, v in design["vary"].items() if n.startswith(only)}}
    runs = load(folders); fit = Fit(design, runs, len(folders), False, targets()); x = fit.best(limit, fixed, weight); t = fit.table(x); print(f"{len(fit.runs)} pictures of {fit.nets} runs; ridge {fit.lam}, squares {fit.sq}: {100 * fit.s:.1f} % of the spread explained, runs left out")
    if "quiet" not in o: print(f"{'group':14s}{'centre':>8s}{'best':>8s}{'expected':>10s}"); [print(f"{g:14s}{a:8.2f}{b:8.2f}{c:10.2f}") for g, (a, b, c) in t.items()]
    print(f"{'mean':14s}" + "".join(f"{np.mean([v[i] for v in t.values()]):{w}.2f}" for i, w in ((0, 8), (1, 8), (2, 10))))
    if "quiet" not in o:
        slope = np.sqrt(np.mean(fit.B[fit.ne : fit.ne + fit.n] ** 2, axis=1)); print(f"\n{'setting':32s}{'steps':>8s}{'from':>10s}{'to':>10s}{'strength':>10s}")
        for j in np.argsort(-np.abs(x)): q = fit.vary[fit.names[j]]; print(f"{fit.names[j]:32s}{x[j]:+8.2f}{plain(q, 0.0):10.4f}{plain(q, x[j]):10.4f}{slope[j]:10.2f}")
    Path(sys.argv[3]).write_text(json.dumps({n: plain(fit.vary[n], x[j]) for j, n in enumerate(fit.names)}))
