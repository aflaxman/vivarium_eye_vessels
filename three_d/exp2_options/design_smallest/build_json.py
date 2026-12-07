"""Writes `../design_smallest.json`: the design of this folder as one result file.

Reads `design.md`, `cost.json` and `moves.json` of this folder. Trains, scores and evaluates
nothing.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "design_smallest.json"
SCRATCH = HERE.parents[2]


def main() -> None:
    design = (HERE / "design.md").read_text(encoding="utf-8")
    cost = json.loads((HERE / "cost.json").read_text(encoding="utf-8"))
    written = subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True).stdout.strip()
    result = {
        "what": "One design for a second 3D experiment (3D-2), from the angle 'the smallest change that can decide'. It fixes no protocol; nothing was trained, scored or evaluated for it.",
        "written_utc": written,
        "result_file": str(HERE / "design.md"),
        "design_sha256": hashlib.sha256(design.encode("utf-8")).hexdigest(),
        "name": "3D-2, the smallest change: S1 and S2 again on eight new prototype eyes, with a guard on the difference",
        "in_three_sentences": (
            "3D-2 asks again the two questions of 3D-1 on which a product hangs (S1: does a small 3D network taught on simulated truth find lumen better than the best rule; S2: does training with depth physics drawn at random carry to a physics of another form), of arms R and H trained anew on the five prototype training eyes with five new seeds at 4,000 and at 8,000 steps, read once on eight new prototype eyes (6201 to 6208) that do not exist yet. "
            "The guard 'trained out' is replaced by a check on the difference itself, frozen from two development eyes (the spent eyes 6007 and 6008) before any test eye is read: a word stands only if its test is still met after one more doubling of the steps at the least favourable rate that those eyes allow; everything else of 3D-1 stays as built. "
            "It costs 10.5 to 12.5 hours of this machine after about two days of writing, building and checking; by the pilot S2 can be decided and S1 only as likely as not, and that only with one word added to its rule ('small gain': all four numbers count at +0.02)."
        ),
        "the_angle": "Keep what 3D-1 built; change only the length of training, the guard, the number of seeds and the test eyes; and one word of the rule of S1, which is beyond the brief and is marked so.",
        "questions": [
            {
                "row": "S1",
                "comparison": "R less the best rule without learning, in L and in U, rows 'all' and 'capillary' (four numbers); d_i over five seeds; read at 8,000 steps on the 48 test volumes",
                "pass": "all four count at +0.05 (every d_i above 0, the mean above 0.05 and above twice the spread)",
                "new_word": "'small gain': all four count at +0.02. This is a change of the rule beyond the brief, made with the pilot's sizes in view; it moves no line",
                "fail": "in L all or in U all the difference stays at or below +0.02, and H less the best rule counts at +0.05 in that score",
                "pass_means": "In a depth physics it was never taught, the network finds clearly more lumen than any of seven rules reads off the same volumes, in capillaries and under other vessels too.",
                "fail_means": "It finds no more than a rule, where a network that knows the test's physics finds more.",
                "why": "It is the question of the experiment (protocol, section 1).",
                "what_the_pilot_says": "Pilot information from an experiment that decided nothing: the four numbers had the sizes 0.074, 0.024, 0.025 and 0.025 at 4,000 steps, at spreads of 0.003 to 0.009; three lie between the lines 0.02 and 0.05, where the rule of 3D-1 has no word. With five seeds 'counts at +0.05' sees a true 0.053 to 0.065 nine times in ten at spreads of 0.005 to 0.02; at +0.02 five seeds see a true 0.03 where the spread is at most 0.010. Judgement: with 'small gain' a word is about as likely as not; without it S1 most likely ends 'not decided' again.",
            },
            {
                "row": "S2",
                "comparison": "H less R, in L and in U, row 'all'; d_i over five seeds; read at 8,000 steps on the 48 test volumes",
                "pass": "both stay at or below 0.05, and H less the best rule counts at +0.05 in both",
                "fail": "either counts at +0.05",
                "pass_means": "A network taught on physics drawn at random comes within 0.05 of one taught in the test's own physics: drawing the physics at random carries to another form.",
                "fail_means": "It does not: what our volumes teach is tied to their assumed physics.",
                "why": "What may be written into the package hangs on it: by the table of 3D-1's protocol a pass allows a volume with random physics; after a fail the signal volume waits for measurements on a device.",
                "what_the_pilot_says": "Pilot information from an experiment that decided nothing: sizes of 0.10 and 0.20 against one line at 0.05, spreads of 0.008 to 0.022, where 'counts' sees 0.056 to 0.075 with three seeds. Decidable unless the true difference lies near 0.05.",
            },
        ],
        "left_out": {
            "S5 (volume against picture, on the three 2D labels)": "arm 2D-V, 1.4 hours more; its pass is within reach by the pilot; the threshold of the label 'large' stood at 0.90 or 0.95, the end of its grid, in 21 of 42 runs",
            "S3 (the shortcut)": "arms Z and X, 9.9 hours more; its pass needs X less Z at +0.05, and the pilot's sizes there were 0.001 and 0.003; the stack as built is never written whatever its word",
            "S4 (the eye model)": "arm N, 4.9 hours more; its margin of 0.02 is as small as its spread",
            "S4-K and every word on artery against vein": "out of reach at any number of seeds (the spread of K2 between seeds was 0.05 to 0.18); K2 is printed with its spread and no rule reads it",
            "S2x": "it has no pass and no fail",
            "arms for stage R (R0, N)": "not trained: stage R waits for data",
        },
        "eyes": {
            "train": {"eyes": [6001, 6002, 6003, 6004, 6005], "volumes": "30 an arm (family random for R, held for H)", "state": "in the cache of 3D-1; read in place by digest"},
            "threshold": {"eyes": [6006], "state": "in the cache; thresholds as protocol 4.2; the rules keep the numbers frozen in exp1/harness/runs/rules/rules.json"},
            "development": {"eyes": [6007, 6008], "volumes": "12, held family", "state": "in the cache; spent as a test in 3D-1; read by the guard and by trials only, never as a test"},
            "test": {"eyes": [6201, 6202, 6203, 6204, 6205, 6206, 6207, 6208], "volumes": "48: six scans each, held family, scan seeds 100 e + q (620100 to 620805)", "state": "to be made"},
            "where_the_test_eyes_come_from": "The prototype generator of the eight eyes of 3D-1: its eleven modules at their recorded checksums, run through wt/port_base/tests/reference/remake.py (assemble.make(seed, (0, 0), 3.0, 0.4, prefix) on the eye that the package grows).",
            "measured_for_this_design": {
                "source_files_of_the_generator_in_the_data_directory": "13, by name (~/.cache/vivarium_eye_vessels/capillary_reference: proto/ with 11 modules, kit/interchange.py, drawn_table/dissolve.py); not held against their checksums by me",
                "numpy": "2.4.6",
                "networkx_installed": True,
                "numerical_environment": "the probe of tests/reference/sources.py, environment(), computed by design_smallest/probe_environment.py at 2026-12-06 04:11:51 UTC, equals the recorded digest 0bd97386...: here a run of the prototype is its saved network (the worktree's docs/model.md, section 12.13)",
                "seconds_and_memory_of_one_prototype_network": "eye 6001: 15.6 + 0.89 s, peak 395.2 MB (capillary_reference/networks/eye6001_3mm_fovea.json, keys seconds and peak_memory_mb)",
                "bytes_of_one_prototype_network": "9.0 to 9.5 MB in four files (sizes of the files of eyes 6001 to 6006 in the same folder)",
            },
            "what_stands_in_the_way": [
                "No command makes a network of a new seed: remake.py makes the nine recorded networks only. About ten lines.",
                "Nobody has run the generator for a new seed. The proof that it is the generator of the eight: eye 6004 made again in a scratch folder has the recorded tables (or the same tables row for row, if the library that writes the files has changed).",
                "3D-1 read its networks from octa/round3/combined/networks, a folder closed to this run: whoever may open it holds the digests of those files against the reference's checksums.",
                "The generator is no part of the package: its source lies in the data directory and on a branch of working material (commit 552a88cf0022); without them, or with another numpy, the eyes are other eyes.",
                "Nobody keeps a register of seeds. 6201 to 6208 are in no file of the repository and in none of the texts searched (the three fixed texts, COORDINATOR.md, DISCLOSURES.md, the two READMEs and DEPARTURES of harness and maker, the plan, the truth specification, the capillary worktree's docs/model.md, the scouts' contact.json, two readers' texts); the protocol's writer searches the project's notes first.",
            ],
            "why_unseen": "They do not exist; every score is defined before they are grown (in 3D-1 the truth of the test eyes was known when the scores were defined: addendum 1, A.17); the gate holds their files by digest and counts nothing in them; one job reads them, once; none is drawn again.",
            "why_eight": "A test volume costs seconds. The rule reads the seeds alone, so more eyes change its words little; but L and U moved by 0.05 to 0.07 between the scans of one eye and by 0.017 to 0.039 between the two eyes of 3D-1 (pilot information), so on 48 volumes the mean moves about half as far with the draw of eyes and scans as on 12 (arithmetic), and the report says on how many of eight eyes the sign of a word holds. The pilot reader names 4 to 12 eyes.",
        },
        "training": {
            "network": "the 3D U-Net of 3D-1, 88,869 parameters, unchanged: windows of 16 x 64 x 64, two a step, AdamW, top rate 0.002, 5 % warm-up, cosine fall to 1 %, loss lumen + 0.5 kind + 0.5 tail, the last weights",
            "arms": ["R", "H"],
            "seeds": [10, 11, 12, 13, 14],
            "why_new_seeds": "Seeds 0 to 2 at 4,000 steps would repeat runs of 3D-1 (the same first weights and the same generator of windows), whose scores on eyes 6007 and 6008 are known.",
            "steps": [4000, 8000],
            "trainings": 20,
            "the_guard": {
                "name": "survives one more doubling",
                "replaces": "the line of 0.95 on the training loss of seed 0 against a twin",
                "why_the_old_guard_goes": "The loss of R fell by 5.3 to 5.8 % and that of H by 4.7 to 5.5 % a doubling up to 8,000 steps, with no slowing shown; one ratio moves by 0.011 between seeds; so a twin says 'trained out' with a chance of 0.23 to 0.41 for R and 0.32 to 0.60 for H at every length if the fall does not slow, and nine times in ten only at 32,000 to 64,000 steps if it slows as five arms' mean says (dynamics reader). It also read a training loss and not what a row reads.",
                "definition": "For every comparison the queue computes, on the twelve development volumes only, the move g (the mean over the five seeds of d_i at 8,000 steps less d_i at 4,000) and its range g +/- 2 s, s being the standard error of the five paired moves; against a rule, g is the move of the arm's own score. The numbers are frozen by digest before the first job on a test eye. A word that a comparison earns on the test eyes at 8,000 steps stands only if its test is still met after every d_i is moved by the end of that range that works against the word (down for 'counts', up for 'stays at or below'; by nothing where that end points with the word). Else the row's word is 'not decided: moves with the length', and the report gives both.",
                "when_checked": "after the 20 trainings and their thresholds, in a job of its own, before any test eye is read; the queue refuses the job on the test eyes without the frozen file",
                "can_it_be_met": "By the pilot's moves from 2,000 to 4,000 steps (pilot information; three seeds, the standard error scaled to five): the largest shift against a word is 0.016 and 0.027 for H less R, 0.009 and 0.026 for H less the best rule, and 0.023 to 0.028 for R less the best rule. The sizes of the comparisons of S2 and of H lay 0.05 to 0.18 from their line: there the guard has room. For R less the rule the shift is as large as the room if it works against the word; R's own scores rose with the steps in all four numbers in the pilot, and a rise leaves a 'counts' nearly as it is (shift 0.001 to 0.010) and bars a 'stays at or below' by 0.023 to 0.028. So a pass or small gain of S1 can stand; a fail of S1 only once R has stopped gaining.",
                "by_the_pilots_moves": cost["the_guard_by_the_pilots_moves"],
                "what_it_can_miss": [
                    "a catching-up that is slow now and lasts many doublings: it looks one doubling ahead",
                    "a change that begins after 8,000 steps, such as an arm that starts to fit its five training eyes (23.6 passes over its 30 volumes at 8,000 steps)",
                    "a move that shows on other eyes only: it is measured on two eyes of the same generator, twelve volumes",
                    "noise: 2 s from five paired moves covers about 88 % under a normal spread (arithmetic), and s is known from three seeds of the pilot within a factor of 0.58 to 4.4; a large s takes earned words away, which costs words and not truth",
                    "it reads scores, so the thresholds of each run (set on eye 6006) move with it",
                    "a run of 8,000 steps is no run of 4,000 carried on: the schedule is stretched and the windows are another draw",
                ],
                "printed_beside": "the ratio of the training loss as 3D-1's guard computed it, for all five seeds; no rule reads it",
            },
        },
        "the_rule": {
            "fixed_before_any_training": "One new protocol with its digest, attacked by a reader first: the two rows with their tests and words; the guard and its arithmetic; the eyes with their numbers and scan seeds; five seeds and two lengths; that scores, families, thresholds and the rules' numbers are those of 3D-1, by digest; what is printed beside; what follows from each word, in one place; no second try with more seeds, no third length, no margin moved, no eye drawn again.",
            "read_when": [
                "the gate: digests, the scorers' self-test, every file of a test eye refused to all but one job",
                "20 trainings",
                "thresholds on eye 6006",
                "the development eyes: the two scorers agree to 1e-6; the guard's numbers are frozen",
                "the reading is fixed by digest",
                "the test eyes, once: the ten runs of 8,000 steps and the rules",
                "the freeze",
                "the words",
            ],
            "who_reads": "As in 3D-1: two scorers that share no code, as they stand; two programs written apart that turn scores into words, amended for two rows, five seeds, the word 'small gain' and the guard, tried on made-up records, fixed by digest before the test eyes are read and held against each other blind.",
        },
        "how_it_could_end_undecided": [
            {"way": "S1 in the band between its lines, or one of its four numbers does not count", "how_likely_my_judgement": "about 1 in 2; about 3 in 4 without the word 'small gain'", "learned_all_the_same": "the four differences with their ranges on 48 unseen volumes, and whether H finds more than a rule"},
            {"way": "S2: the true difference lies near 0.05", "how_likely_my_judgement": "1 in 10 to 1 in 5", "learned_all_the_same": "H less R with its range: how much of the ceiling random physics reaches"},
            {"way": "'not decided: moves with the length': the guard takes an earned word away", "how_likely_my_judgement": "S2: under 1 in 10; S1: about 1 in 5; for a fail of S1: likely", "learned_all_the_same": "how fast each difference moves with a doubling, on eyes outside the training: what 3D-1 could not say, and the length a third run would need"},
            {"way": "H is no ceiling in a score", "how_likely_my_judgement": "under 1 in 20", "learned_all_the_same": "that the held family leaves little to learn there"},
            {"way": "a fault: the two scorers disagree, a job fails", "how_likely_my_judgement": "about 1 in 20", "learned_all_the_same": "nothing is lost: the queue stops before the test eyes are read"},
            {"overall_my_judgement": "at least one row ends with a word in about 9 cases of 10; both in about 4 of 10"},
        ],
        "cost": {
            "numbers": cost,
            "machine_hours_first_volume_to_frozen_scores": "10.5 to 12.5 (11.5 at the median pace of 3D-1's queue)",
            "what_is_in_it": {
                "eight test networks, their truth and 48 volumes": "0.13 to 0.16",
                "the gate": "0.3 (1,158 s in 3D-1)",
                "ten 3D trainings of 4,000 steps": "3.1 to 3.8",
                "ten 3D trainings of 8,000 steps": "6.0 to 6.9",
                "thresholds and development eyes, 20 jobs each": "0.31 to 0.43",
                "the rules and ten runs on 48 test volumes": "0.63 to 0.82",
                "second scorer three times, the freeze": "0.05 to 0.08",
            },
            "times_are": "those of 3D-1's queue: one job at a time, two threads, on four processors that three other runs shared",
            "disk": "0.34 to 0.47 GB new; the 331 MB of 3D-1's cache are read in place; 10.45 GB were free at 2026-12-06 04:16 UTC, so about 2.4 GB may be used; the queue stops by itself below 8.1 GB free",
            "a_restart": "loses the run in flight, at most 41 minutes (a training keeps no weights on its way); the queue takes up at that job, as 3D-1's did once",
            "dearer_variants": {
                "lengths 8,000 and 16,000 in place of 4,000 and 8,000": "17.7 to 22.2 hours of training (16,000 steps worked out, not measured), 19 to 24 hours in all, up to 1.5 hours lost at a restart",
                "S5 with arm 2D-V": "1.4 hours more",
                "one more 3D arm": "4.5 to 5.3 hours more",
            },
        },
        "what_must_be_built_first": [
            {"what": "the protocol of 3D-2, with its definitions taken from 3D-1 by digest", "checked_by": "a reader who attacks it, in a run of its own", "time_my_judgement": "half a day to a day"},
            {"what": "a script for prototype networks of new seeds; eye 6004 made again and held against its recorded tables; the digests of 3D-1's networks held against the reference", "checked_by": "a second reader", "time_my_judgement": "one to two hours; minutes of the machine"},
            {"what": "a copy of the harness: the split in places.py (test 6201 to 6208, development 6007 and 6008, arms R and H) and its guard on what a process may open; the queue (seeds 10 to 14, two lengths, the development job, the guard's job, no line of 0.95). The volume maker and the instrument's copy are not touched, so the maker's digest and every volume of 3D-1 stand", "checked_by": "the harness's tests, adapted, and the gate", "time_my_judgement": "half a day"},
            {"what": "the guard's arithmetic and both makings of the reading (two rows, five seeds, 'small gain', the guard), with made-up records whose answer is known; the written format; the digest", "checked_by": "each maker against the other, blind", "time_my_judgement": "half a day"},
            {"from_the_owners_choice_to_the_words": "two to three days, half a day of it the queue (judgement)"},
        ],
        "what_the_owner_could_say_after": {
            "after_a_pass": "In a simulation with assumed depth physics, a small 3D network taught the exact lumen of every voxel on five simulated eyes found the lumen of eight unseen simulated eyes better than the best of seven rules without learning, by more than 0.05 (or 0.02) Dice, in capillaries and under other vessels too, in a depth physics of a form it had not been taught; and it came within 0.05 of a network taught in that very physics. This held in five trainings, and would hold after twice the training at the least favourable rate measured on two other eyes.",
            "after_a_fail": "In the same simulation, drawing the assumed depth physics at random did not make up for not knowing the physics of the test: a network taught in the test's own physics found clearly more lumen, by more than 0.05 Dice. What a network learns from our volumes is tied to their assumed physics, so no such volume goes into the package yet; measuring the forms of depth on a device comes first. (If S1 fails too: and it found no more than a rule, at a length of training at which it had stopped gaining.)",
            "still_not": "Anything about real scans: both sides are simulated, and the test physics is of our own making. That a voxel called lumen under a tail in a real eye is lumen. That the physics is a device's: it is assumed, held against one volume of a research system. Anything about the package's own eyes, about artery against vein, about a volume against a picture, about the eye model. 'Trained out': the claim is one doubling wide. No picture can be shown: the preset is under a notice. Stage R on real volumes waits for data, and 3D-2 trains no arm for it.",
        },
        "least_sure_of": [
            "That S1 ends with a word. Three of its four numbers lay between its lines in the pilot. 'Small gain' is a change of the rule made with the pilot's sizes in view; it moves no line, and eyes and trainings are new, but a reviewer may ask why it was added. If the owner strikes it, 3D-2 rests on S2.",
            "The new guard is as untried as the line of 0.95 was. How differences move from 4,000 to 8,000 steps is not known; its noise is known from three seeds within a factor of 0.58 to 4.4, and at the high end it takes earned words away. It guards one doubling, not the end of training.",
            "That the new eyes are of the kind of the old and can be made as I say. I ran no generator: I read its harness and checked that its files and libraries are there and that the machine computes as the reference did. They stay prototype eyes: a pass says nothing about the package's own eyes.",
        ],
        "where_i_used_the_scores_of_3d_1": [
            "the spread between seeds of every comparison (pilot reader, 2.2), to say what the tests can see",
            "the sizes, without sign, of the comparisons of S1, S2, S3 and S5 at 4,000 steps, for the size of difference that the rule must be able to see: this led to the word 'small gain' in S1 and to leaving S3 out",
            "the paired moves of each comparison from 2,000 to 4,000 steps (design_smallest/moves.json, from the d_i in pilot/spread.json), to show that the new guard can be met",
            "the move with the steps of arm R's own scores (pilot reader, 3.1, an arm against itself)",
            "No difference between two arms and none between an arm and a rule is told as a finding, a trend or a hint.",
        ],
        "not_taken_into_account": "All four readers' files were there and were read whole. I did not read the other two designers' folders. I did not open the folder of 3D-1's networks (closed), so I could not check that those files are the reference's. Not known and not measured: the memory of a training and of a test job on 48 volumes; how a difference moves from 4,000 to 8,000 steps; whether the eight new eyes have counts like the eight old.",
        "what_i_did_beside_reading": [
            "design_smallest/probe_environment.py: loads retina/tissue.py of the capillary worktree by its path and computes the probe of the numerical environment (hashes, an exponential, a cosine and a sine of 144 numbers); it grows no eye and writes nothing",
            "read two keys (seconds, peak_memory_mb) of the description of the reference network of eye 6001 in the data directory, and listed names and sizes of the files of eyes 6001 to 6006 there; no file of eyes 6007 or 6008 was opened or listed by me",
            "took names and sizes (ls, du) of exp1/harness/runs and of one run folder; no file of answers was opened",
            "design_smallest/moves.py and cost.py: arithmetic on the readers' JSON files",
            "a text search for the numbers 6201 to 6208 in the repository and in the open texts",
        ],
        "for_the_coordinator": [
            "The word 'small gain' in S1 goes beyond the four things the brief lets this design change (length, guard, seeds, test eyes). It was added because three of the four numbers of S1 lay between its lines in the pilot. The owner should take or strike it knowingly; struck, the design rests on S2.",
            "The trainings need seed numbers that 3D-1 did not use (10 to 14 here): seeds 0 to 2 at 4,000 steps would be the runs of 3D-1 again (the same first weights and windows), whose scores on eyes 6007 and 6008 are known.",
            "The claim 'the same prototype generator' needs two checks that this run could not make: eye 6004 made again with its recorded tables, and the digests of 3D-1's networks (octa/round3/combined/networks, closed to this run) held against tests/reference/checksums.json of the capillary worktree.",
            "This machine computes as the reference environment of the prototype did (probe equal at 04:11:51 UTC on 6 December; numpy 2.4.6). If numpy or the machine changes before the eyes are made, the new eyes are still unseen, but 'the same generator' can then be shown by rows and not by bytes.",
            "3D-2 as designed trains no arm for stage R (no R0, no N). If real volumes arrive, a stage R needs its own decision; the texts reader's point 5 stands.",
            "The guard's arithmetic can be tried before the protocol is fixed without opening anything: the d_i of 3D-1 at 2,000 and 4,000 steps are in makings/making_1.json (design_smallest/moves.json has the paired moves).",
            "The harness still needs the Python with PyTorch and the 2D model file under octa/eval (its own guard allows those two places); /opt/vev has no PyTorch. With arm 2D-V left out, the 2D model file is not needed.",
            "Nobody keeps a register of seeds. 6201 to 6208 were found in no text searched; the protocol's writer should search the project's notes before fixing them.",
            "design.md has 229 lines (about 3,000 words beside the marks of its tables); by my estimate that is four pages at 10 points. It was not rendered.",
            "Likelihoods and build times in the design are my judgement and are marked so.",
        ],
        "refused_by_a_safeguard": "Nothing was refused. No tool and no safeguard stopped a step of this task.",
        "numbers_with_their_files": {
            "old guard: falls, noise, chances": "exp2_options/dynamics/how_they_trained.md, 'In short' 1, 4, 6 and section 5.4; exp2_options/dynamics.json, keys 1_the_loss_against_the_steps and 2_the_guard_itself",
            "seconds of trainings and jobs": "exp2_options/dynamics.json, key 4_the_cost (seconds_a_step.3D.by_length, jobs_that_are_no_training); they are those of exp1/harness/runs/queue.log",
            "spreads, sizes, what the tests see": "exp2_options/pilot/what_a_successor_must_see.md, sections 1, 2.1, 2.2, 3.1, 4, 5; exp2_options/pilot/spread.json, keys 1_spread_of_each_score, 2_the_deciding_differences, 2_what_the_test_can_see",
            "what five seeds see at the margins": "exp1/protocol/protocol.md, section 5, 'What a \"no\" is worth'",
            "moves from 2,000 to 4,000 steps": "exp2_options/design_smallest/moves.json (from pilot/spread.json, 2_the_deciding_differences.<row>.comparisons.<name>.at_2000 and at_4000, d_as_the_making_has_them)",
            "sums of hours and disk": "exp2_options/design_smallest/cost.json (sum_hours, disk_megabytes, the_guard_by_the_pilots_moves)",
            "truth and scan seconds": "exp1/harness/make_cache.log, first and last lines",
            "the gate's seconds": "exp1/gate/gate.json, key seconds",
            "growth of an eye": "exp2_options/package/what_it_can_supply.md, section 1.2, run A (6.4 s and 1.13 s)",
            "prototype network seconds and memory": "~/.cache/vivarium_eye_vessels/capillary_reference/networks/eye6001_3mm_fovea.json, keys seconds and peak_memory_mb",
            "free disk": "df at 2026-12-06 04:16:28 UTC: 10,454 MB available",
            "sizes of a run": "ls and du of exp1/harness/runs/R_s0_4000 (weights 0.37 MB, answers on the threshold field 2 MB, answers on the test eyes 6 MB)",
        },
        "files": {
            "design.md": "the design in full, eight sections",
            "moves.py, moves.json": "the paired moves of every comparison from 2,000 to 4,000 steps, as pilot information",
            "cost.py, cost.json": "the cost table, the disk and the guard's shifts by the pilot's moves",
            "probe_environment.py": "the probe of the numerical environment",
            "build_json.py": "writes this file",
        },
        "the_design_in_full": design,
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(OUT, OUT.stat().st_size, "bytes; written", written)


if __name__ == "__main__":
    main()
