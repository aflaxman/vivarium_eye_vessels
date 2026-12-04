"""The flow of one network before and after each rule (flow.py says what is solved and how).

    run.sh code/flow_rules.py PREFIX OUT.json RULE [RULE ...]

For every rule two solves. "given": the inflows of the node table at the arterial inlets, as for T0 (the
specification's conditions): what pressure the rule needs. "held": the arterial inlets held at the pressures
that T0 needed: what the beds get if the trees keep their pressure. Reported in the field proper:

twigs       arterial twigs below 15 um that lie in the field with base and tip: pressure at the base, at the
            tip and the fall between them (mmHg), the flow into the twig (pL/s), and the same for venous twigs
            (the fall is from tip to base);
capillaries of each bed: speed (mean over the lumen, mm/s) weighted by length: median, mean, SD over mean, share
            of the length slower than a tenth of the mean; flow of a capillary piece (pL/s), median;
inlets      pressure needed at the arterial inlets and the pressure that the arterial tree has there.
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

import eyes
import flow as F
import twigs as T


def _weighted(v: np.ndarray, w: np.ndarray) -> dict:
    ok = np.isfinite(v)
    v, w = v[ok], w[ok]
    if len(v) == 0:
        return {}
    order = np.argsort(v)
    cum = np.cumsum(w[order]) / w.sum()
    mean = float(np.average(v, weights=w))
    sd = float(np.sqrt(np.average((v - mean) ** 2, weights=w)))
    return {"median": float(v[order][np.searchsorted(cum, 0.5)]), "mean": mean, "sd_over_mean": sd / mean, "slow_share": float(w[v < 0.1 * mean].sum() / w.sum())}


def describe(net: T.Network, drawn15: T.Drawn, case: F.Case, side: float = 3.0) -> dict:
    seg, nodes = net.segments, net.nodes
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    length = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    inside = (np.abs(0.5 * (x[a] + x[b])) <= side / 2) & (np.abs(0.5 * (y[a] + y[b])) <= side / 2)
    out: dict = {"info": case.info}
    kind, bed = seg["kind"].to_numpy(), seg["bed"].to_numpy()
    is_drawn = np.zeros(len(seg), dtype=bool)
    is_drawn[drawn15.index] = True
    for level in (0, 1, 2, 3):
        pick = (kind == 3) & (bed == level) & inside & case.solved & ~is_drawn
        entry = _weighted(case.speed[pick], length[pick])
        entry["flow_pl_s_median"] = float(1e6 * np.nanmedian(np.abs(case.flow[pick]))) if pick.any() else float("nan")
        entry["pieces"] = int(pick.sum())
        out[f"bed{level}"] = entry
    # twigs below 15 um with base and tip in the field
    tree = drawn15.tree
    pw = drawn15.pathway
    rows = drawn15.row[pw]
    idx = drawn15.index[pw]
    base_of_piece = tree.base[rows]
    twigs = {}
    for k in range(len(idx)):
        entry = twigs.setdefault(int(base_of_piece[k]), {"pieces": []})
        entry["pieces"].append(k)
    table = []
    for base, entry in twigs.items():
        ks = np.array(entry["pieces"])
        r, piece = rows[ks], idx[ks]
        first = ks[(r == base)]
        if len(first) == 0:
            continue
        top = first[np.argmin(drawn15.t_par[pw][first])]
        if drawn15.t_par[pw][top] > 1e-6:
            continue  # the box cuts the twig above
        tips = ks[(tree.children[r] == 0) & (drawn15.t_child[pw][ks] > 1.0 - 1e-9)]
        if len(tips) == 0:
            continue
        far = tips[np.argmax(tree.s_end[rows[tips]])]
        if abs(tree.s_end[rows[far]] - (tree.to_tip[base] + tree.length[base])) > 1e-9:
            continue  # the farthest tip is not in the network
        node_base, node_tip = drawn15.par[pw][top], drawn15.child[pw][far]
        if not (abs(x[node_base]) <= side / 2 and abs(y[node_base]) <= side / 2 and abs(x[node_tip]) <= side / 2 and abs(y[node_tip]) <= side / 2):
            continue
        table.append((base, int(tree.vtype[base]), case.pressure[node_base], case.pressure[node_tip], abs(case.flow[idx[top]]), tree.to_tip[base] + tree.length[base]))
    table = np.array(table, dtype=float)
    out["twig_rows"] = [int(t) for t in table[:, 0]] if len(table) else []
    out["twig_values"] = table[:, 1:].tolist() if len(table) else []
    for vt, name in ((1, "arterial"), (2, "venous")):
        pick = table[table[:, 1] == vt] if len(table) else np.zeros((0, 6))
        pick = pick[np.isfinite(pick[:, 2]) & np.isfinite(pick[:, 3])]
        fall = (pick[:, 2] - pick[:, 3]) * (1.0 if vt == 1 else -1.0)
        q = lambda v, p: float(np.percentile(v, p)) if len(v) else float("nan")
        out[f"twigs_{name}"] = {"n": int(len(pick)), "pressure_base_median": q(pick[:, 2], 50), "pressure_tip_median": q(pick[:, 3], 50), "fall_median": q(fall, 50), "fall_p90": q(fall, 90), "fall_max": q(fall, 100), "flow_pl_s_median": q(1e6 * pick[:, 4], 50), "flow_pl_s_sum": float(1e6 * pick[:, 4].sum()), "length_um_median": q(1e3 * pick[:, 5], 50)}
    inl = case.inlets.drop_duplicates("node")
    ok = np.isfinite(inl["pressure"])
    out["inlets"] = {"n": int(len(inl)), "solved": int(ok.sum()), "pressure_needed_mean": float(inl["pressure"][ok].mean()), "pressure_needed_p90": float(np.percentile(inl["pressure"][ok], 90)), "pressure_needed_max": float(inl["pressure"][ok].max()), "tree_pressure_mean": float(inl["tree_pressure"][ok].mean()), "above_the_tree": float((inl["pressure"][ok] > inl["tree_pressure"][ok]).mean()), "flow_found_sum_pl_s": float(1e6 * inl["flow_found"][ok].sum())}
    return out


def main() -> None:
    prefix, out_path, rules = sys.argv[1], sys.argv[2], sys.argv[3:]
    net = T.load(prefix)
    eye = eyes.node_table(int(net.meta["seed"]))
    plan = F.Plan(eye, net.meta)
    result = {"prefix": prefix, "seed": int(net.meta["seed"]), "rules": {}}
    drawn15 = T.drawn_of(net, eye, 15.0)
    d20 = T.drawn_of(net, eye, 20.0)  # a rule keeps the rows of the tables: the pieces of the unchanged network serve every rule
    base_case = None
    for rule in ["T0"] + [r for r in rules if r != "T0"]:
        start = time.time()
        changed = T.apply(net, rule, eye)
        given = F.solve(changed, d20, plan)
        if rule == "T0":
            base_case = given
        held = F.solve(changed, d20, plan, hold=base_case)
        entry = {"given": describe(changed, drawn15, given), "held": describe(changed, drawn15, held), "seconds": round(time.time() - start, 1)}
        result["rules"][rule] = entry
        g, h = entry["given"], entry["held"]
        print(f"{rule:14s} given: art twigs n {g['twigs_arterial']['n']} fall {g['twigs_arterial']['fall_median']:.2f} (p90 {g['twigs_arterial']['fall_p90']:.1f}, max {g['twigs_arterial']['fall_max']:.1f}) mmHg; ven fall {g['twigs_venous']['fall_median']:.2f} (p90 {g['twigs_venous']['fall_p90']:.1f}); inlets need {g['inlets']['pressure_needed_mean']:.1f} (p90 {g['inlets']['pressure_needed_p90']:.1f}, max {g['inlets']['pressure_needed_max']:.1f}; tree {g['inlets']['tree_pressure_mean']:.1f}; above the tree {g['inlets']['above_the_tree']:.2f}); bed1 speed median {g['bed1']['median']:.3f} mean {g['bed1']['mean']:.3f} sd/mean {g['bed1']['sd_over_mean']:.2f} slow {g['bed1']['slow_share']:.3f} | held: inflow {h['inlets']['flow_found_sum_pl_s']:.0f} pL/s, bed1 median {h['bed1']['median']:.3f} mean {h['bed1']['mean']:.3f}, bed2 mean {h['bed2']['mean']:.3f}, bed3 mean {h['bed3']['mean']:.3f} | {entry['seconds']} s", flush=True)
    json.dump(result, open(out_path, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
