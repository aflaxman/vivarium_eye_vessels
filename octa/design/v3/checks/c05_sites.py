"""The tissue sites of the rows of a node table: how a segment can be named without a row number.
Reads the cached eyes of the prototype (state, node table); writes nothing.

usage: python c05_sites.py CACHE SEED [SEED ...]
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
    parent = nodes["parent"].to_numpy().astype(np.int64)
    site = nodes["site"].to_numpy().astype(np.int64)
    vtype = nodes["vtype"].to_numpy().astype(np.int64)
    n = len(nodes)
    has_parent = parent >= 0
    children = np.bincount(parent[has_parent], minlength=n)
    print(f"eye {seed}: {n} rows, {int((~has_parent).sum())} roots, sites {len(state['pts'])}; rows without a site: {int((site < 0).sum())} "
          f"({int(((site < 0) & (children == 0)).sum())} of them terminals, {int(((site < 0) & (children >= 2)).sum())} forks, "
          f"{int(((site < 0) & ~has_parent).sum())} roots)")
    # the rule of 1.3: a row without a site takes the site of the first row with one on its way to the root
    named = site.copy()
    up = parent.copy()
    for _ in range(10000):
        todo = (named < 0) & (up >= 0)
        if not todo.any():
            break
        named[todo] = site[up[todo]]
        up[todo] = parent[up[todo]]
    seg = has_parent
    key = vtype[seg] * 10_000_000 + named[seg]
    _, counts = np.unique(key, return_counts=True)
    print(f"   segments (rows with a parent): {int(seg.sum())}; names (vessel type, site by the rule of 1.3) shared by two or more segments: "
          f"{int((counts > 1).sum())} (segments in them: {int(counts[counts > 1].sum())}); still without a site: {int((named[seg] < 0).sum())}")
    # how many rows carry one site (per vessel type)
    own = seg & (site >= 0)
    key2 = vtype[own] * 10_000_000 + site[own]
    _, c2 = np.unique(key2, return_counts=True)
    print(f"   rows with a site of their own: {int(own.sum())}; (vessel type, site) carried by two or more rows: {int((c2 > 1).sum())}")
    # runs of rows without a site between two rows with one: length of the runs
    run = np.zeros(n, np.int64)
    order = np.argsort(-np.array([0] * n))  # placeholder, not used
    depth = np.zeros(n, np.int64)
    cur = parent.copy()
    while (cur >= 0).any():
        depth[cur >= 0] += 1
        cur[cur >= 0] = parent[cur[cur >= 0]]
    for node in np.argsort(depth, kind="stable"):
        if site[node] < 0 and parent[node] >= 0:
            run[node] = run[parent[node]] + 1 if site[parent[node]] < 0 else 1
    print(f"   rows without a site in a row along a way to the root: longest run {int(run.max())}; rows by run length 1/2/3/4+: "
          f"{int((run == 1).sum())}/{int((run == 2).sum())}/{int((run == 3).sum())}/{int((run >= 4).sum())}")
    flow = nodes["flow"].to_numpy()
    print(f"   columns: {list(nodes.columns)}; flow min {flow[has_parent].min():.4f} max {flow.max():.2f}; attrs: {list(nodes.attrs)}")
