"""The checker's tables (verify/work/v_tables.json) against the builder's results.json, number by number. No PyTorch."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
BUILD = VERIFY.parent / "build"
TOL = 1e-12


def main() -> int:
    mine = json.loads((VERIFY / "work" / "v_tables.json").read_text())
    theirs = json.loads((BUILD / "results.json").read_text())
    n = 0
    bad = []

    def num(what: str, a, b, tol: float = TOL) -> None:  # noqa: ANN001
        nonlocal n
        n += 1
        if a is None or b is None or abs(a - b) > tol:
            bad.append(f"{what}: mine {a!r}, builder {b!r}")

    def same(what: str, a, b) -> None:  # noqa: ANN001
        nonlocal n
        n += 1
        if a != b:
            bad.append(f"{what}: mine {a!r}, builder {b!r}")

    z, tz = mine["zero_label"], theirs["zero_label"]
    for i, v in z["dice"].items():
        num(f"no label, Dice of {i}", v, tz["dice"][i])
    num("D_0", z["D_0"], tz["null_minus_U"]["mean"])
    for key, v in z["singles"].items():
        num(f"no label, {key}", v, tz["null_minus_U"]["singles"][key])
    num("W_0", z["W_0"], tz["W_0"])
    for a, b in zip(z["range_without_one_image"], tz["null_minus_U"]["range_without_one_image"]):
        num("no label, range without one image", a, b)
    num("no label, earlier minus U", z["earlier_minus_U"], tz["earlier_minus_U"]["mean"])
    num("no label, earlier minus null", z["earlier_minus_null"], tz["earlier_minus_null"]["mean"])
    num("no label, earlier within", z["earlier_within"], abs(tz["earlier_within"]))
    for key, c in mine["cells"].items():
        t = theirs["cells"][key]
        r, tr = c["reading"], t["reading"]
        for a, b in zip(r["D_by_draw"], tr["per_draw"]):
            num(f"{key} D by draw", a, b)
        num(f"{key} D", r["D"], tr["mean"])
        num(f"{key} s_D", r["s_D"], tr["sd"])
        for a, b in zip(r["without_one_image"], tr["without_one_image"]):
            num(f"{key} D without one image", a, b)
        num(f"{key} W", r["W"], tr["W"])
        same(f"{key} W pair", r["W_pair"], tr["W_pair"])
        same(f"{key} word", r["word"], tr["word"])
        same(f"{key} marks", r["marks"], tr["marks"])
        for row in tr["within"]:
            num(f"{key} within {row['pair']}", r["within"][row["pair"]]["mean"], row["mean"])
            for a, b in zip(r["within"][row["pair"]]["per_draw"], row["per_draw"]):
                num(f"{key} within {row['pair']} per draw", a, b)
        same(f"{key} number of pairs within", len(r["within"]), len(tr["within"]))
        for pair, row in tr["singles"].items():
            num(f"{key} single {pair}", r["singles"][pair], row["mean"])
        num(f"{key} wider grid D", c["reading_on_the_wider_grid"]["D"], tr["wider_grid"]["mean"])
        num(f"{key} wider grid W", c["reading_on_the_wider_grid"]["W"], tr["wider_grid"]["W"])
        same(f"{key} wider grid word", c["reading_on_the_wider_grid"]["word"], tr["wider_grid"]["word"])
        t2 = t["with_s0_and_s1_alone"]
        num(f"{key} s0 and s1 alone D", c["with_s0_and_s1_alone"]["D"], t2["mean"])
        num(f"{key} s0 and s1 alone W", c["with_s0_and_s1_alone"]["W"], t2["W"])
        same(f"{key} s0 and s1 alone word", c["with_s0_and_s1_alone"]["word"], t2["word"])
        for a, b in zip(c["with_s0_and_s1_alone"]["range_without_one_image"], t2["range_without_one_image"]):
            num(f"{key} s0 and s1 alone, range without one image", a, b)
        for pair, row in t["seed_by_seed"]["pairs"].items():
            num(f"{key} seed by seed {pair}", c["seed_by_seed"][pair]["mean"], row["mean"])
        for i, v in t["per_training_means"].items():
            num(f"{key} per-training mean {i}", c["per_training_means"][i], v)
        num(f"{key} Welch t", c["welch"]["t"], t["welch"]["t"], 1e-9)
        num(f"{key} Welch df", c["welch"]["df"], t["welch"]["df"], 1e-9)
        num(f"{key} Welch p", c["welch"]["p"], t["welch"]["p_two_sided"], 1e-9)
        same(f"{key} rough count", c["rough_count"], t["rough_count_of_draws_for_the_floor"])
        num(f"{key} share left", c["share_left"], t["share_of_the_difference_with_no_label"])
        for i, row in t["against_scratch"].items():
            num(f"{key} {i} minus scratch", c["against_scratch"][i]["mean"], row["mean"])
            num(f"{key} {i} minus scratch, SD", c["against_scratch"][i]["sd"], row["sd"])
            same(f"{key} {i} against scratch, word", c["against_scratch"][i]["word"], row["reading"])
        for s, row in t["set_against_scratch"].items():
            same(f"{key} set {s} against scratch, word", c["set_against_scratch"][s]["word"], row["reading"])
            num(f"{key} set {s} gain", c["set_against_scratch"][s]["G"], row["gain"])
        same(f"{key} hangs on the draw", c["hangs_on_the_draw"], t["reading_against_scratch_hangs_on_the_draw"])
        for other in ("U", "null"):
            num(f"{key} earlier minus {other}", c["earlier"][f"earlier minus {other}"]["mean"], t["earlier"][f"minus_{other}"]["mean"])
            for a, b in zip(c["earlier"][f"earlier minus {other}"]["per_draw"], t["earlier"][f"minus_{other}"]["per_draw"]):
                num(f"{key} earlier minus {other} per draw", a, b)
        num(f"{key} earlier within", c["earlier"]["its_two_trainings_apart"], abs(t["earlier"]["within"][0]["mean"]))
    for k, w in mine["after_k"].items():
        same(f"after {k}", w.replace("1 labels", "1 label"), theirs["after_k"][k]["word"])
    same("ceilings", sorted(x for c in mine["cells"].values() for x in c["ceilings"]), sorted(theirs["ceilings"]))
    same("first test cells the same", sum(1 for x in mine["first_test_cells"] if x.get("same")), sum(1 for x in theirs["first_test_cells_made_again"] if x["same"]))
    print(f"{n} numbers and words compared; {len(bad)} differ")
    for b in bad[:30]:
        print("  DIFFERS", b)
    (VERIFY / "work" / "v_compare_tables.json").write_text(json.dumps({"compared": n, "differ": bad}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
