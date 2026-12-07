# The report of stage S, mended: every finding, and what was done

Written at 05:45 UTC on 6 December 2026 (the clock was read in the step that wrote this line). The same list stands in `report/fix.json`, in full.

Two readers read the report: one attacked every claim (`report/attack_claims/for_the_writer.md`, 14 findings), one looked for what is left out (`report/attack_missing/for_the_writer.md`, 39 findings). A third hand computed the deciding numbers again (`report/third.json`). The coordinator ruled on what the readers asked (`COORDINATOR.md`, amendment A29, eight points) and added items 28, 29 and 30 to `DISCLOSURES.md`. Where a finding and a ruling meet, the ruling was taken.

**The count.** Of the 53 findings, 51 are changed, 1 is changed in part and 1 is not changed. The third hand's point is changed and counted apart.

**How it was mended.** The prose was changed in `report/build/parts` and in `report/build/owner/for_the_owner.md`; `report.md` and `summary_for_the_owner.md` were built from them by `report/build/build_report.py` and `report/build/build_owner_page.py`. Neither was written by hand. The copies of before stand in `report/before_the_fix/`.

For each finding below: what the reader found, what was opened to check it, the decision, and the new sentence or the reason.

## The reader who attacked every claim (14 findings)

### claims 1: changed

- **The finding.** The page for the owner: the guard did not measure how long the networks need.
- **Opened.** harness/runs/trained_out.json (R: ratios 0.9473983504001829 and 0.9474119908786526, both 'not trained out'); protocol, section 11; COORDINATOR.md, A29, point 7.
- **Where.** build/owner/for_the_owner.md; parts/10_brief.md; parts/20_guard.md; parts/50_guards.md (D.1); parts/90_follows.md (H.4)
- **New.** Page: "'Still learning' means: a new training from its first step, with twice the steps, its schedule stretched and other windows, ended with a loss over 5 % lower. The main network, which every question reads, ended 5.26 % lower, from 2,000 steps and 4,000. How many steps suffice is not known." Report (THE GUARD): "The guard does not say how many steps would be enough. It did not measure that, and no file holds it."

### claims 2: changed

- **The finding.** 'Before any test eye was read', 'read once', 'read for the first time', 'before any network was trained' say too much.
- **Opened.** DISCLOSURES.md, items 1, 12 and 28; addendum 1, its head (four trial runs of 20 steps, 03:49 to 03:51 UTC, and the trial of 03:58); addendum 2, its head, 6.7 and section 7; harness/runs/test_eyes_begun.json (first_job, written); COORDINATOR.md, A29, point 1.
- **The ruling.** A29, point 1
- **Where.** the head of the report and A; B (text and table of times); D.3, D.4, D.6, D.7, D.9; F (items 19 to 22, 28); G; the annex (four sentences of the cut tables, replaced by build_report.py); the page
- **New.** Head: "Its rule was fixed in writing before any run of the experiment was trained ... One thing came before two of the three texts: a trial of the scoring code, with a network of 20 steps, had read one scan of a test eye four minutes before addendum 1 was fixed (section F, item 1)." B: "the protocol before anything was trained, the two addenda before any run of the experiment was trained." Table of B: "the queue's first job on the test eyes starts (the reads before any training are in section F)". D.9: "Fixed before the queue's first job on the test eyes." D.6: "The queue scored every trained network on the test eyes once, and they are no longer unseen. ... 'Read once' is not the whole of it: before any training of the queue, a trial of the scoring code had read one scan of test eye 6007 ..." Annex 7.1 and 7.5: "before the queue's first job on the test eyes", "the queue's first job on the test eyes started". Where a quoted older sentence stands (the head of SILENCES.md in G; the table of 2.1 in B), the report says what it means.

### claims 3: changed

- **The finding.** The page for the owner: on a signal volume the texts are not silent.
- **Opened.** protocol, section 5 (the table, rows S1 and S2; the sentence of defaults); making_1.json (S2: word); COORDINATOR.md, A29, point 2.
- **The ruling.** A29, point 2
- **Where.** build/owner/for_the_owner.md; parts/10_brief.md; parts/90_follows.md (H.3)
- **New.** Page: "A volume with random physics and a signal volume are not earned: both need a pass of S2." H.3: "A signal volume: not earned. The table of the rule asks 'if S2 passes' for it, in both of its cells on S1, and S2 has no pass. The sentence of defaults beside the table names less ... the fixed texts do not say whether the guard's word counts as 'has not failed'. ... Which of the two places is to hold in a later experiment is the owner's to say."

### claims 4: changed

- **The finding.** The stage on real volumes: 'the texts are silent' is the softer of two readings.
- **Opened.** protocol, section 5 (guard 1), 7.2, 7.3 (R1, R3) and 7.5; addendum 1, A.12; addendum 2, its head (the tie rule); COORDINATOR.md, A10 and A29, point 3.
- **The ruling.** A29, point 3
- **Where.** parts/90_follows.md (H.6); parts/10_brief.md; build/owner/for_the_owner.md
- **New.** H.6, 'Whether the first guard reaches stage R: two readings': "Read so, the guard reaches stage R: a reading there that takes a difference from arm R has no word as R stands. Read the other way, the guard was asked in stage S alone, and stage R reads the frozen weights as they are. The texts do not say which holds. Their rule for a tie takes the harder reading (quoted in H.2); it is worded for the reading of section 5, and no text says that it reaches this place." 'The coordinator's ruling': "It is a ruling of the coordinator and no fixed text (amendment A29, point 3, written at 05:17 UTC on 6 December 2026): 'until the owner decides otherwise the harder reading holds, and no stage R is started on the weights of 3D-1'. The decision is the owner's." Page: "On real volumes the texts read two ways; the coordinator rules for the harder until the owner decides: nothing starts on these weights."

### claims 5: changed

- **The finding.** 'It prints no outcome of a test': the column 'caught nine times in ten' and place 6 of section G print one.
- **Opened.** making_1.json (92 comparisons, 33 with caught_nine_in_ten null; counted again here); reading/SILENCES.md, place 6; protocol, section 5; COORDINATOR.md, A29, point 4.
- **The ruling.** A29, point 4 (the column stays; one plain sentence on what an empty cell is; pointers in the place of the lists)
- **Where.** parts/40_answers.md ('How to read this section', point 1 and the paragraph on the column; the six paragraphs 'How sharp the test was'); parts/80_silences.md (place 6)
- **New.** "It gives no word of a test and no summary word of a row, because no test gave a word here. One column of the tables shows an outcome of a test all the same ..." and: "The reading gives the number for a difference that does not count at its margin and leaves it out for one that does. So an empty cell (`null`) in that column shows that the difference counted at its margin. Under the guard this is no word and no finding: a difference of an arm that is not trained out may count only because one side has come further. The report reads nothing from it." Each 'How sharp the test was' now reads: "See the column 'caught nine times in ten' of the two tables of differences above."

### claims 6: changed

- **The finding.** The page: the two scorers did not agree on 'every score'.
- **Opened.** protocol, section 6 ('Twice by separate code'; 'The score without a threshold is computed once'); harness/runs/freeze.json -> two_scorers.
- **Where.** build/owner/for_the_owner.md; parts/10_brief.md
- **New.** "Two scorers agreed on every score that a test reads"

### claims 7: changed

- **The finding.** 'No word at all', 'has no word': every row has a word.
- **Opened.** making_1.json (S1 and S4-K: word 'not decided: not trained out').
- **Where.** parts/40_answers.md (row S1); parts/90_follows.md (H.1 and the table of H.2)
- **New.** "S1 has the guard's word and no word of a test: no pass, no fail and no plain 'not decided'." and "S4-K has the guard's word and no word of its tests."

### claims 8: changed

- **The finding.** Section F, item 1: three things that addendum 2 asks the report to say are missing; item 12 (c) is thinned.
- **Opened.** addendum 2, section 7 ('What the report says, in its section on what was not as planned: the sentences above'); DISCLOSURES.md, items 1 and 12.
- **Where.** parts/70_not_as_planned.md (items 1 and 12)
- **New.** "At 03:58, before any training and four minutes before addendum 1 was fixed, the builder of the scoring code tried it on the held scan 0 of test eye 6007, a volume of version 2's forms (the depth physics that addendum 1 then changed): a network of 20 steps, and the rules with numbers searched on scan 0 of eye 6006. The writer of addendum 1 did not open the outputs." Item 12: "(c) Before 04:02 the second reader of addendum 1 ran the noise rule on the zones of eye 6007; addendum 1 quotes it (B.5)."

### claims 9: changed

- **The finding.** The page: 'could not answer' is a judgement that nothing measured.
- **Opened.** the page; the report's own sentences in A and H.1.
- **Where.** build/owner/for_the_owner.md
- **New.** "Stage S did not answer its questions."

### claims 10: changed

- **The finding.** The page: 5.3 % where the report has 5.26 %.
- **Opened.** harness/runs/trained_out.json (1 less the ratio: 5.2602 % and 5.2588 %).
- **Where.** build/owner/for_the_owner.md
- **New.** "The main network, which every question reads, ended 5.26 % lower, from 2,000 steps and 4,000."

### claims 11: changed

- **The finding.** 'Nobody opened a score while the queue ran' is told as a fact of the files.
- **Opened.** harness/runs/QUEUE_ENDED; report_printed_0248.started; harness/README.md (print_scores.py refuses without QUEUE_ENDED); COORDINATOR.md, A28, point 5; DISCLOSURES.md, item 17.
- **Where.** parts/50_guards.md (D.6)
- **New.** "Who opened a score, and when. ... By the coordinator's account nobody opened a score while the queue ran, and the command that printed the scores, begun at 02:48:06 UTC, was the first outside the queue to read them. No file can show that nobody opened a file. What the files show is this: the file `QUEUE_ENDED` holds 02:41:15 UTC and the printing began at 02:48:06 UTC (`report_printed_0248.started`); and the command that prints the scores refuses to run before `QUEUE_ENDED` stands (`harness/README.md`)."

### claims 12: changed

- **The finding.** Rows S4-K and S5: which half of addendum 1, A.10, 'does not hold'.
- **Opened.** addendum 1, A.10, point 3.
- **Where.** parts/40_answers.md (rows S4-K and S5); met.md, note 3
- **New.** "Both sides were held to the guard, and arm R did not meet it. So in this run a difference may be how far each has come."

### claims 13: changed

- **The finding.** 'No ratio lies within 0.0005 of the line' is a bound made to measure.
- **Opened.** harness/runs/trained_out.json (Z at 4,000 steps: 0.9505219084311427).
- **Where.** parts/20_guard.md
- **New.** "The nearest ratio lies 0.000522 from the line (Z at 4,000 steps, on which no row's word rests); R's two lie 0.0026 from it."

### claims 14: changed

- **The finding.** D.1, the table of seeds 1 and 2: numbers that the texts do not ask for; if it stays, without the column 'ratio less line'.
- **Opened.** the 36 records harness/runs/{arm}_s{seed}[_4000]/record.json (read by build_report.py, which holds seed 0 against trained_out.json); COORDINATOR.md, A29, point 5.
- **The ruling.** A29, point 5 (the ratios stay, under a head that says that no rule reads them). The ruling does not speak of the column; it is taken out by the files: the text asks the line of seed 0 only, and the column told the side of the line for seeds that the guard does not read.
- **Where.** parts/50_guards.md (D.1); build/build_report.py (seeds_table)
- **New.** Head: "Beside the guard, and read by no rule: how far a ratio moves from one training to the next." After the table: "At 4,000 steps there is one twin of 8,000 steps an arm, so no such spread can be given there, where the deciding word was given. The report draws nothing from these numbers, and it tells no word that another seed 'would have given': the table has no column for the side of the line."


## The reader who looked for what is left out (39 findings)

### missing 1.1: changed

- **The finding.** What a twin is, is not said: the guard holds two whole trainings against each other.
- **Opened.** protocol, 4.2 and 12.6; addendum 2, 1.6; harness/train.py (rate_factor; generator_seed); the records of R_s0, R_s0_4000, R_s0_8000, R_s1, R_s1_4000 (generator_seed); COORDINATOR.md, A29, point 7.
- **The ruling.** A29, point 7
- **Where.** parts/20_guard.md ('What a twin is'); parts/10_brief.md (A and the words 'rate, schedule', 'Twin'); build/owner/for_the_owner.md
- **New.** "What a twin is. A twin is not the first training watched for longer. It is a new training from its first step. ... Each number of steps is a training of its own, with its own schedule. ... The weights at the end are the ones that count. ... A twin draws other windows than the run that it is held against. ... So the guard holds two whole trainings against each other. 'Still learning' is short for this: trained anew with twice the steps, the arm's loss ended more than 5 % lower."

### missing 1.2: changed

- **The finding.** The first words of the guard existed four hours before the reading was fixed, and the report does not say so.
- **Opened.** harness/runs/queue.log, lines 44 and 45 (16:54:34 UTC); COORDINATOR.md, A26 (the times of points 14, 18, 20, 21, 22, 23, 24) and the head of A27; addendum 2, section 4, point 5; DISCLOSURES.md, item 29.
- **The ruling.** A29, point 6 (item 29 of the disclosures is told)
- **Where.** parts/30_done.md (the table of times); parts/50_guards.md (D.9); parts/70_not_as_planned.md (item 29); parts/80_silences.md
- **New.** Table of B: "5 December, 16:54 | the guard's words for 2,000 steps are written". D.9: "What was known of the guard's words when the reading was fixed. The queue wrote the guard's words for 2,000 steps at 16:54:34 UTC on 5 December, four hours before the reading was fixed ... The rest is the coordinator's account (section F, item 29). ... The makers of the reading and those who compared the makings had no leave to open the queue's folder, and none reports having opened it; no file can show more than that."

### missing 1.3: changed

- **The finding.** The trial on a test eye is told without the sentence that it came before two of the three fixed texts.
- **Opened.** addendum 2, section 7 and 6.7; addendum 1, its head; DISCLOSURES.md, items 1 and 12.
- **Where.** the head of the report; parts/30_done.md (text and table of times); parts/70_not_as_planned.md (item 1)
- **New.** B: "When the protocol was fixed, no volume of a test eye existed ... The two addenda were fixed after volumes of a test eye had been made and read four times, between 03:19 and 04:02 UTC, among them a trial of the scoring code with a network of 20 steps on one scan of test eye 6007 (section F, items 1 and 12). ... The two addenda change rows S3, S4-K and S5, the rate e and the depth physics." Table: "5 December, 03:19 to 04:02 | volumes of a test eye are made and read four times, before any training of the queue ..."

### missing 1.4: changed

- **The finding.** Stage R: section H.6 is cut short, and the page narrows it to 'which weights'.
- **Opened.** addendum 1, A.12 (entry 6: the three cases; R0; the price); protocol, 7.3 (R1; R3, item 3); trained_out.json (N, 2D-V, R0); COORDINATOR.md, A29, point 3.
- **The ruling.** A29, point 3
- **Where.** parts/90_follows.md (H.6); parts/10_brief.md; build/owner/for_the_owner.md
- **New.** H.6 has now: what the texts fix; 'Which arm stage R reads' with the three cases of entry 6 in the texts' words, each beside the guard's word of the arm that is read; "The price of the second case is said in the text: 'with tails removed, stage R can refute and cannot show a gain'."; 'Which weights' ("For arm R, for arm N and for 2D-V, which were trained again, the texts do not say whether stage R reads the weights of 2,000 steps or those of 4,000 steps."), with the line of R3; the two readings; the coordinator's ruling.

### missing 1.5: changed

- **The finding.** The page says that the texts are silent on a signal volume; H.3 says more.
- **Opened.** as claims 3.
- **The ruling.** A29, point 2
- **Where.** build/owner/for_the_owner.md; parts/10_brief.md; parts/90_follows.md (H.3)
- **New.** As claims 3: "A volume with random physics and a signal volume are not earned: both need a pass of S2."

### missing 1.6: changed

- **The finding.** The page says that the guard 'measured how long these networks need'; the report does not say what is not known.
- **Opened.** trained_out.json; harness/runs/freeze.json (six files *_s0_8000/weights.pt); scores.json (no run of 8,000 steps).
- **Where.** the page; parts/50_guards.md (D.1); parts/90_follows.md (H.4)
- **New.** H.4: "At how many steps arm R would be trained out is not known. The guard measured that 2,000 steps and 4,000 steps were not enough by its line, and it measured no more. What the files hold beyond that: the weights of the six twins of 8,000 steps are named in the freeze (`harness/runs/freeze.json`, for example `R_s0_8000/weights.pt`), and they have no scores."

### missing 1.7: changed

- **The finding.** The brief does not hold the whole.
- **Opened.** section A as it stood; the page.
- **Where.** parts/10_brief.md
- **New.** Three paragraphs were added to A: 'What ran as it was fixed', 'What is spent', 'What follows by the texts'.

### missing 2.1: changed

- **The finding.** The reading of 4.2 at 4,000 steps is named in THE GUARD and is missing in G.
- **Opened.** protocol, 4.2; reading/SILENCES.md (64 places, none on this); DISCLOSURES.md, item 30.
- **The ruling.** A29, point 6 (item 30 of the disclosures is told)
- **Where.** parts/20_guard.md; parts/80_silences.md; parts/70_not_as_planned.md (item 30); parts/60_limits.md (limit 12)
- **New.** G: "Two short places of the texts are not in this list. The first is the one on which every word of this report rests: the line of the guard at 4,000 steps ... 'Nothing in a word' above holds for the 64 places, and not for this one."

### missing 2.2: changed

- **The finding.** Who read the rule of the guard before it was fixed.
- **Opened.** protocol, section 11 and appendix A.9; addendum 1, A.11; addendum 2, section 10.
- **Where.** parts/60_limits.md (limit 15); parts/20_guard.md (a pointer)
- **New.** "The protocol says of itself (section 11): 'Version 2 has not been read by an independent reader.' The rule of the guard came with version 2. ... So the texts name no independent reader who read the line of 0.95 on 64 windows before it was fixed." The reader's wording 'was attacked by no independent reader' was not taken: the appendices of the two addenda were not read line by line for this, so the report says what the texts name.

### missing 3.1: changed

- **The finding.** Item 12 and limit 7: numbers read on the test eyes stand in a fixed text.
- **Opened.** addendum 2, 6.7; DISCLOSURES.md, item 12.
- **Where.** parts/60_limits.md (limit 7); parts/70_not_as_planned.md (item 12)
- **New.** "Numbers of two of those reads stand in a fixed text: 'Numbers of the first and the last stand in addendum 1 (B.5, B.6).'"

### missing 3.2: changed

- **The finding.** Items 1 and 12: what the gate's search for a read can see.
- **Opened.** gate/gate.json -> steps -> '6b every read of a test eye in the record of processes' -> what_this_step_reads (read by build_report.py and printed word for word).
- **Where.** parts/70_not_as_planned.md (items 1 and 12)
- **New.** "That record has a limit, in the gate's own words: it reads 'the record of the processes that load PyTorch (torch_processes.log) and nothing else: a read of a test eye by a process without PyTorch is not in it' (`gate/gate.json`, step 6b)."

### missing 3.3: changed

- **The finding.** Item 24: the consequence is left out.
- **Opened.** DISCLOSURES.md, item 24; report/third.json (who; the_guard -> rows_and_arms).
- **Where.** parts/70_not_as_planned.md (item 24); parts/50_guards.md (D.9; the quote of item 24 is longer now)
- **New.** "So their agreement is weaker evidence than that of two people who work apart, and a misreading that the documents invite could have been made by both alike." D.9 adds: "The second half of that sentence matters under this outcome: every word of this report comes from one rule of the format (2.5), which both makings read alike. One thing stands beside it: the third hand ... came to the same word for every row from the fixed texts."

### missing 3.4: changed

- **The finding.** Item 22: what the three unnoticed faults could touch.
- **Opened.** DISCLOSURES.md, item 22; COORDINATOR.md, A27, point 4.
- **Where.** parts/70_not_as_planned.md (item 22)
- **New.** "... the mend's tests notice two and not three, and two of the three act on records that the queue can write. After the second test that was added at a checker's asking, the coordinator decided that no further test is added, and accepted in writing what the tests do not notice (A27, point 4)."

### missing 3.5: changed

- **The finding.** Items 4 and 8: 'the two files of departures' are named and not placed.
- **Opened.** DISCLOSURES.md, item 4.
- **Where.** parts/70_not_as_planned.md (item 4)
- **New.** "What the pass changed is listed in two files of departures from the texts, one for the volume maker (`volumes/DEPARTURES.md`) and one for the harness (`harness/DEPARTURES.md`)."

### missing 3.6: changed

- **The finding.** Items 6 and 7: the later fixed text made both the rule.
- **Opened.** addendum 2, section 5.
- **The ruling.** A29, point 8
- **Where.** parts/70_not_as_planned.md (items 6 and 7)
- **New.** Item 6: "Addendum 2 then made this the rule, at 08:56 and before any training of the queue (section 5): 'a training runs at nice 5 with two threads'. So since then it is no departure from the texts as they stand. ... no weight depends on it: 'with two threads the same run gave the same weights twice'". Item 7: "Addendum 2 made this the rule as well (section 5): 'The whole experiment may hold 1.0 GB'".

### missing 3.7: changed

- **The finding.** D.6: 'Nobody opened a score while the queue ran' names no ground; A28, point 5, is not in the report.
- **Opened.** as claims 11; harness/README.md, the paragraph on print_scores.py.
- **The ruling.** A29, point 8 (A28, point 5)
- **Where.** parts/50_guards.md (D.6)
- **New.** As claims 11, and: "What the coordinator had read of the scores when this report was ordered, at 02:55 UTC, is written down (amendment A28, point 5): 'the printed file, trained_out.json, freeze.json, and of making 1 the word, the sentence names, the guard, the steps, the call and the cut of each row'."

### missing 4.4: changed

- **The finding.** The volumes of the test eyes were checked by nobody (addendum 2, 8.3 and section 10).
- **Opened.** addendum 2, 8.3 and section 10.
- **Where.** parts/60_limits.md (a limit of its own, 19)
- **New.** "19. The volumes of the test eyes were checked by nobody. The gate asked its checks on the depth physics (C1 to C4) of the scans of eye 6006, and they are printed for the training scans ... They were never asked of the volumes on which every score of this report was read."

### missing 4.5: changed

- **The finding.** What the one research volume could not give (addendum 1, B.1).
- **Opened.** addendum 1, B.1.
- **Where.** parts/60_limits.md (limit 4)
- **New.** "What that one volume could not give (B.1): 'Not measured at all: the level of a clinical device's noise, its mask on weak signal, its grey scale, vessels of 8 to 15 um, 840 nm, another eye'"

### missing 4.6: changed

- **The finding.** Which device the volumes stand for (addendum 1, B.2).
- **Opened.** addendum 1, B.2.
- **Where.** parts/30_done.md ('Which device the volumes stand for')
- **New.** "Addendum 1 (B.2): 'The scans of stage S are made with the preset `angiovue_3mm`. The plan's first device is the AngioVue at 3 mm on its depth step of 12.5 um.' The same passage says that 'what the commercial device does inside is not published'. So a volume of this experiment is a volume of the project's instrument model with assumed depth physics, and of no device."

### missing 4.7: changed

- **The finding.** The citation of the one real volume behind the ranges.
- **Opened.** addendum 1, its head.
- **Where.** parts/30_done.md ('The families of depth physics'); parts/60_limits.md (limit 4 points to it)
- **New.** "That volume is cited there: 'Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea. figshare, 2026, doi:10.6084/m9.figshare.30334420.v1.' 'Only numbers of that volume are used; no picture, array or profile of it was opened for this addendum.'"

### missing 4.11: changed

- **The finding.** How much is left out of every count, and why (protocol, 3.3).
- **Opened.** protocol, 3.3.
- **Where.** parts/60_limits.md (limit 13)
- **New.** "How much that is: '564 to 2,067 class voxels a field, 0.5 to 1.7 % of the class (wide 1.3 to 3.6 %, capillary 0.3 to 1.3 %; test eyes 6007 and 6008: 1.6 and 1.3 %)'. And why the scan cannot show them: they are 'class voxels that the A-scan no longer reads: the lower part of a wide lumen and what lies under it, below the first 8 looks of blood. This is a limit of the model of the device's output, not of the light'"

### missing 4.12: changed

- **The finding.** The counts of the faults of depth (protocol, 3.7).
- **Opened.** protocol, 3.7.
- **Where.** parts/60_limits.md (limit 13)
- **New.** "Two of its counts over the eight eyes: 'Lumens through each other: 3,815 places; 32,374 voxels, 1.08 % of the voxels with lumen'; and 'Capillaries of the nerve fibre bed with their centre below their layer: 111.6 of 516.2 mm (21.6 %; 19.6 to 26.5 % by eye)'. 'Nothing is mended, and no fault is hidden from a method.'"

### missing 5.1: changed

- **The finding.** A silence that is no place of the 64: whether the sentences of a plain 'not decided' hold for the guard's word; and the tie rule beside it.
- **Opened.** protocol, section 5; reading/records/FORMAT.md, 2.9; addendum 2, its head; COORDINATOR.md, A29, points 2 and 3.
- **Where.** parts/90_follows.md (H.2); parts/80_silences.md
- **New.** H.2: "This place is none of the 64 places of section G, and nobody decided it. The texts have a rule for a place that can be read two ways (addendum 2, its head): 'The tie rule: where two readings are equally the text's, the harder one is taken.' ... It is worded for the words of the reading. No text says whether it reaches to what follows from a word."

### missing 5.3: changed

- **The finding.** Place 56 leaves out the last clause of the list.
- **Opened.** reading/SILENCES.md, place 56; COORDINATOR.md, A26, point 21.
- **Where.** parts/80_silences.md (place 56)
- **New.** "The two readings part only where step 11 was started for S3 without a call, which the coordinator does not do (A26, point 21)."

### missing 5.4: changed

- **The finding.** Place 12 gives what holds and not the other reading; place 27 leaves out its reason.
- **Opened.** reading/SILENCES.md, places 12 and 27.
- **Where.** parts/80_silences.md (places 12 and 27)
- **New.** Place 12: "For S2x with X cut: the word 'trained out: not checked', or 'no pass and no fail' with the sentence that X was cut. Holds: the second; no pass and no fail hangs on it." Place 27: "The list gives the reason: 'a "not decided" of S1 says that S1 has not failed, and a word read from no scores was not earned'"

### missing 5.5: changed

- **The finding.** S2x and the other reading of 'within' (A26, point 10): the report should say that A26 asked for it and why it is not given.
- **Opened.** COORDINATOR.md, A26, point 10; report/third.json -> against_the_makings -> in_exact_arithmetic_on_the_decimal_numbers_of_the_record (within_with_the_ends_differs_from_without: none) and numbers_computed_again -> rows -> S2x.
- **Where.** parts/40_answers.md (row S2, 'The other reading of within')
- **New.** "Amendment A26 (point 10) asks the report to say, from the d_i, the mean and the standard deviation of R less X, whether the other reading of the test 'within' would say the sentence of S2x. The report does not give that, and this is why: under the guard's word neither reading says a sentence of S2x, and a 'would have said' would tell a sentence that the guard's word does not carry. What can be said without a word: a third hand made every test of this record again in exact arithmetic, and 'within' came out the same with the ends and without them in every difference that a test of a row reads, R less X among them ... The other way of taking the size (place 5) was not worked out by anybody."

### missing 6.1 (the training): changed

- **The finding.** A reviewer from machine learning: the training (window, batch, optimiser, loss, outputs, changes of a window, the last weights).
- **Opened.** protocol, 4.2 and 12.6.
- **Where.** parts/30_done.md ('The training, in the protocol's numbers')
- **New.** "A step shows the 3D network two windows of 16 x 64 x 64 voxels, drawn at random from the 30 volumes of the arm. The network has five outputs: lumen, the three kinds, and tail. The loss is cross-entropy plus soft Dice for lumen, with kind and tail at half weight. A window is flipped and turned in the plane, and its values are changed a little (gamma, blur, noise, gain and offset). The optimiser and the schedule: 'AdamW, weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to 1 %.' 'The last weights are used: no early stopping, no choice among weights.'"

### missing 6.1 (the 2D network): changed

- **The finding.** The 2D network: its form, its size and its window, without which the 4.5 cannot be followed.
- **Opened.** protocol, 12.6; harness/runs/2D-V_s0/record.json -> parameters (118356; held by build_report.py); addendum 1, A.10.
- **Where.** parts/30_done.md
- **New.** "The 2D references: 'the U-Net of the 2D harness, 16 / 32 / 64, windows 96 x 96, batch 4, 2,000 steps, 4 outputs (lumen and the three kinds)'. By the records such a network has 118,356 weights ... So a step of a 2D reference holds 36,864 A-scans and a step of a 3D arm 8,192 (addendum 1, A.10): the 4.5 times of rows S4-K and S5."

### missing 6.1 (the thresholds): changed

- **The finding.** How a threshold is set is not said.
- **Opened.** protocol, 12.6.
- **Where.** parts/30_done.md ('The thresholds')
- **New.** "How a threshold is set (protocol, 12.6): '0.05 to 0.95 in steps of 0.05; the best mean score on the threshold field in the arm's own family; within 0.002 of the best the value nearest 0.5. One for L, one for U, one for each of the three labels of P.'"

### missing 6.1 (the rules): changed

- **The finding.** Annex 4.3 prints q, r, beta, c and levels, and no line says what they are.
- **Opened.** protocol, 4.4; addendum 2, 1.4; Annex 4.3.
- **Where.** parts/95_annex.md (the head of the annex)
- **New.** "How to read the numbers of the rules in Annex 4.3 (protocol, 4.4; addendum 2, 1.4). A *level* is one of the 40 levels of rule 1, given by its number: the percentiles 50 to 99.5, in equal steps, of the values that the rule cuts in that volume. ..."

### missing 6.1 (what a scan is): changed

- **The finding.** What differs between the six scans of an eye is not said.
- **Opened.** protocol, 2.3 and 2.6.
- **Where.** parts/30_done.md ('What a scan is')
- **New.** "The six scans of an eye are the same eye under six seeds of the instrument model (protocol, 2.3). In the random and in the held family the depth physics is drawn anew for every scan as well (2.6). So the twelve main test volumes are two eyes, six scans each."

### missing 6.1 (what a training cost): changed

- **The finding.** What a training cost is not in the report.
- **Opened.** harness/runs/queue.log (the 50 lines 'end train ... after ... s'; counted again by build_report.py: the same numbers as the reader's).
- **Where.** parts/30_done.md ('How long a training took'); build/build_report.py (training_times)
- **New.** "No text asks for these numbers; they are counted here from the lines of `harness/runs/queue.log` ... A 3D training of 2,000 steps took 534 to 695 s (18 runs), one of 4,000 steps 1,113 to 1,369 s (16 runs) and one of 8,000 steps 2,161 to 2,482 s (5 runs). ... The 50 trainings took 12.7 hours together; the queue ran for 13.6 hours ... these are times of this run and promise nothing."

### missing 6.2 (the depth physics): changed

- **The finding.** A reviewer from ophthalmic imaging: 'assumed' is said many times; what is assumed is not shown.
- **Opened.** addendum 1, E.2 (the table that replaces that of 12.3); protocol, 2.4 to 2.6.
- **Where.** parts/30_done.md ('What is assumed, family by family'); build/build_report.py (families_table cuts the table out of the fixed text, whose digest the build holds)
- **New.** "This is the table of addendum 1 (E.2) for the three formed families, copied from the fixed text by the script that builds this report. Every entry is assumed." The table follows, and one line in plain words for each of its rows; the plain words are this report's.

### missing 6.2 (the voxel): changed

- **The finding.** The size of a voxel in the plane, where the 16 samples lie, the flat top, what lies outside, and that a scan merges two volumes are not said.
- **Opened.** protocol, 2.2, 2.4 and 3.1.
- **Where.** parts/10_brief.md (the words); parts/30_done.md ('The volumes')
- **New.** "A voxel is one sample of one A-scan: 'A voxel is 9.87 x 9.87 x 12.5 um.' (protocol, 3.1). The 16 samples are counted from the inner surface of the retina down to 200 um." B: "The top of a volume is flat: ... Nearly all vessels lie inside the 16 samples: '16 samples hold the vessels: 0.10 to 0.14 % of the capillary axis length of a field lies outside them'. And a scan is taken twice, with crossed scan directions, and the two are merged, as the device merges two."

### missing 6.3: changed in part

- **The finding.** The owner: 'What did we learn that is no comparison?' is gathered nowhere; whether the brief may say in words how sharp each test was is the coordinator's to rule.
- **Opened.** section A; COORDINATOR.md, A29, point 4.
- **The ruling.** A29, point 4, for the part that is not changed
- **Where.** parts/10_brief.md
- **New.** The brief gathers now what ran as fixed, what the guard measured, what is spent and what follows. Not changed: the brief does not say in words how sharp a test was. A29, point 4, turns the paragraphs that told it into pointers to the column, and no ruling gives the brief leave to tell it; the reader left that to the coordinator.

### missing 7.1: changed

- **The finding.** Place 6 of G tells what an empty cell means.
- **Opened.** reading/SILENCES.md, place 6; COORDINATOR.md, A29, point 4.
- **The ruling.** A29, point 4 (said openly, once)
- **Where.** parts/40_answers.md; parts/80_silences.md (place 6)
- **New.** Place 6 keeps the list's own sentence and adds: "So an empty cell of that column shows that a difference counted; section C, 'How to read this section', says what that is worth under the guard."

### missing 7.2: changed

- **The finding.** The table of seeds 1 and 2 in D.1 is the report's own; if it stays, it needs what a twin is.
- **Opened.** as claims 14 and missing 1.1.
- **The ruling.** A29, point 5
- **Where.** parts/50_guards.md (D.1)
- **New.** As claims 14, and: "Each is a training of its own from its first step, and the run of 4,000 steps draws other windows than the run of 2,000 steps, as a twin does."

### missing 7.3 (with 4.10): not changed

- **The finding.** The numbers of R2 on simulated eyes: whether the report says in words which number of a rule lies outside a gate; and the purpose of Annex 3.13 is not said.
- **Opened.** protocol, 7.3 (R2); section E, limit 14; COORDINATOR.md, A29, point 8.
- **The ruling.** A29, point 8
- **The reason.** A29, point 8, rules: 'of a rule's number outside a gate of R2 it gives the number in its table and no sentence.' The purpose is in the report already: limit 14 quotes the protocol's sentence whole, '... and printed, so that a gate which a method fails on its own simulated data is known before a real volume is read.'

### missing 7.4: changed

- **The finding.** Keys of making 1 that the report leaves out without saying so.
- **Opened.** making_1.json (the keys of `extra` of every row and of a comparison; no value was printed for this).
- **The ruling.** A29, point 8 (named without their values)
- **Where.** parts/40_answers.md ('Keys of making 1 that the report does not print')
- **New.** "Beside the word, making 1 holds keys that are read from the differences. They hold outcomes of tests. The report names them here and prints none of their values. In `extra`: `fails_in` and `nothing_to_learn_in` (S1); `word_of_the_score` (S2); ... In every difference: `counts_at_plus_margin`, `counts_at_minus_margin`, `stays_at_or_below_bound`, `within_bound_of_0` and `not_decided`."


## The third hand

### the third hand: changed

- **The finding.** report/third.json: where the third hand's reading differs from the making, the report says so in its section on the guards, with both numbers and whose reading of the text each is.
- **Opened.** report/third.json -> against_the_makings -> where_my_reading_parts_from_the_makings, for_the_coordinator (points 1, 2, 6 and 11), the_guard.
- **Where.** parts/50_guards.md (D.9, 'Computed again by a third hand'); parts/20_guard.md
- **New.** "In one place its reading parts from the makings: place 11 of the list of silences (section G), in its part on when a difference is decided. It is about eight differences: R less the best rule in the capillary rows of L and of U (row S1) and X less Z in L and in U (row S3), each from both sets of runs. For these the makings hold a bound of +0.02; the third hand holds no bound. The +0.02 is the reading that the coordinator's amendment took before the reading was fixed (A26, point 6) ... 'No bound' is the third hand's own reading of the table of section 5, which names only 'counts' for these differences. The text is silent. The two readings differ in the bound of these eight differences, and so in whether five of the 62 differences are 'decided' for the call of seeds 3 and 4; they differ in no number, in no word and in no call." In every number, test and word of the guard the third hand and the making are the same (largest difference 0.0), and the report says that too.

## The rulings of amendment A29, and where they stand in the report

- Point 1 how the reads of the test eyes are told: the head; A; B; D.3, D.4, D.6, D.7, D.9; F; G; Annex 7.1 and 7.5; the page.
- Point 2 a signal volume is not earned: A; H.3; the page.
- Point 3 stage R: H.6 (the texts as they are, the two readings, the ruling as the coordinator's); A; the page.
- Point 4 'caught nine times in ten': C, 'How to read this section'; the six paragraphs 'How sharp the test was'; G, place 6.
- Point 5 the ratios of seeds 1 and 2: D.1.
- Point 6 items 29 and 30 of the disclosures: D.9 and F (item 29); THE GUARD, F and G (item 30).
- Point 7 what a twin is: THE GUARD, 'What a twin is'; A and the words; the page.
- Point 8 smaller points: C, 'Keys of making 1 that the report does not print'; Annex 3.13 and limit 14 (the number in its table and no sentence); F, items 6 and 7; D.6 (A28, point 5).

## The last reading

- The report was read once more from the top after it was built: the head, A, the words, THE GUARD, B, D, E, F, the head of G and H whole, with their tables; of C and of the 64 places of G the mended paragraphs. The few sentences that were polished after that reading were read again in the last build. The page for the owner was read last.
- No word of the rule changed: the 14 table lines of the report that hold the word of a row are the same bytes as before the fix, and every table line that changed is one of the 25 that this mend meant to change (the table of times of B, the table of seeds of D.1, one line of D.7, one cell of H.2, three lines of the annex).
- No number without a file: every number that this mend added is quoted from a fixed text by the build (which holds the quote against the text), read by the build from a frozen file (trained_out.json, the records, freeze.json, gate.json, queue.log), or said with its file beside it.
- No item of DISCLOSURES.md is missing: the build counted 30 items and found each once in section F.
- The words that the readers and the rulings took out were searched once more in both built files: what is left of them stands inside a quoted sentence of an older text, with what it means beside it.
- Every sentence that fix.md quotes as new was found in the built files by report/fix_work/check_fix.py (101 pieces).

## For the coordinator

1. Claims 14: A29, point 5, keeps the ratios of seeds 1 and 2 and does not speak of the column 'ratio less line (computed)'. I took the column out, as the reader asked, because it told on which side of the line a seed lies that the guard does not read. The ratios, the losses and the span 0.005 to 0.033 stay. If the coordinator wants the column back, it is two lines of build_report.py (seeds_table).
2. Missing 6.3: the brief does not say in words how sharp a test was (for K2 the column has 0.26 to 0.57 beside margins of 0.02 and 0.05). The reader left that to the coordinator and A29 does not give the leave; point 4 turns such paragraphs into pointers. Not added.
3. Section F is ordered by gravity, and this is the report's order: I put a new first group, 'The guard's line, and what was known of its words' (items 30 and 29), before the reads of the test eyes, because under this outcome every word rests on item 30. Item 28 stands with the reads of the test eyes.
4. Limit 15 says 'the texts name no independent reader who read the line of 0.95 on 64 windows before it was fixed', not 'no independent reader attacked it': I read the protocol's section 11 and appendix A.9 and addendum 1, A.11, and searched both addenda for the line; I did not read their appendices line by line.
5. The plain words under the table of the families (section B) are this report's own, written from the protocol's 2.4 to 2.6; the table itself is cut out of addendum 1, E.2, by the build.
6. The times of the trainings (section B) are no number that a text asks for; they are counted from queue.log, whose digest in the freeze is that of its first 20,727 bytes: the 50 lines that end a training all lie within those bytes (the last of them begins before byte 7,300).
7. D.9 says 'five of the 62 differences' differ in the flag 'decided' between the making and the third hand. That is a count of an outcome of a test, not which ones; the tables of C print m, b and the d_i of every difference anyway. If the coordinator reads it as an outcome that should not be told, it is one clause.
8. report/write.json of the earlier step still holds the old text of the page under 'summary_for_the_owner'; I did not change another step's result.
9. Item 28 of the disclosures is told with 'other texts of the coordinator' where the item says 'the coordinator's order for the report', so that the report says nothing of how the work was ordered.

## Not done

- report/tables/tables.md, numbers.json and the figure were not made again: no number of them changed. Four sentences of the annex are retold by the build, not in tables.md.
- The table of the stack as built (the fourth family) is not copied: addendum 1, E.2, holds the three formed families; the report quotes the protocol's sentence on the stack as built.
- No part of section C was rewritten beyond the places named in fix.md.

## Not checked

- The tables that are cut from report/tables/tables.md and the annex were not held against the frozen files again; report/tables/checks.json and the first reader did that before this step.
- The prose of section C that this mend did not touch was not read again line by line; its 14 tables of differences are byte for byte those of before.
- The appendices of the two addenda, the protocol's sections 8 to 10 and 12.7 to 12.8, and amendments A12 to A25 of the coordinator were not read line by line.
- That nobody opened a score while the queue ran, and who had seen which word of the guard before 21:05 UTC, cannot be checked from files; the report tells both as the coordinator's account.
- The loss on the 64 fixed windows was not computed again; the losses are those of the records.
- Whether a browser or a viewer renders the long table cells of H.6 and of section B well was not looked at.

## Refused by a safeguard

Nothing was refused. No tool and no safeguard stopped a step of this task. The two built files and fix.md were written by scripts from their sources, as the coordinator's note of 04:45 UTC asks for the built files; the tool that writes files was not asked for them.
