"""A PROBE (a network changed for a test, never a model): one field built with entries of beds.PARAMS["nfl"] changed for this
build only (the files of the prototype stay as they are).

    python jw_probe_nfl.py PROTO_DIR SEED SIDE OUT_PREFIX --nfl '{"revive": false}' [--centre CX CY] [--halo H]"""
from __future__ import annotations
import argparse, hashlib, json, os, resource, sys, time
from pathlib import Path

def md5(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("proto"); parser.add_argument("seed", type=int); parser.add_argument("side", type=float); parser.add_argument("prefix")
    parser.add_argument("--nfl", required=True)
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--halo", type=float, default=None)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(args.proto).resolve()))
    import assemble as A
    import grow
    grow.grown(args.seed)
    changed = json.loads(args.nfl)
    kwargs: dict = dict(params={"nfl": changed})
    if args.halo is not None:
        kwargs["halo"] = args.halo
    t = time.time()
    prefix = Path(args.prefix); prefix.parent.mkdir(parents=True, exist_ok=True)
    result = A.make(args.seed, (float(args.centre[0]), float(args.centre[1])), args.side, 0.4, prefix=prefix, **kwargs)
    nfl = result["meta"]["growth"]["nfl"]
    record = dict(probe=f"PARAMS['nfl'] changed: {changed}", seed=args.seed, side=args.side, centre=list(args.centre), halo=args.halo, seconds_make=round(time.time() - t, 2),
                  peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"), segments=int(len(result["segments"])),
                  length_step_by_step=nfl.get("length_in_what_is_saved_step_by_step"), check_of_ways=nfl.get("check_of_ways"), ears=nfl.get("ears"),
                  md5={n: md5(f"{prefix}{n}") for n in ("_nodes.parquet", "_segments.parquet", "_layers.npz")})
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps({k: record[k] for k in ("probe", "seed", "side", "seconds_make", "peak_memory_mb")}), json.dumps(record["length_step_by_step"]))

if __name__ == "__main__":
    main()
