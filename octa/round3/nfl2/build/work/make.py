"""Build one field with the prototype on the path, in this process, and record what it cost (the judges' build_one.py with two
things added: parameters of the bed of the nerve fibre layer can be changed for a PROBE, and the record of the bed is printed).

    python make.py OUT_PREFIX SEED SIDE [--centre CX CY | --disc] [--halo H] [--flow] [--nfl JSON] [--print]

--disc: the centre of the field is the centre of the nerve head of the eye. --nfl '{"ear": 0.6}': entries of beds.PARAMS["nfl"]
for this build only (a network built with it is a probe, never a model). Written: OUT_PREFIX.build.json (seconds, peak memory,
PYTHONHASHSEED, md5 of the three files, the parameters changed)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import time
from pathlib import Path


def md5(path: Path) -> str | None:
    return hashlib.md5(path.read_bytes()).hexdigest() if path.exists() else None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("prefix")
    parser.add_argument("seed", type=int)
    parser.add_argument("side", type=float)
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--disc", action="store_true")
    parser.add_argument("--halo", type=float, default=None)
    parser.add_argument("--flow", action="store_true")
    parser.add_argument("--nfl", default=None)
    parser.add_argument("--print", dest="show", action="store_true")
    args = parser.parse_args()
    start = time.time()
    import assemble as A
    import grow
    from plan import eye_plan

    cached = (grow.CACHE / f"eye{args.seed}.pkl").exists()
    t = time.time()
    grow.grown(args.seed)
    grew = dict(from_cache=bool(cached), seconds=round(time.time() - t, 2))
    centre = tuple(float(v) for v in args.centre)
    if args.disc:
        traits = eye_plan(args.seed)["traits"]
        centre = (float(traits["disc"][0]), float(traits["disc"][1]))
    changed = json.loads(args.nfl) if args.nfl else {}
    kwargs: dict = dict(flow=bool(args.flow))
    if args.halo is not None:
        kwargs["halo"] = args.halo
    if changed:
        kwargs["params"] = {"nfl": changed}
    prefix = Path(args.prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    t_make = time.time()
    result = A.make(args.seed, centre, args.side, 0.4, prefix=prefix, **kwargs)
    seconds_make = time.time() - t_make
    meta = result["meta"]
    record = dict(
        proto=str(Path(A.__file__).resolve().parent), seed=args.seed, side=args.side, centre=list(centre), margin=0.4,
        halo=args.halo if args.halo is not None else meta["built"]["halo"], halo_is_default=args.halo is None, nfl_parameters_changed=changed,
        probe=bool(changed), nodes=int(len(result["nodes"])), segments=int(len(result["segments"])), seconds_make=round(seconds_make, 2),
        seconds_process=round(time.time() - start, 2), eye=grew, stages=meta.get("seconds"), seconds_nfl=meta["growth"]["nfl"].get("seconds"),
        peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"),
        md5={name: md5(Path(f"{prefix}{name}")) for name in ("_nodes.parquet", "_segments.parquet", "_layers.npz")},
    )
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps({k: record[k] for k in ("seed", "side", "centre", "halo", "nfl_parameters_changed", "segments", "seconds_make", "seconds_nfl", "peak_memory_mb", "pythonhashseed", "md5")}))
    if args.show:
        nfl = meta["growth"]["nfl"]
        for key in ("capillaries", "length_in_what_is_saved_step_by_step", "joins", "links", "nerve_head", "ears", "tips", "check_of_ways", "made", "walls"):
            print(" ", key, json.dumps(nfl.get(key)))


if __name__ == "__main__":
    main()
