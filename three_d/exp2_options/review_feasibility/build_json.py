"""Write ../review_feasibility.json: the result of this review in full.

Reads hours.json and queue_times.json of this folder and puts the findings beside them.
It computes nothing new and opens no file of an eye.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPTIONS = HERE.parent
SCRATCH = OPTIONS.parents[1]


def finding(name: str, place: str, says: str, mend: str) -> dict[str, str]:
    return {
        "finding": name,
        "place_in_the_design": place,
        "what_the_files_say": says,
        "mend": mend,
    }


ALL_THREE = [
    finding(
        "The pace of 3D-1's queue was the pace of trainings with priority",
        "S 6 ('three other runs on the machine'); P 6 ('on the shared machine'); Q 6 (names nice 5)",
        "queue.log: 50 trainings start at nice 5, 93 other jobs at nice 15; a 3D step took 0.264 "
        "to 0.344 s (dynamics/how_they_trained.md, 7). COORDINATOR.md, A15 (2): 'THE TRAININGS RUN "
        "AT NICE 5 WITH TWO THREADS, every other job of the experiment at nice 15'; A15 (4): 'the "
        "queue is 7 hours on a quiet machine and 36 hours under the load of this night'. "
        "harness/README.md, 6: the same step at nice 15 took 1.67 s (04:03 UTC, load 5.9), 1.94 s "
        "(04:30, load 6.6) and 0.37 s (06:34, load 5.4). At 1.67 to 1.94 s a step the designs take "
        "57 to 67, 115 to 134 and 137 to 159 hours (hours.json, other_paces).",
        "The protocol makes 'trainings at nice 5 with two threads, one at a time' a rule; other "
        "work stays at nice 15; a budget with the order of cuts is written before the start; each "
        "design gives its hours with and without that priority.",
    ),
    finding(
        "The restarts of 5 December did not stop the queue; a restart that does has not been met",
        "S 6, P 6 ('the queue takes up again, as in 3D-1'), Q 6",
        "queue.log has one 'queue started' line, 143 jobs with exit code 0 and 12 s outside jobs in "
        "13.6 hours: the queue was never taken up again. COORDINATOR.md, record of 15:49 UTC: 'the "
        "worker of the session was restarted at 15:46 UTC and cut four stages in mid-work ... The "
        "training queue runs detached and went on'. uptime at 05:31 UTC on 6 December: 'up 2 days, "
        "4:33'. So a restart of that kind costs a detached queue nothing and costs the building "
        "and checking that runs in the session. How the queue takes a kill in a job is not shown; "
        "nothing starts it again by itself (start_queue.sh is run by hand).",
        "One rehearsal before the real start (a trial queue killed in a training and started "
        "again); a set hour at which somebody looks at progress.py.",
    ),
    finding(
        "Every design's megabytes are low, and the room on the disk is not the experiment's",
        "S 6, P 6, Q 6 ('Disk')",
        "df -m: 10,450 MB free at 04:15 UTC (the designs), 10,208 at 05:21, 10,067 at 05:31; the "
        "queue stops below 8.1 GB (harness/README.md, 2): 1.97 GB of room. 3D-1's folder weighs "
        "822 MB (du), its cache and runs 634 MB, where its protocol planned 0.37 GB (protocol, 8): "
        "1.7 and 2.2 times the plan; its bound was raised from "
        "0.5 to 1.0 GB and 2.8 GB of other scratch was cleared (COORDINATOR.md, A15 (1), A18 (6)). "
        "Sizes of 3D-1's files: answers of a trained 3D network on one volume 170 to 360 KB "
        "(median 278 and 292 KB; 834 files, sizes only); the rules' answers 2.0 MB a test volume "
        "and a tube field 6.5 MB (harness/DEPARTURES.md, lines 140 to 142). By these: S 0.48 to "
        "0.70 GB; P 1.1 to 1.6 GB kept and 1.5 to 2.0 GB at its peak; Q 0.78 to 1.17 GB, 1.2 to 1.9 "
        "with 48 test eyes (hours.json).",
        "df shows 10 GB free before the start, or the coordinator clears first; networks and "
        "answers on development eyes are not kept; the bound of the folder is set from the count.",
    ),
    finding(
        "The building: 12.5 hours to the queue in 3D-1, 8.3 for the reading, at the price of "
        "27 amendments",
        "S 6, P 6, Q 6 ('To build first')",
        "COORDINATOR.md and DISCLOSURES.md: decisions 00:34 UTC, protocol version 2 at 02:23, "
        "addendum 1 at 04:02, harness built 04:42, first gate 05:10 (no), addendum 2 at 08:56, "
        "second gate 10:23, cache 12:10 to 12:25, gate 12:25 to 12:44, queue 13:05; the reading by "
        "two programs 12:45 to 21:05; scores printed 02:48 to 02:51 on 6 December. The plan had "
        "put these pieces at days (plan_of_the_judge.md, steps 3 to 5). The harness names eyes "
        "and tube fields in 261 lines of 22 Python files; each program of the reading has about "
        "1,450 to 1,500 lines and 'would be written again' (package/what_it_can_supply.md, 4.3).",
        "The designers' days are not too short if pieces are built side by side; the new reading "
        "of each design is the longest piece and is fixed by digest before the first training.",
    ),
    finding(
        "Memory binds no design, and no training's memory was ever measured",
        "none of the designs gives a number",
        "A training record has no key for memory (keys of runs/R_s0_8000/record.json). By sizes a "
        "training set of 30 to 48 volumes is 0.2 to 0.4 GB; the maker on a package eye peaked at "
        "1,105 MB (package/contact_b.json); 13 GB were available at 05:16 UTC.",
        "One training at a time stays the rule; the gate's timed training step also records its "
        "peak memory.",
    ),
]

SMALLEST = [
    finding(
        "S-1 Its test eyes hang on a generator that nobody has run for a new seed, and on a "
        "check in a folder that is closed to most",
        "S 3 ('Where from', 'In the way' 1 to 3); S 8, point 3",
        "wt/port_base/tests/reference/remake.py makes 'the generator's own run for the eyes 6001 "
        "to 6008' and no other. Borne out: the eleven modules lie in the data directory by name; "
        "networkx 3.6.1 and numpy 2.4.6 are installed; a copy of S's probe gave the recorded "
        "digest at 05:21 UTC; eye 6001's description has seconds 15.6 and 0.89 and peak_memory_mb "
        "395.2. Not shown: that the generator runs for another seed; that 3D-1's networks "
        "(octa/round3/combined/networks) have the bytes of the reference; which rule for drawn "
        "vessels made them.",
        "First step, an hour, before a protocol is written: eye 6004 made again against "
        "checksums.json; one seed that is never used made once; the eight networks held against "
        "the reference by somebody who may open the folder; the probe again on the day the test "
        "eyes are grown.",
    ),
    finding(
        "S-2 Its hours most likely buy one word, about eyes that the package does not grow",
        "S 5 (table of ways); S 8, points 1 and 3",
        "The design itself: S1 'not decided' 1 in 2; a fail of S1 'only once R has stopped "
        "gaining'; 'both in about 4 of 10'; 'a pass says nothing about the package's own eyes'. "
        "The same maker reads a package eye as it stands and a field is grown in 20 to 30 s "
        "(package/what_it_can_supply.md, runs B and E, 1.2).",
        "Take package eyes for the test and name their commit, or tell the owner that this is the "
        "soonest word and the one that says least about the package.",
    ),
    finding(
        "S-3 The guard is new code in the path of every word; 'half a day' is the low end",
        "S 4; S 6, 'To build first', fourth point",
        "The reading of 3D-1 took 8.3 hours and five rounds; a mend of the second try took 3.5 "
        "hours with three checks, and its tests 'do not notice three planted faults' "
        "(DISCLOSURES.md, items 19, 22 to 24). S's queue is 10.8 to 12.6 hours.",
        "The guard's code and both programs are fixed by digest before the first training; only "
        "the guard's numbers are frozen later.",
    ),
    finding(
        "S-4 It leaves open whether the maker's table names the new protocol",
        "S 5; S 6 ('every volume of 3D-1 stands')",
        "The maker's digest is of code and table together (volumes/volumes.py, maker_digest); the "
        "table names 3D-1's protocol and addenda (families.json); the gate asks that the table "
        "names the addenda in force (gate/report.md, step 1b). Where the eyes lie is not in the "
        "digest.",
        "Say which: the table keeps 3D-1's names and the gate's step is rewritten, or the 222 "
        "volumes are made again (15 minutes).",
    ),
    finding(
        "S-5 The hours are right",
        "S 6",
        "By queue.log 10.5 to 12.3 hours (S: 10.5 to 12.5); with the coordinator's check before "
        "the start and the run of the two programs 10.8 to 12.6.",
        "Name the priority of the trainings beside the hours.",
    ),
    finding(
        "S-6 Disk 0.48 to 0.70 GB where S has 0.34 to 0.47",
        "S 6",
        "Left out: the rules' answers on 48 test volumes (96 MB) and the folders of protocol, "
        "gate and reading (142 MB in 3D-1). It fits.",
        "Count them in.",
    ),
    finding(
        "S-7 Its sentence on a restart is not borne out by the record",
        "S 6",
        "See the second finding for all three.",
        "As there.",
    ),
]

PACKAGE = [
    finding(
        "P-1 It waits for two merges; the second has not begun; nobody has a date",
        "P 6, 'Built first', points 1 and 2",
        "At 05:31 UTC on 6 December, by git: the development branch at d450498; the merge of the "
        "capillary code is commit 8afc4d2 on a side branch and no ancestor of the development "
        "branch; merge_port/merge.json: 'All 4444 tests pass as three processes', 'Nothing was "
        "pushed'. The truth branch at 318c668 left the development branch at 128277c, is 15 "
        "commits on and 11 behind, and holds neither the capillary code nor the merge. The plan, "
        "step 6: '3 to 5 days after the merges'.",
        "Name the merge commit and a commit of the truth branch and wait for no merge (truth.volume "
        "'reads columns and no role': package/what_it_can_supply.md, 2.3), and say so.",
    ),
    finding(
        "P-2 Stage 0 cannot start today, and it measures another arm than the one it decides for",
        "P 6, 'What can start today'",
        "It needs first a copy of the harness with another split, the experiment's truth arrays "
        "by the package's rule (P's own item 3 (a)) and a training scored along its way ('train.py "
        "does not': dynamics/how_they_trained.md, 9). It grows 'development, and R5's five' eyes, "
        "so its run can only be taught on those five (arm R5's set); arm R has thirty eyes with one "
        "scan. 'Rise much' has no number. "
        "If it asks for 8,000 and 16,000 steps the whole takes 41 to 48 hours (hours.json).",
        "Grow the thirty training eyes for Stage 0 (10 to 15 minutes); fix 'much' as a number "
        "first; count half a day of building before it.",
    ),
    finding(
        "P-3 The mended maker is a new maker",
        "P 6, item 3 (b); P 5, way 4",
        "package/contact_d_merged.json: FAILED 'KeyError: 'zone0''; a mended maker 'may also give "
        "other bytes' and has another digest; 3D-1's checks passed for the maker da11a0ae.",
        "P's second choice: the maker on the older copy of the instrument, said so (runs B and E).",
    ),
    finding(
        "P-4 Half of its training goes to two rows that its designer expects to end as ranges",
        "P 2; P 5, way 1; P 6",
        "R5 and N are 20 of 40 trainings: 9.1 to 10.7 of 18.2 to 21.4 hours. P3 'Most likely a "
        "range'; P4 'no pilot exists'. N needs tube fields in the exchange format matched within "
        "5 %; 3D-1's were of the prototype's form and missed 10 % (gate.json, step 7: 0.1064).",
        "P's own cuts, taken before the start: without R5 and N the trainings are 9.1 to 10.7 hours.",
    ),
    finding(
        "P-5 Disk 1.1 to 1.6 GB kept and 1.5 to 2.0 GB at the peak, where P has 0.8 to 0.9",
        "P 6",
        "P counts an answer file at 0.2 MB (plan.py); 3D-1's weigh 0.17 to 0.36. Left out: 32 tube "
        "fields (214 MB), the rules' answers (96 MB), other folders, 46 networks while the cache "
        "is made (354 to 414 MB). Room 1.97 GB at 05:31 UTC.",
        "Delete networks eye by eye; keep no answers on development eyes: about 0.9 to 1.3 GB.",
    ),
    finding(
        "P-6 The hours are right by its items; three items and Stage 0 are missing from the sum",
        "P 6",
        "21.1 to 25.2 hours by queue.log (P: 21 to 26). Missing: the gate (1,158 s in 3D-1), 32 "
        "tube fields at 21 s (harness/README.md, 6), the check before the start; with Stage 0 "
        "(1.45 to 1.79 hours) 23.4 to 27.8.",
        "Count them in.",
    ),
    finding(
        "P-7 'Five more seeds ... the first thing to buy' is a second try outside the rule",
        "P 8, point 1",
        "3D-1 fixed its second try before any training, 'once', with 'No third round' "
        "(texts/what_follows.md, 2.3). It costs 9.1 to 10.7 hours.",
        "In the protocol with its condition, or struck.",
    ),
    finding(
        "P-8 'the queue takes up again, as in 3D-1': it never had to",
        "P 6",
        "See the second finding for all three.",
        "As there.",
    ),
    finding(
        "P-9 Memory with thirty truth fields is not measured",
        "P 4",
        "'what that takes with many eyes was not measured' (package/what_it_can_supply.md, 4.2); "
        "by the sizes it is small.",
        "Measured in the gate's timed step.",
    ),
]

QUESTION = [
    finding(
        "Q-1 More than half of its training goes to twins of a length that nobody has run, and "
        "by its own rule they can take no word away",
        "Q 4; Q 6, the row of the twins",
        "160,000 of 288,000 steps: 12.0 to 13.8 of 21.6 to 24.8 hours. queue.log has no job above "
        "8,000 steps. Q 4: 'no guard can take a word away afterwards'. A kill of the queue loses "
        "up to 83 minutes. Offered in their place: one run of 16,000 steps scored along its way, "
        "'About 1.3 hours' (dynamics/how_they_trained.md, 9); or 4,000 with twins of 8,000, both "
        "timed: 11.0 to 13.0 hours of trainings.",
        "The one long run first; twins only at the length that it calls for.",
    ),
    finding(
        "Q-2 The queue stands still in its middle, and what part 2 may change is not costed",
        "Q 5 ('Part 1', 'Read when'); Q 3",
        "19.1 to 22.0 hours run before the owner's go and 5.3 to 6.3 after. With 48 test eyes: "
        "1.5 to 1.9 hours more and 1.2 to 1.9 GB kept against 1.97 GB of room. The queue of 3D-1 "
        "has a stop by a file and no stage.",
        "The go before the start, on the long run of Q-1; the number of test eyes fixed in part 1; "
        "one queue.",
    ),
    finding(
        "Q-3 Its one score rests on voxels of which the one package eye counted has half; Q "
        "counts them only at the gate",
        "Q 2; Q 5, '(1) The gate'; Q 8, point 1",
        "package/contact_b.json, truth, class_voxels_under_another_vessel_shown: 5,382; the "
        "prototype eyes had 8,900 to 12,823 (package/what_it_can_supply.md, 1.5: a count in the "
        "truth of the eight eyes of 3D-1, its test eyes among them; no score; pilot information "
        "from an experiment that decided nothing). The 5,382 are of one eye. The "
        "gate comes after part 1 is fixed and the building is done.",
        "Count first: fourteen fields in 5 to 7 minutes, their truth in 4; no test eye, no score.",
    ),
    finding(
        "Q-4 'About a day of work' is not shown",
        "Q 6, 'To build first'",
        "Five new things; in 3D-1 the harness and its passes ran from 04:42 to 12:02 and the "
        "reading took 8.3 hours. Harness and gate set the start; the two programs have the first "
        "19 to 22 hours of the queue.",
        "Plan a day to a day and a half before the queue starts (judgement).",
    ),
    finding(
        "Q-5 Its eyes are those of a side branch",
        "Q 3; Q 7, 'Still not'",
        "Commit cdc6cc3; 'the merge commit grew the same bytes for the one eye tried'. The merge "
        "commit is not on the development branch.",
        "Grow from the merge commit; hold the digests of the fourteen eyes of before the test at "
        "both commits (ten minutes).",
    ),
    finding(
        "Q-6 The hours are right; the top is about three hours high",
        "Q 6",
        "24.1 to 28.1 by the job seconds of queue.log (Q: 23.7 / 27.0 / 31.2). Left out: the gate, "
        "'not timed in the files I read' (gate/gate.json, seconds: 1158.3), and the check before "
        "the start: 24.8 to 28.7.",
        "Take the job seconds of the lengths that were run.",
    ),
    finding(
        "Q-7 Disk 0.78 to 1.17 GB kept where Q has 0.6 to 1.0; '11 GB free' was 10.07",
        "Q 6",
        "Left out: the rules' answers on 72 test volumes (144 MB). df -m: 10,067 MB at 05:31 UTC; "
        "room 1.97 GB, not '2 to 3 GB'.",
        "Count them in; read df -m.",
    ),
    finding(
        "Q-8 The held family on a package eye was made and not checked",
        "Q 5, the table ('one scan passed: K, run B')",
        "Run B put C1 to C4 to one scan of 'random' (contact_b.json, checks_random_q0); run E made "
        "one scan of 'held' and checked nothing (contact_d_frozen.json).",
        "With the count of Q-3: the checks of both families on two eyes.",
    ),
]

TEN_LINES = [
    "First, half a day to a day on development eyes only, before any protocol: fourteen package eyes grown "
    "from the merge commit; U's voxels and the maker's checks counted in both families; one "
    "training of R of 16,000 steps scored every 1,000 steps on four of them (1.2 to 1.4 hours at "
    "the pace of 3D-1's queue).",
    "Questions: the two of the question-first design (R less the best rule; H less R); U carries "
    "the word, L is printed.",
    "Arms R and H only, eight training eyes, the frozen maker on the frozen copy of the "
    "instrument, said so in the text.",
    "Eight seeds, each at 4,000 and at 8,000 steps; rows are read at 8,000; 16,000 only if line 1 "
    "calls for it, and then the owner is told the hours first.",
    "Test: 24 package eyes of 3 scans, named in the text and grown after the rule is fixed; four "
    "development eyes for the move.",
    "Rule: the range over trainings and eyes; the move with the doubling measured on the "
    "development eyes and frozen before a test eye is grown; every word says 'after 8,000 steps'.",
    "One queue with no stop in its middle; trainings at nice 5 with two threads, written into the "
    "protocol; a budget with the order of cuts before the start.",
    "Disk about 0.8 to 1.2 GB; networks and answers on development eyes not kept; the queue starts "
    "only with 10 GB free.",
    "Before the start: the code of the reading fixed by digest; a trial queue killed in a job and "
    "started again; a set hour at which somebody looks.",
    "Cost by queue.log: 32 trainings, 14.6 to 17.1 hours, and 3.3 to 4.1 hours of other jobs: 18 "
    "to 21 hours; with six seeds 14 to 16.5. Words three to four days after the owner's choice "
    "(judgement).",
]

FOR_THE_COORDINATOR = [
    "The hours of every design are the hours of trainings at nice 5 ahead of all other work. "
    "Whoever fixes a protocol writes that priority into it and says who may run what beside the "
    "queue; without it the same step took 1.67 and 1.94 s in the harness's own timing "
    "(exp1/harness/README.md, section 6), about six times the pace of the queue.",
    "The disk had 1.97 GB of room at 05:31 UTC on 6 December (10,067 MB free; the queue stops below "
    "8.1 GB) and 1.89 GB at 05:40 UTC: 0.46 GB went to other work in 85 minutes. The package design at its "
    "peak (1.5 to 2.0 GB) and the question-first design with 48 test eyes (1.2 to 1.9 GB) fit only "
    "if something is cleared first, as on 5 December (2.8 GB: COORDINATOR.md, A18, point 6).",
    "The restarts of 5 December were restarts of the session's worker: uptime says 'up 2 days, "
    "4:33' at 05:31 UTC on 6 December, the queue's log has one start, and COORDINATOR.md records "
    "one restart (15:46 UTC), of the session's worker. A detached queue lost "
    "nothing; four stages of building were cut. No queue has yet been killed in a job and taken up "
    "again: one rehearsal before a real start would show it.",
    "If the smallest design is chosen, somebody who may open octa/round3 has to hold the eight "
    "networks that 3D-1 read against the reference in the data directory, and the prototype "
    "generator has to be run once for a seed outside 6001 to 6008. Both are an hour and neither is "
    "done.",
    "State of what the package design waits for, at 05:31 UTC on 6 December: the merge of the "
    "capillary code is commit 8afc4d2 on wip/merge-port, with all 4,444 tests passing as three "
    "processes and nothing pushed (merge_port/merge.json); the development branch is at d450498; "
    "the truth branch (wip/truth-volume, 318c668 of 05:05:40 UTC) left the development branch at "
    "128277c and holds neither the capillary code nor the merge.",
    "The gate of 3D-1 is timed: gate/gate.json, key seconds, 1158.3; the coordinator's check before "
    "the start took 12:49 to 13:05 UTC. Two designs leave the gate out of their sums, and one says "
    "it was not timed.",
    "The seeds that the package design and the question-first design name overlap: 8101 to 8108 "
    "train in both; 8111, 8112 and 8121 to 8124 are threshold and development eyes of one and "
    "training eyes of the other; 8201 to 8204 are development eyes of one and test eyes of the "
    "other. No eye of these seeds was grown by me. Whoever joins parts of the two names the seeds "
    "anew, and somebody should keep a register.",
    "DISCLOSURES.md had 27 items when I read it at 05:17 UTC and 30 at 05:41 UTC, when I read "
    "the three new ones: they are about how the reads of the test eyes and the guard are "
    "told, not about hours, room or building. It is still being added to.",
    "The sizes of 3D-1's answer files were taken with find and du over harness/runs, the folders "
    "of the answers on the test eyes among them: sizes and counts only, no file opened. If even "
    "that is more than was meant, the numbers that rest on it are the megabytes of section 2.3 and "
    "nothing else.",
    "I did not test any chance that a designer gives for a word, nor any statistic of a rule: this "
    "review reads hours, room, restarts, building and waits.",
]


def main() -> None:
    hours = json.loads((HERE / "hours.json").read_text())
    queue = json.loads((HERE / "queue_times.json").read_text())
    written = sys.argv[1]
    count = len(ALL_THREE) + len(SMALLEST) + len(PACKAGE) + len(QUESTION)
    result = {
        "result_file": str(OPTIONS / "review_feasibility.json"),
        "the_text": str(HERE / "findings.md"),
        "written_utc": written,
        "what": "An attack on the three designs for a second 3D experiment under one lens: can "
        "it be run on this machine, and when. Nothing was trained, scored or evaluated; no score "
        "of 3D-1 is used. One count of voxels in the truth of its eight eyes is used (finding "
        "Q-3): pilot information from an experiment that decided nothing.",
        "in_three_sentences": (
            "Worked out again from the seconds of 3D-1's queue, the hours of all three designs "
            "are right by their own items (smallest 10.5 to 12.3 hours where it says 10.5 to "
            "12.5; package 21.1 to 25.2 where it says 21 to 26; question first 24.1 to 28.1 where "
            "it says 23.7 to 31.2), and with what each left out they come to 10.8 to 12.6, 23.4 "
            "to 27.8 and 24.8 to 28.7 hours. What decides when the owner has an answer lies "
            "outside that arithmetic: those seconds are of trainings that ran at nice 5 ahead of "
            "all other work (the same step took 1.67 and 1.94 s at nice 15 under load), every "
            "design's megabytes are low against the sizes of 3D-1's files while the disk had "
            "1.97 GB of room at 05:31 UTC, the new reading of scores took 8.3 hours to build in "
            "3D-1, and the package design waits for two merges of which the second has not begun. "
            "The smallest design gives the soonest answer (1.5 to 3 days after the owner's choice, "
            "my judgement), but about prototype eyes and by its own table most likely one word; "
            "the two questions of the question-first design on package eyes are worth most, and "
            "mended to lengths that 3D-1 timed (4,000 and 8,000 steps, one queue, half a day to a day of "
            "counting and one long run first) they cost 18 to 21 hours."
        ),
        "findings": count,
        "findings_by_part": {
            "all_three": len(ALL_THREE),
            "smallest": len(SMALLEST),
            "package": len(PACKAGE),
            "question": len(QUESTION),
        },
        "the_gravest_of_each_design": [
            "Smallest: its eight test eyes hang on a prototype generator that nobody has run for "
            "a seed outside 6001 to 6008, and on holding 3D-1's networks against the reference in "
            "a folder that is closed to most; it is an hour's check and it is not done. Beside "
            "it: by the design's own table its 10.8 to 12.6 hours most likely buy one word, about "
            "eyes that the package does not grow.",
            "Package: it waits for two merges that are not in its hands, and the second has not "
            "begun. At 05:31 UTC on 6 December the merge of the capillary code stood as commit "
            "8afc4d2 on a side branch, tests passing and nothing pushed, and the truth branch "
            "(318c668) held neither the capillary code nor that merge. Its Stage 0 cannot start "
            "today (three things are built first) and trains on arm R5's five eyes where it is "
            "to decide the length for arm R's thirty.",
            "Question first: 160,000 of its 288,000 steps (12.0 to 13.8 of 21.6 to 24.8 training "
            "hours) go to ten twins of 16,000 steps, a length that no job of 3D-1 ran, and by its "
            "own rule they can take no word away. The queue then stands still for the owner's go "
            "after 19 to 22 hours, and what its part 2 may change (48 test eyes: 1.5 to 1.9 hours "
            "more, 1.2 to 1.9 GB kept against 1.97 GB of room) is not costed.",
        ],
        "which_design_survives_best_and_why": (
            "Under this lens the smallest design survives best: its hours hold to within a quarter of an hour "
            "(10.8 to 12.6 with what it left out), it fits the disk with more than 1 GB to spare, its "
            "longest job is 41 minutes, and it waits for nothing but an hour's check of its "
            "generator. It survives as the soonest answer, not as the one worth most: it stays on "
            "prototype eyes though the same maker reads a package eye today, and its own table "
            "gives both rows a word in about 4 cases of 10. The question-first design is the one "
            "I would mend and run: its two questions on package eyes, with a range over trainings "
            "and eyes, are worth most, it waits for nothing of the package either, and with every "
            "seed at 4,000 and 8,000 steps in one queue, after half a day to a day of counting and one "
            "long run, it costs 18 to 21 hours. The package design asks the most and has no "
            "date."
        ),
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "refused_by_a_safeguard": "Nothing. No tool and no safeguard refused a step.",
        "what_i_could_not_take_into_account": "Nothing of the readers: all four files were there "
        "and were read whole.",
        "soonest": "The smallest design: nothing of the package to wait for, the least building, "
        "a queue of half a day; words 1.5 to 3 days after the owner's choice (judgement).",
        "worth_most": "The two questions of the question-first design on package eyes "
        "(judgement): asked where nobody can draw the truth, with a range that reads eyes and "
        "scans as well as trainings, and with no guard that can leave every row without a word.",
        "what_holds_for_all_three": ALL_THREE,
        "findings_of_each_design_gravest_first": {
            "smallest": SMALLEST,
            "package": PACKAGE,
            "question": QUESTION,
        },
        "what_i_would_keep": {
            "of_the_smallest_design": "Every seed at 4,000 and at 8,000 steps (both timed, "
            "longest job 41 minutes, the move paired on every seed); the table of costs with a "
            "source for every row; no second try and no third length; the list of what is built "
            "first with who checks.",
            "of_the_package_design": "A pilot before the protocol (Stage 0, grown on the main "
            "arm's eyes and with a number for 'much'); the count of what package eyes hold before "
            "anything is fixed; the open words on what is cut first.",
            "of_the_question_first_design": "Two arms and two questions; test eyes grown after "
            "the rule is fixed; the range over trainings and eyes; the maker of 3D-1 on its "
            "frozen copy of the instrument, which reads a package eye today; the priority of the "
            "trainings named.",
        },
        "a_design_of_the_best_parts_in_ten_lines": TEN_LINES,
        "hours_and_megabytes_worked_out_again": hours,
        "the_queue_of_3D_1_by_kind_of_job": queue["by_kind"],
        "the_building_of_3D_1_utc_5_december_2026": {
            "decisions_of_the_coordinator": "00:34",
            "protocol_version_2_fixed": "02:23",
            "volume_maker_built": "03:33",
            "addendum_1_fixed": "04:02",
            "harness_built": "04:42",
            "first_gate_says_no": "05:10",
            "addendum_2_fixed": "08:56",
            "second_gate": "10:23",
            "cache_made": "12:10 to 12:25 (222 volumes, 899.8 s)",
            "gate_on_the_whole_cache": "12:25 to 12:44 (1,158.3 s)",
            "check_before_the_start": "12:49 to 13:05",
            "queue": "13:05:20 on 5 December to 02:41:15 on 6 December (13.6 hours)",
            "reading_by_two_programs": "12:45 to 21:05 (8.3 hours, five rounds)",
            "scores_printed": "02:48:06 to 02:51:05 on 6 December",
            "hours_from_the_decisions_to_the_start_of_the_queue": 12.5,
            "hours_from_version_2_to_the_start_of_the_queue": 10.7,
            "hours_from_the_decisions_to_the_printed_words": 26.3,
        },
        "the_state_of_the_branches_at_0531_utc_6_december": {
            "development_branch": "d450498 (2026-12-06 00:08:57 UTC)",
            "wip/capillary-port": "cdc6cc3 (2026-12-05 17:54:06 UTC)",
            "wip/merge-port": "8afc4d2 (2026-12-06 03:57:53 UTC): the merge commit; no ancestor "
            "of the development branch",
            "wip/truth-volume": "318c668 (2026-12-06 05:05:40 UTC): left the development branch "
            "at 128277c, 15 commits on, 11 behind; neither cdc6cc3 nor 8afc4d2 among its ancestors",
        },
        "free_disk_mb": {
            "04:15 UTC (the designs)": 10450,
            "05:21 UTC": 10208,
            "05:31 UTC": 10067,
            "05:40 UTC": 9986,
        },
        "what_each_sum_of_hours_holds": {
            "making_the_networks_and_volumes": "in all three; the package design leaves out "
            "the drawing of 32 tube fields (0.19 h)",
            "thresholds_development_jobs_test_jobs_rules_second_scorer_freeze": "in all three",
            "the_gate_1158_s_in_3D_1": "in the smallest design; out of the two others",
            "the_check_before_the_start_16_minutes_in_3D_1": "out of all three",
            "twins": "smallest and package: every seed at two lengths, in; question first: "
            "ten twins of 16,000 steps, in, 56 % of its training",
            "a_pilot_before": "package: Stage 0, beside its sum, 1.5 to 2.1 h; the others none",
            "a_second_try": "smallest: none, said so; package: five more seeds named after "
            "the fact, out, 9.1 to 10.7 h; question first: none, fresh seeds named as a "
            "choice, 6.7 h",
            "building_and_checking": "beside every sum: two to three days to the words; one "
            "to two days after the merges; about a day",
            "a_wait_for_the_owner": "question first: in the middle of its queue, out of its sum",
        },
        "not_shown_and_not_known": [
            "That the prototype generator runs for a new seed, and that 3D-1's networks are the "
            "reference's.",
            "How the queue takes a kill in a job: it was never killed.",
            "What a step costs today without priority, and whether 'its group at nice -10' "
            "(COORDINATOR.md, record of 15:49 UTC) played a part in the pace.",
            "The seconds of a training of 16,000 steps: worked out as twice 8,000, never run.",
            "The memory of a training.",
            "When the merge of the capillary code reaches the development branch, and when the "
            "truth branch stands on it.",
            "Whether the two families pass their checks, and how many voxels U has, on more than "
            "one package eye.",
            "How long the owner takes for a go, and what the other work on the machine does to "
            "processors and disk in those days.",
            "Any chance that a designer gives for a word: not tested here.",
        ],
        "what_i_did_that_was_not_plain_reading": [
            "queue_times.py parses queue.log; hours.py works out hours and megabytes; both in the "
            "review's folder.",
            "A copy of the smallest design's probe of the numerical environment was run "
            "(probe_environment_copy.py): it reads one module of the capillary worktree and "
            "computes a digest; it grows no eye.",
            "Sizes by du and find over the folders of 3D-1, the answers on the test eyes among "
            "them: sizes and counts only, no file opened, none of the caches.",
            "The data directory's reference of the prototype listed by name; of the description "
            "of training eye 6001's network two keys read (seconds, peak_memory_mb).",
            "The keys of one training record listed (R_s0_8000/record.json), to look for a key of "
            "memory; it holds no score.",
            "git log, branch, worktree list and merge-base with --no-optional-locks: nothing of "
            "the repository or of a worktree was changed.",
            "merge_port/merge.json read beside the scouts' file: in_three_sentences, tests, "
            "not_done and the head of for_the_coordinator.",
            "uptime, df -m and free -g.",
        ],
        "files": {
            "findings.md": "the review in full",
            "queue_times.py, queue_times.json": "the seconds of every kind of job of 3D-1's queue",
            "hours.py, hours.json": "the hours and megabytes of the three designs, worked out again",
            "probe_environment_copy.py": "a copy of the smallest design's probe",
            "build_json.py": "writes ../review_feasibility.json",
        },
    }
    out = OPTIONS / "review_feasibility.json"
    out.write_text(json.dumps(result, indent=1) + "\n")
    print(out, out.stat().st_size, "bytes;", count, "findings")


if __name__ == "__main__":
    main()
