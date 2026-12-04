"""Build one field with a design's own prototype, in this process, and record what it cost.

    python build_one.py PROTO_DIR SEED SIDE OUT_PREFIX [--centre CX CY] [--margin M] [--halo H]
                        [--set MODULE.NAME=NUMBER ...]

PROTO_DIR is a folder that holds the prototype (its ``assemble.py`` with ``make``); the judge runs
unchanged copies (``build/<design>/proto``), never the designer's folder, because a prototype
writes its cache of grown eyes beside itself. The prototype is called through the one function all
of them share, ``assemble.make(seed, centre, side, margin, prefix=..., ...)``; what differs between
prototypes is read from its signature:
- ``flow``: passed as False where the function has it (flow is not asked of round 2);
- the halo (tissue that is built round field and margin and not saved): the argument ``halo``
  where ``make`` has one, else the entry ``halo`` of ``beds.PARAMS`` through ``params``; a
  prototype without either has no halo and ``--halo`` is an error;
- ``--set field.BUILD_PAD=0.0`` gives a constant of a module of the prototype another number in
  this process (the files of the prototype stay as they are): for a prototype whose halo is a
  constant of its code and not a parameter.
Written beside the network: OUT_PREFIX.build.json with seconds (wall, of ``make`` alone and with
the loading or growing of the eye), peak memory of the process, PYTHONHASHSEED and the md5 sums of
the node table, the segment table and the layer file.
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import resource
import sys
import time
from pathlib import Path


def md5(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.md5()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("proto")
    parser.add_argument("seed", type=int)
    parser.add_argument("side", type=float)
    parser.add_argument("prefix")
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--margin", type=float, default=None)
    parser.add_argument("--halo", type=float, default=None)
    parser.add_argument("--set", dest="constants", action="append", default=[], metavar="MODULE.NAME=NUMBER")
    parser.add_argument("--flow", action="store_true", help="round 3: build with flow=True (the prototype writes flow, speed and pressure from its own solve of the field)")
    args = parser.parse_args()
    proto = Path(args.proto).resolve()
    sys.path.insert(0, str(proto))
    start = time.time()
    import assemble as A  # noqa: E402

    signature = inspect.signature(A.make)
    kwargs: dict = {}
    if "flow" in signature.parameters:
        kwargs["flow"] = bool(args.flow)
    margin = args.margin if args.margin is not None else signature.parameters["margin"].default
    halo_default = None
    try:
        import beds  # noqa: E402

        halo_default = getattr(beds, "PARAMS", {}).get("halo")
    except Exception:  # a prototype without beds.PARAMS has no halo to report
        halo_default = None
    if args.halo is not None:
        if "halo" in signature.parameters:
            kwargs["halo"] = args.halo
        elif halo_default is not None:
            kwargs["params"] = {"halo": args.halo}
        else:
            raise SystemExit("this prototype has no halo to change")
    changed: dict = {}
    for item in args.constants:
        target, value = item.split("=", 1)
        module_name, name = target.rsplit(".", 1)
        module = __import__(module_name)
        if not hasattr(module, name) or not isinstance(getattr(module, name), (int, float)):
            raise SystemExit(f"{module_name} has no number called {name}")
        changed[target] = dict(was=getattr(module, name), now=float(value))
        setattr(module, name, float(value))
    # the eye first, so that the cost of the field is its own (a prototype grows or loads the eye)
    grew = None
    try:
        import grow  # noqa: E402

        cached = (grow.CACHE / f"eye{args.seed}.pkl").exists()
        t = time.time()
        grow.grown(args.seed)
        grew = dict(from_cache=bool(cached), seconds=round(time.time() - t, 2))
    except Exception as error:  # a prototype that has no grow.grown builds its eye inside make
        grew = dict(error=repr(error))
    t_make = time.time()
    prefix = Path(args.prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    result = A.make(args.seed, (float(args.centre[0]), float(args.centre[1])), args.side, margin, prefix=prefix, **kwargs)
    seconds_make = time.time() - t_make
    meta = result.get("meta", {}) if isinstance(result, dict) else {}
    record = dict(
        proto=str(proto),
        seed=args.seed,
        side=args.side,
        centre=[float(args.centre[0]), float(args.centre[1])],
        margin=margin,
        halo=args.halo if args.halo is not None else halo_default,
        halo_is_default=args.halo is None,
        constants_changed=changed,
        nodes=int(len(result["nodes"])) if isinstance(result, dict) and "nodes" in result else None,
        segments=int(len(result["segments"])) if isinstance(result, dict) and "segments" in result else None,
        seconds_make=round(seconds_make, 2),
        seconds_process=round(time.time() - start, 2),
        eye=grew,
        stages=meta.get("seconds"),
        peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
        pythonhashseed=os.environ.get("PYTHONHASHSEED"),
        md5={name: md5(Path(f"{prefix}{name}")) for name in ("_nodes.parquet", "_segments.parquet", "_layers.npz")},
    )
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
