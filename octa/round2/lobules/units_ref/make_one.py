"""One network of the unchanged round-1 prototype: python make_one.py SEED SIDE OUT_PREFIX [cx cy]"""
import sys, time, json, resource
import assemble as A
seed, side, prefix = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
centre = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, 0.0)
t = time.time()
res = A.make(seed, centre, side, 0.6, prefix=prefix)
print(json.dumps(dict(seed=seed, side=side, centre=centre, segments=len(res["segments"]), seconds=round(time.time() - t, 2), meta_seconds=res["meta"]["seconds"],
                      peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1))))
