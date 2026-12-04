"""One build per process (the judge's probe copy, or another copy by PROTO in py.sh).

    jb_build.py SEED CX CY SIDE PREFIX PARAMS_JSON [HALO] [--flow]

CX may be the word 'disc' (then CY is ignored and the field is centred on the nerve head of the eye).
Writes PREFIX_{nodes,segments}.parquet, PREFIX_layers.npz, PREFIX.json and PREFIX.build.json (seconds, peak memory, md5, the
records of the removal and of the bed)."""
import hashlib, json, os, resource, sys, time

args = [a for a in sys.argv[1:] if a != "--flow"]
flow = "--flow" in sys.argv
seed = int(args[0])
side = float(args[3])
prefix = args[4]
params = json.loads(args[5]) if len(args) > 5 and args[5] else {}
halo = float(args[6]) if len(args) > 6 and args[6] not in ("", "None") else None
start = time.time()
import assemble as A
import grow

if args[1] == "disc":
    state, nodes = grow.grown(seed)
    anat = nodes.attrs["anat"]
    centre = (float(anat["disc"][0]), float(anat["disc"][1]))
else:
    centre = (float(args[1]), float(args[2]))
t0 = time.time()
made = A.make(seed, centre, side, 0.4, prefix=prefix, params=params or None, flow=flow, halo=halo)
seconds = time.time() - t0
meta = made["meta"]
md5 = {}
for tail in ("_nodes.parquet", "_segments.parquet", "_layers.npz"):
    with open(prefix + tail, "rb") as handle:
        md5[tail] = hashlib.md5(handle.read()).hexdigest()
g = meta["growth"]
rec = dict(proto=os.path.dirname(os.path.abspath(A.__file__)), seed=seed, centre=list(centre), side=side, halo=meta["built"]["halo"], params=params, flow=flow,
           nodes=int(len(made["nodes"])), segments=int(len(made["segments"])), seconds_make=round(seconds, 2), seconds_process=round(time.time() - start, 2),
           peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"), md5=md5,
           wiring={k: v for k, v in g["wiring"].items() if k not in ("joins", "joins_in_what_is_saved")},
           bed0=g.get("bed0"), nfl_seconds=g.get("nfl", {}).get("seconds"),
           nfl_made=g.get("nfl", {}).get("made"), nfl_check=g.get("nfl", {}).get("check_of_ways"), nfl_ears=g.get("nfl", {}).get("ears"), nfl_tips=g.get("nfl", {}).get("tips"),
           nfl_links=g.get("nfl", {}).get("links"))
with open(prefix + ".build.json", "w") as handle:
    json.dump(rec, handle, indent=1, default=str)
w = g["wiring"]
print(json.dumps(dict(seed=seed, side=side, params=params, s=rec["seconds_make"], mb=rec["peak_memory_mb"], seg=rec["segments"],
                      left_saved=w.get("left_standing_on_no_way_in_what_is_saved"), taken_saved_mm=round(w.get("taken_out_of_what_is_saved_mm", -1), 3),
                      tips=[w.get("tips_bare"), w.get("tips_tied"), w.get("tips_left_bare")], bed0=w.get("bed0_in_the_graph"), md5=md5["_segments.parquet"][:8])))
