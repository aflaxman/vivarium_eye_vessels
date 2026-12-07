"""Writes three_d/exp2_options/pilot.json: the result of the pilot reading in full.

It takes every number from pilot/spread.json (made by spread.py) and adds the sentences.
Usage: nice -n 15 /opt/vev/bin/python -B make_pilot_json.py WRITTEN_UTC
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "pilot.json"))
SCORES = (
    "L.all",
    "L.capillary",
    "U.all",
    "U.capillary",
    "K2",
    "K2.without_largest",
    "P.lumen",
    "P.large",
    "P.capillary",
)


def r4(value: float | None) -> float | None:
    return None if value is None else round(value, 4)


def main() -> None:
    written = sys.argv[1]
    spread = json.load(open(os.path.join(HERE, "spread.json")))
    pooled = spread["1_spread_of_each_score"]["pooled_over_the_arms"]
    by_arm = spread["1_spread_of_each_score"]["by_score_and_arm"]
    rows = spread["2_the_deciding_differences"]
    seen = spread["2_seen_by_comparison"]
    eyes = spread["2_test_eyes_by_comparison"]
    see = spread["2_what_the_test_can_see"]
    moves = spread["3_from_2000_to_4000_steps"]
    limits = spread["4_limits"]

    table_1 = {}
    for score in SCORES:
        both = pooled[score]["both"]
        table_1[score] = {
            "between_seeds_score_of_a_run": r4(both["sd_between_seeds_of_the_12_volume_mean"]),
            "between_seeds_least_and_most_of_an_arm": [r4(v) for v in both["sd_between_seeds_least_and_most_of_an_arm"]],
            "between_seeds_at_2000": r4(pooled[score]["2000"]["sd_between_seeds_of_the_12_volume_mean"]),
            "between_seeds_at_4000": r4(pooled[score]["4000"]["sd_between_seeds_of_the_12_volume_mean"]),
            "between_the_two_eyes_means_of_6_scans": r4(both["sd_between_the_two_eyes_of_the_6_scan_mean"]),
            "between_scans_of_an_eye_single_volumes": r4(both["sd_between_scans_of_an_eye_single_volumes"]),
            "another_draw_of_two_eyes_and_twelve_scans_would_move_the_score_of_a_run_by": r4(
                both["component_sd_of_the_mean_over_draws_of_two_eyes_six_scans"]
            ),
            "largest_source_for_a_single_volume": both["largest_source_for_a_single_volume"],
            "largest_source_for_the_score_of_a_run": both["largest_source_for_the_score_of_a_run"],
            "by_arm_at_2000_and_4000": {
                name: r4(entry["sd_between_seeds_of_the_12_volume_mean"]) for name, entry in by_arm[score].items()
            },
        }

    table_2 = {}
    for row, content in rows.items():
        for name, entry in content["comparisons"].items():
            if any(part in name for part in ("2D-P", "own_family", "eye6006", "area_under")):
                continue
            item = table_2.setdefault(
                name, {"rows": [], "margin": entry["margin"], "bound": None, "first": entry["first"], "second": entry["second"], "score": entry["score"]}
            )
            item["rows"].append(row)
            if entry["bound"] is not None:
                item["bound"] = entry["bound"]
            for steps in (4000, 2000):
                part = entry.get(f"at_{steps}")
                look = seen[row][name].get(f"at_{steps}", {})
                if part is None:
                    continue
                cell = item.setdefault(f"at_{steps}", {})
                cell["sd_between_seeds"] = r4(part["sd"])
                cell["sd_over_margin"] = None if not entry["margin"] else round(part["sd"] / entry["margin"], 2)
                cell["size_of_the_mean_in_the_pilot_no_finding"] = r4(part["size_of_the_mean"])
                if "caught_nine_in_ten" in look:
                    cell["smallest_true_difference_caught_nine_in_ten"] = look["caught_nine_in_ten"]
                if entry["bound"] is not None:
                    which = "within" if row in ("S2x", "S4") else "stays_at_or_below"
                    key = (
                        "share_in_which_a_true_0_is_within_the_bound"
                        if which == "within"
                        else "share_in_which_a_true_0_stays_at_or_below_the_bound"
                    )
                    cell[f"share_of_sets_in_which_a_true_0_gets_its_no_({which})"] = {
                        k: round(v, 3) for k, v in look[key].items()
                    }
                if "sd_predicted_with_eyes" in look:
                    cell["sd_between_seeds_predicted_with_test_eyes"] = {k: r4(v) for k, v in look["sd_predicted_with_eyes"].items()}
                if name in eyes and f"at_{steps}" in eyes[name]:
                    e = eyes[name][f"at_{steps}"]
                    cell["another_draw_of_two_eyes_and_twelve_scans_would_move_the_mean_difference_by"] = r4(
                        e["sd_of_the_mean_over_draws_of_two_eyes_six_scans"]
                    )
                    cell["eyes_with_six_scans_for_that_to_be_a_quarter_of_the_margin"] = e[
                        "eyes_for_that_sd_to_be_a_quarter_of_the_margin"
                    ]
            if "from_2000_to_4000" in entry:
                m = entry["from_2000_to_4000"]
                item["from_2000_to_4000"] = {
                    "size_of_the_mean_move": r4(m["size_of_the_mean_move"]),
                    "sd_of_d_pooled_over_both": r4(m["sd_of_d_pooled_over_both"]),
                    "moved_by_more_than_the_pooled_sd": m["moved_by_more_than_the_pooled_sd"],
                    "moved_by_more_than_twice_the_pooled_sd": m["moved_by_more_than_twice_the_pooled_sd"],
                    "a_test_came_out_otherwise": sorted(m["tests_differ"]),
                }

    table_3 = {
        score: {
            arm: {
                "mean_move_4000_less_2000": r4(e["mean_move"]),
                "sd_between_seeds_pooled": r4(e["sd_between_seeds_pooled"]),
                "mean_move_over_pooled_sd": round(e["mean_move_over_pooled_sd"], 2),
                "sure_every_seed_the_same_way_and_mean_above_twice_the_sd_of_the_moves": bool(
                    e["every_seed_moved_the_same_way"] and e["size_of_mean_move_above_twice_the_sd_of_the_move"]
                ),
                "sd_between_seeds_at_2000": r4(e["sd_between_seeds_at_2000"]),
                "sd_between_seeds_at_4000": r4(e["sd_between_seeds_at_4000"]),
            }
            for arm, e in moves[score].items()
        }
        for score in SCORES
    }

    folder = HERE
    result = {
        "what_this_is": (
            "The frozen scores of experiment 3D-1 read as a pilot, for the options of a second 3D experiment. "
            "3D-1 decided nothing: every row has the word 'not decided: not trained out'. Nothing here says that "
            "one arm is better than another or than a rule. Every number of a test eye is pilot information from "
            "an experiment that decided nothing; sizes of differences are given without their sign. The test eyes "
            "6007 and 6008 are spent."
        ),
        "written": written,
        "result_file": os.path.join(folder, "what_a_successor_must_see.md"),
        "folder": folder,
        "read": [
            "three_d/exp1/protocol/protocol.md (sections 1, 2.1 to 2.3, 3.2 to 3.7, 4, 5, 6), addendum_1.md (A.8 to A.17, C, D, E), addendum_2.md (head, 1 to 5)",
            "three_d/exp1/protocol/power_of_the_rule.py (read; a byte copy ran)",
            "three_d/exp1/DISCLOSURES.md (25 items)",
            "three_d/exp1/reading/records/FORMAT.md",
            "three_d/exp1/report_printed_0248.txt",
            "the names of the top-level keys of three_d/exp2_options/dynamics.json, to give this file a like form; nothing else of it",
            "three_d/exp1/harness/runs: scores.json, rules/rules.json, makings/making_1.json, trained_out.json, test_eyes_begun.json, queue_start.json, and record.json of the 50 runs (thresholds, scores on the threshold field, seconds)",
        ],
        "not_read": [
            "COORDINATOR.md, SILENCES.md, the harness's code and README, the volume maker, the gate's files, scores_second.json, freeze.json, queue.log, log.jsonl, the plan and the truth specification: not needed for this reading, and not opened for lack of time",
            "everything that is closed: no file of a test eye, no answers of a network, no trial run, no real data, nothing under exp1/report",
        ],
        "nothing_was_trained_scored_or_evaluated": True,
        "in_three_sentences": (
            "For the lumen scores of 3D-1 the scan (each one another draw of the depth physics) is by far the largest "
            "source of spread, with the eye and the seed behind it, while for artery against vein (K2) the seed is by far "
            "the largest, at 0.08 against margins of 0.02 and 0.05. The test as written cannot see a difference of "
            "the size of its margin nine times in ten with any number of seeds (one half at best), needs about 1.1 "
            "to 1.6 margins where the spread is below half a margin and about three spreads where it is larger, and "
            "gives its 'no' at the bound 0.02 only where the spread between seeds is at most 0.006 to 0.0075. So "
            "with spreads like the pilot's a successor could not decide S4-K or the fail of S5 at any number of "
            "seeds, and S4, the fails of S1 and S3 and the 'nothing bought' of S2x only at the low end of those "
            "spreads, whether or not its arms are trained out."
        ),
        "the_five_things_a_designer_must_know": [
            (
                "Where the spread comes from (measured, pooled over the arms): in L and U a single volume moves by "
                "0.05 to 0.07 between the scans of one eye, the two eyes differ by 0.017 to 0.039, and the score of "
                "a run moves by 0.006 to 0.013 between seeds; in K2 the seed moves the score by 0.08 and scans and "
                "eyes by 0.02 to 0.03. The rule of 3D-1 reads the seeds alone: another draw of two eyes and twelve "
                "scans would move a lumen score of a run by 0.015 to 0.028, two to three times the seed."
            ),
            (
                "The test 'counts at +m' asks that the mean lies above the margin and above twice the spread of the "
                "d_i and that every d_i is above 0. A true difference of exactly the margin counts in half of the "
                "sets at best with 3, 5, 10 or 20 seeds. Nine times in ten it catches 1.08, 1.16, 1.24, 1.64 and "
                "3.22 margins at a spread of 0.1, 0.2, 0.3, 0.5 and 1.0 margins with three seeds; ten seeds give "
                "1.06, 1.10, 1.14, 1.38 and 2.72. Seeds beyond ten buy almost nothing, and more test eyes hardly "
                "change the spread that the test reads."
            ),
            (
                "A 'no' is as hard as a 'yes': a true difference of 0 is called 'stays at or below b' nine times in "
                "ten only where the spread between seeds is at most 0.31 b (three seeds) to 0.38 b (twenty), and "
                "'within b of 0' at most 0.28 b to 0.35 b. At the bound 0.02 that is 0.0056 to 0.0075; of the 16 "
                "spreads in L and U that such a 'no' reads in the pilot, 13 lie above 0.006. Above 0.4 b more seeds "
                "make a 'no' rarer."
            ),
            (
                "The length of training is not settled by the loss: from 2,000 to 4,000 steps K2 moved by 0.04 to "
                "0.21 in every arm (five up, one down) and its spread between seeds was still 0.005 to 0.146 at "
                "4,000 steps; L and U moved by 0.0015 to 0.017, in 7 of 20 cases surely, which is up to a third of "
                "the margin 0.05 and more than four fifths of 0.02. Of the 27 differences that a word reads, 11 "
                "moved by more than their spread, 4 by more than twice it, and in 4 a test came out otherwise."
            ),
            (
                "What limited 3D-1 besides the guard: two test eyes (one degree of freedom for how eyes differ) "
                "and twelve scans that no rule reads; 32 vessel runs for K2 (8 artery and 6 vein in eye 6007, 10 "
                "and 8 in eye 6008; the largest vein run of eye 6007 holds 45.8 % of its vein voxels), though it "
                "was the seed and not the 32 vessels that made K2 unreadable; thresholds on a grid of 0.05 from one "
                "field (P large at 0.90 or 0.95 in 21 of 42 runs, one at the end of the grid; another threshold "
                "field moved arm N's P large by up to 0.016 and its U by up to 0.0065); margins that sit where the "
                "differences are (9 of 23 pilot differences smaller than their margin, 3 within a fifth of it). No "
                "score was no number in any of the 732 entries of a volume."
            ),
        ],
        "words": {
            "spread": "a standard deviation with n - 1",
            "score_of_a_run": "the mean over the 12 main test volumes (two eyes, six scans each)",
            "scan": "in the test family every scan is another draw of the depth physics, so 'between scans' is physics and noise together",
            "caught_nine_in_ten": "as protocol/power_of_the_rule.py finds it: 200,000 sets of normal draws, generator [20261205, n]; the normal form is assumed",
            "measured": "a number of a frozen record",
            "by_the_draws": "a number of that simulation",
        },
        "1_the_spread_of_each_score": {
            "source": "pilot/spread.json -> 1_spread_of_each_score; root mean square over the arms (11 groups of three seeds for L and U, 14 for K2 and P)",
            "table": table_1,
            "a_third_eye_for_arm_H_spread_between_eyes_6006_6007_6008": {
                k: r4(v) for k, v in limits["a_third_eye_in_the_held_family"]["H_sd_between_three_eyes"].items()
            },
            "which_is_the_larger_source": (
                "For a single volume, by the parts of the variance: in L and U the scan (0.051 to 0.066) far above the eye "
                "(0.005 to 0.030) and the seed (0.005 to 0.013), the eye ahead of the seed in three of the four scores and "
                "level with it in L capillary. In P: scan (0.014 to 0.017), seed (0.005 to 0.013), eye (0.0001 to 0.010). "
                "In K2: seed (0.080 to 0.084), eye (0.024 to 0.027), scan (0.015 to 0.016). The part of the eyes rests on "
                "two eyes and could be several times smaller or larger."
            ),
        },
        "2_the_deciding_differences": {
            "source": "making_1.json (d, mean, sd, margin, bound) and pilot/spread.json -> 2_seen_by_comparison, 2_test_eyes_by_comparison",
            "what_the_test_can_see": {
                "share_that_counts_when_the_true_difference_is_the_margin": see[
                    "share_that_counts_when_the_true_difference_is_the_margin"
                ],
                "smallest_true_difference_caught_nine_in_ten_over_margin": see[
                    "smallest_true_difference_caught_nine_in_ten_over_margin"
                ],
                "largest_spread_over_margin_at_which_k_margins_count_nine_in_ten": see[
                    "largest_spread_over_margin_at_which_k_margins_count_nine_in_ten"
                ],
                "largest_spread_over_bound_at_which_a_true_0_stays_at_or_below_the_bound_nine_in_ten": see[
                    "largest_spread_over_bound_at_which_a_true_0_stays_at_or_below_the_bound_nine_in_ten"
                ],
                "largest_spread_over_bound_at_which_a_true_0_is_within_the_bound_nine_in_ten": see[
                    "largest_spread_over_bound_at_which_a_true_0_is_within_the_bound_nine_in_ten"
                ],
                "a_spread_from_n_seeds_is_known_within": see["a_spread_from_n_seeds_is_known_within"],
                "helper_checked": see["helper_checked"],
            },
            "by_comparison": table_2,
            "how_many_seeds": (
                "For a difference of the size of the margin: no number of seeds. For 1.25 margins the spread may be "
                "at most 0.31 margins with three seeds, 0.38 with five, 0.45 with ten, 0.47 with twenty. At the "
                "margin 0.05 (0.0155 with three seeds) 12 of the 14 differences in L and U meet that at 4,000 steps "
                "and 11 of 14 at 2,000; all with ten seeds. At the margin 0.02 (0.0062, 0.0075, 0.0089, 0.0094): R "
                "less N in L (0.0072, 0.0082) needs five to ten seeds; R less N in U (0.0032, 0.0161) and P large "
                "(0.0052, 0.0151) are met with three seeds by one of their two spreads and with no number by the "
                "other; K2 (spreads of 1.8 to 5.7 margins) is met by no number of seeds."
            ),
            "how_many_test_eyes": (
                "For the test as written more test eyes help little: most of the spread between seeds is the part "
                "of a seed that is the same on every eye (R less the rule in L all: 0.0071 with two eyes, 0.0066 "
                "with four, 0.0061 with eyes without end; R less N in K2: 0.1448, 0.1445, 0.1441). For what the test "
                "does not see they are the whole matter: another draw of two eyes and twelve scans would move the "
                "mean difference by 0.009 to 0.017 for R less the best rule, 0.020 to 0.032 for H less R, 0.005 to "
                "0.012 for R less N in L and U, 0.002 to 0.004 on the P labels. By these rough parts, 1 to 13 eyes "
                "with six scans each would bring that to a quarter of the margin in L, U and P; for K2 it is not "
                "known (1 to 101). Two eyes cannot say how much eyes differ."
            ),
            "what_a_seed_costs": (
                "record.json -> seconds: a 3D training took 532 to 693 s for 2,000 steps (18 runs), 1,111 to 1,367 s "
                "for 4,000 (16 runs), 2,158 to 2,479 s for 8,000 (5 runs). Ten seeds of five 3D arms are 50 "
                "trainings: 15 to 19 hours at 4,000 steps, 30 to 34 hours at 8,000 (arithmetic)."
            ),
        },
        "3_from_2000_to_4000_steps": {
            "source": "pilot/spread.json -> 3_from_2000_to_4000_steps, 3_moves_of_the_differences_counted",
            "each_score_of_an_arm": table_3,
            "the_differences_counted": spread["3_moves_of_the_differences_counted"],
            "said": (
                "L and U moved by 0.0015 to 0.017 (7 of 20 cases sure, +0.0075 to +0.017; three moves down, none "
                "sure). K2 moved by 0.04 to 0.21 in every arm. P lumen and P capillary moved by 0.007 or less, P "
                "large by up to 0.030 with either sign, none sure. Of the 27 differences that a word reads 11 moved "
                "by more than their pooled spread (about 22 % would by chance) and 4 by more than twice (1.4 % by "
                "chance); in 4 a test came out otherwise (X less Z in U, R less N in U, R less 2D-V in both forms "
                "of K2). Which arm stands higher is not said."
            ),
        },
        "4_what_limited_3D_1_besides_the_guard": {
            "two_test_eyes": "one degree of freedom; inside a run the two eyes differ by a spread of 0.017 (L all) to 0.039 (U capillary), 0.029 to 0.034 in K2, 0.004 to 0.012 in P",
            "twelve_scans": "a single volume's L or U moves by 0.05 to 0.07 between the scans of an eye; no rule reads it",
            "runs_of_vessel_that_K_reads": limits["runs_of_vessel_that_K_reads"],
            "runs_in_both_test_eyes": limits["runs_in_both_test_eyes"],
            "K2": "between seeds 0.081, between scans of an eye 0.024, between the two eyes 0.029: the seed, not the 32 vessels, made K2 unreadable; the vessels limit how far a word could carry",
            "thresholds_of_the_three_seeds": limits["thresholds_of_the_three_seeds"],
            "thresholds_at_0.90_or_above_of_runs": limits["thresholds_at_0.90_or_above"],
            "thresholds_at_an_end_of_the_grid": limits["thresholds_at_an_end_of_the_grid"],
            "arm_N_scored_with_two_sets_of_thresholds": limits["arm_N_scored_with_two_sets_of_thresholds"],
            "scores_without_a_number": {
                "entries_of_a_volume_read": limits["scores_without_a_number"]["volume_entries_read"],
                "parts_read": limits["scores_without_a_number"]["parts_read"],
                "without_a_number": limits["scores_without_a_number"]["by_score"],
                "in_the_rules": limits["scores_without_a_number"]["rules"],
                "absent_by_design": limits["scores_without_a_number"]["absent_keys_by_score_and_arm"],
                "said": "none: no score was no number in any volume",
            },
            "trained_out": limits["trained_out"],
        },
        "5_rows_a_successor_could_not_decide": {
            "condition": "with spreads between seeds like the pilot's and the test of section 5 as it is written, trained out or not",
            "S4-K": "not decidable at any number of seeds: differences in K2 spread by 0.052 to 0.178; the wiring pass needs a true difference of 0.29 to 0.57 with three seeds (0.24 to 0.47 with twenty), its fail a spread of at most 0.0075 (the pilot's is 12 to 24 times that); the depth half needs 0.17 to 0.37 (0.14 to 0.30 with twenty)",
            "S5": "the fail is not reachable (K2 would have to stay at or below +0.02: a true 0 does in 6 to 9 % of sets of three seeds); the pass is, on the P labels (0.022 to 0.049 seen with three seeds)",
            "S4": "within reach only at the low end: margin and bound are 0.02, the spreads 0.0032 to 0.0161; pass needs 0.023 to 0.052; a true 0 is called 'within' in 73, 62, 100 and 16 % of sets of three seeds; the pilot's two differences had sizes of 0.011 and 0.022",
            "S2x": "'bought nothing' hardly reachable (a true 0 is 'within' in 20 to 61 % of sets of three seeds); 'counts at +0.05' sees 0.057 to 0.062",
            "S3": "the fail only at the low end (a true 0 stays in 35, 89, 100 and 39 % of sets of three seeds); the pass sees 0.052 to 0.065",
            "S1": "a pass is decidable (four differences of 0.053 to 0.073 or more); the fail hangs on the spread (a true 0 stays in 83 and 79 % of sets in L, 96 and 27 % in U)",
            "S2": "decidable, unless the true difference lies near 0.05, where margin and bound meet",
            "in_one_sentence": "every word that hangs on K2 and every 'no' at the bound 0.02 was out of reach in 3D-1 whether or not its arms were trained out, and would be again; the passes at the margin 0.05 are within reach where the true difference is at least about 0.055 to 0.075",
            "judgement_not_a_rule": "what brings the rows within reach is not more seeds of the same test but a change of the rule, fixed before training: a test on the error of the mean in place of the spread; units that are each the mean of several trainings; margins and bounds set from these spreads before any new score is seen; a score for artery against vein whose spread between seeds is known beforehand; more eyes and more scans in the test if a word is to hold beyond the eyes read",
        },
        "not_known": [
            "The spread between seeds of an arm that is trained out: every spread here is of arms at 2,000 or 4,000 steps, most of them not trained out by the guard.",
            "Any spread of one difference better than within a factor of 0.58 to 4.4 (three seeds, 90 %, normal form assumed).",
            "How much eyes differ: two test eyes are one degree of freedom; a third eye exists for arm H alone.",
            "Whether the spread of K2 between seeds falls with longer training: from 2,000 to 4,000 steps it fell in three arms and rose in three.",
            "Whether the d_i are normal, which the power numbers assume.",
            "The spreads on eyes of the package's capillary code, on another grid, network or test family: the pilot is of eight prototype eyes and one small network.",
            "The number of pixels that K2 counts in each test eye: not in the scores.",
            "Which length of training is enough: the pilot says only that a rule on the loss does not settle it.",
        ],
        "for_the_coordinator": [
            "The guard was not the only thing between 3D-1 and its words. By the form of the test, S4-K and the fail of S5 could not have been earned at the spreads measured, and most 'no' words at the bound 0.02 neither. A successor that only trains longer may end undecided again in those rows.",
            "The margins 0.02 and 0.05 came from a 2D harness whose rows moved by 0.002 to 0.003 between seeds (protocol, section 5). The 3D spreads of the pilot are 0.003 to 0.022 for differences in L, U and P and 0.05 to 0.18 in K2. A successor's protocol can now set margins, bounds and the form of its test from measured spreads, before any of its own scores exists.",
            "K2 needs a decision of its own: keep it out of the deciding rows, or first show (on eyes that are not a test) that its spread between seeds can be brought near 0.01 to 0.03.",
            "The scan is the largest source of spread in the lumen scores and scans cost no training: more test scans and more test eyes are the cheap part of a successor, but the rule has to read them (a spread over test volumes or eyes), or they change no word.",
            "The threshold of P large ran to the end of its grid (0.95) in one run and stood at 0.90 in twenty more: a successor's grid should reach further, or the answer be scored without a threshold.",
            "The rule for a score that is no number (addendum 2, 1.5) never acted: no such score in 732 entries.",
            "Eyes 6007 and 6008 are spent as test eyes; their per-volume scores are now the best measure of spread there is, so they could serve a successor as threshold or development eyes, as the brief allows.",
            "pilot/spread.json holds the d_i of every comparison with their signs, as making_1.json has them, because the spreads are made from them. No sentence of the text reads a sign of a difference between two arms; the moves of section 3.1 are of one arm against itself.",
            "Every spread of one difference rests on three seeds. The options should plan with ranges (the tables give both numbers of steps), not with one number.",
            "COORDINATOR.md, SILENCES.md, the harness's code and queue.log were not opened for this reading; the times of the trainings are from record.json -> seconds and agree with the brief's to a few seconds.",
            "The script took about five minutes at nice 15 and ran twice (03:41 to 03:46 and 03:49 to 03:55 UTC); the numbers that both runs hold are the same. The folder holds 1.2 MB.",
        ],
        "refused_by_a_safeguard": "Nothing was refused.",
        "files": [
            os.path.join(folder, "what_a_successor_must_see.md"),
            os.path.join(folder, "spread.py"),
            os.path.join(folder, "spread.json"),
            os.path.join(folder, "power_of_the_rule_copy.py"),
            os.path.join(folder, "make_pilot_json.py"),
            os.path.join(folder, "spread_first_run.json"),
            os.path.join(folder, "spread_run.log"),
            OUT,
        ],
    }
    with open(OUT, "w") as handle:
        handle.write(json.dumps(result, indent=1) + "\n")
    print("written", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
