"""The obligations of the report of stage S of experiment 3D-1: parts A to C.

Each entry: (part, title, kind, sources, asks, in_this_run, where).
A source is (file key, section, words quoted exactly). The builder searches every quote in its file.
"""

from typing import List, Optional, Tuple

Source = Tuple[str, str, str]
Entry = Tuple[str, str, str, List[Source], str, Optional[str], Optional[str]]

A = "A. What was asked, and how far any answer of stage S reaches"
B = "B. The guard 'trained out': the centre of the report"
C = "C. The words of the rows and the sentences that each word carries"

PART_1: List[Entry] = [
    # ------------------------------------------------------------------ A
    (
        A,
        "The whole before the parts",
        "states",
        [
            (
                "TASK",
                "this run writes the report",
                "[a description of the owner is left out] who wants the whole before the parts, in plain words and "
                "short sentences",
            ),
            (
                "TASK",
                "this run writes the report",
                "The report says what was asked, what the fixed rule answers, and how far the answer reaches",
            ),
        ],
        "The report opens with the whole in a few sentences: what was asked; that the fixed rule gave every "
        "row the word 'not decided: not trained out' and why; and that this is a result on simulated volumes "
        "of eight prototype eyes with assumed depth physics. The parts follow.",
        None,
        None,
    ),
    (
        A,
        "The rule was fixed in writing before any training, in three texts that nobody changes",
        "states",
        [
            (
                "P",
                "the head",
                "From now on this file does not change. A later need for a change is an addendum file beside it",
            ),
            (
                "A1",
                "the head",
                "No run of the experiment had been trained when this text was fixed, and no cache of volumes "
                "had been made",
            ),
            (
                "A2",
                "the head",
                "No training of the experiment had run, no cache of volumes had been made and the whole gate "
                "had not run.",
            ),
            ("A2", "the head", "Where this text and one of them differ, this text holds."),
        ],
        "The report says that the rule by which the scores are read was written down before any network was "
        "trained, in a protocol and two addenda with fixed digests, and that the later text holds where they "
        "differ.",
        "The three files had the SHA-256 that their digest files name when this step read them (02:56 UTC on "
        "6 December 2026): 6350e127...df6ba4, be3203b7...b578e, afba01c6...c2007. The protocol was fixed at "
        "02:23 UTC, addendum 1 at 04:02 UTC and addendum 2 at 08:56 UTC on 5 December 2026; the queue was "
        "started at 13:05:20 UTC.",
        "protocol/protocol.sha256, protocol/addendum_1.sha256, protocol/addendum_2.sha256; "
        "harness/runs/queue_start.json -> written",
    ),
    (
        A,
        "The question of stage S",
        "states",
        [
            (
                "P",
                "section 1, 'Question'",
                "Does a small 3D network that was taught the exact lumen and vessel kind of every voxel of "
                "simulated OCTA volumes find them better than rules without learning can, also when the depth "
                "physics of the test volumes is of a form it never saw?",
            )
        ],
        "The report says first, in plain words, what stage S asked. It says it as this question and adds no "
        "question of its own.",
        "Stage S is the simulated half. The second half of the question (real volumes) is stage R, which has "
        "not begun.",
        None,
    ),
    (
        A,
        "What no result of this experiment can show",
        "states",
        [
            (
                "P",
                "section 1, 'What no result can show'",
                "No real volume has a label for its voxels. So no result can show that a voxel which a network "
                "calls lumen under a tail in a real eye is lumen.",
            ),
            ("P", "section 1", 'A pass is "not refuted", never "proven".'),
        ],
        "The report says that no result here, whatever its word, proves anything about the voxels of a real "
        "eye.",
        None,
        None,
    ),
    (
        A,
        "Stage S is simulated on both sides",
        "states",
        [
            (
                "P",
                "section 1",
                "Stage S is simulated on both sides: it says what our volumes teach, not what real scans hold.",
            ),
            ("P", "section 1", "A pass in stage S says nothing about real scans."),
        ],
        "The report says that the result is one on simulated volumes and says nothing yet about real volumes.",
        None,
        None,
    ),
    (
        A,
        "The depth physics is assumed, in training and in the test",
        "states",
        [
            (
                "P",
                "section 1",
                "The depth physics of every volume here (axial shape, tail, grain, noise by depth) is assumed. "
                "The held family is of our own making too.",
            ),
            ("P", "section 2.6", "All four are declared assumptions. None is a device's volume."),
            (
                "P",
                "the head, 'Words'",
                '"Assumed" marks a form or a number that nobody has measured on a clinical device.',
            ),
        ],
        "The report tells what is assumed from what is measured: every form of depth in these volumes is "
        "assumed, the test family too.",
        None,
        None,
    ),
    (
        A,
        "What the ranges of the depth physics were held against",
        "states",
        [
            (
                "A1",
                "the head, 'The rule for every number of Part B'",
                "The measured volume is a custom swept-source research system at 1040 nm, one healthy fovea. "
                "It is not a clinical device.",
            ),
            (
                "A1",
                "the head",
                "Nothing is fitted to them. A range stays a declared assumption that was held against one volume.",
            ),
            ("A1", "section F, 'Not checked'", "Nothing here says what a clinical device does."),
        ],
        "Where the report names the ranges of the depth physics, it says that they are assumptions held "
        "against one raw research volume of one eye, and that this system is no clinical device.",
        None,
        None,
    ),
    (
        A,
        "The eyes are eight prototype networks, and their flow is not solved",
        "states",
        [
            (
                "P",
                "the head, 'Limits that hold for every number below'",
                "The eyes are the eight prototype networks 6001 to 6008, read through `scene.legacy_network`. "
                "They are not the package's networks. Their flow is not solved, so every vessel renders at "
                "full signal and there is no label of speed.",
            ),
            ("CO", "A2", "Every report says so where a number stands."),
        ],
        "The report says, where its numbers stand, that the eyes are eight prototype networks (not the "
        "package's), with flow that is not solved.",
        None,
        None,
    ),
    (
        A,
        "Five eyes to train, one for thresholds, two to test",
        "states",
        [
            ("P", "section 2.1, the table", "scores; read once, after all trainings are done"),
            ("P", "section 2.1, the table", "every threshold of a network and every number of a rule"),
        ],
        "The report gives the split: eyes 6001 to 6005 train, eye 6006 sets every threshold and every number "
        "of a rule, eyes 6007 and 6008 are the test and are read once.",
        None,
        None,
    ),
    (
        A,
        "No picture, array or label of the preset under the notice",
        "must not",
        [
            (
                "P",
                "the head, 'Limits that hold for every number below'",
                "The preset `angiovue_3mm` is under a non-commercial notice of its own: its numbers may be "
                "reported; no picture, array or label rendered with it goes into anything for the owner or the "
                "public.",
            ),
            (
                "CO",
                "A3",
                "No picture, array or label rendered with it goes into anything meant for the owner or for the "
                "public",
            ),
        ],
        "The report holds numbers only: no picture of a volume, no array and no label of this experiment, "
        "because every volume was rendered with that preset.",
        None,
        None,
    ),
    (
        A,
        "Stage S read nothing real, and stage R has not begun",
        "states",
        [
            (
                "P",
                "section 2",
                "Stage S reads nothing real: no picture, array, profile or label of any real data set (A5).",
            ),
            ("P", "section 7", "Stage R starts only after the freeze of section 6."),
        ],
        "The report says that no real data entered stage S and that the stage on real volumes has not begun. "
        "It claims nothing about real OCTA, clinical devices or pre-training on real data.",
        None,
        None,
    ),
    (
        A,
        "K is a reading on about 32 vessels of two eyes",
        "states",
        [
            (
                "P",
                "section 1",
                "K, the score of artery against vein, is a reading on about 32 vessels of two eyes.",
            ),
            (
                "P",
                "section 1",
                "A difference in K says how these vessels were called. It says nothing beyond these two eyes.",
            ),
        ],
        "Wherever the report prints a score of artery against vein, it says on how few vessels it rests.",
        None,
        None,
    ),
    (
        A,
        "The truth of the test eyes was known when the rules were set",
        "states",
        [
            (
                "A1",
                "A.17 (adds to section 11 of the protocol)",
                "The truth of the test eyes 6007 and 6008 was read before any training: when the positive class "
                "was chosen (3.1), for the counts of 3.2 to 3.6, for the gates of R2 (7.3) and by the reader. "
                "The class rule, the bound of U, the size of the runs of K and the number of gate (i) were set "
                "by people who knew these counts.",
            ),
            (
                "A2",
                "6.7 (replaces the last sentence of A.17)",
                "Between 03:19 and 04:02 UTC volumes of them were made and read four times, before any training",
            ),
            (
                "A2",
                "6.7",
                "No threshold, no number of a rule and no training was set from a test eye, and by its "
                "builder's account no value of a score was printed from the trial.",
            ),
        ],
        "The report says, among the limits, that the truth of the two test eyes was known to those who set "
        "the rules, and that volumes of them were made and read four times before any training (the "
        "disclosures have the times).",
        None,
        None,
    ),
    (
        A,
        "What the fixed texts themselves list as not checked",
        "states",
        [
            ("P", "section 5", "The spread of a 3D training is not known."),
            ("P", "section 11, 'Not checked'", "The margins were not tested against a 3D training."),
            ("A2", "section 10, 'Not checked'", "This text as fixed was read by nobody but its writer."),
        ],
        "Where it bears on the reading, the report says what the rule's own texts name as untried: the "
        "margins and the spread of a 3D training were not known when the rule was fixed.",
        None,
        None,
    ),
    (
        A,
        "The class, the scores and the arms, each explained once",
        "states",
        [
            (
                "P",
                "section 3.1",
                "In a draw, a voxel is a class voxel when at least half of its volume is lumen, or when the "
                "centre line of a piece passes through it",
            ),
            ("P", "section 3.4", "U is a score on about a tenth of the class, four fifths of it capillaries."),
            ("P", "section 4.1, the table", "| R | random family, eyes 6001 to 6005 | the main arm |"),
            (
                "TASK",
                "rules for what you write",
                "Plain words, short sentences, no jargon that is not explained once.",
            ),
        ],
        "Before its first table the report says once, in plain words, what a class voxel is, what L, U, K2 "
        "and P measure, and what each arm was trained on (R, N, X, Z, H, R0, the two 2D references) and "
        "what the seven rules are.",
        None,
        None,
    ),
    # ------------------------------------------------------------------ B
    (
        B,
        "What the guard asks, in plain words",
        "states",
        [
            (
                "P",
                "section 4.2, 'Trained out'",
                "Trained out (amendment A10). A difference between two arms after the same number of steps can "
                "be a difference in how far each has come. So every arm from which a difference is read has a "
                "twin: seed 0 again, the same data and the same schedule stretched to 4,000 steps.",
            )
        ],
        "The report explains the guard once in plain words: a network that is still learning cannot be held "
        "against another, because the gap may only be how far each has come; so each arm is trained a second "
        "time with twice the steps.",
        None,
        None,
    ),
    (
        B,
        "The line of the guard",
        "states",
        [
            (
                "P",
                "section 4.2",
                "The line, fixed now, reads the training side only: the lumen loss on a fixed set of 64 windows "
                "of the arm's own training volumes (drawn once with the generator seeded [arm, 99]; no changes "
                "of the values). An arm is trained out at 2,000 steps when the twin's loss on that set is not "
                "below 0.95 times the loss of seed 0.",
            ),
            (
                "A2",
                "1.6",
                'The loss of "trained out" is the mean, over the batches in the order drawn (32 of two windows; '
                "16 of four for a 2D reference), of the lumen loss as the training computes it. A run of 8,000 "
                "steps has the generator [arm, seed, 8000].",
            ),
        ],
        "The report says what the guard measured: the loss on 64 fixed windows of the arm's own training "
        "volumes, after n steps and after 2 n steps, and their ratio. The arm is trained out when the ratio "
        "is 0.95 or more.",
        "The line stands in trained_out.json as 'line': 0.95.",
        "harness/runs/trained_out.json -> line",
    ),
    (
        B,
        "No score of a threshold or test field enters the guard",
        "states",
        [("P", "section 4.2", "No score on a threshold or test field enters this decision.")],
        "The report says that the guard was decided from the training side alone: nothing of eye 6006, 6007 or "
        "6008 enters it.",
        None,
        None,
    ),
    (
        B,
        "Of which arms the guard is asked",
        "states",
        [
            ("P", "section 4.2", "This is asked of R, H, N, Z, X, 2D-V and 2D-P."),
            ("A1", "A.12 (entry 6 of 7.5)", 'R0 is held to "trained out" like every arm (4.2), by its twin.'),
        ],
        "The report names the eight arms that have a twin, with one line on what each arm is.",
        "trained_out.json names all eight under at_2000: R, H, N, Z, X, R0, 2D-V, 2D-P.",
        "harness/runs/trained_out.json -> at_2000",
    ),
    (
        B,
        "What follows where an arm is not trained out at 2,000 steps",
        "states",
        [
            (
                "P",
                "section 4.2",
                "Where an arm of a reading is not trained out, the reading is not given a word from the runs of "
                "2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once, the rule of "
                "section 5 is applied to those, and the report gives both sets of numbers.",
            ),
            (
                "FM",
                "1.4",
                "Where an arm is not trained out at 2,000 steps, every arm of every reading that it enters is "
                "trained again",
            ),
            ("FM", "1.4", "A twin of an arm that was not trained again has no scores."),
        ],
        "The report says which arms were trained again with 4,000 steps on three seeds and why, and that this "
        "was done once.",
        "R, N, Z and X were not trained out at 2,000 steps. R, H, N, Z, X and 2D-V were trained again (each "
        "enters a row with such an arm). R0 and 2D-P were trained out at 2,000 steps and were not trained "
        "again; their twins have no scores.",
        "harness/runs/trained_out.json -> at_2000, at_4000; harness/runs/scores.json -> runs (the names with "
        "_4000)",
    ),
    (
        B,
        "What follows where 4,000 steps were not enough: the word",
        "states",
        [
            (
                "P",
                "section 4.2",
                "A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word "
                'of the reading is "not decided: not trained out".',
            ),
            (
                "P",
                "section 5",
                "Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not.",
            ),
        ],
        "The report says that this is the case that arose: the second twin (8,000 steps) says that 4,000 "
        "steps were not enough for R and for H, so the rule gives the rows that read them no word of pass or "
        "fail.",
        "At 4,000 steps R and H are 'not trained out'; N, Z, X and 2D-V are 'trained out'.",
        "harness/runs/trained_out.json -> at_4000 -> {arm} -> word",
    ),
    (
        B,
        "How the guard gives the word of each row",
        "states",
        [
            (
                "FM",
                "2.5",
                "`read_at_steps` is 4000 where an arm of the row has `not trained out` in `at_2000`, else 2000.",
            ),
            (
                "FM",
                "2.5",
                "Else, where the row is read at 4000 and an arm of the row has `not trained out` in `at_4000`: "
                "`word` is `not decided: not trained out`.",
            ),
        ],
        "The report says why all seven rows have the word: arm R is an arm of every row, and R is not trained "
        "out at 4,000 steps (H as well, in S1 and S2).",
        "Arms of the rows (FORMAT 2.4): S1: R, H. S2: H, R. S2x: R, X. S3: R, Z, X. S4: R, N. S4-K: R, N, "
        "2D-V. S5: R, 2D-V. Each row of making 1 has read_at_steps 4000 and, under trained_out, R at_4000 "
        "'not trained out'.",
        "harness/runs/makings/making_1.json -> {row} -> read_at_steps, trained_out",
    ),
    (
        B,
        "Why the guard was fixed before any training",
        "states",
        [
            (
                "CO",
                "A10",
                "In E35 a comparison of a pre-trained start with training from scratch could not be read, "
                "because the from-scratch arm was not trained out and its best rate differed with the size of "
                "the network.",
            ),
            (
                "CO",
                "A10",
                "'trained out' is asked of EVERY arm from which a difference is read, the pre-trained ones too "
                "(the same arm with twice the steps beside it), at every rate that is read, with the line fixed "
                "now",
            ),
            (
                "P",
                "the head",
                "Nothing was trained when this text was fixed: no training had been started and no volume had "
                "been made.",
            ),
        ],
        "The report says why the guard exists and when it was set: an earlier 2D experiment of the project "
        "could not be read for this very reason, and the line was written down before any network of this "
        "experiment was trained.",
        None,
        None,
    ),
    (
        B,
        "The losses, the ratios and the words of every arm at both steps, beside the line",
        "prints",
        [
            (
                "P",
                "section 10, blank 12",
                '"trained out" for each arm: the two losses and the word',
            ),
            ("P", "section 12.7", "for each arm the two losses on its 64 windows and the word"),
            (
                "FM",
                "1.4",
                "`ENTRY` has `word`: `trained out`, `not trained out` or `not checked` (no record of the run or "
                "of its twin), and beside it `loss_at_2000`, `loss_at_4000` (or `loss_at_4000`, `loss_at_8000`) "
                "and `ratio`.",
            ),
        ],
        "The report prints one table: for every arm at 2,000 steps (eight arms) and at 4,000 steps (six "
        "arms) the two losses, their ratio, the line 0.95, how far the ratio lies from the line, and the "
        "word. This table is the centre of the report.",
        "@TRAINED_OUT_TABLE@",
        "harness/runs/trained_out.json -> at_2000 / at_4000 -> {arm} -> loss_at_2000, loss_at_4000, "
        "loss_at_8000, ratio, word; -> line",
    ),
    (
        B,
        "The ratios are not rounded across the line",
        "must not",
        [
            (
                "TASK",
                "what a report of this experiment must never do",
                "Report a number that is not in the frozen files, or round so that a comparison reads "
                "differently from its test.",
            )
        ],
        "The report gives every ratio with at least four decimals, so that none reads as lying on the line or "
        "on its other side, and so that two ratios that differ do not read as one.",
        "Z at 4,000 steps: 0.9505219084311427 (trained out, 0.0005 above the line). R: 0.9473983504001829 at "
        "2,000 and 0.9474119908786526 at 4,000 (two numbers that agree to four decimals). No ratio lies "
        "within 0.00001 of 0.95.",
        "harness/runs/trained_out.json",
    ),
    (
        B,
        "What the texts said beforehand about the line",
        "states",
        [
            (
                "P",
                "section 11, 'Not checked'",
                '"Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too '
                "strict or too lax for a 3D training is not known.",
            )
        ],
        "The report quotes this sentence as a limit that was written before any training. It does not argue "
        "that the line was too strict or too lax, and it does not soften the word with it.",
        None,
        None,
    ),
    (
        B,
        "The guard gives the scores of both sets of runs no word",
        "must not",
        [
            (
                "TASK",
                "what the reading gave",
                "The texts ask that the report gives the numbers of both sets of runs (2,000 and 4,000 steps): "
                "it gives them, in tables, each under a sentence that says that the guard gives these numbers "
                "no word.",
            ),
            (
                "TASK",
                "what the reading gave",
                "NO SENTENCE of the report or of the summary reads a difference between two arms, or between "
                "an arm and a rule, as a finding, a trend, a hint or as what the word 'would have been'",
            ),
        ],
        "Every table of scores or differences stands under one sentence that says that the guard gives these "
        "numbers no word. No sentence compares two arms, or an arm and a rule, and the arms are not put in an "
        "order by a score.",
        None,
        None,
    ),
    # ------------------------------------------------------------------ C
    (
        C,
        "What each of the seven rows asks, in one plain line",
        "states",
        [
            ("P", "section 5, the table", "S1, truth against rules: R less the best rule, in L and in U"),
            ("P", "section 5, the table", "S2, physics: H less R, in L and in U"),
            ("P", "section 5, the table", "S2x, one physics: R less X, in L and in U"),
            ("A1", "A.9 (replaces the row S3)", "S3, the shortcut: R less Z and X less Z, in L and in U."),
            ("P", "section 5, the table", "S4, the eye model: R less N, in L and in U"),
            ("P", "section 5, the table", "S4-K, wiring: K2 of R less K2 of N."),
            ("A1", "A.10, point 1", "S4-K, depth: K2 of R less K2 of 2D-V, in both forms of 3.6."),
            (
                "A1",
                "A.10, point 1",
                "S5, picture against volume: P of R less the same score of 2D-V, on each of the three 2D "
                "labels and on K2.",
            ),
        ],
        "The report says for each row what it asked, so that the owner sees what stays open. For S4 it says "
        "it without the words 'the eye model' (part F): R beside a network taught on tubes.",
        None,
        None,
    ),
    (
        C,
        "The word of every row, to the letter",
        "states",
        [
            (
                "FM",
                "2.10",
                "| S1, S2, S4, S5 | `pass`, `fail`, `not decided`, `not decided: not trained out`, `trained "
                "out: not checked` |",
            ),
            (
                "TASK",
                "what a report of this experiment must never do",
                "Give a word (pass, fail, not decided, shortcut, anatomy) that the fixed reading did not give, "
                "or soften or sharpen one.",
            ),
        ],
        "The report gives for each of S1, S2, S2x, S3, S4, S4-K and S5 the word 'not decided: not trained "
        "out', exactly so, and no other word anywhere: no pass, no fail, no 'shortcut', no 'anatomy'.",
        "making 1: word and word_on_three_seeds are 'not decided: not trained out' in all seven rows; "
        "word_on_five_seeds is null; cut is 0; read_at_steps is 4000.",
        "harness/runs/makings/making_1.json -> {row} -> word, word_on_three_seeds, word_on_five_seeds",
    ),
    (
        C,
        "Under the guard no key of a row holds a word of the reading",
        "must not",
        [
            (
                "CO",
                "A26, point 14",
                "UNDER A WORD OF THE GUARD 'trained out' NO KEY OF THE ROW HOLDS A WORD OF THE READING",
            ),
            ("CO", "A26, point 14", "A row that is given no word shows no 'pass' anywhere."),
        ],
        "The report shows no 'pass' and no 'fail' anywhere: not for a row, not for a half of S4-K, not for N "
        "with the thresholds of eye 6006.",
        "In making 1 the keys wiring and depth (S4-K) and word_with_thresholds_from_eye_6006 (S4) hold the "
        "guard's word.",
        "harness/runs/makings/making_1.json -> S4-K -> extra -> wiring, depth; S4 -> extra -> "
        "word_with_thresholds_from_eye_6006",
    ),
    (
        C,
        "No summary word of a row under the guard: its differences as numbers only",
        "must not",
        [
            (
                "CO",
                "A26, point 18",
                "the report gives no summary word of a row under the guard, only its differences as numbers",
            ),
            (
                "SI",
                "place 30",
                "For the report: no summary word of a row under the guard, only its differences as numbers.",
            ),
        ],
        "The report prints the differences that the making gives (each d_i, the mean, the standard deviation) "
        "as numbers. It carries none of the keys beside the word that are read from the differences, and no "
        "outcome of a test ('counts', 'stays', 'within') as a word.",
        "Keys of 'extra' that making 1 reads from the differences under the guard, and that the report does "
        "not carry as words: S1 fails_in, nothing_to_learn_in; S2 word_of_the_score; S2x counts_in, "
        "within_in; S3 pass_earned_in, shortcut, z_loss_not_told; S4 depends_on_where_the_threshold_was_set, "
        "tubes_teach_more; S4-K and S5 sign_against_2D-P_differs; S5 passes_on, stays_on.",
        "harness/runs/makings/making_1.json -> {row} -> extra; -> comparisons -> {name} -> d, mean, sd",
    ),
    (
        C,
        "Which sentences the guard's word carries",
        "states",
        [
            (
                "FM",
                "2.9, below the table",
                "The words `trained out: not checked` and `not decided: not trained out` carry only the "
                'sentences marked "always", `2D-P_is_not_trained_out` and the last six.',
            ),
            ("FM", "2.9", "`sentences` holds the names that apply, in this order. The makings write no prose."),
        ],
        "The report carries for each row exactly the sentences that making 1 names for it (27 names in seven "
        "rows, 15 different ones; the twelve entries of this part headed 'Sentence'), each in the words of the fixed text that it stands "
        "for, and no other sentence of the reading.",
        "S1: 4 names. S2: 4. S2x: 2. S3: 4. S4: 6. S4-K: 4. S5: 3.",
        "harness/runs/makings/making_1.json -> {row} -> sentences",
    ),
    (
        C,
        "Whether a sentence applies is held by the two makings alone",
        "states",
        [
            ("CO", "A26, point 21 (d)", "THE ANSWERS BY CONSTRUCTION HOLD NO SENTENCES, and none are added"),
            ("CO", "A26, point 21 (d)", "The report says so where it carries a sentence."),
        ],
        "Where the report carries the sentences of the rows, it says once that the worked answers of the "
        "made-up cases hold no sentences: that a sentence applies rests on the two makings agreeing in every "
        "name, and on the reader who held both against the format.",
        None,
        None,
    ),
    (
        C,
        "Sentence S1.rules_were_set_in_the_held_family (row S1)",
        "beside a word",
        [
            (
                "P",
                "section 5, the table, row S1, 'what follows'",
                "Every sentence about S1 says that the rules' numbers were set in the held family and the "
                "network's thresholds were not.",
            ),
            (
                "P",
                "section 4.2, 'Thresholds'",
                "A network's threshold never sees the held family unless the arm is H; a rule's numbers do. "
                "That still favours the rules, and it is said beside every reading against a rule.",
            ),
        ],
        "Beside S1 the report says that the numbers of the rules were set in the test's own family (on eye "
        "6006) and the thresholds of the networks were not, which favours the rules.",
        "The best rule of all four numbers is rule4, chosen on eye 6006 in the held family.",
        "harness/runs/makings/making_1.json -> S1 -> sentences, extra -> best_rule; "
        "harness/runs/rules/rules.json -> best_rule, field, family",
    ),
    (
        C,
        "Sentence S2.easier_to_pass_than_in_version_2 (row S2)",
        "beside a word",
        [
            (
                "A1",
                "B.7",
                "So S2 is easier to pass than in version 2, and the report says so beside S2.",
            )
        ],
        "Beside S2 the report says that addendum 1 moved the trained tails nearer to the test's, so that S2 "
        "became easier to pass than the first rule had it. It says so although S2 has no pass.",
        None,
        "harness/runs/makings/making_1.json -> S2 -> sentences",
    ),
    (
        C,
        "Sentence S2.rules_were_set_in_the_held_family (row S2)",
        "beside a word",
        [
            ("CO", "A26, point 11", "d4: S2.rules_were_set_in_the_held_family (S2, always)"),
            (
                "P",
                "section 4.2, 'Thresholds'",
                "That still favours the rules, and it is said beside every reading against a rule.",
            ),
        ],
        "Beside S2 the report says the same of the rules as beside S1, because S2 holds arm H against the "
        "best rule.",
        None,
        "harness/runs/makings/making_1.json -> S2 -> sentences",
    ),
    (
        C,
        "Sentence S3.the_stack_as_built_is_not_written (row S3)",
        "beside a word",
        [
            (
                "P",
                "section 5, the table, row S3, 'what follows'",
                "The stack as built is not written in any case: the checks of 2.7 are properties of the data.",
            ),
            (
                "A1",
                "A.9",
                "What follows is as in version 2: the stack as built is not written in any case.",
            ),
        ],
        "Beside S3 the report says that the stack as built (the control family) is not written as a product "
        "whatever the word of S3 is.",
        None,
        "harness/runs/makings/making_1.json -> S3 -> sentences",
    ),
    (
        C,
        "Sentences S4.words_by_the_gate and S4-K.wiring.words_by_the_gate (rows S4 and S4-K)",
        "beside a word",
        [
            (
                "A2",
                "section 3, 'The words'",
                'The report does not use the word "anatomy" for R against N anywhere. Every sentence that '
                'holds R against N (S4, S4-K wiring, and in stage R "from the eye model" and (b2)) names N as '
                '"tubes with x % more (or fewer) class voxels than the eyes", x being the percentage of the '
                "five fields that train N.",
            ),
            (
                "FM",
                "1.7, item 1",
                "A making does not read it and attaches the sentences `S4.words_by_the_gate` and "
                "`S4-K.wiring.words_by_the_gate`; the report takes the word and the percentage from the gate's "
                "file.",
            ),
        ],
        "Beside S4 and beside the wiring half of S4-K the report names arm N by the gate's count and never "
        "by the word 'anatomy' (part F of this list has the numbers and the wording).",
        "The gate says 'not matched'.",
        "gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> fields_are, "
        "the_word_anatomy_may_be_used_for_R_against_N",
    ),
    (
        C,
        "Sentence S4.against_short_random_tubes (row S4)",
        "beside a word",
        [
            (
                "A2",
                "1.1",
                "Beside S4 the report gives the number of tubes of every tube field and the share of them at "
                "30 um, and says that a pass of S4 is a pass against short random tubes.",
            ),
            ("A2", "section 3", "In both cases the sentence of 1.1 on short random tubes stands beside."),
        ],
        "Beside S4 the report gives the number of tubes of each of the six tube fields and the share of them "
        "that are exactly 30 um long, and says that the tubes of arm N are short random tubes. S4 has no "
        "pass; the sentence says what a pass would have been a pass against, and no more.",
        "@TUBES@",
        "gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> "
        "tubes_of_every_tube_field_printed_for_S4 -> fields -> {field} -> tubes, share_of_tubes_at_30_um",
    ),
    (
        C,
        "Sentence S4.arm_N_stays_in_stage_R (row S4)",
        "beside a word",
        [("P", "section 5, the table, row S4, 'what follows'", "Arm N stays in stage R either way.")],
        "Beside S4 the report says that by the fixed text arm N stays an arm of the stage on real volumes "
        "whatever S4 says.",
        None,
        "harness/runs/makings/making_1.json -> S4 -> sentences",
    ),
    (
        C,
        "Sentences S4-K.on_about_32_vessels_of_two_eyes and S5.on_about_32_vessels_of_two_eyes",
        "beside a word",
        [
            (
                "P",
                "section 5, the table, row S4-K, 'what follows'",
                'Every sentence about K says "on about 32 vessels of two eyes" and gives the share of the '
                "largest run.",
            ),
            (
                "CO",
                "A26, point 11",
                "d2: S5.on_about_32_vessels_of_two_eyes (S5, always), and extra of S5 gains runs and "
                "largest_run_share as S4-K has them.",
            ),
        ],
        "Beside S4-K and beside S5 the report says that the score of artery against vein rests on about 32 "
        "vessels of two eyes, and gives the share of the largest run of each kind.",
        "@RUNS@",
        "harness/runs/makings/making_1.json -> S4-K -> extra -> runs, largest_run_share (the same in S5)",
    ),
    (
        C,
        "Sentences S4-K.the_references_see_4.5_times_the_A-scans and S5.the_references_see_4.5_times_the_A-scans",
        "beside a word",
        [
            (
                "A1",
                "A.10, point 3 (adds to 4.3)",
                "A 2D reference is taught with the window and batch of its own harness and sees 4.5 times the "
                "A-scans of a 3D arm a step. This favours the references. Both sides are held to 'trained "
                "out' (4.2), so a difference is not how far each has come; the report says the 4.5 beside S5 "
                "and S4-K.",
            )
        ],
        "Beside S4-K and beside S5 the report says that a 2D reference sees 4.5 times the A-scans of a 3D "
        "arm in every step, which favours the references. It does not repeat the half 'so a difference is not "
        "how far each has come' as if it held here: arm R is not trained out.",
        None,
        "harness/runs/makings/making_1.json -> S4-K -> sentences; S5 -> sentences",
    ),
    (
        C,
        "Sentence U.what_it_is_made_of_and_the_share_of_each_band (rows S1, S2, S2x, S3 and S4)",
        "beside a word",
        [
            (
                "A1",
                "A.13 (adds to 3.6)",
                "Every sentence about U says what it is made of: about a tenth of the class, four fifths of it "
                "capillaries (3.4), and the share of each band.",
            ),
            (
                "FM",
                "1.7, item 7",
                "is the report's, from `U.10_15.positives`, `U.15_25.positives` and `U.25_up.positives` of "
                "`scores.json`; the makings do not give it.",
            ),
        ],
        "Wherever the report prints U (the score under another vessel), it says what U is made of (about a "
        "tenth of the vessel voxels, four fifths of them capillaries) and gives the share of each of the "
        "three bands. The shares are worked by the report from the three counts.",
        "The shares are not in any making; they are not worked out in this list.",
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> U.10_15.positives, U.15_25.positives, "
        "U.25_up.positives",
    ),
    (
        C,
        "Sentence rows_disagree_in_sign (rows S1, S3 and S4)",
        "beside a word",
        [
            (
                "P",
                "section 5, below the table",
                'elsewhere it reads the row "all", and if the rows disagree in sign the report says so in the '
                "same sentence as the reading.",
            ),
            ("CO", "A26, 'What fell or is left'", "rows_disagree_in_sign stays carried under a word of the guard"),
            (
                "FM",
                "2.3",
                '`rows_disagree_in_sign` is `true` where the mean of the row "all" is above 0 and that of '
                '"wide" or "capillary" below 0, or the reverse; a mean of exactly 0 disagrees with nothing',
            ),
        ],
        "Beside S1, S3 and S4 the report says, in the sentence that gives the word, that in the differences "
        "named the rows 'all', 'wide' and 'capillary' do not have one sign. It names the differences where "
        "the making says so and reads nothing from it.",
        "The making gives the key for every difference in L.all and U.all; which of them are true is in the "
        "file and is not listed here.",
        "harness/runs/makings/making_1.json -> {row} -> comparisons -> {name} -> rows_disagree_in_sign, rows",
    ),
    (
        C,
        "Sentence read_at_4000_steps (all seven rows)",
        "beside a word",
        [
            ("FM", "2.9, the table", "| `read_at_4000_steps` | `read_at_steps` is 4000 |"),
            (
                "FM",
                "2.5",
                "At 4000 the comparisons read the runs `{arm}_s{seed}_4000` of every arm of the row.",
            ),
        ],
        "Beside every row the report says that the row was read from the runs of 4,000 steps, and that the "
        "numbers of the runs of 2,000 steps stand beside.",
        "read_at_steps is 4000 in all seven rows.",
        "harness/runs/makings/making_1.json -> {row} -> read_at_steps, comparisons, comparisons_at_2000_steps",
    ),
    (
        C,
        "The sentences that the guard's word does not carry",
        "must not",
        [
            ("FM", "2.9, the table", "| `S1.not_decided.has_not_failed` | S1 `not decided` |"),
            ("FM", "2.9, the table", "| `S2.not_decided.as_fail` | S2 `not decided` |"),
            ("FM", "2.9, the table", "| `S5.not_decided.R1_is_read_as_it_falls` | S5 `not decided` |"),
            ("FM", "2.9, below the table", "A sentence of a pass, a fail or a `not decided` applies by `word`."),
            (
                "SI",
                "place 58",
                "`S2x.X_was_cut` and `S3.X_less_Z_counts.X_was_taught_a_hard_physics` are not carried there",
            ),
        ],
        "The report gives as a sentence of the reading none of the sentences of a pass, of a fail or of a "
        "plain 'not decided': not 'S1 has not failed', not 'as fail', not 'R1 is read as it falls', not 'one "
        "fixed physics does not carry', not 'drawing the physics at random bought nothing', not 'the loss of "
        "Z cannot be told', not 'tubes teach more', not 'depends on where the threshold was set', not '2D-P "
        "was tested in the physics it was taught in'. Making 1 names none of them.",
        "The sentence 2D-P_is_not_trained_out is not named either: 2D-P is 'trained out' at 2,000 steps.",
        "harness/runs/makings/making_1.json -> {row} -> sentences",
    ),
]
