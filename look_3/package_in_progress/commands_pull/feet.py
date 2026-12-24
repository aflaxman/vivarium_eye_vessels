"""feet.py BUILD ...: what the feet of the branches of a build are, by the rule of the patch as it is."""
import pickle
import sys

import numpy as np

from vivarium_eye_vessels.retina import capillaries, interchange

for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    graph = build.graph
    of_trees = np.isin(graph.role, (*interchange.TREE_ROLES, *capillaries._ROLES_OF_SIDE_TREES))
    wide = np.flatnonzero(of_trees & (2.0 * graph.radius >= 0.009))
    count = np.bincount(np.r_[graph.a[wide], graph.b[wide]], minlength=len(graph.x))
    print(name, "pieces of trees and drawn", of_trees.sum(), "of 9 um", len(wide), "nodes by the pieces that meet there", np.bincount(count).tolist())
    deep = np.flatnonzero(of_trees & (graph.bed == 3) & (2.0 * graph.radius >= 0.009))
    c = np.bincount(np.r_[graph.a[deep], graph.b[deep]], minlength=len(graph.x))
    print("  of the deep bed: pieces", len(deep), "nodes by pieces", np.bincount(c).tolist())
    ties = np.flatnonzero(of_trees & (graph.role > 1) & (graph.bed == 1) & ~capillaries._of_side_trees(build))
    print("  pieces with the role of a side tree in the superficial bed that are none", len(ties))
    feet = capillaries._feet_of_branches(build)
    ratio = feet[:, 4]
    print("  feet", len(feet), "ratio", np.round(np.quantile(ratio, [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]), 3), "over .9", (ratio > 0.9).sum(), "over .97", (ratio > 0.97).sum(), "over .999", (ratio > 0.999).sum())
    # nodes with four or more
    for node in np.flatnonzero(count >= 4)[:12]:
        meet = np.flatnonzero(((graph.a == node) | (graph.b == node)) & of_trees)
        meet = meet[np.argsort(-graph.radius[meet])]
        far = np.where(graph.a[meet] == node, graph.b[meet], graph.a[meet])
        way = np.degrees(np.arctan2(graph.y[far] - graph.y[node], graph.x[far] - graph.x[node]))
        print("   node", node, "bed", graph.bed[meet].tolist(), "role", graph.role[meet].tolist(), "um", np.round(2000 * graph.radius[meet], 1).tolist(), "ways", np.round(way).tolist())
    # equal pairs at nodes with three
    same = 0
    for node in np.flatnonzero(count == 3):
        meet = np.flatnonzero(((graph.a == node) | (graph.b == node)) & of_trees & (2.0 * graph.radius >= 0.009))
        r = np.sort(graph.radius[meet])
        same += r[0] >= r[1]
    print("  nodes of three whose two thinnest are as wide", same)
