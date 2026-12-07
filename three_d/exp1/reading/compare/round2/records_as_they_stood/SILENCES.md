# Where the texts are silent or can be read two ways

Found while the format of the reading was written (`FORMAT.md`). For each place: where it
stands, the two readings, the one taken. The tie rule is that of addendum 2 (its head): the
harder reading, by which a pass of S1, S2, S3, S4, S4-K or S5 and the words "shortcut" and
"anatomy" are harder to earn; where two readings give "fail" and "not decided", the word is
"not decided" and both are given. Where the tie rule does not choose, this file says so.

Amendment A26 of the coordinator (`three_d/exp1/COORDINATOR.md`, 13:55 and 14:20 UTC,
5 December 2026) decided every place, before the reading was fixed and before any test eye
was read. What it decided stands at the end of each place, after "A26"; where the reading
taken changed, the place says what it was before. Places 21 to 33 were listed after two
readers had held the format against the texts and the two makings had been compared for the
first time. Where a word of this file and A26 differ, A26 holds.

1. **Which scorer a reading reads** (protocol, section 6; harness README, section 9). The
   harness's scorer (`scores.json`), or the second scorer's file. Taken: `scores.json`, which
   the README names; the freeze has held the two to 1e-6. A word can depend on it only where a
   number lies within the 1e-6 of the two scorers of an edge. Neither file is the harder as a
   rule. The harder reading, a test that holds by both scorers' numbers, is not built: the
   makings read `scores.json` alone. A26 (7): stands as taken; such a test is in no text. The
   report names every comparison that lies at an edge: one of these is at most 0.00001: a d_i
   and 0; a d_i and +b or -b; the mean and +m or -m; the mean (or, for the test at -m, minus
   the mean) less twice the standard deviation; b less (the mean plus twice the standard
   deviation), and b less (the size of the mean plus twice the standard deviation). Where a
   word of a row rests on one, the report gives beside it the word that the other side of the
   edge would give.
2. **The arithmetic at an edge** (section 5: "above m", "at or below b"). (a) Binary floating
   point as the numbers are computed: 0.63 - 0.61 is then a hair above 0.02, and a mean "exactly
   at its margin" depends on the order of the sums. (b) Exact arithmetic on the decimal numbers
   that the record holds. Taken: (b). The tie rule does not choose; (a) is no reading of the
   sentence, because its answer changes with the order of a sum. (c) Exact arithmetic on the
   binary value of each float (`Fraction(x)`). Not taken: the record prints decimals, and the
   planted numbers are decimals. At an exact tie the three can differ; none is the harder as a
   rule. A26 (6): stands as taken; (c) is listed and not taken.
3. **A score that is no number in one seed** (addendum 2, 1.5, speaks of volumes, not of
   runs). (a) The seed is left out and the tests read the others. (b) No test on that
   comparison holds. Not a silence: the tests of section 5 take three (or five) runs of an
   arm (protocol, 12.7), so (b) is the text and (a) is no reading. The comparison shows the
   `null`. A26 (4) and (6): the same sentence decides a comparison with two or four d_i: no
   test on it holds (FORMAT 2.2).
4. **"Every d_i lies between -b and +b"** (section 5, "within"). With the ends, or without.
   Taken: without. Fail against not decided: `two_readings`, place `within_ends`. A26 (1): the
   place stays a tie; a row that is "fail" by it calls no seeds (21). A26 (10): for S2x, which
   has no word, the other reading is not built into the makings and `two_readings` stays `[]`:
   the sentence "drawing the physics at random bought nothing" is said by the reading taken,
   and the report says, from the d_i, mean and standard deviation that the makings give for R
   less X, whether the other reading of "within" would say it.
5. **"The size of the mean plus twice the standard deviation"** (section 5, "within").
   |mean| + 2 sd, or |mean + 2 sd|. Taken: |mean| + 2 sd. Place `within_size`. A26 (1): the
   place stays a tie; a row that is "fail" by it, or by it and `within_ends` together, calls
   no seeds (21). A26 (10): for S2x as in 4.
6. **What a "no" would have caught** (section 5). (a) Not a silence: the sentence names the
   test "counts". The margin handed to
   `caught_nine_in_ten` is that of the row's test "counts" (0.05 or 0.02; 0 for the rate e), or
   the bound b of "stays" and "within". Taken: the margin of "counts", which is the test the
   sentence names. (b) Beside which outcomes: the text has "every stays, every within and every
   not decided". Given: beside every comparison that does not count at +m, which holds all
   three. The tie rule does not choose; no word depends on it. A26 (6): stands. A26 (4): the
   number is given only where the comparison has three or five d_i.
7. **"If the rows disagree in sign"** (section 5). Of what: taken as the means of the d_i of
   the rows; a mean of exactly 0 disagrees with nothing. No word depends on it. A26: stands;
   the sentence stays carried under a word of the guard.
8. **2D-P where it is not trained out** (addendum 1, A.10: 2D-P stands beside). (a) 2,000
   steps on both sides, always. (b) R as the row reads it; 2D-P at 4,000 steps where it was not
   trained out at 2,000 (the queue then trains it again). Taken: (b). No word depends on it;
   the sentence on the sign against 2D-P does. A26 (9): (b), on seeds 0, 1, 2 only, and R's
   own-family differences against 2D-P likewise. Before A26 the reading taken was (a): always
   2,000 steps.
9. **The fail of S2 where H is no ceiling** (section 5, row S2). The cell "fail" has "either
   counts at +0.05"; the cell "not decided" has such a score "not read". (a) H less R counts in
   a score without a ceiling: fail. (b) That score is not read and cannot fail the row. Taken:
   (b), by the second sentence of the tie rule. Place `S2_fail_without_ceiling`. A26 (1): the
   place stays a tie. A26 (3): a score that is not read calls no seeds (11 (f)).
10. **The fail of S5 in K2** (addendum 1, A.10: "on every one of the four the difference
    stays"). K2 in its first form, or in both forms. Taken: both forms. Place
    `S5_fail_K2_first_form`. A26 (1): the place stays a tie; a row that is "fail" by it calls
    no seeds (21).
11. **When seeds 3 and 4 are called** (addendum 1, A.15, point 3). (a) Which differences are
    "a score that its row names": every test of the row (the ceiling of S1 and S2, the rate e),
    or the row's own differences. Taken: the row's own differences (addendum 2, section 4,
    settles the rate e the same way). (b) "Half the margin": of the test "counts", or of the
    bound b. Taken: of "counts" (the larger wherever they differ). (c) "The test is not
    decided" for one difference: it neither counts, with either sign, nor stays or is within.
    The format gives X less Z (S3) and R less the best rule in the capillary rows (S1) the test
    "stays at or below +0.02", though their rows name only "counts" for them. The other
    reading: such a difference is decided only when it counts. Taken: it is decided when it
    counts, with either sign, or stays. Harder: fewer second tries.
    (d) S4-K: a half that is not decided calls, for all three arms of the row. (e) No seeds
    where an arm of the row was cut or lacks three seeds (the queue refuses them too), nor for
    a word of the guard "trained out". (a), (b), (c) and (e) give fewer second tries: harder.
    (d) gives more second tries than a call by the whole row would; see 22.
    (f) A score of S2 in which H is no ceiling: its difference H less R calls (its test is not
    decided), or it does not (the score is not read). Taken: it does not call. Harder: fewer
    second tries at a pass of S2. A26 (3): (f) as taken here; before A26 such a difference
    called. A26 (6): (c) stands. A26 (13): (e) holds for a cut of seeds 1 and 2 whatever runs
    stand, also where the arm was trained again on three seeds (28).
12. **A cut arm and the guard "trained out"** (section 6: "a reading whose arm has no twin
    ... is given no word"; addendum 1, A.9: "a fail stands without X"). Taken: an arm that a
    cut took whole is no arm of the row for the guard. Else S3 could not keep its fail. For S3
    this is addendum 1, A.9. For S2x no later text speaks: where X has no twin, section 6
    alone gives "trained out: not checked". Taken: `no pass and no fail` with the sentence
    `S2x.X_was_cut`; no pass and no fail hangs on it. A26 (6): stands as taken.
13. **Where "the held family leaves nothing to learn" is said** (row S1, cell "not decided").
    Only where S1 is not decided, or wherever the row "all" of a score stays and H does not
    count there. Taken: wherever it holds. No word depends on it. A26: stands.
14. **"N counts above R"** (row S4). At which margin: taken as S4's own, R less N counts at
    -0.02, in L or in U, and said wherever it holds, beside a pass too. A26 (8): so decided: a
    pass of S4 that is earned in one score while the tubes win in the other does not stand
    without that sentence. Before A26 it was said only where S4 is not decided.
15. **"Holds with the first thresholds and not with the second"** (4.2, arm N). Taken: the
    word with N's own thresholds is pass or fail, and the word with those of eye 6006 is
    another. A26: stands.
16. **The halves of S4-K and the guards.** The guard "trained out" and the steps hold for the
    row (the queue trains all three arms again). A cut of N's seeds leaves the wiring half
    "not decided" (one d_i has no standard deviation) and the depth half as it reads. A26
    (13): the wiring half is "not decided" after that cut whatever runs stand (28). A26 (14):
    under the guard both halves hold the guard's word (29). A26 (2): the halves on five seeds
    are 22.
17. **Seeds 1 and 2 of Z cut, and X cut** (section 6; A.9). With one seed of Z, R less Z cannot
    count: the word is "not decided", not "not decided: X was cut". Not a silence: arithmetic,
    and section 6. A26 (13): the word is "not decided" also where Z was trained again and
    three seeds of it stand (28).
18. **Five-seed numbers "printed beside"** (A.15, point 3). For one arm, or for a row. Given:
    for a row all of whose arms have seeds 3 and 4. A five-seed number of one arm alone is
    left to the report. A26: stands; a row has five seeds only at the steps it is read at (23).
19. **The sign against 2D-P** (A.10). Taken: the sign of the mean of the d_i; said where both
    means are numbers and one is above 0, the other below. Which difference against 2D-P: that
    on the twelve main scans. The difference of R in its own family is given (in the row S5)
    and its sign is not read. A26 (6): stands as taken. A26 (9): which runs the difference
    reads is 8.
20. **The rate e where the pass was earned in L and in U** (addendum 2, 6.3: "on the L marks
    in every case, and on the U marks as well where the pass was earned in U"). Not silent: U
    is needed whenever U is among the scores of the pass. Written here because addendum 1 had
    "where L and U both pass, it has to hold in both", which 6.3 replaces with the same rule.
    A26 (6): no silence; the text decides.
21. **A row that is "not decided" by the reading taken and "fail" by the other reading of a
    place of FORMAT 2.8** (addendum 1, A.15, point 3). (a) It came out "not decided" and calls
    seeds 3 and 4 like any other. (b) By the other reading it was decided on three seeds and
    stands: no call. Under (a) a pass can be earned on five seeds where (b) has a fail that
    stands. Taken: (b), the harder one. `within_ends` and `within_size` read the other way
    together count as such a reading. A26 (1): (b); the four places of 2.8 stay ties. Before
    A26 the format had (a), unlisted.
22. **A half of S4-K on five seeds** (addendum 2, section 4, point 4, names S4-K as one
    reading with three arms; addendum 1, A.10, gives the depth half a pass, a fail and an
    "else not decided" of its own). (a) The row is one reading: where a half calls, both
    halves are read again on five seeds. (b) A half is a reading: only the half that called is
    read again. Under (a) a half that did not call can earn a pass on five seeds; under (b) a
    pass of three seeds stands that five seeds do not bear out. Taken: the harder word, half
    by half: a half that did not call keeps a pass or a fail only where three seeds and five
    seeds give the same word; else it is "not decided", and both words are given. A26 (2): so
    decided. Before A26 the format had (a), unlisted.
23. **Seeds 3 and 4 for a row at 2,000 steps whose arm was trained again** (section 5: "the
    same tests are applied to the five d_i"; harness/DEPARTURES.md, point 66). (a) Seeds 3 and
    4 of 4,000 steps are held against three seeds of 2,000: no reading of 4.2. (b) The row is
    not read on five seeds and stays "not decided". Taken: (b): steps are never mixed; the
    queue is mended to make the runs that the row needs. A26 (5): the format stood and stands;
    the report says for every row that called whether its seeds were trained at its steps.
24. **Whose twin of 8,000 steps** (4.2). (a) The twin of the arm that was not trained out at
    2,000 steps. (b) The twin of every arm of the row that was trained again. Taken: (b), the
    harder one: no word from an arm that is not trained out (section 5, guard 1). A26 (6): so
    decided; the format had (b).
25. **Which of the two guard words comes first** where one arm of a row is "not checked" and
    another "not trained out" at the steps the row is read at. Taken: "trained out: not
    checked". Neither is a hoped-for word. A26 (6): so decided; the format had it.
26. **A row that called while step 11 was started for another row only.** Taken: the word of
    three seeds, with the sentence that seeds 3 and 4 are called. A26 (6): so decided; the
    format had it.
27. **A record that the harness does not write** (no text speaks of one). (a) A missing file
    holds nothing, and the rows have the words that follow: "not decided" mostly. (b) A row
    that cannot be read has no word. Taken: (b), the harder one: a "not decided" of S1 says
    that S1 has not failed, and a word read from no scores was not earned. A26 (12): (b), with
    the form of FORMAT 2.11 and its three sentences; a file that is missing where a rule of
    the format says what follows, follows that rule (no `trained_out.json`: "trained out: not
    checked"). Listed by the keeper of the records and not decided by A26: without
    `rules/rules.json`. (a) The differences from a rule have no d_i, and S1 and S2 are "not
    decided". (b) No rule of the format says what follows: S1 and S2 cannot be read. Taken:
    (b), for the same reason; the other rows are given. Also not decided by A26: a
    `scores.json` or `test_eyes_begun.json` that is no JSON is read as one that holds no runs,
    or no cut.
28. **After a cut of seeds 1 and 2 of an arm** (section 6: "seeds 1 and 2 of Z (S3 is then
    'not decided'); seeds 1 and 2 of N (S4 likewise)"). Where the arm was not trained out, the
    queue trains three seeds of it with 4,000 steps. (a) The row is read from those three
    seeds. (b) Section 6 is a rule: the row is "not decided" whatever runs stand. Taken: (b),
    the harder one. A26 (13): (b): from cut 5 that is S3, from cut 6 also S4 and the wiring
    half of S4-K; the runs are given beside and earn no pass and no fail; such a row calls no
    seeds. Before A26 both makings read (a). Listed by the keeper and not decided by A26: the
    word with the thresholds of eye 6006 is "not decided" too (it is the word of S4 by other
    thresholds); and where a guard of FORMAT 2.5 holds as well, the guard's word stays (by 29
    no key under the guard holds a word of the reading; neither word is a hoped-for one).
29. **A word of the reading under the guard "trained out"** (section 5, guard 1; section 6: "is
    given no word"). (a) Only `word` holds the guard's word; the words of the halves and with
    the other thresholds are those of the differences. (b) No key of the row holds a word of
    the reading. Taken: (b), the harder one: a row that is given no word shows no "pass"
    anywhere. A26 (14): (b): `word`, `word_on_three_seeds`, `word_on_five_seeds` and, in
    `extra`, `wiring`, `depth` and `word_with_thresholds_from_eye_6006` hold the guard's word.
    Listed by the keeper and not decided by A26: where the row has no five seeds,
    `word_on_five_seeds` stays `null`, as for every row.
30. **Keys beside the word, under the guard, that are no words** (not decided by A26; listed
    by the keeper). `passes_on` of S5 and `tubes_teach_more` of S4 are read from the
    differences. (a) They are given under the guard as FORMAT 2.6 has them. (b) Under the
    guard `passes_on` is `[]` and `tubes_teach_more` is `false`. Taken: (a): A26 (14) names the
    keys that hold the guard's word, and these are not among them; the sentences that hang on
    them are not carried under the guard (FORMAT 2.9). The tie rule does not choose: no word
    is earned by them. No answer by construction sets `passes_on` under the guard.
31. **The digest of the helper** (addendum 2, section 4, point 1: both makings may call
    `protocol/power_of_the_rule.py`, which is frozen). (a) A making holds the digest and gives
    no number where the file is another. (b) The harness holds it. Taken: (b). A26 (15): the
    helper is named in `harness/reading.sha256` with its SHA-256; a making calls it as it
    stands and holds no digest of its own. The tie rule does not choose.
32. **The recall of a rule beside a difference that has no seeds** (FORMAT 2.3). The rule's
    one number, or `null`. Taken: the rule's one number, by the letter of 2.3. A26 (16): so
    decided; and `not_decided` of a difference on which no test can be made is true, its
    "stays" and "within" `null` where it has no bound and `false` where it has one. The tie
    rule does not choose.
33. **The sentence that 2D-P is not trained out** (4.2: "This is asked of R, H, N, Z, X, 2D-V
    and 2D-P"). A26 (9): S4-K and S5 carry the entry of 2D-P in `trained_out` and the sentence
    `2D-P_is_not_trained_out` where the word of 2D-P at the steps its runs are read at is
    another than "trained out". Listed by the keeper and not decided by A26: (a) the sentence
    is said only where `trained_out.json` has a word for 2D-P; (b) also where it has none.
    Taken: (b): what is not known to be trained out is not passed over in silence. And the
    sentence is carried under a word of the guard too: A26 puts no word of the row into its
    condition. The tie rule does not choose.
