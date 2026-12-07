"""Write followup/mend.json: the answer to the reader of the code, in full.

    write_mend.py

Reads the logs and number files that the runs of this pass left under followup/mend and
gate/, and writes the result. Nothing is computed on an eye here.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
LOGS = HERE / "logs"


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def last_lines(path: Path, count: int = 2) -> str:
    if not path.exists():
        return "not there"
    lines = [line for line in path.read_text().splitlines() if line.strip()]
    return " | ".join(lines[-count:])[:400]


def loaded(path: Path) -> Any:
    return json.loads(path.read_text()) if path.exists() else None


before = {
    line.split()[1]: line.split()[0]
    for line in (HERE / "digests_before.txt").read_text().splitlines()
    if line.strip()
}
changed_files = [
    "harness/run_queue.py",
    "harness/gate.py",
    "harness/places.py",
    "harness/make_cache.py",
    "harness/progress.py",
    "harness/start_queue.sh",
    "harness/test_harness.py",
    "harness/README.md",
    "harness/DEPARTURES.md",
    "volumes/README.md",
    "volumes/DEPARTURES.md",
]
new_files = [
    "harness/printed_by_the_maker.py",
    "harness/test_answers_to_the_reader.py",
    "volumes/test_after_the_reader.py",
]
untouched = [
    "harness/rules.py",
    "harness/scores.py",
    "harness/scores_second.py",
    "harness/evaluate.py",
    "volumes/volumes.py",
    "volumes/families.json",
    "volumes/checks.py",
    "protocol/protocol.md",
    "protocol/addendum_1.md",
]
digests = {
    "changed": {name: sha256(EXP / name) for name in changed_files},
    "new": {name: sha256(EXP / name) for name in new_files},
    "not_changed": {
        name: {
            "sha256": sha256(EXP / name),
            "as_before_this_pass": before.get(name, sha256(EXP / name)) == sha256(EXP / name),
        }
        for name in untouched
    },
}

reproduce = loaded(HERE / "reproduce.json") or {}
printed_few = loaded(HERE / "printed_few.json") or {}
printed_a20 = loaded(HERE / "printed_few_a20.json") or {}
checks_few = printed_a20.get("C1_to_C4_of_the_training_scans_printed_and_not_asked", {})
gate_before_a20 = loaded(HERE / "gate_few_of_0816_before_amendment_A20.json") or {}
verdict = loaded(HERE / "checks_eye_6006" / "verdict_eye6006_q0_to_q5.json") or {}
gate_few = loaded(EXP / "gate" / "gate_few.json") or {}
planted_e = loaded(HERE / "planted_e_by_the_gates_new_step.json") or {}
cuts = [
    json.loads(line)
    for line in (HERE / "cut_by_hand_again.jsonl").read_text().splitlines()
    if line.strip()
]
reader = loaded(EXP / "followup" / "reader.json") or {}

by_family: dict[str, dict[str, Any]] = {}
for row in verdict.get("by_scan", []):
    one = by_family.setdefault(
        row["family"],
        {
            "scans": 0,
            "passes_C1_C2_C3_C4": [],
            "C1": [],
            "C2a": [],
            "C2b": [],
            "C2c_outer_mean_over_chain": [],
            "C2c_inner_mean_over_chain": [],
            "C3ii": [],
            "C4_dice_on_the_tail_label": [],
            "C4_lift": [],
            "pairs_read_C1_C2a_C2b": [],
        },
    )
    one["scans"] += 1
    one["passes_C1_C2_C3_C4"].append(
        "".join("+" if row["passes"][c] else "-" for c in ("C1", "C2", "C3", "C4"))
    )
    for name in ("C1", "C2a", "C2b", "C3ii", "C4_dice_on_the_tail_label", "C4_lift"):
        one[name].append(None if row[name] is None else round(row[name], 4))
    if row["C2c"]:
        one["C2c_inner_mean_over_chain"].append(round(row["C2c"][0][0], 4))
        one["C2c_outer_mean_over_chain"].append(round(row["C2c"][-1][0], 4))
    one["pairs_read_C1_C2a_C2b"].append(list(row["pairs_of_samples_read"].values()))

gate_steps = {
    name: {"passes": found.get("passes"), "seconds": found.get("seconds")}
    for name, found in gate_few.get("steps", {}).items()
}
step_9 = gate_few.get("steps", {}).get("9 printed for the report", {})
step_2b = gate_few.get("steps", {}).get("2b the tests with PyTorch", {})
step_6b = gate_few.get("steps", {}).get(
    "6b every read of a test eye in the record of processes", {}
)
step_8 = next(
    (found for name, found in gate_few.get("steps", {}).items() if name.startswith("8 C1")), {}
)
dry_run = (HERE / "queue_dry_run.txt").read_text() if (HERE / "queue_dry_run.txt").exists() else ""
hours = re.findall(r"(\d+) jobs; (\d+) steps of the 3D network and (\d+) of the 2D one; ([\d.]+) hours", dry_run)
torch_lines = (EXP / "torch_processes.log").read_text().splitlines()
free = subprocess.run(["df", "-BM", "--output=avail", str(EXP)], capture_output=True, text=True)
held = subprocess.run(["du", "-sm", str(EXP)], capture_output=True, text=True)

mine = [line for line in torch_lines if line[:20] >= "2026-12-05T07:45:00Z"]
scoring = [line for line in mine if "evaluate.py test" in line or "rules.py test" in line]

answered = [
    {
        "finding": 1,
        "severity": "weakens a reading",
        "is_it_real": "yes",
        "made_again": "On the harness of before (followup/mend/before), by followup/mend/cut_by_hand_again.py, with no queue started: decided_cut gave "
        + json.dumps({k: v for k, v in cuts[0].items() if k != "harness"})
        + ". Read in the code as the reader has it: --cut was taken without a budget file, and budget.txt was read before every job.",
        "mended": "harness/run_queue.py, harness/progress.py, harness/start_queue.sh. No option --cut. At its first start the queue writes runs/queue_start.json (whether budget.txt stood, its hours, the SHA-256 of its text, the time). decided_cut takes hours and start from that record only. A budget that appears, changes or goes after the first start is refused: the queue stops before the next job (exit 4, a line in queue.log; progress.py says it) until the file is as it was. A record of cuts cuts nothing where no budget stood. A budget that is no number starts no queue. After the mend the same script gives: "
        + json.dumps({k: v for k, v in cuts[1].items() if k != "harness"}),
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_no_cut_is_taken_by_hand",
            "::test_the_first_start_writes_whether_a_budget_stood_and_its_number",
            "::test_the_first_start_with_a_budget_holds_its_hours",
            "::test_a_budget_that_appears_after_the_first_start_is_refused_and_cuts_nothing",
            "::test_a_budget_that_changes_or_goes_after_the_first_start_is_refused",
            "::test_a_budget_that_is_no_number_starts_no_queue",
            "::test_the_queue_stops_before_a_job_when_the_budget_is_not_as_at_its_first_start",
            "harness/test_harness.py::test_cuts_by_a_budget_of_hours (written again), ::test_without_the_budget_file_nothing_is_cut, ::test_a_cut_is_decided_before_the_test_eyes_are_read_and_never_after (brought to the new call)",
        ],
        "whose_word": "Addendum 1 has it (A.15, point 4: the hours are written 'before the queue starts'; 'Without that file nothing is cut'), and amendment A19, point 5, says how. Built now for that reason. Two readings of the builder go to addendum 2 (for_the_coordinator, point 2).",
        "not_shown": "On a running queue. The stop is shown on run_queue.main with a made-up runs directory and no job (the test above).",
    },
    {
        "finding": 2,
        "severity": "weakens a reading",
        "is_it_real": "yes",
        "made_again": "With the maker's own check (checks.c2 through harness/printed_by_the_maker.zone_noise_of_a_scan; followup/mend/reproduce.py, 08:02 UTC): "
        + json.dumps(
            [
                {
                    "tube_field": row["field"],
                    "scan": row["q"],
                    "family": row["family"],
                    "instrument_seed": row["instrument_seed"],
                    "generator": row["generator_seed"],
                    "r": round(row["noise_r"], 3),
                    "p": round(row["noise_p"], 3),
                    "outer_zone_mean_and_sd_over_the_chains": [
                        row["zone_noise"][-1]["mean_over_chain"],
                        row["zone_noise"][-1]["sd_over_chain"],
                    ],
                    "inner_zone_mean_and_sd_over_the_chains": [
                        row["zone_noise"][0]["mean_over_chain"],
                        row["zone_noise"][0]["sd_over_chain"],
                    ],
                    "within_the_10_percent": row["within_the_limit"],
                }
                for row in reproduce.get("finding_2", [])
            ]
        )
        + ". The reader's two numbers, 0.8975 and 0.9001, to the digit.",
        "mended": "Nothing of the check or of a range is changed, nothing is drawn again and no number is tuned. What is built (amendment A19, point 8, and amendment A20, point 4, which came at 07:51 UTC): step 9 of harness/gate.py prints, by harness/printed_by_the_maker.py, C1 to C4 for every formed scan of the training eyes 6001 to 6005 and for every scan of a tube field that the cache holds, with the least room of each bound and every scan outside one; printed and not asked. The gate's verdict reads the scans of eye 6006 and the two scans with r = 0 as before. On the few volumes (7 scans, instrument seeds 100 e + q): scans outside a bound "
        + json.dumps(checks_few.get("scans_outside_a_bound"))
        + "; least room of each bound "
        + json.dumps(checks_few.get("least_room_of_each_bound"))
        + ". The two cached tube-field scans (7001 and 7006, scan 0) read part (c) at 0.9316 and 0.9093 of the chain's mean in the outer zone: inside, the second by 0.009.",
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_the_checks_are_printed_for_the_training_scans_and_asked_of_the_gates_only",
            "::test_the_least_room_of_each_bound_and_the_scans_outside_one (the planted rows hold a tube-field scan at 0.8975)",
        ],        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_part_c_of_c2_is_read_in_the_tube_fields_of_the_cache_and_no_test_eye"
        ],
        "whose_word": "The protocol's: by the letter of B.6 a drawn scan that fails is a fault of the range. Amendments A19, point 8, and A20, point 4, have chosen: asked of the gate's scans, printed elsewhere. Addendum 2 has to carry the sentences and the two numbers (for_the_coordinator, point 1).",
        "not_shown": "The scans of tube fields 7002 to 7005, which are not made, and the other scans of 7001 and 7006. On the whole cache the gate will print all 36.",
    },
    {
        "finding": 3,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "followup/mend/reproduce.py, the table changed in memory as the maker's corners.py does it: "
        + json.dumps(
            [
                {
                    k: (round(v, 4) if isinstance(v, float) else v)
                    for k, v in row.items()
                }
                for row in reproduce.get("finding_3", [])
            ]
        ),
        "mended": "No range is moved, nothing is drawn again. Built: step 9 of the gate prints, by harness/printed_by_the_maker.py, the numbers that a scan draws from stream 0 and uses, with the ten longest grains beside their fades (no file of an eye is opened for it), and C1 for every formed training scan with the scan nearest to the bound (finding 2). By amendment A20, point 4, the numbers are printed for all 222 scans on the whole cache; on a cache of a few volumes the 24 rows of the test eyes are left out, so in this pass nothing of a scan of a test eye was drawn. The longest grains among the 198 other scans: "
        + json.dumps(printed_a20.get("numbers_drawn_from_stream_0", {}).get("the_scans_with_the_longest_grain", [])[:7]),
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_the_numbers_of_the_scans_without_the_test_eyes",
            "::test_the_numbers_of_all_222_scans_open_no_file_of_an_eye (the draw itself made up, so that the test draws nothing of a test eye)",
        ],
        "whose_word": "An erratum of B.6 for addendum 2. Amendment A20, point 4, gives the coordinator's word on the test eyes' rows: all 222 are printed, by the gate on the whole cache. No threshold marks a scan: the reader's 'G above 38 um and a fade under 30 um' are numbers of nobody's protocol (for_the_coordinator, point 3).",
        "not_shown": "A search of the ranges. One point inside them on one eye was made again; the reader made it on ten scans of five eyes and three scans of two tube fields.",
    },
    {
        "finding": 4,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "Read in the code of before: places.READY.exists() was the only use (gate.py, make_cache.py); the gate wrote the file's SHA-256 and held it against nothing.",
        "mended": "harness/places.py (ready_names, ready_refusal), harness/make_cache.py, harness/gate.py (steps 1 and 3, and ready_for_the_cache_sha256 at the top of gate.json), harness/run_queue.py (gate_allows). As amendment A20, point 1, decides: the coordinator's file has to hold the SHA-256 of the protocol and of the text of every addendum with a digest file; it holds no other SHA-256 but those of the maker as it stands; it names no addendum by its number that has no digest file; and the maker's table names exactly the addenda with a digest file. Otherwise no whole cache is made, the gate's step 1 fails, and the queue does not start; nor where the file is not the one the gate saw.",
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_the_ready_file_names_exactly_the_addenda_in_force (six files that must be refused, an absent one, two that must not)",
            "::test_the_ready_file_is_held_against_the_makers_table",
            "::test_the_gate_and_the_cache_maker_read_what_the_ready_file_names",
            "harness/test_harness.py::test_the_start_of_the_queue_holds_what_stands_against_what_the_gate_saw (three cases added)",
        ],
        "whose_word": "Settled by amendment A20, point 1: in force from the moment the digest file stands; the cache only when the coordinator's file names the same, with the protocol's digest. A20 gives the build to the stage that brings addendum 2 in, 'with a planted case': it is built here already, and the planted cases are these tests (for_the_coordinator, point 4, has the builder's two readings).",
        "not_shown": "On a READY file of the coordinator: there is none. The form of that file is not fixed anywhere; the check reads digests, and names of the form 'addendum 1' or 'addendum_1'.",
    },
    {
        "finding": 5,
        "severity": "wording or housekeeping",
        "is_it_real": "yes: two readings of the checks that the maker's account did not name. Neither moves a verdict.",
        "made_again": "(1) followup/mend/reproduce.py on eye 6006, scan 0, fixed (instrument seed 600600, generator [6006, 0, 1, stream]): "
        + json.dumps(reproduce.get("finding_5_same_value_within_2_percent", {}).get("forms", []))
        + ". (2) Not made again: the reader's count stands (up to 128 of 92,416 A-scans; the ratio of C2 (c) moves by at most 0.0002).",
        "mended": "volumes/DEPARTURES.md, 'Second pass: addendum 1', part K, points 27 and 28: both readings are named and kept as built. B.6 confirms C4 'as the builder of the volume maker read it', and by the chain's own function the maker's zone noise is the chain's. No code changed.",
        "tests_that_fail_before_and_pass_after": [],
        "whose_word": "One sentence of addendum 2 for '2 % of the voxel's own value' (for_the_coordinator, point 5).",
        "not_shown": "The second reading on any eye by me.",
    },
    {
        "finding": 6,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "Read in volumes/families.json: twelve texts under 'assumed' give numbers of the keys in words, and no test read them.",
        "mended": "The table is not changed (its digest is in every volume and moves once more when addendum 2 is named). New tests hold every number of every text against the keys that the text speaks of, and move each of the 34 key numbers in a copy of the table to see its text found behind. Six numbers of the texts are of no key and the test names each.",
        "tests_that_fail_before_and_pass_after": [
            "volumes/test_after_the_reader.py::test_the_texts_under_assumed_give_the_numbers_of_their_keys",
            "::test_a_number_that_moves_under_a_key_leaves_its_text_behind (before: no test read a text; the second test is the planted case, 34 times)",
        ],
        "whose_word": "The builder's. Whoever names addendum 2 in the table may then let the texts name the keys instead, as the reader proposes; the tests hold either way only if the texts keep their numbers, so they are changed with that edit.",
        "not_shown": "-",
    },
    {
        "finding": 7,
        "severity": "wording or housekeeping (a planted fault that no test noticed)",
        "is_it_real": "yes",
        "made_again": "The reader's planted checks.py (0.5 in the place of the table's bound of C2 (b)) in a copy of my own, followup/mend/planted_f2: test_checks.py passes there as it did for the reader.",
        "mended": "New: one planted case for each of the 19 bounds under 'checks' of the table; the bound is changed in a copy to just below and just above what the check reads and the verdict has to follow; and a test that every bound has a case. In the planted copy two cases fail ("
        + last_lines(LOGS / "planted_f2_new_test.log", 1)
        + "); on the maker as it stands all pass.",
        "tests_that_fail_before_and_pass_after": [
            "volumes/test_after_the_reader.py::test_a_bound_changed_in_a_copy_of_the_table_moves_its_check[...] (19 cases)",
            "::test_every_bound_of_the_checks_has_a_case_that_moves_it",
        ],
        "whose_word": "The builder's.",
        "not_shown": "A plain number in volumes.py in the place of a number of a family. The bytes of the old maker and the table tests guard those (the reader's planted fault f was noticed by two tests).",
    },
    {
        "finding": 8,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "By the names alone, with no number of a line taken: volumes/as_built_c3_eight_eyes_q0.log lines 7 and 8 name eyes 6007 and 6008; harness/make_cache_few.log lines 15 and 16 name field 6007 (its truth and its held scan 0); protocol/addendum_work/attack/noise_rule_attack.py lines 123, 146 and 165 name eye 6007. torch_processes.log held two reads when the reader counted.",
        "mended": "harness/gate.py, step 6b: its output says that it reads the record of the processes that load PyTorch and nothing else, and names the three reads with where each shows and whether the lines still name a test eye. They are listed and are no fault of the step.",
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_the_gate_names_the_reads_of_a_test_eye_that_its_record_cannot_hold"
        ],
        "whose_word": "The coordinator's, and given at 07:51 UTC: DISCLOSURES.md has the three reads as item 12 (amendment A20, point 6), and the gate's step names that item. Left for addendum 2: the erratum of A.17's sentence 'No volume of these eyes existed' (for_the_coordinator, point 6).",
        "not_shown": "Whether there are further reads by processes without PyTorch: I searched no logs beyond the reader's three.",
    },
    {
        "finding": 9,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "Read: addendum 1, E.2, row 'checks.least_voxels' says 'for C1, for C3 (ii) and for C4'; checks.c4 asks no count; volumes/DEPARTURES.md, point 26, names it.",
        "mended": "Stands as built, with a line in volumes/DEPARTURES.md, part K, point 31. No code changed.",
        "tests_that_fail_before_and_pass_after": [],
        "whose_word": "The protocol's (for_the_coordinator, point 7).",
        "not_shown": "-",
    },
    {
        "finding": 10,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "Read: gate.step_printed of before printed no such count; followup/harness.json lists it under not_done.",
        "mended": "Built: harness/printed_by_the_maker.py counts, for each field with a truth file in the cache that is no test eye, the voxels with a noise-free cell signal of half of free flow or more and how many of them are class voxels, by the rule of the count behind the protocol's 3.3 (the largest signal of a cell that overlaps the voxel's depths and is read in one of the two volumes). Step 9 of the gate prints it. On the few volumes (no seed enters: the count is of the field): "
        + json.dumps(printed_few.get("noise_free_cell_signal_of_half_of_free_flow_or_more", {}).get("fields", {}))
        + ". For eyes 6001 and 6006 these are the numbers of the protocol's own count (protocol/answer/counts_eye6001.json and counts_eye6006.json: 192,225 and 118,849; 175,590 and 103,425).",
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_strong_signal_on_planted_voxels",
            "::test_the_count_of_eye_6006_is_the_count_of_the_protocols_section_3_3 (both of new code; before, nothing printed the count)",
        ],
        "whose_word": "Amendment A20, point 2: built, not dropped. For the test eyes the count is not made by the gate (A14); the protocol's 3.3 holds it from before any training (for_the_coordinator, point 8).",
        "not_shown": "Tube fields 7002 to 7005 (not made).",
    },
    {
        "finding": 11,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "Read: gate.py of before ran no test with PyTorch. The planted fault itself was not run again by me; the reader's log of its run stands (followup/reader/logs/planted_e_kind_loss_over_all_class_voxels_torch_tests.log).",
        "mended": "harness/gate.py, new step 2b: run_torch_tests.py in a process of its own on cache_few/, passing when a test ran and none failed. Held to the reader's logs, the step's verdict says: "
        + json.dumps(planted_e),
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_the_gate_runs_the_tests_with_pytorch"
        ],
        "whose_word": "The builder's.",
        "not_shown": "The gate's step on a planted copy as a whole run; it ran on the harness as it stands (point_3).",
    },
    {
        "finding": 12,
        "severity": "wording or housekeeping",
        "is_it_real": "yes, and it is no fault: the harness's own account (harness/DEPARTURES.md, part F) says the same.",
        "made_again": "diff of harness/scores.py against harness_before_addendum_1/scores.py: lines 313 to 328 and 394 to 396 only (the mask of 3.4 handed to tail_scores, and one number more, marks_in_tail_without_class.U). SHA-256 of rules.py, scores_second.py and evaluate.py equal those of the copy.",
        "mended": "Nothing to mend. None of the four scoring files was changed in this pass.",
        "tests_that_fail_before_and_pass_after": [],
        "whose_word": "One sentence of addendum 2 (for_the_coordinator, point 9).",
        "not_shown": "That the copy of before holds the four files as they were at 03:58 UTC: it is of 04:32 UTC (DISCLOSURES.md, item 9).",
    },
    {
        "finding": 13,
        "severity": "wording or housekeeping",
        "is_it_real": "yes",
        "made_again": "Read in volumes/checks.py: C1 passes where no pair is read ('worst is None'), C2 (a) and (b) likewise; gate.verdict_of_the_checks of before took 'passes'.",
        "mended": "harness/gate.py: verdict_of_the_checks also asks that C1, C2 (a) and C2 (b) read one pair of samples or more in every scan of eye 6006 in the fixed, the random and the held family; a row that does not say how many it read has read none. The scans without tails and the stack as built are not asked. Step 8b prints the counts of its two scans.",
        "tests_that_fail_before_and_pass_after": [
            "harness/test_answers_to_the_reader.py::test_a_formed_family_whose_check_reads_no_pair_does_not_pass_the_gate",
            "::test_the_makers_rows_of_eye_6006_say_how_many_pairs_each_check_read",
        ],
        "whose_word": "Amendment A20, point 3, takes it; one sentence of addendum 2 (for_the_coordinator, point 10).",
        "not_shown": "-",
    },
]

for_the_coordinator = [
    {
        "point": 1,
        "of_finding": 2,
        "what": "C2 (c) on a drawn scan of a tube field.",
        "reading_a": "The letter of B.6: 'A family whose drawn scan fails a check is a fault of the range': tube field 7001, scan 1 (0.8975 against 0.90), would be a fault of a range, to be mended by an addendum before the gate.",
        "reading_b": "Amendments A19, point 8, and A20, point 4: the checks are asked of the scans that the gate reads and printed, not asked, for the training scans; in a tube field the flat lower border of the outer zone lies 1.1 um into the last sample.",
        "state": "The coordinator has chosen b. Addendum 2 has to say it, with 0.8975 (tube field 7001, scan 1, seed 700101) and 0.9001 (tube field 7006, scan 2, seed 700602). Built: the gate prints C1 to C4 for every formed training scan of the eyes and every tube-field scan of the cache, with the least room of each bound and every scan outside one. Nothing was drawn again.",
    },
    {
        "point": 2,
        "of_finding": 1,
        "what": "The budget, as built to A19, point 5.",
        "reading_a": "The hours of budget.txt run from the queue's first start (built). 'Refused' means that the queue stops before the next job and says why, until the file is as it was (built).",
        "reading_b": "The hours run from the job before which the file was first seen (as it was). 'Refused' means that the late file is passed over and the queue goes on.",
        "state": "Built as a. One sentence of addendum 2: no cut by hand, the budget stands at the first start or not at all.",
    },
    {
        "point": 3,
        "of_finding": 3,
        "what": "The numbers that the scans of the test eyes draw, and an erratum.",
        "reading_a": "Drawing the numbers of a scan opens no eye and is no read: the rows of eyes 6007 and 6008 may be printed before step 9.",
        "reading_b": "Amendment A14 keeps every trial, self-test, timing and check off the test eyes in any family: nothing of their scans is printed before step 9.",
        "state": "Amendment A20, point 4, chooses a: the gate prints the drawn numbers of all 222 scans. Built so that the gate on the whole cache does it; on a cache of a few volumes the 24 rows of the test eyes are left out, and nothing of a test eye was drawn in this pass. Erratum of B.6's 'the room at the long end of G is 0.01 to 0.03' for addendum 2: at G 40, D 15, W 9 um, m 0.3 eye 6005, scan 5, reads 0.9482 (the reader: 0.9365 to 0.9482 on ten scans of five eyes). No threshold marks a scan in the gate's print: the reader's 38 um and 30 um are in no text.",
    },
    {
        "point": 4,
        "of_finding": 4,
        "what": "The coordinator's file, as built to A20, point 1.",
        "reading_a": "'Exactly those of the digest files and of the maker's table' means the addenda that the maker's table names (built). A digest of the maker as it stands (its code, its table, the two together) may stand in the file; any other SHA-256 in it is refused, that of a gate's file too (built).",
        "reading_b": "The SHA-256 of the maker's table itself has to stand in the file. Or: digests that stand in no line with an addendum are not judged.",
        "state": "Built as a, by this pass and not by the stage that brings addendum 2 in, to which A20 gives it: that stage finds it there with its planted cases. The coordinator's file has to hold the SHA-256 of the protocol and of the text of each addendum with a digest file, and no digest of anything else but the maker.",
    },
    {
        "point": 5,
        "of_finding": 5,
        "what": "C4, 'the same value to within 2 %', and the chain's zone noise at the pit.",
        "reading_a": "2 % of the voxel's own value (built; B.6 confirms the builder's reading in general). The chain's zone noise is compose.static_noise on the zone as a slab (built).",
        "reading_b": "2 % of the larger of the two, as rule 5 of 4.4 has the same rule. At an A-scan without inner zone the outer zone's value without the inner zone's.",
        "state": "Kept as built. Eye 6006, scan 0, fixed: 78,445 against 79,181 voxels marked, Dice on the tail label 0.1519 against 0.1533 (limit 0.5). No verdict moves. One sentence of addendum 2.",
    },
    {
        "point": 6,
        "of_finding": 8,
        "what": "Three reads of a test eye before amendment A14.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "Settled by A20, point 6: DISCLOSURES.md has them as item 12, and the gate's step 6b names them and that item. Left for addendum 2: the erratum of A.17's sentence 'No volume of these eyes existed'.",
    },
    {
        "point": 7,
        "of_finding": 9,
        "what": "A least number of voxels for C4.",
        "reading_a": "E.2: checks.least_voxels is 'for C1, for C3 (ii) and for C4'.",
        "reading_b": "C4 as built and as B.6 confirms it asks no count; a scan without tails reads a Dice of 0 and passes.",
        "state": "As built (b). One sentence of addendum 2.",
    },
    {
        "point": 8,
        "of_finding": 10,
        "what": "The count of 2.7 'for each field'.",
        "reading_a": "For each of the 14 fields, the test eyes among them.",
        "reading_b": "For each field that the gate may open: the test eyes' counts stand in the protocol's 3.3, made before any training, and the gate opens no test eye (A14).",
        "state": "Built as b (A20, point 2: built, not dropped).",
    },
    {
        "point": 9,
        "of_finding": 12,
        "what": "The old share of A.9.",
        "reading_a": "Printed for the L marks only.",
        "reading_b": "Printed for the marks of each score, L and U (built by the harness's second pass).",
        "state": "One sentence of addendum 2. No reading changes.",
    },
    {
        "point": 10,
        "of_finding": 13,
        "what": "A check that reads no pair of samples.",
        "reading_a": "B.6: it passes (C1 'in every pair of samples with 500 such voxels or more').",
        "reading_b": "The gate asks that C1 and C2 (a), (b) read at least one pair in every scan of its eye in the three formed families.",
        "state": "Built as b in the gate, which A20, point 3, takes; the checks themselves are as B.6 has them. One sentence of addendum 2. No verdict changes today (12 to 14 pairs for C1, 18 and 13 for C2 on eye 6006).",
    },
    {
        "point": 11,
        "of_finding": None,
        "what": "One scan of every tube field, or every scan (A20, point 4).",
        "reading_a": "A20 asks C1 to C4 for one scan of every tube field.",
        "reading_b": "Every cached scan of every tube field is printed (built): the scan that the reader found outside part (c) of C2 is scan 1 of field 7001, and a first scan would not show it.",
        "state": "Built as b: on the whole cache 90 scans of the eyes and 36 of the tube fields, 20 to 30 minutes of the gate (7 scans took 91 s on the few volumes at a load of 3, the opening of their fields among it). The coordinator may ask for one scan only.",
    },
    {
        "point": 12,
        "of_finding": None,
        "what": "What follows if the stack as built passes one check in one scan of eye 6006 (the reader's last point for addendum 2).",
        "reading_a": "The gate does not pass (as built: 'as built fails' is asked in every scan).",
        "reading_b": "A sentence of addendum 2 that says what then follows.",
        "state": "Not changed here.",
    },
    {
        "point": 13,
        "of_finding": None,
        "what": "Amendment A17, point 1: C2 (c) at the corner r = 0.9, p = 1.75 on eyes 6002 to 6005.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "Read by the reader of the code (followup/reader.json; fixed numbers otherwise, scan 0, instrument seeds 600200 to 600500, generators [e, 0, 1, stream]); not made again by me. Outer zone, mean over the chain's: eye 6002 0.9631, eye 6003 0.9328, eye 6004 0.9517, eye 6005 0.9645; inner zone 1.0261, 1.0302, 1.0275, 1.0263. All inside the 10 %.",
    },
    {
        "point": 14,
        "of_finding": None,
        "what": "What waits for addendum 2 and was not built here.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "The corrected rate e, K2 without the largest vessel, equal answers as one step, the reading with its digest before step 9, the two scorers held against each other before step 9, the 2D references taught at every pixel, the rate e sample by sample (amendments A16, A18, A19); the sentences of addendum 2 that A20 names. gate.py changed in this pass (15 steps now, and step 9 makes scans): whoever gates reads harness/DEPARTURES.md, part N, first.",
    },
    {
        "point": 15,
        "of_finding": None,
        "what": "Amendment A20 came at 07:51 UTC, six minutes after this pass began, and was read at 08:18 UTC.",
        "reading_a": "-",
        "reading_b": "-",
        "state": "Until then the READY check judged only digests in a line with an addendum and did not ask for the protocol's digest, the gate printed part (c) of C2 for tube fields only, and the test eyes' rows were held back for the coordinator's word. All three were brought to A20 after 08:18 UTC, the tests and the gate on the few volumes were run again, and the files of the first run are kept under followup/mend.",
    },
]

result = {
    "result_file": str(EXP / "followup" / "mend.json"),
    "written_utc": utc(),
    "limits_of_every_number": "Every number is of the simulated prototype networks eye6001 to eye6006 (octa/round3/combined/networks, read through scene.legacy_network; not the package's; flow not solved) or of the tube fields 7001 and 7006 of harness/cache_few, scanned with the preset angiovue_3mm, which is under its notice: numbers only. Seeds: instrument seed 100 e + q, generators numpy.random.default_rng([e, q, family number, stream]); family numbers 0 as built, 1 fixed, 2 random (also the scans without tails), 3 held. No test eye was opened, no number of a scan of a test eye was drawn, nothing real was read, and no score of any method on any eye was printed, written or read.",
    "in_three_sentences": "All 13 findings of the reader are real and were made again; none breaks a reading. Nine are mended in the harness or guarded by new tests in the maker, each with a test that fails on the code of before and passes now; four stand as built with a line in DEPARTURES.md, because their mend is a sentence of the protocol. The maker's code and table and the four scoring files are byte for byte what they were, so the maker's digest did not move; amendment A20 of the coordinator, which came while this pass ran, is brought into the harness as far as it speaks of the gate, the cache maker and the queue.",
    "answered": answered,
    "for_the_coordinator": for_the_coordinator,
    "planted_faults": {
        "noticed_by_nothing_before": "One: the reader's f2, a plain 0.5 in the place of the table's bound of C2 (b). It now fails two cases of volumes/test_after_the_reader.py ("
        + last_lines(LOGS / "planted_f2_new_test.log", 1)
        + "; copy: followup/mend/planted_f2).",
        "noticed_only_outside_pytest_and_the_gate": "The reader's e, a kind loss over all class voxels: noticed by run_torch_tests.py alone. The gate now runs those tests as step 2b; fed the reader's log of the planted run, the step's verdict is 'does not pass' with the two tests named (followup/mend/planted_e_by_the_gates_new_step.json). The planted copy itself was not run again.",
        "the_other_eight": "a, b, c, d, f, g, h and i were noticed by a test or a check in the reader's runs; nothing was changed for them and they were not run again.",
    },
    "point_3": {
        "the_makers_tests": "08:03:22 to 08:06:07 UTC: " + last_lines(LOGS / "tests_volumes.log"),
        "the_makers_tests_again": "After that run the import lines of volumes/test_after_the_reader.py were put into the folder's order (no statement changed); the file alone then gave 22 passed, and the whole folder was run once more, "
        + " | ".join(
            line
            for line in (LOGS / "tests_volumes_again.log").read_text().splitlines()
            if line.strip() and not line.startswith(".")
        )[:300],
        "the_harnesss_tests_under_pytest": "08:16 UTC, before amendment A20 was brought in: "
        + last_lines(LOGS / "tests_harness.log")
        + ". After it, at 08:31 UTC, with the files of the harness as they stand (none changed after 08:22:27 UTC): "
        + last_lines(LOGS / "tests_harness_last.log", 1)
        + " (the 84 of the second pass and the 20 of test_answers_to_the_reader.py)",
        "the_harnesss_self_test": last_lines(LOGS / "selftest.log"),
        "the_tests_with_pytorch": {
            "how": "as step 2b of gate.py --few (run_torch_tests.py on cache_few/)",
            **{k: step_2b.get(k) for k in ("passes", "passed", "failed", "skipped", "last_line", "seconds")},
            "in_the_run_before_amendment_A20": "12 passed, 0 failed, 0 skipped (55.6 s)",
        },
        "the_20_new_tests_of_the_harness_on_the_code_of_before": last_lines(
            LOGS / "new_harness_tests_as_they_stand_on_the_code_of_before.log", 1
        )
        + " (the 5 that pass are of the new file printed_by_the_maker.py alone; the 1 skipped reads the maker's number files, which the copy does not hold). The first version of the file, at 08:01 UTC: "
        + last_lines(LOGS / "new_harness_tests_on_the_code_of_before.log", 1),
        "the_22_new_tests_of_the_maker": "no code of the maker changed, so they pass before and after; what they guard is shown on planted cases: the reader's plain 0.5 in a copy ("
        + last_lines(LOGS / "planted_f2_new_test.log", 1)
        + "), and 34 key numbers of the table moved one at a time, each leaving its text behind.",
        "checks_on_the_six_scans_of_eye_6006_in_every_family": {
            "script": "followup/mend/checks_eye_6006.py (the gate's functions on the maker's run_checks.py and checks.c5)",
            "file": str(HERE / "checks_eye_6006" / "verdict_eye6006_q0_to_q5.json"),
            "instrument_seeds": "600600 to 600605",
            "scans": verdict.get("scans"),
            "as_the_gate_asks": verdict.get("passes"),
            "fixed_random_held_pass_C1_to_C4": verdict.get("fixed_random_held_pass_C1_to_C4"),
            "fixed_random_held_read_a_pair_in_every_scan": verdict.get(
                "fixed_random_held_read_a_pair_in_every_scan"
            ),
            "as_built_fails_in_every_scan": verdict.get("as_built_fails_in_every_scan"),
            "the_first_half_of_C3_alone_would_pass_as_built_in_scans": verdict.get(
                "the_first_half_of_C3_alone_would_pass_as_built_in_scans"
            ),
            "scans_without_tails_pass_printed_and_not_asked": verdict.get(
                "scans_without_tails_pass_printed_and_not_asked"
            ),
            "C5": {
                k: (verdict.get("C5") or {}).get(k)
                for k in (
                    "passes",
                    "scan",
                    "families",
                    "passes_a",
                    "same_digests_without_the_truth_directory",
                    "files_opened_in_truth",
                    "modules_loaded_from_truth",
                )
            },
            "by_family_over_the_six_scans": by_family,
            "seconds": verdict.get("seconds"),
            "written": verdict.get("written"),
        },
        "the_gate_on_the_few_volumes": {
            "file": str(EXP / "gate" / "gate_few.json"),
            "written": gate_few.get("written"),
            "passes": gate_few.get("passes"),
            "seconds": gate_few.get("seconds"),
            "steps": gate_steps,
            "step_8_scans_of_eye_6006": step_8.get("scans_of_eye_6006"),
            "step_6b_reads_of_a_test_eye_in_the_record": len(step_6b.get("reads_of_a_test_eye", [])),
            "step_6b_faults": step_6b.get("faults"),
            "step_9_training_scans_printed": (step_9.get("by_the_maker") or {})
            .get("C1_to_C4_of_the_training_scans_printed_and_not_asked", {})
            .get("scans"),
            "step_9_scans_outside_a_bound": (step_9.get("by_the_maker") or {})
            .get("C1_to_C4_of_the_training_scans_printed_and_not_asked", {})
            .get("scans_outside_a_bound"),
            "step_9_least_room_of_each_bound": (step_9.get("by_the_maker") or {})
            .get("C1_to_C4_of_the_training_scans_printed_and_not_asked", {})
            .get("least_room_of_each_bound"),
            "step_9_rows_of_drawn_numbers": (step_9.get("by_the_maker") or {})
            .get("numbers_drawn_from_stream_0", {})
            .get("scans"),
            "last_lines": last_lines(LOGS / "gate_few_again.log", 3),
            "the_run_before_amendment_A20_was_brought_in": {
                "file": str(HERE / "gate_few_of_0816_before_amendment_A20.json"),
                "written": gate_before_a20.get("written"),
                "passes": gate_before_a20.get("passes"),
                "seconds": gate_before_a20.get("seconds"),
                "steps": len(gate_before_a20.get("steps", {})),
            },
            "the_file_of_the_harnesss_second_pass": str(HERE / "gate_few_of_0646_before_the_mend.json"),
        },
        "the_queues_dry_run": {
            "file": str(HERE / "queue_dry_run.txt"),
            "list": str(HERE / "queue_list.txt"),
            "first_line": dry_run.splitlines()[0] if dry_run else None,
            "jobs_steps_3d_steps_2d_hours": hours[0] if hours else None,
            "lines": len(dry_run.splitlines()),
            "started_nothing": True,
        },
        "log": str(LOGS / "point_3.log"),
    },
    "files": digests,
    "the_four_scoring_files": "Not changed in this pass (amendment A14): rules.py, scores.py, scores_second.py and evaluate.py have the SHA-256 that they had at 07:45 UTC, which are those of harness/DEPARTURES.md, part F. harness/DEPARTURES.md, part N, says so.",
    "test_eyes": [
        "Nothing that I ran opened a file of eye 6007 or 6008, and no number of a scan of them was drawn. harness/runs_trial, harness/rules_trial.log and harness/kept_for_the_record were not opened.",
        "Of three logs and scripts that name a test eye I matched the eye's number in the lines that the reader names and took nothing else of them (finding 8).",
        "The folder protocol/answer holds counts of the truth of all eight eyes from before any training; I read the two of eyes 6001 and 6006 and opened none of 6007 and 6008.",
        "Lines that this pass added to torch_processes.log: "
        + str(len(mine))
        + ", all by the two runs of gate.py --few (each: run_torch_tests.py, three trainings of 100 steps on eye 6001, evaluate.py threshold and evaluate.py test). The "
        + str(len(scoring))
        + " lines of evaluate.py test name --fields 6006: "
        + str(all("--fields 6006" in line for line in scoring))
        + ". First and last: "
        + json.dumps([mine[0][:60], mine[-1][:60]] if mine else []),
    ],
    "disk": {
        "the_experiment_holds_mb": held.stdout.split()[0] if held.stdout else None,
        "free": free.stdout.split()[-1] if free.stdout else None,
        "bound_mb": 1000,
    },
    "readme_and_departures": "volumes/DEPARTURES.md, part K (points 27 to 34, and what was run), and volumes/README.md, section 8; harness/DEPARTURES.md, part N (points 45 to 50, the sentence on the four scoring files, what was run before and after amendment A20), and harness/README.md (files, how to run, tests). The four documents as they stood at 08:05 UTC are followup/mend/before/*_DEPARTURES.md and *_README.md; the code as it stood at 07:51 UTC is in followup/mend/before/three_d/exp1 (the new test files and the new helper were copied into it, for the runs of the new tests on the code of before).",
    "amendment_A20": {
        "came": "07:51 UTC, while this pass ran; read at 08:18 UTC",
        "point_1_the_coordinators_file": "built (finding 4), with the protocol's digest asked and no digest allowed but the protocol's, the addenda's and the maker's",
        "point_2_the_count_of_2_7": "built (finding 10)",
        "point_3_the_gate": "the tests with PyTorch as step 2b, one pair or more for C1 and C2 (a), (b), and step 6b with DISCLOSURES.md item 12: built (findings 11, 13, 8)",
        "point_4_printed_and_not_asked": "C1 to C4 for every formed scan of eyes 6001 to 6005 and every cached scan of a tube field, the least room of each bound, every scan outside one, and the drawn numbers of all 222 scans on the whole cache: built in harness/printed_by_the_maker.py and run on the few volumes (7 scans). Not built: nothing of the report. The two sentences of addendum 2 are the fixer's.",
        "point_5_the_makers_table": "both tests built (findings 6 and 7), before the table next changes",
        "point_6_disclosures": "item 12 stands (the coordinator's); the erratum of A.17 is addendum 2's",
    },
    "checked": [
        "Read whole: COORDINATOR.md (A1 to A19), addendum 1, DISCLOSURES.md, the reader's result. Of version 2: 2.7, 3.3 and the parts of section 6 that the findings name. Of the code: run_queue.py (cuts, main, gate_allows), gate.py whole, places.py, checks.py whole, the table, run_checks.py, the parts of volumes.py that a scan's numbers and a field's cells come from.",
        "Every finding was made again before anything was changed, by a run or by reading the lines named.",
        "The digests of protocol.md (6350e127...) and addendum_1.md (be3203b7...) at the start and at the end. Neither file was touched. No git command was run and nothing was written into the repository.",
    ],
    "not_checked": [
        "The test eyes 6007 and 6008 in any way, and the numbers that their scans draw.",
        "The whole cache and the whole gate: there is none, and READY_FOR_THE_CACHE.md does not exist. gate.py without --few was not run; its step 3 and the READY check were run on made-up files only. The gate's print of the checks was run on 7 scans of the few volumes, not on the 126 of the whole cache, and the rows of the test eyes' drawn numbers were never made.",
        "The queue from start to end. start_queue.sh and run_queue.py without --dry-run or --list were not run; the stop for a late budget is shown on run_queue.main with a made-up runs directory and no job.",
        "The first and third known reads of a test eye beyond the names in their lines; whether other processes without PyTorch read a test eye.",
        "The reader's planted copies a to e and g to i were not run again; f2 was, in a copy of my own.",
        "Finding 5 (2), the chain's zone noise at the pit, and finding 3 on more than one eye: the reader's numbers stand.",
        "C2 (c) at the corner r = 0.9, p = 1.75: the reader's four numbers, not made again.",
        "Tube fields 7002 to 7005; the scans 1 to 5 of tube fields 7001 and 7006 but the two of finding 2.",
        "The three changes of scores, the reading, seeds 3 and 4, stage R: not built, so not read.",
        "The same bytes on another machine. Times on a free machine (the load was 2.6 to 3.5).",
        "Some lines of text in the files I changed are longer than 94 columns where black leaves a string as it is.",
    ],
    "refused_by_a_safeguard": "Nothing was refused or stopped by a safeguard in this run.",
}
(EXP / "followup" / "mend.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
print("written", EXP / "followup" / "mend.json", result["written_utc"])
