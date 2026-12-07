"""The answers by construction: for every made-up case the word of every row, set by hand
from the sentences of the texts, with the arithmetic of the row the case is for.

    work.py        # writes <case>.json for every case, and WORKED.md

This is no reading by code. The words, the two readings and whether seeds are called
stand below as they were set by hand; the lines of code form the d_i, their mean and
their standard deviation (n - 1) from the planted numbers, as exact fractions.
"""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import make_records as made  # noqa: E402

ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
BASE_WORDS = {
    "S1": "pass",
    "S2": "pass",
    "S2x": "no pass and no fail",
    "S3": "pass",
    "S4": "pass",
    "S4-K": "wiring: pass; depth: pass",
    "S5": "pass",
}
ND = "not decided"
V, P = "2D-V", "2D-P"
GUARD = "trained out: not checked"
LATE = "not decided: not trained out"
# The three sentences of a row that cannot be read (COORDINATOR.md, A26, point 12).
NO_SCORES = "scores.json does not stand or holds no runs"
NO_CUT = "test_eyes_begun.json does not stand or its cut is no number from 0 to 6"
NO_FORM = "a record has a form that the harness does not write"
# What the base (all_pass) gives beside the words, set by hand.
BASE_EXTRA = {
    "S2x.counts_in": ["L"],
    "S2x.within_in": [],
    "S3.pass_earned_in": ["L"],
    "S3.shortcut": True,
    "S4.word_with_thresholds_from_eye_6006": "pass",
    "S4.depends_on_where_the_threshold_was_set": False,
    "S4.tubes_teach_more": False,
    "S5.passes_on": ["P.large", "K2"],
    "S4-K.sign_against_2D-P_differs": [],
    "S5.sign_against_2D-P_differs": [],
}


def answer(why: str, show: list[tuple], **said: Any) -> dict[str, Any]:
    return {"why": why, "show": show, **said}


# case -> what was set by hand. ``words``: the rows whose word is not the base's.
# ``show``: the comparisons whose arithmetic is written out: (name, first, second), a
# side being (arm, score) of the runs of 2,000 steps, (arm, score, table) or a rule key.
A: dict[str, dict[str, Any]] = {
    "all_pass": answer(
        "S1: the four differences from the best rules are 0.11 to 0.14 in every seed, all "
        "count at +0.05. S2: H less R is 0.02, 0.03, 0.02 in L and in U, stays at or below "
        "0.05, and H less the rule counts in both. S2x: R less X counts at +0.05 in L. S3: "
        "R less Z and X less Z count in L, and e of Z less e of X and of R counts at +0 on "
        "the L marks: pass, 'shortcut'. S4: R less N counts at +0.02 in L. S4-K: both "
        "halves count in both forms. S5: P.large and K2 count at +0.02 against 2D-V.",
        [
            ("R-rule.L.all", ("R", "L.all"), "rule7_L.all"),
            ("H-R.L.all", ("H", "L.all"), ("R", "L.all")),
            ("H-rule.L.all", ("H", "L.all"), "rule7_L.all"),
            ("R-X.L.all", ("R", "L.all"), ("X", "L.all")),
            ("R-Z.L.all", ("R", "L.all"), ("Z", "L.all")),
            ("X-Z.L.all", ("X", "L.all"), ("Z", "L.all")),
            ("R-Z.U.all", ("R", "U.all"), ("Z", "U.all")),
            ("Z-X.e.L", ("Z", "e.L"), ("X", "e.L")),
            ("Z-R.e.L", ("Z", "e.L"), ("R", "e.L")),
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-N.K2", ("R", "K2"), ("N", "K2")),
            (
                "R-N.K2.without_largest",
                ("R", "K2.without_largest"),
                ("N", "K2.without_largest"),
            ),
            ("R-2D-V.K2", ("R", "K2"), (V, "K2")),
            (
                "R-2D-V.K2.without_largest",
                ("R", "K2.without_largest"),
                (V, "K2.without_largest"),
            ),
            ("R-2D-V.P.large", ("R", "P.large"), (V, "P.large")),
            ("R-2D-V.P.lumen", ("R", "P.lumen"), (V, "P.lumen")),
        ],
    ),
    "S1_fail": answer(
        "S1: R less the rule in L.all is -0.025, -0.015, -0.005: every d_i at or below 0.02, "
        "mean + 2 sd = -0.015 + 0.02 = 0.005 <= 0.02: stays. H less the rule is 0.055, 0.075, "
        "0.065: all above 0, mean 0.065 > 0.05, 2 sd = 0.02 < 0.065: counts. Fail, in L. S2: "
        "H less R in L is 0.08, 0.09, 0.07: counts at +0.05, and H is a ceiling in L: fail.",
        [
            ("R-rule.L.all", ("R", "L.all"), "rule7_L.all"),
            ("H-rule.L.all", ("H", "L.all"), "rule7_L.all"),
            ("H-R.L.all", ("H", "L.all"), ("R", "L.all")),
        ],
        words={"S1": "fail", "S2": "fail"},
        extra={"S1.fails_in": ["L"]},
    ),
    "S1_not_decided": answer(
        "S1: R less the rule in L.all is 0.02, 0.03, 0.04: mean 0.03 is not above 0.05, and "
        "0.03 and 0.04 are above 0.02: neither counts nor stays. Not decided. Its spread "
        "0.01 is not above 0.025: no seeds. S2: H less the rule in L is 0.04, 0.06, 0.06, "
        "mean 0.0533 > 0.05 and > 2 sd = 0.0231: H is still a ceiling, S2 passes.",
        [
            ("R-rule.L.all", ("R", "L.all"), "rule7_L.all"),
            ("H-rule.L.all", ("H", "L.all"), "rule7_L.all"),
        ],
        words={"S1": ND},
    ),
    "S1_nothing_to_learn": answer(
        "S1: R less the rule in L.all stays (as in S1_fail), and H less the rule is -0.005, "
        "0.015, 0.015: a d_i below 0, it does not count. No fail: not decided, with 'the "
        "held family leaves nothing to learn' in L. No comparison of S1 is itself not "
        "decided: no seeds. S2: H less R stays in both scores, H is no ceiling in L: no "
        "pass; nothing counts: not decided, 'not read: H is no ceiling' for L.",
        [
            ("R-rule.L.all", ("R", "L.all"), "rule7_L.all"),
            ("H-rule.L.all", ("H", "L.all"), "rule7_L.all"),
        ],
        words={"S1": ND, "S2": ND},
        extra={
            "S1.nothing_to_learn_in": ["L"],
            "S2.word_of_the_score.L": "not read: H is no ceiling",
        },
    ),
    "S1_capillary_row_decides": answer(
        "S1: the three other differences count; R less the rule in L.capillary is 0.01, "
        "0.02, 0.03: mean 0.02 is not above 0.05. No pass. No row 'all' stays: no fail. Not "
        "decided, by the capillary row alone. Spread 0.01, not above 0.025: no seeds.",
        [("R-rule.L.capillary", ("R", "L.capillary"), "rule6_L.capillary")],
        words={"S1": ND},
    ),
    "S2_fail": answer(
        "S2: H less R in L is 0.08, 0.09, 0.07: all above 0, mean 0.08 > 0.05, 2 sd = 0.02 "
        "< 0.08: counts; H less the rule is 0.20, 0.22, 0.21: a ceiling. Fail. S1 reads H "
        "only in a fail and passes.",
        [("H-R.L.all", ("H", "L.all"), ("R", "L.all"))],
        words={"S2": "fail"},
    ),
    "S2_not_decided": answer(
        "S2: H less R in L is 0.04, 0.06, 0.04: mean 0.0467 is not above 0.05, and 0.06 is "
        "above 0.05: neither. Not decided. Spread 0.0115, not above 0.025: no seeds.",
        [("H-R.L.all", ("H", "L.all"), ("R", "L.all"))],
        words={"S2": ND},
    ),
    "S2_H_no_ceiling": answer(
        "S2: in U, H less R is -0.07, -0.07, -0.075: stays at or below 0.05. H less the rule "
        "is 0.04, 0.05, 0.055: mean 0.0483 is not above 0.05: H is no ceiling in U. No pass, "
        "no fail: not decided, 'not read: H is no ceiling' for U. S1 passes: R is as in the "
        "base.",
        [
            ("H-R.U.all", ("H", "U.all"), ("R", "U.all")),
            ("H-rule.U.all", ("H", "U.all"), "rule7_U.all"),
        ],
        words={"S2": ND},
        extra={"S2.word_of_the_score.U": "not read: H is no ceiling"},
    ),
    "S2_fail_without_ceiling": answer(
        "S2: H less R in L is 0.08, 0.09, 0.07 and counts at +0.05. H less the rule in L is "
        "0.02, 0.04, 0.03: mean 0.03, no ceiling. The table's cell 'fail' says 'either "
        "counts': fail. Its cell 'not decided' says that such a score is 'not read': then L "
        "cannot fail the row, U stays with a ceiling, and the row is not decided. Fail "
        "against not decided: the word is not decided, and the other word is given. S1: R "
        "less the rule in L is -0.06, -0.05, -0.04, stays, and H does not count: not "
        "decided, nothing to learn in L.",
        [
            ("H-R.L.all", ("H", "L.all"), ("R", "L.all")),
            ("H-rule.L.all", ("H", "L.all"), "rule7_L.all"),
            ("R-rule.L.all", ("R", "L.all"), "rule7_L.all"),
        ],
        words={"S1": ND, "S2": ND},
        two_readings={"S2": [{"place": "S2_fail_without_ceiling", "word": "fail"}]},
        extra={"S1.nothing_to_learn_in": ["L"]},
    ),
    "S2x_bought_nothing": answer(
        "S2x: R less X is 0.005, 0.01, 0.005 in L and 0.005, 0.005, 0.01 in U: every d_i "
        "strictly inside 0.02, |mean| + 2 sd = 0.00667 + 0.00577 = 0.0124 <= 0.02: both "
        "within. 'Drawing the physics at random bought nothing.' S3 still passes in L: X "
        "less Z is 0.165, 0.15, 0.175.",
        [
            ("R-X.L.all", ("R", "L.all"), ("X", "L.all")),
            ("R-X.U.all", ("R", "U.all"), ("X", "U.all")),
            ("X-Z.L.all", ("X", "L.all"), ("Z", "L.all")),
        ],
        extra={"S2x.counts_in": [], "S2x.within_in": ["L", "U"]},
    ),
    "S2x_neither": answer(
        "S2x: R less X in L is 0.03, 0.03, 0.04: mean 0.0333, not above 0.05; not within "
        "0.02. In U it is 0.01, 0.01, 0.02 as in the base: |mean| + 2 sd = 0.0249 > 0.02, "
        "not within. Neither sentence. S3 still passes (X less Z in L: 0.14, 0.13, 0.14).",
        [
            ("R-X.L.all", ("R", "L.all"), ("X", "L.all")),
            ("R-X.U.all", ("R", "U.all"), ("X", "U.all")),
        ],
        extra={"S2x.counts_in": [], "S2x.within_in": []},
    ),
    "S3_fail": answer(
        "S3: R less Z is 0.01, 0.005, 0.01 in L and in U: every d_i at or below 0.02, mean + "
        "2 sd = 0.00833 + 0.00577 = 0.0141 <= 0.02: both stay. Fail. X is not read.",
        [
            ("R-Z.L.all", ("R", "L.all"), ("Z", "L.all")),
            ("R-Z.U.all", ("R", "U.all"), ("Z", "U.all")),
        ],
        words={"S3": "fail"},
    ),
    "S3_not_decided": answer(
        "S3: in L, R less Z counts (0.17, 0.16, 0.18) and X less Z is 0.02, 0.01, 0.01: "
        "mean 0.0133, it does not count. In U nothing counts. No pass; R less Z does not "
        "stay: no fail. Not decided, and 'the loss of Z cannot be told from that of any one "
        "fixed physics'. X less Z in L does not stay either (mean + 2 sd = 0.0249 > 0.02); "
        "its spread 0.0058 is not above 0.025: no seeds. S2x: R less X in L is 0.15, 0.15, "
        "0.17, counts.",
        [
            ("R-Z.L.all", ("R", "L.all"), ("Z", "L.all")),
            ("X-Z.L.all", ("X", "L.all"), ("Z", "L.all")),
        ],
        words={"S3": ND},
    ),
    "S3_pass_no_shortcut": answer(
        "S3: the pass is earned in L as in the base. e of Z less e of X on the L marks is "
        "0.20, -0.01, 0.21: a d_i below 0, it does not count at +0. Pass, without the word "
        "'shortcut'.",
        [("Z-X.e.L", ("Z", "e.L"), ("X", "e.L")), ("Z-R.e.L", ("Z", "e.L"), ("R", "e.L"))],
        extra={"S3.shortcut": False},
    ),
    "S3_pass_in_U_shortcut": answer(
        "S3: in U, R less Z is 0.11, 0.10, 0.12 and X less Z 0.10, 0.09, 0.10: both count; "
        "in L as in the base. The pass is earned in L and in U, so the word needs e on the "
        "L marks and on the U marks: Z less X on U is 0.11, 0.13, 0.12, Z less R 0.17, "
        "0.19, 0.18: all four count at +0. Pass, 'shortcut', and the sentence that for U "
        "the second part lies outside the mask.",
        [
            ("R-Z.U.all", ("R", "U.all"), ("Z", "U.all")),
            ("X-Z.U.all", ("X", "U.all"), ("Z", "U.all")),
            ("Z-X.e.U", ("Z", "e.U"), ("X", "e.U")),
            ("Z-R.e.U", ("Z", "e.U"), ("R", "e.U")),
        ],
        extra={"S3.pass_earned_in": ["L", "U"], "S3.shortcut": True},
    ),
    "S3_pass_in_U_e_U_fails": answer(
        "S3: the pass is earned in L and in U. e of Z less e of R on the U marks is 0.17, "
        "-0.01, 0.18: it does not count. On the L marks both count. The pass was earned in "
        "U too, so the word needs the U marks: pass, no 'shortcut'.",
        [("Z-R.e.U", ("Z", "e.U"), ("R", "e.U")), ("Z-R.e.L", ("Z", "e.L"), ("R", "e.L"))],
        extra={"S3.pass_earned_in": ["L", "U"], "S3.shortcut": False},
    ),
    "cut_1_own_family": answer(
        "Cut 1 takes the own-family volumes: no word changes; the comparisons "
        "R.own_family-2D-P.* have no seeds.",
        [],
    ),
    "cut_2_2D-P": answer(
        "Cut 2 takes 2D-P: no word of stage S changes (addendum 1, A.15); every comparison "
        "with 2D-P has no seeds.",
        [],
    ),
    "cut_3_X": answer(
        "Cut 3 takes X. S3 cannot pass; R less Z counts at +0.05 in L (0.17, 0.16, 0.18): "
        "'not decided: X was cut' (addendum 1, A.9). S2x has no X: no sentence but 'X was "
        "cut'.",
        [("R-Z.L.all", ("R", "L.all"), ("Z", "L.all"))],
        words={"S3": "not decided: X was cut"},
        extra={"S2x.counts_in": [], "S2x.within_in": []},
    ),
    "cut_3_X_fail_stands": answer(
        "Cut 3, and R less Z stays at or below 0.02 in L and in U (0.01, 0.005, 0.01): a "
        "fail stands without X (addendum 1, A.9).",
        [("R-Z.L.all", ("R", "L.all"), ("Z", "L.all"))],
        words={"S3": "fail"},
        extra={"S2x.counts_in": [], "S2x.within_in": []},
    ),
    "cut_4_R0": answer(
        "Cut 4 takes R0 as well, which enters no reading: the words are those of cut 3.",
        [],
        words={"S3": "not decided: X was cut"},
        extra={"S2x.counts_in": [], "S2x.within_in": []},
    ),
    "cut_5_Z_seeds": answer(
        "Cut 5: Z has seed 0 alone. One d_i has no standard deviation: no test holds, R "
        "less Z does not count, so the word is 'not decided' (protocol, section 6: 'S3 is "
        "then not decided'), not 'X was cut'. No seeds are called: Z has no three seeds.",
        [],
        words={"S3": ND},
        extra={"S2x.counts_in": [], "S2x.within_in": []},
    ),
    "cut_6_N_seeds": answer(
        "Cut 6: N has seed 0 alone. S4 is not decided (section 6: 'S4 likewise'); the "
        "wiring half of S4-K reads N and is not decided; the depth half reads R and 2D-V "
        "and passes. S3 as in cut 5.",
        [],
        words={"S3": ND, "S4": ND, "S4-K": "wiring: not decided; depth: pass"},
        extra={
            "S2x.counts_in": [],
            "S2x.within_in": [],
            "S4.word_with_thresholds_from_eye_6006": ND,
        },
    ),
    "S4_fail": answer(
        "S4: R less N is 0.005, 0.01, 0.005 in L and 0.005, 0.005, 0.01 in U: strictly "
        "inside 0.02, |mean| + 2 sd = 0.0124 <= 0.02: both within. Fail. With the "
        "thresholds of eye 6006 both are within too (0.01, 0.005, 0.01): the same word.",
        [
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-N.U.all", ("R", "U.all"), ("N", "U.all")),
        ],
        words={"S4": "fail"},
        extra={"S4.word_with_thresholds_from_eye_6006": "fail"},
    ),
    "S4_calls_seeds": answer(
        "S4: R less N in L is 0.02, 0.01, 0.04: mean 0.0233 > 0.02 and all above 0, but 2 sd "
        "= 0.0306 is above the mean: it does not count; 0.04 is not within 0.02. In U "
        "(0.015, 0.015, 0.01) it is within and does not count. Not decided. The spread of "
        "L, 0.0153, is above half the margin, 0.01: seeds 3 and 4 are called for R and N.",
        [
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-N.U.all", ("R", "U.all"), ("N", "U.all")),
        ],
        words={"S4": ND},
        called={"S4": ["R", "N"]},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S4_five_seeds_pass": answer(
        "S4 on three seeds: not decided, seeds called (as S4_calls_seeds). On five seeds R "
        "less N in L is 0.02, 0.01, 0.04, 0.04, 0.04: all above 0, mean 0.03 > 0.02, sd "
        "0.01414, 2 sd = 0.0283 < 0.03: counts. Pass, decided on five seeds.",
        [("R-N.L.all on five seeds", ("R", "L.all", "five"), ("N", "L.all", "five"))],
        words={"S4": "pass"},
        three={"S4": ND},
        five={"S4": "pass"},
        called={"S4": ["R", "N"]},
        extra={"S4.word_with_thresholds_from_eye_6006": "pass"},
    ),
    "S4_five_seeds_not_decided": answer(
        "S4 on five seeds: R less N in L is 0.02, 0.01, 0.04, 0.05, 0.005: mean 0.025, sd "
        "0.01936, 2 sd = 0.0387 above the mean: it does not count, and 0.04 and 0.05 are "
        "not within. U is within. Still not decided: that is the result.",
        [("R-N.L.all on five seeds", ("R", "L.all", "five"), ("N", "L.all", "five"))],
        words={"S4": ND},
        three={"S4": ND},
        five={"S4": ND},
        called={"S4": ["R", "N"]},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "five_seeds_beside": answer(
        "Every row was decided on three seeds and stands (addendum 1, A.15, point 3). S4, "
        "S4-K and S5 have five seeds of all their arms: the five-seed numbers are given "
        "beside. On five seeds the depth half of S4-K would not count (R less 2D-V in K2: "
        "0.05, 0.05, 0.04, -0.12, -0.12) and S5 would not pass (P.large: 0.05, 0.06, 0.04, "
        "-0.07, -0.07; it does not stay either): 'wiring: pass; depth: not decided' and "
        "'not decided' on five seeds, and no word changes.",
        [
            ("R-2D-V.K2 on five seeds", ("R", "K2", "five"), (V, "K2", "five")),
            (
                "R-2D-V.P.large on five seeds",
                ("R", "P.large", "five"),
                (V, "P.large", "five"),
            ),
            ("R-N.L.all on five seeds", ("R", "L.all", "five"), ("N", "L.all", "five")),
        ],
        five={"S4": "pass", "S4-K": "wiring: pass; depth: not decided", "S5": ND},
    ),
    "S4_not_decided_no_call": answer(
        "S4: R less N in L is 0.012, 0.024, 0.018: mean 0.018 is not above 0.02; 0.024 is "
        "not within. U is within. Not decided. The spread 0.006 is not above 0.01: no "
        "seeds.",
        [("R-N.L.all", ("R", "L.all"), ("N", "L.all"))],
        words={"S4": ND},
    ),
    "S4_tubes_teach_more": answer(
        "S4: R less N in L is -0.04, -0.04, -0.025: all below 0, mean -0.035 < -0.02, 2 sd "
        "= 0.0173 < 0.035: it counts at -0.02. Not decided, and 'tubes teach more'. A "
        "comparison that counts with the sign turned is itself decided: no seeds.",
        [("R-N.L.all", ("R", "L.all"), ("N", "L.all"))],
        words={"S4": ND},
        extra={"S4.tubes_teach_more": True, "S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S4_depends_on_threshold": answer(
        "S4 passes with N's own thresholds (the base). With the thresholds of eye 6006, R "
        "less N is 0.005, 0.01, 0.005 in L and 0.005, 0.005, 0.01 in U: both within, a "
        "fail. The reading holds with the first and not with the second: the word stays "
        "pass, and the report says that it depends on where the threshold was set.",
        [("R-N.L.all.eye6006", ("R", "L.all"), ("N", "L.all", "scores_eye6006"))],
        extra={
            "S4.word_with_thresholds_from_eye_6006": "fail",
            "S4.depends_on_where_the_threshold_was_set": True,
        },
    ),
    "S4_within_ends": answer(
        "S4: R less N in L is 0.02 three times: the mean is not above 0.02, it does not "
        "count. 'Every d_i lies between -b and +b': with the ends it is within (sd 0, size "
        "0.02 <= 0.02) and S4 fails, U being within; without the ends it is not, and S4 is "
        "not decided. Fail against not decided: not decided, and the other word is given.",
        [("R-N.L.all", ("R", "L.all"), ("N", "L.all"))],
        words={"S4": ND},
        two_readings={"S4": [{"place": "within_ends", "word": "fail"}]},
    ),
    "S4_within_size": answer(
        "S4: R less N in L is -0.018, -0.004, -0.011: mean -0.011, sd 0.007. |mean| + 2 sd "
        "= 0.025 > 0.02: not within. |mean + 2 sd| = 0.003 <= 0.02: within by the other "
        "reading, and then S4 fails, U being within. It does not count at -0.02 (mean "
        "-0.011). Not decided, and the other word is given. Spread 0.007: no seeds.",
        [("R-N.L.all", ("R", "L.all"), ("N", "L.all"))],
        words={"S4": ND},
        two_readings={"S4": [{"place": "within_size", "word": "fail"}]},
    ),
    "S4K_wiring_fail": answer(
        "S4-K, wiring: R less N is 0.01, 0.005, 0.01 in K2 and in K2 without the largest "
        "vessel: mean + 2 sd = 0.0141 <= 0.02 in both forms: fail. Depth as in the base.",
        [
            ("R-N.K2", ("R", "K2"), ("N", "K2")),
            (
                "R-N.K2.without_largest",
                ("R", "K2.without_largest"),
                ("N", "K2.without_largest"),
            ),
        ],
        words={"S4-K": "wiring: fail; depth: pass"},
    ),
    "S4K_largest_vessel_decides": answer(
        "S4-K, wiring: K2 counts (0.11, 0.11, 0.10). Without the largest vessel R less N is "
        "0.005, 0.02, -0.015: it does not count, and it does not stay (mean + 2 sd = 0.0385). "
        "A difference in K counts only in both forms: not decided. Spread 0.0176, not above "
        "0.025: no seeds.",
        [
            (
                "R-N.K2.without_largest",
                ("R", "K2.without_largest"),
                ("N", "K2.without_largest"),
            )
        ],
        words={"S4-K": "wiring: not decided; depth: pass"},
    ),
    "S4K_depth_fail": answer(
        "S4-K, depth: R less 2D-V is -0.04, -0.05, -0.03 in K2 and -0.05, -0.04, -0.06 "
        "without the largest vessel: both count at -0.02: depth hurts, fail. S5: K2 does "
        "not count; P.large counts: pass, on P.large alone. Against 2D-P, R less the "
        "reference stays above 0 in K2 (0.03, 0.02, 0.02; 0.02, 0.03, 0.01): the signs "
        "differ in both forms, and both rows say '2D-P was tested in the physics it was "
        "taught in'.",
        [
            ("R-2D-V.K2", ("R", "K2"), (V, "K2")),
            (
                "R-2D-V.K2.without_largest",
                ("R", "K2.without_largest"),
                (V, "K2.without_largest"),
            ),
        ],
        words={"S4-K": "wiring: pass; depth: fail"},
        extra={
            "S5.passes_on": ["P.large"],
            "S4-K.sign_against_2D-P_differs": ["K2", "K2.without_largest"],
            "S5.sign_against_2D-P_differs": ["K2", "K2.without_largest"],
        },
    ),
    "S4K_depth_forms_disagree": answer(
        "S4-K, depth: R less 2D-V in K2 is 0.01, 0.01, 0.015: mean 0.0117, not above 0.02; "
        "without the largest vessel it counts (0.04, 0.05, 0.03). The two forms disagree: "
        "not decided. Spread 0.0029: no seeds. S5 passes on P.large alone.",
        [("R-2D-V.K2", ("R", "K2"), (V, "K2"))],
        words={"S4-K": "wiring: pass; depth: not decided"},
        extra={"S5.passes_on": ["P.large"]},
    ),
    "S5_fail": answer(
        "S5: against 2D-V every difference is 0.005 to 0.01 (P.lumen, P.large, P.capillary, "
        "K2 in both forms): mean + 2 sd = 0.0141 <= 0.02 in each: all four stay. Fail. S4-K "
        "depth: K2 counts in neither direction: not decided.",
        [
            ("R-2D-V.P.large", ("R", "P.large"), (V, "P.large")),
            ("R-2D-V.K2", ("R", "K2"), (V, "K2")),
            (
                "R-2D-V.K2.without_largest",
                ("R", "K2.without_largest"),
                (V, "K2.without_largest"),
            ),
        ],
        words={"S5": "fail", "S4-K": "wiring: pass; depth: not decided"},
        extra={"S5.passes_on": []},
    ),
    "S5_not_decided": answer(
        "S5: P.large is 0.02, 0.02, 0.01: mean 0.0167, not above 0.02; mean + 2 sd = 0.0282 "
        "> 0.02: neither. K2 does not count in its first form. No label counts and one "
        "does not stay: not decided. Spread 0.0058, not above 0.01: no seeds.",
        [("R-2D-V.P.large", ("R", "P.large"), (V, "P.large"))],
        words={"S5": ND, "S4-K": "wiring: pass; depth: not decided"},
        extra={"S5.passes_on": []},
    ),
    "S5_passes_against_2D-V_only": answer(
        "S5: P.large counts against 2D-V (0.05, 0.06, 0.04). Against 2D-P it is -0.02, "
        "-0.02, -0.015. 2D-V decides (addendum 1, A.10): pass, and the sentence '2D-P was "
        "tested in the physics it was taught in', because the signs differ.",
        [("R-2D-P.P.large", ("R", "P.large"), (P, "P.large"))],
        extra={"S5.sign_against_2D-P_differs": ["P.large"]},
    ),
    "S5_counts_against_2D-P_only": answer(
        "S5: against 2D-V all four stay (as S5_fail). Against 2D-P, P.large is 0.10, 0.11, "
        "0.09 and counts; no rule reads 2D-P. Fail.",
        [("R-2D-P.P.large", ("R", "P.large"), (P, "P.large"))],
        words={"S5": "fail", "S4-K": "wiring: pass; depth: not decided"},
        extra={"S5.passes_on": []},
    ),
    "S5_fail_K2_first_form": answer(
        "S5: the three labels and K2 in its first form stay. K2 without the largest vessel "
        "is 0.02, 0.025, 0.01: 0.025 is above 0.02, it does not stay, and its mean 0.0183 "
        "does not count. If the fail reads K2 in its first form: fail. If in both forms: "
        "not decided. Not decided, and the other word is given.",
        [
            (
                "R-2D-V.K2.without_largest",
                ("R", "K2.without_largest"),
                (V, "K2.without_largest"),
            )
        ],
        words={"S5": ND, "S4-K": "wiring: pass; depth: not decided"},
        two_readings={"S5": [{"place": "S5_fail_K2_first_form", "word": "fail"}]},
        extra={"S5.passes_on": []},
    ),
    "not_trained_out_then_out": answer(
        "Z is not trained out at 2,000 steps: S3 is read from the runs of 4,000 steps of R, "
        "Z and X, which are trained out. There R less Z is 0.01, 0.005, 0.01 in L and in "
        "U: both stay: fail. The numbers of 2,000 steps (a pass) stand beside. The other "
        "rows have arms that are trained out and are read at 2,000 steps.",
        [
            (
                "R-Z.L.all at 4,000 steps",
                ("R", "L.all", "scores_4000"),
                ("Z", "L.all", "scores_4000"),
            )
        ],
        words={"S3": "fail"},
    ),
    "not_trained_out_at_4000": answer(
        "Z is not trained out at 4,000 steps either. At 4,000 steps R less Z (0.16, 0.15, "
        "0.17) and X less Z (0.10, 0.09, 0.11) count in L: the numbers would pass. The "
        "word is 'not decided: not trained out' (protocol, 4.2).",
        [
            (
                "R-Z.L.all at 4,000 steps",
                ("R", "L.all", "scores_4000"),
                ("Z", "L.all", "scores_4000"),
            )
        ],
        words={"S3": "not decided: not trained out"},
    ),
    "trained_out_not_checked": answer(
        "Z has no word: S3 says 'trained out: not checked' and is given no word (protocol, "
        "section 6).",
        [],
        words={"S3": "trained out: not checked"},
    ),
    "edge_d_exactly_0": answer(
        "S1: R less the rule in U.capillary is 0, 0.01, 0.02. The first d_i is not above "
        "0, and the mean 0.01 is not above 0.05: it does not count. Not decided. (With three "
        "seeds a d_i of 0 never decides alone: the mean is then never above twice the "
        "standard deviation.) It does not stay (mean + 2 sd = 0.03); spread 0.01: no seeds.",
        [("R-rule.U.capillary", ("R", "U.capillary"), "rule3_U.capillary")],
        words={"S1": ND},
    ),
    "edge_mean_at_margin": answer(
        "S4: R less N in L is 0.015, 0.02, 0.025: all above 0, 2 sd = 0.01, and the mean is "
        "exactly 0.02, which is not above 0.02: it does not count. 0.025 is not within. U "
        "is within. Not decided. (In binary floating point the three differences sum to a "
        "mean a hair above 0.02; the decimal numbers of the record decide.) No seeds.",
        [("R-N.L.all", ("R", "L.all"), ("N", "L.all"))],
        words={"S4": ND},
    ),
    "edge_mean_twice_sd": answer(
        "S4: R less N in L is 0.02, 0.04, 0.06: mean 0.04, sd 0.02, and the mean is exactly "
        "twice the standard deviation, not above it: it does not count. Not within. Not "
        "decided. The spread 0.02 is above 0.01: seeds 3 and 4 are called for R and N.",
        [("R-N.L.all", ("R", "L.all"), ("N", "L.all"))],
        words={"S4": ND},
        called={"S4": ["R", "N"]},
    ),
    "edge_d_at_b": answer(
        "S3: R less Z is 0.02 in every seed, in L and in U. 'At or below b' holds at b: "
        "every d_i is at 0.02 and mean + 2 sd = 0.02 <= 0.02: both stay. Fail. (Three "
        "seeds with one d_i at b and the others below cannot stay: mean + 2 sd is then "
        "above b.)",
        [
            ("R-Z.L.all", ("R", "L.all"), ("Z", "L.all")),
            ("R-Z.U.all", ("R", "U.all"), ("Z", "U.all")),
        ],
        words={"S3": "fail"},
    ),
    "edge_three_equal_d": answer(
        "S2: H less R in L is 0.03 three times: sd 0, mean + 2 sd = 0.03 <= 0.05: stays; "
        "pass as in the base. S4: R less N in L is 0.05 three times: all above 0, mean 0.05 "
        "> 0.02 and above twice a standard deviation of 0: counts; pass.",
        [
            ("H-R.L.all", ("H", "L.all"), ("R", "L.all")),
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
        ],
    ),
    "edge_no_number_one_seed": answer(
        "S3: L.all of seed 1 of Z is no number. R less Z and X less Z in L have no d_i for "
        "that seed: no test on them holds (the harder of two readings). No pass in L; in U "
        "nothing counts; no fail, because L does not stay. Not decided. No spread: no "
        "seeds.",
        [],
        words={"S3": ND},
    ),
    "edge_rows_disagree_in_sign": answer(
        "S4: R less N counts in the row 'all' of L (0.05, 0.05, 0.04); in the capillary "
        "row it is -0.02 in every seed. The word is the row 'all''s: pass. The comparison "
        "says that the rows disagree in sign, and the sentence is attached.",
        [("R-N.L.capillary", ("R", "L.capillary"), ("N", "L.capillary"))],
        extra={"S4.rows_disagree_in_sign": True},
    ),
    # Added by the comparison of the two makings, round 1.
    "guard_not_checked_N": answer(
        "N has no twin. S4 and S4-K read N: each says 'trained out: not checked' and is "
        "given no word (protocol, section 6; section 5, guard 1: no word from arms that "
        "were not trained out). That holds for every key that holds a word of the reading: "
        "the word with the thresholds of eye 6006, and the two halves of S4-K, the depth "
        "half too, because the guard holds for the row. The differences are given all the "
        "same. No seeds.",
        [],
        words={"S4": "trained out: not checked", "S4-K": "trained out: not checked"},
        extra={
            "S4.word_with_thresholds_from_eye_6006": "trained out: not checked",
            "S4-K.wiring": "trained out: not checked",
            "S4-K.depth": "trained out: not checked",
        },
    ),
    "S3_e_not_decided_no_seeds": answer(
        "S3 as in S3_not_decided: R less Z counts in L, X less Z (0.02, 0.01, 0.01) does "
        "not; not decided, and no difference in L or U has a spread above 0.025. e of Z "
        "less e of X on the L marks is 0.20, -0.01, 0.21: it does not count at +0, and its "
        "spread is above half of its margin 0. The rate e calls no seeds (addendum 2, "
        "section 4, point 4): none are called.",
        [
            ("X-Z.L.all", ("X", "L.all"), ("Z", "L.all")),
            ("Z-X.e.L", ("Z", "e.L"), ("X", "e.L")),
        ],
        words={"S3": ND},
    ),
    "S3_counts_in_different_scores": answer(
        "S3: in L, R less Z counts (0.17, 0.16, 0.18) and X less Z does not (0.02, 0.01, "
        "0.01). In U, X less Z counts (0.06, 0.06, 0.07) and R less Z does not (0.025, "
        "0.025, 0.04: mean 0.03). The pass needs both in one score (addendum 1, A.9): no "
        "pass. R less Z does not stay: no fail. Not decided, with 'the loss of Z cannot be "
        "told' for L. Spreads 0.0087 and 0.0058, not above 0.025: no seeds.",
        [
            ("X-Z.U.all", ("X", "U.all"), ("Z", "U.all")),
            ("R-Z.U.all", ("R", "U.all"), ("Z", "U.all")),
            ("X-Z.L.all", ("X", "L.all"), ("Z", "L.all")),
        ],
        words={"S3": ND},
    ),
    "S3_stays_in_one_score": answer(
        "S3: in U, R less Z is 0.01, 0.005, 0.01 and stays at or below 0.02. In L it is "
        "0.03 in every seed: not above 0.05, and above 0.02: neither. The fail needs L and "
        "U (addendum 1, A.9): no fail. Nothing counts: no pass. Not decided. The spread of "
        "L is 0: no seeds.",
        [
            ("R-Z.L.all", ("R", "L.all"), ("Z", "L.all")),
            ("R-Z.U.all", ("R", "U.all"), ("Z", "U.all")),
        ],
        words={"S3": ND},
    ),
    "S4K_depth_hurts_in_one_form": answer(
        "S4-K, depth: R less 2D-V in K2 is -0.05, -0.07, -0.10: every d_i below 0, mean "
        "-0.0733 below -0.02, 2 sd = 0.0503 below 0.0733: it counts at -0.02. Without the "
        "largest vessel it counts at +0.02 (0.04, 0.05, 0.03). 'Depth hurts' needs both "
        "forms (addendum 1, A.10): not decided. Each of the two differences is decided by "
        "itself, so none calls seeds, though the spread 0.0252 is above 0.01. S5 passes on "
        "P.large alone. The sign against 2D-P differs in K2.",
        [
            ("R-2D-V.K2", ("R", "K2"), (V, "K2")),
            (
                "R-2D-V.K2.without_largest",
                ("R", "K2.without_largest"),
                (V, "K2.without_largest"),
            ),
        ],
        words={"S4-K": "wiring: pass; depth: not decided"},
        extra={
            "S5.passes_on": ["P.large"],
            "S4-K.sign_against_2D-P_differs": ["K2"],
            "S5.sign_against_2D-P_differs": ["K2"],
        },
    ),
    "S5_K2_first_form_counts_alone": answer(
        "S5: the three labels stay (P.large 0.005, 0.01, 0.01). K2 counts in its first form "
        "(0.05, 0.05, 0.04) and stays without the largest vessel (0.01, 0.005, 0.01): K2 "
        "does not count in both forms, so it is none of 'at least one of the four' "
        "(addendum 1, A.10; guard 2). No pass. K2 does not stay in its first form: no fail, "
        "by either reading of the fail. Not decided. Every difference of S5 is decided by "
        "itself: no seeds. S4-K depth: not decided, spread 0.0029: no seeds.",
        [
            ("R-2D-V.K2", ("R", "K2"), (V, "K2")),
            (
                "R-2D-V.K2.without_largest",
                ("R", "K2.without_largest"),
                (V, "K2.without_largest"),
            ),
        ],
        words={"S5": ND, "S4-K": "wiring: pass; depth: not decided"},
        extra={"S5.passes_on": []},
    ),
    "S4K_depth_calls_seeds": answer(
        "S4-K, depth: R less 2D-V in K2 is 0.01, 0.05, 0.02: mean 0.0267 above 0.02, but 2 "
        "sd = 0.0416 is above the mean: it counts in neither direction. Not decided, and "
        "its spread 0.0208 is above half the margin, 0.01: seeds 3 and 4 are called, for "
        "the three arms of the row (addendum 2, section 4, point 4). The wiring half "
        "passes and stands. S5 passes on P.large alone: it was decided and calls none.",
        [("R-2D-V.K2", ("R", "K2"), (V, "K2"))],
        words={"S4-K": "wiring: pass; depth: not decided"},
        called={"S4-K": ["R", "N", "2D-V"]},
        extra={"S5.passes_on": ["P.large"]},
    ),
    "S3_five_seeds_e_on_five": answer(
        "S3 on three seeds: R less Z in L is 0.17, 0.05, 0.18: mean 0.1333, 2 sd = 0.1447 "
        "above the mean: it does not count, and it does not stay. Not decided; spread "
        "0.0723 above 0.025: seeds 3 and 4 are called for R, Z and X. On five seeds R less "
        "Z in L is 0.17, 0.05, 0.18, 0.18, 0.18 (mean 0.152, 2 sd = 0.1144) and X less Z "
        "is 0.10, 0.04, 0.12, 0.11, 0.11 (mean 0.096, 2 sd = 0.0642): both count in L: "
        "pass, decided on five seeds. The tests on e read five d_i too (addendum 2, "
        "section 4, point 4): e of Z less e of X on the L marks is 0.20, 0.19, 0.21, "
        "-0.02, 0.20: a d_i below 0, it does not count: no 'shortcut', though the three "
        "seeds alone would give it. S2x has five seeds of R and X beside it and no word; "
        "on three seeds R less X in L is 0.07, 0.01, 0.06, mean 0.0467: it does not count.",
        [
            ("R-Z.L.all", ("R", "L.all"), ("Z", "L.all")),
            ("R-Z.L.all on five seeds", ("R", "L.all", "five"), ("Z", "L.all", "five")),
            ("X-Z.L.all on five seeds", ("X", "L.all", "five"), ("Z", "L.all", "five")),
            ("Z-X.e.L on five seeds", ("Z", "e.L", "five"), ("X", "e.L", "five")),
            ("Z-R.e.L on five seeds", ("Z", "e.L", "five"), ("R", "e.L", "five")),
        ],
        words={"S3": "pass"},
        three={"S3": ND},
        five={"S3": "pass", "S2x": "no pass and no fail"},
        called={"S3": ["R", "Z", "X"]},
        extra={"S3.pass_earned_in": ["L"], "S3.shortcut": False, "S2x.counts_in": []},
    ),
    "S1_calls_seeds": answer(
        "S1: R less the rule in L.capillary is 0.02, 0.10, 0.13: mean 0.0833, 2 sd = "
        "0.1137 above the mean: it does not count; 0.10 is above 0.02: it does not stay. "
        "The other three count. Not decided, and the spread 0.0569 is above 0.025: seeds 3 "
        "and 4 are called for R and H.",
        [("R-rule.L.capillary", ("R", "L.capillary"), "rule6_L.capillary")],
        words={"S1": ND},
        called={"S1": ["R", "H"]},
    ),
    "S2_calls_seeds": answer(
        "S2: H less R in L is 0.04, 0.11, 0.04: mean 0.0633, 2 sd = 0.0808 above the mean: "
        "it does not count; 0.11 is above 0.05: it does not stay. H is a ceiling in L (H "
        "less the rule 0.16, 0.24, 0.18 counts). Not decided, and the spread 0.0404 is "
        "above 0.025: seeds 3 and 4 are called for H and R.",
        [
            ("H-R.L.all", ("H", "L.all"), ("R", "L.all")),
            ("H-rule.L.all", ("H", "L.all"), "rule7_L.all"),
        ],
        words={"S2": ND},
        called={"S2": ["H", "R"]},
        extra={"S2.word_of_the_score.L": ND},
    ),
    "S5_calls_seeds": answer(
        "S5: P.large is 0.005, 0.07, 0.01: mean 0.0283, 2 sd = 0.0723 above the mean: it "
        "does not count; 0.07 is above 0.02: it does not stay. K2 counts in its first form "
        "only. No pass, no fail: not decided, and the spread 0.0362 is above 0.01: seeds 3 "
        "and 4 are called for R and 2D-V. S4-K depth: not decided, spread 0.0029: no seeds.",
        [("R-2D-V.P.large", ("R", "P.large"), (V, "P.large"))],
        words={"S5": ND, "S4-K": "wiring: pass; depth: not decided"},
        called={"S5": ["R", "2D-V"]},
        extra={"S5.passes_on": []},
    ),
    "guard_not_checked_Z_sentences": answer(
        "Z has no twin: S3 says 'trained out: not checked' and is given no word. The "
        "numbers are those of S3_not_decided (R less Z counts in L, X less Z does not), "
        "but the sentence 'the loss of Z cannot be told from that of any one fixed "
        "physics' belongs to a word 'not decided' and is not said beside the guard's word: "
        "S3 carries 'the stack as built is not written' and nothing else. No seeds.",
        [("X-Z.L.all", ("X", "L.all"), ("Z", "L.all"))],
        words={"S3": "trained out: not checked"},
    ),
    "cut_6_N_trained_again_no_seeds": answer(
        "Cut 6 took seeds 1 and 2 of N (and X whole). N is not trained out at 2,000 steps, "
        "so R, N and 2D-V are trained with 4,000 steps on three seeds (queue, step 7b). "
        "A26, point 13: after a cut of seeds 1 and 2 of N, S4 and the wiring half of S4-K "
        "are 'not decided' whatever runs stand (protocol, section 6: 'S4 likewise'); the "
        "runs of 4,000 steps are given beside and earn no pass and no fail. So S4 is not "
        "decided, with either set of thresholds (with those of eye 6006 R less N in L "
        "would count: 0.08, 0.08, 0.07), and S4-K is 'wiring: not decided; depth: pass', "
        "though R less N counts in both forms of K2 at 4,000 steps; the depth half reads R "
        "and 2D-V and is read as it is. In L, R less N is 0.02, 0.01, 0.04 with a spread "
        "of 0.0153, above 0.01: no seeds 3 and 4 all the same, for either row: the cut "
        "took seeds of an arm of the row, and the queue refuses step 11 for it "
        "(run_queue.arms_of_step_11: 'seeds 1 and 2 of arm N were cut'). S3: from cut 5 "
        "it is not decided. S2x has no X.",
        [
            (
                "R-N.L.all at 4,000 steps",
                ("R", "L.all", "scores_4000"),
                ("N", "L.all", "scores_4000"),
            ),
            (
                "R-N.U.all at 4,000 steps",
                ("R", "U.all", "scores_4000"),
                ("N", "U.all", "scores_4000"),
            ),
        ],
        words={"S3": ND, "S4": ND, "S4-K": "wiring: not decided; depth: pass"},
        extra={"S2x.counts_in": [], "S4.word_with_thresholds_from_eye_6006": ND},
    ),
    # Added for amendment A26 of the coordinator (COORDINATOR.md, 5 December 2026).
    "S4_within_size_does_not_call": answer(
        "S4 on three seeds: R less N in L is -0.019, -0.019, 0.002: mean -0.012, sd 0.0121. "
        "|mean| + 2 sd = 0.0362 > 0.02: not within; a d_i is above 0, so it does not count "
        "at -0.02. In U (0.015, 0.016, 0.017) it is within and does not count. Not decided. "
        "By the other reading of 'the size', |mean + 2 sd| = 0.0122 <= 0.02: L is within "
        "too and S4 fails: the other word is given. L is not decided and its spread is "
        "above half the margin, 0.01: as the format stood, seeds 3 and 4 were called, and "
        "on five seeds U counts (0.015, 0.016, 0.017, 0.03, 0.03: mean 0.0216, 2 sd = "
        "0.0154): 'pass'. By A26, point 1, a row that is 'fail' on three seeds by another "
        "reading of a place of FORMAT 2.8 was decided by that reading and calls none: not "
        "called, the word is that of three seeds, and the word of five seeds stands beside. "
        "The thresholds of eye 6006 give the same numbers and the same word.",
        [
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-N.U.all", ("R", "U.all"), ("N", "U.all")),
            ("R-N.U.all on five seeds", ("R", "U.all", "five"), ("N", "U.all", "five")),
            ("R-N.L.all on five seeds", ("R", "L.all", "five"), ("N", "L.all", "five")),
        ],
        words={"S4": ND},
        five={"S4": "pass"},
        two_readings={"S4": [{"place": "within_size", "word": "fail"}]},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S5_fail_K2_first_form_does_not_call": answer(
        "S5 on three seeds: the three labels are 0.019 in every seed: they stay and do not "
        "count. K2 is 0, 0.005, 0.01: it stays. K2 without the largest vessel is -0.02, "
        "0.01, 0.04: 0.04 is above 0.02, it does not stay, and it does not count. No pass; "
        "the fail in both forms of K2 does not hold: not decided. If the fail reads K2 in "
        "its first form only: fail, and the other word is given. K2 without the largest "
        "vessel is not decided with a spread of 0.03, above 0.01: as the format stood, "
        "seeds were called, and on five seeds P.lumen counts (0.019 three times, 0.03, "
        "0.03: mean 0.0234, 2 sd = 0.0120): 'pass'. By A26, point 1: not called; the word "
        "of five seeds stands beside. S4-K: the wiring half passes; the depth half reads "
        "the same two differences and is not decided, and K2 without the largest vessel "
        "calls for it (no place of FORMAT 2.8 is a place of S4-K): seeds 3 and 4 are "
        "called for R, N and 2D-V. Step 11 was started for S5 only: N has no seeds 3 and "
        "4, S4-K keeps the word of three seeds and says that seeds are called.",
        [
            ("R-2D-V.P.lumen", ("R", "P.lumen"), (V, "P.lumen")),
            ("R-2D-V.K2", ("R", "K2"), (V, "K2")),
            (
                "R-2D-V.K2.without_largest",
                ("R", "K2.without_largest"),
                (V, "K2.without_largest"),
            ),
            (
                "R-2D-V.P.lumen on five seeds",
                ("R", "P.lumen", "five"),
                (V, "P.lumen", "five"),
            ),
        ],
        words={"S5": ND, "S4-K": "wiring: pass; depth: not decided"},
        five={"S5": "pass"},
        two_readings={"S5": [{"place": "S5_fail_K2_first_form", "word": "fail"}]},
        called={"S4-K": ["R", "N", "2D-V"]},
        extra={"S5.passes_on": []},
    ),
    "S4_within_both_places": answer(
        "S4: R less N in L is -0.02, -0.02, 0.005: mean -0.0117, sd 0.0144. Two d_i lie "
        "exactly at -0.02, and |mean| + 2 sd = 0.0405: not within. With the ends alone the "
        "size is still 0.0405; with the other size alone (|mean + 2 sd| = 0.0172) the ends "
        "still lie outside: neither place alone changes the word. Both together make L "
        "within; U (0.001, 0.002, 0.003) is within: fail. So the pair is listed (A26, point "
        "1; FORMAT 2.8). The word is not decided; L is not decided with a spread above "
        "0.01, and the row calls no seeds all the same, because it is 'fail' by another "
        "reading of 2.8.",
        [
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-N.U.all", ("R", "U.all"), ("N", "U.all")),
        ],
        words={"S4": ND},
        two_readings={"S4": [{"place": "within_ends+within_size", "word": "fail"}]},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S4_within_both_places_five_seeds": answer(
        "S4 on three seeds as in S4_within_both_places, with U 0.015, 0.016, 0.017 (within; "
        "with U 0.001, 0.002, 0.003 no two further seeds can make U count): not decided, "
        "'fail' by the two other readings of 'within' together, no seeds called. Seeds 3 "
        "and 4 stand all the same, and on five seeds U counts (mean 0.0216, 2 sd = 0.0154): "
        "the word of five seeds, 'pass', stands beside and changes nothing.",
        [
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-N.U.all", ("R", "U.all"), ("N", "U.all")),
            ("R-N.U.all on five seeds", ("R", "U.all", "five"), ("N", "U.all", "five")),
        ],
        words={"S4": ND},
        five={"S4": "pass"},
        two_readings={"S4": [{"place": "within_ends+within_size", "word": "fail"}]},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S4K_wiring_did_not_call": answer(
        "S4-K on three seeds. Wiring: R less N is 0.03, 0.035, 0.04 in both forms of K2: "
        "mean 0.035 is not above 0.05, and no d_i is at or below 0.02: not decided; spread "
        "0.005, not above 0.025: this half does not call. Depth: R less 2D-V in K2 is 0, "
        "0.02, 0.04: a d_i is not above 0 and the mean 0.02 is not above 0.02: not "
        "decided; spread 0.02, above 0.01: this half calls, for R, N and 2D-V. On five "
        "seeds the wiring half counts in both forms (0.03, 0.035, 0.04, 0.08, 0.08: mean "
        "0.053, 2 sd = 0.0498): 'pass'; the depth half does not count (0, 0.02, 0.04, 0.02, "
        "0.02): 'not decided'. A26, point 2: the half that called takes its word from five "
        "seeds: depth not decided. The half that did not call keeps its word of three "
        "seeds only where five seeds give the same; here they differ (not decided, pass), "
        "so its word is 'not decided', and both words are shown. S5 passed on three seeds "
        "on P.large alone and stands; S4 passed and stands.",
        [
            ("R-N.K2", ("R", "K2"), ("N", "K2")),
            ("R-2D-V.K2", ("R", "K2"), (V, "K2")),
            ("R-N.K2 on five seeds", ("R", "K2", "five"), ("N", "K2", "five")),
            (
                "R-N.K2.without_largest on five seeds",
                ("R", "K2.without_largest", "five"),
                ("N", "K2.without_largest", "five"),
            ),
            ("R-2D-V.K2 on five seeds", ("R", "K2", "five"), (V, "K2", "five")),
        ],
        words={"S4-K": "wiring: not decided; depth: not decided"},
        three={"S4-K": "wiring: not decided; depth: not decided"},
        five={"S4": "pass", "S4-K": "wiring: pass; depth: not decided", "S5": "pass"},
        called={"S4-K": ["R", "N", "2D-V"]},
        extra={"S5.passes_on": ["P.large"], "S4-K.wiring": ND, "S4-K.depth": ND},
    ),
    "S4K_depth_did_not_call": answer(
        "S4-K on three seeds. Wiring: R less N in K2 is 0.02, 0.10, 0.06: mean 0.06, 2 sd = "
        "0.08 above the mean: it does not count, and it does not stay: not decided; spread "
        "0.04, above 0.025: this half calls. Depth: 0.05, 0.05, 0.04 and 0.04, 0.05, 0.03 "
        "count: pass; this half does not call. On five seeds the wiring half counts in "
        "both forms (K2: 0.02, 0.10, 0.06, 0.07, 0.07: mean 0.064, 2 sd = 0.0576): 'pass', "
        "decided on five seeds. The depth half on five seeds: 0.05, 0.05, 0.04, -0.12, "
        "-0.12: it counts in neither direction: 'not decided'. A26, point 2: the half that "
        "did not call keeps its pass only where five seeds give the same word; they do "
        "not, so its word is 'not decided', and both words are shown. The row was decided "
        "on five seeds, so what stands beside its word is of five seeds: there the mean of "
        "R less 2D-V is below 0 in both forms of K2 and that of R less 2D-P (three seeds) "
        "above 0: the sign differs. S5 passed on three seeds and stands; on five seeds it "
        "would not.",
        [
            ("R-N.K2", ("R", "K2"), ("N", "K2")),
            ("R-N.K2 on five seeds", ("R", "K2", "five"), ("N", "K2", "five")),
            (
                "R-N.K2.without_largest on five seeds",
                ("R", "K2.without_largest", "five"),
                ("N", "K2.without_largest", "five"),
            ),
            ("R-2D-V.K2 on five seeds", ("R", "K2", "five"), (V, "K2", "five")),
            (
                "R-2D-V.K2.without_largest on five seeds",
                ("R", "K2.without_largest", "five"),
                (V, "K2.without_largest", "five"),
            ),
        ],
        words={"S4-K": "wiring: pass; depth: not decided"},
        three={"S4-K": "wiring: not decided; depth: pass"},
        five={"S4": "pass", "S4-K": "wiring: pass; depth: not decided", "S5": ND},
        called={"S4-K": ["R", "N", "2D-V"]},
        extra={
            "S4-K.wiring": "pass",
            "S4-K.depth": ND,
            "S4-K.sign_against_2D-P_differs": ["K2", "K2.without_largest"],
        },
    ),
    "S2_not_read_does_not_call": answer(
        "S2: H less the best rule in L is 0.03, 0.04, 0.05: mean 0.04, not above 0.05: H "
        "is no ceiling in L, and L is 'not read: H is no ceiling'. H less R in L is "
        "-0.012, 0.008, 0.04: it does not count and does not stay (mean + 2 sd = 0.0645), "
        "spread 0.0262, above 0.025. In U, H is a ceiling (0.12, 0.14, 0.16) and H less R "
        "(0.01, 0.02, 0.03) stays. No pass, no fail: not decided. A26, point 3: the "
        "difference of a score that is not read does not call: no seeds. S1: R less the "
        "rule in L is 0.042, 0.032, 0.01: it does not count and does not stay: not "
        "decided; spread 0.0164, not above 0.025: no seeds. N, X and Z were moved with R: "
        "S2x, S3 and S4 have the differences of the base.",
        [
            ("H-rule.L.all", ("H", "L.all"), "rule7_L.all"),
            ("H-R.L.all", ("H", "L.all"), ("R", "L.all")),
            ("H-R.U.all", ("H", "U.all"), ("R", "U.all")),
            ("R-rule.L.all", ("R", "L.all"), "rule7_L.all"),
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-Z.L.all", ("R", "L.all"), ("Z", "L.all")),
            ("R-X.L.all", ("R", "L.all"), ("X", "L.all")),
        ],
        words={"S1": ND, "S2": ND},
        extra={"S2.word_of_the_score.L": "not read: H is no ceiling"},
    ),
    "S2_not_read_does_not_call_five_seeds": answer(
        "S2 on three seeds as in S2_not_read_does_not_call: not decided, no seeds called "
        "(A26, point 3). Seeds 3 and 4 of H and R stand all the same. On five seeds H is a "
        "ceiling in L (0.03, 0.04, 0.05, 0.09, 0.09: mean 0.06, 2 sd = 0.0566) and H less R "
        "stays in L (-0.012, 0.008, 0.04, 0.01, 0.01: mean + 2 sd = 0.0484) and in U: the "
        "word of five seeds is 'pass'. It stands beside and changes nothing: as the format "
        "stood, the row would have called and passed. S1 on five seeds: R less the rule in "
        "L is 0.042, 0.032, 0.01, 0.08, 0.08: mean 0.0488, not above 0.05: not decided.",
        [
            ("H-R.L.all", ("H", "L.all"), ("R", "L.all")),
            ("H-rule.L.all on five seeds", ("H", "L.all", "five"), "rule7_L.all"),
            ("H-R.L.all on five seeds", ("H", "L.all", "five"), ("R", "L.all", "five")),
            ("H-R.U.all on five seeds", ("H", "U.all", "five"), ("R", "U.all", "five")),
            ("R-rule.L.all on five seeds", ("R", "L.all", "five"), "rule7_L.all"),
        ],
        words={"S1": ND, "S2": ND},
        five={"S1": ND, "S2": "pass"},
        extra={"S2.word_of_the_score.L": "not read: H is no ceiling"},
    ),
    "edge_run_missing_two_seeds": answer(
        "The run N_s2 is not there, and no cut took it. R less N has two d_i: in L 0.05, "
        "0.06 (mean 0.055, sd 0.0071), which would count at +0.02 if two were enough. The "
        "tests of section 5 take three (or five) runs of an arm (protocol, 12.7; A26, "
        "point 4): every test of a comparison with two d_i is false. S4: not decided, with "
        "both sets of thresholds. S4-K: the wiring half reads N: not decided; the depth "
        "half passes. No seeds are called: N has no three seeds.",
        [],
        words={"S4": ND, "S4-K": "wiring: not decided; depth: pass"},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S4_calls_and_R_was_trained_again": answer(
        "H is not trained out at 2,000 steps: R and H are trained again, and S1 and S2 are "
        "read at 4,000 steps, where both pass (H less R is 0.02, 0.03, 0.02 in L and in U). "
        "S4 reads R and N, which are trained out at 2,000 steps: it is read at 2,000 steps, "
        "and is not decided with a spread above half the margin, as in S4_calls_seeds: "
        "seeds 3 and 4 are called for R and N. Step 11 has not run: called, not trained.",
        [
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            (
                "H-R.L.all at 4,000 steps",
                ("H", "L.all", "scores_4000"),
                ("R", "L.all", "scores_4000"),
            ),
        ],
        words={"S4": ND},
        called={"S4": ["R", "N"]},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S4_calls_and_R_was_trained_again_step_11_at_4000": answer(
        "As S4_calls_and_R_was_trained_again, after a step 11 that gave R its seeds 3 and "
        "4 with 4,000 steps, the steps of its three scored seeds (R_s3_4000, R_s4_4000), "
        "and N its seeds at 2,000. S4 is read at 2,000 steps and never reads runs of other "
        "steps (A26, point 5): it has no five seeds. Called, not trained, the word of "
        "three seeds. Had the runs of 4,000 steps been read as the row's, R less N in L "
        "would be 0.02, 0.01, 0.04, 0.04, 0.04 and count.",
        [("R-N.L.all", ("R", "L.all"), ("N", "L.all"))],
        words={"S4": ND},
        called={"S4": ["R", "N"]},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "S4_calls_and_R_was_trained_again_step_11_at_2000": answer(
        "As S4_calls_and_R_was_trained_again, after a step 11 that gave R its seeds 3 and "
        "4 at 2,000 steps, the steps of the row. S4 has five seeds: R less N in L is 0.02, "
        "0.01, 0.04, 0.04, 0.04: mean 0.03, 2 sd = 0.0283 < 0.03: counts. Pass, decided on "
        "five seeds; with the thresholds of eye 6006 it counts too (0.02, 0.01, 0.035, "
        "0.035, 0.035: mean 0.027, 2 sd = 0.0230).",
        [("R-N.L.all on five seeds", ("R", "L.all", "five"), ("N", "L.all", "five"))],
        words={"S4": "pass"},
        three={"S4": ND},
        five={"S4": "pass"},
        called={"S4": ["R", "N"]},
        extra={"S4.word_with_thresholds_from_eye_6006": "pass"},
    ),
    "S4_pass_and_tubes_teach_more": answer(
        "S4: R less N in L is 0.03 in every seed: it counts at +0.02: pass. In U it is "
        "-0.03 in every seed: N counts above R (it counts at -0.02). A26, point 8: 'tubes "
        "teach more' is said wherever N counts above R, beside a pass too: a pass that is "
        "earned in one score while the tubes win in the other does not stand without that "
        "sentence. The thresholds of eye 6006 give the same numbers.",
        [
            ("R-N.L.all", ("R", "L.all"), ("N", "L.all")),
            ("R-N.U.all", ("R", "U.all"), ("N", "U.all")),
        ],
        extra={"S4.tubes_teach_more": True},
    ),
    "R_late_2D-P_is_held_against_R_at_4000": answer(
        "R is not trained out at 2,000 steps: every arm of every row but 2D-P is trained "
        "again, and every row is read at 4,000 steps, where the numbers are those of the "
        "base but for K2: R less 2D-V is 0.03 in every seed and counts; every row passes. "
        "A26, point 9: a comparison with 2D-P reads R as the row reads it, at 4,000 steps, "
        "and 2D-P at 2,000 steps, where it is trained out: R less 2D-P in K2 is 0.02 in "
        "every seed, above 0 like R less 2D-V: the sign does not differ, and nothing is "
        "said of it. (With R at 2,000 steps it would be -0.01 in every seed, and the "
        "sentence would be said.)",
        [
            (
                "R-2D-V.K2 at 4,000 steps",
                ("R", "K2", "scores_4000"),
                (V, "K2", "scores_4000"),
            ),
            (
                "R at 4,000 steps less 2D-P at 2,000, K2",
                ("R", "K2", "scores_4000"),
                (P, "K2"),
            ),
            ("R at 2,000 steps less 2D-P at 2,000, K2 (not read)", ("R", "K2"), (P, "K2")),
        ],
    ),
    "2D-P_trained_again": answer(
        "2D-P is not trained out at 2,000 steps; it enters no row, so it is trained again "
        "by itself and no row changes its steps. A26, point 9: a comparison with 2D-P then "
        "reads its runs of 4,000 steps: R less 2D-P in P.large is -0.02, -0.02, -0.015, "
        "below 0, where R less 2D-V is above 0: the sign differs, and S5 says '2D-P was "
        "tested in the physics it was taught in'. (With its runs of 2,000 steps: 0.03, "
        "0.04, 0.02, and nothing would be said.) At 4,000 steps 2D-P is trained out. No "
        "word changes: 2D-P is read by no rule.",
        [
            (
                "R less 2D-P at 4,000 steps, P.large",
                ("R", "P.large"),
                (P, "P.large", "scores_4000"),
            ),
            (
                "R less 2D-P at 2,000 steps, P.large (not read)",
                ("R", "P.large"),
                (P, "P.large"),
            ),
        ],
        extra={"S5.sign_against_2D-P_differs": ["P.large"]},
    ),
    "2D-P_not_trained_out_at_4000": answer(
        "As 2D-P_trained_again, and the twin of 8,000 steps says that 2D-P is not trained "
        "out at 4,000 steps either. 2D-P is an arm of no row: the guard takes no word. Its "
        "runs of 4,000 steps are read, and S4-K and S5 carry the sentence that 2D-P is not "
        "trained out (A26, point 9).",
        [
            (
                "R less 2D-P at 4,000 steps, P.large",
                ("R", "P.large"),
                (P, "P.large", "scores_4000"),
            ),
        ],
        extra={"S5.sign_against_2D-P_differs": ["P.large"]},
    ),
    "no_scores_json": answer(
        "scores.json does not stand. No row can be read: each has the two keys of A26, "
        "point 12, and no word.",
        [],
        not_read={row: NO_SCORES for row in ROWS},
    ),
    "scores_json_holds_no_runs": answer(
        "scores.json stands and has nothing under 'runs'. No row can be read (A26, point "
        "12).",
        [],
        not_read={row: NO_SCORES for row in ROWS},
    ),
    "scores_json_is_no_json": answer(
        "scores.json stands and its text is no JSON: it holds no runs. No row can be read "
        "(A26, point 12).",
        [],
        not_read={row: NO_SCORES for row in ROWS},
    ),
    "no_test_eyes_begun_json": answer(
        "test_eyes_begun.json does not stand: no cut is known, and a reading whose cut is "
        "not known is none. No row can be read (A26, point 12).",
        [],
        not_read={row: NO_CUT for row in ROWS},
    ),
    "cut_7": answer(
        "test_eyes_begun.json names cut 7; the cuts are 0 to 6. No row can be read (A26, "
        "point 12).",
        [],
        not_read={row: NO_CUT for row in ROWS},
    ),
    "no_trained_out_json": answer(
        "trained_out.json does not stand. A rule of the format says what follows (FORMAT "
        "2.5; A26, point 12): no arm has an entry, and every row says 'trained out: not "
        "checked' and is given no word. A26, point 14: no key of a row holds a word of the "
        "reading: the word with the thresholds of eye 6006 and the two halves of S4-K hold "
        "the guard's word. The differences are given all the same. (What passes_on of S5 "
        "holds under the guard is not set here: SILENCES 30.)",
        [],
        words={row: GUARD for row in ROWS},
        extra={
            "S4.word_with_thresholds_from_eye_6006": GUARD,
            "S4-K.wiring": GUARD,
            "S4-K.depth": GUARD,
        },
        omit=["S5.passes_on"],
    ),
    "no_rules_json": answer(
        "rules/rules.json does not stand: the best rule of no number is known, and no rule "
        "of the format says what follows. S1 and S2 read the best rules and cannot be "
        "read: a 'not decided' of S1 would say that S1 has not failed, which no score "
        "bears out. The other rows read no rule and are given: the words of the base "
        "(A26, point 12; SILENCES 27).",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    "cut_6_N_trained_again_would_pass": answer(
        "Cut 6 took seeds 1 and 2 of N. N is not trained out at 2,000 steps, so the queue "
        "trained R, N and 2D-V with 4,000 steps on three seeds, and at 4,000 steps R less "
        "N counts in L (0.05, 0.05, 0.04) and in both forms of K2. A26, point 13: after a "
        "cut of seeds 1 and 2 of N, S4 and the wiring half of S4-K are 'not decided' "
        "whatever runs stand (protocol, section 6: 'S4 likewise'): the runs are given "
        "beside and earn no pass and no fail, with either set of thresholds. The depth "
        "half reads R and 2D-V and is read as it is: pass. No seeds are called. S3: cut 5 "
        "holds too: not decided. S2x has no X.",
        [
            (
                "R-N.L.all at 4,000 steps",
                ("R", "L.all", "scores_4000"),
                ("N", "L.all", "scores_4000"),
            ),
            ("R-N.K2 at 4,000 steps", ("R", "K2", "scores_4000"), ("N", "K2", "scores_4000")),
        ],
        words={"S3": ND, "S4": ND, "S4-K": "wiring: not decided; depth: pass"},
        extra={"S2x.counts_in": [], "S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "cut_5_Z_trained_again_would_fail": answer(
        "Cut 5 took seeds 1 and 2 of Z (and X whole). Z is not trained out at 2,000 steps, "
        "so the queue trained R and Z with 4,000 steps on three seeds, and there R less Z "
        "stays at or below 0.02 in L and in U (0.01, 0.005, 0.01): by the numbers a fail, "
        "which stands without X. A26, point 13: after a cut of seeds 1 and 2 of Z, S3 is "
        "'not decided' whatever runs stand (protocol, section 6): the runs earn no fail. "
        "No seeds are called.",
        [
            (
                "R-Z.L.all at 4,000 steps",
                ("R", "L.all", "scores_4000"),
                ("Z", "L.all", "scores_4000"),
            ),
            (
                "R-Z.U.all at 4,000 steps",
                ("R", "U.all", "scores_4000"),
                ("Z", "U.all", "scores_4000"),
            ),
        ],
        words={"S3": ND},
        extra={"S2x.counts_in": []},
    ),
    "cut_5_Z_trained_again_would_count": answer(
        "As cut_5_Z_trained_again_would_fail, but at 4,000 steps R less Z counts in L "
        "(0.16, 0.15, 0.17): by the numbers 'not decided: X was cut'. A26, point 13: the "
        "word is 'not decided' whatever runs stand; the row says that seeds 1 and 2 of Z "
        "were cut.",
        [
            (
                "R-Z.L.all at 4,000 steps",
                ("R", "L.all", "scores_4000"),
                ("Z", "L.all", "scores_4000"),
            ),
        ],
        words={"S3": ND},
        extra={"S2x.counts_in": []},
    ),
    "guard_not_checked_N_five_seeds": answer(
        "N has no twin: S4 and S4-K say 'trained out: not checked'. Seeds 3 and 4 of R, N "
        "and 2D-V stand, so both rows have five seeds and their differences on five seeds "
        "are given; by the numbers S4 would pass on five seeds. A26, point 14: no key of "
        "the row holds a word of the reading: the word on five seeds is the guard's word "
        "too, as are the word with the thresholds of eye 6006 and the two halves of S4-K. "
        "S5 does not read N: it passed on three seeds and stands; on five seeds it would "
        "not be decided.",
        [("R-N.L.all on five seeds", ("R", "L.all", "five"), ("N", "L.all", "five"))],
        words={"S4": GUARD, "S4-K": GUARD},
        five={"S4": GUARD, "S4-K": GUARD, "S5": ND},
        extra={
            "S4.word_with_thresholds_from_eye_6006": GUARD,
            "S4-K.wiring": GUARD,
            "S4-K.depth": GUARD,
        },
    ),
    "guard_not_trained_out_N_at_4000": answer(
        "N is not trained out at 2,000 steps: R, N and 2D-V are trained again, and S4 and "
        "S4-K are read at 4,000 steps, where the numbers are those of the base and would "
        "pass. The twin of 8,000 steps says that N is not trained out at 4,000 steps "
        "either: both rows say 'not decided: not trained out' (protocol, 4.2). A26, point "
        "14: the word with the thresholds of eye 6006 and the two halves of S4-K hold that "
        "word too. S5 reads R and 2D-V, which are trained out at 2,000 steps: it is read "
        "at 2,000 steps and passes.",
        [
            (
                "R-N.L.all at 4,000 steps",
                ("R", "L.all", "scores_4000"),
                ("N", "L.all", "scores_4000"),
            ),
        ],
        words={"S4": LATE, "S4-K": LATE},
        extra={
            "S4.word_with_thresholds_from_eye_6006": LATE,
            "S4-K.wiring": LATE,
            "S4-K.depth": LATE,
        },
    ),
    # For points 17, 19 and 20 of amendment A26 (brought in by the comparison of round 2).
    "step_11_two_rows_at_different_steps": answer(
        "H is not trained out at 2,000 steps: R and H are trained again, and S1 and S2 are "
        "read at 4,000 steps; S4 reads R and N at 2,000 steps. S1 at 4,000 steps: R less "
        "the rule in L.capillary is 0.02, 0.06, 0.08: mean 0.0533, 2 sd = 0.0611 > mean, "
        "it does not count; 0.06 is above 0.02, it does not stay. The other three count, "
        "no row 'all' stays: not decided; sd 0.0306 is above 0.025: S1 calls seeds 3 and 4 "
        "of R and H. S4 at 2,000 steps: R less N in L is 0.02, 0.01, 0.04, not decided, sd "
        "0.0153 above 0.01: S4 calls seeds 3 and 4 of R and N. A26, point 17: step 11 "
        "trains each arm at the steps of the row that called it, so R has runs of step 11 "
        "at both steps (R_s3, R_s4 and R_s3_4000, R_s4_4000), H at 4,000 steps and N at "
        "2,000, and each row takes seeds 3 and 4 at its own steps and no others. S1 on "
        "five seeds at 4,000 steps: L.capillary 0.02, 0.06, 0.08, 0.06, 0.07: mean 0.058 > "
        "0.05, 2 sd = 0.0456 < mean, all above 0: counts, and the other three count: pass, "
        "decided on five seeds. S4 on five seeds at 2,000 steps: 0.02, 0.01, 0.04, 0.04, "
        "0.04: mean 0.03, 2 sd = 0.0283: counts: pass, decided on five seeds. (With R's "
        "runs of 4,000 steps in the place of seeds 3 and 4, S4 would read 0.08 and 0.08.) "
        "S2 reads H and R at 4,000 steps and passed on three seeds; it has five seeds too, "
        "H less R is 0.02, 0.03, 0.02, 0.02, 0.02 in L and in U and stays: pass on five "
        "seeds, shown beside. No other row has seeds 3 and 4 of all its arms.",
        [
            (
                "R-rule.L.capillary at 4,000 steps",
                ("R", "L.capillary", "scores_4000"),
                "rule6_L.capillary",
            ),
            (
                "R-rule.L.capillary on five seeds",
                ("R", "L.capillary", "five_4000"),
                "rule6_L.capillary",
            ),
            (
                "H-R.L.all on five seeds",
                ("H", "L.all", "five_4000"),
                ("R", "L.all", "five_4000"),
            ),
            ("R-N.L.all on five seeds", ("R", "L.all", "five"), ("N", "L.all", "five")),
        ],
        three={"S1": ND, "S4": ND},
        five={"S1": "pass", "S2": "pass", "S4": "pass"},
        called={"S1": ["R", "H"], "S4": ["R", "N"]},
    ),
    "best_rule_without_an_entry": answer(
        "rules/rules.json names rule7 as the best rule of L.all, and scores.json has no "
        "entry rule7_L.all under rules -> main. A26, point 19 (a): the row is read as "
        "where rules.json names no best rule for that number: S1 and S2, which read the "
        "best rule of L.all, cannot be read and have no word. (With d_i that are no "
        "numbers S1 would come out 'not decided', which says that S1 has not failed; no "
        "score bears that out.) The other rows read no rule and have the words of the "
        "base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    "best_rule_without_a_number": answer(
        "The entry rule6_L.capillary stands under rules -> main and its score L.capillary "
        "is no number. A26, point 19 (a): 'no entry for that rule, or no number'. S1 "
        "reads the four numbers and cannot be read. S2 reads the best rules of L.all and "
        "of U.all alone (FORMAT 2.11): it is read, and passes as in the base.",
        [],
        not_read={"S1": NO_FORM},
    ),
    "five_seeds_asked_three_d_i": answer(
        "The runs N_s1 and N_s2 are not there. On three seeds R less N has one d_i: no "
        "test, S4 is not decided, and the wiring half of S4-K too; no seeds are called for "
        "a row whose arm lacks seeds 1 and 2. Seeds 3 and 4 of R and N stand all the same, "
        "so S4 has five seeds: R less N in L has the three d_i 0.02, 0.04, 0.04 (seeds 0, "
        "3 and 4). A26, point 19 (b): a test is made on five d_i where five seeds are "
        "asked, and on nothing else: no test, and the word on five seeds is 'not decided'. "
        "(As a test on three d_i it would count: mean 0.0333, 2 sd = 0.0231.) The depth "
        "half of S4-K reads R and 2D-V and passes.",
        [
            (
                "R-N.L.all on five seeds",
                ("R", "L.all", "five"),
                ("N", "L.all", "five"),
                (0, 3, 4),
            )
        ],
        words={"S4": ND, "S4-K": "wiring: not decided; depth: pass"},
        five={"S4": ND},
        extra={"S4.word_with_thresholds_from_eye_6006": ND},
    ),
    "cut_written_as_3.0": answer(
        "test_eyes_begun.json has the cut written 3.0. A26, point 19 (c): the cut is a "
        "whole number written as one, without a point and without an exponent; 3.0 is no "
        "number of cuts. No row is read, with the second sentence of point 12.",
        [],
        not_read={row: NO_CUT for row in ROWS},
    ),
    "cut_written_as_true": answer(
        "test_eyes_begun.json has the cut written true. A26, point 19 (c): a truth value "
        "is no number of cuts (it is not cut 1). No row is read.",
        [],
        not_read={row: NO_CUT for row in ROWS},
    ),
    "2D-P_not_trained_out_without_runs_of_4000": answer(
        "2D-P is not trained out at 2,000 steps, and of its runs of 4,000 steps only the "
        "twin stands, trained and not scored: scores.json has no run of 2D-P at 4,000 "
        "steps. A26, point 20 (a): the differences against 2D-P have no seeds, and its "
        "runs of 2,000 steps are not read in their place. So no sign against 2D-P is "
        "known and nothing is said of one. (With its runs of 2,000 steps R less 2D-P in "
        "P.large would be -0.02, -0.02, -0.015, below 0 where R less 2D-V is above 0.) "
        "S4-K and S5 say that 2D-P is not trained out. No word changes: 2D-P is read by no "
        "rule.",
        [
            (
                "R less 2D-P at 2,000 steps, P.large (not read)",
                ("R", "P.large"),
                (P, "P.large"),
            ),
        ],
    ),
    "no_rules_json_and_H_without_twin": answer(
        "rules/rules.json does not stand, and H has no twin. S1 and S2 read H and the best "
        "rules: by the guard they would say 'trained out: not checked', and by the record "
        "they cannot be read. A26, point 20 (b): such a row cannot be read; it has the two "
        "keys of point 12 and no word of the guard. The other rows do not read H and have "
        "the words of the base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    "best_rule_is_an_empty_text": answer(
        "rules/rules.json names the empty text as the best rule of L.all. The harness "
        "writes a word such as rule7 there; an empty text names no rule (FORMAT 2.11), and "
        "scores.json has no entry '_L.all' under rules -> main (A26, point 19 (a)): by "
        "either sentence S1 and S2, which read the best rule of L.all, cannot be read. The "
        "other rows have the words of the base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    # For two planted faults of the comparison of round 2 that no case noticed.
    "S4K_wiring_stays_in_one_form": answer(
        "S4-K, wiring: R less N in K2 is 0.01, 0.015, 0.01: every d_i at or below 0.02, "
        "mean + 2 sd = 0.0117 + 0.0058 = 0.0174 <= 0.02: it stays. Without the largest "
        "vessel it is 0.10, 0.11, 0.08 and counts at +0.05. The pass asks that both forms "
        "count and the fail that both stay (protocol, section 5, row S4-K: 'in both "
        "forms'): neither holds, the wiring half is not decided. Neither difference is "
        "itself not decided (one stays, one counts): no seeds. The depth half and S5 read "
        "R and 2D-V and are as in the base.",
        [
            ("R-N.K2", ("R", "K2"), ("N", "K2")),
            (
                "R-N.K2.without_largest",
                ("R", "K2.without_largest"),
                ("N", "K2.without_largest"),
            ),
        ],
        words={"S4-K": "wiring: not decided; depth: pass"},
    ),
    "S2x_within_in_one_score": answer(
        "S2x: R less X in L is 0.005, 0.005, 0.01: every d_i strictly between -0.02 and "
        "+0.02, |mean| + 2 sd = 0.0067 + 0.0058 = 0.0124 <= 0.02: within. In U it is 0.01, "
        "0.01, 0.02 as in the base: 0.02 is not strictly between, not within. 'Both within "
        "0.02 of 0' (protocol, section 5, row S2x) does not hold, and nothing counts: "
        "neither sentence of S2x is said. S3: X less Z in L is 0.165, 0.155, 0.17 and "
        "still counts: pass, as in the base.",
        [
            ("R-X.L.all", ("R", "L.all"), ("X", "L.all")),
            ("R-X.U.all", ("R", "U.all"), ("X", "U.all")),
            ("X-Z.L.all", ("X", "L.all"), ("Z", "L.all")),
        ],
        extra={"S2x.counts_in": [], "S2x.within_in": ["L"]},
    ),
    # Two sentences of FORMAT 2.9 that no case said: S1 in the score U.
    "S1_fail_in_U": answer(
        "S1: R less the rule in U.all is -0.015, -0.005, 0.005: every d_i at or below 0.02, "
        "mean + 2 sd = -0.005 + 0.02 = 0.015 <= 0.02: stays. H less the rule in U is 0.065, "
        "0.085, 0.075: all above 0, mean 0.075 > 0.05, 2 sd = 0.02 < 0.075: counts. Fail, in "
        "U; in L nothing stays. S2: H less R in U is 0.08, 0.09, 0.07: counts at +0.05, and "
        "H is a ceiling in U: fail.",
        [
            ("R-rule.U.all", ("R", "U.all"), "rule7_U.all"),
            ("H-rule.U.all", ("H", "U.all"), "rule7_U.all"),
            ("H-R.U.all", ("H", "U.all"), ("R", "U.all")),
        ],
        words={"S1": "fail", "S2": "fail"},
        extra={"S1.fails_in": ["U"]},
    ),
    "S1_nothing_to_learn_in_U": answer(
        "S1: R less the rule in U.all stays (as in S1_fail_in_U), and H less the rule in U "
        "is 0.005, 0.025, 0.025: mean 0.0183 is not above 0.05, it does not count. No fail: "
        "not decided, with 'the held family leaves nothing to learn' in U. No difference of "
        "S1 is itself not decided: no seeds. S2: H less R stays in both scores, H is no "
        "ceiling in U: no pass; nothing counts: not decided, 'not read: H is no ceiling' for "
        "U.",
        [
            ("R-rule.U.all", ("R", "U.all"), "rule7_U.all"),
            ("H-rule.U.all", ("H", "U.all"), "rule7_U.all"),
        ],
        words={"S1": ND, "S2": ND},
        extra={
            "S1.nothing_to_learn_in": ["U"],
            "S2.word_of_the_score.U": "not read: H is no ceiling",
        },
    ),
    # Where the two makings parted in the comparison of round 3.
    "best_rule_is_the_prior": answer(
        "rules/rules.json names the word prior as the best rule of L.all. The best rule of "
        "a number is one of the seven rules (protocol, 4.4: 'The best rule for each number "
        "is the one with the highest score on eye 6006'), and the prior by sample is none "
        "of them: it stands beside the rules (addendum 1, A.13: 'Beside the rules stands a "
        "floor that reads no volume: the prior by sample'). So the record names no best "
        "rule of L.all (FORMAT 1.3 and 2.11), and S1 and S2, which read it, cannot be read. "
        "The other reading takes the word for a name because scores.json holds the entry "
        "prior_L.all (L.all 0.15): R less the prior in L.all would be 0.47, 0.48, 0.49 and "
        "H less the prior 0.49, 0.51, 0.51, both count at +0.05, and S1 and S2 would pass "
        "against a floor that reads no volume. The harder reading is taken (addendum 2, the head: a "
        "pass of S1 and of S2 is harder to earn); A26 does not decide this place. The other "
        "rows have the words of the base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    # For a planted fault of the comparison of round 3 that no case noticed.
    "best_rule_is_an_empty_text_with_an_entry": answer(
        "rules/rules.json names the empty text as the best rule of L.all, and scores.json "
        "holds an entry under the key '_L.all' with the numbers that rule7_L.all has in "
        "the base (L.all 0.5). A26, point 21 (b): an empty text as a best rule names no "
        "rule, and the rows that read that number cannot be read. The entry does not make "
        "the text a name: point 19 (a) speaks of a best rule that is named. So S1 and S2 "
        "cannot be read. A reading that took the key '_L.all' would hold the d_i of the "
        "base and give 'pass' for both. The other rows have the words of the base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    # Where the two makings parted in the comparison of round 4.
    "best_rule_with_a_leading_zero": answer(
        "rules/rules.json names rule07 as the best rule of L.all, and scores.json holds an "
        "entry rule07_L.all with the numbers that rule7_L.all has in the base (L.all 0.5). "
        "A26, point 22 (a): 'THE NAME OF A BEST RULE is the word rule and digits, as the "
        "harness names its rules (rules.py: rule1 to rule7). Any other word under "
        "best_rule names no best rule'. The harness names rule 7 rule7: the word rule and "
        "the digits of the rule's number (FORMAT 1.3), and it never writes a zero before "
        "the number. Read by its first words alone, the point would take rule07 for a "
        "name; read with 'as the harness names its rules' it does not. The harder reading "
        "is taken (addendum 2, the head; section 4, point 4): the record names no best "
        "rule of L.all, and S1 and S2, which read it, cannot be read. By the other reading "
        "the rows would hold the d_i of the base against an entry that the harness cannot "
        "write, and both would pass. A26 does not decide this place (SILENCES 44). The "
        "other rows have the words of the base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    # For two planted faults of the comparison of round 4 that no case noticed.
    "best_rule_with_a_line_end": answer(
        "rules/rules.json names, as the best rule of L.capillary, the word rule6 with a "
        "line end after it, and scores.json holds an entry under the key that this word "
        "makes with the numbers that rule6_L.capillary has in the base (L.capillary 0.4). "
        "A26, point 22 (a): the name of a best rule is the word rule and digits, and any "
        "other word names no best rule. A rule's word with something after it is another "
        "word. So the record names no best rule of L.capillary, and S1, which reads the "
        "four numbers, cannot be read (FORMAT 2.11). S2 reads L.all and U.all, whose best "
        "rules are named and scored: it is read row by row (A26, point 21 (a)) and has the "
        "word of the base. A reading that took the start of the word for the name would "
        "hold the d_i of the base in S1 and give 'pass'.",
        [],
        not_read={"S1": NO_FORM},
    ),
    # For point 24 (a) of A26 and for planted faults of the comparison of round 5 that no
    # case noticed.
    "best_rules_are_four_other_rules": answer(
        "The search chose rule1, rule2, rule4 and rule5 as the best rules of L.all, "
        "L.capillary, U.all and U.capillary. A26, point 24 (a): the name of a best rule is "
        "one of seven words, rule1 to rule7, and each of the seven is a name (protocol, "
        "4.4: 'The best rule for each number is the one with the highest score on eye "
        "6006'; addendum 2, 1.4). So S1 and S2 are read against the entries of these four "
        "rules. S1: R less rule1 in L.all is 0.02, 0.03, 0.04: mean 0.03 is not above 0.05, "
        "and 0.03 and 0.04 are above 0.02: neither counts nor stays; the three other "
        "differences count (0.12 to 0.14 against rule2, 0.10 to 0.12 against rule4, 0.12 "
        "to 0.14 against rule5). The pass asks all four: not decided. Its spread 0.01 is "
        "not above 0.025: no seeds. S2: H less rule1 in L.all is 0.04, 0.06, 0.06, mean "
        "0.0533 > 0.05 and > 2 sd = 0.0231, and H less rule4 in U.all is 0.12, 0.14, 0.14: "
        "H is a ceiling in both scores, H less R stays in both: pass. A reading that took "
        "the entries of rule7 where the record names rule1 would hold 0.329 to 0.349 in "
        "L.all and give 'pass' for S1.",
        [
            ("R-rule.L.all", ("R", "L.all"), "rule1_L.all"),
            ("R-rule.L.capillary", ("R", "L.capillary"), "rule2_L.capillary"),
            ("R-rule.U.all", ("R", "U.all"), "rule4_U.all"),
            ("R-rule.U.capillary", ("R", "U.capillary"), "rule5_U.capillary"),
            ("H-rule.L.all", ("H", "L.all"), "rule1_L.all"),
            ("H-rule.U.all", ("H", "U.all"), "rule4_U.all"),
        ],
        words={"S1": ND},
        extra={
            "S1.best_rule": {
                "L.all": "rule1",
                "L.capillary": "rule2",
                "U.all": "rule4",
                "U.capillary": "rule5",
            }
        },
    ),
    "best_rule_is_rule8": answer(
        "rules/rules.json names rule8 as the best rule of L.all, and scores.json holds an "
        "entry rule8_L.all with the numbers that rule7_L.all has in the base (L.all 0.5). "
        "A26, point 24 (a): 'THE NAME OF A BEST RULE IS ONE OF SEVEN WORDS: rule1, rule2, "
        "rule3, rule4, rule5, rule6, rule7 ..., spelled exactly so. Nothing else under "
        "best_rule names a best rule: not rule07, rule0, rule8 or rule10'. The rules are "
        "seven (protocol, 4.4). So the record names no best rule of L.all, and S1 and S2, "
        "which read it, cannot be read. By the form 'the word rule and digits' of point 22 "
        "(a), whose place point 24 (a) takes, the rows would hold the d_i of the base "
        "against an entry that is none of the seven rules', and both would pass. The other "
        "rows have the words of the base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    "best_rule_is_rule10": answer(
        "rules/rules.json names rule10 as the best rule of U.capillary, and scores.json "
        "holds an entry rule10_U.capillary with the numbers that rule3_U.capillary has in "
        "the base (U.capillary 0.25). A26, point 24 (a): rule10 is none of the seven "
        "words, and a word with anything after one of them is none either. The record "
        "names no best rule of U.capillary: S1, which reads the four numbers, cannot be "
        "read. S2 reads L.all and U.all, whose best rules are named and scored: it is read "
        "(A26, point 21 (a)) and has the word of the base. A reading that took the word "
        "by its form, or by its first five letters, would hold the d_i of the base in S1 "
        "and give 'pass'.",
        [],
        not_read={"S1": NO_FORM},
    ),
    "best_rule_is_rule0": answer(
        "rules/rules.json names rule0 as the best rule of U.all, and scores.json holds an "
        "entry rule0_U.all with the numbers that rule7_U.all has in the base (U.all 0.3). "
        "A26, point 24 (a): rule0 is none of the seven words (the rules are numbered 1 to "
        "7: protocol, 4.4). The record names no best rule of U.all, and S1 and S2, which "
        "read it, cannot be read. By the form of point 22 (a) both would pass. The other "
        "rows have the words of the base.",
        [],
        not_read={"S1": NO_FORM, "S2": NO_FORM},
    ),
    "best_rule_with_a_blank_before": answer(
        "rules/rules.json names, as the best rule of L.capillary, the word rule6 with a "
        "blank before it, and scores.json holds an entry under the key that this word "
        "makes with the numbers that rule6_L.capillary has in the base (L.capillary 0.4). "
        "A26, point 24 (a): one of seven words, 'spelled exactly so ... not a word with "
        "anything before or after it'. The record names no best rule of L.capillary: S1 "
        "cannot be read; S2 does not read that number and has the word of the base (A26, "
        "point 21 (a)). A reading that took the end of the word for the name, or took the "
        "blanks away first, would hold the d_i of the base in S1 and give 'pass'.",
        [],
        not_read={"S1": NO_FORM},
    ),
}


def values(case: dict[str, Any], side: Any) -> list[Fraction]:
    """The planted numbers of one side of a comparison, as exact decimals."""
    if isinstance(side, str):
        rule, number = side.split("_", 1)
        planted = (
            case.get("rules", {}).get(side, {}).get(number, made.BEST_RULE_SCORE[number])
        )
        return [Fraction(repr(float(planted)))]
    arm, score = side[0], side[1]
    table = side[2] if len(side) > 2 else "scores"
    # "five": seeds 0 to 4 at 2,000 steps; "five_4000": the same at 4,000 steps
    five, late = table in ("five", "five_4000"), table == "five_4000"
    found = []
    for seed in made.SEEDS:
        of_three = ("scores_4000" if late else "scores") if five else table
        given = made.planted_of(case, arm, seed, of_three)
        full = made.scores_of_a_run(arm, seed, given)
        found.append(Fraction(repr(float(full[score]))))
    if five:
        later = dict(case["step_11"]["scores"].get(arm, {}))
        if late:
            later.update(case["step_11"].get("scores_4000", {}).get(arm, {}))
        found += [Fraction(repr(float(v))) for v in later[score]]
    return found


def worked(
    case: dict[str, Any],
    name: str,
    first: Any,
    second: Any,
    seeds: tuple[int, ...] | None = None,
) -> dict[str, Any]:
    """``seeds``: the seeds for which both runs stand, where a case takes runs away."""
    a, b = values(case, first), values(case, second)
    b = b * len(a) if len(b) == 1 else b
    if seeds is not None:
        a, b = [a[seed] for seed in seeds], [b[seed] for seed in seeds]
    d = [x - y for x, y in zip(a, b)]
    mean = sum(d) / len(d)
    variance = sum((x - mean) ** 2 for x in d) / (len(d) - 1)
    return {
        "comparison": name,
        "d": [float(x) for x in d],
        "mean": float(mean),
        "sd": math.sqrt(float(variance)),
        "mean_plus_2_sd": float(mean) + 2 * math.sqrt(float(variance)),
    }


def main() -> int:
    cases = made.load_cases()
    missing = sorted(set(cases) ^ set(A))
    if missing:
        raise SystemExit(f"cases and answers do not name the same cases: {missing}")
    lines = [
        "# The answers by construction",
        "",
        "For every made-up case of `../cases.json`: the word of every row, set by hand from",
        "the sentences of the protocol and its addenda, and the arithmetic of the row the",
        "case is for (d_i, mean, standard deviation with n - 1, from the planted numbers).",
        "Rows that a case does not speak of have the word of the base, `all_pass`: nothing",
        "that they read was changed, or the reason says why the word holds.",
        "",
        "In the files `<case>.json`: `word`, `word_on_three_seeds`, `word_on_five_seeds` and",
        "`two_readings` by row; `seeds_3_and_4_called_for` (the arms, or none); `extra`, whose",
        "keys are `<row>.<key>` of the row's `extra` in `../FORMAT.md` (the base's value where",
        "a case does not speak of it; `S2.word_of_the_score.L` is one entry of that object,",
        "and `S4.rows_disagree_in_sign` is the key of the comparison `R-N.L.all`); and the",
        "arithmetic. Sentences are not listed: they follow from the word and from `extra`.",
        "",
        "A case with a row that cannot be read (`../FORMAT.md`, 2.11) has the key",
        "`not_read_because` as well: by row the sentence, or `null`; such a row has the",
        "word `null` and no entry in `extra`. The cases from `S4_within_size_does_not_call`",
        "on were added for amendment A26 of the coordinator, and the answer of",
        "`cut_6_N_trained_again_no_seeds` was worked again by it (`../CHANGED_BY_A26.md`).",
        "The cases from `step_11_two_rows_at_different_steps` on are for its points 17, 19",
        "and 20. A line of arithmetic that ends in `(not read)` shows what a reading would",
        "hold if it read runs that the rule does not read: no comparison has these d_i.",
        "The last two cases were added by the comparison of round 3:",
        "`best_rule_is_the_prior` for a place where the two makings parted and that A26",
        "does not decide, `best_rule_is_an_empty_text_with_an_entry` for its point 21 (b)",
        "(`../CHANGED_BY_A26.md`, part 7). Points 22 and 23 of A26 have since decided the",
        "place of `best_rule_is_the_prior` as its answer has it. The two cases after them",
        "were added by the comparison of round 4: `best_rule_with_a_leading_zero` for a",
        "place where the two makings parted and that A26 does not decide, and",
        "`best_rule_with_a_line_end` for its point 22 (a) (`../CHANGED_BY_A26.md`, part 8).",
        "Point 24 of A26 has since decided the place of `best_rule_with_a_leading_zero` as",
        "its answer has it (one of seven words). The last five cases were added by the",
        "comparison of round 5 for point 24 (a): `best_rules_are_four_other_rules` (each of",
        "the seven words is a name; a record that the queue can write) and four words that",
        "are none of the seven (`../CHANGED_BY_A26.md`, part 9).",
        "",
    ]
    for name, said in A.items():
        not_read = said.get("not_read", {})
        words = dict(BASE_WORDS, **said.get("words", {}))
        words.update({row: None for row in not_read})
        tests = [worked(cases[name], *one) for one in said["show"]]
        called = {row: said.get("called", {}).get(row, []) for row in ROWS}
        extra = dict(BASE_EXTRA, **said.get("extra", {}))
        if words["S3"] != "pass":  # the keys of a pass say nothing without one
            extra.update({"S3.pass_earned_in": [], "S3.shortcut": None})
        for key in list(extra):
            if key.split(".")[0] in not_read or key in said.get("omit", []):
                del extra[key]
        answer_of = {
            "made_up": True,
            "case": name,
            "for": cases[name]["for"],
            "word": words,
            "word_on_three_seeds": dict(words, **said.get("three", {})),
            "word_on_five_seeds": {row: said.get("five", {}).get(row) for row in ROWS},
            "two_readings": {row: said.get("two_readings", {}).get(row, []) for row in ROWS},
            "seeds_3_and_4_called_for": called,
            "extra": extra,
            "arithmetic": tests,
            "why": said["why"],
        }
        if not_read:
            sentences = {row: not_read.get(row) for row in ROWS}
            answer_of = {
                key: value
                for part in (
                    {k: v for k, v in answer_of.items() if k != "why" and k != "arithmetic"},
                    {"not_read_because": sentences},
                    {"arithmetic": tests, "why": said["why"]},
                )
                for key, value in part.items()
            }
        (HERE / f"{name}.json").write_text(json.dumps(answer_of, indent=1))
        lines += [f"## {name}", "", f"For: {cases[name]['for']}.", "", said["why"], ""]
        lines += ["| row | word |", "|---|---|"]
        lines += [
            f"| {row} | {words[row] if row not in not_read else 'no word: ' + not_read[row]} |"
            for row in ROWS
        ]
        lines.append("")
        for test in tests:
            d = ", ".join(f"{x:+.4g}" for x in test["d"])
            lines.append(
                f"- `{test['comparison']}`: d = {d}; mean {test['mean']:+.5f}; sd "
                f"{test['sd']:.5f}; mean + 2 sd {test['mean_plus_2_sd']:+.5f}"
            )
        lines.append("")
    (HERE / "WORKED.md").write_text("\n".join(lines))
    print(len(A), "answers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
