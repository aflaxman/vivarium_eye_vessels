"""Build one field of one eye with the design "dissolve".

    ../py.sh build.py SEED CX CY SIDE PREFIX [--set name=value ...] [--margin M]

`--set` changes a parameter of dissolve.PARAMS for this process (experiments; the delivered design is the
defaults). Writes PREFIX_nodes.parquet, PREFIX_segments.parquet, PREFIX.json, PREFIX_layers.npz and
PREFIX.build.json (seconds, peak memory, the parameters).
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("seed", type=int)
    parser.add_argument("cx", type=float)
    parser.add_argument("cy", type=float)
    parser.add_argument("side", type=float)
    parser.add_argument("prefix")
    parser.add_argument("--margin", type=float, default=0.4)
    parser.add_argument("--set", action="append", default=[])
    parser.add_argument("--bed", action="append", default=[], help="a change to beds.PARAMS, name=value (top level only)")
    parser.add_argument("--plain-beds", action="store_true", help="without the design's own changes to the parameters of the beds (dissolve.BED_PARAMS)")
    args = parser.parse_args()
    start = time.time()
    import dissolve

    for item in args.set:
        name, value = item.split("=", 1)
        if name not in dissolve.PARAMS:
            raise SystemExit(f"dissolve has no parameter {name}")
        dissolve.PARAMS[name] = json.loads(value)
    if args.plain_beds:
        dissolve.BED_PARAMS.clear()
    bed_changes = {}
    for item in args.bed:
        name, value = item.split("=", 1)
        bed_changes[name] = json.loads(value)
    import assemble as A

    prefix = Path(args.prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    t = time.time()
    made = A.make(args.seed, (args.cx, args.cy), args.side, args.margin, prefix=prefix, params=bed_changes or None)
    record = {"seed": args.seed, "centre": [args.cx, args.cy], "side": args.side, "margin": args.margin, "dissolve": made["meta"]["dissolve"],
              "beds": bed_changes, "seconds_make": round(time.time() - t, 1), "seconds_process": round(time.time() - start, 1),
              "peak_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), "pythonhashseed": os.environ.get("PYTHONHASHSEED"),
              "pieces": int(len(made["segments"])), "wiring": made["meta"]["growth"].get("wiring")}
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1, default=str) + "\n")
    print(json.dumps({k: record[k] for k in ("seed", "centre", "side", "seconds_make", "peak_memory_mb", "pieces")}))


if __name__ == "__main__":
    main()
