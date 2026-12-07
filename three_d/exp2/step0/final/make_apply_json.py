"""Write ``apply.json``: what was changed in the mended text of step 0 for each ruling.

It reads the text that ``apply.py`` wrote and its list of changes (``applied.json``), works
the hours, the disk and the counts out again from the numbers that the text names, holds the
tables of the text against that arithmetic, and writes one file. The time is read from the
clock here. It builds nothing of the step and opens no file outside this folder.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import runpy
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = HERE / "text_of_step_0.md"
COMMIT = "8afc4d219422b5534d9229383d21939077735e21"


def hours(seconds: float) -> float:
    return seconds / 3600.0


def both(low: float, high: float, digits: int = 2) -> list[float]:
    return [round(low, digits), round(high, digits)]


def rows_of(text: str, head: str) -> list[list[str]]:
    """The rows of the table of the text whose first row begins with ``head``."""
    lines = text.split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith(head))
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def span(cell: str) -> tuple[float, float]:
    """The two numbers of 'X to Y' in a cell of a table."""
    found = re.search(r"([0-9][0-9,.]*) to ([0-9][0-9,.]*)", cell)
    if found is None:
        raise SystemExit(f"No span in {cell!r}")
    return float(found.group(1).replace(",", "")), float(found.group(2).replace(",", ""))


def machine_hours(text: str) -> dict:
    step_5 = (0.26, 0.34)  # s a step at nice 5 (the note on the trainings, 'In short', 9)
    step_15 = (0.37, 1.94)  # s a step at nice 15, the least and the greatest of three
    slow = (1.67, 1.94)  # the two slow measurements at nice 15
    run_8000 = (2161.0, 2482.0)  # s, the least and the greatest of five (queue.log)
    thresholds_6 = (25.0, 30.0)  # s for the thresholds of a 3D arm on six scans (queue.log)
    volume = (2.5, 47.0 / 12.0)  # s a scored volume: 30 to 47 s for twelve (queue.log)
    look = tuple(2 * thresholds_6[i] + 16 * volume[i] for i in (0, 1))
    parts = [
        {
            "part": "growing the eyes, twice",
            "arithmetic": "(44 growths of the 22 eyes + 24 of the twelve networks with every "
            "row drawn) x 20 to 30 s = 1,360 to 2,040 s",
            "seconds": [68 * 20.0, 68 * 30.0],
            "what_changed": "ruling 16: 24 growths of twelve networks, where the mended text "
            "had 12 of six (0.31 to 0.47)",
        },
        {
            "part": "the truth of the fields",
            "arithmetic": "(22 + 12) x 14.7 to 23.3 s = 500 to 792 s",
            "seconds": [34 * 14.7, 34 * 23.3],
            "what_changed": "ruling 16: 12 truths for the second count, where the mended "
            "text had 6 (0.11 to 0.18)",
        },
        {
            "part": "the volumes",
            "arithmetic": "22 first scans x 3.9 to 11.3 s + 114 further scans x 1.8 to 3.1 s "
            "= 291 to 602 s",
            "seconds": [22 * 3.9 + 114 * 1.8, 22 * 11.3 + 114 * 3.1],
            "what_changed": "nothing",
        },
        {
            "part": "the checks: every scan made again in memory, and checked",
            "arithmetic": "142 scans made again (22 first scans x 3.9 to 11.3 s; 120 further "
            "scans x 1.8 to 3.1 s, the six of the control among them) + 142 checks x 1.6 s + "
            "the three calls beside checks.run on the 24 asked scans, counted as 24 checks "
            "more = 567 to 886 s",
            "seconds": [22 * 3.9 + 120 * 1.8 + 166 * 1.6, 22 * 11.3 + 120 * 3.1 + 166 * 1.6],
            "what_changed": "nothing; the text calls its row an estimate",
        },
        {
            "part": "the counts, with the second making of two masks",
            "arithmetic": "(22 + 12) x 10 to 20 s = 340 to 680 s; the 10 to 20 s are an "
            "estimate that nobody has timed",
            "seconds": [34 * 10.0, 34 * 20.0],
            "what_changed": "ruling 16: 12 networks, where the mended text had 6 (0.08 to 0.16)",
        },
        {
            "part": "the rehearsal",
            "arithmetic": "runs A and C at nice 5: (200 + 100 + 200) steps x 0.26 to 0.34 s; "
            "run B at nice 15: 200 steps x 0.37 to 1.94 s; two looks x 90 to 123 s "
            "= 384 to 803 s",
            "seconds": [
                500 * step_5[0] + 200 * step_15[0] + 2 * look[0],
                500 * step_5[1] + 200 * step_15[1] + 2 * look[1],
            ],
            "what_changed": "nothing; left as the mender had it. My count gives 0.11 to 0.22; "
            "the upper end of the text, 0.26, holds about two minutes of room that I could "
            "not trace to a unit time",
        },
        {
            "part": "the short run",
            "arithmetic": "8,000 steps: the five runs of 8,000 steps of 3D-1 took 2,161 to "
            "2,482 s (queue.log: 2,478, 2,482, 2,353, 2,286 and 2,161 s)",
            "seconds": list(run_8000),
            "what_changed": "nothing",
        },
        {
            "part": "the long run",
            "arithmetic": "16,000 steps: twice that, 4,322 to 4,964 s; worked out, not measured",
            "seconds": [2 * run_8000[0], 2 * run_8000[1]],
            "what_changed": "nothing",
        },
        {
            "part": "the looks and the ends",
            "arithmetic": "17 x (thresholds on 12 scans: 2 x 25 to 30 s; 16 volumes scored: "
            "16 x 2.5 to 3.92 s) = 17 x 90 to 123 s = 1,530 to 2,086 s",
            "seconds": [17 * look[0], 17 * look[1]],
            "what_changed": "nothing; left as the mender had it, which is the draft's row for "
            "sixteen looks (0.42 to 0.57) times 17/16. My count gives 0.43 to 0.58; the row of "
            "the text holds about five seconds a look more, which I could not trace to a unit "
            "time (the loss on the fixed windows and the saving of the marks are not timed)",
        },
        {
            "part": "the second scorer, the moves, the gate",
            "arithmetic": "an estimate of the text: 0.05 to 0.13 h. The spreads of ruling 17 "
            "add no time that can be counted: they are formed from scores that are read "
            "anyway. From queue.log: the second scorer of 3D-1 took 102 s for all its test "
            "volumes and 43 s for its threshold fields",
            "seconds": [0.05 * 3600, 0.13 * 3600],
            "what_changed": "nothing",
        },
    ]
    table = rows_of(text, "| part | count | each | hours | at nice |")
    if len(table) != len(parts) + 1 or "sum" not in table[-1][0]:
        raise SystemExit("The table of 10.1 has other rows than this arithmetic.")
    sum_text = [0.0, 0.0]
    sum_mine = [0.0, 0.0]
    for part, row in zip(parts, table):
        if part["part"] not in row[0].replace("*", ""):
            raise SystemExit(f"The table of 10.1 has {row[0]!r} where {part['part']!r} is due.")
        part["hours_by_this_arithmetic"] = both(*(hours(s) for s in part["seconds"]), 3)
        part["seconds"] = [round(s, 1) for s in part["seconds"]]
        part["the_text_has"] = list(span(row[3]))
        for i in (0, 1):
            sum_text[i] += part["the_text_has"][i]
            sum_mine[i] += part["hours_by_this_arithmetic"][i]
    told = list(span(table[-1][3]))
    if [round(sum_text[0], 1), round(sum_text[1], 1)] != told:
        raise SystemExit(f"The rows of 10.1 sum to {sum_text}, and the text says {told}.")

    runs_text = [parts[6]["the_text_has"][i] + parts[7]["the_text_has"][i] for i in (0, 1)]
    looks_text = parts[8]["the_text_has"]
    slow_runs = [hours(24000 * slow[0]), hours(24000 * slow[1])]
    slow_looks = [looks_text[0] * 2.6, looks_text[1] * 2.8]
    slow_rehearsal = [hours(500 * (slow[i] - step_5[i])) for i in (0, 1)]
    whole = [
        sum_text[i] - runs_text[i] - looks_text[i] + slow_runs[i] + slow_looks[i]
        + slow_rehearsal[i]
        for i in (0, 1)
    ]
    normal = " ".join(text.split())
    for sentence in (
        "the two runs take 11.1 to 12.9 hours together",
        "The looks then take 1.2 to 1.7 hours",
        "the whole step takes about 13 to 17 hours of the machine (13.5 to 16.7 by the arithmetic)",
        f"hours that this text counts, {told[0]} to {told[1]}, in the place of",
    ):
        if sentence not in normal:
            raise SystemExit(f"The text does not say: {sentence}")
    return {
        "sources": [
            "three_d/exp1/harness/runs/queue.log, read for the seconds of its jobs alone",
            "three_d/exp2_options/memo/cost.json (seconds_from_the_log)",
            "the package note, 1.2 and 3.3 (growth, truth, first and further scans)",
            "three_d/exp1/harness/timing.json (the three measurements at nice 15)",
            "the note on the trainings, 'In short', point 9 (0.26 to 0.34 s a step by run)",
            "1.6 s a check is a number of the draft, whose source is a file that ruling 3 "
            "closes; the file was not opened, and the number is taken as the text has it",
        ],
        "part_by_part": parts,
        "sum_of_the_rows_as_the_text_has_them": both(*sum_text),
        "the_text_says": f"{told[0]} to {told[1]} machine hours",
        "sum_by_this_arithmetic": both(*sum_mine),
        "the_mended_text_had": "3.2 to 4.3 (3.15 to 4.30 by its rows)",
        "why_it_differs_from_the_mended_text": "ruling 16 adds 12 growths, 6 truths and 6 "
        "counts: 12 x 20 to 30 s + 6 x 14.7 to 23.3 s + 6 x 10 to 20 s = 388 to 620 s = "
        "0.11 to 0.17 h",
        "why_the_two_sums_differ": "the text keeps the mender's rows for the rehearsal and "
        "for the looks, which hold two to five minutes of room; every other row is the "
        "arithmetic above after rounding",
        "the_later_trainings": "16 trainings of 4,000 and 16 of 8,000 steps are 192,000 steps; "
        "16 of 8,000 and 16 of 16,000 are 384,000 (9.2); at 0.27 to 0.31 s a step, the pace "
        "of 3D-1's runs of 8,000 steps, that is 14.4 to 16.5 and 28.8 to 33.1 hours",
        "without_priority": {
            "the_two_runs": {
                "arithmetic": "24,000 steps x 1.67 to 1.94 s, the two slow measurements at "
                "nice 15 = 40,080 to 46,560 s",
                "hours": both(*slow_runs, 1),
                "note": "the third measurement at nice 15 was 0.37 s a step, which gives 2.5 "
                "hours: what else runs decides it",
            },
            "the_looks": {
                "arithmetic": "0.45 to 0.61 h x 2.6 to 2.8 (a scored volume took 5.9 to 6.5 s "
                "in the two slow measurements, and 2.3 s in the third)",
                "hours": both(*slow_looks, 1),
            },
            "the_rehearsal_runs_A_and_C": {
                "arithmetic": "500 steps x (1.67 to 1.94 s less 0.26 to 0.34 s) more",
                "hours_more": both(*slow_rehearsal),
            },
            "the_whole_step": {
                "arithmetic": "the sum of 10.1 less the two runs and the looks at nice 5, "
                "plus the two runs, the looks and the rehearsal runs A and C at the slow pace; "
                "every other part as in 10.1",
                "hours": both(*whole, 1),
                "the_text_says": "about 13 to 17 hours of the machine (10.2)",
            },
        },
    }


def disk(text: str) -> dict:
    table = rows_of(text, "| kept | size | from |")
    weights = (34 * 0.36, 34 * 0.45)
    marks_four = (64 * 0.17, 64 * 0.45)
    marks_ends = (32 * 0.17, 32 * 0.45)
    scores = 1.0
    rows = [
        ("136 volumes", (136 * 1.1, 136 * 1.4), "136 x 1.1 to 1.4 MB"),
        ("22 truth files", (22 * 1.3, 22 * 1.5), "22 x 1.3 to 1.5 MB"),
        ("the networks of 22 fields", (22 * 7.7, 22 * 9.0), "22 x 7.7 to 9.0 MB"),
        (
            "34 sets of weights",
            weights,
            "34 x 0.36 to 0.45 MB: the long run keeps 16 and its last weights, the short run "
            "8 and its last weights, the rehearsal 8 (A: 2 and 1; B: 1; C: 1 of the cut start, "
            "then 2 and 1)",
        ),
        (
            "`sealed/`",
            (marks_four[0] + scores, marks_four[1] + scores),
            "the marks of four looks of 16 volumes, 64 x 0.17 to 0.45 MB, as the mender "
            "counted them, and about 1 MB for the scores: 19 looks x 2 scorers x some 340 "
            "numbers at full precision (an estimate)",
        ),
        (
            "copies; scripts; records",
            (10.0, 14.0),
            "2.3 MB of copies (2.03 MB for the 43 files of the instrument, 0.30 MB for the "
            "15 other originals, by their sizes); the rest is an estimate, and with the two "
            "rows above it gives the 33 to 58 MB that the mended text had in one row",
        ),
    ]
    out = []
    total_text = [0.0, 0.0]
    total_mine = [0.0, 0.0]
    for (name, megabytes, how), row in zip(rows, table):
        if name not in row[0]:
            raise SystemExit(f"The table of 10.4 has {row[0]!r} where {name!r} is due.")
        has = span(row[1])
        out.append(
            {
                "kept": row[0],
                "arithmetic": how,
                "megabytes_by_this_arithmetic": both(*megabytes, 1),
                "the_text_has": list(has),
            }
        )
        for i in (0, 1):
            total_text[i] += has[i]
            total_mine[i] += megabytes[i]
    normal = " ".join(text.split())
    for sentence in (
        "| **sum** | **about 380 to 480 MB** | arithmetic |",
        "At the end `sealed/` keeps the scores and the marks of the two ends: about 6 to 15 MB",
        "they take 92 to 108 MB more",
    ):
        if sentence not in normal:
            raise SystemExit(f"The text does not say: {sentence}")
    return {
        "row_by_row": out,
        "sum_of_the_rows_as_the_text_has_them": both(*total_text, 0),
        "sum_by_this_arithmetic": both(*total_mine, 0),
        "the_text_says": "about 380 to 480 MB kept; the bound of the folder stays 600 MB",
        "the_sealed_folder": {
            "while_the_looks_are_made": "12 to 30 MB: the marks of up to four looks stand "
            "there at once, and the scores",
            "kept_at_the_end": both(marks_ends[0] + scores, marks_ends[1] + scores, 0),
            "arithmetic": "the marks of the two ends, 32 volumes x 0.17 to 0.45 MB = 5.4 to "
            "14.4 MB, and about 1 MB of scores; the digests of its files stand outside it, "
            "in looks.json and moves/sealed_digests.json",
        },
        "the_twelve_networks_while_they_stand": "12 x 7.7 to 9.0 MB = 92 to 108 MB, in a "
        "scratch place, removed once they are counted; nobody has measured a network with "
        "every row drawn. With the networks, the cache and the copies the folder then holds "
        "at most about 530 MB, below the bound of 600 MB",
        "before_the_step_is_built": "the step's folder holds 0.67 MB without final/; with "
        "it about 1.1 MB",
    }


def counts() -> dict:
    return {
        "trainings": {
            "of_the_step": "2: arm R with training seed 90, 8,000 steps and 16,000 steps, "
            "each from its first weights (24,000 steps)",
            "of_the_rehearsal": "3 of 200 steps with training seed 91 (A, B and C); run C is "
            "started twice, because its first start is killed after the weights of step 100 "
            "are written (600 steps that count, and at least 100 that are moved aside)",
            "process_starts": 6,
            "no_second_arm_and_no_rule": True,
        },
        "sets_of_weights": {
            "kept_on_disk": 34,
            "scored": "17 of the two runs (the sixteen looks of the long run, of which the "
            "sixteenth is its end, and the end of the short run) and 2 of rehearsal run A",
            "kept_and_not_scored": "the 7 sets that the short run keeps before its end "
            "(ruling 20), and the weights of rehearsal runs B and C",
        },
        "looks": {
            "of_the_long_run": 16,
            "the_end_of_the_short_run": 1,
            "of_the_rehearsal": 2,
            "in_all": 19,
            "each_by_two_scorers": True,
        },
        "scored_volumes": {
            "distinct_volumes_that_are_scored": "the 16 held volumes of the four development "
            "eyes (sealed) and, for the search of the thresholds alone, the 12 random volumes "
            "of the two threshold eyes (never written)",
            "scorings_of_development_volumes_by_each_scorer": "17 x 16 = 272 in the two runs "
            "and 2 x 16 = 32 in the rehearsal: 304 by each scorer, 608 in all, every one into "
            "sealed/",
            "volumes_predicted_for_the_thresholds": "19 x 12 = 228 (204 and 24); each is cut "
            "at 19 levels for L and for U, and no score of that search is written",
            "losses_on_the_fixed_windows": "19, each on the same 64 windows of the training "
            "volumes; shown as they are",
        },
        "what_is_shown_of_the_scores": {
            "moves": "for U and L in three rows, U in three bands and the score without a "
            "threshold: 16 moves of the looks of the long run against the end of the short "
            "run, of which the sixteenth is the move between the two ends; each with its "
            "spread over eyes and over scans; and the fifteen steps between neighbouring looks "
            "for U in the row 'all'",
            "spreads": "at each of the two ends, for U and for L: one spread between the "
            "four eyes and one between the scans of an eye, with their counts: 8 standard "
            "deviations in all",
            "levels": "none",
        },
        "eyes_and_networks": "22 eyes, each grown twice (44 growths, 22 networks kept); 12 "
        "networks with every row drawn, of six eyes, each grown twice (24 growths, none kept)",
        "volumes_and_checks": "136 volumes in 22 fields (96 + 12 + 12 + 16); 142 scans "
        "checked with the six of the control; 24 asked",
        "counts_of_the_base_of_U": "22 with the defaults and 12 with every row drawn: 34",
    }


def seeds(digest: str) -> list[dict]:
    use = (
        "step 0 of the second 3D experiment; text_of_step_0.md with the SHA-256 "
        f"{digest} (if the text is changed before it is fixed, the digest of the fixed text)"
    )
    maker = (
        f"the package at commit {COMMIT} (the grower, wt/eyes_8afc4d2), 3 mm at the fovea, "
        "with its defaults; volumes by the unchanged maker of 3D-1"
    )
    training = [[55800000 + 100 * n, 55800005 + 100 * n] for n in range(1, 17)]
    return [
        {
            "kind": "eye",
            "numbers": "558001 to 558016",
            "runs": [[558001, 558016]],
            "what_the_entry_says": "training eyes of step 0: grown; arm R is trained on "
            "their 96 random scans, twice, and three times for 200 steps in the rehearsal",
            "more_exactly": "each grown twice with the same bytes; six random scans of each "
            "made into volumes; C1 to C4 printed and not asked; the base of U counted",
            "for_a_new_test": "seen: grown and trained on",
            "use": use,
            "maker": maker,
        },
        {
            "kind": "eye",
            "numbers": "385001, 385002",
            "runs": [[385001, 385002]],
            "what_the_entry_says": "threshold eyes of step 0: grown, and grown again in two "
            "ways with every row drawn for a count; the thresholds of every look and end are "
            "set on their random scans; the checks are asked of their 24 scans; six scans of "
            "385001 as built are the control",
            "more_exactly": "each grown twice; four networks with every row drawn, each grown "
            "twice, counted and removed; six random and six held scans of each made into "
            "volumes; C1 to C4 asked of all 24",
            "for_a_new_test": "seen: grown, and a network's cuts were set on them",
            "use": use,
            "maker": maker + "; the networks of the second count with every row drawn",
        },
        {
            "kind": "eye",
            "numbers": "385003 to 385006",
            "runs": [[385003, 385006]],
            "what_the_entry_says": "development eyes of step 0: grown, and grown again in two "
            "ways with every row drawn for a count; arm R is scored on their 16 held scans at "
            "the sixteen looks of the long run, at the end of the short run and at the two "
            "looks of the rehearsal, and the scores are sealed; the form of the later "
            "experiment is chosen with them",
            "more_exactly": "each grown twice; eight networks with every row drawn, each "
            "grown twice, counted and removed; four held scans of each made into volumes; "
            "C1 to C3 printed, never C4; moves and, at the two ends, spreads are shown; the "
            "later protocol takes other eyes for its own check on the length (ruling 13); no "
            "rule without learning is scored on their volumes until the later protocol is "
            "fixed",
            "for_a_new_test": "seen: grown and scored; they served the choice of the form",
            "use": use,
            "maker": maker + "; the networks of the second count with every row drawn",
        },
        {
            "kind": "eye",
            "numbers": "558017 to 558020, 385007 to 385010",
            "runs": [[558017, 558020], [385007, 385010]],
            "what_the_entry_says": "set aside by step 0 for a seed that the package refuses "
            "(3.3)",
            "more_exactly": "not grown unless the package refuses a seed of that part; the "
            "lowest is taken first and entered when it is taken",
            "for_a_new_test": "reserved",
            "use": use,
            "maker": maker,
        },
        {
            "kind": "scan",
            "numbers": "the 124 seeds 100 e + q: 55800100 to 55800105, 55800200 to 55800205, "
            "and so on to 55801600 to 55801605 (96); 38500100 to 38500105 and 38500200 to "
            "38500205 (12); 38500300 to 38500303, 38500400 to 38500403, 38500500 to 38500503 "
            "and 38500600 to 38500603 (16)",
            "runs": training
            + [[38500100, 38500105], [38500200, 38500205]]
            + [[38500000 + 100 * n, 38500003 + 100 * n] for n in range(3, 7)],
            "what_the_entry_says": "the scans of step 0",
            "more_exactly": "the instrument's seeds of the scans; a seed of a threshold eye "
            "serves the scan of the random and of the held family, and the six of eye 385001 "
            "also the control as built, which is made in memory and never written; every "
            "other random field of a scan comes from default_rng([e, q, family, stream])",
            "for_a_new_test": "seen",
            "use": use,
            "maker": "the unchanged volume maker of 3D-1 (maker's digest da11a0ae...3a2c) on "
            "its frozen copy of the instrument, preset angiovue_3mm",
        },
        {
            "kind": "training",
            "numbers": "90, 91",
            "runs": [[90, 91]],
            "what_the_entry_says": "the two runs and the rehearsal of step 0; the later test "
            "uses neither",
            "more_exactly": "90: both runs of arm R, 8,000 and 16,000 steps, the same first "
            "weights, windows from the generators [0, 90, 8000] and [0, 90, 16000]. 91: the "
            "three trainings of the rehearsal, 200 steps each, generator [0, 91, 200]. The "
            "fixed windows of the loss come from the generator [0, 99], as in 3D-1",
            "for_a_new_test": "used by this step; the later test uses neither",
            "use": use,
            "maker": "train_step0.py, the changed copy of 3D-1's train.py",
        },
        {
            "kind": "not an entry",
            "numbers": "what the step does not touch, said as a sentence so that no number "
            "of it stands as a seed: the thousand that the register keeps for the test eyes "
            "of the later experiment and the scan seeds of its fields; the tube fields; and "
            "the two numbers that rule 5 leaves out of the development range",
        },
    ]


def main() -> int:
    text = TEXT.read_text()
    applied = json.loads((HERE / "applied.json").read_text())
    digest = hashlib.sha256(TEXT.read_bytes()).hexdigest()
    if digest != applied["sha256_of_the_text"]:
        raise SystemExit("The text is not the one that apply.py wrote last.")
    words = len(text.split())

    by_ruling: dict[str, list[str]] = {}
    for change in applied["changes"]:
        for name in (piece.strip() for piece in change["rulings"].split(",")):
            by_ruling.setdefault(name, []).append(f"{change['place']} ({change['id']})")

    said = runpy.run_path(str(HERE / "said.py"))["SAID"]
    rulings = []
    for number in range(1, 22):
        entry = said["rulings"][number]
        rulings.append(
            {
                "ruling": f"R{number}: {entry['in_short']}",
                "places_changed": by_ruling.get(f"R{number}", []),
                "already_done_by_the_mender": entry["already_done_by_the_mender"],
                "how_it_reads_now": entry["how_it_reads_now"],
            }
        )
    page = said["page_for_the_owner"]
    if len(page.split()) > 250:
        raise SystemExit(f"The page for the owner has {len(page.split())} words.")

    made = applied["made_of"]
    before = (HERE / "mended_text_of_step_0.md").read_text().rstrip("\n").split("\n")
    after = text.rstrip("\n").split("\n")
    matcher = difflib.SequenceMatcher(None, before, after, autojunk=False)
    kept = sum(block.size for block in matcher.get_matching_blocks())
    left = [
        line.replace("@CHANGES@", str(len(applied["changes"])))
        .replace("@KEPT@", f"{kept:,}")
        .replace("@LINES@", f"{len(before):,}")
        for line in said["left_as_the_mender_had_it"]
    ]
    out = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "text": str(TEXT),
        "sha256_of_the_text": digest,
        "words": words,
        "lines": applied["lines"],
        "made_of": {
            "the_mended_text": made,
            "how": "apply.py applies the changes of edits_1.txt to edits_4.txt to the copy "
            "of the mended text. Each change names old words that stand in the text exactly "
            "once, and new words. The time, the free disk and the digests of the mended text "
            "and of the two files of rulings are filled in by the script, and every digest of "
            "the text is held against its file. Everything else is the mended text to the "
            "byte.",
            "changes": len(applied["changes"]),
            "the_time_of_the_text": applied["filled_in_here"]["WRITTEN"] + " UTC",
            "running_apply_py_again": "gives another time in the text and so another digest; "
            "this file belongs to the digest above",
        },
        "the_rulings_as_they_stand": {
            "RULINGS_OF_THE_COORDINATOR_0959.md": applied["filled_in_here"]["SHA_RULINGS_0959"],
            "RULINGS_OF_THE_COORDINATOR_1045.md": applied["filled_in_here"]["SHA_RULINGS_1045"],
            "where_the_text_holds_them": by_ruling.get("R16-R21", []),
        },
        "rulings": rulings,
        "worked_out_again": {
            "machine_hours": machine_hours(text),
            "disk": disk(text),
            "trainings_looks_and_scored_volumes": counts(),
        },
        "seeds_for_the_register": seeds(digest),
        "left_as_the_mender_had_it": left,
        "questions_for_the_coordinator": said["questions_for_the_coordinator"],
        "page_for_the_owner": page,
        "words_of_the_page_for_the_owner": len(page.split()),
        "to_fix_the_text": said["to_fix_the_text"],
        "what_was_read_and_run": said["what_was_read_and_run"],
        "not_known": said["not_known"],
    }
    (HERE / "apply.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    hours_ = out["worked_out_again"]["machine_hours"]
    print(digest, words)
    print("hours:", hours_["sum_of_the_rows_as_the_text_has_them"], hours_["sum_by_this_arithmetic"])
    print("without priority:", hours_["without_priority"]["the_whole_step"]["hours"])
    print("disk:", out["worked_out_again"]["disk"]["sum_of_the_rows_as_the_text_has_them"])
    print("page:", len(page.split()), "words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
