"""Tests of the reading of experiment 3D-1: every word of every row, every guard and
every edge, from numbers that are planted here. No record of the queue is read."""

from __future__ import annotations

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
    cut: int | None = 0,
    best: dict | None = None,
) -> Path:
    """A made-up runs directory with planted numbers, in the layout that a reading reads."""
    folder.mkdir(parents=True, exist_ok=True)
    table = merged(BASE, scores)
    runs: dict[str, Any] = {}
    cut_now = cut or 0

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
    if step_11 is not None:
        later: dict[str, Any] = {}
        for arm, lists in step_11.items():
            for seed in (3, 4):
                given = {score: values[seed - 3] for score, values in lists.items()}
                name = f"{arm}_s{seed}" + (
                    "" if step_11_steps == 2000 else f"_{step_11_steps}"
                )
                later[name] = {"own": part_of(arm, main_of(arm, given), True)}
                if arm == "N":
                    later[name]["eye6006"] = part_of(arm, main_of(arm, given), True)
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
        "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43"
    ]
    near = {"X": {"L.all": [0.695, 0.70, 0.715], "U.all": [0.495, 0.50, 0.515]}}
    both = given(tmp_path / "b", scores=near)["S2x"]
    assert both["word"] == "no pass and no fail"
    assert both["extra"] == {"counts_in": [], "within_in": ["L", "U"], "x_was_cut": False}
    assert both["sentences"] == ["S2x.drawing_the_physics_at_random_bought_nothing"]
    assert both["seeds_3_and_4"]["called"] is False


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
    assert still["S2x"]["sentences"] == ["S2x.X_was_cut"]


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
        assert entry["sentences"] == ["S1.rules_were_set_in_the_held_family"]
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


def test_2d_p_is_an_arm_of_no_row_and_stands_beside_at_2000_steps(tmp_path: Path) -> None:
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
            wanted = c["sd"] is not None and not c["counts_at_plus_margin"]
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
    digest = hashlib.sha256(read.POWER_OF_THE_RULE.read_bytes()).hexdigest()
    assert digest == read.POWER_OF_THE_RULE_SHA256


def test_a_helper_that_is_not_the_frozen_one_gives_no_number(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = tmp_path / "power_of_the_rule.py"
    other.write_text("def caught_nine_in_ten(spread, margin, n):\n    return 0.0\n")
    monkeypatch.setattr(read, "POWER_OF_THE_RULE", other)
    assert read.frozen_helper() is None
    found = read.reading(plant(tmp_path / "runs"))
    assert words(found) == ALL_PASS
    for entry in found.values():
        assert all(c["caught_nine_in_ten"] is None for c in entry["comparisons"].values())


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
        assert list(entry["trained_out"]) == list(read.TABLE[row].arms)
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
    assert list(found["S5"]["extra"]) == [
        "passes_on",
        "stays_on",
        "sign_against_2D-P_differs",
        "every_pixel_marked",
    ]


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


def test_records_that_lack_a_file_give_words_and_no_error(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    found = read.reading(empty, read.Power(quick))
    assert set(words(found).values()) == {"trained out: not checked"}
    assert found["S1"]["cut"] is None and found["S1"]["comparisons"]["R-rule.L.all"]["n"] == 0
    assert found["S1"]["comparisons"]["R-rule.L.all"]["second"] is None
    no_scores = plant(tmp_path / "a")
    (no_scores / "scores.json").unlink()
    assert words(read.reading(no_scores, read.Power(quick))) == dict(
        ALL_PASS,
        S1="not decided",
        S2="not decided",
        S3="not decided",
        S4="not decided",
        **{"S4-K": "wiring: not decided; depth: not decided", "S5": "not decided"},
    )
    no_rules = plant(tmp_path / "b")
    (no_rules / "rules" / "rules.json").unlink()
    without = read.reading(no_rules, read.Power(quick))
    assert words(without) == dict(ALL_PASS, S1="not decided", S2="not decided")
    assert without["S1"]["comparisons"]["R-rule.L.all"]["d"] == [None, None, None]
    assert without["S1"]["extra"]["best_rule"]["L.all"] is None
    no_cut = read.reading(plant(tmp_path / "c", cut=None), read.Power(quick))
    assert words(no_cut) == ALL_PASS and no_cut["S5"]["cut"] is None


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
