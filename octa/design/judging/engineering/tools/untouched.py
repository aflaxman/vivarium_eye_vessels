"""Does building a network leave the eye as it was?

    python untouched.py DESIGN [SEED]

The grown eye is loaded with its generator (eyes/eye<seed>_full.pkl), copied, and handed to the
prototype in memory. After the network of a 3 mm field at the fovea has been built the state is
compared with the copy, entry by entry: the generator of the engine (its bit generator state),
every array of the state and of the trees, the node table and its attrs, and numpy's global
generator. Writes <design>/logs/untouched.json.
"""

from __future__ import annotations

import copy
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent


def differences(a, b, path: str = "state") -> list[str]:
    out: list[str] = []
    if isinstance(a, np.random.Generator):
        if json.dumps(a.bit_generator.state, sort_keys=True, default=str) != json.dumps(b.bit_generator.state, sort_keys=True, default=str):
            out.append(f"{path}: the generator has moved")
        return out
    if isinstance(a, dict):
        if set(a) != set(b):
            out.append(f"{path}: entries {sorted(map(str, set(a) ^ set(b)))} added or removed")
        for k in a:
            if k in b:
                out += differences(a[k], b[k], f"{path}[{k!r}]")
        return out
    if isinstance(a, (list, tuple)):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} -> {len(b)}"]
        for i, (u, v) in enumerate(zip(a, b)):
            out += differences(u, v, f"{path}[{i}]")
        return out
    if isinstance(a, np.ndarray):
        same = a.shape == b.shape and a.dtype == b.dtype and (np.array_equal(a, b, equal_nan=True) if a.dtype.kind == "f" else np.array_equal(a, b))
        return [] if same else [f"{path}: array changed"]
    if isinstance(a, pd.DataFrame):
        same = a.equals(b) and list(a.columns) == list(b.columns)
        return ([] if same else [f"{path}: table changed"]) + differences(dict(a.attrs), dict(b.attrs), f"{path}.attrs")
    if hasattr(a, "__dict__"):
        return differences(vars(a), vars(b), path)
    try:
        same = bool(a == b) or (a != a and b != b)
    except Exception:
        same = False
    return [] if same else [f"{path}: {a!r} -> {b!r}"]


def main() -> None:
    design = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3011
    sys.path.insert(0, str(HERE / design / "proto"))
    with open(HERE / "eyes" / f"eye{seed}_full.pkl", "rb") as handle:
        state, table = pickle.load(handle)
    before_state, before_table = copy.deepcopy(state), copy.deepcopy(table)
    assert "rng" in state
    np.random.seed(12345)
    global_before = np.random.get_state()[1].copy(), np.random.get_state()[2]
    centre, side = (0.0, 0.0), 3.0
    if design == "mesh":
        import build

        nodes, segs, meta = build.make_network(seed, centre, side, eye=(state, table))
    elif design == "units":
        import assemble as A
        import plan

        plan.grown = lambda s: (state, table)  # the plan would read the eye from its cache
        plan.eye_plan.cache_clear()
        result = A.make(seed, centre, side, 0.6)
        nodes, segs = result["nodes"], result["segments"]
    elif design == "growth":
        import beds

        nodes, segs, meta = beds.Field(state, table, seed, centre, side).build()
    else:
        raise SystemExit(design)
    found = differences(before_state, state) + differences(before_table, table, "node_table")
    global_after = np.random.get_state()[1], np.random.get_state()[2]
    out = dict(
        design=design,
        seed=seed,
        segments=int(len(segs)),
        differences=found,
        state_and_node_table_untouched=not found,
        engine_generator_untouched=not any("generator" in d for d in found),
        numpy_global_generator_untouched=bool(np.array_equal(global_before[0], global_after[0]) and global_before[1] == global_after[1]),
    )
    (HERE / design / "logs" / "untouched.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
