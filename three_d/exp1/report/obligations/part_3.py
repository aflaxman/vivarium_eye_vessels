"""The obligations of the report of stage S of experiment 3D-1: parts H to K."""

from typing import List, Tuple

from part_1 import Entry

H = "H. Where the texts did not decide: the silences"
I = "I. What was not as planned: every item of the disclosures"
J = "J. What the report must never do"
K = "K. What a 'not decided' leaves open, and what follows by the texts"

PART_3: List[Entry] = [
    # ------------------------------------------------------------------ H
    (
        H,
        "The report lists every place where the texts did not decide",
        "prints",
        [
            (
                "A2",
                "section 4, point 4",
                "Where section 5 is silent and the two makers read it differently, both take the harder "
                "reading (the tie rule of the head) before the digests are written, and the report lists "
                "every such place.",
            ),
            (
                "SI",
                "the head, 'In short'",
                "50 places of the records, 12 more from the makers' lists, and 2 that were found when the "
                "reading was fixed.",
            ),
        ],
        "The report lists all 64 places, each in a line or two: what the place is, the readings, and the one "
        "that holds.",
        "The list has 64 places (reading/SILENCES.md, SHA-256 5ac3ca3d...3b16c; fixed.json gives each in "
        "short).",
        "reading/SILENCES.md; reading/fixed.json -> silences_for_the_report -> in_short",
    ),
    (
        H,
        "The tie rule: the harder reading",
        "states",
        [
            (
                "A2",
                "the head, 'How a choice was made'",
                "Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, "
                'S4-K and S5, the words "shortcut" and "anatomy", a gain of R1.',
            )
        ],
        "The report says by which rule a silence was settled: the reading that makes a hoped-for word harder "
        "to earn.",
        None,
        None,
    ),
    (
        H,
        "Who decided the silences, and when",
        "states",
        [
            (
                "SI",
                "the head, 'Who decided'",
                "Amendment A26 of the coordinator (`COORDINATOR.md`, 24 points, written between 13:55 and "
                "19:09 UTC on 5 December 2026) decided the places, before the reading was fixed and before any "
                "score of a test eye existed.",
            )
        ],
        "The report says that the coordinator decided the places in writing, before the reading was fixed "
        "and before any score of a test eye existed.",
        None,
        "COORDINATOR.md, A26 (24 points)",
    ),
    (
        H,
        "Where the two makers had first read differently, and where they still part",
        "states",
        [
            (
                "SI",
                "the head, 'In short'",
                "In 11 places of the records the two makers had first read differently (11, 27, 29, 31, 32, "
                "38, 42, 43, 44, 46, 50). In 3 places both had first taken the same reading and it was not the "
                "harder one (28, 35, 45); A26 turned all three. In one place the two makings still part (50); "
                "it cannot arise under the harness. Three places are no silences: the text decides (3, 17, 20; "
                "and 6 (a)).",
            ),
            ("SI", "place 50", "The two makings part here and stay as they are"),
            ("SI", "places 48, 49 and 50", "NOT DECIDED BY A26."),
        ],
        "The report gives these counts: 11 places first read differently, 3 where both first took the easier "
        "reading and were turned, 3 that the amendment does not decide (48, 49, 50), 1 where the makings "
        "still part (50), and says of the last that no record of the queue and no run under the harness can "
        "reach it.",
        None,
        "reading/SILENCES.md, the head and places 48 to 50",
    ),
    (
        H,
        "A making that ends without a reading",
        "states",
        [
            (
                "CO",
                "A26, point 24 (c)",
                "'An exit code that is not 0' of point 19 (d) does not hold in that one state; the report says "
                "so.",
            ),
            (
                "SI",
                "place 47",
                "FOR THE REPORT, as A26 (24 (c)) asks: a making that ends with 0 and without a reading has not "
                "read; the harness refuses a making that wrote no file whatever its exit code; the frozen "
                "helper does neither.",
            ),
        ],
        "The report says, with the silences, that a making could end with exit code 0 and without a reading "
        "in one state that the frozen helper cannot bring about, and that the harness refuses a making that "
        "wrote no file. It says that this did not arise: both makings wrote their file.",
        "Both makings ended and wrote a file of 69,644 bytes; print_scores.py ended with exit code 0.",
        "harness/runs/makings/making_1.json, making_2.json; report_printed_0248.exit",
    ),
    (
        H,
        "A row whose helper fails in a call",
        "states",
        [
            (
                "SI",
                "place 57",
                'FOR THE REPORT (A26 (23)): that row has no word with the sentence "a record has a form that '
                'the harness does not write", though the record is as the harness writes it; the frozen helper '
                "cannot do this but where the machine fails.",
            )
        ],
        "The report says, with the silences, that this state did not arise: every row of making 1 has a word "
        "and none has the key not_read_because.",
        "All seven rows of making 1 have the key word; none has not_read_because.",
        "harness/runs/makings/making_1.json -> {row}",
    ),
    (
        H,
        "Which scorer the reading reads",
        "states",
        [
            ("FM", "1.1, below the table", "A reading reads the harness's scorer (`scores.json`), not the second scorer's file (SILENCES 1)."),
            ("SI", "place 1", "(b) is the harder one, stands in no text and is not built (A26 (7))."),
        ],
        "The report says that the words were read from the harness's scorer alone, and that the harder way "
        "(a test must hold by the numbers of both scorers) stands in no text and was not built; the list of "
        "differences at an edge is what stands in its place.",
        None,
        "reading/SILENCES.md, place 1",
    ),
    # ------------------------------------------------------------------ I
    (
        I,
        "Every item, in one or two plain sentences, the gravest first",
        "states",
        [
            ("DI", "the head", "A list for the report of the experiment. Items are added, none is rewritten."),
            (
                "TASK",
                "what a report of this experiment must never do",
                "Hide a departure: every item of DISCLOSURES.md is in the report, each in one or two plain "
                "sentences, the gravest first.",
            ),
        ],
        "The report has a section on what was not as planned that holds all 25 items, none left out and "
        "none softened, ordered by how grave each is.",
        "DISCLOSURES.md has 25 items (SHA-256 61a22e97...c4aa2, as read at 02:55 UTC on 6 December 2026).",
        "DISCLOSURES.md",
    ),
    (
        I,
        "What the report says of the trial on a test eye",
        "states",
        [
            (
                "A2",
                "section 7, 'What the report says'",
                "What the report says, in its section on what was not as planned: the sentences above; that "
                "the outputs are kept (`harness/runs_trial`, `harness/rules_trial.log`, "
                "`harness/kept_for_the_record`) and were opened for neither addendum and by no gate; that the "
                "scoring files were changed after 03:58 UTC for the reasons listed in H, parts 0a and F, and "
                "by this addendum; and that no copy of them as they stood at 03:58 UTC exists, so \"no change "
                'follows a number of the trial" rests on their builder\'s word and on the reasons given. It '
                'does not say "opened by nobody" for 03:58 to 04:05 UTC.',
            ),
            (
                "CO",
                "A14, point 2",
                "they are kept as they are, for the record, and named in the report",
            ),
        ],
        "The report tells the trial of 03:58 UTC on 5 December as addendum 2 words it: what was run, what "
        "its builder printed from the outputs until 04:05 UTC, that the outputs are kept and were opened by "
        "no gate, and that 'no change follows a number of the trial' rests on the builder's word. It does not "
        "say that the outputs were opened by nobody.",
        None,
        "protocol/addendum_2.md, section 7; DISCLOSURES.md, items 1, 5, 9 and 12",
    ),
]

_ITEMS: List[Tuple[int, str, str]] = [
    (
        1,
        "The test eyes were read once in a trial, before the trainings",
        "Before any training the builder of the scoring code tried it on one scan of test eye 6007, with a "
        "network of 20 steps and with the rules. The rule reads the test eyes once, after all trainings; "
        "every later trial on them was forbidden at 04:07 UTC.",
    ),
    (
        2,
        "A wording fault in addendum 1",
        "Two numbers of addendum 1 on the weight of a tail hold for a part of the range only. No range and no "
        "rule depends on the sentence.",
    ),
    (
        3,
        "The first nine findings of the protocol's first reader reached its author late",
        "A hand-over cut the first reader's text, so the protocol answers findings 1 to 8 and addendum 1 "
        "answers 8 to 17. Both were fixed before any training.",
    ),
    (
        4,
        "The harness and the volume maker were built from version 2",
        "The code was built from the protocol and brought to addendum 1 by a second pass.",
    ),
    (
        5,
        "Item 1 said too much",
        "Item 1 said that nobody opened the outputs of the trial. Between 03:58 and 04:05 UTC their builder "
        "printed thresholds, names, chosen numbers, times and loads from them; by its account no value of a "
        "score.",
    ),
    (
        6,
        "Trainings run at nice 5, where the protocol says nice 15",
        "The trainings ran at another priority on the shared machine than the protocol names. No result "
        "depends on it.",
    ),
    (
        7,
        "The bound on the experiment's disk space was raised from 0.5 GB to 1.0 GB",
        "The room for the experiment was doubled, because the volumes, answers and weights need 500 to 620 "
        "MB. Nothing was dropped.",
    ),
    (
        8,
        "Item 4 was written ahead of the fact",
        "When item 4 was written the volume maker had not yet been brought to addendum 1. The first gate "
        "said so and the trainings did not start then.",
    ),
    (
        9,
        "That no change to the four scoring files after 03:58 UTC follows a number of the trial rests on "
        "their builder's word",
        "No copy of the four scoring files as they were at the time of the trial exists. That no later "
        "change follows a number of the trial rests on their builder's word and listed reasons.",
    ),
    (
        10,
        "A second wording fault in addendum 1",
        "A count that addendum 1 gives as 1.38 is 1.328 by its own rule. No range and no bound depends on it.",
    ),
    (
        11,
        "An amendment of the coordinator was taken back within the hour",
        "The coordinator asked for a change of a check on the noise and took the request back within the "
        "hour, when the maker showed that the text had a reason. Nothing was changed and no training volume "
        "existed.",
    ),
    (
        12,
        "Three more reads of the test eyes before the rule of 04:07 UTC, none of them a score of a method",
        "Before 04:07 UTC on 5 December volumes of the test eyes were made and read three more times, for "
        "checks and for the inputs of the trial. None was a score of a method; since then no trial, check or "
        "timing has read a test eye.",
    ),
    (
        13,
        "Two checks on the control family were shaped with numbers of the test eyes in view",
        "Two checks that the control family must fail were worded with numbers of the test eyes in view. No "
        "threshold, no number of a rule, no range of a trained family and no training was set from a test "
        "eye.",
    ),
    (
        14,
        "The few volumes for building were made again after addendum 2",
        "Fourteen small volumes for building (no test eye) were made again, though the step's task said that "
        "no volumes are made, because their maker's digest had changed.",
    ),
    (
        15,
        "A hand-run of the scoring command of the test eyes was planned by the second gate and stopped "
        "before it ran",
        "The second gate planned to run the scoring command of the test eyes by hand, to see it refused, and "
        "stopped before it ran. The command never ran.",
    ),
    (
        16,
        "The check of the last build made two volumes of the threshold eye for its trial",
        "A check made two volumes of the threshold eye 6006 in its own folder for a trial. No test eye was "
        "touched.",
    ),
    (
        17,
        "At the start of the queue the coordinator looked into the queue's folder directly",
        "Right after the start the coordinator listed the names in the queue's folder and read two lines of "
        "its log, against the rule to look through one command only. No record and no score was opened.",
    ),
    (
        18,
        "The coordinator's check before the start ran twice",
        "A check before the start that was to run once ran twice, the second time with counts and a planted "
        "fault, because the first print could not tell agreement from two missing numbers. Neither prints a "
        "score.",
    ),
    (
        19,
        "Step 11 as it was built and gated could not give five seeds to some rows",
        "The second try with two more seeds was built so that some rows could never have got their runs. "
        "Two builds, two readings and two gates did not see it; it was found before any score existed and "
        "mended in a copy.",
    ),
    (
        20,
        "The format of the reading was amended after the two makers had begun",
        "The written format of the reading was amended after the two makers had begun from it: readers found "
        "four places where a hoped-for word could be earned too easily. All four were closed before any "
        "score existed.",
    ),
    (
        21,
        "A restart cut two of the checks in mid-work, and A26 grew while the makings were brought to it",
        "A restart of the session cut two checks in mid-work; each was begun again. The amendment on the "
        "silences grew from twelve points to twenty while the makings were brought to it. No score existed "
        "then.",
    ),
    (
        22,
        "The mend of step 11 is fixed by digest; its tests do not notice three planted faults",
        "The mend of step 11 was fixed by digest before any score of a test eye existed. Its tests do not "
        "notice three of five faults that a check planted; the mend itself has none of them, by reading and "
        "by wide checks.",
    ),
    (
        23,
        "When the two makings of the reading count as done was decided after four rounds of comparison",
        "The rule for when the two makings count as done was written after four rounds of comparison, each "
        "of which had found a finer place where the two parted that no record of the queue can reach.",
    ),
    (
        24,
        "One function of the two makings of the reading came out alike to its names, and the two makers are "
        "less apart than two people would be",
        "One function is alike in both makings down to its names, and both makings were written from one "
        "task text and the same documents: their agreement is weaker evidence than that of two people who "
        "work apart.",
    ),
    (
        25,
        "On the real record the two makings of the reading wrote the same bytes",
        "On the real record the two makings wrote the same bytes. That shows that both do what the written "
        "format says; it does not show by itself that the format reads the fixed texts rightly.",
    ),
]

for _number, _title, _gist in _ITEMS:
    PART_3.append(
        (
            I,
            "Item %d of the disclosures" % _number,
            "states",
            [("DI", "item %d, its heading" % _number, _title)],
            "The report holds this item in one or two plain sentences. In short: " + _gist,
            None,
            "DISCLOSURES.md, item %d" % _number,
        )
    )

PART_3 += [
    # ------------------------------------------------------------------ J
    (
        J,
        "No word that the fixed reading did not give",
        "must not",
        [
            (
                "TASK",
                "what a report of this experiment must never do",
                "The words are those of making 1, to the letter, with the sentences that FORMAT.md 2.9 names "
                "for them, and each sentence is quoted from the fixed text that it stands for.",
            )
        ],
        "The report has no pass and no fail to tell. It does not write 'not decided' short for 'not decided: "
        "not trained out', and it does not call the word a failure of the networks or of the experiment.",
        None,
        None,
    ),
    (
        J,
        "No difference read as a finding",
        "must not",
        [
            (
                "TASK",
                "what the reading gave",
                "not 'R was ahead of N', not 'the networks beat the rules', not 'the pattern suggests', not "
                "'as expected'",
            ),
            (
                "TASK",
                "what the reading gave",
                "A reader who wants to compare can read the tables; the report does not do it for them, and it "
                "does not order the arms by a score.",
            ),
        ],
        "No sentence of the report or of its summary says which arm, rule or reference scored higher, what "
        "a word 'would have been', or what the numbers suggest. Tables keep one fixed order of the arms that "
        "is no order by score.",
        None,
        None,
    ),
    (
        J,
        "Every number traced to a file and a key",
        "must not",
        [
            (
                "TASK",
                "what a report of this experiment must never do",
                "Every number in the report can be traced to a file and a key.",
            ),
            ("TASK", "rules for what you write", "Invent nothing. Tell what is measured from what is assumed and from what is suggested."),
        ],
        "The report gives no number that is not in a frozen file or in a fixed text, and names the file and "
        "the key for each table. Where something is not known, it says that it is not known.",
        None,
        None,
    ),
    (
        J,
        "Nothing about real OCTA, clinical devices or pre-training on real data",
        "must not",
        [
            (
                "TASK",
                "what a report of this experiment must never do",
                "Claim anything about real OCTA, about clinical devices or about pre-training on real data. "
                "Stage R (real volumes) has not begun.",
            )
        ],
        "The report claims nothing beyond simulated volumes of eight prototype eyes with assumed depth "
        "physics.",
        None,
        None,
    ),
    (
        J,
        "No next experiment designed",
        "must not",
        [
            (
                "TASK",
                "what the reading gave",
                "The report does NOT design a next experiment: where the texts are silent on what follows, it "
                "says that they are silent, and leaves the choice to the owner.",
            )
        ],
        "The report proposes no further training, no other line, no other number of steps and no new arm. "
        "It says where the texts are silent.",
        None,
        None,
    ),
    (
        J,
        "No word about how the work was organised",
        "must not",
        [
            (
                "TASK",
                "rules for what you write",
                "No word about how the work was organised goes into the report: no 'agent', no 'workflow', no "
                "name of an AI product.",
            )
        ],
        "The report speaks of 'a second reader', 'a maker of the reading' and 'the coordinator', in plain "
        "words and short sentences, and explains each term of the experiment once.",
        None,
        None,
    ),
    # ------------------------------------------------------------------ K
    (
        K,
        "What the word leaves open",
        "states",
        [
            (
                "P",
                "section 4.2",
                'if it was not, the word of the reading is "not decided: not trained out"',
            ),
            (
                "P",
                "section 7.4",
                "In simulation: S1 fails. If S2 fails the expectation is not refuted. If none of these happens "
                "the expectation is not refuted; it is not proven (section 1).",
            ),
        ],
        "The report says that the question of stage S is open for all seven rows: the rule gave no pass and "
        "no fail. The one refutation that stage S could give (S1 fails) was not given, and nothing was shown "
        "either: the guard gave S1 no word at all.",
        None,
        None,
    ),
    (
        K,
        "The defaults of the plan: which volume may be written",
        "states",
        [
            (
                "P",
                "section 5, the last paragraph",
                "The owner has answered none of the plan's ten questions yet, so its defaults hold: the truth "
                "is written now; a signal volume only once the checks of 2.7 pass and stage S has not failed "
                "S1; the stack as built never; OCTA-500 stays out of every fit.",
            )
        ],
        "The report quotes the defaults: the truth volume is written whatever the words are; the stack as "
        "built is never written; nothing of the real data set enters a fit.",
        "The gate's checks of 2.7 on eye 6006 passed (gate/report.md: 'pass: 8 C1 to C5 on eye 6006').",
        "gate/report.md; gate/gate.json -> steps -> '8 C1 to C5 on eye 6006' -> passes",
    ),
    (
        K,
        "The signal volume: what S1 and S2 would have had to say",
        "states",
        [
            (
                "P",
                "section 5, the table, row S1, 'what follows'",
                "Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold.",
            ),
            (
                "P",
                "section 5, the table, row S1, 'what follows'",
                "Not decided: S1 has not failed, so by step 9 of the plan a signal volume may still be written "
                "if S2 passes and the checks hold; its README then says that stage S did not show that it "
                "teaches more than a rule.",
            ),
            (
                "P",
                "section 5, the table, row S2, 'what follows'",
                "Pass: a volume with random physics may be written. Fail: the expectation is not refuted, but "
                "no volume with one fixed physics may be written, and the signal volume waits for "
                "measurements (step 8 of the plan). Not decided: as fail.",
            ),
        ],
        "The report quotes these cells and says what holds under any reading of them: S2 has no pass, so "
        "the leave that a pass of S2 gives (a volume with random physics) was not earned, and the condition "
        "'if S2 passes' in both cells of S1 is not met. It sets this beside the sentence of defaults (the entry "
        "before), which names two conditions only, says that the texts do not settle it for the guard's word, "
        "and leaves the choice to the owner.",
        "No row of making 1 has a pass.",
        "harness/runs/makings/making_1.json -> S1, S2 -> word",
    ),
    (
        K,
        "The texts give the guard's word no sentence of its own on what follows",
        "states",
        [
            ("FM", "2.9, the table", "| `S1.not_decided.has_not_failed` | S1 `not decided` |"),
            ("FM", "2.9, the table", "| `S2.not_decided.as_fail` | S2 `not decided` |"),
            (
                "FM",
                "2.10",
                "| S2x | `no pass and no fail`, `not decided: not trained out`, `trained out: not checked` |",
            ),
        ],
        "The report says that the sentences 'S1 has not failed', 'as fail' and 'R1 is read as it falls' "
        "belong to the plain word 'not decided' and were not given for the guard's word; whether they hold "
        "for it the texts do not say. It leaves that to the owner.",
        "Making 1 names none of the three sentences.",
        "harness/runs/makings/making_1.json -> S1, S2, S5 -> sentences",
    ),
    (
        K,
        "No further training is named by the texts",
        "states",
        [
            (
                "P",
                "section 6, 'Queue'",
                "(7b) Where an arm is not trained out: three seeds with 4,000 steps of both arms of every "
                "reading it enters, and the twin with 8,000 steps (4.2).",
            ),
            ("P", "section 4.2", "both of its arms are trained with 4,000 steps on three seeds, once"),
            ("P", "section 6, 'Cut first'", "Never done: fewer steps or a smaller window for some arms only."),
        ],
        "The report says that the fixed texts end here for stage S: they name one second training with "
        "twice the steps, once, and one twin of 8,000 steps, and nothing after the word 'not decided: not "
        "trained out'. What is done next is the owner's choice.",
        None,
        None,
    ),
    (
        K,
        "What the texts say of S4-K and S5 for the reading of real labels",
        "states",
        [
            (
                "P",
                "section 5, the table, row S4-K, 'what follows'",
                "Decides how R1 on arteries and veins may be read: without a cue in simulation, a gain there "
                "is not expected.",
            ),
            (
                "P",
                "section 5, the table, row S5, 'what follows'",
                "Not decided: stage S did not show whether a projection can show what a volume adds; R1 is "
                "read as it falls, with that sentence beside it.",
            ),
        ],
        "The report says that stage S did not decide how the first reading on real labels (R1) may be read: "
        "S4-K and S5 have no word. It quotes what a word would have decided and gives no such word.",
        None,
        None,
    ),
    (
        K,
        "Stage R: what the texts fix, and where they are silent",
        "states",
        [
            (
                "P",
                "section 6",
                "Frozen before any real volume is read: the weights of every run, the answers of every run on "
                "the threshold and test volumes (packed bits), every threshold, every score.",
            ),
            (
                "P",
                "section 7.2",
                "Thresholds are those frozen in stage S; no real label is used before scoring, except in R3.",
            ),
            (
                "A1",
                "A.12 (entry 6 of 7.5)",
                "If it is not trained out, its three seeds are trained with 4,000 steps and a twin with 8,000 "
                "(queue, step 7b), and stage R reads those weights.",
            ),
        ],
        "The report says what the texts fix for the stage on real volumes (it starts only after the freeze; "
        "it reads the frozen weights and thresholds) and where they are silent: they say which weights of R0 "
        "that stage reads and do not say it for R, and the guard 'no word from arms that were not trained "
        "out' holds for every reading. It does not say that stage R may or may not start.",
        "The freeze stands (2026-12-06T02:41:14Z). R0 is 'trained out' at 2,000 steps (ratio "
        "0.9564002540322809); R is not, at 2,000 and at 4,000 steps.",
        "harness/runs/freeze.json -> written, queue_ended; harness/runs/trained_out.json",
    ),
]
