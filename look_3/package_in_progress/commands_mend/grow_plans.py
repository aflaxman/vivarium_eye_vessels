"""grow_plans.py [SEED ...]: the eyes that may be grown and their plans with side trees, kept for the other scripts."""

import sys
import time

from common import EYES, KEEP, clock, eye, plan_of

for seed in [int(word) for word in sys.argv[1:]] or EYES:
    begin = time.time()
    state, table = eye(seed)
    middle = time.time()
    plan_of(seed)
    sizes = [f"{path.name} {path.stat().st_size / 1e6:.0f} MB" for path in sorted(KEEP.glob(f"*_{seed}*"))]
    print(clock(), seed, len(table), f"eye {middle - begin:.0f} s, plan {time.time() - middle:.0f} s", *sizes, flush=True)
