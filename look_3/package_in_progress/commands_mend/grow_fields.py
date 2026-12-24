"""grow_fields.py OUT EYE:NAME:X:Y:SIDE [...]: networks of fields with side trees with the defaults of the tree, saved as OUT/EYE_NAME (four files each); one that is there stays."""

import resource
import sys
import time
from pathlib import Path

import numpy as np
from common import clock, network_of, plan_of

from vivarium_eye_vessels.retina import interchange

np.seterr(all="raise")
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for word in sys.argv[2:]:
    seed, name, x, y, side = word.split(":")
    to = out / f"{seed}_{name}"
    if Path(f"{to}.json").exists():
        continue
    begin = time.time()
    made = network_of(int(seed), (float(x), float(y)), float(side))
    interchange.save(to, *made)
    print(clock(), to.name, len(made[0]), len(made[1]), f"{time.time() - begin:.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB", flush=True)
