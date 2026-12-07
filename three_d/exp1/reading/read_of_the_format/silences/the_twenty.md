# The twenty listed silences, one by one

Held against the three fixed texts (protocol version 2, addendum 1, addendum 2) and
against `records/FORMAT.md`, part 2. Every sentence in quotation marks was searched in
its file before it was written here (`quotes.py`). Every example is made up by hand;
no score of any method was made, printed or read. The arithmetic of the examples
stands in `examples.json`.

The tie rule (addendum 2, head, 'How a choice was made'): "The tie rule: where two readings are equally the text's, the harder one is taken. **Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1. Where two readings give "fail" and "not decided", the word is "not decided" and the report gives both.**"

For each place: (a) is the text silent or two-way there; (b) which reading is the
harder on an example, and whether the reading taken matches; (c) whether a word, a
call of seeds 3 and 4 or a sentence depends on it; (d) a third reading.

## 1. Which scorer a reading reads

The file:
- SILENCES, 1: "the freeze has held the two to 1e-6. The tie rule does not choose."
- FORMAT, 1.1: "A reading reads the harness's scorer (`scores.json`), not the second scorer's file (SILENCES 1)."

The texts:
- protocol, section 6: "Every score that a test of section 5 reads is computed by the harness and again by a second scorer that shares no code with it and reads only the saved answers and the truth files; the two must agree to 1e-6."
- addendum 2, section 2: "The two scorers disagree when, in any volume, a score that a test reads differs by more than 1e-6"

(a) Silent. The texts have both scorers compute every score that a test reads and hold them to 1e-6; no sentence says which file the reading reads. The harness README, which is no fixed text, names scores.json.

(b) Example. S4, R-N.L.all. By the harness the three d_i are 0.0200004, by the second scorer 0.0199996 (the two agree to 1e-6). R-N.U.all is 0.03, 0.00, -0.03 by both. Harness: mean 0.0200004 is above 0.02, sd 0, counts: S4 pass. Second scorer: mean 0.0199996 is not above 0.02: no pass; U is not within: S4 not decided. The harder: Neither file is the harder one as a rule: which scorer lies on the far side of an edge changes from case to case. The harder reading is a third one (below). Does the reading taken match? The file says 'The tie rule does not choose'. On the example a word depends on the choice, and there the tie rule does choose (no pass). The file is wrong in that sentence; the choice of scores.json is neither the harder nor the easier.

(c) Yes: the example above (pass against not decided). Only where a number lies within the 1e-6 of the two scorers of an edge.

(d) A third reading: A test holds only where it holds by both scorers' numbers. It is harder for every word. It needs the run means made again from scores_second.json, which is keyed by directory and volume and has no score without a threshold.

Verdict: A silence; the reading taken is workable; the sentence 'the tie rule does not choose' is to be replaced (finding 11).

## 2. The arithmetic at an edge

The file:
- SILENCES, 2: "The tie rule does not choose; (a) is no reading of the sentence, because its answer changes with the order of a sum."
- FORMAT, 2.2: "A score is the decimal number that the file holds: `Fraction(repr(x))` of the float that `json.loads` gives."

The texts:
- protocol, section 5: "**Counts at +m**: every d_i is above 0, the mean is above m, and the mean is above twice the standard deviation. "Counts at -m" is the same with the signs turned."
- protocol, section 5: "**Stays at or below b**: every d_i is at or below b, and the mean plus twice the standard deviation is at or below b. "Within b of 0": every d_i lies between -b and +b, and the size of the mean plus twice the standard deviation is at or below b."

(a) Silent. Section 5 says 'above' and 'at or below' and nothing of how a number is held.

(b) Example. S4, L.all of R is 0.63 and of N 0.61 in three seeds; U does not count. (a) binary floats: each d_i is 0.020000000000000018, the mean is above 0.02, sd 0: counts, S4 pass. (b) exact decimals: the mean is 0.02, not above 0.02: no pass (examples.json, 'silence 2'). With 0.82 and 0.80 the float difference is 0.019999999999999907 and both say 'not above'. The harder: On the example (b) is the harder. On another tie (a) can be: neither is the harder as a rule. Does the reading taken match? The reading taken, (b), is the harder on the example. The file's sentence 'The tie rule does not choose' holds only as 'neither is always the harder'; a word does depend on the choice at an exact tie.

(c) Yes, at an exact tie only (the example). On a real record a mean exactly at 0.02 or 0.05 to sixteen digits is not to be expected; in a made-up record it is planted.

(d) A third reading: (c) Exact arithmetic on the binary value of each float (Fraction(x), not Fraction(repr(x))): the number the harness held. It has one answer on every machine too. On the example it says 'above', as (a).

Verdict: A silence; (b) may stand; the third reading is to be listed (finding 12).

## 3. A score that is no number in one seed

The file:
- SILENCES, 3: "Taken: (b), the harder one: no pass, and "not decided" before "fail". The word by (a) is not computed by the makings; the comparison shows the `null`."
- FORMAT, 2.2: "**A seed whose score is no number gives the d_i `null`; then `mean` and `sd` are `null` and every test of the comparison is `false`** (SILENCES 3)."

The texts:
- protocol, 12.7: "The tests of section 5 take three (or five) runs of an arm."
- protocol, section 5: "For two arms and a score, d_i is the score of seed i of the first less the score of seed i of the second (against a rule: less the rule's score). With n seeds, mean and standard deviation (n - 1) of the d_i:"
- addendum 2, 1.5: "A score of a volume whose counts are all 0 is no number. It is left out of the mean over the volumes, and the report says in how many volumes that happened."

(a) Not silent. 12.7 has the tests take three (or five) runs of an arm. With one seed's score missing a comparison has two d_i; reading (a) would run the tests on two. Addendum 2, 1.5, speaks of volumes, as the file says.

(b) Example. S4, R-N.L.all: d = 0.03, no number, 0.04. (a): two d_i, mean 0.035, sd 0.007071: counts at +0.02, S4 pass. (b): no test holds: no pass. The harder: (b): no pass on two seeds. Does the reading taken match? Yes, (b) is taken, and it is what 12.7 says.

(c) The file claims no such thing here. By the tie rule's second sentence a 'fail' by (a) against a 'not decided' by (b) would have to be given both; since (a) is no reading of 12.7, nothing is left out.

(d) A third reading: The whole row has no word where one of its scores is no number in a seed. Harder still; no sentence asks it.

Verdict: A silence that is none (finding 13). The same sentence of 12.7 decides finding 4.

## 4. 'Every d_i lies between -b and +b'

The file:
- SILENCES, 4: "Taken: without. Fail against not decided: `two_readings`, place `within_ends`."

The texts:
- protocol, section 5: "**Stays at or below b**: every d_i is at or below b, and the mean plus twice the standard deviation is at or below b. "Within b of 0": every d_i lies between -b and +b, and the size of the mean plus twice the standard deviation is at or below b."
- protocol, section 5, row S4, fail: "both within 0.02 of 0: the eye model is not needed to find lumen, as in 2D"

(a) Two-way. 'Stays' says 'at or below'; 'within' says 'lies between' and no more.

(b) Example. S4, R-N.L.all: d = 0.02, 0.02, 0.02; R-N.U.all: d = 0.001, 0.002, 0.003. With the ends L is within (|mean| + 2 sd = 0.02) and S4 fails; without them L is not within and S4 is not decided. The harder: No hoped-for word is at stake (fail against not decided): the second sentence of the tie rule gives 'not decided' and both words. Does the reading taken match? Yes: 'not decided', and the other word under the place within_ends.

(c) It cannot call seeds: 'within' by either reading needs sd at or below 0.01, and a call needs sd above 0.01.

(d) A third reading: None that is a reading of 'between'.

Verdict: A silence, taken as the tie rule asks. For S2x the other reading is not given (finding 8).

## 5. 'The size of the mean plus twice the standard deviation'

The file:
- SILENCES, 5: "Taken: |mean| + 2 sd. Place `within_size`."

The texts:
- protocol, section 5: "**Stays at or below b**: every d_i is at or below b, and the mean plus twice the standard deviation is at or below b. "Within b of 0": every d_i lies between -b and +b, and the size of the mean plus twice the standard deviation is at or below b."

(a) Two-way: the size of the mean, plus 2 sd; or the size of (mean plus 2 sd).

(b) Example. R-N.L.all: d = -0.019, -0.010, -0.001: mean -0.01, sd 0.009. |mean| + 2 sd = 0.028: not within. |mean + 2 sd| = 0.008: within. With U within: fail against not decided. The harder: The second sentence of the tie rule: 'not decided', both words given. Does the reading taken match? On three seeds, yes. But the 'not decided' that the format takes can call seeds 3 and 4 and end as a pass, where the other reading has a fail that stands (finding 1).

(c) Yes, and more than the file says: whether seeds 3 and 4 are called, and through them a pass of S4.

(d) A third reading: None: mean + 2 sd at or below b and mean - 2 sd at or above -b is the reading taken.

Verdict: A silence, taken as the second sentence asks on three seeds and the easier way in what follows (finding 1).

## 6. What a 'no' would have caught

The file:
- SILENCES, 6: "Given: beside every comparison that does not count at +m, which holds all three. The tie rule does not choose; no word depends on it."
- FORMAT, 2.3, COMPARISON, `caught_nine_in_ten`: "`caught_nine_in_ten(sd, m, n)` where `counts_at_plus_margin` is false and `sd` is a number; else `null`."

The texts:
- protocol, section 5, 'What a "no" is worth': "Beside every "stays at or below", every "within" and every "not decided" the report prints the smallest true difference that the test "counts" would have caught nine times in ten at the spread that was measured."

(a) (a) is no silence: the sentence names 'the test "counts"', so the margin is that of 'counts'. (b) The format gives the number beside every comparison that does not count at +m: that holds every 'stays', 'within' and 'not decided', and also a difference that counts at -m, which the sentence does not ask.

(b) Example. None could be built on which a word, a call or a sentence depends: the number enters no test and no sentence name. The harder: The tie rule does not apply. Does the reading taken match? Yes.

(c) No. Held: caught_nine_in_ten is read by no rule of 2.6, 2.7 or 2.9.

(d) A third reading: None needed.

Verdict: (a) is a silence that is none (finding 15); (b) is as the text and a little more.

## 7. 'If the rows disagree in sign'

The file:
- SILENCES, 7: "a mean of exactly 0 disagrees with nothing. No word depends on it."

The texts:
- protocol, section 5, below the table: "elsewhere it reads the row "all", and if the rows disagree in sign the report says so in the same sentence as the reading."

(a) Silent on what has a sign.

(b) Example. R-N.L.all with row means all = 0, wide = +0.03, capillary = -0.02: wide and capillary disagree in sign; by the format (the row 'all' against the two others, 0 disagrees with nothing) nothing is said. The harder: No hoped-for word: the tie rule does not choose. Does the reading taken match? Nothing to match.

(c) No word and no call. The sentence rows_disagree_in_sign is the matter itself.

(d) A third reading: The rows 'wide' and 'capillary' against each other; or the sign of each seed's d_i.

Verdict: A silence; as taken it is a reading of the text. The coordinator may want 'wide against capillary' said as well.

## 8. 2D-P where it is not trained out

The file:
- SILENCES, 8: "Taken: always 2,000 steps. No word depends on it."
- FORMAT, 2.4, below the table: "A comparison with 2D-P reads the runs of 2,000 steps on both sides, whatever `read_at_steps` is, on seeds 0, 1, 2 only (SILENCES 8)."

The texts:
- addendum 1, A.10, point 1: "Beside both, with no rule reading them: the same differences against 2D-P on the pictures of the twelve main test scans, and R on its four own-family test volumes (eyes 6007 and 6008, q = 0 and 1) less 2D-P on the pictures of the same four scans. Where a sign against 2D-P differs from the sign against 2D-V, the report says so in the sentence of the reading, with the words "2D-P was tested in the physics it was taught in"."
- addendum 1, A.10, point 3: "Both sides are held to 'trained out' (4.2), so a difference is not how far each has come; the report says the 4.5 beside S5 and S4-K."
- protocol, 4.2: "This is asked of R, H, N, Z, X, 2D-V and 2D-P."

(a) Silent on the steps. But A.10 has 'the same differences against 2D-P', and holds both sides to 'trained out'.

(b) Example. R is not trained out at 2,000 steps, so S5 is read at 4,000. K2: R (4,000) less 2D-V (4,000) = +0.03, +0.03, +0.03. R (2,000) less 2D-P (2,000) = -0.01, -0.01, -0.01. R (4,000) less 2D-P (2,000) = +0.02, +0.02, +0.02. Format: the sign against 2D-P differs, the sentence '2D-P was tested in the physics it was taught in' is attached. With R as the row reads it: the signs are the same, no sentence. The harder: No hoped-for word: the tie rule does not choose. Does the reading taken match? Nothing to match.

(c) No word. A sentence that is attached to the word of S4-K and of S5 does (the example). The file's 'No word depends on it' is true and says too little.

(d) A third reading: R as the row reads it; 2D-P at 4,000 steps where it was not trained out at 2,000 (the queue then trains it again by itself), else at 2,000.

Verdict: A silence; the reading taken is other than 'the same differences' (finding 10).

## 9. The fail of S2 where H is no ceiling

The file:
- SILENCES, 9: "Taken: (b), by the second sentence of the tie rule. Place `S2_fail_without_ceiling`."
- FORMAT, 2.6, S2: "`extra`: `word_of_the_score`: `{"L": w, "U": w}` with w `not read: H is no ceiling` where H is no ceiling in s, else `counts`, `stays` or `not decided` by `H-R.s.all`."

The texts:
- protocol, section 5, row S2, fail: "either counts at +0.05"
- protocol, section 5, row S2, not decided: "anything else; where H is no ceiling in a score, the word for that score is "not read: H is no ceiling""
- addendum 1, A.8: "(3) S2 is read only where H beats the best rule."

(a) Two-way. The cell 'fail' has no condition; the cell 'not decided' and addendum 1, A.8, have such a score not read.

(b) Example. L: H-rule.L.all d = 0.03, 0.04, 0.05 (mean 0.04, does not count: H is no ceiling in L); H-R.L.all d = 0.06, 0.07, 0.08 (counts at +0.05). U: a ceiling, and H less R stays. (a): fail. (b): not decided. The harder: The second sentence of the tie rule: 'not decided', both words given. Does the reading taken match? Yes: 'not decided', the other word under S2_fail_without_ceiling.

(c) A pass cannot follow from it: three d_i that count at +0.05 hold one above 0.05, so H less R cannot stay on five seeds.

(d) A third reading: None.

Verdict: A silence, taken as the tie rule asks. A score that is 'not read' can still call seeds 3 and 4 (finding 3).

## 10. The fail of S5 in K2

The file:
- SILENCES, 10: "Taken: both forms. Place `S5_fail_K2_first_form`."
- FORMAT, 2.6, S5: "fail: the three `R-2D-V.P.*` stay and both forms of K2 stay (SILENCES 10)."

The texts:
- addendum 1, A.10, point 1: "Pass: counts at +0.02 on at least one of the four (K2: in both forms). Fail: on every one of the four the difference stays at or below +0.02. Else not decided."
- protocol, section 5: "Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not. (2) The largest vessel: a difference in K counts only when it also counts with the largest run of each kind left out of each eye (3.6). (3) The rows: every reading of L and U is given for the row "all" and beside it for the rows "wide" and "capillary" with their recall; where a test names the capillary row, that row has to pass it too."

(a) Two-way. Guard (2) speaks of a difference that counts; the fail asks that 'the difference stays' and names no form.

(b) Example. The three R-2D-V.P.* stay; R-2D-V.K2 d = 0.00, 0.005, 0.01 (stays); R-2D-V.K2.without_largest d = -0.01, 0.01, 0.03 (0.03 is above 0.02: does not stay). First form: fail. Both forms: not decided. The harder: The second sentence of the tie rule: 'not decided', both words given. Does the reading taken match? On three seeds, yes. As in 5, the 'not decided' can call seeds 3 and 4 and end as a pass where the other reading has a fail that stands (finding 1).

(c) Yes: whether seeds 3 and 4 are called, and through them a pass of S5.

(d) A third reading: K2 stays in one of the two forms. Not near the words.

Verdict: A silence, taken as the second sentence asks on three seeds and the easier way in what follows (finding 1).

## 11. When seeds 3 and 4 are called

The file:
- SILENCES, 11 (a): "Taken: the row's own differences (addendum 2, section 4, settles the rate e the same way)."
- SILENCES, 11 (b): "Taken: of "counts" (the larger wherever they differ)."
- SILENCES, 11 (c): "(c) "The test is not decided" for one difference: it neither counts, with either sign, nor stays or is within."
- SILENCES, 11 (d): "(d) S4-K: a half that is not decided calls, for all three arms of the row."
- SILENCES, 11 (e): "(e) No seeds where an arm of the row was cut or lacks three seeds (the queue refuses them too), nor for a word of the guard "trained out". Every choice gives fewer second tries: harder."
- FORMAT, 2.7: "`seeds_3_and_4.called` is `true` where `word_on_three_seeds` is exactly `not decided` (S4-K: a half is `not decided`), no arm of the row was cut and every arm has seeds 0, 1 and 2, and at least one comparison marked "calls" in 2.4 (S4-K: of a half that is `not decided`) has `not_decided` true and `sd` above half its margin m (exactly: `4*variance > m*m`)."

The texts:
- addendum 1, A.15, point 3: ""if a reading comes out 'not decided' and, in at least one score that its row of the table names, the test is not decided and the standard deviation of that score's d_i is above half the margin". Added: "A reading that was decided on three seeds stands. Where an arm has five seeds for another reading, the five-seed numbers are printed beside and change no word.""
- protocol, section 5, 'Where the margins come from': "seeds 3 and 4 are trained for the two arms of that reading, once, and the same tests are applied to the five d_i. If it is still not decided, that is the result, and the report prints the mean and the spread. No margin is moved after a score is seen. No third round."
- addendum 2, section 4, point 4: "The rate e of S3 calls no seeds 3 and 4: it decides a word inside a pass, and a reading that was decided on three seeds stands (addendum 1, A.15, point 3); where seeds 3 and 4 were trained for S3, the tests on e read five d_i too. The arms of a reading, for seeds 3 and 4, are all arms that a test of its row reads: S1: R and H; S2: H and R; S3: R, Z and X; S4: R and N; S4-K: R, N and 2D-V; S5: R and 2D-V. S2x has no pass and no fail and calls none."
- addendum 1, A.9: "Seeds 3 and 4 of S3, where section 5 asks for them, are trained for R, Z and X."

(a) Silent in all five parts, but for the arms (addendum 2, section 4, point 4, gives them) and for the rate e and S2x (the same point).

(b) Example. (a) S2: H-R stays in L and in U; H-rule.L.all d = 0.03, 0.05, 0.10 (not decided, sd 0.036). Every test of the row: called, and five seeds may give the ceiling and a pass. The row's own differences: no call, 'not decided' stands. (b) S1, R-rule.U.capillary d = 0.03, 0.05, 0.07: mean 0.05 is not above 0.05, sd 0.02. Half of b (0.01): called. Half of m (0.025): not called. (c) S4, R-N.L.all d = -0.05, -0.08, -0.11: counts at -0.02, sd 0.03, U within. As a decided difference: no call. As 'neither pass nor fail of the row': called. (d) S4-K: wiring passes, depth d = 0.00, 0.02, 0.04 is not decided with sd 0.02. A half calls: called. The row calls only where both halves are not decided: not called. (e) S4-K with seeds 1 and 2 of N cut: the depth half (R, 2D-V) is not decided with sd 0.02: no call. The harder: (a), (b), (c), (e): the reading taken gives fewer second tries, so a pass is harder to earn. (d): the reading taken gives MORE second tries than the other one. Does the reading taken match? (a), (b), (c), (e) match. (d) does not: 'Every choice gives fewer second tries' is not true of it (finding 2).

(c) Each part decides whether seeds 3 and 4 are called. With an arm cut (e) no hoped-for word is in reach (S3 cannot pass without X), and the 'fail' that five seeds might give cannot be given beside, because nothing is trained.

(d) A third reading: (c) has a part that the file does not name: the format gives X less Z and the capillary rows of S1 a test 'stays' that their rows do not name, and a difference that 'stays' does not call (finding 6). Not named either: a score of S2 that is 'not read' calls (finding 3); a row that is 'fail' by the other reading of a two-way place calls (finding 1); a row whose arm R was trained again cannot be given its seeds at the steps it is read at (finding 5).

Verdict: A silence in five parts; four taken the harder way, (d) not; three parts not listed.

## 12. A cut arm and the guard 'trained out'

The file:
- SILENCES, 12: "Taken: an arm that a cut took whole is no arm of the row for the guard. Else S3 could not keep its fail."
- FORMAT, 2.5: "**The arms of a row** are those of 2.4, less the arms that a cut took whole (X from cut 3)."

The texts:
- addendum 1, A.9: "If arm X is cut, S3 cannot pass. Where R less Z counts at +0.05 the word is then 'not decided: X was cut'. A fail stands without X."
- protocol, section 6: "A reading whose arm has no twin says "trained out: not checked" and is given no word."

(a) For S3 the texts decide: addendum 1 is the later text, and 'A fail stands without X'. For S2x they decide the other way where X was cut before its twin was trained: section 6 gives a reading whose arm has no twin 'trained out: not checked'.

(b) Example. Cut 3. S3: R less Z stays in L and in U: fail, by A.9 and by the format. S2x: the format says 'no pass and no fail' with x_was_cut; section 6 says 'trained out: not checked'. The harder: No hoped-for word in S2x; for S3 the fail is the text's. Does the reading taken match? For S3 it is the text. For S2x it is other than the text (finding 14).

(c) The word of S2x, between two words that are none.

(d) A third reading: None.

Verdict: No silence for S3; S2x is other than section 6, with nothing at stake.

## 13. Where 'the held family leaves nothing to learn' is said

The file:
- SILENCES, 13: "Taken: wherever it holds. No word depends on it."

The texts:
- protocol, section 5, row S1, not decided: "Where the row "all" of a score stays at or below +0.02 and H does not count there, the report says "the held family leaves nothing to learn in this score""

(a) Two-way in a small thing: the sentence stands in the cell 'not decided', and its own condition is per score.

(b) Example. S1 fails in L (R-rule.L.all stays, H counts); in U R-rule.U.all stays and H does not count. Taken: 'nothing to learn in U' is said beside the fail. The narrow reading: not said, the word is not 'not decided'. The harder: No hoped-for word. Does the reading taken match? Nothing to match.

(c) No word and no call. Only the sentence itself.

(d) A third reading: None.

Verdict: A silence without weight; as taken.

## 14. 'N counts above R'

The file:
- SILENCES, 14: "At which margin: taken as S4's own, R less N counts at -0.02, in L or in U, and said where S4 is not decided."

The texts:
- protocol, section 5, row S4, not decided: "anything else; if N counts above R, the report says that tubes teach more"
- protocol, section 5: "**Counts at +m**: every d_i is above 0, the mean is above m, and the mean is above twice the standard deviation. "Counts at -m" is the same with the signs turned."

(a) Silent on the margin.

(b) Example. R-N.L.all d = -0.010, -0.012, -0.014 (mean -0.012, sd 0.002). At S4's margin: -0.012 is not below -0.02, nothing is said. At +0 (every d_i of N less R above 0, the mean above twice the sd): 'tubes teach more' is said. The harder: 'Tubes teach more' is no word the project hopes for; the tie rule names it nowhere and does not choose. The margin 0 would say the sentence more often. Does the reading taken match? Nothing to match.

(c) No word and no call (a difference that counts at -0.02 is not within either way).

(d) A third reading: At +0, as the tests on e. And: said also beside a pass (L counts at +0.02, U counts at -0.02); the format says it only where S4 is not decided, which is the cell the sentence stands in.

Verdict: A silence; the coordinator chooses the margin. As taken it is a reading of the cell.

## 15. 'Holds with the first thresholds and not with the second'

The file:
- SILENCES, 15: "Taken: the word with N's own thresholds is pass or fail, and the word with those of eye 6006 is another."

The texts:
- protocol, 4.2: "If a reading of R against N holds with the first thresholds and not with the second, the report says in the same sentence that it depends on where the threshold was set."

(a) Silent on what 'holds' is.

(b) Example. S4 with N's own thresholds: fail (both within). With those of eye 6006: not decided. Taken: the sentence is said. 'Holds' as 'passes': not said. The harder: No hoped-for word is earned by the sentence. Does the reading taken match? Nothing to match.

(c) No word and no call.

(d) A third reading: 'Holds' is a pass only.

Verdict: A silence without weight; as taken it says the sentence more often, which is the careful side.

## 16. The halves of S4-K and the guards

The file:
- SILENCES, 16: "The guard "trained out" and the steps hold for the row (the queue trains all three arms again). A cut of N's seeds leaves the wiring half "not decided" (one d_i has no standard deviation) and the depth half as it reads."
- FORMAT, 2.6, S4-K: "`word` is `wiring: <w>; depth: <w>`."

The texts:
- addendum 2, section 4, point 4: "The rate e of S3 calls no seeds 3 and 4: it decides a word inside a pass, and a reading that was decided on three seeds stands (addendum 1, A.15, point 3); where seeds 3 and 4 were trained for S3, the tests on e read five d_i too. The arms of a reading, for seeds 3 and 4, are all arms that a test of its row reads: S1: R and H; S2: H and R; S3: R, Z and X; S4: R and N; S4-K: R, N and 2D-V; S5: R and 2D-V. S2x has no pass and no fail and calls none."
- protocol, 4.2: "Where an arm of a reading is not trained out, the reading is not given a word from the runs of 2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once, the rule of section 5 is applied to those, and the report gives both sets of numbers."
- protocol, section 6: "Cut first if time runs out, in this order: the own-family test volumes; 2D-P; arm X (it has no pass or fail); seeds 1 and 2 of Z (S3 is then "not decided"); seeds 1 and 2 of N (S4 likewise)."

(a) Two-way. 4.2 gives a reading no word from the runs of 2,000 steps where an arm of it is not trained out, and speaks of 'both of its arms'; whether the two halves of S4-K are one reading or two for this guard, no sentence says. Addendum 2, section 4, point 4, names R, N and 2D-V as the arms of the reading S4-K, but 'for seeds 3 and 4'. The second half of the entry is arithmetic: one d_i has no standard deviation.

(b) Example. 2D-V is not trained out at 2,000 steps, and not at 4,000 either; R and N are trained out. By the row: 'not decided: not trained out' for both halves. By the half: the wiring half (R, N) keeps the word of its runs of 2,000 steps, say 'wiring: pass'. The harder: By the row: the wiring half has no word. Does the reading taken match? Yes, the row is taken. Where 2D-V is trained out at 4,000 steps the two readings read the wiring half at two numbers of steps; neither is the harder then, and both sets of numbers are given (comparisons_at_2000_steps).

(c) The word of the wiring half depends on it; the file does not say otherwise.

(d) A third reading: None.

Verdict: A silence, taken the harder way. For the call the format goes by the half and for the word on five seeds by the row again; the file treats neither (finding 2).

## 17. Seeds 1 and 2 of Z cut, and X cut

The file:
- SILENCES, 17: "With one seed of Z, R less Z cannot count: the word is "not decided", not "not decided: X was cut"."

The texts:
- protocol, section 6: "Cut first if time runs out, in this order: the own-family test volumes; 2D-P; arm X (it has no pass or fail); seeds 1 and 2 of Z (S3 is then "not decided"); seeds 1 and 2 of N (S4 likewise)."
- addendum 1, A.9: "If arm X is cut, S3 cannot pass. Where R less Z counts at +0.05 the word is then 'not decided: X was cut'. A fail stands without X."

(a) Not silent: with one seed there is no standard deviation, so R less Z cannot count, and section 6 has S3 'not decided' then.

(b) Example. Cut 5: R-Z.L.all has one d_i, +0.20. It cannot count: 'not decided', and A.9's 'where R less Z counts' does not arise. The harder: Not a tie. Does the reading taken match? It is the text.

(c) No.

(d) A third reading: None.

Verdict: A silence that is none (finding 15).

## 18. Five-seed numbers 'printed beside'

The file:
- SILENCES, 18: "Given: for a row all of whose arms have seeds 3 and 4. A five-seed number of one arm alone is left to the report."
- FORMAT, 1.7, point 5: "five-seed numbers are given where every arm of a row has seeds 3 and 4 (part 2.7)."

The texts:
- addendum 1, A.15, point 3: ""if a reading comes out 'not decided' and, in at least one score that its row of the table names, the test is not decided and the standard deviation of that score's d_i is above half the margin". Added: "A reading that was decided on three seeds stands. Where an arm has five seeds for another reading, the five-seed numbers are printed beside and change no word.""
- addendum 2, section 4, point 1: "Each gives for every row of the table the d_i, their mean and standard deviation, the outcome of every test, the guards, the word, whether seeds 3 and 4 are called, and what a "no" would have caught."

(a) The sentence asks the report ('printed beside'), for an arm. What a making gives is d_i of a row.

(b) Example. S4 called, so R has five seeds; H has three. S1's R less the best rule needs R alone and has five d_i; the format gives none of them, because H lacks seeds 3 and 4. The harder: The numbers 'change no word'. Does the reading taken match? Nothing to match.

(c) No, by the sentence itself.

(d) A third reading: A comparison against a rule is given on five seeds wherever its one arm has them.

Verdict: For the report: it takes the runs of seeds 3 and 4 from scores_step_11.json.

## 19. The sign against 2D-P

The file:
- SILENCES, 19: "Taken: the sign of the mean of the d_i; said where both means are numbers and one is above 0, the other below."

The texts:
- addendum 1, A.10, point 1: "Beside both, with no rule reading them: the same differences against 2D-P on the pictures of the twelve main test scans, and R on its four own-family test volumes (eyes 6007 and 6008, q = 0 and 1) less 2D-P on the pictures of the same four scans. Where a sign against 2D-P differs from the sign against 2D-V, the report says so in the sentence of the reading, with the words "2D-P was tested in the physics it was taught in"."

(a) Silent on what has the sign.

(b) Example. R-2D-V.K2 mean +0.03; R-2D-P.K2 mean +0.01; R in its own family less 2D-P on the four pictures: mean -0.02. Taken (the twelve main scans alone): nothing is said. With the own-family difference as 'a sign against 2D-P' too: said. The harder: No hoped-for word. Does the reading taken match? Nothing to match.

(c) No word and no call; the sentence itself.

(d) A third reading: The own-family difference counts as a sign against 2D-P as well; or the sign of each d_i.

Verdict: A silence without weight; the third reading is to be named.

## 20. The rate e where the pass was earned in L and in U

The file:
- SILENCES, 20: "Not silent: U is needed whenever U is among the scores of the pass."

The texts:
- addendum 2, 6.3: "The word "shortcut" needs the tests on e (e of Z less e of X counts at +0, and e of Z less e of R counts at +0) on the L marks in every case, and on the U marks as well where the pass was earned in U."

(a) Not silent, as the file says.

(b) Example. The pass holds in L and in U; Z-X.e.L and Z-R.e.L count, Z-X.e.U does not: no 'shortcut'. The harder: Not a tie. Does the reading taken match? It is the text.

(c) No.

(d) A third reading: None.

Verdict: As the text.
