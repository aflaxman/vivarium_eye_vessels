"""Can a segment of the node table be named by the vessel type and the 1 um cell of the node of its row?
Reads the cached eyes of the prototype; writes nothing.

usage: python c06_segment_names.py CACHE SEED [SEED ...]
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np

cache = Path(sys.argv[1])
for seed in sys.argv[2:]:
    with open(cache / f"eye{seed}.pkl", "rb") as handle:
        state, nodes = pickle.load(handle)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    parent = nodes["parent"].to_numpy().astype(np.int64)
    vtype = nodes["vtype"].to_numpy().astype(np.int64)
    ci, cj = np.floor(x / 0.001).astype(np.int64), np.floor(y / 0.001).astype(np.int64)
    key = np.column_stack([vtype, ci, cj])
    _, counts = np.unique(key, axis=0, return_counts=True)
    seg = parent >= 0
    length = np.hypot(x[seg] - x[parent[seg]], y[seg] - y[parent[seg]])
    frac = np.minimum(np.abs(x / 0.001 - np.round(x / 0.001)), np.abs(y / 0.001 - np.round(y / 0.001)))
    print(f"eye {seed}: {len(x)} rows; (vessel type, 1 um cell of the node) shared by two or more rows: {int((counts > 1).sum())}; "
          f"segments: shortest {1e3 * length.min():.2f} um, median {1e3 * np.median(length):.1f} um, longest {1e3 * length.max():.1f} um; "
          f"nearest a coordinate of a node comes to a border of its cell: {frac.min():.2e} um")
