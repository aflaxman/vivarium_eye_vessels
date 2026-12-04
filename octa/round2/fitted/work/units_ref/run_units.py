"""The network of round 1's "units" for the same eye and field, from an unchanged copy of its files."""
import json, sys, time
import assemble as A
seed, side, prefix = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
t0 = time.time()
res = A.make(seed, (0.0, 0.0), side, 0.6, prefix=prefix)
print(json.dumps(dict(seed=seed, side=side, segments=int(len(res["segments"])), seconds=round(time.time() - t0, 2))))
