"""ports_of_an_eye.py SEED [within ...]: where the branches of the drawn vessels of an eye leave, with the bend rule at some
reaches: how many of two that follow each other on one side stand at one node or nearer than 30 um, or the wrong way round; how
far a branch goes from its place; the turn of the vessel at the ports against that at their places. The same for the filling."""
import sys
import time

import numpy as np
from common import eye

from vivarium_eye_vessels.retina import capillaries, fields, side_trees, tissue, wiring

seed = int(sys.argv[1])
state, nodes = eye(seed)
plan = wiring.eye_plan(state, nodes, {"side_trees": 1})
p = plan.params
axis_x, axis_y = state["params"]["fine_axes"]
drawn = fields.drawn(plan, (-axis_x, axis_x, -axis_y, axis_y), p)
long = np.hypot(drawn.x[drawn.a] - drawn.x[drawn.b], drawn.y[drawn.a] - drawn.y[drawn.b])
print(f"eye {seed}: {len(drawn.x)} drawn nodes; pieces {1e3 * long.min():.1f} to {1e3 * long.max():.1f} um, median {1e3 * np.median(long):.1f}")
order = np.lexsort((drawn.vtype, drawn.y, drawn.x))
place = np.empty(len(order), dtype=np.int64)
place[order] = np.arange(len(order))
d = side_trees._Vessels(drawn.x[order], drawn.y[order], drawn.radius[order], drawn.vtype[order], place[drawn.a], place[drawn.b])
key = tissue.seed_key(seed)
r = capillaries._tree_rule(p)
paths = side_trees._Paths(d, key)
for within in [float(v) for v in sys.argv[2:]] or [0.0, 0.08]:
    begin = time.time()
    same = near = turned = count = 0
    off, turn_there, turn_place = [], [], []
    for side in (1, -1):
        way = np.zeros(len(paths.name))
        live, number = np.arange(len(way)), 0
        last = np.full(len(way), -1.0)
        last_node = np.full(len(way), -1)
        while len(live):
            lumen = 2000.0 * d.radius[paths.node_at(live, way[live])]
            draw = (side_trees.STREAM_PORT, side + 2, number)
            own = np.exp(r.uneven * tissue.hash_normal(paths.name[live], *draw, 1))
            gap = r.every * np.sqrt(np.clip(lumen / 20.0, 0.7, 1.7)) * np.clip(own, 0.25, 3.0)
            if number == 0:
                gap = gap * tissue.hash01(paths.name[live], *draw, 2)
            way[live] += gap
            live = live[way[live] < paths.length[live]]
            if len(live):
                node = paths.at_a_bend(live, way[live], side, within)
                at = d.far[node]
                count += len(live)
                has = last_node[live] >= 0
                same += int((has & (node == last_node[live])).sum())
                near += int((has & (np.abs(at - last[live]) < 0.03) & (node != last_node[live])).sum())
                turned += int((has & (at < last[live])).sum())
                last[live], last_node[live] = at, node
                off.append(at - way[live])

                def turn(where):
                    def xy(to):
                        return d.xy[paths.node_at(live, np.clip(to, 0.0, paths.length[live]))]
                    here = xy(where)
                    return -side * side_trees._turn(here - xy(where - 0.06), xy(where + 0.06) - here)
                turn_there.append(turn(at))
                turn_place.append(turn(way[live]))
            number += 1
    off, there, here = (np.concatenate(v) for v in (off, turn_there, turn_place))
    print(f"within {within}: {count} ports, one side after the other at one node {same}, nearer than 30 um {near}, the wrong way round {turned}; "
          f"moved by {1e3 * np.abs(off).mean():.0f} um in the mean; the vessel bends away from the side by {np.degrees(np.median(there)):.1f} deg in the median "
          f"({np.degrees(np.median(here)):.1f} at the places), {time.time() - begin:.2f} s")
