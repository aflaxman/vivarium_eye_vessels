"""One field of the prototype in this process, written under a prefix. The cache of grown eyes is this review's own.
usage: build_field.py PREFIX SEED SIDE [CX CY] [--params JSON] [--halo H]"""
import json
import os
import resource
import sys
import time
from pathlib import Path

import grow

grow.CACHE = Path(os.environ["REVIEW"]) / "work" / "cache"
import assemble as A

args = [a for a in sys.argv[1:]]
params = json.loads(args[args.index("--params") + 1]) if "--params" in args else None
halo = float(args[args.index("--halo") + 1]) if "--halo" in args else None
for flag in ("--params", "--halo"):
    if flag in args:
        k = args.index(flag)
        del args[k : k + 2]
prefix, seed, side = args[0], int(args[1]), float(args[2])
centre = (float(args[3]), float(args[4])) if len(args) > 4 else (0.0, 0.0)
t0 = time.time()
res = A.make(seed, centre, side, 0.4, prefix=prefix, params=params, halo=halo)
print(json.dumps(dict(prefix=prefix, seconds=round(time.time() - t0, 1), nodes=len(res["nodes"]), segments=len(res["segments"]),
                      peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))), flush=True)
