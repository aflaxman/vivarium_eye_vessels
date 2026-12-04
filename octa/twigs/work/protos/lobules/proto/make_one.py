"""One network: python make_one.py SEED SIDE OUT_PREFIX [cx cy [margin]]"""
import json
import resource
import sys
import time

import assemble as A

seed, side, prefix = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
centre = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, 0.0)
margin = float(sys.argv[6]) if len(sys.argv) > 6 else 0.4
start = time.time()
res = A.make(seed, centre, side, margin, prefix=prefix)
meta = res["meta"]
print(json.dumps(dict(seed=seed, side=side, centre=centre, nodes=len(res["nodes"]), segments=len(res["segments"]), seconds=round(time.time() - start, 2),
                      stages=meta["seconds"], beds=meta["beds"], taken_out_mm=meta["taken_out_mm"],
                      peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1))))
