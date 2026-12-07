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
first time. Places 34 to 41 are those of its points 17, 19 and 20 (14:23, 15:39 and 15:49
UTC), listed when those points were brought in. Places 42 and 43 were listed when the two
makings were compared for the third time and parted on them; A26 decided both afterwards as
they had been taken (its points 22 and 23, 17:08 and 17:40 UTC). Places 44 to 47 were listed
when the two makings were compared for the fourth time; A26 decided all four afterwards (its
point 24, 19:09 UTC), and each says what it decided. Places 48 to 50 were listed when the two
makings were compared for the fifth time. A26 does not decide them. No record of the queue and
no run under the harness can reach them, so by point 24 (d) they are for the report: no making
changes for them and no case is added. Where a word of this file and A26 differ, A26 holds.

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
34. **The steps of the runs of step 11** (section 5: "seeds 3 and 4 are trained for the two
    arms of that reading"; 4.2). (a) Seeds 3 and 4 of an arm stand at one number of steps,
    that of its three seeds (FORMAT 1.6 as first written). (b) A run of step 11 has the steps
    of the row that called it, one arm may have runs of both steps, and a row takes the runs
    of its own steps and no others. Taken: (b). A26 (17): so decided, with the case
    `step_11_two_rows_at_different_steps`. It is the harder one: by (a) a row could take a
    word on five seeds from runs that were trained longer than its three.
35. **A best rule that is named and has no score** (4.4; FORMAT 1.3). `rules/rules.json` names a
    best rule for a number and `scores.json` has no entry for it, or no number, under `rules`
    -> `main`. (a) The differences from the rule have d_i that are no numbers, and the row is
    "not decided". (b) The row cannot be read (2.11). Taken: (b). A26 (19 (a)): so decided;
    a "not decided" of S1 says that S1 has not failed, and no score bears that out. A26 (21
    (a)): row by row, for the rows that read that number. A26 (22 (b)): no number is also an
    infinite value, a value that is not a number, a truth value, a text, and an entry that is
    no object. The queue cannot write this state.
36. **Fewer d_i than were asked** (protocol, 12.7). A difference asked on five seeds that has
    three d_i (seeds 0, 3 and 4). (a) The tests of three seeds are made on the three. (b) No
    test is made. Taken: (b). A26 (19 (b)): a test is made on three d_i that are numbers where
    three seeds are asked and on five where five are asked, and on nothing else.
37. **How the cut is written** (`test_eyes_begun.json`). (a) A number that equals a whole
    number from 0 to 6 is that cut (2.0 is cut 2), and a truth value is 0 or 1. (b) The cut is
    a whole number written as one. Taken: (b). A26 (19 (c)): a cut written 2.0, a truth
    value, a text or a number outside 0 to 6 is no number of cuts, and no row is read.
38. **A helper that cannot be loaded** (addendum 2, section 4, point 1). (a) The rows are given
    without what a "no" would have caught, or as rows that cannot be read. (b) The making ends
    with an error and writes no reading. Taken: (b). A26 (19 (d)). Under the harness this
    cannot arise: the helper is named in `harness/reading.sha256` (A26 (15)). No made-up
    record shows it: it is tried by running a making from a place without the helper.
39. **2D-P not trained out at 2,000 steps and without runs of 4,000 steps** (A.10; place 8).
    (a) Its runs of 2,000 steps are read in their place. (b) Its differences have no seeds.
    Taken: (b). A26 (20 (a)): a 2D-P that is known not to be trained out is the weaker
    opponent, and a difference against it the easier one to win; the sentence
    `2D-P_is_not_trained_out` is said. This arises only in a record that the queue has not
    finished.
40. **A row that cannot be read and stands under a word of the guard as well** (2.5; 2.11).
    (a) It has the word of the guard. (b) It cannot be read. Taken: (b). A26 (20 (b)): it has
    the two keys of 2.11 and no word of the guard.
41. **`word_on_five_seeds` under the guard, for a row without five seeds.** (a) The guard's
    word. (b) `null`. Taken: (b). A26 (18) and (20 (c)): the guard's word where the row has
    five seeds, `null` where it has none; point 14 does not speak of a row without five
    seeds. The tie rule does not choose.
42. **What names a best rule** (4.4: "The best rule for each number is the one with the
    highest score on eye 6006"; addendum 1, A.13: "Beside the rules stands a floor that reads
    no volume: the prior by sample"; FORMAT 1.3). `rules/rules.json` names, for a number, a
    word that is no rule's, and `scores.json` holds an entry under the key that the word
    makes. In the harness's layout that is `prior` for `L.all` or `U.all`: `prior_L.all` and
    `prior_U.all` stand under `rules` -> `main` beside the rules. (a) The entry decides: S1
    and S2 are read against the prior by sample. (b) What is no rule is no best rule: the
    rows that read that number cannot be read (2.11). Taken: (b), the harder one: by (a) a
    pass of S1 and of S2 could be earned against a floor that reads no volume. The word of a
    rule is `rule` and the digits of its number. An empty text names no rule either (A26 (21
    (b))). The two makings parted here in the comparison of round 3 (one read (a), one (b)).
    A26 (22 (a)) and (23): stands as taken: the name of a best rule is the word `rule` and
    digits, as the harness names its rules; any other word under `best_rule` names no best
    rule, the prior among them, also where `scores.json` holds an entry under its key. A26
    (24 (a)) has since put seven words in the place of that form: the name of a best rule is
    one of `rule1` to `rule7`, spelled exactly so (places 44 and 45). The
    queue cannot write this state: `rules.best_rule` chooses among the keys that begin with
    `rule`. The cases `best_rule_is_the_prior` and `best_rule_with_a_line_end` show it.
43. **What "a helper that cannot be loaded" covers** (place 38; A26 (19 (d)) and (21 (c));
    protocol, section 5: "`protocol/power_of_the_rule.py`, function
    `caught_nine_in_ten(spread, margin, n)`"). (a) Only a file that is not there or cannot be
    read as Python. (b) Also a file that ends in an error or ends the process while it is
    loaded, and one that gives no function `caught_nine_in_ten`: no such name, or a name
    that is no function. Taken: (b), the harder one: by (a) a making goes on without the
    helper, and a row in which every difference counts is given its word. In each of these
    the making ends with an exit code that is not 0 and writes no reading. An error of the
    function in a call, after it was loaded, is an error of the reading of that row (2.11);
    the tie rule does not choose there, and both makings read it so. The two makings parted
    in two of these states in the comparison of round 3 (the name is no function; the file
    ends the process with exit code 0). A26 (22 (c)) and (23): stands as taken: a helper that
    loads without its function, or whose function is no function, or that ends the process
    while it is loaded, is a helper that cannot be loaded; a helper that was loaded and then
    fails in a call makes the row that asked for it a row that cannot be read, with the fixed
    sentence and the error printed, and the making reads the other rows. Under the harness
    none can arise (A26 (15)). No made-up record shows it: it is tried by running a making
    from a place where another file stands for the helper
    (`reading/compare/round4/helper_states.py`).
44. **The digits of a rule's word** (A26 (22 (a)): "the word 'rule' and digits, as the harness
    names its rules (rules.py: rule1 to rule7)"; FORMAT 1.3). `rules/rules.json` names, for a
    number, the word `rule` and digits that begin with a zero (`rule07`), and `scores.json`
    holds an entry under the key that the word makes. (a) Any digits make a name: the rows
    are read against that entry. (b) The digits are those of the rule's number as the
    harness writes it (`rules.py`: `f"rule{rule}"`), without a zero before it: the word names
    no best rule, and the rows that read that number cannot be read (2.11). Taken: (b), the
    harder one: by (a) a pass of S1 and of S2 could be read from an entry that the harness
    cannot write. The two makings parted here in the comparison of round 4 (one read (a),
    one (b)). A26 (24 (a)): (b), as a part of more: the name of a best rule is one of seven
    words, `rule1` to `rule7`, spelled exactly so, and `rule07` is none of them. The queue
    cannot write this state. The case `best_rule_with_a_leading_zero` shows it.
45. **Which numbers a rule's word may hold** (protocol, 4.4: "Seven rules without learning";
    A26 (22 (a))). `rules/rules.json` names `rule10`, `rule8` or `rule0`, and `scores.json`
    holds an entry under its key. (a) The word has the form that A26 (22 (a)) gives, the word
    `rule` and digits: it is a name, and the rows are read against its entry. (b) The rules
    are seven (`rules.py`: `RULES` is 1 to 7): only `rule1` to `rule7` name a best rule.
    Taken until point 24 of A26 was written: (a), by the first words of A26 (22 (a)); both
    makings read it so then. (b) is the harder one: by (a) a pass of S1 could be read against
    an entry that is none of the seven rules'. A26 (24 (a)): (b): "THE NAME OF A BEST RULE IS
    ONE OF SEVEN WORDS: rule1, rule2, rule3, rule4, rule5, rule6, rule7 ..., spelled exactly
    so. Nothing else under best_rule names a best rule: not rule07, rule0, rule8 or rule10,
    not the prior, not a word with anything before or after it". Both makings changed. The
    queue cannot write these states. The cases `best_rule_is_rule8`, `best_rule_is_rule10`
    and `best_rule_is_rule0` show them, and `best_rule_with_a_blank_before` a word with
    something before it. That each of the seven words is a name, which the queue can write,
    is shown by `best_rules_are_four_other_rules` (`rule1`, `rule2`, `rule4`, `rule5`); the
    other cases name `rule3`, `rule6` and `rule7`.
46. **What a function of the helper's file is** (place 43; A26 (22 (c)): "loads without its
    function"; A26 (23): "a helper whose function is no function"). The name
    `caught_nine_in_ten` of the file can be called and is no function written in the file's
    language: an object with a call, a class, a built-in function, a function with some of
    its arguments set. (a) Whatever can be called under that name is the helper. (b) Only a
    function (one that `def` or `lambda` makes) is; anything else is a helper that cannot be
    loaded: an exit code that is not 0 and no reading. Taken: (b), the harder one: no word of
    a row comes from a reading that was made with something else than the function of the
    frozen file. The two makings parted here in the comparison of round 4 (one read (a), one
    (b)). A26 (24 (b)): (b), and narrower: what stands under the name is taken "only if it is
    a function of Python defined in that file (a def); a class, an object that can be called,
    a built-in or anything else under the name is a helper that cannot be loaded: an error
    and no reading". Both makings changed (place 49 has what the words "a def" leave open).
    Under the harness it cannot arise (A26 (15)). No made-up record shows it
    (`reading/compare/round5/helper_states.py`).
47. **A helper that ends the process and cannot be stopped from it** (A26 (19 (d)): "an exit
    code that is not 0"; (22 (c))). (a) The file ends the process at once while it is loaded
    (`os._exit`): no making can catch that, both end with the exit code that the file gave
    and write no reading. With the exit code 0 that is no error by the letter of A26; only a
    making that first loaded the helper in a process of its own could tell it. (b) The
    function ends the process in a call (`sys.exit`): to end the process is to fail in a
    call, and the row cannot be read; or the making ends as the function ends it, with its
    exit code and without a reading. Both makings do the second in both states, and neither
    writes a reading; the tie rule does not choose between an exit code and another where no
    reading is written. A26 (24 (c)): so decided: a helper that ends the process, while it is
    loaded or in a call, ends the making "with the exit code that the helper gave, 0 among
    them, and without a reading. No making can do otherwise"; "an exit code that is not 0"
    of point 19 (d) does not hold in that one state, and the report says so. Under the
    harness neither can arise (A26 (15)), and `print_scores.run_making` refuses a making
    that wrote no file, whatever its exit code.
48. **A file in the helper's place that asks Python for the end of the process while it is
    loaded** (`sys.exit`, `raise SystemExit`; A26 (22 (c)) and (23): "ends the process while
    it is loaded ... an error and no reading"; A26 (24 (c)): "while it is loaded or in a
    call, ends the making with the exit code that the helper gave, 0 among them ... No
    making can do otherwise"). (a) Point 24 (c) holds for every end while the file is
    loaded: the making ends with the code that the file named, with 0 where it named 0. (b)
    Point 24 (c) speaks of what no making can do otherwise, the end past Python (`os._exit`;
    place 47). Where Python hands the end to the making, points 22 (c) and 23 hold: a helper
    that cannot be loaded, an error with an exit code that is not 0. Both makings take (b):
    exit code 1 and no reading, also where the file asked for 0 or 3. The tie rule does not
    choose: no reading is written by either reading. NOT DECIDED BY A26 in words that tell
    the two ends apart. Under the harness it cannot arise (A26 (15)).
49. **What "a function of Python defined in that file (a def)" covers** (A26 (24 (b))). The
    name `caught_nine_in_ten` of the file holds a function of Python that is not the plain
    `def caught_nine_in_ten` of the frozen file: a function that `lambda` makes; a `def` of
    another name that the file puts under the name (also where it was given the name
    afterwards); a `def` of that name that the file took from another file or made from a
    text under another file's name. (a) Each is a function of Python that stands under the
    name: it is taken. (b) Only what a `def` of that name in the helper's own file made is
    taken; each of these is a helper that cannot be loaded. Both makings take (b), the
    harder one: no reading is made with a function that the file does not define as its
    helper; both ask the kind (a function of Python), the name that the `def` gave to its
    code and the file that the code was made from. A `def` of that name within a `def` or
    within a class of the file is a `def` of that file by the letter, and both take it.
    NOT DECIDED BY A26 in words that name these states. Under the harness none can arise
    (A26 (15)); no made-up record shows one (`reading/compare/round5/helper_states.py`).
50. **A name that the file gives only when it is asked** (a `__getattr__` of the helper's
    file that hands out a `def caught_nine_in_ten` of that file; A26 (24 (b)): "what stands
    under the name caught_nine_in_ten in protocol/power_of_the_rule.py"). (a) Whoever asks
    the file for the name is given a function that a `def` of that name in that file made:
    it is taken. (b) Nothing stands under the name in the file: a helper that cannot be
    loaded, an error and no reading. The two makings part here: one takes (a) and writes a
    reading, one takes (b) and ends with exit code 1. Harder: (b): by (a) rows are given
    their words by a function that does not stand under the name. NOT DECIDED BY A26. No
    record of the queue and no run under the harness can reach it (A26 (15): the frozen
    helper is held by its digest, and it has no such `__getattr__`), so by A26 (24 (d)) it
    is no finding for either making and has no case: it is listed for the report, and the
    makings stay as they are.
