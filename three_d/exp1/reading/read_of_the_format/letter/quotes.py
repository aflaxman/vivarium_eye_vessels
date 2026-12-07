"""The sentences of the fixed texts, of the coordinator's file, of the harness's list of
departures and of the format that the read by the letter quotes. Each is held against its
file, word for word, by ``write_the_letter.py`` before anything is written: line breaks,
the marks of a quoted block and of bold type are the only things left out."""

from __future__ import annotations

EXP = "three_d/exp1"
FILES = {
    "protocol": f"{EXP}/protocol/protocol.md",
    "addendum 1": f"{EXP}/protocol/addendum_1.md",
    "addendum 2": f"{EXP}/protocol/addendum_2.md",
    "coordinator": f"{EXP}/COORDINATOR.md",
    "departures": f"{EXP}/harness/DEPARTURES.md",
    "FORMAT": f"{EXP}/reading/records/FORMAT.md",
    "SILENCES": f"{EXP}/reading/records/SILENCES.md",
}

# key: (file, section, the words)
QUOTES: dict[str, tuple[str, str, str]] = {
    "P5.d": (
        "protocol",
        "5",
        "For two arms and a score, d_i is the score of seed i of the first less the score of "
        "seed i of the second (against a rule: less the rule's score). With n seeds, mean and "
        "standard deviation (n - 1) of the d_i:",
    ),
    "P5.counts": (
        "protocol",
        "5",
        "Counts at +m: every d_i is above 0, the mean is above m, and the mean is above twice "
        'the standard deviation. "Counts at -m" is the same with the signs turned.',
    ),
    "P5.stays": (
        "protocol",
        "5",
        "Stays at or below b: every d_i is at or below b, and the mean plus twice the standard "
        "deviation is at or below b.",
    ),
    "P5.within": (
        "protocol",
        "5",
        '"Within b of 0": every d_i lies between -b and +b, and the size of the mean plus twice '
        "the standard deviation is at or below b.",
    ),
    "P5.nd": ("protocol", "5", "Not decided: anything else."),
    "P5.earned": (
        "protocol",
        "5",
        "A pass and a fail are both words that have to be earned.",
    ),
    "P5.seeds": (
        "protocol",
        "5",
        "seeds 3 and 4 are trained for the two arms of that reading, once, and the same tests "
        "are applied to the five d_i. If it is still not decided, that is the result, and the "
        "report prints the mean and the spread. No margin is moved after a score is seen. No "
        "third round.",
    ),
    "P5.margins": ("protocol", "5", "0.02 and 0.05 are the plan's."),
    "P5.no": (
        "protocol",
        "5",
        'Beside every "stays at or below", every "within" and every "not decided" the report '
        'prints the smallest true difference that the test "counts" would have caught nine '
        "times in ten at the spread that was measured.",
    ),
    "P5.power": (
        "protocol",
        "5",
        "`protocol/power_of_the_rule.py`, function `caught_nine_in_ten(spread, margin, n)`",
    ),
    "P5.g1": ("protocol", "5", "(1) Trained out (4.2): no word from arms that were not."),
    "P5.g2": (
        "protocol",
        "5",
        "(2) The largest vessel: a difference in K counts only when it also counts with the "
        "largest run of each kind left out of each eye (3.6).",
    ),
    "P5.g3": (
        "protocol",
        "5",
        '(3) The rows: every reading of L and U is given for the row "all" and beside it for '
        'the rows "wide" and "capillary" with their recall; where a test names the capillary '
        "row, that row has to pass it too.",
    ),
    "P5.S1.reading": (
        "protocol",
        "5, table, row S1",
        'S1, truth against rules: R less the best rule, in L and in U, each in the row "all" '
        'and in the row "capillary"',
    ),
    "P5.S1.pass": ("protocol", "5, table, row S1, pass", "all four count at +0.05"),
    "P5.S1.fail": (
        "protocol",
        "5, table, row S1, fail",
        'in the row "all" of L, or of U, the difference stays at or below +0.02, and in that '
        "score H less the best rule counts at +0.05 (there was something to learn)",
    ),
    "P5.S1.nd": (
        "protocol",
        "5, table, row S1, not decided",
        'anything else. Where the row "all" of a score stays at or below +0.02 and H does not '
        'count there, the report says "the held family leaves nothing to learn in this score"',
    ),
    "P5.S1.follows.pass": (
        "protocol",
        "5, table, row S1, what follows",
        "Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold.",
    ),
    "P5.S1.follows.fail": (
        "protocol",
        "5, table, row S1, what follows",
        "Fail: in that score a network trained on our random physics finds no more than a rule "
        "can read, where a network trained on the test's own physics does; no signal volume is "
        "written; the truth still is.",
    ),
    "P5.S1.follows.nd": (
        "protocol",
        "5, table, row S1, what follows",
        "Not decided: S1 has not failed, so by step 9 of the plan a signal volume may still be "
        "written if S2 passes and the checks hold; its README then says that stage S did not "
        "show that it teaches more than a rule.",
    ),
    "P5.S1.every": (
        "protocol",
        "5, table, row S1, what follows",
        "Every sentence about S1 says that the rules' numbers were set in the held family and "
        "the network's thresholds were not.",
    ),
    "P5.S2.reading": (
        "protocol",
        "5, table, row S2",
        'S2, physics: H less R, in L and in U (row "all"; the capillary row beside)',
    ),
    "P5.S2.pass": (
        "protocol",
        "5, table, row S2, pass",
        "both stay at or below 0.05, and in both H less the best rule counts at +0.05 (H is a "
        "ceiling worth the name)",
    ),
    "P5.S2.fail": ("protocol", "5, table, row S2, fail", "either counts at +0.05"),
    "P5.S2.nd": (
        "protocol",
        "5, table, row S2, not decided",
        "anything else; where H is no ceiling in a score, the word for that score is "
        '"not read: H is no ceiling"',
    ),
    "P5.S2.follows": (
        "protocol",
        "5, table, row S2, what follows",
        "Pass: a volume with random physics may be written. Fail: the expectation is not "
        "refuted, but no volume with one fixed physics may be written, and the signal volume "
        "waits for measurements (step 8 of the plan). Not decided: as fail.",
    ),
    "P5.S2x.reading": (
        "protocol",
        "5, table, row S2x",
        "S2x, one physics: R less X, in L and in U",
    ),
    "P5.S2x.none": ("protocol", "5, table, row S2x", "(no pass or fail)"),
    "P5.S2x.follows": (
        "protocol",
        "5, table, row S2x, what follows",
        "Counts at +0.05 in either: one fixed physics does not carry to another form, said in "
        "the report. Both within 0.02 of 0: drawing the physics at random bought nothing here.",
    ),
    "P5.S3.follows": (
        "protocol",
        "5, table, row S3, what follows",
        "The stack as built is not written in any case: the checks of 2.7 are properties of "
        "the data.",
    ),
    "P5.S4.reading": (
        "protocol",
        "5, table, row S4",
        "S4, the eye model: R less N, in L and in U",
    ),
    "P5.S4.pass": (
        "protocol",
        "5, table, row S4, pass",
        "either counts at +0.02: the eye model helps to find lumen",
    ),
    "P5.S4.fail": (
        "protocol",
        "5, table, row S4, fail",
        "both within 0.02 of 0: the eye model is not needed to find lumen, as in 2D",
    ),
    "P5.S4.nd": (
        "protocol",
        "5, table, row S4, not decided",
        "anything else; if N counts above R, the report says that tubes teach more",
    ),
    "P5.S4.follows": (
        "protocol",
        "5, table, row S4, what follows",
        'Said with the words of 2.8: "the eye model" is wiring, pit, zone and bending layers '
        'together, and the word "anatomy" is used only if the fields are matched. Beside it '
        "stand N with thresholds from eye 6006 and the score without a threshold (4.2). Arm N "
        "stays in stage R either way.",
    ),
    "P5.S4K.reading": (
        "protocol",
        "5, table, row S4-K",
        "S4-K, wiring: K2 of R less K2 of N.",
    ),
    "P5.S4K.forms": (
        "protocol",
        "5, table, row S4-K",
        "Each in both forms of 3.6 (all vessels; without the largest of each kind)",
    ),
    "P5.S4K.pass": (
        "protocol",
        "5, table, row S4-K, pass",
        "wiring: counts at +0.05 in both forms: the simulated wiring carries a cue for artery "
        "and vein.",
    ),
    "P5.S4K.fail": (
        "protocol",
        "5, table, row S4-K, fail",
        "wiring: stays at or below +0.02 in both forms: no cue beyond calibre and depth.",
    ),
    "P5.S4K.every": (
        "protocol",
        "5, table, row S4-K, what follows",
        'Every sentence about K says "on about 32 vessels of two eyes" and gives the share of '
        "the largest run.",
    ),
    "P5.S5.follows": (
        "protocol",
        "5, table, row S5, what follows",
        "Pass: on that label a projection can show what a volume adds, and R1 on it is a test "
        "of gain. Fail: projections cannot show what a volume adds; the projections of stage R "
        "can only show that depth does no harm. Not decided: stage S did not show whether a "
        "projection can show what a volume adds; R1 is read as it falls, with that sentence "
        "beside it.",
    ),
    "P5.rows": (
        "protocol",
        "5, after the table",
        "Where the table names the capillary row, the test reads it too; elsewhere it reads "
        'the row "all", and if the rows disagree in sign the report says so in the same '
        "sentence as the reading.",
    ),
    "P42.out": (
        "protocol",
        "4.2",
        "Where an arm of a reading is not trained out, the reading is not given a word from "
        "the runs of 2,000 steps: both of its arms are trained with 4,000 steps on three "
        "seeds, once, the rule of section 5 is applied to those, and the report gives both "
        "sets of numbers. A twin with 8,000 steps of seed 0 then says whether 4,000 was "
        'enough; if it was not, the word of the reading is "not decided: not trained out".',
    ),
    "P42.asked": ("protocol", "4.2", "This is asked of R, H, N, Z, X, 2D-V and 2D-P."),
    "P42.N": (
        "protocol",
        "4.2",
        "The rule of section 5 reads N with the thresholds of tube field 7006. Beside it the "
        "report gives N with thresholds set on eye 6006 in the random family, and the score "
        "without a threshold (3.6) for R and for N. If a reading of R against N holds with the "
        "first thresholds and not with the second, the report says in the same sentence that "
        "it depends on where the threshold was set.",
    ),
    "P42.rules": (
        "protocol",
        "4.2",
        "That still favours the rules, and it is said beside every reading against a rule.",
    ),
    "P44.best": (
        "protocol",
        "4.4",
        "The best rule for each number is the one with the highest score on eye 6006. No test "
        "eye chooses anything.",
    ),
    "P36.K": (
        "protocol",
        "3.6",
        "A difference in K counts only when it counts in both forms (section 5). Beside every "
        "K stands the share of its voxels that the largest run of each kind holds.",
    ),
    "P36.run": (
        "protocol",
        "3.6",
        "The score of a run is the mean over the 12 main test volumes of the score of each "
        "volume.",
    ),
    "P6.twin": (
        "protocol",
        "6",
        'A reading whose arm has no twin says "trained out: not checked" and is given no word.',
    ),
    "P6.X": ("protocol", "6", "arm X (it has no pass or fail)"),
    "P6.cuts": (
        "protocol",
        "6",
        'seeds 1 and 2 of Z (S3 is then "not decided"); seeds 1 and 2 of N (S4 likewise)',
    ),
    "P6.twice": (
        "protocol",
        "6",
        "Every score that a test of section 5 reads is computed by the harness and again by a "
        "second scorer that shares no code with it and reads only the saved answers and the "
        "truth files; the two must agree to 1e-6.",
    ),
    "P6.s11": (
        "protocol",
        "6",
        "(11) Seeds 3 and 4 where section 5 asks for them, then the freeze again as a second "
        "file.",
    ),
    "P127.runs": (
        "protocol",
        "12.7",
        "The tests of section 5 take three (or five) runs of an arm.",
    ),
    "A9.reading": (
        "addendum 1",
        "A.9",
        "S3, the shortcut: R less Z and X less Z, in L and in U.",
    ),
    "A9.pass": (
        "addendum 1",
        "A.9",
        "Pass: in L or in U, R less Z counts at +0.05 and X less Z counts at +0.05, both in "
        "that one score.",
    ),
    "A9.sentence": (
        "addendum 1",
        "A.9",
        'The sentence is: "a network taught on the stack as built finds lumen worse in the '
        "held family than a network taught on one fixed physics of the new forms and than one "
        'taught on random physics".',
    ),
    "A9.word": (
        "addendum 1",
        "A.9",
        "The word is used when e of Z less e of X counts at +0 and e of Z less e of R counts "
        "at +0 (every d_i above 0, the mean above twice the standard deviation).",
    ),
    "A9.fail": (
        "addendum 1",
        "A.9",
        "Fail: R less Z stays at or below +0.02 in L and in U. Arm X is not read by the fail.",
    ),
    "A9.failsentence": (
        "addendum 1",
        "A.9",
        'The sentence names the family: "in a test family whose tails do not fade, the form '
        "nearest to the stack as built, the objection was not borne out; a test with fading "
        'tails was not made".',
    ),
    "A9.nd": (
        "addendum 1",
        "A.9",
        'Not decided: anything else, among it "R less Z counts and X less Z does not": then '
        "the report says that Z's loss cannot be told from that of any one fixed physics.",
    ),
    "A9.follows": (
        "addendum 1",
        "A.9",
        "What follows is as in version 2: the stack as built is not written in any case.",
    ),
    "A9.printed": (
        "addendum 1",
        "A.9",
        "Printed in every case, for Z, X and R: the two parts of e, e itself, and the old "
        "share of marks in voxels with tail and no class voxel",
    ),
    "A9.hard": (
        "addendum 1",
        "A.9",
        '"X less Z counts" is read with that sentence beside it.',
    ),
    "A9.cut": (
        "addendum 1",
        "A.9",
        '"If arm X is cut, S3 cannot pass. Where R less Z counts at +0.05 the word is then '
        "'not decided: X was cut'. A fail stands without X.\"",
    ),
    "A9.seeds": (
        "addendum 1",
        "A.9",
        "Seeds 3 and 4 of S3, where section 5 asks for them, are trained for R, Z and X.",
    ),
    "A10.S4K": (
        "addendum 1",
        "A.10, point 1",
        "S4-K, depth: K2 of R less K2 of 2D-V, in both forms of 3.6. Pass: counts at +0.02 in "
        "both forms: depth helps. Fail: counts at -0.02 in both forms: depth hurts. Else not "
        "decided.",
    ),
    "A10.S5": (
        "addendum 1",
        "A.10, point 1",
        "S5, picture against volume: P of R less the same score of 2D-V, on each of the three "
        "2D labels and on K2. Pass: counts at +0.02 on at least one of the four (K2: in both "
        "forms). Fail: on every one of the four the difference stays at or below +0.02. Else "
        "not decided. What follows is as in version 2.",
    ),
    "A10.beside": (
        "addendum 1",
        "A.10, point 1",
        "Beside both, with no rule reading them: the same differences against 2D-P on the "
        "pictures of the twelve main test scans, and R on its four own-family test volumes "
        "(eyes 6007 and 6008, q = 0 and 1) less 2D-P on the pictures of the same four scans. "
        "Where a sign against 2D-P differs from the sign against 2D-V, the report says so in "
        'the sentence of the reading, with the words "2D-P was tested in the physics it was '
        'taught in".',
    ),
    "A10.45": ("addendum 1", "A.10, point 3", "the report says the 4.5 beside S5 and S4-K."),
    "A10.floor": (
        "addendum 1",
        "A.10, point 4",
        "\"Beside every P stands the Dice of 'every A-scan marked' on that label\"",
    ),
    "A13.U": (
        "addendum 1",
        "A.13",
        "Every sentence about U says what it is made of: about a tenth of the class, four "
        "fifths of it capillaries (3.4), and the share of each band.",
    ),
    "A13.prior": (
        "addendum 1",
        "A.13",
        "Beside the rules stands a floor that reads no volume: the prior by sample.",
    ),
    "A15.3a": (
        "addendum 1",
        "A.15, point 3",
        "\"if a reading comes out 'not decided' and, in at least one score that its row of the "
        "table names, the test is not decided and the standard deviation of that score's d_i "
        'is above half the margin"',
    ),
    "A15.3b": (
        "addendum 1",
        "A.15, point 3",
        '"A reading that was decided on three seeds stands. Where an arm has five seeds for '
        'another reading, the five-seed numbers are printed beside and change no word."',
    ),
    "A15.4": (
        "addendum 1",
        "A.15, point 4",
        "Cutting 2D-P changes no word of stage S (A.10).",
    ),
    "C.S1": ("addendum 1", "C", "S1. The rule is unchanged."),
    "C.S2": (
        "addendum 1",
        "C",
        "S2. Unchanged in rule. The random family is nearer to the held one in its tails "
        "(B.7), so S2 is easier to pass than in version 2; the report says so beside it.",
    ),
    "C.S2x": (
        "addendum 1",
        "C",
        '"One fixed physics does not carry" then speaks of that physics, and the report gives '
        "the 0.43 beside it.",
    ),
    "C.S3": (
        "addendum 1",
        "C",
        'S3. Changed (A.9): the pass needs X less Z as well; the word "shortcut" needs the '
        "rate e of Z above that of X and of R; the fail names the family and stands without X.",
    ),
    "C.S4": (
        "addendum 1",
        "C",
        "S4. Unchanged. S4-K, wiring: unchanged. S4-K, depth, and S5: read against 2D-V; 2D-P "
        "stands beside (A.10).",
    ),
    "C.last": (
        "addendum 1",
        "C",
        "Nothing of what version 2 fixed in sections 3 (the truth, the class, the scores) and "
        "5 (the three tests, the margins, the guards) is changed, but for the rows S3, S4-K "
        "depth and S5, the sentence on seeds 3 and 4, and what is printed beside U.",
    ),
    "E4.seeds": (
        "addendum 1",
        "E.4, row 'seeds 3 and 4'",
        "called by a score that is not decided with a spread above half its margin; a word on "
        "three seeds stands",
    ),
    "E4.S5": (
        "addendum 1",
        "E.4, row 'S5, S4-K depth'",
        "read against 2D-V; against 2D-P printed, on the twelve main scans and, for R in its "
        "own family, on the four scans q = 0, 1 of eyes 6007 and 6008",
    ),
    "E4.cuts": (
        "addendum 1",
        "E.4, row 'cuts'",
        'X cut: S3 cannot pass; "not decided: X was cut" where R less Z counts; a fail stands.',
    ),
    "E6.s5": (
        "addendum 1",
        "E.6",
        "Section 5: the rows S3, S4-K depth and S5; the sentence on seeds 3 and 4 (A.9, A.10, "
        "A.15).",
    ),
    "A2.tie": (
        "addendum 2",
        "head",
        "The tie rule: where two readings are equally the text's, the harder one is taken. "
        "Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, "
        'S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1. Where two '
        'readings give "fail" and "not decided", the word is "not decided" and the report '
        "gives both.",
    ),
    "A2.11": (
        "addendum 2",
        "1.1",
        "Beside S4 the report gives the number of tubes of every tube field and the share of "
        "them at 30 um, and says that a pass of S4 is a pass against short random tubes.",
    ),
    "A2.15nan": (
        "addendum 2",
        "1.5",
        "A score of a volume whose counts are all 0 is no number. It is left out of the mean "
        "over the volumes, and the report says in how many volumes that happened.",
    ),
    "A2.2": (
        "addendum 2",
        "2",
        "The queue does not read the test eyes while they disagree.",
    ),
    "A2.3not": (
        "addendum 2",
        "3",
        'The report does not use the word "anatomy" for R against N anywhere. Every sentence '
        'that holds R against N (S4, S4-K wiring, and in stage R "from the eye model" and '
        '(b2)) names N as "tubes with x % more (or fewer) class voxels than the eyes", x being '
        "the percentage of the five fields that train N.",
    ),
    "A2.3gate": (
        "addendum 2",
        "3",
        'The gate writes both percentages and "matched" or "not matched" into '
        "`gate/gate.json`. Nothing after the gate changes the word.",
    ),
    "A2.3both": (
        "addendum 2",
        "3",
        "In both cases the sentence of 1.1 on short random tubes stands beside.",
    ),
    "A2.41": (
        "addendum 2",
        "4, point 1",
        "Each gives for every row of the table the d_i, their mean and standard deviation, "
        "the outcome of every test, the guards, the word, whether seeds 3 and 4 are called, "
        'and what a "no" would have caught.',
    ),
    "A2.42": (
        "addendum 2",
        "4, point 2",
        "On every made-up record the two give the same words, and the same numbers to 1e-9.",
    ),
    "A2.43": (
        "addendum 2",
        "4, point 3",
        "A fault found after a score was seen is not mended in silence: the report gives the "
        "word by the code as fixed, and beside it the word by the mended code.",
    ),
    "A2.44a": (
        "addendum 2",
        "4, point 4",
        "Where section 5 is silent and the two makers read it differently, both take the "
        "harder reading (the tie rule of the head) before the digests are written, and the "
        "report lists every such place.",
    ),
    "A2.44b": (
        "addendum 2",
        "4, point 4",
        "The rate e of S3 calls no seeds 3 and 4: it decides a word inside a pass, and a "
        "reading that was decided on three seeds stands (addendum 1, A.15, point 3); where "
        "seeds 3 and 4 were trained for S3, the tests on e read five d_i too.",
    ),
    "A2.44c": (
        "addendum 2",
        "4, point 4",
        "The arms of a reading, for seeds 3 and 4, are all arms that a test of its row reads: "
        "S1: R and H; S2: H and R; S3: R, Z and X; S4: R and N; S4-K: R, N and 2D-V; S5: R and "
        "2D-V. S2x has no pass and no fail and calls none.",
    ),
    "A2.46": (
        "addendum 2",
        "4, point 6",
        "The five-seed numbers are read by the two makings as they were fixed.",
    ),
    "A2.5cut": (
        "addendum 2",
        "5",
        "Before each job, and only until the first job on the test eyes starts, the queue "
        "takes the fewest cuts, in the order of section 6, with which the rest fits at the "
        "median seconds a step of the trainings of that kind that are done; a cut that was "
        "taken stays.",
    ),
    "A15.7": (
        "addendum 1",
        "A.15, point 7",
        "\"For K the reference is the rule 'every voxel (K2: every pixel) is of the kind that "
        "is commoner among the K voxels (the K2 pixels) of the truth of eye 6006'. The gate "
        'prints which kind that is."',
    ),
    "K.A16.2": (
        "coordinator",
        "A16, point 2",
        "K2 WITHOUT THE LARGEST VESSEL is as the draft's 1.5 rules it",
    ),
    "A2.63word": (
        "addendum 2",
        "6.3",
        'The word "shortcut" needs the tests on e (e of Z less e of X counts at +0, and e of Z '
        "less e of R counts at +0) on the L marks in every case, and on the U marks as well "
        "where the pass was earned in U. For U the second part lies outside the mask, and the "
        "sentence of the word says so.",
    ),
    "A2.63none": (
        "addendum 2",
        "6.3",
        "A volume without such a sample has no e and is left out of the mean over the volumes "
        "(1.5).",
    ),
    "K.A15.5": (
        "coordinator",
        "A15, point 5",
        "THE READING OF THE SCORES IS NOT PART OF THE HARNESS (S1 to S5, the words, what a "
        "'no' would have caught, the report).",
    ),
    "K.A16.1": (
        "coordinator",
        "A16, point 1",
        "the rate as addendum 1 worded it keeps a name of its own and is printed beside.",
    ),
    "K.A18.4": (
        "coordinator",
        "A18, point 4",
        "Step 11 (seeds 3 and 4) stays the coordinator's, by the queue's own commands, as the "
        "draft has it.",
    ),
    "K.A19.4": (
        "coordinator",
        "A19, point 4",
        "first only whether the two agree, row by row; where they differ, the coordinator "
        "decides in writing from the names of what differs and from made-up records, before "
        "any score or word is printed.",
    ),
    "K.A21.4": (
        "coordinator",
        "A21, point 4",
        "Step 11 is started by the coordinator with the readings that the fixed makings of "
        "the reading call for, named on the command line, as built.",
    ),
    "K.A25.2": (
        "coordinator",
        "A25, point 2",
        "the stage that fixes the reading shows by a test that each making leaves every file "
        "of the records folder and of both makings with the bytes they had",
    ),
    "H66": (
        "departures",
        "part O, point 66",
        "A run of step 11 has the steps with which the three seeds of its arm were scored: "
        "4,000 where the arm was trained again because an arm of its readings was not trained "
        "out, else 2,000.",
    ),
    "F11.scorer": (
        "FORMAT",
        "1.1",
        "A reading reads the harness's scorer (`scores.json`), not the second scorer's file "
        "(SILENCES 1).",
    ),
    "F16.runs": (
        "FORMAT",
        "1.6",
        "(`{arm}_s3`, `{arm}_s4`, or with `_4000` where the arm's three seeds were scored at "
        "4,000 steps)",
    ),
    "F17.1": (
        "FORMAT",
        "1.7, item 1",
        "A making does not read it and attaches the sentence `S4.words_by_the_gate`; the "
        "report takes the word and the percentage from the gate's file.",
    ),
    "F22.few": (
        "FORMAT",
        "2.2",
        "With fewer than two seeds `sd` is `null` and every test is `false`; with one seed "
        "`mean` is its d_i, with none it is `null`.",
    ),
    "F23.trained": (
        "FORMAT",
        "2.3",
        'for each arm in the column "arms" of 2.4, cut or not, in its order',
    ),
    "F24.S1": (
        "FORMAT",
        "2.4, row S1",
        "`R-rule.L.all`, `R-rule.L.capillary`, `R-rule.U.all`, `R-rule.U.capillary` | R, best "
        "rule of the number, the number | 0.05 | 0.02 | stays | yes",
    ),
    "F24.S3": (
        "FORMAT",
        "2.4, row S3",
        "`R-Z.L.all`, `R-Z.U.all`, `X-Z.L.all`, `X-Z.U.all` | | 0.05 | 0.02 | stays | yes",
    ),
    "F24.2dp": (
        "FORMAT",
        "2.4",
        "A comparison with 2D-P reads the runs of 2,000 steps on both sides, whatever "
        "`read_at_steps` is, on seeds 0, 1, 2 only (SILENCES 8).",
    ),
    "F25.2dp": ("FORMAT", "2.5", "2D-P is an arm of no row."),
    "F25.4000": (
        "FORMAT",
        "2.5",
        "Else, where the row is read at 4000 and an arm of the row has `not trained out` in "
        "`at_4000`: `word` is `not decided: not trained out`.",
    ),
    "F26.tubes": (
        "FORMAT",
        "2.6, S4",
        "`tubes_teach_more` (`true` where the word is `not decided` and "
        "`counts_at_minus_margin` holds in `R-N.L.all` or `R-N.U.all`)",
    ),
    "F26.sign": (
        "FORMAT",
        "2.6, S4-K",
        "`sign_against_2D-P_differs` (of `K2`, `K2.without_largest`, those where the means of "
        "`R-2D-V.x` and `R-2D-P.x` are both numbers and one is above 0 and the other below 0)",
    ),
    "F26.S5extra": (
        "FORMAT",
        "2.6, S5",
        "`passes_on` (of `P.lumen`, `P.large`, `P.capillary`, `K2`, in this order), `stays_on` "
        "(the same four names; K2 where both forms stay), `sign_against_2D-P_differs` (of the "
        "five scores, as in S4-K), `every_pixel_marked`",
    ),
    "F27.called": (
        "FORMAT",
        "2.7",
        "`seeds_3_and_4.called` is `true` where `word_on_three_seeds` is exactly `not decided` "
        "(S4-K: a half is `not decided`)",
    ),
    "F27.five": (
        "FORMAT",
        "2.7",
        "A row has five seeds where `STEP_11_ENDED` stands and every arm of the row has the "
        "runs of seeds 3 and 4 at `read_at_steps` in `scores_step_11.json`.",
    ),
    "F27.word": (
        "FORMAT",
        "2.7",
        "`word` is `word_on_five_seeds` where `called` and `trained`; else "
        "`word_on_three_seeds`. A word that was decided on three seeds stands whatever five "
        "seeds say.",
    ),
    "F28.empty": (
        "FORMAT",
        "2.8",
        'It is `[]` for every other row, and for a word of the guard "trained out".',
    ),
    "F29.gate": ("FORMAT", "2.9", "`S4.words_by_the_gate` | S4, always"),
    "F29.hard": (
        "FORMAT",
        "2.9",
        "`S3.pass.taught_on_the_stack_finds_lumen_worse.X_was_taught_a_hard_physics` | S3 pass",
    ),
    "F29.S5": (
        "FORMAT",
        "2.9",
        "`S5.the_references_see_4.5_times_the_A-scans` | S5, always",
    ),
    "F12.norow": ("FORMAT", "1.2", "read by no row"),
    "F25.arms": (
        "FORMAT",
        "2.5",
        "The arms of a row are those of 2.4, less the arms that a cut took whole (X from cut "
        "3).",
    ),
    "F26.S2x": ("FORMAT", "2.6, S2x", "`word` is always `no pass and no fail`."),
    "F29.last": (
        "FORMAT",
        "2.9, last paragraph",
        "The words `trained out: not checked` and `not decided: not trained out` carry only "
        'the sentences marked "always" and the last six.',
    ),
    "S12": (
        "SILENCES",
        "12",
        "Taken: an arm that a cut took whole is no arm of the row for the guard. Else S3 could "
        "not keep its fail.",
    ),
    "S1": (
        "SILENCES",
        "1",
        "Taken: `scores.json`, which the README names; the freeze has held the two to 1e-6. "
        "The tie rule does not choose.",
    ),
    "S3": (
        "SILENCES",
        "3",
        "The word by (a) is not computed by the makings; the comparison shows the `null`.",
    ),
    "S11c": (
        "SILENCES",
        "11",
        '"The test is not decided" for one difference: it neither counts, with either sign, '
        "nor stays or is within.",
    ),
    "S11d": (
        "SILENCES",
        "11",
        "S4-K: a half that is not decided calls, for all three arms of the row.",
    ),
    "S14": (
        "SILENCES",
        "14",
        "At which margin: taken as S4's own, R less N counts at -0.02, in L or in U, and said "
        "where S4 is not decided.",
    ),
    "S19": (
        "SILENCES",
        "19",
        "Taken: the sign of the mean of the d_i; said where both means are numbers and one is "
        "above 0, the other below.",
    ),
}
