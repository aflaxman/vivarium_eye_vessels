"""Terminals without a tissue site, and whether the names of pathways by (vessel type, site) are unique
(specification 1.3: a terminal without a site takes the site of the first row with one on its way to the root;
eye_plan raises if two pathways come to one name). Read on the cached eyes of the prototype."""
import pickle
import sys

import numpy as np

CACHE = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/cache"
for seed in sys.argv[1:]:
    with open(f"{CACHE}/eye{seed}.pkl", "rb") as handle:
        state, nodes = pickle.load(handle)
    parent = nodes["parent"].to_numpy().astype(np.int64)
    site = nodes["site"].to_numpy().astype(np.int64)
    vtype = nodes["vtype"].to_numpy()
    n = len(nodes)
    children = np.bincount(parent[parent >= 0], minlength=n)
    terminal = np.flatnonzero((children == 0) & (parent >= 0))
    rootless = np.flatnonzero((children == 0) & (parent < 0))
    no_site = terminal[site[terminal] < 0]
    # the site of the first row with one on the way to the root
    named = site[terminal].copy()
    for k, t in enumerate(terminal):
        node = t
        while named[k] < 0 and parent[node] >= 0:
            node = parent[node]
            named[k] = site[node]
    key = vtype[terminal].astype(np.int64) * 10_000_000 + named
    values, counts = np.unique(key, return_counts=True)
    twice = values[counts > 1]
    print(f"eye {seed}: rows {n}, terminals {len(terminal)}, rows without child and parent {len(rootless)}, "
          f"terminals without a site {len(no_site)}, still without after the walk {int((named < 0).sum())}, "
          f"names shared by two terminals or more {len(twice)} (terminals in them {int(counts[counts > 1].sum())})")
    # sites used twice by terminals that HAVE a site
    with_site = terminal[site[terminal] >= 0]
    k2 = vtype[with_site].astype(np.int64) * 10_000_000 + site[with_site]
    v2, c2 = np.unique(k2, return_counts=True)
    print(f"   among terminals with a site of their own: names shared {int((c2 > 1).sum())}")
    # twigs: both readings of the definition
    def twig_len(reading):
        total = 0
        for t in terminal:
            node, count = t, 1
            if reading == "head":
                while parent[node] >= 0 and children[parent[node]] == 1 and parent[parent[node]] >= 0:
                    node = parent[node]; count += 1
            else:  # "every row whose parent has one child and is no root"
                up = parent[node]
                while up >= 0 and parent[up] >= 0 and children[parent[up]] == 1 and parent[parent[up]] >= 0:
                    node = up; up = parent[node]; count += 1
            total += count
        return total
    print(f"   rows on twigs: reading of the head {twig_len('head')}, reading of section 4 item 2 {twig_len('item')}")
