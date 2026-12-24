"""steps_of_a_field.py SEED X Y SIDE: the seconds of every step of a field with side trees, from the growth state on, and the
megabytes of the process after each."""
import os
import sys
import time

import numpy as np
from common import eye, peak_mb

from vivarium_eye_vessels.retina import capillaries, wiring

seed, x, y, side = int(sys.argv[1]), *(float(v) for v in sys.argv[2:5])
state, table = eye(seed)
begin = t = time.time()
plan = wiring.eye_plan(state, table, {"side_trees": 1})
said = [("plan", time.time() - t, peak_mb())]
build = capillaries._begin(state, table, (x, y), side, None, None, plan, False, None)
with np.errstate(all="ignore"):
    for step in capillaries._STEPS:
        t = time.time()
        if step.__name__ == "_side_trees_of_the_box":
            capillaries._side_trees_of_the_eye(build)
            said.append(("the trees of the eye", time.time() - t, peak_mb()))
            t = time.time()
        build = step(build)
        said.append((step.__name__.strip("_").replace("_", " "), time.time() - t, peak_mb()))
print(f"eye {seed}, {side} mm at ({x}, {y}): {time.time() - begin:.0f} s, load {os.getloadavg()[0]:.1f}, {len(build.result[1])} pieces")
for name, seconds, held in said:
    print(f"   {name:34s} {seconds:6.1f} s   {held:5.0f} MB")
