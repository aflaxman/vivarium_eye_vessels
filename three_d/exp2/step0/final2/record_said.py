"""What the record of this mend says in words: the thirty findings of the two checks, the
thirty findings of the two readers that read the text after them, the seventeen rulings that
answer both (22 to 38), the questions for the coordinator, the page for the owner and how the
text is fixed.

``make_record.py`` and ``make_settled.py`` read this module and put the numbers of the named
changes in the place of their labels. Nothing here is computed: every number of the hours and
of the disk is worked out in ``make_record.py``.
"""

from __future__ import annotations

WITH = "with the check's words"
FITTED = "fitted"
RULED = "as the ruling decides"

# (check, finding, labels of the named changes, how it was taken, how it reads now)
FINDINGS: list[tuple[str, int, tuple[str, ...], str, str]] = [
    (
        "rulings-check",
        1,
        (
            "result-what-it-can-say-of-the-seal",
            "cannot-show-the-seal",
            "mark-with-the-kept-weights",
            "kept-weights-renamed-and-marked",
            "table-train-option-and-record",
            "run-files-started-line-and-mark",
            "after-the-step-second-mark",
        ),
        RULED,
        "9.2: the result says where the sealed scores lie, that their files have the digests "
        "that the looks recorded, and that by the lists of opened files no process of the step "
        "but the two scorers and the program of the moves opened them; it cannot say that no "
        "person did, nor a program that is not the step's. Section 13, point 14, has the "
        "check's words: a digest shows that a file was not changed, not that it was not read; "
        "the kept weights, the development volumes and their truth are not sealed; the moves "
        "bound a level from below (since the fourth rulings: 'from both sides', by second "
        "builder 23). Then the coordinator's part, said as the coordinator's, as "
        "ruling 23 gives it. By ruling 23 a mark lies with the kept weights of each of the two "
        "runs from the first of them (6.3, 9.4): 'No look is made of these weights outside the "
        "step until the protocol of the second experiment is fixed.'",
    ),
    (
        "rulings-check",
        2,
        ("c4-two-numbers-section-1", "c4-two-numbers", "never-written-of-c4"),
        WITH,
        "4.4: 'The code returns two such numbers: `l_of_the_best_threshold`, the L of the best "
        "plain threshold, and inside `forms`, once for each form of the one-line rule, "
        "`l_of_the_best_threshold_with_the_rule`, the L of the best threshold with that rule "
        "added. Both are the L of a threshold on the scan.' Section 1: 'its inner L of a "
        "threshold, with and without the one-line rule, is dropped'. 9.4: 'a score of one of "
        "the seven rules of 3D-1 on any eye; of check C4, anything but pass or fail, the Dice "
        "of its one-line rule on the tail label and the lift (4.4)'. Since the fourth rulings "
        "the line of 9.4 ends 'and the lift, with their two bounds (4.4)' (second builder 22).",
    ),
    (
        "rulings-check",
        3,
        ("gate-point-12-a-number-after-field", "tests-a-file-name-of-each-form"),
        WITH,
        "11.2, point 12: 'The step names its cache and its checks `field<e>_q<q>`, and the "
        "register's pattern does not take a number that follows `field`. So for the names of "
        "files and folders the gate also takes a number of the range that follows `field`.' "
        "The test of 11.1 plants 'a file name of each form (`eye<n>_3mm_fovea` and "
        "`field<n>_q0`)'.",
    ),
    (
        "rulings-check",
        4,
        ("files-written-before-the-step",),
        RULED,
        "The row of 9.1 names `COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, `final_check_rulings/`, "
        "`final_check_builder/`, and with them the third file of rulings and `final2/`, 'and "
        "every other file of the step's folder that is older than `text_of_step_0.sha256`' "
        "(ruling 30). Its second cell says what they are. Nothing is moved out of the folder.",
    ),
    (
        "rulings-check",
        5,
        (
            "gate-called-three-times",
            "build-the-result-holds-again",
            "result-ties-and-what-was-held-again",
            "order-ties-and-result",
        ),
        RULED,
        "The first of the check's two wordings, with the third call in the place of the second "
        "(ruling 25). 11.2: 'After the moves, `result_step0.py` holds points 10 and 12 once "
        "more for every process that ran after the third call, and the result says what it "
        "found.' The same stands in 11.1, point 14, in 9.2 and in step 12 of 11.3.",
    ),
    (
        "rulings-check",
        6,
        ("fixed-sentence-as-far-as-is-known", "like-of-the-prototype-fields"),
        RULED,
        "The fixed sentence of 5.2: '..., which are the like of the prototype fields as far as "
        "is known (which rule drew the fields of 3D-1 could not be checked), it is C to D times "
        "...'. 3.3 says the same of 'the like of the prototype fields' (ruling 31).",
    ),
    (
        "rulings-check",
        7,
        (
            "free-disk-in-the-unit-of-the-floor",
            "quote-with-its-mark-of-omission",
            "closed-to-whoever-and-where-g-and-r-come-from",
            "rulings-table",
        ),
        WITH,
        "(a) 10.4: the free disk in GB of 10^9 bytes, 'the unit of the floor', read with the "
        "clock by the command that writes the text (`shutil.disk_usage`, as the guard of 3D-1 "
        "reads it). (b) 7.2: 'further if eyes differ [...], and further again by the shift for "
        "the move'. (c) 7.1: 'its C1 read 0.848 (the package note, 3.4); the scan drew G 26.7 "
        "um and r 0.79, which follow from its field, its number and its family'. (d) 7.1 and "
        "row 21 of the table of 0.4: 'the coordinator names them as closed to whoever writes "
        "or reads for the second experiment later'. No sentence of the text has the word "
        "'brief' any more.",
    ),
    (
        "builder",
        1,
        (
            "moves-from-the-first-scorer",
            "fifteen-steps-with-n-minus-1",
            "spread-between-scans-pooled",
            "m-with-the-form-of-its-spread",
            "moves-files-ties-and-forms",
            "readings-of-the-rulings",
        ),
        FITTED,
        "6.5: the spread between the scans of an eye is 'the square root of S over D. S is the "
        "sum, over the four eyes, of the squared distances of every score from the mean of its "
        "own eye.' D is worded so that it cannot be read as the whole count less one: 'the "
        "sum, over the four eyes, of one less than the number of the eye's scans that have a "
        "score: twelve where every scan has one'. The spread of a move over the scans of an "
        "eye is formed the same way from the differences; the fifteen steps are taken with n - "
        "1; each file says the forms of its spreads in words. 8.2 gives m with its spread in "
        "these forms and says them in words. The mark of a proposal at this place is gone: the "
        "row and the forms are decided (14.1).",
    ),
    (
        "builder",
        2,
        (
            "what-a-scorer-is-handed",
            "sealed-from-both-scorers-but-one",
            "table-looks-what-a-scorer-is-handed",
            "tests-names-of-scores",
        ),
        FITTED,
        "6.2 has the check's words: each scorer's score of a volume is handed the two lumen "
        "marks and nothing else; the score without a threshold is made once, by "
        "`scores.area_under_precision_recall` of the first scorer; and the list of the names "
        "that are written into `sealed/`. One sentence is added so that 'nothing else' stays "
        "true of the byte copy: the file of the second scorer also says where it took 'the "
        "scan could show' from and whether its masks agree with the truth file. 6.5: 'from "
        "both scorers, but for the score without a threshold, which the first scorer alone "
        "has'. The table of 2.3 says the same of `looks_step0.py`, and 11.1 has a test for the "
        "list. Since the fourth rulings 6.5 reads 'from both scorers, and as means from the "
        "first scorer; the score without a threshold the first scorer alone has' (second "
        "builder 17 with carried 3), and 6.2 begins 'only the names listed below are written' "
        "(carried 2).",
    ),
    (
        "builder",
        3,
        (
            "build-the-second-scorer-script",
            "second-scorer-called-with-cells",
            "roles-look",
            "roles-look-cells",
            "hours-rows-of-the-second-scorer",
            "proposals-the-two-scorers",
        ),
        RULED,
        "11.1, point 10, has the check's words on `second_step0.py`, with one clause added: the "
        "folders of its arguments are those of the step's folder, because the working folder "
        "of a process is `harness/`. By ruling 24 it is called with `--cells` at every call, "
        "once for every look and for every end (6.2, Twice), in the role `look` (2.3), and "
        "10.1 has a row for its 19 calls.",
    ),
    (
        "builder",
        4,
        (
            "gate-called-three-times",
            "order-three-calls",
            "gate-point-14-at-which-calls",
            "gate-files-three-calls",
            "build-the-start-of-a-training",
        ),
        FITTED,
        "11.2: 'The gate is called three times.' Before the first eye: points 1 to 5 and 9. "
        "Before the rehearsal: every point but 11, with the coordinator's first line. After "
        "the rehearsal: point 11, and points 10, 12, 13 and 14 again, with the second line; "
        "point 10 is this text's addition (14.1). '`start_run.sh` starts a training only where "
        "`gate/gate.json` holds the call that covers it with every point held.' Steps 8 and 9 "
        "of 11.3 have the check's words. Since the fourth rulings a call that does not hold is "
        "made again and `gate/gate.json` keeps every making (second builder 7), and a point "
        "that fails by a stop of 7.4 which a word has let pass counts as held (second builder "
        "1).",
    ),
    (
        "builder",
        5,
        (
            "build-what-the-runner-writes-and-holds",
            "build-the-moves-hold-the-ties",
            "ties-held-by-the-moves",
            "roles-moves",
            "fifteen-steps-with-n-minus-1",
            "moves-files-ties-and-forms",
            "result-ties-and-what-was-held-again",
            "disk-held-by-the-runner",
            "table-train-option-and-record",
            "order-ties-and-result",
        ),
        FITTED,
        "11.1, point 2: the runner writes the SHA-256 of the script that it starts into the "
        "record of the process, and holds the disk by 10.4 before every job. How the digest "
        "reaches the record is said: the runner takes it before the start, writes it into its "
        "line of `LOG.md` and hands it over with the settings, so that every record holds it. "
        "11.1, point 11: `moves_step0.py` holds the three ties of 6.4 for each run before it "
        "forms a move and writes them into `moves/moves.json`; where a tie does not hold, the "
        "scorers disagree or a sealed file has another digest, it forms no move and the result "
        "names the stop of 7.4. The first tie is read against the records of the rehearsal. "
        "Since the fourth rulings point 11 also says that the program is run again after a "
        "word that the step goes on, and that it is called twice (second builder 5); the "
        "runner starts every process that runs under the guard, and `start_run.sh` has it "
        "start `train_step0.py` (second builder 13).",
    ),
    (
        "builder",
        6,
        (
            "file-of-the-reading",
            "the-reading-is-written",
            "gate-point-5-the-reading",
            "order-the-reading",
            "head-word-after-a-stop",
            "lines-of-the-coordinator-fixed-words",
            "log-fixed-words",
            "gate-point-14-at-which-calls",
            "build-what-the-runner-writes-and-holds",
            "opened-files-what-was-printed",
            "gate-point-11-printed-and-memory",
            "gate-point-10-nothing-written",
            "tests-no-write-under-3d-1",
            "table-cache-legacy",
            "legacy-who-looks",
            "legacy-in-the-list-of-digests",
            "gate-point-6-legacy",
        ),
        FITTED,
        "(1) The reading is written into `harness/READING.md`: which file, when, what was "
        "found. (2) The coordinator's two lines stand in `LOG.md` in the check's fixed words "
        "(10.3), each written by a command that reads the clock; the word after a stop has "
        "fixed words at the head of the text. They are fitted to 7.4, none of whose stops ends "
        "the plan: 'the plan ends' after a stop of 7.1 alone, and 'the step does not go on' "
        "for a stop of 7.4. (3) The runner writes what every process prints into "
        "`opened/<name>.out`, and the gate searches it at point 11. (4) Point 10: the guard "
        "refuses every open for writing under 3D-1, a test holds that, and every original "
        "still has its digest. (5) `make_cache_step0.py` reads `scene.legacy` of every field, "
        "stops where it is true and writes it into `cache/digests.json`; point 6 reads it "
        "there. Since the fourth rulings: a word that the owner gave is written 'of the owner', "
        "and the time of a line or of a word has one form (second builder 24 and 26); a stop of "
        "7.4 has a fixed line in `LOG.md` (second builder 2); `result_step0.py` makes the "
        "search of (3) once more for what was printed after the third call (carried 4 with "
        "second builder 8); and the gate reads what the tests printed (second builder 10).",
    ),
    (
        "builder",
        7,
        ("build-the-closed-places-by-path", "table-places-closed-and-roles"),
        FITTED,
        "11.1, point 3, names the closed places by the check's paths. Two words are fitted. "
        "The cache of real data in the home folder is named as the guard of 3D-1 has it "
        "(`~/.cache/vivarium_eye_vessels`). And of 3D-1 'every path but the files that 2.2, "
        "2.3 and 2.5 hold by digest' is closed, where the check has 'name': those sections "
        "also name files that are not copied and not opened (ruling 27; the list of the 61 "
        "files stands in this record).",
    ),
    (
        "builder",
        8,
        ("result-for-a-stop-of-7-4",),
        FITTED,
        "9.2 has the check's paragraph with its fixed words. One sentence is added: where no "
        "word has been given yet, the result says 'none yet' in the place of the word. Since "
        "the fourth rulings the paragraph begins 'For every stop of 7.4 that stands in "
        "`LOG.md`' and tells a stop also where the step went on; the fixed words are as they "
        "were (second builder 6).",
    ),
    (
        "builder",
        9,
        ("a-cut-look",),
        WITH,
        "6.2: 'A look that is cut is made again whole by the same command. What it had put "
        "into `sealed/` is written over by the look itself, unread. `LOG.md` says so, and it "
        "is no stop. The same holds for a call of the second scorer.' Since the fourth rulings "
        "one clause follows: where the call had already removed marks of its look, the look "
        "itself is made again first (second builder 18).",
    ),
    (
        "builder",
        10,
        (
            "roles-sixth-role",
            "roles-runner-and-eyes-json",
            "pythons-which-runs-what",
            "build-the-runner-has-no-guard",
            "build-the-copy-script",
            "tests-who-runs-them",
            "table-places-closed-and-roles",
            "proposals-the-roles",
        ),
        FITTED,
        "2.3 has a sixth role, `copy`; a process of `make` may also read `eyes.json`, "
        "`checks/` and `counts/`; the runner has no guard and no role. 2.4 says which Python "
        "runs what, and that `run_torch_tests_step0.py` runs the tests of `train_step0.py` and "
        "of `looks_step0.py` under the Python that holds PyTorch. Two words are fitted: the "
        "copy script reads 'the originals that 2.2 and 2.3 hold by digest', and the runner "
        "also reads the script whose SHA-256 it takes (ruling 25). Since the fourth rulings "
        "every role may read `LOG.md` too (second builder 3), the role `make` reads the "
        "networks in `networks/` and in `scratch/` (second builder 25), and `start_run.sh` and "
        "the watcher have no guard either (second builder 13).",
    ),
    (
        "builder",
        11,
        ("gate-point-11-printed-and-memory", "gate-point-14-at-which-calls"),
        FITTED,
        "11.2, point 11, has the check's words: the gate writes the peak memory of run A and "
        "of its looks; a training holds about 1 GB by arithmetic on the loader, and nobody "
        "measured it before this step. Fitted: the peak is read from the records, 'that much "
        "memory' is the peak of run A, and 'free' is the line `MemAvailable` of "
        "`/proc/meminfo`; the third call holds it with point 14. Since the fourth rulings every "
        "record holds the peak memory of its process (second builder 12), `start_run.sh` reads "
        "the line once more before the long run (second builder 20), and point 11 also holds "
        "the weights that run A kept at step 200 and the lines of the loss in the logs of A "
        "and B (second builder 11).",
    ),
    (
        "builder",
        12,
        ("tests-names-of-scores",),
        FITTED,
        "The test of 11.1: 'outside `sealed/` a name of a score stands only inside the name of "
        "a move, of a spread or of a count (`move.U.all`, `spread_between_eyes.U.all`), ... "
        "never as a key whose value is the score or a mean of it'. One place is added, which "
        "6.2 already had: where the program of the moves names what differs between the two "
        "scorers.",
    ),
    (
        "builder",
        13,
        ("other-bytes-than-the-cached-volume",),
        WITH,
        "7.4 has the line: 'a checked scan whose volume has other bytes than its cached volume "
        "(4.3)'.",
    ),
    (
        "builder",
        14,
        (
            "files-written-before-the-step",
            "file-of-the-reading",
            "file-of-the-scratch-place",
            "file-of-a-replacing-eye",
            "scratch-named-in-3-3",
            "scratch-named-in-3-4",
            "disk-the-scratch-place",
        ),
        RULED,
        "9.1 has the three new rows in the check's words (`harness/READING.md`, `scratch/`, "
        "`checks/drawn_numbers_of_a_replacing_eye.json`), and its row of what was written "
        "before the step was built ends with 'every other file of the step's folder that is "
        "older than `text_of_step_0.sha256`' (ruling 30). 3.3 and 3.4 name `scratch/`.",
    ),
    (
        "builder",
        15,
        ("cannot-show-the-seal", "result-what-it-can-say-of-the-seal"),
        RULED,
        "Section 13, point 14: 'a person can still open a file, and so can a program that is "
        "not the step's: a search over the scratch space, a backup.' What the check gave to "
        "the coordinator to do stands there as ruling 23 words it, without 'brief'. 9.2 says "
        "that the result cannot say that no such program opened a sealed file.",
    ),
    (
        "builder",
        16,
        ("moves-from-the-first-scorer",),
        WITH,
        "6.5: 'The moves, the spreads and m are formed from the scores of the first scorer. "
        "The second scorer's are held against them and enter no number.'",
    ),
    (
        "builder",
        17,
        ("x-and-y-as-roots-of-quotients", "tests-x-and-y"),
        WITH,
        "7.2: 'X is 0.018 x sqrt(8,900 / B) and Y is 0.028 x sqrt(12,823 / B); at B = 5,382 "
        "they are 0.023 and 0.043, and a test holds that.' The test stands in 11.1.",
    ),
    (
        "builder",
        18,
        (
            "kept-weights-renamed-and-marked",
            "run-c-killed-when-the-line-stands",
            "logs-held-in-the-lines-of-the-loss",
            "list-of-processes-into-started-json",
            "table-train-option-and-record",
            "table-train-log-lines",
            "run-files-started-line-and-mark",
            "rehearsal-files-started",
            "build-the-start-of-a-training",
        ),
        WITH,
        "6.3: the weights are written under another name, the file is renamed to "
        "`kept/weights_<step>.pt`, and then one line of its own goes into `log.jsonl`: the "
        "step, the digest of the weights, the SHA-256 of the file; the record holds the same "
        "at the end. 6.4: run C is killed when that line of step 100 stands; the logs of A and "
        "B are held against each other in the lines that hold a loss. 10.3: the list of the "
        "machine's processes goes into `started.json` in the folder of the run.",
    ),
    (
        "builder",
        19,
        (
            "refused-by-the-package-or-the-maker",
            "fixed-sentence-as-far-as-is-known",
            "proposals-the-second-count",
        ),
        WITH,
        "5.2: 'If the package or the maker refuses such a network, its count is not made, the "
        "result says so with the words of whichever refused, and the step goes on.' The "
        "sentence has lost its mark of a proposal (ruling 30). The sentence on the pair that "
        "is left out says 'the package or the maker' too.",
    ),
    (
        "builder",
        20,
        (
            "build-the-closed-places-by-path",
            "table-places-fourth-list",
            "roles-runner-and-eyes-json",
            "refusal-into-eyes-json",
        ),
        FITTED,
        "11.1, point 3: 'The eight numbers that are set aside stand in the file as a fourth "
        "list. One of them is a field only where `eyes.json` holds the package's refusal of "
        "the seed that it replaces.' Followed through: 3.3 says that the refusal is written "
        "into `eyes.json`, the table of 2.3 names the fourth list, and every role may read "
        "`eyes.json`.",
    ),
    (
        "builder",
        21,
        ("head-proposals-marked",),
        WITH,
        "The head: 'such a sentence is marked *(proposal)*, or stands in a passage that "
        "section 14 names as a proposal; section 14 lists every one.'",
    ),
    (
        "builder",
        22,
        ("c4-two-numbers", "c4-two-numbers-section-1", "never-written-of-c4"),
        RULED,
        "One wording carries this finding and rulings-check 2 (rulings 22 and 30): 4.4 has the "
        "words of rulings-check 2 and ends with this check's sentence, 'Both are the L of a "
        "threshold on the scan.'",
    ),
    (
        "builder",
        23,
        ("how-a-length-is-counted",),
        WITH,
        "The table of 5.1: 'the pieces whose middle, in x and y, lies within 1.5 mm of the "
        "centre of the field; the length of a piece is the distance of its two nodes in space, "
        "depth included; a lumen ends at the depth of its deeper node plus its radius (the way "
        "of `S/three_d/exp2_options/package/contact_a.py`, lines 58 to 97, by which the "
        "package note counted eye 2001)'.",
    ),
]

# (ruling, where it is carried, labels of the named changes that carry it most directly)
RULINGS: list[tuple[str, str, tuple[str, ...]]] = [
    (
        "R22",
        "Every one of the thirty findings is carried; `findings` says where and how. The "
        "third file of rulings stands by its digest at the head of the text and in 2.5, and "
        "by its name in 0.1, 0.4 and 9.1. Where two findings speak of one sentence, one "
        "wording carries both: the two numbers of C4 (4.4), the row of 9.1, what is held "
        "after the last call of the gate (11.2), and who can open a sealed file (9.2; section "
        "13, point 14).",
        (
            "head-status",
            "places-the-rulings",
            "rulings-how-many",
            "rulings-table",
            "texts-third-rulings",
            "c4-two-numbers",
            "files-written-before-the-step",
            "gate-called-three-times",
            "cannot-show-the-seal",
        ),
    ),
    (
        "R23",
        "9.2 (what the result can say of the seal); section 13, point 14 (the three limits, "
        "the program that is not the step's, and the coordinator's part, said as the "
        "coordinator's, with 'No point of the gate hangs on any of this'); the mark with the "
        "kept weights in 6.3, 9.4, the table of 2.3, the row of the runs in 9.1 and 'After the "
        "step' of section 13.",
        (
            "result-what-it-can-say-of-the-seal",
            "cannot-show-the-seal",
            "mark-with-the-kept-weights",
            "kept-weights-renamed-and-marked",
            "table-train-option-and-record",
            "run-files-started-line-and-mark",
            "after-the-step-second-mark",
        ),
    ),
    (
        "R24",
        "11.1, point 10 (`second_step0.py`, as builder 3 words it); 6.2 (called once for every "
        "look and end, with `--cells`; the list of what is written into `sealed/`); 6.5 (the "
        "score without a threshold from the first scorer alone; the moves, the spreads and m "
        "from the scores of the first scorer); the roles and 2.4 (the role `look`, the "
        "instrument's Python); 10.1 (its 19 calls).",
        (
            "build-the-second-scorer-script",
            "second-scorer-called-with-cells",
            "what-a-scorer-is-handed",
            "sealed-from-both-scorers-but-one",
            "moves-from-the-first-scorer",
            "roles-look",
            "roles-look-cells",
            "table-looks-what-a-scorer-is-handed",
            "hours-rows-of-the-second-scorer",
        ),
    ),
    (
        "R25",
        "11.2, first paragraph (three calls; what lets a training start; what is held after "
        "the third call); 11.3, steps 8, 9, 11 and 12; 11.1, points 2, 11, 12 and 14 (the "
        "runner, the program of the moves, the start of a training, the result); 6.4 and 6.5 "
        "(the three ties); 9.1 and 9.2; 10.4 (the runner holds the disk).",
        (
            "gate-called-three-times",
            "order-three-calls",
            "order-ties-and-result",
            "build-what-the-runner-writes-and-holds",
            "build-the-moves-hold-the-ties",
            "build-the-start-of-a-training",
            "build-the-result-holds-again",
            "ties-held-by-the-moves",
            "roles-moves",
            "gate-files-three-calls",
            "result-ties-and-what-was-held-again",
            "disk-held-by-the-runner",
            "gate-point-14-at-which-calls",
        ),
    ),
    (
        "R26",
        "`harness/READING.md` (11.1, last paragraph; 11.2, point 5; 11.3, step 2; 9.1); the "
        "coordinator's two lines in fixed words (10.3; 11.2, point 14) and the word after a "
        "stop (the head of the text); `opened/<name>.out` (11.1, point 2; 11.2, point 11; "
        "9.1); nothing written under 3D-1 (11.2, point 10, with a test in 11.1); "
        "`scene.legacy` (the table of 2.3; 4.2; 11.2, point 6).",
        (
            "the-reading-is-written",
            "gate-point-5-the-reading",
            "order-the-reading",
            "file-of-the-reading",
            "lines-of-the-coordinator-fixed-words",
            "head-word-after-a-stop",
            "log-fixed-words",
            "opened-files-what-was-printed",
            "gate-point-11-printed-and-memory",
            "gate-point-10-nothing-written",
            "tests-no-write-under-3d-1",
            "table-cache-legacy",
            "legacy-who-looks",
            "legacy-in-the-list-of-digests",
            "gate-point-6-legacy",
        ),
    ),
    (
        "R27",
        "11.1, point 3, by builder 7's paths. The list that the ruling asks for stands in this "
        "record (`files_under_exp1_that_the_step_opens_to_read`): 61 files, which are the "
        "files that 2.2, 2.3 and 2.5 hold by digest. Held: the sentence leaves each of them "
        "open to read and nothing else of that folder; for that one word of the check is "
        "fitted ('hold by digest' for 'name'), because 2.2 and 2.3 also name files that are "
        "not copied and not opened (14.1, point 8).",
        ("build-the-closed-places-by-path", "table-places-closed-and-roles"),
    ),
    (
        "R28",
        "2.3 (the role `copy`; what `make` may also read; the runner has no guard and no "
        "role); 2.4 (which Python runs what; `run_torch_tests_step0.py`); 11.1 (the first "
        "paragraph, point 1 and the head of point 15); 14.2, point 2.",
        (
            "roles-sixth-role",
            "roles-runner-and-eyes-json",
            "pythons-which-runs-what",
            "build-the-runner-has-no-guard",
            "build-the-copy-script",
            "tests-who-runs-them",
            "proposals-the-roles",
        ),
    ),
    (
        "R29",
        "11.2, point 11 (the gate writes the peak memory of rehearsal run A and of its looks; "
        "about 1 GB by arithmetic, measured by nobody before this step; the two runs start "
        "only where that much is free) and point 14 (held at the third call).",
        ("gate-point-11-printed-and-memory", "gate-point-14-at-which-calls"),
    ),
    (
        "R30",
        "Each small thing where its check puts it: 6.5 and 8.2 (the forms of the spreads); "
        "9.2 (a result for a stop of 7.4); 6.2 (a cut look); 11.1 (a name of a score outside "
        "`sealed/`; the fourth list; the tests); 7.4 (other bytes than the cached volume); "
        "9.1 (the rows); 7.2 (X and Y); 6.3, 6.4 and 10.3 (the kept weights, run C, the logs, "
        "`started.json`); 5.2 (the package or the maker); the head (a proposal is marked or "
        "stands in a named passage); 5.1 (how a length is counted); 4.4, section 1 and 9.4 "
        "(the two numbers of C4); 11.2, point 12 (a number that follows `field`); 10.4, 7.2, "
        "7.1 and 0.4 (the four small things of rulings-check 7).",
        (
            "spread-between-scans-pooled",
            "m-with-the-form-of-its-spread",
            "result-for-a-stop-of-7-4",
            "a-cut-look",
            "tests-names-of-scores",
            "other-bytes-than-the-cached-volume",
            "files-written-before-the-step",
            "x-and-y-as-roots-of-quotients",
            "kept-weights-renamed-and-marked",
            "refused-by-the-package-or-the-maker",
            "build-the-closed-places-by-path",
            "head-proposals-marked",
            "how-a-length-is-counted",
            "c4-two-numbers",
            "gate-point-12-a-number-after-field",
            "free-disk-in-the-unit-of-the-floor",
            "quote-with-its-mark-of-omission",
            "closed-to-whoever-and-where-g-and-r-come-from",
        ),
    ),
    (
        "R31",
        "The fixed sentence of 5.2 and 3.3, way (a). 14.2 says that the words of the fixed "
        "sentence are decided.",
        (
            "fixed-sentence-as-far-as-is-known",
            "like-of-the-prototype-fields",
            "proposals-decided-since",
        ),
    ),
    (
        "R32",
        "10.1 (a row for the scenes of the second scorer; the last row; the sum 3.3 to 4.7; "
        "what the owner is told), 10.2 (about 14 to 17 hours without priority) and 10.4 (a "
        "row for the new files, the scratch place, the free disk). `worked_out_again` has the "
        "arithmetic. In sections 7.1 to 7.3 and 8 no number and no rule moved; the two forms "
        "that the ruling names stand in 7.2 (X and Y) and 8.2 (the spread of m).",
        (
            "hours-counted-again",
            "hours-rows-of-the-second-scorer",
            "hours-not-timed",
            "hours-for-the-owner",
            "hours-without-priority",
            "disk-row-of-the-new-files",
            "disk-the-scratch-place",
            "free-disk-in-the-unit-of-the-floor",
            "x-and-y-as-roots-of-quotients",
            "m-with-the-form-of-its-spread",
        ),
    ),
    (
        "R33",
        "No sentence of the step. The head of the text and row 33 of the table of 0.4 say that "
        "the text is read once more before it is fixed; what that reading writes falls under "
        "'every other file of the step's folder that is older than `text_of_step_0.sha256`' "
        "(9.1). For the two readers: `difference.txt` and `changed_passages.md` beside this "
        "file.",
        ("head-status", "rulings-table", "files-written-before-the-step"),
    ),
    (
        "R34",
        "Every one of the thirty findings of the two readers is carried; "
        "`findings_of_the_two_readers` says where and how, and `settled.json` gives the old and "
        "the new words. Carried 2 stands in 6.2 as worded. Carried 3 and second builder 17 have "
        "one wording in 6.5, the words of second builder 17. Carried 4 and second builder 8 "
        "have the three changes of carried 4 (11.1, point 14; 11.2, second paragraph; the list "
        "of 9.2), with the words of second builder 8 in 11.2. The fourth file of rulings stands "
        "by its digest at the head of the text and in 2.5, and by its name in 0.1, 0.4 and 9.1.",
        (
            "head-fourth-rulings",
            "places-the-fourth-rulings",
            "rulings-how-many-now",
            "rulings-table-34-to-38",
            "texts-fourth-rulings",
            "files-the-fourth-file-of-rulings",
            "files-four-files-of-rulings",
            "names-listed-below",
            "sealed-means-from-the-first-scorer",
            "build-the-result-searches-what-was-printed",
            "gate-the-search-once-more",
            "result-searched-what-was-printed",
            "order-the-result-searches",
        ),
    ),
    (
        "R35",
        "No word of the step. Row 35 of the table of 0.4 says that ruling 30 holds for the "
        "three sentences of 7.1 and 7.2 that it changed, and that the two readings of ruling 17 "
        "which 14.1 calls decided stand and are confirmed by this ruling. 7.1, 7.2 and 14.1 are "
        "as the two readers read them. The text holds the file of this ruling by its digest.",
        ("rulings-table-34-to-38", "head-fourth-rulings", "texts-fourth-rulings"),
    ),
    (
        "R36",
        "7.4, the paragraph after its list (the fixed line of a stop, the one function that "
        "makes it, which stops a word answers, how a script or a call goes on after the word); "
        "11.2, first paragraph (a point that fails by such a stop counts as held); 2.3 (every "
        "role may read `LOG.md`; the function among what `places_step0.py` may change); 11.1, "
        "points 8 and 11 (`stops_step0.py` and `moves_step0.py` are run again and read the "
        "word); 9.2 (the result tells every stop of 7.4 that stands in `LOG.md`); 9.1 (the row "
        "of `LOG.md`). The ruling's last sentence stands in row 36 of 0.4; the head of the text "
        "already says that a word changes no seed, no asked scan, no bound and no sentence of "
        "sections 7 and 8, and 7.4 that no stop is mended in silence.",
        (
            "gate-a-point-that-a-word-let-pass",
            "how-a-stop-is-written-and-passed",
            "roles-every-role-reads-the-log",
            "build-the-stops-read-the-word",
            "build-the-moves-after-a-word-and-twice",
            "result-tells-every-stop-of-7-4",
            "table-places-the-line-of-a-stop",
            "log-the-lines-of-the-stops",
        ),
    ),
    (
        "R37",
        "Each where its reader puts it: 11.2 (a call that does not hold; point 9; point 11 "
        "twice; point 12); 11.1 (the first paragraph; points 6, 12 and 14); 8.2 (one case more "
        "of 'not read'); 6.2 (a cut call that had removed marks); 11.3 (step 10); 10.1 (what "
        "the seconds of a scene hold); 9.4 (the two bounds of C4); section 13, point 14 (the "
        "moves bound a level from both sides); the head (a word of the owner); 2.3 (the row "
        "`make`); 10.3 (the form of the time). Followed through: who has no guard and whom the "
        "runner starts (11.1, first paragraph and point 2; 2.3), the row of the gate in 9.1, "
        "and the planted command line of the test of 11.1.",
        (
            "gate-a-call-that-does-not-hold",
            "build-the-result-reads-the-originals",
            "gate-point-9-what-the-tests-printed",
            "gate-point-11-kept-weights-and-logs",
            "build-every-record-holds-the-peak-memory",
            "build-start-run-and-the-watcher",
            "not-read-where-no-move-was-formed",
            "gate-point-12-a-command-line-of-the-step",
            "build-the-drawn-numbers-of-a-replacing-eye",
            "a-cut-call-that-had-removed-marks",
            "order-look-by-look",
            "gate-point-11-memory-before-the-long-run",
            "hours-what-the-seconds-of-a-scene-hold",
            "never-written-of-c4-the-bounds",
            "moves-bound-a-level-from-both-sides",
            "head-word-of-the-owner",
            "roles-make-reads-scratch",
            "form-of-the-time-of-a-line",
            "build-who-else-has-no-guard",
            "build-the-runner-does-not-start-start-run",
            "runner-sets-for-what-it-starts",
            "gate-file-every-making",
            "tests-a-command-line-of-the-step",
        ),
    ),
    (
        "R38",
        "10.4: the files that were written before the step was built add about 4 MB, where the "
        "text had 'about 2 to 3'. No row of 10.1, 10.2 or 10.4 moved, and the head line of the "
        "hours stays: 3.3 to 4.7 machine hours with priority, about 14 to 17 without. "
        "`after_the_fourth_rulings` says what was looked at. What the reader of this ruling "
        "writes falls under 'every other file of the step's folder that is older than "
        "`text_of_step_0.sha256`' (9.1), as row 38 of 0.4 says.",
        ("disk-files-written-before-the-step", "rulings-table-34-to-38"),
    ),
]

WITH_THE_READER = "with the reader's words"
JOINED = "joined with another finding"
NO_CHANGE = "no change"

# (reader, finding, labels of the named changes, how it was taken, how it reads now)
FINDINGS_OF_THE_TWO_READERS: list[tuple[str, int, tuple[str, ...], str, str]] = [
    (
        "carried",
        1,
        (),
        NO_CHANGE,
        "Ruling 35: between rulings 30 and 32, ruling 30 holds for the three sentences of 7.1 "
        "and 7.2 that it changed (the mark of omission in the quote, where G and r come from, "
        "'brief' replaced). No word of the text changes for it. Row 35 of the table of 0.4 says "
        "so.",
    ),
    (
        "carried",
        2,
        ("names-listed-below",),
        WITH_THE_READER,
        "6.2: 'Of what a scorer gives, only the names listed below are written, and they are "
        "written into `sealed/`.'",
    ),
    (
        "carried",
        3,
        ("sealed-means-from-the-first-scorer",),
        JOINED,
        "Joined with second builder 17 (ruling 34), whose words carry both. 6.5: '... for "
        "every volume, at every look and at both ends, from both scorers, and as means from the "
        "first scorer; the score without a threshold the first scorer alone has (6.2).'",
    ),
    (
        "carried",
        4,
        (
            "build-the-result-searches-what-was-printed",
            "gate-the-search-once-more",
            "result-searched-what-was-printed",
        ),
        JOINED,
        "Joined with second builder 8 (ruling 34). The first and the third of its three "
        "changes have its own words: 11.1, point 14 ('and searches what those processes printed "
        "(`opened/<name>.out`) for the names of the scores, by the rule of the test of point "
        "15'), and the list of 9.2 ('and when it searched what they printed'). In the second "
        "paragraph of 11.2 stand the words of second builder 8, so that a name of a score that "
        "stands there otherwise than the test allows is a stop of 7.4. The brackets of 11.1 "
        "name ruling 34 beside ruling 25. Followed through: step 12 of 11.3.",
    ),
    (
        "second builder",
        1,
        ("gate-a-point-that-a-word-let-pass",),
        WITH_THE_READER,
        "11.2, first paragraph: 'A point that fails by a stop of 7.4 which a word of the "
        "coordinator has let pass (7.4) is written with its numbers, the stop and the word, and "
        "counts as held (ruling 36).'",
    ),
    (
        "second builder",
        2,
        ("how-a-stop-is-written-and-passed",),
        WITH_THE_READER,
        "7.4 has the reader's paragraph after its list: the fixed line, the one function of "
        "`places_step0.py` that makes it, which stops a word answers, and how a script or a "
        "call goes on after the word. Followed through: the table of 2.3 lets "
        "`places_step0.py` have that function, and the row of `LOG.md` in 9.1 names the lines "
        "of the stops.",
    ),
    (
        "second builder",
        3,
        ("roles-every-role-reads-the-log",),
        WITH_THE_READER,
        "2.3, below the table of the roles: 'Every role may read `LOG.md` too, for the stops "
        "and the words of the coordinator that stand there (7.1, 7.4; ruling 36).'",
    ),
    (
        "second builder",
        4,
        ("build-the-stops-read-the-word",),
        WITH_THE_READER,
        "11.1, point 8: 'After a word of the coordinator on a stop of 7.1 it is run once more, "
        "reads the word in `LOG.md`, and writes it into `stops.json` with its time (ruling "
        "36).'",
    ),
    (
        "second builder",
        5,
        ("build-the-moves-after-a-word-and-twice",),
        WITH_THE_READER,
        "11.1, point 11: 'After a word that the step goes on it is run again and forms the "
        "moves (7.4). The program is called twice: after the two looks of the rehearsal, where "
        "it holds no tie, forms no move and writes into `moves/moves.json` what 6.4 asks of "
        "those looks, and after the looks of the two runs (ruling 36).'",
    ),
    (
        "second builder",
        6,
        ("result-tells-every-stop-of-7-4",),
        WITH_THE_READER,
        "9.2: 'For every stop of 7.4 that stands in `LOG.md` (7.4), the result says in these "
        "words: ... Where the step did not go on, the result holds what was made until then and "
        "names every part of 11.3 that was not run (rulings 30 and 36).' The fixed words "
        "between them are as they were.",
    ),
    (
        "second builder",
        7,
        ("gate-a-call-that-does-not-hold",),
        FITTED,
        "11.2 has the reader's words, and none of them is changed. Fitted in their place: the "
        "reader puts them after the first sentence of 11.2; there 'it' in the next sentence "
        "('Before the first eye is grown it holds ...') would no longer name the gate. They "
        "stand as a paragraph of their own below the first paragraph. Followed through: the row "
        "of the gate in 9.1.",
    ),
    (
        "second builder",
        8,
        ("gate-the-search-once-more",),
        WITH_THE_READER,
        "11.2, second paragraph: 'It also makes the search of point 11 once more, in what the "
        "looks, both scorers included, and the program of the moves printed after the third "
        "call; a name of a score that stands there otherwise than the test of 11.1, point 15, "
        "allows is a stop of 7.4 (ruling 34).' One wording with carried 4, whose two other "
        "changes stand in 11.1, point 14, and in the list of 9.2.",
    ),
    (
        "second builder",
        9,
        ("build-the-result-reads-the-originals",),
        WITH_THE_READER,
        "11.1, point 14: '`result_step0.py`: reads the files of the step outside `sealed/` and, "
        "to take their digests once more for point 10, the originals of section 2, and nothing "
        "else;'",
    ),
    (
        "second builder",
        10,
        ("gate-point-9-what-the-tests-printed",),
        WITH_THE_READER,
        "11.2, point 9: 'The tests of 11.1 pass: the gate reads what the two runs of the tests "
        "printed (`opened/<name>.out`; the last line of each counts the tests that passed and "
        "that failed).'",
    ),
    (
        "second builder",
        11,
        ("gate-point-11-kept-weights-and-logs",),
        WITH_THE_READER,
        "11.2, point 11: '... the three digests of the weights are the same, and the weights "
        "that run A kept at step 200 have that digest; the lines of the loss in the logs of A "
        "and B are the same but for the seconds (ruling 37); both looks of run A were made; "
        "...'",
    ),
    (
        "second builder",
        12,
        ("build-every-record-holds-the-peak-memory",),
        WITH_THE_READER,
        "11.1, first paragraph: '... and writes a record with the time, the peak memory of the "
        "process and the files that Python opened (ruling 37).'",
    ),
    (
        "second builder",
        13,
        ("build-start-run-and-the-watcher",),
        WITH_THE_READER,
        "11.1, point 12, has the reader's words. Followed through in three sentences that said "
        "who starts what: the first paragraph of 11.1 ('`start_run.sh`, which the runner does "
        "not start, and the watcher have none either'), point 2 ('every process of the step "
        "that runs under the guard (the two of point 12 have none)') and the last paragraph of "
        "2.3 ('every process that it starts'). Nothing is said of who starts the watcher: the "
        "reader's words say only that it has no guard.",
    ),
    (
        "second builder",
        14,
        ("not-read-where-no-move-was-formed",),
        WITH_THE_READER,
        "8.2, last paragraph: '... or if the program of the moves formed no move (11.1, point "
        "11: a tie that does not hold, two scorers that disagree at a look or at an end, a "
        "sealed file with another digest), the rule is not read and the result says \"not "
        "read\", with the reason (ruling 37).' None of the three fixed sentences of the table "
        "of 8.2 changed, and no rule.",
    ),
    (
        "second builder",
        15,
        ("gate-point-12-a-command-line-of-the-step",),
        WITH_THE_READER,
        "11.2, point 12, What a hit means: '... in a command line of a process of the step (the "
        "command lines of the other processes of the machine, which `started.json` and "
        "`beside.log` hold, are listed as such and stop nothing: ruling 37); ...'. Followed "
        "through: the planted command line of the test of 11.1 is one of a process of the "
        "step.",
    ),
    (
        "second builder",
        16,
        ("build-the-drawn-numbers-of-a-replacing-eye",),
        WITH_THE_READER,
        "11.1, point 6: '...; `checks.json`; and, where a threshold eye was replaced, "
        "`checks/drawn_numbers_of_a_replacing_eye.json`, in a call of its own before the first "
        "scan of that eye is made (4.3; ruling 37).'",
    ),
    (
        "second builder",
        17,
        ("sealed-means-from-the-first-scorer",),
        WITH_THE_READER,
        "6.5, Sealed: '... for every volume, at every look and at both ends, from both scorers, "
        "and as means from the first scorer; the score without a threshold the first scorer "
        "alone has (6.2).' Its words carry carried 3 as well (ruling 34).",
    ),
    (
        "second builder",
        18,
        ("a-cut-call-that-had-removed-marks",),
        WITH_THE_READER,
        "6.2: 'The same holds for a call of the second scorer (ruling 30); where it had already "
        "removed marks of its look, the look itself is made again first (ruling 37).'",
    ),
    (
        "second builder",
        19,
        ("order-look-by-look",),
        WITH_THE_READER,
        "11.3, step 10: '... into `sealed/`: look by look, the first scorer and then the "
        "second, so that no more marks stand at once than 10.4 counts (ruling 37).'",
    ),
    (
        "second builder",
        20,
        ("gate-point-11-memory-before-the-long-run",),
        WITH_THE_READER,
        "11.2, point 11: '...; `start_run.sh` reads the same line once more before it starts "
        "the long run, and refuses while less is free (ruling 37).'",
    ),
    (
        "second builder",
        21,
        ("hours-what-the-seconds-of-a-scene-hold",),
        WITH_THE_READER,
        "10.1, below the table: '... a scene is counted with the seconds of the first scan of a "
        "field, as an estimate; those seconds hold one scan and what the maker keeps once for a "
        "field, and not the building of the scene, which the cache log of 3D-1 times by no line "
        "of its own (ruling 37).' No number of the row moved.",
    ),
    (
        "second builder",
        22,
        ("never-written-of-c4-the-bounds",),
        WITH_THE_READER,
        "9.4, first point: '... the Dice of its one-line rule on the tail label and the lift, "
        "with their two bounds (4.4);'",
    ),
    (
        "second builder",
        23,
        ("moves-bound-a-level-from-both-sides",),
        WITH_THE_READER,
        "Section 13, point 14: 'And the moves bound a level from both sides: no score lies "
        "under 0 or above 1, so the U of the end of the short run is at least the largest fall "
        "among the sixteen moves and at most 1 less the largest rise, and so for L and for "
        "every row (ruling 37).'",
    ),
    (
        "second builder",
        24,
        ("head-word-of-the-owner",),
        WITH_THE_READER,
        "The head, An addendum: 'Where the owner gave the word after a stop of 7.1, the "
        "coordinator writes it in the same words with \"of the owner\" in the place of \"of the "
        "coordinator\" (ruling 37).'",
    ),
    (
        "second builder",
        25,
        ("roles-make-reads-scratch",),
        WITH_THE_READER,
        "2.3, the row `make` of the roles: 'the networks, in `networks/` and in `scratch/`'.",
    ),
    (
        "second builder",
        26,
        ("form-of-the-time-of-a-line",),
        WITH_THE_READER,
        "10.3: 'In these lines and in the words of the coordinator at the head of this text, "
        "<time> is in UTC and has the form of `2026-12-06T12:52:14Z` (ruling 37).' The time in "
        "it is the reader's and the ruling's example of the form: no clock of this settling "
        "gave it, and it is the time of no event of the step.",
    ),
]

# What ruling 38 asks to be looked at once more, in words; the numbers are worked out or read
# in the scripts.
AFTER_THE_FOURTH_RULINGS = {
    "what_was_asked": "Ruling 38: the hours and the disk are looked at once more for what the "
    "changes of the fourth rulings cost; a row changes only if it moves, and the head line of "
    "the hours only if a row moves it.",
    "hours": [
        "The search of `result_step0.py` in what was printed after the third call (carried 4, "
        "second builder 8): the output files of 17 looks, 17 calls of the second scorer and the "
        "second call of the program of the moves, at the 2 to 20 kB a process that 10.4 counts: "
        "under a second.",
        "`result_step0.py` takes the digests of the originals of section 2 once more (second "
        "builder 9): `hold.py`, which takes the same digests with the 52 files of the grower "
        "and the 43 of the frozen instrument, ran in 0.4 s on this machine when the text was "
        "held (timed once, by the shell).",
        "The gate reads what the two runs of the tests printed (second builder 10), "
        "`start_run.sh` reads one line of `/proc/meminfo` once more (second builder 20), every "
        "record holds one number more (second builder 12), and a stop writes one line (second "
        "builder 2): no time that can be counted.",
        "The first call of the program of the moves, on the two looks of the rehearsal (second "
        "builder 5), was in 6.4 before and is in the last row of 10.1: seconds.",
        "Only where something goes wrong: a call of the gate that is made again (5 to 30 s by "
        "the arithmetic of the last row), `stops_step0.py` run once more after a word, the "
        "drawn numbers of a replacing eye (a second), and one look made again before a cut call "
        "of the second scorer (90 to 123 s by the row of the looks). 10.1 counts no such case, "
        "as it counted none before.",
        "Look by look (second builder 19): the row of the looks was counted look by look "
        "already, 17 x (thresholds on 12 scans, and 16 volumes scored), with the seconds of "
        "jobs of 3D-1's queue as memo/cost.json reads them (25 to 30 s for a job that set "
        "thresholds on six scans, 30 to 47 s for a job that scored twelve volumes); a job of "
        "that queue was a process of its own. The row does not move. Not counted in any row, "
        "before or now: what a look takes to load the 96 training volumes with their truth for "
        "the loss on the fixed windows. Nobody has timed it.",
        "What the seconds of a scene hold (second builder 21): the reason of the row changed, "
        "its number did not.",
        "So no row of 10.1 and no number of 10.2 moved, and the head line stays: 3.3 to 4.7 "
        "machine hours with priority, about 14 to 17 without.",
    ],
    "disk": [
        "No row of the table of 10.4 moved. The lines of the stops in `LOG.md`, the makings of "
        "a call in `gate/gate.json` and the peak memory in every record are kilobytes, inside "
        "the rows of the records and of the new files.",
        "Look by look (second builder 19) makes the row of `sealed/` true as it stands: at most "
        "the marks of the two ends and of one more look stand at once, and the row counts four "
        "looks.",
        "One sentence below the table moved: the files that were written before the step was "
        "built now add about 4 MB, where the text had 'about 2 to 3'. The fourth rulings, the "
        "two readings, the text as the two readers read it and the record of this settling "
        "were added to the folder. The folder at its fullest stays about 450 to 550 MB (449 to "
        "550 by the arithmetic), below its bound of 600 MB.",
        "The free disk was read again by the command that wrote the text.",
    ],
    "a_remark_of_the_second_builder_that_is_no_finding": "Under what it found right, the "
    "second builder works an upper bound for the calls of the second scorer out of the queue "
    "log of 3D-1 (43 s for one call on two fields, there with the volumes and the tubes): at "
    "most about 0.45 hours for the 19 calls, where the two rows of 10.1 allow 0.13 to 0.39, so "
    "that the upper end of the sum, 4.7 hours, may be about 0.1 hours short. It is no finding, "
    "no ruling takes it, and no row was changed for it.",
}

PAGE_FOR_THE_OWNER = (
    "What it does. The first step of the second 3D test grows 22 eyes with the package's "
    "capillary code and counts the places where one vessel lies under another: the places the "
    "later test would score. On six eyes it counts twice more with every vessel drawn, to show "
    "what the drawing rule costs. It runs the volume maker's checks, then trains the main "
    "network twice: 8,000 and 16,000 steps. It answers none of the test's questions and reads "
    "no test eye.\n\n"
    "What it shows and seals. Shown: the counts, the checks, what a training step costs, how "
    "the network's score moves between the two trainings, and how far scores lie apart between "
    "eyes and between scans. Sealed by rule, not by lock, until the later test's rules are "
    "fixed, or you say otherwise: the scores themselves. No hand-written method is "
    "scored.\n\n"
    "What can stop it. A failed check stops it before any training, and the coordinator "
    "decides. Far too few such places end the plan; by the one eye counted so far that is "
    "unlikely.\n\n"
    "Cost. 3.3 to 4.7 machine hours with its trainings ahead of other work, after half a day "
    "of building. Without that priority, about 14 to 17 hours.\n\n"
    "What it cannot show. Whether the network beats a hand-written method. A rise in score "
    "below about 0.05. That either training length is enough. Anything about real scans. If "
    "the score rises by more than 0.03, the step calls for the longer test; the choice is "
    "yours."
)

WHAT_CHANGED_IN_THE_PAGE = (
    "Two things that the mend changed: the hours (3.3 to 4.7 where the page had 3.3 to 4.5; "
    "about 14 to 17 without priority where it had about 13 to 17), and five words on the seal "
    "('Sealed by rule, not by lock, until ...'), because the text now says that whoever "
    "scores the kept weights again has the scores, and that the step cannot prevent it. To "
    "stay within 250 words two sentences lost four words and no meaning: 'the package's "
    "drawing rule' is 'the drawing rule', and 'It runs the volume maker's checks on them. Then "
    "it trains' is 'It runs the volume maker's checks, then trains'. Everything else is the "
    "page as it was."
)

QUESTIONS = [
    "1. EIGHT READINGS OF THE THIRD RULINGS stand in 14.1 of the text, each until you change "
    "it: (1) the mark with the kept weights is the file kept/NO_LOOK_BEFORE_THE_PROTOCOL.md, "
    "written by train_step0.py before its first kept file, and the rehearsal runs A and C "
    "write it too, because the option does not differ between the runs; (2) the third call of "
    "the gate also holds point 10 again, so that the processes of the rehearsal are held by a "
    "call of the gate (builder 4's words name 11, 12, 13 and 14); (3) the runner reads the "
    "script whose SHA-256 it takes, beside LOG.md and opened/, and hands the digest to the "
    "process so that every record holds it; (4) 'that much memory' is the peak of rehearsal "
    "run A, and 'free' is the line MemAvailable; (5) after a stop of 7.4 the word says 'the "
    "step goes on: <how>' or 'the step does not go on', never 'the plan ends', and the result "
    "says 'none yet' where no word has been given; (6) a name of a score may also stand where "
    "the program of the moves names what differs between the two scorers, as 6.2 already had "
    "it, and the gate reads the output of the second scorer's calls too; (7) every role may "
    "read eyes.json, and the role look names looks.json; (8) of 3D-1 the files that 2.2, 2.3 "
    "and 2.5 hold by digest stay open to read, where builder 7 has 'name'. SINCE: the fourth "
    "rulings name none of the eight, and they stand as 14.1 has them.",
    "2. THREE CHANGES OF WORDS LIE IN 7.1 AND 7.2, where ruling 32 lets nothing of the numbers "
    "move but two forms. They are the small things of rulings-check 7 that ruling 30 takes: "
    "the mark of omission in the quote (7.2), where G and r of the scan come from, and "
    "'brief' replaced (7.1). No rule, no number and no fixed sentence of sections 7.1 to 7.3 "
    "and 8 moved. The two forms of ruling 32 stand in 7.2 (X and Y) and 8.2 (the spread of "
    "m). 7.4 has one line more (builder 13). SINCE: ruling 35 answers that ruling 30 holds for "
    "these three sentences. By the fourth rulings 7.4 has a paragraph after its list (ruling "
    "36) and 8.2 one case more of 'not read' (ruling 37); no rule, no number and none of the "
    "fixed sentences of sections 7 and 8 moved by them.",
    "3. THE HOURS. 3.3 to 4.7 machine hours with priority (3.34 to 4.73 by the rows of 10.1; "
    "3.32 to 4.65 by the plain count), where the text had 3.3 to 4.5. The difference is the "
    "19 calls of the second scorer with --cells: 19 x 4 scenes x 3.9 to 11.3 s, which is 0.08 "
    "to 0.24 hours; the third call of the gate and what the result holds again add under a "
    "minute. Without priority: about 14 to 17 hours (13.7 to 17.3). I counted the scenes at "
    "the slow pace of the looks (2.6 to 2.8 times); with the scenes as in 10.1 it is 13.6 to "
    "16.9, and the head line is the same. Nobody has timed a call with --cells by itself. "
    "SINCE: by ruling 38 the hours were looked at once more after the fourth rulings; no row "
    "moved (after_the_fourth_rulings).",
    "4. SECTION 14 now lists only what waits. Taken out as decided: the two readings of "
    "ruling 17 (point 1 of your word on the nine points, and ruling 30 for the forms), both scorers on "
    "every look and end (ruling 24), the words of the fixed sentence of 5.2 (ruling 31) and a "
    "refused network with every row drawn (ruling 30). 14.1 names "
    "COORDINATOR_ON_THE_APPLY_STAGE_1134.md for the first of these; the text does not hold "
    "that file by digest, because the file says of itself that it is no ruling. Say if it is "
    "to be held by digest, or not named. I left the sixteen points of 14.2 that no third "
    "ruling decides as they were, point 3 among them (point 8 of the same word confirms "
    "the entries of the register; what the gate looks for in it was not put to you). SINCE: "
    "ruling 35 answers that the two readings of ruling 17 stand and are confirmed there, in a "
    "file that the text holds by its digest; 14.1 is as it was.",
    "5. NOT IN EITHER LIST, AND NOT CHANGED: the gate searches what the looks of the rehearsal "
    "printed for the names of the scores (11.2, point 11). Nothing searches what the looks of "
    "the two runs print after the third call; the result holds points 10 and 12 for them, and "
    "the test of 11.1 holds what a look may write. Say if result_step0.py is to make that "
    "search too. SINCE: ruling 34 answers yes; result_step0.py makes the search, and a name of "
    "a score that stands there otherwise than the test allows is a stop of 7.4 (11.2).",
    "6. THE SECOND SCORER'S FILE says whether its masks agree with the truth file. With "
    "--cells at every call that is known for every look. No sentence says who reads it; the "
    "two scorers are held against each other anyway, and the count holds both masks on every "
    "eye (5.1). I added nothing.",
    "7. THE PAGE FOR THE OWNER has the new hours and five words on the seal ('Sealed by rule, "
    "not by lock'); two of its sentences lost four words to stay within 250.",
    "8. THE TEXT GREW from 24,580 to about 28,500 words. Most of it is the words of the two "
    "checks, the table of 0.4 with twelve new rows, and 14.1. SINCE: with the fourth rulings "
    "it grew to about 29,900 words: the words of the two readers and five more rows of 0.4.",
    "9. SINCE THE FOURTH RULINGS (R34 to R38): the questions above were put after the third "
    "rulings and are kept as they were put, each with what has been answered since. What was "
    "changed for the thirty findings of the two readers, the sentences that were followed "
    "through and what is put to the coordinator now stand in final2/settled.json.",
]

# What is put to the coordinator after the fourth rulings; ``make_settled.py`` writes it.
QUESTIONS_AFTER_THE_FOURTH_RULINGS = [
    "1. THE TEXT THAT THE TWO READERS READ is named at the head by its place, "
    "final2/as_the_two_readers_read_it/, and not by a digest of its own: its SHA-256 stands in "
    "the fourth file of rulings, which the text holds by digest. Say if the head is to hold it "
    "by digest as it holds the three texts before it; hold.py then gets one file more.",
    "2. RULING 35 IS CARRIED BY ROW 35 OF 0.4 ALONE. 14.1 still rests the two readings of "
    "ruling 17 on the coordinator's word of 11:34 and does not name ruling 35, because the "
    "ruling says that no word of the text changes and that the readings stand. Say if 14.1 is "
    "to name the ruling.",
    "3. FITTED: second builder 7 alone. Its words stand as a paragraph of their own below the "
    "first paragraph of 11.2, not after its first sentence, so that 'it' in the sentences on "
    "the three calls still names the gate. In 22 of the 29 changed passages the ruling that "
    "takes the finding is named in brackets ('ruling 34', '36' or '37'), as the text does "
    "elsewhere; no other word of a reader is changed.",
    "4. FIFTEEN SENTENCES WERE FOLLOWED THROUGH (followed_through). Seven hold the fourth file "
    "of rulings as the three before it (the head, 0.1, 0.4 twice, 2.5, 9.1 twice). Eight were "
    "made untrue by a finding: who has no guard and whom the runner starts (11.1 twice, 2.3), "
    "the function for the line of a stop among what places_step0.py may change (2.3), the rows "
    "of the gate and of LOG.md in 9.1, the planted command line of the test (11.1), and step "
    "12 of 11.3.",
    "5. LOOKED AT AND LEFT, because no change made them untrue (looked_at_and_left): 'That line "
    "comes twice' in 10.3; steps 5, 7 and 8 of 11.3; 'another process' in 6.3; the eight "
    "readings of 14.1 and the sixteen proposals of 14.2. Say if one of them is to say more.",
    "6. ONE NUMBER OF 10.4 MOVED: the files written before the step add about 4 MB, where the "
    "text had 'about 2 to 3' (hours_and_disk has the count of the folder). No row of the hours "
    "or of the disk moved, and the head line of the hours and the page for the owner are as "
    "they were.",
    "7. THE EXAMPLE OF THE FORM OF A TIME in 10.3 is the reader's and the ruling's, "
    "2026-12-06T12:52:14Z. It is typed in the named change and read from no clock of this "
    "settling; it stands for a form and for no event of the step.",
    "8. THE SECOND BUILDER NOTES, under what it found right, that the upper end of the hours "
    "(4.7) may be about 0.1 hours short for the calls of the second scorer. It is no finding "
    "and no ruling takes it; no row was changed.",
    "9. THE RECORD OF THE MEND, final2/apply.json, was made again by make_record.py for all "
    "148 named changes, with final2/difference.txt and final2/changed_passages.md. The record "
    "as the two readers read it is kept in final2/as_the_two_readers_read_it/.",
]

# Sentences that were looked at for the fourth rulings and left as they are.
LOOKED_AT_AND_LEFT = [
    {
        "where": "10.3, second point",
        "sentence": "That line comes twice (ruling 19): one line before the rehearsal, which "
        "covers its three trainings, and one before the two runs, which covers both, the short "
        "run first.",
        "why_left": "It says on which two occasions the line is written. That the line is "
        "written anew where point 14 did not hold stands in 11.2, with the call that is made "
        "again (second builder 7). The two do not contradict each other.",
    },
    {
        "where": "11.3, steps 5, 7 and 8",
        "sentence": "5. The cache. 7. `stops.json`. If 7.1 stops the step, it goes to the "
        "coordinator here. 8. The coordinator's first line; the second call of the gate; the "
        "rehearsal.",
        "why_left": "None became untrue. That the drawn numbers of a replacing eye are written "
        "before its first scan stands in 11.1, point 6, and in 4.3; that `stops_step0.py` is "
        "run once more after a word, in 11.1, point 8; that the rehearsal has its two looks and "
        "the first call of the program of the moves, in 6.4 and in 11.1, point 11.",
    },
    {
        "where": "6.3, second paragraph",
        "sentence": "The looks and the ends are made by another process, `looks_step0.py`, at "
        "nice 15, after both trainings have ended.",
        "why_left": "It says that a look is made by another process than the training, which "
        "stays true look by look (11.3, step 10).",
    },
    {
        "where": "14.1, the eight readings of the third rulings",
        "sentence": "The third rulings leave room in eight places, and the text had to take one "
        "reading. Each stands until the coordinator changes it before the text is fixed.",
        "why_left": "The fourth rulings name none of the eight, and no change made one of them "
        "untrue: the word after a stop of 7.4 keeps its three forms (point 5), the gate still "
        "searches what was printed at point 11 (point 6; the result now searches once more), "
        "every role may still read `eyes.json` (point 7), and the memory is still the peak of "
        "rehearsal run A and the line `MemAvailable` (point 4).",
    },
    {
        "where": "14.1, the two readings of ruling 17",
        "sentence": "Both are decided since and wait no longer: the coordinator confirmed them "
        "in writing (`COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, point 1, which stands beside "
        "this text), and ruling 30 has the forms said with n - 1 and with the pooling, as 6.5 "
        "now says them.",
        "why_left": "Ruling 35: they stand, and no word of the text changes. Row 35 of 0.4 says "
        "that the ruling confirms them.",
    },
    {
        "where": "14.2, the sixteen proposals",
        "sentence": "2. The roles of the step, and what each may open (2.3). ... 14. What else "
        "stops the step (7.4).",
        "why_left": "The fourth rulings decide none of the sixteen as a whole. What they add "
        "inside the passages of points 2 and 14 names its ruling where it stands (2.3: 'ruling "
        "36'; 7.4: 'ruling 36'), so no decided sentence reads as a proposal.",
    },
    {
        "where": "9.1, the row of what was written before the step was built",
        "sentence": "..., and every other file of the step's folder that is older than "
        "`text_of_step_0.sha256`",
        "why_left": "The sentence stands as it was and covers the two readings "
        "(`final2_check_carried/`, `final2_check_builder/`), what this settling wrote in "
        "`final2/` and what the reader of ruling 38 writes. Only the fourth file of rulings is "
        "named in the row, with 'four' for 'three'.",
    },
    {
        "where": "the page for the owner",
        "sentence": "Cost. 3.3 to 4.7 machine hours with its trainings ahead of other work, "
        "after half a day of building. Without that priority, about 14 to 17 hours.",
        "why_left": "No number of it moved.",
    },
]

# What was changed in the scripts of final2 for the fourth rulings.
SCRIPTS_CHANGED = [
    "apply.py: nothing. It takes every file changes_*.txt in the order of their names, so "
    "changes_6_the_two_readers.txt is applied after the five that stood.",
    "hold.py: one line. The fourth file of rulings, RULINGS_OF_THE_COORDINATOR_1402.md, is "
    "among the files whose digests are held against the text ('rulings 34 to 38').",
    "make_record.py: the fourth file of rulings in what it reports as held; the thirty "
    "findings of the two readers beside the thirty of the two checks "
    "(findings_of_the_two_readers), so that every named change stands under a finding or a "
    "ruling; what ruling 38 had looked at (after_the_fourth_rulings); 'about 4 MB' for the "
    "files written before the step, with the sum of the folder at its fullest worked out with "
    "4 for 3; and one sentence of the row of the scenes, which said what second builder 21 "
    "found untrue. No number of a row of the hours or of the disk was changed. One option "
    "more: the difference is made with `diff -d -U 3`, the smallest difference. Without -d, "
    "diff took one empty line of 11.1 for changed, and the script's own count of the "
    "untouched lines (1,662) stopped it at 1,661.",
    "record_said.py: the words for rulings 34 to 38, for the thirty findings of the two "
    "readers and for what was looked at; a note after each earlier question that the fourth "
    "rulings have answered; the steps for fixing the text name four files of rulings.",
    "make_settled.py: new. It writes difference_settled.txt (`diff -d -U 3` of the text that "
    "the two readers read against the new text) and settled.json, with its time from the "
    "clock. It stops if a changed line stands in no named change of the new file, if one of "
    "the 103 named changes before is not as the two readers read it, if the words that a "
    "reader gives do not stand in the text as the record says, if a row of the hours or of "
    "the disk moved, if a fixed sentence of 8.2 changed, or if an entry of the register or "
    "the page for the owner changed.",
]

# What was read and run for the settling of the fourth rulings.
READ_AND_RUN_FOR_THE_SETTLING = [
    "Read whole: the fourth rulings; both readings (in the second builder's also the order it "
    "would follow, its 103 passages, what it found right and what it did not check; in the "
    "other also its verdict, the thirty findings and twelve rulings that it held, the one "
    "change for nothing, its numbers and what it did not check); the text as the two readers "
    "read it, all 2,057 lines; the docstrings and the code of apply.py, hold.py, "
    "make_record.py and record_said.py; the first of the five files of changes, and of the "
    "third file the changes of 8.2 to 9.2; the coordinator's word of 11:34.",
    "Read in parts, none of them closed: three_d/exp2_options/memo/cost.json (its entries, "
    "for what the seconds of a look rest on); final2/apply.json (the entries of the register, "
    "the record of the disk and of how the text is made); final_check_builder/check.json "
    "(four of its words to put instead, to see how the earlier mend had set them).",
    "Ran, all read only or inside final2: sha256sum on the text, on the four files of "
    "rulings, on the coordinator's word and on the two readings; ls, du and wc on the step's "
    "folder; grep on the text; a making of the text in memory from the copy and the 148 named "
    "changes, to see that every old text stands exactly once and that no new line is longer "
    "than 96 characters; then apply.py, apply.py --again, hold.py (timed once), "
    "make_record.py and make_settled.py; diff, also with and without -d on the two texts; a "
    "count of the numbers that stand in the two texts, to see that no seed and no number of a "
    "rule moved; black on make_settled.py.",
    "Not done: nothing of the step was built; no eye was grown; no number of a scan was "
    "drawn; no volume was made; nothing was trained or scored. No closed folder was opened, "
    "listed or searched, and none of the three closed files was opened. No file outside "
    "three_d/exp2/step0/final2 was written or changed.",
    "The tool that writes files refused no file name. The file of the changes, the edits of "
    "the scripts and make_settled.py were written with it; the text, the records and the "
    "differences are written by the scripts, with times from the clock.",
]

TO_FIX = [
    "1. The two readers of ruling 33 read final2/difference.txt (the unified diff against "
    "final/text_of_step_0.md, three lines of context) and final2/changed_passages.md (every "
    "named change with its old words, its new words and what it is for). Both files are made "
    "again and now hold all 148 named changes; the differences are now made with `diff -d -U "
    "3`, the smallest difference. For the reader of ruling 38: "
    "final2/difference_settled.txt (the unified diff against the text that the two readers "
    "read, which is kept in final2/as_the_two_readers_read_it/) and final2/settled.json (the "
    "thirty findings of the two readers, each with its named changes and their old and new "
    "words; the sentences that were followed through; rulings 34 to 38).",
    "2. If a word is to change: change it in a file changes_*.txt of final2 (or add a named "
    "change), then run, each with /opt/vev/bin/python -I -B and in this order, apply.py (it "
    "stops where old words do not stand exactly once; it reads the clock, so the text takes a "
    "new time and a new digest), hold.py (every digest in the text against its file), "
    "make_record.py (the difference, the changed passages and this file) and make_settled.py "
    "(difference_settled.txt and settled.json). apply.py --again makes the text once more "
    "from the copy, the changes and filled_in.json and stops if the bytes differ.",
    "3. To fix the text: run hold.py once more, so that the four files of rulings, the "
    "judged design, the page for the owner and the other files that the text holds by digest "
    "are still as it says. Copy final2/text_of_step_0.md over step0/text_of_step_0.md, byte "
    "for byte (the mended text stands at that place now and stays as "
    "final/mended_text_of_step_0.md). Then write its SHA-256 into "
    "step0/text_of_step_0.sha256, as the last file: 9.1 takes every other file of the folder "
    "that is older than the digest file as written before the step was built, the folders of "
    "the two readers of ruling 33 and what the reader of ruling 38 writes among them.",
    "4. After fixing: the six entries of the register (3.2; seeds_for_the_register here), "
    "with the digest of the fixed text and the commit of the grower. The gate stops without "
    "them. The coordinator's part of ruling 23 (section 13, point 14) starts with the first "
    "sealed file and needs no point of the gate.",
]

NOT_KNOWN = [
    "Whether a call of the second scorer with --cells takes the seconds of a first scan of a "
    "field; nobody has timed one by itself.",
    "The memory of a training that holds 96 volumes: about 1 GB by builder 11's arithmetic, "
    "which I did not work out again; the rehearsal measures it.",
    "What the processes of the step print, and so the size of opened/<name>.out; the 1 to 3 "
    "MB of 10.4 are an estimate.",
    "What a look takes to load the 96 training volumes with their truth for the loss on the "
    "fixed windows, look by look; no row of 10.1 counts it, and nobody has timed it.",
    "Whether the files written before the step add about 4 MB when the text is fixed: the "
    "folder is counted when this record is made, and the reader of ruling 38 writes after it.",
    "Everything that the earlier stages listed as not known and that no finding touched: "
    "whether the Python with PyTorch still stands in its closed folder; whether the second "
    "making of 'the scan could show' runs on a network of the package; whether a network with "
    "every row drawn is read by the frozen maker; whether scan 5 of eye 385001 passes C1.",
]

WHAT_WAS_READ_AND_RUN = [
    "Read whole: the third rulings; both checks (in the builder's also the steps it would "
    "take and what it did not check; in the other also its verdict in words and what it did "
    "not check); the text as the two checks read it; the first and second rulings and the "
    "coordinator's word on the nine points; final/apply.py and final/apply.json.",
    "Read in parts, each by its path and none of them closed: of 3D-1 harness/scores_second.py "
    "(its head, score, shown_by_the_cells and main), harness/scores.py (the bands, the area "
    "under precision and recall, score_volume), harness/evaluate.py (lines 270 to 300), "
    "harness/run_queue.py (how the queue called the second scorer), harness/train.py (lines "
    "300 to 425), harness/places.py (the bounds of the disk, free_gb, the closed places and "
    "the guard), volumes/checks.py (C4), and harness/runs/queue.log (two pairs of lines of the "
    "second scorer; nothing else under runs); the package note (1.2 and 3.3); "
    "memo/cost.json (its first 130 lines); the judged design (the quoted line); "
    "package/contact_a.py (lines 50 to 100); the register's search script.",
    "Ran, all read only or inside final2: sha256sum on the files that the text holds by "
    "digest; the digest command of 2.1 in the frozen instrument's source and, through "
    "hold.py, in the grower's; git --no-optional-locks rev-parse and status in the grower; a "
    "look-up of the version that /opt/vev has installed; ps, nproc, free, df and du; "
    "shutil.disk_usage with the clock; diff; arithmetic; and the three scripts of final2.",
    "Not done: nothing of the step was built; no eye was grown; no number of a scan was "
    "drawn; no volume was made; nothing was trained or scored. No closed folder was opened, "
    "listed or searched, and none of the three closed files was opened. No file outside "
    "three_d/exp2/step0/final2 was written or changed.",
    "The tool that writes files refused no file name. The text, the difference, the changed "
    "passages and this file are written by the scripts of final2 so that they can be made "
    "again and carry times from the clock.",
    "The five entries above are those of the mend after the third rulings. What was read and "
    "run for the fourth rulings (changes_6_the_two_readers.txt) stands in final2/settled.json.",
]
