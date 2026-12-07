"""Writes check.json beside this file: one reading of the text of step 0 with the question
"can a builder who has only this text and the code of 3D-1 carry it out, and does the text
agree with itself?". The time is read from the clock here; the digest is taken of the text
as it lies when this runs and is held against the digest of the text that was read.

    /opt/vev/bin/python -I -B write_check.py
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = HERE.parent / "final" / "text_of_step_0.md"
READ = "ab5621cad6a14e7f58e21568000c1698e18df04a16a990601843b566d59efa38"

GRAVE_STOP = "would stop the step"
GRAVE_NUMBER = "would give a wrong number without a word"
GRAVE_GUESS = "a builder has to guess"

STEPS = [
    # the builder
    "1. Take the fixed text where 9.1 puts it: `text_of_step_0.md` with `text_of_step_0.sha256` in the "
    "step's folder, and hold its SHA-256. (Today that place holds the mended text; the text that was "
    "read for this check lies in `final/`. It has to be put there before the digest file is written.)",
    "2. Write `harness/places_step0.py` from 3D-1's `places.py` (9708a063...): the folders fixed in the "
    "file, no variable of the environment for cache or runs; the lists of 16 training, 2 threshold and 4 "
    "development eyes; one arm R (number 0, family random); the 136 volumes; the five roles; the bounds "
    "600 MB, 8.1 GB and 8.3 GB; `EYES_TEST = ()`, `ARMS_2D = ()`, `is_a_job_of_the_queue()` always false, "
    "`MODELS_2D` a refused path; `torch_processes.log` in the step's folder; a guard that refuses the "
    "closed range, the closed places (finding 7: which paths), every write under 3D-1 and under the "
    "grower, and that does not start without the file for its list. The diff and the reason of every "
    "changed line go into `harness/CHANGES.md`.",
    "3. Write the copy script (finding 10: its role) and run it: `volumes.py`, `families.json`, "
    "`checks.py`, `joined.py`, `field_truth.py` into `frozen/volumes/`; `tubes.py` into `frozen/truth/`; "
    "the 43 files of the instrument into `frozen/src_octa/src/`; `nets.py`, `data.py`, `scores.py`, "
    "`scores_second.py`, `selftest.py` into `frozen/harness/`. It writes `frozen/COPIES.json` and makes "
    "the copies read only.",
    "4. Write `harness/run_step0.py`, the runner: two threads in both thread variables, the file under "
    "`opened/`, the path (`harness/`, `frozen/harness`, and for the instrument's Python `frozen/volumes` "
    "and `frozen/src_octa/src`, or `src` of the grower for growing), nice 5 or 15, `harness/` as the "
    "working folder, a line in `LOG.md` with the time and the command line. I would also let it hold the "
    "disk before every job (finding 5: the text gives that work to no program).",
    "5. Write `grow_step0.py`: the four lines of 3.3 with the grower's `src` on the path; way (a) with "
    "the two files of `tests/reference/` by their full paths, way (b) with `params={'stems': 0}`; the "
    "four files to `networks/eye<seed>_3mm_fovea`; the second growth into a scratch place, its four "
    "digests held against the first, then removed; the entry of 3.5 in `eyes.json` with what "
    "`network.package_version()` gave in both growths.",
    "6. Write `make_cache_step0.py` from `make_cache.py` (0711568b...): the list of 136; the networks of "
    "the step; no pictures, no tube fields; the mark `cache/volumes/held/NO_RULE_BEFORE_THE_PROTOCOL.md` "
    "before the first volume; `digests.json` names this text; a volume by `volumes.open_eye(prefix, e)`, "
    "`volumes.scan(eye, family, q, with_chain=False)` and `volumes.save`; the truth by "
    "`joined.truth_of(eye)` with `lumen` as half floats. I would let it stop where `eye.scene.legacy` is "
    "true (finding 6: the table of 2.3 does not say which script looks).",
    "7. Write `checks_step0.py`: every scan made again in memory with the instrument's pictures, its "
    "bytes held against the cached volume (finding 13: what a difference does); `checks.run` for "
    "threshold and training eyes, with the three calls beside it on the 24 asked scans; `checks.c1`, "
    "`c2`, `c3` alone for development eyes; of C4 pass or fail, the Dice, the lift and their two bounds; "
    "the six scans of eye 385001 as built as the control; one file a scan in `checks/` and "
    "`checks/checks.json`.",
    "8. Write `count_step0.py`: the numbers of 5.1 from `cache/truth/field<e>.npz` and `volumes.shown`; "
    "the two masks a second time by `scores_second.under_another` and `scores_second.shown_by_the_cells`; "
    "the lengths as `contact_a.py` of the package note counts them (pieces by their middle, length in "
    "space); `counts/counts.json`; the twelve networks with every row drawn with the truth in memory, "
    "`counts/counts_every_row.json`, then the twelve are removed.",
    "9. Write `stops_step0.py`: reads `checks/checks.json` and `counts/counts.json`, writes `stops.json` "
    "with the sentences of 7.1 and 7.2, the median of the base of U, the eyes below 500, and X and Y "
    "(finding 17: how the square root is read).",
    "10. Write `train_step0.py` from `train.py` (291da695...): `places_step0` under the name `places` in "
    "memory before `data` and `nets` are loaded; the option that keeps `kept/weights_<step>.pt` after "
    "every N-th step; the digest of the weights; the record with the digest of this text, the niceness, "
    "the thread variables and the peak memory. Nothing else changes: seeds, generator `[0, seed, steps]`, "
    "windows, losses, AdamW, schedule, log every 50 steps, the 64 fixed windows.",
    "11. Write `looks_step0.py` from `evaluate.py` (61af31c4...): for one set of kept weights the loss on "
    "the fixed windows by `train_step0.fixed_windows_loss`; the cuts for L and for U from the mean over "
    "the 12 random scans of the two threshold eyes, nothing of that search written; on the 16 held "
    "volumes of the development eyes the two lumen marks, the scores of `scores.score_volume` and the "
    "score without a threshold (finding 2: it needs the lumen answer, not the marks); everything into "
    "`sealed/`; into `looks.json` the loss, the two cuts, the digest of the weights and the SHA-256 of "
    "every sealed file. Then something that the text does not name calls the byte copy "
    "`scores_second.py` under the instrument's Python in the role `look` (finding 3).",
    "12. Write `moves_step0.py`: takes the digests of the sealed files again, holds the two scorers "
    "against each other to 0.000001, writes `moves/moves.json`, `moves/spreads.json` (finding 1: the "
    "form of the pooled spread) and `moves/sealed_digests.json`, reads m and the row of 8.2. I would "
    "also let it hold the three ties of 6.4 for each run (finding 5).",
    "13. Write `start_run.sh` and the watcher of `run/beside.log`; `gate_step0.py`; `result_step0.py`.",
    "14. Write the tests of 11.1 on made-up input, run them under the instrument's Python and, for "
    "`train_step0.py` and `looks_step0.py`, by a small runner under the Python that holds PyTorch "
    "(finding 10); run `selftest.py` with the copies.",
    "15. Have every changed copy and every new script read by someone who did not write it, with the "
    "three calls held against lines 474 to 499 of `checks.py`; write the reading down (finding 6: no "
    "file is named for it).",
    # the operator
    "16. The seeds of 3.2 stand in the register, with this text's digest under `use` and the grower's "
    "commit under `maker` (entered by the coordinator; no process of the step writes the register).",
    "17. First call of the gate: points 1 to 5 and 9; it writes `gate/design_in_writing.md` with the "
    "default lines and the choices of the judged design.",
    "18. Grow the 22 eyes: 44 processes at nice 15, one eye each, the second growth held against the "
    "first. Then the twelve networks with every row drawn: 24 processes. A seed that the package refuses "
    "is replaced by the lowest number set aside (finding 20: where that number enters the lists).",
    "19. Make the cache: the mark, then 22 truth files and 136 volumes, `index.csv`, `digests.json`.",
    "20. Run the checks on 136 scans and the control of 6, and the counts on 22 eyes and 12 networks.",
    "21. Run `stops_step0.py`. If 7.1 stops the step it goes to the coordinator; if 7.2 ends the plan "
    "the result is written and the step ends.",
    "22. The coordinator's first line in `LOG.md`; the second call of the gate: every point but 11.",
    "23. The rehearsal, seed 91, 200 steps on the 96 volumes: A with weights kept after 100 and 200 "
    "steps at nice 5; B without the option at nice 15; C as A, killed once the weights of step 100 are "
    "written, moved aside, started again. The two looks of A with both scorers into `sealed/`; "
    "`moves_step0.py` says whether the scores are numbers and whether the scorers agree. The gate holds "
    "point 11: three equal digests of the weights, the same lines of the loss, the loss on the fixed "
    "windows of A equal to that of its look at 200 steps.",
    "24. The coordinator's second line; point 14 once more (finding 4: a third call of the gate in "
    "fact).",
    "25. The short run: `start_run.sh` lists the processes of the machine and refuses while a training "
    "that is not the step's runs; then, detached, at nice 5 with two threads, `train_step0.py R 90 "
    "--steps 8000` with weights kept after every 1,000th step, into `run/R_s90_8000/`; the watcher "
    "writes `run/beside.log` every five minutes.",
    "26. The long run the same way with `--steps 16000`, into `run/R_s90_16000/`. A run that is cut is "
    "moved aside whole under a name with the time and started again with the same command.",
    "27. At nice 15, after both runs: the sixteen looks of the long run and the end of the short run, "
    "by both scorers, into `sealed/`; the marks of the two ends are kept, the others removed once both "
    "scorers have written.",
    "28. `moves_step0.py`: the moves against the end of the short run, the fifteen steps, the spreads at "
    "the two ends, the digests of the sealed files, m and its row of 8.2.",
    "29. `result_step0.py`: `result/result.json` and `result/result.md` with the fixed sentences and no "
    "level of R. The entries of the register are completed by the coordinator; the mark stays with the "
    "held volumes.",
]

FINDINGS = [
    {
        "sentence": "6.5: 'the spread between the scans of an eye: the standard deviation of the four "
        "scores of an eye about the mean of that eye, pooled over the four eyes'. The same form stands "
        "for a move ('the standard deviation of the four differences of an eye, pooled over the eyes') "
        "and for the fifteen steps ('with their standard deviation').",
        "what_is_wrong": "'With n - 1' is said of the spread between eyes and of nothing else. For the "
        "spread between scans and for the fifteen steps the text says neither n nor n - 1, and it does "
        "not say how the eyes are pooled when a volume is left out. With four scans the two forms lie "
        "a factor of 0.87 apart. These numbers leave the step: the result gives m with this spread "
        "(8.2), and `moves/spreads.json` goes to the later protocol as 'numbers for planning'. Two "
        "builders write two numbers, and the file does not say which.",
        "how_i_know": "6.5 and 14.1, point 2, read beside each other; the square root of 3 over 4 is "
        "0.866.",
        "how_grave": GRAVE_NUMBER,
        "words_to_put_instead": "the spread between the scans of an eye: the square root of S over D. "
        "S is the sum, over the four eyes, of the squared distances of every score from the mean of "
        "its own eye. D is the sum, over the eyes, of the number of its scans that have a score, less "
        "one. The spread of a move over the scans of an eye is formed the same way from the "
        "differences. The standard deviation of the fifteen steps is taken with n - 1. Each file says "
        "these forms in words.",
    },
    {
        "sentence": "6.2: 'So each scorer is handed the two lumen marks of a volume and nothing else, "
        "and a test holds the list of the names (11.1).' The table of 2.3 says the same of "
        "`looks_step0.py`.",
        "what_is_wrong": "Point 3 of the same section asks for 'the score without a threshold', 6.5 "
        "seals it 'from both scorers', and `moves.json` holds its move. That score cannot be made from "
        "two marks. The first scorer makes it from the lumen answer before any cut, by a function of "
        "its own; the second scorer has no such score. The two sentences cannot both be done as they "
        "stand. The list of names that the test is to hold is not given either: from two marks and no "
        "tail label the first scorer gives 22 names (`L.tolerant` and the recall and the count of "
        "every band among them), the second 18, and point 3 names fewer.",
        "how_i_know": "`scores.py`, lines 436 to 454 (`area_under_precision_recall(answer, truth)`: "
        "'Computed once, by this scorer only') and 466 to 517 (`score_volume`); `evaluate.py`, lines "
        "289 to 292, which hands it the lumen answer; `scores_second.py`, lines 233 to 275.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "Each scorer's score of a volume (`scores.score_volume`, "
        "`scores_second.score`) is handed the two lumen marks and nothing else: no tail label, no "
        "answer on the kind, no projected answer. The score without a threshold is made once, by "
        "`scores.area_under_precision_recall` of the first scorer, from the lumen answer before any "
        "cut; the second scorer has none. Written into `sealed/`, and nothing else of what a scorer "
        "gives: `L.all`, `L.wide`, `L.capillary`, `U.all`, `U.wide`, `U.capillary`, each with its "
        "`.recall`; `U.10_15`, `U.15_25`, `U.25_up`, each with its `.positives`; and from the first "
        "scorer `area_under_precision_recall.once`. In 6.5: 'from both scorers, but for the score "
        "without a threshold, which the first scorer alone has'.",
    },
    {
        "sentence": "11.1: '10. `looks_step0.py`, with the call of the second scorer; both write their "
        "scores and marks into `sealed/` (6.2, 6.5).' With it: 'Every script runs with `-B`, is "
        "started by the runner of point 2 under the guard of `places_step0.py`, and writes a record "
        "with the time and the files that Python opened.'",
        "what_is_wrong": "The second scorer is a byte copy that may not change. It imports nothing of "
        "the harness: it has no guard, no role and no record, and it writes its one file of scores "
        "itself. 3D-1 ran it as a plain script. It cannot write the digest of its file into "
        "`looks.json`, and it cannot remove marks. By 2.4 it runs under the instrument's Python and "
        "`looks_step0.py` under the Python that holds PyTorch, so they are two processes. The program "
        "that gives the second scorer its role, its record and its digest is named nowhere. Whether it "
        "is called with `--cells` is left open too ('where the second scorer makes \"the scan could "
        "show\" itself'). With `--cells` every call builds four scenes: called once for each of the 17 "
        "looks and the two of the rehearsal that is up to about 0.2 hours by the seconds of a first "
        "scan of a field, where the whole line 'the second scorer, the moves, the gate' of 10.1 has "
        "0.05 to 0.13.",
        "how_i_know": "`scores_second.py`, lines 5 to 9 and 423 to 472; `run_queue.py` of 3D-1, lines "
        "340 to 343; 2.4 of the text; the 3.9 to 11.3 s of a first scan of a field from 10.1.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "10. `looks_step0.py`; and `second_step0.py`, a new script under the "
        "instrument's Python. It starts the guard in the role `look` and calls `main()` of the byte "
        "copy `scores_second.py` with `--truth cache/truth`, with `--answers` and the folder of the "
        "look's marks in `sealed/`, with `--out` and a file in `sealed/`, with `--cells networks`, and "
        "without `--volumes`. Then it writes the SHA-256 of that file into `looks.json` and removes "
        "the marks that 6.2 does not keep. It is called once for every look and end, and the line of "
        "10.1 counts its 19 calls.",
    },
    {
        "sentence": "11.2: 'The gate is called twice.'",
        "what_is_wrong": "The text holds its points at three times. Before the first eye: points 1 to "
        "5 and 9. Before the rehearsal: every point but 11, with the coordinator's first line. After "
        "the rehearsal and before the short run: point 11, and point 14 'once more, with the "
        "coordinator's second line'. The order of 11.3 puts 'the rehearsal inside' the second call and "
        "the second line after it. One call cannot hold its points before the rehearsal, wait for "
        "three trainings and their looks, and then hold a line that is written after it. A builder has "
        "to guess whether the gate has two forms or three, and what lets `start_run.sh` start the "
        "short run.",
        "how_i_know": "11.2, first paragraph and point 14; 11.3, steps 8 and 9.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "The gate is called three times. Before the first eye is grown it "
        "holds points 1 to 5 and 9 and writes `gate/design_in_writing.md`. Before the rehearsal it "
        "holds every point but 11, with the coordinator's first line at point 14. After the rehearsal "
        "it holds point 11, and points 12, 13 and 14 again, with the coordinator's second line. "
        "`start_run.sh` starts a training only where `gate/gate.json` holds the call that covers it "
        "with every point held. In 11.3: '8. The coordinator's first line; the second call of the "
        "gate; the rehearsal. 9. The coordinator's second line; the third call of the gate. Then the "
        "short run, then the long run.'",
    },
    {
        "sentence": "6.4, of the two runs: 'If one of the three does not hold, that is a stop of 7.4.' "
        "With it section 7: 'The rules are read from the files of sections 4 and 5, by a script, "
        "before the second call of the gate and before any training of the step. They are written "
        "into `stops.json`'.",
        "what_is_wrong": "Some stops of 7.4 can show only after the last call of the gate: a run that "
        "is not tied to the rehearsal, a loss that the look at the last step does not give again, a "
        "sealed file without its digest, two scorers that disagree, the disk. A program and a file are "
        "named for two of them (`moves_step0.py`: the scorers and the digests of the sealed files). "
        "The three ties of each run are held by no program and written into no file: `stops.json` is "
        "written before any training, the gate is not called after the runs, and 11.1 gives this work "
        "neither to `moves_step0.py` nor to `result_step0.py`. For the first tie no sentence says who "
        "writes the digest of `train_step0.py` as it was when a run started (the record of a training "
        "may hold what the table of 2.3 lists; the script is read before its guard starts, so it is "
        "not in the list of opened files; the calls of the gate end before the runs). 10.4 asks for "
        "the disk 'before every job', and no program is given that either.",
        "how_i_know": "6.4, last paragraph; the head of section 7; 7.4; 11.1, points 2, 11 and 14; "
        "`train.py`, lines 351 to 396 (the record) and 419 (the guard starts in `main`).",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "In 11.1, point 2: 'It writes the SHA-256 of the script that it starts "
        "into the record of the process. Before every job it holds the disk by 10.4 and refuses the "
        "job otherwise.' In 11.1, point 11: 'Before it forms a move it holds for each of the two runs "
        "the three ties of 6.4, from the record and the log of the run and from `looks.json` (the role "
        "`moves` may read these), and writes them into `moves/moves.json`. Where a tie does not hold, "
        "the scorers disagree or a sealed file has another digest, it forms no move and the result "
        "names the stop of 7.4.'",
    },
    {
        "sentence": "11.2: '5. **The changed copies**: the diffs stand in `CHANGES.md`; the reading of "
        "11.1 is written, with what it found.' With it points 6, 10, 11 and 14.",
        "what_is_wrong": "Five checks of the gate cannot be written as a command from the text alone. "
        "(1) Point 5: no file is named for the reading, and 9.1 lists none. (2) Point 14, and the word "
        "after a stop of 7.1: a program is to hold what the coordinator wrote, and no fixed words, "
        "place or form are given by which it can tell a line. (3) Point 11: 'no score was printed' "
        "needs what a process printed, and no file takes that. (4) Point 10: 'nothing under "
        "`S/three_d/exp1` was written' has no way said; a list of opened files does not say whether a "
        "file was opened to write. (5) Point 6: 'each read through the door of the format' is known "
        "only when the maker opens an eye, after `eyes.json` is written, and no script is given the "
        "look at `legacy` that 4.2 asks for (the table of 2.3 does not name it among what "
        "`make_cache_step0.py` may change), nor a file to write it into.",
        "how_i_know": "11.2, points 5, 6, 10, 11 and 14, against 9.1 and the table of 2.3; `places.py` "
        "of 3D-1, lines 657 to 679 (the list of opened files holds a path and a count, no mode).",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "(1) 'the reading is written into `harness/READING.md`: which file, "
        "when, what was found', and a row for it in 9.1. (2) 'The coordinator's lines stand in "
        "`LOG.md`, each written by a command that reads the clock, in these words: \"No other training "
        "runs on this machine: before the rehearsal. <time>\" and \"... : before the two runs. "
        "<time>\". A word after a stop stands there as \"Word of the coordinator after the stop of "
        "7.1 [or 7.4]: the plan ends [or: the step goes on: <how>]. <time>\".' (3) 'The runner writes "
        "what every process prints into `opened/<name>.out`; the gate searches the output of the looks "
        "and of the moves for the names of the scores.' (4) 'nothing under `S/three_d/exp1` was "
        "written: the guard refuses every open for writing there, a test holds that, and every "
        "original of section 2 still has its digest.' (5) In the table of 2.3, for "
        "`make_cache_step0.py`: 'it reads `scene.legacy` of every field, stops where it is true and "
        "writes it into `cache/digests.json`', and point 6 reads it there.",
    },
    {
        "sentence": "11.1, point 3: 'every closed place: every path under `S/octa` but the Python of "
        "2.4 with its libraries, the real data, the sealed folders of 3D-1, and the three files of 7.1 "
        "that hold a number of C4 (ruling 3)'.",
        "what_is_wrong": "'The real data' and 'the sealed folders of 3D-1' are named by no path. "
        "3D-1's own guard gives part of them (`three_d/depth_forms`, the cache of real data, "
        "`runs_trial`, `rules_trial.log`, `kept_for_the_record`). It does not give 3D-1's own cache, "
        "`cache_few`, the folders `answers_own` and `test_answers_own`, or `three_d/exp1_kept`: for "
        "3D-1 these were its working folders. 3D-1 kept the files of its test eyes shut by the numbers "
        "of those eyes, and that goes out with `EYES_TEST = ()`. A builder who carries 3D-1's list "
        "over leaves 3D-1's cache, with the volumes of its test eyes, open to every role.",
        "how_i_know": "`places.py` of 3D-1, lines 612 to 654; 2.3 of the text speaks of 'the closed "
        "cache of 3D-1' and gives no path.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "every closed place, by these paths: every path under `S/octa` but "
        "`S/octa/eval/venv`; `S/three_d/depth_forms`; `S/three_d/exp1_kept`; the cache of real data in "
        "the home folder and what `VEV_DATA_DIR` names; the three files of 7.1; and under "
        "`S/three_d/exp1` every path but the files that 2.2, 2.3 and 2.5 name, which are opened to "
        "read and for nothing else.",
    },
    {
        "sentence": "9.2: 'If the plan ends, by 7.2 or by a word after a stop of 7.1, the result holds "
        "the counts, the checks and `stops.json`, and says that no training was run.'",
        "what_is_wrong": "A stop of 7.4 has no sentence and no result. It stands 'until the "
        "coordinator has decided in writing', and that word says 'whether and how the step goes on'. "
        "If it does not go on, or the stop comes after the runs (a tie of 6.4, a sealed file), nothing "
        "says what `result_step0.py` writes. Every other outcome has its words: 7.1, 7.2, the three "
        "rows of 8.2 and 'not read'.",
        "how_i_know": "9.2 against 7.4 and the paragraph 'An addendum' at the head.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "Add to 9.2: 'If a stop of 7.4 stands when the result is written, the "
        "result holds what was made until then and says in these words: \"The step stopped by 7.4: "
        "<the line of 7.4, with its numbers>. Word of the coordinator: <the word, with its time>.\" It "
        "names every part of 11.3 that was not run.'",
    },
    {
        "sentence": "6.1: 'A run that is cut, by a restart of the machine or otherwise, is moved aside "
        "whole under a name with the time, and the run is started again from its first step with the "
        "same command.'",
        "what_is_wrong": "The like is not said of a look. A look that is cut leaves marks, and perhaps "
        "a file of scores, in `sealed/`, with an entry in `looks.json` or without. The sealed files "
        "'are opened by nobody', and a sealed file without its digest is a stop of 7.4. So the "
        "operator has to guess whether a cut look may be made again, who replaces its files, and "
        "whether that is a stop.",
        "how_i_know": "6.1, 6.2, 6.5 and 7.4 read beside each other. The second scorer writes its file "
        "in one piece at its end (`scores_second.py`, line 471); a look writes volume by volume.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "Add to 6.2: 'A look that is cut is made again whole by the same "
        "command. What it had put into `sealed/` is written over by the look itself, unread. `LOG.md` "
        "says so, and it is no stop. The same holds for a call of the second scorer.'",
    },
    {
        "sentence": "2.3, the roles: '| `make` | growing; the cache; the checks; the counts; "
        "`stops_step0.py` | the grower, to read; `frozen/`; the networks; `cache/` |'",
        "what_is_wrong": "Three things fit no role. The copy script of 2.6 reads the originals under "
        "`S/three_d/exp1` and writes `frozen/`: `make` may not read the originals, and `gate` writes "
        "into `gate/` and `result/` alone. `stops_step0.py` reads `checks/checks.json` and "
        "`counts/counts.json`, which another process wrote, and a role opens 'what it writes itself'. "
        "The runner, which writes `LOG.md`, has no role. And 2.4 names a Python for nine kinds of work "
        "and none for the runner, the copy script, the gate, `stops_step0.py`, `moves_step0.py`, "
        "`result_step0.py` and the tests. By 3D-1's own notes the Python that holds PyTorch has no "
        "pytest, so the tests of `train_step0.py` and `looks_step0.py` need a runner of their own, as "
        "3D-1 had one; 11.1 lists none.",
        "how_i_know": "2.3, 2.4, 2.6 and 11.1; `harness/conftest.py`, lines 1 to 8, and "
        "`harness/run_torch_tests.py` of 3D-1. The Python itself lies in a closed folder and was not "
        "looked at.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "A sixth role, `copy`: the copy script; it reads the files of 2.2 and "
        "2.3 where they lie and writes `frozen/`. A process of the role `make` may also read "
        "`eyes.json`, `checks/` and `counts/`. The runner has no guard; it opens `LOG.md` and "
        "`opened/` alone. The instrument's Python also runs the runner, the copy script, the gate, "
        "`stops_step0.py`, `moves_step0.py`, `result_step0.py` and the tests that need no PyTorch; the "
        "tests of `train_step0.py` and `looks_step0.py` are run by `run_torch_tests_step0.py` under "
        "the Python that holds PyTorch.",
    },
    {
        "sentence": "0.3, rule 7: 'The machine has 4 processors and about 15 GB of memory, shared with "
        "other runs.' 9.2 asks the result for 'the peak memory'.",
        "what_is_wrong": "The text gives no memory for a training that holds 96 volumes, and it does "
        "not say that it was never measured. By the loader a training of the step holds 142 MB of "
        "volumes, 142 MB of tail labels, 71 MB of what is taught and, kept by the loader's cache of 16 "
        "truth files, the truth of all 16 fields, about 314 MB: about 0.67 GB of arrays, about 1 GB "
        "with the library. A training of 3D-1 held about 0.21 GB of arrays (30 volumes, 5 fields). A "
        "look holds the same set and scores whole volumes on top of it. The rehearsal measures it in "
        "passing (its runs hold the 96 volumes, and the record holds the peak), but no point of the "
        "gate reads the number before the long run. On 16 GB it fits; the text should say so and let "
        "the gate hold it.",
        "how_i_know": "`train.py`, lines 111 to 149 (`load_set`); `data.py`, lines 54 to 60 (a cache "
        "of 16); arithmetic on 1,478,656 voxels; the machine's memory as `free` gives it. Not "
        "measured.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "Add to 11.2, point 11: 'The gate writes the peak memory of run A and "
        "of its looks. A training of the step holds the 96 volumes and the truth of 16 fields: about "
        "1 GB by arithmetic on the loader; nobody measured it before this step. The two runs start "
        "only where that much memory is free when point 14 is held.'",
    },
    {
        "sentence": "11.1, the tests: 'no name of a score that a scorer gives stands in a file outside "
        "it'.",
        "what_is_wrong": "`moves/moves.json` and `moves/spreads.json` lie outside `sealed/` and hold "
        "moves and spreads 'for U and for L in the rows \"all\", \"wide\" and \"capillary\"'. Whoever "
        "names a move after its score (`U.all`) fails this test as it is worded; whoever reads the "
        "test as 'no value of a score' passes it. What the test asks has to be guessed.",
        "how_i_know": "11.1, point 15, against 6.5; the names are those of `scores.flat` and "
        "`scores.u_bands`.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "outside `sealed/` a name of a score stands only inside the name of a "
        "move, of a spread or of a count (`move.U.all`, `spread_between_eyes.U.all`), never as a key "
        "whose value is the score or a mean of it",
    },
    {
        "sentence": "4.3: 'The bytes of its volume must be those of the cached volume of that scan.'",
        "what_is_wrong": "The sentence says 'must' and names no consequence, and 7.4 does not list "
        "it. A builder has to guess whether a difference stops the step. Every other 'must' of the "
        "text has its line in 7.1 or 7.4.",
        "how_i_know": "4.3 against the list of 7.4.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "Add to 7.4: '- a checked scan whose volume has other bytes than its "
        "cached volume (4.3);'",
    },
    {
        "sentence": "9.1: 'All files lie in the step's folder.', and its row of what was 'written "
        "before the step was built'.",
        "what_is_wrong": "Files that the text names, or that stand in the folder, are not in the "
        "list. `checks/drawn_numbers_of_a_replacing_eye.json` (4.3) is not. The reading of 11.1 has no "
        "file. The scratch place of the second growths and of the twelve networks has no name (3.3, "
        "3.4). And the row of what was written before the step was built does not name three things "
        "that stand in the folder today: `COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, "
        "`final_check_rulings/` and `final_check_builder/`. The gate lists the earlier files 'as such' "
        "by that row (11.2, point 12); a file that the row does not name is searched like a file of "
        "the step.",
        "how_i_know": "9.1 against 3.3, 3.4, 4.3 and 11.2; the names in the step's folder at 11:52 UTC "
        "on 6 December 2026 (names only; none of the three was opened).",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "In the second row add: '`COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, "
        "`final_check_rulings/`, `final_check_builder/`, and every other file of the step's folder "
        "that is older than `text_of_step_0.sha256`'. New rows: '`checks/"
        "drawn_numbers_of_a_replacing_eye.json` | 4.3, only where a threshold eye was replaced'; "
        "'`harness/READING.md` | the reading of 11.1'; '`scratch/` | the second growths and the twelve "
        "networks with every row drawn, while they stand'.",
    },
    {
        "sentence": "Section 13, point 14: 'The guard refuses them to every process of the step but "
        "three, and their digests are held; a person can still open a file.'",
        "what_is_wrong": "A program that is not the step's can open them too, and the text names "
        "people only. The register's own search walks the whole scratch space and reads every text "
        "file of up to 5 MB. It leaves folders out by name, and `sealed` is not among the names. The "
        "sealed scores are such files.",
        "how_i_know": "`S/three_d/seeds/register_work/search_range.sh`, lines 5 to 18: what it "
        "reads and which folders it leaves out (read, not run).",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "a person can still open a file, and so can a program that is not the "
        "step's: a search over the scratch space, a backup. The coordinator names "
        "`S/three_d/exp2/step0/sealed` as closed in every later brief, beside the three files of 7.1, "
        "and a command that walks folders leaves it out by name.",
    },
    {
        "sentence": "6.5: 'A move is the mean over the 16 volumes of the difference volume by "
        "volume.'",
        "what_is_wrong": "Two scorers write the same scores into `sealed/`, and they may lie up to "
        "0.000001 apart. The text does not say from whose scores the moves, the spreads and m are "
        "formed.",
        "how_i_know": "6.2 ('Twice') and 6.5.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "Add: 'The moves, the spreads and m are formed from the scores of the "
        "first scorer. The second scorer's are held against them and enter no number.'",
    },
    {
        "sentence": "7.2: 'X is 0.018 times the square root of 8,900 over B, and Y is 0.028 times the "
        "square root of 12,823 over B.'",
        "what_is_wrong": "The words can be read as the root of 8,900, divided by B. The arithmetic of "
        "the same section at 5,382 (0.023 and 0.043) shows that the root of the quotient is meant. No "
        "test of 11.1 holds X and Y to a number.",
        "how_i_know": "0.018 x sqrt(8,900 / 5,382) = 0.0231 and 0.028 x sqrt(12,823 / 5,382) = 0.0432, "
        "worked out again.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "X is 0.018 x sqrt(8,900 / B) and Y is 0.028 x sqrt(12,823 / B); at "
        "B = 5,382 they are 0.023 and 0.043, and a test holds that.",
    },
    {
        "sentence": "6.3: 'after every 1,000th step it writes the weights as they then stand into "
        "`kept/weights_<step>.pt` of the run, and into the log the digest of the weights (6.4) with "
        "the SHA-256 of the file.' 10.3: 'and writes the list into the run's record'.",
        "what_is_wrong": "Three small things have to be guessed. The table of 2.3 puts the digests of "
        "the kept files into the record, 6.3 into the log; if they are added to the lines of the loss, "
        "the logs of A and B are no longer 'the same but for the seconds' (6.4). Run C is 'killed "
        "after the weights of step 100 are written': a file that stands may be half written. And the "
        "list of the machine's processes goes 'into the run's record', which the training writes at "
        "its end and which may hold only what 2.3 lists.",
        "how_i_know": "`train.py`, lines 338 to 349 (the lines of the log) and 400 to 403 (the record "
        "is written once, at the end); 2.3, 6.3, 6.4 and 10.3 of the text.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "after every N-th step it writes the weights under another name, "
        "renames the file to `kept/weights_<step>.pt`, and then writes one line of its own into "
        "`log.jsonl`: the step, the digest of the weights, the SHA-256 of the file. The record holds "
        "the same at the end. Run C is killed when that line of step 100 stands. The logs of A and B "
        "are held against each other in the lines that hold a loss. In 10.3: 'writes the list into "
        "`started.json` in the folder of the run'.",
    },
    {
        "sentence": "5.2: 'If the maker refuses such a network, its count is not made, the result says "
        "so with the maker's words, and the step goes on *(proposal)*.'",
        "what_is_wrong": "The package can refuse too: it builds each of the twelve networks anew, with "
        "other parameters, and may say that the field cannot be built. Then there is no network for "
        "the maker to refuse. The rule of 3.3 replaces a seed of the 22 eyes only.",
        "how_i_know": "3.3 (one process grows the eye again and builds the network in one way) against "
        "5.2; `capillaries.network` of the grower raises `ValueError` for a field that cannot be "
        "built.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "If the package or the maker refuses such a network, its count is not "
        "made, the result says so with the words of whichever refused, and the step goes on.",
    },
    {
        "sentence": "3.3: 'the refusal is written with the package's own words, and the lowest number "
        "that is set aside for that part is taken in its place *(proposal)*.'",
        "what_is_wrong": "`places_step0.py` holds 'the three lists of eyes and nothing else as a "
        "field', every function that makes a path refuses another field, and the gate holds every "
        "seed against 'the lists'. A replacing number stands in no list. To take it the file has to "
        "change after its tests, its reading and the first call of the gate. The text does not say "
        "how.",
        "how_i_know": "11.1, point 3, and 11.2, points 5 and 7, against 3.3.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "Add to 11.1, point 3: 'The eight numbers that are set aside stand in "
        "the file as a fourth list. One of them is a field only where `eyes.json` holds the package's "
        "refusal of the seed that it replaces.'",
    },
    {
        "sentence": "The head: 'such a sentence is marked *(proposal)*, and section 14 lists every "
        "one.'",
        "what_is_wrong": "Section 14 lists every marked sentence: the fifteen marks of the text are "
        "all in 14.1 or 14.2. But five proposals of 14.2 carry no mark where they stand: what is done "
        "if a threshold eye is replaced (4.3), the second making of two masks (5.1), the loss of "
        "rehearsal run A held against its look (6.4), the fixed sentences of 7.1 and 7.2 with the "
        "sentence for a base between the stop and the prototypes, and the list of 7.4.",
        "how_i_know": "A search of the text for the mark, held against the sixteen points of 14.2.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "such a sentence is marked *(proposal)*, or stands in a passage that "
        "section 14 names as a proposal; section 14 lists every one.",
    },
    {
        "sentence": "4.4: 'The code returns the number under two names: `l_of_the_best_threshold`, and "
        "`l_of_the_best_threshold_with_the_rule` inside `forms`.'",
        "what_is_wrong": "They are two numbers. The second is the L of the best threshold with the "
        "rule added, one for each form of the rule: the first plus that form's lift. Nothing follows "
        "for the builder, who drops both names and with them the whole of `forms`. But the fixed text "
        "would say of the code what the code does not do.",
        "how_i_know": "`checks.py`, lines 364 to 396.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "The code returns it as `l_of_the_best_threshold`. Inside `forms` it "
        "also returns, for each form of the rule, `l_of_the_best_threshold_with_the_rule`: the L of "
        "the best threshold with the rule added. Both are the L of a threshold on the scan.",
    },
    {
        "sentence": "5.1, the table: 'length in the field: capillaries; arteries and veins, mm | "
        "pieces whose middle lies in the field, as the package note counted eye 2001', and the row "
        "below it: 'share of that length whose lumen ends below 200 um; the deepest end of a lumen, "
        "um | the same pieces'.",
        "what_is_wrong": "The way of counting stands neither in the text nor in the note, which only "
        "says 'pieces by their middle, another way of counting'. It stands in a script beside the "
        "note. Whether a length is taken in space or in the plane, and where a lumen 'ends', has to be "
        "guessed without it; a length in the plane is shorter wherever a vessel dives. The text names "
        "the count of eye 2001 as the way, so the numbers are meant to be held beside the note's "
        "(671.9 mm and 93.7 mm).",
        "how_i_know": "`S/three_d/exp2_options/package/contact_a.py`, lines 58 to 97: the length is "
        "the distance of the two nodes in x, y and depth; the middle is taken in x and y and lies "
        "within 1.5 mm of the centre; a lumen ends at the depth of its deeper node plus its radius. "
        "The note, 1.5, last row of its table.",
        "how_grave": GRAVE_GUESS,
        "words_to_put_instead": "the pieces whose middle, in x and y, lies within 1.5 mm of the centre "
        "of the field; the length of a piece is the distance of its two nodes in space, depth "
        "included; a lumen ends at the depth of its deeper node plus its radius (the way of "
        "`S/three_d/exp2_options/package/contact_a.py`, lines 58 to 97)",
    },
]

FOUND_RIGHT = [
    "Every digest of 2.2, 2.3 and 2.5 is the digest of the file where it lies today: the 15 files of "
    "3D-1's maker, truth and harness, its protocol and two addenda, the judged design, the page for the "
    "owner and its twin, the two files of parameters, the search script. The digest over the 52 files "
    "of the grower's source and the one over the 43 files of the instrument come out as written, by the "
    "command of 2.1. The maker's digest da11a0ae...3a2c follows from the two file digests as 2.2 says.",
    "The grower stands at commit 8afc4d21 with the tree 4c88768b, committed at the time that 2.1 gives; "
    "`git --no-optional-locks status --porcelain` prints nothing; no compiled file lies under it.",
    "Every name that the text takes from 3D-1 exists as it is used: `volumes.open_eye(prefix, field)`, "
    "`volumes.scan`, `volumes.save`, `volumes.shown`, `volumes.cells`, `volumes.scan_numbers`, "
    "`volumes.maker_digest`, `joined.truth_of`, `checks.run`, `checks.c1`, `c2`, `c3`, `c4`, "
    "`scores.widest_above`, `scores.LEAST_OF_A_PART`, `scores_second.under_another(klass, calibre)`, "
    "`scores_second.shown_by_the_cells(prefix)`, `train.fixed_windows_loss`, "
    "`scene.counts['segments_in_field']`, the `legacy` of a scene, `least_voxels` in the maker's table. "
    "Lines 474 to 499 of `checks.py` are `run`, and the three calls can be formed from it: the factor f "
    "and whether C2 (c) is asked follow from `physics`; C1 to C3 take no class of a voxel.",
    "The maker's table has the family numbers 0, 2 and 3 for as built, random and held, the streams 0 "
    "to 4, the seed 100 e + q and the bounds of the table in 4.3.",
    "`train.py` gives the run names `R_s90_8000` and `R_s90_16000` and the generators `[0, 90, 8000]`, "
    "`[0, 90, 16000]` and `[0, 91, 200]` by itself, sets the seed before the network is built, and "
    "times a step before it logs or saves. The network has 88,869 parameters. So the option that keeps "
    "weights changes no number of a training, and the looks can be made as the text says, by another "
    "process from kept weights.",
    "The truth is found beside the maker by the files' own paths (`field_truth.py` puts `../truth` on "
    "the path; `joined.py` draws the truth where `truth/arrays` does not exist, and it does not).",
    "Of the byte copies only `nets.py` and `data.py` load `places`. They read of it what the text keeps "
    "(and `data.py` a fifth name, `picture_path`, in a function that the step never calls).",
    "The frozen instrument checks a role for its range only, against the list of roles in the "
    "description, and carries it with a piece; nothing in its acquisition, composition or raster reads "
    "a role. The package at the commit has 12 roles, the frozen copy 13. By reading, the adapter for old "
    "networks takes a network of the package (it sets the outline to none and leaves a layer grid with "
    "all its surfaces as it is), so the second making of 'the scan could show' should run. It was not "
    "run.",
    "The grower has the four lines of 3.3 in its document (lines 1455 to 1458) and the functions with "
    "the arguments that the text uses. Its two reference files hold 164 and 77 parameters, differ from "
    "the defaults in `stems` (0 for 1) and `halo` (1.0 for 1.5) alone, and its doors take them as JSON "
    "gives them, as they take `{'stems': 0}`. A description holds `drawn`, `stems` and `halo`, the "
    "field, that the flow is not solved and the installed version (0.1.dev26+g76810c3c6 today), and no "
    "time of the clock.",
    "The register has the keys `runs`, `use`, `maker` and `kind` that the gate is to read. The pattern "
    "of the register's search is as 11.2, point 12, says it.",
    "Counts that stand more than once agree: 22 eyes, 136 volumes (96, 12, 12, 16), 124 scan seeds, 142 "
    "records of checks (24 asked, 96 and 16 printed, 6 of the control), 17 sets of weights scored, 34 "
    "kept (17, 9, 8), 68 growths, 16 looks and 15 steps between them, the bounds 600 MB, 8.1 and 8.3 "
    "GB, 2,225 and 500, 0.03, the set-aside numbers, the niceness of every run.",
    "The arithmetic holds, worked again: warm-up 400 and 800 steps; the rate 1.00, 0.55 and 0.01 at the "
    "looks named; 14.8, 7.4 and 23.6 passes; 0.016 and 0.032; 3, 13 and less than 1 in 10,000; 0.015 to "
    "0.018 and 7 to 11 in 100; a rise seen nine times in ten from 0.051; 27 in 100; a quarter of 8,900 "
    "and of 12,823; 0.023 to 0.036 and 0.028 to 0.043.",
    "The hours add up to 3.26 to 4.47, and each line follows from the seconds that it cites "
    "(`cost.json`, `timing.json`, the package note, 1.2 and 3.3). The line of the looks has 0.45 to "
    "0.61 where 17 x (two searches of 25 to 30 s and 16 volumes of 2.5 to 3.9 s) give 0.43 to 0.58; the "
    "rest may be the loss on the fixed windows, which the line does not name. The slow case of 10.2 "
    "(11.1 to 12.9 hours; 13.5 to 16.7) follows too.",
    "The disk adds up to 382 to 480 MB kept, with 92 to 108 MB more while the twelve networks stand: "
    "below 600 MB also at the high ends. The copies weigh 2.25 MB. 12.05 GB were free at 11:41 UTC on 6 "
    "December 2026. The machine has 4 processors and 16 GB.",
    "The numbers that the text cites from the package note (5,382; 8,900 to 12,823; 7.7 and 9.0 MB; 20 "
    "to 30 s; 0.848; the door of the format; `KeyError: 'zone0'`), from the pilot note (0.0114, 0.028, "
    "0.063, 0.0187, 0.0051, 0.58 to 4.4), from the judged design (16, 2, 4 and 24 eyes; eight seeds; "
    "0.018 to 0.028; 0.03; 1.7 to 2.2 hours) and the words that it quotes from 3D-1 stand where it "
    "says. G 26.7 um and r 0.79 of scan 0 of eye 2001, which is no eye of the step, follow from the "
    "maker's table by hand.",
    "Every stop and every end but one has its fixed words: 7.1 with the word that was given, 7.2 in "
    "both forms, a base between the stop and the prototypes, a base at or above them, the three rows of "
    "8.2 and 'not read'. The one is a stop of 7.4 (the eighth finding).",
    "Process numbers on this machine end at 32,768, so a process number in `torch_processes.log` "
    "cannot fall into the closed thousand of the test eyes.",
    "Nothing that enters a number differs from run to run by the text, but what the text names itself: "
    "a cut run of 8,000 or 16,000 steps that is started again, and the version in a description if the "
    "package is installed again.",
]

NOT_CHECKED = [
    "The draft, the two attacks, the mend, the two files of rulings, `final/apply.json` and the other "
    "files of `final/` but the text, `COORDINATOR_ON_THE_APPLY_STAGE_1134.md` and `final_check_rulings/`: "
    "not opened. Of the draft, the mended text, the two files of rulings and `drawn_numbers.txt` only "
    "the SHA-256 was taken, to hold it against the head, 2.5 and 4.3. So whether the text carries each "
    "ruling, and whether a word that this check proposes meets a ruling, is not checked here.",
    "The numbers that the scans of the step draw (4.3): not worked out, by the rule of this reading.",
    "Nothing under `S/octa`: not the Python that holds PyTorch, not its version, not that it has no "
    "pytest (taken from 3D-1's notes).",
    "Nothing of the step was built or run. Not shown: that two growths give the same bytes; that the "
    "maker reads every eye through the door; that the control fails; that the second making of the two "
    "masks gives the same arrays on an eye of the package; that a look gives the loss of the training "
    "to the last digit; the memory of a training and of a look (arithmetic only).",
    "Of 3D-1's texts only this was read: addendum 2 at 1.2, section 5 and 8.5 and its headings; the "
    "headings of the protocol and its line with 8,900 to 12,823; `COORDINATOR.md` and the note on the "
    "trainings by a search for the quoted words. Addendum 1 (A.13, B.6, E.2) was not read. No test of "
    "3D-1 was run.",
    "Where '1.6 s a check' and the low end '0.26 s a step' of 10.1 come from. The rough arithmetic for "
    "C1 of 0.917 to 0.947 in 7.1 (its source was not opened).",
    "The closed folders and the three closed files of 7.1: not opened, not listed inside, not searched. "
    "`S`, `S/three_d`, `S/three_d/exp1`, `S/three_d/exp1/harness`, `S/three_d/exp2_options` and its "
    "folder `package/` were listed at their top level, which shows the names of closed folders and "
    "files and nothing of what they hold. Nothing under `S/three_d/exp1/harness/runs` was read: the "
    "seconds of 3D-1's queue were taken from `S/three_d/exp2_options/memo/cost.json`.",
    "The pattern of the gate's search (11.2, point 12) was read and not run on any file.",
    "What was done that was not plain reading: the grower's package was loaded once with "
    "`/opt/vev/bin/python -I -B`, to hold its two reference files against its defaults and to ask its "
    "doors; no eye was grown, the digest of its source is the same afterwards and no compiled file was "
    "written. The numbers of scan 0 of eye 2001 were worked out by hand from the maker's table. The "
    "arithmetic of the text was worked again. Digests, counts of files and of lines, `df`, `free`, "
    "`ps` and `git --no-optional-locks` (the commit, the tree, the state of the checkout) were run. "
    "This file was written by `write_check.py` beside it, because its time is read from the clock.",
]


def main() -> None:
    digest = hashlib.sha256(TEXT.read_bytes()).hexdigest()
    if digest != READ:
        raise SystemExit(f"The text has another digest than the one that was read: {digest}")
    for finding in FINDINGS:
        assert set(finding) == {
            "sentence",
            "what_is_wrong",
            "how_i_know",
            "how_grave",
            "words_to_put_instead",
        }
        assert finding["how_grave"] in (GRAVE_STOP, GRAVE_NUMBER, GRAVE_GUESS)
    check = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sha256_of_the_text_i_read": digest,
        "verdict": "to be mended from the list",
        "the_steps_i_would_take": STEPS,
        "findings": FINDINGS,
        "found_right": FOUND_RIGHT,
        "not_checked": NOT_CHECKED,
    }
    path = HERE / "check.json"
    path.write_text(json.dumps(check, indent=1, ensure_ascii=False) + "\n")
    print(path, len(FINDINGS), "findings", len(STEPS), "steps")


if __name__ == "__main__":
    main()
