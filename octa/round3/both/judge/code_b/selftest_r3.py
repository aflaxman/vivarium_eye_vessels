"""Round 3, judge A: the new measure r3third.py on synthetic vessels with known answers."""
import numpy as np

import r3third
from synthetic import make_net

xy, depth, a, b = [], [], [], []


def seg(p, q, zp, zq):
    xy.extend([p, q]); depth.extend([zp, zq]); a.append(len(xy) - 2); b.append(len(xy) - 1)


# 1. two level capillaries that cross, centres 20 um apart in depth: gap 20 - 3 - 3 = 14 um in depth and in space
seg((-0.30, -0.05), (-0.20, -0.05), 0.050, 0.050); seg((-0.25, -0.10), (-0.25, 0.00), 0.070, 0.070)
# 2. two level capillaries that cross at one depth: gap -6 um
seg((-0.05, -0.05), (0.05, -0.05), 0.050, 0.050); seg((0.00, -0.10), (0.00, 0.00), 0.050, 0.050)
# 3. a capillary that climbs at 60 degrees over a level one; at the crossing its centre is 16 um above:
#    gap in depth 16 - 6 = 10 um; in space the two lines are 16 cos(60) = 8 um apart: gap 2 um
run = 0.02  # en face run of the steep piece
rise = run * np.tan(np.radians(60.0))
seg((0.20, 0.10), (0.30, 0.10), 0.080, 0.080)
seg((0.25, 0.10 - run / 2), (0.25, 0.10 + run / 2), 0.080 - 0.016 - rise / 2, 0.080 - 0.016 + rise / 2)  # across the level one en face
net = make_net(np.array(xy), np.array(depth), np.array(a), np.array(b), 0.003, bed=2, side=1.0)
c = r3third.crossings(net)
order = np.argsort(c["x"])
gap, gap3 = 1000 * c["gap"][order], 1000 * c["gap3"][order]
print("crossings found:", len(gap), "| gap in depth um:", np.round(gap, 3), "| gap in space um:", np.round(gap3, 3))
assert len(gap) == 3
assert np.allclose(gap, [14.0, -6.0, 10.0], atol=1e-6)
assert np.allclose(gap3, [14.0, -6.0, 2.0], atol=1e-3)
out = r3third.part_crossings(net, c)["intermediate"]
assert out["cross_en_face"] == 3 and out["at_one_depth (round 2's count: gap below 0)"] == 1
assert out["by_gap_in_space (least distance of the two pieces less the radii)"]["2 to 5 um"]["count"] == 1  # 2.0 um falls in [2, 5)
fill = r3third.part_fill(make_net(np.array(xy) + np.array([0.8, 0.0]), np.array(depth), np.array(a), np.array(b), 0.003, bed=2, side=4.0))
incl = fill["parafoveal ring 0.5 to 1.4 mm"]["intermediate"]
lengths = np.array([0.1, 0.1, 0.1, 0.1, 0.1, run / np.cos(np.radians(60.0))])
expected = float(np.average([0, 0, 0, 0, 0, 60.0], weights=lengths))
print("mean inclination", round(incl["inclination_deg_mean (length-weighted, round 2's number)"], 3), "expected", round(expected, 3), "| steeper than 45 degrees", round(incl["share_of_length_steeper_than_45deg"], 4), "expected", round(lengths[-1] / lengths.sum(), 4))
assert abs(incl["inclination_deg_mean (length-weighted, round 2's number)"] - expected) < 1e-6
assert abs(incl["share_of_length_steeper_than_45deg"] - lengths[-1] / lengths.sum()) < 1e-9
print("ok")
