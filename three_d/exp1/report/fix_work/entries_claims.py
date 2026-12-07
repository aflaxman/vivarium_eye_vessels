"""The findings of the reader who attacked every claim (report/attack_claims/for_the_writer.md), each with what was done."""

CLAIMS = [
    {
        "id": "claims 1",
        "finding": "The page for the owner: the guard did not measure how long the networks need.",
        "opened": "harness/runs/trained_out.json (R: ratios 0.9473983504001829 and 0.9474119908786526, both "
        "'not trained out'); protocol, section 11; COORDINATOR.md, A29, point 7.",
        "decision": "changed",
        "where": "build/owner/for_the_owner.md; parts/10_brief.md; parts/20_guard.md; parts/50_guards.md (D.1); "
        "parts/90_follows.md (H.4)",
        "new": "Page: \"'Still learning' means: a new training from its first step, with twice the steps, its "
        "schedule stretched and other windows, ended with a loss over 5 % lower. The main network, which every "
        "question reads, ended 5.26 % lower, from 2,000 steps and 4,000. How many steps suffice is not known.\" "
        "Report (THE GUARD): \"The guard does not say how many steps would be enough. It did not measure that, and "
        "no file holds it.\"",
    },
    {
        "id": "claims 2",
        "finding": "'Before any test eye was read', 'read once', 'read for the first time', 'before any network was "
        "trained' say too much.",
        "opened": "DISCLOSURES.md, items 1, 12 and 28; addendum 1, its head (four trial runs of 20 steps, 03:49 to "
        "03:51 UTC, and the trial of 03:58); addendum 2, its head, 6.7 and section 7; "
        "harness/runs/test_eyes_begun.json (first_job, written); COORDINATOR.md, A29, point 1.",
        "decision": "changed",
        "ruling": "A29, point 1",
        "where": "the head of the report and A; B (text and table of times); D.3, D.4, D.6, D.7, D.9; F (items 19 "
        "to 22, 28); G; the annex (four sentences of the cut tables, replaced by build_report.py); the page",
        "new": "Head: \"Its rule was fixed in writing before any run of the experiment was trained ... One thing came "
        "before two of the three texts: a trial of the scoring code, with a network of 20 steps, had read one scan of "
        "a test eye four minutes before addendum 1 was fixed (section F, item 1).\" B: \"the protocol before anything "
        "was trained, the two addenda before any run of the experiment was trained.\" Table of B: \"the queue's first "
        "job on the test eyes starts (the reads before any training are in section F)\". D.9: \"Fixed before the "
        "queue's first job on the test eyes.\" D.6: \"The queue scored every trained network on the test eyes once, "
        "and they are no longer unseen. ... 'Read once' is not the whole of it: before any training of the queue, a "
        "trial of the scoring code had read one scan of test eye 6007 ...\" Annex 7.1 and 7.5: \"before the queue's "
        "first job on the test eyes\", \"the queue's first job on the test eyes started\". Where a quoted older "
        "sentence stands (the head of SILENCES.md in G; the table of 2.1 in B), the report says what it means.",
    },
    {
        "id": "claims 3",
        "finding": "The page for the owner: on a signal volume the texts are not silent.",
        "opened": "protocol, section 5 (the table, rows S1 and S2; the sentence of defaults); making_1.json (S2: "
        "word); COORDINATOR.md, A29, point 2.",
        "decision": "changed",
        "ruling": "A29, point 2",
        "where": "build/owner/for_the_owner.md; parts/10_brief.md; parts/90_follows.md (H.3)",
        "new": "Page: \"A volume with random physics and a signal volume are not earned: both need a pass of S2.\" "
        "H.3: \"A signal volume: not earned. The table of the rule asks 'if S2 passes' for it, in both of its cells "
        "on S1, and S2 has no pass. The sentence of defaults beside the table names less ... the fixed texts do not "
        "say whether the guard's word counts as 'has not failed'. ... Which of the two places is to hold in a later "
        "experiment is the owner's to say.\"",
    },
    {
        "id": "claims 4",
        "finding": "The stage on real volumes: 'the texts are silent' is the softer of two readings.",
        "opened": "protocol, section 5 (guard 1), 7.2, 7.3 (R1, R3) and 7.5; addendum 1, A.12; addendum 2, its head "
        "(the tie rule); COORDINATOR.md, A10 and A29, point 3.",
        "decision": "changed",
        "ruling": "A29, point 3",
        "where": "parts/90_follows.md (H.6); parts/10_brief.md; build/owner/for_the_owner.md",
        "new": "H.6, 'Whether the first guard reaches stage R: two readings': \"Read so, the guard reaches stage R: a "
        "reading there that takes a difference from arm R has no word as R stands. Read the other way, the guard was "
        "asked in stage S alone, and stage R reads the frozen weights as they are. The texts do not say which holds. "
        "Their rule for a tie takes the harder reading (quoted in H.2); it is worded for the reading of section 5, "
        "and no text says that it reaches this place.\" 'The coordinator's ruling': \"It is a ruling of the "
        "coordinator and no fixed text (amendment A29, point 3, written at 05:17 UTC on 6 December 2026): 'until the owner decides otherwise the harder "
        "reading holds, and no stage R is started on the weights of 3D-1'. The decision is the owner's.\" Page: \"On "
        "real volumes the texts read two ways; the coordinator rules for the harder until the owner decides: nothing "
        "starts on these weights.\"",
    },
    {
        "id": "claims 5",
        "finding": "'It prints no outcome of a test': the column 'caught nine times in ten' and place 6 of section G "
        "print one.",
        "opened": "making_1.json (92 comparisons, 33 with caught_nine_in_ten null; counted again here); "
        "reading/SILENCES.md, place 6; protocol, section 5; COORDINATOR.md, A29, point 4.",
        "decision": "changed",
        "ruling": "A29, point 4 (the column stays; one plain sentence on what an empty cell is; pointers in the "
        "place of the lists)",
        "where": "parts/40_answers.md ('How to read this section', point 1 and the paragraph on the column; the six "
        "paragraphs 'How sharp the test was'); parts/80_silences.md (place 6)",
        "new": "\"It gives no word of a test and no summary word of a row, because no test gave a word here. One "
        "column of the tables shows an outcome of a test all the same ...\" and: \"The reading gives the number for a "
        "difference that does not count at its margin and leaves it out for one that does. So an empty cell (`null`) "
        "in that column shows that the difference counted at its margin. Under the guard this is no word and no "
        "finding: a difference of an arm that is not trained out may count only because one side has come further. "
        "The report reads nothing from it.\" Each 'How sharp the test was' now reads: \"See the column 'caught nine "
        "times in ten' of the two tables of differences above.\"",
    },
    {
        "id": "claims 6",
        "finding": "The page: the two scorers did not agree on 'every score'.",
        "opened": "protocol, section 6 ('Twice by separate code'; 'The score without a threshold is computed once'); "
        "harness/runs/freeze.json -> two_scorers.",
        "decision": "changed",
        "where": "build/owner/for_the_owner.md; parts/10_brief.md",
        "new": "\"Two scorers agreed on every score that a test reads\"",
    },
    {
        "id": "claims 7",
        "finding": "'No word at all', 'has no word': every row has a word.",
        "opened": "making_1.json (S1 and S4-K: word 'not decided: not trained out').",
        "decision": "changed",
        "where": "parts/40_answers.md (row S1); parts/90_follows.md (H.1 and the table of H.2)",
        "new": "\"S1 has the guard's word and no word of a test: no pass, no fail and no plain 'not decided'.\" and "
        "\"S4-K has the guard's word and no word of its tests.\"",
    },
    {
        "id": "claims 8",
        "finding": "Section F, item 1: three things that addendum 2 asks the report to say are missing; item 12 (c) "
        "is thinned.",
        "opened": "addendum 2, section 7 ('What the report says, in its section on what was not as planned: the "
        "sentences above'); DISCLOSURES.md, items 1 and 12.",
        "decision": "changed",
        "where": "parts/70_not_as_planned.md (items 1 and 12)",
        "new": "\"At 03:58, before any training and four minutes before addendum 1 was fixed, the builder of the "
        "scoring code tried it on the held scan 0 of test eye 6007, a volume of version 2's forms (the depth physics "
        "that addendum 1 then changed): a network of 20 steps, and the rules with numbers searched on scan 0 of eye "
        "6006. The writer of addendum 1 did not open the outputs.\" Item 12: \"(c) Before 04:02 the second reader of "
        "addendum 1 ran the noise rule on the zones of eye 6007; addendum 1 quotes it (B.5).\"",
    },
    {
        "id": "claims 9",
        "finding": "The page: 'could not answer' is a judgement that nothing measured.",
        "opened": "the page; the report's own sentences in A and H.1.",
        "decision": "changed",
        "where": "build/owner/for_the_owner.md",
        "new": "\"Stage S did not answer its questions.\"",
    },
    {
        "id": "claims 10",
        "finding": "The page: 5.3 % where the report has 5.26 %.",
        "opened": "harness/runs/trained_out.json (1 less the ratio: 5.2602 % and 5.2588 %).",
        "decision": "changed",
        "where": "build/owner/for_the_owner.md",
        "new": "\"The main network, which every question reads, ended 5.26 % lower, from 2,000 steps and 4,000.\"",
    },
    {
        "id": "claims 11",
        "finding": "'Nobody opened a score while the queue ran' is told as a fact of the files.",
        "opened": "harness/runs/QUEUE_ENDED; report_printed_0248.started; harness/README.md (print_scores.py refuses "
        "without QUEUE_ENDED); COORDINATOR.md, A28, point 5; DISCLOSURES.md, item 17.",
        "decision": "changed",
        "where": "parts/50_guards.md (D.6)",
        "new": "\"Who opened a score, and when. ... By the coordinator's account nobody opened a score while the queue "
        "ran, and the command that printed the scores, begun at 02:48:06 UTC, was the first outside the queue to read "
        "them. No file can show that nobody opened a file. What the files show is this: the file `QUEUE_ENDED` holds "
        "02:41:15 UTC and the printing began at 02:48:06 UTC (`report_printed_0248.started`); and the command that prints the scores refuses to "
        "run before `QUEUE_ENDED` stands (`harness/README.md`).\"",
    },
    {
        "id": "claims 12",
        "finding": "Rows S4-K and S5: which half of addendum 1, A.10, 'does not hold'.",
        "opened": "addendum 1, A.10, point 3.",
        "decision": "changed",
        "where": "parts/40_answers.md (rows S4-K and S5); met.md, note 3",
        "new": "\"Both sides were held to the guard, and arm R did not meet it. So in this run a difference may be how "
        "far each has come.\"",
    },
    {
        "id": "claims 13",
        "finding": "'No ratio lies within 0.0005 of the line' is a bound made to measure.",
        "opened": "harness/runs/trained_out.json (Z at 4,000 steps: 0.9505219084311427).",
        "decision": "changed",
        "where": "parts/20_guard.md",
        "new": "\"The nearest ratio lies 0.000522 from the line (Z at 4,000 steps, on which no row's word rests); R's "
        "two lie 0.0026 from it.\"",
    },
    {
        "id": "claims 14",
        "finding": "D.1, the table of seeds 1 and 2: numbers that the texts do not ask for; if it stays, without the "
        "column 'ratio less line'.",
        "opened": "the 36 records harness/runs/{arm}_s{seed}[_4000]/record.json (read by build_report.py, which "
        "holds seed 0 against trained_out.json); COORDINATOR.md, A29, point 5.",
        "decision": "changed",
        "ruling": "A29, point 5 (the ratios stay, under a head that says that no rule reads them). The ruling does "
        "not speak of the column; it is taken out by the files: the text asks the line of seed 0 only, and the "
        "column told the side of the line for seeds that the guard does not read.",
        "where": "parts/50_guards.md (D.1); build/build_report.py (seeds_table)",
        "new": "Head: \"Beside the guard, and read by no rule: how far a ratio moves from one training to the next.\" "
        "After the table: \"At 4,000 steps there is one twin of 8,000 steps an arm, so no such spread can be given "
        "there, where the deciding word was given. The report draws nothing from these numbers, and it tells no word "
        "that another seed 'would have given': the table has no column for the side of the line.\"",
    },
]
