"""Holds the third hand's numbers (``again.json``) against the two makings of the reading,
the scores against the second scorer and against their own per-volume numbers, and the
frozen files against the digests of the freeze.

    /opt/vev/bin/python -B hold.py

Reads below ``harness/runs`` only; writes ``hold.json`` beside itself. The makings' output
files are read; their code is never opened.
"""

from __future__ import annotations

import functools
import hashlib
import json
import math
import subprocess
from pathlib import Path
from typing import Any

import again
import power_of_the_rule_copy


@functools.lru_cache(maxsize=None)
def caught_nine_in_ten(spread: float, margin: float, n: int) -> float:
    """The frozen helper's function, from a copy of its file (the same bytes)."""
    return power_of_the_rule_copy.caught_nine_in_ten(spread, margin, n)

HERE = Path(__file__).resolve().parent
RUNS = again.RUNS
TOLERANCE = 1e-9
SCORERS = 1e-6
FROZEN_HELPER = "f1b6694ca34946f36c2c6237df4a1899cc91cffe4cc344845f2979b610dc485e"

# The name that a making gives a deciding difference -> the name of again.py.
DECIDING = {
    "S1": {
        **{f"R-rule.{n}": f"R less best rule, {n}" for n in ("L.all", "L.capillary", "U.all", "U.capillary")},
        **{f"H-rule.{n}": f"H less best rule, {n}" for n in ("L.all", "U.all")},
    },
    "S2": {
        **{f"H-R.{n}": f"H less R, {n}" for n in ("L.all", "U.all")},
        **{f"H-rule.{n}": f"H less best rule, {n}" for n in ("L.all", "U.all")},
    },
    "S2x": {f"R-X.{n}": f"R less X, {n}" for n in ("L.all", "U.all")},
    "S3": {
        **{f"R-Z.{n}": f"R less Z, {n}" for n in ("L.all", "U.all")},
        **{f"X-Z.{n}": f"X less Z, {n}" for n in ("L.all", "U.all")},
        **{f"Z-{o}.{e}": f"Z less {o}, {e}" for o in ("X", "R") for e in ("e.L", "e.U")},
    },
    "S4": {f"R-N.{n}": f"R less N, {n}" for n in ("L.all", "U.all")},
    "S4-K": {
        **{f"R-N.{f}": f"wiring: R less N, {f}" for f in ("K2", "K2.without_largest")},
        **{f"R-2D-V.{f}": f"depth: R less 2D-V, {f}" for f in ("K2", "K2.without_largest")},
    },
    "S5": {
        f"R-2D-V.{s}": f"R less 2D-V, {s}"
        for s in ("P.lumen", "P.large", "P.capillary", "K2", "K2.without_largest")
    },
}
FOUR_PICTURES = (
    "picture_field6007_q0.npz",
    "picture_field6007_q1.npz",
    "picture_field6008_q0.npz",
    "picture_field6008_q1.npz",
)
READ_BY_A_TEST = (
    "L.all",
    "L.capillary",
    "U.all",
    "U.capillary",
    "K2",
    "K2.without_largest",
    "P.lumen",
    "P.large",
    "P.capillary",
    "e.L",
    "e.U",
)
BESIDE_ROWS = ("L.wide", "L.all.recall", "L.wide.recall", "L.capillary.recall",
               "U.wide", "U.all.recall", "U.wide.recall", "U.capillary.recall")


def same_number(a: Any, b: Any, tolerance: float) -> tuple[bool, float]:
    """Two numbers are the same when both are no number, or differ by the tolerance at
    most. Returns the verdict and the size of the difference."""
    if a is None or b is None:
        return a is None and b is None, 0.0
    a, b = float(a), float(b)
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b), 0.0
    return abs(a - b) <= tolerance, abs(a - b)


class Held:
    """Counts what was held and keeps what differed."""

    def __init__(self) -> None:
        self.numbers = 0
        self.tests = 0
        self.words = 0
        self.largest = 0.0
        self.differences: list[dict[str, Any]] = []

    def number(self, where: str, mine: Any, theirs: Any, tolerance: float = TOLERANCE) -> None:
        self.numbers += 1
        same, size = same_number(mine, theirs, tolerance)
        self.largest = max(self.largest, size)
        if not same:
            self.differences.append({"where": where, "mine": mine, "theirs": theirs, "kind": "number"})

    def test(self, where: str, mine: Any, theirs: Any) -> None:
        self.tests += 1
        if mine != theirs:
            self.differences.append({"where": where, "mine": mine, "theirs": theirs, "kind": "test"})

    def word(self, where: str, mine: Any, theirs: Any) -> None:
        self.words += 1
        if mine != theirs:
            self.differences.append({"where": where, "mine": mine, "theirs": theirs, "kind": "word"})

    def summary(self) -> dict[str, Any]:
        return {
            "numbers_held": self.numbers,
            "tests_held": self.tests,
            "words_held": self.words,
            "largest_difference_of_a_number": self.largest,
            "differences": self.differences,
        }


def beside_comparisons(scores: again.Scores, steps: int) -> dict[str, dict[str, list[float]]]:
    """Differences that a making gives and that no test of a row reads, by my reading of
    the texts: N with the thresholds of eye 6006 and the score without a threshold (4.2);
    R against 2D-P on the twelve main scans and, in R's own family, on the four scans
    q = 0, 1 (addendum 1, A.10). 2D-P was not trained again, so its runs are those of
    2,000 steps at either number of steps of R."""
    runs = scores.scores["runs"]

    def main(arm: str, name: str, at: int, part: str = "own") -> list[float]:
        return [float(runs[again.run_name(arm, s, at)][part]["main"][name]) for s in again.SEEDS]

    found: dict[str, dict[str, list[float]]] = {"S4": {}, "S4-K": {}, "S5": {}}
    for number in ("L.all", "U.all"):
        found["S4"][f"R-N.{number}.eye6006"] = {
            "first": main("R", number, steps),
            "second": main("N", number, steps, "eye6006"),
        }
    name = "area_under_precision_recall.once"
    found["S4"][f"R-N.{name}"] = {"first": main("R", name, steps), "second": main("N", name, steps)}
    for form in ("K2", "K2.without_largest"):
        found["S4-K"][f"R-2D-P.{form}"] = {
            "first": main("R", form, steps),
            "second": main("2D-P", form, 2000),
        }
    for score in ("P.lumen", "P.large", "P.capillary", "K2", "K2.without_largest"):
        found["S5"][f"R-2D-P.{score}"] = {
            "first": main("R", score, steps),
            "second": main("2D-P", score, 2000),
        }
        own = [
            float(runs[again.run_name("R", s, steps)]["own"]["own_family"][score])
            for s in again.SEEDS
        ]
        four = []
        for s in again.SEEDS:
            per_volume = runs[again.run_name("2D-P", s, 2000)]["own"]["per_volume"]
            values = [float(per_volume[p][score]) for p in FOUR_PICTURES]
            values = [v for v in values if not math.isnan(v)]
            four.append(math.fsum(values) / len(values))
        found["S5"][f"R.own_family-2D-P.{score}"] = {"first": own, "second": four}
    return found


def rows_beside(scores: again.Scores, making: dict[str, Any], steps: int) -> dict[str, Any] | None:
    """The rows "wide" and "capillary" and the recalls that stand beside a reading of L or
    U in the row "all" (protocol, 3.6 and section 5), from the names of the making's entry."""
    score = making["score"]
    if not score.endswith(".all") or "rows" not in making:
        return None
    letter = score.split(".")[0]
    runs = scores.scores["runs"]
    part = "eye6006" if making.get("thresholds") == "eye6006" else "own"

    def of(who: str, name: str, which: str) -> list[float]:
        if who.startswith("rule"):
            return [float(scores.scores["rules"]["main"][who][name])] * len(again.SEEDS)
        return [
            float(runs[again.run_name(who, s, steps)][which]["main"][name]) for s in again.SEEDS
        ]

    found: dict[str, Any] = {}
    for row in ("all", "wide", "capillary"):
        entry: dict[str, Any] = {}
        first = of(making["first"], f"{letter}.{row}", "own")
        second = of(making["second"], f"{letter}.{row}", making.get("_second_part", part))
        entry["mean"] = again.mean_of([a - b for a, b in zip(first, second)])
        entry["recall_first"] = again.mean_of(of(making["first"], f"{letter}.{row}.recall", "own"))
        entry["recall_second"] = again.mean_of(
            of(making["second"], f"{letter}.{row}.recall", making.get("_second_part", part))
        )
        found[row] = entry
    signs = {math.copysign(1.0, found[row]["mean"]) for row in ("all", "wide", "capillary") if found[row]["mean"] != 0.0}
    found["disagree_in_sign"] = len(signs) > 1
    return found


def against_a_making(
    mine: dict[str, Any], scores: again.Scores, making: dict[str, Any], name: str
) -> dict[str, Any]:
    held = Held()
    margins: list[dict[str, Any]] = []
    not_decided: list[dict[str, Any]] = []
    caught: list[dict[str, Any]] = []
    beside_held = Held()
    for row, entry in making.items():
        own = mine["rows"][row]
        # the word, the steps, the guard, the call
        held.word(f"{name} {row} word", own["word"], entry["word"])
        held.word(f"{name} {row} word_on_three_seeds", own["word"], entry["word_on_three_seeds"])
        held.word(f"{name} {row} word_on_five_seeds", None, entry["word_on_five_seeds"])
        held.word(f"{name} {row} read_at_steps", own["guard"]["read_at"], entry["read_at_steps"])
        held.word(f"{name} {row} seeds_3_and_4.called", own["seeds_3_and_4_called"], entry["seeds_3_and_4"]["called"])
        held.word(f"{name} {row} cut", mine["cut"]["cut"], entry["cut"])
        for arm in again.ARMS_OF_ROW[row]:
            for at in ("at_2000", "at_4000"):
                my_word = mine["trained_out"]["from_the_records"][arm].get(at, {}).get("word")
                held.word(
                    f"{name} {row} trained_out {arm} {at}", my_word, entry["trained_out"].get(arm, {}).get(at)
                )
        extra_arms = sorted(set(entry["trained_out"]) - set(again.ARMS_OF_ROW[row]))
        for arm in extra_arms:  # an arm that stands beside (2D-P): held as well, and said
            for at in ("at_2000", "at_4000"):
                my_word = mine["trained_out"]["from_the_records"][arm].get(at, {}).get("word")
                beside_held.word(
                    f"{name} {row} trained_out {arm} {at} (beside)", my_word, entry["trained_out"][arm].get(at)
                )
        if row == "S1":
            held.word(f"{name} S1 best_rule", mine["best_rule"], entry["extra"]["best_rule"])

        for part, steps in (("comparisons", own["guard"]["read_at"]), ("comparisons_at_2000_steps", 2000)):
            theirs_all = entry[part]
            deciding = DECIDING[row]
            beside = beside_comparisons(scores, steps).get(row, {})
            for key, theirs in theirs_all.items():
                where = f"{name} {row} {part} {key}"
                if key in deciding:
                    own_c = own["comparisons"][str(steps)][deciding[key]]
                    d = own_c["d"]
                    counter = held
                    # the margin and the bound of my reading of the text
                    my_margins = sorted({v for k, v in _lines(own_c).items() if k.startswith("counts")})
                    my_bounds = sorted({v for k, v in _lines(own_c).items() if not k.startswith("counts")})
                    margins.append(
                        {
                            "where": where,
                            "margin_of_the_making": theirs["margin"],
                            "margins_of_my_reading": my_margins,
                            "bound_of_the_making": theirs["bound"],
                            "bounds_of_my_reading": my_bounds,
                            "margin_same": my_margins == [theirs["margin"]],
                            "bound_same": (my_bounds == [theirs["bound"]])
                            or (not my_bounds and theirs["bound"] is None),
                        }
                    )
                elif key in beside:
                    d = [a - b for a, b in zip(beside[key]["first"], beside[key]["second"])]
                    counter = beside_held
                else:
                    held.differences.append({"where": where, "kind": "a comparison that I do not have"})
                    continue
                if len(d) != theirs["n"] or len(d) != len(theirs["d"]):
                    counter.differences.append({"where": where, "kind": "n", "mine": len(d), "theirs": theirs["n"]})
                    continue
                for i, (a, b) in enumerate(zip(d, theirs["d"])):
                    counter.number(f"{where} d_{i}", a, b)
                mean, sd = again.mean_of(d), again.sd_of(d)
                counter.number(f"{where} mean", mean, theirs["mean"])
                counter.number(f"{where} sd", sd, theirs["sd"])
                margin, bound = theirs["margin"], theirs["bound"]
                tests = {
                    "counts_at_plus_margin": again.counts_at(d, margin),
                    "counts_at_minus_margin": again.counts_at_minus(d, margin),
                    "stays_at_or_below_bound": None if bound is None else again.stays_at_or_below(d, bound),
                    "within_bound_of_0": None if bound is None else again.within(d, bound),
                }
                for test, value in tests.items():
                    counter.test(f"{where} {test}", value, theirs[test])
                if key in deciding:
                    # "not decided" of one difference, by the tests that the text names
                    # for it (my reading) and by all tests at the making's margin and bound
                    by_the_text = not any(own_c["tests"].values())
                    by_all = not any(bool(v) for v in tests.values())
                    not_decided.append(
                        {
                            "where": where,
                            "making": theirs["not_decided"],
                            "by_the_tests_the_text_names_for_it": by_the_text,
                            "by_all_four_tests_at_the_makings_margin_and_bound": by_all,
                            "tests_true": [k for k, v in tests.items() if v],
                        }
                    )
                # what a "no" would have caught, by a copy of the frozen helper
                theirs_caught = theirs.get("caught_nine_in_ten")
                if theirs_caught is not None:
                    own_caught = caught_nine_in_ten(sd, margin, len(d))
                    caught.append(
                        {"where": where, "mine": own_caught, "theirs": theirs_caught,
                         "same": abs(own_caught - theirs_caught) <= TOLERANCE,
                         "deciding": key in deciding}
                    )
                else:
                    caught.append(
                        {"where": where, "mine": None, "theirs": None,
                         "counts": bool(tests["counts_at_plus_margin"] or tests["counts_at_minus_margin"]),
                         "same": True, "deciding": key in deciding}
                    )
                rows = rows_beside(scores, {**theirs, "_second_part": "eye6006" if key.endswith(".eye6006") else "own"}, steps)
                if rows is not None:
                    for r in ("all", "wide", "capillary"):
                        for field in ("mean", "recall_first", "recall_second"):
                            if field in theirs["rows"].get(r, {}):
                                beside_held.number(f"{where} rows.{r}.{field}", rows[r][field], theirs["rows"][r][field])
                    beside_held.test(f"{where} rows_disagree_in_sign", rows["disagree_in_sign"], theirs["rows_disagree_in_sign"])
            for key in deciding:
                if key not in theirs_all:
                    held.differences.append({"where": f"{name} {row} {part} {key}", "kind": "a deciding difference that the making does not have"})
    return {
        "deciding": held.summary(),
        "beside": beside_held.summary(),
        "margins_and_bounds": {
            "held": len(margins),
            "not_the_same": [m for m in margins if not (m["margin_same"] and m["bound_same"])],
        },
        "not_decided_of_a_difference": {
            "held": len(not_decided),
            "making_differs_from_the_tests_the_text_names": [
                n for n in not_decided if n["making"] != n["by_the_tests_the_text_names_for_it"]
            ],
            "making_differs_from_all_four_tests": [
                n for n in not_decided if n["making"] != n["by_all_four_tests_at_the_makings_margin_and_bound"]
            ],
        },
        "caught_nine_in_ten": {
            "held": len([c for c in caught if c["theirs"] is not None]),
            "not_the_same": [c for c in caught if not c["same"]],
            "null_where_it_does_not_count": [c["where"] for c in caught if c["theirs"] is None and not c.get("counts", True)],
            "number_where_it_counts": [],
        },
    }


def keys_beside_the_word(
    mine: dict[str, Any], scores: again.Scores, making: dict[str, Any], name: str
) -> dict[str, Any]:
    """The keys that a making gives beside the word of a row and that are no words (which
    scores count, stay or are within; the runs of K; the floor of P), made again from my
    own tests at the steps the row is read at. Under the guard none of them is a word of
    the row, and no sentence is made of them here: only whether the making's lists are the
    lists that my tests give."""
    held = Held()

    def tests(row: str, difference: str) -> dict[str, bool]:
        steps = str(mine["rows"][row]["guard"]["read_at"])
        return mine["rows"][row]["comparisons"][steps][difference]["tests"]

    def t(row: str, difference: str, test: str) -> bool:
        return bool(tests(row, difference)[test])

    letters = {"L": "L.all", "U": "U.all"}
    extra = {row: entry["extra"] for row, entry in making.items()}

    s1 = extra["S1"]
    held.word(f"{name} S1 fails_in", [
        k for k, n in letters.items()
        if t("S1", f"R less best rule, {n}", "stays_at_or_below 0.02")
        and t("S1", f"H less best rule, {n}", "counts_at_plus 0.05")
    ], s1["fails_in"])
    held.word(f"{name} S1 nothing_to_learn_in", [
        k for k, n in letters.items()
        if t("S1", f"R less best rule, {n}", "stays_at_or_below 0.02")
        and not t("S1", f"H less best rule, {n}", "counts_at_plus 0.05")
    ], s1["nothing_to_learn_in"])

    def of_s2(n: str) -> str:
        if not t("S2", f"H less best rule, {n}", "counts_at_plus 0.05"):
            return "not read: H is no ceiling"
        if t("S2", f"H less R, {n}", "counts_at_plus 0.05"):
            return "counts"
        if t("S2", f"H less R, {n}", "stays_at_or_below 0.05"):
            return "stays"
        return "not decided"

    held.word(f"{name} S2 word_of_the_score", {k: of_s2(n) for k, n in letters.items()},
              extra["S2"]["word_of_the_score"])

    held.word(f"{name} S2x counts_in", [k for k, n in letters.items()
                                        if t("S2x", f"R less X, {n}", "counts_at_plus 0.05")],
              extra["S2x"]["counts_in"])
    held.word(f"{name} S2x within_in", [k for k, n in letters.items()
                                        if t("S2x", f"R less X, {n}", "within 0.02")],
              extra["S2x"]["within_in"])
    held.word(f"{name} S2x x_was_cut", mine["cut"]["cut"] >= 3, extra["S2x"]["x_was_cut"])

    earned = [k for k, n in letters.items()
              if t("S3", f"R less Z, {n}", "counts_at_plus 0.05")
              and t("S3", f"X less Z, {n}", "counts_at_plus 0.05")]
    held.word(f"{name} S3 pass_earned_in", earned, extra["S3"]["pass_earned_in"])
    held.word(f"{name} S3 z_loss_not_told", any(
        t("S3", f"R less Z, {n}", "counts_at_plus 0.05")
        and not t("S3", f"X less Z, {n}", "counts_at_plus 0.05") for n in letters.values()
    ), extra["S3"]["z_loss_not_told"])
    held.word(f"{name} S3 shortcut", None, extra["S3"]["shortcut"])
    held.word(f"{name} S3 x_was_cut", mine["cut"]["cut"] >= 3, extra["S3"]["x_was_cut"])

    held.word(f"{name} S4 tubes_teach_more", any(
        t("S4", f"R less N, {n}", "counts_at_minus 0.02") for n in letters.values()
    ), extra["S4"]["tubes_teach_more"])
    held.word(f"{name} S4 word_with_thresholds_from_eye_6006", mine["rows"]["S4"]["word"],
              extra["S4"]["word_with_thresholds_from_eye_6006"])
    held.word(f"{name} S4-K wiring", mine["rows"]["S4-K"]["word"], extra["S4-K"]["wiring"])
    held.word(f"{name} S4-K depth", mine["rows"]["S4-K"]["word"], extra["S4-K"]["depth"])

    forms = ("K2", "K2.without_largest")
    labels = ("P.lumen", "P.large", "P.capillary")
    passes = [s for s in labels if t("S5", f"R less 2D-V, {s}", "counts_at_plus 0.02")]
    if all(t("S5", f"R less 2D-V, {f}", "counts_at_plus 0.02") for f in forms):
        passes.append("K2")
    stays = [s for s in labels if t("S5", f"R less 2D-V, {s}", "stays_at_or_below 0.02")]
    if all(t("S5", f"R less 2D-V, {f}", "stays_at_or_below 0.02") for f in forms):
        stays.append("K2")
    held.word(f"{name} S5 passes_on", passes, extra["S5"]["passes_on"])
    held.word(f"{name} S5 stays_on", stays, extra["S5"]["stays_on"])

    # numbers beside K and P: of arm R at the steps the row is read at, the mean of the
    # three seeds (the runs of K and the floor of P are of the truth and so of every run)
    runs = scores.scores["runs"]

    def of_r(row: str, key: str) -> float:
        steps = mine["rows"][row]["guard"]["read_at"]
        return again.mean_of([
            float(runs[again.run_name("R", s, steps)]["own"]["main"][key]) for s in again.SEEDS
        ])

    for row in ("S4-K", "S5"):
        for kind in ("artery", "vein"):
            held.number(f"{name} {row} runs.{kind}", of_r(row, f"runs.{kind}"), extra[row]["runs"][kind])
            held.number(f"{name} {row} largest_run_share.{kind}",
                        of_r(row, f"largest_run_share.{kind}"), extra[row]["largest_run_share"][kind])
    for label in labels:
        held.number(f"{name} S5 every_pixel_marked {label}",
                    of_r("S5", f"{label}.every_pixel_marked"), extra["S5"]["every_pixel_marked"][label])
    return held.summary()


def _lines(comparison: dict[str, Any]) -> dict[str, float]:
    return {name: float(name.split(" ")[1]) for name in comparison["tests"]}


def against_the_second_scorer(scores: dict[str, Any], second: dict[str, Any]) -> dict[str, Any]:
    """Every score that a test reads, volume by volume, for every run and every rule: the
    harness's number beside the second scorer's (the same volumes, found by the directory
    of the answers and the name of the volume)."""
    answers = second["answers"]
    by_run: dict[str, Any] = {}
    numbers = 0
    largest = 0.0
    apart: list[dict[str, Any]] = []
    one_alone: list[str] = []

    def directory(run: str, part: str) -> str:
        return str(RUNS / run / f"test_answers_{part}")

    for run, parts in scores["runs"].items():
        entry = {"numbers": 0, "largest_difference": 0.0, "volumes": 0}
        for part, sealed in parts.items():
            theirs = answers.get(directory(run, part))
            if theirs is None:
                one_alone.append(f"{run}/{part}: no second score")
                continue
            for volume, own in sealed["per_volume"].items():
                other = theirs.get(volume.removesuffix(".npz"))
                if other is None:
                    one_alone.append(f"{run}/{part}/{volume}: no second score")
                    continue
                entry["volumes"] += 1
                for name in READ_BY_A_TEST:
                    if name not in own and name not in other:
                        continue
                    if (name in own) != (name in other):
                        one_alone.append(f"{run}/{part}/{volume}/{name}")
                        continue
                    same, size = same_number(own[name], other[name], SCORERS)
                    numbers += 1
                    entry["numbers"] += 1
                    entry["largest_difference"] = max(entry["largest_difference"], size)
                    largest = max(largest, size)
                    if not same:
                        apart.append({"run": run, "set": part, "volume": volume, "name": name,
                                      "harness": own[name], "second": other[name]})
        by_run[run] = entry
    rules_entry: dict[str, Any] = {}
    for key, volumes in scores["rules"]["per_volume"].items():
        if key.startswith("prior_"):
            continue
        theirs = answers.get(str(RUNS / "rules" / key / "test_answers"))
        entry = {"numbers": 0, "largest_difference": 0.0, "volumes": 0}
        if theirs is None:
            one_alone.append(f"rules/{key}: no second score")
            continue
        for volume, own in volumes.items():
            other = theirs.get(volume.removesuffix(".npz"))
            if other is None:
                one_alone.append(f"rules/{key}/{volume}: no second score")
                continue
            entry["volumes"] += 1
            for name in ("L.all", "L.capillary", "U.all", "U.capillary"):
                if name not in own or name not in other:
                    if (name in own) != (name in other):
                        one_alone.append(f"rules/{key}/{volume}/{name}")
                    continue
                same, size = same_number(own[name], other[name], SCORERS)
                numbers += 1
                entry["numbers"] += 1
                entry["largest_difference"] = max(entry["largest_difference"], size)
                largest = max(largest, size)
                if not same:
                    apart.append({"rule": key, "volume": volume, "name": name,
                                  "harness": own[name], "second": other[name]})
        rules_entry[key] = entry
    arms: dict[str, int] = {}
    for run in by_run:
        arms[run.split("_s")[0]] = arms.get(run.split("_s")[0], 0) + 1
    return {
        "tolerance": SCORERS,
        "numbers_held": numbers,
        "largest_difference": largest,
        "apart": apart,
        "one_scorer_alone": one_alone,
        "runs_held_of_each_arm": arms,
        "by_run": by_run,
        "by_rule": rules_entry,
        "same_to_1e-6": not apart and not one_alone,
    }


def main_against_per_volume(scores: dict[str, Any]) -> dict[str, Any]:
    """The main score of every run and of every rule beside the mean of its per-volume
    numbers over the twelve main test volumes (a volume without a number left out)."""
    numbers = 0
    largest = 0.0
    apart: list[dict[str, Any]] = []
    volumes_without_a_number: dict[str, int] = {}
    runs_held = 0

    def is_main(volume: str) -> bool:
        return volume.startswith("held_") or volume.startswith("picture_")

    for run, parts in scores["runs"].items():
        for part, sealed in parts.items():
            runs_held += 1
            main = [v for k, v in sealed["per_volume"].items() if is_main(k)]
            if len(main) != 12:
                apart.append({"run": run, "set": part, "main_volumes": len(main)})
                continue
            for name in READ_BY_A_TEST + BESIDE_ROWS:
                if name not in sealed["main"]:
                    continue
                values = [float(v[name]) for v in main]
                kept = [v for v in values if not math.isnan(v)]
                if len(kept) < len(values) and name in READ_BY_A_TEST:
                    key = f"{run}/{part}/{name}"
                    volumes_without_a_number[key] = len(values) - len(kept)
                mean = math.fsum(kept) / len(kept) if kept else float("nan")
                same, size = same_number(mean, sealed["main"][name], 1e-12)
                numbers += 1
                largest = max(largest, size)
                if not same:
                    apart.append({"run": run, "set": part, "name": name, "mean_of_the_volumes": mean,
                                  "main": sealed["main"][name]})
    for key, volumes in scores["rules"]["per_volume"].items():
        if key.startswith("prior_"):
            continue
        main = [v for k, v in volumes.items() if is_main(k)]
        number = key.split("_", 1)[1]
        for name in (number, number + ".recall"):
            if name not in scores["rules"]["main"][key]:
                continue
            values = [float(v[name]) for v in main]
            kept = [v for v in values if not math.isnan(v)]
            mean = math.fsum(kept) / len(kept) if kept else float("nan")
            same, size = same_number(mean, scores["rules"]["main"][key][name], 1e-12)
            numbers += 1
            largest = max(largest, size)
            if len(main) != 12 or not same:
                apart.append({"rule": key, "name": name, "main_volumes": len(main),
                              "mean_of_the_volumes": mean, "main": scores["rules"]["main"][key][name]})
    return {
        "tolerance": 1e-12,
        "runs_and_sets_held": runs_held,
        "numbers_held": numbers,
        "largest_difference": largest,
        "apart": apart,
        "volumes_without_a_number_in_a_score_that_a_test_reads": volumes_without_a_number,
        "same": not apart,
    }


def against_the_freeze() -> dict[str, Any]:
    freeze = json.loads((RUNS / "freeze.json").read_text())
    found = {}
    for name in ("scores.json", "scores_second.json", "trained_out.json", "test_eyes_begun.json",
                 "rules/rules.json", "scores_step_11.json"):
        path = RUNS / name
        entry: dict[str, Any] = {"in_the_freeze": freeze["files"].get(name)}
        if path.exists():
            entry["sha256_now"] = again.sha256_of(path)
            entry["same"] = entry["sha256_now"] == entry["in_the_freeze"]
        else:
            entry["sha256_now"] = None
            entry["exists"] = False
        found[name] = entry
    for run in sorted(p.name for p in RUNS.iterdir() if (p / "record.json").exists()):
        if "_s0" not in run:
            continue
        name = f"{run}/record.json"
        found[name] = {
            "in_the_freeze": freeze["files"].get(name),
            "sha256_now": again.sha256_of(RUNS / name),
        }
        found[name]["same"] = found[name]["in_the_freeze"] == found[name]["sha256_now"]
    return {
        "freeze_written": freeze["written"],
        "freeze_sha256": again.sha256_of(RUNS / "freeze.json"),
        "files_in_the_freeze": len(freeze["files"]),
        "two_scorers_by_the_freeze": {
            k: freeze["two_scorers"][k]
            for k in ("numbers_compared", "largest_difference", "agree_to_1e-6", "disagreements", "agree")
        },
        "files": found,
        "all_that_exist_are_the_same": all(v.get("same", True) for v in found.values()),
    }


def main() -> None:
    assert again.sha256_of(HERE / "power_of_the_rule_copy.py") == FROZEN_HELPER
    mine = json.loads((HERE / "again.json").read_text())
    scores = again.Scores()
    makings = {
        name: json.loads((RUNS / "makings" / f"{name}.json").read_text())
        for name in ("making_1", "making_2")
    }
    result: dict[str, Any] = {
        "written": subprocess.run(
            ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True, check=True
        ).stdout.strip(),
        "makings_sha256": {
            name: again.sha256_of(RUNS / "makings" / f"{name}.json") for name in makings
        },
        "against_the_makings": {
            name: against_a_making(mine, scores, making, name) for name, making in makings.items()
        },
        "keys_beside_the_word": {
            name: keys_beside_the_word(mine, scores, making, name)
            for name, making in makings.items()
        },
        "against_the_second_scorer": against_the_second_scorer(
            scores.scores, json.loads((RUNS / "scores_second.json").read_text())
        ),
        "main_against_per_volume": main_against_per_volume(scores.scores),
        "against_the_freeze": against_the_freeze(),
    }
    (HERE / "hold.json").write_text(json.dumps(result, indent=1))
    for name, found in result["against_the_makings"].items():
        d = found["deciding"]
        b = found["beside"]
        print(name, "deciding:", d["numbers_held"], "numbers,", d["tests_held"], "tests,", d["words_held"],
              "words; largest difference", d["largest_difference_of_a_number"], "; differences", len(d["differences"]))
        print(name, "beside:", b["numbers_held"], "numbers,", b["tests_held"], "tests,", b["words_held"],
              "words; largest", b["largest_difference_of_a_number"], "; differences", len(b["differences"]))
        print("  margins and bounds held", found["margins_and_bounds"]["held"], "not the same", len(found["margins_and_bounds"]["not_the_same"]))
        n = found["not_decided_of_a_difference"]
        print("  not_decided held", n["held"], "differs from the text's tests", len(n["making_differs_from_the_tests_the_text_names"]),
              "differs from all four", len(n["making_differs_from_all_four_tests"]))
        c = found["caught_nine_in_ten"]
        print("  caught held", c["held"], "not the same", len(c["not_the_same"]), "null where it does not count", len(c["null_where_it_does_not_count"]))
    for name, found in result["keys_beside_the_word"].items():
        print(name, "keys beside the word:", found["words_held"], "lists,", found["numbers_held"],
              "numbers; differences", found["differences"])
    s = result["against_the_second_scorer"]
    print("second scorer:", s["numbers_held"], "numbers, largest", s["largest_difference"], "apart", len(s["apart"]),
          "alone", len(s["one_scorer_alone"]), "runs of each arm", s["runs_held_of_each_arm"])
    m = result["main_against_per_volume"]
    print("main against per volume:", m["numbers_held"], "numbers, largest", m["largest_difference"], "apart", len(m["apart"]),
          "without a number", m["volumes_without_a_number_in_a_score_that_a_test_reads"])
    f = result["against_the_freeze"]
    print("freeze:", f["all_that_exist_are_the_same"], {k: v.get("same", v.get("exists")) for k, v in f["files"].items()})


if __name__ == "__main__":
    main()
