"""A PROBE (a network changed for a test, never a model): the whole field built on a drawn table WITHOUT ITS THINNEST TWIGS.

    python jw_probe_thin.py PROTO_DIR SEED SIDE OUT_PREFIX --least-um D [--centre CX CY] [--halo H]

In this process only, the node table of the eye that the prototype reads (grow.grown) is given without every terminal piece
whose lumen is thinner than D um, taken from the tips back until a piece of D um or a branching is met (the files of the
prototype and the cache of grown eyes stay as they are). The plan of the eye, the units, the three grown beds and the bed of
the nerve fibre layer are then made by the unchanged code on that table. It answers: with another drawn table, do the rules
still hold, and how does the amount of the bed move? Written beside the network: OUT_PREFIX.build.json."""
from __future__ import annotations

import argparse, hashlib, json, os, resource, sys, time
from pathlib import Path

import numpy as np


def md5(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("proto"); parser.add_argument("seed", type=int); parser.add_argument("side", type=float); parser.add_argument("prefix")
    parser.add_argument("--least-um", type=float, required=True)
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--halo", type=float, default=None)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(args.proto).resolve()))
    import grow

    whole = grow.grown
    taken: dict = {}

    def without_thin_twigs(seed: int):
        state, nodes = whole(seed)
        parent = nodes["parent"].to_numpy().astype(np.int64)
        radius = nodes["radius"].to_numpy()
        n = len(nodes)
        alive = np.ones(n, bool)
        while True:
            kids = np.bincount(parent[alive & (parent >= 0)], minlength=n)
            leaf = alive & (kids == 0) & (parent >= 0) & (2e3 * radius < args.least_um)
            if not leaf.any():
                break
            alive &= ~leaf
        new = np.cumsum(alive) - 1
        out = nodes[alive].copy()
        p = parent[alive]
        out["parent"] = np.where(p >= 0, new[np.maximum(p, 0)], -1).astype(nodes["parent"].dtype)
        out = out.reset_index(drop=True)
        out.index.name = nodes.index.name
        out.attrs = dict(nodes.attrs)
        x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
        seg = np.where(parent >= 0, np.hypot(x - x[np.maximum(parent, 0)], y - y[np.maximum(parent, 0)]), 0.0)
        taken.update(nodes_of_the_eye=int(n), nodes_taken=int((~alive).sum()), mm_of_drawn_vessel_of_the_eye=float(seg.sum()), mm_taken=float(seg[~alive].sum()))
        return state, out

    grow.grown = without_thin_twigs
    import assemble as A

    kwargs: dict = {}
    if args.halo is not None:
        kwargs["halo"] = args.halo
    t = time.time()
    prefix = Path(args.prefix); prefix.parent.mkdir(parents=True, exist_ok=True)
    result = A.make(args.seed, (float(args.centre[0]), float(args.centre[1])), args.side, 0.4, prefix=prefix, **kwargs)
    nfl = result["meta"]["growth"]["nfl"]
    record = dict(probe=f"drawn table without terminal twigs thinner than {args.least_um} um", seed=args.seed, side=args.side, centre=list(args.centre), halo=args.halo,
                  seconds_make=round(time.time() - t, 2), peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"),
                  segments=int(len(result["segments"])), drawn_table=taken, length_step_by_step=nfl.get("length_in_what_is_saved_step_by_step"), check_of_ways=nfl.get("check_of_ways"),
                  md5={n: md5(f"{prefix}{n}") for n in ("_nodes.parquet", "_segments.parquet", "_layers.npz")})
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps({k: record[k] for k in ("probe", "seed", "side", "seconds_make", "peak_memory_mb", "drawn_table")}), json.dumps(record["length_step_by_step"]))


if __name__ == "__main__":
    main()
