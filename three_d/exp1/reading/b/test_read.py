"""Tests of the reading of experiment 3D-1: every word of every row from planted numbers.

    /opt/vev/bin/python -B -m pytest -p no:cacheprovider test_read.py

Every number here is planted; no record of the queue is read. The records are built in
memory. Some tests write a made-up runs directory into ``tried/`` beside this file and
remove it again.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
import os
import py_compile
import shutil
import subprocess
import sys
import types
from fractions import Fraction as F
from pathlib import Path
from typing import Any

import pytest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import read  # noqa: E402

# Planted scores, seeds 0 to 2: with them every row passes.
PLANTED: dict[str, dict[str, list[float]]] = {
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
        "e.L": [0.05, 0.06, 0.07],
        "e.U": [0.03, 0.04, 0.05],
        "area_under_precision_recall.once": [0.70, 0.71, 0.72],
    },
    "H": {"L.all": [0.72, 0.73, 0.74], "U.all": [0.52, 0.53, 0.54]},
    "X": {
        "L.all": [0.60, 0.61, 0.62],
        "U.all": [0.495, 0.505, 0.515],
        "e.L": [0.10, 0.11, 0.12],
        "e.U": [0.08, 0.09, 0.10],
    },
    "Z": {
        "L.all": [0.50, 0.51, 0.52],
        "U.all": [0.49, 0.50, 0.51],
        "e.L": [0.30, 0.32, 0.34],
        "e.U": [0.20, 0.22, 0.24],
    },
    "N": {
        "L.all": [0.60, 0.61, 0.62],
        "U.all": [0.49, 0.50, 0.51],
        "K2": [0.70, 0.71, 0.72],
        "K2.without_largest": [0.60, 0.61, 0.62],
        "area_under_precision_recall.once": [0.60, 0.61, 0.62],
    },
    "2D-V": {
        "K2": [0.75, 0.76, 0.77],
        "K2.without_largest": [0.65, 0.66, 0.67],
        "P.lumen": [0.89, 0.90, 0.91],
        "P.large": [0.55, 0.56, 0.57],
        "P.capillary": [0.79, 0.80, 0.81],
    },
    "2D-P": {
        "K2": [0.76, 0.77, 0.78],
        "K2.without_largest": [0.66, 0.67, 0.68],
        "P.lumen": [0.885, 0.895, 0.905],
        "P.large": [0.56, 0.57, 0.58],
        "P.capillary": [0.785, 0.795, 0.805],
    },
}
N_EYE_6006 = {"L.all": [0.61, 0.62, 0.63], "U.all": [0.50, 0.51, 0.52]}
BEST = {"L.all": "rule7", "L.capillary": "rule6", "U.all": "rule7", "U.capillary": "rule3"}
RULE_SCORE = {"L.all": 0.55, "L.capillary": 0.45, "U.all": 0.35, "U.capillary": 0.25}
ARMS_3D = ("R", "H", "X", "Z", "N")
U_SAYS = "U.what_it_is_made_of_and_the_share_of_each_band"
ALL_ARMS = ARMS_3D + ("2D-V", "2D-P")


def main_of(arm: str, given: dict[str, float]) -> dict[str, float]:
    """The scores of one run from the planted ones, with rows, recalls and what stands
    beside; numbers that the tests do not plant are fixed."""
    found: dict[str, float] = dict(given)
    if arm in ARMS_3D:
        for lumen in ("L", "U"):
            found.setdefault(f"{lumen}.capillary", 0.3)
            found[f"{lumen}.wide"] = 0.9
            for row in ("all", "wide", "capillary"):
                found[f"{lumen}.{row}.recall"] = 0.5
        found.setdefault("e.L", 0.01)
        found.setdefault("e.U", 0.01)
        found.setdefault("area_under_precision_recall.once", 0.5)
    found.setdefault("K2", 0.5)
    found.setdefault("K2.without_largest", 0.4)
    for name in ("P.lumen", "P.large", "P.capillary"):
        found.setdefault(name, 0.3)
        found[f"{name}.every_pixel_marked"] = 0.2
    found.update(
        {
            "runs.artery": 17.0,
            "runs.vein": 15.0,
            "largest_run_share.artery": 0.31,
            "largest_run_share.vein": 0.27,
        }
    )
    return found


def part_of(arm: str, given: dict[str, float]) -> dict[str, Any]:
    main = main_of(arm, given)
    first = "picture" if arm == "2D-P" else "held"
    per_volume = {
        f"{first}_field{eye}_q{q}.npz": dict(main) for eye in (6007, 6008) for q in range(6)
    }
    return {"main": main, "own_family": dict(main), "per_volume": per_volume}


def plant(
    changed: dict[str, dict[str, list[float]]] | None = None,
    eye_6006: dict[str, list[float]] | None = None,
    rules: dict[str, float] | None = None,
    cut: int | None = 0,
    words: dict[str, str] | None = None,
    words_4000: dict[str, str] | None = None,
    at_4000: dict[str, dict[str, list[float]]] | None = None,
    later: dict[str, dict[str, list[float]]] | None = None,
    later_steps: int = 2000,
    leave_out: tuple[str, ...] = (),
    later_4000: dict[str, dict[str, list[float]]] | None = None,
) -> read.Records:
    """Records in memory: the planted scores with what a test changes. ``at_4000`` gives
    arms a second set of runs with 4,000 steps; ``later`` gives arms seeds 3 and 4, and
    ``later_4000`` seeds 3 and 4 with 4,000 steps beside them."""
    scores = copy.deepcopy(PLANTED)
    for arm, lists in (changed or {}).items():
        scores[arm].update(lists)
    six = dict(N_EYE_6006, **(eye_6006 or {}))
    runs: dict[str, Any] = {}

    def add(into: dict[str, Any], arm: str, seed: int, steps: int, lists: Any) -> None:
        index = seed if seed < 3 else seed - 3
        sets = {"own": part_of(arm, {k: v[index] for k, v in lists.items()})}
        if arm == "N":
            with_six = dict(lists, **{k: v for k, v in six.items() if len(v) > index})
            sets["eye6006"] = part_of(arm, {k: v[index] for k, v in with_six.items()})
        into[read.run_name(arm, seed, steps)] = sets

    for arm in ALL_ARMS:
        for seed in range(3):
            if read.run_name(arm, seed, 2000) not in leave_out and arm not in leave_out:
                add(runs, arm, seed, 2000, scores[arm])
    for arm, lists in (at_4000 or {}).items():
        for seed in range(3):
            add(runs, arm, seed, 4000, dict(scores[arm], **lists))
    rule_scores = dict(RULE_SCORE, **(rules or {}))
    rules_main = {}
    for number, best in BEST.items():
        lumen = number.split(".")[0]
        entry = {f"{lumen}.all": 0.2, f"{lumen}.wide": 0.3, f"{lumen}.capillary": 0.1}
        entry.update({f"{lumen}.{row}.recall": 0.4 for row in ("all", "wide", "capillary")})
        entry[number] = rule_scores[number]
        rules_main[f"{best}_{number}"] = entry
    # A rule that scores higher on the test eyes and is not the best rule of the search.
    rules_main["rule1_L.all"] = {"L.all": 0.99}
    held: dict[str, Any] = {
        "at_2000": {arm: {"word": "trained out"} for arm in ALL_ARMS + ("R0",)},
        "line": 0.95,
    }
    for arm, word in (words or {}).items():
        if word == "no entry":
            del held["at_2000"][arm]
        else:
            held["at_2000"][arm] = {"word": word}
    if words_4000 is not None:
        held["at_4000"] = {arm: {"word": word} for arm, word in words_4000.items()}
    step_11: dict[str, Any] = {}
    for arm, lists in (later or {}).items():
        for seed in (3, 4):
            add(step_11, arm, seed, later_steps, dict(scores[arm], **lists))
    for arm, lists in (later_4000 or {}).items():
        for seed in (3, 4):
            add(step_11, arm, seed, 4000, dict(scores[arm], **lists))
    ended = later is not None or later_4000 is not None
    return read.Records(
        scores={"runs": runs, "rules": {"main": rules_main}},
        rules={"best_rule": dict(BEST)},
        trained_out=held,
        test_eyes_begun={"cut": cut},
        scores_step_11={"runs": step_11, "rules": {}} if ended else None,
        step_11_ended=ended,
    )


def row(name: str, **planted: Any) -> dict[str, Any]:
    return read.row_of(name, plant(**planted))


def fractions(*values: str) -> list[F]:
    return [F(v) for v in values]


# --- the three words ---------------------------------------------------------------------


def test_counts_needs_every_d_above_0_the_mean_above_m_and_above_twice_the_sd() -> None:
    m = F("0.05")
    assert read.counts_at_plus(fractions("0.06", "0.07", "0.08"), m)
    # d = +0.10, -0.06, +0.01 of protocol 5: no pass and no fail on a mean alone
    assert not read.counts_at_plus(fractions("0.10", "-0.06", "0.01"), m)
    assert not read.counts_at_plus(fractions("0.04", "0.05", "0.06"), m)  # mean exactly m
    assert read.counts_at_plus(fractions("0.04", "0.05", "0.061"), F("0.05"))
    assert not read.counts_at_plus(
        fractions("0.02", "0.04", "0.06"), F("0.02")
    )  # mean = 2 sd
    assert read.counts_at_plus(fractions("0.021", "0.04", "0.06"), F("0.02"))
    assert not read.counts_at_plus(fractions("0", "0.2", "0.2"), F(0))  # a d_i of exactly 0
    assert read.counts_at_plus(fractions("0.06", "0.06", "0.06"), m)  # three equal d_i
    assert not read.counts_at_plus(fractions("0.05", "0.05", "0.05"), m)
    assert not read.counts_at_plus(fractions("0.5"), m)  # one seed has no standard deviation
    assert not read.counts_at_plus([], m)


def test_counts_at_plus_0_for_the_rate_e() -> None:
    assert read.counts_at_plus(fractions("0.001", "0.001", "0.001"), F(0))
    assert not read.counts_at_plus(fractions("0.20", "0.01", "0.21"), F(0))  # mean below 2 sd
    assert not read.counts_at_plus(fractions("0", "0", "0"), F(0))


def test_counts_at_minus_is_the_same_with_the_signs_turned() -> None:
    m = F("0.02")
    assert read.counts_at_minus(fractions("-0.03", "-0.04", "-0.05"), m)
    assert not read.counts_at_minus(fractions("-0.01", "-0.02", "-0.03"), m)  # mean at -m
    assert not read.counts_at_minus(fractions("-0.03", "0", "-0.09"), m)
    assert not read.counts_at_minus(fractions("0.03", "0.04", "0.05"), m)


def test_stays_at_or_below_takes_the_ends() -> None:
    b = F("0.02")
    assert read.stays_at_or_below(fractions("0.02", "0.02", "0.02"), b)  # every d_i at b
    assert not read.stays_at_or_below(fractions("0.02", "0.02", "0.021"), b)
    assert read.stays_at_or_below(fractions("0.00", "0.01", "0.00"), b)
    # mean + 2 sd exactly b: d = 0, 0.01, 0.02 has mean 0.01 and sd 0.01 -> 0.03 above b
    assert not read.stays_at_or_below(fractions("0", "0.01", "0.02"), b)
    assert read.stays_at_or_below(fractions("0", "0.01", "0.02"), F("0.03"))
    assert read.stays_at_or_below(fractions("-0.5", "-0.6", "-0.7"), b)  # far below stays
    assert not read.stays_at_or_below(fractions("0.01"), b)


def test_within_is_strict_at_the_ends_and_reads_the_size_of_the_mean() -> None:
    b = F("0.02")
    assert read.within_of_0(fractions("0.005", "0.005", "0.005"), b)
    assert not read.within_of_0(fractions("0.02", "0.02", "0.02"), b)  # at +b: not between
    assert read.within_of_0(fractions("0.02", "0.02", "0.02"), b, with_the_ends=True)
    assert not read.within_of_0(fractions("-0.02", "-0.02", "-0.02"), b)
    assert read.within_of_0(fractions("-0.02", "-0.02", "-0.02"), b, with_the_ends=True)
    # mean -0.011, sd 0.00889: |mean| + 2 sd = 0.0288 above b; |mean + 2 sd| = 0.0068
    d = fractions("-0.018", "-0.014", "-0.001")
    assert not read.within_of_0(d, b)
    assert read.within_of_0(d, b, size_of_the_sum=True)
    assert not read.within_of_0(fractions("0.019", "-0.019", "0.019"), b)
    assert not read.within_of_0(
        fractions("0.019", "-0.019", "0.019"), b, size_of_the_sum=True
    )
    assert not read.within_of_0(fractions("0.001"), b)


def test_a_score_is_the_decimal_number_of_the_record() -> None:
    assert read.number(0.63) - read.number(0.61) == F("0.02")  # not a hair above
    assert 0.63 - 0.61 != 0.02
    assert read.number(float("nan")) is None and read.number(float("inf")) is None
    assert read.number(None) is None and read.number(True) is None
    assert read.number("0.5") is None and read.number(1) == F(1)
    assert read.number(1e-05) == F(1, 100000)


def test_the_spread_that_calls_is_above_half_the_margin() -> None:
    m = F("0.02")
    assert not read.spread_above_half_the_margin(F("0.01") ** 2, m)  # exactly half
    assert read.spread_above_half_the_margin(F("0.0101") ** 2, m)
    assert not read.spread_above_half_the_margin(None, m)


def test_what_a_no_is_worth_is_the_frozen_helper_at_the_measured_spread() -> None:
    # protocol 5: three seeds, spread 0.01: 0.033 at the margin 0.02, 0.058 at 0.05
    assert read.caught_nine_in_ten(0.01, 0.02, 3) == 0.033
    assert read.caught_nine_in_ten(0.01, 0.05, 3) == 0.058
    assert read.caught_nine_in_ten(0.005, 0.02, 5) == 0.023
    assert read.POWER_OF_THE_RULE.name == "power_of_the_rule.py"
    assert read.POWER_OF_THE_RULE.parent.name == "protocol"
    assert "200_000" not in Path(read.__file__).read_text()  # called, not copied


# --- the table as data ---------------------------------------------------------------------


def test_the_margins_and_bounds_of_every_row_are_those_of_the_texts() -> None:
    def of(name: str) -> tuple[str, str | None, str | None, bool]:
        (found,) = [c for cs in read.TABLE.values() for c in cs if c.name == name][:1]
        bound = None if found.bound is None else str(float(found.bound))
        return str(float(found.margin)), bound, found.no, found.calls

    assert of("R-rule.L.capillary") == ("0.05", "0.02", "stays", True)
    assert of("H-rule.U.all") == ("0.05", None, None, False)
    assert of("H-R.L.all") == ("0.05", "0.05", "stays", True)
    assert of("R-X.U.all") == ("0.05", "0.02", "within", False)
    assert of("R-Z.L.all") == ("0.05", "0.02", "stays", True)
    assert of("X-Z.U.all") == ("0.05", "0.02", "stays", True)
    assert of("Z-X.e.L") == ("0.0", None, None, False)
    assert of("Z-R.e.U") == ("0.0", None, None, False)
    assert of("R-N.L.all") == ("0.02", "0.02", "within", True)
    assert of("R-N.U.all.eye6006") == ("0.02", "0.02", "within", False)
    assert of("R-N.K2.without_largest") == ("0.05", "0.02", "stays", True)
    assert of("R-2D-V.K2") == ("0.02", None, None, True)
    assert of("R-2D-P.K2") == ("0.02", None, None, False)
    assert of("R-2D-V.P.large") == ("0.02", "0.02", "stays", True)
    assert of("R.own_family-2D-P.K2") == ("0.02", "0.02", "stays", False)
    assert (
        list(read.TABLE) == list(read.ROWS) == ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"]
    )
    assert [len(read.TABLE[r]) for r in read.ROWS] == [6, 4, 2, 8, 5, 6, 15]
    # 2D-P is read by no rule: no difference against it can call seeds or is an arm of a row
    assert not any(c.calls for cs in read.TABLE.values() for c in cs if c.beside)
    assert all("2D-P" not in arms and "R0" not in arms for arms in read.ARMS_OF.values())


def test_the_arms_of_a_reading_are_those_of_addendum_2() -> None:
    assert read.ARMS_OF == {
        "S1": ("R", "H"),
        "S2": ("H", "R"),
        "S2x": ("R", "X"),
        "S3": ("R", "Z", "X"),
        "S4": ("R", "N"),
        "S4-K": ("R", "N", "2D-V"),
        "S5": ("R", "2D-V"),
    }


# --- a comparison ------------------------------------------------------------------------


def test_a_comparison_gives_d_mean_sd_and_every_test() -> None:
    found = row("S4")["comparisons"]["R-N.L.all"]
    assert list(found)[:15] == [
        "first",
        "second",
        "score",
        "margin",
        "bound",
        "n",
        "d",
        "mean",
        "sd",
        "counts_at_plus_margin",
        "counts_at_minus_margin",
        "stays_at_or_below_bound",
        "within_bound_of_0",
        "not_decided",
        "caught_nine_in_ten",
    ]
    assert (found["first"], found["second"], found["score"]) == ("R", "N", "L.all")
    assert (found["margin"], found["bound"], found["n"]) == (0.02, 0.02, 3)
    assert found["d"] == [0.1, 0.1, 0.1] and found["mean"] == 0.1 and found["sd"] == 0.0
    assert found["counts_at_plus_margin"] is True and found["not_decided"] is False
    assert found["caught_nine_in_ten"] is None  # it counts: nothing was missed
    assert set(found["rows"]) == {"all", "wide", "capillary"}
    assert found["rows"]["wide"] == {"mean": 0.0, "recall_first": 0.5, "recall_second": 0.5}
    assert found["rows_disagree_in_sign"] is False


def test_a_no_stands_with_what_it_would_have_caught() -> None:
    found = row("S2")["comparisons"]["H-R.L.all"]
    assert found["d"] == [0.02, 0.02, 0.02] and found["stays_at_or_below_bound"] is True
    # at a spread of 0 the helper's own floating point decides between 0.05 and 0.051
    assert found["sd"] == 0.0
    assert found["caught_nine_in_ten"] == read.caught_nine_in_ten(0.0, 0.05, 3)
    assert found["caught_nine_in_ten"] in (0.05, 0.051)
    found = row("S3")["comparisons"]["Z-X.e.L"]
    assert found["margin"] == 0.0 and found["bound"] is None
    assert found["stays_at_or_below_bound"] is None and found["within_bound_of_0"] is None


def test_against_a_rule_it_is_the_best_rule_of_the_search_and_its_one_score() -> None:
    found = row("S1")["comparisons"]
    assert found["R-rule.L.all"]["second"] == "rule7_L.all"  # not rule 1, which scores 0.99
    assert found["R-rule.L.capillary"]["second"] == "rule6_L.capillary"
    assert found["R-rule.U.capillary"]["second"] == "rule3_U.capillary"
    assert found["R-rule.L.all"]["d"] == pytest.approx([0.15, 0.16, 0.17], abs=1e-12)
    assert found["R-rule.L.all"]["rows"]["all"]["recall_second"] == 0.4
    assert "rows" not in found["R-rule.L.capillary"]


def test_a_score_that_is_no_number_in_one_seed_holds_no_test() -> None:
    nan = float("nan")
    found = row("S3", changed={"Z": {"L.all": [0.50, nan, 0.52]}})
    held = found["comparisons"]["R-Z.L.all"]
    assert held["n"] == 3 and held["d"][1] is None and held["d"][0] == pytest.approx(0.2)
    assert held["mean"] is None and held["sd"] is None and held["caught_nine_in_ten"] is None
    assert held["counts_at_plus_margin"] is False and held["stays_at_or_below_bound"] is False
    assert held["not_decided"] is True
    assert found["word"] == "not decided" and found["seeds_3_and_4"]["called"] is False
    json.dumps(found, allow_nan=False)


def test_the_rows_disagree_in_sign_where_a_row_lies_on_the_other_side() -> None:
    found = row("S4", changed={"N": {"L.capillary": [0.9, 0.9, 0.9]}})
    assert found["comparisons"]["R-N.L.all"]["rows_disagree_in_sign"] is True
    assert found["comparisons"]["R-N.L.all"]["rows"]["capillary"]["mean"] < 0
    assert "rows_disagree_in_sign" in found["sentences"] and found["word"] == "pass"


# --- S1 -------------------------------------------------------------------------------


def test_s1_passes_when_all_four_count() -> None:
    found = row("S1")
    assert found["word"] == found["word_on_three_seeds"] == "pass"
    assert found["extra"]["best_rule"] == BEST
    assert found["sentences"] == [
        "S1.rules_were_set_in_the_held_family",
        "S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold",
        U_SAYS,
    ]
    assert list(found) == [
        "word",
        "word_on_three_seeds",
        "word_on_five_seeds",
        "two_readings",
        "sentences",
        "cut",
        "read_at_steps",
        "trained_out",
        "seeds_3_and_4",
        "extra",
        "comparisons",
        "comparisons_on_five_seeds",
        "comparisons_at_2000_steps",
    ]


def test_s1_the_capillary_row_has_to_pass_too() -> None:
    found = row("S1", rules={"U.capillary": 0.38})  # d = 0.02, 0.03, 0.04: below +0.05
    assert found["word"] == "not decided"
    assert found["sentences"][1] == "S1.not_decided.has_not_failed"


def test_s1_fails_where_r_stays_and_h_counts() -> None:
    # R less the rule: -0.02, -0.01, 0; H less the rule: 0.07, 0.08, 0.09
    found = row("S1", rules={"L.all": 0.72}, changed={"H": {"L.all": [0.79, 0.80, 0.81]}})
    assert found["word"] == "fail" and found["extra"]["fails_in"] == ["L"]
    assert "S1.fail.no_more_than_a_rule_can_read_in_L" in found["sentences"]
    assert "S1.fail.no_more_than_a_rule_can_read_in_U" not in found["sentences"]


def test_s1_is_not_decided_where_r_stays_and_h_does_not_count() -> None:
    found = row("S1", rules={"L.all": 0.72})  # H less the rule: 0, 0.01, 0.02
    assert found["word"] == "not decided" and found["extra"]["fails_in"] == []
    assert found["extra"]["nothing_to_learn_in"] == ["L"]
    assert "S1.the_held_family_leaves_nothing_to_learn_in_L" in found["sentences"]


def test_s1_is_not_decided_between_stays_and_counts() -> None:
    found = row("S1", rules={"L.all": 0.67})  # d = 0.03, 0.04, 0.05
    assert found["word"] == "not decided" and found["extra"]["nothing_to_learn_in"] == []
    assert found["seeds_3_and_4"]["called"] is False  # sd 0.01 is not above 0.025


# --- S2 -------------------------------------------------------------------------------


def test_s2_passes_where_both_stay_under_a_ceiling() -> None:
    found = row("S2")
    assert found["word"] == "pass"
    assert found["extra"] == {"word_of_the_score": {"L": "stays", "U": "stays"}}
    assert found["sentences"][0] == "S2.easier_to_pass_than_in_version_2"


def test_s2_fails_where_h_counts_above_r_under_a_ceiling() -> None:
    found = row("S2", changed={"H": {"L.all": [0.78, 0.79, 0.80]}})
    assert found["word"] == "fail" and found["two_readings"] == []
    assert found["extra"]["word_of_the_score"]["L"] == "counts"


def test_s2_is_not_decided_between() -> None:
    found = row("S2", changed={"H": {"L.all": [0.74, 0.77, 0.76]}})  # d = 0.04, 0.06, 0.04
    assert found["word"] == "not decided"
    assert found["extra"]["word_of_the_score"]["L"] == "not decided"
    assert "S2.not_decided.as_fail" in found["sentences"]


def test_s2_does_not_read_a_score_without_a_ceiling() -> None:
    # H less the rule in U is 0.03 to 0.05: no ceiling; both scores stay: still no pass
    found = row("S2", rules={"U.all": 0.49})
    assert found["word"] == "not decided" and found["two_readings"] == []
    assert found["extra"]["word_of_the_score"] == {
        "L": "stays",
        "U": "not read: H is no ceiling",
    }
    assert "S2.not_read_H_is_no_ceiling_in_U" in found["sentences"]


def test_s2_two_readings_where_h_counts_without_a_ceiling() -> None:
    found = row(
        "S2",
        rules={"L.all": 0.76},
        changed={"H": {"L.all": [0.78, 0.79, 0.80]}},
    )
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "S2_fail_without_ceiling", "word": "fail"}]


# --- S2x ------------------------------------------------------------------------------


def test_s2x_has_no_pass_and_no_fail_and_calls_no_seeds() -> None:
    found = row("S2x")
    assert found["word"] == "no pass and no fail"
    assert found["extra"] == {"counts_in": ["L"], "within_in": ["U"], "x_was_cut": False}
    assert found["sentences"] == [
        "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43",
        U_SAYS,
    ]
    wide = row("S2x", changed={"X": {"L.all": [0.60, 0.72, 0.66]}})  # sd far above 0.025
    assert wide["comparisons"]["R-X.L.all"]["not_decided"] is True
    assert wide["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}


def test_s2x_bought_nothing_where_both_are_within() -> None:
    found = row("S2x", changed={"X": {"L.all": [0.695, 0.705, 0.715]}})
    assert found["extra"]["within_in"] == ["L", "U"]
    assert found["sentences"] == [
        "S2x.drawing_the_physics_at_random_bought_nothing",
        U_SAYS,
    ]


# --- S3 -------------------------------------------------------------------------------


def test_s3_passes_in_l_with_the_word_shortcut() -> None:
    found = row("S3")
    assert found["word"] == "pass"
    assert found["extra"] == {
        "pass_earned_in": ["L"],
        "shortcut": True,
        "z_loss_not_told": False,
        "x_was_cut": False,
    }
    assert "S3.shortcut" in found["sentences"]
    assert "S3.shortcut.for_U_the_second_part_lies_outside_the_mask" not in found["sentences"]


def test_s3_no_shortcut_where_e_does_not_count_on_the_l_marks() -> None:
    found = row(
        "S3", changed={"X": {"e.L": [0.10, 0.33, 0.12]}}
    )  # Z less X: 0.20, -0.01, 0.22
    assert found["word"] == "pass" and found["extra"]["shortcut"] is False
    assert "S3.shortcut" not in found["sentences"]
    assert found["seeds_3_and_4"]["called"] is False  # the rate e calls no seeds


def test_s3_e_on_the_u_marks_does_not_matter_where_the_pass_is_earned_in_l_alone() -> None:
    found = row("S3", changed={"R": {"e.U": [0.9, 0.9, 0.9]}})
    assert found["extra"]["pass_earned_in"] == ["L"] and found["extra"]["shortcut"] is True


def test_s3_the_pass_in_u_needs_e_on_the_u_marks_too() -> None:
    in_u = {"Z": {"U.all": [0.39, 0.40, 0.41]}, "X": {"U.all": [0.46, 0.47, 0.48]}}
    found = row("S3", changed=in_u)
    assert (
        found["extra"]["pass_earned_in"] == ["L", "U"] and found["extra"]["shortcut"] is True
    )
    assert "S3.shortcut.for_U_the_second_part_lies_outside_the_mask" in found["sentences"]
    in_u["R"] = {"e.U": [0.03, 0.30, 0.05]}
    found = row("S3", changed=in_u)
    assert found["word"] == "pass" and found["extra"]["shortcut"] is False


def test_s3_r_and_x_must_count_in_one_and_the_same_score() -> None:
    # R less Z counts in U only, X less Z in L only: no pass
    changed = {
        "Z": {"L.all": [0.69, 0.70, 0.71], "U.all": [0.39, 0.40, 0.41]},
        "X": {"L.all": [0.79, 0.80, 0.81], "U.all": [0.39, 0.40, 0.41]},
    }
    found = row("S3", changed=changed)
    assert found["word"] == "not decided"
    assert found["extra"]["pass_earned_in"] == [] and found["extra"]["shortcut"] is None
    assert found["extra"]["z_loss_not_told"] is True
    assert "S3.not_decided.loss_of_Z_cannot_be_told_from_one_fixed_physics" in (
        found["sentences"]
    )


def test_s3_fails_where_r_less_z_stays_in_l_and_in_u_whatever_x_does() -> None:
    found = row("S3", changed={"Z": {"L.all": [0.69, 0.70, 0.71]}})
    assert found["word"] == "fail" and found["extra"]["shortcut"] is None
    assert "S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade" in found["sentences"]


def test_s3_without_x_cannot_pass_and_a_fail_stands() -> None:
    cut = row("S3", cut=3, leave_out=("X",), words={"X": "not checked"})
    assert cut["word"] == "not decided: X was cut" and cut["extra"]["x_was_cut"] is True
    assert (
        cut["comparisons"]["X-Z.L.all"]["n"] == 0
        and cut["comparisons"]["X-Z.L.all"]["d"] == []
    )
    assert cut["sentences"] == [
        "S3.the_stack_as_built_is_not_written",
        "S3.not_decided.X_was_cut",
        U_SAYS,
    ]
    assert cut["seeds_3_and_4"]["called"] is False
    even_with_runs = row("S3", cut=3)  # the cut decides, not what a record happens to hold
    assert even_with_runs["word"] == "not decided: X was cut"
    fail = row(
        "S3",
        cut=3,
        leave_out=("X",),
        words={"X": "not checked"},
        changed={"Z": {"L.all": [0.69, 0.70, 0.71]}},
    )
    assert fail["word"] == "fail"


def test_s3_is_not_decided_when_seeds_1_and_2_of_z_were_cut() -> None:
    found = row("S3", cut=5, leave_out=("X", "Z_s1", "Z_s2"), words={"X": "not checked"})
    assert found["word"] == "not decided"
    assert found["comparisons"]["R-Z.L.all"]["n"] == 1
    assert found["comparisons"]["R-Z.L.all"]["sd"] is None
    assert found["comparisons"]["R-Z.L.all"]["mean"] == pytest.approx(0.2)
    assert "seeds_1_and_2_of_Z_were_cut" in found["sentences"]
    assert found["seeds_3_and_4"]["called"] is False


# --- S4 -------------------------------------------------------------------------------


def test_s4_passes_where_either_counts() -> None:
    found = row("S4")
    assert found["word"] == "pass"
    assert found["extra"] == {
        "word_with_thresholds_from_eye_6006": "pass",
        "depends_on_where_the_threshold_was_set": False,
        "tubes_teach_more": False,
    }
    assert found["sentences"][:3] == [
        "S4.words_by_the_gate",
        "S4.against_short_random_tubes",
        "S4.arm_N_stays_in_stage_R",
    ]


WITHIN = {"L.all": [0.695, 0.705, 0.715], "U.all": [0.495, 0.505, 0.515]}


def test_s4_fails_where_both_are_within() -> None:
    found = row("S4", changed={"N": WITHIN}, eye_6006=WITHIN)
    assert found["word"] == "fail" and found["two_readings"] == []
    assert "S4.fail.the_eye_model_is_not_needed_to_find_lumen" in found["sentences"]


def test_s4_depends_on_where_the_threshold_was_set() -> None:
    found = row("S4", eye_6006=WITHIN)
    assert found["word"] == "pass"
    assert found["extra"]["word_with_thresholds_from_eye_6006"] == "fail"
    assert found["extra"]["depends_on_where_the_threshold_was_set"] is True
    assert "S4.depends_on_where_the_threshold_was_set" in found["sentences"]


def test_s4_tubes_teach_more_is_no_pass_and_no_fail() -> None:
    found = row("S4", changed={"N": dict(WITHIN, **{"L.all": [0.75, 0.76, 0.77]})})
    assert found["word"] == "not decided" and found["extra"]["tubes_teach_more"] is True
    assert found["comparisons"]["R-N.L.all"]["counts_at_minus_margin"] is True
    assert found["comparisons"]["R-N.L.all"]["not_decided"] is False
    assert "S4.tubes_teach_more" in found["sentences"]
    assert found["seeds_3_and_4"]["called"] is False


def test_s4_a_d_at_the_end_is_not_within_and_the_other_reading_is_given() -> None:
    ends = dict(WITHIN, **{"L.all": [0.68, 0.69, 0.70]})  # d = 0.02 three times
    found = row("S4", changed={"N": ends})
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "within_ends", "word": "fail"}]


def test_s4_the_size_of_the_sum_is_the_other_reading() -> None:
    # R less N in L: -0.018, -0.014, -0.001
    size = dict(WITHIN, **{"L.all": [0.718, 0.724, 0.721]})
    found = row("S4", changed={"N": size})
    assert found["comparisons"]["R-N.L.all"]["d"] == pytest.approx([-0.018, -0.014, -0.001])
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "within_size", "word": "fail"}]


def test_s4_a_mean_exactly_at_the_margin_does_not_count() -> None:
    at = dict(WITHIN, **{"L.all": [0.685, 0.69, 0.695]})  # d = 0.015, 0.02, 0.025
    found = row("S4", changed={"N": at})
    assert found["comparisons"]["R-N.L.all"]["mean"] == 0.02
    assert found["comparisons"]["R-N.L.all"]["counts_at_plus_margin"] is False
    assert found["word"] == "not decided" and found["seeds_3_and_4"]["called"] is False


# --- S4-K -----------------------------------------------------------------------------


def test_s4k_both_halves_pass_in_both_forms() -> None:
    found = row("S4-K")
    assert found["word"] == "wiring: pass; depth: pass"
    assert found["extra"]["runs"] == {"artery": 17.0, "vein": 15.0}
    assert found["extra"]["largest_run_share"] == {"artery": 0.31, "vein": 0.27}
    assert found["sentences"] == [
        "S4-K.on_about_32_vessels_of_two_eyes",
        "S4-K.the_references_see_4.5_times_the_A-scans",
        "S4-K.wiring.words_by_the_gate",
        "S4-K.wiring.pass.a_cue_for_artery_and_vein",
        "S4-K.depth.pass.depth_helps",
    ]


def test_s4k_a_difference_that_does_not_count_without_the_largest_vessel_does_not_count() -> (
    None
):
    found = row("S4-K", changed={"N": {"K2.without_largest": [0.67, 0.68, 0.69]}})
    assert found["comparisons"]["R-N.K2"]["counts_at_plus_margin"] is True
    assert found["comparisons"]["R-N.K2.without_largest"]["counts_at_plus_margin"] is False
    assert found["word"] == "wiring: not decided; depth: pass"
    depth = row("S4-K", changed={"2D-V": {"K2.without_largest": [0.69, 0.70, 0.71]}})
    assert depth["word"] == "wiring: pass; depth: not decided"
    assert "S4-K.depth.pass.depth_helps" not in depth["sentences"]


def test_s4k_wiring_fails_where_both_forms_stay() -> None:
    stays = {"K2": [0.79, 0.80, 0.81], "K2.without_largest": [0.69, 0.70, 0.71]}
    found = row("S4-K", changed={"N": stays})
    assert found["extra"]["wiring"] == "fail" and found["extra"]["depth"] == "pass"
    one = row("S4-K", changed={"N": {"K2": [0.79, 0.80, 0.81]}})
    assert one["extra"]["wiring"] == "not decided"


def test_s4k_depth_fails_where_both_forms_count_below() -> None:
    above = {"K2": [0.85, 0.86, 0.87], "K2.without_largest": [0.75, 0.76, 0.77]}
    found = row("S4-K", changed={"2D-V": above})
    assert found["word"] == "wiring: pass; depth: fail"
    assert "S4-K.depth.fail.depth_hurts" in found["sentences"]
    assert found["extra"]["sign_against_2D-P_differs"] == ["K2", "K2.without_largest"]
    assert "S4-K.2D-P_was_tested_in_the_physics_it_was_taught_in" in found["sentences"]
    one = row("S4-K", changed={"2D-V": {"K2": [0.85, 0.86, 0.87]}})
    assert one["extra"]["depth"] == "not decided"


def test_s4k_2d_p_decides_nothing() -> None:
    found = row("S4-K", changed={"2D-P": {"K2": [0.99, 0.99, 0.99]}})
    assert found["word"] == "wiring: pass; depth: pass"
    assert found["extra"]["sign_against_2D-P_differs"] == ["K2"]


# --- S5 -------------------------------------------------------------------------------


def test_s5_passes_on_one_of_the_four() -> None:
    found = row("S5")
    assert found["word"] == "pass"
    assert found["extra"]["passes_on"] == ["P.large", "K2"]
    assert found["extra"]["stays_on"] == ["P.lumen", "P.capillary"]
    assert found["extra"]["every_pixel_marked"] == {
        "P.lumen": 0.2,
        "P.large": 0.2,
        "P.capillary": 0.2,
    }
    assert len(found["comparisons"]) == 15
    own = found["comparisons"]["R.own_family-2D-P.P.large"]
    assert (own["first"], own["second"]) == ("R.own_family", "2D-P.four_pictures")
    assert own["d"] == pytest.approx([0.04, 0.04, 0.04])


STAYS_V = {
    "P.large": [0.59, 0.60, 0.61],
    "K2": [0.79, 0.80, 0.81],
    "K2.without_largest": [0.69, 0.70, 0.71],
}


def test_s5_fails_where_every_one_of_the_four_stays() -> None:
    found = row("S5", changed={"2D-V": STAYS_V})
    assert found["word"] == "fail" and found["two_readings"] == []
    assert found["extra"]["stays_on"] == ["P.lumen", "P.large", "P.capillary", "K2"]


def test_s5_k2_passes_only_in_both_forms() -> None:
    first_form_only = dict(STAYS_V, **{"K2": [0.75, 0.76, 0.77]})
    found = row("S5", changed={"2D-V": first_form_only})
    assert found["comparisons"]["R-2D-V.K2"]["counts_at_plus_margin"] is True
    assert found["word"] == "not decided" and found["extra"]["passes_on"] == []
    assert "S5.not_decided.R1_is_read_as_it_falls" in found["sentences"]


def test_s5_the_fail_reads_k2_in_both_forms_and_the_other_reading_is_given() -> None:
    second_form_moves = dict(STAYS_V, **{"K2.without_largest": [0.67, 0.68, 0.71]})
    found = row("S5", changed={"2D-V": second_form_moves})
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "S5_fail_K2_first_form", "word": "fail"}]


def test_s5_2d_p_is_read_by_no_rule() -> None:
    low = {"P.lumen": [0.5, 0.5, 0.5], "P.large": [0.2, 0.2, 0.2], "K2": [0.1, 0.1, 0.1]}
    found = row("S5", changed={"2D-V": STAYS_V, "2D-P": low})
    assert found["word"] == "fail"
    high = {"P.large": [0.99, 0.99, 0.99]}
    found = row("S5", changed={"2D-P": high})
    assert found["word"] == "pass" and found["extra"]["sign_against_2D-P_differs"] == [
        "P.large"
    ]
    assert "S5.2D-P_was_tested_in_the_physics_it_was_taught_in" in found["sentences"]


def test_cuts_1_and_2_change_no_word_and_leave_the_differences_beside_empty() -> None:
    one = row("S5", cut=1)
    assert one["word"] == "pass" and one["cut"] == 1
    assert one["comparisons"]["R.own_family-2D-P.K2"]["n"] == 0
    assert one["comparisons"]["R-2D-P.K2"]["n"] == 3
    two = row("S5", cut=2, leave_out=("2D-P",), words={"2D-P": "not checked"})
    assert two["word"] == "pass"
    assert two["comparisons"]["R-2D-P.K2"]["n"] == 0
    assert two["comparisons"]["R-2D-P.K2"]["caught_nine_in_ten"] is None
    assert two["extra"]["sign_against_2D-P_differs"] == []
    assert row("S4-K", cut=2, leave_out=("2D-P",))["word"] == "wiring: pass; depth: pass"


# --- the guard "trained out" -----------------------------------------------------------


@pytest.mark.parametrize("word", ["not checked", "no entry", "a word that is none"])
def test_no_word_from_an_arm_without_its_twin(word: str) -> None:
    found = row("S3", words={"Z": word})
    assert found["word"] == found["word_on_three_seeds"] == "trained out: not checked"
    assert found["two_readings"] == [] and found["seeds_3_and_4"]["called"] is False
    assert found["sentences"] == ["S3.the_stack_as_built_is_not_written", U_SAYS]
    assert found["extra"]["pass_earned_in"] == [] and found["extra"]["shortcut"] is None
    assert (
        found["comparisons"]["R-Z.L.all"]["counts_at_plus_margin"] is True
    )  # given all the same
    assert row("S4", words={"Z": word})["word"] == "pass"  # Z is no arm of S4
    assert found["trained_out"]["R"] == {"at_2000": "trained out", "at_4000": None}


def test_every_row_of_an_arm_that_is_not_checked_has_no_word() -> None:
    records = plant(words={"R": "not checked"})
    assert {read.row_of(r, records)["word"] for r in read.ROWS} == {
        "trained out: not checked"
    }
    without = read.Records({"runs": {}}, None, None, {"cut": 0})
    assert {read.row_of(r, without)["word"] for r in read.ROWS} == {
        "trained out: not checked"
    }


def test_2d_p_and_r0_guard_no_row() -> None:
    records = plant(words={"2D-P": "not trained out", "R0": "not checked"})
    words = [read.row_of(r, records)["word"] for r in read.ROWS]
    assert "trained out: not checked" not in words and words[0] == "pass"
    assert all(read.row_of(r, records)["read_at_steps"] == 2000 for r in read.ROWS)


AGAIN = {
    "R": {"L.all": [0.80, 0.81, 0.82]},
    "X": {"L.all": [0.70, 0.71, 0.72]},
    "Z": {"L.all": [0.79, 0.80, 0.81]},
}


def test_an_arm_that_is_not_trained_out_is_read_from_4000_steps() -> None:
    out = {"R": "trained out", "Z": "trained out", "X": "trained out"}
    planted = dict(words={"Z": "not trained out"}, at_4000=AGAIN, words_4000=out)
    found = row("S3", **planted)
    assert (
        found["read_at_steps"] == 4000 and found["word"] == "fail"
    )  # 2,000 steps would pass
    assert found["comparisons"]["R-Z.L.all"]["d"] == pytest.approx([0.01, 0.01, 0.01])
    assert found["comparisons_at_2000_steps"]["R-Z.L.all"]["d"] == pytest.approx([0.2] * 3)
    assert found["sentences"][-1] == "read_at_4000_steps"
    assert found["trained_out"]["Z"] == {
        "at_2000": "not trained out",
        "at_4000": "trained out",
    }
    other = row("S4", **planted)  # the other rows keep their runs of 2,000 steps
    assert other["read_at_steps"] == 2000 and other["comparisons_at_2000_steps"] is None
    assert other["comparisons"]["R-N.L.all"]["d"] == pytest.approx([0.1, 0.1, 0.1])


def test_not_trained_out_after_4000_steps_gives_no_pass_and_no_fail() -> None:
    late = {"R": "trained out", "Z": "not trained out", "X": "trained out"}
    found = row("S3", words={"Z": "not trained out"}, at_4000=AGAIN, words_4000=late)
    assert found["word"] == found["word_on_three_seeds"] == "not decided: not trained out"
    assert found["sentences"] == [
        "S3.the_stack_as_built_is_not_written",
        U_SAYS,
        "read_at_4000_steps",
    ]
    assert found["seeds_3_and_4"]["called"] is False and found["two_readings"] == []


def test_a_row_at_4000_steps_without_the_long_twin_is_not_checked() -> None:
    some = {"R": "trained out", "Z": "trained out"}
    found = row("S3", words={"Z": "not trained out"}, at_4000=AGAIN, words_4000=some)
    assert found["word"] == "trained out: not checked"
    none = row("S3", words={"Z": "not trained out"}, at_4000=AGAIN)
    assert none["word"] == "trained out: not checked"


def test_a_row_at_4000_steps_holds_2d_p_against_r_as_the_row_reads_it() -> None:
    # A26, 9: R at the steps of the row; 2D-P, which is trained out, at 2,000 steps
    again = {"R": {"K2": [0.90, 0.91, 0.92]}, "N": {}, "2D-V": {}}
    out = {"R": "trained out", "N": "trained out", "2D-V": "trained out"}
    found = row("S4-K", words={"N": "not trained out"}, at_4000=again, words_4000=out)
    assert found["read_at_steps"] == 4000
    assert found["comparisons"]["R-N.K2"]["d"] == pytest.approx([0.2, 0.2, 0.2])
    assert found["comparisons"]["R-2D-P.K2"]["d"] == pytest.approx([0.14, 0.14, 0.14])
    at_2000 = found["comparisons_at_2000_steps"]["R-2D-P.K2"]
    assert at_2000["d"] == pytest.approx([0.04, 0.04, 0.04])


# --- seeds 3 and 4 ---------------------------------------------------------------------

CALLS = dict(WITHIN, **{"L.all": [0.69, 0.66, 0.69]})  # R less N in L: 0.01, 0.05, 0.03


def test_seeds_3_and_4_are_called_by_a_test_that_is_not_decided_with_a_wide_spread() -> None:
    found = row("S4", changed={"N": CALLS})
    assert found["word"] == "not decided" and found["word_on_five_seeds"] is None
    assert found["seeds_3_and_4"] == {"called": True, "arms": ["R", "N"], "trained": False}
    assert found["sentences"][-1] == "seeds_3_and_4_are_called"
    assert found["comparisons_on_five_seeds"] is None


def test_no_seeds_for_a_spread_at_or_below_half_the_margin() -> None:
    # R less N in L: 0.01, 0.02, 0.03 has sd 0.01, exactly half the margin
    at_half = dict(WITHIN, **{"L.all": [0.69, 0.69, 0.69]})
    found = row("S4", changed={"N": at_half})
    assert found["comparisons"]["R-N.L.all"]["sd"] == pytest.approx(0.01)
    assert found["word"] == "not decided" and found["seeds_3_and_4"]["called"] is False


def test_no_seeds_for_a_reading_that_was_decided() -> None:
    wide_pass = {"L.all": [0.50, 0.58, 0.44]}  # d = 0.20, 0.13, 0.28: counts, sd 0.075
    found = row("S4", changed={"N": wide_pass})
    assert found["word"] == "pass" and found["seeds_3_and_4"]["called"] is False


def test_no_seeds_where_an_arm_was_cut_or_has_no_three_seeds() -> None:
    found = row("S4", changed={"N": CALLS}, cut=6, leave_out=("X", "N_s1", "N_s2"))
    assert found["word"] == "not decided" and found["seeds_3_and_4"]["called"] is False
    assert "seeds_1_and_2_of_N_were_cut" in found["sentences"]
    by_the_cut_alone = row("S4", changed={"N": CALLS}, cut=6)
    assert by_the_cut_alone["seeds_3_and_4"]["called"] is False
    by_the_runs_alone = row("S4", changed={"N": CALLS}, leave_out=("N_s2",))
    assert by_the_runs_alone["seeds_3_and_4"]["called"] is False


LATER_PASS = {"R": {"L.all": [0.73, 0.74]}, "N": {"L.all": [0.69, 0.70]}}  # 0.04, 0.04


def test_five_seeds_decide_a_reading_that_called_them() -> None:
    found = row("S4", changed={"N": CALLS}, later=LATER_PASS)
    assert found["word_on_three_seeds"] == "not decided"
    assert found["word"] == found["word_on_five_seeds"] == "pass"
    assert found["seeds_3_and_4"] == {"called": True, "arms": ["R", "N"], "trained": True}
    five = found["comparisons_on_five_seeds"]["R-N.L.all"]
    assert five["n"] == 5 and five["d"] == pytest.approx([0.01, 0.05, 0.03, 0.04, 0.04])
    assert found["comparisons"]["R-N.L.all"]["n"] == 3
    assert found["sentences"][-1] == "decided_on_five_seeds"
    assert "seeds_3_and_4_are_called" not in found["sentences"]
    assert "S4.pass.the_eye_model_helps_to_find_lumen" in found["sentences"]


def test_still_not_decided_on_five_seeds_is_the_result() -> None:
    later = {"R": {"L.all": [0.73, 0.74]}, "N": {"L.all": [0.73, 0.70]}}
    found = row("S4", changed={"N": CALLS}, later=later)
    assert found["word"] == found["word_on_five_seeds"] == "not decided"
    assert found["seeds_3_and_4"]["trained"] is True
    assert "seeds_3_and_4_are_called" not in found["sentences"]  # once; no third round


def test_a_reading_decided_on_three_seeds_stands_whatever_five_seeds_say() -> None:
    later = {"R": {"L.all": [0.66, 0.66]}, "N": {"L.all": [0.72, 0.72]}}  # d = -0.06 twice
    found = row("S4", later=later)
    assert found["word"] == found["word_on_three_seeds"] == "pass"
    assert found["word_on_five_seeds"] == "not decided"
    assert found["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    assert found["comparisons_on_five_seeds"]["R-N.L.all"]["n"] == 5
    assert "decided_on_five_seeds" not in found["sentences"]
    assert found["extra"]["word_with_thresholds_from_eye_6006"] == "pass"  # of three seeds


def test_five_seeds_need_every_arm_of_the_row_at_the_steps_of_the_row() -> None:
    found = row("S4", changed={"N": CALLS}, later={"R": {"L.all": [0.73, 0.74]}})
    assert found["word_on_five_seeds"] is None and found["seeds_3_and_4"]["trained"] is False
    at_4000 = row("S4", changed={"N": CALLS}, later=LATER_PASS, later_steps=4000)
    assert at_4000["comparisons_on_five_seeds"] is None
    assert at_4000["sentences"][-1] == "seeds_3_and_4_are_called"


def test_runs_of_step_11_are_not_read_before_step_11_has_ended() -> None:
    records = plant(changed={"N": CALLS}, later=LATER_PASS)
    records.step_11_ended = False
    assert read.row_of("S4", records)["word_on_five_seeds"] is None


def test_s4k_a_half_that_is_not_decided_calls_for_all_three_arms() -> None:
    wide = {"K2.without_largest": [0.60, 0.71, 0.66]}  # wiring: 0.10, 0.00, 0.06
    found = row("S4-K", changed={"N": wide})
    assert found["word"] == "wiring: not decided; depth: pass"
    assert found["seeds_3_and_4"] == {
        "called": True,
        "arms": ["R", "N", "2D-V"],
        "trained": False,
    }
    narrow = row("S4-K", changed={"N": {"K2.without_largest": [0.67, 0.68, 0.69]}})
    assert narrow["seeds_3_and_4"]["called"] is False


def test_the_rate_e_reads_five_seeds_where_they_were_trained_for_s3() -> None:
    # R less Z in L: 0.06, 0.12, 0.20 on three seeds, then 0.13 twice; X less Z: 0.10
    wide = {"Z": {"L.all": [0.64, 0.59, 0.52]}, "X": {"L.all": [0.74, 0.69, 0.62]}}
    later = {
        "R": {"L.all": [0.73, 0.74], "e.L": [0.05, 0.06]},
        "Z": {"L.all": [0.60, 0.61], "e.L": [0.30, 0.02]},
        "X": {"L.all": [0.70, 0.71], "e.L": [0.10, 0.11]},
    }
    called = row("S3", changed=wide)
    assert called["seeds_3_and_4"] == {
        "called": True,
        "arms": ["R", "Z", "X"],
        "trained": False,
    }
    found = row("S3", changed=wide, later=later)
    assert found["word"] == "pass" and found["word_on_three_seeds"] == "not decided"
    assert found["comparisons_on_five_seeds"]["Z-X.e.L"]["n"] == 5
    assert found["extra"]["shortcut"] is False  # e of Z in seed 4 lies below e of X


# --- a record that lacks what a row needs ------------------------------------------------


NO_SCORES = "scores.json does not stand or holds no runs"
NO_CUT = "test_eyes_begun.json does not stand or its cut is no number from 0 to 6"
NO_SUCH_FORM = "a record has a form that the harness does not write"


def test_a_row_that_cannot_be_read_has_no_word_and_one_of_three_sentences() -> None:
    # A26, 12: exactly the two keys, and the sentences to the letter
    for scores in (None, {}, {"runs": {}}, {"runs": []}, ["runs"], "no JSON object"):
        found = read.reading_of(read.Records(scores, {"best_rule": BEST}, None, {"cut": 0}))
        assert list(found) == list(read.ROWS)
        assert all(r == {"word": None, "not_read_because": NO_SCORES} for r in found.values())
    records = plant()
    for begun in (None, {}, {"cut": 7}, {"cut": -1}, {"cut": "3"}, {"cut": True}, [3]):
        records.cut = read.Records({"runs": {"R_s0": {}}}, None, None, begun).cut
        found = read.reading_of(records)
        assert all(r == {"word": None, "not_read_because": NO_CUT} for r in found.values())
    # the first that applies: without scores and without a cut it is the scores
    neither = read.reading_of(read.Records(None, None, None, None))
    assert {r["not_read_because"] for r in neither.values()} == {NO_SCORES}


def test_without_the_best_rule_s1_and_s2_cannot_be_read_and_the_other_rows_are_given() -> (
    None
):
    records = plant()
    records.best_rule = {}
    found = read.reading_of(records)
    assert found["S1"] == found["S2"] == {"word": None, "not_read_because": NO_SUCH_FORM}
    assert [found[r]["word"] for r in ("S2x", "S3", "S4", "S5")] == [
        "no pass and no fail",
        "pass",
        "pass",
        "pass",
    ]
    # S1 reads the four numbers, S2 the two rows "all"
    records.best_rule = {"L.all": "rule7", "U.all": "rule7", "L.capillary": "rule6"}
    found = read.reading_of(records)
    assert found["S1"] == {"word": None, "not_read_because": NO_SUCH_FORM}
    assert found["S2"]["word"] == "pass"
    records.best_rule = dict(BEST, **{"U.all": 7})  # a number names no rule
    assert read.reading_of(records)["S2"]["not_read_because"] == NO_SUCH_FORM
    # a row that cannot be read is not given the word of the guard either
    unchecked = plant(words={"R": "not checked"})
    unchecked.best_rule = {}
    found = read.reading_of(unchecked)
    assert found["S1"] == {"word": None, "not_read_because": NO_SUCH_FORM}
    assert found["S4"]["word"] == "trained out: not checked"


NOT_READ_AT_ALL = {"word": None, "not_read_because": NO_SUCH_FORM}
WORDS_OF_THE_BASE = {
    "S2x": "no pass and no fail",
    "S3": "pass",
    "S4": "pass",
    "S4-K": "wiring: pass; depth: pass",
    "S5": "pass",
}


def test_a_best_rule_without_an_entry_in_the_scores_leaves_s1_and_s2_unread() -> None:
    # A26, 19 (a): rules.json names rule7 for L.all and the scores of the rules lack it.
    # A "not decided" of S1 would say that S1 has not failed, and no score bears that out.
    records = plant()
    del records.rules_main["rule7_L.all"]
    found = read.reading_of(records)
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
    assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE
    # an entry that is no object holds no number either
    records = plant()
    records.rules_main["rule7_U.all"] = 0.35
    found = read.reading_of(records)
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
    # the scores hold no rules at all
    records = plant()
    records.rules_main = {}
    found = read.reading_of(records)
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
    assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE


ABSENT = "the entry lacks the number"


@pytest.mark.parametrize(
    "written", [float("nan"), float("inf"), None, "0.45", True, [0.45], ABSENT]
)
def test_a_best_rule_without_a_number_leaves_the_rows_that_read_it_unread(
    written: Any,
) -> None:
    # A26, 19 (a): the entry stands and the number of the rule is no number
    def without(number: str) -> dict[str, Any]:
        records = plant()
        entry = records.rules_main[f"{BEST[number]}_{number}"]
        if written is ABSENT:
            del entry[number]
        else:
            entry[number] = written
        return read.reading_of(records)

    # S2 reads the best rules of L.all and U.all alone
    for number in ("L.capillary", "U.capillary"):
        found = without(number)
        assert found["S1"] == NOT_READ_AT_ALL
        assert found["S2"]["word"] == "pass"
    for number in ("L.all", "U.all"):
        found = without(number)
        assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
        assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE


def test_what_stands_beside_the_number_of_a_best_rule_does_not_decide() -> None:
    # FORMAT.md, 2.3: a row beside or a recall that is missing is null, and the row is read
    records = plant()
    entry = records.rules_main["rule7_L.all"]
    for name in [n for n in entry if n != "L.all"]:
        del entry[name]
    found = read.reading_of(records)
    assert found["S1"]["word"] == "pass" and found["S2"]["word"] == "pass"
    held = found["S1"]["comparisons"]["R-rule.L.all"]
    assert held["d"] == pytest.approx([0.15, 0.16, 0.17])
    assert held["rows"]["wide"]["mean"] is None and held["rows"]["capillary"]["mean"] is None
    assert held["rows"]["all"]["recall_second"] is None
    assert held["rows_disagree_in_sign"] is False


def test_a_best_rule_without_a_score_comes_after_the_cut_and_before_the_guard() -> None:
    # FORMAT.md, 2.11: the first sentence that applies; A26, 20 (b): no word of the guard
    records = plant(words={"H": "not checked"})
    del records.rules_main["rule3_U.capillary"]
    found = read.reading_of(records)
    assert found["S1"] == NOT_READ_AT_ALL
    assert found["S2"]["word"] == "trained out: not checked"
    records = plant(cut=None)
    del records.rules_main["rule7_L.all"]
    found = read.reading_of(records)
    assert all(r == {"word": None, "not_read_because": NO_CUT} for r in found.values())


# --- what names a best rule ----------------------------------------------------------------

# The score that the prior by sample has in the made-up case ``best_rule_is_the_prior``.
SCORE_OF_THE_PRIOR = 0.15


def named_as_the_best_rule(number: str, word: Any) -> dict[str, Any]:
    """The reading of the planted records where ``word`` is named as the best rule of a
    number and the scores of the rules hold an entry under the key that the word makes."""
    records = plant()
    records.best_rule[number] = word
    lumen = number.split(".")[0]
    entry = {f"{lumen}.all": 0.2, f"{lumen}.wide": 0.3, f"{lumen}.capillary": 0.1}
    entry.update({f"{lumen}.{row}.recall": 0.4 for row in ("all", "wide", "capillary")})
    entry[number] = SCORE_OF_THE_PRIOR
    records.rules_main[f"{word}_{number}"] = entry
    return read.reading_of(records)


def test_the_prior_by_sample_is_the_best_rule_of_no_number() -> None:
    # protocol 4.4: the best rule is one of the seven rules; addendum 1, A.13: the prior by
    # sample stands beside the rules; A26, 22 (a): it names no best rule. rules.json names
    # "prior" for L.all and the scores hold prior_L.all: S1 and S2 cannot be read, and the
    # other rows are those of the base.
    base = read.reading_of(plant())
    found = named_as_the_best_rule("L.all", "prior")
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
    assert all(found[r] == base[r] for r in WORDS_OF_THE_BASE)
    assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE
    found = named_as_the_best_rule("U.all", "prior")
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
    assert all(found[r] == base[r] for r in WORDS_OF_THE_BASE)
    # A26, 21 (a): row by row; S2 does not read the capillary rows
    for number in ("L.capillary", "U.capillary"):
        found = named_as_the_best_rule(number, "prior")
        assert found["S1"] == NOT_READ_AT_ALL
        assert found["S2"] == base["S2"] and found["S2"]["word"] == "pass"


def test_by_the_entry_alone_a_pass_would_be_earned_against_the_prior() -> None:
    # the reading that is not taken: the same entry under the word of a rule is read, and
    # R and H count above it; so it is the word, not the entry, that names no rule
    found = named_as_the_best_rule("L.all", "rule5")
    assert found["S1"]["word"] == "pass" and found["S2"]["word"] == "pass"
    held = found["S1"]["comparisons"]["R-rule.L.all"]
    assert held["second"] == "rule5_L.all"
    assert held["d"] == pytest.approx([0.55, 0.56, 0.57], abs=1e-12)
    held = found["S2"]["comparisons"]["H-rule.L.all"]
    assert held["d"] == pytest.approx([0.57, 0.58, 0.59], abs=1e-12)


NO_WORDS_OF_A_RULE = [
    "floor",
    "prior",
    "prior_L.all",
    "rule",
    "rule07",
    "rule00",
    "rule7.0",
    "rule-7",
    "rule+7",
    "rule 7",
    "rule7 ",
    " rule7",
    "rule7\n",
    "\nrule7",
    "Rule7",
    "RULE7",
    "rule٧",  # a digit seven that is not the one a record writes
    "rule７",
    "rule7_L.all",
    "7",
    # A26, 24 (a): a word of the form "rule and digits" that is none of the seven
    "rule0",
    "rule8",
    "rule9",
    "rule10",
    "rule17",
    "rule70",
    "rule77",
    "rule123",
    "rule1rule2",
]
SEVEN_WORDS = ["rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7"]


@pytest.mark.parametrize("word", NO_WORDS_OF_A_RULE)
def test_a_word_that_is_no_rules_names_no_best_rule(word: str) -> None:
    # A26, 22 (a) and 23: any other word under best_rule names no best rule, also where
    # scores.json holds an entry under its key (FORMAT.md, 1.3 and 2.11). A26, 24 (a):
    # the name is one of seven words, spelled exactly so (SILENCES.md, B 17 and B 22).
    for number in ("L.all", "U.all"):
        found = named_as_the_best_rule(number, word)
        assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
        assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE
    found = named_as_the_best_rule("L.capillary", word)
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"]["word"] == "pass"


def test_the_names_of_the_rules_are_seven_words_spelled_exactly_so() -> None:
    # A26, 24 (a): "rule1, rule2, rule3, rule4, rule5, rule6, rule7 ..., spelled exactly
    # so. Nothing else under best_rule names a best rule: not rule07, rule0, rule8 or
    # rule10, not the prior, not a word with anything before or after it."
    assert list(read.NAMES_OF_THE_RULES) == SEVEN_WORDS
    records = plant()

    def key_of(word: Any) -> str | None:
        records.best_rule["L.all"] = word
        return records.rule_key("L.all")

    assert [key_of(word) for word in SEVEN_WORDS] == [f"{w}_L.all" for w in SEVEN_WORDS]
    # every other number, with and without zeros before it
    others = [f"rule{n}" for n in range(0, 200) if not 1 <= n <= 7]
    others += [f"rule{n:02d}" for n in range(0, 100)] + [f"rule{n:03d}" for n in (1, 7)]
    assert [word for word in others if key_of(word) is not None] == []
    # a rule's word with anything before or after it
    around = ["", " ", "\n", "\t", "\r", "\x00", "_", ".", "0", "7", "x", "rule"]
    for word in SEVEN_WORDS:
        beside = [a + word for a in around[1:]] + [word + a for a in around[1:]]
        beside += [word.upper(), word.capitalize(), word[:-1], word[:4] + " " + word[4:]]
        assert [w for w in beside if key_of(w) is not None] == [], word


@pytest.mark.parametrize("word", ["rule0", "rule8", "rule10", "rule07"])
def test_none_of_the_seven_words_is_read_though_the_scores_hold_its_entry(word: str) -> None:
    # A26, 24 (a), in the place of "the word rule and digits" of 22 (a): with an entry of
    # its own under ``{word}_{number}`` the rows that read the number cannot be read, and
    # the entry is the one by which a rule's word passes
    for number in read.NUMBERS_OF_A_RULE:
        found = named_as_the_best_rule(number, word)
        assert found["S1"] == NOT_READ_AT_ALL, (word, number)
        reads_it = number in read.NUMBERS_READ_BY["S2"]
        assert (found["S2"] == NOT_READ_AT_ALL) is reads_it, (word, number)
        assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE
        assert named_as_the_best_rule(number, "rule4")["S1"]["word"] == "pass"


@pytest.mark.parametrize("written", [7, 7.0, True, None, ["rule7"], {"rule": 7}])
def test_what_is_no_text_names_no_best_rule(written: Any) -> None:
    records = plant()
    records.best_rule["L.all"] = written
    found = read.reading_of(records)
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL


@pytest.mark.parametrize("rule", [1, 2, 3, 4, 5, 6, 7])
def test_each_of_the_seven_rules_can_be_the_best_rule(rule: int) -> None:
    # protocol 4.4: seven rules without learning; a record writes rule r as "rule{r}"
    for number in read.NUMBERS_OF_A_RULE:
        found = named_as_the_best_rule(number, f"rule{rule}")
        assert found["S1"]["word"] == "pass", (rule, number)
        assert found["S1"]["extra"]["best_rule"][number] == f"rule{rule}"
        assert found["S1"]["comparisons"][f"R-rule.{number}"]["second"] == (
            f"rule{rule}_{number}"
        )
        assert found["S2"]["word"] == "pass", (rule, number)


@pytest.mark.parametrize("word", SEVEN_WORDS)
def test_a_rules_word_without_its_entry_leaves_the_rows_that_read_it_unread(
    word: str,
) -> None:
    # A26, 19 (a): the word is a rule's and the scores of the rules lack its entry
    records = plant()
    records.best_rule["L.all"] = word
    records.rules_main.pop(f"{word}_L.all", None)
    found = read.reading_of(records)
    assert found["S1"] == NOT_READ_AT_ALL and found["S2"] == NOT_READ_AT_ALL
    assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE


def test_a_score_that_a_run_does_not_hold_is_not_filled_in() -> None:
    records = plant()
    del records.runs["Z_s1"]["own"]["main"]["e.L"]
    found = read.row_of("S3", records)
    assert found["word"] == "pass" and found["extra"]["shortcut"] is False
    assert found["comparisons"]["Z-X.e.L"]["d"][1] is None


def test_an_error_in_one_row_hides_no_other_row_and_is_printed_not_written(
    monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    def broken(*args: Any) -> Any:
        raise KeyError("planted")

    monkeypatch.setitem(read.SAID, "S3", broken)
    found = read.reading_of(plant())
    assert found["S3"] == {"word": None, "not_read_because": NO_SUCH_FORM}
    assert found["S1"]["word"] == "pass" and found["S5"]["word"] == "pass"
    printed = capfd.readouterr()
    assert "KeyError" in printed.err and "planted" in printed.err and "S3" in printed.err
    assert "KeyError" not in json.dumps(found)


# --- the command ---------------------------------------------------------------------


def digest_of(folder: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        digest.update(path.relative_to(folder).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def test_the_command_writes_its_one_file_and_leaves_every_other_file_as_it_was() -> None:
    folder = HERE / "tried" / "command"
    shutil.rmtree(folder, ignore_errors=True)
    runs, out = folder / "runs", folder / "out.json"
    (runs / "rules").mkdir(parents=True)
    records = plant(changed={"Z": {"L.all": [0.50, float("nan"), 0.52]}})
    scores = {"runs": records.runs, "rules": {"main": records.rules_main}}
    (runs / "scores.json").write_text(json.dumps(scores, indent=1))
    (runs / "rules" / "rules.json").write_text(json.dumps({"best_rule": BEST}))
    (runs / "trained_out.json").write_text(json.dumps(records.trained_out))
    (runs / "test_eyes_begun.json").write_text(json.dumps({"cut": 0}))
    try:
        before, mine = digest_of(runs), digest_of_the_making()
        code = subprocess.call(
            [
                sys.executable,
                "-B",
                str(HERE / "read.py"),
                "--runs",
                str(runs),
                "--out",
                str(out),
            ],
            cwd=HERE,
        )
        assert code == 0
        assert digest_of(runs) == before and digest_of_the_making() == mine
        assert sorted(p.name for p in folder.iterdir()) == ["out.json", "runs"]
        text = out.read_text()
        assert "NaN" not in text and "Infinity" not in text
        found = json.loads(text)
        assert list(found) == ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"]
        assert all(isinstance(r, dict) and "word" in r for r in found.values())
        assert found["S3"]["word"] == "not decided" and found["S1"]["word"] == "pass"
        assert found == json.loads(json.dumps(read.reading_of(read.Records.of(runs))))
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)


def digest_of_the_making() -> str:
    digest = hashlib.sha256()
    for path in sorted(HERE.glob("*.py")) + sorted(HERE.glob("*.md")):
        digest.update(path.name.encode() + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def test_every_number_that_is_written_is_a_number_or_null() -> None:
    def walk(thing: Any) -> None:
        if isinstance(thing, dict):
            for value in thing.values():
                walk(value)
        elif isinstance(thing, list):
            for value in thing:
                walk(value)
        elif isinstance(thing, float):
            assert math.isfinite(thing)

    nan = float("nan")
    walk(read.reading_of(plant(changed={"R": {"L.all": [nan, nan, nan]}})))


def test_the_reading_names_no_other_scorer_and_nothing_of_the_harness() -> None:
    source = Path(read.__file__).read_text()
    assert "scores_second" not in source and "torch" not in source
    # the one word of the harness is in the sentence of a row that cannot be read
    assert source.count("harness") == 1 and NO_SUCH_FORM in source
    assert "sys.path" not in source and "import places" not in source
    assert source.count("power_of_the_rule.py") == 1
    opened = [line for line in source.split("\n") if "write_text" in line or "open(" in line]
    assert len(opened) == 1 and "args.out" in opened[0]  # it writes its one file


def test_a_wiring_fail_on_three_seeds_cannot_count_on_five() -> None:
    # SILENCES.md, A 16: the best case for a pass, three d_i at the bound and two far above
    for high in ("0.03", "0.045", "0.1", "0.3", "1"):
        d = fractions("0.02", "0.02", "0.02", high, high)
        assert read.stays_at_or_below(d[:3], F("0.02"))
        assert not read.counts_at_plus(d, F("0.05"))


# --- under the guard "trained out" no key holds a word of the reading --------------------

GUARD_WORDS = ("trained out: not checked", "not decided: not trained out")


def words_shown(found: dict[str, Any]) -> list[str]:
    """Every text of a row outside its comparisons and its names of sentences."""
    shown: list[str] = []

    def walk(thing: Any) -> None:
        if isinstance(thing, dict):
            for value in thing.values():
                walk(value)
        elif isinstance(thing, list):
            for value in thing:
                walk(value)
        elif isinstance(thing, str):
            shown.append(thing)

    beside = ("sentences", "comparisons", "comparisons_on_five_seeds", "trained_out")
    walk({k: v for k, v in found.items() if k not in beside and "comparisons" not in k})
    return shown


def test_under_the_guard_the_words_of_extra_are_the_guards_word() -> None:
    # protocol 6: "is given no word"; A26, 14: no key of the row holds a word of the reading
    s4 = row("S4", words={"N": "not checked"})
    assert s4["word"] == s4["word_on_three_seeds"] == GUARD_WORDS[0]
    assert s4["extra"]["word_with_thresholds_from_eye_6006"] == GUARD_WORDS[0]
    assert s4["extra"]["depends_on_where_the_threshold_was_set"] is False
    assert s4["comparisons"]["R-N.L.all"]["counts_at_plus_margin"] is True  # given beside
    s4k = row("S4-K", words={"N": "not checked"})
    assert s4k["word"] == s4k["extra"]["wiring"] == s4k["extra"]["depth"] == GUARD_WORDS[0]
    for found in (s4, s4k):
        shown = words_shown(found)
        assert "pass" not in shown and not any(w.startswith("wiring:") for w in shown)
        assert not any(".pass." in name for name in found["sentences"])


def test_the_other_word_of_the_guard_stands_in_extra_too() -> None:
    again = {"R": {}, "N": {}, "2D-V": {}}
    late = {"R": "trained out", "N": "not trained out", "2D-V": "trained out"}
    planted = dict(words={"N": "not trained out"}, at_4000=again, words_4000=late)
    s4, s4k = row("S4", **planted), row("S4-K", **planted)
    assert s4["word"] == s4["extra"]["word_with_thresholds_from_eye_6006"] == GUARD_WORDS[1]
    assert s4k["word"] == s4k["extra"]["wiring"] == s4k["extra"]["depth"] == GUARD_WORDS[1]
    assert s4["comparisons"]["R-N.L.all"]["counts_at_plus_margin"] is True
    assert "pass" not in words_shown(s4) + words_shown(s4k)


def test_under_the_guard_the_word_on_five_seeds_is_the_guards_word_where_there_are_five() -> (
    None
):
    five = row("S4", words={"N": "not checked"}, later={"R": {}, "N": {}})
    assert five["word_on_five_seeds"] == GUARD_WORDS[0]
    assert five["comparisons_on_five_seeds"]["R-N.L.all"]["n"] == 5
    assert five["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    assert row("S4", words={"N": "not checked"})["word_on_five_seeds"] is None
    s4k = row("S4-K", words={"N": "not checked"}, later={"R": {}, "N": {}, "2D-V": {}})
    assert s4k["word_on_five_seeds"] == GUARD_WORDS[0]
    assert s4k["extra"]["wiring"] == s4k["extra"]["depth"] == GUARD_WORDS[0]


def test_under_the_guard_what_is_no_word_is_read_from_the_differences() -> None:
    # FORMAT.md, 2.6; SILENCES 30 of the records: lists and truth values stay as they read
    s5 = row("S5", words={"R": "not checked"})
    assert s5["word"] == GUARD_WORDS[0] and s5["extra"]["passes_on"] == ["P.large", "K2"]
    assert not any(".pass." in name for name in s5["sentences"])
    s3 = row("S3", words={"Z": "not checked"})
    assert s3["extra"]["pass_earned_in"] == [] and s3["extra"]["shortcut"] is None


# --- the recall of a rule beside a difference without seeds -------------------------------


def test_the_recall_of_a_rule_is_its_one_number_also_without_seeds() -> None:
    # FORMAT.md, 2.3; A26, 16
    found = row("S1", leave_out=("H",))["comparisons"]["H-rule.L.all"]
    assert found["n"] == 0 and found["d"] == [] and found["mean"] is None
    assert found["not_decided"] is True and found["caught_nine_in_ten"] is None
    assert found["stays_at_or_below_bound"] is None and found["within_bound_of_0"] is None
    for name in ("all", "wide", "capillary"):
        assert found["rows"][name]["recall_second"] == 0.4
        assert found["rows"][name]["recall_first"] is None
    assert found["rows"]["wide"]["mean"] is None and found["rows_disagree_in_sign"] is None
    cut = row("S2x", cut=3, leave_out=("X",), words={"X": "not checked"})
    held = cut["comparisons"]["R-X.L.all"]  # an arm without seeds has no recall
    assert held["rows"]["all"] == {"recall_first": None, "recall_second": None}
    assert held["stays_at_or_below_bound"] is False and held["within_bound_of_0"] is False


# --- after a cut of seeds 1 and 2 (protocol 6; A26, 13) ----------------------------------

Z_CUT = dict(cut=5, leave_out=("X", "Z_s1", "Z_s2"))
Z_AGAIN = dict(
    words={"X": "not checked", "2D-P": "not checked", "R0": "not checked"},
    words_4000={"R": "trained out", "Z": "trained out"},
)
N_CUT = dict(cut=6, leave_out=("X", "Z_s1", "Z_s2", "N_s1", "N_s2"))
N_AGAIN = dict(
    words={"X": "not checked", "2D-P": "not checked", "N": "not trained out"},
    words_4000={"R": "trained out", "N": "trained out", "2D-V": "trained out"},
)


def test_s3_is_not_decided_from_cut_5_though_three_seeds_of_z_would_fail() -> None:
    # R less Z at 4,000 steps: 0.01 three times in L and in U: it stays, and earns no fail
    words = dict(Z_AGAIN["words"], Z="not trained out")
    found = row("S3", **Z_CUT, at_4000=AGAIN, words=words, words_4000=Z_AGAIN["words_4000"])
    assert found["read_at_steps"] == 4000 and found["comparisons"]["R-Z.L.all"]["n"] == 3
    assert found["comparisons"]["R-Z.L.all"]["stays_at_or_below_bound"] is True
    assert found["comparisons"]["R-Z.U.all"]["stays_at_or_below_bound"] is True
    assert found["word"] == found["word_on_three_seeds"] == "not decided"
    assert found["seeds_3_and_4"]["called"] is False and found["two_readings"] == []
    assert "S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade" not in (
        found["sentences"]
    )
    assert "seeds_1_and_2_of_Z_were_cut" in found["sentences"]


def test_s3_is_not_decided_from_cut_5_though_three_seeds_of_z_would_count() -> None:
    again = {"R": {"L.all": [0.80, 0.81, 0.82]}, "Z": {}}
    words = dict(Z_AGAIN["words"], Z="not trained out")
    found = row("S3", **Z_CUT, at_4000=again, words=words, words_4000=Z_AGAIN["words_4000"])
    assert found["comparisons"]["R-Z.L.all"]["counts_at_plus_margin"] is True
    assert found["word"] == "not decided"  # not "not decided: X was cut"
    assert "S3.not_decided.X_was_cut" not in found["sentences"]
    assert found["extra"]["x_was_cut"] is True and found["extra"]["z_loss_not_told"] is False
    # at cut 3 and 4 the same numbers give the word of addendum 1, A.9
    at_cut_4 = row("S3", cut=4, leave_out=("X",), words={"X": "not checked"})
    assert at_cut_4["word"] == "not decided: X was cut"


def test_s4_is_not_decided_from_cut_6_though_three_seeds_of_n_would_pass() -> None:
    found = row("S4", **N_CUT, at_4000={"R": {}, "N": {}}, **N_AGAIN)
    assert found["read_at_steps"] == 4000 and found["comparisons"]["R-N.L.all"]["n"] == 3
    assert found["comparisons"]["R-N.L.all"]["counts_at_plus_margin"] is True  # given beside
    assert found["comparisons"]["R-N.L.all.eye6006"]["counts_at_plus_margin"] is True
    assert found["word"] == found["word_on_three_seeds"] == "not decided"
    assert found["extra"] == {
        "word_with_thresholds_from_eye_6006": "not decided",
        "depends_on_where_the_threshold_was_set": False,
        "tubes_teach_more": False,
    }
    assert found["seeds_3_and_4"]["called"] is False and found["two_readings"] == []
    assert "S4.pass.the_eye_model_helps_to_find_lumen" not in found["sentences"]
    assert "seeds_1_and_2_of_N_were_cut" in found["sentences"]
    before_the_cut = row("S4", cut=5, leave_out=("X", "Z_s1", "Z_s2"))
    assert before_the_cut["word"] == "pass"


def test_s4_after_cut_6_has_no_two_readings_and_no_fail() -> None:
    # R less N at 4,000 steps: 0.02 three times in L, within in U: "fail" with the ends
    ends = {"L.all": [0.68, 0.69, 0.70], "U.all": [0.495, 0.505, 0.515]}
    found = row("S4", **N_CUT, at_4000={"R": {}, "N": ends}, **N_AGAIN)
    assert found["word"] == "not decided" and found["two_readings"] == []
    uncut = row("S4", changed={"N": ends})
    assert uncut["two_readings"] == [{"place": "within_ends", "word": "fail"}]


def test_the_wiring_half_is_not_decided_from_cut_6_and_the_depth_half_is_read() -> None:
    found = row("S4-K", **N_CUT, at_4000={"R": {}, "N": {}, "2D-V": {}}, **N_AGAIN)
    assert found["comparisons"]["R-N.K2"]["counts_at_plus_margin"] is True
    assert found["comparisons"]["R-N.K2.without_largest"]["counts_at_plus_margin"] is True
    assert found["word"] == "wiring: not decided; depth: pass"
    assert (found["extra"]["wiring"], found["extra"]["depth"]) == ("not decided", "pass")
    assert found["seeds_3_and_4"]["called"] is False
    assert "S4-K.wiring.pass.a_cue_for_artery_and_vein" not in found["sentences"]
    assert "S4-K.depth.pass.depth_helps" in found["sentences"]


def test_a_cut_of_seeds_and_a_guard_together_leave_the_guards_word() -> None:
    late = dict(N_AGAIN["words_4000"], N="not trained out")
    found = row("S4", **N_CUT, at_4000={"R": {}, "N": {}}, words=N_AGAIN["words"])
    assert found["word"] == GUARD_WORDS[0]  # no word "at_4000": not checked
    found = row(
        "S4", **N_CUT, at_4000={"R": {}, "N": {}}, words=N_AGAIN["words"], words_4000=late
    )
    assert found["word"] == GUARD_WORDS[1]
    assert found["extra"]["word_with_thresholds_from_eye_6006"] == GUARD_WORDS[1]


# --- a row that is "fail" by the other reading of a place calls no seeds (A26, 1) --------

# R less N in L: -0.019, -0.019, 0.002 (sd 0.0121); in U: 0.015, 0.016, 0.017
BY_THE_SIZE = {"L.all": [0.719, 0.729, 0.718], "U.all": [0.485, 0.494, 0.503]}
# seeds 3 and 4: R less N is -0.01, -0.01 in L and 0.03, 0.03 in U: five seeds would pass
LATER_WOULD_PASS = {
    "R": {"L.all": [0.73, 0.74], "U.all": [0.53, 0.54]},
    "N": {"L.all": [0.74, 0.75], "U.all": [0.50, 0.51]},
}


def test_s4_that_fails_by_the_other_reading_of_the_size_calls_no_seeds() -> None:
    found = row("S4", changed={"N": BY_THE_SIZE})
    held = found["comparisons"]["R-N.L.all"]
    assert held["not_decided"] is True and held["sd"] > 0.01  # it would call
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "within_size", "word": "fail"}]
    assert found["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    assert "seeds_3_and_4_are_called" not in found["sentences"]


def test_such_a_row_keeps_its_word_though_five_seeds_would_pass() -> None:
    found = row("S4", changed={"N": BY_THE_SIZE}, later=LATER_WOULD_PASS)
    assert found["word_on_five_seeds"] == "pass"
    assert found["word"] == found["word_on_three_seeds"] == "not decided"
    assert found["seeds_3_and_4"]["trained"] is False
    assert found["two_readings"] == [{"place": "within_size", "word": "fail"}]
    assert "S4.pass.the_eye_model_helps_to_find_lumen" not in found["sentences"]


def test_s4_that_fails_only_by_both_places_together_lists_the_pair_and_calls_no_seeds() -> (
    None
):
    # R less N in L: -0.02, -0.02, 0.005 (sd 0.0144); in U: 0.001, 0.002, 0.003
    both = {"L.all": [0.72, 0.73, 0.715], "U.all": [0.499, 0.508, 0.517]}
    found = row("S4", changed={"N": both})
    assert found["comparisons"]["R-N.L.all"]["d"] == pytest.approx([-0.02, -0.02, 0.005])
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "within_ends+within_size", "word": "fail"}]
    assert found["seeds_3_and_4"]["called"] is False
    # where one place alone gives the fail, the pair is not listed
    one = row("S4", changed={"N": BY_THE_SIZE})
    assert [r["place"] for r in one["two_readings"]] == ["within_size"]


def test_within_by_both_places_is_the_two_other_readings_at_once() -> None:
    b = F("0.02")
    d = fractions("-0.02", "-0.02", "0.005")
    assert not read.within_of_0(d, b, with_the_ends=True)
    assert not read.within_of_0(d, b, size_of_the_sum=True)
    assert read.within_of_0(d, b, with_the_ends=True, size_of_the_sum=True)


# 2D-V so that every P of R less 2D-V is 0.019, K2 is 0, 0.005, 0.01 and K2 without the
# largest vessel -0.02, 0.01, 0.04 (sd 0.03)
FIRST_FORM = {
    "P.lumen": [0.881, 0.891, 0.901],
    "P.large": [0.581, 0.591, 0.601],
    "P.capillary": [0.781, 0.791, 0.801],
    "K2": [0.80, 0.805, 0.81],
    "K2.without_largest": [0.72, 0.70, 0.68],
}


def test_s5_that_fails_by_k2_in_its_first_form_calls_no_seeds() -> None:
    found = row("S5", changed={"2D-V": FIRST_FORM})
    held = found["comparisons"]["R-2D-V.K2.without_largest"]
    assert held["not_decided"] is True and held["sd"] == pytest.approx(0.03)
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "S5_fail_K2_first_form", "word": "fail"}]
    assert found["seeds_3_and_4"]["called"] is False
    # the depth half of S4-K reads the same difference, has no such place, and calls
    s4k = row("S4-K", changed={"2D-V": FIRST_FORM})
    assert s4k["extra"]["depth"] == "not decided" and s4k["seeds_3_and_4"]["called"] is True
    # five seeds of R and 2D-V that would pass S5 stand beside and change no word
    later = {"R": {"P.lumen": [0.93, 0.94]}, "2D-V": {"P.lumen": [0.90, 0.91]}}
    beside = row("S5", changed={"2D-V": FIRST_FORM}, later=later)
    assert beside["word_on_five_seeds"] == "pass" and beside["word"] == "not decided"


def test_s2_that_fails_without_a_ceiling_calls_no_seeds_from_its_other_score() -> None:
    # L: H is no ceiling and H less R counts ("fail" by the other reading);
    # U: H is a ceiling and H less R is 0.00, 0.07, 0.035 (sd 0.035): it would call
    changed = {"H": {"L.all": [0.78, 0.79, 0.80], "U.all": [0.50, 0.58, 0.555]}}
    found = row("S2", rules={"L.all": 0.76}, changed=changed)
    assert found["extra"]["word_of_the_score"] == {
        "L": "not read: H is no ceiling",
        "U": "not decided",
    }
    assert found["comparisons"]["H-R.U.all"]["sd"] == pytest.approx(0.035)
    assert found["word"] == "not decided"
    assert found["two_readings"] == [{"place": "S2_fail_without_ceiling", "word": "fail"}]
    assert found["seeds_3_and_4"]["called"] is False
    # the same score calls where no other reading fails the row
    calls = row("S2", changed={"H": {"U.all": [0.50, 0.58, 0.555]}})
    assert calls["two_readings"] == [] and calls["seeds_3_and_4"]["called"] is True


# --- S4-K on five seeds, half by half (A26, 2) -------------------------------------------

OTHERWISE = "S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds"


def test_s4k_a_wiring_half_that_did_not_call_earns_no_pass_from_five_seeds() -> None:
    # wiring: 0.03, 0.035, 0.04 in both forms (sd 0.005: no call); depth in K2: 0, 0.02,
    # 0.04 (sd 0.02: it calls); seeds 3 and 4: wiring 0.08, 0.08; depth 0.02, 0.02 in K2
    changed = {
        "N": {"K2": [0.77, 0.775, 0.78], "K2.without_largest": [0.67, 0.675, 0.68]},
        "2D-V": {"K2": [0.80, 0.79, 0.78]},
    }
    later = {
        "R": {"K2": [0.83, 0.84], "K2.without_largest": [0.73, 0.74]},
        "N": {"K2": [0.75, 0.76], "K2.without_largest": [0.65, 0.66]},
        "2D-V": {"K2": [0.81, 0.82], "K2.without_largest": [0.68, 0.69]},
    }
    three = row("S4-K", changed=changed)
    assert three["word"] == "wiring: not decided; depth: not decided"
    assert three["seeds_3_and_4"]["called"] is True and OTHERWISE not in three["sentences"]
    found = row("S4-K", changed=changed, later=later)
    assert found["seeds_3_and_4"] == {
        "called": True,
        "arms": ["R", "N", "2D-V"],
        "trained": True,
    }
    assert found["word_on_three_seeds"] == "wiring: not decided; depth: not decided"
    assert found["word_on_five_seeds"] == "wiring: pass; depth: not decided"
    assert found["word"] == "wiring: not decided; depth: not decided"
    assert (found["extra"]["wiring"], found["extra"]["depth"]) == ("not decided",) * 2
    assert OTHERWISE in found["sentences"] and "decided_on_five_seeds" in found["sentences"]
    assert "S4-K.wiring.pass.a_cue_for_artery_and_vein" not in found["sentences"]
    assert list(found["extra"]) == [
        "wiring",
        "depth",
        "runs",
        "largest_run_share",
        "sign_against_2D-P_differs",
    ]


def test_s4k_a_depth_pass_that_five_seeds_do_not_bear_out_is_not_decided() -> None:
    # wiring without the largest vessel: 0.10, 0.03, 0.06 (it calls); depth passes on three
    # seeds; seeds 3 and 4: wiring 0.07 and 0.09, depth -0.12, -0.12 in both forms
    changed = {"N": {"K2.without_largest": [0.60, 0.68, 0.66]}}
    later = {
        "R": {"K2": [0.83, 0.84], "K2.without_largest": [0.73, 0.74]},
        "N": {"K2": [0.76, 0.77], "K2.without_largest": [0.64, 0.65]},
        "2D-V": {"K2": [0.95, 0.96], "K2.without_largest": [0.85, 0.86]},
    }
    found = row("S4-K", changed=changed, later=later)
    assert found["word_on_three_seeds"] == "wiring: not decided; depth: pass"
    assert found["word_on_five_seeds"] == "wiring: pass; depth: not decided"
    assert found["word"] == "wiring: pass; depth: not decided"
    assert (found["extra"]["wiring"], found["extra"]["depth"]) == ("pass", "not decided")
    assert OTHERWISE in found["sentences"]
    assert "S4-K.wiring.pass.a_cue_for_artery_and_vein" in found["sentences"]
    assert "S4-K.depth.pass.depth_helps" not in found["sentences"]
    # the rest of extra is of five seeds: the mean of R less 2D-V is now below 0
    assert found["extra"]["sign_against_2D-P_differs"] == ["K2", "K2.without_largest"]


def test_s4k_a_half_that_did_not_call_keeps_its_word_where_five_seeds_give_the_same() -> None:
    changed = {"N": {"K2.without_largest": [0.60, 0.68, 0.66]}}
    later = {
        "R": {"K2": [0.83, 0.84], "K2.without_largest": [0.73, 0.74]},
        "N": {"K2": [0.76, 0.77], "K2.without_largest": [0.64, 0.65]},
        "2D-V": {"K2": [0.78, 0.79], "K2.without_largest": [0.68, 0.69]},
    }
    found = row("S4-K", changed=changed, later=later)
    assert found["word"] == found["word_on_five_seeds"] == "wiring: pass; depth: pass"
    assert OTHERWISE not in found["sentences"]
    # without a call the word of three seeds stands, whatever five seeds say
    beside = row("S4-K", later={"R": {}, "N": {}, "2D-V": {"K2": [0.95, 0.96]}})
    assert beside["word"] == beside["word_on_three_seeds"] == "wiring: pass; depth: pass"
    assert beside["word_on_five_seeds"] == "wiring: pass; depth: not decided"
    assert OTHERWISE not in beside["sentences"]


# --- a score of S2 that is not read calls no seeds (A26, 3) -------------------------------

# H less the best rule in L: 0.03, 0.04, 0.05 (no ceiling); H less R in L: -0.012, 0.008,
# 0.040 (sd 0.026); in U H is a ceiling and H less R is 0.02 three times
NOT_READ = dict(rules={"L.all": 0.69}, changed={"R": {"L.all": [0.732, 0.722, 0.70]}})


def test_s2_a_score_that_is_not_read_calls_no_seeds() -> None:
    found = row("S2", **NOT_READ)
    held = found["comparisons"]["H-R.L.all"]
    assert held["not_decided"] is True and held["sd"] > 0.025
    assert found["extra"]["word_of_the_score"] == {
        "L": "not read: H is no ceiling",
        "U": "stays",
    }
    assert found["word"] == "not decided" and found["two_readings"] == []
    assert found["seeds_3_and_4"] == {"called": False, "arms": [], "trained": False}
    # where H is a ceiling in L the same difference calls
    read_in_l = row("S2", changed=NOT_READ["changed"])
    assert read_in_l["extra"]["word_of_the_score"]["L"] == "not decided"
    assert read_in_l["seeds_3_and_4"]["called"] is True


def test_s2_such_a_row_keeps_its_word_though_five_seeds_would_pass() -> None:
    later = {
        "H": {"L.all": [0.78, 0.78], "U.all": [0.56, 0.57]},
        "R": {"L.all": [0.77, 0.77], "U.all": [0.54, 0.55]},
    }
    found = row("S2", **NOT_READ, later=later)
    assert found["word_on_five_seeds"] == "pass"
    assert found["word"] == found["word_on_three_seeds"] == "not decided"
    assert found["seeds_3_and_4"]["trained"] is False


# --- no test on two or four d_i (protocol 12.7; A26, 4) -----------------------------------


def test_no_test_holds_on_two_d() -> None:
    found = row("S4", leave_out=("N_s2",))
    held = found["comparisons"]["R-N.L.all"]
    assert held["n"] == 2 and held["d"] == pytest.approx([0.1, 0.1])
    assert held["mean"] == pytest.approx(0.1) and held["sd"] == 0.0  # mean and sd are given
    assert held["counts_at_plus_margin"] is False and held["counts_at_minus_margin"] is False
    assert held["stays_at_or_below_bound"] is False and held["within_bound_of_0"] is False
    assert held["not_decided"] is True and held["caught_nine_in_ten"] is None
    assert found["word"] == "not decided" and found["seeds_3_and_4"]["called"] is False
    assert found["extra"]["word_with_thresholds_from_eye_6006"] == "not decided"
    s4k = row("S4-K", leave_out=("N_s2",))
    assert s4k["word"] == "wiring: not decided; depth: pass"


def test_one_d_has_a_mean_and_no_spread_and_no_d_has_neither() -> None:
    one = row("S4", leave_out=("N_s1", "N_s2"))["comparisons"]["R-N.L.all"]
    assert one["n"] == 1 and one["mean"] == pytest.approx(0.1) and one["sd"] is None
    assert one["counts_at_plus_margin"] is False and one["caught_nine_in_ten"] is None
    none = row("S4", leave_out=("N",))["comparisons"]["R-N.L.all"]
    assert none["n"] == 0 and none["mean"] is None and none["sd"] is None


def test_no_test_holds_on_four_d_of_five_seeds() -> None:
    found = row("S4", leave_out=("N_s2",), later={"R": {}, "N": {}})
    held = found["comparisons_on_five_seeds"]["R-N.L.all"]
    assert held["n"] == 4 and held["mean"] == pytest.approx(0.1)
    assert held["counts_at_plus_margin"] is False and held["not_decided"] is True
    assert held["caught_nine_in_ten"] is None
    assert found["word_on_five_seeds"] == "not decided"
    # three d_i among five seeds are no five either
    three_of_five = read.held_of(
        read.TABLE["S4"][0], read.FIVE_SEEDS, 2000, plant(later={"R": {}})
    )
    assert three_of_five.written["n"] == 3 and three_of_five.counts is False
    assert three_of_five.written["caught_nine_in_ten"] is None


# --- step 11: a row reads seeds 3 and 4 at its own steps (A26, 5 and 17) -------------------


def test_each_row_finds_its_own_five_seeds_where_an_arm_has_runs_of_both_steps() -> None:
    # H is late: S1 is read at 4,000 steps and S4 at 2,000; both call, and step 11 made
    # R at both steps. At 4,000 steps R less the rule in L is 0.03, 0.11, 0.07.
    planted = dict(
        words={"H": "not trained out"},
        at_4000={"R": {"L.all": [0.58, 0.66, 0.62]}, "H": {}},
        words_4000={"R": "trained out", "H": "trained out"},
        changed={"N": CALLS},
        later={"R": {"L.all": [0.73, 0.74]}, "N": {"L.all": [0.69, 0.70]}},
        later_4000={"R": {"L.all": [0.66, 0.67]}, "H": {}},
    )
    s4, s1 = row("S4", **planted), row("S1", **planted)
    assert (s4["read_at_steps"], s1["read_at_steps"]) == (2000, 4000)
    assert s4["word_on_three_seeds"] == s1["word_on_three_seeds"] == "not decided"
    five = s4["comparisons_on_five_seeds"]["R-N.L.all"]
    assert five["n"] == 5 and five["d"] == pytest.approx([0.01, 0.05, 0.03, 0.04, 0.04])
    assert s4["word"] == "pass" and s4["seeds_3_and_4"]["trained"] is True
    five = s1["comparisons_on_five_seeds"]["R-rule.L.all"]
    assert five["n"] == 5 and five["d"] == pytest.approx([0.03, 0.11, 0.07, 0.11, 0.12])
    assert s1["word"] == "pass" and s1["seeds_3_and_4"]["trained"] is True
    # with the runs of 4,000 steps alone S4 has no five seeds, and S1 none with those of 2,000
    only_4000 = dict(planted, later=None)
    assert row("S4", **only_4000)["comparisons_on_five_seeds"] is None
    assert row("S4", **only_4000)["sentences"][-1] == "seeds_3_and_4_are_called"
    assert row("S1", **only_4000)["word"] == "pass"
    only_2000 = dict(planted, later_4000=None)
    assert row("S1", **only_2000)["comparisons_on_five_seeds"] is None
    assert row("S1", **only_2000)["word"] == "not decided"
    assert row("S4", **only_2000)["word"] == "pass"


# --- "tubes teach more" wherever N counts above R (A26, 8) ---------------------------------

TUBES_WIN_IN_U = {"U.all": [0.53, 0.54, 0.55]}  # R less N in U: -0.03 three times


def test_s4_tubes_teach_more_is_said_beside_a_pass_too() -> None:
    found = row("S4", changed={"N": TUBES_WIN_IN_U})
    assert found["comparisons"]["R-N.U.all"]["counts_at_minus_margin"] is True
    assert found["word"] == "pass" and found["extra"]["tubes_teach_more"] is True
    assert "S4.tubes_teach_more" in found["sentences"]
    assert "S4.pass.the_eye_model_helps_to_find_lumen" in found["sentences"]


def test_s4_under_the_guard_the_key_is_read_and_its_sentence_is_not_carried() -> None:
    found = row("S4", changed={"N": TUBES_WIN_IN_U}, words={"N": "not checked"})
    assert found["word"] == GUARD_WORDS[0] and found["extra"]["tubes_teach_more"] is True
    assert "S4.tubes_teach_more" not in found["sentences"]


# --- 2D-P beside a row (A26, 9) -----------------------------------------------------------

P_SAYS = "2D-P_is_not_trained_out"


def test_r_as_the_row_reads_it_is_held_against_2d_p() -> None:
    again = {"R": {"K2": [0.90, 0.91, 0.92]}, "2D-V": {}}
    out = {"R": "trained out", "2D-V": "trained out"}
    found = row("S5", words={"R": "not trained out"}, at_4000=again, words_4000=out)
    assert found["read_at_steps"] == 4000
    assert found["comparisons"]["R-2D-P.K2"]["d"] == pytest.approx([0.14] * 3)
    assert found["comparisons"]["R-2D-P.K2"]["n"] == 3
    own = found["comparisons"]["R.own_family-2D-P.K2"]
    assert own["d"] == pytest.approx([0.14] * 3)  # R's own family of the run that is read
    assert found["comparisons_at_2000_steps"]["R-2D-P.K2"]["d"] == pytest.approx([0.04] * 3)
    assert found["comparisons_at_2000_steps"]["R.own_family-2D-P.K2"]["d"] == pytest.approx(
        [0.04] * 3
    )
    assert P_SAYS not in found["sentences"]


def test_2d_p_that_was_trained_again_is_read_at_4000_steps() -> None:
    planted = dict(
        words={"2D-P": "not trained out"},
        at_4000={"2D-P": {"P.large": [0.99, 0.99, 0.99]}},
        words_4000={"2D-P": "trained out"},
    )
    found = row("S5", **planted)
    assert found["read_at_steps"] == 2000 and found["word"] == "pass"  # 2D-P guards no row
    assert found["comparisons"]["R-2D-P.P.large"]["d"] == pytest.approx([-0.39, -0.38, -0.37])
    own = found["comparisons"]["R.own_family-2D-P.P.large"]
    assert own["d"] == pytest.approx([-0.39, -0.38, -0.37])  # the pictures of that run
    assert found["extra"]["sign_against_2D-P_differs"] == ["P.large"]
    assert found["comparisons_at_2000_steps"] is None
    assert list(found["trained_out"]) == ["R", "2D-V", "2D-P"]
    assert found["trained_out"]["2D-P"] == {
        "at_2000": "not trained out",
        "at_4000": "trained out",
    }
    assert P_SAYS not in found["sentences"]
    s4k = row("S4-K", **planted)
    assert list(s4k["trained_out"]) == ["R", "N", "2D-V", "2D-P"]
    assert list(row("S4", **planted)["trained_out"]) == ["R", "N"]
    # a row at 4,000 steps reads both at 4,000, and R at 2,000 beside it
    both = dict(
        words={"2D-P": "not trained out", "R": "not trained out"},
        at_4000={
            "2D-P": {"K2": [0.70, 0.70, 0.70]},
            "R": {"K2": [0.90, 0.91, 0.92]},
            "2D-V": {},
        },
        words_4000={"2D-P": "trained out", "R": "trained out", "2D-V": "trained out"},
    )
    late = row("S5", **both)
    assert late["comparisons"]["R-2D-P.K2"]["d"] == pytest.approx([0.20, 0.21, 0.22])
    assert late["comparisons_at_2000_steps"]["R-2D-P.K2"]["d"] == pytest.approx(
        [0.10, 0.11, 0.12]
    )


def test_a_row_says_where_2d_p_is_not_trained_out() -> None:
    late = dict(words={"2D-P": "not trained out"}, at_4000={"2D-P": {}})
    still = row("S5", **late, words_4000={"2D-P": "not trained out"})
    assert still["word"] == "pass" and P_SAYS in still["sentences"]
    assert still["sentences"].index(P_SAYS) > still["sentences"].index(
        "S5.pass.a_projection_can_show_what_a_volume_adds"
    )
    assert P_SAYS in row("S4-K", **late, words_4000={"2D-P": "not trained out"})["sentences"]
    assert P_SAYS in row("S5", **late)["sentences"]  # no word at 4,000 steps
    assert P_SAYS not in row("S5", **late, words_4000={"2D-P": "trained out"})["sentences"]
    assert P_SAYS not in row("S5")["sentences"]
    # cut 2: the queue writes "not checked" for 2D-P; and where it has no entry
    cut = row("S5", cut=2, leave_out=("2D-P",), words={"2D-P": "not checked"})
    assert cut["word"] == "pass" and P_SAYS in cut["sentences"]
    assert P_SAYS in row("S5", words={"2D-P": "no entry"})["sentences"]
    # carried under a word of the guard; and no row but S4-K and S5 says it
    guarded = row("S5", words={"R": "not checked", "2D-P": "not checked"})
    assert guarded["word"] == GUARD_WORDS[0] and P_SAYS in guarded["sentences"]
    for other in ("S1", "S2", "S2x", "S3", "S4"):
        assert P_SAYS not in row(other, words={"2D-P": "not checked"})["sentences"]


def test_2d_p_without_its_runs_of_4000_steps_has_no_d() -> None:
    found = row("S5", words={"2D-P": "not trained out"})
    assert found["comparisons"]["R-2D-P.K2"]["n"] == 0
    assert found["comparisons"]["R.own_family-2D-P.K2"]["n"] == 0
    assert found["word"] == "pass" and found["extra"]["sign_against_2D-P_differs"] == []


def test_on_five_seeds_a_difference_against_2d_p_stands_as_on_three() -> None:
    later = {"R": {"K2": [0.60, 0.60]}, "2D-V": {}}
    found = row("S5", later=later)
    five, three = found["comparisons_on_five_seeds"], found["comparisons"]
    assert five["R-2D-V.K2"]["n"] == 5 and five["R-2D-P.K2"] == three["R-2D-P.K2"]
    assert five["R.own_family-2D-P.K2"] == three["R.own_family-2D-P.K2"]


# --- the names of the sentences (A26, 11) -------------------------------------------------

NAMES_IN_ORDER = [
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


def test_the_sentences_have_the_names_and_the_order_of_the_format() -> None:
    assert [name for name, _, _, _ in read.SENTENCES] == NAMES_IN_ORDER
    assert len(set(NAMES_IN_ORDER)) == 55
    carried = [name for name, _, kind, _ in read.SENTENCES if kind == read.CARRIED]
    assert carried == NAMES_IN_ORDER[-7:]  # the one on 2D-P and the last six


def test_the_sentences_that_are_said_always() -> None:
    found = {name: row(name)["sentences"] for name in read.ROWS}
    assert found["S2"][:2] == [
        "S2.easier_to_pass_than_in_version_2",
        "S2.rules_were_set_in_the_held_family",
    ]
    assert found["S4-K"][:3] == [
        "S4-K.on_about_32_vessels_of_two_eyes",
        "S4-K.the_references_see_4.5_times_the_A-scans",
        "S4-K.wiring.words_by_the_gate",
    ]
    assert found["S5"][:2] == [
        "S5.the_references_see_4.5_times_the_A-scans",
        "S5.on_about_32_vessels_of_two_eyes",
    ]
    for name in ("S1", "S2", "S2x", "S3", "S4"):
        after = found[name][found[name].index(U_SAYS) + 1 :]
        assert set(after) <= set(NAMES_IN_ORDER[-7:])  # it follows the names of its row
    assert U_SAYS not in found["S4-K"] + found["S5"]
    # under a word of the guard they are carried, with the last six where those apply
    guarded = {name: row(name, words={"R": "not checked"})["sentences"] for name in read.ROWS}
    assert guarded["S2"] == found["S2"][:2] + [U_SAYS, "rows_disagree_in_sign"]
    assert guarded["S4-K"] == found["S4-K"][:3] and guarded["S5"] == found["S5"][:2]
    assert guarded["S4"] == found["S4"][:3] + [U_SAYS]


def test_s5_gives_the_runs_of_k_and_the_share_of_the_largest() -> None:
    found = row("S5")
    assert list(found["extra"]) == [
        "passes_on",
        "stays_on",
        "sign_against_2D-P_differs",
        "every_pixel_marked",
        "runs",
        "largest_run_share",
    ]
    assert found["extra"]["runs"] == {"artery": 17.0, "vein": 15.0}
    assert found["extra"]["largest_run_share"] == {"artery": 0.31, "vein": 0.27}


X_COUNTS = "S3.X_less_Z_counts.X_was_taught_a_hard_physics"


def test_x_less_z_counts_is_said_with_its_sentence_where_s3_does_not_pass() -> None:
    # L: R less Z is 0.04, 0.05, 0.03 (it does not count); X less Z is 0.10, 0.09, 0.12
    changed = {"R": {"L.all": [0.54, 0.56, 0.55]}, "X": {"L.all": [0.60, 0.60, 0.64]}}
    found = row("S3", changed=changed)
    assert found["comparisons"]["X-Z.L.all"]["counts_at_plus_margin"] is True
    assert found["comparisons"]["R-Z.L.all"]["counts_at_plus_margin"] is False
    assert found["word"] == "not decided" and X_COUNTS in found["sentences"]
    assert found["sentences"].index(X_COUNTS) < found["sentences"].index(U_SAYS)
    assert X_COUNTS not in row("S3")["sentences"]  # a pass has the sentence of the pass
    guarded = row("S3", changed=changed, words={"Z": "not checked"})
    assert X_COUNTS not in guarded["sentences"]  # FORMAT.md, 2.9, last paragraph
    # beside a fail too: R less Z stays in L and in U, X less Z is 0.10 in L
    stays = {"Z": {"L.all": [0.69, 0.70, 0.71]}, "X": {"L.all": [0.79, 0.80, 0.81]}}
    fails = row("S3", changed=stays)
    assert fails["comparisons"]["X-Z.L.all"]["counts_at_plus_margin"] is True
    assert fails["word"] == "fail" and X_COUNTS in fails["sentences"]


# --- the helper and the command ------------------------------------------------------------


def test_the_making_holds_no_digest_of_the_helper() -> None:
    # A26, 15: the helper is named in harness/reading.sha256; a making calls it as it stands
    source = Path(read.__file__).read_text()
    helper = hashlib.sha256(read.POWER_OF_THE_RULE.read_bytes()).hexdigest()
    assert helper not in source and "hashlib" not in source and "sha256" not in source


def test_the_command_gives_rows_that_cannot_be_read_and_ends_well() -> None:
    folder = HERE / "tried" / "not_read"
    shutil.rmtree(folder, ignore_errors=True)
    runs, out = folder / "runs", folder / "out.json"
    runs.mkdir(parents=True)
    (runs / "scores.json").write_text("made up: this text is no JSON\n")
    (runs / "test_eyes_begun.json").write_text(json.dumps({"cut": 0}))
    try:
        command = [sys.executable, "-B", str(HERE / "read.py")]
        code = subprocess.call(command + ["--runs", str(runs), "--out", str(out)], cwd=HERE)
        assert code == 0
        found = json.loads(out.read_text())
        assert list(found) == list(read.ROWS)
        assert all(r == {"word": None, "not_read_because": NO_SCORES} for r in found.values())
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)


# --- a helper that cannot be loaded ---------------------------------------------------------

# A26, 19 (d): the making ends with an error and writes no reading, whatever the records hold.
NO_HELPER = {
    "it is not there": None,
    "it is no Python": "def caught_nine_in_ten(:\n",
    "it ends in an error": "raise RuntimeError('planted')\n",
    "it ends the process without an error": "import sys\n\nsys.exit(0)\n",
    "it has no such function": "def caught_eight_in_ten() -> float:\n    return 0.0\n",
    "its name is no function": "caught_nine_in_ten = 0.05\n",
}


def written_runs(runs: Path, records: read.Records | None) -> None:
    """A made-up runs directory: the planted records, or one whose scores are no JSON."""
    (runs / "rules").mkdir(parents=True)
    (runs / "test_eyes_begun.json").write_text(json.dumps({"cut": 0}))
    if records is None:
        (runs / "scores.json").write_text("made up: this text is no JSON\n")
        return
    scores = {"runs": records.runs, "rules": {"main": records.rules_main}}
    (runs / "scores.json").write_text(json.dumps(scores, indent=1))
    (runs / "rules" / "rules.json").write_text(json.dumps({"best_rule": BEST}))
    (runs / "trained_out.json").write_text(json.dumps(records.trained_out))


def beside_another_helper(helper: str | None) -> Path:
    """A copy of the making as deep below a folder of ``tried/`` as the making is below
    ``three_d/exp1``, with ``helper`` as the file in the helper's place (``None``: no
    file stands there). The frozen helper is not touched."""
    folder = HERE / "tried" / "another_helper"
    shutil.rmtree(folder, ignore_errors=True)
    copy_of_the_making = folder / "reading" / "b" / "read.py"
    copy_of_the_making.parent.mkdir(parents=True)
    shutil.copy(HERE / "read.py", copy_of_the_making)
    if helper is not None:
        (folder / "protocol").mkdir()
        (folder / "protocol" / read.POWER_OF_THE_RULE.name).write_text(helper)
        (folder / "protocol" / "elsewhere.py").write_text(ELSEWHERE)
    return copy_of_the_making


def read_by(
    copy_of_the_making: Path, runs: Path, out: Path
) -> subprocess.CompletedProcess[str]:
    """The command as a making is called, started in the folder of the copy."""
    command = [sys.executable, "-B", str(copy_of_the_making)]
    return subprocess.run(
        command + ["--runs", str(runs), "--out", str(out)],
        cwd=copy_of_the_making.parent,
        capture_output=True,
        text=True,
    )


def all_pass_beside(copy_of_the_making: Path) -> tuple[Path, Path]:
    """A made-up runs directory of which every row passes, and a place for ``--out``."""
    folder = copy_of_the_making.parents[2] / "all_pass"
    written_runs(folder / "runs", plant())
    return folder / "runs", folder / "out.json"


def exit_codes_without_a_reading(helper: str | None, why: str) -> list[int]:
    """The exit codes of the command beside ``helper``, on a record of which every row
    passes and on one of which no row can be read. Holds that neither run writes a
    reading or touches its record, and that each names the helper's file."""
    copy_of_the_making = beside_another_helper(helper)
    codes = []
    try:
        # every difference of S1 counts here, so no row of it would ask the helper; and a
        # record of which no row can be read asks it for nothing at all
        for name, records in (("all_pass", plant()), ("no_scores", None)):
            folder = copy_of_the_making.parents[2] / name
            runs, out = folder / "runs", folder / "out.json"
            written_runs(runs, records)
            before = digest_of(runs)
            done = read_by(copy_of_the_making, runs, out)
            assert not out.exists(), (why, name)
            assert sorted(p.name for p in folder.iterdir()) == ["runs"]
            assert digest_of(runs) == before
            assert read.POWER_OF_THE_RULE.name in done.stderr
            codes.append(done.returncode)
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)
    return codes


@pytest.mark.parametrize("why", list(NO_HELPER))
def test_without_the_helper_the_command_ends_with_an_error_and_writes_no_reading(
    why: str,
) -> None:
    codes = exit_codes_without_a_reading(NO_HELPER[why], why)
    assert len(codes) == 2 and all(code != 0 for code in codes), why


# --- a name that can be called and is no function -------------------------------------------

# FORMAT.md, 2.1: "A name that can be called and is no function (an object with a call, a
# class, a built-in) is no function of that name"; A26, 23: "a helper whose function is no
# function" (SILENCES.md, B 23). Each of these can be called as the helper is called and
# gives a number.
CALLED_AND_NO_FUNCTION = {
    "an object that can be called": (
        "class Caught:\n"
        "    def __call__(self, spread, margin, n):\n"
        "        return 0.1\n"
        "\n"
        "\n"
        "caught_nine_in_ten = Caught()\n"
    ),
    "a class": (
        "class caught_nine_in_ten(float):\n"
        "    def __new__(cls, spread, margin, n):\n"
        "        return float.__new__(cls, 0.1)\n"
    ),
    "a built-in function": "caught_nine_in_ten = max\n",
    "a function with some arguments set": (
        "import functools\n"
        "\n"
        "\n"
        "def caught(spread, margin, n, more):\n"
        "    return 0.1\n"
        "\n"
        "\n"
        "caught_nine_in_ten = functools.partial(caught, more=1)\n"
    ),
    "a method of an object": (
        "class Caught:\n"
        "    def caught(self, spread, margin, n):\n"
        "        return 0.1\n"
        "\n"
        "\n"
        "caught_nine_in_ten = Caught().caught\n"
    ),
    "a function behind a cache": (
        "import functools\n"
        "\n"
        "\n"
        "@functools.lru_cache\n"
        "def caught_nine_in_ten(spread, margin, n):\n"
        "    return 0.1\n"
    ),
}
# A26, 24 (b): "what stands under the name caught_nine_in_ten in
# protocol/power_of_the_rule.py is taken only if it is a function of Python defined in that
# file (a def); a class, an object that can be called, a built-in or anything else under
# the name is a helper that cannot be loaded". Each of these is a function of Python that
# can be called as the helper is called and gives a number, and is no def of that name in
# the helper's file (SILENCES.md, B 23).
ELSEWHERE = "def caught_nine_in_ten(spread, margin, n):\n    return 0.1\n"
A_FUNCTION_AND_NO_DEF_OF_THE_FILE = {
    "a function that lambda makes": "caught_nine_in_ten = lambda spread, margin, n: 0.1\n",
    "a def of another name": (
        "def caught(spread, margin, n):\n"
        "    return 0.1\n"
        "\n"
        "\n"
        "caught_nine_in_ten = caught\n"
    ),
    "a def of another name that was given the name": (
        "def caught(spread, margin, n):\n"
        "    return 0.1\n"
        "\n"
        "\n"
        "caught.__name__ = caught.__qualname__ = 'caught_nine_in_ten'\n"
        "caught_nine_in_ten = caught\n"
    ),
    "a def of that name in another file": (
        "import importlib.util\n"
        "from pathlib import Path\n"
        "\n"
        "spec = importlib.util.spec_from_file_location(\n"
        "    'elsewhere', Path(__file__).with_name('elsewhere.py')\n"
        ")\n"
        "elsewhere = importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(elsewhere)\n"
        "caught_nine_in_ten = elsewhere.caught_nine_in_ten\n"
    ),
    "a def of that name made from a text": (
        "exec('def caught_nine_in_ten(spread, margin, n):\\n    return 0.1\\n')\n"
    ),
}
NOT_THE_HELPER = {**CALLED_AND_NO_FUNCTION, **A_FUNCTION_AND_NO_DEF_OF_THE_FILE}
# What a ``def caught_nine_in_ten`` of the helper's file makes is the helper.
A_DEF_OF_THE_FILE = {
    "a def": "def caught_nine_in_ten(spread, margin, n):\n    return 0.123\n",
    "a def as the frozen helper has it": (
        "from __future__ import annotations\n"
        "\n"
        "\n"
        "def caught_nine_in_ten(spread: float, margin: float, n: int) -> float:\n"
        "    return 0.123\n"
    ),
    "a def of that name inside another def": (
        "def made():\n"
        "    def caught_nine_in_ten(spread, margin, n):\n"
        "        return 0.123\n"
        "\n"
        "    return caught_nine_in_ten\n"
        "\n"
        "\n"
        "caught_nine_in_ten = made()\n"
    ),
}


def under_the_name(path: Path) -> Any:
    """What stands under the name ``caught_nine_in_ten`` in a file, loaded by itself."""
    spec = importlib.util.spec_from_file_location("made_up", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return vars(module)["caught_nine_in_ten"]


def helper_of_a_text(text: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Puts a file with ``text`` in the helper's place for the making in memory."""
    folder = HERE / "tried" / "helper_in_memory"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / read.POWER_OF_THE_RULE.name).write_text(text)
    (folder / "elsewhere.py").write_text(ELSEWHERE)
    monkeypatch.setattr(read, "POWER_OF_THE_RULE", folder / read.POWER_OF_THE_RULE.name)
    monkeypatch.setattr(read, "_HELPER", None)
    monkeypatch.setattr(read, "_CAUGHT", {})


@pytest.mark.parametrize("what", list(NOT_THE_HELPER))
def test_a_name_that_can_be_called_and_is_no_def_of_the_file_is_not_the_helper(
    what: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    helper_of_a_text(NOT_THE_HELPER[what], monkeypatch)
    try:
        # it is refused for what it is: called as the helper is called, it gives a number
        called = under_the_name(read.POWER_OF_THE_RULE)
        assert callable(called) and math.isfinite(float(called(0.01, 0.02, 3)))
        is_a_function = isinstance(called, types.FunctionType)
        assert is_a_function is (what in A_FUNCTION_AND_NO_DEF_OF_THE_FILE)
        with pytest.raises(read.HelperNotLoaded):
            read.the_helper()
        # no row is read with it, whatever the records hold
        with pytest.raises(read.HelperNotLoaded):
            read.reading_of(plant())
        with pytest.raises(read.HelperNotLoaded):
            read.reading_of(read.Records(None, None, None, None))
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)


@pytest.mark.parametrize("what", list(NOT_THE_HELPER))
def test_with_a_name_that_is_no_def_of_the_file_the_command_ends_with_exit_code_1(
    what: str,
) -> None:
    # A26, 24 (b): "an error and no reading", on a record of which every row passes and
    # on one of which no row can be read
    assert exit_codes_without_a_reading(NOT_THE_HELPER[what], what) == [1, 1]


@pytest.mark.parametrize("what", list(A_DEF_OF_THE_FILE))
def test_what_a_def_of_that_name_in_the_file_makes_is_the_helper(
    what: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    helper_of_a_text(A_DEF_OF_THE_FILE[what], monkeypatch)
    try:
        found = read.the_helper()
        assert isinstance(found, types.FunctionType)
        assert found.__code__.co_name == "caught_nine_in_ten"
        assert found.__code__.co_filename == str(read.POWER_OF_THE_RULE)
        assert found(0.01, 0.02, 3) == 0.123
        assert read.caught_nine_in_ten(0.01, 0.02, 3) == 0.123
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)


def test_the_command_reads_with_a_def_of_that_name_in_the_file() -> None:
    copy_of_the_making = beside_another_helper(A_DEF_OF_THE_FILE["a def"])
    try:
        runs, out = all_pass_beside(copy_of_the_making)
        done = read_by(copy_of_the_making, runs, out)
        assert done.returncode == 0, done.stderr
        found = json.loads(out.read_text())
        assert list(found) == list(read.ROWS)
        assert found["S1"]["word"] == found["S2"]["word"] == "pass"
        assert {r: found[r]["word"] for r in WORDS_OF_THE_BASE} == WORDS_OF_THE_BASE
        # H less R of S2 stays, and beside it stands what the function gave
        asked = found["S2"]["comparisons"]["H-R.L.all"]
        assert asked["stays_at_or_below_bound"] is True
        assert asked["caught_nine_in_ten"] == 0.123
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)


# --- a helper that ends the process (SILENCES.md, B 24) -------------------------------------

IN_A_CALL = (
    "import sys\n\n\ndef caught_nine_in_ten(spread, margin, n):\n    sys.exit({code})\n"
)
AT_ONCE_IN_A_CALL = (
    "import os\n\n\ndef caught_nine_in_ten(spread, margin, n):\n    os._exit({code})\n"
)
ENDS_THE_PROCESS = {
    "at once while it is loaded": "import os\n\nos._exit({code})\n",
    "in a call": IN_A_CALL,
    "at once in a call": AT_ONCE_IN_A_CALL,
}


@pytest.mark.parametrize("when", list(ENDS_THE_PROCESS))
@pytest.mark.parametrize("code", [0, 3])
def test_a_helper_that_ends_the_process_leaves_its_exit_code_and_no_reading(
    when: str, code: int
) -> None:
    # A26, 24 (c): "A helper that ends the process, while it is loaded or in a call, ends
    # the making with the exit code that the helper gave, 0 among them, and without a
    # reading." No making can stop a file or a function that ends the process at once; a
    # function that asks for the end in a call ends the reading as well (SILENCES.md, B 24).
    copy_of_the_making = beside_another_helper(ENDS_THE_PROCESS[when].format(code=code))
    try:
        # H less R of S2 stays in this record, so the function is called
        runs, out = all_pass_beside(copy_of_the_making)
        done = read_by(copy_of_the_making, runs, out)
        assert done.returncode == code
        assert not out.exists()
        assert sorted(p.name for p in runs.parent.iterdir()) == ["runs"]
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)


def test_a_helper_that_cannot_be_loaded_is_no_error_of_a_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # the helper is asked for before a row is read: its error is not taken for a row's
    monkeypatch.setattr(
        read, "POWER_OF_THE_RULE", HERE / "tried" / "nowhere" / read.POWER_OF_THE_RULE.name
    )
    monkeypatch.setattr(read, "_HELPER", None)
    monkeypatch.setattr(read, "_CAUGHT", {})
    with pytest.raises(read.HelperNotLoaded):
        read.reading_of(plant())
    # also where no row can be read
    with pytest.raises(read.HelperNotLoaded):
        read.reading_of(read.Records(None, None, None, None))


def test_an_error_of_the_helper_in_a_call_is_an_error_of_the_row(
    monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    # FORMAT.md, 2.11: "or the reading of the row ends in an error" (SILENCES.md, B 20)
    def fails(spread: float, margin: float, n: int) -> float:
        raise MemoryError("planted")

    monkeypatch.setattr(read, "_HELPER", fails)
    monkeypatch.setattr(read, "_CAUGHT", {})
    found = read.reading_of(plant())
    # every difference of S1 counts and asks nothing; H less R of S2 stays and asks
    assert found["S1"]["word"] == "pass"
    assert found["S2"] == NOT_READ_AT_ALL
    printed = capfd.readouterr()
    assert "MemoryError" in printed.err and "planted" in printed.err
    assert "MemoryError" not in json.dumps(found)


@pytest.mark.parametrize("code", [0, 3])
def test_a_helper_that_asks_for_the_end_while_it_is_loaded_cannot_be_loaded(
    code: int,
) -> None:
    # A26, 22 (c) and 23: a helper "that ends the process while it is loaded, is a helper
    # that cannot be loaded: an error and no reading". The making can stop ``sys.exit``
    # there and does: its exit code is the making's 1, not the helper's (SILENCES.md, B 24).
    helper = f"import sys\n\nsys.exit({code})\n"
    assert exit_codes_without_a_reading(helper, f"sys.exit({code})") == [1, 1]


def test_the_helper_is_loaded_once_and_called_as_it_stands() -> None:
    first = read.the_helper()
    assert first is read.the_helper() and first.__name__ == "caught_nine_in_ten"
    assert first.__module__ == "power_of_the_rule"
    # A26, 24 (b): the frozen helper is a def of that name in its file
    assert isinstance(first, types.FunctionType)
    assert first.__code__.co_name == "caught_nine_in_ten"
    assert first.__code__.co_filename == str(read.POWER_OF_THE_RULE)
    assert first(0.01, 0.02, 3) == read.caught_nine_in_ten(0.01, 0.02, 3) == 0.033


def test_a_def_that_is_loaded_from_a_cache_beside_the_file_is_the_def_of_the_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The helper's folder may hold a ``__pycache__`` that was written while the folder
    # stood at another place. The code that is loaded from it is the code of the file at
    # the place it is loaded from, and its def is taken (A26, 24 (b)).
    name = read.POWER_OF_THE_RULE.name
    first, second = HERE / "tried" / "first_place", HERE / "tried" / "second_place"
    shutil.rmtree(HERE / "tried", ignore_errors=True)
    first.mkdir(parents=True)
    try:
        (first / name).write_text(A_DEF_OF_THE_FILE["a def"])
        by_time = py_compile.PycInvalidationMode.TIMESTAMP
        py_compile.compile(str(first / name), doraise=True, invalidation_mode=by_time)
        shutil.copytree(first, second)
        # The file is written again with as many letters and the time it had, so the
        # cache still holds for it: 0.123 can only come from the cache.
        times = os.stat(second / name)
        (second / name).write_text(A_DEF_OF_THE_FILE["a def"].replace("0.123", "0.456"))
        os.utime(second / name, ns=(times.st_atime_ns, times.st_mtime_ns))
        monkeypatch.setattr(read, "POWER_OF_THE_RULE", second / name)
        monkeypatch.setattr(read, "_HELPER", None)
        monkeypatch.setattr(read, "_CAUGHT", {})
        found = read.the_helper()
        assert found(0.01, 0.02, 3) == 0.123
        assert found.__code__.co_filename == str(second / name)
    finally:
        shutil.rmtree(HERE / "tried", ignore_errors=True)
