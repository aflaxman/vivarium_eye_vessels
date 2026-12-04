"""Build and save one field at the fovea: build_field.py SEED SIDE PREFIX"""
import json, resource, sys, time
import assemble as A
from plan import eye_plan
seed, side, prefix = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
t0 = time.time(); eye_plan(seed); t1 = time.time()
res = A.make(seed, (0.0, 0.0), side, 0.6, prefix=prefix)
rec = dict(seed=seed, side=side, margin=0.6, segments=int(len(res["segments"])), nodes=int(len(res["nodes"])), seconds_plan=round(t1 - t0, 2), seconds_network=round(time.time() - t1, 2),
           peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), report=res["meta"]["report"])
open(prefix + ".build.json", "w").write(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
