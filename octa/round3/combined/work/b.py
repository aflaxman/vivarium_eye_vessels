"""build one field: b.py SEED SIDE PREFIX [CX CY] [--flow] [--halo H]"""
import sys, time, resource, json
import assemble as A
args = [a for a in sys.argv[1:] if not a.startswith("--")]
seed, side, prefix = int(args[0]), float(args[1]), args[2]
centre = (float(args[3]), float(args[4])) if len(args) > 4 else (0.0, 0.0)
halo = None
if "--halo" in sys.argv:
    halo = float(sys.argv[sys.argv.index("--halo") + 1]); 
t = time.time()
res = A.make(seed, centre, side, 0.4, prefix=prefix, flow="--flow" in sys.argv, halo=halo)
print(json.dumps(dict(seconds=round(time.time() - t, 1), segments=len(res["segments"]), nodes=len(res["nodes"]),
      peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), stats=res["meta"].get("growth"), extra=res["meta"].get("combined"))))
