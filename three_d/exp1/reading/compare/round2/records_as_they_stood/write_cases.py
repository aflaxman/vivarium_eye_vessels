"""Write cases.json: the made-up cases, what each plants and what it is for.

A case plants scores over the base of ``make_records.py`` (``BASE``): ``scores`` are the
runs of 2,000 steps (arm, score, seeds 0 to 2), ``scores_eye6006`` arm N's second set of
thresholds, ``scores_4000`` the runs of 4,000 steps of the arms that are trained again,
``rules`` the test scores of a rule, ``trained_out`` and ``trained_out_4000`` the words,
``cut`` the number of cuts in force, ``step_11`` the runs of seeds 3 and 4, ``no_number``
a score of one run that is no number. A record that the harness does not write is planted
with ``without_runs``, ``without_files``, ``no_json``, ``scores_hold_no_runs``,
``cut_written`` and, in ``step_11``, ``steps`` (``make_records.py`` says what each does).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
S3_FAIL_Z = {"L.all": [0.61, 0.625, 0.63], "U.all": [0.40, 0.415, 0.42]}
S5_FAIL_V = {
    "P.large": [0.595, 0.61, 0.60],
    "K2": [0.79, 0.805, 0.81],
    "K2.without_largest": [0.69, 0.715, 0.70],
}
N_U_WITHIN = [0.395, 0.405, 0.42]
CALLS = {"N": {"L.all": [0.60, 0.62, 0.60], "U.all": N_U_WITHIN}}
CALLS_EYE6006 = {"L.all": [0.60, 0.62, 0.605], "U.all": [0.40, 0.41, 0.425]}
AT_4000 = {
    "R": {"L.all": [0.66, 0.67, 0.68], "U.all": [0.44, 0.45, 0.46]},
    "X": {"L.all": [0.60, 0.61, 0.62], "U.all": [0.42, 0.43, 0.44]},
}
# For amendment A26 of the coordinator.
SIZE_L = {"L.all": [0.639, 0.649, 0.638], "U.all": [0.395, 0.404, 0.413]}
BOTH_L = {"L.all": [0.64, 0.65, 0.635], "U.all": [0.409, 0.418, 0.427]}
BOTH_L_FIVE = {"L.all": [0.64, 0.65, 0.635], "U.all": [0.395, 0.404, 0.413]}
U_COUNTS_ON_FIVE = {
    "readings": ["S4"],
    "arms": ["R", "N"],
    "scores": {
        "R": {"L.all": [0.65, 0.66], "U.all": [0.44, 0.45]},
        "N": {"L.all": [0.66, 0.67], "U.all": [0.41, 0.42]},
    },
}
S5_FIRST_FORM_V = {
    "P.lumen": [0.881, 0.891, 0.901],
    "P.large": [0.581, 0.601, 0.591],
    "P.capillary": [0.781, 0.791, 0.811],
    "K2": [0.80, 0.805, 0.81],
    "K2.without_largest": [0.72, 0.71, 0.67],
}
R_SEEDS_3_4 = {
    "L.all": [0.65, 0.66],
    "U.all": [0.44, 0.45],
    "K2": [0.83, 0.84],
    "K2.without_largest": [0.73, 0.74],
    "P.lumen": [0.93, 0.94],
    "P.large": [0.63, 0.64],
    "P.capillary": [0.84, 0.85],
}
N_SEEDS_3_4 = {"L.all": [0.60, 0.61], "U.all": [0.425, 0.435]}
N_SEEDS_3_4_EYE6006 = {"L.all": [0.61, 0.62], "U.all": [0.43, 0.44]}
V_FAR_ABOVE = {
    "K2": [0.95, 0.96],
    "K2.without_largest": [0.86, 0.87],
    "P.lumen": [0.92, 0.93],
    "P.large": [0.70, 0.71],
    "P.capillary": [0.83, 0.84],
}
NOT_READ = {
    "rules": {"rule7_L.all": {"L.all": 0.60}},
    "scores": {
        "H": {"L.all": [0.63, 0.64, 0.65], "U.all": [0.42, 0.44, 0.46]},
        "R": {"L.all": [0.642, 0.632, 0.61]},
        "N": {"L.all": [0.592, 0.582, 0.57]},
        "X": {"L.all": [0.572, 0.562, 0.55]},
        "Z": {"L.all": [0.472, 0.472, 0.43]},
    },
    "scores_eye6006": {"L.all": [0.602, 0.592, 0.58]},
}
H_LATE = {
    "trained_out": {"H": "not trained out"},
    "scores": CALLS,
    "scores_eye6006": CALLS_EYE6006,
    "scores_4000": {
        "R": AT_4000["R"],
        "H": {"L.all": [0.68, 0.70, 0.70], "U.all": [0.46, 0.48, 0.48]},
    },
}
STEP_11_OF_S4 = {
    "readings": ["S4"],
    "arms": ["R", "N"],
    "scores": {
        "R": {"L.all": [0.65, 0.66], "U.all": [0.44, 0.45]},
        "N": {"L.all": [0.61, 0.62], "U.all": [0.425, 0.44]},
    },
    "scores_eye6006": {"L.all": [0.615, 0.625], "U.all": [0.43, 0.445]},
}
N_WOULD_PASS_AT_4000 = {
    "R": {"L.all": [0.66, 0.67, 0.68], "U.all": [0.44, 0.45, 0.46]},
    "N": {"L.all": [0.61, 0.62, 0.64], "U.all": [0.425, 0.43, 0.45]},
}
P_LARGE_ABOVE_R = {"2D-P": {"P.large": [0.62, 0.64, 0.625]}}


def case(what_for: str, planted: str, **changes: Any) -> dict[str, Any]:
    return {"for": what_for, "planted": planted, **changes}


CASES: dict[str, dict[str, Any]] = {
    "all_pass": case("every row with its pass; the base of every other case", "nothing"),
    "S1_fail": case(
        "S1 fails in L (and S2 fails with it)",
        "the best rule of L.all scores 0.645 on the test eyes; H has L.all 0.70, 0.72, 0.71",
        rules={"rule7_L.all": {"L.all": 0.645}},
        scores={"H": {"L.all": [0.70, 0.72, 0.71]}},
    ),
    "S1_not_decided": case(
        "S1 not decided: R less the rule neither counts nor stays in L",
        "the best rule of L.all scores 0.60",
        rules={"rule7_L.all": {"L.all": 0.60}},
    ),
    "S1_nothing_to_learn": case(
        "S1 where the held family leaves nothing to learn in L; S2 where H is no ceiling in L",
        "the best rule of L.all scores 0.645; H as in the base",
        rules={"rule7_L.all": {"L.all": 0.645}},
    ),
    "S1_capillary_row_decides": case(
        "the guard of the rows alone decides S1: every row 'all' counts, L capillary does not",
        "the best rule of L.capillary scores 0.50",
        rules={"rule6_L.capillary": {"L.capillary": 0.50}},
    ),
    "S2_fail": case(
        "S2 fails: H less R counts at +0.05 in L",
        "H has L.all 0.70, 0.72, 0.71",
        scores={"H": {"L.all": [0.70, 0.72, 0.71]}},
    ),
    "S2_not_decided": case(
        "S2 not decided: H less R neither counts nor stays in L",
        "H has L.all 0.66, 0.69, 0.68",
        scores={"H": {"L.all": [0.66, 0.69, 0.68]}},
    ),
    "S2_H_no_ceiling": case(
        "S2 where H is no ceiling in U and both scores stay; S1 passes beside it",
        "H has U.all 0.34, 0.35, 0.355",
        scores={"H": {"U.all": [0.34, 0.35, 0.355]}},
    ),
    "S2_fail_without_ceiling": case(
        "two readings of S2: H less R counts in L, where H is no ceiling",
        "H has L.all 0.70, 0.72, 0.71; the best rule of L.all scores 0.68",
        rules={"rule7_L.all": {"L.all": 0.68}},
        scores={"H": {"L.all": [0.70, 0.72, 0.71]}},
    ),
    "S2x_bought_nothing": case(
        "S2x: both scores within 0.02 of 0",
        "X has L.all 0.615, 0.62, 0.635 and U.all 0.405, 0.415, 0.42",
        scores={"X": {"L.all": [0.615, 0.62, 0.635], "U.all": [0.405, 0.415, 0.42]}},
    ),
    "S2x_neither": case(
        "S2x: neither sentence",
        "X has L.all 0.59, 0.60, 0.60",
        scores={"X": {"L.all": [0.59, 0.60, 0.60]}},
    ),
    "S3_fail": case(
        "S3 fails: R less Z stays at or below +0.02 in L and in U",
        "Z has L.all 0.61, 0.625, 0.63 and U.all 0.40, 0.415, 0.42",
        scores={"Z": S3_FAIL_Z},
    ),
    "S3_not_decided": case(
        "S3 not decided: R less Z counts in L and X less Z does not",
        "X has L.all 0.47, 0.48, 0.47",
        scores={"X": {"L.all": [0.47, 0.48, 0.47]}},
    ),
    "S3_pass_no_shortcut": case(
        "S3 where the pass is earned and the rate e decides the word: no 'shortcut'",
        "X has e.L 0.10, 0.32, 0.11",
        scores={"X": {"e.L": [0.10, 0.32, 0.11]}},
    ),
    "S3_pass_in_U_shortcut": case(
        "S3 passes in L and in U; the word 'shortcut' needs e on the U marks too and has it",
        "Z has U.all 0.30, 0.32, 0.31",
        scores={"Z": {"U.all": [0.30, 0.32, 0.31]}},
    ),
    "S3_pass_in_U_e_U_fails": case(
        "S3 passes in L and in U; e holds on the L marks and not on the U marks",
        "Z has U.all 0.30, 0.32, 0.31; R has e.U 0.03, 0.22, 0.04",
        scores={"Z": {"U.all": [0.30, 0.32, 0.31]}, "R": {"e.U": [0.03, 0.22, 0.04]}},
    ),
    "cut_1_own_family": case("cut 1: no own-family test volumes", "cut 1", cut=1),
    "cut_2_2D-P": case("cut 2: 2D-P was cut", "cut 2", cut=2),
    "cut_3_X": case("cut 3: arm X was cut where R less Z counts", "cut 3", cut=3),
    "cut_3_X_fail_stands": case(
        "cut 3: a fail of S3 stands without X",
        "cut 3; Z as in S3_fail",
        cut=3,
        scores={"Z": S3_FAIL_Z},
    ),
    "cut_4_R0": case("cut 4: arm R0 was cut", "cut 4", cut=4),
    "cut_5_Z_seeds": case("cut 5: seeds 1 and 2 of Z were cut", "cut 5", cut=5),
    "cut_6_N_seeds": case("cut 6: seeds 1 and 2 of N were cut", "cut 6", cut=6),
    "S4_fail": case(
        "S4 fails: both scores within 0.02 of 0",
        "N has L.all 0.615, 0.62, 0.635 and U.all 0.405, 0.415, 0.42; with the thresholds "
        "of eye 6006 L.all 0.61, 0.625, 0.63 and U.all 0.40, 0.415, 0.42",
        scores={"N": {"L.all": [0.615, 0.62, 0.635], "U.all": [0.405, 0.415, 0.42]}},
        scores_eye6006={"L.all": [0.61, 0.625, 0.63], "U.all": [0.40, 0.415, 0.42]},
    ),
    "S4_calls_seeds": case(
        "S4 not decided with a spread above half the margin: seeds 3 and 4 are called",
        "N has L.all 0.60, 0.62, 0.60 and U.all 0.395, 0.405, 0.42",
        scores=CALLS,
        scores_eye6006=CALLS_EYE6006,
    ),
    "S4_five_seeds_pass": case(
        "the same on five seeds, decided by them: pass",
        "as S4_calls_seeds; seeds 3 and 4: R L.all 0.65, 0.66, N L.all 0.61, 0.62",
        scores=CALLS,
        scores_eye6006=CALLS_EYE6006,
        step_11={
            "readings": ["S4"],
            "arms": ["R", "N"],
            "scores": {
                "R": {"L.all": [0.65, 0.66], "U.all": [0.44, 0.45]},
                "N": {"L.all": [0.61, 0.62], "U.all": [0.425, 0.44]},
            },
            "scores_eye6006": {"L.all": [0.615, 0.625], "U.all": [0.43, 0.445]},
        },
    ),
    "S4_five_seeds_not_decided": case(
        "the same on five seeds, still not decided",
        "as S4_calls_seeds; seeds 3 and 4: R L.all 0.65, 0.66, N L.all 0.60, 0.655",
        scores=CALLS,
        scores_eye6006=CALLS_EYE6006,
        step_11={
            "readings": ["S4"],
            "arms": ["R", "N"],
            "scores": {
                "R": {"L.all": [0.65, 0.66], "U.all": [0.44, 0.45]},
                "N": {"L.all": [0.60, 0.655], "U.all": [0.425, 0.44]},
            },
            "scores_eye6006": {"L.all": [0.605, 0.66], "U.all": [0.43, 0.445]},
        },
    ),
    "five_seeds_beside": case(
        "five seeds of arms whose readings were decided on three: printed beside, no word changes",
        "the base; seeds 3 and 4 of R, N and 2D-V, with 2D-V far above R in K2 and P",
        step_11={
            "readings": ["S4-K"],
            "arms": ["R", "N", "2D-V"],
            "scores": {
                "R": {
                    "L.all": [0.65, 0.66],
                    "U.all": [0.44, 0.45],
                    "K2": [0.83, 0.84],
                    "K2.without_largest": [0.73, 0.74],
                    "P.lumen": [0.93, 0.94],
                    "P.large": [0.63, 0.64],
                    "P.capillary": [0.84, 0.85],
                },
                "N": {
                    "L.all": [0.60, 0.61],
                    "U.all": [0.425, 0.435],
                    "K2": [0.72, 0.73],
                    "K2.without_largest": [0.64, 0.65],
                },
                "2D-V": {
                    "K2": [0.95, 0.96],
                    "K2.without_largest": [0.86, 0.87],
                    "P.lumen": [0.92, 0.93],
                    "P.large": [0.70, 0.71],
                    "P.capillary": [0.83, 0.84],
                },
            },
            "scores_eye6006": {"L.all": [0.61, 0.62], "U.all": [0.43, 0.44]},
        },
    ),
    "S4_not_decided_no_call": case(
        "S4 not decided with a small spread: no seeds are called",
        "N has L.all 0.608, 0.606, 0.622 and U.all 0.395, 0.405, 0.42",
        scores={"N": {"L.all": [0.608, 0.606, 0.622], "U.all": N_U_WITHIN}},
    ),
    "S4_tubes_teach_more": case(
        "S4 where N counts above R",
        "N has L.all 0.66, 0.67, 0.665; with the thresholds of eye 6006 0.665, 0.675, 0.67",
        scores={"N": {"L.all": [0.66, 0.67, 0.665]}},
        scores_eye6006={"L.all": [0.665, 0.675, 0.67]},
    ),
    "S4_depends_on_threshold": case(
        "S4 passes with the thresholds of tube field 7006 and fails with those of eye 6006",
        "N with the thresholds of eye 6006: L.all 0.615, 0.62, 0.635, U.all 0.405, 0.415, 0.42",
        scores_eye6006={"L.all": [0.615, 0.62, 0.635], "U.all": [0.405, 0.415, 0.42]},
    ),
    "S4_within_ends": case(
        "two readings of 'within': every d_i of L exactly at +0.02",
        "N has L.all 0.60, 0.61, 0.62 and U.all 0.395, 0.405, 0.42",
        scores={"N": {"L.all": [0.60, 0.61, 0.62], "U.all": N_U_WITHIN}},
    ),
    "S4_within_size": case(
        "two readings of 'the size of the mean plus twice the standard deviation'",
        "N has L.all 0.638, 0.634, 0.651 and U.all 0.395, 0.405, 0.42",
        scores={"N": {"L.all": [0.638, 0.634, 0.651], "U.all": N_U_WITHIN}},
    ),
    "S4K_wiring_fail": case(
        "S4-K wiring fails: stays at or below +0.02 in both forms",
        "N has K2 0.79, 0.805, 0.81 and K2.without_largest 0.69, 0.715, 0.70",
        scores={"N": {"K2": [0.79, 0.805, 0.81], "K2.without_largest": [0.69, 0.715, 0.70]}},
    ),
    "S4K_largest_vessel_decides": case(
        "the guard of the largest vessel alone decides: wiring counts in the first form of "
        "K2 and not without the largest vessel (the two forms disagree)",
        "N has K2.without_largest 0.695, 0.70, 0.725",
        scores={"N": {"K2.without_largest": [0.695, 0.70, 0.725]}},
    ),
    "S4K_depth_fail": case(
        "S4-K depth fails: counts at -0.02 in both forms",
        "2D-V has K2 0.84, 0.86, 0.85 and K2.without_largest 0.75, 0.76, 0.77",
        scores={"2D-V": {"K2": [0.84, 0.86, 0.85], "K2.without_largest": [0.75, 0.76, 0.77]}},
    ),
    "S4K_depth_forms_disagree": case(
        "S4-K depth not decided: the two forms of K2 disagree",
        "2D-V has K2 0.79, 0.80, 0.805",
        scores={"2D-V": {"K2": [0.79, 0.80, 0.805]}},
    ),
    "S5_fail": case(
        "S5 fails: every one of the four stays at or below +0.02",
        "2D-V has P.large 0.595, 0.61, 0.60, K2 0.79, 0.805, 0.81, "
        "K2.without_largest 0.69, 0.715, 0.70",
        scores={"2D-V": S5_FAIL_V},
    ),
    "S5_not_decided": case(
        "S5 not decided",
        "2D-V has P.large 0.58, 0.60, 0.60 and K2 0.79, 0.80, 0.805",
        scores={"2D-V": {"P.large": [0.58, 0.60, 0.60], "K2": [0.79, 0.80, 0.805]}},
    ),
    "S5_passes_against_2D-V_only": case(
        "S5 where one label passes against one reference only: against 2D-V, not 2D-P",
        "2D-P has P.large 0.62, 0.64, 0.625",
        scores={"2D-P": {"P.large": [0.62, 0.64, 0.625]}},
    ),
    "S5_counts_against_2D-P_only": case(
        "S5 where one label counts against 2D-P only: 2D-P is read by no rule",
        "2D-V as in S5_fail; 2D-P has P.large 0.50, 0.51, 0.52",
        scores={"2D-V": S5_FAIL_V, "2D-P": {"P.large": [0.50, 0.51, 0.52]}},
    ),
    "S5_fail_K2_first_form": case(
        "two readings of the fail of S5: K2 stays in its first form only",
        "2D-V has P.large 0.595, 0.61, 0.60, K2 0.79, 0.805, 0.81, "
        "K2.without_largest 0.68, 0.695, 0.70",
        scores={"2D-V": dict(S5_FAIL_V, **{"K2.without_largest": [0.68, 0.695, 0.70]})},
    ),
    "not_trained_out_then_out": case(
        "an arm that is not trained out at 2,000 steps and is at 4,000: S3 from 4,000 steps",
        "Z not trained out at 2,000; at 4,000 steps R less Z stays in L and in U",
        trained_out={"Z": "not trained out"},
        scores_4000=dict(
            AT_4000, Z={"L.all": [0.65, 0.665, 0.67], "U.all": [0.43, 0.445, 0.45]}
        ),
    ),
    "not_trained_out_at_4000": case(
        "the guard 'trained out' alone decides: the numbers of 4,000 steps would pass S3",
        "Z not trained out at 2,000 and at 4,000",
        trained_out={"Z": "not trained out"},
        trained_out_4000={"Z": "not trained out"},
        scores_4000=dict(
            AT_4000, Z={"L.all": [0.50, 0.52, 0.51], "U.all": [0.40, 0.41, 0.42]}
        ),
    ),
    "trained_out_not_checked": case(
        "an arm of a reading without its twin: no word",
        "Z has the word 'not checked'",
        trained_out={"Z": "not checked"},
    ),
    "edge_d_exactly_0": case(
        "a d_i of exactly 0",
        "the best rule of U.capillary scores 0.36, the score of R's seed 0",
        rules={"rule3_U.capillary": {"U.capillary": 0.36}},
    ),
    "edge_mean_at_margin": case(
        "a mean exactly at its margin: R less N in L is 0.015, 0.02, 0.025",
        "N has L.all 0.605, 0.61, 0.615 and U.all 0.395, 0.405, 0.42",
        scores={"N": {"L.all": [0.605, 0.61, 0.615], "U.all": N_U_WITHIN}},
    ),
    "edge_mean_twice_sd": case(
        "a mean exactly twice the standard deviation: R less N in L is 0.02, 0.04, 0.06",
        "N has L.all 0.60, 0.59, 0.58 and U.all 0.395, 0.405, 0.42",
        scores={"N": {"L.all": [0.60, 0.59, 0.58], "U.all": N_U_WITHIN}},
    ),
    "edge_d_at_b": case(
        "a d_i exactly at b: R less Z is 0.02 in every seed, in L and in U",
        "Z has L.all 0.60, 0.61, 0.62 and U.all 0.39, 0.40, 0.41",
        scores={"Z": {"L.all": [0.60, 0.61, 0.62], "U.all": [0.39, 0.40, 0.41]}},
    ),
    "edge_three_equal_d": case(
        "three equal d_i: H less R in L is 0.03 three times, R less N in L 0.05 three times",
        "H has L.all 0.65, 0.66, 0.67; N has L.all 0.57, 0.58, 0.59",
        scores={"H": {"L.all": [0.65, 0.66, 0.67]}, "N": {"L.all": [0.57, 0.58, 0.59]}},
    ),
    "edge_no_number_one_seed": case(
        "a score that is no number in one seed",
        "L.all of seed 1 of Z is no number, in the run and in each of its volumes",
        no_number=[["Z", 1, "L.all"]],
    ),
    "edge_rows_disagree_in_sign": case(
        "a row where 'all' and 'capillary' disagree in sign",
        "N has L.capillary 0.53, 0.54, 0.55, above R's",
        scores={"N": {"L.capillary": [0.53, 0.54, 0.55]}},
    ),
    # Added by the comparison of the two makings, round 1: each is a case that a planted
    # fault, or a place where the two makings differed, showed to be missing.
    "guard_not_checked_N": case(
        "the guard 'trained out' on S4 and S4-K: arm N has no twin, and no key of the two "
        "rows holds a word of the reading",
        "N has the word 'not checked'",
        trained_out={"N": "not checked"},
    ),
    "S3_e_not_decided_no_seeds": case(
        "the rate e calls no seeds: S3 not decided with small spreads, and a test on e that "
        "is not decided",
        "X has L.all 0.47, 0.48, 0.47 and e.L 0.10, 0.32, 0.11",
        scores={"X": {"L.all": [0.47, 0.48, 0.47], "e.L": [0.10, 0.32, 0.11]}},
    ),
    "S3_counts_in_different_scores": case(
        "S3: R less Z counts in L only and X less Z counts in U only: no pass",
        "X has L.all 0.47, 0.48, 0.47 and U.all 0.445, 0.455, 0.46",
        scores={"X": {"L.all": [0.47, 0.48, 0.47], "U.all": [0.445, 0.455, 0.46]}},
    ),
    "S3_stays_in_one_score": case(
        "S3: R less Z stays in U only: no fail",
        "Z has L.all 0.59, 0.60, 0.61 and U.all 0.40, 0.415, 0.42",
        scores={"Z": {"L.all": [0.59, 0.60, 0.61], "U.all": [0.40, 0.415, 0.42]}},
    ),
    "S4K_depth_hurts_in_one_form": case(
        "S4-K depth: counts at -0.02 in the first form of K2 only; a difference that is "
        "decided calls no seeds, whatever its spread",
        "2D-V has K2 0.85, 0.88, 0.92",
        scores={"2D-V": {"K2": [0.85, 0.88, 0.92]}},
    ),
    "S5_K2_first_form_counts_alone": case(
        "the guard of the largest vessel alone decides S5: K2 counts in its first form "
        "only, and no label counts",
        "2D-V has P.large 0.595, 0.61, 0.60 and K2.without_largest 0.69, 0.715, 0.70",
        scores={
            "2D-V": {
                "P.large": [0.595, 0.61, 0.60],
                "K2.without_largest": [0.69, 0.715, 0.70],
            }
        },
    ),
    "S4K_depth_calls_seeds": case(
        "a half of S4-K that is not decided calls seeds 3 and 4, for the three arms of the row",
        "2D-V has K2 0.79, 0.76, 0.80",
        scores={"2D-V": {"K2": [0.79, 0.76, 0.80]}},
    ),
    "S3_five_seeds_e_on_five": case(
        "S3 called and decided on five seeds: the tests on e read five d_i too",
        "Z has L.all 0.45, 0.58, 0.46 and X 0.55, 0.62, 0.58; seeds 3 and 4: R L.all 0.65, "
        "0.66, Z 0.47, 0.48, X 0.58, 0.59; e.L of Z 0.10, 0.31, of X 0.12, 0.11, of R 0.05, 0.05",
        scores={"Z": {"L.all": [0.45, 0.58, 0.46]}, "X": {"L.all": [0.55, 0.62, 0.58]}},
        step_11={
            "readings": ["S3"],
            "arms": ["R", "Z", "X"],
            "scores": {
                "R": {"L.all": [0.65, 0.66], "U.all": [0.44, 0.45], "e.L": [0.05, 0.05]},
                "Z": {"L.all": [0.47, 0.48], "U.all": [0.41, 0.42], "e.L": [0.10, 0.31]},
                "X": {"L.all": [0.58, 0.59], "U.all": [0.43, 0.44], "e.L": [0.12, 0.11]},
            },
        },
    ),
    "S1_calls_seeds": case(
        "S1 not decided with a spread above half the margin: seeds 3 and 4 are called",
        "R has L.capillary 0.42, 0.50, 0.53",
        scores={"R": {"L.capillary": [0.42, 0.50, 0.53]}},
    ),
    "S2_calls_seeds": case(
        "S2 not decided with a spread above half the margin: seeds 3 and 4 are called",
        "H has L.all 0.66, 0.74, 0.68",
        scores={"H": {"L.all": [0.66, 0.74, 0.68]}},
    ),
    "S5_calls_seeds": case(
        "S5 not decided with a spread above half the margin: seeds 3 and 4 are called",
        "2D-V has P.large 0.595, 0.55, 0.60 and K2.without_largest 0.69, 0.715, 0.70",
        scores={
            "2D-V": {
                "P.large": [0.595, 0.55, 0.60],
                "K2.without_largest": [0.69, 0.715, 0.70],
            }
        },
    ),
    "guard_not_checked_Z_sentences": case(
        "a word of the guard 'trained out' carries no sentence of a word: Z has no twin "
        "where R less Z counts and X less Z does not",
        "Z has the word 'not checked'; X has L.all 0.47, 0.48, 0.47",
        trained_out={"Z": "not checked"},
        scores={"X": {"L.all": [0.47, 0.48, 0.47]}},
    ),
    "cut_6_N_trained_again_no_seeds": case(
        "cut 6 with N not trained out: the queue trains seeds 1 and 2 of N with 4,000 "
        "steps, S4 is read on three seeds and is not decided with a large spread; the cut "
        "took seeds of N, so no seeds 3 and 4 are called (the queue refuses them)",
        "cut 6; N not trained out at 2,000 steps; at 4,000 steps R has L.all 0.66, 0.67, "
        "0.68 and U.all 0.44, 0.45, 0.46, N has L.all 0.64, 0.66, 0.64 and U.all 0.425, "
        "0.435, 0.45",
        cut=6,
        trained_out={"N": "not trained out"},
        scores_4000={
            "R": {"L.all": [0.66, 0.67, 0.68], "U.all": [0.44, 0.45, 0.46]},
            "N": {"L.all": [0.64, 0.66, 0.64], "U.all": [0.425, 0.435, 0.45]},
        },
    ),
    # Added for amendment A26 of the coordinator (COORDINATOR.md, 13:55 and 14:20 UTC,
    # 5 December 2026): one case or more for every point that no case showed.
    "S4_within_size_does_not_call": case(
        "A26 (1): S4 is 'fail' by the other reading of 'the size': it calls no seeds, "
        "though its spread is above half the margin and five seeds would pass",
        "N has L.all 0.639, 0.649, 0.638 and U.all 0.395, 0.404, 0.413, with both sets of "
        "thresholds; seeds 3 and 4: R less N is -0.01, -0.01 in L and 0.03, 0.03 in U",
        scores={"N": SIZE_L},
        scores_eye6006=SIZE_L,
        step_11=U_COUNTS_ON_FIVE,
    ),
    "S5_fail_K2_first_form_does_not_call": case(
        "A26 (1): S5 is 'fail' by the other reading of its fail: it calls no seeds, though "
        "five seeds would pass; the depth half of S4-K reads the same difference and calls",
        "2D-V has P.lumen 0.881, 0.891, 0.901, P.large 0.581, 0.601, 0.591, P.capillary "
        "0.781, 0.791, 0.811, K2 0.80, 0.805, 0.81, K2.without_largest 0.72, 0.71, 0.67; "
        "seeds 3 and 4 of R and 2D-V: P.lumen of R less 2D-V is 0.03, 0.03",
        scores={"2D-V": S5_FIRST_FORM_V},
        step_11={
            "readings": ["S5"],
            "arms": ["R", "2D-V"],
            "scores": {
                "R": R_SEEDS_3_4,
                "2D-V": {
                    "K2": [0.825, 0.835],
                    "K2.without_largest": [0.72, 0.73],
                    "P.lumen": [0.90, 0.91],
                    "P.large": [0.611, 0.621],
                    "P.capillary": [0.821, 0.831],
                },
            },
        },
    ),
    "S4_within_both_places": case(
        "A26 (1): S4 is 'fail' only by both other readings of 'within' together: the pair "
        "is listed, and the row calls no seeds",
        "N has L.all 0.64, 0.65, 0.635 and U.all 0.409, 0.418, 0.427, with both sets of "
        "thresholds",
        scores={"N": BOTH_L},
        scores_eye6006=BOTH_L,
    ),
    "S4_within_both_places_five_seeds": case(
        "A26 (1): the same with seeds 3 and 4 planted so that five seeds would pass",
        "N has L.all 0.64, 0.65, 0.635 and U.all 0.395, 0.404, 0.413, with both sets of "
        "thresholds; seeds 3 and 4: R less N is -0.01, -0.01 in L and 0.03, 0.03 in U",
        scores={"N": BOTH_L_FIVE},
        scores_eye6006=BOTH_L_FIVE,
        step_11=U_COUNTS_ON_FIVE,
    ),
    "S4K_wiring_did_not_call": case(
        "A26 (2): S4-K on five seeds, called by its depth half: the wiring half did not "
        "call and would pass on five seeds; its word is 'not decided'",
        "N has K2 0.77, 0.775, 0.78 and K2.without_largest 0.67, 0.685, 0.67; 2D-V has K2 "
        "0.80, 0.79, 0.78; seeds 3 and 4 of R, N and 2D-V: R less N is 0.08, 0.08 in both "
        "forms of K2, R less 2D-V 0.02, 0.02 in K2",
        scores={
            "N": {"K2": [0.77, 0.775, 0.78], "K2.without_largest": [0.67, 0.685, 0.67]},
            "2D-V": {"K2": [0.80, 0.79, 0.78]},
        },
        step_11={
            "readings": ["S4-K"],
            "arms": ["R", "N", "2D-V"],
            "scores": {
                "R": R_SEEDS_3_4,
                "N": dict(
                    N_SEEDS_3_4, **{"K2": [0.75, 0.76], "K2.without_largest": [0.65, 0.66]}
                ),
                "2D-V": {
                    "K2": [0.81, 0.82],
                    "K2.without_largest": [0.69, 0.70],
                    "P.lumen": [0.92, 0.93],
                    "P.large": [0.58, 0.59],
                    "P.capillary": [0.83, 0.84],
                },
            },
            "scores_eye6006": N_SEEDS_3_4_EYE6006,
        },
    ),
    "S4K_depth_did_not_call": case(
        "A26 (2): S4-K on five seeds, called by its wiring half: the depth half did not "
        "call, passed on three seeds and does not on five; its word is 'not decided'",
        "N has K2 0.78, 0.71, 0.76; seeds 3 and 4 of R, N and 2D-V: R less N is 0.07, 0.07 "
        "in K2 and 0.09, 0.09 without the largest vessel, R less 2D-V -0.12, -0.12 in K2",
        scores={"N": {"K2": [0.78, 0.71, 0.76]}},
        step_11={
            "readings": ["S4-K"],
            "arms": ["R", "N", "2D-V"],
            "scores": {
                "R": R_SEEDS_3_4,
                "N": dict(
                    N_SEEDS_3_4, **{"K2": [0.76, 0.77], "K2.without_largest": [0.64, 0.65]}
                ),
                "2D-V": V_FAR_ABOVE,
            },
            "scores_eye6006": N_SEEDS_3_4_EYE6006,
        },
    ),
    "S2_not_read_does_not_call": case(
        "A26 (3): a score of S2 that is 'not read: H is no ceiling' calls no seeds, "
        "though H less R is not decided there with a spread above half the margin",
        "the best rule of L.all scores 0.60; H has L.all 0.63, 0.64, 0.65 and U.all 0.42, "
        "0.44, 0.46; R has L.all 0.642, 0.632, 0.61, and N, X and Z are moved with R so "
        "that the other rows keep the differences of the base",
        **NOT_READ,
    ),
    "S2_not_read_does_not_call_five_seeds": case(
        "A26 (3): the same with seeds 3 and 4 planted so that five seeds would pass",
        "as S2_not_read_does_not_call; seeds 3 and 4: H has L.all 0.69, 0.69 and U.all "
        "0.46, 0.47, R has L.all 0.68, 0.68 and U.all 0.44, 0.45",
        **NOT_READ,
        step_11={
            "readings": ["S2"],
            "arms": ["R", "H"],
            "scores": {
                "R": {"L.all": [0.68, 0.68], "U.all": [0.44, 0.45]},
                "H": {"L.all": [0.69, 0.69], "U.all": [0.46, 0.47]},
            },
        },
    ),
    "edge_run_missing_two_seeds": case(
        "A26 (4): no test on two d_i: a run is missing without a cut",
        "the run N_s2 is not there; N has L.all 0.57, 0.57, 0.60",
        scores={"N": {"L.all": [0.57, 0.57, 0.60]}},
        without_runs=["N_s2"],
    ),
    "S4_calls_and_R_was_trained_again": case(
        "A26 (5): S4 is read at 2,000 steps and calls seeds 3 and 4 while R was trained "
        "again for S1 and S2; before step 11",
        "H not trained out at 2,000 steps; S4 as in S4_calls_seeds",
        **H_LATE,
    ),
    "S4_calls_and_R_was_trained_again_step_11_at_4000": case(
        "A26 (5): the same after a step 11 that made seeds 3 and 4 of R at 4,000 steps "
        "only: runs of other steps are not read as the row's",
        "as S4_calls_and_R_was_trained_again; the runs R_s3_4000, R_s4_4000, N_s3, N_s4",
        **H_LATE,
        step_11=STEP_11_OF_S4,
    ),
    "S4_calls_and_R_was_trained_again_step_11_at_2000": case(
        "A26 (5): the same after a step 11 that made seeds 3 and 4 of R at 2,000 steps, "
        "the steps of the row: five seeds",
        "as S4_calls_and_R_was_trained_again; the runs R_s3, R_s4, N_s3, N_s4",
        **H_LATE,
        step_11=dict(STEP_11_OF_S4, steps={"R": 2000}),
    ),
    "S4_pass_and_tubes_teach_more": case(
        "A26 (8): S4 passes in L while N counts above R in U: 'tubes teach more' is said "
        "beside the pass",
        "N has L.all 0.59, 0.60, 0.61 and U.all 0.44, 0.45, 0.46, with both sets of "
        "thresholds",
        scores={"N": {"L.all": [0.59, 0.60, 0.61], "U.all": [0.44, 0.45, 0.46]}},
        scores_eye6006={"L.all": [0.59, 0.60, 0.61], "U.all": [0.44, 0.45, 0.46]},
    ),
    "R_late_2D-P_is_held_against_R_at_4000": case(
        "A26 (9): R is not trained out at 2,000 steps: a comparison with 2D-P reads R at "
        "4,000 steps, as the row does, and 2D-P at 2,000",
        "R not trained out at 2,000 steps; R has K2 0.76, 0.78, 0.79 at 2,000 steps and "
        "0.79, 0.81, 0.82 at 4,000; 2D-V has K2 0.76, 0.78, 0.79 at 4,000 steps",
        trained_out={"R": "not trained out"},
        scores={"R": {"K2": [0.76, 0.78, 0.79]}},
        scores_4000={"R": {"K2": [0.79, 0.81, 0.82]}, "2D-V": {"K2": [0.76, 0.78, 0.79]}},
    ),
    "2D-P_trained_again": case(
        "A26 (9): 2D-P is not trained out at 2,000 steps and is at 4,000: a comparison "
        "with 2D-P reads its runs of 4,000 steps",
        "2D-P not trained out at 2,000 steps; at 4,000 steps it has P.large 0.62, 0.64, "
        "0.625",
        trained_out={"2D-P": "not trained out"},
        scores_4000=P_LARGE_ABOVE_R,
    ),
    "2D-P_not_trained_out_at_4000": case(
        "A26 (9): 2D-P is not trained out at 2,000 steps nor at 4,000: no row loses its "
        "word, and S4-K and S5 say that 2D-P is not trained out",
        "2D-P not trained out at 2,000 and at 4,000 steps; at 4,000 steps it has P.large "
        "0.62, 0.64, 0.625",
        trained_out={"2D-P": "not trained out"},
        trained_out_4000={"2D-P": "not trained out"},
        scores_4000=P_LARGE_ABOVE_R,
    ),
    "no_scores_json": case(
        "A26 (12): scores.json does not stand: no row can be read",
        "the base, without the file scores.json",
        without_files=["scores.json"],
    ),
    "scores_json_holds_no_runs": case(
        "A26 (12): scores.json holds no runs: no row can be read",
        "the base, with nothing under 'runs' of scores.json",
        scores_hold_no_runs=True,
    ),
    "scores_json_is_no_json": case(
        "A26 (12): scores.json cannot be read as JSON: it holds no runs",
        "the base, with a text that is no JSON in scores.json",
        no_json=["scores.json"],
    ),
    "no_test_eyes_begun_json": case(
        "A26 (12): test_eyes_begun.json does not stand: no row can be read",
        "the base, without the file test_eyes_begun.json",
        without_files=["test_eyes_begun.json"],
    ),
    "cut_7": case(
        "A26 (12): the cut is no number from 0 to 6: no row can be read",
        "the base, with cut 7 in test_eyes_begun.json",
        cut_written=7,
    ),
    "no_trained_out_json": case(
        "A26 (12) and (14): trained_out.json does not stand: a rule says what follows, "
        "every row is 'trained out: not checked', and no key holds a word of the reading",
        "the base, without the file trained_out.json",
        without_files=["trained_out.json"],
    ),
    "no_rules_json": case(
        "A26 (12): rules/rules.json does not stand: S1 and S2, which read the best rules, "
        "cannot be read; the other rows are given",
        "the base, without the file rules/rules.json",
        without_files=["rules/rules.json"],
    ),
    "cut_6_N_trained_again_would_pass": case(
        "A26 (13): cut 6 with N not trained out: three seeds of N stand at 4,000 steps and "
        "their numbers would pass S4 and the wiring half of S4-K; both are 'not decided'",
        "cut 6; N not trained out at 2,000 steps; at 4,000 steps R has L.all 0.66, 0.67, "
        "0.68 and U.all 0.44, 0.45, 0.46, N has L.all 0.61, 0.62, 0.64 and U.all 0.425, "
        "0.43, 0.45",
        cut=6,
        trained_out={"N": "not trained out"},
        scores_4000=N_WOULD_PASS_AT_4000,
    ),
    "cut_5_Z_trained_again_would_fail": case(
        "A26 (13): cut 5 with Z not trained out: three seeds of Z stand at 4,000 steps and "
        "R less Z stays in L and in U; S3 is 'not decided', not 'fail'",
        "cut 5; Z not trained out at 2,000 steps; at 4,000 steps R has L.all 0.66, 0.67, "
        "0.68 and U.all 0.44, 0.45, 0.46, Z has L.all 0.65, 0.665, 0.67 and U.all 0.43, "
        "0.445, 0.45",
        cut=5,
        trained_out={"Z": "not trained out"},
        scores_4000={
            "R": AT_4000["R"],
            "Z": {"L.all": [0.65, 0.665, 0.67], "U.all": [0.43, 0.445, 0.45]},
        },
    ),
    "cut_5_Z_trained_again_would_count": case(
        "A26 (13): the same where R less Z counts at 4,000 steps; S3 is 'not decided', "
        "not 'not decided: X was cut'",
        "cut 5; Z not trained out at 2,000 steps; at 4,000 steps R has L.all 0.66, 0.67, "
        "0.68 and U.all 0.44, 0.45, 0.46, Z has L.all 0.50, 0.52, 0.51 and U.all 0.40, "
        "0.41, 0.42",
        cut=5,
        trained_out={"Z": "not trained out"},
        scores_4000={
            "R": AT_4000["R"],
            "Z": {"L.all": [0.50, 0.52, 0.51], "U.all": [0.40, 0.41, 0.42]},
        },
    ),
    "guard_not_checked_N_five_seeds": case(
        "A26 (14): the guard 'trained out' on a row that has five seeds: the word on five "
        "seeds is the guard's word too",
        "N has the word 'not checked'; seeds 3 and 4 of R, N and 2D-V as in "
        "five_seeds_beside",
        trained_out={"N": "not checked"},
        step_11={
            "readings": ["S4-K"],
            "arms": ["R", "N", "2D-V"],
            "scores": {
                "R": R_SEEDS_3_4,
                "N": dict(
                    N_SEEDS_3_4, **{"K2": [0.72, 0.73], "K2.without_largest": [0.64, 0.65]}
                ),
                "2D-V": V_FAR_ABOVE,
            },
            "scores_eye6006": N_SEEDS_3_4_EYE6006,
        },
    ),
    "guard_not_trained_out_N_at_4000": case(
        "A26 (14): the guard's other word on S4 and S4-K: N is not trained out at 4,000 "
        "steps, the numbers of 4,000 steps would pass, and no key holds a word of the "
        "reading",
        "N not trained out at 2,000 and at 4,000 steps; at 4,000 steps the numbers of the "
        "base",
        trained_out={"N": "not trained out"},
        trained_out_4000={"N": "not trained out"},
    ),
}

if __name__ == "__main__":
    (HERE / "cases.json").write_text(json.dumps({"made_up": True, "cases": CASES}, indent=1))
    print(len(CASES), "cases")
