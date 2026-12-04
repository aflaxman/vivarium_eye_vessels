"""Variants of two files of the prototype, each with one rule changed to what a sentence of the text says (or leaves open).
The prototype itself is only read; a variant is a copy in this review's work folder that is put first on the path."""
import sys
from pathlib import Path

proto, work = Path(sys.argv[1]), Path(sys.argv[2])


def patch(text, old, new, count=1):
    assert text.count(old) == count, (old, text.count(old))
    return text.replace(old, new)


# C5: 3.1, step 7: "In a round every tip that is alive acts, all on the state that the round began with; a node made in a
# round is seen from the next." Variant: the room for a branch (7.6) is probed in the occupancy as the round began with it.
s = (proto / "sprout.py").read_text()
s = patch(s, "        act = np.flatnonzero(alive[:scount] & (start[:scount] <= t))\n        if len(act) == 0:\n            if not",
          "        node_at_start = grid.node.copy()  # VARIANT C5\n        act = np.flatnonzero(alive[:scount] & (start[:scount] <= t))\n        if len(act) == 0:\n            if not")
s = patch(s, "                            found = grid.node[iy + ddy, ix + ddx]", "                            found = node_at_start[iy + ddy, ix + ddx]  # VARIANT C5")
(work / "branch_probe_at_round_start" / "sprout.py").write_text(s)

# C8: the text says "a node of the bed" wherever a later rule picks one (3.0 c; 5.2, items 2 to 4; 3.6, item 6); the code hands
# on the nodes that are no places. Variant: the places on which a piece stands are among the nodes that are handed on.
b = (proto / "bedgrow.py").read_text()
b = patch(b, "    mesh = used.copy()\n    mesh[:n_sp] = False\n", "    mesh = used.copy()  # VARIANT C8: places are not taken out\n")
(work / "places_among_nodes" / "bedgrow.py").write_text(b)
# C33: 3.1, 7.1: the first item ("c lies in the cone in front") read as a condition on every node, so that the end of a live
# tip within tip_reach but outside the cone is not found.
s = (proto / "sprout.py").read_text()
s = patch(s, "        ok &= np.where(live, (lower | opposed) & (in_cone | (d2 <= r_tt * r_tt)), in_cone)",
          "        ok &= np.where(live, (lower | opposed) & in_cone, in_cone)  # VARIANT C33")
(work / "cone_for_every_node").mkdir(exist_ok=True)
(work / "cone_for_every_node" / "sprout.py").write_text(s)
print("variants written")
