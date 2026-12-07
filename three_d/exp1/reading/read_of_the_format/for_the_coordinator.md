# What stands of the read of the format, for the coordinator

Two readers held `reading/records/FORMAT.md` (SHA-256 fabc172d...948edf) and
`reading/records/SILENCES.md` (d88163b4...832c7) against the three fixed texts. One read cell by
cell (16 findings, here "letter 1" to "letter 16"), one attacked the twenty silences (15
findings, here "silences 1" to "silences 15"). This file is the third read: every finding was
tried against the texts with the intent to refute it. No score exists; every number below is
planted by hand.

The records moved while this was read. The two readers and the start of this read saw 52
made-up cases. At 13:48 UTC cases were added: `cases.json` held 64 and the folder of answers 63
at 13:50 UTC. FORMAT.md and SILENCES.md had the digests above before and after.

A sentence between angle quotes is word for word from the file named after it. Each was
searched in its file (`refute/check_my_quotes.py`); where the file sets a passage off with a
mark before each line, the mark is left out.

The tie rule, once: «The tie rule: where two readings are equally the text's, the harder one
is taken. **Harder means that a word the project hopes for is harder to earn: a pass of S1, S2,
S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1. Where two readings give
"fail" and "not decided", the word is "not decided" and the report gives both.**» [addendum 2,
head]

## In short

- 31 findings were read. 30 stand, whole or in the main. One falls whole (letter 16). Parts of
  six others fall or are narrower than their reader had them (section f).
- All 649 quotes of the two reads are in their files. None is turned round by a later text.
  Two are narrower than the reader used them (section f, points 7 and 8).
- Four matters let a hoped-for word be earned more easily than the harder reading allows
  (section a). Every made-up example of them was worked again here and gives the words the
  readers say (`refute/worked.json`).
- No made-up case tries a1, a3 or a4, and a2 is met on three seeds only. Of the 52 cases that
  the readers saw, only S4 called seeds. The eleven added at 13:48 UTC call in S1, S2, S3, S4-K
  and S5 as well; none of them has two readings, a score that is "not read", a missing run, or
  five seeds in S4-K.
- No budget file stood when the queue started («No harness/budget.txt stood: nothing is cut.»
  [COORDINATOR, record of 13:06 UTC]). So every point about a cut is a rule to state, not a
  danger of this run.

## (a) Easier as written: these must not be left

### a1. A row that is "fail" by the other reading of a two-way place calls seeds, and can end as "pass" (silences 1; with silences 7)

The text. «"Within b of 0": every d_i lies between -b and +b, and the size of the mean plus
twice the standard deviation is at or below b.» [protocol, 5]. «Fail: on every one of the four
the difference stays at or below +0.02.» [addendum 1, A.10]. «A reading that was decided on
three seeds stands.» [addendum 1, A.15]

What the format does. FORMAT 2.8 calls four places two-way. On three seeds it gives "not
decided" and the other word "fail" beside. That is the second sentence of the tie rule. But
2.7 then lets this "not decided" call seeds 3 and 4, and the word of five seeds can be "pass".
`two_readings` is then worked on five seeds and is empty. By the other reading the row was
decided on three seeds and stands. A pass is so earned by the choice of one of two equal
readings. The texts do not say whether such a row calls: a silence, not listed. The harder
reading: it does not call.

Worked here (as written):
- S4. R less N in L = -0.019, -0.019, +0.002 (mean -0.012, sd 0.012124). In U = 0.015, 0.016,
  0.017. By |mean| + 2 sd, L is not within (0.036249): "not decided". By |mean + 2 sd| it is
  (0.012249): "fail". The spread of L is above 0.01: called. Seeds 3 and 4 give U 0.03, 0.03:
  five d_i with mean 0.0216, sd 0.007701: counts. Word: "pass", `two_readings` [].
- S5. P.lumen, P.large, P.capillary = 0.019 three times (stay). K2 = 0.00, 0.005, 0.01 (stays).
  K2 without the largest = -0.02, 0.01, 0.04 (does not stay; sd 0.03). Both forms: "not
  decided"; first form: "fail". Called. Seeds 3 and 4 give P.lumen 0.03, 0.03: mean 0.0234, sd
  0.006025: counts. Word: "pass".
- Two places together (silences 7). L = -0.02, -0.02, 0.005 is within only with the ends and by
  |mean + 2 sd| at once (sd 0.014434); U = 0.001, 0.002, 0.003. Neither place alone changes the
  word, so `two_readings` is []; both together give "fail"; and L calls.

`within_ends` alone and `S2_fail_without_ceiling` cannot lead to a pass, by arithmetic: "within"
needs sd at or below 0.01 in both scores, so nothing calls; and three d_i that count at +0.05
hold one above 0.05, so H less R cannot stay on five seeds.

Before these words go in, decide each of the four places: is the other reading equally the
text's? Where the coordinator rules that it is not, the place leaves 2.8 and this point with it.
Where it stays a tie:

Words for FORMAT.md, 2.7, after the sentence that ends "(exactly: `4*variance > m*m`).":
> A row does not call where `fail` is its word on seeds 0, 1 and 2 by another reading of a
> place of 2.8: by one place read the other way, or by `within_ends` and `within_size` read the
> other way together. By that reading the row was decided on three seeds, and a reading that
> was decided on three seeds stands (addendum 1, A.15, point 3). `called` is then `false` and
> `word` is `word_on_three_seeds`.

Words for FORMAT.md, 2.8, after the table:
> Where neither `within_ends` nor `within_size` alone changes `word` and the two together do,
> the list holds `{"place": "within_ends+within_size", "word": "fail"}`.

Words for SILENCES.md, a new place 21:
> 21. **A row that is "not decided" by the reading taken and "fail" by the other reading of a
>     place of FORMAT 2.8** (addendum 1, A.15, point 3). (a) It came out "not decided" and calls
>     seeds 3 and 4 like any other. (b) By the other reading it was decided on three seeds and
>     stands: no call. Under (a) a pass can be earned on five seeds where (b) has a fail that
>     stands. Taken: (b), the harder one. `within_ends` and `within_size` read the other way
>     together count as such a reading.

Cases. Add three, each with seeds 3 and 4 planted so that the format as written would pass:
`S4_within_size_does_not_call`, `S5_fail_K2_first_form_does_not_call`,
`S4_within_both_places` (the numbers above). Answers: "not decided", the other word "fail",
`called` false, the five-seed word beside. No answer changes: no case with two readings calls
(looked up in the 63 answers of 13:50 UTC).

### a2. S4-K: the half that did not call takes its word from five seeds (silences 2, letter 1)

The text. «The arms of a reading, for seeds 3 and 4, are all arms that a test of its row
reads: S1: R and H; S2: H and R; S3: R, Z and X; S4: R and N; S4-K: R, N and 2D-V; S5: R and
2D-V.» [addendum 2, 4] names S4-K as one reading. «**S4-K**, depth: K2 of R less K2 of 2D-V, in
both forms of 3.6. Pass: counts at +0.02 in both forms: depth helps. Fail: counts at -0.02 in
both forms: depth hurts. Else not decided.» [addendum 1, A.10] gives a half its own three
words. «A reading that was decided on three seeds stands. Where an arm has five seeds for
another reading, the five-seed numbers are printed beside and change no word.» [addendum 1,
A.15]. The texts can be read both ways: a silence, not listed.

What the format does. It calls by the half and words both halves from five seeds. Worked here:
- Wiring, both forms = 0.03, 0.035, 0.04: "not decided", sd 0.005, no call of its own. Depth K2
  = 0.00, 0.02, 0.04: "not decided", sd 0.02: calls. Seeds 3 and 4 give wiring 0.08, 0.08: mean
  0.053, sd 0.0249: counts. As written: "wiring: pass". Half by half: "wiring: not decided".
- The other way round (letter 1). Depth = 0.05, 0.05, 0.04 and 0.04, 0.05, 0.03: "pass" on
  three seeds. The wiring half calls. Seeds 3 and 4 give depth -0.12, -0.12. As written:
  "depth: not decided". Half by half: the pass stands.

Neither reading is the harder in both cases. The harder word, half by half, is what the tie
rule asks. Both readers agree on the place; the letter's wording is the tie rule's.

Words for FORMAT.md, 2.7, after "A word that was decided on three seeds stands whatever five
seeds say.":
> S4-K: a half calls where its word on three seeds is `not decided` and a comparison of that
> half marked "calls" has `not_decided` true and `sd` above half its margin. Where the row is
> called and trained, the half that called takes its word from five seeds. A half that did not
> call keeps its word of three seeds where its word on five seeds is the same; where the two
> differ, its word is `not decided`. `word_on_three_seeds` and `word_on_five_seeds` show both
> words. `word` joins the two halves so.

Words for FORMAT.md, 2.9, a row after `S4-K.depth.fail.depth_hurts`:
> | `S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds` | S4-K, `called` and `trained`, and a half that did not call has another word on five seeds than on three |

Words for SILENCES.md, 11, for "Every choice gives fewer second tries: harder.":
> (a), (b), (c) and (e) give fewer second tries: harder. (d) gives more second tries than a
> call by the whole row would; see 22.

Words for SILENCES.md, a new place 22:
> 22. **A half of S4-K on five seeds** (addendum 2, section 4, point 4, names S4-K as one
>     reading with three arms; addendum 1, A.10, gives the depth half a pass, a fail and an
>     "else not decided" of its own). (a) The row is one reading: where a half calls, both
>     halves are read again on five seeds. (b) A half is a reading: only the half that called is
>     read again. Under (a) a half that did not call can earn a pass on five seeds; under (b) a
>     pass of three seeds stands that five seeds do not bear out. Taken: the harder word, half
>     by half: a half that did not call keeps a pass or a fail only where three seeds and five
>     seeds give the same word; else it is "not decided", and both words are given.

If the coordinator takes (a) or (b) alone, one sentence in SILENCES.md and one in 2.7 are
enough; the two makers must then read the last sentence of 2.7 the same way.

Cases. Add two on five seeds with the numbers above (one for each direction). No answer
changes: the one case that calls in S4-K, `S4K_depth_calls_seeds` (added at 13:48 UTC), has
three seeds only. Its reason says «The wiring half passes and stands.» [answers,
S4K_depth_calls_seeds, key why]. That reads like (b) below, where FORMAT 2.7 as written is
(a): on three seeds the two give the same word, on five they would not.

### a3. S2: a score that is "not read: H is no ceiling" calls seeds (silences 3)

The text. «anything else; where H is no ceiling in a score, the word for that score is "not
read: H is no ceiling"» [protocol, 5]. «if a reading comes out 'not decided' and, in at least
one score that its row of the table names, the test is not decided and the standard deviation
of that score's d_i is above half the margin» [addendum 1, A.15]. Is the test of a score that
is "not read" a test that is "not decided"? The texts can be read both ways (the words stand
in the cell "not decided"; addendum 1 says of them «S2 has "not read: H is no ceiling" (section
5).» [addendum 1, A.8] in answer to a reader who asked that S2 be read only where H beats the
best rule). A silence, not listed. The harder reading: no call.

Worked here. H less the best rule in L = 0.03, 0.04, 0.05: H is no ceiling in L. H less R in L
= -0.012, 0.008, 0.040 (mean 0.012, sd 0.02623): neither counts nor stays, spread above 0.025.
U: a ceiling, H less R = 0.01, 0.02, 0.03 stays. S2: "not decided". As written: called. Seeds 3
and 4: H less the rule 0.09, 0.09 (mean 0.06, sd 0.028284: counts), H less R in L 0.010, 0.010
(mean 0.0112, sd 0.01858, mean + 2 sd 0.04836: stays), U 0.02, 0.02. As written: "pass". Harder
reading: no call, "not decided" stands.

Words for FORMAT.md, 2.7, after the sentence that ends "(exactly: `4*variance > m*m`).":
> S2: `H-R.s.all` calls only where H is a ceiling in s on seeds 0, 1 and 2. The word of a score
> without a ceiling is `not read: H is no ceiling`, which is not `not decided`.

Words for SILENCES.md, 11, a part (f):
> (f) A score of S2 in which H is no ceiling: its difference H less R calls (its test is not
> decided), or it does not (the score is not read). Taken: it does not call. Harder: fewer
> second tries at a pass of S2.

Cases. Add `S2_not_read_does_not_call`, on three and on five seeds, with the numbers above. No
answer changes: S1_nothing_to_learn, S2_H_no_ceiling and S2_fail_without_ceiling do not call,
and `S2_calls_seeds` (added at 13:48 UTC) calls from a score in which H is a ceiling.

### a4. A test on two d_i (silences 4, letter 6)

The text. «The tests of section 5 take three (or five) runs of an arm.» [protocol, 12.7].
FORMAT 2.2 makes every test false only "with fewer than two seeds".

Worked here. `scores.json` without the run `N_s2`, no cut. R less N in L = 0.05, 0.06: mean
0.055, sd 0.007071: counts at +0.02. S4: "pass" on two seeds.

Read in `run_queue.main` and `plan` here: the queue stops at a job that fails, and the freeze
is its last job. So a run is missing only by a cut, and a cut leaves one seed. The state does
not arise in this run. The rule should not rest on that.

Words for FORMAT.md, 2.2, for "With fewer than two seeds `sd` is `null` and every test is
`false`; with one seed `mean` is its d_i, with none it is `null`.":
> Every test of a comparison is `false`, and `caught_nine_in_ten` is `null`, unless the
> comparison has three d_i that are numbers on three seeds, or five on five seeds: the tests
> of section 5 take three (or five) runs of an arm (protocol, 12.7). `mean` is given from one
> d_i on and `sd` from two on; with no d_i both are `null`.

Words for FORMAT.md, 2.3, key `caught_nine_in_ten`, after "and `sd` is a number": "and the
comparison has three or five d_i". Words for SILENCES.md, 3: in e3 (the same sentence of 12.7
decides silence 3).

Cases. Add `edge_run_missing_two_seeds` (no `N_s2`, no cut): n 2, every test false, S4 and the
wiring half "not decided", no call. `make_records.py` has to be able to leave a run out. No
answer changes.

## (b) Another direction

### b1. A row read at 2,000 steps can call seeds 3 and 4 and never read them (silences 5, letter 2). Harder than the text. Whose: the harness's and the coordinator's.

The text. «seeds 3 and 4 are trained for the two arms of that reading, once, and the same
tests are applied to the five d_i.» [protocol, 5]. The harness: «A run of step 11 has the steps
with which the three seeds of its arm were scored: 4,000 where the arm was trained again
because an arm of its readings was not trained out, else 2,000.» [departures, point 66]

Read in the code here. `run_queue.trained_again` trains again every arm of every reading that
a late arm enters. R is in every reading. So as soon as one of R, H, N, Z, X or 2D-V is "not
trained out", R is trained again, and `steps_of_the_three_seeds("R")` is 4,000. FORMAT 2.7 asks
for seeds 3 and 4 «at `read_at_steps`» [format, 2.7]. A row without a late arm is read at 2,000
steps. Its `R_s3` and `R_s4` are never made.

Example. H is "not trained out"; R and H are trained again. S4 (R, N) is read at 2,000 steps: R
less N in L = 0.02, 0.01, 0.04 (mean 0.0233, sd 0.015275): "not decided", called. `--step-11
S4` trains `R_s3_4000`, `R_s4_4000`, `N_s3`, `N_s4`. `trained` stays false. With seeds 3 and 4
of R at 2,000 steps and d = 0.04, 0.04 the five d_i count (mean 0.03, sd 0.014142): "pass".

The format is right not to mix steps. The coordinator decides in writing, before the reading
is fixed: step 11 gives such an arm seeds 3 and 4 at 2,000 steps too (a change of the queue's
command, tried on made-up records; A25, point 1, speaks of the time «before the queue starts»
[COORDINATOR, A25]), or such a row stays "not decided" and step 11 is not started for it. The
words below hold in both cases.

Words for FORMAT.md, 2.9, a row after `seeds_3_and_4_are_called` (the last paragraph of 2.9
then says "the last seven"):
> | `seeds_3_and_4_cannot_be_trained_at_the_steps_of_the_row` | `called` and not `trained`, `read_at_steps` is 2000, and an arm of the row has an entry in `at_4000` of `trained_out.json` |

Words for FORMAT.md, 1.7, a new item 6:
> 6. **Seeds 3 and 4 of an arm that was trained again for another row.** Step 11 gives an arm
>    seeds 3 and 4 with the steps of its three scored seeds (`run_queue.steps_of_the_three_seeds`):
>    4,000 where the arm was trained again. A row that is read at 2,000 steps and has such an
>    arm cannot have five seeds as the queue stands. It carries the sentence
>    `seeds_3_and_4_cannot_be_trained_at_the_steps_of_the_row`.

Words for SILENCES.md, a new place 23:
> 23. **Seeds 3 and 4 for a row at 2,000 steps whose arm was trained again** (section 5: "the
>     same tests are applied to the five d_i"; harness/DEPARTURES.md, point 66). (a) Seeds 3 and
>     4 of 4,000 steps are held against three seeds of 2,000: no reading of 4.2. (b) The row is
>     not read on five seeds and stays "not decided". Taken: (b); the row says so in a sentence.

Cases. Add `S4_calls_and_R_was_trained_again` (H late; S4 as in `S4_calls_seeds`), before and
after a step 11 as built. No answer changes.

### b2. S2x with X cut: "no pass and no fail" where section 6 has "trained out: not checked" (silences 14, letter 15). No hoped-for word.

The text. «A reading whose arm has no twin says "trained out: not checked" and is given no
word.» [protocol, 6]. For S3 the later text holds: «A fail stands without X.» [addendum 1,
A.9]. For S2x no later text speaks. Example: cut 3 before the twin of X was trained: the format
says `no pass and no fail` with `S2x.X_was_cut`; section 6 says "trained out: not checked".

Words for SILENCES.md, 12, added:
> For S3 this is addendum 1, A.9. For S2x no later text speaks: where X has no twin, section 6
> alone gives "trained out: not checked". Taken: `no pass and no fail` with the sentence
> `S2x.X_was_cut`; no pass and no fail hangs on it.

No case and no answer changes.

## (c) Silences not listed: both readings, and the harder

c1. **"Stays" for differences whose rows name none** (silences 6, letter 8). Table 2.4 gives
X less Z and the capillary rows of S1 the bound 0.02 and the test "stays". «Fail: R less Z
stays at or below +0.02 in L and in U. Arm X is not read by the fail.» [addendum 1, A.9]. (a)
Such a difference is decided only when it counts. (b) It is decided when it counts, with
either sign, or stays. Taken: (b). Harder: fewer calls. Example: X less Z in L = -0.07, -0.04,
-0.013 (mean -0.041, sd 0.028513, mean + 2 sd 0.016026): "stays", so it does not call; by (a)
it calls. No word of three seeds changes. Words for SILENCES.md, 11 (c), added: "The format
gives X less Z (S3) and R less the best rule in the capillary rows (S1) the test "stays at or
below +0.02", though their rows name only "counts" for them. The other reading: such a
difference is decided only when it counts. Taken: it is decided when it counts, with either
sign, or stays. Harder: fewer second tries." For FORMAT.md, 2.4, below the table: "The bound of
`X-Z.*` and of `R-rule.*.capillary` enters no word; it is read by `not_decided` alone
(SILENCES 11)." No case changes.

c2. **Whose twin of 8,000 steps** (letter 9). «A twin with 8,000 steps of seed 0 then says
whether 4,000 was enough; if it was not, the word of the reading is "not decided: not trained
out".» [protocol, 4.2]. (a) The twin of the arm that was late at 2,000. (b) The twin of every
arm of the row that was trained again. Taken: (b). Harder, and guard 1 bears it: «(1) Trained
out (4.2): no word from arms that were not.» [protocol, 5]. Example: Z late; at 4,000 steps Z
and X are trained out and R is not (its loss at 8,000 is 0.93 of that at 4,000): S3 is "not
decided: not trained out" by (b), and has its word by (a). Words for SILENCES.md, a new place
24: "**Whose twin of 8,000 steps** (4.2). (a) The twin of the arm that was not trained out at
2,000 steps. (b) The twin of every arm of the row that was trained again. Taken: (b), the
harder one: no word from an arm that is not trained out (section 5, guard 1)." No change of
FORMAT.md, no case.

c3. **Two places together** (silences 7): in a1.

c4. **S2x and "within"** (silences 8, letter 10, first half). The sentence "drawing the physics
at random bought nothing here" hangs on "within", read the narrow way; for S2x the other
reading stands nowhere. No hoped-for word; the tie rule does not choose. Example: R less X in
L = 0.02, 0.02, 0.02, in U = 0.001, 0.002, 0.003: `within_in` is ["U"], no sentence; with the
ends both are within. Words for FORMAT.md, 2.8, for "It is `[]` for every other row, and for a
word of the guard "trained out".": "On S2x, which has no word, it lists each of `within_ends`,
`within_size` and `within_ends+within_size` by which `within_in` would be `["L", "U"]` where it
is not: `{"place": name, "word": "S2x.drawing_the_physics_at_random_bought_nothing"}`. It is
`[]` for every other row, and for a word of the guard "trained out"." Add a case
`S2x_within_ends`. `S2x_neither` plants X at 0.59, 0.60, 0.60 in L; if R is 0.62, 0.63, 0.64
there (as `S4_within_ends` implies), its d_i are 0.03, 0.03, 0.04 and no reading has them
within. Whoever changes the cases checks that no other answer changes.

c5. **Which difference against 2D-P has the sign** (letter 13). «Where a sign against 2D-P
differs from the sign against 2D-V, the report says so in the sentence of the reading, with
the words "2D-P was tested in the physics it was taught in".» [addendum 1, A.10]. (a) The
difference on the twelve main scans alone. (b) Also R in its own family less 2D-P on the four
pictures. Taken: (a). No hoped-for word. Example: P.large against 2D-V +0.05; against 2D-P on
the main scans +0.03; own family -0.02: nothing is said by (a). Words for SILENCES.md, 19,
added: "Which difference against 2D-P: that on the twelve main scans. The difference of R in
its own family is given (in the row S5) and its sign is not read."

c6. **A third arithmetic** (silences 12). Exact arithmetic on the binary value of each float.
Worked here: 0.63 less 0.61 is above 0.02 as floats and as binary values, and equal to it as
decimals. A word depends on it only at an exact tie. Words for SILENCES.md, 2, added: "(c)
Exact arithmetic on the binary value of each float (`Fraction(x)`). Not taken: the record
prints decimals, and the planted numbers are decimals. At an exact tie the three can differ;
none is the harder as a rule."

c7. **The scorer at an edge** (silences 11, letter 7). «the two must agree to 1e-6» [protocol,
6]. Worked here: 0.0200004 three times counts at +0.02; 0.0199996 three times does not, and is
within. A third reading, a test that holds by both scorers' numbers, is harder for every word.
It is in no text and is not built. Words for SILENCES.md, 1, for "The tie rule does not
choose.": "A word can depend on it only where a number lies within the 1e-6 of the two scorers
of an edge. Neither file is the harder as a rule. The harder reading, a test that holds by
both scorers' numbers, is not built: the makings read `scores.json` alone." The coordinator
says whether the report has to name a comparison that lies so near an edge.

c8. **Where "tubes teach more" is said** (letter 4). «anything else; if N counts above R, the
report says that tubes teach more» [protocol, 5] stands in the cell "not decided". (a) Said
only there. (b) Said wherever N counts above R, beside a pass too. Taken: (a). SILENCES 13 took
"wherever it holds" for the like sentence of S1. Example: R less N in L = 0.03 three times
(counts), in U = -0.03 three times (counts at -0.02): "pass", and nothing on the tubes. The
tie rule does not choose: the word is "pass" either way. Words, if (b) is wanted: FORMAT.md,
2.6, S4: "`tubes_teach_more` (`true` where `counts_at_minus_margin` holds in `R-N.L.all` or
`R-N.U.all`, whatever the word)"; SILENCES.md, 14: "and said wherever it holds, beside a pass
too". Add a case with the numbers above.

c9. **What a comparison with 2D-P reads** (silences 10; silence 8). «the same differences
against 2D-P on the pictures of the twelve main test scans» [addendum 1, A.10]. (a) 2,000
steps on both sides, always. (b) R as the row reads it; 2D-P at 4,000 steps where it was not
trained out at 2,000 (the queue then trains it again: read in `run_queue.trained_again`).
Taken: (a). No word depends on it; the sentence on the sign against 2D-P does. Example: R
late, S5 read at 4,000 steps. K2: R (4,000) less 2D-V = +0.03; R (2,000) less 2D-P = -0.01; R
(4,000) less 2D-P = +0.02. By (a) the sentence is attached, by (b) it is not. Words, if (b) is
wanted: FORMAT.md, 2.4: "A comparison with 2D-P reads R at `read_at_steps`, and 2D-P at 4,000
steps where `trained_out.json` has `not trained out` for 2D-P in `at_2000`, else at 2,000
steps; on seeds 0, 1, 2 only (SILENCES 8)." SILENCES.md, 8: "No word depends on it; the
sentence on the sign against 2D-P does." Add a case with R late.

c10. Two small places from the silences reader's table, no finding of their own: which of the
two guard words comes first where one arm is "not checked" and another "not trained out"
(taken: "not checked"; neither is a hoped-for word); and a row that called while step 11 was
started for another row only (taken: the word of three seeds with the sentence). One line each
in SILENCES.md is enough.

## (d) Left out, and whose it is

The makings write no prose. A sentence that the texts ask and that has no name is one that the
report has to remember by itself. The answers by construction list no sentences, so a new name
changes what both makings give and no answer.

d1. **S4-K wiring and the gate's words** (letter 3, silences 9). The reading's: a name. «Every
sentence that holds R against N (S4, S4-K wiring, and in stage R "from the eye model" and (b2))
names N as "tubes with x % more (or fewer) class voxels than the eyes", x being the percentage
of the five fields that train N.» [addendum 2, 3]. The gate has said "not matched". Words for
FORMAT.md, 2.9: "| `S4-K.wiring.words_by_the_gate` | S4-K, always |"; 1.7, item 1: "attaches
the sentences `S4.words_by_the_gate` and `S4-K.wiring.words_by_the_gate`". Example: wiring
"pass" with R less N in K2 = 0.11, 0.11, 0.10 and 0.10, 0.11, 0.10: no sentence sends the
report to the gate.

d2. **S5 on K2** (letter 5, silences 9). The reading's: a name; the report's: the share. «Every
sentence about K says "on about 32 vessels of two eyes" and gives the share of the largest
run.» [protocol, 5]. Words for FORMAT.md, 2.9: "| `S5.on_about_32_vessels_of_two_eyes` | S5,
always |"; 2.6, S5, at the end of `extra`: ", `runs`, `largest_run_share` (as in S4-K)".
Example: S5 passes on K2 alone (`passes_on` ["K2"]): nothing says "on about 32 vessels". The
two keys change `extra` of S5 in what both makings give; without them the report takes the
share from `scores.json`, from the run of R's seed 0 that S5 reads.

d3. **What U is made of** (letter 12, silences 9). The report's. «Every sentence about U says
what it is made of: about a tenth of the class, four fifths of it capillaries (3.4), and the
share of each band.» [addendum 1, A.13]. Words for FORMAT.md, 2.9: "|
`U.what_it_is_made_of_and_the_share_of_each_band` | S1, S2, S2x, S3 and S4, always |"; 1.7, a
new item: "**The share of each band of U** (addendum 1, A.13) is the report's, from
`U.10_15.positives`, `U.15_25.positives` and `U.25_up.positives` of `scores.json`; the makings
do not give it."

d4. **S2 reads H against a rule** (silences 9). The report's. «That still favours the rules,
and it is said beside every reading against a rule.» [protocol, 4.2]. Words for FORMAT.md, 2.9:
"| `S2.rules_were_set_in_the_held_family` | S2, always |". The report cannot copy the sentence
of S1 for it: H's own thresholds are set in the held family too.

d5. **"X was taught a hard physics"** (letter 14). The reading's: a name. «"X less Z counts"
is read with that sentence beside it.» [addendum 1, A.9]. The format attaches it to a pass
only. Example: L: R less Z = 0.04, 0.05, 0.03 (does not count); X less Z = 0.10, 0.09, 0.12
(counts): "not decided", no sentence. Words for FORMAT.md, 2.9: "|
`S3.X_less_Z_counts.X_was_taught_a_hard_physics` | `X-Z.L.all` or `X-Z.U.all` counts and the
word is not pass |".

d6. **2D-P's word "trained out"** (letter 11). The reading's: a name. «This is asked of R, H,
N, Z, X, 2D-V and 2D-P.» [protocol, 4.2]. The rows S4-K and S5 do not carry it. Words for
FORMAT.md, 2.9: "| `2D-P_is_not_trained_out` | S4-K and S5, where `trained_out.json` has for
2D-P another word in `at_2000` than `trained out` |".

d7. **For the report alone, named nowhere in 1.7** (the silences reader's table): the two
parts of e, e itself and the old share for Z, X and R; U in bands; the prior by sample beside
the rules; the reference of K (every voxel of the commoner kind); the time of a cut. All stand
in `scores.json` and `cut.json`. One line in 1.7.

d8. **The word "anatomy"** is the gate's and the report's. No key of the format says it, and
neither making reads `gate.json` (FORMAT 1.7, item 1). The fixed reading does not guard it.

## (e) Names and numbers

e1. SILENCES 11, "Every choice gives fewer second tries: harder.": not true of (d) (a2).
e2. SILENCES 1, "The tie rule does not choose.": true of the two files only (c7). SILENCES 8,
"No word depends on it.": true, and a sentence does (c9).
e3. Listed as silences, decided by the texts (silences 13 and 15): 3 (12.7; see a4), 6 (a)
(«the smallest true difference that the test "counts" would have caught nine times in ten at
the spread that was measured» [protocol, 5]), 17 («seeds 1 and 2 of Z (S3 is then "not
decided")» [protocol, 6]) and 20 («on the L marks in every case, and on the U marks as well
where the pass was earned in U» [addendum 2, 6.3]). Words for SILENCES.md: in 3, for "Taken:
(b), the harder one: no pass, and "not decided" before "fail". The word by (a) is not computed
by the makings; the comparison shows the `null`.": "Not a silence: the tests of section 5 take
three (or five) runs of an arm (protocol, 12.7), so (b) is the text and (a) is no reading. The
comparison shows the `null`."; in 6, before "(a) The margin handed to": "(a) Not a silence:
the sentence names the test "counts"."; in 17, at the end: "Not a silence: arithmetic, and
section 6."
e4. The one number of table 2.4 that the texts do not give: the bound 0.02 of `X-Z.*` and of
`R-rule.*.capillary` (c1). Every other m and b of a comparison that a rule reads is the text's
(the letter's table of 14 rows, not made again here). The m, the b and the tests that 2.4
writes for comparisons that no rule reads (`R-N.area_under_precision_recall.once`, every
`R-2D-P.*`) are the format's own. They enter no word; the report should not print "counts" or
"within" for them as if a rule had read them.
e5. The own-family differences of K2 stand in the row S5 only; A.10 has them beside S4-K depth
too. A name: either a line in 2.4 that says so, or the two comparisons in S4-K as well.
e6. FORMAT 2.9, "the last six": two of the six (`seeds_3_and_4_are_called`,
`decided_on_five_seeds`) cannot apply under a guard word, since `called` is false there.
Harmless.
e7. Eleven line numbers that FORMAT part 1 cites for `run_queue.py` and `places.py` were
looked up here and are right (run_queue.py: 90, 100, 148, 168, 179, 185, 478, 771, 825, 1142;
places.py: 77). The rest were checked by nobody.

## (f) What fell, and why

1. Letter 16 (the sentence `rows_disagree_in_sign` under a guard word), whole: guard 1 keeps a
   word back, not a note on numbers that 4.2 has the report give in any case; no text says "not
   carried", and no hoped-for word is near.
2. Letter 10, second half (a seed without a number: "the report cannot give both"): 12.7 leaves
   one reading, so no second word is owed (silences 13). The first half stands (c4).
3. Letter 3, "it can change the word 'anatomy'": no key of the format says that word; what
   stands is a missing name (d1).
4. Letter 4, "a silence taken the easier way": the tie rule speaks of words, and the word is
   "pass" either way. It stands as a choice (c8).
5. Letter 8, its example: X less Z = -0.10, -0.06, -0.04 also counts at -0.05, so it is decided
   with or without "stays". The example of silences 6 shows the point; the finding stands.
6. The silences reader's "as the text" for the twin of 8,000 steps: 4.2 can be read both ways
   (c2).
7. Silences 5, "not to be changed now (A25)": the sentence it quotes goes on «before the queue
   starts» [COORDINATOR, A25]; whether step 11 may change after the start is the coordinator's.
8. Silences 3 quotes "(3) S2 is read only where H beats the best rule." from addendum 1, A.8:
   there it is a reader's proposal as retold. The text answers it in the next sentences with
   the "not read" of section 5, so the finding keeps its ground.
9. Silences 9, fourth sentence: it stands as a name; the sentence of S1 itself would be false
   of H (d4).

## The twenty silences, one line each

1. Which scorer: stands as taken; "the tie rule does not choose" holds of the two files only; an example at an edge of 1e-6 was found (c7).
2. Arithmetic: stands as taken; a third reading exists; a word depends on it at an exact tie only (c6).
3. No number in one seed: the text decides (12.7), as taken.
4. Ends of "within": stands as taken on three seeds; together with 5 it can hide a fail and call (a1); for S2x not given (c4).
5. Size of "within": stands as taken on three seeds; for the call the other reading is the harder (a1, the S4 example).
6. What a "no" would have caught: (a) the text decides (the test "counts"); (b) no word depends on it: shown (the number enters no rule of 2.6, 2.7 or 2.9).
7. Rows disagree in sign: no word depends on it: shown; a third reading (wide against capillary) is not named.
8. 2D-P where it is not trained out: no word depends on it: shown; an example was found in which a sentence does (c9).
9. Fail of S2 without a ceiling: stands as taken; but such a score still calls: for the call the other reading is the harder (a3).
10. Fail of S5 in K2: stands as taken on three seeds; for the call the other reading is the harder (a1, the S5 example).
11. When seeds are called: (a), (b), (c), (e) stand as taken; (d): the other reading is the harder for a half that did not call (a2); (c) hides a bound of the format's own (c1).
12. A cut arm and the guard: for S3 the text decides (A.9); for S2x section 6 says otherwise (b2).
13. "Nothing to learn": no word depends on it: shown.
14. "N counts above R": stands as taken for the margin; where it is said, the other reading is the careful one (c8).
15. "Holds with the first thresholds": stands as taken.
16. The halves of S4-K and the guards: stands as taken (by the row, the harder); the call and the word on five seeds are not treated (a2).
17. Seeds of Z cut, and X cut: the text decides (section 6), as taken.
18. Five-seed numbers beside: stands as taken; for the report.
19. The sign against 2D-P: stands as taken; which difference is not listed (c5).
20. The rate e in L and in U: the text decides (6.3), as the file says.

## Where the two readers differ, and which the text bears out

- Do any of the twenty take the easier way? The letter says none but two; the silences reader
  says 5, 10, 9 and 11 (d) do in what follows. The text and the examples bear out the silences
  reader (a1, a2, a3).
- Silence 3: the letter wants a second word given; the silences reader says 12.7 decides. The
  text bears out the silences reader.
- The twin of 8,000 steps: the silences reader has "as the text", the letter a silence. The
  text can be read both ways: the letter.
- S4-K: both find the place. The proposals differ. The tie rule gives the letter's.
- Silence 14: the letter has "easier", the silences reader "a reading of the cell". The cell
  bears out the silences reader; the other reading is worth naming.

## What nobody in this side run has read

- Of FORMAT.md: part 1 was held against the code for names and layout by reading parts of the
  writers, not line by line; `scores_second.py` and `train.py` were read by nobody; the line
  numbers but eleven. Parts 2.1 and 2.10 were read and not attacked.
- Of the records: `make_records.py`, `write_cases.py`, `test_records.py`, `conftest.py` and
  `work.py` were read by nobody. Of the 52 answers by construction that the readers saw, three
  were worked by the letter from the texts; here only their words, calls and two readings were
  listed. The eleven cases added at 13:48 UTC were read by nobody; here their words, calls and
  the reasons of four were looked at. WORKED.md was not read whole by anybody.
- Of the protocol: sections 2, 3.1 to 3.4, 3.7 and 7 to 11 by nobody for this. Of addendum 1:
  parts B, F and G (G once, by one reader). Of addendum 2: sections 5 and 7 and 8.1 to 8.8 by
  one reader once; here only the head, 1.1, 1.4, 1.5, 2, 3, 4, 6.1 to 6.3, 9 and 10.
- Of COORDINATOR.md: here A15, A16, A18, A19 and A21 to A25 and the record of 13:06 UTC; the
  rest by nobody for this.
- Neither making, nothing of their comparison, no record of the queue, no file of a test eye.
- `caught_nine_in_ten` was called by nobody: no word, call or sentence reads its number.
- The words proposed above were not tried on a making or a case. Each changes names or rules
  that both makings share.

## Checked here, and how

- `refute/check_quotes.py`, `refute/quotes_checked.json`: every quote of both reads searched in
  its file: 649 quotes, 527 found as they stand, 122 found once the marks of the page (bold
  stars, the mark before a line that is set off, back ticks) are taken away, none missing.
- `refute/worked.py`, `refute/worked.json`: the readers' examples worked again from FORMAT 2.2,
  2.3, 2.6 and 2.7, in exact arithmetic, by code written here.
- `refute/check_my_quotes.py`, `refute/my_quotes_checked.json`: the 35 quotes of this file.
- Read in the code, not run: `run_queue.py` (the cuts, `trained_again`, `plan`,
  `steps_of_the_three_seeds`, step 11, `main`), `places.READINGS`, `freeze.gathered`.
- Listed from the answers by construction (52 at 13:40 UTC, 63 at 13:50 UTC): the words, the
  calls, the two readings and the five-seed words. Nothing of them was worked again here.
- Full result: `reading/read_of_the_format/refute.json`.
