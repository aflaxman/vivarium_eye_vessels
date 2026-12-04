"""One network of a copied prototype: build_one.py SEED SIDE OUT_PREFIX [MARGIN]   (run through work/protos/run.sh DESIGN)"""
import json, resource, sys, time
import assemble as A
seed, side, prefix = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
kw = {"margin": float(sys.argv[4])} if len(sys.argv) > 4 else {}
start = time.time()
res = A.make(seed, (0.0, 0.0), side, prefix=prefix, **kw)
print(json.dumps({"seed": seed, "side": side, "prefix": prefix, "margin": kw.get("margin", "default"), "segments": int(len(res["segments"])), "seconds": round(time.time() - start, 1), "peak_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)}), flush=True)
