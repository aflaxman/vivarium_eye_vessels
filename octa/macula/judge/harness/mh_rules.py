"""Is the network a function of the tissue? Two fields of one eye, built by a candidate's builder in two
processes, compared piece for piece where they overlap.

The comparison is the anatomy judge's `same_tissue.compare` (unchanged): a piece is a row of the segment
table; two pieces are the same when both ends agree to 1 nm in x, y and depth; lumen (1e-9 mm), kind, bed
and role are compared apart. Region "field": the field proper of the smaller field; "saved": field and
margin, which the specification asks to be complete and the same in every field.

The builder is a command with the places {seed} {cx} {cy} {side} {prefix}; it must write the four files of
the exchange format at {prefix}. Fields: 3 mm at the fovea and 4 mm about (0.5, 0), the judge's pair with
another centre, and (`odd=True`, the default) 3 mm about (0.137, -0.291), compared with both: the corners
of the judge's pair differ by a multiple of 0.5 mm, so a lattice that hangs on the corner of the box and
whose step divides 0.5 mm repeats in both and is not seen (tests/test_rules.py shows it); the odd centre
is divided by no step. Every field is built in a process of its own with another hash seed
(PYTHONHASHSEED 0, 4242, 11): a pattern that leans on the order of a set or a dict differs between them.

What this test cannot say: that a rule has a bounded reach (two or three fields are a demonstration);
that a field agrees with one not built; anything about flow (a solve of one field is not compared).
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import time
from pathlib import Path

import mh_paths as P

FIELDS = ((0.0, 0.0, 3.0), (0.5, 0.0, 4.0))
ODD = (0.137, -0.291, 3.0)
HASH_SEEDS = ("0", "4242", "11")
SUFFIXES = ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz", ".build.json")


def _summary(way: dict) -> dict:
    out = {k: way.get(k) for k in ("pieces", "without_the_same_piece", "with_another_lumen", "with_another_kind_bed_or_role", "largest_difference_of_lumen_um", "pieces_written_twice_in_this_network")}
    out["without_by_bed"] = {bed: v["without"] for bed, v in way.get("by_bed (pieces that are not drawn)", {}).items()}
    out["another_lumen_by_bed"] = {bed: v["another_lumen"] for bed, v in way.get("by_bed (pieces that are not drawn)", {}).items()}
    out["drawn_without"] = way.get("drawn_vessels", {}).get("without")
    out["farthest_inside_the_edge_um"] = (way.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)") or [None] * 4)[3]
    return out


def two_fields(builder: str, seed: int, work: Path, odd: bool = True, keep: bool = False, say=print) -> dict:
    st = P.colleague("same_tissue")
    work.mkdir(parents=True, exist_ok=True)
    fields = list(FIELDS) + ([ODD] if odd else [])
    prefixes, built = [], []
    for k, (cx, cy, side) in enumerate(fields):
        prefix = work / f"rules_eye{seed}_{side:g}mm_at_{cx:g}_{cy:g}"
        command = builder.format(seed=seed, cx=cx, cy=cy, side=side, prefix=prefix)
        start = time.time()
        done = subprocess.run(shlex.split(command), env=dict(os.environ, PYTHONHASHSEED=HASH_SEEDS[k]), capture_output=True, text=True, cwd=str(P.HARNESS))
        if done.returncode != 0 or not Path(f"{prefix}_segments.parquet").exists():
            raise RuntimeError(f"the builder failed on field {k}: {command}\n{done.stderr[-2000:]}")
        prefixes.append(prefix)
        built.append({"centre": [cx, cy], "side": side, "seconds": round(time.time() - start, 1), "pythonhashseed": HASH_SEEDS[k]})
        say(f"   built {side:g} mm about ({cx:g}, {cy:g}) in {time.time() - start:.0f} s")
    pairs = [(0, 1)] + ([(2, 1), (2, 0)] if odd else [])
    out: dict = {"builder": builder, "seed": seed, "fields": built, "comparisons": []}
    worst = 0
    for i, j in pairs:
        entry = {"smaller": built[i], "larger": built[j]}
        for region in ("field", "saved"):
            result = st.compare(str(prefixes[i]), str(prefixes[j]), region)
            entry[region] = {"box": result["box"], "smaller_in_larger": _summary(result["a_in_b"]), "larger_in_smaller": _summary(result["b_in_a"])}
            for way in (result["a_in_b"], result["b_in_a"]):
                count = (way.get("without_the_same_piece") or 0) + (way.get("with_another_lumen") or 0) + (way.get("with_another_kind_bed_or_role") or 0)
                if region == "field":
                    worst = max(worst, count)
        out["comparisons"].append(entry)
    first = out["comparisons"][0]
    out["rows"] = {
        "pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0))": first["field"]["smaller_in_larger"]["pieces"],
        "of them without the same piece in the other field": first["field"]["smaller_in_larger"]["without_the_same_piece"],
        "pieces of the other field in that region without the same piece in the 3 mm field": first["field"]["larger_in_smaller"]["without_the_same_piece"],
        "with another lumen": first["field"]["smaller_in_larger"]["with_another_lumen"],
        "with another kind, bed or role": first["field"]["smaller_in_larger"]["with_another_kind_bed_or_role"],
        "the same over field and margin: without the same piece / another lumen / another label": [first["saved"]["smaller_in_larger"]["without_the_same_piece"], first["saved"]["smaller_in_larger"]["with_another_lumen"], first["saved"]["smaller_in_larger"]["with_another_kind_bed_or_role"]],
        "of the pieces without a partner over field and margin, by bed": first["saved"]["smaller_in_larger"]["without_by_bed"],
        "largest count of differing pieces in a field proper, over all comparisons": worst,
    }
    out["same_tissue_in_the_field_proper"] = bool(worst == 0)
    if not keep:
        for prefix in prefixes:
            for suffix in SUFFIXES:
                path = Path(f"{prefix}{suffix}")
                if path.exists():
                    path.unlink()
    return out
