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
        "so R, N and 2D-V are trained with 4,000 steps on three seeds (queue, step 7b) and "
        "S4 and S4-K are read from those. S4: R less N in L is 0.02, 0.01, 0.04: it does "
        "not count (2 sd = 0.0306 above the mean 0.0233) and 0.04 is not within; U is "
        "within. Not decided, spread 0.0153 above 0.01. No seeds 3 and 4 all the same: the "
        "cut took seeds of an arm of the row, and the queue refuses step 11 for it "
        "(run_queue.arms_of_step_11: 'seeds 1 and 2 of arm N were cut'); the harder of "
        "two readings of 'no arm of the row was cut'. S4-K passes in both halves at 4,000 "
        "steps. S3: X was cut and R less Z cannot count on one seed of Z: not decided. "
        "S2x has no X.",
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
        words={"S3": ND, "S4": ND},
        extra={"S2x.counts_in": []},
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
    five = table == "five"
    found = []
    for seed in made.SEEDS:
        given = made.planted_of(case, arm, seed, "scores" if five else table)
        full = made.scores_of_a_run(arm, seed, given)
        found.append(Fraction(repr(float(full[score]))))
    if five:
        found += [Fraction(repr(float(v))) for v in case["step_11"]["scores"][arm][score]]
    return found


def worked(case: dict[str, Any], name: str, first: Any, second: Any) -> dict[str, Any]:
    a, b = values(case, first), values(case, second)
    b = b * len(a) if len(b) == 1 else b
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
    ]
    for name, said in A.items():
        words = dict(BASE_WORDS, **said.get("words", {}))
        tests = [worked(cases[name], *one) for one in said["show"]]
        called = {row: said.get("called", {}).get(row, []) for row in ROWS}
        extra = dict(BASE_EXTRA, **said.get("extra", {}))
        if words["S3"] != "pass":  # the keys of a pass say nothing without one
            extra.update({"S3.pass_earned_in": [], "S3.shortcut": None})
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
        (HERE / f"{name}.json").write_text(json.dumps(answer_of, indent=1))
        lines += [f"## {name}", "", f"For: {cases[name]['for']}.", "", said["why"], ""]
        lines += ["| row | word |", "|---|---|"]
        lines += [f"| {row} | {words[row]} |" for row in ROWS]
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
