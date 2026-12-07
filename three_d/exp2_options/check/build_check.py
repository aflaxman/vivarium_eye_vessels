"""Writes the result of the last check of the options for a second 3D experiment.

It reads the clock, counts the words of the memo, takes my two number files of this folder
(queue_read.json, hours_again.json) and writes exp2_options/check.json. It trains, scores and
evaluates nothing and opens no file of an eye.

Run: nice -n 15 /opt/vev/bin/python -B build_check.py
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPTIONS = HERE.parent
MEMO = OPTIONS / "memo" / "options_for_the_owner.md"
RESULT = OPTIONS / "check.json"

VERDICT = "the memo may go to the owner once the listed points are mended"

IN_THREE_SENTENCES = (
    "All 18 numbers of the memo trace to a file and its key or come out again from the seconds of 3D-1's "
    "queue log, what the memo says of 3D-1 is right (seven rows without a word; a line of 5 % on the fall "
    "of the training loss, against which the main arm fell by 5.3 % at both doublings), and no sentence of "
    "the memo tells a difference between two arms of 3D-1, or between an arm and a rule, as a finding, a "
    "trend or a hint; the recommendation follows from the judgement, and the judgement from the two "
    "reviews, whose gravest findings it answers. "
    "The memo leaves out five things that an owner needs in order to choose: that the two test eyes of "
    "3D-1 are spent; that 'the package's eyes' are eyes of a side branch that is not merged, scanned by "
    "scratch code; that the new check on the length of training can itself hold a word back and the count "
    "of the first step can end the plan; that the 'two hours' of the first step come after half a day of "
    "building and need the training to run ahead of all other work; and what its third question means "
    "(lengths of 4,000 and 8,000 steps are never named). "
    "The judgement, which goes with the memo, has three sentences that carry a difference of 3D-1 as a "
    "hint, one of them the sentence 'part of the answer is forecast': with the five points mended in the "
    "memo, and that sentence struck or the judgement kept back, the memo may go."
)

NUMBERS_OF_THE_MEMO = [
    {
        "in_the_memo": "none of its seven questions",
        "value": "7 rows, each with the word 'not decided: not trained out'",
        "kind": "measured",
        "where": "exp1/harness/runs/makings/making_1.json, key word of the rows S1, S2, S2x, S3, S4, S4-K, S5",
        "again": "a line of mine printed that key and nothing else at 06:08 UTC on 6 December: seven rows, the same word in each",
        "traces": True,
    },
    {
        "in_the_memo": "fell by less than 5 %",
        "value": "the line 0.95 on the loss after twice the steps over the loss before",
        "kind": "measured (a record and a text)",
        "where": "exp1/harness/runs/trained_out.json, key line: 0.95; protocol, version 2, 4.2: 'An arm is trained out at 2,000 steps when the twin's loss on that set is not below 0.95 times the loss of seed 0'",
        "again": "read in both places",
        "traces": True,
    },
    {
        "in_the_memo": "the main training's fell by 5.3 % both times",
        "value": "ratios 0.94740 (2,000 to 4,000 steps) and 0.94741 (4,000 to 8,000); 1 less each is 5.26 %",
        "kind": "measured, then arithmetic",
        "where": "exp1/harness/runs/trained_out.json, at_2000.R.ratio = 0.9473983504 and at_4000.R.ratio = 0.9474119909",
        "again": "worked out: 5.26 % and 5.26 % (check/hours_again.json, the_fall_of_the_main_arm). A loss on 64 fixed windows of the arm's own training volumes: no score",
        "traces": True,
    },
    {
        "in_the_memo": "no length within this machine's reach is sure to meet it",
        "value": "no number: a reader's arithmetic and judgement",
        "kind": "judgement of the reader of the trainings",
        "where": "exp2_options/dynamics/how_they_trained.md, 'In short', point 6 ('The line cannot be met with any assurance at a length that this machine can run') and section 5.4 ('nothing measured says that the line is met with assurance at any length')",
        "again": "read in both places",
        "traces": True,
    },
    {
        "in_the_memo": "11 to 13 machine hours (option 1)",
        "value": "10.81 to 12.61 hours",
        "kind": "arithmetic",
        "where": "exp2_options/review_feasibility/hours.json, smallest.sum_hours_with_what_was_left_out: 10.81, 11.65, 12.61",
        "again": "check/hours_again.json, option_1: 10.53 to 12.49 hours by the rows of the design's own table (the design says 10.5 to 12.5), and 10.84 to 12.81 with the check before the start and the making of the words",
        "traces": True,
        "note": "numbers.md calls this 'rounded outward'; it is rounded to the nearest hour (outward would be 10 to 13)",
    },
    {
        "in_the_memo": "both (option 1: 'Decides: both'; option 2: 'Then both questions')",
        "value": "two questions",
        "kind": "the designs",
        "where": "exp2_options/design_smallest/design.md, section 2 (S1, S2); memo/judgement.md, section 3 (Q1, Q2)",
        "again": "read",
        "traces": True,
    },
    {
        "in_the_memo": "about 2 machine hours (the first step of option 2)",
        "value": "1.67 to 2.15 hours",
        "kind": "arithmetic",
        "where": "exp2_options/memo/cost.json, the_first_step.hours: 1.67, 2.15",
        "again": "check/hours_again.json, option_2.the_first_step.hours: 1.67 to 2.15. Not counted by the memo's arithmetic: a threshold at every look, which a score under another vessel needs (protocol, 4.2, 'Thresholds'; 16 looks on 2 eyes of 6 scans at 25 to 30 s a field: 0.22 to 0.27 hours), and the maker's checks in both families (up to 0.2 hours if they cost as the gate did). With both: 1.89 to 2.62 hours",
        "traces": True,
    },
    {
        "in_the_memo": "then 18 to 22",
        "value": "18.18 to 22.18 hours",
        "kind": "arithmetic",
        "where": "exp2_options/memo/cost.json, the_queue.hours: 18.18, 22.18",
        "again": "check/hours_again.json, option_2.the_queue.hours: 18.18 to 22.17 (32 trainings 14.55 to 17.12; everything else 3.63 to 5.06)",
        "traces": True,
    },
    {
        "in_the_memo": "a number between two lines",
        "value": "the lines 0.02 and 0.05",
        "kind": "a text",
        "where": "protocol, version 2, section 5 ('0.02 and 0.05 are the plan's'); memo/judgement.md, section 3, 'The rule'",
        "again": "read",
        "traces": True,
        "note": "the memo names the two lines only further down, in its second question",
    },
    {
        "in_the_memo": "That step costs two hours",
        "value": "1.67 to 2.15 hours",
        "kind": "arithmetic",
        "where": "as 'about 2 machine hours'",
        "again": "as there",
        "traces": True,
    },
    {
        "in_the_memo": "Option 1 is a day sooner",
        "value": "words 1.5 to 3 days after the owner's choice for the smallest design, 3 to 4 days for the mended question-first design",
        "kind": "a reviewer's judgement, no measurement",
        "where": "exp2_options/review_feasibility/findings.md, section 6, the table of the roads, and its last paragraph ('a day or more beyond S in all (judgement)')",
        "again": "read",
        "traces": True,
    },
    {
        "in_the_memo": "0.05 \"clearly more\"",
        "value": "the margin of a pass of 3D-1's first row",
        "kind": "a text",
        "where": "protocol, version 2, section 5, the table, row S1: 'all four count at +0.05'. The words 'clearly more than the best rule' are the judgement's (section 3)",
        "again": "read",
        "traces": True,
    },
    {
        "in_the_memo": "0.02 \"no more than a rule\"",
        "value": "the bound of a fail of 3D-1's first row",
        "kind": "a text",
        "where": "protocol, version 2, section 5, the table, row S1: 'stays at or below +0.02' and 'finds no more than a rule can read'",
        "again": "read",
        "traces": True,
    },
    {
        "in_the_memo": "agreement from 0 to 1",
        "value": "the Dice score",
        "kind": "a definition",
        "where": "protocol, version 2, 3.6: L = 2 |A and P| / (|A| + |P|), and U the same under another vessel",
        "again": "read",
        "traces": True,
    },
    {
        "in_the_memo": "first question not failed, second passed",
        "value": "what 3D-1's table asks before a signal volume",
        "kind": "a text",
        "where": "protocol, version 2, section 5, the table, row S1: 'Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold'; 'Not decided: S1 has not failed, so by step 9 of the plan a signal volume may still be written if S2 passes and the checks hold'",
        "again": "read",
        "traces": True,
        "note": "the memo leaves out the third condition, 'and the checks hold'",
    },
    {
        "in_the_memo": "8,000 steps (twice, in the third question)",
        "value": "the length at which the recommended design reads its words",
        "kind": "the design",
        "where": "memo/judgement.md, section 3 ('Words are read at 8,000'); the longest length that 3D-1 ran: exp1/harness/runs/queue.log, five 3D jobs and one 2D job of 8,000 steps and none longer (check/queue_read.json, kinds)",
        "again": "counted in the log",
        "traces": True,
    },
    {
        "in_the_memo": "32 to 38 hours",
        "value": "32.44 to 38.15 hours",
        "kind": "arithmetic",
        "where": "exp2_options/memo/cost.json, the_longer_form_8000_and_16000_steps.hours: 32.44, 38.15",
        "again": "check/hours_again.json, option_2.the_longer_form.hours: 32.44 to 38.15. A training of 16,000 steps is worked out as twice one of 8,000; none was ever run",
        "traces": True,
    },
    {
        "in_the_memo": "one long training",
        "value": "one run of the main arm of 16,000 steps",
        "kind": "the design",
        "where": "memo/judgement.md, section 3, 'First, before any protocol'; exp2_options/dynamics/how_they_trained.md, 9 ('one training of 16,000 steps of the main arm ... About 1.3 hours')",
        "again": "read",
        "traces": True,
    },
]

CAVEATS_ON_THE_NUMBERS = [
    "Every hour of the memo is an hour at the pace of 3D-1's queue, in which each training ran at nice 5 with two threads ahead of every other job (queue.log: every training starts at nice 5, every other job at nice 15; check/queue_read.json, nice_by_kind). At the 1.67 and 1.94 s a step that the harness met at nice 15 under load (review_feasibility/findings.md, 2.1) the long run of the first step takes 7.4 to 8.6 hours and the 32 trainings of the queue 89 to 103 (check/hours_again.json). The memo does not say so; numbers.md and memo.json tell the coordinator.",
    "'About 2 machine hours' leaves out a threshold at every look and the maker's checks (1.9 to 2.6 hours with both), and the half day of building before the step (memo/judgement.md, section 3, 'Built first'; review_feasibility/findings.md, P-2).",
    "'A day sooner' rests on a reviewer's judgement of days, not on a measurement.",
    "A training of 16,000 steps (the long run of the first step; the longer form) was never run: its seconds are twice those of 8,000 steps.",
]

NUMBERS_OF_THE_JUDGEMENT = [
    "Smallest design 10.5 to 12.3 hours by the log, 10.8 to 12.6 with what it left out: review_feasibility/hours.json, smallest. Right.",
    "The old test says 'more than 0.05' in 19 % of sets at a truth of 0.045: review_validity.json, my_own_arithmetic.selected, 0.194. Right (a reviewer's draws).",
    "Package design 21.1 to 25.2 hours; 23.4 to 27.8 with what it left out and its first stage; 41 to 48 with 16,000 steps; 1.5 to 2.0 GB at its peak: hours.json, package. Right.",
    "Question-first design 24.8 to 28.7 hours; 56 % of its training in ten twins: hours.json, question. Right.",
    "5,382 voxels under another vessel on the one package eye counted, against 8,900 to 12,823 on the prototype eyes: package/contact_b.json, truth.class_voxels_under_another_vessel_shown = 5382; package/what_it_can_supply.md, 1.5. Right. The second pair is a count in the truth of the eight eyes of 3D-1, its test eyes among them: no score, and pilot information from an experiment that decided nothing.",
    "A move of 0.010 a doubling is not told from 0 in 68 to 89 % of sets of five seeds: review_validity.json, my_own_arithmetic.selected. Right (the recommended design has eight seeds; the number is for five).",
    "'The pilot's two eyes gave 0 for that part': design_question/figures.json, ranges_by_the_parts_of_the_pilot, R-rule.U.all, sd_eye_main: 0.0 at both lengths. Right (a spread between eyes, no difference between arms).",
    "1.67 and 1.94 s a step without priority, about six times as long: review_feasibility/findings.md, 2.1. Right.",
    "The design it would run: 18 to 22 hours (14.6 to 17.1 of trainings, 3.6 to 5.1 of all else), 32 to 38 in the longer form, 89 to 103 hours of trainings without priority, 0.9 to 1.35 GB kept: memo/cost.json. Right, and the hours come out again in check/hours_again.json.",
    "3D-1 cost 13.6 hours of the machine: queue.log, first line 13:05:20 UTC on 5 December, last line 02:41:15 UTC on 6 December, 48,955 s (check/queue_read.json). Right. 12.5 hours of building before: review_feasibility/findings.md, 2.4. Right.",
    "Branches: the development branch at d450498, the merge commit 8afc4d2 on a side branch, the truth branch at 318c668. Right by my own read-only look at 06:17 UTC on 6 December. Since then the side branch stands one commit further (7f7418d, committed 06:01:09 UTC); 8afc4d2 is an ancestor of it and not of the development branch.",
    "'It has 30 items now' (exp1/DISCLOSURES.md): right when written; item 31 was written at 06:07 UTC on 6 December.",
    "A pass of the second question needs a truth of at most about 0.008 to 0.016: 0.05 less 0.042 and less 0.034 (design_question/design.md, section 2). Right as arithmetic.",
    "A signal volume, one to two weeks by the plan: spec_truth/inputs/plan_of_the_judge.md, step 9, 'effort: 1 to 2 weeks'. Right.",
    "The validity review's lengths 24 to 31 hours, the feasibility review's 18 to 21: review_validity.json, line 10 of its ten lines; review_feasibility/findings.md, section 7, line 10. Right.",
]

WEIGHED_AND_NOT_COUNTED = [
    "Memo, first paragraph: 'the main training's fell by 5.3 % both times'. It holds an arm against the line of the guard, on the training side. It is the recorded reason for the word of 3D-1 (trained_out.json) and no score of a test eye. Not counted.",
    "Memo, option 1: 'Risk: its first question may again get no word'. It names a way in which a successor can end undecided, and gives no size, no sign and no arm. It rests on a designer's chance, which rests on sizes of the pilot: the use that the brief allows. Not counted. A reader may still wonder why the first question and not the second is named.",
    "Memo, option 2: 'Risk: a number between two lines, not a yes or no'. The same: a way of ending, not a statement about 3D-1. Not counted.",
    "Memo, third question: 'If the long training still gains after 8,000 steps'. It speaks of the long run that is still to be made. Not counted.",
]

HINTS_IN_THE_JUDGEMENT = [
    "In the judgement, not in the memo (memo/judgement.md, section 1.4, last point, lines 143 to 148): 'With families, arms and lines kept, part of the answer is forecast. By the sizes that the designs quote, without sign, the two main differences did not lie near the lines they would be held against (S, section 4, the table; pilot information from an experiment that decided nothing).' A hint: it uses the differences of 3D-1's test eyes to say which word a successor would give. It is also not what its source says: in the table it cites (design_smallest/design.md, section 4, row 'R less best rule', column 'size at 4,000'), three of the four sizes of the first question lie 0.004 to 0.005 from the line 0.02 that the judgement's own design keeps (sizes without sign; pilot information from an experiment that decided nothing). Its author leaves it to the coordinator (memo.json, for_the_coordinator, item 5: 'strike that point if it is more than the brief allows'). It is more: strike it.",
    "In the judgement, not in the memo (memo/judgement.md, section 1.1, lines 56 to 59, and again in the table of section 2): 'The new word \"small gain\" at +0.02 is a margin moved after the differences of 3D-1's test eyes were seen, \"made with the pilot's sizes in view\" in the design's own words (V, S-1).' The fault of the design is told rightly, but the word that is quoted gives away a direction of a difference between an arm and a rule, as the validity review told the coordinator (review_validity.json, for_the_coordinator, third point). numbers.md names the same word once, in its row on option 1.",
    "In the judgement, not in the memo (memo/judgement.md, section 1.2, line 89, and again in the table of section 2): 'The mark \"more\" at 0 was added with the pilot's sizes in view (V, P-1).' The same: the quoted mark gives away a direction.",
]

POINTS_LEFT = [
    "TO MEND IN THE MEMO, 1. The test eyes of 3D-1. No sentence says that its two test eyes were read once and can test nothing again. That is why options 1 and 2 need new eyes and why training longer and reading again is no option. One clause in the first paragraph mends it.",
    "TO MEND IN THE MEMO, 2. 'The package's eyes', 'eyes the package grows' (option 2, its first step, the recommendation). Today these are eyes that the capillary code grows at commit 8afc4d2, which stands on a side branch and not on the development branch (my read-only look at 06:17 UTC on 6 December); no panel has seen its capillary beds; and their volumes are made by the scratch maker of 3D-1 on a frozen copy of the instrument. The judgement asks that every sentence of a result says so (section 3, 'Eyes'). The memo says it nowhere, and it is the ground on which option 2 'says more' than option 1. One clause in option 2 mends it.",
    "TO MEND IN THE MEMO, 3. The risk of option 2 names one way to end without a yes or a no. The judgement's table names more, and the memo has none of them: (a) option 2 keeps a check on the length of training, as option 1 does, and that check can hold a word back ('depends on the length'), most of all a 'no' while the network still gains; (b) the count of the first step can end the plan (too few voxels under another vessel on package eyes, or a family that fails the maker's checks). The sentence 'no line on a training loss can again silence every question' is true and lets a reader think that the length can no longer take a word. Name (a) and (b) in the risk.",
    "TO MEND IN THE MEMO, 4. 'That step costs two hours'. These are the machine's hours. By the judgement (section 3, 'Built first') and the feasibility review (P-2) half a day of building comes before the step, and its training must run ahead of all other work (7.4 to 8.6 hours for that one run otherwise). With a threshold at every look and the maker's checks it is 1.9 to 2.6 hours by my arithmetic. Say 'about two machine hours, after half a day of building'.",
    "TO MEND IN THE MEMO, 5. The third question cannot be followed from the memo alone. The memo never says that the experiment trains every network to 4,000 and to 8,000 steps and reads its answers at 8,000, nor what 'a longer form' is (8,000 and 16,000 steps). Its default 'no' is not the judgement's leaning ('If the long run speaks against that, the longer form is the answer'), and no reason is given; with 'no', the long training of the first step changes nothing by default. Say the lengths once, and why the default is 'no'.",
    "LESSER, MEMO, 6. The default of the second question keeps 'second passed' as the condition for a signal volume. By the judgement's own arithmetic the second question passes nine times in ten only if the true price is at most about 0.008 to 0.016 of the score. The owner is asked to keep that default without being told. The default also leaves out 'and the checks hold' of 3D-1's table.",
    "LESSER, MEMO, 7. Option 1, 'Decides: both'. The judgement holds that its first question 'most likely ends undecided again' (its designer: three chances in four, a judgement that nobody tested), and its own check on the length can also hold a word back. 'Could decide both' is what the judgement bears. Not told either: its test reads trainings and no eyes, and its development eyes are the two spent test eyes of 3D-1 (validity review, S-2 and S-3); a protocol for option 1 would have to mend both.",
    "LESSER, MEMO, 8. Option 3 is told in two short sentences. The judgement's own sentence, 'A pause is a fair choice if the owner holds the truth volume to be enough for now', and its strongest grounds for a pause (an experiment now runs on eyes of a side branch through scratch code, and its trainings must run ahead of all other work, which slows the merges of the package) are not in the memo. The recommendation gives no reason against option 3 but the low cost of the first step.",
    "LESSER, MEMO, 9. The clause 'no line on a training loss can again silence every question' holds for option 1 as well, so it is no reason for option 2 over option 1.",
    "LESSER, MEMO, 10. Words. Not explained: 'loss', 'depth physics', 'an unseen form', 'signal volume', 'steps', 'the old prototype kind'. 'Rule' stands for two things (the written rule of an experiment, and a hand-written method without learning); 'word' stands for a verdict; 'a new reading of scores' and 'a rule attacked before training' are words of the project. 'A count of the package's eyes in depth' does not say what is counted (the voxels under another vessel, and the maker's checks). Two sentences have 41 and 36 words. The recommendation stands fifth; an owner who wants the whole first would find it in the first lines.",
    "LESSER, MEMO, 11. Time. The memo gives no days until an answer (1.5 to 3 days for option 1, 3 to 4 for option 2 by the feasibility review's judgement), only 'a day sooner'. It does not say that a third design was weighed and set aside (four questions on the package's own truth and merged instrument: it waits for two merges and has no date).",
    "JUDGEMENT, 12. Strike the last point of section 1.4 ('part of the answer is forecast'): it is a hint, and it is not what the table it cites says. Its author leaves that to the coordinator (memo.json, for_the_coordinator, item 5).",
    "JUDGEMENT, 13. The quoted words 'small gain' at +0.02 (sections 1.1 and 2) and 'more' at 0 (sections 1.2 and 2) give away a direction; numbers.md has the first once. If the judgement and the numbers go to the owner, say 'a new word at a lower line' and 'a new mark', or keep both files back.",
    "JUDGEMENT, 14. Not spelled out for its own design: by its reach of 0.018 to 0.028 from a line, 'no more than a rule' comes nine times in ten only where the true gain is at most about +0.002 to -0.008, less the shift for the move: the network must be no better than the rule (the validity review said the like of the package design, P-2). Its table of ways to end undecided lacks the case that the network taught the test's physics is no ceiling (the question-first design had it). 'U has too few voxels' has no number. The long run of the first step is not said to use a seed that the test does not use. That the moves and the test come from the same runs is told to the coordinator (memo.json, item 8) and not written in the judgement.",
    "JUDGEMENT, 15. 'It has 30 items now' (exp1/DISCLOSURES.md): 31 since 06:07 UTC on 6 December.",
]

FOR_THE_COORDINATOR = [
    "The memo stands at 449 of 450 words by wc -w (438 to 441 without the marks of headings and lists). Each of the five mends needs a cut. The two lists of what is built first (14 and 15 words) could give way to days of building.",
    "Whether judgement.md and numbers.md go to the owner with the memo is yours to decide. If they do, strike the last point of section 1.4 of the judgement first, and decide on the two quoted words ('small gain', 'more' at 0).",
    "The first step shows the main arm's own score on development eyes of the package. Have the owner's answer to the second question (the lines) in writing before that step prints a level, so that no line is chosen with a level in view. Before the step runs, fix in writing what stops the plan, with a number for 'too few voxels under another vessel', and take a seed for the long run that the test will not use.",
    "Every hour of the memo needs the trainings to run at nice 5 with two threads ahead of all other work on the machine, as in 3D-1 (there a departure: exp1/COORDINATOR.md, A15). Without it the long run takes 7.4 to 8.6 hours and the 32 trainings 89 to 103. The three other runs on the machine pay for it.",
    "The eyes of option 2: commit 8afc4d2 is not on the development branch; its side branch stood one commit further at 06:17 UTC on 6 December (7f7418d, committed 06:01:09 UTC). Name 8afc4d2 in the protocol and keep it reachable.",
    "If the owner chooses option 1, its protocol has to mend what the validity review found and the memo does not tell: the test that reads no eyes (S-2), eyes 6007 and 6008 read again as development eyes (S-3: moves only, or new eyes), and the proof that new prototype eyes are of the old kind (S-4).",
    "Disk at 06:15 UTC on 6 December: 10,072 MB free, 1.97 GB above the floor of 8.1 GB. Option 2 keeps 0.9 to 1.35 GB; the harness's own bound of 950 MB on its folder would stop it (review_feasibility/findings.md, 2.3).",
    "exp1/DISCLOSURES.md has 31 items since 06:07 UTC on 6 December; the brief names 25 and the judgement 30. review_validity/findings.md does not exist (the tool that writes files refused it to its reviewer); the review is whole in review_validity.json, which I read whole.",
    "numbers.md, row '11 to 13 machine hours': 'rounded outward' should read 'rounded to the nearest hour'. Nothing else in it is wrong that I found.",
    "The source of amendment A10 lies in a closed folder. The recommended design reads scores of development eyes where A10 asked for the training side only; somebody who may read the source should say whether its reason stands.",
    "What I did beyond plain reading: check/queue_read.py and check/hours_again.py (they read exp1/harness/runs/queue.log and compute); one line that printed the key 'word' of the seven rows of makings/making_1.json and nothing else; the keys and the key 'seconds' of exp1/gate/gate.json; the last three lines of exp1/harness/make_cache.log (times and sizes of the cache maker; no array); git branch, git log and git merge-base with --no-optional-locks; df and uptime. Nothing closed was opened. Nothing was trained, scored or evaluated. I changed no file but those of my folder and check.json.",
]

REFUSED = (
    "Nothing was refused to me: no tool and no safeguard stopped a step of this check. One refusal of an "
    "earlier stage bears on it: the file review_validity/findings.md was refused to its reviewer by the tool "
    "that writes files and does not exist; I read review_validity.json in its place."
)


def words_of_the_memo() -> dict:
    text = MEMO.read_text()
    tokens = text.split()
    marks = [t for t in tokens if re.fullmatch(r"[#\-\*]+|\d+\.", t)]
    plain = re.sub(r"[*#_`]", "", text)
    with_letter = [t for t in plain.split() if re.search(r"[A-Za-z0-9]", t)]
    sentences = [s for s in re.split(r"(?<=[.?!])\s+", re.sub(r"\s+", " ", plain)) if s.strip()]
    lengths = sorted((len(s.split()) for s in sentences), reverse=True)
    return {
        "by_wc": len(tokens),
        "marks_of_headings_and_lists_among_them": len(marks),
        "tokens_with_a_letter_or_a_digit": len(with_letter),
        "the_same_without_the_numbers_of_the_list": len(with_letter) - 3,
        "limit": 450,
        "within_the_limit": len(tokens) <= 450,
        "sentences": len(sentences),
        "words_of_the_two_longest_sentences": lengths[:2],
    }


def main() -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    queue = json.loads((HERE / "queue_read.json").read_text())
    hours = json.loads((HERE / "hours_again.json").read_text())
    traced = sum(1 for row in NUMBERS_OF_THE_MEMO if row["traces"])
    not_traced = [row["in_the_memo"] for row in NUMBERS_OF_THE_MEMO if not row["traces"]]
    result = {
        "what": "The last check of the options for a second 3D experiment (3D-2) before they go to the owner: the memo, its judgement and its numbers, held against the three designs, the two reviews, the readers' files and the frozen records of 3D-1. I wrote none of them and changed none. Nothing was trained, scored or evaluated. 3D-1 decided nothing. Where a number of its test eyes stands below it is a size without its sign or a count, used to check one sentence: pilot information from an experiment that decided nothing.",
        "written_utc": stamp + " (the clock was read in the step that wrote this file)",
        "result_file": str(RESULT),
        "verdict": VERDICT,
        "in_three_sentences": IN_THREE_SENTENCES,
        "numbers_traced": traced,
        "numbers_that_did_not_trace": not_traced,
        "sentences_that_tell_a_difference_of_3d_1_as_a_finding": {
            "in_the_memo": [],
            "in_the_judgement_as_a_hint": HINTS_IN_THE_JUDGEMENT,
        },
        "what_was_read": {
            "whole": [
                "memo/options_for_the_owner.md, memo/judgement.md, memo/numbers.md, memo/cost.py, memo/cost.json",
                "design_smallest/design.md, design_package/design.md, design_question/design.md",
                "review_validity.json (the validity review; its findings.md does not exist)",
                "review_feasibility/findings.md, hours.py, hours.json, queue_times.json",
                "exp1/harness/runs/trained_out.json and queue.log",
            ],
            "in_part": [
                "exp1/protocol/protocol.md: 3.6 (the scores), 4.2 (thresholds; trained out), 5 (the rule of reading and its table)",
                "texts/what_follows.md: 1.4 to 1.6, 3.4, 5.7, 6, 7",
                "dynamics/how_they_trained.md: its head, 'In short', 2, 5, 6.3, 6.7, 6.8, 8, 9",
                "pilot/what_a_successor_must_see.md: 'In short'",
                "package/contact_b.json and contact_a.json (their heads); package/what_it_can_supply.md (headings and the lines of its timings and counts)",
                "design_question/figures.json (one key); memo.json (its keys, its recommendation, its list for the coordinator)",
                "exp1/harness/runs/makings/making_1.json (the key word of its seven rows); exp1/gate/gate.json (its keys and the key seconds)",
                "exp1/DISCLOSURES.md (the heads of its items); exp1/COORDINATOR.md (the lines of 12:49 to 13:06 UTC and the head of A10); spec_truth/inputs/plan_of_the_judge.md (steps 7 to 9)",
                "exp1/harness/make_cache.log (its last three lines: times and sizes)",
            ],
            "not_read": [
                "addendum 1 and addendum 2 themselves; the harness's code; the volume maker's code; the specification of the truth volume",
                "exp1/harness/runs/scores.json, scores_second.json, freeze.json, rules/rules.json, the record of any run",
                "pilot/spread.json, dynamics/curves.json, texts.json, dynamics.json, pilot.json, package.json, the three design_*.json",
            ],
            "closed_and_not_opened": "every file of the test eyes, every network's answers, the trial runs, exp1_kept, every real picture, array or label, octa/data, octa/eval, octa/round3, exp1/report",
        },
        "1_numbers": {
            "numbers_traced": traced,
            "numbers_that_did_not_trace": not_traced,
            "each_number_of_the_memo": NUMBERS_OF_THE_MEMO,
            "caveats_on_numbers_that_trace": CAVEATS_ON_THE_NUMBERS,
            "the_hours_worked_out_again": hours,
            "the_queue_of_3d_1_read_again": {
                "first_line": queue["first_line"],
                "last_line": queue["last_line"],
                "span_hours": queue["span_hours"],
                "jobs_ended": queue["jobs_ended"],
                "exit_codes": queue["exit_codes"],
                "trainings": queue["trainings"],
                "threshold_jobs": queue["threshold_jobs"],
                "jobs_on_the_test_eyes_with_the_rules": queue["test_eye_jobs"] + 1,
                "seconds_of_a_3D_training": {
                    kind: [queue["kinds"][kind]["least"], queue["kinds"][kind]["median"], queue["kinds"][kind]["most"]]
                    for kind in ("train 3D 2000", "train 3D 4000", "train 3D 8000")
                },
                "seconds_of_a_2D_training": {
                    kind: [queue["kinds"][kind]["least"], queue["kinds"][kind]["median"], queue["kinds"][kind]["most"]]
                    for kind in ("train 2D 2000", "train 2D 4000", "train 2D 8000")
                },
                "nice_of_trainings": queue["nice_by_kind"]["train 3D 4000"],
                "nice_of_every_other_job": queue["nice_by_kind"]["test 3D"],
            },
            "numbers_of_the_judgement_spot_checked": NUMBERS_OF_THE_JUDGEMENT,
        },
        "2_the_word_of_3d_1": {
            "every_row_not_decided_not_trained_out": "Told right, in plain words: 'It decided none of its seven questions.' The record has the word 'not decided: not trained out' for all seven rows.",
            "the_guard_and_its_line": "Told right: 'Its rule gave a word only if a training's loss fell by less than 5 % on doubling the training; the main training's fell by 5.3 % both times'. By trained_out.json the line is 0.95 and the main arm's ratio was 0.9474 at both doublings. 'No length within this machine's reach is sure to meet it' is the judgement of the reader of the trainings and is told without that mark.",
            "the_test_eyes_spent": "Not told. No sentence of the memo says that the two test eyes of 3D-1 were read and are spent. The judgement knows it ('the spent eyes read again', section 2) and its design takes new eyes.",
            "anything_told_wrong": "No. What the memo says of 3D-1 is right; one thing is missing.",
            "in_the_judgement": "'3D-1 decided nothing' stands in its head, with the three kinds of pilot number that it uses (a spread, a move of one arm against itself, a size without its sign).",
            "sentences_of_the_memo_that_tell_a_difference_as_a_finding_a_trend_or_a_hint": [],
            "sentences_of_the_memo_weighed_and_not_counted": WEIGHED_AND_NOT_COUNTED,
            "sentences_of_the_judgement_that_carry_a_difference_as_a_hint": HINTS_IN_THE_JUDGEMENT,
        },
        "3_the_recommendation": {
            "does_it_follow_from_the_judgement": "Yes. Option 2 is the design of section 3 of the judgement (two questions under another vessel on eyes that the capillary code grows, after a count and one long run), with its hours. 'Beginning with its first step' and the default 'that first step only' are section 4's last sentence: 'I would take that step in either case, and decide on the queue with its counts in hand.' One default is not the judgement's: 'no' to the longer form (points left, 5).",
            "does_the_judgement_follow_from_the_findings": "Yes. Both reviews, each alone, would run the question-first design mended, and the judgement takes it with the mends of both. Three choices are its own and are marked as judgement: every seed at 4,000 and 8,000 steps (the feasibility review's) where the validity review keeps twins of 16,000; the lower line at 3D-1's 0.02 where the validity review puts 0; 16 training eyes of 6 scans. Each has its reason, and the first has its price written down ('the next doubling is supposed to move a difference no further than the last one did').",
            "grave_findings": [
                "Validity, S-1 with S-2 (the gravest of the smallest design: a margin moved under a new word; a test that reads no eyes). Answered: the word is struck and the design is not taken. The memo's option 1 does not say that its test and its development eyes would have to be mended.",
                "Validity, P-1 with P-2 (the gravest of the package design: a mark added with sizes in view; words against the owner's expectation out of reach). Answered in part: the design is not taken and the lines are left to the owner before any protocol (the memo's second question). What P-2 says carries over to the recommended design in a weaker form and is not spelled out: a 'no' to the first question needs a network that is no better than the rule (points left, 14).",
                "Validity, Q-1 with Q-2 (the gravest of the question-first design: no word is held back for the length; a shown gain called a fail). Answered: a word must outlast the least favourable end of the measured move, else 'depends on the length'; and there are zones in the place of one line. Weaker than the reviewer asked in one thing: the move is taken from 4,000 to 8,000 steps and the next doubling is supposed, where the reviewer would measure 8,000 to 16,000. The judgement says so and puts one long run of the main arm before the protocol; for the second question nothing looks beyond 8,000 steps.",
                "Validity, C-1 to C-5 (against all three). C-2 (more draws of the physics, the same for both arms) and C-3 (test seeds from the digest of the fixed protocol) are taken. C-1 is answered in part: amendment A10 is to be answered in writing, its source is named as closed; that the moves and the test come from the same runs is told to the coordinator and not written in the judgement. C-4 and C-5 are answered by what is printed beside each word; no sentence for the owner carries the sceptic's four points (no structural channel, the sum form of the test family, a geometry that nobody has judged, 'a form it never saw').",
                "Feasibility, 2.1 (the pace is that of trainings with priority). In the judgement, with the hours without priority. Not in the memo; the coordinator is told.",
                "Feasibility, 2.2 to 2.4, Q-1, Q-2, Q-3, Q-8, P-2 (a kill of the queue never met; the disk; what building cost in 3D-1; twins of a length nobody ran; a stop in the middle of the queue; count first; check both families; the first stage must teach the arm it decides for). Each is taken into the design of section 3.",
            ],
            "passed_over": "No grave finding is passed over in the judgement. Three are answered there and do not reach the memo: the side branch and the scratch maker, the priority of the trainings, and the check on the length that can hold a word back.",
            "ways_to_end_undecided_that_the_memo_does_not_name": [
                "'Depends on the length': the new check holds a word back when the least favourable end of the measured move could undo it. It bars a 'no' to the first question for as long as the network still gains. On the training side the main arm of 3D-1 fell at the same rate at both doublings (trained_out.json), and the recommended design teaches on 96 volumes where 3D-1 had 30, so at 8,000 steps each volume is seen about a third as often (my arithmetic from dynamics/how_they_trained.md, 5.1: 23.6 passes over 30 volumes). Named in the judgement's table; not in the memo.",
                "The count of the first step ends the plan: too few voxels under another vessel on package eyes (one eye was counted: 5,382, about half of the prototype eyes'), or a family that fails the maker's checks there (one scan of one family was checked). Named in the judgement's table; the memo says 'after a count' and not what the count can do.",
                "The second question cannot pass unless the price is nearly nothing (a truth of at most about 0.008 to 0.016), and the memo's own default asks for 'second passed' before a signal volume. Named in the judgement's table; not in the memo.",
                "The pace: without the trainings ahead of all other work, 89 to 103 hours of trainings. In the judgement; not in the memo.",
                "A range wider than planned: every reach number rests on two prototype eyes, three seeds and shorter trainings (the judgement, section 5). The memo's 'a number between two lines' covers the outcome and not this cause.",
            ],
            "ways_that_the_judgement_does_not_name_either": [
                "A 'no' to the first question needs a true gain of about 0 or less, by the judgement's own reach: the first question can end 'clearly more' or as a number with its range, and hardly as 'no more than a rule'.",
                "The network taught the test's own physics is no ceiling (its gain over the best rule does not lie above 0.05): then 'no more than a rule' cannot be said and the price has nothing to be held against. The question-first design named it; the judgement's table does not.",
                "A fault: the two scorers or the two programs for the words differ; the queue is killed and nobody starts it again; the disk falls under its floor through other work; the harness's bound of 950 MB on its folder (the last is told to the coordinator in memo.json, item 4).",
            ],
        },
        "4_the_options": {
            "are_they_real_alternatives": "Yes. Option 1 and option 2 differ in the eyes (prototype against the capillary code's), in the test (trainings alone against trainings, eyes and scans), in the score that carries the word, in hours (11 to 13 against 2 and then 18 to 22) and in days. Option 3 is a true 'no'. The default of the first question is a fourth choice, the first step alone, and the memo offers it openly.",
            "option_1": "Cost right. Risk told too mildly and 'Decides: both' too strongly (points left, 7). Fair in what matters most: 'silent on the package's eyes' and 'says less' are the judgement's and the feasibility review's words for it. The slips do not favour the recommendation.",
            "option_2": "Cost right in machine hours; the building before the first step and the priority of the trainings are missing (points left, 4). Its risk names one way to end without a yes or a no and 'the physics stays assumed'; the check on the length and the count are missing (points left, 3). 'The package's eyes' says more than holds today (points left, 2). These three lean towards the option that is recommended.",
            "option_3_nothing_more_in_3d_for_now": "Weighed honestly in the judgement (section 4: five grounds for it, four against, and 'A pause is a fair choice if the owner holds the truth volume to be enough for now'). In the memo it is told fairly but thin: one gain ('The time goes into the package'), one fact ('Its volume of exact labels is written anyway'), and its risk. The judgement's sentence that a pause is a fair choice is not there, nor its strongest grounds (points left, 8). 'No machine hours' is right.",
            "left_out": "The third design (four questions on the package's own truth and the merged instrument) is not named. Both reviews and the judgement set it aside: it waits for two merges and has no date. Its first stage lives on as the first step of option 2.",
        },
        "5_read_as_the_owner": {
            "words": words_of_the_memo(),
            "within_450_words": "Yes: 449 by wc -w, which counts nine marks of headings and lists as words.",
            "the_whole_before_the_parts": "In part. The memo opens with where 3D-1 left things, then three options, then the recommendation, then three questions with defaults. The order is clear, but the recommendation stands fifth; one line at the top would give the whole first.",
            "only_a_reader_of_the_protocol_could_follow": [
                "The third question: 'the long training', 'after 8,000 steps', 'a longer form'. The lengths of the trainings are named nowhere else in the memo.",
                "'does randomly drawn depth physics carry to an unseen form?': 'depth physics' and 'form' are words of the protocol.",
                "'a number between two lines': the lines come only in the second question.",
                "'a count of the package's eyes in depth': it does not say what is counted.",
                "'a new reading of scores', 'a rule attacked before training', 'gave a word', 'get no word', 'every word says': the project's own use of 'reading', 'attack' and 'word'.",
            ],
            "terms_not_explained": [
                "loss (of a training)",
                "depth physics; form",
                "signal volume (against the volume of exact labels)",
                "steps (of training)",
                "the old prototype kind (eyes made by scratch code, not by the package)",
                "rule: used for the written rule of an experiment and for a hand-written method without learning",
            ],
            "sentences": "About 34 sentences by a rough count, half of them of 12 words or fewer; two are long (41 and 36 words).",
            "no_word_about_how_the_work_was_organised": "None found in the memo, the judgement or numbers.md.",
        },
        "points_left": POINTS_LEFT,
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "refused_by_a_safeguard": REFUSED,
        "not_checked": [
            "Any chance that a designer or the judgement gives for a word: they are judgements on pilot information, and I tested none.",
            "The draws of the validity review and of the question-first design (their scripts were not run again); I held their numbers against their files only where the judgement quotes them.",
            "Whether the pilot's spreads carry to eyes of the capillary code, to 8,000 steps and to 96 training volumes: not known to anybody.",
            "The megabytes of memo/cost.json beyond their sum against the room on the disk.",
            "The addenda, the harness's code and the source of amendment A10 (closed).",
        ],
        "files": {
            "this_result": str(RESULT),
            "my_reading_of_the_queue_log": str(HERE / "queue_read.py") + " and " + str(HERE / "queue_read.json"),
            "the_hours_worked_out_again": str(HERE / "hours_again.py") + " and " + str(HERE / "hours_again.json"),
            "the_script_that_wrote_this_file": str(HERE / "build_check.py"),
            "the_memo": str(MEMO),
            "the_judgement": str(OPTIONS / "memo" / "judgement.md"),
            "the_numbers": str(OPTIONS / "memo" / "numbers.md"),
        },
    }
    RESULT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(stamp, "written", RESULT, RESULT.stat().st_size, "bytes")
    print("numbers traced:", traced, "not traced:", not_traced)
    print("points left:", len(POINTS_LEFT), "for the coordinator:", len(FOR_THE_COORDINATOR))
    print(json.dumps(result["5_read_as_the_owner"]["words"]))


if __name__ == "__main__":
    main()
