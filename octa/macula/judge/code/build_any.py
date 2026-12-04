"""The judge's builder: one field of one eye by a prototype's own assemble.make, in this process.

    harness/py.sh code/build_any.py PROTO_DIR SEED CX CY SIDE PREFIX [--margin M] [--halo H] [--flow]

PROTO_DIR is one of judge/protos/{spec,dissolve,branches} (copies; nothing is written into them). The cache of
grown eyes is the judge's (harness/work/eyes). Writes the four files of the exchange format and
PREFIX.build.json (seconds, peak memory, hash seed, halo). `--halo` builds on a smaller or larger halo beyond
the margin than the prototype's default (1.0 mm): what is saved must not change. `--flow` lets the prototype
solve its own flow (the tables then carry it): geometry and lumens must not change.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time
from pathlib import Path

EYES = Path(__file__).resolve().parents[1] / "harness" / "work" / "eyes"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("proto")
    parser.add_argument("seed", type=int)
    parser.add_argument("cx", type=float)
    parser.add_argument("cy", type=float)
    parser.add_argument("side", type=float)
    parser.add_argument("prefix")
    parser.add_argument("--margin", type=float, default=0.4)
    parser.add_argument("--halo", type=float, default=None)
    parser.add_argument("--flow", action="store_true")
    args = parser.parse_args()
    proto = Path(args.proto).resolve()
    sys.path.insert(0, str(proto))
    start = time.time()
    import grow

    grow.CACHE = EYES
    import assemble as A

    prefix = Path(args.prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    t = time.time()
    made = A.make(args.seed, (args.cx, args.cy), args.side, args.margin, prefix=prefix, flow=bool(args.flow), halo=args.halo)
    record = {"proto": proto.name, "seed": args.seed, "centre": [args.cx, args.cy], "side": args.side, "margin": args.margin, "halo": made["meta"]["built"]["halo"], "flow": bool(args.flow),
              "seconds_make": round(time.time() - t, 1), "seconds_process": round(time.time() - start, 1), "peak_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
              "pythonhashseed": os.environ.get("PYTHONHASHSEED"), "pieces": int(len(made["segments"]))}  # fmt: skip
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
