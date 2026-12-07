"""The reading of the scores of experiment 3D-1, stage S.

    read.py --runs <the runs directory> --out <a file>

For every row of the table in section 5 of the protocol (S1, S2, S2x, S3, S4, S4-K, S5)
this gives the word with everything that the texts ask beside it: the d_i, their mean and
standard deviation, the outcome of every test, the guards, whether seeds 3 and 4 are
called, and what a "no" would have caught. The rule is section 5 of the protocol
(version 2) as addendum 1 (A.9, A.10, A.15, section C) and addendum 2 (head, 1.5, 3, 4,
6.3) have it. What is read and the names of what is given are those of
``reading/records/FORMAT.md`` as amendment A26 of the coordinator left it
(``COORDINATOR.md``; "A26 (n)" below is its point n). Where the texts are silent the
harder reading is taken; ``SILENCES.md`` beside this file lists every such place.

The file goes from the table outward: the rows of the table, one by one; the three words;
the guards; seeds 3 and 4; what a "no" is worth; then the records and the arithmetic.
Beside every rule stands the place of its sentence in the texts. It reads the scores of
the harness's scorer (``scores.json``) and writes the file of ``--out`` and nothing else.
Every test is decided on exact fractions of the decimal numbers that the records hold.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
import types
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable

# Nothing is written beside the frozen helper when it is loaded from its place.
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
# protocol 12.8, helper code that is frozen with the text; A26 (15): its digest is the
# harness's to hold (it is named in harness/reading.sha256), and it is called as it stands
POWER_OF_THE_RULE = HERE.parents[1] / "protocol" / "power_of_the_rule.py"

ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
PASS, FAIL, NOT_DECIDED = "pass", "fail", "not decided"
NO_PASS_AND_NO_FAIL = "no pass and no fail"
X_WAS_CUT = "not decided: X was cut"
NOT_TRAINED_OUT = "not decided: not trained out"
NOT_CHECKED = "trained out: not checked"
NO_CEILING = "not read: H is no ceiling"
# A26 (12): why a row cannot be read at all, to the letter; the first that applies
NO_SCORES = "scores.json does not stand or holds no runs"
NO_CUT = "test_eyes_begun.json does not stand or its cut is no number from 0 to 6"
NO_SUCH_FORM = "a record has a form that the harness does not write"
# protocol 4.4 ("Seven rules ... The best rule for each number is the one with the highest
# score on eye 6006"); A26 (24 (a)) ("THE NAME OF A BEST RULE IS ONE OF SEVEN WORDS: rule1,
# rule2, rule3, rule4, rule5, rule6, rule7 ..., spelled exactly so. Nothing else under
# best_rule names a best rule")
THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")
# protocol 5, what a "no" is worth ("function caught_nine_in_ten(spread, margin, n)")
THE_NAME_OF_THE_HELPER = "caught_nine_in_ten"
# protocol 6, cut first ("the own-family test volumes; 2D-P; arm X ...; seeds 1 and 2 of
# Z ...; seeds 1 and 2 of N"): the number of the cut from which each holds
CUT_OF_THE_OWN_FAMILY, MOST_CUTS = 1, 6
CUT_WHOLE_FROM = {"2D-P": 2, "X": 3}
SEEDS_1_AND_2_CUT_FROM = {"Z": 5, "N": 6}
# A26 (1): the two other readings of "within", read the other way together
WITHIN_BOTH = "within_ends+within_size"

# protocol 5, where the margins come from ("0.02 and 0.05 are the plan's")
FIVE_HUNDREDTHS, TWO_HUNDREDTHS = Fraction("0.05"), Fraction("0.02")
# addendum 1, A.9 ("counts at +0")
NOUGHT = Fraction(0)

THREE_SEEDS, FIVE_SEEDS, SEEDS_OF_STEP_11 = (0, 1, 2), (0, 1, 2, 3, 4), (3, 4)
STEPS, STEPS_OF_THE_TWIN = 2000, 4000
LUMEN_SCORES = ("L", "U")
LABELS = ("P.lumen", "P.large", "P.capillary")
K2_FORMS = ("K2", "K2.without_largest")
FOUR_PICTURES = tuple(f"picture_field{eye}_q{q}.npz" for eye in (6007, 6008) for q in (0, 1))
# Arm N with the thresholds of eye 6006 is shown as arm N.
SHOWN_AS = {"N.eye6006": "N"}


@dataclass(frozen=True)
class Asked:
    """One difference that a row asks for: the first less the second, seed by seed, in
    one score, with the margin m of "counts" and the bound b of "stays" or "within"."""

    name: str
    first: str
    second: str
    score: str
    margin: Fraction
    bound: Fraction | None = None
    no: str | None = None  # the test beside "counts": "stays", "within", or none
    calls: bool = False  # whether it can call seeds 3 and 4
    half: str | None = None  # S4-K: "wiring" or "depth"


@dataclass
class Compared:
    """One difference as it was found on a set of seeds, with the outcome of every test."""

    asked: Asked
    first: str | None
    second: str | None
    d: list[Fraction | None]
    mean: Fraction | None
    variance: Fraction | None
    counts: bool
    counts_below: bool
    stays: bool | None
    within: bool | None
    within_with_the_ends: bool | None
    within_by_the_size_of_the_sum: bool | None
    within_by_both: bool | None
    not_decided: bool
    caught: float | None
    rows: dict[str, dict[str, float | None]] | None
    rows_disagree: bool | None


Found = dict[str, Compared]


# ======================================================================================
# 1. The table (protocol 5), row by row
# ======================================================================================


# ---- S1, truth against rules ---------------------------------------------------------
S1_NUMBERS = ("L.all", "L.capillary", "U.all", "U.capillary")
ASKED_OF_S1 = (
    # protocol 5, the table, S1, reading (R less the best rule; margins of pass and fail)
    *(
        Asked(
            f"R-rule.{number}",
            "R",
            "rule",
            number,
            FIVE_HUNDREDTHS,
            TWO_HUNDREDTHS,
            "stays",
            True,
        )
        for number in S1_NUMBERS
    ),
    # protocol 5, the table, S1, fail (H less the best rule: "something to learn")
    *(
        Asked(f"H-rule.{score}.all", "H", "rule", f"{score}.all", FIVE_HUNDREDTHS)
        for score in LUMEN_SCORES
    ),
)


def fails_of_s1(c: Found) -> list[str]:
    # protocol 5, the table, S1, fail
    return [
        score
        for score in LUMEN_SCORES
        if c[f"R-rule.{score}.all"].stays and c[f"H-rule.{score}.all"].counts
    ]


def nothing_to_learn_of_s1(c: Found) -> list[str]:
    # protocol 5, the table, S1, not decided ("the held family leaves nothing to learn")
    return [
        score
        for score in LUMEN_SCORES
        if c[f"R-rule.{score}.all"].stays and not c[f"H-rule.{score}.all"].counts
    ]


def word_of_s1(c: Found, about: "About", other: str | None = None) -> str:
    # protocol 5, the table, S1, pass; the three guards, (3), the capillary row
    if all(c[f"R-rule.{number}"].counts for number in S1_NUMBERS):
        return PASS
    if fails_of_s1(c):
        return FAIL
    # protocol 5, the table, S1, not decided ("anything else")
    return NOT_DECIDED


def extra_of_s1(c: Found, word: str, about: "About") -> dict[str, Any]:
    return {
        # protocol 4.4, the best rule for each number
        "best_rule": {number: about.records.best_rule_of(number) for number in S1_NUMBERS},
        "fails_in": fails_of_s1(c),
        "nothing_to_learn_in": nothing_to_learn_of_s1(c),
    }


# ---- S2, physics ---------------------------------------------------------------------
ASKED_OF_S2 = (
    # protocol 5, the table, S2, reading (H less R, row "all"; pass at 0.05, fail at +0.05)
    *(
        Asked(
            f"H-R.{score}.all",
            "H",
            "R",
            f"{score}.all",
            FIVE_HUNDREDTHS,
            FIVE_HUNDREDTHS,
            "stays",
            True,
        )
        for score in LUMEN_SCORES
    ),
    # protocol 5, the table, S2, pass (H less the best rule: "a ceiling worth the name")
    *(
        Asked(f"H-rule.{score}.all", "H", "rule", f"{score}.all", FIVE_HUNDREDTHS)
        for score in LUMEN_SCORES
    ),
)


def ceiling_of_s2(c: Found, score: str) -> bool:
    # protocol 5, the table, S2, pass ("H is a ceiling worth the name")
    return c[f"H-rule.{score}.all"].counts


def word_of_s2(c: Found, about: "About", other: str | None = None) -> str:
    # protocol 5, the table, S2, pass
    if all(c[f"H-R.{score}.all"].stays and ceiling_of_s2(c, score) for score in LUMEN_SCORES):
        return PASS
    # protocol 5, the table, S2, fail, read with its cell "not decided" ("not read")
    if any(
        c[f"H-R.{score}.all"].counts
        and (ceiling_of_s2(c, score) or other == "S2_fail_without_ceiling")
        for score in LUMEN_SCORES
    ):
        return FAIL
    # protocol 5, the table, S2, not decided ("anything else")
    return NOT_DECIDED


def extra_of_s2(c: Found, word: str, about: "About") -> dict[str, Any]:
    words = {}
    for score in LUMEN_SCORES:
        found = c[f"H-R.{score}.all"]
        # protocol 5, the table, S2, not decided ("not read: H is no ceiling")
        if not ceiling_of_s2(c, score):
            words[score] = NO_CEILING
        elif found.counts:
            words[score] = "counts"
        else:
            words[score] = "stays" if found.stays else NOT_DECIDED
    return {"word_of_the_score": words}


# ---- S2x, one physics ----------------------------------------------------------------
ASKED_OF_S2X = tuple(
    # protocol 5, the table, S2x, reading and what follows (+0.05; within 0.02 of 0)
    Asked(
        f"R-X.{score}.all",
        "R",
        "X",
        f"{score}.all",
        FIVE_HUNDREDTHS,
        TWO_HUNDREDTHS,
        "within",
    )
    for score in LUMEN_SCORES
)


def word_of_s2x(c: Found, about: "About", other: str | None = None) -> str:
    # protocol 5, the table, S2x ("no pass or fail")
    return NO_PASS_AND_NO_FAIL


def extra_of_s2x(c: Found, word: str, about: "About") -> dict[str, Any]:
    return {
        # protocol 5, the table, S2x, what follows ("counts at +0.05 in either")
        "counts_in": [s for s in LUMEN_SCORES if c[f"R-X.{s}.all"].counts],
        # protocol 5, the table, S2x, what follows ("both within 0.02 of 0")
        "within_in": [s for s in LUMEN_SCORES if c[f"R-X.{s}.all"].within],
        "x_was_cut": about.x_cut,
    }


# ---- S3, the shortcut ----------------------------------------------------------------
ASKED_OF_S3 = (
    # addendum 1, A.9, the row S3, reading (R less Z and X less Z, in L and in U)
    *(
        Asked(
            f"{arm}-Z.{score}.all",
            arm,
            "Z",
            f"{score}.all",
            FIVE_HUNDREDTHS,
            TWO_HUNDREDTHS,
            "stays",
            True,
        )
        for arm in ("R", "X")
        for score in LUMEN_SCORES
    ),
    # addendum 2, 6.3, the tests on e; addendum 2, 4, point 4 (e calls no seeds)
    *(
        Asked(f"Z-{arm}.e.{score}", "Z", arm, f"e.{score}", NOUGHT)
        for score in LUMEN_SCORES
        for arm in ("X", "R")
    ),
)


def pass_earned_of_s3(c: Found, x_cut: bool) -> list[str]:
    # addendum 1, A.9, what follows for section 6 ("If arm X is cut, S3 cannot pass")
    if x_cut:
        return []
    # addendum 1, A.9, the row S3, pass ("both in that one score")
    return [s for s in LUMEN_SCORES if c[f"R-Z.{s}.all"].counts and c[f"X-Z.{s}.all"].counts]


def word_of_s3(c: Found, about: "About", other: str | None = None) -> str:
    # protocol 6, cut first ("seeds 1 and 2 of Z (S3 is then "not decided")"); A26 (13):
    # whatever runs stand, also three seeds of 4,000 steps: they earn no pass and no fail
    if about.seeds_cut:
        return NOT_DECIDED
    if pass_earned_of_s3(c, about.x_cut):
        return PASS
    # addendum 1, A.9, the row S3, fail ("Arm X is not read by the fail")
    if all(c[f"R-Z.{score}.all"].stays for score in LUMEN_SCORES):
        return FAIL
    # addendum 1, A.9, what follows for section 6 ("not decided: X was cut")
    if about.x_cut and any(c[f"R-Z.{score}.all"].counts for score in LUMEN_SCORES):
        return X_WAS_CUT
    # addendum 1, A.9, the row S3, not decided ("anything else")
    return NOT_DECIDED


def shortcut_of_s3(c: Found, earned: list[str]) -> bool:
    # addendum 2, 6.3, the word "shortcut" (the L marks in every case; U where earned in U)
    marks = ["L"] + (["U"] if "U" in earned else [])
    return all(c[f"Z-{arm}.e.{mark}"].counts for mark in marks for arm in ("X", "R"))


def extra_of_s3(c: Found, word: str, about: "About") -> dict[str, Any]:
    earned = pass_earned_of_s3(c, about.x_cut) if word == PASS else []
    return {
        "pass_earned_in": earned,
        # addendum 1, A.9, the row S3, pass ("The word "shortcut" is used only if ...")
        "shortcut": shortcut_of_s3(c, earned) if word == PASS else None,
        # addendum 1, A.9, the row S3, not decided ("R less Z counts and X less Z does not")
        "z_loss_not_told": word != PASS
        and not about.x_cut
        and any(
            c[f"R-Z.{s}.all"].counts and not c[f"X-Z.{s}.all"].counts for s in LUMEN_SCORES
        ),
        "x_was_cut": about.x_cut,
    }


# ---- S4, the eye model ---------------------------------------------------------------
ASKED_OF_S4 = (
    # protocol 5, the table, S4, reading; protocol 4.2, arm N (thresholds of field 7006)
    *(
        Asked(
            f"R-N.{score}.all",
            "R",
            "N",
            f"{score}.all",
            TWO_HUNDREDTHS,
            TWO_HUNDREDTHS,
            "within",
            True,
        )
        for score in LUMEN_SCORES
    ),
    # protocol 4.2, arm N ("Beside it ... N with thresholds set on eye 6006")
    *(
        Asked(
            f"R-N.{score}.all.eye6006",
            "R",
            "N.eye6006",
            f"{score}.all",
            TWO_HUNDREDTHS,
            TWO_HUNDREDTHS,
            "within",
        )
        for score in LUMEN_SCORES
    ),
    # protocol 4.2, arm N ("and the score without a threshold (3.6) for R and for N")
    Asked(
        "R-N.area_under_precision_recall.once",
        "R",
        "N",
        "area_under_precision_recall.once",
        TWO_HUNDREDTHS,
        TWO_HUNDREDTHS,
        "within",
    ),
)


def within_of(found: Compared, other: str | None) -> bool:
    """The test "within b of 0" as this file reads it, or by one of its other readings."""
    if other == "within_ends":
        return bool(found.within_with_the_ends)
    if other == "within_size":
        return bool(found.within_by_the_size_of_the_sum)
    if other == WITHIN_BOTH:
        return bool(found.within_by_both)
    return bool(found.within)


def word_of_s4(c: Found, about: "About", other: str | None = None, ending: str = "") -> str:
    # protocol 6, cut first ("seeds 1 and 2 of N (S4 likewise)"); A26 (13): whatever runs
    # stand, and with the thresholds of eye 6006 too
    if about.seeds_cut:
        return NOT_DECIDED
    of_l, of_u = c[f"R-N.L.all{ending}"], c[f"R-N.U.all{ending}"]
    # protocol 5, the table, S4, pass ("either counts at +0.02")
    if of_l.counts or of_u.counts:
        return PASS
    # protocol 5, the table, S4, fail ("both within 0.02 of 0")
    if within_of(of_l, other) and within_of(of_u, other):
        return FAIL
    # protocol 5, the table, S4, not decided ("anything else")
    return NOT_DECIDED


def extra_of_s4(c: Found, word: str, about: "About") -> dict[str, Any]:
    # protocol 5, the three guards, (1): no word from arms that were not trained out
    with_eye_6006 = about.guard or word_of_s4(c, about, ending=".eye6006")
    return {
        "word_with_thresholds_from_eye_6006": with_eye_6006,
        # protocol 4.2, arm N ("it depends on where the threshold was set")
        "depends_on_where_the_threshold_was_set": word in (PASS, FAIL)
        and with_eye_6006 != word,
        # protocol 5, the table, S4, not decided ("if N counts above R ..."); A26 (8):
        # wherever N counts above R, in L or in U, whatever the word
        "tubes_teach_more": any(c[f"R-N.{score}.all"].counts_below for score in LUMEN_SCORES),
    }


# ---- S4-K, wiring and depth ----------------------------------------------------------
ASKED_OF_S4K = (
    # protocol 5, the table, S4-K, reading (wiring: K2 of R less K2 of N, both forms)
    *(
        Asked(
            f"R-N.{form}",
            "R",
            "N",
            form,
            FIVE_HUNDREDTHS,
            TWO_HUNDREDTHS,
            "stays",
            True,
            "wiring",
        )
        for form in K2_FORMS
    ),
    # addendum 1, A.10, point 1, the row S4-K, depth (K2 of R less K2 of 2D-V, both forms)
    *(
        Asked(f"R-2D-V.{form}", "R", "2D-V", form, TWO_HUNDREDTHS, None, None, True, "depth")
        for form in K2_FORMS
    ),
    # addendum 1, A.10, point 1 ("Beside both, with no rule reading them ... 2D-P")
    *(Asked(f"R-2D-P.{form}", "R", "2D-P", form, TWO_HUNDREDTHS) for form in K2_FORMS),
)


def halves_of_s4k(c: Found, about: "About") -> dict[str, str]:
    # protocol 5, the three guards, (2), the largest vessel: every test in both forms
    wiring = [c[f"R-N.{form}"] for form in K2_FORMS]
    depth = [c[f"R-2D-V.{form}"] for form in K2_FORMS]
    # protocol 5, the table, S4-K, not decided ("anything else"); addendum 1, A.10 ("Else")
    found = {"wiring": NOT_DECIDED, "depth": NOT_DECIDED}
    # protocol 6, cut first ("seeds 1 and 2 of N (S4 likewise)"); A26 (13): the wiring half
    # reads N and is "not decided" whatever runs stand; the depth half is read as it is
    wiring_is_read = not about.seeds_cut
    # protocol 5, the table, S4-K, pass, wiring ("counts at +0.05 in both forms")
    if wiring_is_read and all(one.counts for one in wiring):
        found["wiring"] = PASS
    # protocol 5, the table, S4-K, fail, wiring ("stays at or below +0.02 in both forms")
    elif wiring_is_read and all(one.stays for one in wiring):
        found["wiring"] = FAIL
    # addendum 1, A.10, point 1, the row S4-K, depth, pass ("counts at +0.02 in both forms")
    if all(one.counts for one in depth):
        found["depth"] = PASS
    # addendum 1, A.10, point 1, the row S4-K, depth, fail ("counts at -0.02 in both forms")
    elif all(one.counts_below for one in depth):
        found["depth"] = FAIL
    return found


def joined(halves: dict[str, str]) -> str:
    return f"wiring: {halves['wiring']}; depth: {halves['depth']}"


def word_of_s4k(c: Found, about: "About", other: str | None = None) -> str:
    return joined(halves_of_s4k(c, about))


def half_by_half(
    on_three: dict[str, str], on_five: dict[str, str], called_by: list[str]
) -> dict[str, str]:
    """The words of the two halves of S4-K where the row called seeds 3 and 4 and has
    them (A26 (2); addendum 2, head, the tie rule): the harder word, half by half."""
    found = {}
    for half, word in on_five.items():
        # protocol 5 ("the same tests are applied to the five d_i"): the half that called
        if half in called_by:
            found[half] = word
        # addendum 1, A.15, point 3 ("A reading that was decided on three seeds stands"),
        # read with addendum 2, 4, point 4 (S4-K is one reading): a half that did not
        # call keeps its word only where three seeds and five give the same one
        else:
            found[half] = word if word == on_three[half] else NOT_DECIDED
    return found


def runs_of_k(about: "About") -> dict[str, dict[str, float | None]]:
    # protocol 5, the table, S4-K, what follows ("Every sentence about K ... gives the
    # share of the largest run"): of the run of R's seed 0 that the row reads
    main = about.records.main_of("R", 0, about.steps)
    return {
        name: {
            kind: written(exact(main.get(f"{name}.{kind}"))) for kind in ("artery", "vein")
        }
        for name in ("runs", "largest_run_share")
    }


def sign_against_2d_p_differs(c: Found, scores: tuple[str, ...]) -> list[str]:
    # addendum 1, A.10, point 1 ("Where a sign against 2D-P differs from the sign ...")
    found = []
    for score in scores:
        by_v, by_p = c[f"R-2D-V.{score}"].mean, c[f"R-2D-P.{score}"].mean
        if by_v is not None and by_p is not None and by_v * by_p < 0:
            found.append(score)
    return found


def extra_of_s4k(c: Found, word: str, about: "About") -> dict[str, Any]:
    halves = halves_of_s4k(c, about)
    return {
        # protocol 5, the three guards, (1): no word from arms that were not trained out
        "wiring": about.guard or halves["wiring"],
        "depth": about.guard or halves["depth"],
        **runs_of_k(about),
        "sign_against_2D-P_differs": sign_against_2d_p_differs(c, K2_FORMS),
    }


# ---- S5, picture against volume ------------------------------------------------------
SCORES_OF_S5 = LABELS + K2_FORMS
ASKED_OF_S5 = (
    # addendum 1, A.10, point 1, the row S5, reading (P of R less the same score of 2D-V)
    *(
        Asked(
            f"R-2D-V.{score}",
            "R",
            "2D-V",
            score,
            TWO_HUNDREDTHS,
            TWO_HUNDREDTHS,
            "stays",
            True,
        )
        for score in SCORES_OF_S5
    ),
    # addendum 1, A.10, point 1 ("Beside both ... against 2D-P on the pictures")
    *(
        Asked(f"R-2D-P.{score}", "R", "2D-P", score, TWO_HUNDREDTHS, TWO_HUNDREDTHS, "stays")
        for score in SCORES_OF_S5
    ),
    # addendum 1, A.10, point 1 ("and R on its four own-family test volumes ... less 2D-P")
    *(
        Asked(
            f"R.own_family-2D-P.{score}",
            "R.own_family",
            "2D-P.four_pictures",
            score,
            TWO_HUNDREDTHS,
            TWO_HUNDREDTHS,
            "stays",
        )
        for score in SCORES_OF_S5
    ),
)


def passes_of_s5(c: Found) -> list[str]:
    # addendum 1, A.10, point 1, the row S5, pass ("at least one of the four")
    found = [label for label in LABELS if c[f"R-2D-V.{label}"].counts]
    # addendum 1, A.10, point 1, the row S5, pass ("K2: in both forms")
    if all(c[f"R-2D-V.{form}"].counts for form in K2_FORMS):
        found.append("K2")
    return found


def stays_of_s5(c: Found, other: str | None = None) -> list[str]:
    # addendum 1, A.10, point 1, the row S5, fail ("on every one of the four")
    found = [label for label in LABELS if c[f"R-2D-V.{label}"].stays]
    # protocol 5, the three guards, (2); addendum 2, head, the tie rule: K2 in both forms
    forms = K2_FORMS[:1] if other == "S5_fail_K2_first_form" else K2_FORMS
    if all(c[f"R-2D-V.{form}"].stays for form in forms):
        found.append("K2")
    return found


def word_of_s5(c: Found, about: "About", other: str | None = None) -> str:
    if passes_of_s5(c):
        return PASS
    if len(stays_of_s5(c, other)) == len(LABELS) + 1:
        return FAIL
    # addendum 1, A.10, point 1, the row S5 ("Else not decided")
    return NOT_DECIDED


def extra_of_s5(c: Found, word: str, about: "About") -> dict[str, Any]:
    main = about.records.main_of("R", 0, about.steps)
    return {
        "passes_on": passes_of_s5(c),
        "stays_on": stays_of_s5(c),
        "sign_against_2D-P_differs": sign_against_2d_p_differs(c, SCORES_OF_S5),
        # addendum 1, A.10, point 4 ("the Dice of 'every A-scan marked' on that label")
        "every_pixel_marked": {
            label: written(exact(main.get(f"{label}.every_pixel_marked"))) for label in LABELS
        },
        # protocol 5, the table, S4-K, what follows ("Every sentence about K ..."): S5
        # reads K2 too (A26 (11))
        **runs_of_k(about),
    }


@dataclass(frozen=True)
class Row:
    """A row of the table: the arms that its tests read, the differences that it asks
    for, its rule, what stands beside its word, the places where it can be read two ways
    with "fail" against "not decided" (and the two of them that are also read the other
    way together), the numbers whose best rule it reads, and whether 2D-P stands beside."""

    arms: tuple[str, ...]
    asks: tuple[Asked, ...]
    word: Callable[..., str]
    extra: Callable[[Found, str, "About"], dict[str, Any]]
    places: tuple[str, ...] = ()
    together: str | None = None
    numbers_of_the_rules: tuple[str, ...] = ()
    with_2d_p_beside: bool = False


# addendum 2, 4, point 4 (the arms of a reading)
TABLE: dict[str, Row] = {
    "S1": Row(("R", "H"), ASKED_OF_S1, word_of_s1, extra_of_s1, (), None, S1_NUMBERS),
    "S2": Row(
        ("H", "R"),
        ASKED_OF_S2,
        word_of_s2,
        extra_of_s2,
        ("S2_fail_without_ceiling",),
        None,
        tuple(f"{score}.all" for score in LUMEN_SCORES),
    ),
    "S2x": Row(("R", "X"), ASKED_OF_S2X, word_of_s2x, extra_of_s2x),
    "S3": Row(("R", "Z", "X"), ASKED_OF_S3, word_of_s3, extra_of_s3),
    "S4": Row(
        ("R", "N"),
        ASKED_OF_S4,
        word_of_s4,
        extra_of_s4,
        ("within_ends", "within_size"),
        WITHIN_BOTH,
    ),
    "S4-K": Row(
        ("R", "N", "2D-V"), ASKED_OF_S4K, word_of_s4k, extra_of_s4k, with_2d_p_beside=True
    ),
    "S5": Row(
        ("R", "2D-V"),
        ASKED_OF_S5,
        word_of_s5,
        extra_of_s5,
        ("S5_fail_K2_first_form",),
        with_2d_p_beside=True,
    ),
}
# addendum 2, 4, point 4 ("S2x has no pass and no fail and calls none")
ROWS_THAT_CALL_NO_SEEDS = ("S2x",)
# addendum 1, A.13 ("Every sentence about U says what it is made of ...")
ROWS_THAT_READ_U = ("S1", "S2", "S2x", "S3", "S4")


def sentences_of(
    row: str,
    word: str,
    extra: dict[str, Any],
    about: "About",
    found: Found,
    called: bool,
    trained: bool,
    a_half_reads_otherwise: bool = False,
) -> list[str]:
    """The names of the sentences that the report says beside the word of a row, in the
    order of FORMAT.md, 2.9. A word of the guard "trained out" carries only the sentences
    that hold always, the one on 2D-P and the six that are of every row."""
    said: list[str] = []
    cut = about.cut

    def say(name: str, applies: bool, always: bool = False) -> None:
        if applies and (always or about.guard is None):
            said.append(name)

    if row == "S1":
        # protocol 5, the table, S1, what follows ("Every sentence about S1 says ...")
        say("S1.rules_were_set_in_the_held_family", True, True)
        say(
            "S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold",
            word == PASS,
        )
        for score in LUMEN_SCORES:
            say(
                f"S1.fail.no_more_than_a_rule_can_read_in_{score}",
                word == FAIL and score in extra["fails_in"],
            )
        say("S1.not_decided.has_not_failed", word == NOT_DECIDED)
        for score in LUMEN_SCORES:
            say(
                f"S1.the_held_family_leaves_nothing_to_learn_in_{score}",
                score in extra["nothing_to_learn_in"],
            )
    if row == "S2":
        # addendum 1, C, S2 ("easier to pass than in version 2; the report says so")
        say("S2.easier_to_pass_than_in_version_2", True, True)
        # protocol 4.2, thresholds ("it is said beside every reading against a rule")
        say("S2.rules_were_set_in_the_held_family", True, True)
        say("S2.pass.a_volume_with_random_physics_may_be_written", word == PASS)
        say("S2.fail.no_volume_with_one_fixed_physics", word == FAIL)
        say("S2.not_decided.as_fail", word == NOT_DECIDED)
        for score in LUMEN_SCORES:
            say(
                f"S2.not_read_H_is_no_ceiling_in_{score}",
                extra["word_of_the_score"][score] == NO_CEILING,
            )
    if row == "S2x":
        # addendum 1, C, S2x ("the report gives the 0.43 beside it")
        say(
            "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43",
            bool(extra["counts_in"]),
        )
        say(
            "S2x.drawing_the_physics_at_random_bought_nothing",
            extra["within_in"] == list(LUMEN_SCORES),
        )
        say("S2x.X_was_cut", cut >= 3)
    if row == "S3":
        # addendum 1, A.9, the row S3 ("the stack as built is not written in any case")
        say("S3.the_stack_as_built_is_not_written", True, True)
        say(
            "S3.pass.taught_on_the_stack_finds_lumen_worse.X_was_taught_a_hard_physics",
            word == PASS,
        )
        say("S3.shortcut", extra["shortcut"] is True)
        # addendum 2, 6.3 ("For U the second part lies outside the mask ...")
        say(
            "S3.shortcut.for_U_the_second_part_lies_outside_the_mask",
            extra["shortcut"] is True and "U" in extra["pass_earned_in"],
        )
        say("S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade", word == FAIL)
        say(
            "S3.not_decided.loss_of_Z_cannot_be_told_from_one_fixed_physics",
            extra["z_loss_not_told"],
        )
        say("S3.not_decided.X_was_cut", word == X_WAS_CUT)
        # addendum 1, A.9 (""X less Z counts" is read with that sentence beside it")
        say(
            "S3.X_less_Z_counts.X_was_taught_a_hard_physics",
            word != PASS and any(found[f"X-Z.{s}.all"].counts for s in LUMEN_SCORES),
        )
    if row == "S4":
        # addendum 2, 3, the word "anatomy" (it stands in the gate's file)
        say("S4.words_by_the_gate", True, True)
        # addendum 2, 1.1 (a pass of S4 is a pass against short random tubes)
        say("S4.against_short_random_tubes", True, True)
        # protocol 5, the table, S4, what follows ("Arm N stays in stage R either way")
        say("S4.arm_N_stays_in_stage_R", True, True)
        say("S4.pass.the_eye_model_helps_to_find_lumen", word == PASS)
        say("S4.fail.the_eye_model_is_not_needed_to_find_lumen", word == FAIL)
        say("S4.tubes_teach_more", extra["tubes_teach_more"])
        say(
            "S4.depends_on_where_the_threshold_was_set",
            extra["depends_on_where_the_threshold_was_set"],
        )
    if row == "S4-K":
        # protocol 5, the table, S4-K, what follows ("on about 32 vessels of two eyes")
        say("S4-K.on_about_32_vessels_of_two_eyes", True, True)
        # addendum 1, A.10, point 3 ("the report says the 4.5 beside S5 and S4-K")
        say("S4-K.the_references_see_4.5_times_the_A-scans", True, True)
        # addendum 2, 3 ("Every sentence that holds R against N (S4, S4-K wiring, ...)")
        say("S4-K.wiring.words_by_the_gate", True, True)
        say("S4-K.wiring.pass.a_cue_for_artery_and_vein", extra["wiring"] == PASS)
        say("S4-K.wiring.fail.no_cue_beyond_calibre_and_depth", extra["wiring"] == FAIL)
        say("S4-K.depth.pass.depth_helps", extra["depth"] == PASS)
        say("S4-K.depth.fail.depth_hurts", extra["depth"] == FAIL)
        # A26 (2): the word of three seeds and the word of five are both shown
        say(
            "S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds",
            called and trained and a_half_reads_otherwise,
        )
        say(
            "S4-K.2D-P_was_tested_in_the_physics_it_was_taught_in",
            bool(extra["sign_against_2D-P_differs"]),
        )
    if row == "S5":
        say("S5.the_references_see_4.5_times_the_A-scans", True, True)
        # protocol 5, the table, S4-K, what follows ("Every sentence about K says ...")
        say("S5.on_about_32_vessels_of_two_eyes", True, True)
        say("S5.pass.a_projection_can_show_what_a_volume_adds", word == PASS)
        say("S5.fail.projections_cannot_show_what_a_volume_adds", word == FAIL)
        say("S5.not_decided.R1_is_read_as_it_falls", word == NOT_DECIDED)
        say(
            "S5.2D-P_was_tested_in_the_physics_it_was_taught_in",
            bool(extra["sign_against_2D-P_differs"]),
        )
    # addendum 1, A.13 ("Every sentence about U says what it is made of ...")
    say("U.what_it_is_made_of_and_the_share_of_each_band", row in ROWS_THAT_READ_U, True)
    # protocol 4.2, trained out ("This is asked of R, H, N, Z, X, 2D-V and 2D-P")
    say(
        "2D-P_is_not_trained_out",
        TABLE[row].with_2d_p_beside and about.records.word_of_2d_p() != "trained out",
        True,
    )
    # protocol 5, after the table ("if the rows disagree in sign the report says so")
    say("rows_disagree_in_sign", any(one.rows_disagree for one in found.values()), True)
    # protocol 6, cut first ("seeds 1 and 2 of Z ...; seeds 1 and 2 of N")
    for arm, first_cut in SEEDS_1_AND_2_CUT_FROM.items():
        cut_for_the_row = arm in TABLE[row].arms and cut >= first_cut
        say(f"seeds_1_and_2_of_{arm}_were_cut", cut_for_the_row, True)
    # protocol 4.2, trained out ("the report gives both sets of numbers")
    say("read_at_4000_steps", about.steps == STEPS_OF_THE_TWIN, True)
    say("seeds_3_and_4_are_called", called and not trained, True)
    say("decided_on_five_seeds", called and trained, True)
    return said


# ======================================================================================
# 2. The three words (protocol 5): tests on the d_i, their mean and variance (n - 1)
# ======================================================================================


def counts_at(d: list[Fraction], mean: Fraction, variance: Fraction, m: Fraction) -> bool:
    # protocol 5, the three words, "Counts at +m"
    return all(x > 0 for x in d) and mean > m and mean > 0 and mean * mean > 4 * variance


def counts_below(d: list[Fraction], mean: Fraction, variance: Fraction, m: Fraction) -> bool:
    # protocol 5, the three words, "Counts at -m" ("the same with the signs turned")
    return counts_at([-x for x in d], -mean, variance, m)


def stays_at_or_below(
    d: list[Fraction], mean: Fraction, variance: Fraction, b: Fraction
) -> bool:
    # protocol 5, the three words, "Stays at or below b"
    return all(x <= b for x in d) and b - mean >= 0 and 4 * variance <= (b - mean) ** 2


def within_of_nought(
    d: list[Fraction],
    mean: Fraction,
    variance: Fraction,
    b: Fraction,
    with_the_ends: bool = False,
    size_of_the_sum: bool = False,
) -> bool:
    # protocol 5, the three words, "Within b of 0"
    if with_the_ends:
        between = all(-b <= x <= b for x in d)
    else:
        between = all(-b < x < b for x in d)
    if size_of_the_sum:
        # the other reading: the size of (mean + 2 sd) is at or below b
        small = (b - mean >= 0 and 4 * variance <= (b - mean) ** 2) and (
            mean + b >= 0 or 4 * variance >= (mean + b) ** 2
        )
    else:
        # the reading taken, the harder one: the size of the mean, plus 2 sd
        small = b - abs(mean) >= 0 and 4 * variance <= (b - abs(mean)) ** 2
    return between and small


# ======================================================================================
# 3. The guards (protocol 5, "Three guards hold for every reading")
# ======================================================================================
# (2), the largest vessel, is in the rows S4-K and S5: K2 in both forms. (3), the rows,
# is ``rows_of`` below and the capillary row of S1. (1), trained out, is here.


@dataclass
class About:
    """What holds for a row before any difference is read: the cuts, the arms that are
    left, whether a cut took seeds 1 and 2 of one of its arms, the steps that it is read
    at, and the word of the guard "trained out"."""

    records: "Records"
    cut: int
    x_cut: bool
    seeds_cut: bool
    arms: tuple[str, ...]
    steps: int
    guard: str | None


def about_a_row(row: str, records: "Records") -> About:
    cut = records.cut if records.cut is not None else 0
    # protocol 6, cut first ("seeds 1 and 2 of Z ...; seeds 1 and 2 of N"): by the number
    # of the cut, whatever runs stand (A26 (13))
    seeds_cut = any(
        cut >= SEEDS_1_AND_2_CUT_FROM.get(arm, MOST_CUTS + 1) for arm in TABLE[row].arms
    )
    # addendum 1, A.9 ("A fail stands without X"): an arm cut whole is no arm of the row
    arms = tuple(arm for arm in TABLE[row].arms if not records.cut_whole(arm))
    at_2000 = [records.trained_out_word(arm, STEPS) for arm in arms]
    # protocol 4.2, trained out ("not given a word from the runs of 2,000 steps")
    steps = STEPS_OF_THE_TWIN if "not trained out" in at_2000 else STEPS
    at_4000 = [records.trained_out_word(arm, STEPS_OF_THE_TWIN) for arm in arms]
    asked = at_2000 + (at_4000 if steps == STEPS_OF_THE_TWIN else [])
    guard = None
    # protocol 6, cuts ("A reading whose arm has no twin says "trained out: not checked"")
    if any(word not in ("trained out", "not trained out") for word in asked):
        guard = NOT_CHECKED
    # protocol 4.2, trained out ("the word ... is "not decided: not trained out"")
    elif steps == STEPS_OF_THE_TWIN and "not trained out" in at_4000:
        guard = NOT_TRAINED_OUT
    return About(records, cut, records.cut_whole("X"), seeds_cut, arms, steps, guard)


def rows_of(
    asked: Asked, mean: Fraction | None, entries: list[tuple[dict, dict]], rule: dict | None
) -> tuple[dict[str, dict[str, float | None]], bool | None]:
    """The rows "wide" and "capillary" beside a difference in the row "all" of L or of
    U, each with its recall, and whether a row disagrees with "all" in sign."""
    # protocol 5, the three guards, (3), the rows
    score = asked.score.split(".")[0]

    def recall(side: int, name: str) -> Fraction | None:
        if rule is not None and side == 1:
            return exact(rule.get(name))
        return mean_or_none([exact(pair[side].get(name)) for pair in entries])

    found: dict[str, dict[str, float | None]] = {}
    means: list[Fraction | None] = []
    for row in ("all", "wide", "capillary"):
        found[row] = {}
        if row != "all":
            of_row = mean_or_none(
                [
                    difference(
                        exact(first.get(f"{score}.{row}")),
                        exact(second.get(f"{score}.{row}")),
                    )
                    for first, second in entries
                ]
            )
            means.append(of_row)
            found[row]["mean"] = written(of_row)
        found[row]["recall_first"] = written(recall(0, f"{score}.{row}.recall"))
        found[row]["recall_second"] = written(recall(1, f"{score}.{row}.recall"))
    # protocol 5, after the table ("if the rows disagree in sign the report says so")
    disagree = None
    if mean is not None:
        disagree = any(one is not None and mean * one < 0 for one in means)
    return found, disagree


# ======================================================================================
# 4. Seeds 3 and 4 (protocol 5; addendum 1, A.15, point 3; addendum 2, 4, point 4)
# ======================================================================================


def other_readings(row: str, found: Found, word: str, about: About) -> list[dict[str, str]]:
    """Each place where the texts can be read two ways and reading that one place the
    other way changes the word of the row (FORMAT.md, 2.8), with the other word."""
    # addendum 2, head, the tie rule ("the word is "not decided" and the report gives both")
    table = TABLE[row]
    if about.guard is not None:
        return []
    listed = []
    for place in table.places:
        other = table.word(found, about, place)
        if other != word:
            listed.append({"place": place, "word": other})
    # A26 (1): the two places of "within" read the other way together, where neither
    # alone changes the word
    if not listed and table.together is not None:
        other = table.word(found, about, table.together)
        if other != word:
            listed.append({"place": table.together, "word": other})
    return listed


def calling(row: str, word_on_three: str, three: Found, about: About) -> list[str]:
    """What calls for seeds 3 and 4, from the three seeds alone: the row by its name, or
    for S4-K each half that calls by its own; nothing where none are called. It is asked
    once: a word on five seeds calls nothing (protocol 5, "No third round")."""
    table = TABLE[row]
    if about.guard is not None or row in ROWS_THAT_CALL_NO_SEEDS:
        return []
    # protocol 6, cut first ("seeds 1 and 2 of Z (S3 is then "not decided"); seeds 1 and 2
    # of N (S4 likewise)"); A26 (13): by the number of the cut, whatever runs stand
    if about.seeds_cut:
        return []
    # protocol 5 ("trained for the two arms of that reading"): no arm cut, three seeds each
    if len(about.arms) != len(table.arms) or not all(
        about.records.stands(arm, seed, about.steps)
        for arm in table.arms
        for seed in THREE_SEEDS
    ):
        return []
    # addendum 1, A.15, point 3 ("A reading that was decided on three seeds stands");
    # A26 (1): by another reading of a place that can be read two ways the row failed on
    # three seeds, and then it is not read again
    if any(one["word"] == FAIL for one in other_readings(row, three, word_on_three, about)):
        return []
    if row == "S4-K":
        halves = halves_of_s4k(three, about)
        open_parts = [half for half, word in halves.items() if word == NOT_DECIDED]
    else:
        open_parts = [row] if word_on_three == NOT_DECIDED else []
    called_by = []
    for part in open_parts:
        for one in table.asks:
            if not one.calls or (one.half is not None and one.half != part):
                continue
            # protocol 5, the table, S2, not decided ("not read: H is no ceiling"); A26 (3):
            # a score that is not read is not a test that is not decided
            if row == "S2" and not ceiling_of_s2(three, one.score.split(".")[0]):
                continue
            # addendum 1, A.15, point 3 ("the test is not decided and the standard
            # deviation of that score's d_i is above half the margin")
            variance = three[one.name].variance
            if three[one.name].not_decided and variance is not None:
                if 4 * variance > one.margin * one.margin and part not in called_by:
                    called_by.append(part)
    return called_by


def reading_of_a_row(row: str, records: "Records", power: "Power") -> dict[str, Any]:
    """Everything that is given for one row of the table (FORMAT.md, 2.3)."""
    table = TABLE[row]
    about = about_a_row(row, records)
    three = differences(table.asks, THREE_SEEDS, about.steps, records, power, None)
    # protocol 5, the three guards, (1) ("no word from arms that were not")
    word_on_three = about.guard or table.word(three, about)
    called_by = calling(row, word_on_three, three, about)
    called = bool(called_by)
    # protocol 5 ("once, and the same tests are applied to the five d_i"); the runs of
    # seeds 3 and 4 are those of the steps that the row is read at, and no others
    five = None
    if records.step_11_ended and all(
        records.stands(arm, seed, about.steps)
        for arm in about.arms
        for seed in SEEDS_OF_STEP_11
    ):
        five = differences(table.asks, FIVE_SEEDS, about.steps, records, power, three)
    word_on_five = None if five is None else about.guard or table.word(five, about)
    # addendum 1, A.15, point 3 ("printed beside and change no word")
    trained = called and five is not None
    found = five if trained and five is not None else three
    word = word_on_five if trained and word_on_five is not None else word_on_three
    halves, a_half_reads_otherwise = None, False
    if row == "S4-K" and trained and five is not None:
        on_three, on_five = halves_of_s4k(three, about), halves_of_s4k(five, about)
        halves = half_by_half(on_three, on_five, called_by)
        a_half_reads_otherwise = any(
            on_three[half] != on_five[half] for half in on_three if half not in called_by
        )
        word = joined(halves)
    extra = table.extra(found, word, about)
    if halves is not None:
        # the two words that the word of the row joins
        extra.update(halves)
    two_readings = other_readings(row, found, word, about)
    # protocol 4.2, trained out ("the report gives both sets of numbers")
    at_2000 = None
    if about.steps == STEPS_OF_THE_TWIN:
        at_2000 = differences(table.asks, THREE_SEEDS, STEPS, records, power, None)
    said = sentences_of(
        row, word, extra, about, found, called, trained, a_half_reads_otherwise
    )
    return {
        "word": word,
        "word_on_three_seeds": word_on_three,
        "word_on_five_seeds": word_on_five,
        "two_readings": two_readings,
        "sentences": said,
        "cut": about.cut,
        "read_at_steps": about.steps,
        "trained_out": {
            arm: {
                "at_2000": records.trained_out_word(arm, STEPS),
                "at_4000": records.trained_out_word(arm, STEPS_OF_THE_TWIN),
            }
            # protocol 4.2, trained out ("asked of R, H, N, Z, X, 2D-V and 2D-P")
            for arm in table.arms + (("2D-P",) if table.with_2d_p_beside else ())
        },
        "seeds_3_and_4": {
            "called": called,
            "arms": list(table.arms) if called else [],
            "trained": trained,
        },
        "extra": extra,
        "comparisons": as_given(three),
        "comparisons_on_five_seeds": None if five is None else as_given(five),
        "comparisons_at_2000_steps": None if at_2000 is None else as_given(at_2000),
    }


# ======================================================================================
# 5. What a "no" is worth (protocol 5, amendment A10)
# ======================================================================================


class Power:
    """The frozen helper of the protocol, ``caught_nine_in_ten(spread, margin, n)``,
    loaded from its place and called once for each distinct (spread, margin, n)."""

    def __init__(self, function: Callable[[float, float, int], float] | None = None) -> None:
        self.function = function if function is not None else frozen_helper()
        self.held: dict[tuple[float, float, int], float | None] = {}

    def caught(self, spread: float, margin: float, n: int) -> float | None:
        # protocol 5, what a "no" is worth ("caught nine times in ten")
        key = (spread, margin, n)
        if key not in self.held:
            found = float(self.function(spread, margin, n))
            self.held[key] = found if math.isfinite(found) else None
        return self.held[key]


def a_def_of_the_file(found: Any, name: str, file: str | None) -> bool:
    """Whether what stands under a name of a file that was loaded is a function of
    Python that a ``def`` of that name in that file made (A26 (24 (b))). A class, an
    object that can be called, a built-in, a function of one line (``lambda``), a function
    of another file and a ``def`` of another name are none."""
    if not isinstance(found, types.FunctionType):
        return False
    return found.__code__.co_name == name and found.__code__.co_filename == file


def frozen_helper() -> Callable[[float, float, int], float]:
    """``caught_nine_in_ten`` of ``protocol/power_of_the_rule.py``, loaded from its place
    and called as it stands (addendum 2, 4, point 1; A26 (15)): no digest is held here.
    Where the helper cannot be loaded an error is raised, and the making ends with it
    and writes no reading (A26 (19 (d)), (21 (c)), (22 (c)), (24 (b))): the file is not
    there, is no Python, ends in an error or asks for the end of the process while it is
    loaded, or what stands under the name is no function that the file defines. A file
    that ends the process past Python ends the making as it ends it (A26 (24 (c)))."""
    spec = importlib.util.spec_from_file_location("power_of_the_rule", POWER_OF_THE_RULE)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    try:
        spec.loader.exec_module(module)  # type: ignore[union-attr]
    except SystemExit as ended:
        # A26 (22 (c)) ("ends the process while it is loaded"), whatever its exit code
        raise ImportError(
            f"{POWER_OF_THE_RULE} ended the process while it was loaded: no helper"
        ) from ended
    function = getattr(module, THE_NAME_OF_THE_HELPER, None)
    file = spec.origin  # type: ignore[union-attr]
    # A26 (24 (b)) ("taken only if it is a function of Python defined in that file (a def)")
    if not a_def_of_the_file(function, THE_NAME_OF_THE_HELPER, file):
        raise ImportError(
            f"{POWER_OF_THE_RULE} defines no function {THE_NAME_OF_THE_HELPER}: no helper"
        )
    return function


# ======================================================================================
# 6. The records and the arithmetic
# ======================================================================================


def loaded(path: Path) -> Any:
    """What a JSON file of the runs directory holds; None where it does not stand."""
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def as_dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def exact(value: Any) -> Fraction | None:
    """The decimal number that a record holds, as a fraction; None for what is no
    number (absent, NaN, infinite, or no number at all)."""
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return Fraction(repr(value))


def written(value: Fraction | None) -> float | None:
    return None if value is None else float(value)


def difference(first: Fraction | None, second: Fraction | None) -> Fraction | None:
    # protocol 5, first paragraph ("d_i is the score of seed i of the first less ...")
    return None if first is None or second is None else first - second


def mean_or_none(values: list[Fraction | None]) -> Fraction | None:
    """The mean of the numbers; None where there is none or where one is no number."""
    numbers = [value for value in values if value is not None]
    if not values or len(numbers) != len(values):
        return None
    return sum(numbers, Fraction(0)) / len(numbers)


class Records:
    """What the queue left in the runs directory, as far as a reading reads it."""

    def __init__(self, runs: Path) -> None:
        # protocol 6, twice by separate code: the scores of the harness's scorer are read
        held = as_dict(loaded(runs / "scores.json"))
        self.runs = as_dict(held.get("runs"))
        self.rules = as_dict(as_dict(held.get("rules")).get("main"))
        # addendum 2, 4, point 6 ("the second freeze is a second file")
        self.step_11_ended = (runs / "STEP_11_ENDED").exists()
        later = loaded(runs / "scores_step_11.json") if self.step_11_ended else None
        self.runs_of_step_11 = as_dict(as_dict(later).get("runs"))
        # protocol 4.4 ("The best rule for each number ... No test eye chooses anything")
        rules = as_dict(loaded(runs / "rules" / "rules.json"))
        self.best_rule = as_dict(rules.get("best_rule"))
        # protocol 4.2, trained out; protocol 6, the queue, step (5) and step (7b)
        self.trained_out = as_dict(loaded(runs / "trained_out.json"))
        # protocol 6, cut first; addendum 1, A.15, point 4 ("decided before step 9"): the
        # number of cuts in force, one of the whole numbers 0 to 6, or None
        cut = as_dict(loaded(runs / "test_eyes_begun.json")).get("cut")
        whole = isinstance(cut, int) and not isinstance(cut, bool)
        self.cut = cut if whole and 0 <= cut <= MOST_CUTS else None

    def not_read_because(self, row: str) -> str | None:
        """Why a row cannot be read at all, in the words of A26 (12), the first that
        applies; None where it can. A word that is read from no scores was not earned."""
        if not self.runs:
            return NO_SCORES
        if self.cut is None:
            return NO_CUT
        # protocol 4.4 ("The best rule for each number"): S1 and S2 read it. A26 (19 (a)): a
        # best rule that is named and has no score is read as no best rule. This comes
        # before the guard "trained out" (A26 (20 (b)))
        if any(
            self.score_of_the_best_rule(number) is None
            for number in TABLE[row].numbers_of_the_rules
        ):
            return NO_SUCH_FORM
        return None

    def cut_whole(self, arm: str) -> bool:
        # protocol 6, cut first ("2D-P; arm X (it has no pass or fail)")
        return self.cut is not None and self.cut >= CUT_WHOLE_FROM.get(arm, MOST_CUTS + 1)

    def trained_out_word(self, arm: str, steps: int) -> str | None:
        word = as_dict(as_dict(self.trained_out.get(f"at_{steps}")).get(arm)).get("word")
        return word if isinstance(word, str) else None

    def steps_of_2d_p(self) -> int:
        """The steps of the runs of 2D-P that stand beside a row (A26 (9)): 4,000 where
        2D-P was not trained out at 2,000 steps (the queue then trains it again)."""
        late = self.trained_out_word("2D-P", STEPS) == "not trained out"
        return STEPS_OF_THE_TWIN if late else STEPS

    def word_of_2d_p(self) -> str | None:
        # protocol 4.2, trained out: the word of 2D-P at the steps its runs are read at
        return self.trained_out_word("2D-P", self.steps_of_2d_p())

    def best_rule_of(self, number: str) -> str | None:
        """The word of the best rule of a number; None where the record of the rules
        names none: nothing, no text, or a text that is none of the seven words of the
        rules (the prior, an empty text, ``rule07``, ``rule0``, ``rule8``, ``rule10``, a
        rule's word with anything before or after it)."""
        rule = self.best_rule.get(number)
        # A26 (24 (a)) ("not rule07, rule0, rule8 or rule10, not the prior, not a word with
        # anything before or after it"); addendum 1, A.13 ("Beside the rules stands a floor
        # ...: the prior by sample"): what stands beside the rules is no best rule
        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES
        return rule if named else None

    def rule_key(self, number: str) -> str | None:
        rule = self.best_rule_of(number)
        return None if rule is None else f"{rule}_{number}"

    def score_of_the_best_rule(self, number: str) -> Fraction | None:
        """The score of the best rule of a number in that number (FORMAT 1.3); None where
        no best rule is named, or the scores of the rules hold no entry for it, or that
        entry holds no number there (A26 (19 (a)); FORMAT 2.11)."""
        key = self.rule_key(number)
        if key is None or key not in self.rules:
            return None
        return exact(as_dict(self.rules[key]).get(number))

    def part(self, arm: str, seed: int, steps: int, threshold_set: str) -> dict | None:
        """The sealed test part of one run under one threshold set; None where the run
        does not stand or its arm was cut."""
        if self.cut_whole(arm):
            return None
        name = f"{arm}_s{seed}" + ("" if steps == STEPS else f"_{steps}")
        held = self.runs_of_step_11 if seed in SEEDS_OF_STEP_11 else self.runs
        return as_dict(as_dict(held[name]).get(threshold_set)) if name in held else None

    def stands(self, arm: str, seed: int, steps: int) -> bool:
        return self.part(arm, seed, steps, "own") is not None

    def main_of(self, arm: str, seed: int, steps: int) -> dict:
        return as_dict(as_dict(self.part(arm, seed, steps, "own")).get("main"))

    def side(self, side: str, number: str, seed: int, steps: int) -> dict | None:
        """What one side of a difference holds for one seed, name to number; None where
        it does not stand. ``steps`` are those of the arms of the row; 2D-P, an arm of no
        row, has its own."""
        if side == "rule":
            # protocol 5, first paragraph ("against a rule: less the rule's score")
            return as_dict(self.rules.get(self.rule_key(number)))
        if side.split(".")[0] == "2D-P":
            # addendum 1, A.10, point 1 ("Beside both, with no rule reading them"); A26 (9)
            steps = self.steps_of_2d_p()
        if side in ("R.own_family", "2D-P.four_pictures"):
            # protocol 6, cut first ("the own-family test volumes; 2D-P")
            if self.cut is not None and self.cut >= CUT_OF_THE_OWN_FAMILY:
                return None
            part = self.part(side.split(".")[0], seed, steps, "own")
            if part is None:
                return None
            if side == "R.own_family":
                return as_dict(part.get("own_family"))
            volumes = [as_dict(as_dict(part.get("per_volume")).get(v)) for v in FOUR_PICTURES]
            found = {}
            for name in sorted({name for volume in volumes for name in volume}):
                numbers = [exact(volume.get(name)) for volume in volumes]
                held = [one for one in numbers if one is not None]
                if held:
                    found[name] = sum(held, Fraction(0)) / len(held)
            return found
        arm, _, threshold_set = side.partition(".")
        part = self.part(arm, seed, steps, threshold_set or "own")
        return None if part is None else as_dict(part.get("main"))


def differences(
    asks: tuple[Asked, ...],
    seeds: tuple[int, ...],
    steps: int,
    records: Records,
    power: Power,
    on_three: Found | None,
) -> Found:
    """Every difference that a row asks for, on the seeds named, from the runs of
    ``steps`` steps. A difference against 2D-P is read by no rule: it stands on seeds 0,
    1 and 2 whatever is asked (``on_three`` hands it over), R as the row reads it and
    2D-P at the steps of its own (A26 (9))."""
    found = {}
    for asked in asks:
        beside = "2D-P" in (asked.first.split(".")[0], asked.second.split(".")[0])
        if beside and on_three is not None:
            found[asked.name] = on_three[asked.name]
        elif beside:
            found[asked.name] = compared(asked, THREE_SEEDS, steps, records, power)
        else:
            found[asked.name] = compared(asked, seeds, steps, records, power)
    return found


def compared(
    asked: Asked, seeds: tuple[int, ...], steps: int, records: Records, power: Power
) -> Compared:
    """One difference on those of the seeds asked for which both sides stand, with every
    test. A test is made only where every seed asked has a d_i that is a number."""
    entries = []
    for seed in seeds:
        first = records.side(asked.first, asked.score, seed, steps)
        second = records.side(asked.second, asked.score, seed, steps)
        if first is not None and second is not None:
            entries.append((first, second))
    d = [
        difference(exact(first.get(asked.score)), exact(second.get(asked.score)))
        for first, second in entries
    ]
    numbers = [one for one in d if one is not None]
    mean = mean_or_none(d)
    variance = None
    if mean is not None and len(d) >= 2:
        # protocol 5, first paragraph ("mean and standard deviation (n - 1) of the d_i")
        variance = sum(((one - mean) ** 2 for one in numbers), Fraction(0)) / (len(d) - 1)
    m, b = asked.margin, asked.bound
    counts = below = False
    stays = within = with_the_ends = by_the_sum = by_both = None if b is None else False
    # protocol 12.7 ("The tests of section 5 take three (or five) runs of an arm"); A26 (4):
    # no test on two or four d_i, nor on three of five seeds
    whole = mean is not None and variance is not None and len(d) == len(seeds)
    if whole and mean is not None and variance is not None:
        counts = counts_at(numbers, mean, variance, m)
        below = counts_below(numbers, mean, variance, m)
        if b is not None:
            stays = stays_at_or_below(numbers, mean, variance, b)
            within = within_of_nought(numbers, mean, variance, b)
            with_the_ends = within_of_nought(numbers, mean, variance, b, with_the_ends=True)
            by_the_sum = within_of_nought(numbers, mean, variance, b, size_of_the_sum=True)
            by_both = within_of_nought(numbers, mean, variance, b, True, True)
    no = {"stays": stays, "within": within}.get(asked.no or "", False)
    # protocol 5, the three words, "Not decided" ("anything else")
    not_decided = not (counts or below or no)
    caught = None
    if whole and variance is not None and not counts:
        # protocol 5, what a "no" is worth ("at the spread that was measured")
        caught = power.caught(math.sqrt(float(variance)), float(m), len(d))
    rule = None
    second = SHOWN_AS.get(asked.second, asked.second)
    if asked.second == "rule":
        second = records.rule_key(asked.score)
        rule = as_dict(records.rules.get(second))
    rows, disagree = None, None
    if asked.score in ("L.all", "U.all"):
        rows, disagree = rows_of(asked, mean, entries, rule)
    return Compared(
        asked=asked,
        first=asked.first,
        second=second,
        d=d,
        mean=mean,
        variance=variance,
        counts=counts,
        counts_below=below,
        stays=stays,
        within=within,
        within_with_the_ends=with_the_ends,
        within_by_the_size_of_the_sum=by_the_sum,
        within_by_both=by_both,
        not_decided=not_decided,
        caught=caught,
        rows=rows,
        rows_disagree=disagree,
    )


def as_given(found: Found) -> dict[str, dict[str, Any]]:
    """The differences of a row as they are written (FORMAT.md, 2.3)."""
    given = {}
    for name, one in found.items():
        asked = one.asked
        given[name] = {
            "first": one.first,
            "second": one.second,
            "score": asked.score,
            "margin": float(asked.margin),
            "bound": written(asked.bound),
            "n": len(one.d),
            "d": [written(x) for x in one.d],
            "mean": written(one.mean),
            "sd": None if one.variance is None else math.sqrt(float(one.variance)),
            "counts_at_plus_margin": one.counts,
            "counts_at_minus_margin": one.counts_below,
            "stays_at_or_below_bound": one.stays,
            "within_bound_of_0": one.within,
            "not_decided": one.not_decided,
            "caught_nine_in_ten": one.caught,
        }
        if one.rows is not None:
            given[name]["rows"] = one.rows
            given[name]["rows_disagree_in_sign"] = one.rows_disagree
    return given


def reading(runs: Path, power: Power | None = None) -> dict[str, Any]:
    """The reading of every row from the records of a runs directory. A row that cannot
    be read at all has no word and says why in one of the three sentences of A26 (12);
    it hides no other row. The text of an error is printed and not written into the row.
    A helper that ends the process in a call is no error of a row: the making ends with
    the exit code that the helper gave and without a reading (A26 (24 (c)))."""
    records = Records(runs)
    power = power or Power()
    found: dict[str, Any] = {}
    for row in ROWS:
        because = records.not_read_because(row)
        if because is None:
            try:
                found[row] = reading_of_a_row(row, records, power)
                continue
            # a record of a form that the harness does not write, or a helper that fails
            # in a call (A26 (22 (c))); the end of the process is no Exception and goes on
            except Exception as error:
                print(f"{row} is not read: {type(error).__name__}: {error}")
                because = NO_SUCH_FORM
        found[row] = {"word": None, "not_read_because": because}
    return found


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--runs", required=True, help="the runs directory of the queue")
    parser.add_argument("--out", required=True, help="the file that the reading goes to")
    args = parser.parse_args(arguments)
    found = reading(Path(args.runs))
    Path(args.out).write_text(json.dumps(found, indent=1, allow_nan=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
