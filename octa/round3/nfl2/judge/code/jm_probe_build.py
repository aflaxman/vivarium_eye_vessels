"""Build a PROBE: a network changed for a test, never a model (the files of the prototype stay as they are).

    python jm_probe_build.py PROTO_DIR SEED SIDE OUT_PREFIX --probe no_bed0|wall_end [--centre CX CY] [--halo H]

no_bed0   the copy of the prototype with nfl.lay replaced, in this process, by a function that lays nothing: the three
          grown beds, the vessels between beds and the drawn vessels as the prototype makes them without a bed 0;
wall_end  params={"nfl": {"at_a_wall": "end"}}: the text of item 4 of rule 3.6 (a capillary ends at the first wall of a
          drawn vessel), which the builder kept as an option.
"""
from __future__ import annotations

import argparse, hashlib, json, os, resource, sys, time
from pathlib import Path


def md5(path):
    h = hashlib.md5(); h.update(Path(path).read_bytes()); return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("proto"); parser.add_argument("seed", type=int); parser.add_argument("side", type=float); parser.add_argument("prefix")
    parser.add_argument("--probe", required=True, choices=("no_bed0", "wall_end"))
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--halo", type=float, default=None)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(args.proto).resolve()))
    import assemble as A
    import grow
    grow.grown(args.seed)
    kwargs: dict = {}
    if args.halo is not None:
        kwargs["halo"] = args.halo
    if args.probe == "no_bed0":
        import nfl
        nfl.lay = lambda **kw: dict(rule="PROBE: no bed of the nerve fibre layer is laid")
    else:
        kwargs["params"] = {"nfl": {"at_a_wall": "end"}}
    t = time.time()
    prefix = Path(args.prefix); prefix.parent.mkdir(parents=True, exist_ok=True)
    result = A.make(args.seed, (float(args.centre[0]), float(args.centre[1])), args.side, 0.4, prefix=prefix, **kwargs)
    record = dict(probe=args.probe, seed=args.seed, side=args.side, centre=list(args.centre), halo=args.halo, seconds_make=round(time.time() - t, 2),
                  peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"),
                  segments=int(len(result["segments"])), md5={n: md5(f"{prefix}{n}") for n in ("_nodes.parquet", "_segments.parquet", "_layers.npz")})
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
