"""Check C31: the name of a pathway by 1.3 (vessel type, tissue site of its terminal; a terminal without a site takes the
site of the first row with one on its way to the root; eye_plan raises if two pathways come to one name). Do two terminals of
an eye of the prototype come to one name? Reads the cached eyes; builds nothing."""
import os
import pickle
import sys
from collections import Counter

import numpy as np

for seed in sys.argv[1:]:
    state, nodes = pickle.load(open(f"{os.environ['REVIEW']}/work/cache/eye{seed}.pkl", "rb"))
    parent = nodes["parent"].to_numpy().astype(np.int64)
    site = nodes["site"].to_numpy().astype(np.int64)
    vtype = nodes["vtype"].to_numpy()
    children = np.bincount(parent[parent >= 0], minlength=len(parent))
    terminals = np.flatnonzero(children == 0)
    with_parent = terminals[parent[terminals] >= 0]
    names = []
    climbed = 0
    for tip in terminals:
        node = tip
        while site[node] < 0 and parent[node] >= 0:
            node = parent[node]
        climbed += int(node != tip)
        names.append((int(vtype[tip]), int(site[node])))
    count = Counter(names)
    twice = {k: v for k, v in count.items() if v > 1}
    proto_key = np.where(site[terminals] >= 0, site[terminals], terminals % len(state["pts"]))
    proto_twice = sum(v > 1 for v in Counter(zip(vtype[terminals].tolist(), proto_key.tolist())).values())
    print(f"eye {seed}: {len(nodes)} rows, {len(terminals)} rows without a child ({len(terminals) - len(with_parent)} of them without a parent), "
          f"{int((site[terminals] < 0).sum())} terminals without a site ({climbed} take the site of a row above); "
          f"names (vessel type, site) that two or more terminals come to: {len(twice)} (terminals in them: {sum(twice.values())}); "
          f"no site at all on the way to the root: {sum(1 for k in names if k[1] < 0)}; "
          f"the prototype's key (site, or row modulo sites) shared by two terminals of one type: {proto_twice}")
