"""Tests of the reading of experiment 3D-1: every word of every row, every guard and
every edge, from numbers that are planted here. No record of the queue is read."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import read  # noqa: E402

F = Fraction
NAN = float("nan")
ARMS_3D = ("R", "H", "X", "Z", "N")
# Planted so that every row passes: each list is the score of seeds 0, 1 and 2.
BASE: dict[str, dict[str, list[float]]] = {
    "R": {
        "L.all": [0.70, 0.71, 0.72],
        "L.capillary": [0.60, 0.61, 0.62],
        "U.all": [0.50, 0.51, 0.52],
        "U.capillary": [0.40, 0.41, 0.42],
        "K2": [0.80, 0.81, 0.82],
        "K2.without_largest": [0.70, 0.71, 0.72],
        "P.lumen": [0.90, 0.91, 0.92],
        "P.large": [0.60, 0.61, 0.62],
        "P.capillary": [0.80, 0.81, 0.82],
        "e.L": [0.05, 0.05, 0.05],
        "e.U": [0.03, 0.03, 0.03],
        "area_under_precision_recall.once": [0.70, 0.71, 0.72],
    },
    "H": {"L.all": [0.71, 0.72, 0.73], "U.all": [0.51, 0.52, 0.53]},
    "X": {
        "L.all": [0.60, 0.61, 0.62],
        "U.all": [0.495, 0.505, 0.515],
        "e.L": [0.10, 0.10, 0.10],
        "e.U": [0.08, 0.08, 0.08],
    },
    "Z": {
        "L.all": [0.50, 0.51, 0.52],
        "U.all": [0.49, 0.50, 0.51],
        "e.L": [0.30, 0.31, 0.32],
        "e.U": [0.20, 0.21, 0.22],
    },
    "N": {
        "L.all": [0.65, 0.66, 0.67],
        "U.all": [0.49, 0.50, 0.51],
        "K2": [0.70, 0.71, 0.72],
        "K2.without_largest": [0.60, 0.61, 0.62],
        "area_under_precision_recall.once": [0.60, 0.61, 0.62],
    },
    "2D-V": {
        "K2": [0.75, 0.76, 0.77],
        "K2.without_largest": [0.65, 0.66, 0.67],
        "P.lumen": [0.895, 0.905, 0.915],
        "P.large": [0.55, 0.56, 0.57],
        "P.capillary": [0.795, 0.805, 0.815],
    },
    "2D-P": {
        "K2": [0.77, 0.78, 0.79],
        "K2.without_largest": [0.67, 0.68, 0.69],
        "P.lumen": [0.89, 0.90, 0.91],
        "P.large": [0.57, 0.58, 0.59],
        "P.capillary": [0.79, 0.80, 0.81],
    },
}
BEST = {"L.all": "rule7", "L.capillary": "rule6", "U.all": "rule7", "U.capillary": "rule3"}
RULES = {"L.all": 0.5, "L.capillary": 0.4, "U.all": 0.3, "U.capillary": 0.2}


def rows(score: str, value: float, capillary: float | None = None) -> dict[str, float]:
    found = {}
    capillary = value - 0.1 if capillary is None else capillary
    for row, number in (("all", value), ("wide", value + 0.05), ("capillary", capillary)):
        found[f"{score}.{row}"] = round(number, 6) if number == number else number
        found[f"{score}.{row}.recall"] = (
            round(number + 0.03, 6) if number == number else number
        )
    return found


def main_of(arm: str, given: dict[str, float]) -> dict[str, float]:
    """The scores of one run under their names, from the planted ones."""
    found: dict[str, float] = {}
    if arm in ARMS_3D:
        found.update(rows("L", given["L.all"], given.get("L.capillary")))
        found.update(rows("U", given["U.all"], given.get("U.capillary")))
        found["e.L"], found["e.U"] = given.get("e.L", 0.01), given.get("e.U", 0.01)
        found["area_under_precision_recall.once"] = given.get(
            "area_under_precision_recall.once", 0.5
        )
    found["K2"] = given.get("K2", 0.5)
    found["K2.without_largest"] = given.get("K2.without_largest", 0.4)
    found.update({"runs.artery": 17.0, "runs.vein": 15.0})
    found.update({"largest_run_share.artery": 0.31, "largest_run_share.vein": 0.27})
    for label, floor in (("lumen", 0.83), ("large", 0.16), ("capillary", 0.72)):
        found[f"P.{label}"] = given.get(f"P.{label}", 0.3)
        found[f"P.{label}.every_pixel_marked"] = floor
    for name, value in given.items():
        if name in found:
            found[name] = value
    return found


def part_of(arm: str, main: dict[str, float], own_family: bool) -> dict[str, Any]:
    per_volume = {}
    if arm == "2D-P":
        per_volume = {
            f"picture_field{eye}_q{q}.npz": dict(main)
            for eye in (6007, 6008)
            for q in range(6)
        }
    own = {}
    if own_family and arm not in ("H", "2D-P"):
        own = {k: (round(v - 0.03, 6) if k[0] in "LUKPe" else v) for k, v in main.items()}
    return {"main": main, "per_eye": {}, "own_family": own, "per_volume": per_volume}


def merged(*tables: dict[str, dict[str, list[float]]] | None) -> dict[str, dict[str, list]]:
    found: dict[str, dict[str, list]] = {}
    for table in tables:
        for arm, lists in (table or {}).items():
            found.setdefault(arm, {}).update(lists)
    return found


def plant(
    folder: Path,
    scores: dict | None = None,
    rules: dict | None = None,
    eye6006: dict | None = None,
    words: dict | None = None,
    words_4000: dict | None = None,
    scores_4000: dict | None = None,
    step_11: dict | None = None,
    step_11_steps: int = 2000,
    step_11_ended: bool = True,
    cut: Any = 0,
    best: dict | None = None,
    step_11_4000: dict | None = None,
    without: tuple[str, ...] = (),
) -> Path:
    """A made-up runs directory with planted numbers, in the layout that a reading reads.
    ``step_11`` plants seeds 3 and 4 with ``step_11_steps`` steps and ``step_11_4000``
    with 4,000 steps; the runs named in ``without`` are left out of the scores."""
    folder.mkdir(parents=True, exist_ok=True)
    table = merged(BASE, scores)
    runs: dict[str, Any] = {}
    cut_now = cut if isinstance(cut, int) and not isinstance(cut, bool) else 0

    def run(arm: str, seed: int, lists: dict[str, list], index: int, name: str) -> None:
        given = {score: values[index] for score, values in lists.items()}
        sets = {"own": part_of(arm, main_of(arm, given), cut_now < 1)}
        if arm == "N":
            other = dict(given)
            other.update({s: v[index] for s, v in (eye6006 or {}).items()})
            sets["eye6006"] = part_of(arm, main_of(arm, other), cut_now < 1)
        runs[name] = sets

    for arm, lists in table.items():
        if (arm == "2D-P" and cut_now >= 2) or (arm == "X" and cut_now >= 3):
            continue
        for seed in (0, 1, 2):
            if seed and ((arm == "Z" and cut_now >= 5) or (arm == "N" and cut_now >= 6)):
                continue
            run(arm, seed, lists, seed, f"{arm}_s{seed}")
    for arm, lists in (scores_4000 or {}).items():
        for seed in (0, 1, 2):
            run(
                arm,
                seed,
                merged({arm: table[arm]}, {arm: lists})[arm],
                seed,
                f"{arm}_s{seed}_4000",
            )
    rule_main = {}
    numbers = dict(RULES, **(rules or {}))
    for number, rule in (best or BEST).items():
        score = number.split(".")[0]
        value = numbers[number]
        entry = rows(score, value)
        if number.endswith("capillary"):
            entry = rows(score, round(value + 0.1, 6), value)
        rule_main[f"{rule}_{number}"] = entry
    for name in without:
        runs.pop(name, None)
    held = {"runs": runs, "rules": {"main": rule_main, "per_volume": {}}}
    (folder / "scores.json").write_text(json.dumps(held, indent=1))
    (folder / "rules").mkdir(exist_ok=True)
    (folder / "rules" / "rules.json").write_text(json.dumps({"best_rule": best or BEST}))
    at_2000: dict[str, Any] = {arm: {"word": "trained out"} for arm in list(BASE) + ["R0"]}
    for arm, word in (words or {}).items():
        at_2000[arm] = {"word": word}
        if word is None:
            del at_2000[arm]
    trained: dict[str, Any] = {"at_2000": at_2000, "line": 0.95}
    if words_4000 is not None:
        trained["at_4000"] = {arm: {"word": word} for arm, word in words_4000.items()}
    (folder / "trained_out.json").write_text(json.dumps(trained, indent=1))
    if cut is not None:
        (folder / "test_eyes_begun.json").write_text(json.dumps({"cut": cut}))
    if step_11 is not None or step_11_4000 is not None:
        later: dict[str, Any] = {}
        for planted, steps in ((step_11, step_11_steps), (step_11_4000, 4000)):
            for arm, lists in (planted or {}).items():
                for seed in (3, 4):
                    given = {score: values[seed - 3] for score, values in lists.items()}
                    name = f"{arm}_s{seed}" + ("" if steps == 2000 else f"_{steps}")
                    later[name] = {"own": part_of(arm, main_of(arm, given), True)}
                    if arm == "N":
                        later[name]["eye6006"] = part_of(arm, main_of(arm, given), True)
        for name in without:
            later.pop(name, None)
        (folder / "scores_step_11.json").write_text(json.dumps({"runs": later, "rules": {}}))
        if step_11_ended:
            (folder / "STEP_11_ENDED").write_text("made up\n")
    (folder / "QUEUE_ENDED").write_text("made up\n")
    return folder


CALLS: list[tuple[float, float, int]] = []


def quick(spread: float, margin: float, n: int) -> float:
    """In the place of the frozen helper where a test does not ask for its number."""
    CALLS.append((spread, margin, n))
    return 0.25


def given(folder: Path, **planted: Any) -> dict[str, Any]:
    return read.reading(plant(folder, **planted), read.Power(quick))


def words(found: dict[str, Any]) -> dict[str, str]:
    return {row: entry["word"] for row, entry in found.items()}


ABOUT_U = "U.what_it_is_made_of_and_the_share_of_each_band"
ALL_PASS = {
    "S1": "pass",
    "S2": "pass",
    "S2x": "no pass and no fail",
    "S3": "pass",
    "S4": "pass",
    "S4-K": "wiring: pass; depth: pass",
    "S5": "pass",
}


def one(value: float) -> list[float]:
    return [value, value, value]


# ---- the three words -------------------------------------------------------------------


def stats(d: list[str]) -> tuple[list[Fraction], Fraction, Fraction]:
    numbers = [F(x) for x in d]
    mean = sum(numbers, F(0)) / len(numbers)
    variance = sum(((x - mean) ** 2 for x in numbers), F(0)) / (len(numbers) - 1)
    return numbers, mean, variance


def test_counts_asks_for_every_d_above_0_the_mean_above_m_and_above_twice_the_sd() -> None:
    m = F("0.05")
    assert read.counts_at(*stats(["0.06", "0.07", "0.08"]), m)
    # a d_i of exactly 0 is not above 0
    assert not read.counts_at(*stats(["0", "0.2", "0.4"]), F(0))
    assert not read.counts_at(*stats(["-0.001", "0.3", "0.3"]), m)
    # the mean exactly at the margin is not above it
    assert not read.counts_at(*stats(["0.04", "0.05", "0.06"]), m)
    assert read.counts_at(*stats(["0.041", "0.05", "0.06"]), m)
    # the mean exactly twice the standard deviation is not above it: 0.02, 0.04, 0.06
    d, mean, variance = stats(["0.02", "0.04", "0.06"])
    assert mean == F("0.04") and variance == F("0.0004")
    assert not read.counts_at(d, mean, variance, F("0.02"))
    assert read.counts_at(*stats(["0.021", "0.04", "0.06"]), F("0.02"))
    # at +0 the mean only has to be above twice the standard deviation
    assert read.counts_at(*stats(["0.001", "0.001", "0.001"]), F(0))
    assert not read.counts_at(*stats(["0.20", "0.001", "0.21"]), F(0))


def test_counts_at_minus_m_is_the_same_with_the_signs_turned() -> None:
    m = F("0.02")
    assert read.counts_below(*stats(["-0.03", "-0.04", "-0.05"]), m)
    assert not read.counts_below(*stats(["-0.01", "-0.02", "-0.03"]), m)
    assert not read.counts_below(*stats(["0", "-0.04", "-0.08"]), m)
    assert not read.counts_below(*stats(["0.03", "0.04", "0.05"]), m)
    assert not read.counts_at(*stats(["-0.03", "-0.04", "-0.05"]), m)


def test_stays_takes_its_bound_in() -> None:
    b = F("0.02")
    assert read.stays_at_or_below(*stats(["0.02", "0.02", "0.02"]), b)
    assert read.stays_at_or_below(*stats(["-0.5", "-0.4", "-0.6"]), b)
    assert not read.stays_at_or_below(*stats(["0.021", "0.0", "0.0"]), b)
    # mean 0.01, sd 0.005: the mean plus twice the sd is exactly the bound
    assert read.stays_at_or_below(*stats(["0.005", "0.01", "0.015"]), b)
    # every d_i at or below b, the mean plus twice the sd above it
    assert not read.stays_at_or_below(*stats(["0.02", "0.0", "0.02"]), b)


def test_within_leaves_its_ends_out_and_adds_the_sd_to_the_size_of_the_mean() -> None:
    b = F("0.02")
    assert read.within_of_nought(*stats(["0.005", "0.01", "0.015"]), b)
    assert read.within_of_nought(*stats(["-0.005", "-0.01", "-0.015"]), b)
    # a d_i exactly at an end: not within, and within by the other reading
    at_an_end = stats(["0.02", "0.02", "0.02"])
    assert not read.within_of_nought(*at_an_end, b)
    assert read.within_of_nought(*at_an_end, b, with_the_ends=True)
    assert not read.within_of_nought(*stats(["-0.02", "-0.02", "-0.02"]), b)
    # mean -0.011, sd 0.007: 0.011 + 0.014 is above b, the size of -0.011 + 0.014 is not
    below = stats(["-0.018", "-0.004", "-0.011"])
    assert not read.within_of_nought(*below, b)
    assert read.within_of_nought(*below, b, size_of_the_sum=True)
    assert not read.within_of_nought(*below, F("0.002"), size_of_the_sum=True)
    assert not read.within_of_nought(*stats(["0.019", "-0.019", "0.0"]), b)


def test_the_tests_are_decided_on_the_decimal_numbers_of_the_record(tmp_path: Path) -> None:
    # 0.63 - 0.61 is a hair above 0.02 in binary floating point, and exactly 0.02 here
    assert 0.63 - 0.61 > 0.02 and read.exact(0.63) - read.exact(0.61) == F("0.02")
    found = given(tmp_path, scores={"N": {"L.all": [0.68, 0.69, 0.70], "U.all": one(0.6)}})
    of_l = found["S4"]["comparisons"]["R-N.L.all"]
    assert of_l["d"] == [0.02, 0.02, 0.02] and of_l["mean"] == 0.02 and of_l["sd"] == 0.0
    assert of_l["counts_at_plus_margin"] is False and of_l["stays_at_or_below_bound"] is True
    assert of_l["within_bound_of_0"] is False


# ---- the table, row by row -------------------------------------------------------------


def test_every_row_passes_on_the_numbers_planted_for_it(tmp_path: Path) -> None:
    found = given(tmp_path)
    assert words(found) == ALL_PASS
    assert list(found) == list(read.ROWS)
    for entry in found.values():
        assert entry["word"] == entry["word_on_three_seeds"]
        assert entry["word_on_five_seeds"] is None and entry["two_readings"] == []
        assert entry["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
        assert entry["cut"] == 0 and entry["read_at_steps"] == 2000
        assert entry["comparisons_on_five_seeds"] is None
        assert entry["comparisons_at_2000_steps"] is None


def test_s1_passes_only_where_all_four_count(tmp_path: Path) -> None:
    for number in read.S1_NUMBERS:
        # R less the rule is 0.04 to 0.06 in this one number: it does not count at +0.05
        low = BASE["R"][number][0] - 0.04
        found = given(tmp_path / number, rules={number: round(low, 6)})
        assert found["S1"]["word"] == "not decided", number
        assert (
            found["S1"]["comparisons"][f"R-rule.{number}"]["counts_at_plus_margin"] is False
        )
        assert "S1.not_decided.has_not_failed" in found["S1"]["sentences"]


def test_s1_fails_where_r_stays_and_h_counts_in_l_or_in_u(tmp_path: Path) -> None:
    high = {"H": {"L.all": [0.80, 0.81, 0.82], "U.all": [0.60, 0.61, 0.62]}}
    in_l = given(tmp_path / "l", rules={"L.all": 0.72}, scores=high)["S1"]
    assert in_l["word"] == "fail" and in_l["extra"]["fails_in"] == ["L"]
    assert "S1.fail.no_more_than_a_rule_can_read_in_L" in in_l["sentences"]
    assert "S1.fail.no_more_than_a_rule_can_read_in_U" not in in_l["sentences"]
    in_u = given(tmp_path / "u", rules={"U.all": 0.52}, scores=high)["S1"]
    assert in_u["word"] == "fail" and in_u["extra"]["fails_in"] == ["U"]
    # R stays and H does not count: nothing to learn, and no fail
    none = given(tmp_path / "none", rules={"L.all": 0.72})["S1"]
    assert none["word"] == "not decided" and none["extra"]["fails_in"] == []
    assert none["extra"]["nothing_to_learn_in"] == ["L"]
    assert "S1.the_held_family_leaves_nothing_to_learn_in_L" in none["sentences"]
    # the capillary row does not fail S1: the fail reads the row "all"
    cap = given(tmp_path / "cap", rules={"L.capillary": 0.60}, scores=high)["S1"]
    assert cap["word"] == "not decided" and cap["extra"]["fails_in"] == []


def test_s1_reads_the_best_rule_of_the_search_not_the_best_on_the_test_eyes(
    tmp_path: Path,
) -> None:
    folder = plant(tmp_path)
    held = json.loads((folder / "scores.json").read_text())
    held["rules"]["main"]["rule1_L.all"] = rows("L", 0.99)
    (folder / "scores.json").write_text(json.dumps(held))
    found = read.reading(folder, read.Power(quick))["S1"]
    assert found["word"] == "pass"
    assert found["comparisons"]["R-rule.L.all"]["second"] == "rule7_L.all"
    assert found["extra"]["best_rule"] == BEST


def test_s2_pass_fail_and_not_decided(tmp_path: Path) -> None:
    fail = given(tmp_path / "fail", scores={"H": {"L.all": [0.78, 0.79, 0.80]}})["S2"]
    assert fail["word"] == "fail" and fail["extra"]["word_of_the_score"]["L"] == "counts"
    assert "S2.fail.no_volume_with_one_fixed_physics" in fail["sentences"]
    # H less R is 0.03, 0.05, 0.07: it neither counts nor stays
    open_ = given(tmp_path / "open", scores={"H": {"L.all": [0.73, 0.76, 0.79]}})["S2"]
    assert open_["word"] == "not decided"
    assert open_["extra"]["word_of_the_score"] == {"L": "not decided", "U": "stays"}
    # H less R exactly 0.05 three times stays at or below 0.05
    edge = given(tmp_path / "edge", scores={"H": {"L.all": [0.75, 0.76, 0.77]}})["S2"]
    assert edge["word"] == "pass"
    assert edge["comparisons"]["H-R.L.all"]["stays_at_or_below_bound"] is True


def test_s2_does_not_pass_where_h_is_no_ceiling_and_gives_both_readings(
    tmp_path: Path,
) -> None:
    # H stays beside R in both scores and does not beat the rule in U
    no = given(tmp_path / "a", rules={"U.all": 0.50})["S2"]
    assert no["word"] == "not decided" and no["two_readings"] == []
    assert no["extra"]["word_of_the_score"] == {
        "L": "stays",
        "U": "not read: H is no ceiling",
    }
    assert "S2.not_read_H_is_no_ceiling_in_U" in no["sentences"]
    # H counts above R in L, where H is no ceiling: fail by the other reading only
    planted = {"H": {"L.all": [0.78, 0.79, 0.80]}}
    two = given(tmp_path / "b", rules={"L.all": 0.76}, scores=planted)["S2"]
    assert two["word"] == "not decided"
    assert two["two_readings"] == [{"place": "S2_fail_without_ceiling", "word": "fail"}]


def test_s2x_has_no_pass_and_no_fail(tmp_path: Path) -> None:
    base = given(tmp_path / "a")["S2x"]
    assert base["word"] == "no pass and no fail" and base["extra"]["counts_in"] == ["L"]
    assert base["sentences"] == [
        "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43",
        ABOUT_U,
    ]
    near = {"X": {"L.all": [0.695, 0.70, 0.715], "U.all": [0.495, 0.50, 0.515]}}
    both = given(tmp_path / "b", scores=near)["S2x"]
    assert both["word"] == "no pass and no fail"
    assert both["extra"] == {"counts_in": [], "within_in": ["L", "U"], "x_was_cut": False}
    assert both["sentences"] == ["S2x.drawing_the_physics_at_random_bought_nothing", ABOUT_U]
    assert both["seeds_3_and_4"]["called"] is False and both["two_readings"] == []


def test_s3_passes_in_one_score_with_both_differences_and_says_shortcut_by_e(
    tmp_path: Path,
) -> None:
    base = given(tmp_path / "a")["S3"]
    assert base["word"] == "pass" and base["extra"]["pass_earned_in"] == ["L"]
    assert base["extra"]["shortcut"] is True and "S3.shortcut" in base["sentences"]
    assert "S3.shortcut.for_U_the_second_part_lies_outside_the_mask" not in base["sentences"]
    # R less Z counts in L and X less Z in U only: no pass, both are not in one score
    apart = {"X": {"L.all": [0.50, 0.52, 0.51], "U.all": [0.60, 0.61, 0.62]}}
    split = given(tmp_path / "b", scores=apart)["S3"]
    assert split["word"] == "not decided" and split["extra"]["z_loss_not_told"] is True
    assert (
        "S3.not_decided.loss_of_Z_cannot_be_told_from_one_fixed_physics" in split["sentences"]
    )
    assert split["extra"]["shortcut"] is None and split["extra"]["pass_earned_in"] == []


def test_the_word_shortcut_needs_e_on_the_l_marks_and_on_the_u_marks_where_earned_there(
    tmp_path: Path,
) -> None:
    # e of Z is not above e of X in one seed, on the L marks: a pass without the word
    no_l = given(tmp_path / "a", scores={"X": {"e.L": [0.10, 0.31, 0.10]}})["S3"]
    assert no_l["word"] == "pass" and no_l["extra"]["shortcut"] is False
    assert "S3.shortcut" not in no_l["sentences"]
    # the same on the U marks does not matter while the pass is earned in L alone
    only_l = given(tmp_path / "b", scores={"R": {"e.U": [0.03, 0.30, 0.03]}})["S3"]
    assert only_l["extra"]["pass_earned_in"] == ["L"] and only_l["extra"]["shortcut"] is True
    # the pass is earned in U too: now e has to hold on the U marks as well
    in_u = {"Z": {"U.all": [0.40, 0.41, 0.42]}, "X": {"U.all": [0.50, 0.51, 0.52]}}
    both = given(tmp_path / "c", scores=in_u)["S3"]
    assert both["extra"]["pass_earned_in"] == ["L", "U"] and both["extra"]["shortcut"] is True
    assert "S3.shortcut.for_U_the_second_part_lies_outside_the_mask" in both["sentences"]
    fails = given(tmp_path / "d", scores=merged(in_u, {"R": {"e.U": [0.03, 0.30, 0.03]}}))[
        "S3"
    ]
    assert fails["word"] == "pass" and fails["extra"]["shortcut"] is False
    # earned in U alone: the L marks are asked in every case
    u_alone = merged(
        in_u, {"Z": {"L.all": [0.69, 0.70, 0.72]}, "X": {"e.L": [0.5, 0.5, 0.5]}}
    )
    alone = given(tmp_path / "e", scores=u_alone)["S3"]
    assert alone["extra"]["pass_earned_in"] == ["U"] and alone["extra"]["shortcut"] is False
    # the rate e is tested at +0: it calls no seeds, and its bound is none
    e = no_l["comparisons"]["Z-X.e.L"]
    assert e["margin"] == 0 and e["bound"] is None and e["stays_at_or_below_bound"] is None
    assert no_l["seeds_3_and_4"]["called"] is False


def test_s3_fails_where_r_less_z_stays_in_l_and_in_u_and_x_is_not_read(
    tmp_path: Path,
) -> None:
    near = {"Z": {"L.all": [0.69, 0.70, 0.71], "U.all": [0.49, 0.50, 0.51]}}
    fail = given(tmp_path / "a", scores=near)["S3"]
    assert fail["word"] == "fail" and fail["extra"]["shortcut"] is None
    assert "S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade" in fail["sentences"]
    # every d_i exactly at +0.02 stays
    at_b = {"Z": {"L.all": [0.68, 0.69, 0.70], "U.all": [0.48, 0.49, 0.50]}}
    assert given(tmp_path / "b", scores=at_b)["S3"]["word"] == "fail"
    # it stays in L only: not decided
    in_l = {"Z": {"L.all": [0.69, 0.70, 0.71], "U.all": [0.40, 0.45, 0.50]}}
    assert given(tmp_path / "c", scores=in_l)["S3"]["word"] == "not decided"


def test_s3_when_arm_x_was_cut(tmp_path: Path) -> None:
    cut = given(tmp_path / "a", cut=3)["S3"]
    assert cut["word"] == "not decided: X was cut" and cut["extra"]["x_was_cut"] is True
    assert cut["extra"]["pass_earned_in"] == [] and cut["extra"]["shortcut"] is None
    assert cut["extra"]["z_loss_not_told"] is False
    assert cut["sentences"] == [
        "S3.the_stack_as_built_is_not_written",
        "S3.not_decided.X_was_cut",
        ABOUT_U,
    ]
    x = cut["comparisons"]["X-Z.L.all"]
    assert x["n"] == 0 and x["d"] == [] and x["mean"] is None and x["sd"] is None
    assert x["counts_at_plus_margin"] is False and x["stays_at_or_below_bound"] is False
    assert x["not_decided"] is True and x["caught_nine_in_ten"] is None
    assert cut["seeds_3_and_4"]["called"] is False
    # a fail stands without X
    near = {"Z": {"L.all": [0.69, 0.70, 0.71], "U.all": [0.49, 0.50, 0.51]}}
    assert given(tmp_path / "b", cut=3, scores=near)["S3"]["word"] == "fail"
    # R less Z does not count: plain "not decided"
    open_ = {"Z": {"L.all": [0.66, 0.70, 0.62], "U.all": [0.49, 0.50, 0.51]}}
    assert given(tmp_path / "c", cut=3, scores=open_)["S3"]["word"] == "not decided"
    # the runs of X stand although the cut says that X was cut: still no pass
    folder = plant(tmp_path / "d")
    (folder / "test_eyes_begun.json").write_text(json.dumps({"cut": 3}))
    still = read.reading(folder, read.Power(quick))
    assert still["S3"]["word"] == "not decided: X was cut"
    assert still["S3"]["comparisons"]["X-Z.L.all"]["n"] == 0
    assert still["S2x"]["extra"] == {"counts_in": [], "within_in": [], "x_was_cut": True}
    assert still["S2x"]["sentences"] == ["S2x.X_was_cut", ABOUT_U]


def test_s3_with_one_seed_of_z_is_not_decided(tmp_path: Path) -> None:
    found = given(tmp_path, cut=5)["S3"]
    assert found["word"] == "not decided"
    one_seed = found["comparisons"]["R-Z.L.all"]
    assert (
        one_seed["n"] == 1 and one_seed["mean"] == one_seed["d"][0] and one_seed["sd"] is None
    )
    assert one_seed["counts_at_plus_margin"] is False and one_seed["not_decided"] is True
    assert "seeds_1_and_2_of_Z_were_cut" in found["sentences"]
    assert found["seeds_3_and_4"]["called"] is False


def test_s4_pass_fail_not_decided_and_tubes_that_teach_more(tmp_path: Path) -> None:
    near = {"N": {"L.all": [0.695, 0.70, 0.715], "U.all": [0.495, 0.50, 0.515]}}
    fail = given(tmp_path / "a", scores=near)["S4"]
    assert fail["word"] == "fail" and fail["two_readings"] == []
    assert fail["extra"]["word_with_thresholds_from_eye_6006"] == "fail"
    assert "S4.fail.the_eye_model_is_not_needed_to_find_lumen" in fail["sentences"]
    # within in L only
    in_l = {"N": {"L.all": [0.695, 0.70, 0.715], "U.all": [0.47, 0.50, 0.53]}}
    assert given(tmp_path / "b", scores=in_l)["S4"]["word"] == "not decided"
    # counts in U alone is a pass ("either")
    in_u = {"N": {"L.all": [0.695, 0.70, 0.715], "U.all": [0.45, 0.46, 0.47]}}
    assert given(tmp_path / "c", scores=in_u)["S4"]["word"] == "pass"
    # N counts above R: not decided, and the report says that tubes teach more
    above = {"N": {"L.all": [0.75, 0.76, 0.77]}}
    more = given(tmp_path / "d", scores=above)["S4"]
    assert more["word"] == "not decided" and more["extra"]["tubes_teach_more"] is True
    assert more["comparisons"]["R-N.L.all"]["counts_at_minus_margin"] is True
    assert more["comparisons"]["R-N.L.all"]["not_decided"] is False
    assert "S4.tubes_teach_more" in more["sentences"]
    always = [
        "S4.words_by_the_gate",
        "S4.against_short_random_tubes",
        "S4.arm_N_stays_in_stage_R",
    ]
    assert more["sentences"][:3] == always


def test_s4_is_read_with_the_thresholds_of_the_tube_field_and_says_where_it_depends(
    tmp_path: Path,
) -> None:
    other = {"L.all": [0.695, 0.70, 0.715], "U.all": [0.495, 0.50, 0.515]}
    found = given(tmp_path / "a", eye6006=other)["S4"]
    assert found["word"] == "pass"
    assert found["extra"]["word_with_thresholds_from_eye_6006"] == "fail"
    assert found["extra"]["depends_on_where_the_threshold_was_set"] is True
    assert "S4.depends_on_where_the_threshold_was_set" in found["sentences"]
    assert found["comparisons"]["R-N.L.all.eye6006"]["second"] == "N"
    # the other way round: the thresholds of eye 6006 would pass, the word does not
    near = {"N": {"L.all": [0.695, 0.70, 0.715], "U.all": [0.47, 0.50, 0.53]}}
    turned = given(tmp_path / "b", scores=near, eye6006={"L.all": [0.6, 0.61, 0.62]})["S4"]
    assert turned["word"] == "not decided"
    assert turned["extra"]["word_with_thresholds_from_eye_6006"] == "pass"
    assert turned["extra"]["depends_on_where_the_threshold_was_set"] is False


def test_s4_gives_both_readings_of_within(tmp_path: Path) -> None:
    ends = {"N": {"L.all": [0.68, 0.69, 0.70], "U.all": [0.495, 0.50, 0.515]}}
    at_the_end = given(tmp_path / "a", scores=ends)["S4"]
    assert at_the_end["word"] == "not decided"
    assert at_the_end["two_readings"] == [{"place": "within_ends", "word": "fail"}]
    size = {"N": {"L.all": [0.718, 0.714, 0.731], "U.all": [0.495, 0.50, 0.515]}}
    by_size = given(tmp_path / "b", scores=size)["S4"]
    assert by_size["word"] == "not decided"
    assert by_size["two_readings"] == [{"place": "within_size", "word": "fail"}]


def test_s4k_reads_each_half_in_both_forms_of_k2(tmp_path: Path) -> None:
    def halves(**planted: Any) -> dict[str, str]:
        found = given(tmp_path / str(len(list(tmp_path.iterdir()))), **planted)["S4-K"]
        assert (
            found["word"]
            == f"wiring: {found['extra']['wiring']}; depth: {found['extra']['depth']}"
        )
        return {"wiring": found["extra"]["wiring"], "depth": found["extra"]["depth"]}

    assert halves() == {"wiring": "pass", "depth": "pass"}
    # wiring counts with all vessels and not without the largest: no pass
    first = {"N": {"K2.without_largest": [0.67, 0.68, 0.69]}}
    assert halves(scores=first) == {"wiring": "not decided", "depth": "pass"}
    # and not the other way round either
    second = {"N": {"K2": [0.77, 0.78, 0.79]}}
    assert halves(scores=second) == {"wiring": "not decided", "depth": "pass"}
    stays = {"N": {"K2": [0.79, 0.80, 0.81], "K2.without_largest": [0.69, 0.70, 0.71]}}
    assert halves(scores=stays) == {"wiring": "fail", "depth": "pass"}
    one_stays = {"N": {"K2": [0.79, 0.80, 0.81]}}
    assert halves(scores=one_stays) == {"wiring": "not decided", "depth": "pass"}
    # depth fails where R counts below 2D-V at -0.02 in both forms, and only then
    hurts = {"2D-V": {"K2": [0.85, 0.86, 0.87], "K2.without_largest": [0.75, 0.76, 0.77]}}
    assert halves(scores=hurts) == {"wiring": "pass", "depth": "fail"}
    one_hurts = {"2D-V": {"K2": [0.85, 0.86, 0.87]}}
    assert halves(scores=one_hurts) == {"wiring": "pass", "depth": "not decided"}
    one_helps = {"2D-V": {"K2.without_largest": [0.69, 0.70, 0.71]}}
    assert halves(scores=one_helps) == {"wiring": "pass", "depth": "not decided"}
    # 2D-P is read by no rule
    far = {"2D-P": {"K2": [0.95, 0.96, 0.97], "K2.without_largest": [0.9, 0.91, 0.92]}}
    assert halves(scores=far) == {"wiring": "pass", "depth": "pass"}


def test_s4k_gives_the_runs_the_share_of_the_largest_and_the_sign_against_2d_p(
    tmp_path: Path,
) -> None:
    far = {"2D-P": {"K2": [0.95, 0.96, 0.97]}}
    found = given(tmp_path, scores=far)["S4-K"]
    assert found["extra"]["runs"] == {"artery": 17.0, "vein": 15.0}
    assert found["extra"]["largest_run_share"] == {"artery": 0.31, "vein": 0.27}
    assert found["extra"]["sign_against_2D-P_differs"] == ["K2"]
    assert "S4-K.2D-P_was_tested_in_the_physics_it_was_taught_in" in found["sentences"]
    assert found["sentences"][:2] == [
        "S4-K.on_about_32_vessels_of_two_eyes",
        "S4-K.the_references_see_4.5_times_the_A-scans",
    ]
    assert found["comparisons"]["R-2D-P.K2"]["bound"] is None


def test_s5_passes_on_one_of_the_four_and_k2_needs_both_forms(tmp_path: Path) -> None:
    base = given(tmp_path / "a")["S5"]
    assert base["extra"]["passes_on"] == ["P.large", "K2"]
    assert base["extra"]["stays_on"] == ["P.lumen", "P.capillary"]
    assert base["extra"]["every_pixel_marked"] == {
        "P.lumen": 0.83,
        "P.large": 0.16,
        "P.capillary": 0.72,
    }
    flat = {"P.lumen": [0.895, 0.905, 0.915], "P.large": [0.595, 0.605, 0.615]}
    flat["P.capillary"] = [0.795, 0.805, 0.815]
    # only K2 is left, and it counts in its first form only: no pass
    one_form = dict(flat, **{"K2.without_largest": [0.695, 0.705, 0.715]})
    found = given(tmp_path / "b", scores={"2D-V": one_form})["S5"]
    assert found["word"] == "not decided" and found["extra"]["passes_on"] == []
    assert found["two_readings"] == []
    # K2 counts in both forms and no label does: a pass on K2
    assert given(tmp_path / "c", scores={"2D-V": flat})["S5"]["extra"]["passes_on"] == ["K2"]
    # one label alone is enough
    only = dict(
        flat, K2=[0.795, 0.805, 0.815], **{"K2.without_largest": [0.695, 0.705, 0.715]}
    )
    only["P.capillary"] = [0.75, 0.76, 0.77]
    assert given(tmp_path / "d", scores={"2D-V": only})["S5"]["extra"]["passes_on"] == [
        "P.capillary"
    ]


def test_s5_fails_where_all_four_stay_and_gives_both_readings_of_k2(tmp_path: Path) -> None:
    flat = {"P.lumen": [0.895, 0.905, 0.915], "P.large": [0.595, 0.605, 0.615]}
    flat.update({"P.capillary": [0.795, 0.805, 0.815], "K2": [0.795, 0.805, 0.815]})
    stays = dict(flat, **{"K2.without_largest": [0.695, 0.705, 0.715]})
    fail = given(tmp_path / "a", scores={"2D-V": stays})["S5"]
    assert fail["word"] == "fail" and fail["two_readings"] == []
    assert fail["extra"]["stays_on"] == ["P.lumen", "P.large", "P.capillary", "K2"]
    # K2 stays in its first form and not without the largest vessel
    first = dict(flat, **{"K2.without_largest": [0.67, 0.70, 0.705]})
    two = given(tmp_path / "b", scores={"2D-V": first})["S5"]
    assert two["word"] == "not decided" and two["extra"]["stays_on"] == flat_names()
    assert two["two_readings"] == [{"place": "S5_fail_K2_first_form", "word": "fail"}]
    # 2D-P does not decide: R far above 2D-P on a label changes nothing
    far = {"2D-V": stays, "2D-P": {"P.large": [0.30, 0.31, 0.32]}}
    assert given(tmp_path / "c", scores=far)["S5"]["word"] == "fail"
    # and R below 2D-P while it counts against 2D-V is said, and still a pass
    sign = given(tmp_path / "d", scores={"2D-P": {"P.large": [0.70, 0.71, 0.72]}})["S5"]
    assert sign["word"] == "pass" and sign["extra"]["sign_against_2D-P_differs"] == [
        "P.large"
    ]
    assert "S5.2D-P_was_tested_in_the_physics_it_was_taught_in" in sign["sentences"]


def flat_names() -> list[str]:
    return ["P.lumen", "P.large", "P.capillary"]


def test_s5_gives_r_in_its_own_family_against_four_pictures_of_2d_p(tmp_path: Path) -> None:
    folder = plant(tmp_path)
    held = json.loads((folder / "scores.json").read_text())
    pictures = held["runs"]["2D-P_s0"]["own"]["per_volume"]
    pictures["picture_field6007_q0.npz"]["P.lumen"] = 0.80
    pictures["picture_field6007_q1.npz"]["P.lumen"] = NAN
    pictures["picture_field6008_q5.npz"]["P.lumen"] = 0.10
    (folder / "scores.json").write_text(json.dumps(held))
    found = read.reading(folder, read.Power(quick))["S5"]["comparisons"]
    own = found["R.own_family-2D-P.P.lumen"]
    assert own["first"] == "R.own_family" and own["second"] == "2D-P.four_pictures"
    # R in its own family is 0.87; the mean of the three pictures with a number is 0.86
    assert own["d"][0] == pytest.approx(0.87 - (0.80 + 0.89 + 0.89) / 3, abs=1e-12)
    assert own["d"][1] == pytest.approx(0.88 - 0.90, abs=1e-12) and own["n"] == 3
    assert found["R-2D-P.P.lumen"]["d"][0] == pytest.approx(0.01, abs=1e-12)


# ---- the guards --------------------------------------------------------------------------


def test_an_arm_without_its_twin_gives_its_rows_no_word(tmp_path: Path) -> None:
    for word in ("not checked", None, "something else"):
        found = given(tmp_path / str(word), words={"H": word})
        assert words(found) == dict(
            ALL_PASS, S1="trained out: not checked", S2="trained out: not checked"
        )
        entry = found["S1"]
        assert entry["word_on_three_seeds"] == "trained out: not checked"
        assert entry["seeds_3_and_4"]["called"] is False and entry["two_readings"] == []
        assert entry["sentences"] == ["S1.rules_were_set_in_the_held_family", ABOUT_U]
        assert entry["trained_out"]["H"] == {"at_2000": word, "at_4000": None}
        # the differences are given all the same
        assert entry["comparisons"]["R-rule.L.all"]["counts_at_plus_margin"] is True
    none = plant(tmp_path / "none")
    (none / "trained_out.json").unlink()
    assert set(words(read.reading(none, read.Power(quick))).values()) == {
        "trained out: not checked"
    }


def test_a_row_whose_arm_is_not_trained_out_is_read_at_4000_steps(tmp_path: Path) -> None:
    late = {
        "R": {"L.all": [0.74, 0.75, 0.76], "U.all": [0.52, 0.53, 0.54]},
        "Z": {"L.all": [0.73, 0.74, 0.75], "U.all": [0.51, 0.52, 0.53]},
        "X": {"L.all": [0.60, 0.61, 0.62]},
    }
    trained = {"R": "trained out", "Z": "trained out", "X": "trained out"}
    found = given(
        tmp_path / "a", words={"Z": "not trained out"}, words_4000=trained, scores_4000=late
    )
    s3 = found["S3"]
    # at 2,000 steps S3 would pass; at 4,000 R less Z stays in L and in U
    assert s3["word"] == "fail" and s3["read_at_steps"] == 4000
    assert s3["comparisons"]["R-Z.L.all"]["stays_at_or_below_bound"] is True
    assert s3["comparisons_at_2000_steps"]["R-Z.L.all"]["counts_at_plus_margin"] is True
    assert "read_at_4000_steps" in s3["sentences"]
    assert s3["trained_out"]["Z"] == {"at_2000": "not trained out", "at_4000": "trained out"}
    # the other rows keep their 2,000 steps, R's runs of 4,000 steps beside or not
    assert found["S1"]["read_at_steps"] == 2000 and found["S1"]["word"] == "pass"
    assert found["S1"]["comparisons_at_2000_steps"] is None
    # not trained out at 4,000 steps either: the guard alone decides
    still = dict(trained, Z="not trained out")
    pass_at_4000 = {arm: {} for arm in late}
    guarded = given(
        tmp_path / "b",
        words={"Z": "not trained out"},
        words_4000=still,
        scores_4000=pass_at_4000,
    )["S3"]
    assert guarded["word"] == guarded["word_on_three_seeds"] == "not decided: not trained out"
    assert guarded["comparisons"]["R-Z.L.all"]["counts_at_plus_margin"] is True
    assert guarded["extra"]["pass_earned_in"] == [] and guarded["extra"]["shortcut"] is None
    assert guarded["sentences"] == [
        "S3.the_stack_as_built_is_not_written",
        ABOUT_U,
        "read_at_4000_steps",
    ]
    assert guarded["seeds_3_and_4"]["called"] is False and guarded["two_readings"] == []
    # another arm of the row is the one that is not trained out at 4,000 steps
    other = given(
        tmp_path / "c",
        words={"Z": "not trained out"},
        words_4000=dict(trained, R="not trained out"),
        scores_4000=pass_at_4000,
    )["S3"]
    assert other["word"] == "not decided: not trained out"
    # no twin of 8,000 steps: not checked
    for at_4000 in (
        {"R": "trained out", "X": "trained out"},
        dict(trained, Z="not checked"),
        None,
    ):
        unchecked = given(
            tmp_path / f"d{len(list(tmp_path.iterdir()))}",
            words={"Z": "not trained out"},
            words_4000=at_4000,
            scores_4000=pass_at_4000,
        )["S3"]
        assert unchecked["word"] == "trained out: not checked"
        assert unchecked["read_at_steps"] == 4000


def test_no_word_of_a_row_is_given_from_arms_that_are_not_trained_out(tmp_path: Path) -> None:
    more = {
        arm: {s: [v[0], v[1]] for s, v in BASE[arm].items()} for arm in ("R", "N", "2D-V")
    }
    found = given(tmp_path, words={"R": "not checked"}, step_11=more)
    assert set(words(found).values()) == {"trained out: not checked"}
    assert (
        found["S4"]["extra"]["word_with_thresholds_from_eye_6006"]
        == "trained out: not checked"
    )
    assert found["S4"]["extra"]["depends_on_where_the_threshold_was_set"] is False
    assert found["S4-K"]["extra"]["wiring"] == "trained out: not checked"
    assert found["S4-K"]["extra"]["depth"] == "trained out: not checked"
    assert found["S4-K"]["word_on_five_seeds"] == "trained out: not checked"
    assert found["S4-K"]["comparisons_on_five_seeds"] is not None
    assert found["S2x"]["word"] == "trained out: not checked"
    for row, entry in found.items():
        said = entry["sentences"]
        assert all(".pass." not in name and ".fail." not in name for name in said), row


def test_2d_p_is_an_arm_of_no_row_and_takes_no_word_from_any(tmp_path: Path) -> None:
    found = given(tmp_path / "a", words={"2D-P": "not trained out", "R0": "not checked"})
    assert words(found) == ALL_PASS
    assert found["S5"]["read_at_steps"] == 2000
    late = {arm: {} for arm in ("R", "N", "2D-V")}
    trained = {arm: "trained out" for arm in late}
    again = given(
        tmp_path / "b",
        words={"2D-V": "not trained out"},
        words_4000=trained,
        scores_4000=late,
    )
    assert again["S5"]["read_at_steps"] == 4000 and again["S4"]["read_at_steps"] == 2000
    beside = again["S5"]["comparisons"]["R-2D-P.P.large"]
    assert (
        beside["n"] == 3
        and beside == again["S5"]["comparisons_at_2000_steps"]["R-2D-P.P.large"]
    )


def test_the_rows_stand_beside_every_difference_in_l_and_u(tmp_path: Path) -> None:
    found = given(tmp_path / "a", scores={"N": {"L.capillary": [0.70, 0.71, 0.72]}})["S4"]
    of_l = found["comparisons"]["R-N.L.all"]
    assert (
        of_l["rows_disagree_in_sign"] is True
        and "rows_disagree_in_sign" in found["sentences"]
    )
    assert of_l["rows"]["capillary"]["mean"] == pytest.approx(-0.10, abs=1e-12)
    assert of_l["rows"]["wide"]["mean"] == pytest.approx(0.05, abs=1e-12)
    assert of_l["rows"]["all"] == {
        "recall_first": pytest.approx(0.74, abs=1e-12),
        "recall_second": pytest.approx(0.69, abs=1e-12),
    }
    assert set(of_l["rows"]["wide"]) == {"mean", "recall_first", "recall_second"}
    assert found["comparisons"]["R-N.U.all"]["rows_disagree_in_sign"] is False
    assert "rows" not in found["comparisons"]["R-N.area_under_precision_recall.once"]
    s1 = given(tmp_path / "b")["S1"]["comparisons"]
    assert "rows" not in s1["R-rule.L.capillary"]
    # against a rule the recall is the rule's one number
    assert s1["R-rule.L.all"]["rows"]["all"]["recall_second"] == pytest.approx(
        0.53, abs=1e-12
    )
    assert s1["R-rule.L.all"]["rows"]["wide"]["mean"] == pytest.approx(0.21, abs=1e-12)


# ---- seeds 3 and 4 -----------------------------------------------------------------------

OPEN_S4 = {"N": {"L.all": [0.68, 0.70, 0.68], "U.all": [0.495, 0.50, 0.515]}}


def test_seeds_3_and_4_are_called_by_a_row_that_is_not_decided_with_a_wide_spread(
    tmp_path: Path,
) -> None:
    # R less N in L: 0.02, 0.01, 0.04: not decided, sd above 0.01
    found = given(tmp_path / "a", scores=OPEN_S4)
    s4 = found["S4"]
    assert s4["word"] == "not decided"
    assert s4["seeds_3_and_4"] == {"called": True, "arms": ["R", "N"], "trained": False}
    assert s4["sentences"][-1] == "seeds_3_and_4_are_called"
    assert [row for row, entry in found.items() if entry["seeds_3_and_4"]["called"]] == ["S4"]
    # a small spread calls nothing: 0.012, 0.024, 0.018 has sd 0.006
    small = {"N": {"L.all": [0.688, 0.686, 0.702], "U.all": [0.495, 0.50, 0.515]}}
    calm = given(tmp_path / "b", scores=small)["S4"]
    assert calm["word"] == "not decided" and calm["seeds_3_and_4"]["called"] is False
    # a spread of exactly half the margin is not above it: d = 0.01, 0.02, 0.03
    half = {"N": {"L.all": [0.69, 0.69, 0.69], "U.all": [0.495, 0.50, 0.515]}}
    exact = given(tmp_path / "c", scores=half)["S4"]
    assert exact["comparisons"]["R-N.L.all"]["sd"] == pytest.approx(0.01, abs=1e-15)
    assert exact["word"] == "not decided" and exact["seeds_3_and_4"]["called"] is False
    # the differences beside the word call nothing: the thresholds of eye 6006 alone are wide
    beside = given(tmp_path / "d", scores=small, eye6006={"L.all": [0.60, 0.70, 0.80]})["S4"]
    assert beside["seeds_3_and_4"]["called"] is False


def test_a_row_that_is_decided_and_a_row_with_a_cut_arm_call_nothing(tmp_path: Path) -> None:
    # S3 passes in L while R less Z in U is not decided with a wide spread
    wide = {"Z": {"U.all": [0.40, 0.50, 0.45]}}
    decided = given(tmp_path / "a", scores=wide)["S3"]
    assert decided["word"] == "pass" and decided["seeds_3_and_4"]["called"] is False
    # S3 not decided with a wide spread calls R, Z and X; with X cut it calls nothing
    open_ = {"Z": {"L.all": [0.69, 0.60, 0.65], "U.all": [0.49, 0.50, 0.51]}}
    called = given(tmp_path / "b", scores=open_)["S3"]
    assert called["word"] == "not decided"
    assert called["seeds_3_and_4"] == {
        "called": True,
        "arms": ["R", "Z", "X"],
        "trained": False,
    }
    cut = given(tmp_path / "c", scores=open_, cut=3)["S3"]
    assert cut["word"] == "not decided" and cut["seeds_3_and_4"]["called"] is False
    # seeds 1 and 2 of N cut: S4 and S4-K call nothing, whatever the depth half says
    open_depth = {"2D-V": {"K2": [0.70, 0.80, 0.90]}}
    lone = given(tmp_path / "d", scores=open_depth, cut=6)
    assert (
        lone["S4"]["word"] == "not decided" and lone["S4"]["seeds_3_and_4"]["called"] is False
    )
    assert lone["S4-K"]["word"] == "wiring: not decided; depth: not decided"
    assert lone["S4-K"]["seeds_3_and_4"]["called"] is False
    assert "seeds_1_and_2_of_N_were_cut" in lone["S4-K"]["sentences"]


def test_s1_s2_s5_and_a_half_of_s4k_call_their_arms(tmp_path: Path) -> None:
    s1 = given(tmp_path / "a", scores={"R": {"L.capillary": [0.40, 0.50, 0.46]}})["S1"]
    assert s1["word"] == "not decided"
    assert s1["seeds_3_and_4"] == {"called": True, "arms": ["R", "H"], "trained": False}
    # the ceiling of S2 is no difference that calls: H against the rule alone is wide
    ceiling = given(
        tmp_path / "b", rules={"U.all": 0.50}, scores={"H": {"U.all": [0.50, 0.51, 0.56]}}
    )
    assert ceiling["S2"]["word"] == "not decided"
    assert ceiling["S2"]["seeds_3_and_4"]["called"] is False
    s2 = given(tmp_path / "c", scores={"H": {"L.all": [0.70, 0.78, 0.82]}})["S2"]
    assert s2["word"] == "not decided" and s2["seeds_3_and_4"]["arms"] == ["H", "R"]
    flat = {"P.lumen": [0.895, 0.905, 0.915], "P.large": [0.56, 0.61, 0.63]}
    flat.update({"P.capillary": [0.795, 0.805, 0.815], "K2": [0.795, 0.805, 0.815]})
    s5 = given(tmp_path / "d", scores={"2D-V": flat})["S5"]
    assert s5["word"] == "not decided" and s5["seeds_3_and_4"]["arms"] == ["R", "2D-V"]
    # the depth half of S4-K is open with a wide spread: all three arms of the row
    depth = given(tmp_path / "e", scores={"2D-V": {"K2": [0.78, 0.83, 0.80]}})["S4-K"]
    assert depth["word"] == "wiring: pass; depth: not decided"
    assert depth["seeds_3_and_4"] == {
        "called": True,
        "arms": ["R", "N", "2D-V"],
        "trained": False,
    }
    # a wide spread in the half that is decided calls nothing
    decided = {"2D-V": {"K2": [0.70, 0.66, 0.62], "K2.without_largest": [0.60, 0.56, 0.52]}}
    quiet = given(
        tmp_path / "f", scores=merged(decided, {"N": {"K2": [0.795, 0.805, 0.815]}})
    )
    assert quiet["S4-K"]["extra"]["wiring"] == "not decided"
    assert quiet["S4-K"]["seeds_3_and_4"]["called"] is False


def test_five_seeds_decide_a_row_that_called_them_and_stand_beside_any_other(
    tmp_path: Path,
) -> None:
    more = {"R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]}}
    more["N"] = {"L.all": [0.69, 0.70], "U.all": [0.525, 0.53]}
    found = given(tmp_path / "a", scores=OPEN_S4, step_11=more)
    s4 = found["S4"]
    # d on five seeds: 0.02, 0.01, 0.04, 0.04, 0.04
    assert s4["word_on_three_seeds"] == "not decided" and s4["word_on_five_seeds"] == "pass"
    assert s4["word"] == "pass"
    assert s4["seeds_3_and_4"] == {"called": True, "arms": ["R", "N"], "trained": True}
    assert s4["comparisons"]["R-N.L.all"]["n"] == 3
    assert s4["comparisons_on_five_seeds"]["R-N.L.all"]["n"] == 5
    assert s4["comparisons_on_five_seeds"]["R-N.L.all"]["d"][3:] == pytest.approx(
        [0.04, 0.04]
    )
    assert s4["sentences"][-1] == "decided_on_five_seeds"
    assert "S4.pass.the_eye_model_helps_to_find_lumen" in s4["sentences"]
    assert "seeds_3_and_4_are_called" not in s4["sentences"]
    # rows that did not call keep their word, the five-seed numbers beside
    assert found["S1"]["word_on_five_seeds"] is None
    assert found["S1"]["comparisons_on_five_seeds"] is None
    # still not decided on five seeds: that is the result, and nothing is called again
    flat = {"R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]}}
    flat["N"] = {"L.all": [0.68, 0.735], "U.all": [0.525, 0.53]}
    still = given(tmp_path / "b", scores=OPEN_S4, step_11=flat)["S4"]
    assert still["word"] == still["word_on_five_seeds"] == "not decided"
    assert still["seeds_3_and_4"]["trained"] is True
    assert still["sentences"][-1] == "decided_on_five_seeds"
    # without STEP_11_ENDED no run of step 11 is read
    early = given(tmp_path / "c", scores=OPEN_S4, step_11=more, step_11_ended=False)["S4"]
    assert early["word"] == "not decided" and early["word_on_five_seeds"] is None
    assert early["seeds_3_and_4"]["trained"] is False
    # one arm alone has seeds 3 and 4: the row has no five seeds
    alone = given(tmp_path / "d", scores=OPEN_S4, step_11={"R": more["R"]})["S4"]
    assert alone["comparisons_on_five_seeds"] is None and alone["word"] == "not decided"


def test_a_word_on_three_seeds_stands_whatever_five_seeds_say(tmp_path: Path) -> None:
    # seeds 3 and 4 of N far above R: on five seeds S4 would not pass
    more = {"R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]}}
    more["N"] = {"L.all": [0.90, 0.91], "U.all": [0.525, 0.53]}
    found = given(tmp_path, step_11=more)["S4"]
    assert found["word"] == found["word_on_three_seeds"] == "pass"
    assert found["word_on_five_seeds"] == "not decided"
    assert found["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    assert "S4.pass.the_eye_model_helps_to_find_lumen" in found["sentences"]
    assert "decided_on_five_seeds" not in found["sentences"]


def test_the_tests_on_e_read_five_seeds_where_s3_was_decided_on_five(tmp_path: Path) -> None:
    open_ = {"Z": {"L.all": [0.67, 0.60, 0.65], "U.all": [0.49, 0.50, 0.51]}}
    more = {
        "R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54], "e.L": [0.05, 0.05]},
        "Z": {"L.all": [0.64, 0.65], "U.all": [0.52, 0.53], "e.L": [0.30, 0.04]},
        "X": {"L.all": [0.73, 0.74], "U.all": [0.52, 0.53], "e.L": [0.10, 0.10]},
    }
    # d of R less Z in L on five seeds: 0.03, 0.11, 0.07, 0.09, 0.09: it counts now
    found = given(
        tmp_path / "a",
        scores=merged(open_, {"X": {"L.all": [0.76, 0.69, 0.74]}}),
        step_11=more,
    )
    s3 = found["S3"]
    assert s3["word_on_three_seeds"] == "not decided" and s3["word"] == "pass"
    assert s3["seeds_3_and_4"]["trained"] is True
    # on three seeds e holds; on five it does not (seed 4 of Z marks no tails)
    assert s3["comparisons"]["Z-R.e.L"]["counts_at_plus_margin"] is True
    assert s3["comparisons_on_five_seeds"]["Z-R.e.L"]["n"] == 5
    assert s3["comparisons_on_five_seeds"]["Z-R.e.L"]["counts_at_plus_margin"] is False
    assert s3["extra"]["shortcut"] is False and "S3.shortcut" not in s3["sentences"]


def test_seeds_3_and_4_of_a_row_read_at_4000_steps_are_runs_of_4000_steps(
    tmp_path: Path,
) -> None:
    late = {"R": {}, "N": dict(OPEN_S4["N"]), "2D-V": {}}
    trained = {arm: "trained out" for arm in late}
    more = {"R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]}}
    more["N"] = {"L.all": [0.69, 0.70], "U.all": [0.525, 0.53]}
    planted = dict(words={"N": "not trained out"}, words_4000=trained, scores_4000=late)
    short = given(tmp_path / "a", step_11=more, **planted)["S4"]
    assert short["read_at_steps"] == 4000 and short["seeds_3_and_4"]["called"] is True
    assert short["seeds_3_and_4"]["trained"] is False and short["word"] == "not decided"
    long = given(tmp_path / "b", step_11=more, step_11_steps=4000, **planted)["S4"]
    assert long["seeds_3_and_4"]["trained"] is True and long["word"] == "pass"


# ---- what a "no" is worth ------------------------------------------------------------------


def test_what_a_no_would_have_caught_stands_beside_every_difference_that_does_not_count(
    tmp_path: Path,
) -> None:
    CALLS.clear()
    found = given(tmp_path, scores={"Z": {"L.all": [0.5, NAN, 0.52]}}, cut=6)
    asked = 0
    for entry in found.values():
        for name, c in entry["comparisons"].items():
            wanted = c["sd"] is not None and c["n"] == 3 and not c["counts_at_plus_margin"]
            assert (c["caught_nine_in_ten"] == 0.25) is wanted, name
            assert (c["caught_nine_in_ten"] is None) is not wanted, name
            asked += wanted
    assert asked >= 4
    # once for each distinct spread, margin and number of seeds
    assert len(CALLS) == len(set(CALLS)) <= asked
    assert {margin for _, margin, _ in CALLS} <= {0.05, 0.02, 0.0}
    assert {n for _, _, n in CALLS} == {3}
    s2 = found["S2"]["comparisons"]["H-R.L.all"]
    assert (pytest.approx(s2["sd"]), 0.05, 3) in CALLS


def test_the_frozen_helper_gives_the_numbers_of_the_protocol(tmp_path: Path) -> None:
    power = read.Power()
    assert power.function is not None
    # protocol 5, what a "no" is worth: three seeds, spread 0.01, margin 0.02: 0.033;
    # spread 0.005, margin 0.05: 0.054; five seeds, spread 0.01, margin 0.02: 0.030
    assert power.caught(0.01, 0.02, 3) == 0.033
    assert power.caught(0.005, 0.05, 3) == 0.054
    assert power.caught(0.01, 0.02, 5) == 0.030
    assert set(power.held) == {(0.01, 0.02, 3), (0.005, 0.05, 3), (0.01, 0.02, 5)}
    assert read.Power(lambda spread, margin, n: float("inf")).caught(9.0, 0.02, 3) is None
    assert read.POWER_OF_THE_RULE == HERE.parents[1] / "protocol" / "power_of_the_rule.py"


def test_the_helper_is_called_as_it_stands_and_the_reading_holds_no_digest_of_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A26 (15): the digest of the helper is the harness's to hold
    other = tmp_path / "power_of_the_rule.py"
    other.write_text("def caught_nine_in_ten(spread, margin, n):\n    return 0.125\n")
    monkeypatch.setattr(read, "POWER_OF_THE_RULE", other)
    found = read.reading(plant(tmp_path / "runs"))
    assert words(found) == ALL_PASS
    given_by_it = [
        c["caught_nine_in_ten"]
        for entry in found.values()
        for c in entry["comparisons"].values()
        if not c["counts_at_plus_margin"] and c["sd"] is not None
    ]
    assert len(given_by_it) > 10 and set(given_by_it) == {0.125}
    source = (HERE / "read.py").read_text()
    assert "hashlib" not in source and "sha256(" not in source
    assert not [name for name in vars(read) if "SHA256" in name.upper()]
    # a helper that does not stand is an error of the making, never a silent null
    monkeypatch.setattr(read, "POWER_OF_THE_RULE", tmp_path / "not_there.py")
    with pytest.raises(OSError):
        read.reading(plant(tmp_path / "again"))


# ---- what a record does not hold -----------------------------------------------------------


def test_a_score_that_is_no_number_in_one_seed_gives_no_test(tmp_path: Path) -> None:
    found = given(tmp_path / "a", scores={"Z": {"L.all": [0.5, NAN, 0.52]}})["S3"]
    c = found["comparisons"]["R-Z.L.all"]
    assert c["n"] == 3 and c["d"][1] is None and c["d"][0] == pytest.approx(0.2)
    assert c["mean"] is None and c["sd"] is None and c["caught_nine_in_ten"] is None
    assert c["counts_at_plus_margin"] is False and c["stays_at_or_below_bound"] is False
    assert c["within_bound_of_0"] is False and c["not_decided"] is True
    assert c["rows_disagree_in_sign"] is None and c["rows"]["wide"]["mean"] is None
    assert c["rows"]["all"]["recall_second"] is None
    assert c["rows"]["all"]["recall_first"] == pytest.approx(0.74)
    assert found["word"] == "not decided" and found["seeds_3_and_4"]["called"] is False
    # a score that the record does not hold at all is no number either
    folder = plant(tmp_path / "b")
    held = json.loads((folder / "scores.json").read_text())
    del held["runs"]["Z_s2"]["own"]["main"]["L.all"]
    del held["runs"]["N_s1"]["eye6006"]
    (folder / "scores.json").write_text(json.dumps(held))
    absent = read.reading(folder, read.Power(quick))
    assert absent["S3"]["comparisons"]["R-Z.L.all"]["d"][2] is None
    assert absent["S3"]["word"] == "not decided"
    assert absent["S4"]["comparisons"]["R-N.L.all.eye6006"]["d"][1] is None
    assert absent["S4"]["word"] == "pass"


def test_what_is_written_holds_no_nan_and_every_name_of_the_format(tmp_path: Path) -> None:
    folder = plant(tmp_path, scores={"Z": {"L.all": [0.5, NAN, 0.52]}})
    assert "NaN" in (folder / "scores.json").read_text()
    out = tmp_path / "out.json"
    assert read.main(["--runs", str(folder), "--out", str(out)]) == 0
    text = out.read_text()
    assert "NaN" not in text and "Infinity" not in text
    found = json.loads(text)
    assert list(found) == ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"]
    keys = ["word", "word_on_three_seeds", "word_on_five_seeds", "two_readings", "sentences"]
    keys += ["cut", "read_at_steps", "trained_out", "seeds_3_and_4", "extra", "comparisons"]
    keys += ["comparisons_on_five_seeds", "comparisons_at_2000_steps"]
    of_one = ["first", "second", "score", "margin", "bound", "n", "d", "mean", "sd"]
    of_one += ["counts_at_plus_margin", "counts_at_minus_margin", "stays_at_or_below_bound"]
    of_one += ["within_bound_of_0", "not_decided", "caught_nine_in_ten"]
    for row, entry in found.items():
        assert list(entry) == keys, row
        # A26 (9): S4-K and S5 carry the entry of 2D-P after their arms
        beside = ["2D-P"] if row in ("S4-K", "S5") else []
        assert list(entry["trained_out"]) == list(read.TABLE[row].arms) + beside
        assert all(
            list(one) == ["at_2000", "at_4000"] for one in entry["trained_out"].values()
        )
        assert list(entry["seeds_3_and_4"]) == ["called", "arms", "trained"]
        for name, c in entry["comparisons"].items():
            beside = (
                ["rows", "rows_disagree_in_sign"] if c["score"] in ("L.all", "U.all") else []
            )
            assert list(c) == of_one + beside, name
    assert list(found["S1"]["extra"]) == ["best_rule", "fails_in", "nothing_to_learn_in"]
    assert list(found["S2"]["extra"]) == ["word_of_the_score"]
    assert list(found["S2x"]["extra"]) == ["counts_in", "within_in", "x_was_cut"]
    assert list(found["S3"]["extra"]) == [
        "pass_earned_in",
        "shortcut",
        "z_loss_not_told",
        "x_was_cut",
    ]
    assert list(found["S4"]["extra"]) == [
        "word_with_thresholds_from_eye_6006",
        "depends_on_where_the_threshold_was_set",
        "tubes_teach_more",
    ]
    assert list(found["S4-K"]["extra"]) == [
        "wiring",
        "depth",
        "runs",
        "largest_run_share",
        "sign_against_2D-P_differs",
    ]
    # A26 (11): S5 reads K2, so it gives the runs and the share of the largest as S4-K does
    assert list(found["S5"]["extra"]) == [
        "passes_on",
        "stays_on",
        "sign_against_2D-P_differs",
        "every_pixel_marked",
        "runs",
        "largest_run_share",
    ]
    assert found["S5"]["extra"]["runs"] == {"artery": 17.0, "vein": 15.0}
    assert found["S5"]["extra"]["largest_run_share"] == {"artery": 0.31, "vein": 0.27}


# The margin m, the bound b and the test beside "counts" of every difference, as the table
# of section 5 has them with addendum 1 (A.9, A.10) and addendum 2 (6.3): no margin moves.
MARGINS = {
    "S1": {"R-rule.": (0.05, 0.02, 4), "H-rule.": (0.05, None, 2)},
    "S2": {"H-R.": (0.05, 0.05, 2), "H-rule.": (0.05, None, 2)},
    "S2x": {"R-X.": (0.05, 0.02, 2)},
    "S3": {"R-Z.": (0.05, 0.02, 2), "X-Z.": (0.05, 0.02, 2), "Z-": (0.0, None, 4)},
    "S4": {"R-N.": (0.02, 0.02, 5)},
    "S4-K": {"R-N.": (0.05, 0.02, 2), "R-2D-V.": (0.02, None, 2), "R-2D-P.": (0.02, None, 2)},
    "S5": {
        "R-2D-V.": (0.02, 0.02, 5),
        "R-2D-P.": (0.02, 0.02, 5),
        "R.own_family": (0.02, 0.02, 5),
    },
}


def test_no_margin_is_moved(tmp_path: Path) -> None:
    found = given(tmp_path)
    for row, groups in MARGINS.items():
        seen = dict.fromkeys(groups, 0)
        for name, c in found[row]["comparisons"].items():
            group = next(prefix for prefix in groups if name.startswith(prefix))
            assert (c["margin"], c["bound"]) == groups[group][:2], name
            seen[group] += 1
        assert seen == {group: count for group, (_, _, count) in groups.items()}, row
    assert read.FIVE_HUNDREDTHS == F(5, 100) and read.TWO_HUNDREDTHS == F(2, 100)
    assert {row: table.arms for row, table in read.TABLE.items()} == {
        "S1": ("R", "H"),
        "S2": ("H", "R"),
        "S2x": ("R", "X"),
        "S3": ("R", "Z", "X"),
        "S4": ("R", "N"),
        "S4-K": ("R", "N", "2D-V"),
        "S5": ("R", "2D-V"),
    }


NO_SCORES = "scores.json does not stand or holds no runs"
NO_CUT = "test_eyes_begun.json does not stand or its cut is no number from 0 to 6"
NO_SUCH_FORM = "a record has a form that the harness does not write"


def not_read(because: str) -> dict[str, Any]:
    """A row that cannot be read at all: exactly two keys (A26 (12))."""
    return {"word": None, "not_read_because": because}


def test_without_scores_no_row_is_read_and_none_is_given_a_word(tmp_path: Path) -> None:
    nothing = {row: not_read(NO_SCORES) for row in read.ROWS}
    empty = tmp_path / "empty"
    empty.mkdir()
    assert read.reading(empty, read.Power(quick)) == nothing
    for number, text in enumerate(
        (None, "not JSON", "[1, 2]", '{"runs": {}}', '{"rules": {}}')
    ):
        folder = plant(tmp_path / str(number))
        if text is None:
            (folder / "scores.json").unlink()
        else:
            (folder / "scores.json").write_text(text)
        found = read.reading(folder, read.Power(quick))
        assert found == nothing, text
        assert [list(entry) for entry in found.values()] == [["word", "not_read_because"]] * 7
    # scores without a cut beside them: the first sentence that applies is given
    both = plant(tmp_path / "both", cut=None)
    (both / "scores.json").unlink()
    assert read.reading(both, read.Power(quick)) == nothing


def test_without_the_number_of_the_cuts_no_row_is_read(tmp_path: Path) -> None:
    nothing = {row: not_read(NO_CUT) for row in read.ROWS}
    for cut in (None, 7, -1, "3", True, 2.0, [3], {"cut": 3}):
        found = read.reading(plant(tmp_path / f"cut_{cut}", cut=cut), read.Power(quick))
        assert found == nothing, cut
    no_json = plant(tmp_path / "no_json")
    (no_json / "test_eyes_begun.json").write_text("not JSON")
    assert read.reading(no_json, read.Power(quick)) == nothing
    # every whole number from 0 to 6 is a number of cuts
    for cut in range(7):
        found = read.reading(plant(tmp_path / f"with_{cut}", cut=cut), read.Power(quick))
        assert all(entry["cut"] == cut for entry in found.values())


def test_without_the_best_rules_the_rows_that_read_them_are_not_read(tmp_path: Path) -> None:
    for number, text in enumerate((None, "not JSON", "{}", '{"best_rule": []}')):
        folder = plant(tmp_path / str(number))
        if text is None:
            (folder / "rules" / "rules.json").unlink()
        else:
            (folder / "rules" / "rules.json").write_text(text)
        found = read.reading(folder, read.Power(quick))
        assert found["S1"] == found["S2"] == not_read(NO_SUCH_FORM), text
        # the other rows are given
        assert words(found) == dict(ALL_PASS, S1=None, S2=None), text
    # S1 reads four numbers, S2 the two rows "all"
    partly = plant(
        tmp_path / "partly", best={n: r for n, r in BEST.items() if "U.c" not in n}
    )
    found = read.reading(partly, read.Power(quick))
    assert found["S1"] == not_read(NO_SUCH_FORM) and found["S2"]["word"] == "pass"
    no_word = plant(tmp_path / "no_word")
    named = {"best_rule": dict(BEST, **{"L.all": 7})}
    (no_word / "rules" / "rules.json").write_text(json.dumps(named))
    found = read.reading(no_word, read.Power(quick))
    assert found["S1"] == found["S2"] == not_read(NO_SUCH_FORM)
    assert found["S2x"]["word"] == "no pass and no fail"
    # a rule that is named and has no score: no test holds, and the row has its word
    unscored = plant(tmp_path / "unscored", best=dict(BEST, **{"L.all": "rule9"}))
    held = json.loads((unscored / "scores.json").read_text())
    del held["rules"]["main"]["rule9_L.all"]
    (unscored / "scores.json").write_text(json.dumps(held))
    found = read.reading(unscored, read.Power(quick))
    assert found["S1"]["word"] == "not decided"
    assert found["S1"]["comparisons"]["R-rule.L.all"]["d"] == [None, None, None]
    assert found["S1"]["comparisons"]["R-rule.L.all"]["second"] == "rule9_L.all"


def test_a_file_that_is_missing_where_a_rule_says_what_follows_follows_that_rule(
    tmp_path: Path,
) -> None:
    # without trained_out.json no arm has an entry: no key holds a word of the reading
    folder = plant(tmp_path / "a")
    (folder / "trained_out.json").unlink()
    found = read.reading(folder, read.Power(quick))
    assert set(words(found).values()) == {"trained out: not checked"}
    assert found["S4"]["extra"]["word_with_thresholds_from_eye_6006"] == (
        "trained out: not checked"
    )
    assert (
        found["S4-K"]["extra"]["wiring"]
        == found["S4-K"]["extra"]["depth"]
        == ("trained out: not checked")
    )
    assert (
        found["S3"]["extra"]["pass_earned_in"] == []
        and found["S3"]["extra"]["shortcut"] is None
    )
    assert all(entry["word_on_five_seeds"] is None for entry in found.values())
    assert found["S5"]["trained_out"]["2D-P"] == {"at_2000": None, "at_4000": None}
    # with STEP_11_ENDED and no scores of step 11, or none that can be read: no five seeds
    for text in (None, "not JSON"):
        more = {name: {"L.all": [0.7, 0.7], "U.all": [0.5, 0.5]} for name in ("R", "N")}
        later = plant(tmp_path / f"later_{text}", scores=OPEN_S4, step_11=more)
        (later / "scores_step_11.json").unlink()
        if text is not None:
            (later / "scores_step_11.json").write_text(text)
        s4 = read.reading(later, read.Power(quick))["S4"]
        assert s4["word"] == "not decided" and s4["comparisons_on_five_seeds"] is None
        assert s4["seeds_3_and_4"] == {"called": True, "arms": ["R", "N"], "trained": False}


def test_a_row_whose_reading_ends_in_an_error_says_so_in_the_fixed_words(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    def breaks(*_: Any) -> dict[str, Any]:
        raise KeyError("a name that the record does not have")

    row = dataclasses.replace(read.TABLE["S4"], extra=breaks)
    monkeypatch.setitem(read.TABLE, "S4", row)
    found = read.reading(plant(tmp_path), read.Power(quick))
    assert found["S4"] == not_read(NO_SUCH_FORM)
    assert words(found) == dict(ALL_PASS, S4=None)
    # the text of the error is printed, never written into the row
    printed = capsys.readouterr().out
    assert "S4" in printed and "KeyError" in printed and "a name that the record" in printed
    assert "KeyError" not in json.dumps(found)


def test_a_record_of_another_form_hides_no_other_row(tmp_path: Path) -> None:
    folder = plant(tmp_path)
    held = json.loads((folder / "scores.json").read_text())
    held["runs"]["N_s0"] = "no record"
    held["runs"]["Z_s1"]["own"]["main"] = ["no", "names"]
    held["runs"]["X_s2"]["own"]["main"]["L.all"] = "0.61"
    (folder / "scores.json").write_text(json.dumps(held))
    (folder / "trained_out.json").write_text("not JSON")
    found = read.reading(folder, read.Power(quick))
    assert list(found) == list(read.ROWS) and all("word" in entry for entry in found.values())
    (folder / "trained_out.json").write_text(
        json.dumps({"at_2000": {a: {"word": "trained out"} for a in BASE}})
    )
    found = read.reading(folder, read.Power(quick))
    assert found["S1"]["word"] == "pass" and found["S5"]["word"] == "pass"
    assert found["S4"]["comparisons"]["R-N.L.all"]["d"][0] is None
    assert found["S3"]["comparisons"]["R-Z.L.all"]["d"][1] is None
    assert found["S2x"]["comparisons"]["R-X.L.all"]["d"][2] is None


def test_the_reading_reads_the_harness_scorer_and_nothing_of_the_second(
    tmp_path: Path,
) -> None:
    folder = plant(tmp_path)
    first = read.reading(folder, read.Power(quick))
    (folder / "scores_second.json").write_text("not JSON, and never read")
    (folder / "freeze.json").write_text("not JSON, and never read")
    (folder / "step_11.json").write_text("not JSON, and never read")
    assert read.reading(folder, read.Power(quick)) == first


def test_the_command_writes_its_out_file_and_leaves_every_other_file_as_it_was(
    tmp_path: Path,
) -> None:
    def digests(folder: Path, but: Path | None = None) -> dict[str, str]:
        return {
            str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*"))
            if path.is_file() and but not in path.parents
        }

    def fixed_texts() -> dict[str, str]:
        protocol = read.POWER_OF_THE_RULE.parent
        names = ("protocol.md", "addendum_1.md", "addendum_2.md", "power_of_the_rule.py")
        found = {n: hashlib.sha256((protocol / n).read_bytes()).hexdigest() for n in names}
        found["folders"] = str(sorted(p.name for p in protocol.iterdir()))
        return found

    folder = plant(tmp_path / "runs", scores=OPEN_S4)
    (folder / "makings").mkdir()
    out = folder / "makings" / "making_1.json"
    before = digests(folder), digests(HERE, SCRATCH), fixed_texts()
    command = ["/opt/vev/bin/python", "-B", str(HERE / "read.py")]
    ended = subprocess.run(
        command + ["--runs", str(folder), "--out", str(out)],
        cwd=HERE,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert ended.returncode == 0, ended.stderr
    after = digests(folder), digests(HERE, SCRATCH), fixed_texts()
    assert after[0].pop("makings/making_1.json") and after == before
    found = json.loads(out.read_text())
    assert words(found) == dict(ALL_PASS, S4="not decided")
    assert found["S4"]["seeds_3_and_4"]["called"] is True
    # with the frozen helper: sd 0.0153 at the margin 0.02 on three seeds
    caught = found["S4"]["comparisons"]["R-N.L.all"]["caught_nine_in_ten"]
    assert caught == read.Power().caught(
        found["S4"]["comparisons"]["R-N.L.all"]["sd"], 0.02, 3
    )
    assert 0.03 < caught < 0.07


SCRATCH = HERE / "scratch_of_the_tests"


# ---- what the first comparison of the two makings and amendment A26 changed ----------------


def below_r(score: str, d: list[float]) -> list[float]:
    """The scores of an arm that lies below R's planted ones by d, seed by seed."""
    return [round(r - x, 6) for r, x in zip(BASE["R"][score], d)]


def test_a_row_that_fails_by_the_other_reading_of_a_place_calls_no_seeds(
    tmp_path: Path,
) -> None:
    # A26 (1). S4 and "the size": R less N in L is -0.019, -0.019, 0.002 (sd 0.0121)
    by_size = {
        "N": {
            "L.all": below_r("L.all", [-0.019, -0.019, 0.002]),
            "U.all": below_r("U.all", [0.015, 0.016, 0.017]),
        }
    }
    # seeds 3 and 4 by which five seeds would pass: R less N in U is 0.03 twice
    more = {
        "R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]},
        "N": {"L.all": [0.74, 0.75], "U.all": [0.50, 0.51]},
    }
    s4 = given(tmp_path / "a", scores=by_size, step_11=more)["S4"]
    of_l = s4["comparisons"]["R-N.L.all"]
    assert of_l["not_decided"] is True and of_l["sd"] > 0.01
    assert s4["word"] == s4["word_on_three_seeds"] == "not decided"
    assert s4["word_on_five_seeds"] == "pass"
    assert s4["two_readings"] == [{"place": "within_size", "word": "fail"}]
    assert s4["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    assert not {"seeds_3_and_4_are_called", "decided_on_five_seeds"} & set(s4["sentences"])
    assert "S4.pass.the_eye_model_helps_to_find_lumen" not in s4["sentences"]
    # S5 and the first form of K2: the three labels and K2 stay, K2 without the largest
    # vessel is -0.02, 0.01, 0.04 (sd 0.03)
    flat = {label: below_r(label, one(0.019)) for label in read.LABELS}
    flat["K2"] = below_r("K2", [0.0, 0.005, 0.01])
    flat["K2.without_largest"] = below_r("K2.without_largest", [-0.02, 0.01, 0.04])
    found = given(tmp_path / "b", scores={"2D-V": flat})
    s5 = found["S5"]
    assert s5["comparisons"]["R-2D-V.K2.without_largest"]["sd"] == pytest.approx(0.03)
    assert s5["word"] == "not decided"
    assert s5["two_readings"] == [{"place": "S5_fail_K2_first_form", "word": "fail"}]
    assert s5["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    # the depth half of S4-K reads the same difference, has one reading, and calls
    assert found["S4-K"]["seeds_3_and_4"]["called"] is True
    # S2 and the score without a ceiling: H counts above R in L, where H is no ceiling;
    # in U, where it is one, H less R is 0.00, 0.07, 0.10
    planted = {"H": {"L.all": [0.78, 0.79, 0.80], "U.all": [0.50, 0.58, 0.62]}}
    s2 = given(tmp_path / "c", rules={"L.all": 0.76}, scores=planted)["S2"]
    assert s2["extra"]["word_of_the_score"] == {
        "L": "not read: H is no ceiling",
        "U": "not decided",
    }
    assert s2["comparisons"]["H-R.U.all"]["sd"] > 0.025
    assert s2["word"] == "not decided" and s2["seeds_3_and_4"]["called"] is False
    assert s2["two_readings"] == [{"place": "S2_fail_without_ceiling", "word": "fail"}]


def test_the_two_places_of_within_are_also_read_the_other_way_together(
    tmp_path: Path,
) -> None:
    # A26 (1). R less N in L is -0.02, -0.02, 0.005: within only with the ends and by the
    # size of the sum at once (sd 0.0144); in U it is within by every reading
    both = {
        "N": {
            "L.all": below_r("L.all", [-0.02, -0.02, 0.005]),
            "U.all": below_r("U.all", [0.001, 0.002, 0.003]),
        }
    }
    s4 = given(tmp_path / "a", scores=both)["S4"]
    assert s4["word"] == "not decided" and s4["comparisons"]["R-N.L.all"]["sd"] > 0.01
    assert s4["two_readings"] == [{"place": "within_ends+within_size", "word": "fail"}]
    assert s4["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    # a place that changes the word by itself is listed alone, without the pair
    ends = {"N": {"L.all": below_r("L.all", one(0.02)), "U.all": [0.495, 0.50, 0.515]}}
    alone = given(tmp_path / "b", scores=ends)["S4"]
    assert alone["two_readings"] == [{"place": "within_ends", "word": "fail"}]
    # the arithmetic of the two together
    d, mean, variance = stats(["-0.02", "-0.02", "0.005"])
    b = F("0.02")
    assert not read.within_of_nought(d, mean, variance, b, with_the_ends=True)
    assert not read.within_of_nought(d, mean, variance, b, size_of_the_sum=True)
    assert read.within_of_nought(
        d, mean, variance, b, with_the_ends=True, size_of_the_sum=True
    )


def k2_below(of_r: dict[str, list[float]], d: dict[str, list[float]]) -> dict[str, list]:
    return {form: [round(r - x, 6) for r, x in zip(of_r[form], d[form])] for form in d}


def s4k_on_five_seeds(
    folder: Path, wiring: dict, depth: dict, wiring_later: dict, depth_later: dict
) -> dict[str, Any]:
    """S4-K where R less N (wiring) and R less 2D-V (depth) in K2 are planted on seeds 0
    to 2 and on seeds 3 and 4, each as {form: the d_i}."""
    r_later = {"K2": [0.83, 0.84], "K2.without_largest": [0.73, 0.74]}
    lumen = {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]}
    scores = {"N": k2_below(BASE["R"], wiring), "2D-V": k2_below(BASE["R"], depth)}
    more = {
        "R": dict(lumen, **r_later),
        "N": dict(lumen, **k2_below(r_later, wiring_later)),
        "2D-V": k2_below(r_later, depth_later),
    }
    return given(folder, scores=scores, step_11=more)["S4-K"]


def both_forms(d: list[float]) -> dict[str, list[float]]:
    return {"K2": d, "K2.without_largest": d}


OTHERWISE = "S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds"


def test_s4k_on_five_seeds_takes_the_harder_word_half_by_half(tmp_path: Path) -> None:
    # A26 (2). The depth half calls (0.00, 0.02, 0.04); the wiring half does not (0.03,
    # 0.035, 0.04, sd 0.005) and would pass on five seeds (0.08 twice)
    first = s4k_on_five_seeds(
        tmp_path / "a",
        both_forms([0.03, 0.035, 0.04]),
        both_forms([0.0, 0.02, 0.04]),
        both_forms([0.08, 0.08]),
        both_forms([0.02, 0.02]),
    )
    assert first["seeds_3_and_4"] == {
        "called": True,
        "arms": ["R", "N", "2D-V"],
        "trained": True,
    }
    assert first["comparisons_on_five_seeds"]["R-N.K2"]["counts_at_plus_margin"] is True
    assert first["word_on_three_seeds"] == "wiring: not decided; depth: not decided"
    assert first["word_on_five_seeds"] == "wiring: pass; depth: not decided"
    assert first["word"] == "wiring: not decided; depth: not decided"
    assert first["extra"]["wiring"] == first["extra"]["depth"] == "not decided"
    assert OTHERWISE in first["sentences"] and "decided_on_five_seeds" in first["sentences"]
    assert "S4-K.wiring.pass.a_cue_for_artery_and_vein" not in first["sentences"]
    # the other way round: the wiring half calls; the depth half passed on three seeds
    # and does not on five
    wiring = {"K2": [0.02, 0.06, 0.10], "K2.without_largest": [0.06, 0.07, 0.08]}
    depth = {"K2": [0.05, 0.05, 0.04], "K2.without_largest": [0.04, 0.05, 0.03]}
    wiring_later = {"K2": [0.10, 0.10], "K2.without_largest": [0.07, 0.07]}
    second = s4k_on_five_seeds(
        tmp_path / "b", wiring, depth, wiring_later, both_forms([-0.12, -0.12])
    )
    assert second["word_on_three_seeds"] == "wiring: not decided; depth: pass"
    assert second["word_on_five_seeds"] == "wiring: pass; depth: not decided"
    assert second["word"] == "wiring: pass; depth: not decided"
    assert second["extra"]["wiring"] == "pass" and second["extra"]["depth"] == "not decided"
    assert OTHERWISE in second["sentences"]
    assert "S4-K.wiring.pass.a_cue_for_artery_and_vein" in second["sentences"]
    assert "S4-K.depth.pass.depth_helps" not in second["sentences"]
    assert second["sentences"].index("S4-K.wiring.pass.a_cue_for_artery_and_vein") < (
        second["sentences"].index(OTHERWISE)
    )
    # a half that did not call and reads the same on five seeds keeps its word
    kept = s4k_on_five_seeds(
        tmp_path / "c",
        wiring,
        depth,
        wiring_later,
        {"K2": [0.05, 0.05], "K2.without_largest": [0.04, 0.04]},
    )
    assert kept["word"] == kept["word_on_five_seeds"] == "wiring: pass; depth: pass"
    assert OTHERWISE not in kept["sentences"] and "decided_on_five_seeds" in kept["sentences"]
    # both halves call: both take the word of five seeds
    open_depth = {"K2": [0.01, 0.03, 0.05], "K2.without_largest": [0.04, 0.05, 0.03]}
    both = s4k_on_five_seeds(
        tmp_path / "d", wiring, open_depth, wiring_later, both_forms([0.04, 0.04])
    )
    assert both["word_on_three_seeds"] == "wiring: not decided; depth: not decided"
    assert both["word"] == both["word_on_five_seeds"] == "wiring: pass; depth: pass"
    assert OTHERWISE not in both["sentences"]


def test_a_score_of_s2_that_is_not_read_calls_no_seeds(tmp_path: Path) -> None:
    # A26 (3). H less the best rule in L is 0.03, 0.04, 0.05: no ceiling. H less R in L is
    # -0.012, 0.008, 0.040 (sd 0.026): neither counts nor stays. In U H is a ceiling and stays
    planted = {
        "H": {"L.all": [0.53, 0.54, 0.55]},
        "R": {"L.all": [0.542, 0.532, 0.51], "U.all": [0.50, 0.50, 0.50]},
    }
    s2 = given(tmp_path / "a", scores=planted)["S2"]
    of_l = s2["comparisons"]["H-R.L.all"]
    assert of_l["not_decided"] is True and of_l["sd"] > 0.025
    assert s2["extra"]["word_of_the_score"] == {
        "L": "not read: H is no ceiling",
        "U": "stays",
    }
    assert s2["word"] == "not decided" and s2["two_readings"] == []
    assert s2["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    # the same spread in a score where H is a ceiling calls
    ceiling = given(tmp_path / "b", rules={"L.all": 0.40}, scores=planted)["S2"]
    assert ceiling["extra"]["word_of_the_score"]["L"] == "not decided"
    assert ceiling["seeds_3_and_4"] == {"called": True, "arms": ["H", "R"], "trained": False}


def test_no_test_is_made_on_two_or_four_d(tmp_path: Path) -> None:
    # A26 (4); protocol 12.7. Without the run of N's seed 2, and without a cut: R less N
    # in L is 0.05 twice, which would count on two seeds
    found = given(tmp_path / "a", without=("N_s2",))
    c = found["S4"]["comparisons"]["R-N.L.all"]
    assert c["n"] == 2 and c["d"] == pytest.approx([0.05, 0.05])
    assert c["mean"] == pytest.approx(0.05) and c["sd"] == 0.0
    assert c["counts_at_plus_margin"] is False and c["counts_at_minus_margin"] is False
    assert c["stays_at_or_below_bound"] is False and c["within_bound_of_0"] is False
    assert c["not_decided"] is True and c["caught_nine_in_ten"] is None
    assert c["rows"]["wide"]["mean"] == pytest.approx(0.05)
    assert found["S4"]["word"] == "not decided"
    assert found["S4"]["seeds_3_and_4"]["called"] is False
    assert found["S4-K"]["word"] == "wiring: not decided; depth: pass"
    assert words(found) == dict(
        ALL_PASS, S4="not decided", **{"S4-K": "wiring: not decided; depth: pass"}
    )
    # four d_i on five seeds, and three of five: no test either
    more = {"R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]}}
    more["N"] = {"L.all": [0.68, 0.69], "U.all": [0.48, 0.49]}
    for number, gone in enumerate((("N_s1",), ("N_s1", "N_s2"))):
        s4 = given(tmp_path / f"five_{number}", step_11=more, without=gone)["S4"]
        on_five = s4["comparisons_on_five_seeds"]["R-N.L.all"]
        assert on_five["n"] == 5 - len(gone) and on_five["mean"] == pytest.approx(0.05)
        assert on_five["sd"] == pytest.approx(0.0, abs=1e-12)
        assert on_five["counts_at_plus_margin"] is False and on_five["not_decided"] is True
        assert on_five["caught_nine_in_ten"] is None
        assert s4["word_on_five_seeds"] == "not decided" and s4["word"] == "not decided"
    # one d_i: its mean, no standard deviation, no test
    lone = given(tmp_path / "one", without=("N_s1", "N_s2"))["S4"]["comparisons"]["R-N.L.all"]
    assert lone["n"] == 1 and lone["mean"] == pytest.approx(0.05) and lone["sd"] is None
    assert lone["counts_at_plus_margin"] is False and lone["caught_nine_in_ten"] is None


def test_each_row_takes_seeds_3_and_4_at_the_steps_it_is_read_at(tmp_path: Path) -> None:
    # A26 (5) and (17). H is late: S1 is read at 4,000 steps and S4 at 2,000; both call
    late = {"R": {"L.capillary": [0.40, 0.50, 0.46]}, "H": {}}
    at_2000 = {
        "R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]},
        "N": {"L.all": [0.69, 0.70], "U.all": [0.525, 0.53]},
    }
    at_4000 = {
        "R": {"L.all": [0.80, 0.81], "L.capillary": [0.47, 0.47], "U.all": [0.53, 0.54]},
        "H": {"L.all": [0.74, 0.75], "U.all": [0.54, 0.55]},
    }
    planted = dict(
        scores=OPEN_S4,
        words={"H": "not trained out"},
        words_4000={"R": "trained out", "H": "trained out"},
        scores_4000=late,
    )
    found = given(tmp_path / "a", step_11=at_2000, step_11_4000=at_4000, **planted)
    s1, s4 = found["S1"], found["S4"]
    assert s1["read_at_steps"] == 4000 and s4["read_at_steps"] == 2000
    assert s1["seeds_3_and_4"] == {"called": True, "arms": ["R", "H"], "trained": True}
    assert s4["seeds_3_and_4"] == {"called": True, "arms": ["R", "N"], "trained": True}
    # S4 finds R_s3 and R_s4 of 2,000 steps: R less N in L is 0.04 twice
    assert s4["comparisons_on_five_seeds"]["R-N.L.all"]["d"][3:] == pytest.approx(
        [0.04, 0.04]
    )
    assert s4["word"] == "pass"
    # S1 finds R_s3_4000 and R_s4_4000: R less the rule in L is 0.30, 0.31
    of_s1 = s1["comparisons_on_five_seeds"]["R-rule.L.all"]
    assert of_s1["n"] == 5 and of_s1["d"][3:] == pytest.approx([0.30, 0.31])
    # runs of other steps are never read as the row's: R at 4,000 steps alone gives S4 no
    # five seeds, and R at 2,000 steps alone gives S1 none
    for number, (short, long) in enumerate((({"N": at_2000["N"]}, at_4000), (at_2000, None))):
        one_step = given(tmp_path / f"b{number}", step_11=short, step_11_4000=long, **planted)
        without = one_step["S4" if long else "S1"]
        assert without["seeds_3_and_4"]["called"] is True
        assert without["seeds_3_and_4"]["trained"] is False
        assert without["comparisons_on_five_seeds"] is None
        assert without["word"] == "not decided"
        assert without["sentences"][-1] == "seeds_3_and_4_are_called"
        assert one_step["S1" if long else "S4"]["seeds_3_and_4"]["trained"] is True


def test_tubes_teach_more_is_said_wherever_n_counts_above_r(tmp_path: Path) -> None:
    # A26 (8). R less N is 0.03 in L (it counts) and -0.03 in U (N counts above R)
    planted = {
        "N": {"L.all": below_r("L.all", one(0.03)), "U.all": below_r("U.all", one(-0.03))}
    }
    s4 = given(tmp_path / "a", scores=planted)["S4"]
    assert s4["comparisons"]["R-N.U.all"]["counts_at_minus_margin"] is True
    assert s4["word"] == "pass" and s4["extra"]["tubes_teach_more"] is True
    assert "S4.pass.the_eye_model_helps_to_find_lumen" in s4["sentences"]
    assert "S4.tubes_teach_more" in s4["sentences"]
    # under a word of the guard the key is read from the differences as before, and its
    # sentence is not carried
    guarded = given(tmp_path / "b", scores=planted, words={"N": "not checked"})["S4"]
    assert guarded["word"] == "trained out: not checked"
    assert guarded["extra"]["tubes_teach_more"] is True
    assert "S4.tubes_teach_more" not in guarded["sentences"]
    assert given(tmp_path / "c")["S4"]["extra"]["tubes_teach_more"] is False


ARMS_OF_THE_ROWS = ("R", "H", "N", "Z", "X", "2D-V")
NOT_OUT = "2D-P_is_not_trained_out"


def test_a_difference_against_2d_p_reads_r_as_the_row_does(tmp_path: Path) -> None:
    # A26 (9). R is late, so every row is read at 4,000 steps. K2 of R is 0.80 to 0.82
    # at 2,000 steps and 0.83 to 0.85 at 4,000; 2D-P, trained out, has 0.81 to 0.83
    late: dict[str, dict] = {arm: {} for arm in ARMS_OF_THE_ROWS}
    late["R"] = {"K2": [0.83, 0.84, 0.85]}
    late["2D-V"] = {"K2": [0.80, 0.81, 0.82]}
    found = given(
        tmp_path,
        scores={"2D-P": {"K2": [0.81, 0.82, 0.83]}},
        words={"R": "not trained out"},
        words_4000={arm: "trained out" for arm in ARMS_OF_THE_ROWS},
        scores_4000=late,
    )
    s5 = found["S5"]
    assert s5["read_at_steps"] == 4000 and s5["word"] == "pass"
    assert s5["comparisons"]["R-2D-V.K2"]["d"] == pytest.approx([0.03] * 3)
    assert s5["comparisons"]["R-2D-P.K2"]["d"] == pytest.approx([0.02] * 3)
    assert s5["comparisons_at_2000_steps"]["R-2D-P.K2"]["d"] == pytest.approx([-0.01] * 3)
    assert "K2" not in s5["extra"]["sign_against_2D-P_differs"]
    # R in its own family is that of the run that the row reads
    own = s5["comparisons"]["R.own_family-2D-P.K2"]
    assert own["n"] == 3 and own["d"] == pytest.approx([-0.01] * 3)
    own_at_2000 = s5["comparisons_at_2000_steps"]["R.own_family-2D-P.K2"]
    assert own_at_2000["d"] == pytest.approx([-0.04] * 3)
    assert found["S4-K"]["comparisons"]["R-2D-P.K2"]["d"] == pytest.approx([0.02] * 3)
    assert found["S4-K"]["extra"]["sign_against_2D-P_differs"] == []
    # 2D-P was trained out at 2,000 steps: its runs of 2,000 steps are read, and it has
    # no word at 4,000
    assert s5["trained_out"]["2D-P"] == {"at_2000": "trained out", "at_4000": None}
    assert NOT_OUT not in s5["sentences"]


def test_2d_p_that_was_trained_again_is_read_at_4000_steps(tmp_path: Path) -> None:
    # A26 (9). 2D-P is not trained out at 2,000 steps: its runs of 4,000 steps are read,
    # beside rows that keep their 2,000 steps. P on "large": 0.70 to 0.72 at 4,000 steps
    planted = dict(
        words={"2D-P": "not trained out"},
        scores_4000={"2D-P": {"P.large": [0.70, 0.71, 0.72]}},
    )
    found = given(tmp_path / "a", words_4000={"2D-P": "trained out"}, **planted)
    assert words(found) == ALL_PASS
    assert all(entry["read_at_steps"] == 2000 for entry in found.values())
    s5 = found["S5"]
    assert s5["comparisons"]["R-2D-P.P.large"]["d"] == pytest.approx([-0.10] * 3)
    assert s5["comparisons"]["R.own_family-2D-P.P.large"]["d"] == pytest.approx([-0.13] * 3)
    assert s5["comparisons_at_2000_steps"] is None
    assert s5["extra"]["sign_against_2D-P_differs"] == ["P.large"]
    for row in ("S4-K", "S5"):
        assert found[row]["trained_out"]["2D-P"] == {
            "at_2000": "not trained out",
            "at_4000": "trained out",
        }
        assert NOT_OUT not in found[row]["sentences"]
    # not trained out at 4,000 steps either: no row loses its word, and S4-K and S5 say so
    still = given(tmp_path / "b", words_4000={"2D-P": "not trained out"}, **planted)
    assert words(still) == ALL_PASS
    assert [row for row, entry in still.items() if NOT_OUT in entry["sentences"]] == [
        "S4-K",
        "S5",
    ]
    # no word at 4,000 steps, and no run of 4,000 steps: said too, and no d_i
    for number, words_4000 in enumerate((None, {"R": "trained out"})):
        none = given(
            tmp_path / f"c{number}", words={"2D-P": "not trained out"}, words_4000=words_4000
        )
        assert NOT_OUT in none["S5"]["sentences"] and NOT_OUT in none["S4-K"]["sentences"]
        assert none["S5"]["comparisons"]["R-2D-P.P.large"]["n"] == 0
        assert none["S5"]["comparisons"]["R.own_family-2D-P.K2"]["n"] == 0
        assert words(none) == ALL_PASS
    # "not checked" at 2,000 steps (the queue writes it after cut 2): said
    assert NOT_OUT in given(tmp_path / "d", words={"2D-P": "not checked"})["S5"]["sentences"]
    # and it is carried under a word of the guard
    guarded = given(tmp_path / "e", words={"R": "not checked", "2D-P": "not checked"})["S5"]
    assert guarded["word"] == "trained out: not checked"
    assert guarded["sentences"] == [
        "S5.the_references_see_4.5_times_the_A-scans",
        "S5.on_about_32_vessels_of_two_eyes",
        NOT_OUT,
    ]


# FORMAT.md, 2.9, as amendment A26 left it: every name, in its order.
SENTENCES_IN_ORDER = [
    "S1.rules_were_set_in_the_held_family",
    "S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold",
    "S1.fail.no_more_than_a_rule_can_read_in_L",
    "S1.fail.no_more_than_a_rule_can_read_in_U",
    "S1.not_decided.has_not_failed",
    "S1.the_held_family_leaves_nothing_to_learn_in_L",
    "S1.the_held_family_leaves_nothing_to_learn_in_U",
    "S2.easier_to_pass_than_in_version_2",
    "S2.rules_were_set_in_the_held_family",
    "S2.pass.a_volume_with_random_physics_may_be_written",
    "S2.fail.no_volume_with_one_fixed_physics",
    "S2.not_decided.as_fail",
    "S2.not_read_H_is_no_ceiling_in_L",
    "S2.not_read_H_is_no_ceiling_in_U",
    "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43",
    "S2x.drawing_the_physics_at_random_bought_nothing",
    "S2x.X_was_cut",
    "S3.the_stack_as_built_is_not_written",
    "S3.pass.taught_on_the_stack_finds_lumen_worse.X_was_taught_a_hard_physics",
    "S3.shortcut",
    "S3.shortcut.for_U_the_second_part_lies_outside_the_mask",
    "S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade",
    "S3.not_decided.loss_of_Z_cannot_be_told_from_one_fixed_physics",
    "S3.not_decided.X_was_cut",
    "S3.X_less_Z_counts.X_was_taught_a_hard_physics",
    "S4.words_by_the_gate",
    "S4.against_short_random_tubes",
    "S4.arm_N_stays_in_stage_R",
    "S4.pass.the_eye_model_helps_to_find_lumen",
    "S4.fail.the_eye_model_is_not_needed_to_find_lumen",
    "S4.tubes_teach_more",
    "S4.depends_on_where_the_threshold_was_set",
    "S4-K.on_about_32_vessels_of_two_eyes",
    "S4-K.the_references_see_4.5_times_the_A-scans",
    "S4-K.wiring.words_by_the_gate",
    "S4-K.wiring.pass.a_cue_for_artery_and_vein",
    "S4-K.wiring.fail.no_cue_beyond_calibre_and_depth",
    "S4-K.depth.pass.depth_helps",
    "S4-K.depth.fail.depth_hurts",
    "S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds",
    "S4-K.2D-P_was_tested_in_the_physics_it_was_taught_in",
    "S5.the_references_see_4.5_times_the_A-scans",
    "S5.on_about_32_vessels_of_two_eyes",
    "S5.pass.a_projection_can_show_what_a_volume_adds",
    "S5.fail.projections_cannot_show_what_a_volume_adds",
    "S5.not_decided.R1_is_read_as_it_falls",
    "S5.2D-P_was_tested_in_the_physics_it_was_taught_in",
    "U.what_it_is_made_of_and_the_share_of_each_band",
    "2D-P_is_not_trained_out",
    "rows_disagree_in_sign",
    "seeds_1_and_2_of_Z_were_cut",
    "seeds_1_and_2_of_N_were_cut",
    "read_at_4000_steps",
    "seeds_3_and_4_are_called",
    "decided_on_five_seeds",
]
# What every row says whatever its word is, under a word of the guard too.
ALWAYS = {
    "S1": ["S1.rules_were_set_in_the_held_family", ABOUT_U],
    "S2": ["S2.easier_to_pass_than_in_version_2", "S2.rules_were_set_in_the_held_family"]
    + [ABOUT_U],
    "S2x": [ABOUT_U],
    "S3": ["S3.the_stack_as_built_is_not_written", ABOUT_U],
    "S4": ["S4.words_by_the_gate", "S4.against_short_random_tubes"]
    + ["S4.arm_N_stays_in_stage_R", ABOUT_U],
    "S4-K": ["S4-K.on_about_32_vessels_of_two_eyes"]
    + ["S4-K.the_references_see_4.5_times_the_A-scans", "S4-K.wiring.words_by_the_gate"],
    "S5": ["S5.the_references_see_4.5_times_the_A-scans"]
    + ["S5.on_about_32_vessels_of_two_eyes"],
}


def test_the_sentences_are_those_of_the_format_in_its_order(tmp_path: Path) -> None:
    # A26 (11): five names that the texts ask; (2) and (9): two more
    assert len(SENTENCES_IN_ORDER) == len(set(SENTENCES_IN_ORDER)) == 55
    planted: list[dict[str, Any]] = [
        {},
        {"cut": 6},
        {"scores": OPEN_S4},
        {"scores": {"N": {"L.capillary": [0.70, 0.71, 0.72]}}, "cut": 2},
        {"rules": {"L.all": 0.72}, "words": {"2D-P": "not checked"}},
    ]
    for number, one_record in enumerate(planted):
        for row, entry in given(tmp_path / str(number), **one_record).items():
            places = [SENTENCES_IN_ORDER.index(name) for name in entry["sentences"]]
            assert places == sorted(set(places)), (row, entry["sentences"])
            assert [name for name in entry["sentences"] if name in ALWAYS[row]] == ALWAYS[row]
    # a word of the guard carries what is said always, and nothing of a word
    guarded = given(tmp_path / "guard", words={"R": "not checked"})
    assert {row: entry["sentences"] for row, entry in guarded.items()} == ALWAYS
    assert given(tmp_path / "plain")["S2x"]["sentences"][-1] == ABOUT_U


def test_x_less_z_counts_is_said_with_its_sentence_where_s3_does_not_pass(
    tmp_path: Path,
) -> None:
    # A26 (11), addendum 1, A.9. In L R less Z is 0.04, 0.05, 0.03 (it does not count)
    # and X less Z is 0.10, 0.09, 0.12 (it counts)
    name = "S3.X_less_Z_counts.X_was_taught_a_hard_physics"
    planted = {"Z": {"L.all": [0.66, 0.66, 0.69]}, "X": {"L.all": [0.76, 0.75, 0.81]}}
    s3 = given(tmp_path / "a", scores=planted)["S3"]
    assert s3["comparisons"]["X-Z.L.all"]["counts_at_plus_margin"] is True
    assert s3["comparisons"]["R-Z.L.all"]["counts_at_plus_margin"] is False
    assert s3["word"] == "not decided" and name in s3["sentences"]
    assert s3["sentences"].index(name) == s3["sentences"].index(ABOUT_U) - 1
    # beside a pass the sentence of the pass says it already
    passed = given(tmp_path / "b")["S3"]
    assert passed["word"] == "pass" and name not in passed["sentences"]
    assert passed["comparisons"]["X-Z.L.all"]["counts_at_plus_margin"] is True
    # a word of the guard carries it no more than any other sentence of a word
    guarded = given(tmp_path / "c", scores=planted, words={"Z": "not checked"})["S3"]
    assert guarded["word"] == "trained out: not checked" and name not in guarded["sentences"]


def test_after_a_cut_of_seeds_the_rows_of_that_arm_are_not_decided_whatever_runs_stand(
    tmp_path: Path,
) -> None:
    # A26 (13); protocol 6. Cut 6, and N is not trained out: the queue trains three seeds
    # of R, N and 2D-V with 4,000 steps, and by their numbers S4 and the wiring half pass
    arms = ("R", "N", "2D-V")
    planted = dict(
        cut=6,
        words={"N": "not trained out"},
        words_4000={arm: "trained out" for arm in arms},
    )
    found = given(tmp_path / "a", scores_4000={arm: {} for arm in arms}, **planted)
    s4, s4k = found["S4"], found["S4-K"]
    assert s4["read_at_steps"] == 4000 and s4["comparisons"]["R-N.L.all"]["n"] == 3
    assert s4["comparisons"]["R-N.L.all"]["counts_at_plus_margin"] is True
    assert s4["comparisons"]["R-N.L.all.eye6006"]["counts_at_plus_margin"] is True
    assert s4["word"] == s4["word_on_three_seeds"] == "not decided"
    assert s4["extra"] == {
        "word_with_thresholds_from_eye_6006": "not decided",
        "depends_on_where_the_threshold_was_set": False,
        "tubes_teach_more": False,
    }
    assert s4k["comparisons"]["R-N.K2"]["counts_at_plus_margin"] is True
    assert s4k["comparisons"]["R-N.K2.without_largest"]["counts_at_plus_margin"] is True
    assert s4k["word"] == s4k["word_on_three_seeds"] == "wiring: not decided; depth: pass"
    assert s4k["extra"]["wiring"] == "not decided" and s4k["extra"]["depth"] == "pass"
    for entry in (s4, s4k):
        assert entry["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
        assert entry["two_readings"] == [] and entry["cut"] == 6
        assert "seeds_1_and_2_of_N_were_cut" in entry["sentences"]
        assert "read_at_4000_steps" in entry["sentences"]
        assert not [
            name for name in entry["sentences"] if ".pass" in name and "wiring" in name
        ]
    assert "S4.pass.the_eye_model_helps_to_find_lumen" not in s4["sentences"]
    assert "S4-K.depth.pass.depth_helps" in s4k["sentences"]
    # no call by the number of the cut, though three seeds stand, the difference is not
    # decided and its spread is above half the margin; nor by the depth half of S4-K
    open_ = {"R": {}, "N": dict(OPEN_S4["N"]), "2D-V": {"K2": [0.78, 0.83, 0.80]}}
    more = {
        "R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]},
        "N": {"L.all": [0.69, 0.70], "U.all": [0.525, 0.53]},
        "2D-V": {},
    }
    called = given(
        tmp_path / "b", scores_4000=open_, step_11=more, step_11_steps=4000, **planted
    )
    of_l = called["S4"]["comparisons"]["R-N.L.all"]
    assert of_l["not_decided"] is True and of_l["sd"] > 0.01
    assert called["S4-K"]["word_on_three_seeds"] == "wiring: not decided; depth: not decided"
    for row in ("S4", "S4-K"):
        assert called[row]["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
        assert "seeds_3_and_4_are_called" not in called[row]["sentences"]
    # on five seeds as on three: the numbers of five seeds would pass S4
    on_five = called["S4"]["comparisons_on_five_seeds"]["R-N.L.all"]
    assert on_five["n"] == 5 and on_five["counts_at_plus_margin"] is True
    assert called["S4"]["word_on_five_seeds"] == "not decided"
    assert called["S4-K"]["word_on_five_seeds"].startswith("wiring: not decided; ")
    # no other word is given for such a row: "within" with its ends would have failed it
    ends = {"R": {}, "2D-V": {}}
    ends["N"] = {"L.all": below_r("L.all", one(0.02)), "U.all": [0.495, 0.50, 0.515]}
    assert given(tmp_path / "c", scores_4000=ends, **planted)["S4"]["two_readings"] == []
    # the guard comes first: its word stays
    guarded = given(tmp_path / "d", cut=6, words={"N": "not checked"})
    assert guarded["S4"]["word"] == guarded["S4-K"]["word"] == "trained out: not checked"
    assert guarded["S4-K"]["extra"]["wiring"] == "trained out: not checked"
    # without a cut the same runs earn their words
    free = given(
        tmp_path / "e", scores_4000={arm: {} for arm in arms}, **dict(planted, cut=0)
    )
    assert (
        free["S4"]["word"] == "pass" and free["S4-K"]["word"] == "wiring: pass; depth: pass"
    )


def test_after_a_cut_of_the_seeds_of_z_s3_is_not_decided_whatever_runs_stand(
    tmp_path: Path,
) -> None:
    # A26 (13). Cut 5, and Z is not trained out: three seeds of Z stand at 4,000 steps
    planted = dict(
        cut=5,
        words={"Z": "not trained out"},
        words_4000={"R": "trained out", "Z": "trained out"},
    )
    # R less Z stays in L and in U: without the cut that is a fail
    near = {"R": {}, "Z": {"L.all": [0.69, 0.70, 0.71], "U.all": [0.49, 0.50, 0.51]}}
    stays = given(tmp_path / "a", scores_4000=near, **planted)["S3"]
    assert stays["read_at_steps"] == 4000
    for score in ("L", "U"):
        assert stays["comparisons"][f"R-Z.{score}.all"]["n"] == 3
        assert stays["comparisons"][f"R-Z.{score}.all"]["stays_at_or_below_bound"] is True
    assert stays["word"] == stays["word_on_three_seeds"] == "not decided"
    assert "S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade" not in (
        stays["sentences"]
    )
    assert "seeds_1_and_2_of_Z_were_cut" in stays["sentences"]
    assert stays["seeds_3_and_4"]["called"] is False
    # R less Z counts: "not decided", not "not decided: X was cut"
    counts = given(tmp_path / "b", scores_4000={"R": {}, "Z": {}}, **planted)["S3"]
    assert counts["comparisons"]["R-Z.L.all"]["counts_at_plus_margin"] is True
    assert counts["word"] == "not decided"
    assert counts["extra"] == {
        "pass_earned_in": [],
        "shortcut": None,
        "z_loss_not_told": False,
        "x_was_cut": True,
    }
    assert "S3.not_decided.X_was_cut" not in counts["sentences"]
    # at cut 3 and 4 the same runs still earn the words of addendum 1, A.9
    at_3 = dict(planted, cut=3)
    assert given(tmp_path / "c", scores_4000=near, **at_3)["S3"]["word"] == "fail"
    assert given(tmp_path / "d", scores_4000={"R": {}, "Z": {}}, **at_3)["S3"]["word"] == (
        "not decided: X was cut"
    )
    # S4 reads no arm whose seeds cut 5 took
    assert given(tmp_path / "e", cut=5)["S4"]["word"] == "pass"


def test_a_difference_without_seeds_keeps_the_recall_of_its_rule(tmp_path: Path) -> None:
    # A26 (16): the rule's one number; no test can be made, so "not decided" is true
    found = given(tmp_path, without=("H_s0", "H_s1", "H_s2"))
    against_the_rule = found["S1"]["comparisons"]["H-rule.L.all"]
    assert against_the_rule["n"] == 0 and against_the_rule["d"] == []
    assert against_the_rule["mean"] is None and against_the_rule["sd"] is None
    assert against_the_rule["rows"]["all"] == {
        "recall_first": None,
        "recall_second": pytest.approx(0.53),
    }
    assert against_the_rule["not_decided"] is True
    # it has no bound: "stays" and "within" are null
    assert against_the_rule["stays_at_or_below_bound"] is None
    assert against_the_rule["within_bound_of_0"] is None
    # a difference with a bound: both are false
    of_two_arms = found["S2"]["comparisons"]["H-R.L.all"]
    assert of_two_arms["n"] == 0 and of_two_arms["not_decided"] is True
    assert of_two_arms["stays_at_or_below_bound"] is False
    assert of_two_arms["within_bound_of_0"] is False
    assert of_two_arms["caught_nine_in_ten"] is None
    # the pass of S1 reads R against the rules alone; S2 reads H
    assert found["S1"]["word"] == "pass" and found["S2"]["word"] == "not decided"
