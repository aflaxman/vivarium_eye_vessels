# Where the texts did not decide: the making in `reading/b`

Each place has the sentence, the two readings and the one taken. The tie rule is that of
the head of addendum 2: the harder reading, by which a pass of S1, S2, S3, S4, S4-K or S5
and the words "shortcut" and "anatomy" are harder to earn; of "fail" and "not decided" the
word is "not decided" and both are given. Where the tie rule does not choose, the entry
says so. The names of what is read and given are those of `reading/records/FORMAT.md` as
amendment A26 of the coordinator left it (`COORDINATOR.md`: its 24 points, written
between 13:55 and 19:09 UTC on 5 December 2026). Each place says at its end what A26
decided, by its point: "A26 (9)". Where the making read a place otherwise before A26, the
entry says so.
Part A has the places of the three fixed texts. Part B has the places where `FORMAT.md`
itself can be read two ways. Part C has what does not fit between `FORMAT.md`, A26 and
the code of the harness. The numbers in `read.py` ("SILENCES 9") are those of part A.

The list of the records (`reading/records/SILENCES.md`) has 47 places. Its places 34 to
41 are those of points 17, 19 and 20 of A26. They stand here as: 34 in A 32 and C 2; 35
in B 10; 36 in B 11 and A 25; 37 in B 9; 38 in A 35; 39 in B 13; 40 in B 18; 41 in B 5.
Its places 42 and 43 were listed when the two makings were compared for the third time,
and points 22 and 23 of A26 decide both as the records took them: 42 (what names a best
rule) stands here in B 17 and B 22, 43 (what "a helper that cannot be loaded" covers) in
B 19. Point 21 of A26 stands in B 10 (a), B 17 (b) and A 35 (c); its part (d) speaks of
the answers, not of a making. Point 22 stands in B 17 and B 22 (a), B 21 (b), B 19 and
B 20 (c).
Its places 44 to 47 were listed when the two makings were compared for the fourth time,
and point 24 of A26 decides all four. They stand here as: 44 (the digits of a rule's
word) and 45 (which numbers a rule's word may hold) in B 22, by point 24 (a): the name of
a best rule is one of seven words; 46 (what a function of the helper's file is) in B 23,
by point 24 (b): a def of that file; 47 (a helper that ends the process and cannot be
stopped from it) in B 24, by point 24 (c). Point 24 (d) says when the makings are done;
it speaks of the comparison, not of a making. Where point 24 leaves a place of its own
words two ways, B 23 and B 24 name it with both readings.

## A. The fixed texts

1. **Which scorer is read.** Protocol 6: "Every score that a test of section 5 reads is
   computed by the harness and again by a second scorer". (a) The harness's scores,
   `scores.json`. (b) The second scorer's file. Taken: (a). The freeze has held the two to
   1e-6 before `QUEUE_ENDED` stands. The tie rule does not choose. No score is read from
   `scores_second.json`. A26 (7): stands. A test that holds by both scorers' numbers is in
   no text and is not built. The report names every comparison that lies within 0.00001 of
   an edge, from the d_i, the mean and the standard deviation that are given here.
2. **"Every d_i lies between -b and +b"** (protocol 5, "within"). (a) With the ends. (b)
   Without. Taken: (b), the harder for the fail of S4. Fail against not decided: the other
   word is given in `two_readings`, place `within_ends`. A26 (1): the place stays a tie,
   and a row that is "fail" by it calls no seeds (22). A26 (10): for S2x the other reading
   is not built; its `two_readings` is `[]`, and the report says from the numbers of R less
   X whether the other reading would say "drawing the physics at random bought nothing".
3. **"The size of the mean plus twice the standard deviation"** (protocol 5, "within").
   (a) |mean + 2 sd|. (b) |mean| + 2 sd. Taken: (b), which is never the smaller. Place
   `within_size`. A26 (1), (10): as 2. The two places read the other way together count as
   one other reading (22).
4. **A score that is no number in one seed.** Addendum 2, 1.5: "A score of a volume whose
   counts are all 0 is no number. It is left out of the mean over the volumes". It speaks of
   volumes, not of runs. (a) The seed is left out and the tests read the others. (b) No test
   of that difference holds. Taken: (b): no pass, and "not decided" before "fail". The same
   holds for a score that a run which stands does not hold at all (an absent name): it is
   not filled in and not left out; its d_i is `null`. A26 (4), (6): no silence. Protocol
   12.7 decides (b): "The tests of section 5 take three (or five) runs of an arm". The same
   sentence decides a difference with two or four d_i (25).
5. **The arithmetic at an edge.** Protocol 5: "above m", "at or below b". (a) Binary
   floating point. (b) The decimal numbers of the record, exactly. Taken: (b). With (a)
   0.63 - 0.61 is a hair above 0.02 and a word would follow from the order of a sum. The
   tie rule does not choose. A26 (6): stands. A third way, exact arithmetic on the binary
   value of each float, is listed and not taken.
6. **What a "no" would have caught.** Protocol 5: "Beside every 'stays at or below', every
   'within' and every 'not decided' the report prints the smallest true difference that the
   test 'counts' would have caught". Which margin: (a) that of the test "counts" of the
   difference, (b) the bound b. Taken: (a), the test that the sentence names; for the rate
   e the margin is 0. Given beside every difference that does not count at +m and has a
   standard deviation. No word depends on it. The helper is called with the standard
   deviation as written (`sqrt` of the exact variance), the margin and n. At a spread of
   exactly 0 the helper's own floating point decides: it gives 0.05 for (0, 0.05, 3) and
   0.051 for (0, 0.05, 5). It is called as it stands. A26 (6): the margin is no silence,
   the sentence names the test "counts". A26 (4): the number is given only where the
   difference has three d_i on three seeds or five on five (25).
7. **"If the rows disagree in sign"** (protocol 5). Of what: (a) the signs of the means of
   the d_i of the rows, (b) the signs of single seeds. Taken: (a); a mean of exactly 0
   disagrees with nothing. No word depends on it. A26: stands; the sentence is carried
   under a word of the guard.
8. **2D-P beside a row that is read at 4,000 steps.** Addendum 1, A.10: "Beside both, with
   no rule reading them". (a) The runs of 2,000 steps on both sides, always. (b) R as the
   row reads it, and 2D-P at 4,000 steps where it was not trained out at 2,000 (the queue
   then trains it again), else at 2,000. Taken now: (b), on seeds 0 to 2 only; R in its
   own family against the four pictures likewise; in `comparisons_at_2000_steps` R is read
   at 2,000 steps and 2D-P as in `comparisons`. No word depends on it; the sentence on the
   sign against 2D-P does. A26 (9): (b). Before A26 this making had (a).
9. **The fail of S2 where H is no ceiling.** Protocol 5, row S2: fail "either counts at
   +0.05"; not decided "where H is no ceiling in a score, the word for that score is 'not
   read: H is no ceiling'". (a) H less R counts in a score without a ceiling: fail. (b) That
   score is not read and cannot fail the row. Taken: (b), "not decided"; the other word is
   given, place `S2_fail_without_ceiling`. A26 (1): the place stays a tie, and a row that
   is "fail" by it calls no seeds (22). A26 (3): a score that is not read calls no seeds
   (24).
10. **The fail of S5 in K2.** Addendum 1, A.10: "Fail: on every one of the four the
    difference stays at or below +0.02". (a) K2 in its first form. (b) K2 in both forms.
    Taken: (b), "not decided" before "fail"; place `S5_fail_K2_first_form`. A26 (1): the
    place stays a tie, and a row that is "fail" by it calls no seeds (22).
11. **When seeds 3 and 4 are called.** Addendum 1, A.15, point 3: "in at least one score
    that its row of the table names, the test is not decided and the standard deviation of
    that score's d_i is above half the margin".
    (a) Which differences: every test of the row (the ceiling of S1 and S2, the rate e,
    what stands beside), or the row's own differences. Taken: the row's own. Addendum 2,
    section 4, point 4, settles the rate e the same way.
    (b) Half of which margin: of "counts" (m) or of the bound (b). Taken: m, the larger
    wherever they differ. "Above" is not "at": a spread of exactly half the margin calls
    no seeds.
    (c) "The test is not decided": the difference neither counts, with either sign, nor
    stays or is within. X less Z (S3) and R less the best rule in the capillary rows (S1)
    have the test "stays at or below +0.02" for this, though their rows name only "counts"
    for them: such a difference is decided when it counts, with either sign, or stays. The
    other reading (decided only when it counts) gives more second tries.
    (d) An arm that was cut, or seeds 1 and 2 of an arm that were cut. Called by what the
    record holds, or by the number of the cut. Taken: both must allow it: no arm of the
    row was cut whole, the cut took no seeds of an arm of the row, and every arm has its
    three runs at the steps of the row. The queue refuses step 11 by the number of the cut.
    Every choice gives fewer second tries. A26 (6): (c) stands. A26 (13): (d) holds
    whatever runs stand (26). A26 (1), (2), (3) add three conditions: 22, 23 and 24.
12. **A cut arm and the guard "trained out".** Protocol 6: "A reading whose arm has no twin
    says 'trained out: not checked' and is given no word"; addendum 1, A.9: "A fail stands
    without X". (a) A cut arm without a twin takes the word of its rows. (b) An arm that a
    cut took whole is no arm of the row for the guard. Taken: (b); else S3 could not keep
    the fail that A.9 gives it. 2D-P and R0 are arms of no row and guard none. For S2x no
    later text speaks: with X cut it is `no pass and no fail` with the sentence
    `S2x.X_was_cut`, where section 6 alone gives "trained out: not checked"; no pass and no
    fail hangs on it. A26 (6): stands as taken.
13. **Where "the held family leaves nothing to learn" is said** (protocol 5, row S1, cell
    "not decided"). (a) Only where S1 is not decided. (b) Wherever the row "all" stays and
    H does not count. Taken: (b), by the names; where R stays and H does not count S1 is
    never "fail" in that score. No word depends on it. A26: stands.
14. **"If N counts above R"** (protocol 5, row S4, cell "not decided"). At which margin:
    taken as S4's own, R less N counts at -0.02 in L or in U. Where it is said: (a) only
    where S4 is "not decided"; (b) wherever N counts above R, beside a pass too. Taken now:
    (b): a pass of S4 that is earned in one score while the tubes win in the other does not
    stand without the sentence. Under a word of the guard the key `tubes_teach_more` is read
    from the differences and its sentence is not carried. A26 (8): (b). Before A26 this
    making had (a).
15. **"Holds with the first thresholds and not with the second"** (protocol 4.2). Taken:
    the word with N's own thresholds is pass or fail and the word with those of eye 6006
    is another word. A26: stands.
16. **S4-K has two halves and one row.** Addendum 2, section 4, point 4, names its arms as
    one reading. (a) The guard "trained out" and the steps hold for each half by its own
    arms. (b) They hold for the row. Taken: (b); the queue trains all three arms again.
    A26: stands. The halves on five seeds are 23, under the guard 27, after a cut of N's
    seeds 26.
17. **Seeds 1 and 2 of Z cut, with X cut** (protocol 6; addendum 1, A.9). With one seed R
    less Z cannot count. Taken: "not decided", not "not decided: X was cut". A26 (6): no
    silence: arithmetic, and section 6. A26 (13): the word is "not decided" also where Z
    was trained again and three seeds of it stand (26).
18. **Five-seed numbers "printed beside"** (addendum 1, A.15, point 3). For an arm or for
    a row. Given for a row all of whose arms have seeds 3 and 4 at the steps of the row.
    A26: stands; a five-seed number of one arm alone is the report's.
19. **The sign against 2D-P** (addendum 1, A.10). Taken: the sign of the mean of the d_i;
    said where both means are numbers, one above 0 and one below. Which difference against
    2D-P: that on the twelve main scans; R in its own family is given in S5 and its sign
    is not read. A26 (6): stands. Which runs the difference reads is 8.
20. **A record that lacks what a row needs.** The texts give a word for an arm without a
    twin ("trained out: not checked") and for a cut. They give none for a file that is
    missing. Taken: without `trained_out.json`, or without an entry or with a word that is
    none of the three, the word is "trained out: not checked". No number is guessed and no
    row hides another. The form of a row that cannot be read at all is 33.
21. **Runs of step 11 before the second freeze.** Addendum 2, section 4, point 6. Runs of
    seeds 3 and 4 are read from `scores_step_11.json` alone and only while `STEP_11_ENDED`
    stands; seeds 0 to 2 from `scores.json` alone. Not touched by A26.
22. **A row that is "not decided" by the reading taken and "fail" by the other reading of
    a place (2, 3, 9, 10).** Addendum 1, A.15, point 3: "A reading that was decided on three
    seeds stands." (a) It came out "not decided" and calls seeds 3 and 4 like any other. (b)
    By the other reading it was decided on three seeds and stands: no call. Under (a) a
    pass can be earned on five seeds where (b) has a fail that stands. Taken: (b). The two
    places of "within" read the other way together count as such a reading; where neither
    alone changes the word and both together do, `two_readings` names the pair
    `within_ends+within_size`. A26 (1): (b). Before A26 this making had (a).
23. **A half of S4-K on five seeds.** Addendum 2, section 4, point 4, names S4-K as one
    reading with three arms; addendum 1, A.10, gives the depth half a pass, a fail and an
    "else not decided" of its own. (a) Where a half calls, both halves are read again on
    five seeds. (b) Only the half that called is read again. Under (a) a half that did not
    call can earn a pass on five seeds; under (b) a pass of three seeds stands that five
    seeds do not bear out. Taken: the harder word, half by half. A half calls by itself.
    The half that called takes its word from five seeds. A half that did not call keeps its
    word of three seeds only where five seeds give the same word; else it is "not decided",
    both words are given, and the row carries the sentence
    `S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds`. A26 (2): so decided.
    Before A26 this making had (a).
24. **A score of S2 that is "not read: H is no ceiling", and the call.** Addendum 1, A.15,
    point 3: "the test is not decided". (a) H less R in that score is not decided and calls.
    (b) The score is not read, which is not "not decided": it does not call. Taken: (b):
    fewer second tries at a pass of S2. A26 (3): (b). Before A26 this making had (a).
25. **A test on two or four d_i.** Protocol 12.7: "The tests of section 5 take three (or
    five) runs of an arm." No silence. Every test of a difference is false, and what a "no"
    would have caught is `null`, unless it has three d_i that are numbers on three seeds or
    five on five. The mean is given from one d_i on, the standard deviation from two on.
    A26 (4). Before A26 this making tested a difference from two d_i on. A26 (19 (b)): a
    difference asked on five seeds that has three d_i gets no test either (B 11).
26. **After a cut of seeds 1 and 2 of an arm that was then trained again.** Protocol 6:
    "seeds 1 and 2 of Z (S3 is then 'not decided'); seeds 1 and 2 of N (S4 likewise)". Where
    the arm was not trained out the queue trains three seeds of it with 4,000 steps. (a)
    Section 6 says what follows from one seed; with three seeds 4.2 holds and the row can
    earn any word. (b) Section 6 is a rule: the row is "not decided" whatever runs stand.
    Taken: (b). From cut 5 that is S3; from cut 6 also S4 and the wiring half of S4-K; the
    depth half reads R and 2D-V and is read as it is. The runs are given in the comparisons
    and earn no pass and no fail; `two_readings` is `[]`; no seeds are called. A26 (13):
    (b). Before A26 this making had (a) for the word and (b) for the call. Taken as the
    records have it: the word with the thresholds of eye 6006 is "not decided" too, and
    where a guard holds as well the guard's word stays. A26 (18): both stand.
27. **A word of the reading under the guard "trained out".** Protocol 5, guard (1): "no
    word from arms that were not"; protocol 6: "is given no word". (a) Only `word` holds the
    guard's word; the words of the halves and with the other thresholds are those of the
    differences. (b) No key of the row holds a word of the reading. Taken: (b): `word`,
    `word_on_three_seeds`, `word_on_five_seeds` and, in `extra`, `wiring`, `depth` and
    `word_with_thresholds_from_eye_6006` hold the guard's word. A26 (14): (b). Before A26
    this making had (a) for the three keys of `extra`.
28. **The sentence that 2D-P is not trained out.** Protocol 4.2: "This is asked of R, H, N,
    Z, X, 2D-V and 2D-P". S4-K and S5 give the entry of 2D-P in `trained_out` after their
    arms, and the sentence `2D-P_is_not_trained_out` where the word of 2D-P at the steps
    its runs are read at is another than "trained out". A26 (9). Taken as the records
    have it: the sentence is said also where 2D-P has no entry there (after cut 2 the
    queue writes "not checked"), and under a word of the guard. A26 (18): both stand.
    The tie rule does not choose.
29. **Whose twin of 8,000 steps** (protocol 4.2). (a) The twin of the arm that was not
    trained out at 2,000 steps. (b) The twin of every arm of the row that was trained again.
    Taken: (b): no word from an arm that is not trained out (guard 1). A26 (6): (b). This
    making had it.
30. **Which word of the guard comes first** where one arm of a row is "not checked" and
    another "not trained out" at the steps of the row. Taken: "trained out: not checked".
    Neither is a hoped-for word. A26 (6): so decided. This making had it.
31. **A row that called while step 11 was started for another row only.** Taken: the word
    of three seeds, with the sentence `seeds_3_and_4_are_called`. A26 (6): so decided.
    This making had it.
32. **Seeds 3 and 4 at the steps of the row.** Protocol 5: "the same tests are applied to
    the five d_i". (a) Seeds 3 and 4 of 4,000 steps are held against three seeds of 2,000.
    (b) A row reads seeds 3 and 4 at the steps it is read at, and no others. Taken: (b);
    (a) is no reading of 4.2. One arm may have runs of both steps in `scores_step_11.json`
    (`R_s3` and `R_s3_4000`), and each row takes its own. A26 (5), (17): (b); the queue is
    mended to make the runs that the row needs. This making had it. `FORMAT.md`, 1.6, says
    so now, and the case `step_11_two_rows_at_different_steps` shows it.
33. **The form of a row that cannot be read at all.** No text speaks of one. (a) A file
    that is missing holds nothing, and the rows have the words that follow, "not decided"
    mostly. (b) Such a row has no word. Taken: (b): a word read from no scores was not
    earned. The row has exactly the keys `word` (`null`) and `not_read_because`, with one
    of three sentences to the letter, the first that applies; an error is printed and not
    written into the row. A26 (12): (b), with this form. Before A26 this making gave no
    word in another form. Taken as the records have it: without `rules/rules.json`, or
    where it names no best rule for a number that the row reads, S1 and S2 cannot be read
    (before, this making gave them "not decided"); a `scores.json` or
    `test_eyes_begun.json` that is no JSON is read as one that does not stand. A26 (18):
    stands. A26 (19 (a)): a best rule that is named and has no score is read the same
    way (B 10). What names a best rule is B 17 and B 22.
34. **The digest of the helper.** Addendum 2, section 4, point 1: both makings may call
    `protocol/power_of_the_rule.py`, which is frozen. (a) A making holds its digest. (b)
    The harness holds it. Taken: (b). A26 (15): the helper is named in
    `harness/reading.sha256`; a making calls it as it stands. This making held no digest.
35. **A helper that cannot be loaded.** Addendum 2, section 4, point 1: each making gives
    "what a 'no' would have caught"; protocol 5 asks it beside every "stays", "within" and
    "not decided". (a) The rows are given without that number, or as rows that cannot be
    read. (b) The making ends with an error and writes no reading. Taken: (b). A26 (19
    (d)): so decided: an exit code that is not 0 and no reading, whatever the records
    hold. The helper is loaded before the records are read. Before this the making asked
    for the helper inside the reading of a row: a row whose differences all count was
    given, and the others had no word with the third sentence of 33, as if the record had
    been at fault. A26 (21 (c)): the helper is loaded before a row is read, also where no
    difference would need a number of it and where no row can be read; this making had
    it. What "cannot be loaded" covers is B 19.

## B. `FORMAT.md` read two ways

These are places of the format, not of the fixed texts. The other making may have read
them otherwise; each is named so that a difference can be found by its name.

1. **`not_decided` of a difference without numbers** (2.2 "every test is false"; 2.3 "none
   of these holds"). Taken: `true`, by 2.3: "not decided" is "anything else". The tests
   that 2.2 calls false are `counts_at_plus_margin`, `counts_at_minus_margin`,
   `stays_at_or_below_bound` and `within_bound_of_0`; the last two stay `null` where
   `bound` is `null`. A26 (16): so decided.
2. **`second` of the two differences `.eye6006`.** Taken: `N`, the arm; the set is in the
   name of the difference.
3. **`second` where no best rule is named.** `null`. Since A26 (12) a row that reads such
   a number is not read at all (A 33), so no row that is given shows it.
4. **The keys of `extra` that are no words, under a word of the guard** (2.5: "The
   comparisons are given all the same"). The three keys that are words hold the guard's
   word (A 27). `pass_earned_in` is `[]`, `shortcut` `null` and
   `depends_on_where_the_threshold_was_set` `false`, because 2.6 ties them to the word.
   The others are read from the differences as 2.6 has them: `fails_in`,
   `nothing_to_learn_in`, `word_of_the_score`, `counts_in`, `within_in`, `z_loss_not_told`,
   `tubes_teach_more`, `passes_on`, `stays_on`, the signs against 2D-P. The other reading
   empties `passes_on` and `tubes_teach_more`. Taken as the records have it (their place
   30). A26 (18): stands. No sentence of a word is carried, so no word is earned.
5. **`word_on_five_seeds` under a word of the guard.** Taken: the guard's word where the
   row has five seeds, `null` where it has none, as for every row (2.5). A26 (14) says
   that the key holds the guard's word and does not speak of a row without five seeds.
   A26 (18), (20 (c)): so decided.
6. **`fails_in` of S1.** Taken: the scores in which R stays and H counts, whatever the
   word (with a pass it is empty by the tests themselves).
7. **A recall beside a difference without seeds.** Taken now: for a rule its one number,
   by the letter of 2.3; for an arm `null`. A26 (16): so decided. Before A26 this making
   gave `null` for a rule too. The tie rule does not choose.
8. **The own-family differences after cut 1.** Taken by the number of the cut (`n` 0), as
   2.4 says, not by what a record holds; a cut arm likewise.
9. **A cut that is written as 3.0** (2.11: "one of the whole numbers 0 to 6"). (a) It is
   the whole number 3. (b) It is no number that the harness writes. Taken: (b): no row is
   read. No word is earned by it. A truth value is no cut either. A26 (19 (c)): so
   decided: the cut is a whole number written as one.
10. **A best rule that is named, whose scores `scores.json` does not hold** (1.3; 2.2;
    2.11). (a) The row cannot be read. (b) By 2.2 an absent number gives the d_i `null`
    and no test of that difference holds; S1 and S2 are then "not decided". Taken now:
    (a). A26 (19 (a)): a "not decided" of S1 says that S1 has not failed, and no score
    bears that out. For every number that a row reads (S1 the four, S2 `L.all` and
    `U.all`) the scores of the rules must hold the entry `{best}_{number}` and, in it,
    `{number}` as a number; else the row has no word, with the third sentence of A 33.
    What stands beside the number in the entry (the rows "wide" and "capillary", the
    recalls) does not decide this: where it is missing it is `null` (2.3). It comes after
    the scores and the cut and before the guard (B 18). Before this the making had (b),
    by the letter of 2.11 as it then stood. What is "no number" is B 21. A26 (21 (a)):
    the point is read row by row: a row that does not read the number is read as ever
    (in the case `best_rule_without_a_number` S1 cannot be read and S2 is read). This
    making had it.
11. **What a "no" would have caught, where a difference on five seeds has three d_i** (2.3:
    "has three or five d_i"; 2.2: "three ... on three seeds, or five on five seeds").
    Taken: `null` wherever no test can be made. It can arise only where a run of seeds 0
    to 2 is missing beside seeds 3 and 4. A26 (19 (b)): so decided, and no test is made
    on such a difference.
12. **Which seeds a sentence about a difference reads** (`rows_disagree_in_sign`,
    `S3.X_less_Z_counts...`, `S4.tubes_teach_more`). Taken: the seeds of `word` (2.7:
    "`extra` and `sentences` belong to the seeds of `word`").
13. **2D-P not trained out at 2,000 steps and without runs of 4,000 steps in the scores.**
    Taken: the differences against it have no seeds (2.2: a run that is missing); its runs
    of 2,000 steps are not read in their place. The sentence `2D-P_is_not_trained_out` is
    then said (it has no word at 4,000 steps). A26 (20 (a)): so decided: a 2D-P that is
    known not to be trained out is the weaker opponent.
14. **`extra` of S4-K where the row is called and trained.** Taken: of five seeds, with
    `wiring` and `depth` the two words that `word` joins (2.6, 2.7).
15. **`S2x.X_was_cut` and `S3.X_less_Z_counts...` under a word of the guard.** Not carried
    (2.9, last paragraph: only the names marked "always", the one on 2D-P and the last
    six).
16. **Where the error of a row is printed.** To the standard error stream, with its
    trace. The harness keeps both streams of a making in its log.
17. **What names a best rule** (1.3; 2.11). Protocol 4.4: "The best rule for each number
    is the one with the highest score on eye 6006"; addendum 1, A.13: "Beside the rules
    stands a floor that reads no volume: the prior by sample." A `rules/rules.json` that
    is no JSON, or that names something that is no text, or the empty text, names no
    best rule: the rows that read that number cannot be read (A 33). A26 (21 (b)): so
    decided for the empty text, also where an entry stands under the key that it makes
    (`_L.all`); the cases `best_rule_is_an_empty_text` and
    `best_rule_is_an_empty_text_with_an_entry` show it. A word that is no rule's, with an
    entry in the scores under the key that the word makes (in a record as it is written
    that is `prior`, with `prior_L.all` and `prior_U.all`): (a) the entry decides, and S1
    and S2 are read against it; (b) what is no rule is no best rule, and the rows that
    read that number cannot be read. Taken now: (b), the harder: by (a) a pass of S1 and
    of S2 is earned against a floor that reads no volume. The case
    `best_rule_is_the_prior` shows it. Before this the making had (a): it took every
    text that is not empty for a name. It is place 42 of the records. A26 (22 (a)),
    (23): (b): "Any other word under best_rule names no best rule, the prior among
    them", "also where scores.json holds an entry under its key". Which words are a
    rule's is B 22.
18. **A row that cannot be read and stands under the guard as well** (no best rule and an
    arm without its twin; 2.5 and 2.11). (a) It has the guard's word. (b) It cannot be read
    and has the two keys of 2.11. Taken: (b): a row that cannot be read at all is not read
    for the guard either. Neither is a hoped-for word. A26 (20 (b)): (b).
19. **What "cannot be loaded" covers** (2.1; A26 (19 (d)); A 35). Taken: the file of the
    helper is not there or cannot be read; it is no Python; it ends in an error, or ends
    the process, while it is loaded; it holds no function `caught_nine_in_ten`: no such
    name, a name that cannot be called, or a name that can be called and is no def of
    that name in the helper's file (B 23). In each the making prints the error, ends with
    exit code 1 and writes nothing. A file that stands at `--out` already is left as it
    is. The other reading takes only a file that is not there. Under it a helper without
    its function would be
    found inside the reading of a row, and the rows would have no word with the third
    sentence of A 33, as if the record were at fault. It is place 43 of the records,
    which take this reading as the harder one: no word of a row comes from a reading that
    was made without the helper. A26 (22 (c)), (23): so decided: a helper that loads
    without its function, or that ends the process while it is loaded, is a helper that
    cannot be loaded. This making had it, but for a name that can be called and is no
    function (B 23). A26 (24 (b)): the function is a def of the helper's file, and
    anything else under the name is a helper that cannot be loaded (B 23). A file that
    ends the process at once, so that no making can stop it, is B 24.
20. **An error of the helper in a call, after it was loaded** (2.1; 2.11: "or the reading
    of the row ends in an error"). (a) It is an error of the row: that row has no word,
    with the third sentence, and the others are given. (b) It is an error of the helper,
    as one of loading it: no reading. Taken: (a), by the letter of 2.11; 2.1 and A26 (19
    (d)) speak of loading alone. Neither gives the row a word, so the tie rule does not
    choose. With the frozen helper it can arise only where the machine fails (no memory).
    A26 (22 (c)): (a): the row that asked for it cannot be read, with the fixed sentence
    and the error printed, and the making reads the other rows. A26 (23): the report says
    that the record is then as it is written, though the sentence speaks of its form.
    This making had it.
21. **A score of a best rule that is "no number"** (2.2; 2.11; B 10). Taken: what 2.2
    calls no number: `NaN`, an infinite number, and whatever is not written as a number
    (`null`, a truth value, a text, a list). The row that reads it cannot be read. The
    same holds for every score of a run: a d_i from it is `null`. A26 (22 (b)): so
    decided: no number is also an infinite value, a value that is not a number, a truth
    value, a text, and an entry that is no object. This making had it.
22. **Which words are a rule's** (B 17). A26 (22 (a)): "THE NAME OF A BEST RULE is the
    word 'rule' and digits, as the harness names its rules (rules.py: rule1 to rule7).
    Any other word under best_rule names no best rule". `FORMAT.md`, 1.3: "A best rule is
    one of the rules: its word is `rule` and the digits of the rule's number". Protocol
    4.4 is headed "Seven rules without learning" and numbers them 1 to 7. Two places.
    First, which numbers. (a) By the form: every word made of `rule` and the digits of a
    number is a name. Which rules there are is not held by a making: `rule10` with an
    entry `rule10_L.all` of its own is read, and without its entry the rows that read it
    cannot be read (B 10). (b) By the rules that there are: the names are `rule1` to
    `rule7` and no other. (b) is the harder one: by (a) a row can be read against an
    entry that is none of the seven rules of the protocol. Until the fourth comparison
    this making had (a), by the letter of A26 (22 (a)), which gives the name by its
    form, and named (b) for the coordinator. No record as it is written parts the two:
    the search runs the seven rules and chooses among them (C 4).
    Second, which digits. (a) Any digits: `rule07` is a name. (b) The digits of a number
    as a record writes them: no leading zero, no sign, no blank, and no digit of another
    script. This making had (b), the harder, by "as the harness names its rules":
    `rule07`, `rule00`, `rule+7`, `rule 7`, `Rule7`, `rule7` with a blank or a line end,
    and a seven of another script name no rule.
    The two are places 45 and 44 of the records. A26 (24 (a)) decides both, (b) and (b):
    "THE NAME OF A BEST RULE IS ONE OF SEVEN WORDS: rule1, rule2, rule3, rule4, rule5,
    rule6, rule7 ..., spelled exactly so. Nothing else under best_rule names a best rule:
    not rule07, rule0, rule8 or rule10, not the prior, not a word with anything before or
    after it. The rows that read that number then cannot be read. This takes the place
    of the form 'the word rule and digits' of point 22 (a)". The making now holds the
    seven words and asks whether the text under `best_rule` is one of them, letter for
    letter; it holds no form of a name any more. So `rule0`, `rule8` and `rule10` name no
    best rule, also where the scores hold an entry under the key that the word makes:
    the rows that read that number have no word, with the third sentence of A 33. Tests
    of this making hold it for every number from 0 to 199 but the seven, for a zero
    before the number, and for each of the seven words with something before or after
    it. The cases `best_rule_with_a_leading_zero` and `best_rule_with_a_line_end` of the
    records show two of these; no case holds `rule0`, `rule8` or `rule10`.
23. **What a function of the helper's file is** (2.1; B 19). A26 (22 (c)): "A helper
    that loads without its function"; A26 (23): "a helper whose function is no
    function"; protocol 5: "`protocol/power_of_the_rule.py`, function
    `caught_nine_in_ten(spread, margin, n)`". The name `caught_nine_in_ten` of the file
    can be called and is no function: an object with a call, a class, a built-in
    function, a function with some of its arguments set. (a) Whatever can be called
    under that name is the helper. (b) Only a function is; anything else is a helper
    that cannot be loaded: exit code 1 and no reading. (b) is the harder: by (a) rows are
    given their words by a reading that was made with something else than the function
    of the frozen file. Before the fourth comparison the making had (a): it asked only
    whether the name can be called. It is place 46 of the records. Under the harness it
    cannot arise: the helper is held by its digest before a making is run (A26 (15)).
    No made-up record shows it; tests of this making run the command beside another
    file in the helper's place.
    A26 (24 (b)) decides (b), and says which function: "what stands under the name
    caught_nine_in_ten in protocol/power_of_the_rule.py is taken only if it is a
    function of Python defined in that file (a def); a class, an object that can be
    called, a built-in or anything else under the name is a helper that cannot be
    loaded: an error and no reading". The making takes what a `def caught_nine_in_ten`
    in the helper's file makes, and nothing else: what stands under the name is a
    function of Python, its code was read from the helper's file, and the def that made
    it has that name. The frozen helper is such a def. Each of these is held by a test,
    in memory and as the command (exit code 1, no file): an object with a call, a class,
    a built-in, a function with some arguments set, a method of an object, a function
    behind `functools.lru_cache`, and the five states below.
    Three places of point 24 (b) can be read two ways; in each the harder reading is
    taken, by which fewer things are the helper. None can arise under the harness.
    First, "(a def)" and a function that `lambda` makes. (a) "A def" says in a word
    what a function of Python is, and `lambda` makes one too. (b) Only what a `def`
    makes. Taken: (b). The list of the fourth comparison, written before point 24, has
    (a) ("A function that `lambda` makes is a function"), and the making read with one
    until now.
    Second, a def of another name that the file puts under the name
    (`caught_nine_in_ten = caught`), also where the function was given the name
    afterwards (its `__name__` set, or `functools.wraps`). (a) It is a def of the file,
    and it stands under the name. (b) The function `caught_nine_in_ten` of protocol 5
    is the def of that name. Taken: (b); the making asks the name that the def gave to
    its code.
    Third, "defined in that file" and a def whose text the file holds as a text and
    makes with `exec`. (a) The text stands in the file. (b) The file has no such def.
    Taken: (b); the making asks whether the code was read from the helper's file.
    Decided by the letter, with no second reading: a def of that name that the file
    took from another file (`from ... import`, or loaded from its path) is not defined
    in that file and is not taken; a def of that name inside another def of the file,
    which the file calls and puts under the name, is a def of that file and is taken.
    A def that Python loads from a `__pycache__` beside the helper's file is the def of
    that file, also where the cache was written while the folder stood at another place:
    the code that is loaded carries the place it is loaded from. A test holds it. No
    such folder stands beside the frozen helper.
    A function that gives no number in a call (`async def` among them) is B 20.
24. **A helper that ends the process and cannot be stopped from it** (A26 (19 (d)): "an
    exit code that is not 0"; A26 (22 (c)): "fails in a call"). Two states. First, the
    file ends the process at once while it is loaded (`os._exit`). No making can stop
    that: this making ends with the exit code that the file gave and writes no reading.
    With the exit code 0 that is no error by the letter of A26 (19 (d)); only a making
    that first loaded the helper in a process of its own could tell it, and this making
    does not. Second, the function ends the process in a call (`sys.exit`). (a) To end
    the process is to fail in a call: the row that asked cannot be read, and the other
    rows are given (B 20). (b) The making ends as the function ends it, with its exit
    code and without a reading. Taken: (b): by (a) the other rows are given their words
    by a reading whose helper ended the process. It is place 47 of the records. Where
    no reading is written the tie rule does not choose between one exit code and
    another. Under the harness neither state can arise (A26 (15)), and
    `print_scores.run_making` takes no reading from a making that wrote no file,
    whatever its exit code.
    A26 (24 (c)): so decided, as this making had it: "A HELPER THAT ENDS THE PROCESS,
    while it is loaded or in a call, ends the making with the exit code that the helper
    gave, 0 among them, and without a reading. No making can do otherwise ... 'An exit
    code that is not 0' of point 19 (d) does not hold in that one state; the report
    says so." A test of this making holds three states, each with the exit codes 0 and
    3: the file ends the process at once while it is loaded; the function ends it at
    once in a call (`os._exit`); the function asks for the end in a call (`sys.exit`).
    One place of point 24 (c) can be read two ways: a file that asks for the end while
    it is loaded (`sys.exit` at the top of the file), which a making can stop. (a) By
    the letter of point 24 (c) it ends the process while it is loaded: the making ends
    with the exit code that the file gave, 0 among them. (b) Point 24 (c) speaks of
    what no making can do otherwise; here a making can, and A26 (22 (c)) and (23) hold:
    it is a helper that cannot be loaded, "an error and no reading". Taken: (b), as
    before: the making stops it and ends with its own exit code 1, also where the file
    asked for 0 or for 3. By (a) a making would end without an error and without a
    reading. No reading is written by either. The comparison of round 4 found both
    makings alike here (exit code 1). A test holds it. Under the harness it cannot
    arise.

## C. `FORMAT.md`, A26 and the code of the harness

Nothing of `FORMAT.md` was found wrong against the code that writes the records
(`freeze.gathered`, `evaluate.run_test`, `rules.run_test`, `run_queue.trained_out_words`,
`run_queue.run_job`, the file `test_eyes_begun.json`, `scores.score_volume`).

1. **Step 11 and a row that is read at 2,000 steps.** `run_queue.steps_of_the_three_seeds`
   gives 4,000 steps for every arm that was trained again, for whichever reading. A row
   that is read at 2,000 steps and calls seeds would find no run of R with 2,000 steps.
   A26 (5): the format stands, and step 11 is mended in a copy so that an arm is trained at
   the steps of the row that called it. This making reads no run of other steps into a row
   (A 32).
2. **`FORMAT.md`, 1.6, and A26 (17).** They differed while 1.6 said that a run of step 11
   has `_4000` "where the arm's three seeds were scored at 4,000 steps". They do not
   differ any more: 1.6 now says that a run of step 11 has the steps of the row that
   called it, and that one arm may have runs of both. The records hold the case
   `step_11_two_rows_at_different_steps` (R with runs of step 11 at both steps: S1 finds
   its five seeds at 4,000 steps, S4 at 2,000), and a test of this making plants the same
   in memory.
3. **The time of the helper.** One call of `caught_nine_in_ten` took 111 s for a spread of
   0.44 with five seeds and under a second for a spread below 0.05. It is called once for
   each distinct (spread, margin, n).
4. **The rules that a record can name.** The code that writes the records has seven
   rules (`rules.RULES`, the numbers 1 to 7). The search writes each as `rule` and its
   number, `rules.best_rule` chooses among those keys, and the job of the queue runs the
   search with all seven. A rule with another number ends in an error there
   (`rules.variants`). So a best rule as it is written is one of `rule1` to `rule7`, and
   the prior by sample stands under `prior_L.all` and `prior_U.all` and is never chosen.
   A26 (24 (a)) lists the seven words, and this making holds them: it asks whether the
   name is one of them (B 22).
5. **Where `FORMAT.md` as it stood at 19:09 UTC and point 24 of A26 differ.** The format
   was last changed before point 24 was written; A26 holds, and this making follows it.
   Three places. 1.3 gives the name of a best rule by its form ("its word is `rule` and
   the digits of the rule's number ... without a zero before it"): by point 24 (a) the
   name is one of seven words, so `rule0`, `rule8` and `rule10` name no best rule. 2.1
   says "A name that can be called and is no function (an object with a call, a class,
   a built-in) is no function of that name": by point 24 (b) only a def of the helper's
   file is taken, so a function that the file took from another file is no helper
   either (B 23). 2.1 says "A making that cannot load the helper ends with an error (an
   exit code that is not 0)": by point 24 (c) a helper that ends the process ends the
   making with the exit code that the helper gave, 0 among them (B 24).
