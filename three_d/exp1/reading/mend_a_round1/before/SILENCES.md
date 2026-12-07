# Where the texts did not decide: the reading in this folder (`read.py`)

The texts are the protocol of experiment 3D-1 (version 2), addendum 1 and addendum 2. The tie
rule is that of addendum 2 (its head): the harder reading, by which a pass of S1, S2, S3, S4,
S4-K or S5 and the words "shortcut" and "anatomy" are harder to earn; where two readings give
"fail" and "not decided", the word is "not decided" and both are given. For each place below:
where it stands, the two readings, the one taken. Where the tie rule does not choose, that is
said.

## Part 1. `FORMAT.md` held against the code of the harness

`reading/records/FORMAT.md` (SHA-256 fabc172d...948edf, as it stood at 12:45 UTC on 5 December
2026) was followed to the letter. Nothing in it was found wrong against the code of the
harness. Held against the code, line by line: the form of `scores.json` and of
`scores_step_11.json` (`freeze.gathered`, `freeze.freeze`, `freeze.freeze_step_11`); the parts
`main`, `per_eye`, `own_family`, `per_volume` of a run and the threshold sets `own` and
`eye6006` (`evaluate.run_test`, `evaluate.threshold_sets`); the names of the scores
(`scores.score_volume`, `scores.k_scores`, `scores.tail_rates`, `scores.p_scores`,
`scores.mean_of`); the best rule and the entry of a rule (`rules.best_rule`, `rules.run_test`);
`trained_out.json` (`run_queue.trained_out_words`, `run_queue.run_job`,
`run_queue.trained_again`); the cuts (`run_queue.CUTS`, `arms_of`, `seeds_of`) and
`test_eyes_begun.json`; the names of the runs (`run_queue.run_dir`,
`steps_of_the_three_seeds`); the arms of a reading (`places.READINGS`); how a making is run and
how two makings are held against each other (`print_scores.run_making`, `differences`). No
record of the queue was opened for this.

## Part 2. The twenty places that the writer of the format listed

`reading/records/SILENCES.md` lists twenty places with both readings. This making takes each
as that file has it; the numbers are its numbers.

1. Which scorer: `scores.json` of the harness's scorer. `scores_second.json` and `freeze.json`
   are not opened.
2. The arithmetic at an edge: exact fractions of the decimal numbers that the record holds;
   no tolerance, no square root in a test.
3. A score that is no number in one seed: no test on that difference holds; the d_i is null.
4. "Every d_i lies between -b and +b": without the ends. The other reading is given under
   `two_readings`, place `within_ends`.
5. "The size of the mean plus twice the standard deviation": the size of the mean, plus twice
   the standard deviation. The other reading: place `within_size`.
6. What a "no" would have caught: with the margin of the test "counts", beside every
   difference that does not count at +m and has a standard deviation.
7. "If the rows disagree in sign": by the means of the d_i of the rows; a mean of exactly 0
   disagrees with nothing.
8. 2D-P beside a row that is read at 4,000 steps: always the runs of 2,000 steps, on both
   sides, on seeds 0, 1 and 2.
9. The fail of S2 where H is no ceiling: a score that is "not read" fails nothing. The other
   reading: place `S2_fail_without_ceiling`.
10. The fail of S5 in K2: both forms have to stay. The other reading: place
    `S5_fail_K2_first_form`.
11. When seeds 3 and 4 are called: by the row's own differences (not by H against the rule,
    not by the rate e, not by what stands beside); a standard deviation above half the margin
    of "counts"; the test neither counts with either sign nor stays or is within; a half of
    S4-K that is not decided calls for all three arms; no call where an arm was cut, lacks a
    seed of 0, 1, 2, or the word is the guard's.
12. A cut arm and the guard "trained out": an arm that a cut took whole is no arm of the row.
13. "The held family leaves nothing to learn": said wherever the row "all" stays and H does
    not count, whatever the word of S1 is.
14. "N counts above R": R less N counts at -0.02, in L or in U, said where S4 is not decided.
15. "Holds with the first thresholds and not with the second": the word is pass or fail and
    the word with the thresholds of eye 6006 is another.
16. The halves of S4-K and the guards: the guard and the steps hold for the row; with one
    seed of N the wiring half is not decided and the depth half is as it reads.
17. Seeds 1 and 2 of Z cut, and X cut: "not decided", since R less Z cannot count on one seed.
18. Five-seed numbers beside: for a row all of whose arms have seeds 3 and 4.
19. The sign against 2D-P: of the mean of the d_i; said where both means are numbers, one
    above 0 and the other below.
20. The rate e where the pass was earned in L and in U: e on the L marks in every case, on the
    U marks as well whenever U is among the scores of the pass.

## Part 3. Places found while this making was written

A1. **The guard "trained out" and the words that stand beside the word of a row.** Protocol,
    section 5, the three guards, (1): "Trained out (4.2): no word from arms that were not."
    `FORMAT.md`, 2.5, puts the guard's word into `word` and `word_on_three_seeds` and does not
    say what stands in `word_on_five_seeds`, in `extra.wiring` and `extra.depth` (S4-K) and in
    `extra.word_with_thresholds_from_eye_6006` (S4). (a) They keep the word that the rule gives
    from the differences. (b) They carry the guard's word too. Taken: (b), the harder one: in
    a row whose arms are not trained out, or not checked, no "pass" stands anywhere. The
    differences are given all the same, and so are the lists that say where a test holds
    (`fails_in`, `nothing_to_learn_in`, `word_of_the_score`, `counts_in`, `within_in`,
    `passes_on`, `stays_on`, the signs against 2D-P). What `FORMAT.md` words by "the word"
    follows `word`: `pass_earned_in` is empty and `shortcut` null, `tubes_teach_more` and
    `depends_on_where_the_threshold_was_set` are false. No case of `cases.json` shows this
    place: there the guard's words stand in S3 alone.
A2. **A word in `trained_out.json` that is none of the three.** The queue writes "trained
    out", "not trained out" or "not checked". (a) Any other word is read as "trained out".
    (b) It is read as not checked. Taken: (b); the row says "trained out: not checked", and
    the word is given back as it stands. An arm without an entry is read the same way.
A3. **Which arms have to be trained out at 4,000 steps.** Protocol, 4.2: "A twin with 8,000
    steps of seed 0 then says whether 4,000 was enough". (a) The arm that was not trained out
    at 2,000 steps. (b) Every arm of the row, since all of them were trained again. Taken:
    (b), as `FORMAT.md`, 2.5, has it; the harder one.
A4. **The helper that is not the frozen one.** Protocol, 12.8, gives the SHA-256 of
    `protocol/power_of_the_rule.py`. (a) Whatever stands at that place is called. (b) Its
    digest is held first, and where it is another file no number is taken from it. Taken:
    (b): `caught_nine_in_ten` is then null in every difference, and a line says so in the
    making's log. No word depends on it. The tie rule does not choose.
A5. **A file of the runs directory that does not stand or is no JSON.** The texts speak of a
    score that is no number and of an arm that was cut; `FORMAT.md` of an absent key and an
    absent run. (a) The making ends with an error. (b) The file is read as holding nothing: no
    run, no score of a rule, no entry "trained out", no number of cuts. Taken: (b). The words
    then follow by the rules that stand: "trained out: not checked" without
    `trained_out.json`, "not decided" without scores. `cut` is null without
    `test_eyes_begun.json`, and then no arm is taken as cut. Never a guess, and no row hides
    another.
A6. **A row that cannot be read at all**, because a record has a form that no code of the
    harness writes. (a) An error. (b) That row has `word` null and says why under
    `not_read_because`; the other rows are given. Taken: (b). This is the one key that
    `FORMAT.md` does not name; it cannot arise on a record of the queue's own form.
A7. **A rule that the record does not name, or does not score.** (a) The difference has no
    seeds. (b) It has the seeds of its arm, each with a d that is no number. Taken: (b): a
    rule has no runs; its one score is missing. No test holds either way. `second` is null
    where `best_rule` does not name the rule.
A8. **`not_decided` of a difference on which no test can be made** (fewer than two seeds, a
    d that is no number, an arm that was cut). `FORMAT.md`, 2.2: "every test of the comparison
    is false"; 2.3: "none of these holds". (a) False, as one of the tests. (b) True, since none
    holds. Taken: (b). Such a difference calls no seeds (it has no standard deviation).
A9. **`stays_at_or_below_bound` and `within_bound_of_0` where the difference has no bound
    and no test can be made.** (a) False ("every test false"). (b) Null ("null where bound is
    null"). Taken: (b): the key says that the difference has no such test.
A10. **The recall of a rule beside a difference that has no seeds.** (a) Null, as a mean over
    no seeds. (b) The rule's one number. Taken: (b), by `FORMAT.md`, 2.3. It arises only
    where runs of R or of H are missing.
A11. **A cut that the record names, and runs of the cut arm that stand all the same.**
    `FORMAT.md`, 1.5: "A cut arm has no run". (a) The runs are read. (b) The cut holds: from
    cut 3 every difference with X has no seeds, from cut 2 every difference with 2D-P, from
    cut 1 R in its own family against 2D-P. Taken: (b), the harder one for S3 (addendum 1,
    A.9: "If arm X is cut, S3 cannot pass"). Which seeds cuts 5 and 6 left is read from the
    runs that stand.
A12. **`two_readings` in a row that called seeds 3 and 4.** By the other reading of "within"
    a row could have failed on three seeds and called nothing. (a) The other reading is
    followed through the call. (b) It is applied to the seeds that give `word`, all else as
    it is. Taken: (b), by `FORMAT.md`, 2.8 ("worked on the seeds that give word").
A13. **When a row has five seeds.** `FORMAT.md`, 2.7: every arm of the row has the runs of
    seeds 3 and 4. An arm with one of the two, or with runs of other steps than the row is
    read at, gives the row no five seeds. Arms that a cut took whole are not asked.
A14. **The best rule** (protocol, 4.4) is taken from `best_rule` of the record of the rules
    and is not made again from the numbers of the search. (a) Made again here. (b) Taken as
    written. Taken: (b), by `FORMAT.md`, 1.3; the search's own rule for equal scores is the
    harness's (addendum 2, 1.4).
A15. **The tests on e where S3 was decided on three seeds and five stand all the same.**
    Addendum 2, section 4, point 4: "a reading that was decided on three seeds stands ...
    where seeds 3 and 4 were trained for S3, the tests on e read five d_i too". (a) The word
    "shortcut" reads five d_i whenever R, Z and X have seeds 3 and 4. (b) It reads the seeds
    that give the word of S3. Taken: (b), by `FORMAT.md`, 2.7 ("extra belongs to the seeds
    of word"); the tests on e on five seeds stand under `comparisons_on_five_seeds` in every
    case. Seeds 3 and 4 of Z are trained only where S3 called them, so the two readings part
    only where step 11 was started for S3 without a call.
