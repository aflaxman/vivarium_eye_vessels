"""Flow of a network by the solver and the boundary conditions of the capillary specification (5.4).

The solve is the anatomy judge's `round2/judging/anatomy/code/flow_solve.py`, run unchanged in a process
of its own (it writes one JSON file and, asked, the flow of every solved piece). What it does, in short:
every piece whose role index is 0 is a vessel of the node table and is not solved; every other piece is
solved (Poiseuille, in vivo viscosity, haematocrit 0.36); a node where a solved piece touches a drawn
vein holds the pressure of the venous tree there (18 mmHg at the disc, nominal flows); a node where one
touches a drawn artery receives the demand of the tissue that is nearer to it than to any other such
node. Its first case ("A: the specification") is read here.

rows(result)   the rows F3 to F8 of section 7 of the specification, and the pressure that the solve needs
               at the arterial roots beside the pressure that the arterial tree has there.
ways(...)      the way of the blood through the vessels that are not drawn, from the drawn artery it
               leaves to the drawn vein it enters, by the solved flow.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

import numpy as np

import mh_net as N
import mh_paths as P

CASE = "A: the specification (inflow given at every arterial root; lumens as saved)"
PARTICLES = 200_000


def solve(prefix: str | Path, out_dir: Path, name: str) -> tuple[dict, Path]:
    """Run the judge's solve on a network; returns its result and the file with the flow of every solved
    piece (`segment`, `flow` from a to b in mm3/s, `pressure` per node in mmHg; first case)."""
    net_meta = json.loads(Path(f"{prefix}.json").read_text())
    N.grown(int(net_meta["seed"]))  # so that the solve reads the eye from the harness's cache
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json, out_npz = out_dir / f"{name}__flow.json", out_dir / f"{name}__flow.npz"
    env = dict(os.environ, PYTHONPATH=f"{P.ENGINE}:{P.KIT}:{P.JUDGE_ANATOMY}", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", MPLBACKEND="Agg", SDL_VIDEODRIVER="dummy")
    command = ["nice", "-n", "15", P.PYTHON, str(P.JUDGE_ANATOMY / "flow_solve.py"), "harness", name, str(prefix), str(out_json), "--eye-cache", str(N.EYES), "--save-flow", str(out_npz)]
    start = time.time()
    done = subprocess.run(command, env=env, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"flow_solve.py failed:\n{done.stderr[-2000:]}")
    result = json.loads(out_json.read_text())
    result["seconds_of_the_process"] = round(time.time() - start, 1)
    return result, out_npz


def _get(block: dict, *keys, default=None):
    for key in keys:
        if not isinstance(block, dict) or key not in block:
            return default
        block = block[key]
    return block


def rows(result: dict) -> dict:
    """The numbers of the table from the judge's result (case A)."""
    case = result["cases"][CASE]
    near, ring = case["capillaries"]["within 0.75 mm of the fovea"], case["capillaries"]["ring 0.5 to 1.4 mm"]
    three = "three beds of the inner retina"
    speed = "red_cell_speed_mm_s (per vessel)"
    roots = case["arterial_roots"]
    out = {
        "F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel)": _get(near, three, "flow_pl_s (per vessel)", "mean"),
        "F3 speed of red cells there (mm/s): mean": _get(near, three, speed, "mean"),
        "F3 speed of red cells there (mm/s): median": _get(near, three, speed, "median"),
        "speed of red cells in the ring, three beds (mm/s): mean": _get(ring, three, speed, "mean"),
        "speed of red cells in the ring, three beds (mm/s): median": _get(ring, three, speed, "median"),
        "F6 speed in the deep bed over that in the two beds above": _get(ring, "speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)"),
        "F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean": _get(roots, "solved_pressure_mmhg (weighted by inflow)", "mean"),
        "F7 the same: highest": roots.get("highest_solved_pressure_mmhg"),
        "F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean": _get(roots, "tree_pressure_there_mmhg (weighted by inflow)", "mean"),
        "F7 share of arterial roots whose tree pressure lies below the solved one": roots.get("share_of_roots_whose_tree_pressure_lies_below_the_solved_one"),
        "F7 pressure from an arterial root to the nearest venous root, as solved (mmHg, weighted by inflow): mean": _get(roots, "solved_pressure_above_the_nearest_venous_root_mmhg (weighted by inflow)", "mean"),
        "F7 what the trees leave there (mmHg, weighted by inflow): mean": _get(roots, "what_the_trees_leave_there_mmhg: tree pressure less the nearest venous root (weighted by inflow)", "mean"),
        "F8 share of venous roots that give blood to the beds": _get(case, "venous_roots", "share_that_give_blood_to_the_bed"),
        "share of the length that is not drawn without a pressure (field proper)": _get(case, "not_solved", "share_of_the_length_not_drawn_in_the_field_proper"),
        "largest imbalance at a free node over its throughput": _get(case, "conservation", "largest_imbalance_over_throughput_at_a_free_node"),
        "arterial roots per mm2 of what is saved": _get(result, "roots", "arterial_per_mm2_of_what_is_saved"),
        "venous roots per mm2 of what is saved": _get(result, "roots", "venous_per_mm2_of_what_is_saved"),
        "blood flow of the eye (uL/min)": result.get("blood_flow_of_the_eye_ul_min"),
    }
    for bed in ("superficial", "intermediate", "deep"):
        out[f"F4 SD over mean of capillary speed per vessel, {bed} bed"] = _get(ring, bed, "sd_over_mean_of_speed_per_vessel")
        out[f"F5 share of the capillary length below a tenth of the mean speed, {bed} bed"] = _get(ring, bed, "share_of_length_below_a_tenth_of_the_mean_speed")
    return out


def ways(a: np.ndarray, b: np.ndarray, length: np.ndarray, flow: np.ndarray, on_artery: np.ndarray, particles: int = PARTICLES, seed: int = 20261203) -> dict:
    """The way of the blood through solved pieces (a, b, length in mm, flow from a to b; any unit).

    Blood enters where a solved piece leaves a node of a drawn artery (`on_artery`, per node) and is
    followed, piece by piece, down the flow: at a node it takes a piece that leaves with the share of that
    piece in what leaves the node, and it is taken out of the solved pieces with the share of what the
    node keeps (the blood that a drawn vein, or a cut of the field, takes there). `particles` ways are
    followed, spread over the arterial roots by their inflow (evenly, not at random) and steered by one
    seeded generator, so that the same network gives the same numbers. Returned, by share of the blood:
    median, mean, 95th and 99th percentile of the length of the way (mm); the mean way by the identity
    (sum of flow x length over the inflow), which the followed ways must give again; and the longest way
    down the flow whose every piece carries at least a millionth of the inflow (exact, by the order of
    the nodes down the flow)."""
    n = int(max(a.max(), b.max())) + 1 if len(a) else 0
    ok = np.isfinite(flow) & (np.abs(flow) > 0)
    a, b, length, q = a[ok], b[ok], length[ok], flow[ok]
    tail, head, w = np.where(q > 0, a, b), np.where(q > 0, b, a), np.abs(q)
    out_sum = np.bincount(tail, w, n)
    in_sum = np.bincount(head, w, n)
    on_artery = np.asarray(on_artery, bool)[:n] if len(on_artery) >= n else np.r_[on_artery, np.zeros(n - len(on_artery), bool)]
    inflow = np.where(on_artery, np.maximum(out_sum - in_sum, 0.0), 0.0)
    total = float(inflow.sum())
    if total <= 0:
        return {"note": "no blood enters from a drawn artery"}
    kept = np.maximum(in_sum + inflow - out_sum, 0.0)  # what a node takes out of the solved pieces
    order = np.argsort(tail, kind="stable")
    tail_s, head_s, w_s, len_s = tail[order], head[order], w[order], length[order]
    first = np.searchsorted(tail_s, np.arange(n + 1))
    cum = np.cumsum(w_s)
    before = np.r_[0.0, cum][first[:-1]]  # cumulated flow before the first piece that leaves each node
    # where the ways start: evenly over the cumulated inflow of the roots
    roots = np.flatnonzero(inflow > 0)
    edges = np.cumsum(inflow[roots])
    at = roots[np.minimum(np.searchsorted(edges, (np.arange(particles) + 0.5) / particles * total), len(roots) - 1)]
    rng = np.random.default_rng(seed)
    gone = np.zeros(particles)
    alive = np.ones(particles, bool)
    lost = 0
    for _ in range(100_000):
        idx = np.flatnonzero(alive)
        if len(idx) == 0:
            break
        node = at[idx]
        leaves = out_sum[node] + kept[node]
        target = rng.random(len(idx)) * leaves
        j = np.searchsorted(cum, before[node] + target, side="right")
        takes = (target < out_sum[node]) & (j < first[node + 1])
        j = np.minimum(j, len(cum) - 1)
        stuck = ~takes & (kept[node] <= 0)
        lost += int(stuck.sum())
        gone[idx[stuck]] = np.nan
        alive[idx[~takes]] = False
        moved = idx[takes]
        gone[moved] += len_s[j[takes]]
        at[moved] = head_s[j[takes]]
    done = gone[np.isfinite(gone)]
    result = {
        "median_mm": float(np.median(done)), "mean_mm": float(done.mean()), "p95_mm": float(np.quantile(done, 0.95)), "p99_mm": float(np.quantile(done, 0.99)), "longest_followed_mm": float(done.max()),
        "mean_by_the_identity_mm": float((w * length).sum() / total) if total else float("nan"), "ways_followed": int(len(done)), "ways_lost": int(lost), "arterial_roots_with_inflow": int(len(roots)),
    }  # fmt: skip
    # the longest way down the flow: nodes from the end of the flow upwards
    floor = 1e-6 * total
    big = w >= floor
    tb, hb, lb = tail[big], head[big], length[big]
    longest = np.zeros(n)
    indeg = np.bincount(tb, minlength=n)  # pieces that still have to be settled below a node
    by_head = np.argsort(hb, kind="stable")
    head_first = np.searchsorted(hb[by_head], np.arange(n + 1))
    ready = list(np.flatnonzero(indeg == 0))
    settled = 0
    while ready:
        node = ready.pop()
        settled += 1
        for e in by_head[head_first[node] : head_first[node + 1]]:  # pieces that end in this node
            t = tb[e]
            longest[t] = max(longest[t], lb[e] + longest[node])
            indeg[t] -= 1
            if indeg[t] == 0:
                ready.append(t)
    result["longest_mm"] = float(longest[roots].max())
    result["nodes_in_a_ring_of_flow"] = int(n - settled)
    return result


def ways_of_a_network(net: N.Net, flow_file: Path) -> dict:
    """`ways` for the flow that `solve` saved (the judge's reading: a drawn piece has role index 0)."""
    with np.load(flow_file) as z:
        seg, q = z["segment"], z["flow"]
    tree = net.role == 0
    on_artery = np.zeros(len(net.nodes), bool)
    art = tree & (net.kind == 1)
    on_artery[net.a[art]] = on_artery[net.b[art]] = True
    return ways(net.a[seg], net.b[seg], net.len3[seg], q, on_artery)
