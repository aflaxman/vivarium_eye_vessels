"""The reading of the scores of stage S of experiment 3D-1, as code.

    read.py --runs <the runs directory> --out <a file>

It reads what the queue left in the runs directory and writes into ``--out`` one JSON
object with the rows S1, S2, S2x, S3, S4, S4-K and S5 of the table in section 5 of the
protocol, as addendum 1 and addendum 2 have it. The names of what it reads and of what
it gives are those of ``reading/records/FORMAT.md``, as amendment A26 of
``COORDINATOR.md`` left it. It writes no other file. Where the helper of the protocol
cannot be loaded it ends with an error and writes nothing.

Every sentence of the rule stands here once, with its place in the texts beside it. A
score is the decimal number that a record holds, and every test is decided on exact
fractions. Where a record lacks what a row needs, the tests of that row do not hold
and the row says what the texts give such a case; nothing is filled in.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
import traceback
import types
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
# protocol 5, what a "no" is worth: the frozen helper, called from its place as it stands.
POWER_OF_THE_RULE = HERE.parents[1] / "protocol" / "power_of_the_rule.py"

ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
# addendum 2, 4, point 4: the arms of a reading are all arms that a test of its row reads.
ARMS_OF = {
    "S1": ("R", "H"),
    "S2": ("H", "R"),
    "S2x": ("R", "X"),
    "S3": ("R", "Z", "X"),
    "S4": ("R", "N"),
    "S4-K": ("R", "N", "2D-V"),
    "S5": ("R", "2D-V"),
}
# addendum 1, A.10: 2D-P stands beside S4-K and S5 and is an arm of neither.
ROWS_BESIDE_2D_P = ("S4-K", "S5")
HALVES = ("wiring", "depth")
# protocol 5, where the margins come from: 0.02 and 0.05; no margin is moved.
M_05, M_02, M_0 = Fraction(5, 100), Fraction(2, 100), Fraction(0)
STEPS, STEPS_AGAIN = 2000, 4000
THREE_SEEDS, FIVE_SEEDS = (0, 1, 2), (0, 1, 2, 3, 4)
SCORES_OF_LUMEN = ("L", "U")
NUMBERS_OF_A_RULE = ("L.all", "L.capillary", "U.all", "U.capillary")
# The numbers whose best rule a row reads (FORMAT.md, 2.11).
NUMBERS_READ_BY = {"S1": NUMBERS_OF_A_RULE, "S2": ("L.all", "U.all")}
# A26, 24 (a): the name of a best rule is one of seven words, rule1 to rule7, spelled
# exactly so (protocol 4.4: "Seven rules without learning"). Nothing else names a best
# rule: no other number, no zero before the number, nothing before or after the word, and
# not the prior by sample, which stands beside the rules (addendum 1, A.13).
NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")
LABELS = ("P.lumen", "P.large", "P.capillary")
FOUR_PICTURES = tuple(f"picture_field{eye}_q{q}.npz" for eye in (6007, 6008) for q in (0, 1))
# addendum 1, A.15, point 4: the order of the cuts is version 2's, with R0 after X.
CUT_OWN_FAMILY, CUT_2D_P, CUT_X, CUT_R0, CUT_SEEDS_OF_Z, CUT_SEEDS_OF_N = 1, 2, 3, 4, 5, 6
TRAINED_OUT, NOT_TRAINED_OUT, NOT_CHECKED = "trained out", "not trained out", "not checked"
# protocol 6: a reading whose arm has no twin says this and is given no word.
WORD_NOT_CHECKED = "trained out: not checked"
# protocol 4.2: where 4,000 steps were not enough either.
WORD_NOT_TRAINED_OUT = "not decided: not trained out"
PASS, FAIL, NOT_DECIDED = "pass", "fail", "not decided"
# addendum 1, A.9: with arm X cut, where R less Z counts.
WORD_X_WAS_CUT = "not decided: X was cut"
WORD_OF_S2X = "no pass and no fail"
# A26, 14: under a word of the guard "trained out" these keys of ``extra`` hold it too.
WORDS_IN_EXTRA = {"S4": ("word_with_thresholds_from_eye_6006",), "S4-K": HALVES}
# A26, 12 (FORMAT.md, 2.11): the three sentences of a row that cannot be read, to the letter.
NO_SCORES = "scores.json does not stand or holds no runs"
NO_CUT = "test_eyes_begun.json does not stand or its cut is no number from 0 to 6"
NO_SUCH_FORM = "a record has a form that the harness does not write"


# ---------------------------------------------------------------------------------------
# The three words: tests on exact numbers
# ---------------------------------------------------------------------------------------


def number(value: Any) -> Fraction | None:
    """The decimal number that a record holds, or None where it holds no number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return Fraction(repr(value))


def mean_of(d: list[Fraction]) -> Fraction:
    return sum(d, Fraction(0)) / len(d)


def variance_of(d: list[Fraction]) -> Fraction:
    """The square of the standard deviation (n - 1) of protocol 5."""
    mean = mean_of(d)
    return sum(((x - mean) ** 2 for x in d), Fraction(0)) / (len(d) - 1)


def counts_at_plus(d: list[Fraction], m: Fraction) -> bool:
    # protocol 5, "Counts at +m": every d_i above 0, mean above m, mean above twice the sd.
    if len(d) < 2:
        return False
    mean, variance = mean_of(d), variance_of(d)
    return all(x > 0 for x in d) and mean > m and mean > 0 and mean * mean > 4 * variance


def counts_at_minus(d: list[Fraction], m: Fraction) -> bool:
    # protocol 5, "Counts at -m" is the same with the signs turned.
    return counts_at_plus([-x for x in d], m)


def stays_at_or_below(d: list[Fraction], b: Fraction) -> bool:
    # protocol 5, "Stays at or below b": every d_i and mean plus twice the sd at or below b.
    if len(d) < 2:
        return False
    mean, variance = mean_of(d), variance_of(d)
    return all(x <= b for x in d) and b - mean >= 0 and 4 * variance <= (b - mean) ** 2


def within_of_0(
    d: list[Fraction], b: Fraction, with_the_ends: bool = False, size_of_the_sum: bool = False
) -> bool:
    # protocol 5, "Within b of 0": every d_i between -b and +b, the size at or below b.
    # Two places of it can be read two ways; the harder is the default (SILENCES.md, 2, 3).
    if len(d) < 2:
        return False
    mean, variance = mean_of(d), variance_of(d)
    if with_the_ends:
        between = all(-b <= x <= b for x in d)
    else:
        between = all(-b < x < b for x in d)
    if size_of_the_sum:
        small = (b - mean >= 0 and 4 * variance <= (b - mean) ** 2) and (
            mean + b >= 0 or 4 * variance >= (mean + b) ** 2
        )
    else:
        small = b - abs(mean) >= 0 and 4 * variance <= (b - abs(mean)) ** 2
    return between and small


def spread_above_half_the_margin(variance: Fraction | None, m: Fraction) -> bool:
    # addendum 1, A.15, point 3: the sd of that score's d_i is above half the margin.
    return variance is not None and 4 * variance > m * m


class HelperNotLoaded(Exception):
    """The frozen helper cannot be loaded: no reading is given (A26, 19 (d))."""


NAME_OF_THE_FUNCTION = "caught_nine_in_ten"
_CAUGHT: dict[tuple[float, float, int], float | None] = {}
_HELPER: Callable[[float, float, int], float] | None = None


def is_the_def_of(found: Any, file: str | None) -> bool:
    """A26, 24 (b): whether ``found`` is a function of Python defined in the helper's
    file (a def): what a ``def caught_nine_in_ten`` in that file makes. A class, an object
    that can be called, a built-in and anything else is not; neither is a function that
    ``lambda`` makes, a def of another name, or a def that the file took from another
    file or made from a text (SILENCES.md, B 23)."""
    return (
        isinstance(found, types.FunctionType)
        and found.__code__.co_filename == file
        and found.__code__.co_name == NAME_OF_THE_FUNCTION
    )


def the_helper() -> Callable[[float, float, int], float]:
    """``caught_nine_in_ten`` of the frozen helper, loaded once from its place."""
    global _HELPER
    if _HELPER is None:
        try:
            spec = importlib.util.spec_from_file_location(
                "power_of_the_rule", POWER_OF_THE_RULE
            )
            if spec is None or spec.loader is None:
                raise ImportError("it cannot be read as Python")
            file = spec.origin
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            found = vars(module).get(NAME_OF_THE_FUNCTION)
            # A26, 22 (c), 23 and 24 (b): a helper whose function is no function of
            # Python defined in its file cannot be loaded.
            if not is_the_def_of(found, file):
                raise ImportError(f"it has no def {NAME_OF_THE_FUNCTION} of its own")
        except (Exception, SystemExit) as error:
            raise HelperNotLoaded(f"cannot load {POWER_OF_THE_RULE}") from error
        _HELPER = found
    return _HELPER


def caught_nine_in_ten(sd: float, m: float, n: int) -> float | None:
    # protocol 5, what a "no" is worth: the smallest true difference caught nine times in ten.
    key = (sd, m, n)
    if key not in _CAUGHT:
        found = float(the_helper()(sd, m, n))
        _CAUGHT[key] = found if math.isfinite(found) else None
    return _CAUGHT[key]


# ---------------------------------------------------------------------------------------
# What a reading reads
# ---------------------------------------------------------------------------------------


def inside(thing: Any, *keys: str) -> Any:
    """``thing[key][key]...``, or None where a step is no object or lacks the key."""
    for key in keys:
        if not isinstance(thing, dict) or key not in thing:
            return None
        thing = thing[key]
    return thing


def loaded(path: Path) -> Any:
    """The JSON of a file, or None where it does not stand or cannot be read."""
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def run_name(arm: str, seed: int, steps: int) -> str:
    return f"{arm}_s{seed}" + ("" if steps == STEPS else f"_{steps}")


@dataclass(frozen=True)
class Side:
    """One side of a comparison: an arm with a threshold set, the best rule of a
    number, R in its own family, or 2D-P on the four pictures of R's own-family scans."""

    kind: str  # "arm", "rule", "own_family", "four_pictures"
    arm: str | None = None
    threshold_set: str = "own"


class Records:
    """What a runs directory holds for the reading, as it was loaded. Nothing is written."""

    def __init__(
        self,
        scores: Any,
        rules: Any,
        trained_out: Any,
        test_eyes_begun: Any,
        scores_step_11: Any = None,
        step_11_ended: bool = False,
    ) -> None:
        runs = inside(scores, "runs")
        # FORMAT.md, 2.11: a file that is no JSON object, or has nothing under "runs".
        self.scores_stand = isinstance(runs, dict) and bool(runs)
        self.runs: dict[str, Any] = runs if isinstance(runs, dict) else {}
        rules_main = inside(scores, "rules", "main")
        self.rules_main: dict[str, Any] = rules_main if isinstance(rules_main, dict) else {}
        best = inside(rules, "best_rule")
        self.best_rule: dict[str, Any] = best if isinstance(best, dict) else {}
        self.trained_out: dict[str, Any] = (
            trained_out if isinstance(trained_out, dict) else {}
        )
        cut = inside(test_eyes_begun, "cut")
        known = isinstance(cut, int) and not isinstance(cut, bool) and 0 <= cut <= 6
        self.cut: int | None = cut if known else None
        # addendum 2, 4, point 6: the five-seed numbers come from the second freeze alone.
        self.step_11_ended = step_11_ended
        later = inside(scores_step_11, "runs")
        self.later: dict[str, Any] = (
            later if self.step_11_ended and isinstance(later, dict) else {}
        )

    @classmethod
    def of(cls, runs: Path) -> "Records":
        """The files of a runs directory, each read once."""
        return cls(
            scores=loaded(runs / "scores.json"),
            rules=loaded(runs / "rules" / "rules.json"),
            trained_out=loaded(runs / "trained_out.json"),
            test_eyes_begun=loaded(runs / "test_eyes_begun.json"),
            scores_step_11=loaded(runs / "scores_step_11.json"),
            step_11_ended=(runs / "STEP_11_ENDED").exists(),
        )

    def cut_whole(self, arm: str | None) -> bool:
        cut = self.cut or 0
        return (arm == "X" and cut >= CUT_X) or (arm == "2D-P" and cut >= CUT_2D_P)

    def stands(self, arm: str, seed: int, steps: int) -> bool:
        """Whether a run stands in the scores: seeds 0 to 2 in the first freeze, seeds
        3 and 4 in the second. A run of other steps is another run (A26, 5 and 17)."""
        held = self.runs if seed in THREE_SEEDS else self.later
        return run_name(arm, seed, steps) in held

    def raw(self, arm: str, seed: int, steps: int, threshold_set: str, *keys: str) -> Any:
        held = self.runs if seed in THREE_SEEDS else self.later
        return inside(held, run_name(arm, seed, steps), threshold_set, *keys)

    def rule_key(self, of_number: str) -> str | None:
        """The key of the best rule of a number in the scores of the rules, or None where
        the record names no rule for it. A word that is none of the seven names none,
        whatever entry stands under the key that it would make (SILENCES.md, B 17, B 22)."""
        best = self.best_rule.get(of_number)
        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:
            return None
        return f"{best}_{of_number}"

    def value(
        self, side: Side, of_number: str, seed: int, steps: int, name: str
    ) -> Fraction | None:
        """One score of one side for one seed, or None where the record holds none."""
        if side.kind == "rule":
            key = self.rule_key(of_number)
            return number(inside(self.rules_main, key, name)) if key else None
        assert side.arm is not None
        if side.kind == "arm":
            return number(self.raw(side.arm, seed, steps, side.threshold_set, "main", name))
        if side.kind == "own_family":
            found = self.raw(side.arm, seed, steps, side.threshold_set, "own_family", name)
            return number(found)
        # addendum 1, A.10: 2D-P on the pictures of the same four scans (FORMAT.md, 2.4).
        volumes = [
            number(self.raw(side.arm, seed, steps, side.threshold_set, "per_volume", v, name))
            for v in FOUR_PICTURES
        ]
        numbers = [x for x in volumes if x is not None]
        return mean_of(numbers) if numbers else None

    def word_of(self, at: str, arm: str) -> str | None:
        word = inside(self.trained_out, at, arm, "word")
        return word if isinstance(word, str) else None

    def steps_of_2d_p(self) -> int:
        # protocol 4.2 asks "trained out" of 2D-P too, and the queue trains it again where
        # it is not; A26, 9: its runs of 4,000 steps are then the ones that stand beside.
        late = self.word_of("at_2000", "2D-P") == NOT_TRAINED_OUT
        return STEPS_AGAIN if late else STEPS

    def word_of_2d_p(self) -> str | None:
        """The word "trained out" of 2D-P at the steps its runs are read at."""
        at = "at_4000" if self.steps_of_2d_p() == STEPS_AGAIN else "at_2000"
        return self.word_of(at, "2D-P")


# ---------------------------------------------------------------------------------------
# The table of section 5 as data: which differences a row reads
# ---------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Compared:
    name: str
    first: Side
    second: Side
    score: str
    margin: Fraction
    bound: Fraction | None
    no: str | None  # "stays", "within", or None where the row has no such test
    calls: bool  # whether this difference can call seeds 3 and 4
    half: str | None = None  # S4-K: "wiring" or "depth"

    @property
    def beside(self) -> bool:
        """Read by no rule, against 2D-P: on seeds 0 to 2 only, whatever the row has."""
        return "2D-P" in (self.first.arm, self.second.arm)


def arm(name: str, threshold_set: str = "own") -> Side:
    return Side("arm", name, threshold_set)


RULE = Side("rule")
R, H, N, X, Z, V, P = (
    arm("R"),
    arm("H"),
    arm("N"),
    arm("X"),
    arm("Z"),
    arm("2D-V"),
    arm("2D-P"),
)

# protocol 5, rows S1 and S2: "H less the best rule counts at +0.05".
H_AGAINST_THE_RULE = [
    Compared(f"H-rule.{s}.all", H, RULE, f"{s}.all", M_05, None, None, False)
    for s in SCORES_OF_LUMEN
]
# addendum 1, A.10: beside both, with no rule reading them, the same differences against 2D-P.
K2_FORMS = ("K2", "K2.without_largest")

TABLE: dict[str, list[Compared]] = {
    # protocol 5, row S1: R less the best rule, in L and in U, rows "all" and "capillary".
    "S1": [
        Compared(f"R-rule.{n}", R, RULE, n, M_05, M_02, "stays", True)
        for n in NUMBERS_OF_A_RULE
    ]
    + H_AGAINST_THE_RULE,
    # protocol 5, row S2: H less R, in L and in U (row "all").
    "S2": [
        Compared(f"H-R.{s}.all", H, R, f"{s}.all", M_05, M_05, "stays", True)
        for s in SCORES_OF_LUMEN
    ]
    + H_AGAINST_THE_RULE,
    # protocol 5, row S2x: R less X, in L and in U; counts at +0.05, within 0.02 of 0.
    "S2x": [
        Compared(f"R-X.{s}.all", R, X, f"{s}.all", M_05, M_02, "within", False)
        for s in SCORES_OF_LUMEN
    ],
    # addendum 1, A.9, row S3: R less Z and X less Z, in L and in U; +0.05 and +0.02.
    "S3": [
        Compared(f"{a.arm}-Z.{s}.all", a, Z, f"{s}.all", M_05, M_02, "stays", True)
        for a in (R, X)
        for s in SCORES_OF_LUMEN
    ]
    # addendum 2, 6.3: e of Z less e of X, and of R, counts at +0; 4, point 4: no seeds.
    + [
        Compared(f"Z-{a.arm}.e.{s}", Z, a, f"e.{s}", M_0, None, None, False)
        for s in SCORES_OF_LUMEN
        for a in (X, R)
    ],
    # protocol 5, row S4: R less N, in L and in U; counts at +0.02, within 0.02 of 0.
    "S4": [
        Compared(f"R-N.{s}.all", R, N, f"{s}.all", M_02, M_02, "within", True)
        for s in SCORES_OF_LUMEN
    ]
    # protocol 4.2: beside it N with thresholds from eye 6006, the score without a threshold.
    + [
        Compared(
            f"R-N.{s}.all.eye6006",
            R,
            arm("N", "eye6006"),
            f"{s}.all",
            M_02,
            M_02,
            "within",
            False,
        )
        for s in SCORES_OF_LUMEN
    ]
    + [
        Compared(
            "R-N.area_under_precision_recall.once",
            R,
            N,
            "area_under_precision_recall.once",
            M_02,
            M_02,
            "within",
            False,
        )
    ],
    # protocol 5, row S4-K, wiring: K2 of R less K2 of N, both forms; +0.05 and +0.02.
    "S4-K": [
        Compared(f"R-N.{k}", R, N, k, M_05, M_02, "stays", True, "wiring") for k in K2_FORMS
    ]
    # addendum 1, A.10, row S4-K, depth: K2 of R less K2 of 2D-V, both forms; +0.02, -0.02.
    + [Compared(f"R-2D-V.{k}", R, V, k, M_02, None, None, True, "depth") for k in K2_FORMS]
    + [Compared(f"R-2D-P.{k}", R, P, k, M_02, None, None, False) for k in K2_FORMS],
    # addendum 1, A.10, row S5: P of R less 2D-V, three 2D labels and K2; +0.02 both ways.
    "S5": [
        Compared(f"R-2D-V.{x}", R, V, x, M_02, M_02, "stays", True) for x in LABELS + K2_FORMS
    ]
    + [
        Compared(f"R-2D-P.{x}", R, P, x, M_02, M_02, "stays", False)
        for x in LABELS + K2_FORMS
    ]
    # addendum 1, A.10: R on its four own-family volumes less 2D-P on the same four scans.
    + [
        Compared(
            f"R.own_family-2D-P.{x}",
            Side("own_family", "R"),
            Side("four_pictures", "2D-P"),
            x,
            M_02,
            M_02,
            "stays",
            False,
        )
        for x in LABELS + K2_FORMS
    ],
}


# ---------------------------------------------------------------------------------------
# One comparison on one set of seeds
# ---------------------------------------------------------------------------------------


@dataclass
class Held:
    """A comparison as it is written, and the outcomes of its tests for the rows."""

    written: dict[str, Any]
    counts: bool
    counts_minus: bool
    stays: bool
    within: bool
    within_with_the_ends: bool
    within_by_the_size_of_the_sum: bool
    within_by_both: bool
    not_decided: bool
    mean: Fraction | None
    variance: Fraction | None


def as_float(value: Fraction | None) -> float | None:
    return None if value is None else float(value)


def mean_or_none(values: list[Fraction | None]) -> Fraction | None:
    """The mean, or None where there is no value or one of them is no number."""
    numbers = [x for x in values if x is not None]
    return mean_of(numbers) if values and len(numbers) == len(values) else None


def label(side: Side, records: Records, of_number: str) -> str | None:
    if side.kind == "rule":
        return records.rule_key(of_number)
    if side.kind == "own_family":
        return f"{side.arm}.own_family"
    if side.kind == "four_pictures":
        return f"{side.arm}.four_pictures"
    return side.arm


def steps_of_a_side(side: Side, steps: int, records: Records) -> int:
    """The steps of the runs that one side of a comparison reads: those of the row, and
    for 2D-P its own (A26, 9: R as the row reads it, 2D-P at 4,000 steps where it was
    not trained out at 2,000)."""
    return records.steps_of_2d_p() if side.arm == "2D-P" else steps


def seeds_of(
    compared: Compared, seeds: tuple[int, ...], steps: int, records: Records
) -> list[int]:
    """The seeds of a comparison: those for which both runs stand in the scores. A cut
    arm leaves none, and the own-family differences have none after cut 1 or cut 2."""
    sides = (compared.first, compared.second)
    if any(records.cut_whole(side.arm) for side in sides):
        return []
    if compared.first.kind == "own_family" and (records.cut or 0) >= CUT_OWN_FAMILY:
        return []
    return [
        seed
        for seed in seeds
        if all(
            side.kind == "rule"
            or records.stands(str(side.arm), seed, steps_of_a_side(side, steps, records))
            for side in sides
        )
    ]


def held_of(compared: Compared, seeds: tuple[int, ...], steps: int, records: Records) -> Held:
    """Protocol 5: d_i is the score of seed i of the first less the score of seed i of
    the second (against a rule: less the rule's score); mean and standard deviation
    (n - 1) of the d_i; then the three words."""
    if compared.beside:
        seeds = THREE_SEEDS
    of = seeds_of(compared, seeds, steps, records)
    m, b, score = compared.margin, compared.bound, compared.score
    steps_first = steps_of_a_side(compared.first, steps, records)
    steps_second = steps_of_a_side(compared.second, steps, records)

    def differences(name: str) -> list[Fraction | None]:
        found: list[Fraction | None] = []
        for seed in of:
            first = records.value(compared.first, score, seed, steps_first, name)
            second = records.value(compared.second, score, seed, steps_second, name)
            found.append(None if first is None or second is None else first - second)
        return found

    d = differences(score)
    whole = [x for x in d if x is not None]
    # A d_i that is no number leaves no mean, no spread and no test (SILENCES.md, 4).
    complete = len(whole) == len(d)
    mean = mean_of(whole) if complete and whole else None
    variance = variance_of(whole) if complete and len(whole) >= 2 else None
    # protocol 12.7: the tests of section 5 take three (or five) runs of an arm; A26, 4:
    # no test on two or four d_i.
    can_be_tested = complete and len(whole) == len(seeds)
    tested = whole if can_be_tested else []
    counts = counts_at_plus(tested, m)
    counts_minus = counts_at_minus(tested, m)
    stays = b is not None and stays_at_or_below(tested, b)
    within = b is not None and within_of_0(tested, b)
    no = {"stays": stays, "within": within, None: False}[compared.no]
    # protocol 5, "Not decided": anything else.
    not_decided = not (counts or counts_minus or no)
    sd = None if variance is None else math.sqrt(float(variance))
    # protocol 5, what a "no" is worth: beside every "stays", "within" and "not decided".
    caught = None
    if can_be_tested and not counts and sd is not None:
        caught = caught_nine_in_ten(sd, float(m), len(of))
    written: dict[str, Any] = {
        "first": label(compared.first, records, score),
        "second": label(compared.second, records, score),
        "score": score,
        "margin": float(m),
        "bound": as_float(b),
        "n": len(of),
        "d": [as_float(x) for x in d],
        "mean": as_float(mean),
        "sd": sd,
        "counts_at_plus_margin": counts,
        "counts_at_minus_margin": counts_minus,
        "stays_at_or_below_bound": None if b is None else stays,
        "within_bound_of_0": None if b is None else within,
        "not_decided": not_decided,
        "caught_nine_in_ten": caught,
    }
    if score in ("L.all", "U.all"):
        # protocol 5, guard (3): L and U for the row "all" and beside it
        # for the rows "wide" and "capillary" with their recall.
        lumen = score.split(".")[0]
        rows: dict[str, dict[str, float | None]] = {}
        means: dict[str, Fraction | None] = {"all": mean}
        for row in ("all", "wide", "capillary"):
            rows[row] = {}
            if row != "all":
                means[row] = mean_or_none(differences(f"{lumen}.{row}"))
                rows[row]["mean"] = as_float(means[row])
            recall = f"{lumen}.{row}.recall"
            for which, side, side_steps in (
                ("first", compared.first, steps_first),
                ("second", compared.second, steps_second),
            ):
                if side.kind == "rule":
                    # FORMAT.md, 2.3 (A26, 16): a rule's one number, also without seeds.
                    found = records.value(side, score, 0, side_steps, recall)
                else:
                    found = mean_or_none(
                        [records.value(side, score, seed, side_steps, recall) for seed in of]
                    )
                rows[row][f"recall_{which}"] = as_float(found)
        written["rows"] = rows
        # protocol 5: if the rows disagree in sign the report says so with the reading.
        disagree: bool | None = None
        if mean is not None:
            beside = [x for x in (means["wide"], means["capillary"]) if x is not None]
            disagree = (mean > 0 and any(x < 0 for x in beside)) or (
                mean < 0 and any(x > 0 for x in beside)
            )
        written["rows_disagree_in_sign"] = disagree
    return Held(
        written=written,
        counts=counts,
        counts_minus=counts_minus,
        stays=stays,
        within=within,
        within_with_the_ends=b is not None and within_of_0(tested, b, with_the_ends=True),
        within_by_the_size_of_the_sum=b is not None
        and within_of_0(tested, b, size_of_the_sum=True),
        within_by_both=b is not None
        and within_of_0(tested, b, with_the_ends=True, size_of_the_sum=True),
        not_decided=not_decided,
        mean=mean,
        variance=variance,
    )


# ---------------------------------------------------------------------------------------
# The word of each row
# ---------------------------------------------------------------------------------------

Comparisons = dict[str, Held]
# A row's rule gives its word, its extra keys and, for each place that can be read two
# ways, the word by the other reading. ``guard`` is the word of the guard "trained out"
# where it holds; keys that are tied to the word of the row follow it.
Said = tuple[str, dict[str, Any], list[tuple[str, str]]]


def said_s1(held: Comparisons, records: Records, guard: str | None, steps: int) -> Said:
    # protocol 5, row S1, pass: all four count at +0.05.
    passes = all(held[f"R-rule.{n}"].counts for n in NUMBERS_OF_A_RULE)
    # protocol 5, row S1, fail: in the row "all" of L, or of U, it stays at or below +0.02,
    # and in that score H less the best rule counts at +0.05.
    fails_in = [
        s
        for s in SCORES_OF_LUMEN
        if held[f"R-rule.{s}.all"].stays and held[f"H-rule.{s}.all"].counts
    ]
    # protocol 5, row S1, not decided: the row "all" stays and H does not count there.
    nothing_to_learn_in = [
        s
        for s in SCORES_OF_LUMEN
        if held[f"R-rule.{s}.all"].stays and not held[f"H-rule.{s}.all"].counts
    ]
    word = PASS if passes else FAIL if fails_in else NOT_DECIDED
    best = {n: records.best_rule.get(n) for n in NUMBERS_OF_A_RULE}
    extra = {
        "best_rule": {n: (b if isinstance(b, str) else None) for n, b in best.items()},
        "fails_in": fails_in,
        "nothing_to_learn_in": nothing_to_learn_in,
    }
    return word, extra, []


def said_s2(held: Comparisons, records: Records, guard: str | None, steps: int) -> Said:
    # protocol 5, row S2: H is a ceiling where H less the best rule counts at +0.05.
    ceiling = {s: held[f"H-rule.{s}.all"].counts for s in SCORES_OF_LUMEN}
    stays = {s: held[f"H-R.{s}.all"].stays for s in SCORES_OF_LUMEN}
    counts = {s: held[f"H-R.{s}.all"].counts for s in SCORES_OF_LUMEN}
    # protocol 5, row S2, pass: both stay at or below 0.05, and H is a ceiling in both.
    passes = all(stays[s] and ceiling[s] for s in SCORES_OF_LUMEN)
    # protocol 5, row S2, fail: either counts at +0.05; without a ceiling: SILENCES 9.
    fails = any(counts[s] and ceiling[s] for s in SCORES_OF_LUMEN)
    word = PASS if passes else FAIL if fails else NOT_DECIDED
    other = PASS if passes else FAIL if any(counts.values()) else NOT_DECIDED
    # protocol 5, row S2, not decided: where H is no ceiling, the word for that score.
    word_of_the_score = {
        s: (
            "not read: H is no ceiling"
            if not ceiling[s]
            else "counts" if counts[s] else "stays" if stays[s] else NOT_DECIDED
        )
        for s in SCORES_OF_LUMEN
    }
    return (
        word,
        {"word_of_the_score": word_of_the_score},
        [("S2_fail_without_ceiling", other)],
    )


def said_s2x(held: Comparisons, records: Records, guard: str | None, steps: int) -> Said:
    # protocol 5, row S2x: no pass or fail; counts at +0.05 in either; both within 0.02 of 0.
    extra = {
        "counts_in": [s for s in SCORES_OF_LUMEN if held[f"R-X.{s}.all"].counts],
        "within_in": [s for s in SCORES_OF_LUMEN if held[f"R-X.{s}.all"].within],
        "x_was_cut": (records.cut or 0) >= CUT_X,
    }
    return WORD_OF_S2X, extra, []


def said_s3(held: Comparisons, records: Records, guard: str | None, steps: int) -> Said:
    cut = records.cut or 0
    x_was_cut = cut >= CUT_X
    r_counts = [s for s in SCORES_OF_LUMEN if held[f"R-Z.{s}.all"].counts]
    # addendum 1, A.9, pass: in L or in U, R less Z and X less Z count at +0.05, in one score.
    earned_in = [s for s in r_counts if held[f"X-Z.{s}.all"].counts]
    # addendum 1, A.9, fail: R less Z stays at or below +0.02 in L and in U; X is not read.
    fails = all(held[f"R-Z.{s}.all"].stays for s in SCORES_OF_LUMEN)
    if cut >= CUT_SEEDS_OF_Z:
        # protocol 6: seeds 1 and 2 of Z cut: "S3 is then 'not decided'", whatever runs
        # stand (A26, 13).
        word = NOT_DECIDED
    # addendum 1, A.9: if arm X is cut, S3 cannot pass; where R less Z counts at +0.05
    # the word is then "not decided: X was cut"; a fail stands without X.
    elif earned_in and not x_was_cut:
        word = PASS
    elif fails:
        word = FAIL
    elif x_was_cut and r_counts:
        word = WORD_X_WAS_CUT
    else:
        word = NOT_DECIDED
    is_pass = (guard or word) == PASS
    shortcut: bool | None = None
    if is_pass:
        # addendum 2, 6.3: "shortcut" needs the tests on e on the L marks in every case,
        # and on the U marks as well where the pass was earned in U.
        marks = ["L"] + (["U"] if "U" in earned_in else [])
        shortcut = all(held[f"Z-X.e.{s}"].counts and held[f"Z-R.e.{s}"].counts for s in marks)
    # addendum 1, A.9, not decided: "R less Z counts and X less Z does not".
    z_loss_not_told = (
        not is_pass
        and not x_was_cut
        and any(not held[f"X-Z.{s}.all"].counts for s in r_counts)
    )
    extra = {
        "pass_earned_in": earned_in if is_pass else [],
        "shortcut": shortcut,
        "z_loss_not_told": z_loss_not_told,
        "x_was_cut": x_was_cut,
    }
    return word, extra, []


def word_of_s4(lumen: Held, under: Held, within: Callable[[Held], bool]) -> str:
    # protocol 5, row S4, pass: either counts at +0.02.
    if lumen.counts or under.counts:
        return PASS
    # protocol 5, row S4, fail: both within 0.02 of 0.
    if within(lumen) and within(under):
        return FAIL
    return NOT_DECIDED


def said_s4(held: Comparisons, records: Records, guard: str | None, steps: int) -> Said:
    lumen, under = held["R-N.L.all"], held["R-N.U.all"]
    six_l, six_u = held["R-N.L.all.eye6006"], held["R-N.U.all.eye6006"]
    # protocol 6: seeds 1 and 2 of N cut: "S4 likewise" is "not decided", whatever runs
    # stand, and so is the same word by the thresholds of eye 6006 (A26, 13).
    cut_seeds = (records.cut or 0) >= CUT_SEEDS_OF_N

    def word_by(first: Held, second: Held, within: Callable[[Held], bool]) -> str:
        return NOT_DECIDED if cut_seeds else word_of_s4(first, second, within)

    word = word_by(lumen, under, lambda h: h.within)
    # protocol 4.2: beside it the report gives N with thresholds set on eye 6006.
    with_eye_6006 = word_by(six_l, six_u, lambda h: h.within)
    final = guard or word
    extra = {
        "word_with_thresholds_from_eye_6006": with_eye_6006,
        # protocol 4.2: holds with the first thresholds and not with the second.
        "depends_on_where_the_threshold_was_set": final in (PASS, FAIL)
        and with_eye_6006 != final,
        # protocol 5, row S4: if N counts above R, tubes teach more; said wherever it
        # holds, beside a pass too (A26, 8).
        "tubes_teach_more": lumen.counts_minus or under.counts_minus,
    }
    others = [
        ("within_ends", word_by(lumen, under, lambda h: h.within_with_the_ends)),
        ("within_size", word_by(lumen, under, lambda h: h.within_by_the_size_of_the_sum)),
    ]
    # A26, 1: where neither place alone changes the word and the two together do.
    by_both = word_by(lumen, under, lambda h: h.within_by_both)
    if all(other == word for _, other in others) and by_both != word:
        others.append(("within_ends+within_size", by_both))
    return word, extra, others


def of_seed_0_of_r(records: Records, steps: int, names: dict[str, str]) -> dict[str, Any]:
    return {
        key: as_float(number(records.raw("R", 0, steps, "own", "main", name)))
        for key, name in names.items()
    }


def runs_of_k(records: Records, steps: int) -> dict[str, Any]:
    # protocol 5, row S4-K: every sentence about K gives the share of the largest run.
    return {
        "runs": of_seed_0_of_r(
            records, steps, {"artery": "runs.artery", "vein": "runs.vein"}
        ),
        "largest_run_share": of_seed_0_of_r(
            records,
            steps,
            {"artery": "largest_run_share.artery", "vein": "largest_run_share.vein"},
        ),
    }


def sign_differs(held: Comparisons, scores: tuple[str, ...]) -> list[str]:
    # addendum 1, A.10: where a sign against 2D-P differs from the sign against 2D-V.
    found = []
    for score in scores:
        against_v, against_p = held[f"R-2D-V.{score}"].mean, held[f"R-2D-P.{score}"].mean
        if against_v is None or against_p is None:
            continue
        if (against_v > 0 and against_p < 0) or (against_v < 0 and against_p > 0):
            found.append(score)
    return found


def said_s4k(held: Comparisons, records: Records, guard: str | None, steps: int) -> Said:
    # protocol 5, guard (2): a difference in K counts only if it counts in both forms.
    all_vessels, without = held["R-N.K2"], held["R-N.K2.without_largest"]
    if (records.cut or 0) >= CUT_SEEDS_OF_N:
        # protocol 6: seeds 1 and 2 of N cut: the half that reads N is "not decided" as S4
        # is, whatever runs stand (A26, 13).
        wiring = NOT_DECIDED
    # protocol 5, row S4-K, wiring, pass: counts at +0.05 in both forms.
    elif all_vessels.counts and without.counts:
        wiring = PASS
    # protocol 5, row S4-K, wiring, fail: stays at or below +0.02 in both forms.
    elif all_vessels.stays and without.stays:
        wiring = FAIL
    else:
        wiring = NOT_DECIDED
    all_vessels, without = held["R-2D-V.K2"], held["R-2D-V.K2.without_largest"]
    # addendum 1, A.10, row S4-K, depth, pass: counts at +0.02 in both forms.
    if all_vessels.counts and without.counts:
        depth = PASS
    # addendum 1, A.10, row S4-K, depth, fail: counts at -0.02 in both forms.
    elif all_vessels.counts_minus and without.counts_minus:
        depth = FAIL
    else:
        depth = NOT_DECIDED
    extra = {
        "wiring": wiring,
        "depth": depth,
        **runs_of_k(records, steps),
        "sign_against_2D-P_differs": sign_differs(held, K2_FORMS),
    }
    return word_of_the_halves(wiring, depth), extra, []


def word_of_the_halves(wiring: str, depth: str) -> str:
    return f"wiring: {wiring}; depth: {depth}"


def said_s5(held: Comparisons, records: Records, guard: str | None, steps: int) -> Said:
    four = LABELS + ("K2",)
    k2, without = held["R-2D-V.K2"], held["R-2D-V.K2.without_largest"]
    # addendum 1, A.10, row S5, pass: counts at +0.02 on at least one of the four.
    counts = {x: held[f"R-2D-V.{x}"].counts for x in LABELS}
    counts["K2"] = k2.counts and without.counts
    # addendum 1, A.10, row S5, fail: on every one of the four it stays at or below +0.02.
    # K2 stays where both forms stay (SILENCES.md, 10).
    stays = {x: held[f"R-2D-V.{x}"].stays for x in LABELS}
    stays["K2"] = k2.stays and without.stays
    passes = any(counts.values())
    word = PASS if passes else FAIL if all(stays.values()) else NOT_DECIDED
    first_form = all(stays[x] for x in LABELS) and k2.stays
    other = PASS if passes else FAIL if first_form else NOT_DECIDED
    extra = {
        "passes_on": [x for x in four if counts[x]],
        "stays_on": [x for x in four if stays[x]],
        "sign_against_2D-P_differs": sign_differs(held, LABELS + K2_FORMS),
        # addendum 1, A.10, point 4: beside every P the Dice of "every A-scan marked".
        "every_pixel_marked": of_seed_0_of_r(
            records, steps, {x: f"{x}.every_pixel_marked" for x in LABELS}
        ),
        # protocol 5: S5 reads K2 too, and every sentence about K gives the largest run.
        **runs_of_k(records, steps),
    }
    return word, extra, [("S5_fail_K2_first_form", other)]


SAID: dict[str, Callable[[Comparisons, Records, str | None, int], Said]] = {
    "S1": said_s1,
    "S2": said_s2,
    "S2x": said_s2x,
    "S3": said_s3,
    "S4": said_s4,
    "S4-K": said_s4k,
    "S5": said_s5,
}


# ---------------------------------------------------------------------------------------
# The guards, the steps, seeds 3 and 4
# ---------------------------------------------------------------------------------------


def arms_of_the_row(row: str, records: Records) -> tuple[str, ...]:
    """The arms of a row, less those that a cut took whole (SILENCES.md, 12)."""
    return tuple(a for a in ARMS_OF[row] if not records.cut_whole(a))


def steps_of_the_row(row: str, records: Records) -> int:
    # protocol 4.2: where an arm of a reading is not trained out, no word comes
    # from the runs of 2,000 steps: its arms are trained with 4,000 steps on three seeds.
    late = any(
        records.word_of("at_2000", a) == NOT_TRAINED_OUT
        for a in arms_of_the_row(row, records)
    )
    return STEPS_AGAIN if late else STEPS


def guard_trained_out(row: str, records: Records, steps: int) -> str | None:
    """Protocol 5, guard (1): trained out (4.2); no word from arms that were not."""
    arms = arms_of_the_row(row, records)
    known = (TRAINED_OUT, NOT_TRAINED_OUT)
    # protocol 6: a reading whose arm has no twin says this and is given no word.
    if any(records.word_of("at_2000", a) not in known for a in arms):
        return WORD_NOT_CHECKED
    if steps == STEPS_AGAIN:
        if any(records.word_of("at_4000", a) not in known for a in arms):
            return WORD_NOT_CHECKED
        # protocol 4.2: a twin with 8,000 steps says whether 4,000 was enough.
        if any(records.word_of("at_4000", a) == NOT_TRAINED_OUT for a in arms):
            return WORD_NOT_TRAINED_OUT
    return None


def difference_calls(row: str, compared: Compared, held: Comparisons) -> bool:
    """Addendum 1, A.15, point 3: "the test is not decided and the standard deviation
    of that score's d_i is above half the margin", for one difference of the row."""
    found = held[compared.name]
    if not (compared.calls and found.not_decided):
        return False
    if not spread_above_half_the_margin(found.variance, compared.margin):
        return False
    if row == "S2":
        # protocol 5, row S2: a score in which H is no ceiling is "not read", which is
        # not "not decided": it calls no seeds (A26, 3).
        return held[f"H-rule.{compared.score}"].counts
    return True


def halves_that_call(
    row: str,
    word: str,
    extra: dict[str, Any],
    others: list[tuple[str, str]],
    held: Comparisons,
    records: Records,
    steps: int,
) -> tuple[str | None, ...]:
    """Addendum 1, A.15, point 3: a reading comes out "not decided" and, in at least one
    score that its row names, the test is not decided and the standard deviation of that
    score's d_i is above half the margin. For S4-K the halves that call; for every other
    row ``(None,)`` where it calls; ``()`` where no seeds are called."""
    # addendum 2, 4, point 4: S2x has no pass and no fail and calls none.
    if row == "S2x":
        return ()
    cut = records.cut or 0
    arms = ARMS_OF[row]
    # No more seeds for a reading whose arm was cut, whole or in its seeds 1 and 2, or
    # has no three seeds (SILENCES 11; A26, 13: whatever runs stand).
    if any(records.cut_whole(a) for a in arms):
        return ()
    if ("Z" in arms and cut >= CUT_SEEDS_OF_Z) or ("N" in arms and cut >= CUT_SEEDS_OF_N):
        return ()
    if not all(records.stands(a, seed, steps) for a in arms for seed in THREE_SEEDS):
        return ()
    halves: tuple[str | None, ...]
    if row == "S4-K":
        # A26, 2: a half is a reading of its own for the call.
        halves = tuple(h for h in HALVES if extra[h] == NOT_DECIDED)
    # addendum 1, A.15, point 3: a reading that was decided on three seeds stands.
    elif word != NOT_DECIDED:
        return ()
    # A26, 1: so does a reading that is "fail" on three seeds by the other reading of
    # a place that can be read two ways: it calls no seeds.
    elif any(other == FAIL for _, other in others):
        return ()
    else:
        halves = (None,)
    return tuple(
        half
        for half in halves
        if any(c.half == half and difference_calls(row, c, held) for c in TABLE[row])
    )


# ---------------------------------------------------------------------------------------
# The sentences: names, no prose
# ---------------------------------------------------------------------------------------


@dataclass
class View:
    row: str
    word: str
    extra: dict[str, Any]
    cut: int
    steps: int
    called: bool
    trained: bool
    rows_disagree: bool
    x_less_z_counts: bool
    a_half_reads_otherwise: bool
    p_is_not_trained_out: bool


# Under a word of the guard "trained out" a row carries the sentences that are said
# always, the one on 2D-P and the last six (FORMAT.md, 2.9).
ALWAYS, BY_WORD, CARRIED = "always", "by the word", "carried under the guard"
Applies = Callable[[View], bool]


def by_word(word: str) -> Applies:
    return lambda v: v.word == word


def named_in(key: str, score: str) -> Applies:
    return lambda v: score in v.extra[key]


def always(name: str, *rows: str) -> tuple[str, tuple[str, ...], str, Applies]:
    return name, rows, ALWAYS, lambda v: True


SENTENCES: list[tuple[str, tuple[str, ...], str, Applies]] = [
    # protocol 5, row S1: every sentence about S1 says where the rules' numbers were set.
    always("S1.rules_were_set_in_the_held_family", "S1"),
    (
        "S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold",
        ("S1",),
        BY_WORD,
        by_word(PASS),
    ),
    (
        "S1.fail.no_more_than_a_rule_can_read_in_L",
        ("S1",),
        BY_WORD,
        lambda v: v.word == FAIL and "L" in v.extra["fails_in"],
    ),
    (
        "S1.fail.no_more_than_a_rule_can_read_in_U",
        ("S1",),
        BY_WORD,
        lambda v: v.word == FAIL and "U" in v.extra["fails_in"],
    ),
    ("S1.not_decided.has_not_failed", ("S1",), BY_WORD, by_word(NOT_DECIDED)),
    (
        "S1.the_held_family_leaves_nothing_to_learn_in_L",
        ("S1",),
        BY_WORD,
        named_in("nothing_to_learn_in", "L"),
    ),
    (
        "S1.the_held_family_leaves_nothing_to_learn_in_U",
        ("S1",),
        BY_WORD,
        named_in("nothing_to_learn_in", "U"),
    ),
    # addendum 1, section C: S2 is easier to pass than in version 2.
    always("S2.easier_to_pass_than_in_version_2", "S2"),
    # protocol 4.2: "said beside every reading against a rule"; S2 reads H against one.
    always("S2.rules_were_set_in_the_held_family", "S2"),
    ("S2.pass.a_volume_with_random_physics_may_be_written", ("S2",), BY_WORD, by_word(PASS)),
    ("S2.fail.no_volume_with_one_fixed_physics", ("S2",), BY_WORD, by_word(FAIL)),
    ("S2.not_decided.as_fail", ("S2",), BY_WORD, by_word(NOT_DECIDED)),
    (
        "S2.not_read_H_is_no_ceiling_in_L",
        ("S2",),
        BY_WORD,
        lambda v: v.extra["word_of_the_score"]["L"] == "not read: H is no ceiling",
    ),
    (
        "S2.not_read_H_is_no_ceiling_in_U",
        ("S2",),
        BY_WORD,
        lambda v: v.extra["word_of_the_score"]["U"] == "not read: H is no ceiling",
    ),
    (
        "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43",
        ("S2x",),
        BY_WORD,
        lambda v: bool(v.extra["counts_in"]),
    ),
    (
        "S2x.drawing_the_physics_at_random_bought_nothing",
        ("S2x",),
        BY_WORD,
        lambda v: v.extra["within_in"] == ["L", "U"],
    ),
    ("S2x.X_was_cut", ("S2x",), BY_WORD, lambda v: v.cut >= CUT_X),
    always("S3.the_stack_as_built_is_not_written", "S3"),
    (
        "S3.pass.taught_on_the_stack_finds_lumen_worse.X_was_taught_a_hard_physics",
        ("S3",),
        BY_WORD,
        by_word(PASS),
    ),
    ("S3.shortcut", ("S3",), BY_WORD, lambda v: v.extra["shortcut"] is True),
    (
        "S3.shortcut.for_U_the_second_part_lies_outside_the_mask",
        ("S3",),
        BY_WORD,
        lambda v: v.extra["shortcut"] is True and "U" in v.extra["pass_earned_in"],
    ),
    (
        "S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade",
        ("S3",),
        BY_WORD,
        by_word(FAIL),
    ),
    (
        "S3.not_decided.loss_of_Z_cannot_be_told_from_one_fixed_physics",
        ("S3",),
        BY_WORD,
        lambda v: v.extra["z_loss_not_told"] is True,
    ),
    ("S3.not_decided.X_was_cut", ("S3",), BY_WORD, by_word(WORD_X_WAS_CUT)),
    # addendum 1, A.9: "X less Z counts" is read with that sentence beside it.
    (
        "S3.X_less_Z_counts.X_was_taught_a_hard_physics",
        ("S3",),
        BY_WORD,
        lambda v: v.x_less_z_counts and v.word != PASS,
    ),
    # addendum 2, 3: every sentence that holds R against N names N by the gate's count.
    always("S4.words_by_the_gate", "S4"),
    always("S4.against_short_random_tubes", "S4"),
    always("S4.arm_N_stays_in_stage_R", "S4"),
    ("S4.pass.the_eye_model_helps_to_find_lumen", ("S4",), BY_WORD, by_word(PASS)),
    ("S4.fail.the_eye_model_is_not_needed_to_find_lumen", ("S4",), BY_WORD, by_word(FAIL)),
    ("S4.tubes_teach_more", ("S4",), BY_WORD, lambda v: v.extra["tubes_teach_more"] is True),
    (
        "S4.depends_on_where_the_threshold_was_set",
        ("S4",),
        BY_WORD,
        lambda v: v.extra["depends_on_where_the_threshold_was_set"] is True,
    ),
    always("S4-K.on_about_32_vessels_of_two_eyes", "S4-K"),
    always("S4-K.the_references_see_4.5_times_the_A-scans", "S4-K"),
    always("S4-K.wiring.words_by_the_gate", "S4-K"),
    (
        "S4-K.wiring.pass.a_cue_for_artery_and_vein",
        ("S4-K",),
        BY_WORD,
        lambda v: v.extra["wiring"] == PASS,
    ),
    (
        "S4-K.wiring.fail.no_cue_beyond_calibre_and_depth",
        ("S4-K",),
        BY_WORD,
        lambda v: v.extra["wiring"] == FAIL,
    ),
    ("S4-K.depth.pass.depth_helps", ("S4-K",), BY_WORD, lambda v: v.extra["depth"] == PASS),
    ("S4-K.depth.fail.depth_hurts", ("S4-K",), BY_WORD, lambda v: v.extra["depth"] == FAIL),
    (
        "S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds",
        ("S4-K",),
        BY_WORD,
        lambda v: v.a_half_reads_otherwise,
    ),
    (
        "S4-K.2D-P_was_tested_in_the_physics_it_was_taught_in",
        ("S4-K",),
        BY_WORD,
        lambda v: bool(v.extra["sign_against_2D-P_differs"]),
    ),
    always("S5.the_references_see_4.5_times_the_A-scans", "S5"),
    # protocol 5: every sentence about K says "on about 32 vessels of two eyes".
    always("S5.on_about_32_vessels_of_two_eyes", "S5"),
    ("S5.pass.a_projection_can_show_what_a_volume_adds", ("S5",), BY_WORD, by_word(PASS)),
    (
        "S5.fail.projections_cannot_show_what_a_volume_adds",
        ("S5",),
        BY_WORD,
        by_word(FAIL),
    ),
    ("S5.not_decided.R1_is_read_as_it_falls", ("S5",), BY_WORD, by_word(NOT_DECIDED)),
    (
        "S5.2D-P_was_tested_in_the_physics_it_was_taught_in",
        ("S5",),
        BY_WORD,
        lambda v: bool(v.extra["sign_against_2D-P_differs"]),
    ),
    # addendum 1, A.13: every sentence about U says what it is made of.
    always("U.what_it_is_made_of_and_the_share_of_each_band", "S1", "S2", "S2x", "S3", "S4"),
    # protocol 4.2: "trained out" is asked of 2D-P too.
    ("2D-P_is_not_trained_out", ROWS_BESIDE_2D_P, CARRIED, lambda v: v.p_is_not_trained_out),
    ("rows_disagree_in_sign", ROWS, CARRIED, lambda v: v.rows_disagree),
    ("seeds_1_and_2_of_Z_were_cut", ("S3",), CARRIED, lambda v: v.cut >= CUT_SEEDS_OF_Z),
    (
        "seeds_1_and_2_of_N_were_cut",
        ("S4", "S4-K"),
        CARRIED,
        lambda v: v.cut >= CUT_SEEDS_OF_N,
    ),
    ("read_at_4000_steps", ROWS, CARRIED, lambda v: v.steps == STEPS_AGAIN),
    ("seeds_3_and_4_are_called", ROWS, CARRIED, lambda v: v.called and not v.trained),
    ("decided_on_five_seeds", ROWS, CARRIED, lambda v: v.called and v.trained),
]


def sentences_of(view: View) -> list[str]:
    """The names of the sentences that apply. A word of the guard "trained out" carries
    no sentence that hangs on a word of the reading or on a test."""
    guarded = view.word in (WORD_NOT_CHECKED, WORD_NOT_TRAINED_OUT)
    return [
        name
        for name, rows, kind, applies in SENTENCES
        if view.row in rows and not (guarded and kind == BY_WORD) and applies(view)
    ]


# ---------------------------------------------------------------------------------------
# A row
# ---------------------------------------------------------------------------------------


def comparisons_of(
    row: str, seeds: tuple[int, ...], steps: int, records: Records
) -> Comparisons:
    return {c.name: held_of(c, seeds, steps, records) for c in TABLE[row]}


def has_five_seeds(row: str, records: Records, steps: int) -> bool:
    """Whether every arm of the row has the runs of seeds 3 and 4, at the steps that
    the row is read at, in the second freeze. Runs of other steps are not the row's."""
    return records.step_11_ended and all(
        records.stands(a, seed, steps)
        for a in arms_of_the_row(row, records)
        for seed in (3, 4)
    )


def row_of(row: str, records: Records) -> dict[str, Any]:
    steps = steps_of_the_row(row, records)
    guard = guard_trained_out(row, records, steps)
    three = comparisons_of(row, THREE_SEEDS, steps, records)
    word_3, extra_3, others_3 = SAID[row](three, records, guard, steps)
    calling: tuple[str | None, ...] = ()
    if guard is None:
        calling = halves_that_call(row, word_3, extra_3, others_3, three, records, steps)
    called = bool(calling)
    five: Comparisons | None = None
    word_5: str | None = None
    extra_5: dict[str, Any] = {}
    others_5: list[tuple[str, str]] = []
    if has_five_seeds(row, records, steps):
        # protocol 5: the same tests are applied to the five d_i.
        five = comparisons_of(row, FIVE_SEEDS, steps, records)
        word_5, extra_5, others_5 = SAID[row](five, records, guard, steps)
    trained = called and five is not None
    a_half_reads_otherwise = False
    # addendum 1, A.15, point 3: a reading decided on three seeds stands; five-seed numbers
    # that stand beside change no word. protocol 5: seeds 3 and 4 once; no third round.
    if trained and word_5 is not None and five is not None:
        word, extra, others, deciding = word_5, extra_5, others_5, five
        if row == "S4-K":
            # A26, 2: the half that called takes its word from five seeds; a half that
            # did not call keeps its word of three seeds only where five seeds give the
            # same word, and is "not decided" where they differ.
            joined = {
                half: (
                    extra_5[half]
                    if half in calling or extra_3[half] == extra_5[half]
                    else NOT_DECIDED
                )
                for half in HALVES
            }
            a_half_reads_otherwise = any(
                half not in calling and extra_3[half] != extra_5[half] for half in HALVES
            )
            word, extra = word_of_the_halves(**joined), dict(extra_5, **joined)
    else:
        word, extra, others, deciding = word_3, extra_3, others_3, three
    # protocol 5, guard (1): no word from arms that were not trained out. A26, 14: under
    # a word of the guard no key of the row holds a word of the reading.
    if guard is not None:
        word, word_3 = guard, guard
        word_5 = guard if word_5 is not None else None
        extra = dict(extra, **{key: guard for key in WORDS_IN_EXTRA.get(row, ())})
    # addendum 2, the head: of "fail" and "not decided" the word is "not decided",
    # and the report gives both.
    two_readings = [
        {"place": place, "word": other}
        for place, other in others
        if guard is None and other != word
    ]
    beside_2d_p = row in ROWS_BESIDE_2D_P
    view = View(
        row=row,
        word=word,
        extra=extra,
        cut=records.cut or 0,
        steps=steps,
        called=called,
        trained=trained,
        rows_disagree=any(
            h.written.get("rows_disagree_in_sign") is True for h in deciding.values()
        ),
        x_less_z_counts=row == "S3"
        and any(deciding[f"X-Z.{s}.all"].counts for s in SCORES_OF_LUMEN),
        a_half_reads_otherwise=a_half_reads_otherwise,
        p_is_not_trained_out=beside_2d_p and records.word_of_2d_p() != TRAINED_OUT,
    )
    at_2000: dict[str, dict[str, Any]] | None = None
    if steps == STEPS_AGAIN:
        at_2000 = {
            name: h.written
            for name, h in comparisons_of(row, THREE_SEEDS, STEPS, records).items()
        }
    return {
        "word": word,
        "word_on_three_seeds": word_3,
        "word_on_five_seeds": word_5,
        "two_readings": two_readings,
        "sentences": sentences_of(view),
        "cut": records.cut,
        "read_at_steps": steps,
        "trained_out": {
            a: {at: records.word_of(at, a) for at in ("at_2000", "at_4000")}
            for a in ARMS_OF[row] + (("2D-P",) if beside_2d_p else ())
        },
        "seeds_3_and_4": {
            "called": called,
            "arms": list(ARMS_OF[row]) if called else [],
            "trained": trained,
        },
        "extra": extra,
        "comparisons": {name: h.written for name, h in three.items()},
        "comparisons_on_five_seeds": (
            None if five is None else {name: h.written for name, h in five.items()}
        ),
        "comparisons_at_2000_steps": at_2000,
    }


def not_read(why: str) -> dict[str, Any]:
    """A row that cannot be read at all: no word, and which of the three sentences."""
    return {"word": None, "not_read_because": why}


def has_its_best_rules(row: str, records: Records) -> bool:
    """Whether, for every number that the row reads, the record names a best rule by the
    name of a rule and the scores of the rules hold that rule's number (A26, 19 (a),
    21 (a) and (b), 22 (b), 24 (a)). What stands beside the number in the rule's entry
    does not decide this (FORMAT.md, 2.3)."""
    return all(
        records.value(RULE, n, 0, STEPS, n) is not None for n in NUMBERS_READ_BY.get(row, ())
    )


def reading_of(records: Records) -> dict[str, Any]:
    """Every row of the reading. A row that cannot be read is given no word with the
    first of the three sentences that applies, and hides no other row."""
    # A26, 19 (d): the helper is loaded before a row is read, whatever the records hold;
    # an error of loading it is no error of a row.
    the_helper()
    found: dict[str, Any] = {}
    for row in ROWS:
        if not records.scores_stand:
            found[row] = not_read(NO_SCORES)
        elif records.cut is None:
            found[row] = not_read(NO_CUT)
        elif not has_its_best_rules(row, records):
            found[row] = not_read(NO_SUCH_FORM)
        else:
            try:
                found[row] = row_of(row, records)
            except Exception:  # no error of one row hides the other rows
                # The error is printed, never written into the row.
                print(f"The reading of {row} ended in an error:", file=sys.stderr)
                traceback.print_exc()
                found[row] = not_read(NO_SUCH_FORM)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--runs", required=True, help="the runs directory")
    parser.add_argument("--out", required=True, help="the file that the rows are written to")
    args = parser.parse_args()
    # A26, 19 (d): a making that cannot load the helper ends with an error and writes no
    # reading, whatever the records hold.
    try:
        the_helper()
    except HelperNotLoaded:
        print("The helper cannot be loaded; no reading is written:", file=sys.stderr)
        traceback.print_exc()
        return 1
    found = reading_of(Records.of(Path(args.runs)))
    Path(args.out).write_text(json.dumps(found, indent=1, allow_nan=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
