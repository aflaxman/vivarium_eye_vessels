"""Writes ``report/third.json``: the result of the third hand, in full.

    /opt/vev/bin/python -B write_third.py

Reads ``again.json`` and ``hold.json`` beside itself, the two makings' output files,
``rules/rules.json`` and the text that was written before any score was opened.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Any

import again
from hold import DECIDING

HERE = Path(__file__).resolve().parent
RUNS = again.RUNS
OUT = HERE.parent / "third.json"
EDGE = 1e-5  # the coordinator's amendment A26, point 7


def edge_distances(d: list[float], margin: float, bound: float | None) -> dict[str, float]:
    """The distances of amendment A26, point 7, for one difference."""
    mean, sd = again.mean_of(d), again.sd_of(d)
    found = {
        "a d_i and 0": min(abs(v) for v in d),
        "the mean and +m": abs(mean - margin),
        "the mean and -m": abs(mean + margin),
        "the mean less twice the spread": abs(mean - 2.0 * sd),
        "minus the mean less twice the spread": abs(-mean - 2.0 * sd),
    }
    if bound is not None:
        found["a d_i and +b or -b"] = min(min(abs(v - bound), abs(v + bound)) for v in d)
        found["b less (the mean plus twice the spread)"] = abs(bound - (mean + 2.0 * sd))
        found["b less (the size of the mean plus twice the spread)"] = abs(
            bound - (abs(mean) + 2.0 * sd)
        )
    return found


def edges(mine: dict[str, Any], making: dict[str, Any]) -> dict[str, Any]:
    least = (math.inf, "", "")
    at_an_edge = []
    held = 0
    for row, entry in making.items():
        for part, steps in (("comparisons", str(entry["read_at_steps"])), ("comparisons_at_2000_steps", "2000")):
            for key, theirs in entry[part].items():
                if key not in DECIDING[row]:
                    continue
                d = mine["rows"][row]["comparisons"][steps][DECIDING[row][key]]["d"]
                held += 1
                for name, distance in edge_distances(d, theirs["margin"], theirs["bound"]).items():
                    where = f"{row}, {steps} steps, {key}: {name}"
                    if distance < least[0]:
                        least = (distance, where, name)
                    if distance <= EDGE:
                        at_an_edge.append({"where": where, "distance": distance})
    return {
        "differences_held": held,
        "least_distance": least[0],
        "where_the_least_distance_is": least[1],
        "at_an_edge_1e-5": at_an_edge,
        "within_1e-9": [e for e in at_an_edge if e["distance"] <= 1e-9],
    }


def caught_pattern(making: dict[str, Any]) -> dict[str, Any]:
    """A number stands beside every difference that does not count at +m, and none beside
    one that does (protocol, section 5; silence 6)."""
    wrong = []
    held = 0
    for row, entry in making.items():
        for part in ("comparisons", "comparisons_at_2000_steps"):
            for key, c in entry[part].items():
                held += 1
                if (c["caught_nine_in_ten"] is None) != bool(c["counts_at_plus_margin"]):
                    wrong.append(f"{row} {part} {key}")
    return {"held": held, "not_as_the_text_asks": wrong}


def best_rule_is_the_highest_on_eye_6006() -> dict[str, Any]:
    rules = json.loads((RUNS / "rules" / "rules.json").read_text())
    found = {}
    for number, named in rules["best_rule"].items():
        scores = {
            rule: float(entry[number]["mean_score_in_the_search"])
            for rule, entry in rules["rules"].items()
        }
        top = max(scores.values())
        first = min((rule for rule, value in scores.items() if value == top), key=lambda r: int(r[4:]))
        found[number] = {"named": named, "highest_in_the_search_on_eye_6006": first, "same": named == first}
    return {
        "field": rules["field"],
        "family": rules["family"],
        "scans": rules["scans"],
        "by_number": found,
        "same": all(v["same"] for v in found.values()),
    }


def guard_table(mine: dict[str, Any]) -> list[dict[str, Any]]:
    table = []
    for arm, entry in mine["trained_out"]["from_the_records"].items():
        for label, (short, long) in {"at_2000": (2000, 4000), "at_4000": (4000, 8000)}.items():
            if label not in entry:
                continue
            e = entry[label]
            table.append(
                {
                    "arm": arm,
                    "asked_at_steps": short,
                    "run_of_seed_0": again.run_name(arm, 0, short),
                    "its_twin": again.run_name(arm, 0, long),
                    "file_and_key": f"harness/runs/{{run}}/record.json -> fixed_windows_lumen_loss",
                    f"loss_at_{short}": e[f"loss_at_{short}"],
                    f"loss_at_{long}": e[f"loss_at_{long}"],
                    "ratio": e["ratio"],
                    "line": again.LINE,
                    "ratio_less_line": e["ratio_less_line"],
                    "word": e["word"],
                    "the_twin_loss_at_which_the_word_would_turn": e["longer_loss_at_which_the_word_turns"],
                    "the_twin_loss_would_have_to_move_by": e["longer_loss_would_have_to_move_by"],
                    "that_is_a_share_of_the_twin_loss_of": e["longer_loss_would_have_to_move_by_share"],
                    "the_loss_fell_by_share": e["loss_fell_by_share"],
                }
            )
    return table


def main() -> None:
    mine = json.loads((HERE / "again.json").read_text())
    held = json.loads((HERE / "hold.json").read_text())
    makings = {
        name: json.loads((RUNS / "makings" / f"{name}.json").read_text())
        for name in ("making_1", "making_2")
    }
    rule_text = (HERE / "rule_written_before_any_score.txt").read_text()
    exact_held = json.loads((HERE / "exact.json").read_text())
    assert exact_held["same"] and not exact_held["within_with_the_ends_differs_from_without"]
    clock = subprocess.run(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True, check=True
    ).stdout.strip()

    m1 = held["against_the_makings"]["making_1"]
    m2 = held["against_the_makings"]["making_2"]
    deciding = m1["deciding"]
    edge = edges(mine, makings["making_1"])
    pattern = caught_pattern(makings["making_1"])
    best = best_rule_is_the_highest_on_eye_6006()
    table = guard_table(mine)
    records = mine["trained_out"]["from_the_records"]
    against_file = mine["trained_out"]["against_trained_out_json"]
    twins = {
        run: checks
        for entry in records.values()
        for run, checks in entry["the_twin_is_the_run_named"].items()
    }
    nearest = min(table, key=lambda row: abs(row["ratio_less_line"]))
    rows_and_arms = {
        row: {
            "arms_by_the_text": list(arms),
            "word_of_each_arm_at_2000": {a: records[a]["at_2000"]["word"] for a in arms},
            "read_at_steps": mine["rows"][row]["guard"]["read_at"],
            "word_of_each_arm_at_4000": {a: records[a].get("at_4000", {}).get("word") for a in arms},
            "arms_not_trained_out_at_the_steps_it_is_read_at": mine["rows"][row]["guard"].get(
                "arms_not_trained_out_at_4000", []
            ),
            "word_by_my_reading": mine["rows"][row]["word"],
            "word_of_making_1": makings["making_1"][row]["word"],
            "word_of_making_2": makings["making_2"][row]["word"],
            "reads_an_arm_that_was_not_trained_out_at_the_steps_it_is_read_at": bool(
                mine["rows"][row]["guard"].get("arms_not_trained_out_at_4000")
            ),
            "the_word_also_follows_if_only_the_arms_not_trained_out_at_2000_are_asked_at_4000": mine[
                "rows"
            ][row]["guard"].get(
                "guard_gives_the_word_if_only_the_arms_not_trained_out_at_2000_are_asked"
            ),
        }
        for row, arms in again.ARMS_OF_ROW.items()
    }

    numbers_again = {
        row: {
            steps: {
                name: {k: c[k] for k in ("d", "mean", "sd", "tests", "least_distance_from_an_edge")}
                for name, c in by_steps.items()
            }
            for steps, by_steps in entry["comparisons"].items()
        }
        for row, entry in mine["rows"].items()
    }

    count = deciding["numbers_held"]
    in_three_sentences = (
        f"A third hand that saw neither making wrote the rule down from the fixed texts and computed the "
        f"{count} deciding numbers of stage S again (the d_i, means and standard deviations of the 31 "
        f"deciding differences, at 2,000 and at 4,000 steps): all lie within "
        f"{deciding['largest_difference_of_a_number']:.0e} of both makings, all {deciding['tests_held']} "
        f"tests and {deciding['words_held']} words are the same, every row has the word 'not decided: not "
        f"trained out', and no row calls seeds 3 and 4. "
        f"The guard was computed again from the records of the trainings: the losses, ratios and words of "
        f"all eight arms are those of trained_out.json to the last digit; arm R, which every row reads, has "
        f"the ratios {records['R']['at_2000']['ratio']:.5f} at 2,000 steps and "
        f"{records['R']['at_4000']['ratio']:.5f} at 4,000 steps against the line 0.95, each 0.0026 below "
        f"it, so no word hangs on the last digits of a loss. "
        f"The scores are the same in the second scorer's file "
        f"({held['against_the_second_scorer']['numbers_held']:,} numbers, largest difference "
        f"{held['against_the_second_scorer']['largest_difference']:.1e}), the score files have the digests "
        f"of the freeze, and the one place where the third reading parted from the makings is a listed "
        f"silence (11 (c)) on which no word and no call rests here."
    )

    others = mine["trained_out"]["ratios_of_seeds_1_and_2_not_asked_by_the_text"]
    three = {
        arm: [records[arm]["at_2000"]["ratio"], entry["seed_1"]["ratio"], entry["seed_2"]["ratio"]]
        for arm, entry in others.items()
    }
    spans = {arm: max(v) - min(v) for arm, v in three.items()}
    one_side = [
        f"{arm} ({'below' if v[0] < again.LINE else 'above'})"
        for arm, v in three.items()
        if len({x < again.LINE for x in v}) == 1
    ]
    other_side = [
        arm
        for arm, v in three.items()
        if (v[0] < again.LINE) != (v[1] < again.LINE) and (v[1] < again.LINE) == (v[2] < again.LINE)
    ]
    assert len(one_side) + len(other_side) == len(three)
    frozen = held["against_the_freeze"]["files"]

    def short(name: str) -> str:
        digest = frozen[name]["sha256_now"]
        assert frozen[name]["same"]
        return f"{name} {digest[:8]}...{digest[-4:]}"

    records_of_seed_0 = [name for name in frozen if name.endswith("/record.json")]
    assert all(frozen[name]["same"] for name in records_of_seed_0)
    freeze_digest = held["against_the_freeze"]["freeze_sha256"]

    for_the_coordinator = [
        (
            "Numbers, tests, words. Of the 31 deciding differences as the rows list them (H less the best "
            "rule stands in S1 and in S2, K2 of R less 2D-V in S4-K and in S5), at 2,000 and at 4,000 steps, "
            "every d_i, "
            f"mean and standard deviation ({count} numbers) lies within "
            f"{deciding['largest_difference_of_a_number']:.1e} of making 1 and of making 2 (one file, byte for "
            f"byte); the {deciding['tests_held']} outcomes of tests and the {deciding['words_held']} words "
            "(word, word on three seeds, steps read at, the call of seeds 3 and 4, the cut, the best rule, "
            "the word 'trained out' of each arm of each row at both steps) are the same. Held beside, and "
            f"also the same: {m1['beside']['numbers_held']} numbers that no test reads (N with thresholds of "
            "eye 6006, the score without a threshold, R against 2D-P, the rows 'wide' and 'capillary' with "
            f"their recalls), {m1['caught_nine_in_ten']['held']} values of what a 'no' would have caught (by a "
            "copy of the frozen helper with the helper's digest), and the lists that the makings keep beside "
            "the word. In all "
            f"{count + m1['beside']['numbers_held'] + m1['caught_nine_in_ten']['held'] + held['keys_beside_the_word']['making_1']['numbers_held']:,} "
            "numbers of every kind were held against each making. Not one finding against a number, a test "
            "or a word."
        ),
        (
            "The one place where my reading parted from the makings is a silence that is listed and decided: "
            "place 11 (c) of reading/SILENCES.md (A26, point 6, c1). The makings give R less the best rule in "
            "the capillary rows (S1) and X less Z (S3) the bound +0.02 and call such a difference decided "
            "when it stays at or below it; the table of section 5 names only 'counts' for them, and I had "
            "read them as decided only when they count. It shows in the flag not_decided of five of the 62 "
            "differences and in the bound of eight (third.json, key against_the_makings."
            "where_my_reading_parts_from_the_makings, names them). The text is silent; the making holds the "
            "reading that was taken (the "
            "harder one: fewer second tries). No word and no call rests on it here: under a word of the guard "
            "no row calls seeds 3 and 4 (place 11 (e)), which is also how I had read it."
        ),
        (
            "The guard, computed again from harness/runs/{arm}_s0[_4000|_8000]/record.json, key "
            "fixed_windows_lumen_loss: the 28 losses, 14 ratios and 14 words are those of trained_out.json "
            f"(largest difference {against_file['largest_difference']}). Ratio less the line 0.95, at 2,000 "
            "steps (twin of 4,000 over seed 0): "
            + ", ".join(
                f"{r['arm']} {r['ratio_less_line']:+.4f} ({r['word']})" for r in table if r["asked_at_steps"] == 2000
            )
            + ". At 4,000 steps (twin of 8,000 over the run of 4,000): "
            + ", ".join(
                f"{r['arm']} {r['ratio_less_line']:+.4f} ({r['word']})" for r in table if r["asked_at_steps"] == 4000
            )
            + ". third.json, key the_guard.table, has every loss, the loss at which each word would turn, and "
            "how far that is."
        ),
        (
            "How near the line. R lies 0.0026 below it at both steps: its twin's loss would have had to be "
            f"{table[0]['that_is_a_share_of_the_twin_loss_of'] * 100:.2f} % higher at 2,000 steps and "
            f"{table[1]['that_is_a_share_of_the_twin_loss_of'] * 100:.2f} % higher at 4,000 for the word to "
            f"turn. The nearest of all is {nearest['arm']} at {nearest['asked_at_steps']:,} steps "
            f"({nearest['ratio_less_line']:+.5f}: 'trained out' by "
            f"{abs(nearest['that_is_a_share_of_the_twin_loss_of']) * 100:.3f} % of its twin's loss); no row's "
            "word rests on it, because S3 reads R as well. The losses stand with sixteen digits and the "
            "nearest gap is in the fourth, so no word is decided by the last digits of a loss or by the "
            "arithmetic. What is not known: how much the ratio at 4,000 steps moves from seed to seed, since "
            "the text asks the line of seed 0 only and each arm has one twin of 8,000 steps."
        ),
        (
            "Outside the rule, for the coordinator to use or leave: the runs of seeds 1 and 2 at 2,000 and at "
            "4,000 steps wrote the same loss on the same 64 windows, so the ratio at 2,000 steps can be read "
            "for three seeds of the six arms that were trained again. The text does not ask it and no word "
            "reads it. Seed 0, 1, 2: "
            + "; ".join(
                f"{arm} {records[arm]['at_2000']['ratio']:.4f}, "
                f"{entry['seed_1']['ratio']:.4f}, {entry['seed_2']['ratio']:.4f}"
                for arm, entry in mine["trained_out"]["ratios_of_seeds_1_and_2_not_asked_by_the_text"].items()
            )
            + f". Between the three seeds of one arm the ratio moves by {min(spans.values()):.3f} to "
            f"{max(spans.values()):.3f}, which is more than the {abs(records['R']['at_2000']['ratio_less_line']):.4f} "
            "that R's seed 0 lies from the line. All three seeds lie on one side of the line for "
            + ", ".join(one_side)
            + "; seed 0 lies on the other side than seeds 1 and 2 for "
            + " and ".join(other_side)
            + ". If the report gives these, it gives them as numbers of the training side that the guard "
            "does not read, and it changes no word by them."
        ),
        (
            "One place where the text is short and that I did not find in the 64 listed silences: 4.2 names "
            "the line (not below 0.95 times the loss of seed 0) for 2,000 steps; of 4,000 steps it says only "
            "that a twin of 8,000 steps of seed 0 'says whether 4,000 was enough'. The harness holds the twin "
            "of 8,000 steps to the same line against the run of 4,000 steps of seed 0, and so did I, before I "
            "opened a record. I know no other reading; the report may say in one sentence that the same line "
            "was used."
        ),
        (
            "The twin of every arm is the run that the text names: seed 0 again, the same 30 files with the "
            "same digests, the same family, fields, window, batch, rate, weight decay and loss weights, the "
            "generator of windows [arm, 0, 4000] (and [arm, 0, 8000]) as the protocol's 12.6 and addendum 2, "
            "1.6, name it, a curve with a row every 50 steps up to the last step; the schedule is stretched "
            "by the code (train.py: rate_factor(step, steps)), which I read and did not run. All "
            f"{len(twins)} twins pass all eight checks: {all(c['all'] for c in twins.values())}."
        ),
        (
            "Which rows read which arms, by the text: S1 R, H; S2 H, R; S2x R, X; S3 R, Z, X; S4 R, N; S4-K "
            "R, N, 2D-V; S5 R, 2D-V. Every row reads R; R was not trained out at 2,000 steps, so every row is "
            "read at 4,000 steps, and R was not trained out at 4,000 either: every row that the makings give "
            "the word 'not decided: not trained out' reads an arm that was not trained out at the steps it "
            "is read at. S1 and S2 read a second such arm, H. The word is the same whichever way silence 24 "
            "is read (the twin of 8,000 steps of every arm of the row, or only of the arms that were not "
            "trained out at 2,000)."
        ),
        (
            f"Second scorer: for every run of every arm (42 runs: six each of R, H, N, Z, X and 2D-V, three "
            f"each of 2D-P and R0; N also with its thresholds of eye 6006) and for the 28 searches of the "
            f"rules, every score that a test reads (L and U in the rows 'all' and 'capillary', K2 in both "
            f"forms, P on the three labels, the rate e) was held volume by volume against "
            f"scores_second.json, the same volumes found by the folder of the answers and the name of the "
            f"scan: {held['against_the_second_scorer']['numbers_held']:,} numbers, largest "
            f"difference {held['against_the_second_scorer']['largest_difference']:.1e}, none above 1e-6, none "
            f"that one scorer has alone. Every main score is the mean of its twelve main test volumes "
            f"({held['main_against_per_volume']['numbers_held']} numbers, largest difference "
            f"{held['main_against_per_volume']['largest_difference']:.1e}); in none of the twelve main test "
            "volumes of any run or rule was a score that a test reads no number (addendum 2, 1.5, asks the "
            "report to say in how many volumes that happened: in none)."
        ),
        (
            "Digests: "
            + ", ".join(short(n) for n in ("scores.json", "scores_second.json", "trained_out.json",
                                           "test_eyes_begun.json", "rules/rules.json"))
            + f" and the {len(records_of_seed_0)} records of the runs of seed 0 have the SHA-256 that "
            f"freeze.json ({freeze_digest[:8]}...{freeze_digest[-4:]}, "
            f"{held['against_the_freeze']['files_in_the_freeze']:,} files) holds for them. "
            "scores_step_11.json, step_11.json and STEP_11_ENDED do not exist."
        ),
        (
            f"No comparison lies at an edge. With binary floating point no mean lies within 1e-9 of a margin "
            f"or a bound; by the distances of A26, point 7, the least over the 62 deciding differences is "
            f"{edge['least_distance']:.1e} (third.json, key against_the_makings.edges, says where), above "
            "the 1e-5 of that point. I made the tests a second time in exact arithmetic on the decimal "
            "numbers that scores.json holds, which is the arithmetic of the reading taken (third/exact.py): "
            f"all {exact_held['tests'] // 2} outcomes of tests are again those of each making, and 'within' "
            "comes out the same with and without the ends in every difference. So the choice of arithmetic "
            "(silence 2) and of the ends of 'within' "
            "(silence 4, where I "
            "had read 'with the ends' and the reading taken is 'without') changes no test."
        ),
        (
            "The best rule that rules/rules.json names for each of the four numbers (rule4 each time) is the "
            f"rule with the highest mean score in the search on eye 6006, held family: {best['same']}. No "
            "score of a test eye enters that choice."
        ),
        (
            "A caution for whoever writes the report. third.json and third/again.json hold the outcome of "
            "every test as true or false, because the task asks that every test be held against the makings, "
            "and the makings keep lists beside the word (passes_on, stays_on, counts_in, word_of_the_score, "
            "z_loss_not_told). By guard (1) none of them is a word of a row, and by places 29 and 30 of "
            "SILENCES.md the report gives no summary word of a row under the guard, only its differences as "
            "numbers. I wrote no word 'that the tests would have given' anywhere."
        ),
        (
            "What I saw that the task did not give me: after my numbers were computed and held, a search "
            "for the silence of the capillary rows printed five lines of reading/records/FORMAT.md, part 2.4 "
            "(four rows of its table of comparisons and the line 'The bound of X-Z.* and of R-rule.*."
            "capillary enters no word; it is read by not_decided alone (SILENCES 11)'). Nothing of my reading "
            "or my numbers was changed after it. I opened no file of reading/a, reading/b or report/tables."
        ),
    ]

    not_done = [
        "The loss on the 64 fixed windows was not computed again from the weights: that needs the harness's "
        "training code and its cache, and this task reads files. The losses are those that each training "
        "wrote into its record.",
        "No score was computed again from the saved answers and the truth: the second scorer does that, and "
        "its numbers were held against the harness's.",
        "The names of the sentences that each row of a making carries (FORMAT.md, 2.9) were not held against "
        "the texts: part 2 of the format was not mine to read.",
        "Step 11: nothing to compute, because no row calls seeds 3 and 4 and its files do not exist.",
        "The differences on five seeds: none exist.",
    ]
    not_checked = [
        "That the training code which ran is train.py as it stands now (I read it for the place of the loss "
        "and for the schedule; I did not hold the harness's files against the digests of the gate).",
        "That the fixed set of 64 windows is the same set in the run of 2,000 steps and in its twin beyond "
        "what the records show: the same code, the same generator [arm, 99] and the same files with the same "
        "digests.",
        "How far the ratio of the guard moves between seeds at 4,000 steps: each arm has one twin of 8,000 "
        "steps.",
        "The 1,798 files of the freeze other than the five score files and the 22 records of seed 0.",
        "print_scores.py's printed file (report_printed_0248.txt) was not read by me and not held against "
        "the makings.",
        "The digests of harness/reading.sha256 against the files of reading/a and reading/b (I do not open "
        "those folders); of the frozen helper I checked that my copy has the digest that the protocol's "
        "12.8 and reading.sha256 name.",
    ]

    result = {
        "what": "Stage S of experiment 3D-1: the deciding numbers computed again by a third hand",
        "written": clock,
        "result_file": str(OUT),
        "count": count,
        "count_is": "the deciding numbers held against each making to 1e-9: 186 d_i, 62 means and 62 "
        "standard deviations of the 31 deciding differences as the rows list them (27 apart from the "
        "four that stand in two rows), at 2,000 and at 4,000 steps",
        "in_three_sentences": in_three_sentences,
        "files": [
            str(OUT),
            str(HERE / "rule_written_before_any_score.txt"),
            str(HERE / "again.py"),
            str(HERE / "again.json"),
            str(HERE / "hold.py"),
            str(HERE / "hold.json"),
            str(HERE / "exact.py"),
            str(HERE / "exact.json"),
            str(HERE / "write_third.py"),
            str(HERE / "power_of_the_rule_copy.py"),
        ],
        "who": "A third hand: it wrote neither making, opened no file of reading/a, reading/b or "
        "report/tables, and read of the format only part 1 (where a score stands in the files) but for the "
        "five lines named under for_the_coordinator.",
        "order_of_the_work": [
            "03:19 to 03:21 UTC on 6 December 2026: the three fixed texts read (digests as fixed); the rule "
            "and the guard written down in rule_written_before_any_score.txt before any file of scores, any "
            "record, trained_out.json, FORMAT.md or a making was opened.",
            "Then FORMAT.md part 1, the harness's train.py and the names of the keys of scores.json and "
            "rules.json; again.py written and run (03:23 UTC) before a making was opened.",
            "Then the makings' output files opened and hold.py written; SILENCES.md, COORDINATOR.md (A26, "
            "points 5 to 12) and DISCLOSURES.md read for the places where the readings part.",
            "After the makings were seen, again.py was changed in what it writes beside the numbers (the "
            "distance from an edge, the check of the twins, the ratios of seeds 1 and 2; a word 'by the tests "
            "alone' that I had computed row by row was taken out, because under the guard no row has one). "
            "No number, test or word of the first run changed: hold.py gave the same counts before and after.",
            "03:40 UTC: the coordinator's note of 03:39 UTC in the report's folder was read. Nothing of this "
            "work changes by it; its point 5 (the keys of 'extra' that hold outcomes of tests are not "
            "carried in the report) is the caution that this result gives as well. The folder report/tables "
            "appeared meanwhile and was not opened.",
            "03:42 UTC: the tests were made once more in exact arithmetic (exact.py); nothing differed.",
        ],
        "the_rule_in_my_own_words": {
            "file": str(HERE / "rule_written_before_any_score.txt"),
            "sha256": again.sha256_of(HERE / "rule_written_before_any_score.txt"),
            "text": rule_text,
        },
        "inputs_sha256": mine["inputs"],
        "step_11": mine["step_11"],
        "cut": mine["cut"],
        "best_rule": mine["best_rule"],
        "best_rule_is_the_highest_in_the_search_on_eye_6006": best,
        "numbers_computed_again": {
            "THE_GUARD_GIVES_THESE_NUMBERS_NO_WORD": "Every row reads arm R, which was not trained out at "
            "2,000 steps and not at 4,000 steps. By the protocol (4.2; section 5, guard 1) no row has a "
            "word from these numbers at either number of steps. The outcomes of the tests stand here only "
            "so that each can be held against the makings.",
            "where_they_come_from": "harness/runs/scores.json -> runs -> {arm}_s{seed} (2,000 steps) or "
            "{arm}_s{seed}_4000 -> own -> main -> {score}; a rule: rules -> main -> {best rule}_{number} -> "
            "{number}, the best rule from harness/runs/rules/rules.json -> best_rule. d_i = first less "
            "second, seed by seed; mean; standard deviation with n - 1.",
            "score_of_the_best_rule": mine["score_of_the_best_rule"],
            "rows": numbers_again,
            "the_scores_of_each_arm_and_seed": "third/again.json -> rows -> {row} -> comparisons -> {steps} "
            "-> {difference} -> first, second",
        },
        "against_the_makings": {
            "making_1_sha256": held["makings_sha256"]["making_1"],
            "making_2_sha256": held["makings_sha256"]["making_2"],
            "the_two_files_are_one_byte_for_byte": held["makings_sha256"]["making_1"]
            == held["makings_sha256"]["making_2"],
            "deciding": {
                "making_1": {k: v for k, v in m1["deciding"].items()},
                "making_2": {k: v for k, v in m2["deciding"].items()},
            },
            "beside_read_by_no_test": {"making_1": m1["beside"], "making_2": m2["beside"]},
            "what_a_no_would_have_caught": {
                "making_1": m1["caught_nine_in_ten"],
                "making_2": m2["caught_nine_in_ten"],
                "a_number_exactly_where_the_difference_does_not_count_at_plus_m": pattern,
                "how": "a copy of protocol/power_of_the_rule.py in my folder, SHA-256 "
                "f1b6694ca34946f36c2c6237df4a1899cc91cffe4cc344845f2979b610dc485e as the protocol's 12.8 "
                "names; the frozen file was read, not run",
            },
            "keys_beside_the_word": held["keys_beside_the_word"],
            "where_my_reading_parts_from_the_makings": {
                "the_bound_of_a_difference": m1["margins_and_bounds"],
                "not_decided_of_one_difference": m1["not_decided_of_a_difference"],
                "the_same_for_making_2": json.dumps(m1["margins_and_bounds"]).replace("making_1", "M")
                == json.dumps(m2["margins_and_bounds"]).replace("making_2", "M")
                and json.dumps(m1["not_decided_of_a_difference"]).replace("making_1", "M")
                == json.dumps(m2["not_decided_of_a_difference"]).replace("making_2", "M"),
                "who_is_right": "The text is silent. Section 5 defines 'counts', 'stays' and 'not decided' "
                "for any two arms and a score, and the table names only 'counts at +0.05' for R less the "
                "best rule in the capillary rows (S1: 'all four count at +0.05'; the fail reads 'the row "
                "\"all\" of L, or of U') and for X less Z (S3: 'Arm X is not read by the fail'). Whether "
                "such a difference is 'decided' when it stays at or below +0.02 matters only for the call "
                "of seeds 3 and 4 (addendum 1, A.15, point 3: 'the test is not decided and the standard "
                "deviation of that score's d_i is above half the margin'). It is place 11 (c) of "
                "reading/SILENCES.md: 'a difference is decided when it counts, with either sign, or stays', "
                "taken as the harder reading (fewer second tries) by amendment A26, point 6 (c1). The "
                "makings hold the reading that was taken; mine was the other reading. No word and no call "
                "rests on it in this record: every row has a word of the guard, and under it no row calls "
                "(place 11 (e)).",
                "silences_that_my_reading_touched": {
                    "2": "arithmetic at an edge: I used binary floating point, the reading taken is exact "
                    "decimal arithmetic; no number lies near an edge, so no test differs",
                    "4": "'between -b and +b': I read it with the ends, the reading taken is without; no "
                    "d_i lies within 1e-5 of a bound, so no test differs",
                    "5": "'the size of the mean plus twice the standard deviation': |mean| + 2 sd, as taken",
                    "9": "the fail of S2 in a score where H is no ceiling: my text left it open; under the "
                    "guard it is not reached",
                    "10": "the fail of S5 in K2: both forms, as taken",
                    "11": "(c) differs as said above; (e) no call under a word of the guard, as taken",
                    "24": "whose twin of 8,000 steps: computed both ways; the same word in every row",
                    "29": "no key of a row holds a word of the reading under the guard: I give none",
                },
            },
            "edges": edge,
            "in_exact_arithmetic_on_the_decimal_numbers_of_the_record": {
                "what": "third/exact.py: the d_i, the mean and the variance as fractions of the decimal "
                "numbers of scores.json, no root taken; the tests of every deciding difference at the "
                "making's margin and bound, 'within' without the ends as the reading taken has it; both "
                "makings (so each count is twice that of one making)",
                **exact_held,
            },
        },
        "against_the_second_scorer": {
            k: v for k, v in held["against_the_second_scorer"].items() if k not in ("by_run", "by_rule")
        },
        "against_the_second_scorer_by_run": {
            run: v for run, v in held["against_the_second_scorer"]["by_run"].items()
        },
        "main_against_the_mean_of_the_volumes": held["main_against_per_volume"],
        "against_the_freeze": held["against_the_freeze"],
        "the_guard": {
            "what_the_line_reads": "Written before any record was opened (rule_written_before_any_score.txt, "
            "part F): for one run, the lumen loss as the training computes it, as the mean over the batches "
            "of a fixed set of 64 windows of the arm's own training volumes (32 batches of two windows; 16 "
            "of four for a 2D reference), drawn once with the generator [arm, 99], no changes of the values. "
            "An arm is trained out at 2,000 steps when the loss of its twin (seed 0 again, the same data, the "
            "schedule stretched to 4,000 steps) is not below 0.95 times the loss of seed 0. Where an arm of a "
            "reading is not trained out, all arms of the reading are read at 4,000 steps, and a twin of 8,000 "
            "steps of seed 0 says whether 4,000 was enough; if not, the word of the reading is 'not decided: "
            "not trained out'.",
            "line": again.LINE,
            "where_a_loss_stands": "harness/runs/{arm}_s0/record.json, {arm}_s0_4000/record.json, "
            "{arm}_s0_8000/record.json -> fixed_windows_lumen_loss (train.py, fixed_windows_loss, written "
            "into the record at the end of each training)",
            "table": table,
            "against_trained_out_json": {
                "numbers_held": against_file["numbers_held"],
                "largest_difference": against_file["largest_difference"],
                "words_held": len(against_file["rows"]),
                "same": against_file["same"],
                "line_of_the_file": against_file["line_of_the_file"],
            },
            "against_the_rows_of_the_makings": "each row of a making holds the word of each of its arms at "
            "2,000 and at 4,000 steps and no loss: 32 words a making (and 4 beside, of 2D-P), all the same "
            "as mine; counted among the 75 words above",
            "the_twin_is_the_run_that_the_text_names": twins,
            "nearest_to_the_line": {
                "arm": nearest["arm"],
                "asked_at_steps": nearest["asked_at_steps"],
                "ratio_less_line": nearest["ratio_less_line"],
                "share_of_the_twin_loss": nearest["that_is_a_share_of_the_twin_loss_of"],
                "does_a_row_word_rest_on_it": "no: the arm is Z, which S3 alone reads, and S3 reads R too",
            },
            "do_the_last_digits_of_a_loss_decide_a_word": "No. The losses stand with sixteen significant "
            "digits; the nearest ratio lies 0.00052 from the line, which is the fourth digit of a loss, and "
            "R's two ratios lie 0.0026 from it, the third to fourth digit. No ratio lies within 1e-3 of the "
            "line but Z's at 4,000 steps, and none within 1e-6.",
            "rows_and_arms": rows_and_arms,
            "ratios_of_seeds_1_and_2_NOT_ASKED_BY_THE_TEXT": {
                "sentence": "The line reads seed 0 only. These are the same loss on the same 64 windows for "
                "seeds 1 and 2 of the arms that were trained again (records of {arm}_s1, {arm}_s1_4000, "
                "{arm}_s2, {arm}_s2_4000). No word reads them; they show how far the ratio moves from seed "
                "to seed.",
                "ratios": mine["trained_out"]["ratios_of_seeds_1_and_2_not_asked_by_the_text"],
            },
            "full_record": "third/again.json -> trained_out",
        },
        "findings": [
            "No number, no test and no word of either making differs from the third hand's.",
            "One place of reading parts and is a listed silence (11 (c)); the making holds the reading "
            "taken; nothing rests on it here.",
            "The guard's losses, ratios and words are those of the records; every row reads an arm (R) that "
            "was not trained out at 2,000 steps and not at 4,000 steps.",
            "The text does not say in so many words which line the twin of 8,000 steps is held to; the "
            "harness and the third hand both read the line of 2,000 steps again.",
        ],
        "for_the_coordinator": for_the_coordinator,
        "not_done": not_done,
        "not_checked": not_checked,
        "refused_by_a_safeguard": "Nothing was refused. No tool and no safeguard stopped a step of this task.",
    }
    OUT.write_text(json.dumps(result, indent=1))
    print(OUT, OUT.stat().st_size, "bytes; written", clock)
    print("count", count, "| edges least", edge["least_distance"], edge["where_the_least_distance_is"],
          "| at an edge", len(edge["at_an_edge_1e-5"]))
    print("caught pattern", pattern, "| best rule", best["same"], "| twins all",
          all(c["all"] for c in twins.values()), len(twins))
    print("nearest", nearest["arm"], nearest["asked_at_steps"], nearest["ratio_less_line"])
    print(in_three_sentences)
    for line in for_the_coordinator:
        print("-", line)


if __name__ == "__main__":
    main()
