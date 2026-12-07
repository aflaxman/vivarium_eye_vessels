## D. THE GUARDS

This section says what stood guard over the reading, and that each part ran as it was fixed. None of it holds one arm against another.

### D.1 Trained out

The guard gave every row its word; the section 'THE GUARD' above has its numbers. Three things more.

**It was computed again.** A third hand, which wrote neither making, wrote the rule down from the fixed texts and then computed the guard again from the records of the trainings (`harness/runs/{arm}_s0/record.json` and the records of the twins, key `fixed_windows_lumen_loss`): the 28 losses, 14 ratios and 14 words are those of `trained_out.json`, with a largest difference of 0.0. Each of the 14 twins is the run that the text names: seed 0 again, the same files with the same digests, the same family and fields, the same window, batch and rate (`report/third.json` -> `the_guard`). The step that made the tables held the same: each ratio is the second loss over the first, and each word lies on the side of the line that its ratio has (`report/tables/checks.json`).

**What is not known.** Two things. At how many steps arm R would be trained out is not known: the guard measured that 2,000 steps and 4,000 steps were not enough by its line, and no text names a longer twin. And the text asks the line of seed 0 only, and each arm has one twin of 8,000 steps; so how far the ratio at 4,000 steps moves from seed to seed is not known.

**Beside the guard, and read by no rule: how far a ratio moves from one training to the next.** Arm R's ratio lies 0.0026 from the line. A reader who weighs that needs to know how far such a ratio moves between two trainings that differ in their random numbers alone. The records hold it for 2,000 steps. The six arms that were trained again have runs of 2,000 steps and of 4,000 steps for seeds 1 and 2 as well. Each is a training of its own from its first step, and the run of 4,000 steps draws other windows than the run of 2,000 steps, as a twin does. Every run wrote its loss on the same 64 windows into its record. So the ratio from 2,000 to 4,000 steps can be worked out for three seeds of these arms. The text does not ask for it. The guard reads seed 0 alone, no rule reads the other two, and no word changes by them.

[[T:seeds]]

Keys: `harness/runs/{arm}_s{seed}/record.json` and `harness/runs/{arm}_s{seed}_4000/record.json` -> `fixed_windows_lumen_loss`; the freeze names every one of these records. Between the three seeds of an arm the ratio differs by [[V:least_span]] to [[V:greatest_span]] (computed here: the largest ratio of an arm less its smallest; the least and the greatest of the six arms). At 4,000 steps there is one twin of 8,000 steps an arm, so no such spread can be given there, where the deciding word was given. The report draws nothing from these numbers, and it tells no word that another seed 'would have given': the table has no column for the side of the line.

### D.2 The largest vessel, and the rows

The other two guards of the protocol (section 5): [[Q:P.guards23]] Both were kept in what is printed: K2 stands in both forms beside the share of the largest run (section C, rows S4-K and S5; Annex 3.5), and L and U stand in three rows with their recalls (section C; Annex 3.2 and 3.3). No word rests on them here.

### D.3 The cuts: none

A cut would have dropped trainings if time had run out. Addendum 2 (section 5): [[Q:A2.5.budget]]. No budget of hours stood when the queue started (`harness/runs/queue_start.json` -> `budget_stood`: false), and the number of cuts in force when the queue's first job on the test eyes started is 0 (`harness/runs/test_eyes_begun.json` -> `cut`; the same in every row of making 1). Nothing was cut: every arm, every seed and every twin was trained.

### D.4 Seeds 3 and 4, and step 11

The rule has one second try. Where a row comes out 'not decided' by its tests, two more seeds are trained, once: [[Q:A1.A15.seeds]] (addendum 1, A.15, point 3). And then no more (protocol, section 5): [[Q:P.nomargin]]

**No row called the second try.** A row under the guard's word calls none (FORMAT, 2.5: [[Q:F.2.5.called]]). In making 1 the key `seeds_3_and_4` is `called`: false, `arms`: none, `trained`: false in all seven rows.

**Step 11 was not started.** Step 11 of the queue is the training of seeds 3 and 4. The files `step_11.json`, `STEP_11_ENDED` and `scores_step_11.json` do not stand in `harness/runs`. A fault of step 11 had been found when the queue had scored no network yet, and a mend had been fixed by digest (amendment A27; section F, items 19 and 22). The mend was not put in place: [[Q:C.A27.3]] (A27, point 3). The harness stayed as the gate had passed it. No row called, so there is no row of which to say whether its seeds were trained at its steps.

**No five-seed numbers.** [[Q:A1.A15.five]] (addendum 1, A.15). No arm has seeds 3 and 4, so no such number stands beside any row (`comparisons_on_five_seeds` is `null` in all seven rows).

### D.5 The gate before the queue

The volumes and the code were checked before any training. What the gate asks of the families (addendum 1, B.6): [[Q:A1.B6.gate]] And (protocol, 2.7): [[Q:P.gate.asks]] The gate passed on 5 December 2026 at 12:44:27 UTC, with all 16 of its steps (`gate/report.md`: 'Verdict: PASSES'; `gate/gate.json` -> `passes`). In plain words: the three formed families passed the checks, the control family (the stack as built) failed them as it must, and no label writes the input. The gate's word on the tube fields is in section C, row S4.

### D.6 The queue, and who saw what

**The queue ran once, to its end.** It started on 5 December 2026 at 13:05:20 UTC and ended on 6 December at 02:41:15 UTC with the line 'queue ended: every job is done' (`harness/runs/queue.log`, `QUEUE_ENDED`, `queue_start.json`). Its last steps in the protocol's order (section 6): [[Q:P.queue.order]] It ran 143 jobs, none with another exit code than 0: the search of the rules on eye 6006, 50 trainings, the two words of the guard (at 2,000 and at 4,000 steps), 42 jobs of thresholds, the second scorer on the threshold fields, the two scorers held against each other there, the search of the rules held against both scorers, the rules on the test eyes, 42 runs on the test eyes, the second scorer, and the freeze (Annex 7.6).

**Who opened a score, and when.** The rule (addendum 2, section 4, point 5): [[Q:A2.4.5a]]. By the coordinator's account nobody opened a score while the queue ran, and the command that printed the scores, begun at 02:48:06 UTC, was the first outside the queue to read them. No file can show that nobody opened a file. What the files show is this: the file `QUEUE_ENDED` holds 02:41:15 UTC and the printing began at 02:48:06 UTC (`report_printed_0248.started`); and the command that prints the scores refuses to run before `QUEUE_ENDED` stands (`harness/README.md`). What the coordinator had read of the scores when this report was ordered, at 02:55 UTC, is written down (amendment A28, point 5): [[Q:C.A28.5]]. The one direct look into the queue's folder, at its start, is item 17 of section F; no record and no score was opened then.

**The queue scored 42 of the 50 trained networks on the test eyes, each once, and the eyes are no longer unseen.** The rule (addendum 2, section 7): [[Q:A2.7.once]] The same section says what 'read once' covers: [[Q:A2.7.after0407]] Every run that has scores (42 of the 50 trainings; the eight twins that only the guard reads have none) was scored on eyes 6007 and 6008 once, by the queue's own step; its first job on the test eyes started at 02:09:14 UTC on 6 December (`test_eyes_begun.json` -> `first_job`, `written`). These scores are printed. So the two eyes are no longer unseen for anything that follows. 'Read once' is not the whole of it: before any training of the queue, a trial of the scoring code had read one scan of test eye 6007, and three more reads of a test eye scored no method (section F, items 1, 5, 9, 12, 13 and 28).

### D.7 The two scorers

[[Q:P.twice]] (protocol, section 6). Addendum 2 (section 2): [[Q:A2.2.twice]] And: [[Q:A2.2.noread]]

| when | numbers compared | largest difference | disagreements | agree |
|---|---|---|---|---|
| on the answers of the threshold fields, before the queue's first job on the test eyes (written 2026-12-06T02:06:52Z) | 7,974 | 5.204170427930421e-18 | 0 | true |
| on all answers, at the freeze (written 2026-12-06T02:41:14Z) | 23,748 | 5.551115123125783e-17 | 0 | true |

Keys: `harness/runs/scorers_on_the_threshold_fields.json` and `harness/runs/freeze.json` -> `two_scorers`. The second scorer made what the scan could show itself, as the rule asks. The two never disagreed, so nothing was left to the coordinator to decide.

**The search of the rules was held against both scorers.** [[Q:C.A21.1]] (amendment A21, point 1). Before the queue's first job on the test eyes: 364 numbers compared, largest difference 1.1102230246251565e-16, agree (`harness/runs/rules_against_the_scorers.json`, written 2026-12-06T02:09:14Z). Before the queue started, the coordinator's own check had compared 3,668 numbers with a largest difference of 0.0 (section F, item 18).

**One score was computed once.** [[Q:P.once]] (protocol, section 6). It is the area under precision against recall (Annex 3.8); no rule reads it.

**Which scorer the words were read from.** [[Q:F.1.1.scorer]] (FORMAT, 1.1). The harder way, a test that holds only by the numbers of both scorers, stands in no text and was not built. In its place the report lists the differences that lie at an edge of a test: [[Q:C.A26.7]] (amendment A26, point 7). Of the 92 differences of the seven rows in both sets of runs, none lies at an edge. The least distance of all is 0.000152 (row S3, runs of 2,000 steps, `R-Z.L.all`: its first d_i and the bound +b; Annex 8). Under the guard no word rests on a difference, so no other word is owed.

**In how many volumes a score was no number: in none.** [[Q:A2.1.5.nonumber]] (addendum 2, 1.5). Counted from the scores of every volume: 0 of 39,984 numbers of a volume of the runs and 0 of 6,920 of the rules (Annex 5). The 'nan' of the file that was printed at 02:48 UTC are not such scores: there a run does not have the score at all (a 2D reference has no L, U or K3).

**Held once more.** The third hand held every score that a test reads, volume by volume, against the second scorer's file: 7,932 numbers, largest difference 5.6e-17 (`report/third.json`).

### D.8 The freeze

[[Q:P.freeze.digest]] (protocol, section 6). The freeze file `harness/runs/freeze.json` was written on 6 December 2026 at 02:41:14 UTC. Its SHA-256 is `b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97`. It names 1,798 files with their digests: the weights, the answers, the thresholds and the scores (Annex 7.2).

**Held again after the printing.** Amendment A25 (point 2) asks the coordinator to hold the scores against the freeze once more after the scores were printed. The outcome stands in `followup/hold_after_printing/hold.json` (amendment A28; held at 03:37:43 UTC on 6 December): of the 1,798 files 1,796 have the digest of the freeze and none is missing; among the 1,796 are `scores.json`, `scores_second.json`, `trained_out.json` and `test_eyes_begun.json`. The two that differ are logs that gained lines after the freeze had taken their digests: `logs/the_freeze.log` (the digest is that of the empty file) and `queue.log` (the digest is that of its first 20,727 bytes). The step that made the tables found the same (Annex 7.4).

### D.9 The reading and its two makings

**Fixed before the queue's first job on the test eyes.** Addendum 2 (section 4, point 3): [[Q:A2.4.3a]] [[Q:A2.4.3b]]. The digest file `harness/reading.sha256` was written on 5 December 2026 at 21:05:08 UTC (its own SHA-256: `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2`). The queue's first job on the test eyes started five hours later, at 02:09:14 UTC, and the queue held the same digest then and at the freeze (`test_eyes_begun.json` -> `reading_sha256`; `freeze.json` -> `reading`). A trial of the scoring code had read one scan of a test eye 17 hours before the reading was fixed, before any training (section F, items 1 and 28).

**What was known of the guard's words when the reading was fixed.** The queue wrote the guard's words for 2,000 steps at 16:54:34 UTC on 5 December, four hours before the reading was fixed (`harness/runs/queue.log`). The fixed text lets them be seen (addendum 2, section 4, point 5): [[Q:A2.4.5seen]] The rest is the coordinator's account (section F, item 29). At 17:06 UTC the coordinator saw from the counts of the queue's progress that six arms were being trained again: so that at least one arm of every row was not trained out at 2,000 steps, and not which. From then on the names of the runs in the queue's log lines showed which six arms had runs of 4,000 steps. The coordinator first opened `trained_out.json` at 02:51 UTC on 6 December, after the scores were printed. The makers of the reading and those who compared the makings had no leave to open the queue's folder, and none reports having opened it; no file can show more than that. Three points of the coordinator's amendment on the silences were written after 17:06 UTC with that knowledge (points 22, 23 and 24, at 17:08, 17:40 and 19:09 UTC); they are on the name of a best rule, on what counts as no number and on the helper, and none of them is on the guard. The reading's last rounds of comparison ran after it too. What stood before the first word was written: the protocol's rule for an arm that is not trained out (02:23 UTC), the harness that computes the word (the gate passed at 12:44 UTC), and every point of the amendment up to point 21 (the last at 16:38 UTC), the points on the guard among them (points 14, 18 and 20, at 14:20, 15:05 and 15:49 UTC). The words for 4,000 steps, which gave every row its word, were written at 01:48 UTC on 6 December, after the reading was fixed.

**Made twice, and first held against each other blind.** The reading [[Q:A2.4.1]] (addendum 2, section 4, point 1). Once the queue had ended (point 5): [[Q:A2.4.5b]] So it went. The command ran once, from 02:48:06 to 02:51:05 UTC on 6 December 2026, with exit code 0 and nothing on its error stream. It printed 'agree' for each of S1, S2, S2x, S3, S4, S4-K and S5, then the scores, then the words (`report_printed_0248.txt`, 95 lines). The two agreed in every row, so the coordinator had nothing to decide between them. Making 1 is the one that this report quotes; the two files are the same bytes (one SHA-256, 69,644 bytes each).

**What that sameness shows, and what not.** [[Q:D.25]] (section F, item 25). And the two makers are less apart than two people would be: [[Q:D.24]] (item 24). The second half of that sentence matters under this outcome: every word of this report comes from one rule of the format (2.5), which both makings read alike. One thing stands beside it: the third hand, which read neither making and of the format only its first part, came to the same word for every row from the fixed texts (`report/third.json` -> `the_guard` -> `rows_and_arms`). That the format reads the fixed texts rightly rests on other things: the answers of 115 made-up cases, worked from the written rule by someone who wrote neither making, and the readers who held the format against the texts. One function, the test 'within', came out alike in both makings down to its names; whether the two makers kept apart cannot be settled from the files (section F, item 24).

**Computed again by a third hand.** The third hand that wrote the rule down from the fixed texts computed the deciding numbers again from the frozen scores: the 310 numbers that the rows' tests read (every d_i, mean and standard deviation of the 31 differences, in both sets of runs) lie within 1e-16 of both makings, and the words, the steps, the calls and the cuts are the same (`report/third.json`). In one place its reading parts from the makings: place 11 of the list of silences (section G), in its part on when a difference is decided. It is about eight differences: R less the best rule in the capillary rows of L and of U (row S1) and X less Z in L and in U (row S3), each from both sets of runs. For these the makings hold a bound of +0.02; the third hand holds no bound. The +0.02 is the reading that the coordinator's amendment took before the reading was fixed (A26, point 6): such a difference is decided when it counts, with either sign, or stays at or below the bound. It is the harder reading, because it gives fewer second tries. 'No bound' is the third hand's own reading of the table of section 5, which names only 'counts' for these differences. The text is silent. The two readings differ in the bound of these eight differences, and so in whether five of the 62 differences are 'decided' for the call of seeds 3 and 4; they differ in no number, in no word and in no call. Under the guard's word no row calls, by either reading (`report/third.json` -> `against_the_makings` -> `where_my_reading_parts_from_the_makings`). The tables of section C print the making's 0.02 in the column b of these differences. The step that made the tables worked every d_i, mean and standard deviation of making 1 out again from `scores.json` as well, with nothing apart (`report/tables/checks.json`).

**No fault of the reading is known.** The rule for one (addendum 2, section 4, point 3): [[Q:A2.4.3c]] None was found before this report was written, so there is no second word to give.

**Since the printing nothing was changed.** [[Q:A2.4.5c]] (addendum 2, section 4, point 5).

**Three states that could not arise, and did not.** (1) In one place the two makings still part: a helper file that gives its function only when it is asked ([[Q:S.50]], place 50 of the list in section G). No record of the queue and no run under the harness can reach that place. (2) A making could end with exit code 0 and without a reading in one state that the frozen helper cannot bring about: [[Q:C.A26.24c]] (amendment A26, point 24 (c)). The harness refuses a making that wrote no file. It did not arise: both makings wrote their file. (3) A row whose helper fails in a call would have no word. It did not arise: every row of making 1 has a word, and none has the key `not_read_because`.

**The time and the room.** Each making ran once, in a process of its own, in about 90 seconds; the limit was an hour. The bound of 30 MB on the reading's folder was passed for moments while the reading was fixed (section F, item 26).
