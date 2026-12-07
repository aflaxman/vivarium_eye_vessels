# Where the texts are silent or can be read two ways

Found while the format of the reading was written (`FORMAT.md`). For each place: where it
stands, the two readings, the one taken. The tie rule is that of addendum 2 (its head): the
harder reading, by which a pass of S1, S2, S3, S4, S4-K or S5 and the words "shortcut" and
"anatomy" are harder to earn; where two readings give "fail" and "not decided", the word is
"not decided" and both are given. Where the tie rule does not choose, this file says so.

1. **Which scorer a reading reads** (protocol, section 6; harness README, section 9). The
   harness's scorer (`scores.json`), or the second scorer's file. Taken: `scores.json`, which
   the README names; the freeze has held the two to 1e-6. The tie rule does not choose.
2. **The arithmetic at an edge** (section 5: "above m", "at or below b"). (a) Binary floating
   point as the numbers are computed: 0.63 - 0.61 is then a hair above 0.02, and a mean "exactly
   at its margin" depends on the order of the sums. (b) Exact arithmetic on the decimal numbers
   that the record holds. Taken: (b). The tie rule does not choose; (a) is no reading of the
   sentence, because its answer changes with the order of a sum.
3. **A score that is no number in one seed** (addendum 2, 1.5, speaks of volumes, not of
   runs). (a) The seed is left out and the tests read the others. (b) No test on that
   comparison holds. Taken: (b), the harder one: no pass, and "not decided" before "fail". The
   word by (a) is not computed by the makings; the comparison shows the `null`.
4. **"Every d_i lies between -b and +b"** (section 5, "within"). With the ends, or without.
   Taken: without. Fail against not decided: `two_readings`, place `within_ends`.
5. **"The size of the mean plus twice the standard deviation"** (section 5, "within").
   |mean| + 2 sd, or |mean + 2 sd|. Taken: |mean| + 2 sd. Place `within_size`.
6. **What a "no" would have caught** (section 5). (a) The margin handed to
   `caught_nine_in_ten` is that of the row's test "counts" (0.05 or 0.02; 0 for the rate e), or
   the bound b of "stays" and "within". Taken: the margin of "counts", which is the test the
   sentence names. (b) Beside which outcomes: the text has "every stays, every within and every
   not decided". Given: beside every comparison that does not count at +m, which holds all
   three. The tie rule does not choose; no word depends on it.
7. **"If the rows disagree in sign"** (section 5). Of what: taken as the means of the d_i of
   the rows; a mean of exactly 0 disagrees with nothing. No word depends on it.
8. **2D-P where it is not trained out** (addendum 1, A.10: 2D-P stands beside). Its runs of
   2,000 or of 4,000 steps beside a row. Taken: always 2,000 steps. No word depends on it.
9. **The fail of S2 where H is no ceiling** (section 5, row S2). The cell "fail" has "either
   counts at +0.05"; the cell "not decided" has such a score "not read". (a) H less R counts in
   a score without a ceiling: fail. (b) That score is not read and cannot fail the row. Taken:
   (b), by the second sentence of the tie rule. Place `S2_fail_without_ceiling`.
10. **The fail of S5 in K2** (addendum 1, A.10: "on every one of the four the difference
    stays"). K2 in its first form, or in both forms. Taken: both forms. Place
    `S5_fail_K2_first_form`.
11. **When seeds 3 and 4 are called** (addendum 1, A.15, point 3). (a) Which differences are
    "a score that its row names": every test of the row (the ceiling of S1 and S2, the rate e),
    or the row's own differences. Taken: the row's own differences (addendum 2, section 4,
    settles the rate e the same way). (b) "Half the margin": of the test "counts", or of the
    bound b. Taken: of "counts" (the larger wherever they differ). (c) "The test is not
    decided" for one difference: it neither counts, with either sign, nor stays or is within.
    (d) S4-K: a half that is not decided calls, for all three arms of the row. (e) No seeds
    where an arm of the row was cut or lacks three seeds (the queue refuses them too), nor for
    a word of the guard "trained out". Every choice gives fewer second tries: harder.
12. **A cut arm and the guard "trained out"** (section 6: "a reading whose arm has no twin
    ... is given no word"; addendum 1, A.9: "a fail stands without X"). Taken: an arm that a
    cut took whole is no arm of the row for the guard. Else S3 could not keep its fail.
13. **Where "the held family leaves nothing to learn" is said** (row S1, cell "not decided").
    Only where S1 is not decided, or wherever the row "all" of a score stays and H does not
    count there. Taken: wherever it holds. No word depends on it.
14. **"N counts above R"** (row S4). At which margin: taken as S4's own, R less N counts at
    -0.02, in L or in U, and said where S4 is not decided.
15. **"Holds with the first thresholds and not with the second"** (4.2, arm N). Taken: the
    word with N's own thresholds is pass or fail, and the word with those of eye 6006 is
    another.
16. **The halves of S4-K and the guards.** The guard "trained out" and the steps hold for the
    row (the queue trains all three arms again). A cut of N's seeds leaves the wiring half
    "not decided" (one d_i has no standard deviation) and the depth half as it reads.
17. **Seeds 1 and 2 of Z cut, and X cut** (section 6; A.9). With one seed of Z, R less Z cannot
    count: the word is "not decided", not "not decided: X was cut".
18. **Five-seed numbers "printed beside"** (A.15, point 3). For one arm, or for a row. Given:
    for a row all of whose arms have seeds 3 and 4. A five-seed number of one arm alone is
    left to the report.
19. **The sign against 2D-P** (A.10). Taken: the sign of the mean of the d_i; said where both
    means are numbers and one is above 0, the other below.
20. **The rate e where the pass was earned in L and in U** (addendum 2, 6.3: "on the L marks
    in every case, and on the U marks as well where the pass was earned in U"). Not silent: U
    is needed whenever U is among the scores of the pass. Written here because addendum 1 had
    "where L and U both pass, it has to hold in both", which 6.3 replaces with the same rule.
