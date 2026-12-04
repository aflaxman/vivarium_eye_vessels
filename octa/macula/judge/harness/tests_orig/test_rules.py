"""Tests of the rule test (mh_rules.py, rules.py, build_field.py).

    ./py.sh tests/test_rules.py [toy|sprouts|lobules ...]      -> tests/results/test_rules.json

toy      a toy builder whose pattern is a function of the tissue passes; three toy builders that break
         the rule in three ways are caught (a lattice that hangs on the corner of the box, a lumen that
         depends on the field, a lumen that depends on the order of the pieces). The lattice on the
         corner is caught by the field with an odd centre only: the two fields of the judge's pair have
         corners that differ by a multiple of its step, and the test says so;
sprouts  the prototype of round 2 that the judge found to be the same tissue in every field: the same
         pieces, none differing, as the judge's record (shift_sprouts_6001_field.json);
lobules  the prototype that the judge found NOT to be a function of the tissue alone: the harness finds
         the judge's differing pieces again, count for count (shift_lobules_6001_field.json).
Both prototypes are run from their designers' folders without writing there (build_field.py).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mh_paths as P  # noqa: E402
import mh_rules as MR  # noqa: E402

CHECKS: list = []
JUDGE = P.OCTA / "round2" / "judging" / "anatomy" / "work" / "rules"


def check(name: str, got, want) -> None:
    ok = got == want
    CHECKS.append({"check": name, "got": got, "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got}, want {want}", flush=True)


def toy() -> None:
    for mode, same in (("tissue", True), ("corner", False), ("lumen", False), ("order", False)):
        builder = f"{P.PYTHON} {HERE / 'toy_builder.py'} {mode} {{seed}} {{cx}} {{cy}} {{side}} {{prefix}}"
        result = MR.two_fields(builder, 7, HERE / "work" / "rules", say=lambda text: None)
        first = result["comparisons"][0]["field"]["smaller_in_larger"]
        print(f"   toy builder '{mode}': pieces {first['pieces']}, without the same piece {first['without_the_same_piece']}, another lumen {first['with_another_lumen']}; over all comparisons {result['rows']['largest count of differing pieces in a field proper, over all comparisons']}", flush=True)
        check(f"toy builder '{mode}': the same tissue in the field proper", result["same_tissue_in_the_field_proper"], same)
        if mode == "tissue":
            check("toy builder 'tissue': three fields, three comparisons, none differs over field and margin either", [c["saved"]["smaller_in_larger"]["without_the_same_piece"] + c["saved"]["smaller_in_larger"]["with_another_lumen"] for c in result["comparisons"]], [0, 0, 0])
        if mode == "corner":
            check("toy builder 'corner': the judge's pair alone (corners 0.5 mm apart, lattice of 0.05 mm) does not see it", first["without_the_same_piece"], 0)
            check("toy builder 'corner': the field with the odd centre does", result["comparisons"][1]["field"]["smaller_in_larger"]["without_the_same_piece"] > 0, True)
            pair_only = MR.two_fields(builder, 7, HERE / "work" / "rules", odd=False, say=lambda text: None)
            check("toy builder 'corner': without the odd field the test passes it (the limit of two fields)", pair_only["same_tissue_in_the_field_proper"], True)
        if mode in ("lumen", "order"):
            check(f"toy builder '{mode}': every piece is there, lumens differ", (first["without_the_same_piece"], first["with_another_lumen"] > 0), (0, True))


def prototype(design: str) -> None:
    proto = P.OCTA / "round2" / design / "proto"
    builder = f"./py.sh build_field.py {proto} {{seed}} {{cx}} {{cy}} {{side}} {{prefix}}"
    result = MR.two_fields(builder, 6001, HERE / "work" / "rules", say=lambda text: print(text, flush=True))
    stored = json.loads((JUDGE / f"shift_{design}_6001_field.json").read_text())
    mine = result["comparisons"][0]["field"]
    for way, key in (("smaller_in_larger", "a_in_b"), ("larger_in_smaller", "b_in_a")):
        theirs = stored[key]
        check(f"{design} 6001, {way}: pieces of the field proper", mine[way]["pieces"], theirs["pieces"])
        check(f"{design} 6001, {way}: without the same piece", mine[way]["without_the_same_piece"], theirs["without_the_same_piece"])
        check(f"{design} 6001, {way}: with another lumen", mine[way]["with_another_lumen"], theirs["with_another_lumen"])
        check(f"{design} 6001, {way}: without the same piece, by bed", mine[way]["without_by_bed"], {bed: v["without"] for bed, v in theirs["by_bed (pieces that are not drawn)"].items()})
    check(f"{design} 6001: the verdict of the harness", result["same_tissue_in_the_field_proper"], design == "sprouts")
    print(f"   {design}: fields built in {[f['seconds'] for f in result['fields']]} s; over field and margin: {result['rows']['the same over field and margin: without the same piece / another lumen / another label']}", flush=True)


if __name__ == "__main__":
    parts = sys.argv[1:] or ["toy", "sprouts", "lobules"]
    if "toy" in parts:
        toy()
    for design in ("sprouts", "lobules"):
        if design in parts:
            prototype(design)
    (HERE / "results").mkdir(exist_ok=True)
    name = "test_rules.json" if len(parts) == 3 else f"test_rules__{'_'.join(parts)}.json"
    (HERE / "results" / name).write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)
