"""check_copy: one build per process with my copy of the probe (my own driver; nothing of the stage's scripts).

    cc_build.py SEED CX CY SIDE PREFIX PARAMS_JSON [HALO]

CX may be 'disc' (the field is centred on the nerve head). Writes the four files of the network and PREFIX.cc.json
(seconds, peak memory, md5 of the three data files, the hash seed, what the removal and the bed recorded)."""
import hashlib, json, os, resource, sys, time

seed = int(sys.argv[1]); side = float(sys.argv[4]); prefix = sys.argv[5]
params = json.loads(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] else {}
halo = float(sys.argv[7]) if len(sys.argv) > 7 and sys.argv[7] not in ("", "None") else None
t00 = time.time()
import assemble as A
import grow

if sys.argv[2] == "disc":
    state, nodes = grow.grown(seed)
    centre = tuple(float(v) for v in nodes.attrs["anat"]["disc"][:2])
else:
    centre = (float(sys.argv[2]), float(sys.argv[3]))
t0 = time.time()
made = A.make(seed, centre, side, 0.4, prefix=prefix, params=params or None, halo=halo)
t1 = time.time()
md5 = {}
for tail in ("_nodes.parquet", "_segments.parquet", "_layers.npz"):
    with open(prefix + tail, "rb") as handle:
        md5[tail] = hashlib.md5(handle.read()).hexdigest()
g = made["meta"]["growth"]
w = g["wiring"]
rec = dict(proto=os.path.dirname(os.path.abspath(A.__file__)), seed=seed, centre=list(centre), side=side, halo=made["meta"]["built"]["halo"], params=params,
           segments=int(len(made["segments"])), nodes=int(len(made["nodes"])), seconds_make=round(t1 - t0, 2), seconds_process=round(time.time() - t00, 2),
           peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"), md5=md5,
           wiring={k: v for k, v in w.items() if k not in ("joins", "joins_in_what_is_saved")}, bed0=g.get("bed0"),
           nfl={k: g.get("nfl", {}).get(k) for k in ("made", "tips", "links", "ears", "check_of_ways", "seconds")})
with open(prefix + ".cc.json", "w") as handle:
    json.dump(rec, handle, indent=1, default=str)
print(json.dumps(dict(seed=seed, side=side, centre=[round(c, 3) for c in centre], params=params, halo=rec["halo"], s=rec["seconds_make"], mb=rec["peak_mb"], seg=rec["segments"],
                      md5=[md5[k][:8] for k in md5], hs=rec["pythonhashseed"])), flush=True)
