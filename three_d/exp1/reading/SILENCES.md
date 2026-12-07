# Where the texts did not decide: the list for the report of experiment 3D-1

The reading of the scores of stage S (protocol, version 2, section 5, as addendum 1 and
addendum 2 have it) was made into code twice (`reading/a/read.py`, `reading/b/read.py`).
Addendum 2, section 4, point 4, asks: where the texts are silent or can be read two ways, the
harder reading is taken, and the report lists every such place. This is that list. It was put
together when the reading was fixed, from four sources:

- `reading/records/SILENCES.md` (50 places, found while the format of the reading was
  written and while the two makings were compared);
- `reading/a/SILENCES.md` and `reading/b/SILENCES.md` (the lists of the two makers);
- the five rounds in which the two makings were held against each other
  (`reading/compare/round1.json` to `round5.json` and the file `SILENCES.md` of each round).

**The tie rule** (addendum 2, its head): the harder reading is the one by which a word that
the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words
"shortcut" and "anatomy". Where two readings give "fail" and "not decided", the word is "not
decided" and the report gives both.

**Who decided.** Amendment A26 of the coordinator (`COORDINATOR.md`, 24 points, written
between 13:55 and 19:09 UTC on 5 December 2026) decided the places, before the reading was
fixed and before any score of a test eye existed. "A26 (9)" below is its point 9. Three places
(48 to 50) it does not decide; they cannot be reached by a record of the queue or by a run
under the harness, and by A26 (24 (d)) the makings stay as they are.

**Each place** has: where it stands, the readings, the one that holds, and whether the two
makers had first read it differently ("First read differently"). "No" there means that the
comparisons found both makings with the same reading. Where both had the same reading and it
was not the harder one, the place says so.

**In short.** 50 places of the records, 12 more from the makers' lists, and 2 that were found
when the reading was fixed. In 11 places of the records the two makers had first read
differently (11, 27, 29, 31, 32, 38, 42, 43, 44, 46, 50). In 3 places both had first taken the
same reading and it was not the harder one (28, 35, 45); A26 turned all three. In one place
the two makings still part (50); it cannot arise under the harness. Three places are no
silences: the text decides (3, 17, 20; and 6 (a)).

## Part 1. The fifty places of the records

1. **Which scorer a reading reads** (protocol, section 6; harness README, section 9). (a) The
   file of the harness's scorer, `scores.json`. (b) A test holds only where it holds by the
   numbers of both scorers. Holds: (a). (b) is the harder one, stands in no text and is not
   built (A26 (7)). For the report: every comparison that lies at an edge is listed (one of
   the distances of A26 (7) is at most 0.00001), and where a word of a row rests on one, the
   word that the other side of the edge would give stands beside it. First read differently:
   no.
2. **The arithmetic at an edge** (section 5: "above m", "at or below b"). (a) Binary floating
   point. (b) Exact arithmetic on the decimal numbers that the record holds. (c) Exact
   arithmetic on the binary value of each number. Holds: (b). The tie rule does not choose.
   A26 (6). First read differently: no.
3. **A score that is no number in one seed** (addendum 2, 1.5; protocol, 12.7). (a) The seed
   is left out. (b) No test on that comparison holds. Holds: (b). No silence: the tests take
   three (or five) runs of an arm. The same decides a comparison with two or four d_i (A26
   (4)). First read differently: no.
4. **"Every d_i lies between -b and +b"** (section 5, "within"). (a) With the ends. (b)
   Without. Holds: (b). "Fail" against "not decided": the word is "not decided" and the other
   word stands under `two_readings` (place `within_ends`). A26 (1): the place stays a tie, and
   a row that is "fail" by the other reading calls no seeds 3 and 4. A26 (10): for S2x the
   other reading is not built; the report says, from the numbers given for R less X, whether
   it would say "drawing the physics at random bought nothing". First read differently: no.
5. **"The size of the mean plus twice the standard deviation"** (section 5, "within"). (a)
   |mean + 2 sd|. (b) |mean| + 2 sd. Holds: (b), with the other word under `two_readings`
   (place `within_size`), as in 4. A26 (1), (10). First read differently: no.
6. **What a "no" would have caught** (section 5). Which margin the helper is given: (a) that
   of the test "counts"; (b) the bound b. Holds: (a); no silence, the sentence names the test.
   Beside which outcomes it is given: beside every comparison that does not count at +m and
   has three or five d_i. The tie rule does not choose. A26 (4), (6). First read differently:
   no.
7. **"If the rows disagree in sign"** (section 5). Of what is not said. Holds: the means of
   the d_i of the rows; a mean of exactly 0 disagrees with nothing. No word depends on it.
   A26: stands, and the sentence is carried under a word of the guard too. First read
   differently: no.
8. **2D-P where it is not trained out** (addendum 1, A.10). (a) 2,000 steps on both sides,
   always. (b) R as the row reads it; 2D-P at 4,000 steps where it was not trained out at
   2,000. Holds: (b), on seeds 0, 1 and 2 only (A26 (9)). Before A26 the format had (a). No
   word depends on it; the sentence on the sign against 2D-P does. First read differently: no.
9. **The fail of S2 where H is no ceiling** (section 5, row S2). (a) H less R counts in a
   score without a ceiling: fail. (b) That score is not read and cannot fail the row. Holds:
   (b): "not decided", with "fail" under `two_readings` (place `S2_fail_without_ceiling`). A26
   (1), (3). First read differently: no.
10. **The fail of S5 in K2** (addendum 1, A.10: "on every one of the four the difference
    stays"). (a) K2 in its first form. (b) K2 in both forms. Holds: (b), with the other word
    under `two_readings` (place `S5_fail_K2_first_form`). A26 (1). First read differently: no.
11. **When seeds 3 and 4 are called** (addendum 1, A.15, point 3; addendum 2, section 4, point
    4). Six parts, each read the way that gives fewer second tries, which is the harder one:
    (a) only the row's own differences call, not the ceiling and not the rate e; (b) "half the
    margin" is that of "counts"; (c) a difference is decided when it counts, with either sign,
    or stays; (d) a half of S4-K that is not decided calls, for all three arms (this gives
    more second tries; 22 says what is then read); (e) no call where an arm of the row was cut
    or lacks three seeds, nor under a word of the guard; (f) a score of S2 that is "not read:
    H is no ceiling" does not call. A26 (3), (6), (13). Before A26 the format let (f) call.
    First read differently: yes, in (e). Where a cut took seeds 1 and 2 of an arm and the
    queue trained the arm again, making A read the runs that stood and could call, making B
    read the number of the cut and called none. B's holds (A26 (13)).
12. **A cut arm and the guard "trained out"** (section 6; addendum 1, A.9). An arm that a cut
    took whole is no arm of the row for the guard; else S3 could not keep its fail. For S2x
    with X cut: (a) "trained out: not checked"; (b) "no pass and no fail" with the sentence
    `S2x.X_was_cut`. Holds: (b); no pass and no fail hangs on it. A26 (6). First read
    differently: no.
13. **Where "the held family leaves nothing to learn" is said** (row S1). (a) Only where S1 is
    not decided. (b) Wherever it holds. Holds: (b). No word depends on it. First read
    differently: no.
14. **"N counts above R"** (row S4). The margin is S4's own (R less N counts at -0.02, in L or
    in U). (a) Said only where S4 is not decided. (b) Said wherever it holds, beside a pass
    too. Holds: (b), the harder one: a pass of S4 does not stand without the sentence "tubes
    teach more" where the tubes win in the other score (A26 (8)). Before A26 the format had
    (a). First read differently: no.
15. **"Holds with the first thresholds and not with the second"** (4.2, arm N). Holds: the
    word with N's own thresholds is pass or fail, and the word with those of eye 6006 is
    another. A26: stands. First read differently: no.
16. **The halves of S4-K and the guards.** Holds: the guard and the steps hold for the row.
    After a cut of N's seeds the wiring half is "not decided" whatever runs stand (A26 (13));
    under the guard both halves hold the guard's word (A26 (14)). First read differently: see
    28 and 29.
17. **Seeds 1 and 2 of Z cut, and X cut** (section 6; A.9). Holds: the word is "not decided",
    not "not decided: X was cut". No silence: arithmetic and section 6. First read
    differently: no.
18. **Five-seed numbers "printed beside"** (A.15, point 3). (a) For one arm. (b) For a row all
    of whose arms have seeds 3 and 4 at the steps of the row. Given: (b). A five-seed number
    of one arm alone is the report's. First read differently: no.
19. **The sign against 2D-P** (A.10). Holds: the sign of the mean of the d_i on the twelve
    main scans; said where both means are numbers, one above 0 and one below. A26 (6), (9).
    First read differently: no.
20. **The rate e where the pass was earned in L and in U** (addendum 2, 6.3). Holds: the rate
    is read on the L marks in every case, and on the U marks as well where the pass was earned
    in U. No silence: the text decides. First read differently: no.
21. **A row that is "not decided" by the reading taken and "fail" by the other reading of a
    tie** (places 4, 5, 9, 10). (a) It calls seeds 3 and 4 like any other. (b) It was decided
    on three seeds by the other reading: no call. Holds: (b), the harder one: under (a) a pass
    could be earned on five seeds where (b) has a fail that stands. A26 (1). Before A26 the
    format had (a), unlisted. First read differently: no.
22. **A half of S4-K on five seeds** (addendum 2, section 4, point 4; addendum 1, A.10). (a)
    Where a half calls, both halves are read again on five seeds. (b) Only the half that
    called. Holds: the harder word, half by half: a half that did not call keeps its word of
    three seeds only where five seeds give the same word, and is "not decided" where they
    differ, with both words shown (A26 (2)). Before A26 the format had (a), unlisted. First
    read differently: no.
23. **Seeds 3 and 4 for a row at 2,000 steps whose arm was trained again** (section 5; 4.2).
    (a) Seeds 3 and 4 of 4,000 steps are held against three seeds of 2,000. (b) Steps are
    never mixed: without runs at its own steps the row stays "not decided". Holds: (b) (A26
    (5)). The queue's step 11 was mended for it in a copy and fixed by digest (A27). For the
    report: for every row that called, whether its seeds were trained at its steps. First read
    differently: no.
24. **Whose twin of 8,000 steps** (4.2). (a) The twin of the arm that was not trained out. (b)
    The twin of every arm of the row that was trained again. Holds: (b), the harder one. A26
    (6). First read differently: no.
25. **Which of the two guard words comes first** where one arm of a row is "not checked" and
    another "not trained out". Holds: "trained out: not checked" comes first. Neither is a
    hoped-for word. A26 (6). First read differently: no.
26. **A row that called while step 11 was started for another row only.** Holds: the word of
    three seeds, with the sentence that seeds 3 and 4 are called. A26 (6). First read
    differently: no.
27. **A record that the harness does not write** (no text speaks of one). (a) A missing file
    holds nothing, and the rows have the words that follow, "not decided" mostly. (b) A row
    that cannot be read has no word. Holds: (b), the harder one: a "not decided" of S1 says
    that S1 has not failed, and a word read from no scores was not earned. A26 (12): such a
    row has two keys, `word: null` and `not_read_because` with one of three sentences. Without
    `rules/rules.json` S1 and S2 cannot be read (A26 (18)). First read differently: yes.
    Making A read each missing file as holding nothing and gave words; making B gave no word.
    Each gave such a row a form of its own; A26 (12) fixed one form.
28. **After a cut of seeds 1 and 2 of an arm** (section 6). (a) Where the queue then trained
    three seeds of the arm with 4,000 steps, the row is read from them. (b) The row is "not
    decided" whatever runs stand. Holds: (b), the harder one (A26 (13)): from cut 5 that is
    S3, from cut 6 also S4 and the wiring half of S4-K; the word of S4 with the thresholds of
    eye 6006 as well (A26 (18)). No cut is in force in this run. First read differently: both
    makings first read (a), the easier way, for the word; on the call of seeds they differed
    (11 (e)).
29. **A word of the reading under the guard "trained out"** (section 5, guard 1; section 6).
    (a) Only `word` holds the guard's word. (b) No key of the row holds a word of the reading.
    Holds: (b), the harder one: a row that is given no word shows no "pass" anywhere (A26
    (14)). First read differently: yes. Making A had (b), making B gave the words of the
    differences under `wiring`, `depth` and `word_with_thresholds_from_eye_6006`.
30. **Keys beside the word, under the guard, that are no words** (`passes_on`,
    `tubes_teach_more`). (a) Read from the differences. (b) Emptied. Holds: (a); their
    sentences are not carried under the guard (A26 (18)). The tie rule does not choose: no
    word is earned by them. For the report: no summary word of a row under the guard, only its
    differences as numbers. First read differently: no.
31. **The digest of the helper** (addendum 2, section 4, point 1). (a) A making holds the
    digest and gives no number where the file is another. (b) The harness holds it. Holds:
    (b): the helper is named in `harness/reading.sha256` (A26 (15)). The tie rule does not
    choose. First read differently: yes. Making A held the digest; making B called what
    stands.
32. **The recall of a rule beside a difference that has no seeds** (format, 2.3). (a) The
    rule's one number. (b) `null`. Holds: (a) (A26 (16)). The tie rule does not choose. First
    read differently: yes. Making A gave the number, making B `null`.
33. **The sentence that 2D-P is not trained out** (4.2). (a) Said only where
    `trained_out.json` has a word for 2D-P. (b) Also where it has none, and under a word of
    the guard. Holds: (b) (A26 (9), (18)). The tie rule does not choose. First read
    differently: no.
34. **The steps of the runs of step 11** (section 5; 4.2). (a) Seeds 3 and 4 of an arm stand
    at one number of steps. (b) A run of step 11 has the steps of the row that called it; a
    row takes the runs of its own steps and no others. Holds: (b), the harder one (A26 (17)).
    First read differently: no.
35. **A best rule that is named and has no score** (4.4). (a) The differences have d_i that
    are no numbers, and the row is "not decided". (b) The row cannot be read. Holds: (b), the
    harder one (A26 (19 (a)), row by row (21 (a)); what is no number: (22 (b))). The queue
    cannot write this state. First read differently: no; both makings first read (a), the
    easier way, and both changed.
36. **Fewer d_i than were asked** (protocol, 12.7). (a) The tests of three seeds are made on
    three d_i among five seeds. (b) No test. Holds: (b) (A26 (19 (b))). First read
    differently: no.
37. **How the cut is written** (`test_eyes_begun.json`). (a) 2.0 is cut 2, a truth value is 0
    or 1. (b) The cut is a whole number written as one, from 0 to 6; anything else is no
    number of cuts and no row is read. Holds: (b) (A26 (19 (c))). First read differently: no.
38. **A helper that cannot be loaded** (addendum 2, section 4, point 1). (a) The rows are
    given without the number of the helper, or as rows that cannot be read. (b) The making
    ends with an error and writes no reading. Holds: (b) (A26 (19 (d)), (21 (c))). Under the
    harness it cannot arise. First read differently: yes. Making A ended with an error; making
    B went on and ended with exit code 0.
39. **2D-P not trained out at 2,000 steps and without runs of 4,000 steps** (A.10). (a) Its
    runs of 2,000 steps are read in their place. (b) Its differences have no seeds. Holds:
    (b), the harder one: a 2D-P that is known not to be trained out is the weaker opponent
    (A26 (20 (a))). Only in a record that the queue has not finished. First read differently:
    no.
40. **A row that cannot be read and stands under a word of the guard as well.** (a) It has the
    guard's word. (b) It cannot be read. Holds: (b) (A26 (20 (b))). First read differently:
    no.
41. **`word_on_five_seeds` under the guard, for a row without five seeds.** (a) The guard's
    word. (b) `null`. Holds: (b) (A26 (18), (20 (c))). The tie rule does not choose. First
    read differently: no.
42. **What names a best rule** (4.4; addendum 1, A.13). `rules/rules.json` names a word that
    is no rule's (the prior, an empty text) and `scores.json` holds an entry under its key.
    (a) The entry decides: S1 and S2 are read against it. (b) What is no rule is no best rule:
    the rows that read that number cannot be read. Holds: (b), the harder one: a pass of S1 is
    not to be earned against a floor that reads no volume (A26 (21 (b)), (22 (a)), (23), (24
    (a))). The queue cannot write this state. First read differently: yes, twice. An empty
    text: making A took it for a name, making B for none. The prior: making A had (b), making
    B (a).
43. **What "a helper that cannot be loaded" covers** (place 38). (a) Only a file that is not
    there or is no Python. (b) Also a file that ends in an error or asks for the end of the
    process while it is loaded, and one without a function `caught_nine_in_ten`. Holds: (b),
    the harder one (A26 (22 (c)), (23)). A helper that was loaded and fails in a call makes
    the row that asked a row that cannot be read; the other rows are read. First read
    differently: yes, in two states. Where the name was no function, making A went on and
    making B ended with an error. Where the file ended the process with exit code 0 while it
    was loaded, making A ended with 0 and making B with 1.
44. **The digits of a rule's word** (`rule07`). (a) Any digits make a name. (b) No zero before
    the number. Holds: (b), as a part of 45 (A26 (24 (a))). The queue cannot write this state.
    First read differently: yes. Making A had (a), making B (b).
45. **Which numbers a rule's word may hold** (`rule0`, `rule8`, `rule10`; protocol, 4.4:
    "Seven rules"). (a) The word `rule` and digits is a name. (b) Only the seven words `rule1`
    to `rule7`, spelled exactly so. Holds: (b), the harder one (A26 (24 (a))). The queue
    cannot write these states; that each of the seven is read, which the queue can write, is
    shown by a case. First read differently: no; both makings first read (a), by the words of
    A26 (22 (a)), and both changed.
46. **What a function of the helper's file is.** (a) Whatever can be called under the name
    `caught_nine_in_ten`. (b) Only a function of Python. Holds: narrower than (b): only a
    function that a `def` in the helper's file made (A26 (24 (b))). Under the harness it
    cannot arise. First read differently: yes. Making A had (b), making B (a).
47. **A helper that ends the process and cannot be stopped from it** (`os._exit` while it is
    loaded; an end of the process in a call). Holds: the making ends with the exit code that
    the helper gave, 0 among them, and without a reading (A26 (24 (c))). "An exit code that is
    not 0" of A26 (19 (d)) does not hold in that one state. FOR THE REPORT, as A26 (24 (c))
    asks: a making that ends with 0 and without a reading has not read; the harness refuses a
    making that wrote no file whatever its exit code; the frozen helper does neither. The tie
    rule does not choose. First read differently: no.
48. **A file in the helper's place that asks Python for the end of the process while it is
    loaded** (`sys.exit`). (a) A26 (24 (c)): the making ends with the code that the file
    named, 0 among them. (b) A26 (22 (c)) and (23): a helper that cannot be loaded, an error.
    Holds: (b), in both makings: exit code 1 and no reading. NOT DECIDED BY A26. The tie rule
    does not choose: no reading is written either way. Under the harness it cannot arise.
    First read differently: no.
49. **What "a function of Python defined in that file (a def)" covers** (A26 (24 (b))). A
    function that `lambda` makes; a `def` of another name that the file puts under the name; a
    `def` that the file took from another file. (a) Each is taken. (b) Only what a `def` of
    that name in the helper's own file made. Holds: (b), in both makings, the harder one. NOT
    DECIDED BY A26. Under the harness none can arise. First read differently: no.
50. **A name that the helper's file gives only when it is asked** (a `__getattr__` of the
    file). (a) Whoever asks is given a `def` of that name of that file: it is taken. (b)
    Nothing stands under the name: a helper that cannot be loaded. Harder: (b). NOT DECIDED BY
    A26. **The two makings part here and stay as they are** (A26 (24 (d))): making A takes (a)
    and writes a reading, making B takes (b) and ends with exit code 1. No record of the queue
    and no run under the harness can reach it: the frozen helper is held by its digest and has
    a plain `def`. First read differently: yes, and they still do.

## Part 2. Places of the makers' lists that the records' list does not hold

Both makings read each of these alike when they were compared ("First read differently: no"
holds for each), but for place 61, where they differ and no output shows it. "A, A2" is place
A2 of `reading/a/SILENCES.md`; "B, A 20" is place 20 of part A of `reading/b/SILENCES.md`.

51. **A word in `trained_out.json` that is none of the three, or an arm without an entry** (A,
    A2; B, A 20). (a) Read as "trained out". (b) Read as not checked: the row says "trained
    out: not checked". Holds: (b), the harder one.
52. **A cut that the record names while runs of the cut arm stand all the same** (A, A11; B, B
    8). (a) The runs are read. (b) The cut holds by its number. Holds: (b), the harder one for
    S3 (addendum 1, A.9: "If arm X is cut, S3 cannot pass").
53. **When a row has five seeds** (A, A13; B, A 32). Holds: every arm of the row has the runs
    of seeds 3 and 4 at the steps of the row; an arm with one of the two gives the row no five
    seeds. Format, 2.7.
54. **`two_readings` in a row that called seeds 3 and 4** (A, A12). Holds: it is worked on the
    seeds that give `word`. A row that failed on three seeds by the other reading does not
    call (21), so the other reading is never followed through a call.
55. **Where the best rule is taken from** (A, A14). (a) Made again from the numbers of the
    search. (b) Taken as the record of the rules writes it. Holds: (b), by the format, 1.3.
    The search's own rule for equal scores is the harness's (addendum 2, 1.4).
56. **Which seeds the word "shortcut", `extra` and the sentences read where S3 was decided on
    three seeds and five stand beside** (A, A15; B, B 12 and B 14; addendum 2, section 4,
    point 4). (a) Five d_i whenever they stand. (b) The seeds that give the word. Holds: (b),
    by the format, 2.7; the tests on e on five seeds stand under `comparisons_on_five_seeds`.
    The tie rule does not choose. The two readings part only where step 11 was started for S3
    without a call, which the coordinator does not do (A26 (21), for the report).
57. **An error of the helper in a call, after it was loaded** (A, B4; B, B 20). Holds: the row
    that asked for the number cannot be read; the other rows are given (A26 (22 (c))). FOR THE
    REPORT (A26 (23)): that row has no word with the sentence "a record has a form that the
    harness does not write", though the record is as the harness writes it; the frozen helper
    cannot do this but where the machine fails. What the function gives is taken as a number
    the way Python takes it: what is not finite is `null`, a truth value is 1.0 or 0.0. The
    other reading (only a number is a number) is built in neither.
58. **Sentences under a word of the guard** (A, B6; B, B 15). Holds: `S2x.X_was_cut` and
    `S3.X_less_Z_counts.X_was_taught_a_hard_physics` are not carried there (format, 2.9; A26
    (18)).
59. **Runs of step 11 before the second freeze** (B, A 21; addendum 2, section 4, point 6).
    Holds: seeds 3 and 4 are read from `scores_step_11.json` alone and only while
    `STEP_11_ENDED` stands; seeds 0 to 2 from `scores.json` alone.
60. **Names of the format that can be read two ways and that both read one way** (B, B 2, B 3,
    B 6, B 14). Holds: `second` of the two differences `.eye6006` is the arm N. `second` where
    no best rule is named is `null`, and no row that is given shows it. `fails_in` of S1 is
    given whatever the word. `extra` of S4-K where the row is called and trained is of five
    seeds. No word depends on any of them.
61. **Where the error of a row is printed** (A, A6; B, B 16). The two makings differ here, and
    no output holds it: making A prints the kind and the text of the error to its standard
    output, making B prints it with its trace to its standard error. The harness keeps both
    streams of a making in one log and shows it to nobody. Neither writes it into the row (A26
    (12)).
62. **The time of the helper** (B, C 3). No silence, but the report should know it: one call
    of the frozen helper took 111 s at a spread of 0.44 on five seeds and under a second below
    0.05. A making has an hour under the harness (`print_scores.py --time-limit` gives more).
    With large spreads a making may not end within the hour; nothing in a making can shorten
    the frozen helper.

## Part 3. Places that were found when the reading was fixed

63. **Which files "both makings and the made-up records" are** (addendum 2, section 4, point
    3: "the SHA-256 of both makings and of the made-up records"; harness README, section 9:
    "every file of both makings and of the made-up records, each once"). (a) The two files
    that are run, what they import or read, the generator of the records, its list of cases
    and the answers. (b) Every file that stands in `reading/a`, `reading/b` and
    `reading/records`: the makers' tests and lists, the format, the lists of silences and of
    changes, and the outputs that each maker kept of its own tries (`out/`, 110 files each)
    among them. Taken: (b), the wider one, with the frozen helper (A26 (15)). No hoped-for
    word hangs on it; by (b) more is held fast, and a later change to any named file stops the
    queue and the printing of scores. The kept outputs were held first: each has the bytes
    that its making gives now for that case. The five cases that the last comparison added
    have no file in `out/`.
64. **Two makers "who share no code and do not read each other's"** (addendum 2, section 4,
    point 1). No silence, but a thing that was seen when the reading was fixed and that cannot
    be settled from the files. The two files differ in their whole build. Of about 580 lines
    of code of 25 characters or more in each, 59 are the same in both; most of those are names
    and sentences that the format fixes. One function is alike beyond that: the test "within"
    (`within_of_nought` in A, `within_of_0` in B) has in both the same two switches by the
    same names (`with_the_ends`, `size_of_the_sum`), the same two names inside (`between`,
    `small`) and the same lines, already in the versions that the first comparison held (last
    written at 13:05 and 13:22 UTC). The arithmetic of those lines is given to the letter by
    the format (2.2), and "with the ends" are words of the records' list (place 4); the other
    names stand in no text. Each maker wrote that it had not opened the other's folder. What
    holds the function either way: the answers by construction of the cases for "within",
    which were worked by neither maker, and the faults that the comparisons planted in it. For
    the coordinator and the report.
