"""Grow the eyes of the check, one after the other, and compare with the author's cached tables."""
import sys, time, pickle
from pathlib import Path
import numpy as np, pandas as pd
import chk_lib as L

AUTHOR = L.HERE.parent / "cache"
for seed in [int(s) for s in sys.argv[1:]]:
    timing = {}
    state, nodes = L.grow(seed, timing)
    line = f"seed {seed}: {len(state['pts'])} sites, {len(nodes)} nodes, step {state['step']}, shared_edges_left {state.get('shared_edges_left')}"
    if timing:
        line += f", growth {timing['growth_s']:.2f} s, geometry {timing['geometry_s']:.2f} s"
    theirs = AUTHOR / f"nodes_{seed}.parquet"
    if theirs.exists():
        other = pd.read_parquet(theirs)
        other = other.set_index("node") if "node" in other.columns else other
        same_shape = other.shape[0] == nodes.shape[0]
        same = same_shape and all(
            np.array_equal(other[c].to_numpy(), nodes[c].to_numpy()) for c in nodes.columns
        )
        line += f"; author's cached table identical: {same}"
        sp = AUTHOR / f"state_{seed}.pkl"
        if sp.exists():
            with open(sp, "rb") as f:
                st = pickle.load(f)
            st = st[0] if isinstance(st, tuple) else st
            same_state = np.array_equal(st["pts"], state["pts"]) and all(
                np.array_equal(st["trees"][v].par, state["trees"][v].par)
                and np.array_equal(st["trees"][v].flow, state["trees"][v].flow)
                for v in (1, 2)
            )
            line += f"; cached state identical: {same_state}"
    print(line, flush=True)
