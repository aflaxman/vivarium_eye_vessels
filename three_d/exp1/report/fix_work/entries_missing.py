"""The findings of the reader who looked for what is left out (report/attack_missing/for_the_writer.md), and the
point of the third hand, each with what was done."""

MISSING = [
    {
        "id": "missing 1.1",
        "finding": "What a twin is, is not said: the guard holds two whole trainings against each other.",
        "opened": "protocol, 4.2 and 12.6; addendum 2, 1.6; harness/train.py (rate_factor; generator_seed); the "
        "records of R_s0, R_s0_4000, R_s0_8000, R_s1, R_s1_4000 (generator_seed); COORDINATOR.md, A29, point 7.",
        "decision": "changed",
        "ruling": "A29, point 7",
        "where": "parts/20_guard.md ('What a twin is'); parts/10_brief.md (A and the words 'rate, schedule', "
        "'Twin'); build/owner/for_the_owner.md",
        "new": "\"What a twin is. A twin is not the first training watched for longer. It is a new training from its "
        "first step. ... Each number of steps is a training of its own, with its own schedule. ... The weights at the "
        "end are the ones that count. ... A twin draws other windows than the run that it is held against. ... So the "
        "guard holds two whole trainings against each other. 'Still learning' is short for this: trained anew with "
        "twice the steps, the arm's loss ended more than 5 % lower.\"",
    },
    {
        "id": "missing 1.2",
        "finding": "The first words of the guard existed four hours before the reading was fixed, and the report does "
        "not say so.",
        "opened": "harness/runs/queue.log, lines 44 and 45 (16:54:34 UTC); COORDINATOR.md, A26 (the times of points "
        "14, 18, 20, 21, 22, 23, 24) and the head of A27; addendum 2, section 4, point 5; DISCLOSURES.md, item 29.",
        "decision": "changed",
        "ruling": "A29, point 6 (item 29 of the disclosures is told)",
        "where": "parts/30_done.md (the table of times); parts/50_guards.md (D.9); parts/70_not_as_planned.md "
        "(item 29); parts/80_silences.md",
        "new": "Table of B: \"5 December, 16:54 | the guard's words for 2,000 steps are written\". D.9: \"What was "
        "known of the guard's words when the reading was fixed. The queue wrote the guard's words for 2,000 steps at "
        "16:54:34 UTC on 5 December, four hours before the reading was fixed ... The rest is the coordinator's "
        "account (section F, item 29). ... The makers of the reading and those who compared the makings had no leave "
        "to open the queue's folder, and none reports having opened it; no file can show more than that.\"",
    },
    {
        "id": "missing 1.3",
        "finding": "The trial on a test eye is told without the sentence that it came before two of the three fixed "
        "texts.",
        "opened": "addendum 2, section 7 and 6.7; addendum 1, its head; DISCLOSURES.md, items 1 and 12.",
        "decision": "changed",
        "where": "the head of the report; parts/30_done.md (text and table of times); parts/70_not_as_planned.md "
        "(item 1)",
        "new": "B: \"When the protocol was fixed, no volume of a test eye existed ... The two addenda were fixed after "
        "volumes of a test eye had been made and read four times, between 03:19 and 04:02 UTC, among them a trial of "
        "the scoring code with a network of 20 steps on one scan of test eye 6007 (section F, items 1 and 12). ... "
        "The two addenda change rows S3, S4-K and S5, the rate e and the depth physics.\" Table: \"5 December, 03:19 "
        "to 04:02 | volumes of a test eye are made and read four times, before any training of the queue ...\"",
    },
    {
        "id": "missing 1.4",
        "finding": "Stage R: section H.6 is cut short, and the page narrows it to 'which weights'.",
        "opened": "addendum 1, A.12 (entry 6: the three cases; R0; the price); protocol, 7.3 (R1; R3, item 3); "
        "trained_out.json (N, 2D-V, R0); COORDINATOR.md, A29, point 3.",
        "decision": "changed",
        "ruling": "A29, point 3",
        "where": "parts/90_follows.md (H.6); parts/10_brief.md; build/owner/for_the_owner.md",
        "new": "H.6 has now: what the texts fix; 'Which arm stage R reads' with the three cases of entry 6 in the "
        "texts' words, each beside the guard's word of the arm that is read; \"The price of the second case is said in "
        "the text: 'with tails removed, stage R can refute and cannot show a gain'.\"; 'Which weights' (\"For arm R, "
        "for arm N and for 2D-V, which were trained again, the texts do not say whether stage R reads the weights of "
        "2,000 steps or those of 4,000 steps.\"), with the line of R3; the two readings; the coordinator's ruling.",
    },
    {
        "id": "missing 1.5",
        "finding": "The page says that the texts are silent on a signal volume; H.3 says more.",
        "opened": "as claims 3.",
        "decision": "changed",
        "ruling": "A29, point 2",
        "where": "build/owner/for_the_owner.md; parts/10_brief.md; parts/90_follows.md (H.3)",
        "new": "As claims 3: \"A volume with random physics and a signal volume are not earned: both need a pass of "
        "S2.\"",
    },
    {
        "id": "missing 1.6",
        "finding": "The page says that the guard 'measured how long these networks need'; the report does not say "
        "what is not known.",
        "opened": "trained_out.json; harness/runs/freeze.json (six files *_s0_8000/weights.pt); scores.json (no run "
        "of 8,000 steps).",
        "decision": "changed",
        "where": "the page; parts/50_guards.md (D.1); parts/90_follows.md (H.4)",
        "new": "H.4: \"At how many steps arm R would be trained out is not known. The guard measured that 2,000 steps "
        "and 4,000 steps were not enough by its line, and it measured no more. What the files hold beyond that: the "
        "weights of the six twins of 8,000 steps are named in the freeze (`harness/runs/freeze.json`, for example `R_s0_8000/weights.pt`), and they have no scores.\"",
    },
    {
        "id": "missing 1.7",
        "finding": "The brief does not hold the whole.",
        "opened": "section A as it stood; the page.",
        "decision": "changed",
        "where": "parts/10_brief.md",
        "new": "Three paragraphs were added to A: 'What ran as it was fixed', 'What is spent', 'What follows by the "
        "texts'.",
    },
    {
        "id": "missing 2.1",
        "finding": "The reading of 4.2 at 4,000 steps is named in THE GUARD and is missing in G.",
        "opened": "protocol, 4.2; reading/SILENCES.md (64 places, none on this); DISCLOSURES.md, item 30.",
        "decision": "changed",
        "ruling": "A29, point 6 (item 30 of the disclosures is told)",
        "where": "parts/20_guard.md; parts/80_silences.md; parts/70_not_as_planned.md (item 30); parts/60_limits.md "
        "(limit 12)",
        "new": "G: \"Two short places of the texts are not in this list. The first is the one on which every word of "
        "this report rests: the line of the guard at 4,000 steps ... 'Nothing in a word' above holds for the 64 "
        "places, and not for this one.\"",
    },
    {
        "id": "missing 2.2",
        "finding": "Who read the rule of the guard before it was fixed.",
        "opened": "protocol, section 11 and appendix A.9; addendum 1, A.11; addendum 2, section 10.",
        "decision": "changed",
        "where": "parts/60_limits.md (limit 15); parts/20_guard.md (a pointer)",
        "new": "\"The protocol says of itself (section 11): 'Version 2 has not been read by an independent reader.' The "
        "rule of the guard came with version 2. ... So the texts name no independent reader who read the line of 0.95 "
        "on 64 windows before it was fixed.\" The reader's wording 'was attacked by no independent reader' was not "
        "taken: the appendices of the two addenda were not read line by line for this, so the report says what the "
        "texts name.",
    },
    {
        "id": "missing 3.1",
        "finding": "Item 12 and limit 7: numbers read on the test eyes stand in a fixed text.",
        "opened": "addendum 2, 6.7; DISCLOSURES.md, item 12.",
        "decision": "changed",
        "where": "parts/60_limits.md (limit 7); parts/70_not_as_planned.md (item 12)",
        "new": "\"Numbers of two of those reads stand in a fixed text: 'Numbers of the first and the last stand in "
        "addendum 1 (B.5, B.6).'\"",
    },
    {
        "id": "missing 3.2",
        "finding": "Items 1 and 12: what the gate's search for a read can see.",
        "opened": "gate/gate.json -> steps -> '6b every read of a test eye in the record of processes' -> "
        "what_this_step_reads (read by build_report.py and printed word for word).",
        "decision": "changed",
        "where": "parts/70_not_as_planned.md (items 1 and 12)",
        "new": "\"That record has a limit, in the gate's own words: it reads 'the record of the processes that load "
        "PyTorch (torch_processes.log) and nothing else: a read of a test eye by a process without PyTorch is not in "
        "it' (`gate/gate.json`, step 6b).\"",
    },
    {
        "id": "missing 3.3",
        "finding": "Item 24: the consequence is left out.",
        "opened": "DISCLOSURES.md, item 24; report/third.json (who; the_guard -> rows_and_arms).",
        "decision": "changed",
        "where": "parts/70_not_as_planned.md (item 24); parts/50_guards.md (D.9; the quote of item 24 is longer now)",
        "new": "\"So their agreement is weaker evidence than that of two people who work apart, and a misreading that "
        "the documents invite could have been made by both alike.\" D.9 adds: \"The second half of that sentence "
        "matters under this outcome: every word of this report comes from one rule of the format (2.5), which both "
        "makings read alike. One thing stands beside it: the third hand ... came to the same word for every row from "
        "the fixed texts.\"",
    },
    {
        "id": "missing 3.4",
        "finding": "Item 22: what the three unnoticed faults could touch.",
        "opened": "DISCLOSURES.md, item 22; COORDINATOR.md, A27, point 4.",
        "decision": "changed",
        "where": "parts/70_not_as_planned.md (item 22)",
        "new": "\"... the mend's tests notice two and not three, and two of the three act on records that the queue can "
        "write. After the second test that was added at a checker's asking, the coordinator decided that no further "
        "test is added, and accepted in writing what the tests do not notice (A27, point 4).\"",
    },
    {
        "id": "missing 3.5",
        "finding": "Items 4 and 8: 'the two files of departures' are named and not placed.",
        "opened": "DISCLOSURES.md, item 4.",
        "decision": "changed",
        "where": "parts/70_not_as_planned.md (item 4)",
        "new": "\"What the pass changed is listed in two files of departures from the texts, one for the volume maker "
        "(`volumes/DEPARTURES.md`) and one for the harness (`harness/DEPARTURES.md`).\"",
    },
    {
        "id": "missing 3.6",
        "finding": "Items 6 and 7: the later fixed text made both the rule.",
        "opened": "addendum 2, section 5.",
        "decision": "changed",
        "ruling": "A29, point 8",
        "where": "parts/70_not_as_planned.md (items 6 and 7)",
        "new": "Item 6: \"Addendum 2 then made this the rule, at 08:56 and before any training of the queue (section "
        "5): 'a training runs at nice 5 with two threads'. So since then it is no departure from the texts as they "
        "stand. ... no weight depends on it: 'with two threads the same run gave the same weights twice'\". Item 7: "
        "\"Addendum 2 made this the rule as well (section 5): 'The whole experiment may hold 1.0 GB'\".",
    },
    {
        "id": "missing 3.7",
        "finding": "D.6: 'Nobody opened a score while the queue ran' names no ground; A28, point 5, is not in the "
        "report.",
        "opened": "as claims 11; harness/README.md, the paragraph on print_scores.py.",
        "decision": "changed",
        "ruling": "A29, point 8 (A28, point 5)",
        "where": "parts/50_guards.md (D.6)",
        "new": "As claims 11, and: \"What the coordinator had read of the scores when this report was ordered, at "
        "02:55 UTC, is written down (amendment A28, point 5): 'the printed file, trained_out.json, freeze.json, and "
        "of making 1 the word, the sentence names, the guard, the steps, the call and the cut of each row'.\"",
    },
    {
        "id": "missing 4.4",
        "finding": "The volumes of the test eyes were checked by nobody (addendum 2, 8.3 and section 10).",
        "opened": "addendum 2, 8.3 and section 10.",
        "decision": "changed",
        "where": "parts/60_limits.md (a limit of its own, 19)",
        "new": "\"19. The volumes of the test eyes were checked by nobody. The gate asked its checks on the depth "
        "physics (C1 to C4) of the scans of eye 6006, and they are printed for the training scans ... They were never "
        "asked of the volumes on which every score of this report was read.\"",
    },
    {
        "id": "missing 4.5",
        "finding": "What the one research volume could not give (addendum 1, B.1).",
        "opened": "addendum 1, B.1.",
        "decision": "changed",
        "where": "parts/60_limits.md (limit 4)",
        "new": "\"What that one volume could not give (B.1): 'Not measured at all: the level of a clinical device's "
        "noise, its mask on weak signal, its grey scale, vessels of 8 to 15 um, 840 nm, another eye'\"",
    },
    {
        "id": "missing 4.6",
        "finding": "Which device the volumes stand for (addendum 1, B.2).",
        "opened": "addendum 1, B.2.",
        "decision": "changed",
        "where": "parts/30_done.md ('Which device the volumes stand for')",
        "new": "\"Addendum 1 (B.2): 'The scans of stage S are made with the preset `angiovue_3mm`. The plan's first "
        "device is the AngioVue at 3 mm on its depth step of 12.5 um.' The same passage says that 'what the commercial "
        "device does inside is not published'. So a volume of this experiment is a volume of the project's instrument "
        "model with assumed depth physics, and of no device.\"",
    },
    {
        "id": "missing 4.7",
        "finding": "The citation of the one real volume behind the ranges.",
        "opened": "addendum 1, its head.",
        "decision": "changed",
        "where": "parts/30_done.md ('The families of depth physics'); parts/60_limits.md (limit 4 points to it)",
        "new": "\"That volume is cited there: 'Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA "
        "mini-dataset: phase-unstable fovea. figshare, 2026, doi:10.6084/m9.figshare.30334420.v1.' 'Only numbers of "
        "that volume are used; no picture, array or profile of it was opened for this addendum.'\"",
    },
    {
        "id": "missing 4.11",
        "finding": "How much is left out of every count, and why (protocol, 3.3).",
        "opened": "protocol, 3.3.",
        "decision": "changed",
        "where": "parts/60_limits.md (limit 13)",
        "new": "\"How much that is: '564 to 2,067 class voxels a field, 0.5 to 1.7 % of the class (wide 1.3 to 3.6 %, "
        "capillary 0.3 to 1.3 %; test eyes 6007 and 6008: 1.6 and 1.3 %)'. And why the scan cannot show them: they are "
        "'class voxels that the A-scan no longer reads: the lower part of a wide lumen and what lies under it, below "
        "the first 8 looks of blood. This is a limit of the model of the device's output, not of the light'\"",
    },
    {
        "id": "missing 4.12",
        "finding": "The counts of the faults of depth (protocol, 3.7).",
        "opened": "protocol, 3.7.",
        "decision": "changed",
        "where": "parts/60_limits.md (limit 13)",
        "new": "\"Two of its counts over the eight eyes: 'Lumens through each other: 3,815 places; 32,374 voxels, 1.08 % "
        "of the voxels with lumen'; and 'Capillaries of the nerve fibre bed with their centre below their layer: "
        "111.6 of 516.2 mm (21.6 %; 19.6 to 26.5 % by eye)'. 'Nothing is mended, and no fault is hidden from a "
        "method.'\"",
    },
    {
        "id": "missing 5.1",
        "finding": "A silence that is no place of the 64: whether the sentences of a plain 'not decided' hold for the "
        "guard's word; and the tie rule beside it.",
        "opened": "protocol, section 5; reading/records/FORMAT.md, 2.9; addendum 2, its head; COORDINATOR.md, A29, "
        "points 2 and 3.",
        "decision": "changed",
        "where": "parts/90_follows.md (H.2); parts/80_silences.md",
        "new": "H.2: \"This place is none of the 64 places of section G, and nobody decided it. The texts have a rule "
        "for a place that can be read two ways (addendum 2, its head): 'The tie rule: where two readings are equally "
        "the text's, the harder one is taken.' ... It is worded for the words of the reading. No text says whether it "
        "reaches to what follows from a word.\"",
    },
    {
        "id": "missing 5.3",
        "finding": "Place 56 leaves out the last clause of the list.",
        "opened": "reading/SILENCES.md, place 56; COORDINATOR.md, A26, point 21.",
        "decision": "changed",
        "where": "parts/80_silences.md (place 56)",
        "new": "\"The two readings part only where step 11 was started for S3 without a call, which the coordinator "
        "does not do (A26, point 21).\"",
    },
    {
        "id": "missing 5.4",
        "finding": "Place 12 gives what holds and not the other reading; place 27 leaves out its reason.",
        "opened": "reading/SILENCES.md, places 12 and 27.",
        "decision": "changed",
        "where": "parts/80_silences.md (places 12 and 27)",
        "new": "Place 12: \"For S2x with X cut: the word 'trained out: not checked', or 'no pass and no fail' with the "
        "sentence that X was cut. Holds: the second; no pass and no fail hangs on it.\" Place 27: \"The list gives the "
        "reason: 'a \"not decided\" of S1 says that S1 has not failed, and a word read from no scores was not "
        "earned'\"",
    },
    {
        "id": "missing 5.5",
        "finding": "S2x and the other reading of 'within' (A26, point 10): the report should say that A26 asked for it "
        "and why it is not given.",
        "opened": "COORDINATOR.md, A26, point 10; report/third.json -> against_the_makings -> "
        "in_exact_arithmetic_on_the_decimal_numbers_of_the_record (within_with_the_ends_differs_from_without: none) "
        "and numbers_computed_again -> rows -> S2x.",
        "decision": "changed",
        "where": "parts/40_answers.md (row S2, 'The other reading of within')",
        "new": "\"Amendment A26 (point 10) asks the report to say, from the d_i, the mean and the standard deviation "
        "of R less X, whether the other reading of the test 'within' would say the sentence of S2x. The report does "
        "not give that, and this is why: under the guard's word neither reading says a sentence of S2x, and a 'would "
        "have said' would tell a sentence that the guard's word does not carry. What can be said without a word: a "
        "third hand made every test of this record again in exact arithmetic, and 'within' came out the same with the "
        "ends and without them in every difference that a test of a row reads, R less X among them ... The other way "
        "of taking the size (place 5) was not worked out by anybody.\"",
    },
    {
        "id": "missing 6.1 (the training)",
        "finding": "A reviewer from machine learning: the training (window, batch, optimiser, loss, outputs, changes "
        "of a window, the last weights).",
        "opened": "protocol, 4.2 and 12.6.",
        "decision": "changed",
        "where": "parts/30_done.md ('The training, in the protocol's numbers')",
        "new": "\"A step shows the 3D network two windows of 16 x 64 x 64 voxels, drawn at random from the 30 volumes "
        "of the arm. The network has five outputs: lumen, the three kinds, and tail. The loss is cross-entropy plus "
        "soft Dice for lumen, with kind and tail at half weight. A window is flipped and turned in the plane, and its "
        "values are changed a little (gamma, blur, noise, gain and offset). The optimiser and the schedule: 'AdamW, "
        "weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to 1 %.' 'The last weights are used: "
        "no early stopping, no choice among weights.'\"",
    },
    {
        "id": "missing 6.1 (the 2D network)",
        "finding": "The 2D network: its form, its size and its window, without which the 4.5 cannot be followed.",
        "opened": "protocol, 12.6; harness/runs/2D-V_s0/record.json -> parameters (118356; held by build_report.py); "
        "addendum 1, A.10.",
        "decision": "changed",
        "where": "parts/30_done.md",
        "new": "\"The 2D references: 'the U-Net of the 2D harness, 16 / 32 / 64, windows 96 x 96, batch 4, 2,000 steps, "
        "4 outputs (lumen and the three kinds)'. By the records such a network has 118,356 weights ... So a step of a "
        "2D reference holds 36,864 A-scans and a step of a 3D arm 8,192 (addendum 1, A.10): the 4.5 times of rows "
        "S4-K and S5.\"",
    },
    {
        "id": "missing 6.1 (the thresholds)",
        "finding": "How a threshold is set is not said.",
        "opened": "protocol, 12.6.",
        "decision": "changed",
        "where": "parts/30_done.md ('The thresholds')",
        "new": "\"How a threshold is set (protocol, 12.6): '0.05 to 0.95 in steps of 0.05; the best mean score on the "
        "threshold field in the arm's own family; within 0.002 of the best the value nearest 0.5. One for L, one for "
        "U, one for each of the three labels of P.'\"",
    },
    {
        "id": "missing 6.1 (the rules)",
        "finding": "Annex 4.3 prints q, r, beta, c and levels, and no line says what they are.",
        "opened": "protocol, 4.4; addendum 2, 1.4; Annex 4.3.",
        "decision": "changed",
        "where": "parts/95_annex.md (the head of the annex)",
        "new": "\"How to read the numbers of the rules in Annex 4.3 (protocol, 4.4; addendum 2, 1.4). A *level* is one "
        "of the 40 levels of rule 1, given by its number: the percentiles 50 to 99.5, in equal steps, of the values "
        "that the rule cuts in that volume. ...\"",
    },
    {
        "id": "missing 6.1 (what a scan is)",
        "finding": "What differs between the six scans of an eye is not said.",
        "opened": "protocol, 2.3 and 2.6.",
        "decision": "changed",
        "where": "parts/30_done.md ('What a scan is')",
        "new": "\"The six scans of an eye are the same eye under six seeds of the instrument model (protocol, 2.3). In "
        "the random and in the held family the depth physics is drawn anew for every scan as well (2.6). So the "
        "twelve main test volumes are two eyes, six scans each.\"",
    },
    {
        "id": "missing 6.1 (what a training cost)",
        "finding": "What a training cost is not in the report.",
        "opened": "harness/runs/queue.log (the 50 lines 'end train ... after ... s'; counted again by "
        "build_report.py: the same numbers as the reader's).",
        "decision": "changed",
        "where": "parts/30_done.md ('How long a training took'); build/build_report.py (training_times)",
        "new": "\"No text asks for these numbers; they are counted here from the lines of `harness/runs/queue.log` ... "
        "A 3D training of 2,000 steps took 534 to 695 s (18 runs), one of 4,000 steps 1,113 to 1,369 s (16 runs) and "
        "one of 8,000 steps 2,161 to 2,482 s (5 runs). ... The 50 trainings took 12.7 hours together; the queue ran "
        "for 13.6 hours ... these are times of this run and promise nothing.\"",
    },
    {
        "id": "missing 6.2 (the depth physics)",
        "finding": "A reviewer from ophthalmic imaging: 'assumed' is said many times; what is assumed is not shown.",
        "opened": "addendum 1, E.2 (the table that replaces that of 12.3); protocol, 2.4 to 2.6.",
        "decision": "changed",
        "where": "parts/30_done.md ('What is assumed, family by family'); build/build_report.py (families_table "
        "cuts the table out of the fixed text, whose digest the build holds)",
        "new": "\"This is the table of addendum 1 (E.2) for the three formed families, copied from the fixed text by "
        "the script that builds this report. Every entry is assumed.\" The table follows, and one line in plain words "
        "for each of its rows; the plain words are this report's.",
    },
    {
        "id": "missing 6.2 (the voxel)",
        "finding": "The size of a voxel in the plane, where the 16 samples lie, the flat top, what lies outside, and "
        "that a scan merges two volumes are not said.",
        "opened": "protocol, 2.2, 2.4 and 3.1.",
        "decision": "changed",
        "where": "parts/10_brief.md (the words); parts/30_done.md ('The volumes')",
        "new": "\"A voxel is one sample of one A-scan: 'A voxel is 9.87 x 9.87 x 12.5 um.' (protocol, 3.1). The 16 "
        "samples are counted from the inner surface of the retina down to 200 um.\" B: \"The top of a volume is flat: "
        "... Nearly all vessels lie inside the 16 samples: '16 samples hold the vessels: 0.10 to 0.14 % of the "
        "capillary axis length of a field lies outside them'. And a scan is taken twice, with crossed scan directions, "
        "and the two are merged, as the device merges two.\"",
    },
    {
        "id": "missing 6.3",
        "finding": "The owner: 'What did we learn that is no comparison?' is gathered nowhere; whether the brief may "
        "say in words how sharp each test was is the coordinator's to rule.",
        "opened": "section A; COORDINATOR.md, A29, point 4.",
        "decision": "changed in part",
        "ruling": "A29, point 4, for the part that is not changed",
        "where": "parts/10_brief.md",
        "new": "The brief gathers now what ran as fixed, what the guard measured, what is spent and what follows. Not "
        "changed: the brief does not say in words how sharp a test was. A29, point 4, turns the paragraphs that told "
        "it into pointers to the column, and no ruling gives the brief leave to tell it; the reader left that to the "
        "coordinator.",
    },
    {
        "id": "missing 7.1",
        "finding": "Place 6 of G tells what an empty cell means.",
        "opened": "reading/SILENCES.md, place 6; COORDINATOR.md, A29, point 4.",
        "decision": "changed",
        "ruling": "A29, point 4 (said openly, once)",
        "where": "parts/40_answers.md; parts/80_silences.md (place 6)",
        "new": "Place 6 keeps the list's own sentence and adds: \"So an empty cell of that column shows that a "
        "difference counted; section C, 'How to read this section', says what that is worth under the guard.\"",
    },
    {
        "id": "missing 7.2",
        "finding": "The table of seeds 1 and 2 in D.1 is the report's own; if it stays, it needs what a twin is.",
        "opened": "as claims 14 and missing 1.1.",
        "decision": "changed",
        "ruling": "A29, point 5",
        "where": "parts/50_guards.md (D.1)",
        "new": "As claims 14, and: \"Each is a training of its own from its first step, and the run of 4,000 steps "
        "draws other windows than the run of 2,000 steps, as a twin does.\"",
    },
    {
        "id": "missing 7.3 (with 4.10)",
        "finding": "The numbers of R2 on simulated eyes: whether the report says in words which number of a rule lies "
        "outside a gate; and the purpose of Annex 3.13 is not said.",
        "opened": "protocol, 7.3 (R2); section E, limit 14; COORDINATOR.md, A29, point 8.",
        "decision": "not changed",
        "ruling": "A29, point 8",
        "reason": "A29, point 8, rules: 'of a rule's number outside a gate of R2 it gives the number in its table and "
        "no sentence.' The purpose is in the report already: limit 14 quotes the protocol's sentence whole, '... and "
        "printed, so that a gate which a method fails on its own simulated data is known before a real volume is "
        "read.'",
    },
    {
        "id": "missing 7.4",
        "finding": "Keys of making 1 that the report leaves out without saying so.",
        "opened": "making_1.json (the keys of `extra` of every row and of a comparison; no value was printed for "
        "this).",
        "decision": "changed",
        "ruling": "A29, point 8 (named without their values)",
        "where": "parts/40_answers.md ('Keys of making 1 that the report does not print')",
        "new": "\"Beside the word, making 1 holds keys that are read from the differences. They hold outcomes of "
        "tests. The report names them here and prints none of their values. In `extra`: `fails_in` and "
        "`nothing_to_learn_in` (S1); `word_of_the_score` (S2); ... In every difference: `counts_at_plus_margin`, "
        "`counts_at_minus_margin`, `stays_at_or_below_bound`, `within_bound_of_0` and `not_decided`.\"",
    },
]

THIRD = [
    {
        "id": "the third hand",
        "finding": "report/third.json: where the third hand's reading differs from the making, the report says so in "
        "its section on the guards, with both numbers and whose reading of the text each is.",
        "opened": "report/third.json -> against_the_makings -> where_my_reading_parts_from_the_makings, "
        "for_the_coordinator (points 1, 2, 6 and 11), the_guard.",
        "decision": "changed",
        "where": "parts/50_guards.md (D.9, 'Computed again by a third hand'); parts/20_guard.md",
        "new": "\"In one place its reading parts from the makings: place 11 of the list of silences (section G), in "
        "its part on when a difference is decided. It is about eight differences: R less the best rule in the "
        "capillary rows of L and of U (row S1) and X less Z in L and in U (row S3), each from both sets of runs. For "
        "these the makings hold a bound of +0.02; the third hand holds no bound. The +0.02 is the reading that the "
        "coordinator's amendment took before the reading was fixed (A26, point 6) ... 'No bound' is the third hand's "
        "own reading of the table of section 5, which names only 'counts' for these differences. The text is silent. "
        "The two readings differ in the bound of these eight differences, and so in whether five of the 62 "
        "differences are 'decided' for the call of seeds 3 and 4; they differ in no number, in no word and in no "
        "call.\" In every number, test and word of the guard the third hand and the making are the same (largest "
        "difference 0.0), and the report says that too.",
    },
]
