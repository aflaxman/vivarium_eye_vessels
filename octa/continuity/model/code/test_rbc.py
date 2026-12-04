"""Tests of rbc.py on networks whose answer is known.

    python test_rbc.py [OUT.json]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rbc

checks = []


def check(name, got, want, tol):
    ok = bool(abs(got - want) <= tol)
    checks.append({"check": name, "got": float(got), "want": float(want), "tolerance": tol, "ok": ok})
    print(("ok   " if ok else "FAIL ") + f"{name}: {got:.6g} (want {want:.6g} +- {tol:g})")


def chain(points, pieces_per_mm=40):
    """Nodes along straight lines between `points`; returns list of xyz."""
    out = [np.array(points[0], float)]
    for p, q in zip(points[:-1], points[1:]):
        p, q = np.array(p, float), np.array(q, float)
        k = max(1, int(np.ceil(np.linalg.norm(q - p) * pieces_per_mm)))
        out += [p + (q - p) * (i + 1) / k for i in range(k)]
    return out


def build(vessels, flows_guess=None):
    """vessels: list of (points, radius_mm). Nodes are merged where vessels share an end point. Returns
    nodes, segments with role 3; the flow column is filled by `first_solve`."""
    key, xyz, rows = {}, [], []

    def node(p, shared):
        k = tuple(np.round(p, 9))
        if shared and k in key:
            return key[k]
        xyz.append(p)
        if shared:
            key[k] = len(xyz) - 1
        return len(xyz) - 1

    for v, (points, radius) in enumerate(vessels):
        pts = chain(points)
        ids = [node(pts[0], True)] + [node(p, False) for p in pts[1:-1]] + [node(pts[-1], True)]
        rows += [(ids[i], ids[i + 1], radius, v) for i in range(len(ids) - 1)]
    nodes = pd.DataFrame(np.array(xyz), columns=["x", "y", "depth"])
    seg = pd.DataFrame(rows, columns=["a", "b", "radius", "link"])
    seg["role"] = 3
    seg["flow"] = np.nan
    return nodes, seg


def first_solve(nodes, seg, inflow_at, drain_at, inflow=2e-5):
    """One haematocrit: inflow (mm^3/s) at the nodes `inflow_at`, pressure 0 at `drain_at`."""
    n = len(nodes)
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    length = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    g = rbc.hemo.conductance(seg["radius"].to_numpy(), length, rbc.H_FEED) * rbc.hemo.MMHG
    source = np.zeros(n)
    source[list(inflow_at)] = inflow
    fixed = np.zeros(n, bool)
    fixed[list(drain_at)] = True
    p, _ = rbc.hemo.solve(n, a, b, g, source, fixed, np.zeros(n))
    seg = seg.copy()
    seg["flow"] = g * (p[a] - p[b])
    nodes = nodes.copy()
    nodes["pressure"] = p
    return nodes, seg


def find(nodes, p):
    d = np.linalg.norm(nodes[["x", "y", "depth"]].to_numpy() - np.array(p, float), axis=1)
    return int(np.argmin(d))


def conservation(nodes, seg, out):
    """Largest imbalance of red cells at a node of the inside of the system, over the cells that pass it."""
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    m = out["in_system"]
    red = np.nan_to_num(out["flow"] * out["hd"])
    net = np.bincount(a[m], weights=red[m], minlength=len(nodes)) - np.bincount(b[m], weights=red[m], minlength=len(nodes))
    through = np.bincount(a[m], weights=np.abs(red[m]), minlength=len(nodes)) + np.bincount(b[m], weights=np.abs(red[m]), minlength=len(nodes))
    degree = np.bincount(np.r_[a[m], b[m]], minlength=len(nodes))
    inner = degree >= 2
    blood = np.bincount(a[m], weights=out["flow"][m], minlength=len(nodes)) - np.bincount(b[m], weights=out["flow"][m], minlength=len(nodes))
    inner &= np.abs(blood) < 1e-9 * np.maximum(through, 1e-30) + 1e-18
    return float(np.max(np.abs(net[inner]) / np.maximum(through[inner], 1e-30))) if inner.any() else 0.0


# 1. the laws themselves
check("human law at FQB 0.5, equal lumens", rbc.cell_share(0.5, 6, 6, 6, 0.4, "human"), 0.5, 1e-12)
check("human law at FQB 0.2", rbc.cell_share(0.2, 6, 6, 6, 0.4, "human"), 1 / (1 + np.exp(1.47 * np.log(4.0))), 1e-12)
check("human law is antisymmetric", rbc.cell_share(0.3, 5, 7, 6, 0.4, "human") + rbc.cell_share(0.7, 7, 5, 6, 0.4, "human"), 1.0, 1e-12)
check("rat law: no cells below X0 = 0.964 (1 - 0.3) / 6 = 0.112", rbc.cell_share(0.11, 6, 6, 6, 0.3, "rat"), 0.0, 0.0)
check("rat law: cells just above X0", float(rbc.cell_share(0.12, 6, 6, 6, 0.3, "rat") > 0), 1.0, 0.0)
check("rat refit: threshold 0.09 (1 - 0.3) / 6 = 0.0105", float(rbc.cell_share(0.011, 6, 6, 6, 0.3, "rat_refit") > 0) + float(rbc.cell_share(0.010, 6, 6, 6, 0.3, "rat_refit") == 0), 2.0, 0.0)
check("rat law is antisymmetric", rbc.cell_share(0.3, 5, 7, 6, 0.4, "rat") + rbc.cell_share(0.7, 7, 5, 6, 0.4, "rat"), 1.0, 1e-12)
check("Fahraeus ratio at 6.5 um and HD 0.36 (worked by hand: 0.7157)", float(rbc.fahraeus(6.5, 0.36)), 0.36 + 0.64 * (1 + 1.7 * np.exp(-0.415 * 6.5) - 0.6 * np.exp(-0.011 * 6.5)), 1e-12)

# 2. a symmetric fork: both daughters keep the feeding haematocrit under every law
r = 0.00325
sym = [([(0, 0, 0), (0.3, 0, 0)], r), ([(0.3, 0, 0), (0.6, 0.2, 0)], r), ([(0.3, 0, 0), (0.6, -0.2, 0)], r)]
nodes, seg = build(sym)
nodes, seg = first_solve(nodes, seg, [find(nodes, (0, 0, 0))], [find(nodes, (0.6, 0.2, 0)), find(nodes, (0.6, -0.2, 0))])
for law in ("human", "rat"):
    out = rbc.solve_network(nodes, seg, law)
    check(f"symmetric fork, {law}: spread of the haematocrit", float(np.nanmax(out["hd"]) - np.nanmin(out["hd"])), 0.0, 1e-9)
rep = rbc.reproduce(nodes, seg)
check("one haematocrit gives the given flows again (largest relative difference)", rep["largest"], 0.0, 1e-9)

# 3. an uneven fork: at the converged flows the law holds, cells are conserved, the short daughter is richer
uneven = [([(0, 0, 0), (0.3, 0, 0)], r), ([(0.3, 0, 0), (0.45, 0.1, 0)], r), ([(0.3, 0, 0), (1.5, -0.3, 0)], r)]
nodes, seg = build(uneven)
nodes, seg = first_solve(nodes, seg, [find(nodes, (0, 0, 0))], [find(nodes, (0.45, 0.1, 0)), find(nodes, (1.5, -0.3, 0))])
for law in ("human", "rat", "rat_refit"):
    out = rbc.solve_network(nodes, seg, law, rounds=200, tolerance=1e-9)
    link = seg["link"].to_numpy()
    q = np.array([np.abs(out["flow"][link == v]).mean() for v in range(3)])
    h = np.array([np.nanmean(out["hd"][link == v]) for v in range(3)])
    fqb = q[2] / (q[1] + q[2])
    want = rbc.cell_share(fqb, 6.5, 6.5, 6.5, h[0], law)
    check(f"uneven fork, {law}: share of the cells in the long daughter against the law at its share of the blood ({fqb:.3f})", q[2] * h[2] / (q[0] * h[0]), want, 2e-6)
    check(f"uneven fork, {law}: cells conserved at the fork", (q[1] * h[1] + q[2] * h[2]) / (q[0] * h[0]), 1.0, 1e-9)
    check(f"uneven fork, {law}: blood conserved at the fork", (q[1] + q[2]) / q[0], 1.0, 1e-9)
    check(f"uneven fork, {law}: the daughter with less blood has the lower haematocrit", float(h[2] < h[0] < h[1]), 1.0, 0.0)
    check(f"uneven fork, {law}: the flow is the same on all pieces of a vessel", float(max(np.ptp(np.abs(out["flow"][link == v])) for v in range(3)) / q[0]), 0.0, 1e-9)

# 4. a daughter below the threshold of the rat law carries plasma only; under the human law it keeps cells
skim = [([(0, 0, 0), (0.3, 0, 0)], r), ([(0.3, 0, 0), (0.35, 0.0, 0)], r), ([(0.3, 0, 0), (6.3, -0.3, 0)], r)]  # a daughter 120 times as long: below X0 even as plasma
nodes, seg = build(skim)
nodes, seg = first_solve(nodes, seg, [find(nodes, (0, 0, 0))], [find(nodes, (0.35, 0.0, 0)), find(nodes, (6.3, -0.3, 0))])
link = seg["link"].to_numpy()
out = rbc.solve_network(nodes, seg, "rat", rounds=200, tolerance=1e-9)
q = np.array([np.abs(out["flow"][link == v]).mean() for v in range(3)])
check("skimming, rat law: share of the blood in the long daughter is below X0", float(q[2] / q[0] < 0.964 * (1 - 0.4) / 6.5), 1.0, 0.0)
check("skimming, rat law: its haematocrit", float(np.nanmax(out["hd"][link == 2])), 0.0, 0.0)
check("skimming, rat law: the short daughter takes all cells", float(np.nanmean(out["hd"][link == 1]) * q[1] / (0.4 * q[0])), 1.0, 1e-9)
out = rbc.solve_network(nodes, seg, "human", rounds=200, tolerance=1e-9)
check("skimming, human law: the long daughter keeps cells", float(np.nanmean(out["hd"][link == 2]) > 0.02), 1.0, 0.0)

# 5. a ladder: two rails from one feeding vessel to one drain, with rungs between places of nearly equal pressure
rails = [([(0, 0, 0), (0.2, 0, 0)], r)]
xs = np.linspace(0.2, 1.4, 7)
top = [(0.2, 0, 0)] + [(x, 0.05, 0) for x in xs[1:-1]] + [(1.4, 0, 0)]
bottom = [(0.2, 0, 0)] + [(x, -0.05, 0) for x in xs[1:-1]] + [(1.4, 0, 0)]
for side in (top, bottom):
    rails += [([p, q_], r) for p, q_ in zip(side[:-1], side[1:])]
rungs = [([(x, 0.05, 0), (x + 0.013, -0.05, 0)], r) for x in xs[1:-2]] + [([(xs[-2], 0.05, 0), (xs[-2], -0.05, 0)], r)]
# the lower rail gets a node where a slanted rung lands
bottom2 = sorted({(0.2, 0.0)} | {(x, -0.05) for x in xs[1:-1]} | {(x + 0.013, -0.05) for x in xs[1:-2]} | {(1.4, 0.0)})
rails = [([(0, 0, 0), (0.2, 0, 0)], r)] + [([p, q_], r) for p, q_ in zip(top[:-1], top[1:])] + [([(p[0], p[1], 0), (q_[0], q_[1], 0)], r) for p, q_ in zip(bottom2[:-1], bottom2[1:])]
rails += [([(1.4, 0, 0), (1.6, 0, 0)], r)]
nodes, seg = build(rails + rungs)
nodes, seg = first_solve(nodes, seg, [find(nodes, (0, 0, 0))], [find(nodes, (1.6, 0, 0))])
link = seg["link"].to_numpy()
first_rung = len(rails)
out = rbc.solve_network(nodes, seg, "human", rounds=300, tolerance=1e-10)
rail_h = np.nanmean(out["hd"][link < first_rung])
rung_h = np.array([np.nanmean(out["hd"][link == v]) for v in range(first_rung, first_rung + len(rungs))])
rung_q = np.array([np.abs(out["flow"][link == v]).mean() for v in range(first_rung, first_rung + len(rungs))])
check("ladder, human law: every rung carries less than a tenth of the feeding flow", float(rung_q.max() / np.abs(out["flow"][link == 0]).mean() < 0.1), 1.0, 0.0)
check("ladder, human law: every rung has a lower haematocrit than the rails", float(rung_h.max() < rail_h), 1.0, 0.0)
check("ladder, human law: cells conserved at every inner node (largest imbalance over the cells that pass)", conservation(nodes, seg, out), 0.0, 1e-7)
out_rat = rbc.solve_network(nodes, seg, "rat", rounds=300, tolerance=1e-10)
rung_h_rat = np.array([np.nanmean(out_rat["hd"][link == v]) for v in range(first_rung, first_rung + len(rungs))])
check("ladder, rat law: rungs without cells are at least as many as under the human law", float((rung_h_rat == 0).sum() >= (rung_h == 0).sum()), 1.0, 0.0)
check("ladder, rat law: cells conserved at every inner node", conservation(nodes, seg, out_rat), 0.0, 1e-7)
check("ladder: all cells that enter leave (rat law)", float(np.abs(out_rat["flow"][link == len(rails) - 1]).mean() * np.nanmean(out_rat["hd"][link == len(rails) - 1]) / (np.abs(out_rat["flow"][link == 0]).mean() * 0.4)), 1.0, 1e-7)
print("rungs, human law: haematocrit", np.round(rung_h, 3), "share of the feeding flow", np.round(rung_q / np.abs(out["flow"][link == 0]).mean(), 4), "| rat law:", np.round(rung_h_rat, 3))

failed = [c for c in checks if not c["ok"]]
print(f"{len(checks) - len(failed)} of {len(checks)} checks pass")
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(json.dumps({"checks": checks, "passed": len(checks) - len(failed), "of": len(checks)}, indent=1) + "\n")
sys.exit(1 if failed else 0)
