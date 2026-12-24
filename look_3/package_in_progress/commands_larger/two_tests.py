"""two_tests.py: the small field of the eye 12 with its blood, on the tree as it is: which nodes of the solve keep the blood to less than 1e-7 of what passes through
them, and what lies inside the label of the avascular zone besides the free place that holds the fovea."""
import pickle
import sys
import time

import numpy as np
from scipy import ndimage

from common import eye
from vivarium_eye_vessels.retina import capillaries, interchange, wiring

state, table = eye(12)
begin_time = time.time()
np.seterr(all="raise")
layers = capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS)
params = {"side_trees": 1, "flow": True}
plan = wiring.eye_plan(state, table, params, layers)
nodes, segments, meta, grid = capillaries.network(state, table, (0.6137, -0.4051), 1.5, params, plan=plan)
np.seterr(all="warn")
print(f"built in {time.time() - begin_time:.0f} s, {len(nodes)} nodes, largest imbalance {meta['flow']['largest_imbalance']}")
from test_retina_capillaries_flow import CARRIES_BLOOD, HARDLY_A_LENGTH, KEPT, balance, ends_of, length_in_space

a, b, role = (segments[name].to_numpy() for name in ("a", "b", "role"))
leaving, through = balance(nodes, segments)
is_root = np.zeros(len(nodes), dtype=bool)
is_root[[root["node"] for root in meta["flow"]["roots"]]] = True
inner = (through > 1e-12) & ~is_root
share = np.zeros(len(nodes))
share[inner] = np.abs(leaving[inner]) / through[inner]
long = length_in_space(nodes, segments)
short = ends_of(len(nodes), a, b, (role != KEPT) & (long < HARDLY_A_LENGTH))
print("CARRIES_BLOOD", CARRIES_BLOOD, "HARDLY_A_LENGTH", HARDLY_A_LENGTH, "nodes at a piece shorter than that", int(short.sum()))
for node in np.argsort(-share)[:8].tolist():
    of = np.flatnonzero((a == node) | (b == node))
    print(f"  node {node}: out by {share[node]:.2e} of {through[node]:.2e}; short {bool(short[node])}; pieces {[(int(role[k]), float(np.round(1000 * long[k], 4))) for k in of]} um")

# the label of the zone
label = np.array(meta["avascular_zone"]["outline_mm"])
at = nodes[["x", "y"]].to_numpy()
size = 1 + int(np.abs(label).max() / 1e-3 + 20)
first, last = at[a], at[b]
near = (np.maximum(np.abs(first), np.abs(last)) < size * 1e-3).all(axis=1) & (first != last).any(axis=1)


def picture(p, along):
    steps = p[:, None] + np.linspace(0.0, 1.0, 81)[:, None] * along[:, None]
    column, row = (np.floor(steps / 1e-3).astype(int) + size).reshape(-1, 2).T
    seen = np.zeros((2 * size, 2 * size), dtype=bool)
    seen[row, column] = True
    return seen


vessels = picture(first[near], (last - first)[near])
line = picture(label, np.roll(label, -1, axis=0) - label)
parts, count = ndimage.label(~vessels)
free, inside = parts == parts[size, size], ndimage.binary_fill_holes(line)
besides = inside & ~free
print(f"label: {len(label)} points, inside {inside.sum()} um2, besides {besides.sum()}, of which no vessel {(besides & ~vessels).sum()}; farthest from the line {ndimage.distance_transform_edt(~line)[besides].max():.1f} um")
pockets, n = ndimage.label(besides & ~vessels)
for k in range(1, n + 1):
    row, column = np.nonzero(pockets == k)
    if len(row) < 60:
        continue
    x0, y0 = (column.mean() - size) * 1e-3, (row.mean() - size) * 1e-3
    print(f"  pocket {k}: {len(row)} um2 about ({x0:.4f}, {y0:.4f}), {np.ptp(column) + 1} by {np.ptp(row) + 1} um")
    middle = 0.5 * (first + last)
    close = np.flatnonzero(near & (np.hypot(*(middle - [x0, y0]).T) < 0.045))
    for piece in close.tolist():
        on_line = [bool((np.hypot(*(label - at[end]).T) < 1e-9).any()) for end in (a[piece], b[piece])]
        print(f"      piece {piece}: role {role[piece]}, bed {segments['bed'].iloc[piece]}, strand {segments['strand'].iloc[piece]}, nodes {a[piece]}-{b[piece]}, ({first[piece][0]:.4f}, {first[piece][1]:.4f}) to ({last[piece][0]:.4f}, {last[piece][1]:.4f}), ends on the label {on_line}")
with open("/dev/shm/larger_f/small_with_blood.pkl", "wb") as file:
    pickle.dump((nodes, segments, meta, grid), file, protocol=5)
