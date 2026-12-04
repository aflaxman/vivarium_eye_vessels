"""Planted cases for the third computation (dr_recount.py): made-up records with a known answer. No PyTorch, no real picture.

    python -I -B dr_recount_planted.py        writes tests_out/recount_planted.json

The second builder's test of ITS OWN new script; the planted tests of the first builder (tests_out/results.json) are
not run again and not touched. It uses the first builder's maker of made-up records (dr_tests_tables.make) in that
test's own root (tests_out/tables: a copy of the real addendum, so the plan is the real one), lets dr_tables.py table
them, and then asks of dr_recount.py (a) the word that the planted numbers call for and (b) no difference to the table
maker in any number or word that it compares. Nothing here is a result. The root is emptied at the end.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import dr_tests_tables as planted  # noqa: E402  sets DRAWS_ROOT to tests_out/tables before fd_paths is read

import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
import dr_tables  # noqa: E402

TEST = "octa500_3m"
DIFFER, NOTHING = "the draws differ", "no difference that can be read"
CELLS = [(v, k) for v in ("fast", "slow") for k in (1, 5, 20)]
CHECKS: list[dict] = []


def check(what: str, holds: bool, note: str = "") -> None:
    CHECKS.append({"test": what, "holds": bool(holds), "note": note})
    print(("ok    " if holds else "FAILS ") + what + (f"  [{note}]" if note and not holds else ""), flush=True)


def tabled_and_recounted() -> tuple[dict, dict]:
    """The table maker's document on the made-up records, and the third computation's."""
    made_again = dr_tables.made_again
    dr_tables.made_again = lambda runs: []  # made-up records are no cells of the first test
    try:
        doc = dr_tables.build()
    finally:
        dr_tables.made_again = made_again
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    (fd_paths.ROOT / "recount.json").unlink(missing_ok=True)  # never the recount of the case before
    out = subprocess.run([sys.executable, "-I", "-B", str(HERE / "dr_recount.py")], capture_output=True, text=True, env=dict(os.environ))
    assert out.returncode in (0, 1) and "Traceback" not in out.stderr and (fd_paths.ROOT / "recount.json").exists(), out.stderr[-900:]
    return doc, json.loads((fd_paths.ROOT / "recount.json").read_text())


def words(rec: dict) -> dict:
    return {key: (None if c["reading"] is None else c["harness_grid"]["word"]) for key, c in rec["cells"].items()}


def main() -> int:
    assert not fd_paths.STRICT and fd_paths.ROOT == planted.TEST_ROOT.resolve(), "this test never runs in the real folder"
    fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
    assert fd_plan.sha256_of(fd_paths.ADDENDUM) == fd_plan.sha256_of(fd_paths.REAL_ROOT / "addendum.md"), "the test root does not hold the real addendum"
    plan, sha = fd_plan.load()
    is_null = lambda init: init.startswith("null")  # noqa: E731

    planted.make(plan, sha, lambda v, k, d, init: 0.0)
    doc, rec = tabled_and_recounted()
    check("no effect planted: the recount reads 'no difference that can be read' at every k and rate and after every k, with three trainings of each set, and is the table maker's in every number",
          all(w == NOTHING for w in words(rec).values()) and all(rec["after_k"][str(k)].startswith("no difference that can be read after") for k in (1, 5, 20))
          and all(c["trainings_each"] == 3 for c in rec["cells"].values()) and not rec["differences_to_results_json"] and rec["trainings_with_a_record"] == 162,
          str(rec["differences_to_results_json"][:3]))

    planted.make(plan, sha, lambda v, k, d, init: 0.03 if is_null(init) else 0.0)
    doc, rec = tabled_and_recounted()
    c = rec["cells"]["slow|5"]
    check("null planted 0.030 above U: 'the draws differ' everywhere, no mark, 'the draws differ after k labels'; D is 0.030 in every draw and without any one image; D_0 is 0.030",
          all(w == DIFFER for w in words(rec).values()) and all(not x["marks"] for x in rec["cells"].values()) and all(rec["after_k"][str(k)].startswith("the draws differ after") for k in (1, 5, 20))
          and abs(c["harness_grid"]["mean"] - 0.03) < 0.001 and all(abs(x - 0.03) < 0.002 for x in c["harness_grid"]["per_draw"] + c["harness_grid"]["without_one_image"])
          and abs(rec["zero"]["D_0"] - 0.03) < 0.001 and not rec["differences_to_results_json"], str(rec["differences_to_results_json"][:3]))
    check("  U reads nothing against scratch and null reads up: the reading against scratch hangs on the draw; the earlier set lies 0.030 below null; rough count 36 give or take",
          c["set_against_scratch"]["U"]["reading"] == "nothing" and c["set_against_scratch"]["null"]["reading"] == "up" and c["hangs_on_the_draw"] is True
          and abs(c["earlier"]["minus_null"] + 0.03) < 0.001 and abs(c["earlier"]["minus_U"]) < 0.001 and 33 <= c["rough_count"] <= 39)

    planted.make(plan, sha, lambda v, k, d, init: -0.03 if is_null(init) and v == "fast" else 0.0)
    doc, rec = tabled_and_recounted()
    check("null planted 0.030 BELOW U at 0.002 only: 'the draws differ' at 0.002 with a mean below 0, 'no difference' at 0.0003, 'it depends on the rate' after every k",
          all(rec["cells"][f"fast|{k}"]["harness_grid"]["word"] == DIFFER and rec["cells"][f"fast|{k}"]["harness_grid"]["mean"] < 0 and rec["cells"][f"slow|{k}"]["harness_grid"]["word"] == NOTHING
              and rec["after_k"][str(k)] == "it depends on the rate" for k in (1, 5, 20)) and not rec["differences_to_results_json"], str(rec["differences_to_results_json"][:3]))

    planted.make(plan, sha, lambda v, k, d, init: (0.03 if v == "fast" else -0.03) if is_null(init) else 0.0)
    doc, rec = tabled_and_recounted()
    check("null above U at one rate and below at the other: both rates 'the draws differ', after k 'it depends on the rate'",
          all(w == DIFFER for w in words(rec).values()) and all(rec["after_k"][str(k)] == "it depends on the rate" for k in (1, 5, 20)) and not rec["differences_to_results_json"],
          str(rec["differences_to_results_json"][:3]))

    planted.make(plan, sha, lambda v, k, d, init: (-0.03 if d == 2 else 0.03) if is_null(init) else 0.0)
    doc, rec = tabled_and_recounted()
    check("null above U in two draws of the labelled images and below in the third: 'no difference that can be read'",
          all(w == NOTHING for w in words(rec).values()) and not rec["differences_to_results_json"], str(rec["differences_to_results_json"][:3]))

    planted.make(plan, sha, lambda v, k, d, init: (0.015 if is_null(init) else 0.0) + (0.03 if init == "U_s0" else 0.0))
    doc, rec = tabled_and_recounted()
    h = rec["cells"]["fast|1"]["harness_grid"]
    check("null 0.015 above the level, U_s0 0.030 above its sisters: 'no difference that can be read'; W is 0.030 and is U_s0 against a sister",
          all(w == NOTHING for w in words(rec).values()) and abs(h["W"] - 0.03) < 0.001 and h["W_pair"].startswith("U_s0 minus") and not rec["differences_to_results_json"],
          str(rec["differences_to_results_json"][:3]))

    planted.make(plan, sha, lambda v, k, d, init: 0.006 if is_null(init) else 0.0, noise=0.0001)
    doc, rec = tabled_and_recounted()
    c = rec["cells"]["slow|20"]
    check("null 0.006 above U with very little noise: one sign, above W, under the floor: 'no difference that can be read', no mark, and no NEAR without the sign either",
          all(w == NOTHING for w in words(rec).values()) and c["harness_grid"]["W"] < 0.001 and not c["marks"] and c["near_without_the_sign"] is False and not rec["differences_to_results_json"],
          str(rec["differences_to_results_json"][:3]))

    def tilt(path: Path, amount: float) -> None:  # one validation image carries more of the difference than the others
        r = json.loads(path.read_text())
        r["per_image"][0]["dice"] += amount
        r["per_image"][1]["dice"] -= amount
        r["wider_grid"]["per_image"] = r["per_image"]
        path.write_text(json.dumps(r))

    planted.make(plan, sha, lambda v, k, d, init: 0.0101 if is_null(init) else 0.0, noise=0.0)
    for name in plan["sets"][TEST]["null"]:
        for d in (0, 1, 2):
            tilt(fd_paths.RUNS / f"draws__slow__{TEST}__unet__k5__d{d}__{name}.json", 0.02)
    doc, rec = tabled_and_recounted()
    c = rec["cells"]["slow|5"]
    check("null 0.0101 above U, one validation image carrying 0.020 more and another 0.020 less in one cell: that cell 'the draws differ', marked THIN; no other cell is marked",
          c["harness_grid"]["word"] == DIFFER and c["marks"] == ["THIN"] and min(c["harness_grid"]["range_without_one_image"]) < 0.01
          and all(not rec["cells"][f"{v}|{k}"]["marks"] for v, k in CELLS if (v, k) != ("slow", 5)) and not rec["differences_to_results_json"],
          f"{c['marks']} {rec['differences_to_results_json'][:3]}")

    planted.make(plan, sha, lambda v, k, d, init: 0.0099 if is_null(init) else 0.0, noise=0.0)
    for name in plan["sets"][TEST]["null"]:
        for d in (0, 1, 2):
            tilt(fd_paths.RUNS / f"draws__fast__{TEST}__unet__k20__d{d}__{name}.json", 0.02)
    doc, rec = tabled_and_recounted()
    c = rec["cells"]["fast|20"]
    check("null 0.0099 above U, the same two images tilted in one cell: every cell 'no difference that can be read'; the tilted cell is marked NEAR (with and without the sign), no other",
          all(w == NOTHING for w in words(rec).values()) and c["marks"] == ["NEAR"] and c["near_without_the_sign"] is True
          and all(not rec["cells"][f"{v}|{k}"]["marks"] and not rec["cells"][f"{v}|{k}"]["near_without_the_sign"] for v, k in CELLS if (v, k) != ("fast", 20))
          and not rec["differences_to_results_json"], f"{c['marks']} {rec['differences_to_results_json'][:3]}")

    planted.make(plan, sha, lambda v, k, d, init: 0.03 if is_null(init) else 0.0, leave_out=lambda v, k, d, init: init.endswith("_s2") or (v == "slow" and k == 20 and d == 2 and init == "null_s1"))
    doc, rec = tabled_and_recounted()
    check("block c left out, and one record of s1 at k = 20 and 0.0003: two trainings of each set, 'the draws differ', no Welch test; that one cell has no reading and 'no reading' after 20 labels",
          all(rec["cells"][f"{v}|{k}"]["trainings_each"] == 2 and rec["cells"][f"{v}|{k}"]["harness_grid"]["word"] == DIFFER and rec["cells"][f"{v}|{k}"].get("welch") is None
              for v, k in CELLS if (v, k) != ("slow", 20)) and rec["cells"]["slow|20"]["reading"] is None and rec["after_k"]["20"] == "no reading" and not rec["differences_to_results_json"],
          str(rec["differences_to_results_json"][:3]))

    planted.make(plan, sha, lambda v, k, d, init: 0.03 if is_null(init) else 0.0)
    path = fd_paths.RUNS / f"draws__fast__{TEST}__unet__k1__d0__null_s0.json"
    other = json.loads(path.read_text())
    other["addendum_sha256"] = "0" * 64
    path.write_text(json.dumps(other))
    doc, rec = tabled_and_recounted()
    check("a record made under another addendum is left out by the recount and its cell has no reading",
          rec["left_out"] == [path.name] and rec["cells"]["fast|1"]["reading"] is None and rec["trainings_with_a_record"] == 161 and not rec["differences_to_results_json"],
          str(rec["differences_to_results_json"][:3]))

    for p in fd_paths.RUNS.glob("*.json"):
        p.unlink()
    for p in (fd_paths.RESULTS_JSON, fd_paths.ROOT / "recount.json"):
        p.unlink(missing_ok=True)
    out = {"ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "addendum_sha256": sha, "recount_sha256": fd_plan.sha256_of(HERE / "dr_recount.py"),
           "checks": CHECKS, "holds": sum(c["holds"] for c in CHECKS), "of": len(CHECKS)}
    (fd_paths.REAL_ROOT / "tests_out" / "recount_planted.json").write_text(json.dumps(out, indent=1))
    print(f"{out['ended_utc']} planted cases of the third computation: {out['holds']} of {out['of']} hold")
    return 0 if out["holds"] == out["of"] else 1


if __name__ == "__main__":
    sys.exit(main())
