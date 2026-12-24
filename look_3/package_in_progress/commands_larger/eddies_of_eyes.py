"""eddies_of_eyes.py [NAME=VALUE ...]: of the eleven eyes, with the numbers of the tree or with others: how many eddies the
drawn vessels have, how far they move the edge of the avascular zone and that of the nerve head, how far a row of the node
table is moved at the most, how long the map takes, and what comes to cross or ceases to (as numbers_of_documents.py counts it)."""
import sys
import time

import numpy as np
from common import EYES, eye
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, wiring
from vivarium_eye_vessels.vnv import capillary_anatomy as ca


def crossing(x, y, parent, one, other):
    ends = [(x[rows], y[rows], x[parent[rows]], y[parent[rows]]) for rows in (one, other)]
    i, j, _, _, at_x, at_y = ca._cross_points(*ends[0], *ends[1])
    return one[i], other[j], np.column_stack([at_x, at_y])


def of_one_type(x, y, parent, rows):
    i, j, at = crossing(x, y, parent, rows, rows)
    common = (parent[i] == j) | (parent[j] == i) | (parent[i] == parent[j]) | (i == j)
    some = (i < j) & ~common
    return at[some]


def beside(row, other, parent):
    if row == other:
        return True
    for one, two in ((row, other), (other, row)):
        up = one
        for _ in range(2):
            up = parent[up]
            if up == two or up < 0:
                break
        if up == two:
            return True
    return parent[row] == parent[other]


def number(text):
    parts = tuple(float(v) for v in text.split(","))
    return parts if len(parts) > 1 else parts[0]


params = {"side_trees": 1, **{a.split("=")[0]: number(a.split("=")[1]) for a in sys.argv[1:] if "=" in a}}
total = np.zeros(5, dtype=int)
for seed in EYES:
    state, nodes = eye(seed)
    try:
        plan = wiring.eye_plan(state, nodes, params)
    except ValueError as refusal:
        print(seed, "REFUSED", str(refusal)[:200])
        continue
    meander = wiring._meander(nodes, plan.layers, plan.params)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    begin = time.time()
    meander.moved(x, y)
    seconds = time.time() - begin
    turn = np.linspace(-np.pi, np.pi, 3600, endpoint=False)
    zone = plan.layers.zone_radius(turn)
    disc, radius = plan.anat["disc"], plan.anat["disc_radius"]
    moves = {}
    for name, at in (("zone", (zone * np.cos(turn), zone * np.sin(turn))), ("disc", (disc[0] + radius * np.cos(turn), disc[1] + radius * np.sin(turn)))):
        ex, ey = meander.eddied(*at)
        tx, ty = meander.turned(*at)
        off = np.hypot(ex - tx, ey - ty)
        out = (np.cos(turn), np.sin(turn))
        # inward or outward of the edge itself, by the eddies alone
        if name == "zone":
            before = np.hypot(tx, ty) - plan.layers.zone_radius(np.arctan2(ty, tx))
            after = np.hypot(ex, ey) - plan.layers.zone_radius(np.arctan2(ey, ex))
        else:
            before = np.hypot(tx - disc[0], ty - disc[1]) - radius
            after = np.hypot(ex - disc[0], ey - disc[1]) - radius
        moves[name] = (1e3 * off.max(), 1e3 * (after - before).min(), 1e3 * (after - before).max())
    table = plan.table
    parent, segment, vtype = (table[c].to_numpy() for c in ("parent", "segment", "vtype"))
    moved = table["x"].to_numpy(), table["y"].to_numpy()
    up = np.maximum(nodes["parent"].to_numpy()[segment], 0)
    step = plan.x[segment] - plan.x[up], plan.y[segment] - plan.y[up]
    long = np.maximum(step[0] ** 2 + step[1] ** 2, 1e-300)
    share = (moved[0] - plan.x[up]) * step[0] + (moved[1] - plan.y[up]) * step[1]
    share = np.where(table["node"].to_numpy() >= 0, 1.0, np.clip(share / long, 0.0, 1.0))
    plain = tuple(of[up] + share * (of[segment] - of[up]) for of in (x, y))
    hangs = np.flatnonzero(parent >= 0)
    rows = {kind: hangs[vtype[hangs] == kind] for kind in (ARTERY, VEIN)}
    same = [len(of_one_type(*at, parent, rows[kind])) for at in (plain, moved) for kind in (ARTERY, VEIN)]
    where = np.vstack([of_one_type(*moved, parent, rows[kind]) for kind in (ARTERY, VEIN)])
    a0, v0, at0 = crossing(*plain, parent, rows[ARTERY], rows[VEIN])
    a1, v1, at1 = crossing(*moved, parent, rows[ARTERY], rows[VEIN])
    there = np.column_stack(meander.moved(at0[:, 0], at0[:, 1]))
    left, went = set(range(len(at1))), 0
    found = cKDTree(at1).query_ball_point(there, 0.03) if len(at1) else [[] for _ in at0]
    for k in np.argsort([len(one) for one in found], kind="stable").tolist():
        fits = [m for m in found[k] if m in left and beside(a0[k], a1[m], parent) and beside(v0[k], v1[m], parent)]
        if fits:
            left.discard(fits[int(np.argmin(np.hypot(*(at1[fits] - there[k]).T)))])
        else:
            went += 1
    of = meander.eddies
    record = plan.drawn_record["meander"]
    total += (len(at0), went, len(left), same[0] + same[1], same[2] + same[3])
    print(
        f"{seed}: {len(of)} eddies, turns {of[:, 2].min(initial=0):.2f} to {of[:, 2].max(initial=0):.2f}, widths {of[:, 3].min(initial=9):.2f} to {of[:, 3].max(initial=0):.2f}; "
        f"zone moved by {moves['zone'][0]:.1f} um ({moves['zone'][1]:.1f} to {moves['zone'][2]:.1f} outward), disc by {moves['disc'][0]:.1f} ({moves['disc'][1]:.1f} to {moves['disc'][2]:.1f}); "
        f"farthest {record['farthest_mm']:.3f} mm, change {record['greatest_change']:.2f}; map {1e3 * seconds:.0f} ms; "
        f"a-v {len(at0)} went {went} came {len(left)}; one type before {same[:2]} after {same[2:]} {np.round(where, 2).tolist() if len(where) else ''}",
        flush=True,
    )
print("crossings a-v, went, came, one type before, after:", total.tolist())
