"""crowns_at_a_border.py [--without] [--step MM] SEED ...: whether a line of the deep bed near the border of what a field saves can take its direction from another crown than the eye has
there. The border of a built box is laid as a straight line across the eye, on all four sides and at every STEP mm (0.25). What is saved ends 1.5 mm (halo) inside it. Within 0.05 mm
inside and 0.35 mm outside that end places every 0.02 mm are asked for the nearest wall of a crown within deep_line_sight: once with all crowns of the eye, and once with those that
the box has. As the package is now these are the crowns of the feet in the box as they stand in the eye. With --without the crowns of a box are grown as they were before, without the
feet outside it: then its outer crowns can be others. Printed are the runs of places, 0.1 mm long or more, where the two say another direction, by more than 5 degrees."""

import sys
import time

import numpy as np
from common import clock, eye
from crowns_as_before import feet_of_the_eye
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import bed_params, crowns

words = sys.argv[1:]
without = "--without" in words
step = float(words[words.index("--step") + 1]) if "--step" in words else 0.25
seeds = [int(w) for k, w in enumerate(words) if w.isdigit() and (k == 0 or words[k - 1] != "--step")]
p = bed_params.PARAMS
halo, sight, margin = p["halo"], p["deep_line_sight"], p["margin"]


def nearest(tree, wall, at):
    """How far places lie beyond the nearest wall, and the node of it (-1 beyond the sight): the first few nodes by their centres are asked."""
    far, node = tree.query(at, k=min(12, tree.n), distance_upper_bound=sight + 0.02)
    beyond = np.where(np.isfinite(far), far - wall[np.minimum(node, tree.n - 1)], np.inf)
    k = np.argmin(beyond, axis=1)
    rows = np.arange(len(at))
    there = beyond[rows, k] <= sight
    return np.where(there, beyond[rows, k], np.inf), np.where(there, node[rows, k], -1)


for seed in seeds:
    begin = time.time()
    names, x, y, may, lumen, rule = feet_of_the_eye(seed)
    whole = crowns.grow(names, x, y, may, lumen, rule)
    of_eye = np.column_stack([whole.x, whole.y])
    wall = 0.5 * whole.lumen
    trees = {"all": (cKDTree(of_eye), of_eye, wall)}
    axis_x, axis_y = eye(seed)[0]["params"]["fine_axes"]
    found = []
    asked = 0
    for axis, side in ((0, 1), (0, -1), (1, 1), (1, -1)):
        along = 1 - axis
        reach = (axis_x, axis_y)[axis]
        other_reach = (axis_x, axis_y)[along]
        for end in np.arange(-reach + 0.1, reach, step):
            # what is saved ends at `end`, the box `halo` beyond it
            box = end * side + halo  # in the direction of the side
            inside = side * np.column_stack([x, y])[:, axis] <= box
            if inside.all() or not inside.any():
                continue
            if without:
                close = inside & (side * np.column_stack([x, y])[:, axis] >= box - rule.apart)
                keep = np.flatnonzero(inside & ~close & (side * np.column_stack([x, y])[:, axis] >= box - rule.apart - halo - 1.0))
                near = np.flatnonzero(inside & (side * np.column_stack([x, y])[:, axis] >= box - 2.0 * rule.apart))
                if not close.any():
                    continue
                grown = crowns.grow(names[near], x[near], y[near], may, lumen, rule)
                of_close = np.isin(near[grown.foot], np.flatnonzero(close))
                of_kept = np.isin(whole.foot, keep)
                at = np.vstack([np.column_stack([grown.x, grown.y])[of_close], of_eye[of_kept]])
                its_wall = np.r_[0.5 * grown.lumen[of_close], wall[of_kept]]
            else:
                held = inside[whole.foot]
                at, its_wall = of_eye[held], wall[held]
            mesh_s = np.arange(-0.05, 0.351, 0.02)
            mesh_t = np.arange(-other_reach, other_reach, 0.02)
            s, t = np.meshgrid(mesh_s, mesh_t, indexing="ij")
            places = np.empty((s.size, 2))
            places[:, axis] = end + side * s.ravel()
            places[:, along] = t.ravel()
            fine = (places[:, 0] / axis_x) ** 2 + (places[:, 1] / axis_y) ** 2 <= 1.0
            fine &= may(places[:, 0], places[:, 1])
            if not fine.any():
                continue
            asked += int(fine.sum())
            places, s_of, t_of = places[fine], s.ravel()[fine], t.ravel()[fine]
            of_all, node_all = nearest(*(trees["all"][0], trees["all"][2]), places)
            of_box, node_box = nearest(cKDTree(at), its_wall, places)
            way_all = np.where((node_all >= 0)[:, None], places - of_eye[np.maximum(node_all, 0)], 0.0)
            way_box = np.where((node_box >= 0)[:, None], places - at[np.maximum(node_box, 0)], 0.0)
            turn = np.abs((np.degrees(np.arctan2(way_all[:, 1], way_all[:, 0]) - np.arctan2(way_box[:, 1], way_box[:, 0])) + 90.0) % 180.0 - 90.0)
            turn[(node_all < 0) != (node_box < 0)] = 90.0
            turn[(node_all < 0) & (node_box < 0)] = 0.0
            other = turn > 5.0
            if other.any():
                for where in np.unique(np.round(t_of[other] / 0.5)):
                    here = other & (np.round(t_of / 0.5) == where)
                    if here.sum() >= 5:
                        found.append((axis, side, round(float(end), 3), round(float(t_of[here].mean()), 2), int(here.sum()), round(float(s_of[here].min()), 2), round(float(turn[here].max()), 0)))
    found.sort(key=lambda f: f[5])
    print(f"{clock()} eye {seed}: {len(x)} feet, {asked} places asked at borders, {len(found)} runs with another direction{' (crowns without the feet outside)' if without else ''}; {time.time() - begin:.0f} s", flush=True)
    for axis, side, end, at, count, least, turn in found[:14]:
        print(f"   saved ends at {'xy'[axis]} = {end} on the side of {'+' if side > 0 else '-'}{'xy'[axis]}, near {'yx'[axis]} = {at}: {count} places from {least} mm outside it, up to {turn:.0f} degrees", flush=True)
