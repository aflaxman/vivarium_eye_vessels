"""profile_beds.py SEED,X,Y,SIDE: where the time of the two deeper beds of a field with side trees goes."""
import cProfile
import io
import pstats
import sys
import time

import numpy as np
from common import plan_and_forest

from vivarium_eye_vessels.retina import capillaries

seed, x, y, side = (float(v) for v in sys.argv[1].split(","))
state, table, plan = plan_and_forest(int(seed))
b = capillaries._begin(state, table, (x, y), side, None, None, plan, False, None)
with np.errstate(all="ignore"):
    for step in capillaries._STEPS[:5]:
        b = step(b)
    for step in capillaries._STEPS[5:7]:
        p = cProfile.Profile()
        t = time.time()
        p.enable()
        b = step(b)
        p.disable()
        print(f"== {step.__name__} {time.time() - t:.1f} s")
        s = io.StringIO()
        pstats.Stats(p, stream=s).sort_stats("cumulative").print_stats(38)
        print("\n".join(line[:150] for line in s.getvalue().splitlines()[6:]))
