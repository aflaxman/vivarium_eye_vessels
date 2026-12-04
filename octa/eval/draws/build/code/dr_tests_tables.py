"""Planted tests of the TABLES: made-up records with a known answer, read by dr_tables.py and by dr_check.py. No PyTorch, no real picture.

    python -I -B dr_tests_tables.py        writes the section `tables` of tests_out/results.json

In a root of its own (tests_out/tables: a copy of the real addendum, so the plan is the real one) every record of the
plan is made up: per-image Dice = a level of the image + a little noise + whatever is planted. Then the table maker
and the second computation must give the word that the planted numbers call for. Nothing here is a result.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REAL_ADDENDUM = HERE.parent / "addendum.md"
TEST_ROOT = HERE.parent / "tests_out" / "tables"
os.environ["DRAWS_ROOT"] = str(TEST_ROOT)
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402

import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
import dr_tables  # noqa: E402
from dr_tests import Section  # noqa: E402

TEST = "octa500_3m"
DIFFER, NOTHING = dr_tables.DIFFER, dr_tables.NOTHING


def make(plan: dict, sha: str, effect, noise: float = 0.0005, leave_out=lambda v, k, d, init: False, seed: int = 0) -> None:  # noqa: ANN001
    """Write a made-up record for every job of the plan. effect(variant, k, draw, init) is added to every image of that run."""
    rng = np.random.default_rng(seed)
    for p in fd_paths.RUNS.glob("*.json"):
        p.unlink()
    val = plan["scored_ids"][TEST]
    level = 0.85 + 0.03 * rng.standard_normal(len(val))
    starts = plan["starts"][TEST]
    for init, st in starts.items():
        dice = level + noise * rng.standard_normal(len(val)) + effect("zero", 0, None, init)
        rec = {"name": fd_plan.zero_name(TEST, init), "stage": "zero_shot_draws", "k": 0, "init": init, "init_weights": {"sha256": st["sha256"]}, "threshold": st["zero_threshold"],
               "scored_ids": val, "largest_difference_to_that_record": 0.0, "per_image": [{"sid": s, "dice": float(x)} for s, x in zip(val, dice)], "addendum_sha256": sha,
               "weights_memory_format": "made up", "code_sha256": {"made": "up"}}
        (fd_paths.RUNS / f"{rec['name']}.json").write_text(json.dumps(rec))
    for job in fd_plan.jobs(plan):
        if job["kind"] != "few":
            continue
        v, k, d, init = job["variant"], job["k"], job["draw"], job["init"]
        if leave_out(v, k, d, init):
            continue
        steps, lr = fd_plan.numbers(plan, v, k, init)
        dice = level + 0.01 * d + noise * rng.standard_normal(len(val)) + effect(v, k, d, init)
        rows = [{"sid": s, "dice": float(x)} for s, x in zip(val, dice)]
        rec = {"name": job["name"], "stage": "few_labels_draws", "variant": v, "test_set": TEST, "k": k, "draw": d, "init": init, "steps": steps, "lr": lr, "seed": plan["seed_base"] + d,
               "scored_ids": val, "train_ids": plan["draw_ids"][TEST][str(k)][d], "n_train": k, "init_weights": None if init == "scratch" else {"sha256": starts[init]["sha256"]},
               "fine_tuned_weights_kept": False, "per_image": rows, "wider_grid": {"per_image": rows, "threshold": 0.5}, "crop": plan["window_px"], "batch": plan["batch"], "threshold": 0.5,
               "output_check": {"ceiling": False, "pictures_with_nothing_marked": 0}, "loss_last": 0.1, "loss_first": 1.0, "select_score": 0.9, "threshold_at_end_of_grid": False,
               "code_sha256": {"made": "up"}, "wall_s": 1.0, "summary": {"dice": {"mean": float(np.mean(dice))}}, "addendum_sha256": sha}
        (fd_paths.RUNS / f"{rec['name']}.json").write_text(json.dumps(rec))


def both(first_runs_missing_ok: bool = True) -> tuple[dict, list[str]]:
    """The table maker's document on the planted records, and the lines in which the second computation differs from it."""
    made_again = dr_tables.made_again
    dr_tables.made_again = lambda runs: []  # the made-up records are no cells of the first test
    try:
        doc = dr_tables.build()
    finally:
        dr_tables.made_again = made_again
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    out = subprocess.run([sys.executable, "-I", "-B", str(HERE / "dr_check.py"), "--no-first-test"], capture_output=True, text=True, env=dict(os.environ))
    check = json.loads((TEST_ROOT / "check.json").read_text())
    return doc, check["differences_to_results_json"] + ([] if out.returncode in (0, 1) else [f"dr_check.py failed: {out.stderr[-300:]}"])


def main() -> int:
    assert not fd_paths.STRICT and fd_paths.ROOT == TEST_ROOT.resolve()
    fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(REAL_ADDENDUM, fd_paths.ADDENDUM)
    plan, sha = fd_plan.load()
    s = Section("tables")
    is_null = lambda init: init.startswith("null")  # noqa: E731
    cells = [(v, k) for v in ("fast", "slow") for k in (1, 5, 20)]

    make(plan, sha, lambda v, k, d, init: 0.0)
    doc, bad = both()
    s.check("no effect planted: every k and rate reads 'no difference that can be read', and so after every k; every start against scratch reads nothing",
            all(doc["cells"][f"{v}|{k}"]["reading"]["word"] == NOTHING for v, k in cells) and all("no difference that can be read after" in doc["after_k"][str(k)]["word"] for k in (1, 5, 20))
            and all(x["reading"] == "nothing" for v, k in cells for x in doc["cells"][f"{v}|{k}"]["against_scratch"].values()))
    s.check("  the second computation gives the same numbers and words", not bad, str(bad[:3]))
    s.check("  all 162 made-up trainings and 8 readings are used; three trainings of each set count", doc["trainings_with_a_record"] == 162 and doc["readings_with_no_label"] == 8
            and all(doc["cells"][f"{v}|{k}"]["reading"]["trainings_each"] == 3 for v, k in cells))

    make(plan, sha, lambda v, k, d, init: 0.03 if is_null(init) else 0.0)
    doc, bad = both()
    r = doc["cells"]["slow|5"]["reading"]
    s.check("null planted 0.030 above U everywhere: every k and rate reads 'the draws differ', after every k 'the draws differ after k labels', no mark",
            all(doc["cells"][f"{v}|{k}"]["reading"]["word"] == DIFFER and not doc["cells"][f"{v}|{k}"]["reading"]["marks"] for v, k in cells)
            and all(doc["after_k"][str(k)]["word"].startswith("the draws differ after") for k in (1, 5, 20)))
    s.check("  D is the planted 0.030 to within the noise, in every draw, and so without any one validation image", abs(r["mean"] - 0.03) < 0.001 and all(abs(x - 0.03) < 0.002 for x in r["per_draw"])
            and all(abs(x - 0.03) < 0.001 for x in r["range_without_one_image"]), f"{r['mean']}")
    s.check("  with no label: D_0 is the planted 0.030; no word", abs(doc["zero_label"]["null_minus_U"]["mean"] - 0.03) < 0.001 and "word" not in doc["zero_label"]["null_minus_U"])
    s.check("  the earlier set is described 0.030 below null and level with U; U reads nothing against scratch, null reads up: the reading against scratch hangs on the draw",
            abs(doc["cells"]["slow|5"]["earlier"]["minus_null"]["mean"] + 0.03) < 0.001 and abs(doc["cells"]["slow|5"]["earlier"]["minus_U"]["mean"]) < 0.001
            and doc["cells"]["slow|5"]["set_against_scratch"]["U"]["reading"] == "nothing" and doc["cells"]["slow|5"]["set_against_scratch"]["null"]["reading"] == "up"
            and doc["cells"]["slow|5"]["reading_against_scratch_hangs_on_the_draw"] is True)
    s.check("  the rough count of draws for a difference of 0.010 is 4 x 0.03^2 / 0.01^2 = 36, give or take the noise", 33 <= doc["cells"]["slow|5"]["rough_count_of_draws_for_the_floor"] <= 39)
    s.check("  the second computation gives the same numbers and words", not bad, str(bad[:3]))

    make(plan, sha, lambda v, k, d, init: -0.03 if is_null(init) and v == "fast" else 0.0)
    doc, bad = both()
    s.check("null planted 0.030 BELOW U at 0.002 only: 'the draws differ' at 0.002, 'no difference that can be read' at 0.0003, and after every k 'it depends on the rate'",
            all(doc["cells"][f"fast|{k}"]["reading"]["word"] == DIFFER and doc["cells"][f"fast|{k}"]["reading"]["mean"] < 0 and doc["cells"][f"slow|{k}"]["reading"]["word"] == NOTHING
                and doc["after_k"][str(k)]["word"] == "it depends on the rate" for k in (1, 5, 20)))
    s.check("  the second computation gives the same numbers and words", not bad, str(bad[:3]))

    make(plan, sha, lambda v, k, d, init: (0.03 if v == "fast" else -0.03) if is_null(init) else 0.0)
    doc, bad = both()
    s.check("null planted above U at one rate and below at the other: both rates read 'the draws differ', and after k 'it depends on the rate' (the signs differ)",
            all(doc["cells"][f"{v}|{k}"]["reading"]["word"] == DIFFER for v, k in cells) and all(doc["after_k"][str(k)]["word"] == "it depends on the rate" for k in (1, 5, 20)) and not bad, str(bad[:3]))

    make(plan, sha, lambda v, k, d, init: (-0.03 if d == 2 else 0.03) if is_null(init) else 0.0)
    doc, bad = both()
    s.check("null planted above U in two draws of the labelled images and below in the third: 'no difference that can be read' (the draws do not agree in sign)",
            all(doc["cells"][f"{v}|{k}"]["reading"]["word"] == NOTHING and "sign" in doc["cells"][f"{v}|{k}"]["reading"]["why"] for v, k in cells) and not bad, str(bad[:3]))

    make(plan, sha, lambda v, k, d, init: (0.015 if is_null(init) else 0.0) + (0.03 if init == "U_s0" else 0.0))
    doc, bad = both()
    r = doc["cells"]["fast|1"]["reading"]
    s.check("null planted 0.015 above the level, one training of U (s0) 0.030 above its sisters: 'no difference that can be read' (not larger than W = 0.030, which is U_s0 against a sister)",
            all(doc["cells"][f"{v}|{k}"]["reading"]["word"] == NOTHING for v, k in cells) and abs(r["W"] - 0.03) < 0.001 and r["W_pair"].startswith("U_s0 minus") and "largest difference" in r["why"] and not bad, str(bad[:3]))

    make(plan, sha, lambda v, k, d, init: 0.006 if is_null(init) else 0.0, noise=0.0001)
    doc, bad = both()
    r = doc["cells"]["slow|20"]["reading"]
    s.check("null planted 0.006 above U with very little noise: 'no difference that can be read' (one sign, above W, UNDER THE FLOOR of 0.010), and no mark NEAR",
            all(doc["cells"][f"{v}|{k}"]["reading"]["word"] == NOTHING for v, k in cells) and "floor" in r["why"] and r["W"] < 0.001 and not r["marks"] and not bad, str(bad[:3]))

    make(plan, sha, lambda v, k, d, init: 0.0101 if is_null(init) else 0.0, noise=0.0)

    def tilt(path: Path, amount: float) -> None:  # one validation image carries more of the difference than the others
        rec = json.loads(path.read_text())
        rec["per_image"][0]["dice"] += amount
        rec["per_image"][1]["dice"] -= amount
        rec["wider_grid"]["per_image"] = rec["per_image"]
        rec["summary"]["dice"]["mean"] = float(np.mean([x["dice"] for x in rec["per_image"]]))
        path.write_text(json.dumps(rec))

    for name in plan["sets"][TEST]["null"]:
        for d in (0, 1, 2):
            tilt(fd_paths.RUNS / f"{fd_plan.record_name({'variant': 'slow', 'test': TEST, 'k': 5, 'draw': d, 'init': name})}.json", 0.02)
    doc, bad = both()
    r = doc["cells"]["slow|5"]["reading"]
    s.check("null planted 0.0101 above U, with one validation image carrying 0.020 more and another 0.020 less in one cell: that cell reads 'the draws differ' and is marked THIN "
            "(without the first of the two images D is under the floor); the other cells are not marked", r["word"] == DIFFER and r["marks"] == ["THIN"] and min(r["range_without_one_image"]) < 0.01
            and all(not doc["cells"][f"{v}|{k}"]["reading"]["marks"] for v, k in cells if (v, k) != ("slow", 5)) and not bad, f"{r['marks']} {r['range_without_one_image']} {bad[:3]}")

    make(plan, sha, lambda v, k, d, init: 0.0099 if is_null(init) else 0.0, noise=0.0)
    for name in plan["sets"][TEST]["null"]:
        for d in (0, 1, 2):
            tilt(fd_paths.RUNS / f"{fd_plan.record_name({'variant': 'fast', 'test': TEST, 'k': 20, 'draw': d, 'init': name})}.json", 0.02)
    doc, bad = both()
    r = doc["cells"]["fast|20"]["reading"]
    s.check("null planted 0.0099 above U, with the same two images tilted in one cell: every cell reads 'no difference that can be read' (under the floor); the tilted cell is marked NEAR "
            "(without the second of the two images D is at the floor), the others are not", all(doc["cells"][f"{v}|{k}"]["reading"]["word"] == NOTHING for v, k in cells) and r["marks"] == ["NEAR"]
            and max(r["range_without_one_image"]) >= 0.01 and all(not doc["cells"][f"{v}|{k}"]["reading"]["marks"] for v, k in cells if (v, k) != ("fast", 20)) and not bad, f"{r['marks']} {r['range_without_one_image']} {bad[:3]}")

    make(plan, sha, lambda v, k, d, init: 0.03 if is_null(init) else 0.0, leave_out=lambda v, k, d, init: init.endswith("_s2") or (v == "slow" and k == 20 and d == 2 and init == "null_s1"))
    doc, bad = both()
    s.check("block c left out (no third trainings): the reading is made with two trainings of each set and reads 'the draws differ'; no Welch test is given",
            all(doc["cells"][f"{v}|{k}"]["reading"]["trainings_each"] == 2 and doc["cells"][f"{v}|{k}"]["reading"]["word"] == DIFFER and doc["cells"][f"{v}|{k}"]["welch"] is None
                for v, k in cells if (v, k) != ("slow", 20)))
    s.check("  one record of s1 left out at k = 20, 0.0003: that cell has NO reading, and after 20 labels 'no reading'", doc["cells"]["slow|20"]["reading"] is None and doc["after_k"]["20"]["word"] == "no reading")
    s.check("  the second computation gives the same numbers and words", not bad, str(bad[:3]))

    make(plan, sha, lambda v, k, d, init: 0.03 if is_null(init) else 0.0)
    other = json.loads((fd_paths.RUNS / f"{fd_plan.record_name({'variant': 'fast', 'test': TEST, 'k': 1, 'draw': 0, 'init': 'null_s0'})}.json").read_text())
    other["addendum_sha256"] = "0" * 64
    (fd_paths.RUNS / f"{other['name']}.json").write_text(json.dumps(other))
    wrong = json.loads((fd_paths.RUNS / f"{fd_plan.record_name({'variant': 'fast', 'test': TEST, 'k': 5, 'draw': 1, 'init': 'U_s1'})}.json").read_text())
    wrong["lr"] = 0.0003
    (fd_paths.RUNS / f"{wrong['name']}.json").write_text(json.dumps(wrong))
    made_again = dr_tables.made_again
    dr_tables.made_again = lambda runs: []
    try:
        doc = dr_tables.build()
    finally:
        dr_tables.made_again = made_again
    s.check("a record made under another addendum and a record whose rate is not its cell's are named and NOT USED; their cells have no reading",
            len(doc["problems"]) == 2 and doc["trainings_with_a_record"] == 160 and doc["cells"]["fast|1"]["reading"] is None and doc["cells"]["fast|5"]["reading"] is None, str(doc["problems"]))
    w = dr_tables.welch([0.90, 0.91, 0.92], [0.80, 0.81, 0.82])
    s.check("the Welch test of 0.90, 0.91, 0.92 against 0.80, 0.81, 0.82: t = 12.2474, 4 degrees of freedom, p = 0.00025522 (the numbers of scipy.stats.ttest_ind with unequal variances)",
            abs(w["t"] - 12.2474487) < 1e-6 and abs(w["df"] - 4.0) < 1e-9 and abs(w["p_two_sided"] - 0.00025521675) < 1e-9, str(w))
    w2 = dr_tables.welch([1.0, 2.0, 3.0], [2.0, 3.0, 4.5])
    s.check("the Welch test of 1, 2, 3 against 2, 3, 4.5: t = -1.2572, 3.8059 degrees of freedom, p = 0.28029 (the numbers of scipy.stats.ttest_ind with unequal variances)",
            abs(w2["t"] + 1.2572371) < 1e-6 and abs(w2["df"] - 3.8059406) < 1e-6 and abs(w2["p_two_sided"] - 0.2802869) < 1e-6, str(w2))
    for p in fd_paths.RUNS.glob("*.json"):
        p.unlink()
    for p in (fd_paths.RESULTS_JSON, TEST_ROOT / "check.json"):
        p.unlink(missing_ok=True)
    return 0 if s.save() else 1


if __name__ == "__main__":
    sys.exit(main())
