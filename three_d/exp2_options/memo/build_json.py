"""Writes exp2_options/memo.json, the judge's result in full, from the files of this folder.

It reads the clock, puts the time into the two texts that still hold the mark for it, and packs
the three texts, the hours of cost.json and the short forms below into one JSON file. It trains
nothing and opens nothing but the files of this folder.

Run: nice -n 15 /opt/vev/bin/python -B build_json.py
"""

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "memo.json"
MARK = "@@" + "TIME" + "@@"

now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
for name in ("judgement.md", "numbers.md"):
    path = HERE / name
    text = path.read_text()
    if MARK in text:
        path.write_text(text.replace(MARK, now))

memo = (HERE / "options_for_the_owner.md").read_text()
judgement = (HERE / "judgement.md").read_text()
numbers = (HERE / "numbers.md").read_text()
cost = json.loads((HERE / "cost.json").read_text())
words = int(subprocess.run(["wc", "-w", str(HERE / "options_for_the_owner.md")], capture_output=True, text=True).stdout.split()[0])

options = [
    {
        "name": "Option 1: ask again, soonest (the smallest change)",
        "in_one_sentence": "The two main questions of 3D-1 (R less the best rule; H less R) are asked again of arms R and H "
        "on eight new eyes of the old prototype kind, with a check on how each difference moves with twice the steps in the "
        "place of the line on the training loss.",
        "machine_hours": "11 to 13 (10.8 to 12.6 by review_feasibility/hours.json, smallest.sum_hours_with_what_was_left_out); "
        "words 1.5 to 3 days after the owner's choice (a reviewer's judgement)",
        "decides": "Both questions, for prototype eyes that the package does not grow; its designer gives both rows a word "
        "in about 4 cases of 10 (a judgement, not tested).",
        "main_risk": "Its first question most likely ends without a word again once the word 'small gain' is struck, as it "
        "must be; its test does not read eyes or scans; its test eyes hang on a generator that nobody has run for a new seed.",
    },
    {
        "name": "Option 2: the same two questions on the package's own eyes, after a count (recommended)",
        "in_one_sentence": "First, on eyes that are never test eyes, the voxels under another vessel are counted on 22 package "
        "eyes and one training of 16,000 steps is scored along its way; then arms R and H are trained on 16 package eyes with "
        "eight seeds at 4,000 and 8,000 steps and read once, in U, on 24 eyes that are grown after the rule is fixed.",
        "machine_hours": "1.7 to 2.2 for the first step, then 18 to 22 in one queue (memo/cost.json, the_first_step.hours and "
        "the_queue.hours); 32 to 38 in the longer form with 8,000 and 16,000 steps; words three to four days after the "
        "owner's choice (a reviewer's judgement)",
        "decides": "How much a small 3D network taught on simulated truth gains over the best of seven rules under other "
        "vessels, and what not knowing the depth physics costs, each as an estimate with a 90 % range over trainings, eyes "
        "and scans, held against the plan's lines 0.05 and 0.02.",
        "main_risk": "The answer may be a number between the two lines, or the word 'depends on the length', and not a yes "
        "or a no; the physics is assumed in training and in test, so its best word is 'not refuted'.",
    },
    {
        "name": "Option 3: nothing more in 3D for now; the time goes into the package",
        "in_one_sentence": "No experiment is run; the merge of the capillary code and the truth volume go on, and a fuller "
        "experiment on the package's own truth (the package design) could follow when both merges stand.",
        "machine_hours": "0 now; the package design later costs 23 to 28 hours (41 to 48 if its first stage asks for 16,000 "
        "steps) and has no date (review_feasibility/hours.json, package)",
        "decides": "Nothing about the owner's expectation; the truth volume is written whatever a 3D experiment says.",
        "main_risk": "The expectation stays untested, and a signal volume (one to two weeks of work by the plan) has no "
        "ground to start on.",
    },
]

questions = [
    "1. Which option? Default if the owner does not answer: the first step of option 2 only (the count and one long "
    "training, on eyes that are never test eyes); no protocol is fixed before the owner chooses.",
    "2. Which gain over a rule matters, and what must hold before a signal volume is written? Default: the lines of 3D-1 "
    "and of the plan stand (above 0.05 Dice 'clearly more than the best rule'; at most 0.02 'no more than a rule'), and a "
    "signal volume needs the first question not failed and the second passed, as the table of 3D-1 has it.",
    "3. If the long training of the first step shows the network still gaining after 8,000 steps, is the longer form "
    "(8,000 and 16,000 steps, 32 to 38 hours) worth it? Default: no; the experiment runs at 4,000 and 8,000 steps and "
    "every word says 'after 8,000 steps'.",
]

for_the_coordinator = [
    "The file review_validity/findings.md does not exist: the tool that writes files refused it to its reviewer. Its "
    "whole content is in review_validity.json, which I read whole; nothing of that review is missing from the judgement.",
    "exp1/DISCLOSURES.md has 30 items now and exp1/COORDINATOR.md amendments up to A29; the brief of this run names 25 "
    "items. Items 28 to 30 are about how the reads of the test eyes and the guard are told.",
    "Every hour of every option is an hour at the pace of 3D-1's queue, where the trainings ran at nice 5 with two "
    "threads ahead of all other work. Without that priority the 32 trainings of the recommended design take 89 to 103 "
    "hours (memo/cost.json, if_trainings_lose_their_priority). The protocol should name the priority as a rule.",
    "Disk: the recommended design keeps 0.9 to 1.35 GB (memo/cost.json, megabytes_kept_sum). The harness's own bound of "
    "950 MB on the experiment's folder would stop it, and df showed 10,240 MB free at 05:49 UTC on 6 December, which is "
    "2.14 GB above the floor of 8.1 GB; the disk moves by 0.2 to 0.4 GB within hours. Start only with room, or clear first.",
    "The memo leaves out the two words that give away a direction of 3D-1 ('small gain' at +0.02 of the smallest design, "
    "'more' at 0 of the package design). It tells no difference between arms. judgement.md, section 1.4, last point, "
    "says once, without sign and marked as pilot information, that the sizes the designs quote did not lie near their "
    "lines; strike that point if it is more than the brief allows.",
    "All three designs, and mine, put a check on scores of development eyes in the place of a guard on the training "
    "side. Amendment A10 of 3D-1 asked for the training side only, and its source lies in a closed folder. Somebody who "
    "may read it should say whether its reason stands; the new protocol should answer A10 in writing.",
    "The two reviews differ on the lengths: the validity review keeps twins of 16,000 steps on five seeds (24 to 31 "
    "hours), the feasibility review trains every seed at 4,000 and 8,000 (18 to 21). I took the second, with one long "
    "run before the protocol. The attack on the protocol should look at this choice first. No check of a doubling has "
    "ever been tried.",
    "In the recommended design the runs of 8,000 steps give both the move and the test, so the two are not independent "
    "looks (review_validity.json, C-1). Seeds of their own for the move would cost 6 to 8 hours more; not taken, and the "
    "protocol should say so.",
    "Three numbers of the recommended design come from no design and are my proposals for the protocol to fix: 16 "
    "training eyes with 6 scans each (96 volumes an arm), the line of 0.03 that calls for the longer form after the "
    "long run, and the plan's 0.02 as the line of 'no more than a rule' where the question-first design had one line.",
    "Seeds: the package design and the question-first design name overlapping seeds (8101 and up; 8201 to 8204 are "
    "development eyes in one and test eyes in the other). Nobody keeps a register. In the recommended design the test "
    "seeds are worked out from the digest of the fixed protocol; the other seeds are named anew. I grew no eye.",
    "The eyes of option 2 come from the merge commit 8afc4d2, which was not on the development branch (d450498) at "
    "05:49 UTC on 6 December. Hold the digests of the 22 eyes of the first step at 8afc4d2 and at cdc6cc3, and keep the "
    "commit reachable; if the development branch later grows other bytes, the report says so.",
    "The default of the memo's first question lets the first step of option 2 run without the owner's answer. It fixes "
    "nothing and reads no test eye, but it is half a day of building and about two machine hours at priority: the "
    "coordinator decides whether that default may stand.",
    "The memo has 449 words by wc -w, which counts the marks of headings and lists as words.",
    "What I did that was not plain reading: memo/cost.py (reads exp1/harness/runs/queue.log and computes), "
    "memo/build_json.py, git branch, git log and git worktree list with --no-optional-locks, df, free, uptime, and "
    "small scripts that printed keys of the JSON files of this run; of exp1/harness/runs/makings/making_1.json one "
    "script printed the key 'word' of the seven rows and nothing else, and of trained_out.json the line, the ratios "
    "and the words. Nothing closed was opened; nothing was trained, scored or evaluated.",
]

result = {
    "what": "The judge's result for the options for a second 3D experiment (3D-2): the judgement of three designs by two "
    "reviews, the design the judge would run, and a memo for the owner of at most 450 words. It fixes no protocol; "
    "nothing was trained, scored or evaluated. 3D-1 decided nothing: its numbers are used as pilot information only.",
    "written_utc": now + " (the clock was read in the step that wrote this file)",
    "result_file": str(OUT),
    "memo_file": str(HERE / "options_for_the_owner.md"),
    "judgement_file": str(HERE / "judgement.md"),
    "numbers_file": str(HERE / "numbers.md"),
    "cost_files": [str(HERE / "cost.py"), str(HERE / "cost.json")],
    "memo_words_by_wc": words,
    "recommendation_in_two_sentences": "Run option 2, beginning with its first step: a count of what 22 package eyes "
    "hold under other vessels and one long training, on eyes that are never test eyes (about 2 machine hours), then two "
    "questions of arms R and H with eight seeds at 4,000 and 8,000 steps, read once on 24 eyes that are grown after the "
    "rule is fixed (18 to 22 machine hours). It asks the owner's expectation where it is sharpest and on eyes that the "
    "package grows, no line on a training loss can leave every row without a word again, and its first step fixes "
    "nothing and serves any later experiment on package eyes.",
    "options": options,
    "questions_for_the_owner_with_defaults": questions,
    "for_the_coordinator": for_the_coordinator,
    "refused_by_a_safeguard": "Nothing was refused to me: no tool and no safeguard stopped a step. One refusal of an "
    "earlier stage bears on this one: the file review_validity/findings.md was refused to its reviewer by the tool that "
    "writes files and does not exist; I read review_validity.json in its place.",
    "what_i_could_not_take_into_account": "Nothing of the four readers (all four files were there and were read whole) "
    "and nothing of the two reviews (the validity review through its JSON file). Not read whole by me: the protocol, "
    "its two addenda, COORDINATOR.md, the harness's code, the specification of the truth volume and the scouts' file; "
    "I took them through the readers' quotes and opened the records behind the numbers that I took over.",
    "scores_1_to_5": {
        "criteria": [
            "can it decide (5 = it cannot end undecided for a reason that is known today)",
            "is its answer worth having for the owner's claim",
            "hours until an answer (5 = soonest)",
            "how much must be built first (5 = least)",
            "how well a sceptic's objections are met",
        ],
        "smallest": [2, 2, 5, 4, 2],
        "package": [2, 4, 1, 1, 2],
        "question": [4, 4, 3, 3, 3],
        "kind": "the judge's judgement, by the findings of the two reviews; reasons in judgement.md, section 2",
    },
    "the_design_i_would_run": {
        "name": "two questions on the package's eyes, after a count",
        "made_of": "the question-first design with the mends of both reviews, the two lengths of the smallest change "
        "and the first stage of the package design",
        "questions": "Q1: R less the best of seven rules, in U (the Dice under another vessel). Q2: H less R, in U. H "
        "less the best rule says whether there was anything to learn. L, the capillary row, U's three bands and the "
        "score without a threshold are printed beside, with ranges.",
        "eyes": "package eyes, 3 mm at the fovea, from one named commit, through the unchanged maker of 3D-1 on its "
        "frozen copy of the instrument: 16 train (6 scans; 96 volumes an arm), 2 thresholds, 4 development, 24 test "
        "(3 scans); test seeds from the digest of the fixed protocol",
        "training": "network and training of 3D-1; arms R and H; eight new seeds, each at 4,000 and at 8,000 steps "
        "(32 trainings); words read at 8,000",
        "how_far_each_arm_has_come": "no line on an arm's own loss; the move of each difference from 4,000 to 8,000 "
        "steps is measured seed by seed on development eyes, written without levels and frozen before a test eye is "
        "grown; a word must still hold when the test's range is shifted by the least favourable end of that move, else "
        "'depends on the length' and nothing follows; one run of 16,000 steps before the protocol looks beyond 8,000",
        "rule": "estimate and 90 % range over trainings, eyes and scans; a word only where the whole range lies on one "
        "side of a line; lines 0.05 and 0.02 as in the plan unless the owner fixes others first; one text fixed and "
        "attacked before any training; no second try, no third length, no line moved; each run reads the test eyes once",
        "hours": {
            "first_step": cost["the_first_step"]["hours"],
            "queue": cost["the_queue"]["hours"],
            "longer_form": cost["the_longer_form_8000_and_16000_steps"]["hours"],
        },
        "megabytes_kept": cost["megabytes_kept_sum"],
        "built_first": "a grower of package eyes at one commit; the maker's places; a harness with two arms, two "
        "lengths, scores along a run and the development job; two programs of the reading fixed by digest before the "
        "first training; the gate; one rehearsal of a queue killed in a training",
        "how_it_can_still_end_without_a_yes_or_no": [
            "a range lies between the two lines or holds one",
            "'depends on the length': the measured move could undo the word",
            "the first step stops the plan: a family fails a check on package eyes, or U has too few voxels",
            "a pass of the second question needs the price to be nearly nothing",
        ],
    },
    "not_known": [
        "whether spreads and moves of prototype eyes at 2,000 and 4,000 steps carry to package eyes, to 8,000 steps and "
        "to 16 training eyes",
        "whether a check on one doubling works: it is as untried as the line of 0.95 was",
        "how many voxels U has on more than one package eye, and whether both families pass their checks there",
        "what a step of training costs when the trainings do not run ahead of the other work",
        "when the merge of the capillary code reaches the development branch",
        "whether the source of amendment A10 holds a reason against a check on scores of development eyes",
    ],
    "the_memo": memo,
    "the_judgement": judgement,
    "the_numbers": numbers,
    "cost": cost,
}
OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
print(now, "| memo words", words, "| wrote", OUT, OUT.stat().st_size, "bytes")
