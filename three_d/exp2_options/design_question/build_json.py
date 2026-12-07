"""Writes ../design_question.json: the design 'question first' in full, for the next stage.

It reads design.md and figures.json beside itself and the clock. It trains nothing, scores
nothing and opens no file of 3D-1.

    nice -n 15 /opt/vev/bin/python -B build_json.py
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPTIONS = HERE.parent
RESULT = OPTIONS / "design_question.json"

NAME = "Question first: two questions, two arms, one length"

IN_THREE_SENTENCES = (
    "The design asks the two questions that bear most on the owner's claim: does a network "
    "taught on simulated voxel truth find vessels that lie under other vessels, in a depth "
    "physics it never saw, better than the best rule (R less the rule in the score U, margin "
    "0.05), and what does not knowing the physics cost (H less R in U, margin 0.05); it leaves "
    "out tubes, the stack as built, one fixed physics, arteries and veins and picture against "
    "volume, whose 3D arms took 63 % of the 3D steps of 3D-1. It trains R and H only, eight "
    "seeds each at 8,000 steps on eyes grown by the package's capillary code, and reads them "
    "once on 24 test eyes of 3 scans that are grown only after the rule is fixed, with a test "
    "that reads the error of the mean over the seeds and over the eyes. The guard 'trained "
    "out' is dropped: twins of 16,000 steps for five seeds an arm measure, on four development "
    "eyes and before any test eye exists, how each difference moves with twice the steps, and "
    "that move stands in the rule beside every word, so no row can end 'not trained out'; it "
    "costs 24 to 31 hours of this machine and about a day of building."
)

QUESTIONS = [
    "Q1, the gain. Arm R (simulated eyes, depth physics drawn at random for every scan) less "
    "the best of the seven rules without learning of 3D-1 (its numbers set on the threshold "
    "eyes in the held family, which favours the rule), in the score U: the Dice of marked "
    "against true lumen voxels, counted only where a vessel of 10 um or more lies above in the "
    "same A-scan; in the held family; margin 0.05. Pass: the whole 90 % range of the difference "
    "lies above +0.05 (taught on simulated truth, the network tells vessels from tails under a "
    "physics it never saw, better than any rule we could write). Fail: the whole range lies "
    "below +0.05 while H less the rule lies above it (what the truth taught did not carry that "
    "far). Why: if a rule reads what the network finds, simulated 3D truth is not worth making. "
    "Pilot (3D-1 decided nothing): this difference spread by 0.005 and 0.019 between seeds, "
    "0.044 between the scans of an eye, 0 between the two eyes; with 8 seeds and 24 eyes of 3 "
    "scans the range would be about +-0.010 to +-0.015, and by draws a word comes nine times "
    "in ten where the truth lies further than 0.018 to 0.028 from 0.05; its size in the pilot "
    "was 0.025 at 4,000 steps (sign not told), so it may end near the margin.",
    "Q2, the price of not knowing the physics. Arm H (trained on the held family, the test's "
    "own physics) less arm R, in U, in the held family; margin 0.05 (that of S2). Pass: the "
    "whole range lies below +0.05 and H less the rule lies above +0.05 (drawing the physics at "
    "random was nearly as good as knowing it). Fail: the whole range lies above +0.05 (what a "
    "network learns from these volumes hangs on the depth physics, which are assumed). Why: "
    "nobody has measured the depth physics of a clinical device, and Q2 says inside simulation "
    "how much the claim hangs on that; without H a fail of Q1 cannot be read. Pilot: 0.008 and "
    "0.022 between seeds, 0.040 between the eyes, 0.048 between scans; range about +-0.018 to "
    "+-0.022, and by draws a word comes nine times in ten where the truth lies further than "
    "0.034 to 0.042 from 0.05; its size in the pilot was 0.20 (sign not told), four margins.",
]

LEFT_OUT = [
    "S4 and the wiring half of S4-K (arm N): whether the eye model is needed where random "
    "tubes might do; the project's own question about its eyes stays open.",
    "S3 (arm Z): whether the stack as built teaches a shortcut; it is never written in any case.",
    "S2x (arm X): whether one fixed physics carries; the row had no pass and no fail.",
    "S5 and the depth half of S4-K (2D-V, 2D-P): what a volume adds to a projection, and so "
    "how a later test on real projections may be read.",
    "Arteries and veins (K2): no word; at the pilot's spread of 0.05 to 0.18 no number of "
    "seeds decides it. The network still answers the kind and K2 is printed.",
    "R0: no weights without tails for real volumes; a stage on real volumes gets a protocol "
    "and arms of its own, frozen before a real file is read.",
]

EYES = {
    "source": "the package's capillary code on its side branch (wip/capillary-port at cdc6cc3; "
    "the merge commit 8afc4d2 grew the same four files for eye 2001), 3 mm at the fovea, flow "
    "not solved; volumes by the maker of 3D-1 on its frozen copy of the instrument, families "
    "random and held as 3D-1's addenda fixed them, grid 16 x 304 x 304, truth by 3D-1's raster",
    "train": {"eyes": "8101 to 8108", "scans": 6, "families": "random for R, held for H", "volumes": 96},
    "threshold": {"eyes": "8111, 8112", "scans": 6, "families": "random and held", "volumes": 24},
    "development": {"eyes": "8121 to 8124", "scans": 4, "families": "held", "volumes": 16},
    "test": {
        "eyes": "8201 to 8224",
        "scans": 3,
        "families": "held",
        "volumes": 72,
        "may_be_raised_in_part_2_to": 48,
    },
    "why_the_test_eyes_are_unseen": "their seeds are named in part 1 and were never grown; the "
    "eyes are grown only after part 2 is fixed, so no definition, count or threshold is set "
    "with their truth in view; the harness refuses their files to every job but the one test "
    "job; each run reads them once",
    "the_two_spent_eyes_of_3D_1": "no part in the experiment (they are prototype eyes; every "
    "eye here is the package's); they gave the pilot's spreads, and the new programs of the "
    "reading may be tried on their frozen scores before they are fixed, as trial output that "
    "is told as no result",
    "training_seeds": "10 to 17 for both arms (new first weights; both arms of a seed share them)",
}

TRAINING = {
    "network": "the 3D U-Net of 3D-1, 88,869 parameters, the same windows, batch, optimiser, "
    "rate, schedule (5 % warm-up, cosine fall to 1 %) and loss, the last weights",
    "steps": "8,000 for every training that the test reads (seeds 10 to 17 of R and of H)",
    "twins": "seeds 10 to 14 of R and of H once more with 16,000 steps, the schedule stretched; "
    "a twin never reads a test eye",
    "the_guard_of_3D_1": "dropped, not mended: its line cannot be met with assurance at any "
    "length that was measured (the dynamics reader, 5.4)",
    "what_takes_its_place": "the length stage, on the 16 development volumes alone: for each "
    "difference the moves d_i(16,000) - d_i(8,000) of five seeds give the 90 % range of the "
    "move with twice the steps; it is fixed in part 2 before a test eye is grown; every word "
    "is said 'after 8,000 steps', and 'also with twice the steps' only if it still holds when "
    "the test's range is shifted by either end of the move's range",
    "how_sharp": "by the pilot's moves, +-0.007 to +-0.015 for Q1 and +-0.011 to +-0.023 for Q2",
    "what_it_can_miss": [
        "a slow drift that adds up beyond one doubling (nothing is said of 32,000 steps)",
        "a move on four development eyes that is not the move on the test eyes",
        "two arms equally far from their end that part later",
        "a reader who takes 'after 8,000 steps' for the answer",
    ],
    "when_it_is_checked": "once, after the ten twins, before part 2 is fixed and before a test "
    "eye is grown; if a move is known no better than to +-0.025, half the margin, the owner "
    "may stop with every test eye unseen",
}

RULE = {
    "part_1_fixed_before_any_training": "the two questions, U, the margin 0.05, the words, all "
    "seeds, 8,000 and 16,000 steps, the formulas, a helper that simulates the test by draws, "
    "and what part 2 may fill and nothing else: the ranges of the moves, the number of test "
    "eyes (24 to 48), the owner's go; no margin moves, nothing is trained again, each run is "
    "read on the test eyes once; a reader who did not write it attacks it before it is fixed",
    "the_test": "d_i is the difference of seed i over the test volumes, e_j that of eye j over "
    "seeds and scans; the range is the mean +- sqrt(h_s^2 + h_e^2), h_s = 1.895 sd(d) / "
    "sqrt(8), h_e = 1.714 sd(e) / sqrt(24) (Student's t, one-sided 95 %); 'above x' and "
    "'below x' are said of the whole range; by draws with the pilot's parts the range holds "
    "the true difference in 0.90 to 0.92 of sets",
    "read_when": [
        "the gate, on training, threshold and development eyes",
        "the length stage (seeds 10 to 14 at 8,000 and 16,000 steps on the development eyes); "
        "part 2 fixed; the owner's go",
        "seeds 15 to 17 at 8,000 steps",
        "the test eyes are grown, each of the 16 runs is read once, the scores are frozen, the "
        "words are made",
    ],
    "who_reads": "every score by the two scorers of 3D-1, which share no code; the moves and "
    "the words by two programs written apart, tried on made-up records, fixed by digest before "
    "a test eye is grown and held against each other blind",
}

UNDECIDED = [
    "Q1's range holds the margin 0.05. Judged one in three: the pilot's size of this "
    "difference, 0.025 (sign not told), plus what more steps add may lie near the margin. "
    "Learned all the same: the gain within about +-0.010 to +-0.015, and whether it lies "
    "above 0.",
    "Q2's range holds 0.05. Judged one in ten, if its size is anything like the pilot's 0.20. "
    "Learned all the same: the price with its range.",
    "H is no ceiling: H less the rule is not above 0.05, so a fail of Q1 and a pass of Q2 "
    "cannot be said. Judged one in twenty (pilot: size 0.23, range +-0.014). Learned: the held "
    "family leaves little to learn, which is a finding about the test.",
    "The owner stops after the length stage, because a move is known no better than to half "
    "the margin or because U rests on too few voxels in package eyes (5,382 in the one eye "
    "counted, 8,900 at least in the prototypes). Judged one in five. Learned: how the "
    "differences move with the steps and what package eyes give; all test eyes stay unseen "
    "for the next design.",
    "A family fails the gate's checks C1 to C4 on the threshold eyes of the package. Judged "
    "one in ten (one scan of one eye passed). No training starts.",
    "The two programs of the reading differ: nothing is read until it is mended, before a "
    "test eye is grown. Judged small.",
    "A word that holds 'after 8,000 steps' but not 'with twice the steps' is a word, with a "
    "sentence beside it; it is no 'not decided'.",
    "'Not decided: not trained out' cannot happen: the rule has no such guard.",
]

BUILD_FIRST = [
    "Part 1 of the protocol (questions, score, margin, words, seeds, steps, formulas, what "
    "part 2 may fill), attacked by a reader who did not write it.",
    "A grower of the eyes at one named commit of the capillary code, writing the four files "
    "of each field with their digests; checked by growing twice and holding the digests.",
    "The volume maker's table and places: the digests of the new texts, the new eyes, the "
    "refusal of the test eyes; no number of a family moves; checked by the gate (C1 to C5 on "
    "the threshold eyes; counts of U's voxels and of the faults of depth on the 14 fields).",
    "The harness: the eyes and the split, two arms, 8,000 and 16,000 steps, no line 'trained "
    "out', a job that reads the development eyes, a stop between the stages, the bound of the "
    "disk set anew; checked by its self-test on planted fields and by a reader of the code.",
    "Two programs written apart for the moves of the length stage and for the words, tried "
    "on made-up records and fixed by digest before a test eye is grown.",
    "The helper that simulates the test by draws, frozen with part 1.",
    "How long: judged about a day of work, little of it the machine's.",
]

OWNER_AFTER = (
    "After a pass of both: 'In simulation, a small 3D network taught exact voxel labels of "
    "simulated eyes found vessels lying under other vessels better than the best of seven "
    "rules, by [estimate, range] in Dice, above a margin of 0.05 fixed beforehand: on 24 "
    "simulated eyes that did not exist when the rule was fixed, in 72 scans whose depth "
    "physics were of a form it was never taught, after 8,000 steps, over eight trainings. "
    "Against a network taught the test's own physics it lost [estimate, range], less than "
    "0.05. The rule's numbers were set in the test's physics; the network's thresholds were "
    "not. With twice the steps the differences moved by [range] on other eyes.' After a fail "
    "of Q1: 'In simulation, the network taught on simulated truth was not ahead of the best "
    "rule by 0.05 under other vessels [estimate, range], though a network taught the test's "
    "own physics was. What the truth taught did not carry to depth physics that the network "
    "had not seen. The physics of a clinical device are not measured, so our simulated 3D "
    "truth is not shown to teach more than a rule there; measuring the physics comes first.' "
    "A fail of Q2 alone adds that last sentence to the first paragraph. Still not: that any of "
    "it holds on real scans (both sides are simulated, and the held family is our own); that "
    "the depth physics are right (they are assumed, and held against one volume of a research "
    "system); anything about another network or length, the disc, 6 mm, motion, disease, "
    "arteries and veins, the eye model or projections; that the eyes are the released "
    "package's (a side branch whose capillary beds nobody has judged, through a frozen copy of "
    "the instrument); no picture can be shown (the preset is under a notice); a test on real "
    "volumes waits for data, and it can refute voxels, never confirm them."
)

LEAST_SURE = [
    "Whether the pilot's spreads carry: they come from two prototype eyes, three seeds and "
    "shorter trainings, and in the one package eye counted U rests on half as many voxels. If "
    "eyes differ twice as much as in the pilot, Q2's range is about +-0.03. The length stage "
    "measures this first, but four development eyes know a spread only within a factor of 0.6 "
    "to 2.9.",
    "Whether a measured move can stand for a guard: five seeds and one doubling say nothing "
    "of 32,000 steps, and the move may be known no better than +-0.02, so that 'twice the "
    "steps could change it' stands beside most words of Q1; and seeds 10 to 14 are in the "
    "test though their development scores are seen first.",
    "U alone, at 0.05: the margin is the plan's and comes from 2D; the pilot's size of Q1's "
    "difference was half of it. I did not move it, because a margin chosen from those scores "
    "would be fitted to them. Whether 0.05 in U is the smallest gain that matters is the "
    "owner's to say before any new score exists.",
]

FOR_THE_COORDINATOR = [
    "The margin of U (0.05) is the plan's. The owner should say, before part 1 is fixed and "
    "before any new score exists, whether 0.05 in U is the smallest gain that matters. I did "
    "not move it from the pilot's scores.",
    "Proposed numbers: eyes 8101 to 8108 (train), 8111 and 8112 (threshold), 8121 to 8124 "
    "(development), 8201 to 8224 (test; 8225 to 8248 if part 2 raises the number); training "
    "seeds 10 to 17; the scan seeds follow as 100 e + q. Nobody keeps a register of seeds "
    "that were looked at (the package reader, 5.3): somebody has to confirm that these are "
    "unseen, and a register should start with them.",
    "Where numbers of 3D-1's test eyes were used: only spreads (between seeds, eyes and "
    "scans), sizes without sign, and moves of one arm against itself, all from the pilot "
    "reader's files: in section 2 (whether each question can be decided), 3 (why 24 eyes), 4 "
    "(R's own rise from 2,000 to 4,000 steps; how sharply a move can be known), 5 (the judged "
    "chances of 'not decided') and 8. No difference between two arms of 3D-1 is told as a "
    "finding. The chances in section 5 lean on the pilot's sizes and are judgement.",
    "The eyes come from a side branch (wip/capillary-port at cdc6cc3; the merge commit 8afc4d2 "
    "grew the same bytes for eye 2001) and the volumes from the frozen copy of the instrument: "
    "the maker stops on the package's instrument of today with KeyError 'zone0' (the package "
    "reader, 3.4). If the capillary code changes before the run, the eyes are those of commit "
    "cdc6cc3 and not the package's. The preset angiovue_3mm is under a notice: numbers only.",
    "The form of the range (the part of the seeds and the part of the eyes added in squares) "
    "is my choice. In a check by draws with the pilot's parts (check_by_draws.py; normal form "
    "assumed; rough parts from two eyes and three seeds) it held the true difference in 0.90 "
    "to 0.92 of sets. The run that writes the protocol should check it again with its own "
    "helper, and have a reader look at it, before part 1 is fixed.",
    "Seeds 10 to 14 serve twice: in the length stage and in the test. Part 2 may fill three "
    "entries only, so nothing is fitted to them; fresh seeds in their place would cost 5.9 to "
    "7.7 hours more (ten trainings of 8,000 steps).",
    "The paces of the cost table are those of 3D-1's trainings, which ran at nice 5 with two "
    "threads (DISCLOSURES, item 6); at another setting they differ. "
    "Not known and not in the cost: the time of the gate; the memory of a training that holds "
    "48 volumes (not measured: the package reader, 4.2); whether a file of answers of a "
    "trained network weighs nearer 205 or 449 KB; how much of the machine the other runs "
    "leave.",
    "Disk: the design keeps 0.6 to 1.0 GB (1.15 GB at the peak, with the answers on the "
    "development eyes before they are dropped). df showed 11 GB free at 04:44 UTC on 6 "
    "December 2026. The harness's bounds (950 MB for the experiment, a stop below 8.1 GB "
    "free) have to be set anew.",
    "A cheaper form, 4,000 steps with twins of 8,000, takes 13 to 17.5 hours. An arm N "
    "(tubes) could come later only under a text of its own: its tube fields would have to be "
    "made anew from package eyes and matched in class voxels.",
    "All four readers' files were there and were read whole; nothing was missing. I opened "
    "neither of the two other designers' folders nor their result files; I saw their names "
    "in a listing of the parent folder.",
    "To count pages I rendered design.md to a PDF (A4, 10 point, margins of 18 mm): four "
    "pages. The files of that check were deleted.",
    "If part 2 raises the test eyes from 24 to 48: about 1.5 to 2.2 hours and 0.35 to 0.65 "
    "GB more (24 fields, 72 volumes, their test jobs and answers; my arithmetic from the same "
    "seconds and sizes as the cost table).",
    "Nothing of three_d/exp1/report was read or written. No closed folder was opened. Of "
    "3D-1's own files I read the protocol (sections 1, 2.1 to 2.3, 2.6, 2.7, 3.3 to 3.7, 4, "
    "5 and the head of 6), the harness's README (sections 2, 3 and 6) and items 1 to 13 of "
    "DISCLOSURES.md; the rest I took from the readers.",
    "A gain of this design that the text names in one clause: the test eyes do not exist "
    "until part 2 is fixed, so no trial, check or count can read them. In 3D-1 a trial read "
    "a test eye before the trainings and counts of the truth of all eight eyes shaped "
    "definitions (DISCLOSURES, items 1, 12 and 13).",
]


def main() -> None:
    numbers = json.loads((HERE / "figures.json").read_text())
    cost = numbers["cost"]
    hours = cost["hours_in_all"]
    machine_hours = (
        f"{hours[0]} to {hours[2]} hours of this machine from the first volume to the frozen "
        f"scores ({hours[1]} at the median pace of 3D-1): 26 trainings (16 of 8,000 steps and "
        f"10 twins of 16,000 steps, 288,000 steps: {cost['trainings']['hours']['fastest_run']} "
        f"to {cost['trainings']['hours']['slowest_run']} h), 208 volumes of 38 fields "
        f"({cost['volumes']['hours'][0]} to {cost['volumes']['hours'][1]} h), thresholds, "
        f"development eyes, rules, test eyes and the second scorer "
        f"({cost['hours_all_but_trainings_and_volumes'][0]} to "
        f"{cost['hours_all_but_trainings_and_volumes'][1]} h). Not in it: the gate (not timed "
        "in the files read), the wait for the owner's go between the stages, restarts (at "
        "most 0.77 h each, 1.53 h for a twin). A cheaper form with 4,000 steps and twins of "
        f"8,000: {cost['hours_in_all_of_the_cheaper_variant'][0]} to "
        f"{cost['hours_in_all_of_the_cheaper_variant'][1]} hours."
    )
    result = {
        "what": "one design for a second 3D experiment (3D-2), from the angle 'the question "
        "first'; it fixes no protocol and nothing was trained, scored or evaluated for it",
        "written_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "result_file": str(RESULT),
        "the_text": str(HERE / "design.md"),
        "name": NAME,
        "in_three_sentences": IN_THREE_SENTENCES,
        "questions": QUESTIONS,
        "left_out_and_what_is_lost": LEFT_OUT,
        "the_eyes": EYES,
        "the_training": TRAINING,
        "the_rule": RULE,
        "how_it_could_end_undecided": UNDECIDED,
        "machine_hours": machine_hours,
        "the_cost": cost,
        "ranges_by_the_parts_of_the_pilot": numbers["ranges_by_the_parts_of_the_pilot"],
        "check_of_the_test_by_draws": json.loads((HERE / "check_by_draws.json").read_text()),
        "beside": numbers["beside"],
        "disk": "0.6 to 1.0 GB kept (volumes and truth 0.28 to 0.35 GB; answers on threshold "
        "and test eyes 0.30 to 0.66 GB); answers on development eyes and networks are not kept",
        "a_restart_of_the_machine": "loses the training in flight, which starts again: at "
        "most 0.77 h, or 1.53 h for a twin; train.py keeps no weights inside a run",
        "what_must_be_built_first": BUILD_FIRST,
        "what_the_owner_could_say_after": OWNER_AFTER,
        "least_sure": LEAST_SURE,
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "the_use_of_3D_1_scores": "pilot information from an experiment that decided nothing: "
        "spreads, sizes without sign and moves of one arm against itself, from the pilot "
        "reader's files; used in sections 2, 3, 4, 5 and 8 of the text",
        "refused_by_a_safeguard": "Nothing was refused. No tool and no safeguard stopped a "
        "step of this task.",
        "files": [
            str(HERE / "design.md"),
            str(HERE / "figures.py"),
            str(HERE / "figures.json"),
            str(HERE / "check_by_draws.py"),
            str(HERE / "check_by_draws.json"),
            str(HERE / "build_json.py"),
            str(RESULT),
        ],
        "the_text_in_full": (HERE / "design.md").read_text(),
    }
    RESULT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(RESULT, RESULT.stat().st_size, "bytes")
    print(machine_hours)


if __name__ == "__main__":
    main()
