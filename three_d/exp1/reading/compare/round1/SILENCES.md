# Where the texts did not decide: the comparison of the two makings, round 1

The texts are the protocol of experiment 3D-1 (version 2), addendum 1 and addendum 2. The tie
rule is that of addendum 2 (its head): the harder reading, by which a pass of S1, S2, S3, S4,
S4-K or S5 and the words "shortcut" and "anatomy" are harder to earn; where two readings give
"fail" and "not decided", the word is "not decided" and both are given. Part 1 has the places
where the two makings read differently, with the harder reading. Part 2 has the places that
both read alike. Part 3 has what this comparison itself had to choose. Amendment A26 of the
coordinator (`COORDINATOR.md`, 13:55 UTC) was written while this round ran; where it decides
a place, the entry says so.

## Part 1. Where the two makings read differently

1. **A word of the reading under the guard "trained out"** (protocol, section 5, guard 1: "no
   word from arms that were not"; section 6: "is given no word"). The keys
   `extra.wiring` and `extra.depth` of S4-K and `extra.word_with_thresholds_from_eye_6006` of
   S4. (a) They keep the word that the differences give (making B, its `SILENCES.md`, B.4).
   (b) They carry the guard's word (making A, its A1). Harder: (b). With (a) a row that is
   given no word shows "pass" in a key that `FORMAT.md` calls a word. Case
   `guard_not_checked_N`. Not in A26.
2. **Seeds 3 and 4 where a cut took seeds 1 and 2 of an arm and the queue trained the arm
   again** (addendum 1, A.15, point 3; `FORMAT.md`, 2.7: "no arm of the row was cut and every
   arm has seeds 0, 1 and 2"). With cut 6 and N not trained out, N has three seeds at 4,000
   steps. (a) The runs that stand decide: the row may call (making A, its A11). (b) The
   number of the cut decides: the row calls none (making B, its A.11 (d)). Harder: (b), fewer
   second tries; and `run_queue.arms_of_step_11` refuses step 11 for such a row. Case
   `cut_6_N_trained_again_no_seeds`. A record that the queue can write. Not in A26.
3. **A record that the harness does not write** (no `scores.json`; no cut from 0 to 6). (a)
   Each file is read as holding nothing, and the rows get the words that follow: "not
   decided" without scores, the words of no cut without `test_eyes_begun.json` (making A, its
   A5). (b) Every row is given no word (making B, its A.20). Harder: (b): a "not decided" of
   S1 lets a signal volume be written. Decided by A26, point 12, the same way, with the form
   of such a row: two keys, `word` null and `not_read_because` with one of three sentences.
   Neither making has that form yet. No made-up case: `make_records.py` writes every file.
4. **The digest of the helper** (protocol, 12.8; addendum 2, section 4, point 1). (a) What
   stands at `protocol/power_of_the_rule.py` is called (making B). (b) Its SHA-256 is held
   first, and another file gives null for every `caught_nine_in_ten` (making A, its A4). The
   tie rule does not choose; no word depends on it. No sentence asks (b), and with it the
   report would lose what a "no" is worth with exit code 0. Asked of A: take it out. Asked of
   the last stage: name the helper in `harness/reading.sha256`, where the harness computes
   its digest again before it runs a making. Not in A26.
5. **The recall of a rule beside a difference without seeds** (`FORMAT.md`, 2.3: "a rule:
   its one number"). (a) The rule's number (making A, its A10). (b) Null (making B, its B.7).
   The tie rule does not choose; no word depends on it; it arises only where runs of R or H
   are missing, which no cut does. Asked of B: the letter of 2.3. Not in A26.

## Part 2. Where both read alike: is it the harder reading

The twenty places of `reading/records/SILENCES.md` are taken by both makings as that file
has them. Held against the tie rule:

- 3 (a score that is no number in one seed: no test holds), 4 and 5 ("within" without the
  ends, by the size of the mean plus 2 sd), 9 (S2 where H is no ceiling), 10 (the fail of S5
  in both forms of K2), 11 (when seeds are called: the row's own differences, half the
  margin of "counts", a difference that counts with either sign or stays is decided, no call
  where an arm was cut), 16 (the guard holds for the whole row S4-K): each is the harder
  reading, or "not decided" before "fail" with the other word given.
- 12 (an arm that a cut took whole is no arm of the row for the guard): not the tie rule
  but the text: addendum 1, A.9, "A fail stands without X".
- 1, 2, 6, 7, 8, 13, 14, 15, 17, 18, 19, 20: the tie rule does not choose, or no word
  depends on the place. A26 has since decided 8 and 14 otherwise (its points 8 and 9): that
  is for the next round.
- S4-K on five seeds (making B, A.16; making A does the same): the whole row is read on
  five seeds where it was called and trained. A pass of a half can be lost and cannot be
  won: the harder of the two. A26, point 2, has since decided it half by half; no made-up
  case holds S4-K on five seeds after a call yet.
- A word in `trained_out.json` that is none of the three, or no entry: "trained out: not
  checked" in both. Harder.
- Every arm of the row has to be trained out at 4,000 steps where the row is read there:
  both. Harder.

One place both read alike, and it is **not** the harder reading:

- **A row after a cut of seeds, where the queue trained the arm again** (protocol, section
  6: "seeds 1 and 2 of Z (S3 is then 'not decided'); seeds 1 and 2 of N (S4 likewise)";
  protocol, 4.2: "both of its arms are trained with 4,000 steps on three seeds, once, the
  rule of section 5 is applied to those"). With cut 6 and N not trained out the queue
  trains three seeds of N with 4,000 steps (`run_queue.plan`, step 7b). (a) Section 6 is a
  rule: the word of S4 is "not decided" whatever is trained later. (b) Section 6 says what
  follows from one seed; with three seeds at 4,000 steps the row can earn any word. Both
  makings took (b): on `cut_6_N_trained_again_no_seeds` with R less N made to count at
  4,000 steps (in memory, `outside.json`) both give S4 "pass", and "wiring: pass", with the
  sentence `seeds_1_and_2_of_N_were_cut` beside it. Harder: (a); where (b) gives "fail",
  the word is "not decided" and both are given. Neither `FORMAT.md` nor A26 speaks of it.
  Nothing was built or asked to be built: it stands in both lists as an open point and in
  the result for the coordinator, because the form of the other word is the format's.

## Part 3. What this comparison chose

1. **When a planted fault is noticed.** The task has "change a word or a number on at least
   one made-up case". Taken: the changed making gives, on at least one case, another word,
   truth value, list or number than the making as it stands, by the rule of the harness.
   Whether the answer by construction of a case notices it too is written beside
   (`faults.json`, `cases_where_the_answer_by_construction_notices`). The answers list no
   sentences, so a fault that changes a sentence alone is noticed by the other making only.
2. **The answers of the new cases.** Each word was set by hand from the sentences named in
   its `why`. Where a sentence can be read two ways the harder reading was taken: in
   `guard_not_checked_N` (part 1, place 1), `cut_6_N_trained_again_no_seeds` (part 1, place
   2), `S4K_depth_hurts_in_one_form` (a difference that counts at -0.02 is decided and calls
   no seeds, whatever its spread: `records/SILENCES.md`, 11 (c)) and
   `guard_not_checked_Z_sentences` (`FORMAT.md`, 2.9: a word of the guard carries only the
   sentences that are said always and the last six).
3. **How the makings were run.** In memory, from copies of the two files, on the texts of
   the files of each made-up runs directory (made anew by `make_records.py`, each with the
   digest that the records hold), with `caught_nine_in_ten` called as it stands once for
   each distinct (spread, margin, n). And as the harness runs a making (a process of its
   own, started in the folder of the file, at nice 15 with two threads), from the same
   copies: `as_the_harness.json` says for which cases, and that the two ways gave the same.
4. **A fault that cannot change any output.** "Every d_i is above 0" (protocol, section 5,
   "counts") follows from "the mean is above twice the standard deviation" for up to five
   seeds: no d_i lies further from the mean than (n - 1) / sqrt(n) standard deviations
   (1.155 for three seeds, 1.789 for five). So turning that comparison loose is no fault.
   The like holds for "every d_i is at or below b", which follows from "the mean plus twice
   the standard deviation is at or below b": turned strict it changes a word only where
   every d_i is exactly b (the case `edge_d_at_b`).
