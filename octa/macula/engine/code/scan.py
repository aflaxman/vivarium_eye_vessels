"""Grow the eyes of one variant with the copy of the engine and measure them near the macula.

    py.sh code/scan.py VARIANT.json [--seeds 6001,6002] [--keep] [--force]

VARIANT.json: {"name": ..., "plexus": {...}, "geometry": {...}, "note": ...}. The result is
work/scan/<name>.json: per eye the numbers of macstats.measure, the steps of development and the seconds of
growth. Resumable: an eye that is in the result is not grown again. With --keep the growth state and the node
table of every eye are kept under work/eyes/<name>/eye<seed>.pkl in the form the bed generator's grow.py reads.
One process, one eye at a time.
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import macstats as M  # noqa: E402
from vivarium_eye_vessels.retina import network, plexus  # noqa: E402

assert str(HERE / "src") in plexus.__file__, plexus.__file__


def grow(seed: int, variant: dict, keep_dir: Path | None = None):
    path = keep_dir / f"eye{seed}.pkl" if keep_dir else None
    if path is not None and path.exists():
        with open(path, "rb") as handle:
            state, nodes = pickle.load(handle)
        return state, nodes, 0.0
    # the node table alone, kept by an earlier run (work/nodes/<name>/): measured again without growing
    slim = HERE / "work" / "nodes" / variant["name"] / f"eye{seed}.pkl"
    if path is None and slim.exists():
        with open(slim, "rb") as handle:
            return pickle.load(handle)
    start = time.time()
    network.geometry.parameters(variant.get("geometry") or None)
    state = plexus.run(seed, variant.get("plexus") or None)
    nodes = network.vessel_network(state, seed, variant.get("geometry") or None)
    seconds = time.time() - start
    slim.parent.mkdir(parents=True, exist_ok=True)
    with open(slim, "wb") as handle:
        small = {k: state[k] for k in ("step", "shared_edges_left") if k in state}
        small["pts"] = np.zeros((len(state["pts"]), 0))
        small["root_flow"] = float(state["trees"][1].flow[state["trees"][1].root])
        small["refine_moved"] = state.get("refine_moved")
        pickle.dump((small, nodes, seconds), handle)
    if path is not None:
        kept = dict(state)
        kept.pop("rng", None)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as handle:
            pickle.dump((kept, nodes), handle)
    return state, nodes, seconds


def run(variant_path: str, seeds: list[int], keep: bool = False, force: bool = False) -> None:
    variant = json.loads(Path(variant_path).read_text())
    name = variant["name"]
    out_path = HERE / "work" / "scan" / f"{name}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result = json.loads(out_path.read_text()) if out_path.exists() and not force else {"variant": variant, "eyes": {}}
    result["variant"] = variant
    for seed in seeds:
        if str(seed) in result["eyes"]:
            continue
        state, nodes, seconds = grow(seed, variant, HERE / "work" / "eyes" / name if keep else None)
        numbers = M.measure(nodes)
        numbers["steps"] = int(state["step"])
        numbers["seconds_growth"] = round(seconds, 1)
        numbers["shared_edges_left"] = int(state.get("shared_edges_left", -1))
        numbers["sites"] = int(len(state["pts"]))
        numbers["total_demand"] = float(state["root_flow"] if "root_flow" in state else state["trees"][1].flow[state["trees"][1].root])
        moved = state.get("refine_moved")
        if moved:
            numbers["refine_moved_first_round"] = int(moved[1][0] + moved[2][0])
            numbers["refine_moved_last_round"] = int(moved[1][-1] + moved[2][-1])
        result["eyes"][str(seed)] = numbers
        out_path.write_text(json.dumps(result) + "\n")
        print(f"{name} eye {seed}: {numbers['steps']} steps, {seconds:.0f} s; rows on 1.2 mm {numbers['rows_on_1.2']} "
              f"(>=15: {numbers['rows_on_1.2_ge15']}, >=20: {numbers['rows_on_1.2_ge20']}, >=25: {numbers['rows_on_1.2_ge25']}); supplying {numbers['supplying_n']}", flush=True)  # fmt: skip
    eyes = [result["eyes"][str(s)] for s in seeds if str(s) in result["eyes"]]
    result["summary"] = M.summary(eyes)
    out_path.write_text(json.dumps(result) + "\n")
    s = result["summary"]
    print(f"{name}: supplying {s['supplying_n']:.1f}; side branches per mm {s.get('side_branches_per_mm', float('nan')):.2f}; orders dropped {s.get('orders_dropped', float('nan')):.2f}; "
          f"rows on 0.6/0.8/1.0/1.2: {s['rows_on_0.6']:.1f}/{s['rows_on_0.8']:.1f}/{s['rows_on_1.0']:.1f}/{s['rows_on_1.2']:.1f}; steps {s['steps']:.0f}", flush=True)  # fmt: skip


def main() -> None:
    """Several variants one after the other in this one process (the engine is imported once, so the copy of
    the source may be edited for the next queue while this one runs)."""
    seeds = list(range(6001, 6009))
    if "--seeds" in sys.argv:
        seeds = [int(s) for s in sys.argv[sys.argv.index("--seeds") + 1].split(",")]
    for path in [a for a in sys.argv[1:] if a.endswith(".json")]:
        run(path, seeds, keep="--keep" in sys.argv, force="--force" in sys.argv)


if __name__ == "__main__":
    main()
