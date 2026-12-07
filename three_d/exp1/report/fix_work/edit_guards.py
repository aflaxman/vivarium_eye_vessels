"""Applies the mends of section D to report/build/parts/50_guards.md.  Each old text must stand exactly once."""
from pathlib import Path

PART = Path(__file__).resolve().parents[1] / "build" / "parts" / "50_guards.md"
text = PART.read_text()

CHANGES = [
    # D.1: what is not known
    (
        "**What is not known.** The text asks the line of seed 0 only, and each arm has one twin of 8,000 steps. So "
        "how far the ratio at 4,000 steps moves from seed to seed is not known.",
        "**What is not known.** Two things. At how many steps arm R would be trained out is not known: the guard "
        "measured that 2,000 steps and 4,000 steps were not enough by its line, and no text names a longer twin. "
        "And the text asks the line of seed 0 only, and each arm has one twin of 8,000 steps; so how far the ratio "
        "at 4,000 steps moves from seed to seed is not known.",
    ),
    # D.1: the ratios of seeds 1 and 2 (A29, point 5)
    (
        "**Beside the guard, and read by no rule: seeds 1 and 2 at 2,000 steps.** The six arms that were trained "
        "again have runs of 2,000 steps and of 4,000 steps for seeds 1 and 2 as well, and every run wrote its loss "
        "on the same 64 windows into its record. So the ratio from 2,000 to 4,000 steps can be worked out for three "
        "seeds of these arms. The text does not ask for it. The guard reads seed 0 alone, no word reads the other "
        "two, and no word changes by them.",
        "**Beside the guard, and read by no rule: how far a ratio moves from one training to the next.** Arm R's "
        "ratio lies 0.0026 from the line. A reader who weighs that needs to know how far such a ratio moves "
        "between two trainings that differ in their random numbers alone. The records hold it for 2,000 steps. "
        "The six arms that were trained again have runs of 2,000 steps and of 4,000 steps for seeds 1 and 2 as "
        "well. Each is a training of its own from its first step, and the run of 4,000 steps draws other windows "
        "than the run of 2,000 steps, as a twin does. Every run wrote its loss on the same 64 windows into its "
        "record. So the ratio from 2,000 to 4,000 steps can be worked out for three seeds of these arms. The text "
        "does not ask for it. The guard reads seed 0 alone, no rule reads the other two, and no word changes by "
        "them.",
    ),
    (
        "the freeze names every one of these records. Between the three seeds of an arm the ratio differs by "
        "[[V:least_span]] to [[V:greatest_span]] (computed here). The report draws nothing from these numbers.",
        "the freeze names every one of these records. Between the three seeds of an arm the ratio differs by "
        "[[V:least_span]] to [[V:greatest_span]] (computed here: the largest ratio of an arm less its smallest; the "
        "least and the greatest of the six arms). At 4,000 steps there is one twin of 8,000 steps an arm, so no "
        "such spread can be given there, where the deciding word was given. The report draws nothing from these "
        "numbers, and it tells no word that another seed 'would have given': the table has no column for the side "
        "of the line.",
    ),
    # D.3
    (
        "the number of cuts in force when the test eyes were first read is 0",
        "the number of cuts in force when the queue's first job on the test eyes started is 0",
    ),
    # D.4
    (
        "A fault of step 11 had been found before any score existed and a mend had been fixed by digest",
        "A fault of step 11 had been found when the queue had scored nothing yet, and a mend had been fixed by "
        "digest",
    ),
    # D.6: who opened a score
    (
        "**Nobody opened a score while the queue ran.** The rule (addendum 2, section 4, point 5): [[Q:A2.4.5a]]. "
        "The file `QUEUE_ENDED` holds 02:41:15 UTC; the command that printed the scores began at 02:48:06 UTC, and "
        "it was the first outside the queue to read them. The one direct look into the queue's folder, at its "
        "start, is item 17 of section F; no record and no score was opened then.",
        "**Who opened a score, and when.** The rule (addendum 2, section 4, point 5): [[Q:A2.4.5a]]. By the "
        "coordinator's account nobody opened a score while the queue ran, and the command that printed the scores, "
        "begun at 02:48:06 UTC, was the first outside the queue to read them. No file can show that nobody opened "
        "a file. What the files show is this: the file `QUEUE_ENDED` holds 02:41:15 UTC and the printing began at "
        "02:48:06 UTC (`report_printed_0248.started`); and the command that prints the scores refuses to run before "
        "`QUEUE_ENDED` stands (`harness/README.md`). What the coordinator had read of the scores when this report "
        "was ordered, at 02:55 UTC, is written down (amendment A28, point 5): [[Q:C.A28.5]]. The one direct look "
        "into the queue's folder, at its start, is item 17 of section F; no record and no score was opened then.",
    ),
    # D.6: the test eyes (A29, point 1)
    (
        "**The test eyes were read once, and they are no longer unseen.** [[Q:A2.7.once]] (addendum 2, section 7). "
        "Every run was scored on eyes 6007 and 6008 once, by the queue's own step, from 02:09:14 UTC on 6 December "
        "on (`test_eyes_begun.json`). These scores are printed. So the two eyes are no longer unseen for anything "
        "that follows. The earlier reads of a test eye, before any training, are in section F (items 1, 5, 9, 12 "
        "and 13).",
        "**The queue scored every trained network on the test eyes once, and they are no longer unseen.** The rule "
        "(addendum 2, section 7): [[Q:A2.7.once]] The same section says what 'read once' covers: "
        "[[Q:A2.7.after0407]] Every run was scored on eyes 6007 and 6008 once, by the queue's own step; its first "
        "job on the test eyes started at 02:09:14 UTC on 6 December (`test_eyes_begun.json` -> `first_job`, "
        "`written`). These scores are printed. So the two eyes are no longer unseen for anything that follows. "
        "'Read once' is not the whole of it: before any training of the queue, a trial of the scoring code had read "
        "one scan of test eye 6007, and three more reads of a test eye scored no method (section F, items 1, 5, 9, "
        "12, 13 and 28).",
    ),
    # D.7
    (
        "| on the answers of the threshold fields, before any test eye was read (written 2026-12-06T02:06:52Z) |",
        "| on the answers of the threshold fields, before the queue's first job on the test eyes (written "
        "2026-12-06T02:06:52Z) |",
    ),
    (
        "(amendment A21, point 1). Before any test eye was read: 364 numbers compared,",
        "(amendment A21, point 1). Before the queue's first job on the test eyes: 364 numbers compared,",
    ),
    # D.9: fixed before the queue's first job on the test eyes; what was known of the guard's words
    (
        "**Fixed before any test eye was read.** Addendum 2 (section 4, point 3):",
        "**Fixed before the queue's first job on the test eyes.** Addendum 2 (section 4, point 3):",
    ),
    (
        "The test eyes were first read five hours later, at 02:09:14 UTC, and the queue held the same digest then "
        "and at the freeze (`test_eyes_begun.json` -> `reading_sha256`; `freeze.json` -> `reading`).",
        "The queue's first job on the test eyes started five hours later, at 02:09:14 UTC, and the queue held the "
        "same digest then and at the freeze (`test_eyes_begun.json` -> `reading_sha256`; `freeze.json` -> "
        "`reading`). A trial of the scoring code had read one scan of a test eye 17 hours before the reading was "
        "fixed, before any training (section F, items 1 and 28).\n\n"
        "**What was known of the guard's words when the reading was fixed.** The queue wrote the guard's words for "
        "2,000 steps at 16:54:34 UTC on 5 December, four hours before the reading was fixed "
        "(`harness/runs/queue.log`). The fixed text lets them be seen (addendum 2, section 4, point 5): "
        "[[Q:A2.4.5seen]] The rest is the coordinator's account (section F, item 29). At 17:06 UTC the coordinator "
        "saw from the counts of the queue's progress that six arms were being trained again: so that at least one "
        "arm of every row was not trained out at 2,000 steps, and not which. From then on the names of the runs in "
        "the queue's log lines showed which six arms had runs of 4,000 steps. The coordinator first opened "
        "`trained_out.json` at 02:51 UTC on 6 December, after the scores were printed. The makers of the reading "
        "and those who compared the makings had no leave to open the queue's folder, and none reports having "
        "opened it; no file can show more than that. Three points of the coordinator's amendment on the silences "
        "were written after 17:06 UTC with that knowledge (points 22, 23 and 24, at 17:08, 17:40 and 19:09 UTC); "
        "they are on the name of a best rule and on the helper. The reading's last rounds of comparison ran after "
        "it too. What stood before the first word was written: the protocol's rule for an arm that is not trained "
        "out (02:23 UTC), the harness that computes the word (the gate passed at 12:44 UTC), and the points of the "
        "amendment that are on the guard (points 14, 18 and 20, at 14:20, 15:05 and 15:49 UTC). The words for 4,000 "
        "steps, which gave every row its word, were written at 01:48 UTC on 6 December, after the reading was "
        "fixed.",
    ),
    # D.9: what the sameness shows (item 24, second half)
    (
        "And the two makers are less apart than two people would be: [[Q:D.24]] (item 24).",
        "And the two makers are less apart than two people would be: [[Q:D.24]] (item 24). The second half of that "
        "sentence matters under this outcome: every word of this report comes from one rule of the format (2.5), "
        "which both makings read alike. One thing stands beside it: the third hand, which read neither making and "
        "of the format only its first part, came to the same word for every row from the fixed texts "
        "(`report/third.json` -> `the_guard` -> `rows_and_arms`).",
    ),
    # D.9: the third hand, with both numbers
    (
        "In one place its reading had parted from the makings: place 11 of the list of silences (section G), on "
        "which no word and no call rests here.",
        "In one place its reading parts from the makings: place 11 of the list of silences (section G), in its "
        "part on when a difference is decided. It is about eight differences: R less the best rule in the "
        "capillary rows of L and of U (row S1) and X less Z in L and in U (row S3), each from both sets of runs. "
        "For these the makings hold a bound of +0.02; the third hand holds no bound. The +0.02 is the reading "
        "that the coordinator's amendment took before the reading was fixed (A26, point 6): such a difference is "
        "decided when it counts, with either sign, or stays at or below the bound. It is the harder reading, "
        "because it gives fewer second tries. 'No bound' is the third hand's own reading of the table of section "
        "5, which names only 'counts' for these differences. The text is silent. The two readings differ in the "
        "bound of these eight differences, and so in whether five of the 62 differences are 'decided' for the "
        "call of seeds 3 and 4; they differ in no number, in no word and in no call. Under the guard's word no row "
        "calls, by either reading (`report/third.json` -> `against_the_makings` -> "
        "`where_my_reading_parts_from_the_makings`). The tables of section C print the making's 0.02 in the column "
        "b of these differences.",
    ),
]

for old, new in CHANGES:
    found = text.count(old)
    if found != 1:
        raise SystemExit(f"stands {found} times, not once: {old[:80]!r}")
    text = text.replace(old, new)
PART.write_text(text)
print("50_guards.md mended:", len(CHANGES), "places")
