import sys, time, json, resource
import numpy as np
import assemble as A
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 6001
side = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
t0 = time.time()
res = A.make(seed, (0.0, 0.0), side, 0.4)
print("seconds", round(time.time() - t0, 2), res["meta"]["seconds"], "peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
print(json.dumps(res["meta"]["growth"], indent=0))
seg = res["segments"]
print(len(res["nodes"]), len(seg))
print(seg.groupby(["bed", "role"]).size())
