"""Build one field of one eye with a prototype's own `assemble.make`, in this process.

    ./py.sh build_field.py PROTO_DIR SEED CX CY SIDE PREFIX [--margin M] [--flow]

PROTO_DIR holds the prototype (its `assemble.py`; the bed generator of this study:
`octa/macula/bed_proto_snapshot`, or a builder's copy of it). Nothing in PROTO_DIR is written: the
prototypes keep grown eyes beside their own code (`grow.CACHE`), and that path is pointed, in this process
only, at the harness's own cache (`work/eyes`); no bytecode is written (py.sh). `--flow` passes
`flow=True` where `make` takes it (the tables then carry the prototype's own flow, which form VLB reads to
find the vessels; nothing of the geometry may depend on it). Writes PREFIX.build.json beside the network:
seconds, peak memory, the hash seed of the process.

This is also the command to give to `rules.py --builder`:

    ./py.sh rules.py --builder "./py.sh build_field.py PROTO_DIR {seed} {cx} {cy} {side} {prefix}" --seed 6001
"""
from __future__ import annotations

import argparse
import inspect
import json
import os
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mh_net as N  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("proto")
    parser.add_argument("seed", type=int)
    parser.add_argument("cx", type=float)
    parser.add_argument("cy", type=float)
    parser.add_argument("side", type=float)
    parser.add_argument("prefix")
    parser.add_argument("--margin", type=float, default=None)
    parser.add_argument("--flow", action="store_true")
    args = parser.parse_args()
    proto = Path(args.proto).resolve()
    sys.path.insert(0, str(proto))
    start = time.time()
    try:
        import grow

        if hasattr(grow, "CACHE"):
            N.EYES.mkdir(parents=True, exist_ok=True)
            grow.CACHE = N.EYES
    except ImportError:
        pass
    import assemble as A

    signature = inspect.signature(A.make)
    kwargs = {}
    if "flow" in signature.parameters:
        kwargs["flow"] = bool(args.flow)
    elif args.flow:
        raise SystemExit("this prototype's make takes no flow")
    margin = args.margin if args.margin is not None else signature.parameters["margin"].default
    prefix = Path(args.prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    t = time.time()
    A.make(args.seed, (args.cx, args.cy), args.side, margin, prefix=prefix, **kwargs)
    record = {"proto": str(proto), "seed": args.seed, "centre": [args.cx, args.cy], "side": args.side, "margin": margin, "flow": bool(args.flow), "seconds_make": round(time.time() - t, 1),
              "seconds_process": round(time.time() - start, 1), "peak_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), "pythonhashseed": os.environ.get("PYTHONHASHSEED")}  # fmt: skip
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
