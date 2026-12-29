import sys, math
sys.path[:0] = ["src", "tests"]
import numpy as np
import test_retina_downhill as t
from vivarium_eye_vessels.retina import downhill
for around in (0.4, 0.75, 1.0):
    foot = (0.5 * math.cos(math.radians(100.0)), 0.5 * math.sin(math.radians(100.0)))
    cells = t.about(0.7); flow = t.flow_of(t.branches([foot]), cells, t.numbers(reach=1.3, around=around)); x, y = cells.middles()
    off = t.off_by(flow.angle, t.to_a_foot(x, y, foot, around)); far, away = np.hypot(x, y), np.hypot(x - foot[0], y - foot[1]); across = np.abs(x * foot[1] - y * foot[0]) / 0.5; behind = x * foot[0] + y * foot[1] < 0
    inner = np.zeros(x.shape, bool); inner[20:-20, 20:-20] = True
    print(around, "off by in all", np.percentile(off, (50, 90, 99, 100)).round(2))
    for name, m in {"near origin .15": far < .15, "near the foot .15": away < .15, "behind .05": behind & (across < .05), "behind .05-.12": behind & (across >= .05) & (across < .12), "behind .12-.2": behind & (across >= .12) & (across < .2), "the rest": (far > .15) & (away > .15) & ~(behind & (across < .2)), "the rest inside": inner & (far > .15) & (away > .15) & ~(behind & (across < .2)), "far .15-.2": (far > .15) & (far < .2)}.items(): print("   ", name, int(m.sum()), np.percentile(off[m], (50, 99, 100)).round(2))
