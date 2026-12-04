"""Build one field in this process with a copy of a prototype, count on its built graph, save it, write a record.

    python jd_build.py --proto DIR --seed S --centre CX CY --side MM --out PREFIX --rec REC.json
                       [--halo H] [--margin M] [--params JSON] [--probe nobed0] [--check-text] [--rule edge|alone]

--proto        a copy of a prototype (judge/proto_0: the prototype "combined" as delivered; judge/proto_m: the
               builder's mended copy). Nothing of a copy is changed on disk.
--probe nobed0 a PROBE, no model: in this process the function that lays round 1's bed of the nerve fibre layer
               (field._radial_capillaries) is replaced by one that lays nothing. With proto_0 this is "the prototype
               as it is, without the bed of the nerve fibre layer": the state BEFORE the mend.
--check-text   the decision of the removal is made a second and a third time on the same graph by the judge's
               function written from the amended text (text_rule.dead_branches, both readings of a strand with a
               free end), and the pieces on which they differ from the copy's decision are counted. The build is not
               changed by it.
--rule         a PROBE: the pieces that go are those of the judge's function (the copy's decision is replaced).
What is recorded: seconds and peak memory of the build alone, the md5 of the three files, the removal's own record,
and the judge's count on the graph of the built box (own.count).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def md5(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.md5()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def trimmed(value, depth: int = 0):
    """A record without its long lists."""
    if isinstance(value, dict):
        return {str(k): trimmed(v, depth + 1) for k, v in value.items() if k not in ("where",)}
    if isinstance(value, (list, tuple)):
        return [trimmed(v, depth + 1) for v in value[:12]]
    if isinstance(value, (np.floating, np.integer, np.bool_)):
        return value.item()
    if isinstance(value, np.ndarray):
        return f"array{value.shape}"
    return value


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--proto", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--centre", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--side", type=float, required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--rec", required=True)
    parser.add_argument("--halo", type=float, default=None)
    parser.add_argument("--margin", type=float, default=0.4)
    parser.add_argument("--params", default=None)
    parser.add_argument("--probe", default=None, choices=(None, "nobed0"))
    parser.add_argument("--check-text", action="store_true")
    parser.add_argument("--rule", default=None, choices=(None, "edge", "alone"))
    parser.add_argument("--no-save", action="store_true")
    parser.add_argument("--flow", action="store_true", help="the prototype's own solve of the field is written into the tables (speeds for the instrument); no vessel is taken out for it")
    parser.add_argument("--at-disc", action="store_true", help="the centre of the field is the centre of the nerve head of the eye (to 1 um)")
    args = parser.parse_args()
    proto = Path(args.proto).resolve()
    sys.path.insert(0, str(proto))
    start = time.time()
    import assemble as A  # noqa: E402
    import field  # noqa: E402
    import grow  # noqa: E402
    import wire  # noqa: E402

    import own  # noqa: E402

    t = time.time()
    cached = (grow.CACHE / f"eye{args.seed}.pkl").exists()
    grown = grow.grown(args.seed)
    eye_record = dict(from_cache=bool(cached), seconds=round(time.time() - t, 2))
    if args.at_disc:
        disc = grown[1].attrs["anat"]["disc"]
        args.centre = (round(float(disc[0]), 3), round(float(disc[1]), 3))
    probes = []
    if args.probe == "nobed0":
        field._radial_capillaries = lambda *a, **k: 0
        probes.append("no bed of the nerve fibre layer is laid (field._radial_capillaries replaced in this process)")
    text: dict = {}
    if args.check_text or args.rule:
        import text_rule

        def vtype_of(n, tree_nodes, t_type):
            vt = np.zeros(n, np.int64)
            vt[:tree_nodes] = np.asarray(t_type)[:tree_nodes]
            return vt

        calls = {"n": 0}
        if hasattr(wire, "_decide"):
            original = wire._decide

            def decide(n, a, b, bed, may_go, stays, tree_nodes, t_type, t_radius, artery, vein, x, y, reach, wide, wide_reach, *rest, **kw):
                found = original(n, a, b, bed, may_go, stays, tree_nodes, t_type, t_radius, artery, vein, x, y, reach, wide, wide_reach, *rest, **kw)
                calls["n"] += 1
                first_call = calls["n"] == 1
                if first_call or args.rule:
                    bound = reach if wide == "leave" else wide_reach
                    drawn = np.arange(n) < tree_nodes
                    vt = vtype_of(n, tree_nodes, t_type)
                    seg = np.hypot(x[a] - x[b], y[a] - y[b])
                    for reading in ("edge", "alone") if (first_call and args.check_text) else (args.rule,):
                        t0 = time.time()
                        goes, record = text_rule.dead_branches(n, a, b, may_go, stays, drawn, vt, x, y, bound, reading)
                        differ = goes != found["goes"]
                        if first_call:
                            text[reading] = dict(bound_mm=float(bound), pieces_in_the_graph=int((may_go | stays).sum()), pieces_that_go_by_the_copy=int(found["goes"].sum()),
                                                 pieces_that_go_by_the_text=int(goes.sum()), pieces_decided_otherwise=int(differ.sum()), their_length_mm=float(seg[differ].sum()),
                                                 left_by_the_copy=int(found["left"].sum()), left_by_the_text=int(record["left"].sum()), left_decided_otherwise=int((record["left"] != found["left"]).sum()),
                                                 seconds=round(time.time() - t0, 2))
                        if args.rule == reading:
                            found = dict(found)
                            found["goes"], found["left"] = goes, record["left"]
                return found

            wire._decide = decide
        else:
            original = wire._no_blood

            def no_blood(n, a, b, cand, stays, drawn_node, tree_nodes, t_type, artery, vein, x, y, reach=np.inf):
                dead, stats = original(n, a, b, cand, stays, drawn_node, tree_nodes, t_type, artery, vein, x, y, reach)
                calls["n"] += 1
                first_call = calls["n"] == 1
                if first_call or args.rule:
                    vt = vtype_of(n, tree_nodes, t_type)
                    seg = np.hypot(x[a] - x[b], y[a] - y[b])
                    for reading in ("edge", "alone") if (first_call and args.check_text) else (args.rule,):
                        t0 = time.time()
                        goes, record = text_rule.dead_branches(n, a, b, cand, stays, drawn_node, vt, x, y, reach, reading)
                        differ = goes != dead
                        if first_call:
                            text[reading] = dict(bound_mm=float(reach), pieces_in_the_graph=int((cand | stays).sum()), pieces_that_go_by_the_copy=int(dead.sum()),
                                                 pieces_that_go_by_the_text=int(goes.sum()), pieces_decided_otherwise=int(differ.sum()), their_length_mm=float(seg[differ].sum()),
                                                 left_by_the_copy=int(stats["left"].sum()), left_by_the_text=int(record["left"].sum()), left_decided_otherwise=int((record["left"] != stats["left"]).sum()),
                                                 seconds=round(time.time() - t0, 2))
                        if args.rule == reading:
                            stats = dict(stats)
                            dead, stats["left"] = goes, record["left"]
                return dead, stats

            wire._no_blood = no_blood
        if args.rule:
            probes.append(f"the pieces that go are decided by the judge's function written from the amended text (a strand with a free end: '{args.rule}')")
    params = json.loads(args.params) if args.params else None
    kwargs: dict = {}
    if params:
        kwargs["params"] = params
    if args.halo is not None:
        kwargs["halo"] = args.halo
    if args.flow:
        kwargs["flow"] = True
    prefix = Path(args.out)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    t_make = time.time()
    result = A.make(args.seed, (float(args.centre[0]), float(args.centre[1])), args.side, args.margin, prefix=None if args.no_save else prefix, **kwargs)
    seconds_make = time.time() - t_make
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    meta, out, geometry, segments = result["meta"], result["out"], result["geometry"], result["segments"]
    t = time.time()
    counted = own.count(out, geometry, len(segments))
    seconds_count = time.time() - t
    seg = segments
    not_drawn = seg["role"].to_numpy() != 0
    record = dict(
        proto=proto.name, seed=args.seed, centre=[float(args.centre[0]), float(args.centre[1])], side=args.side, margin=args.margin,
        halo=float(out["halo"]), params=params, probes=probes, pythonhashseed=os.environ.get("PYTHONHASHSEED"),
        seconds_make=round(seconds_make, 2), seconds_text_checks=round(sum(v["seconds"] for v in text.values()), 2) if text else 0.0, seconds_own_count=round(seconds_count, 2),
        seconds_process=round(time.time() - start, 2), stages=meta.get("seconds"), eye=eye_record, peak_memory_mb_after_make=round(peak, 1),
        nodes=int(len(result["nodes"])), segments=int(len(seg)),
        rows_of_bed_0_not_drawn=int((not_drawn & (seg["bed"].to_numpy() == 0)).sum()),
        mended_column=None if "mended" not in seg else {str(k): int(v) for k, v in seg["mended"].value_counts().items()},
        saved_mm_by_bed_3d={},
        md5=None if args.no_save else {name: md5(Path(f"{prefix}{name}")) for name in ("_nodes.parquet", "_segments.parquet", "_layers.npz")},
        wiring=trimmed(meta["growth"].get("wiring", {})),
        text=text,
        own=counted,
        traits={k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else None) for k, v in meta.get("traits", {}).items() if isinstance(v, (int, float, np.floating, np.integer))},
        zone_outline_radius_mm=[round(float(np.min(np.hypot(*np.asarray(meta["avascular_zone_outline_mm"]).T))), 4), round(float(np.max(np.hypot(*np.asarray(meta["avascular_zone_outline_mm"]).T))), 4)]
        if len(meta.get("avascular_zone_outline_mm", [])) else None,
    )
    Path(args.rec).parent.mkdir(parents=True, exist_ok=True)
    Path(args.rec).write_text(json.dumps(record, indent=1, default=str) + "\n")
    o = counted
    print(Path(args.rec).stem, "| make", record["seconds_make"], "s", record["peak_memory_mb_after_make"], "MB | rows", record["segments"],
          "| own: on no way field", o["field_proper"]["pieces_on_no_way"], round(o["field_proper"]["mm_on_no_way"], 3), "mm; saved", o["what_is_saved"]["pieces_on_no_way"],
          round(o["what_is_saved"]["mm_on_no_way"], 3), "mm; built", o["built_box"]["pieces_on_no_way"], round(o["built_box"]["mm_on_no_way"], 2), "mm | record left saved",
          record["wiring"].get("left_standing_on_no_way_in_what_is_saved"), "| text", {k: v["pieces_decided_otherwise"] for k, v in text.items()})


if __name__ == "__main__":
    main()
