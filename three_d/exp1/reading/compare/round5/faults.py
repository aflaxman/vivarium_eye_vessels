"""Planted faults: each is one change of the text of a making, of a kind that a tired
maker makes. A fault is tried on every made-up case, in a copy of the making that lives
in memory only; no file of a making is changed.

    faults.py a          # the faults of making A that are not tried yet; b likewise
    faults.py a --again  # every fault of making A anew

A fault is noticed by a case when the changed making gives another word or another
number there than the making as it stands (by the rule of the harness: words the same,
numbers to 1e-9). ``by_the_answer`` says whether the answer by construction of a case
notices it too, without the other making. What was found is kept in ``faults.json``,
fault by fault, so that a run that a time limit ends is taken up again.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from typing import Any

import tools

sys.dont_write_bytecode = True
FOUND = tools.HERE / "faults.json"
Fault = tuple[str, str, Any, Any]

COUNTS = "    return all(x > 0 for x in d) and mean > m and mean > 0 and mean * mean > 4 * variance"
STAYS = (
    "    return all(x <= b for x in d) and b - mean >= 0 and 4 * variance <= (b - mean) ** 2"
)
WITHIN = "        small = b - abs(mean) >= 0 and 4 * variance <= (b - abs(mean)) ** 2"
BETWEEN = "        between = all(-b < x < b for x in d)"

# (name, the kind of fault, old text, new text); old and new may be lists of the same length
FAULTS_A: list[Fault] = [
    (
        "a01",
        "loose: a mean at its margin counts",
        COUNTS,
        COUNTS.replace("mean > m", "mean >= m"),
    ),
    ("a02", "loose: a d_i of exactly 0 counts", COUNTS, COUNTS.replace("x > 0", "x >= 0")),
    (
        "a03",
        "loose: a mean at twice the standard deviation counts",
        COUNTS,
        COUNTS.replace("mean * mean > 4", "mean * mean >= 4"),
    ),
    ("a04", "strict: a d_i at b does not stay", STAYS, STAYS.replace("x <= b", "x < b")),
    (
        "a05",
        "n for n - 1 in the standard deviation",
        "variance = sum(((one - mean) ** 2 for one in numbers), Fraction(0)) / (len(d) - 1)",
        "variance = sum(((one - mean) ** 2 for one in numbers), Fraction(0)) / len(d)",
    ),
    (
        "a06",
        "'both' for 'either' in the pass of S4",
        "    if of_l.counts or of_u.counts:",
        "    if of_l.counts and of_u.counts:",
    ),
    (
        "a07",
        "'either' for 'both' in the fail of S4",
        "    if within_of(of_l, other) and within_of(of_u, other):",
        "    if within_of(of_l, other) or within_of(of_u, other):",
    ),
    (
        "a08",
        "'either' for 'both' in the fail of S3",
        '    if all(c[f"R-Z.{score}.all"].stays for score in LUMEN_SCORES):',
        '    if any(c[f"R-Z.{score}.all"].stays for score in LUMEN_SCORES):',
    ),
    (
        "a09",
        "the pass of S3 without 'both in that one score'",
        '    return [s for s in LUMEN_SCORES if c[f"R-Z.{s}.all"].counts and c[f"X-Z.{s}.all"].counts]',
        '    return [s for s in LUMEN_SCORES if c[f"R-Z.{s}.all"].counts and any(c[f"X-Z.{t}.all"].counts for t in LUMEN_SCORES)]',
    ),
    (
        "a10",
        "a guard left out: an arm without its twin is given a word",
        '    if any(word not in ("trained out", "not trained out") for word in asked):',
        "    if False:",
    ),
    (
        "a11",
        "a guard left out: not trained out at 4,000 steps and given a word",
        '    elif steps == STEPS_OF_THE_TWIN and "not trained out" in at_4000:',
        "    elif False:",
    ),
    (
        "a12",
        "a guard left out: the wiring half reads K2 with the largest vessel only",
        '    wiring = [c[f"R-N.{form}"] for form in K2_FORMS]',
        '    wiring = [c[f"R-N.{form}"] for form in K2_FORMS[:1]]',
    ),
    (
        "a13",
        "a guard left out: the depth half reads K2 with the largest vessel only",
        '    depth = [c[f"R-2D-V.{form}"] for form in K2_FORMS]',
        '    depth = [c[f"R-2D-V.{form}"] for form in K2_FORMS[:1]]',
    ),
    (
        "a14",
        "a guard left out: the pass of S5 reads K2 with the largest vessel only",
        '    if all(c[f"R-2D-V.{form}"].counts for form in K2_FORMS):',
        '    if all(c[f"R-2D-V.{form}"].counts for form in K2_FORMS[:1]):',
    ),
    (
        "a15",
        "a margin of the neighbouring row: S4 counts at +0.05",
        '            f"{score}.all",\n            TWO_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "within",\n            True,',
        '            f"{score}.all",\n            FIVE_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "within",\n            True,',
    ),
    (
        "a16",
        "a bound of the neighbouring row: S1 stays at or below 0.05",
        "            number,\n            FIVE_HUNDREDTHS,\n            TWO_HUNDREDTHS,",
        "            number,\n            FIVE_HUNDREDTHS,\n            FIVE_HUNDREDTHS,",
    ),
    (
        "a17",
        "a bound of the neighbouring row: S2 stays at or below 0.02",
        '            f"{score}.all",\n            FIVE_HUNDREDTHS,\n            FIVE_HUNDREDTHS,\n            "stays",',
        '            f"{score}.all",\n            FIVE_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "stays",',
    ),
    (
        "a18",
        "a margin of the neighbouring half: the wiring half counts at +0.02",
        "            form,\n            FIVE_HUNDREDTHS,",
        "            form,\n            TWO_HUNDREDTHS,",
    ),
    (
        "a19",
        "a margin of the neighbouring row: S5 counts at +0.05",
        '            score,\n            TWO_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "stays",\n            True,',
        '            score,\n            FIVE_HUNDREDTHS,\n            TWO_HUNDREDTHS,\n            "stays",\n            True,',
    ),
    (
        "a20",
        "the wrong scorer: the second scorer's file is read",
        'held = as_dict(loaded(runs / "scores.json"))',
        'held = as_dict(loaded(runs / "scores_second.json"))',
    ),
    (
        "a21",
        "the rate e not read: 'shortcut' with every pass",
        '    return all(c[f"Z-{arm}.e.{mark}"].counts for mark in marks for arm in ("X", "R"))',
        "    return True",
    ),
    (
        "a22",
        "the rate e not read on the U marks where the pass was earned in U",
        '    marks = ["L"] + (["U"] if "U" in earned else [])',
        '    marks = ["L"]',
    ),
    (
        "a23",
        "the rate e read against X alone",
        '    return all(c[f"Z-{arm}.e.{mark}"].counts for mark in marks for arm in ("X", "R"))',
        '    return all(c[f"Z-{arm}.e.{mark}"].counts for mark in marks for arm in ("X",))',
    ),
    (
        "a24",
        "seeds called without the spread above half the margin",
        "                if 4 * variance > one.margin * one.margin and part not in called_by:",
        "                if part not in called_by:",
    ),
    (
        "a25",
        "seeds called by the spread of a difference that is decided",
        "            if three[one.name].not_decided and variance is not None:",
        "            if variance is not None:",
    ),
    (
        "a26",
        "seeds called by a difference that calls none (the rate e, 2D-P beside)",
        "            if not one.calls or (one.half is not None and one.half != part):",
        "            if one.half is not None and one.half != part:",
    ),
    (
        "a27",
        "a cut arm given a word: S3 after the cut of seeds 1 and 2 of Z",
        "    if about.seeds_cut:\n        return NOT_DECIDED\n    if pass_earned_of_s3",
        "    if pass_earned_of_s3",
    ),
    (
        "a28",
        "a cut arm given a word: S4 after the cut of seeds 1 and 2 of N",
        "    if about.seeds_cut:\n        return NOT_DECIDED\n    of_l, of_u =",
        "    of_l, of_u =",
    ),
    (
        "a29",
        "a cut arm given a word: the wiring half after the cut of seeds 1 and 2 of N",
        "    wiring_is_read = not about.seeds_cut",
        "    wiring_is_read = True",
    ),
    (
        "a30",
        "'not decided: X was cut' not said",
        '    if about.x_cut and any(c[f"R-Z.{score}.all"].counts for score in LUMEN_SCORES):',
        "    if False:",
    ),
    (
        "a31",
        "the capillary row not read in the pass of S1",
        '    if all(c[f"R-rule.{number}"].counts for number in S1_NUMBERS):',
        '    if all(c[f"R-rule.{number}"].counts for number in ("L.all", "U.all")):',
    ),
    (
        "a32",
        "the fail of S1 without 'H counts' (something to learn)",
        '        if c[f"R-rule.{score}.all"].stays and c[f"H-rule.{score}.all"].counts\n',
        '        if c[f"R-rule.{score}.all"].stays\n',
    ),
    (
        "a33",
        "the pass of S2 without the ceiling",
        '    if all(c[f"H-R.{score}.all"].stays and ceiling_of_s2(c, score) for score in LUMEN_SCORES):',
        '    if all(c[f"H-R.{score}.all"].stays for score in LUMEN_SCORES):',
    ),
    (
        "a34",
        "the tie of S2 turned to 'fail': counts without a ceiling fails",
        '        and (ceiling_of_s2(c, score) or other == "S2_fail_without_ceiling")',
        "        and True",
    ),
    (
        "a35",
        "the tie of 'within' turned: the ends are within",
        BETWEEN,
        BETWEEN.replace("<", "<="),
    ),
    (
        "a36",
        "the tie of 'within' turned: the size of the sum",
        WITHIN,
        "        small = b - mean >= 0 and 4 * variance <= (b - mean) ** 2",
    ),
    (
        "a37",
        "the tie of S5 turned: the fail reads K2 in its first form",
        '    forms = K2_FORMS[:1] if other == "S5_fail_K2_first_form" else K2_FORMS',
        "    forms = K2_FORMS[:1]",
    ),
    (
        "a38",
        "'either' for 'both' in the fail of the depth half",
        "    elif all(one.counts_below for one in depth):",
        "    elif any(one.counts_below for one in depth):",
    ),
    (
        "a39",
        "A26 (1): a row that fails by the other reading of a place calls seeds",
        '    if any(one["word"] == FAIL for one in other_readings(row, three, word_on_three, about)):\n        return []\n',
        "",
    ),
    (
        "a40",
        "A26 (2): a half that did not call takes its word from five seeds",
        "            found[half] = word if word == on_three[half] else NOT_DECIDED",
        "            found[half] = word",
    ),
    (
        "a41",
        "A26 (2): a half that did not call keeps its word of three seeds whatever five say",
        "            found[half] = word if word == on_three[half] else NOT_DECIDED",
        "            found[half] = on_three[half]",
    ),
    (
        "a42",
        "A26 (3): a score of S2 that is not read calls seeds",
        '            if row == "S2" and not ceiling_of_s2(three, one.score.split(".")[0]):\n                continue\n',
        "",
    ),
    (
        "a43",
        "A26 (4): a test on two d_i",
        "    whole = mean is not None and variance is not None and len(d) == len(seeds)",
        "    whole = mean is not None and variance is not None",
    ),
    (
        "a44",
        "A26 (19 (b)): a test on three d_i where five seeds are asked",
        "    whole = mean is not None and variance is not None and len(d) == len(seeds)",
        "    whole = mean is not None and variance is not None and len(d) >= 3",
    ),
    (
        "a45",
        "A26 (8): 'tubes teach more' not said beside a pass",
        '        "tubes_teach_more": any(c[f"R-N.{score}.all"].counts_below for score in LUMEN_SCORES),',
        '        "tubes_teach_more": word != PASS and any(c[f"R-N.{score}.all"].counts_below for score in LUMEN_SCORES),',
    ),
    (
        "a46",
        "A26 (9): 2D-P read at 2,000 steps where it was trained again",
        '        late = self.trained_out_word("2D-P", STEPS) == "not trained out"',
        "        late = False",
    ),
    (
        "a47",
        "A26 (13): seeds called after a cut of seeds 1 and 2",
        "    if about.seeds_cut:\n        return []\n",
        "",
    ),
    (
        "a48",
        "A26 (14): a half of S4-K holds a word of the reading under the guard",
        '        "wiring": about.guard or halves["wiring"],',
        '        "wiring": halves["wiring"],',
    ),
    (
        "a49",
        "A26 (17): seeds 3 and 4 taken at other steps where the row's are not there",
        "        held = self.runs_of_step_11 if seed in SEEDS_OF_STEP_11 else self.runs\n",
        "        held = self.runs_of_step_11 if seed in SEEDS_OF_STEP_11 else self.runs\n"
        "        if seed in SEEDS_OF_STEP_11 and name not in held:\n"
        '            name = f"{arm}_s{seed}_4000" if steps == STEPS else f"{arm}_s{seed}"\n',
    ),
    (
        "a50",
        "A26 (17): seeds 3 and 4 taken at 4,000 steps wherever the arm was trained again",
        "        held = self.runs_of_step_11 if seed in SEEDS_OF_STEP_11 else self.runs\n",
        "        held = self.runs_of_step_11 if seed in SEEDS_OF_STEP_11 else self.runs\n"
        '        if seed in SEEDS_OF_STEP_11 and f"{arm}_s0_4000" in self.runs:\n'
        '            name = f"{arm}_s{seed}_4000"\n',
    ),
    (
        "a51",
        "A26 (19 (c)): a truth value taken as a number of cuts",
        "        whole = isinstance(cut, int) and not isinstance(cut, bool)",
        "        whole = isinstance(cut, int)",
    ),
    (
        "a52",
        "A26 (19 (c)): a cut written 3.0 taken as cut 3",
        "        whole = isinstance(cut, int) and not isinstance(cut, bool)",
        "        whole = isinstance(cut, (int, float)) and not isinstance(cut, bool)",
    ),
    (
        "a53",
        "A26 (20 (a)): the runs of 2,000 steps of 2D-P read where those of 4,000 are not there",
        "        return STEPS_OF_THE_TWIN if late else STEPS",
        '        return STEPS_OF_THE_TWIN if late and "2D-P_s0_4000" in self.runs else STEPS',
    ),
    (
        "a54",
        "A26 (12, 20 (b)): a row whose best rule is not named is read all the same",
        "            self.score_of_the_best_rule(number) is None\n            for number in TABLE[row].numbers_of_the_rules\n",
        "            self.score_of_the_best_rule(number) is None\n            for number in ()\n",
    ),
    (
        "a55",
        "'not decided' of a difference that counts at -m",
        "    not_decided = not (counts or below or no)",
        "    not_decided = not (counts or no)",
    ),
    (
        "a56",
        "what a 'no' would have caught given beside a difference that counts",
        "    if whole and variance is not None and not counts:",
        "    if whole and variance is not None:",
    ),
    (
        "a57",
        "a word from five seeds for a row that did not call",
        "    trained = called and five is not None",
        "    trained = five is not None",
    ),
    (
        "a58",
        "the arms of a reading, for seeds 3 and 4, cut to two",
        '            "arms": list(table.arms) if called else [],',
        '            "arms": list(table.arms[:2]) if called else [],',
    ),
    (
        "a59",
        "a guard left out: a row read at 2,000 steps though an arm is not trained out",
        '    steps = STEPS_OF_THE_TWIN if "not trained out" in at_2000 else STEPS',
        "    steps = STEPS",
    ),
    (
        "a60",
        "'all four' for 'at least one of the four' in the pass of S5",
        "    if passes_of_s5(c):",
        "    if len(passes_of_s5(c)) == len(LABELS) + 1:",
    ),
    (
        "a61",
        "'any' for 'every one of the four' in the fail of S5",
        "    if len(stays_of_s5(c, other)) == len(LABELS) + 1:",
        "    if stays_of_s5(c, other):",
    ),
    (
        "a62",
        "'either' for 'both' in the fail of the wiring half",
        "    elif wiring_is_read and all(one.stays for one in wiring):",
        "    elif wiring_is_read and any(one.stays for one in wiring):",
    ),
    (
        "a63",
        "'either' for 'both' in the pass of S2",
        '    if all(c[f"H-R.{score}.all"].stays and ceiling_of_s2(c, score) for score in LUMEN_SCORES):',
        '    if any(c[f"H-R.{score}.all"].stays and ceiling_of_s2(c, score) for score in LUMEN_SCORES):',
    ),
    (
        "a64",
        "'both' for 'either' in the sentence of S2x on one fixed physics",
        '            "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43",\n            bool(extra["counts_in"]),',
        '            "S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43",\n            extra["counts_in"] == list(LUMEN_SCORES),',
    ),
    (
        "a65",
        "'either' for 'both' in the sentence of S2x on random physics",
        '            extra["within_in"] == list(LUMEN_SCORES),',
        '            bool(extra["within_in"]),',
    ),
    (
        "a66",
        "a fail read off the mean without its spread",
        STAYS,
        "    return all(x <= b for x in d) and mean <= b",
    ),
    (
        "a67",
        "once the standard deviation for twice",
        COUNTS,
        COUNTS.replace("mean * mean > 4 * variance", "mean * mean > variance"),
    ),
    (
        "a68",
        "the rows: a mean of exactly 0 disagrees",
        "        disagree = any(one is not None and mean * one < 0 for one in means)",
        "        disagree = any(one is not None and one != mean and mean * one <= 0 for one in means)",
    ),
    (
        "a69",
        "a word of the guard carries the sentences of a word",
        "        if applies and (always or about.guard is None):",
        "        if applies:",
    ),
    (
        "a70",
        "the word with the thresholds of eye 6006 read from the row's own thresholds",
        '    with_eye_6006 = about.guard or word_of_s4(c, about, ending=".eye6006")',
        "    with_eye_6006 = about.guard or word_of_s4(c, about)",
    ),
]

FAULTS_A += [
    (
        "a71",
        "the fail of S1 read in L alone",
        '        for score in LUMEN_SCORES\n        if c[f"R-rule.{score}.all"].stays and c[f"H-rule.{score}.all"].counts\n',
        '        for score in LUMEN_SCORES[:1]\n        if c[f"R-rule.{score}.all"].stays and c[f"H-rule.{score}.all"].counts\n',
    ),
    (
        "a72",
        "'nothing to learn' read in L alone",
        '        for score in LUMEN_SCORES\n        if c[f"R-rule.{score}.all"].stays and not c[f"H-rule.{score}.all"].counts\n',
        '        for score in LUMEN_SCORES[:1]\n        if c[f"R-rule.{score}.all"].stays and not c[f"H-rule.{score}.all"].counts\n',
    ),
]

FAULTS_B: list[Fault] = [
    (
        "b01",
        "loose: a mean at its margin counts",
        COUNTS,
        COUNTS.replace("mean > m", "mean >= m"),
    ),
    ("b02", "loose: a d_i of exactly 0 counts", COUNTS, COUNTS.replace("x > 0", "x >= 0")),
    (
        "b03",
        "loose: a mean at twice the standard deviation counts",
        COUNTS,
        COUNTS.replace("mean * mean > 4", "mean * mean >= 4"),
    ),
    ("b04", "strict: a d_i at b does not stay", STAYS, STAYS.replace("x <= b", "x < b")),
    (
        "b05",
        "n for n - 1 in the standard deviation",
        "    return sum(((x - mean) ** 2 for x in d), Fraction(0)) / (len(d) - 1)",
        "    return sum(((x - mean) ** 2 for x in d), Fraction(0)) / len(d)",
    ),
    (
        "b06",
        "'both' for 'either' in the pass of S4",
        "    if lumen.counts or under.counts:",
        "    if lumen.counts and under.counts:",
    ),
    (
        "b07",
        "'either' for 'both' in the fail of S4",
        "    if within(lumen) and within(under):",
        "    if within(lumen) or within(under):",
    ),
    (
        "b08",
        "'either' for 'both' in the fail of S3",
        '    fails = all(held[f"R-Z.{s}.all"].stays for s in SCORES_OF_LUMEN)',
        '    fails = any(held[f"R-Z.{s}.all"].stays for s in SCORES_OF_LUMEN)',
    ),
    (
        "b09",
        "the pass of S3 without 'both in that one score'",
        '    earned_in = [s for s in r_counts if held[f"X-Z.{s}.all"].counts]',
        '    earned_in = [s for s in r_counts if any(held[f"X-Z.{t}.all"].counts for t in SCORES_OF_LUMEN)]',
    ),
    (
        "b10",
        "a guard left out: an arm without its twin is given a word",
        '    if any(records.word_of("at_2000", a) not in known for a in arms):',
        "    if False:",
    ),
    (
        "b11",
        "a guard left out: not trained out at 4,000 steps and given a word",
        '        if any(records.word_of("at_4000", a) == NOT_TRAINED_OUT for a in arms):',
        "        if False:",
    ),
    (
        "b12",
        "a guard left out: the wiring half reads K2 with the largest vessel only",
        [
            "    elif all_vessels.counts and without.counts:\n        wiring = PASS",
            "    elif all_vessels.stays and without.stays:\n        wiring = FAIL",
        ],
        [
            "    elif all_vessels.counts:\n        wiring = PASS",
            "    elif all_vessels.stays:\n        wiring = FAIL",
        ],
    ),
    (
        "b13",
        "a guard left out: the depth half reads K2 with the largest vessel only",
        [
            "    if all_vessels.counts and without.counts:\n        depth = PASS",
            "    elif all_vessels.counts_minus and without.counts_minus:",
        ],
        [
            "    if all_vessels.counts:\n        depth = PASS",
            "    elif all_vessels.counts_minus:",
        ],
    ),
    (
        "b14",
        "a guard left out: the pass of S5 reads K2 with the largest vessel only",
        '    counts["K2"] = k2.counts and without.counts',
        '    counts["K2"] = k2.counts',
    ),
    (
        "b15",
        "a margin of the neighbouring row: S4 counts at +0.05",
        'Compared(f"R-N.{s}.all", R, N, f"{s}.all", M_02, M_02, "within", True)',
        'Compared(f"R-N.{s}.all", R, N, f"{s}.all", M_05, M_02, "within", True)',
    ),
    (
        "b16",
        "a bound of the neighbouring row: S1 stays at or below 0.05",
        'Compared(f"R-rule.{n}", R, RULE, n, M_05, M_02, "stays", True)',
        'Compared(f"R-rule.{n}", R, RULE, n, M_05, M_05, "stays", True)',
    ),
    (
        "b17",
        "a bound of the neighbouring row: S2 stays at or below 0.02",
        'Compared(f"H-R.{s}.all", H, R, f"{s}.all", M_05, M_05, "stays", True)',
        'Compared(f"H-R.{s}.all", H, R, f"{s}.all", M_05, M_02, "stays", True)',
    ),
    (
        "b18",
        "a margin of the neighbouring half: the wiring half counts at +0.02",
        'Compared(f"R-N.{k}", R, N, k, M_05, M_02, "stays", True, "wiring")',
        'Compared(f"R-N.{k}", R, N, k, M_02, M_02, "stays", True, "wiring")',
    ),
    (
        "b19",
        "a margin of the neighbouring row: S5 counts at +0.05",
        'Compared(f"R-2D-V.{x}", R, V, x, M_02, M_02, "stays", True)',
        'Compared(f"R-2D-V.{x}", R, V, x, M_05, M_02, "stays", True)',
    ),
    (
        "b20",
        "the wrong scorer: the second scorer's file is read",
        'scores=loaded(runs / "scores.json"),',
        'scores=loaded(runs / "scores_second.json"),',
    ),
    (
        "b21",
        "the rate e not read: 'shortcut' with every pass",
        '        shortcut = all(held[f"Z-X.e.{s}"].counts and held[f"Z-R.e.{s}"].counts for s in marks)',
        "        shortcut = True",
    ),
    (
        "b22",
        "the rate e not read on the U marks where the pass was earned in U",
        '        marks = ["L"] + (["U"] if "U" in earned_in else [])',
        '        marks = ["L"]',
    ),
    (
        "b23",
        "the rate e read against X alone",
        '        shortcut = all(held[f"Z-X.e.{s}"].counts and held[f"Z-R.e.{s}"].counts for s in marks)',
        '        shortcut = all(held[f"Z-X.e.{s}"].counts for s in marks)',
    ),
    (
        "b24",
        "seeds called without the spread above half the margin",
        "    if not spread_above_half_the_margin(found.variance, compared.margin):\n        return False\n",
        "",
    ),
    (
        "b25",
        "seeds called by the spread of a difference that is decided",
        "    if not (compared.calls and found.not_decided):",
        "    if not compared.calls:",
    ),
    (
        "b26",
        "seeds called by a difference that calls none (the rate e, 2D-P beside)",
        "    if not (compared.calls and found.not_decided):",
        "    if not found.not_decided:",
    ),
    (
        "b27",
        "a cut arm given a word: S3 after the cut of seeds 1 and 2 of Z",
        "    if cut >= CUT_SEEDS_OF_Z:\n        # protocol 6",
        "    if False:\n        # protocol 6",
    ),
    (
        "b28",
        "a cut arm given a word: S4 after the cut of seeds 1 and 2 of N",
        "    cut_seeds = (records.cut or 0) >= CUT_SEEDS_OF_N",
        "    cut_seeds = False",
    ),
    (
        "b29",
        "a cut arm given a word: the wiring half after the cut of seeds 1 and 2 of N",
        "    if (records.cut or 0) >= CUT_SEEDS_OF_N:\n        # protocol 6",
        "    if False:\n        # protocol 6",
    ),
    (
        "b30",
        "'not decided: X was cut' not said",
        "    elif x_was_cut and r_counts:",
        "    elif False:",
    ),
    (
        "b31",
        "the capillary row not read in the pass of S1",
        '    passes = all(held[f"R-rule.{n}"].counts for n in NUMBERS_OF_A_RULE)',
        '    passes = all(held[f"R-rule.{n}"].counts for n in ("L.all", "U.all"))',
    ),
    (
        "b32",
        "the fail of S1 without 'H counts' (something to learn)",
        '        if held[f"R-rule.{s}.all"].stays and held[f"H-rule.{s}.all"].counts\n',
        '        if held[f"R-rule.{s}.all"].stays\n',
    ),
    (
        "b33",
        "the pass of S2 without the ceiling",
        "    passes = all(stays[s] and ceiling[s] for s in SCORES_OF_LUMEN)",
        "    passes = all(stays[s] for s in SCORES_OF_LUMEN)",
    ),
    (
        "b34",
        "the tie of S2 turned to 'fail': counts without a ceiling fails",
        "    fails = any(counts[s] and ceiling[s] for s in SCORES_OF_LUMEN)",
        "    fails = any(counts[s] for s in SCORES_OF_LUMEN)",
    ),
    (
        "b35",
        "the tie of 'within' turned: the ends are within",
        BETWEEN,
        BETWEEN.replace("<", "<="),
    ),
    (
        "b36",
        "the tie of 'within' turned: the size of the sum",
        WITHIN,
        "        small = b - mean >= 0 and 4 * variance <= (b - mean) ** 2",
    ),
    (
        "b37",
        "the tie of S5 turned: the fail reads K2 in its first form",
        '    stays["K2"] = k2.stays and without.stays',
        '    stays["K2"] = k2.stays',
    ),
    (
        "b38",
        "'either' for 'both' in the fail of the depth half",
        "    elif all_vessels.counts_minus and without.counts_minus:",
        "    elif all_vessels.counts_minus or without.counts_minus:",
    ),
    (
        "b39",
        "A26 (1): a row that fails by the other reading of a place calls seeds",
        "    elif any(other == FAIL for _, other in others):\n        return ()\n",
        "",
    ),
    (
        "b40",
        "A26 (2): a half that did not call takes its word from five seeds",
        "                    if half in calling or extra_3[half] == extra_5[half]",
        "                    if True",
    ),
    (
        "b41",
        "A26 (2): a half that did not call keeps its word of three seeds whatever five say",
        "                    if half in calling or extra_3[half] == extra_5[half]\n                    else NOT_DECIDED",
        "                    if half in calling\n                    else extra_3[half]",
    ),
    (
        "b42",
        "A26 (3): a score of S2 that is not read calls seeds",
        '        return held[f"H-rule.{compared.score}"].counts\n',
        "        return True\n",
    ),
    (
        "b43",
        "A26 (4): a test on two d_i",
        "    can_be_tested = complete and len(whole) == len(seeds)",
        "    can_be_tested = complete",
    ),
    (
        "b44",
        "A26 (19 (b)): a test on three d_i where five seeds are asked",
        "    can_be_tested = complete and len(whole) == len(seeds)",
        "    can_be_tested = complete and len(whole) >= 3",
    ),
    (
        "b45",
        "A26 (8): 'tubes teach more' not said beside a pass",
        '        "tubes_teach_more": lumen.counts_minus or under.counts_minus,',
        '        "tubes_teach_more": final != PASS and (lumen.counts_minus or under.counts_minus),',
    ),
    (
        "b46",
        "A26 (9): 2D-P read at 2,000 steps where it was trained again",
        '        late = self.word_of("at_2000", "2D-P") == NOT_TRAINED_OUT',
        "        late = False",
    ),
    (
        "b47",
        "A26 (13): seeds called after a cut of seeds 1 and 2",
        '    if ("Z" in arms and cut >= CUT_SEEDS_OF_Z) or ("N" in arms and cut >= CUT_SEEDS_OF_N):\n        return ()\n',
        "",
    ),
    (
        "b48",
        "A26 (14): the halves of S4-K hold a word of the reading under the guard",
        'WORDS_IN_EXTRA = {"S4": ("word_with_thresholds_from_eye_6006",), "S4-K": HALVES}',
        'WORDS_IN_EXTRA = {"S4": ("word_with_thresholds_from_eye_6006",)}',
    ),
    (
        "b49",
        "A26 (17): seeds 3 and 4 taken at other steps where the row's are not there",
        [
            "        return run_name(arm, seed, steps) in held\n",
            "        return inside(held, run_name(arm, seed, steps), threshold_set, *keys)\n",
        ],
        [
            "        return run_name(arm, seed, steps) in held or (\n"
            "            seed > 2 and run_name(arm, seed, 6000 - steps) in held\n"
            "        )\n",
            "        name = run_name(arm, seed, steps)\n"
            "        if seed > 2 and name not in held:\n"
            "            name = run_name(arm, seed, 6000 - steps)\n"
            "        return inside(held, name, threshold_set, *keys)\n",
        ],
    ),
    (
        "b50",
        "A26 (17): seeds 3 and 4 taken at 4,000 steps wherever the arm was trained again",
        [
            "        return run_name(arm, seed, steps) in held\n",
            "        return inside(held, run_name(arm, seed, steps), threshold_set, *keys)\n",
        ],
        [
            "        if seed > 2 and run_name(arm, 0, STEPS_AGAIN) in self.runs:\n"
            "            steps = STEPS_AGAIN\n"
            "        return run_name(arm, seed, steps) in held\n",
            "        if seed > 2 and run_name(arm, 0, STEPS_AGAIN) in self.runs:\n"
            "            steps = STEPS_AGAIN\n"
            "        return inside(held, run_name(arm, seed, steps), threshold_set, *keys)\n",
        ],
    ),
    (
        "b51",
        "A26 (19 (c)): a truth value taken as a number of cuts",
        "        known = isinstance(cut, int) and not isinstance(cut, bool) and 0 <= cut <= 6",
        "        known = isinstance(cut, int) and 0 <= cut <= 6",
    ),
    (
        "b52",
        "A26 (19 (c)): a cut written 3.0 taken as cut 3",
        "        known = isinstance(cut, int) and not isinstance(cut, bool) and 0 <= cut <= 6",
        "        known = isinstance(cut, (int, float)) and not isinstance(cut, bool) and 0 <= cut <= 6",
    ),
    (
        "b53",
        "A26 (20 (a)): the runs of 2,000 steps of 2D-P read where those of 4,000 are not there",
        "        return STEPS_AGAIN if late else STEPS\n\n    def word_of_2d_p",
        '        return STEPS_AGAIN if late and "2D-P_s0_4000" in self.runs else STEPS\n\n    def word_of_2d_p',
    ),
    (
        "b54",
        "A26 (12, 20 (b)): a row whose best rule is not named is read all the same",
        "        elif not has_its_best_rules(row, records):",
        "        elif False:",
    ),
    (
        "b55",
        "'not decided' of a difference that counts at -m",
        "    not_decided = not (counts or counts_minus or no)",
        "    not_decided = not (counts or no)",
    ),
    (
        "b56",
        "what a 'no' would have caught given beside a difference that counts",
        "    if can_be_tested and not counts and sd is not None:",
        "    if can_be_tested and sd is not None:",
    ),
    (
        "b57",
        "a word from five seeds for a row that did not call",
        "    trained = called and five is not None",
        "    trained = five is not None",
    ),
    (
        "b58",
        "the arms of a reading, for seeds 3 and 4, cut to two",
        '            "arms": list(ARMS_OF[row]) if called else [],',
        '            "arms": list(ARMS_OF[row][:2]) if called else [],',
    ),
    (
        "b59",
        "a guard left out: a row read at 2,000 steps though an arm is not trained out",
        "    return STEPS_AGAIN if late else STEPS\n\n\ndef guard_trained_out",
        "    return STEPS\n\n\ndef guard_trained_out",
    ),
    (
        "b60",
        "'all four' for 'at least one of the four' in the pass of S5",
        "    passes = any(counts.values())\n    word = PASS if passes else FAIL if all(stays.values())",
        "    passes = all(counts.values())\n    word = PASS if passes else FAIL if all(stays.values())",
    ),
    (
        "b61",
        "'any' for 'every one of the four' in the fail of S5",
        "    word = PASS if passes else FAIL if all(stays.values()) else NOT_DECIDED",
        "    word = PASS if passes else FAIL if any(stays.values()) else NOT_DECIDED",
    ),
    (
        "b62",
        "'either' for 'both' in the fail of the wiring half",
        "    elif all_vessels.stays and without.stays:\n        wiring = FAIL",
        "    elif all_vessels.stays or without.stays:\n        wiring = FAIL",
    ),
    (
        "b63",
        "'either' for 'both' in the pass of S2",
        "    passes = all(stays[s] and ceiling[s] for s in SCORES_OF_LUMEN)",
        "    passes = any(stays[s] and ceiling[s] for s in SCORES_OF_LUMEN)",
    ),
    (
        "b64",
        "'both' for 'either' in the sentence of S2x on one fixed physics",
        '        lambda v: bool(v.extra["counts_in"]),',
        '        lambda v: v.extra["counts_in"] == ["L", "U"],',
    ),
    (
        "b65",
        "'either' for 'both' in the sentence of S2x on random physics",
        '        lambda v: v.extra["within_in"] == ["L", "U"],',
        '        lambda v: bool(v.extra["within_in"]),',
    ),
    (
        "b66",
        "a fail read off the mean without its spread",
        STAYS,
        "    return all(x <= b for x in d) and mean <= b",
    ),
    (
        "b67",
        "once the standard deviation for twice",
        COUNTS,
        COUNTS.replace("mean * mean > 4 * variance", "mean * mean > variance"),
    ),
    (
        "b68",
        "the rows: a mean of exactly 0 disagrees",
        "            disagree = (mean > 0 and any(x < 0 for x in beside)) or (\n                mean < 0 and any(x > 0 for x in beside)",
        "            disagree = (mean > 0 and any(x <= 0 for x in beside)) or (\n                mean < 0 and any(x >= 0 for x in beside)",
    ),
    (
        "b69",
        "a word of the guard carries the sentences of a word",
        "        if view.row in rows and not (guarded and kind == BY_WORD) and applies(view)",
        "        if view.row in rows and applies(view)",
    ),
    (
        "b70",
        "the word with the thresholds of eye 6006 read from the row's own thresholds",
        "    with_eye_6006 = word_by(six_l, six_u, lambda h: h.within)",
        "    with_eye_6006 = word_by(lumen, under, lambda h: h.within)",
    ),
]

FAULTS_B += [
    (
        "b71",
        "the fail of S1 read in L alone",
        '        for s in SCORES_OF_LUMEN\n        if held[f"R-rule.{s}.all"].stays and held[f"H-rule.{s}.all"].counts\n',
        '        for s in SCORES_OF_LUMEN[:1]\n        if held[f"R-rule.{s}.all"].stays and held[f"H-rule.{s}.all"].counts\n',
    ),
    (
        "b72",
        "'nothing to learn' read in L alone",
        '        for s in SCORES_OF_LUMEN\n        if held[f"R-rule.{s}.all"].stays and not held[f"H-rule.{s}.all"].counts\n',
        '        for s in SCORES_OF_LUMEN[:1]\n        if held[f"R-rule.{s}.all"].stays and not held[f"H-rule.{s}.all"].counts\n',
    ),
]


# Round 3: for what the mends of round 2 wrote (A26, points 19 (a), 21 (a) and 21 (b)), and
# for the place where the two makings part (a word that is no rule's as a best rule).
FAULTS_A += [
    (
        "a73",
        "A26 (19 (a)): the best rule is asked by its name only, not its entry and its number",
        "            self.score_of_the_best_rule(number) is None\n",
        "            self.best_rule_of(number) is None\n",
    ),
    (
        "a74",
        "A26 (19 (a)): the entry of the best rule is asked, its number is not",
        "        return exact(as_dict(self.rules[key]).get(number))",
        "        return Fraction(0)",
    ),
    (
        "a75",
        "a word that is no rule's (the prior by sample) is taken for a best rule",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        '        named = isinstance(rule, str) and rule != ""',
    ),
    (
        "a76",
        "A26 (21 (a)): S2 is not read where a number that S1 alone reads has no score",
        '        tuple(f"{score}.all" for score in LUMEN_SCORES),\n    ),\n    "S2x"',
        '        S1_NUMBERS,\n    ),\n    "S2x"',
    ),
    (
        "a77",
        "A26 (19 (a)): S1 is read where the best rule of a capillary number has no score",
        "word_of_s1, extra_of_s1, (), None, S1_NUMBERS),",
        'word_of_s1, extra_of_s1, (), None, ("L.all", "U.all")),',
    ),
    (
        "a78",
        "the size of a difference taken for the difference (a d_i below 0 read as above 0)",
        "    return None if first is None or second is None else first - second",
        "    return None if first is None or second is None else abs(first - second)",
    ),
    (
        "a79",
        "a bound of the neighbouring row: S2x within 0.05 of 0",
        '        FIVE_HUNDREDTHS,\n        TWO_HUNDREDTHS,\n        "within",\n    )\n    for score in LUMEN_SCORES\n)',
        '        FIVE_HUNDREDTHS,\n        FIVE_HUNDREDTHS,\n        "within",\n    )\n    for score in LUMEN_SCORES\n)',
    ),
    (
        "a80",
        "the capillary row of U not read in the pass of S1 (the capillary row of L alone)",
        '    if all(c[f"R-rule.{number}"].counts for number in S1_NUMBERS):',
        '    if all(c[f"R-rule.{number}"].counts for number in S1_NUMBERS[:3]):',
    ),
]

FAULTS_B += [
    (
        "b73",
        "A26 (19 (a)): the best rule is asked by its name only, not its entry and its number",
        "        records.value(RULE, n, 0, STEPS, n) is not None for n in NUMBERS_READ_BY.get(row, ())",
        "        records.rule_key(n) is not None for n in NUMBERS_READ_BY.get(row, ())",
    ),
    (
        "b74",
        "A26 (19 (a)): the entry of the best rule is asked, its number is not",
        "        records.value(RULE, n, 0, STEPS, n) is not None for n in NUMBERS_READ_BY.get(row, ())",
        "        records.rule_key(n) in records.rules_main for n in NUMBERS_READ_BY.get(row, ())",
    ),
    (
        "b75",
        "an empty text is taken for the name of a best rule",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        '        if not isinstance(best, str) or (best != "" and best not in NAMES_OF_THE_RULES):',
    ),
    (
        "b76",
        "A26 (21 (a)): S2 is not read where a number that S1 alone reads has no score",
        'NUMBERS_READ_BY = {"S1": NUMBERS_OF_A_RULE, "S2": ("L.all", "U.all")}',
        'NUMBERS_READ_BY = {"S1": NUMBERS_OF_A_RULE, "S2": NUMBERS_OF_A_RULE}',
    ),
    (
        "b77",
        "A26 (19 (a)): S1 is read where the best rule of a capillary number has no score",
        'NUMBERS_READ_BY = {"S1": NUMBERS_OF_A_RULE, "S2": ("L.all", "U.all")}',
        'NUMBERS_READ_BY = {"S1": ("L.all", "U.all"), "S2": ("L.all", "U.all")}',
    ),
    (
        "b78",
        "the size of a difference taken for the difference (a d_i below 0 read as above 0)",
        "            found.append(None if first is None or second is None else first - second)",
        "            found.append(None if first is None or second is None else abs(first - second))",
    ),
    (
        "b79",
        "a bound of the neighbouring row: S2x within 0.05 of 0",
        'Compared(f"R-X.{s}.all", R, X, f"{s}.all", M_05, M_02, "within", False)',
        'Compared(f"R-X.{s}.all", R, X, f"{s}.all", M_05, M_05, "within", False)',
    ),
    (
        "b80",
        "the capillary row of U not read in the pass of S1 (the capillary row of L alone)",
        '    passes = all(held[f"R-rule.{n}"].counts for n in NUMBERS_OF_A_RULE)',
        '    passes = all(held[f"R-rule.{n}"].counts for n in NUMBERS_OF_A_RULE[:3])',
    ),
]


# The first of a difference read from one seed: tried last, because it moves nearly every
# spread and so asks the frozen helper for many numbers that no other fault needs.
FAULTS_A += [
    (
        "a81",
        "the first side of a difference read from one seed for every seed",
        "    for seed in seeds:\n        first = records.side(asked.first, asked.score, seed, steps)",
        "    for seed in seeds:\n        first = records.side(asked.first, asked.score, seeds[0], steps)",
    ),
]
FAULTS_B += [
    (
        "b81",
        "the first side of a difference read from one seed for every seed",
        "            first = records.value(compared.first, score, seed, steps_first, name)",
        "            first = records.value(compared.first, score, of[0], steps_first, name)",
    ),
]


# A26 (21 (b)) in making A; b75 is the same fault in making B.
FAULTS_A += [
    (
        "a82",
        "an empty text is taken for the name of a best rule",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        '        named = isinstance(rule, str) and (rule == "" or rule in THE_WORDS_OF_THE_RULES)',
    ),
]


# Round 4: for what the mends of round 3 wrote (A26, point 22 (a)): what names a best rule.
# Written anew in round 5, because both makers changed the text that these faults replace.
FAULTS_A += [
    (
        "a83",
        "the word of a rule is matched at its start only (what comes after it is not read)",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        "        named = isinstance(rule, str) and rule.startswith(THE_WORDS_OF_THE_RULES)",
    ),
    (
        "a84",
        "the word of a rule may end with a line end (it is taken away before the word is held)",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        '        named = isinstance(rule, str) and rule.rstrip("\\n") in THE_WORDS_OF_THE_RULES',
    ),
]
FAULTS_B += [
    (
        "b82",
        "a word that is no rule's (the prior by sample) is taken for a best rule",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        '        if not isinstance(best, str) or best == "":',
    ),
    (
        "b83",
        "A26 (24 (a)): the form 'rule and digits' in the place of the seven words",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        '        if not isinstance(best, str) or not (best[:4] == "rule" and best[4:].isascii() and best[4:].isdigit()):',
    ),
    (
        "b84",
        "the word of a rule is matched at its start only (what comes after it is not read)",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        "        if not isinstance(best, str) or not best.startswith(NAMES_OF_THE_RULES):",
    ),
    (
        "b85",
        "the word of a rule may end with a line end (it is taken away before the word is held)",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        '        if not isinstance(best, str) or best.rstrip("\\n") not in NAMES_OF_THE_RULES:',
    ),
]


# Round 5: for what the mends of round 4 wrote (A26, point 24 (a)): the name of a best rule
# is one of seven words.
FAULTS_A += [
    (
        "a85",
        "A26 (24 (a)): the form 'rule and digits' in the place of the seven words",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        '        named = isinstance(rule, str) and rule[:4] == "rule" and rule[4:].isascii() and rule[4:].isdigit()',
    ),
    (
        "a86",
        "A26 (24 (a)): 'rule' and a number without a zero before it (as before point 24)",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        '        named = isinstance(rule, str) and rule[:4] == "rule" and rule[4:].isascii() and rule[4:].isdigit() and (rule[4:] == "0" or rule[4] != "0")',
    ),
    (
        "a87",
        "A26 (24 (a)): one of the seven words is left out (rule1)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "a88",
        "A26 (24 (a)): one of the seven words is left out (rule2)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule3", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "a89",
        "A26 (24 (a)): one of the seven words is left out (rule3)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "a90",
        "A26 (24 (a)): one of the seven words is left out (rule4)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule5", "rule6", "rule7")',
    ),
    (
        "a91",
        "A26 (24 (a)): one of the seven words is left out (rule5)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule6", "rule7")',
    ),
    (
        "a92",
        "A26 (24 (a)): one of the seven words is left out (rule6)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule7")',
    ),
    (
        "a93",
        "A26 (24 (a)): one of the seven words is left out (rule7)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6")',
    ),
    (
        "a94",
        "A26 (24 (a)): eight words (rule8 is taken for a rule)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7", "rule8")',
    ),
    (
        "a95",
        "A26 (24 (a)): the rules counted from 0 (rule0 is taken for a rule)",
        'THE_WORDS_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'THE_WORDS_OF_THE_RULES = ("rule0", "rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "a96",
        "A26 (24 (a)): what stands before and after the word is taken away first",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        "        named = isinstance(rule, str) and rule.strip() in THE_WORDS_OF_THE_RULES",
    ),
    (
        "a97",
        "A26 (24 (a)): the word of a rule is matched at its end only",
        "        named = isinstance(rule, str) and rule in THE_WORDS_OF_THE_RULES",
        "        named = isinstance(rule, str) and rule.endswith(THE_WORDS_OF_THE_RULES)",
    ),
]

# Round 5: for what the mends of round 4 wrote (A26, point 24 (a)).
FAULTS_B += [
    (
        "b86",
        "A26 (24 (a)): 'rule' and a number without a zero before it (as before point 24)",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        '        if not isinstance(best, str) or not (best[:4] == "rule" and best[4:].isascii() and best[4:].isdigit() and (best[4:] == "0" or best[4] != "0")):',
    ),
    (
        "b87",
        "A26 (24 (a)): one of the seven words is left out (rule1)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "b88",
        "A26 (24 (a)): one of the seven words is left out (rule2)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule1", "rule3", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "b89",
        "A26 (24 (a)): one of the seven words is left out (rule3)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "b90",
        "A26 (24 (a)): one of the seven words is left out (rule4)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule5", "rule6", "rule7")',
    ),
    (
        "b91",
        "A26 (24 (a)): one of the seven words is left out (rule5)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule6", "rule7")',
    ),
    (
        "b92",
        "A26 (24 (a)): one of the seven words is left out (rule6)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule7")',
    ),
    (
        "b93",
        "A26 (24 (a)): one of the seven words is left out (rule7)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6")',
    ),
    (
        "b94",
        "A26 (24 (a)): eight words (rule8 is taken for a rule)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7", "rule8")',
    ),
    (
        "b95",
        "A26 (24 (a)): the rules counted from 0 (rule0 is taken for a rule)",
        'NAMES_OF_THE_RULES = ("rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
        'NAMES_OF_THE_RULES = ("rule0", "rule1", "rule2", "rule3", "rule4", "rule5", "rule6", "rule7")',
    ),
    (
        "b96",
        "A26 (24 (a)): what stands before and after the word is taken away first",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        "        if not isinstance(best, str) or best.strip() not in NAMES_OF_THE_RULES:",
    ),
    (
        "b97",
        "A26 (24 (a)): the word of a rule is matched at its end only",
        "        if not isinstance(best, str) or best not in NAMES_OF_THE_RULES:",
        "        if not isinstance(best, str) or not best.endswith(NAMES_OF_THE_RULES):",
    ),
]


def changed(source: str, old: Any, new: Any) -> str | None:
    """The text with the fault planted, or None where an old text does not stand once."""
    olds, news = ([old], [new]) if isinstance(old, str) else (old, new)
    for one, other in zip(olds, news):
        if source.count(one) != 1:
            return None
        source = source.replace(one, other)
    return source


def tried(making: str, faults: list[Fault], again: bool, seconds: float) -> dict[str, Any]:
    started = time.time()
    path = tools.HERE / making / "read.py"
    source = path.read_text()
    held = json.loads(FOUND.read_text()) if FOUND.exists() else {}
    found: dict[str, Any] = {} if again else held.get(making, {})
    kept = tools.Kept()
    cases = list(tools.cases())
    texts = {case: tools.bundle(case) for case in cases}
    parsed: dict[str, dict[str, Any]] = {}
    for case, files in texts.items():
        parsed[case] = {}
        for name, text in files.items():
            try:
                parsed[case][name] = json.loads(text)
            except ValueError:
                parsed[case][name] = None
    answers = {case: tools.answer_of(case) for case in cases}

    def run(module: Any, case: str) -> dict[str, Any]:
        # the parsed files are handed over: the same content, read once
        module.loaded = lambda path: parsed[case].get(path.below)
        return tools.read_by(module, texts[case], kept)

    as_it_stands = tools.loaded_source(source, f"{making}_as_it_stands", path)
    reference = {case: run(as_it_stands, case) for case in cases}
    against = {
        case: tools.against_the_answer(reference[case], answers[case]) for case in cases
    }
    for name, kind, old, new in faults:
        digest = hashlib.sha256(
            json.dumps([old, new, tools.sha256_of(path)]).encode()
        ).hexdigest()
        # a fault that a case noticed stays noticed; one that none noticed is tried again,
        # on the cases that have come since
        if name in found and found[name].get("digest") == digest and found[name]["noticed"]:
            continue
        if time.time() - started > seconds:
            print("time: run again for the rest", flush=True)
            break
        text = changed(source, old, new)
        if text is None:
            found[name] = {"kind": kind, "planted": False, "digest": digest}
            print(name, "NOT PLANTED: an old text does not stand once", flush=True)
            continue
        module = tools.loaded_source(text, f"{making}_{name}", path)
        words, others, by_the_answer = [], [], []
        for case in cases:
            given = run(module, case)
            if not tools.differences(reference[case], given):
                continue
            word_differs = any(
                tools.differences(reference[case][row].get("word"), given[row].get("word"))
                for row in tools.ROWS
            )
            (words if word_differs else others).append(case)
            if tools.against_the_answer(given, answers[case]) != against[case]:
                by_the_answer.append(case)
        kept.save()
        found[name] = {
            "kind": kind,
            "planted": True,
            "noticed": bool(words or others),
            "cases_where_a_word_changes": words,
            "cases_where_only_something_else_changes": others,
            "cases_where_the_answer_by_construction_notices": by_the_answer,
            "digest": digest,
        }
        held[making] = found
        FOUND.write_text(json.dumps(held, indent=1) + "\n")
        print(
            name,
            "noticed" if words or others else "NOT NOTICED",
            f"| word in {len(words)} | else in {len(others)} | by the answer in "
            f"{len(by_the_answer)} |",
            kind,
            flush=True,
        )
    held[making] = found
    FOUND.write_text(json.dumps(held, indent=1) + "\n")
    return found


def main() -> int:
    which = sys.argv[1] if len(sys.argv) > 1 else "ab"
    again = "--again" in sys.argv
    for making, faults in (("a", FAULTS_A), ("b", FAULTS_B)):
        if making in which:
            tried(making, faults, again, 250.0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
