"""Build a PROBE (a network changed for a test; never a model): the walls of drawn vessels asked another way.

    python jm_probe2.py PROTO_DIR SEED SIDE OUT_PREFIX --probe wall_space|wall_wording|as_is [--centre CX CY]

The files of the prototype stay as they are: nfl.Walls.hit (the test of a piece of a capillary or of a join against the
wall of a drawn vessel) is replaced in this process.
wall_space    the builder's own probe (his work/probe_wall3.py, read; written again here): the delivered test OR the axis
              of the piece nearer IN SPACE than the lumen radius + 4 um to the axis of a drawn piece;
wall_wording  the wording the builder proposes for the specification, read literally and alone: the axis of the piece
              nearer in space than the lumen radius + the radius of the widest capillary + 4 um to the axis of a drawn piece;
as_is         nothing replaced (for a probe that is a changed copy of the prototype's folder).
"""
from __future__ import annotations

import argparse, hashlib, json, os, resource, sys, time
from pathlib import Path

import numpy as np


def md5(path):
    h = hashlib.md5(); h.update(Path(path).read_bytes()); return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("proto"); parser.add_argument("seed", type=int); parser.add_argument("side", type=float); parser.add_argument("prefix")
    parser.add_argument("--probe", required=True, choices=("wall_space", "wall_wording", "as_is"))
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--nfl", action="append", default=[], metavar="KEY=NUMBER", help="another number of PARAMS['nfl'] for this build (a probe)")
    args = parser.parse_args()
    sys.path.insert(0, str(Path(args.proto).resolve()))
    import assemble as A
    import grow
    import nfl as NF
    from beds import PARAMS
    grow.grown(args.seed)
    extra = dict(pieces_stopped_by_the_test_in_space_alone=0, pieces_the_delivered_test_stops_and_this_one_does_not=0)
    planar = NF.Walls.hit
    gap = 1e-3 * PARAMS["nfl"]["depth_gap_um"]

    def hit(self, p0, p1, z0, z1):
        out = planar(self, p0, p1, z0, z1)
        if len(p0) == 0 or len(self.a) == 0:
            return out
        widen = 0.0 if args.probe == "wall_space" else (self.room - gap)
        pi, dj = self._near(0.5 * (p0 + p1), 0.5 * float(np.hypot(*(p1 - p0).T).max()), self.clear + widen)
        more = np.zeros(len(p0), bool)
        if len(pi):
            a3, b3 = np.column_stack([p0, z0]), np.column_stack([p1, z1])
            dist, _, _ = NF.seg_seg(a3[pi], b3[pi], self.a3[dj], self.b3[dj])
            more[pi[dist < self.d["radius"][dj] + self.clear + widen]] = True
        extra["pieces_stopped_by_the_test_in_space_alone"] += int((more & ~out).sum())
        extra["pieces_the_delivered_test_stops_and_this_one_does_not"] += int((out & ~more).sum())
        return (out | more) if args.probe == "wall_space" else more

    if args.probe != "as_is":
        NF.Walls.hit = hit
    t = time.time()
    prefix = Path(args.prefix); prefix.parent.mkdir(parents=True, exist_ok=True)
    kwargs = {"params": {"nfl": {k: float(v) for k, v in (item.split("=", 1) for item in args.nfl)}}} if args.nfl else {}
    result = A.make(args.seed, (float(args.centre[0]), float(args.centre[1])), args.side, 0.4, prefix=prefix, **kwargs)
    rec = result["meta"]["growth"]["nfl"]
    record = dict(probe=args.probe, proto=str(Path(args.proto).resolve()), seed=args.seed, side=args.side, centre=list(args.centre), seconds_make=round(time.time() - t, 2),
                  peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), pythonhashseed=os.environ.get("PYTHONHASHSEED"),
                  segments=int(len(result["segments"])), nfl_numbers_changed=args.nfl, extra=extra, made_over_asked=rec.get("length_in_what_is_saved_step_by_step", {}).get("bed_made_over_asked"),
                  left_standing_in_what_is_saved=rec.get("removal", {}).get("left_standing_on_no_way_in_what_is_saved"),
                  md5={n: md5(f"{prefix}{n}") for n in ("_nodes.parquet", "_segments.parquet", "_layers.npz")})
    Path(f"{prefix}.build.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
