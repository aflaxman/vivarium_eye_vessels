"""The obligations of the report of stage S of experiment 3D-1: parts D to G."""

from typing import List

from part_1 import Entry

D = "D. What is printed beside the rows: the numbers of both sets of runs"
E = "E. Cuts, seeds 3 and 4, step 11"
F = "F. The word on 'anatomy': how arm N is named"
G = "G. That the queue, the two scorers, the freeze and the two makings ran as they were fixed"

NO_WORD = (
    " The table stands under the sentence that the guard gives these numbers no word, and no sentence "
    "compares two of its lines."
)

PART_2: List[Entry] = [
    # ------------------------------------------------------------------ D
    (
        D,
        "Both sets of numbers: the runs of 2,000 steps and the runs of 4,000 steps",
        "prints",
        [
            ("P", "section 4.2", "the rule of section 5 is applied to those, and the report gives both sets of numbers"),
            ("FM", "2.5", "The comparisons are given all the same."),
            (
                "FM",
                "2.3",
                "| `comparisons_at_2000_steps` | the same from the runs of 2,000 steps where `read_at_steps` "
                "is 4000, else `null` |",
            ),
        ],
        "The report prints, for every run of both sets, the scores that the rows read, and for every "
        "difference of every row the d_i, their mean and their standard deviation, once from the runs of "
        "4,000 steps and once from the runs of 2,000 steps." + NO_WORD,
        "42 runs stand in scores.json (24 of 2,000 steps, 18 of 4,000 steps), each with its set 'own'; N has "
        "a second set 'eye6006'. Making 1 gives every row 'comparisons' and 'comparisons_at_2000_steps'; "
        "'comparisons_on_five_seeds' is null. What was printed at 02:48 UTC holds nine names for every run "
        "and rule (report_printed_0248.txt, 95 lines).",
        "harness/runs/scores.json -> runs -> {run} -> own -> main; harness/runs/makings/making_1.json -> "
        "{row} -> comparisons, comparisons_at_2000_steps -> {name} -> d, mean, sd, n, margin, bound",
    ),
    (
        D,
        "L and U in three rows, each with its recall",
        "prints",
        [
            (
                "P",
                "section 5, below the table",
                'Every reading of L and U is given for the row "all" and, beside it, for the rows "wide" and '
                '"capillary" with their recall (3.6).',
            ),
            ("P", "section 3.6", "Beside each row its recall, h / (h + m), is printed."),
            ("P", "section 3.1", "So every score on the class is reported three times: all, wide vessels, capillaries (3.6)."),
        ],
        "Every score of lumen (L) and of lumen under another vessel (U) is printed for the rows 'all', 'wide' "
        "and 'capillary', each with its recall, for every 3D run and for every rule." + NO_WORD,
        None,
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> L.all, L.wide, L.capillary, U.all, "
        "U.wide, U.capillary, each also with .recall; -> rules -> main -> {rule}_{number}; making_1.json -> "
        "{row} -> comparisons -> {name} -> rows",
    ),
    (
        D,
        "K2 in both forms, with the share of the largest run; K3 and Kv beside",
        "prints",
        [
            (
                "P",
                "section 3.6, 'K without the largest vessel'",
                "A difference in K counts only when it counts in both forms (section 5). Beside every K "
                "stands the share of its voxels that the largest run of each kind holds.",
            ),
            ("P", "section 3.6, 'Kv'", "It is printed with the number of runs; no rule reads it."),
            (
                "A2",
                "1.5",
                "In the second form a pixel counts when it counts in the first form and its A-scan holds no "
                "voxel of the largest artery run or of the largest vein run of its eye.",
            ),
        ],
        "The report prints K2 in both forms (all vessels; without the largest run of each kind) for every "
        "run, and beside every K the share of the largest artery run and of the largest vein run and the "
        "number of runs. K3 in both forms and Kv are printed beside, marked as read by no row." + NO_WORD,
        "@RUNS@",
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> K2, K2.without_largest, K3, "
        "K3.without_largest, Kv, largest_run_share.artery, largest_run_share.vein, runs.artery, runs.vein",
    ),
    (
        D,
        "The reference of K: every voxel of the commoner kind",
        "prints",
        [
            (
                "A1",
                "A.15, point 7 (replaces the last sentence of 4.4)",
                "For K the reference is the rule 'every voxel (K2: every pixel) is of the kind that is "
                "commoner among the K voxels (the K2 pixels) of the truth of eye 6006'. The gate prints which "
                "kind that is.",
            )
        ],
        "Beside K the report prints what the rule 'every voxel is of the commoner kind' scores, and which "
        "kind that is.",
        "The gate: the commoner kind among the K voxels and among the K2 pixels of eye 6006 is 'vein' (6,001 "
        "artery and 6,605 vein voxels; 3,593 and 4,239 pixels).",
        "gate/gate.json -> steps -> '9 printed for the report' -> eye_6006; harness/runs/scores.json -> "
        "rules -> every_voxel_of_the_commoner_kind",
    ),
    (
        D,
        "Which kind is on top, at the pixels with both kinds",
        "prints",
        [
            (
                "P",
                "section 3.6, 'K2'",
                "At the pixels with both kinds the 3D networks are asked which is on top; that share is reported.",
            )
        ],
        "The report prints this share for the 3D runs, with the number of such pixels, marked as read by no "
        "row.",
        None,
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> on_top.right, on_top.pixels",
    ),
    (
        D,
        "The rate e with its two parts, for Z, X and R",
        "prints",
        [
            (
                "A1",
                "A.9",
                "Printed in every case, for Z, X and R: the two parts of e, e itself, and the old share of "
                'marks in voxels with tail and no class voxel (3.6 has it "reported beside").',
            ),
            (
                "A2",
                "6.3",
                "What is printed stands, with two rates more, each under a name of its own and read by no "
                "rule: e as addendum 1 worded it, and e with both parts pooled over the volume (the draft's "
                "form).",
            ),
            (
                "A2",
                "6.3",
                "A volume without such a sample has no e and is left out of the mean over the volumes (1.5).",
            ),
        ],
        "The report prints for the runs of Z, X and R, for the L marks and for the U marks: the rate e (how "
        "much more of the empty voxels with a tail an arm marks than of the empty voxels without one), its "
        "tail part, its empty part, the samples it was read in, the old share of marks, e as addendum 1 "
        "worded it and e pooled. It says once what e is, that no word 'shortcut' was given, and that for U "
        "the second part lies outside the mask." + NO_WORD,
        "S3 has the guard's word; 'shortcut' is null in making 1.",
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> e.L, e.L.tail_part, e.L.empty_part, "
        "e.L.samples, e_pooled.L, e_as_addendum_1.L (with .tail_part, .empty_part), "
        "marks_in_tail_without_class; the same with U, and marks_in_tail_without_class.U",
    ),
    (
        D,
        "The score without a threshold: the area under precision against recall",
        "prints",
        [
            (
                "P",
                "section 3.6",
                "for every network, and for the rules 1 to 3, a score that needs no threshold: the area under "
                "precision against recall of its lumen answer over the voxels outside I",
            ),
            (
                "P",
                "section 6",
                "The score without a threshold is computed once, by the harness, and is marked so.",
            ),
            ("A2", "1.5", "No rule reads this number; it stays computed once, by the harness."),
        ],
        "The report prints this score for every 3D run and for rules 1 to 3, and marks it as computed once: "
        "it is the one score that the second scorer did not compute again." + NO_WORD,
        "The key ends in '.once'. Among the rules it stands under rule1_L.all, rule2_L.all and rule3_L.all.",
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> area_under_precision_recall.once; -> "
        "rules -> main -> rule1_L.all (and rule2_L.all, rule3_L.all) -> area_under_precision_recall.once",
    ),
    (
        D,
        "P on the three 2D labels, each beside the Dice of 'every A-scan marked'",
        "prints",
        [
            (
                "A1",
                "A.10, point 4 (adds to 3.6)",
                "Beside every P stands the Dice of 'every A-scan marked' on that label",
            ),
            (
                "P",
                "section 3.6, 'P'",
                "so a method that marks every pixel has a Dice of 0.80 to 0.85 on it; that number stands "
                "beside every P on \"lumen\"",
            ),
        ],
        "The report prints P on 'lumen', 'large' and 'capillary' for every run, and beside each the score "
        "that a method would have that marks every pixel, so that a high P on 'lumen' is not misread."
        + NO_WORD,
        "Making 1 gives the three floors of the run of R's seed 0 that the rows read: 0.8103 (lumen), 0.1647 "
        "(large), 0.7061 (capillary).",
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> P.lumen, P.large, P.capillary, each also "
        "with .every_pixel_marked; making_1.json -> S5 -> extra -> every_pixel_marked",
    ),
    (
        D,
        "2D-P beside 2D-V: on the twelve main scans, and R in its own family on four",
        "prints",
        [
            (
                "A1",
                "A.10, point 1",
                "Beside both, with no rule reading them: the same differences against 2D-P on the pictures of "
                "the twelve main test scans, and R on its four own-family test volumes (eyes 6007 and 6008, "
                "q = 0 and 1) less 2D-P on the pictures of the same four scans.",
            ),
            (
                "A1",
                "A.10, point 1",
                "Where a sign against 2D-P differs from the sign against 2D-V, the report says so in the "
                'sentence of the reading, with the words "2D-P was tested in the physics it was taught in".',
            ),
            (
                "FM",
                "2.4",
                "The own-family differences of K2 stand in the row S5 and belong beside the depth half of "
                "S4-K as well (addendum 1, A.10).",
            ),
        ],
        "Beside S4-K (depth) and S5 the report prints the same differences against the second 2D reference, "
        "2D-P, and R in its own family less 2D-P on the four pictures, as numbers. The sentence on the sign "
        "is not said: making 1 names it in neither row." + NO_WORD,
        "sign_against_2D-P_differs is [] in S4-K and in S5. 2D-P is read at 2,000 steps (it is 'trained out' "
        "there and was not trained again), R at 4,000.",
        "harness/runs/makings/making_1.json -> S4-K -> comparisons -> R-2D-P.K2, R-2D-P.K2.without_largest; "
        "S5 -> comparisons -> R-2D-P.*, R.own_family-2D-P.*",
    ),
    (
        D,
        "No 'counts' or 'within' for differences that no rule reads",
        "must not",
        [
            (
                "FM",
                "2.4",
                "The margins, bounds and tests of the comparisons that no rule reads "
                "(`R-N.area_under_precision_recall.once`, every `R-2D-P.*` and `R.own_family-2D-P.*`) are this "
                'file\'s own: the report prints no "counts" or "within" for them as if a rule had read them.',
            )
        ],
        "For the differences against 2D-P, for R in its own family and for the score without a threshold the "
        "report prints numbers only and no outcome of a test.",
        None,
        None,
    ),
    (
        D,
        "R0 beside R",
        "prints",
        [("A1", "A.12 (entry 6 of 7.5)", "It enters no reading of stage S; its scores stand beside R's.")],
        "The report prints the scores of arm R0 (R with no tail in half of its scans) beside R's and says "
        "that R0 enters no row of stage S." + NO_WORD,
        "R0 has three runs of 2,000 steps; it is 'trained out' at 2,000 steps and was not trained again.",
        "harness/runs/scores.json -> runs -> R0_s0, R0_s1, R0_s2 -> own -> main",
    ),
    (
        D,
        "N with the thresholds of eye 6006, beside N with its own",
        "prints",
        [
            (
                "P",
                "section 4.2",
                "The rule of section 5 reads N with the thresholds of tube field 7006. Beside it the report "
                "gives N with thresholds set on eye 6006 in the random family, and the score without a "
                "threshold (3.6) for R and for N.",
            ),
            (
                "P",
                "section 4.2",
                "If a reading of R against N holds with the first thresholds and not with the second, the "
                "report says in the same sentence that it depends on where the threshold was set.",
            ),
        ],
        "Beside S4 the report prints the scores of N with both sets of thresholds and the score without a "
        "threshold for R and for N. The sentence 'it depends on where the threshold was set' is not said: no "
        "reading of R against N holds, with either set." + NO_WORD,
        "word_with_thresholds_from_eye_6006 is the guard's word.",
        "harness/runs/scores.json -> runs -> N_s{seed} and N_s{seed}_4000 -> own / eye6006 -> main; "
        "making_1.json -> S4 -> comparisons -> R-N.L.all.eye6006, R-N.U.all.eye6006, "
        "R-N.area_under_precision_recall.once",
    ),
    (
        D,
        "U in three bands",
        "prints",
        [
            (
                "A1",
                "A.13 (adds to 3.6)",
                "U is printed a second time in three bands, by the calibre of the widest thick voxel above the "
                "voxel in its A-scan that is not of its own run: from 10 to under 15 um, from 15 to under 25 "
                "um, 25 um and more. No rule reads the bands.",
            )
        ],
        "The report prints U in the three bands for the 3D runs and the rules, with the recall and the "
        "number of voxels of each band, marked as read by no row." + NO_WORD,
        None,
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> U.10_15, U.15_25, U.25_up, each also "
        "with .recall and .positives",
    ),
    (
        D,
        "The prior by sample, beside the rules",
        "prints",
        [
            (
                "A1",
                "A.13 (adds to 3.6)",
                "Beside the rules stands a floor that reads no volume: the prior by sample.",
            )
        ],
        "Beside the seven rules the report prints the floor that looks at no volume at all (it marks whole "
        "depth samples by how often they hold vessel), for L and for U.",
        None,
        "harness/runs/scores.json -> rules -> main -> prior_L.all, prior_U.all",
    ),
    (
        D,
        "Which rule is the best rule of each number, and that no test eye chose it",
        "states",
        [
            (
                "P",
                "section 4.4",
                "The best rule for each number is the one with the highest score on eye 6006. No test eye "
                "chooses anything.",
            ),
            (
                "FM",
                "1.3",
                "The best rule is never chosen by a score on the test eyes: another rule may score higher there.",
            ),
        ],
        "The report names the best rule of each of the four numbers and says that it was chosen on eye 6006, "
        "so that another rule may score higher on the test eyes. It prints all seven rules.",
        "rule4 is the best rule of L.all, L.capillary, U.all and U.capillary.",
        "harness/runs/rules/rules.json -> best_rule; harness/runs/makings/making_1.json -> S1 -> extra -> "
        "best_rule",
    ),
    (
        D,
        "Each score per eye, each arm in its own family, and three more numbers beside",
        "prints",
        [
            (
                "P",
                "section 3.6",
                "Reported beside, with no rule reading them: each score per eye; each arm in its own family; L "
                "with a tolerance of one voxel (a mark counts when a voxel of P lies among its 26 neighbours "
                "or in it, a voxel of P as found likewise); the Dice of the tail label; the share of all marks "
                "that lie in voxels with tail and no lumen",
            )
        ],
        "The report prints, marked as read by no row: every score for eye 6007 and for eye 6008 apart; every "
        "arm on the test volumes of its own family; L with a tolerance of one voxel; the Dice of the tail "
        "label; the share of marks in voxels with tail and no class voxel." + NO_WORD,
        "H and 2D-P have no own-family part (own_family is empty for them).",
        "harness/runs/scores.json -> runs -> {run} -> own -> per_eye -> 6007, 6008; -> own_family; -> main -> "
        "L.tolerant, tail.dice, marks_in_tail_without_class",
    ),
    (
        D,
        "The three numbers of R2 on the simulated test eyes",
        "prints",
        [
            (
                "P",
                "section 7.3, R2",
                "Before the freeze the three numbers are computed for every arm and for rules 1 and 4 on the "
                'simulated test eyes 6007 and 6008 (held family; the 2D label "large" of 3.6 in the place of '
                "the official label) and printed, so that a gate which a method fails on its own simulated "
                "data is known before a real volume is read.",
            ),
            (
                "A2",
                "1.5",
                "the numbers of R2 on simulated volumes are made from the marks at the L threshold, and of "
                "gate (ii) only the part that needs no 3D zone is made",
            ),
        ],
        "The report prints the three depth numbers of R2 for every 3D arm and for rules 1 and 4, beside the "
        "three gates of the protocol (at most 0.293; at most 0.02; between 0.7 and 1.5), and says that of the "
        "second only a part could be made." + NO_WORD,
        None,
        "harness/runs/scores.json -> runs -> {run} -> own -> main -> "
        "R2.i.share_below_the_inner_plexiform_surface, "
        "R2.ii.share_more_than_a_sample_below_the_outer_plexiform, R2.ii.share_of_a_scans_read, "
        "R2.iii.depth_over_width, R2.iii.places; -> rules -> main -> rule1_L.all, rule4_L.all -> R2.*",
    ),
    (
        D,
        "In how many volumes a score was no number",
        "states",
        [
            (
                "A2",
                "1.5",
                "A score of a volume whose counts are all 0 is no number. It is left out of the mean over the "
                "volumes, and the report says in how many volumes that happened.",
            ),
            ("FM", "1.7, item 2", "It can be counted from `per_volume`; the makings do not give it."),
            ("FM", "part 1, the head", "A score that was not made is an absent key."),
        ],
        "The report says in how many volumes a score was no number, counted from the scores of every volume. "
        "It does not mistake the 'nan' of the printed file for it: there 'nan' stands for a score that a run "
        "does not have (a 2D reference has no L, U or K3; a rule has only the names of its own number).",
        "By a count of this step: of 39,984 numbers of a volume of the runs and 6,920 of the rules in "
        "scores.json, none is NaN. The report makes the count itself.",
        "harness/runs/scores.json -> runs -> {run} -> {set} -> per_volume; -> rules -> per_volume",
    ),
    (
        D,
        "What a 'no' would have caught nine times in ten",
        "prints",
        [
            (
                "P",
                "section 5, 'What a \"no\" is worth'",
                'Beside every "stays at or below", every "within" and every "not decided" the report prints '
                'the smallest true difference that the test "counts" would have caught nine times in ten at '
                "the spread that was measured.",
            ),
            ("P", "section 5", "That is the plan's test and it is kept; the report says what it could see."),
            (
                "FM",
                "2.3",
                "`caught_nine_in_ten(sd, m, n)` where `counts_at_plus_margin` is false and `sd` is a number "
                "and the comparison has three or five d_i; else `null`.",
            ),
        ],
        "Beside the differences the report prints, where making 1 gives it, the smallest true difference "
        "that the test would have caught nine times in ten at the measured spread, and says that it is found "
        "by simulating the test with a normal form that is assumed. It says of it only how sharp the test "
        "was.",
        "Making 1 gives the number for some differences and null for the others, in both sets of runs.",
        "harness/runs/makings/making_1.json -> {row} -> comparisons / comparisons_at_2000_steps -> {name} -> "
        "caught_nine_in_ten, sd, margin, n",
    ),
    (
        D,
        "Every difference that lies at an edge",
        "prints",
        [
            (
                "CO",
                "A26, point 7",
                "a comparison LIES AT AN EDGE where one of these is at most 0.00001 (1e-5, ten times what the "
                "two scorers may differ by)",
            ),
            (
                "CO",
                "A26, point 7",
                "The report lists every comparison that lies at an edge, from the numbers that the makings "
                "give, and where a word of a row rests on one it gives the word that the other side of the "
                "edge would give beside it.",
            ),
        ],
        "The report works out, from the numbers of making 1, which differences lie within 0.00001 of an edge "
        "of a test, and lists them, or says that there is none. Under the guard no word of a row rests on a "
        "difference, so no other word is owed.",
        "Not worked out in this list.",
        "harness/runs/makings/making_1.json -> {row} -> comparisons -> {name} -> d, mean, sd, margin, bound",
    ),
    (
        D,
        "S2x and the other reading of 'within'",
        "states",
        [
            (
                "CO",
                "A26, point 10",
                "the report says, from the d_i, mean and standard deviation that the makings give for R less "
                "X, whether the other reading of 'within' would say it",
            ),
            ("SI", "place 4", "A26 (10): for S2x the other reading is not built"),
        ],
        "The report says that this place decides nothing here: S2x has the guard's word, so neither reading "
        "of 'within' gives a sentence of S2x. It works out no 'would have said'.",
        "The sentences of S2x are named for no row by making 1.",
        "harness/runs/makings/making_1.json -> S2x -> word, sentences",
    ),
    (
        D,
        "The four places with two readings, and what they change here",
        "states",
        [
            (
                "A2",
                "the head, 'How a choice was made'",
                'Where two readings give "fail" and "not decided", the word is "not decided" and the report '
                "gives both.",
            ),
            (
                "FM",
                "2.8",
                "Four places where the texts can be read two ways and one reading gives `fail`, the other "
                "`not decided`: the word is `not decided`, and the other word is given.",
            ),
            ("FM", "2.8", 'It is `[]` for every other row, and for a word of the guard "trained out".'),
        ],
        "The report names the four places (whether the ends count in 'within'; how the size is taken in "
        "'within'; a fail of S2 without a ceiling; the fail of S5 on K2 in one form) with their two readings, "
        "and says that under the guard's word none of them changes a word: the list of other words is empty "
        "in every row.",
        "two_readings is [] in all seven rows.",
        "harness/runs/makings/making_1.json -> {row} -> two_readings",
    ),
    (
        D,
        "Beside S2x and S3: arm X was taught a hard physics",
        "states",
        [
            ("A1", "B.4", "So arm X is taught where a plain threshold finds 0.43."),
            ("A1", "B.4", "The readings S2x and S3 say it beside their word (A.9, section C)."),
            ("FM", "1.7, item 4", "is a number of the text, not of a record. The sentence names carry it."),
        ],
        "Beside the words of S2x and S3 the report says that the one fixed physics of arm X is a hard one: "
        "in it a plain threshold finds lumen at L = 0.43, against 0.71 in the first version's. It gives the "
        "0.43 as a number of the fixed text (one eye, one scan), not of a record.",
        "The two sentences that carry the 0.43 by name are not named by making 1 (they belong to a 'counts').",
        "protocol/addendum_1.md, B.4 and section C",
    ),
    (
        D,
        "Beside S4: the 36 numbers of the check C2 (c) on the tube fields",
        "prints",
        [
            (
                "A2",
                "8.2",
                "The report gives the 36 numbers beside S4 and says what they show: in a tube field the outer "
                "zone's largest noise lies in a sample centred outside the zone at about a quarter of the "
                "A-scans, where an eye has about a tenth, so the samples of the outer zone show less of the "
                "chain's zone noise in a tube field (0.90 to 0.94 of its mean in the six scans read so far) "
                "than in an eye (0.93 to 0.98).",
            ),
            (
                "A2",
                "8.2",
                "This was decided after the number 0.8975 was seen. It moves no rule, no range and no bound, "
                "and it is the reading of 2.7 as version 2 fixed it; the price is said here and in the report.",
            ),
        ],
        "Beside S4 the report gives the 36 numbers, says what they show (one more thing that parts the tube "
        "fields from the eyes: layers that do not bend), and says the price: that this check is printed and "
        "not asked in a tube field was decided after one number below the bound had been seen.",
        "The gate's rows of the tube fields hold C2c for each of the 36 scans; one scan lies outside the "
        "bound (tube field 7001, random, scan 1; room -0.0025).",
        "gate/gate.json -> steps -> '9 printed for the report' -> by_the_maker -> "
        "C1_to_C4_of_the_training_scans_printed_and_not_asked -> rows (field 7001 to 7006) -> C2c",
    ),
    (
        D,
        "The least room of each check over the training scans, and every scan outside a bound",
        "prints",
        [
            (
                "A2",
                "8.3",
                "The report gives the least room of each check over the training scans and names every scan "
                "that lies outside a bound, beside the readings of the arm that is trained on it.",
            ),
            ("A2", "8.3", "No scan is drawn again and no range is moved for a training scan."),
        ],
        "The report gives the least room of C1, C2 (a), C2 (b), C2 (c), C3 (i), C3 (ii) and C4 over the 126 "
        "training scans, and names the one scan outside a bound beside the rows that read arm N (S4 and the "
        "wiring half of S4-K).",
        "@ROOM@",
        "gate/gate.json -> steps -> '9 printed for the report' -> by_the_maker -> "
        "C1_to_C4_of_the_training_scans_printed_and_not_asked -> least_room_of_each_bound, "
        "scans_outside_a_bound",
    ),
    (
        D,
        "Among the limits of the assumed forms: signal that throws no tail",
        "states",
        [
            (
                "A2",
                "8.6",
                "The share of the gathered signal in sources without a piece in reach, which throw no tail "
                "(2.5, 2.7): 0.219 to 0.242 in the fixed family",
            ),
            ("A2", "8.6", "The report names it among the limits of the assumed forms (A17, point 6)."),
        ],
        "Among the limits of the assumed depth physics the report names the share of the signal that throws "
        "no tail, with the gate's numbers.",
        None,
        "gate/gate.json -> steps -> '8 C1 to C5 on eye 6006' -> "
        "share_of_gathered_signal_in_sources_without_a_piece",
    ),
    (
        D,
        "No score, sum of scores or ranking of its own",
        "must not",
        [
            (
                "TASK",
                "what a report of this experiment must never do",
                "Add a score, a sum of scores or a ranking that the protocol does not hold.",
            )
        ],
        "The report prints the scores that the protocol names and nothing made of them: no mean over arms, "
        "no sum, no rank.",
        None,
        None,
    ),
    # ------------------------------------------------------------------ E
    (
        E,
        "The cuts: none",
        "states",
        [
            (
                "A2",
                "section 5, 'Cuts'",
                "The queue writes at its first start whether `harness/budget.txt` stood, and its number.",
            ),
            ("A2", "section 5, 'Cuts'", "The report gives with each cut its time and those seconds."),
            ("A2", "section 5, 'Hours'", "No budget of hours is written with this addendum"),
        ],
        "The report says that no budget of hours stood when the queue started, so nothing was cut: every "
        "arm, every seed and every twin was trained.",
        "queue_start.json: budget_stood false. test_eyes_begun.json: cut 0. queue.log, first line: 'no "
        "harness/budget.txt stood: nothing is cut'. The log has one start of the queue, 50 trainings begun "
        "and 50 ended, and no job with another exit code than 0.",
        "harness/runs/queue_start.json -> budget_stood; harness/runs/test_eyes_begun.json -> cut; "
        "harness/runs/makings/making_1.json -> {row} -> cut; harness/runs/queue.log",
    ),
    (
        E,
        "Seeds 3 and 4: no row calls them",
        "states",
        [
            (
                "A1",
                "A.15, point 3 (replaces a sentence of section 5)",
                "if a reading comes out 'not decided' and, in at least one score that its row of the table "
                "names, the test is not decided and the standard deviation of that score's d_i is above half "
                "the margin",
            ),
            ("FM", "2.5", "`seeds_3_and_4.called` is then false."),
            ("SI", "place 11", "no call where an arm of the row was cut or lacks three seeds, nor under a word of the guard"),
        ],
        "The report says that the rule has a second try with two more seeds for a row that is 'not decided' "
        "by its tests, and that no row called it: a row under the guard's word calls none.",
        "seeds_3_and_4 is {called: false, arms: [], trained: false} in all seven rows of making 1.",
        "harness/runs/makings/making_1.json -> {row} -> seeds_3_and_4",
    ),
    (
        E,
        "Step 11 was not started, and its mend was not put in place",
        "states",
        [
            (
                "CO",
                "A27, point 3",
                "If no row needs the mend, the harness stays as it was gated. The report says which it was, "
                "and whether each row that called had its seeds 3 and 4 trained at its steps (A26, point 5).",
            ),
            (
                "FM",
                "1.7, item 6",
                "the report says for every row that called whether its seeds were trained at its steps.",
            ),
        ],
        "The report says that step 11 (seeds 3 and 4) was not started, that the harness stayed as it was "
        "gated, and that the mend of step 11, fixed by digest beforehand, was not put in place. No row "
        "called, so there is no row to say it of.",
        "step_11.json and scores_step_11.json do not stand in harness/runs.",
        "harness/runs (the names step_11.json, STEP_11_ENDED, scores_step_11.json are absent); "
        "DISCLOSURES.md, item 25",
    ),
    (
        E,
        "No margin is moved, and there is no third round",
        "states",
        [("P", "section 5", "No margin is moved after a score is seen. No third round.")],
        "The report says that the fixed rule moves no margin after a score was seen.",
        None,
        None,
    ),
    (
        E,
        "Five-seed numbers: there are none",
        "states",
        [
            (
                "A1",
                "A.15, point 3",
                "Where an arm has five seeds for another reading, the five-seed numbers are printed beside and "
                "change no word.",
            ),
            ("FM", "1.7, item 5", "five-seed numbers are given where every arm of a row has seeds 3 and 4 (part 2.7)."),
        ],
        "The report says that no arm has seeds 3 and 4, so no five-seed number stands beside any row.",
        "comparisons_on_five_seeds is null in all seven rows of making 1.",
        "harness/runs/makings/making_1.json -> {row} -> comparisons_on_five_seeds",
    ),
    # ------------------------------------------------------------------ F
    (
        F,
        "The bound of 10 % and what follows from it",
        "states",
        [
            (
                "P",
                "section 2.8",
                "If the mean number of class voxels of the tube fields lies more than 10 % from that of the "
                'training eyes (117,774 by the count), the report does not use the word "anatomy" for R '
                'against N; it says "tubes with so many more (or fewer) lumen voxels".',
            ),
            (
                "A2",
                "section 3, 'The count'",
                "The fields are matched when the mean over the six tube fields 7001 to 7006 lies within 10 % "
                "of M_R and the mean over the five that train arm N (7001 to 7005) does too.",
            ),
            (
                "A2",
                "section 3, 'The count'",
                'The gate writes both percentages and "matched" or "not matched" into `gate/gate.json`. '
                "Nothing after the gate changes the word.",
            ),
        ],
        "The report gives the gate's word on the tube fields with both percentages, and the bound.",
        "@ANATOMY@",
        "gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> mean_class_voxels, "
        "mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1, within_10_percent_of_the_training_eyes, "
        "fields_are, the_word_anatomy_may_be_used_for_R_against_N",
    ),
    (
        F,
        "Neither 'anatomy' nor 'the eye model' of R against N",
        "must not",
        [
            (
                "TASK",
                "what a report of this experiment must never do",
                "Say 'anatomy' or 'the eye model' of the comparison of R with N where the gate says the tube "
                "fields are not matched: the report then says 'tubes with more vessel voxels', as the texts "
                "ask.",
            ),
            (
                "A2",
                "section 3, 'The words'",
                'names N as "tubes with x % more (or fewer) class voxels than the eyes", x being the '
                "percentage of the five fields that train N",
            ),
        ],
        "Wherever the report holds R beside N (S4, the wiring half of S4-K) it names N as tubes with 10.6 % "
        "more class voxels than the eyes, and uses neither the word 'anatomy' nor 'the eye model' for it. A "
        "'class voxel' is said once in plain words: a voxel that is at least half lumen, or that the centre "
        "line of a vessel passes through.",
        "x is 0.1064 (fields 7001 to 7005), written 10.6 %.",
        "gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> "
        "mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1 -> 7001_to_7005",
    ),
    (
        F,
        "No tube field was drawn again, though the count was known to lie outside",
        "states",
        [
            (
                "A2",
                "section 3",
                "No tube field is drawn again, and the rule of 2.8 by which tube fields are drawn does not "
                "move, although the count is known to lie outside",
            ),
            ("A2", "section 3", "So the word will probably not be earned."),
        ],
        "The report says that the fields were known to lie outside the bound before any training (two of "
        "them had been counted), and that none was drawn again for it.",
        None,
        None,
    ),
    (
        F,
        "What arm N is without, all at once",
        "states",
        [
            (
                "P",
                "section 2.8",
                "What arm N is without, all at once: the wiring (trees, beds as sheets, the vessels between "
                "them), the pit and the zone, the bending of the layers.",
            ),
            (
                "A2",
                "1.1",
                '"Cut to 30 to 600 um" is a clip',
            ),
        ],
        "Where the report says what arm N is, it says what a tube field lacks, all of it together, that "
        "its tubes are short (a drawn length below 30 um was set to 30 um), and gives the tubes a field and "
        "the share at 30 um.",
        "@TUBES@",
        "gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> "
        "tubes_of_every_tube_field_printed_for_S4 -> fields",
    ),
    # ------------------------------------------------------------------ G
    (
        G,
        "The gate passed before the queue was started",
        "states",
        [
            (
                "A1",
                "B.6 (replaces 'The gate asks' of 2.7)",
                "The gate asks: fixed, random and held pass C1 to C4; as built fails C1, C2, C3 and C4; C5 "
                "holds for all four families.",
            ),
            ("P", "section 2.7", "If a family that must pass fails, or C5 does not hold, no training starts."),
        ],
        "The report says that the volumes were checked before any training: the three formed families "
        "passed the checks, the control family (the stack as built) failed them as it must, and no label "
        "writes the input.",
        "gate/report.md: 'Verdict: PASSES', written 2026-12-05T12:44:27Z, all 16 steps 'pass'.",
        "gate/report.md; gate/gate.json -> passes, steps",
    ),
    (
        G,
        "Nobody opened a score before the queue had ended",
        "states",
        [
            (
                "A2",
                "section 4, point 5",
                "Until the file `QUEUE_ENDED` stands, no person and no process outside the queue opens the "
                "test part of a record, `scores.json`, `scores_second.json` or a file of answers on eye 6007 "
                "or 6008, with any tool",
            ),
            ("A2", "section 4, point 5", "Nobody reads a score on the threshold fields before the freeze"),
        ],
        "The report says that no score was opened while the queue ran, and that the scores were first read "
        "by the command that printed them. The one direct look into the queue's folder is item 17 of the "
        "disclosures.",
        "QUEUE_ENDED holds 2026-12-06T02:41:15Z; the printing began at 02:48:06 UTC.",
        "harness/runs/QUEUE_ENDED; report_printed_0248.started; DISCLOSURES.md, item 17",
    ),
    (
        G,
        "The queue ran to its end, once, with every job done",
        "states",
        [
            (
                "P",
                "section 6, 'Queue'",
                "(8) Thresholds on the threshold fields. (9) The test eyes, once. (10) The freeze.",
            ),
            (
                "TASK",
                "what the coordinator says of the run",
                "The queue ended at 02:41:15 UTC on 6 December 2026 with every job done (50 trainings, the 2 "
                "jobs of the word 'trained out', 42 threshold jobs, 43 jobs on the test eyes, the second "
                "scorer on the threshold fields and on the test eyes, the comparisons, the freeze) and with no "
                "cut in force",
            ),
        ],
        "The report says that the queue ran as it was fixed, from its start to its end, with the times, and "
        "what it did: how many trainings, the two decisions of the guard, the thresholds, the test eyes, the "
        "freeze.",
        "queue.log: started 2026-12-05T13:05:20Z; 'queue ended: every job is done' at 2026-12-06T02:41:15Z. "
        "QUEUE_ENDED holds 2026-12-06T02:41:15Z.",
        "harness/runs/queue.log; harness/runs/QUEUE_ENDED; harness/runs/queue_start.json",
    ),
    (
        G,
        "Every score that a test reads was computed twice, by separate code",
        "states",
        [
            (
                "P",
                "section 6, 'Twice by separate code'",
                "Every score that a test of section 5 reads is computed by the harness and again by a second "
                "scorer that shares no code with it and reads only the saved answers and the truth files; the "
                "two must agree to 1e-6.",
            ),
            (
                "A2",
                "section 2",
                "They are held against each other twice: on the answers of the threshold fields before the "
                "first job of step 9 starts, and on all answers at the freeze.",
            ),
            ("A2", "section 2", "The queue does not read the test eyes while they disagree."),
        ],
        "The report says that two scorers that share no code computed the scores, that they were held "
        "against each other before the test eyes were read and again at the freeze, how many numbers were "
        "compared each time and the largest difference, and that they agreed. No disagreement arose, so "
        "nothing was left to the coordinator to decide.",
        "@SCORERS@",
        "harness/runs/freeze.json -> two_scorers; harness/runs/scorers_on_the_threshold_fields.json -> "
        "two_scorers, agree, written; harness/runs/rules_against_the_scorers.json",
    ),
    (
        G,
        "The numbers by which the rules were chosen were held against both scorers",
        "states",
        [
            (
                "CO",
                "A21, point 1",
                "THE NUMBERS BY WHICH THE RULES WERE CHOSEN ARE HELD AGAINST BOTH SCORERS BEFORE STEP 9.",
            )
        ],
        "The report says that the search of the seven rules on eye 6006 was held against both scorers before "
        "any test eye was read, and that they agreed.",
        "rules_against_the_scorers.json (written 2026-12-06T02:09:14Z): 364 numbers compared, largest "
        "difference 1.1102230246251565e-16, agree. Before the start of the queue the coordinator's check "
        "compared 3,668 numbers, largest difference 0.0 (DISCLOSURES, item 18).",
        "harness/runs/rules_against_the_scorers.json -> numbers_compared, largest_difference, agree",
    ),
    (
        G,
        "The digest of the freeze, with its time",
        "states",
        [
            (
                "P",
                "section 6",
                "Each gets a SHA-256 in `harness/freeze.json`, and the digest of that file goes into the "
                "report with the time (UTC).",
            )
        ],
        "The report gives the SHA-256 of the freeze file and the time it was written, and says what it "
        "names: the weights, the answers, the thresholds and the scores, 1,798 files.",
        "@FREEZE@",
        "harness/runs/freeze.json -> written, files; harness/runs/logs/the_freeze.log",
    ),
    (
        G,
        "The scores held against the freeze once more after they were printed",
        "states",
        [
            (
                "CO",
                "A25, point 2",
                "the coordinator holds scores.json (and the scores of step 11) against the digests in the "
                "freeze's file once more right after the command that prints has run, and says the outcome in "
                "the report.",
            ),
            (
                "TASK",
                "what the coordinator says of the run",
                "1,796 of them have the digest of the freeze, among them scores.json, scores_second.json, "
                "trained_out.json and test_eyes_begun.json; the two that differ are logs that gained lines "
                "after the freeze took their digests",
            ),
        ],
        "The report says the outcome of that hold: 1,796 of the 1,798 files had the digest of the freeze, "
        "the score files among them, and the two that differ are logs that gained lines after the freeze had "
        "taken their digests.",
        "This outcome stands in the coordinator's words alone: this step found no file under the experiment "
        "that holds it.",
        "(no file: the coordinator's statement of 02:51 to 02:53 UTC on 6 December 2026)",
    ),
    (
        G,
        "The reading was fixed before any test eye was read",
        "states",
        [
            (
                "A2",
                "section 4, point 3",
                "The SHA-256 of both makings and of the made-up records are written with the time into "
                "`harness/reading.sha256`",
            ),
            (
                "A2",
                "section 4, point 3",
                "before the first job of step 9 starts. The queue refuses that job without the file",
            ),
            ("RM", "the head", "so the queue scored no run on a test eye before the reading stood."),
        ],
        "The report says that the code which turns scores into words was fixed by digests before the first "
        "test eye was read, with both times, and that the queue held the same digest when it began to read "
        "them and when it froze.",
        "reading.sha256 written 2026-12-05T21:05:08Z (SHA-256 dd39401a...ddbb2). The test eyes were read "
        "from 2026-12-06T02:09:14Z on (test_eyes_begun.json, with the same digest). freeze.json -> reading "
        "-> as_when_the_test_eyes_were_first_read: true.",
        "harness/reading.sha256; harness/runs/test_eyes_begun.json -> written, reading_sha256; "
        "harness/runs/freeze.json -> reading",
    ),
    (
        G,
        "The reading was made into code twice, and the two were first held against each other blind",
        "states",
        [
            (
                "A2",
                "section 4, point 1",
                "is made into code twice, by two makers who share no code and do not read each other's.",
            ),
            (
                "A2",
                "section 4, point 5",
                "both are run on the real records and only this is printed: for each row, whether the two "
                "agree in the word and in every number to 1e-9. Where they differ, the coordinator decides in "
                "writing which making holds, from the names of what differs and from made-up records alone. "
                "Then scores and words are printed, in one step.",
            ),
        ],
        "The report says that two makings of the reading were run on the real record, that the first thing "
        "printed was 'agree' for each of the seven rows, that scores and words followed in the same step, "
        "and that making 1 is the one quoted. They agreed in every row, so the coordinator had nothing to "
        "decide between them.",
        "report_printed_0248.txt: 'agree' for S1, S2, S2x, S3, S4, S4-K and S5; the command ran once, "
        "02:48:06 to 02:51:05 UTC on 6 December 2026, exit code 0, nothing on the error stream. "
        "making_1.json and making_2.json are the same bytes (SHA-256 57410f17...fbcbce).",
        "report_printed_0248.txt, lines 1 to 8 and 88 to 95; report_printed_0248.started, .exit, .err; "
        "harness/runs/makings/making_1.json, making_2.json",
    ),
    (
        G,
        "What the sameness of the two makings shows, and what not",
        "states",
        [
            (
                "DI",
                "item 25",
                "So the sameness says that both makings do what that format says on this record. It does not "
                "say by itself that the format reads the fixed texts rightly",
            ),
            (
                "DI",
                "item 24",
                "both makings were written by workers of one kind, from one task text and the same documents, "
                "so that their agreement is weaker evidence than the agreement of two people who work apart",
            ),
        ],
        "The report says plainly how much the agreement of the two makings is worth: it shows that both do "
        "what the written format says; that the format reads the fixed texts rightly rests on the worked "
        "answers of 115 made-up cases and on the readers of the format.",
        None,
        "DISCLOSURES.md, items 24 and 25; reading/fixed.json -> for_the_coordinator (point 5)",
    ),
    (
        G,
        "A fault found after a score was seen is not mended in silence",
        "states",
        [
            (
                "A2",
                "section 4, point 3",
                "A fault found after a score was seen is not mended in silence: the report gives the word by "
                "the code as fixed, and beside it the word by the mended code.",
            )
        ],
        "If a fault of the reading is found before the report is written, the report gives the word by the "
        "code as fixed and beside it the word by the mended code. If none is known, it says that none is "
        "known.",
        "No such fault is named in the files that this step read.",
        None,
    ),
    (
        G,
        "From the printing on everything is open, and nothing is changed",
        "states",
        [
            (
                "A2",
                "section 4, point 5",
                "From then on everything is open, and nothing is changed: no threshold, no number of a rule, "
                "no margin, no line of either making.",
            )
        ],
        "The report says that since the scores were printed no threshold, no number of a rule, no margin and "
        "no line of the reading was changed.",
        None,
        None,
    ),
    (
        G,
        "The two test eyes were read once, and they are no longer unseen",
        "states",
        [
            ("A2", "section 7, 'The rule'", "Each run is read on the test eyes once."),
            (
                "TASK",
                "what the reading gave",
                "that the two test eyes were read once and their scores printed, so that they are no longer "
                "unseen for whatever follows",
            ),
        ],
        "The report says that every run was scored on eyes 6007 and 6008 once, by the queue's own step, that "
        "these scores were printed, and that the two eyes are therefore no longer unseen for anything that "
        "follows. The earlier reads of a test eye are in the disclosures (items 1, 5, 9, 12 and 13).",
        "The test eyes were read from 2026-12-06T02:09:14Z on.",
        "harness/runs/test_eyes_begun.json -> written, first_job; harness/runs/queue.log",
    ),
    (
        G,
        "What the step that fixed the reading could not settle",
        "states",
        [
            (
                "FX",
                "for_the_coordinator, point 5",
                "It did not stop the fixing; the coordinator may want a sentence on it in the report.",
            ),
            ("FX", "for_the_coordinator, point 6", "ONE PLACE WHERE THE TWO MAKINGS STILL PART (place 50)"),
            (
                "FX",
                "for_the_coordinator, point 7",
                "FOR THE REPORT, FROM THE LIST: the comparisons at an edge (place 1); the other reading of "
                "'within' for S2x (4, 5); whether each row that called had its seeds trained at its steps "
                "(23); no summary word of a row under the guard (30); a helper that ends the process ends the "
                "making with the helper's exit code, 0 among them, and without a reading (47); a row whose "
                "helper failed in a call has the sentence of a record of another form though the record is as "
                "the harness writes it (57); the answers by construction hold no sentences (A26, point 21 "
                "(d)).",
            ),
        ],
        "The report has a sentence on the one function that came out alike in both makings (the test "
        "'within'), names the one place where the two makings still part and says that it cannot arise under "
        "the harness, and holds each of the seven things that the list names for the report.",
        "Each of the seven is an entry of this list: the edges, 'within' for S2x, the seeds at the steps of "
        "the row, no summary word, the helper that ends the process, the helper that fails in a call, the "
        "answers without sentences.",
        "reading/fixed.json -> for_the_coordinator (points 5, 6 and 7); reading/SILENCES.md, places 50 and 64",
    ),
    (
        G,
        "The time of a making, and the room of the reading's folder",
        "states",
        [
            (
                "FX",
                "for_the_coordinator, point 8",
                "A real record with large spreads may need more than the hour",
            ),
            ("FX", "for_the_coordinator, point 9", "THE BOUND OF 30 MB ON reading/ WAS NOT KEPT FOR MOMENTS."),
            ("DI", "item 25", "Each making ran once, in a process of its own (about 90 seconds each)"),
        ],
        "The report says that each making ran once and well within its hour, and it names, with the things "
        "that were not as planned, that the bound of 30 MB on the reading's folder was passed for moments "
        "while the reading was fixed. No item of the disclosures holds this last point.",
        "By the step that fixed the reading: 33,144 KB at 20:38 UTC for under a minute and 30,828 KB at 20:49 "
        "UTC; 27,712 KB afterwards.",
        "reading/fixed.json -> for_the_coordinator (points 8 and 9)",
    ),
]
