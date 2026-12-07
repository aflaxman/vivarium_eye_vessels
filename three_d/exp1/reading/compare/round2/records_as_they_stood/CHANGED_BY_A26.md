# What amendment A26 changed in the records

Amendment A26 of the coordinator (`three_d/exp1/COORDINATOR.md`, written 13:55 UTC and
continued 14:20 UTC, 5 December 2026) decided the silences of the format of the reading and
what its readers and the first comparison of the two makings had found. This file lists every
place of the records that changed by it, old and new, the cases that changed and the cases
that are new. It is written for the two makers and for whoever compares the makings. Where a
word of `FORMAT.md` as amended and A26 differ, A26 holds.

The records as they stood before are in `three_d/exp1/reading/records_before_A26/` (75 files,
the same bytes as before). No score existed when this was written: every number of a case is
planted by hand.

## In short

- `FORMAT.md`: 28 places changed (part 1). Seven names of sentences are new, and their place in
  the order of 2.9 is given at the end of part 1. The sentence
  `seeds_3_and_4_cannot_be_trained_at_the_steps_of_the_row` was not taken (A26, point 5) and
  stands nowhere.
- `SILENCES.md`: every one of the twenty places says what A26 decided; the reading taken
  changed in 8 (2D-P is held against R as the row reads it) and 14 ("tubes teach more" beside
  a pass too), and 11 has a new part (f). Thirteen places are new, 21 to 33 (part 2).
- The cases: 65 before, 93 now. Every one of the 65 has the digest it had. One answer by
  construction changed: `cut_6_N_trained_again_no_seeds` (part 3.2). 28 cases are new
  (part 3.4).
- Part 4 lists the places where A26 does not speak and the keeper of the records had to
  choose. Both makers read them as this file has them; the coordinator may overrule each.

### What a making gives now that it did not give before

By the point of A26:

1. (1) `seeds_3_and_4.called` is `false` where the row is `fail` on three seeds by another
   reading of a place of 2.8, by one place or by `within_ends` and `within_size` together.
   `two_readings` holds `{"place": "within_ends+within_size", "word": "fail"}` where neither
   of the two alone changes the word and both together do.
2. (2) S4-K, called and trained: the half that called takes its word from five seeds; a half
   that did not call keeps its word of three seeds only where five seeds give the same word,
   else it is `not decided`. `word_on_three_seeds` and `word_on_five_seeds` show the words of
   2.6 on those seeds; `word` joins the halves; `extra.wiring` and `extra.depth` are the two
   words that `word` joins. New sentence
   `S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds`.
3. (3) S2: `H-R.s.all` calls only where H is a ceiling in s on seeds 0, 1 and 2.
4. (4) Every test of a comparison is `false` and `caught_nine_in_ten` is `null` unless the
   comparison has three d_i that are numbers on three seeds, or five on five. `mean` from one
   d_i on, `sd` from two on.
5. (5) Nothing new in a making: a row has five seeds only where every arm has seeds 3 and 4 at
   `read_at_steps`; runs of other steps are never read as the row's. Three cases hold it.
6. (8) `tubes_teach_more` is `true` wherever `counts_at_minus_margin` holds in `R-N.L.all` or
   `R-N.U.all`, whatever the word, and the sentence `S4.tubes_teach_more` goes with it (not
   under a word of the guard: 2.9, last paragraph).
7. (9) A comparison with 2D-P reads R at `read_at_steps` and 2D-P at 4,000 steps where
   `trained_out.json` has `not trained out` for 2D-P in `at_2000`, else at 2,000; the same in
   `R.own_family-2D-P.*`. In `comparisons_at_2000_steps` R is read at 2,000 steps and 2D-P as
   in `comparisons`. `trained_out` of S4-K and S5 has the entry `2D-P` after the arms. New
   sentence `2D-P_is_not_trained_out`.
8. (11) New sentences `S4-K.wiring.words_by_the_gate`, `S5.on_about_32_vessels_of_two_eyes`,
   `U.what_it_is_made_of_and_the_share_of_each_band`, `S2.rules_were_set_in_the_held_family`,
   `S3.X_less_Z_counts.X_was_taught_a_hard_physics`. `extra` of S5 ends with `runs` and
   `largest_run_share`, as S4-K has them.
9. (12) A row that cannot be read has exactly the keys `word` (`null`) and `not_read_because`
   (2.11).
10. (13) From cut 5 the word of S3 is `not decided`; from cut 6 also the word of S4, its
    `word_with_thresholds_from_eye_6006` and the wiring half of S4-K, whatever runs stand.
    Such a row calls no seeds and its `two_readings` is `[]`.
11. (14) Under a word of the guard that word stands in `word`, `word_on_three_seeds`,
    `word_on_five_seeds` (where the row has five seeds; else `null`), `extra.wiring`,
    `extra.depth` and `extra.word_with_thresholds_from_eye_6006`.
12. (15) A making holds no digest of `protocol/power_of_the_rule.py`; the helper is named in
    `harness/reading.sha256`.
13. (16) The recall of a rule beside a difference without seeds is the rule's one number.
    `not_decided` of a comparison on which no test can be made is `true`; its
    `stays_at_or_below_bound` and `within_bound_of_0` are `false`, `null` where `bound` is
    `null`.

Points 6, 7 and 10 of A26 change no key of a making: they are words of `SILENCES.md` and
duties of the report (the comparisons at an edge; the other reading of "within" for S2x).

## 1. FORMAT.md: every place that changed

Each place: the point of A26, where it stands, the old text and the new text, both
word for word (a place may show a few words before and after what changed).

### 1.1 A26 (how it is brought in): the head

Old:

    `make_records.py CASE OUT`; `cases.json` says what each case plants.

New:

    `make_records.py CASE OUT`; `cases.json` says what each case plants.

    Amended on 5 December 2026 by amendment A26 of the coordinator (`three_d/exp1/COORDINATOR.md`,
    13:55 and 14:20 UTC); `CHANGED_BY_A26.md` lists every change. Where a word of this file and
    A26 differ, A26 holds.

### 1.2 A26 (11 (d1)): 1.7, item 1

Old:

    A making does not read it and attaches the sentence
       `S4.words_by_the_gate`; the report takes the word and the percentage from the gate's file.

New:

    A making does not read it and attaches the
       sentences `S4.words_by_the_gate` and `S4-K.wiring.words_by_the_gate`; the report takes the
       word and the percentage from the gate's file.

### 1.3 A26 (5 (b1), 11 (d3, d7)): 1.7, new items 6, 7 and 8

Old:

       given where every arm of a row has seeds 3 and 4 (part 2.7).

New:

       given where every arm of a row has seeds 3 and 4 (part 2.7).
    6. **Seeds 3 and 4 of an arm that was trained again for another row.** A making reads seeds 3
       and 4 at the steps of the row and never runs of other steps. Whether the queue made them at
       those steps is the queue's (COORDINATOR.md, A26, point 5): the report says for every row
       that called whether its seeds were trained at its steps.
    7. **The share of each band of U** (addendum 1, A.13) is the report's, from
       `U.10_15.positives`, `U.15_25.positives` and `U.25_up.positives` of `scores.json`; the
       makings do not give it.
    8. **For the report alone**: the two parts of e, e itself and the old share for Z, X and R; U
       in bands; the prior by sample beside the rules; the reference of K (every voxel of the
       commoner kind); the time of a cut. All stand in `scores.json` and `cut.json`.

### 1.4 A26 (15): 2.1, the helper

Old:

    (`<its file>/../../../protocol/power_of_the_rule.py`) and calls `caught_nine_in_ten`; it does
    not copy it.

New:

    (`<its file>/../../../protocol/power_of_the_rule.py`) and calls `caught_nine_in_ten`; it does
    not copy it. The helper is named in `harness/reading.sha256` with its SHA-256, so the harness
    computes its digest again before it runs a making; a making calls the helper as it stands and
    holds no digest of its own.

### 1.5 A26 (12): 2.1, the rows

Old:

    `S4-K`, `S5`, in this order, each a ROW (2.3). The harness holds

New:

    `S4-K`, `S5`, in this order, each a ROW (2.3) or a row that cannot be read (2.11). The harness
    holds

### 1.6 A26 (4 (a4), 16): 2.2, the fourth point

Old:

    With fewer than two seeds `sd` is `null` and every test is `false`;
      with one seed `mean` is its d_i, with none it is `null`.

New:

    Every test of a comparison is `false`, and
      `caught_nine_in_ten` is `null`, unless the comparison has three d_i that are numbers on
      three seeds, or five on five seeds: the tests of section 5 take three (or five) runs of an
      arm (protocol, 12.7). `mean` is given from one d_i on and `sd` from two on; with no d_i both
      are `null` (a d_i that is `null` leaves both `null`, as above). `not_decided` of a
      comparison on which no test can be made is `true`; its `stays_at_or_below_bound` and
      `within_bound_of_0` are `false`, and `null` where `bound` is `null`.

### 1.7 A26 (2 (a2)): 2.3, the key `word`

Old:

    | `word` | the word of the row (2.6): from five seeds where they were called and trained, else from three |

New:

    | `word` | the word of the row (2.6): from five seeds where they were called and trained, else from three (S4-K: half by half, 2.7) |

### 1.8 A26 (9 (d6)): 2.3, the key `trained_out`

Old:

    the words of `trained_out.json` (`null` where it has no entry) |

New:

    the words of `trained_out.json` (`null` where it has no entry); in S4-K and S5 the same for 2D-P, after the arms |

### 1.9 A26 (4 (a4)): 2.3, the key `caught_nine_in_ten`

Old:

    | `caught_nine_in_ten` | `caught_nine_in_ten(sd, m, n)` where `counts_at_plus_margin` is false and `sd` is a number; else `null`.

New:

    | `caught_nine_in_ten` | `caught_nine_in_ten(sd, m, n)` where `counts_at_plus_margin` is false and `sd` is a number and the comparison has three or five d_i; else `null`.

### 1.10 A26 (16): 2.3, `rows`

Old:

    `{score}.{row}.recall` (a rule: its one number); `null` where a number is missing or no number.

New:

    `{score}.{row}.recall` (a rule: its one number, also where the comparison has no seeds);
    `null` where a number is missing or no number.

### 1.11 A26 (9 (c9), 6 (c1), 11 (e4, e5)): 2.4, below the table

Old:

    cut 1 or cut 2 they stand with `n` 0. A comparison with 2D-P reads the runs of 2,000 steps on
    both sides, whatever `read_at_steps` is, on seeds 0, 1, 2 only (SILENCES 8).

New:

    cut 1 or cut 2 they stand with `n` 0. A comparison with 2D-P reads R at `read_at_steps`, and
    2D-P at 4,000 steps where `trained_out.json` has `not trained out` for 2D-P in `at_2000`, else
    at 2,000 steps; on seeds 0, 1, 2 only (SILENCES 8). `R.own_family-2D-P.*` likewise: R's
    `own_family` of the run that the row reads, and the four pictures of the run of 2D-P that is
    read. In `comparisons_at_2000_steps` R is read at 2,000 steps and 2D-P as in `comparisons`.

    The bound of `X-Z.*` and of `R-rule.*.capillary` enters no word; it is read by `not_decided`
    alone (SILENCES 11). The margins, bounds and tests of the comparisons that no rule reads
    (`R-N.area_under_precision_recall.once`, every `R-2D-P.*` and `R.own_family-2D-P.*`) are this
    file's own: the report prints no "counts" or "within" for them as if a rule had read them. The
    own-family differences of K2 stand in the row S5 and belong beside the depth half of S4-K as
    well (addendum 1, A.10).

### 1.12 A26 (14): 2.5, the fifth point

Old:

    - These two words stand in `word_on_three_seeds` too; `seeds_3_and_4.called` is then false.
      The comparisons are given all the same.

New:

    - Under one of these two words no key of the row holds a word of the reading: the guard's
      word stands in `word`, in `word_on_three_seeds`, in `word_on_five_seeds` where the row has
      five seeds (2.7; else `null`), and in `extra` in `wiring`, `depth` and
      `word_with_thresholds_from_eye_6006`. `seeds_3_and_4.called` is then false. The comparisons
      are given all the same.

### 1.13 A26 (13): 2.6, S3

Old:

    `not decided`. Without a cut: else `not decided`. `extra`: `pass_earned_in`

New:

    `not decided`. Without a cut: else `not decided`. From cut 5: `not decided` (below). `extra`:
    `pass_earned_in`

### 1.14 A26 (8 (c8)): 2.6, S4, `tubes_teach_more`

Old:

    `tubes_teach_more` (`true` where
    the word is `not decided` and `counts_at_minus_margin` holds in `R-N.L.all` or `R-N.U.all`).

New:

    `tubes_teach_more` (`true` where
    `counts_at_minus_margin` holds in `R-N.L.all` or `R-N.U.all`, whatever the word). From cut 6:
    `not decided` (below).

### 1.15 A26 (13): 2.6, S4-K

Old:

    `word` is
    `wiring: <w>; depth: <w>`. `extra`: `wiring`, `depth` (the two words),

New:

    From cut 6 the
    wiring half is `not decided` (below). `word` is `wiring: <w>; depth: <w>`. `extra`: `wiring`,
    `depth` (the two words that `word` joins),

### 1.16 A26 (11 (d2), 13): 2.6, S5, and a new paragraph after it

Old:

    `every_pixel_marked` (`{"P.lumen", "P.large", "P.capillary"}`: of the run of R's
    seed 0).

New:

    `every_pixel_marked` (`{"P.lumen", "P.large", "P.capillary"}`: of the run of R's
    seed 0), `runs`, `largest_run_share` (as in S4-K).

    **After a cut of seeds 1 and 2.** From cut 5 the word of S3 is `not decided`. From cut 6 also
    the word of S4, its `word_with_thresholds_from_eye_6006`, and the wiring half of S4-K; the
    depth half reads R and 2D-V and is read as it is. This holds on three seeds and on five,
    whatever runs stand: also where the arm was not trained out and the queue trained three seeds
    of it with 4,000 steps. Those runs are given in the comparisons and earn no pass and no fail
    (protocol, section 6). The other keys of `extra` follow their own sentences. `two_readings` of
    such a row is `[]`, and it calls no seeds 3 and 4 (2.7). The guards of 2.5 come first: a word
    of the guard stays (SILENCES 28).

### 1.17 A26 (13): 2.7, when a row calls

Old:

    half is `not decided`), no arm of the row was cut and every arm has seeds 0, 1 and 2, and at

New:

    half is `not decided`), no arm of the row was cut, whole or in its seeds 1 and 2 (S3 from cut
    5; S4 and S4-K from cut 6), and every arm has seeds 0, 1 and 2, and at

### 1.18 A26 (1 (a1), 3 (a3)): 2.7, after the sentence that ends "(exactly: `4*variance > m*m`)."

Old:

    `not_decided` true and `sd` above half its margin m (exactly: `4*variance > m*m`). S2x calls
    none.

New:

    `not_decided` true and `sd` above half its margin m (exactly: `4*variance > m*m`). A row does
    not call where `fail` is its word on seeds 0, 1 and 2 by another reading of a place of 2.8: by
    one place read the other way, or by `within_ends` and `within_size` read the other way
    together. By that reading the row was decided on three seeds, and a reading that was decided
    on three seeds stands (addendum 1, A.15, point 3). `called` is then `false` and `word` is
    `word_on_three_seeds`. S2: `H-R.s.all` calls only where H is a ceiling in s on seeds 0, 1 and
    2. The word of a score without a ceiling is `not read: H is no ceiling`, which is not
    `not decided`. S2x calls
    none.

### 1.19 A26 (2 (a2)): 2.7, after "A word that was decided on three seeds stands whatever five seeds say."

Old:

    `word_on_three_seeds`.** A word that was decided on three seeds stands whatever five seeds say.
    `extra` and `sentences` belong to the seeds of `word`.

New:

    `word_on_three_seeds`.** A word that was decided on three seeds stands whatever five seeds say.
    S4-K: a half calls where its word on three seeds is `not decided` and a comparison of that
    half marked "calls" has `not_decided` true and `sd` above half its margin. Where the row is
    called and trained, the half that called takes its word from five seeds. A half that did not
    call keeps its word of three seeds where its word on five seeds is the same; where the two
    differ, its word is `not decided`. `word_on_three_seeds` and `word_on_five_seeds` show both
    words. `word` joins the two halves so.
    `extra` and `sentences` belong to the seeds of `word`.

### 1.20 A26 (1 (a1)): 2.8, after the table

Old:

    | `S5_fail_K2_first_form` | the fail of S5 reads K2 in its first form only | S5 |

New:

    | `S5_fail_K2_first_form` | the fail of S5 reads K2 in its first form only | S5 |

    Where neither `within_ends` nor `within_size` alone changes `word` and the two together do,
    the list holds `{"place": "within_ends+within_size", "word": "fail"}`.

### 1.21 A26 (11 (d4)): 2.9, a row after `S2.easier_to_pass_than_in_version_2`

Old:

    | `S2.easier_to_pass_than_in_version_2` | S2, always |

New:

    | `S2.easier_to_pass_than_in_version_2` | S2, always |
    | `S2.rules_were_set_in_the_held_family` | S2, always |

### 1.22 A26 (11 (d5)): 2.9, a row after `S3.not_decided.X_was_cut`

Old:

    | `S3.not_decided.X_was_cut` | the word `not decided: X was cut` |

New:

    | `S3.not_decided.X_was_cut` | the word `not decided: X was cut` |
    | `S3.X_less_Z_counts.X_was_taught_a_hard_physics` | `X-Z.L.all` or `X-Z.U.all` counts and the word is not pass |

### 1.23 A26 (11 (d1)): 2.9, a row after `S4-K.the_references_see_4.5_times_the_A-scans`

Old:

    | `S4-K.the_references_see_4.5_times_the_A-scans` | S4-K, always |

New:

    | `S4-K.the_references_see_4.5_times_the_A-scans` | S4-K, always |
    | `S4-K.wiring.words_by_the_gate` | S4-K, always |

### 1.24 A26 (2 (a2)): 2.9, a row after `S4-K.depth.fail.depth_hurts`

Old:

    | `S4-K.depth.fail.depth_hurts` | depth fail |

New:

    | `S4-K.depth.fail.depth_hurts` | depth fail |
    | `S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds` | S4-K, `called` and `trained`, and a half that did not call has another word on five seeds than on three |

### 1.25 A26 (11 (d2)): 2.9, a row after `S5.the_references_see_4.5_times_the_A-scans`

Old:

    | `S5.the_references_see_4.5_times_the_A-scans` | S5, always |

New:

    | `S5.the_references_see_4.5_times_the_A-scans` | S5, always |
    | `S5.on_about_32_vessels_of_two_eyes` | S5, always |

### 1.26 A26 (11 (d3), 9 (d6)): 2.9, two rows before `rows_disagree_in_sign`

Old:

    | `rows_disagree_in_sign` | a comparison of the row, in L or U, has that key `true` |

New:

    | `U.what_it_is_made_of_and_the_share_of_each_band` | S1, S2, S2x, S3 and S4, always |
    | `2D-P_is_not_trained_out` | S4-K and S5, where the word of 2D-P at the steps its runs are read at (`at_2000`; `at_4000` where its runs of 4,000 steps are read) is another than `trained out`, or it has no entry there |
    | `rows_disagree_in_sign` | a comparison of the row, in L or U, has that key `true` |

### 1.27 A26 (9 (d6)): 2.9, the last paragraph

Old:

    `trained out: not checked` and `not decided: not trained out` carry only the sentences marked
    "always" and the last six.

New:

    `trained out: not checked` and `not decided: not trained out` carry only the sentences marked
    "always", `2D-P_is_not_trained_out` and the last six.

### 1.28 A26 (12): a new part 2.11, at the end

Old:

    | S4-K | `wiring: <w>; depth: <w>` with w `pass`, `fail` or `not decided`; `not decided: not trained out`; `trained out: not checked` |

New:

    | S4-K | `wiring: <w>; depth: <w>` with w `pass`, `fail` or `not decided`; `not decided: not trained out`; `trained out: not checked` |

    ### 2.11 A row that cannot be read

    A row that cannot be read at all has exactly two keys: `word`, which is `null`, and
    `not_read_because`, which is one of three sentences, to the letter. The first that applies, in
    this order:

    | `not_read_because` | rows | where |
    |---|---|---|
    | `scores.json does not stand or holds no runs` | every row | `scores.json` is not there, or cannot be read as a JSON object, or has nothing under `runs` |
    | `test_eyes_begun.json does not stand or its cut is no number from 0 to 6` | every row | `test_eyes_begun.json` is not there, or cannot be read as a JSON object, or its `cut` is not one of the whole numbers 0 to 6 |
    | `a record has a form that the harness does not write` | the rows that read it | something else that the row reads does not have the form of part 1, and no rule of this file says what follows: `rules/rules.json` is not there, or names no best rule for a number that the row reads (S1 reads the four numbers, S2 `L.all` and `U.all`); or the reading of the row ends in an error |

    The other rows are given. The text of an error is printed, never written into the row. A file
    that is missing where a rule of this file says what follows, follows that rule: without
    `trained_out.json` no arm has an entry and every row is `trained out: not checked` (2.5); a
    run that is missing is 2.2; without `STEP_11_ENDED` or `scores_step_11.json` no row has five
    seeds (1.6, 2.7).

### The order of the sentences of 2.9, as it stands now

`sentences` lists the names that apply in this order; (new) marks the seven new names.

1. `S1.rules_were_set_in_the_held_family`
2. `S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold`
3. `S1.fail.no_more_than_a_rule_can_read_in_L`
4. `S1.fail.no_more_than_a_rule_can_read_in_U`
5. `S1.not_decided.has_not_failed`
6. `S1.the_held_family_leaves_nothing_to_learn_in_L`
7. `S1.the_held_family_leaves_nothing_to_learn_in_U`
8. `S2.easier_to_pass_than_in_version_2`
9. `S2.rules_were_set_in_the_held_family` (new)
10. `S2.pass.a_volume_with_random_physics_may_be_written`
11. `S2.fail.no_volume_with_one_fixed_physics`
12. `S2.not_decided.as_fail`
13. `S2.not_read_H_is_no_ceiling_in_L`
14. `S2.not_read_H_is_no_ceiling_in_U`
15. `S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43`
16. `S2x.drawing_the_physics_at_random_bought_nothing`
17. `S2x.X_was_cut`
18. `S3.the_stack_as_built_is_not_written`
19. `S3.pass.taught_on_the_stack_finds_lumen_worse.X_was_taught_a_hard_physics`
20. `S3.shortcut`
21. `S3.shortcut.for_U_the_second_part_lies_outside_the_mask`
22. `S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade`
23. `S3.not_decided.loss_of_Z_cannot_be_told_from_one_fixed_physics`
24. `S3.not_decided.X_was_cut`
25. `S3.X_less_Z_counts.X_was_taught_a_hard_physics` (new)
26. `S4.words_by_the_gate`
27. `S4.against_short_random_tubes`
28. `S4.arm_N_stays_in_stage_R`
29. `S4.pass.the_eye_model_helps_to_find_lumen`
30. `S4.fail.the_eye_model_is_not_needed_to_find_lumen`
31. `S4.tubes_teach_more`
32. `S4.depends_on_where_the_threshold_was_set`
33. `S4-K.on_about_32_vessels_of_two_eyes`
34. `S4-K.the_references_see_4.5_times_the_A-scans`
35. `S4-K.wiring.words_by_the_gate` (new)
36. `S4-K.wiring.pass.a_cue_for_artery_and_vein`
37. `S4-K.wiring.fail.no_cue_beyond_calibre_and_depth`
38. `S4-K.depth.pass.depth_helps`
39. `S4-K.depth.fail.depth_hurts`
40. `S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds` (new)
41. `S4-K.2D-P_was_tested_in_the_physics_it_was_taught_in`
42. `S5.the_references_see_4.5_times_the_A-scans`
43. `S5.on_about_32_vessels_of_two_eyes` (new)
44. `S5.pass.a_projection_can_show_what_a_volume_adds`
45. `S5.fail.projections_cannot_show_what_a_volume_adds`
46. `S5.not_decided.R1_is_read_as_it_falls`
47. `S5.2D-P_was_tested_in_the_physics_it_was_taught_in`
48. `U.what_it_is_made_of_and_the_share_of_each_band` (new)
49. `2D-P_is_not_trained_out` (new)
50. `rows_disagree_in_sign`
51. `seeds_1_and_2_of_Z_were_cut`
52. `seeds_1_and_2_of_N_were_cut`
53. `read_at_4000_steps`
54. `seeds_3_and_4_are_called`
55. `decided_on_five_seeds`

## 2. SILENCES.md: every place that changed

Places 1 to 20 stood before; each has gained what A26 decided, and the reading taken
changed in 8 and 14 (and in 11 by its new part (f)). Places 21 to 33 are new. The head
of the file gained one paragraph that says so.

### Place 1

Old:

    1. **Which scorer a reading reads** (protocol, section 6; harness README, section 9). The
       harness's scorer (`scores.json`), or the second scorer's file. Taken: `scores.json`, which
       the README names; the freeze has held the two to 1e-6. The tie rule does not choose.

New:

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

### Place 2

Old:

    2. **The arithmetic at an edge** (section 5: "above m", "at or below b"). (a) Binary floating
       point as the numbers are computed: 0.63 - 0.61 is then a hair above 0.02, and a mean "exactly
       at its margin" depends on the order of the sums. (b) Exact arithmetic on the decimal numbers
       that the record holds. Taken: (b). The tie rule does not choose; (a) is no reading of the
       sentence, because its answer changes with the order of a sum.

New:

    2. **The arithmetic at an edge** (section 5: "above m", "at or below b"). (a) Binary floating
       point as the numbers are computed: 0.63 - 0.61 is then a hair above 0.02, and a mean "exactly
       at its margin" depends on the order of the sums. (b) Exact arithmetic on the decimal numbers
       that the record holds. Taken: (b). The tie rule does not choose; (a) is no reading of the
       sentence, because its answer changes with the order of a sum. (c) Exact arithmetic on the
       binary value of each float (`Fraction(x)`). Not taken: the record prints decimals, and the
       planted numbers are decimals. At an exact tie the three can differ; none is the harder as a
       rule. A26 (6): stands as taken; (c) is listed and not taken.

### Place 3

Old:

    3. **A score that is no number in one seed** (addendum 2, 1.5, speaks of volumes, not of
       runs). (a) The seed is left out and the tests read the others. (b) No test on that
       comparison holds. Taken: (b), the harder one: no pass, and "not decided" before "fail". The
       word by (a) is not computed by the makings; the comparison shows the `null`.

New:

    3. **A score that is no number in one seed** (addendum 2, 1.5, speaks of volumes, not of
       runs). (a) The seed is left out and the tests read the others. (b) No test on that
       comparison holds. Not a silence: the tests of section 5 take three (or five) runs of an
       arm (protocol, 12.7), so (b) is the text and (a) is no reading. The comparison shows the
       `null`. A26 (4) and (6): the same sentence decides a comparison with two or four d_i: no
       test on it holds (FORMAT 2.2).

### Place 4

Old:

    4. **"Every d_i lies between -b and +b"** (section 5, "within"). With the ends, or without.
       Taken: without. Fail against not decided: `two_readings`, place `within_ends`.

New:

    4. **"Every d_i lies between -b and +b"** (section 5, "within"). With the ends, or without.
       Taken: without. Fail against not decided: `two_readings`, place `within_ends`. A26 (1): the
       place stays a tie; a row that is "fail" by it calls no seeds (21). A26 (10): for S2x, which
       has no word, the other reading is not built into the makings and `two_readings` stays `[]`:
       the sentence "drawing the physics at random bought nothing" is said by the reading taken,
       and the report says, from the d_i, mean and standard deviation that the makings give for R
       less X, whether the other reading of "within" would say it.

### Place 5

Old:

    5. **"The size of the mean plus twice the standard deviation"** (section 5, "within").
       |mean| + 2 sd, or |mean + 2 sd|. Taken: |mean| + 2 sd. Place `within_size`.

New:

    5. **"The size of the mean plus twice the standard deviation"** (section 5, "within").
       |mean| + 2 sd, or |mean + 2 sd|. Taken: |mean| + 2 sd. Place `within_size`. A26 (1): the
       place stays a tie; a row that is "fail" by it, or by it and `within_ends` together, calls
       no seeds (21). A26 (10): for S2x as in 4.

### Place 6

Old:

    6. **What a "no" would have caught** (section 5). (a) The margin handed to
       `caught_nine_in_ten` is that of the row's test "counts" (0.05 or 0.02; 0 for the rate e), or
       the bound b of "stays" and "within". Taken: the margin of "counts", which is the test the
       sentence names. (b) Beside which outcomes: the text has "every stays, every within and every
       not decided". Given: beside every comparison that does not count at +m, which holds all
       three. The tie rule does not choose; no word depends on it.

New:

    6. **What a "no" would have caught** (section 5). (a) Not a silence: the sentence names the
       test "counts". The margin handed to
       `caught_nine_in_ten` is that of the row's test "counts" (0.05 or 0.02; 0 for the rate e), or
       the bound b of "stays" and "within". Taken: the margin of "counts", which is the test the
       sentence names. (b) Beside which outcomes: the text has "every stays, every within and every
       not decided". Given: beside every comparison that does not count at +m, which holds all
       three. The tie rule does not choose; no word depends on it. A26 (6): stands. A26 (4): the
       number is given only where the comparison has three or five d_i.

### Place 7

Old:

    7. **"If the rows disagree in sign"** (section 5). Of what: taken as the means of the d_i of
       the rows; a mean of exactly 0 disagrees with nothing. No word depends on it.

New:

    7. **"If the rows disagree in sign"** (section 5). Of what: taken as the means of the d_i of
       the rows; a mean of exactly 0 disagrees with nothing. No word depends on it. A26: stands;
       the sentence stays carried under a word of the guard.

### Place 8

Old:

    8. **2D-P where it is not trained out** (addendum 1, A.10: 2D-P stands beside). Its runs of
       2,000 or of 4,000 steps beside a row. Taken: always 2,000 steps. No word depends on it.

New:

    8. **2D-P where it is not trained out** (addendum 1, A.10: 2D-P stands beside). (a) 2,000
       steps on both sides, always. (b) R as the row reads it; 2D-P at 4,000 steps where it was not
       trained out at 2,000 (the queue then trains it again). Taken: (b). No word depends on it;
       the sentence on the sign against 2D-P does. A26 (9): (b), on seeds 0, 1, 2 only, and R's
       own-family differences against 2D-P likewise. Before A26 the reading taken was (a): always
       2,000 steps.

### Place 9

Old:

    9. **The fail of S2 where H is no ceiling** (section 5, row S2). The cell "fail" has "either
       counts at +0.05"; the cell "not decided" has such a score "not read". (a) H less R counts in
       a score without a ceiling: fail. (b) That score is not read and cannot fail the row. Taken:
       (b), by the second sentence of the tie rule. Place `S2_fail_without_ceiling`.

New:

    9. **The fail of S2 where H is no ceiling** (section 5, row S2). The cell "fail" has "either
       counts at +0.05"; the cell "not decided" has such a score "not read". (a) H less R counts in
       a score without a ceiling: fail. (b) That score is not read and cannot fail the row. Taken:
       (b), by the second sentence of the tie rule. Place `S2_fail_without_ceiling`. A26 (1): the
       place stays a tie. A26 (3): a score that is not read calls no seeds (11 (f)).

### Place 10

Old:

    10. **The fail of S5 in K2** (addendum 1, A.10: "on every one of the four the difference
        stays"). K2 in its first form, or in both forms. Taken: both forms. Place
        `S5_fail_K2_first_form`.

New:

    10. **The fail of S5 in K2** (addendum 1, A.10: "on every one of the four the difference
        stays"). K2 in its first form, or in both forms. Taken: both forms. Place
        `S5_fail_K2_first_form`. A26 (1): the place stays a tie; a row that is "fail" by it calls
        no seeds (21).

### Place 11

Old:

    11. **When seeds 3 and 4 are called** (addendum 1, A.15, point 3). (a) Which differences are
        "a score that its row names": every test of the row (the ceiling of S1 and S2, the rate e),
        or the row's own differences. Taken: the row's own differences (addendum 2, section 4,
        settles the rate e the same way). (b) "Half the margin": of the test "counts", or of the
        bound b. Taken: of "counts" (the larger wherever they differ). (c) "The test is not
        decided" for one difference: it neither counts, with either sign, nor stays or is within.
        (d) S4-K: a half that is not decided calls, for all three arms of the row. (e) No seeds
        where an arm of the row was cut or lacks three seeds (the queue refuses them too), nor for
        a word of the guard "trained out". Every choice gives fewer second tries: harder.

New:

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

### Place 12

Old:

    12. **A cut arm and the guard "trained out"** (section 6: "a reading whose arm has no twin
        ... is given no word"; addendum 1, A.9: "a fail stands without X"). Taken: an arm that a
        cut took whole is no arm of the row for the guard. Else S3 could not keep its fail.

New:

    12. **A cut arm and the guard "trained out"** (section 6: "a reading whose arm has no twin
        ... is given no word"; addendum 1, A.9: "a fail stands without X"). Taken: an arm that a
        cut took whole is no arm of the row for the guard. Else S3 could not keep its fail. For S3
        this is addendum 1, A.9. For S2x no later text speaks: where X has no twin, section 6
        alone gives "trained out: not checked". Taken: `no pass and no fail` with the sentence
        `S2x.X_was_cut`; no pass and no fail hangs on it. A26 (6): stands as taken.

### Place 13

Old:

    13. **Where "the held family leaves nothing to learn" is said** (row S1, cell "not decided").
        Only where S1 is not decided, or wherever the row "all" of a score stays and H does not
        count there. Taken: wherever it holds. No word depends on it.

New:

    13. **Where "the held family leaves nothing to learn" is said** (row S1, cell "not decided").
        Only where S1 is not decided, or wherever the row "all" of a score stays and H does not
        count there. Taken: wherever it holds. No word depends on it. A26: stands.

### Place 14

Old:

    14. **"N counts above R"** (row S4). At which margin: taken as S4's own, R less N counts at
        -0.02, in L or in U, and said where S4 is not decided.

New:

    14. **"N counts above R"** (row S4). At which margin: taken as S4's own, R less N counts at
        -0.02, in L or in U, and said wherever it holds, beside a pass too. A26 (8): so decided: a
        pass of S4 that is earned in one score while the tubes win in the other does not stand
        without that sentence. Before A26 it was said only where S4 is not decided.

### Place 15

Old:

    15. **"Holds with the first thresholds and not with the second"** (4.2, arm N). Taken: the
        word with N's own thresholds is pass or fail, and the word with those of eye 6006 is
        another.

New:

    15. **"Holds with the first thresholds and not with the second"** (4.2, arm N). Taken: the
        word with N's own thresholds is pass or fail, and the word with those of eye 6006 is
        another. A26: stands.

### Place 16

Old:

    16. **The halves of S4-K and the guards.** The guard "trained out" and the steps hold for the
        row (the queue trains all three arms again). A cut of N's seeds leaves the wiring half
        "not decided" (one d_i has no standard deviation) and the depth half as it reads.

New:

    16. **The halves of S4-K and the guards.** The guard "trained out" and the steps hold for the
        row (the queue trains all three arms again). A cut of N's seeds leaves the wiring half
        "not decided" (one d_i has no standard deviation) and the depth half as it reads. A26
        (13): the wiring half is "not decided" after that cut whatever runs stand (28). A26 (14):
        under the guard both halves hold the guard's word (29). A26 (2): the halves on five seeds
        are 22.

### Place 17

Old:

    17. **Seeds 1 and 2 of Z cut, and X cut** (section 6; A.9). With one seed of Z, R less Z cannot
        count: the word is "not decided", not "not decided: X was cut".

New:

    17. **Seeds 1 and 2 of Z cut, and X cut** (section 6; A.9). With one seed of Z, R less Z cannot
        count: the word is "not decided", not "not decided: X was cut". Not a silence: arithmetic,
        and section 6. A26 (13): the word is "not decided" also where Z was trained again and
        three seeds of it stand (28).

### Place 18

Old:

    18. **Five-seed numbers "printed beside"** (A.15, point 3). For one arm, or for a row. Given:
        for a row all of whose arms have seeds 3 and 4. A five-seed number of one arm alone is
        left to the report.

New:

    18. **Five-seed numbers "printed beside"** (A.15, point 3). For one arm, or for a row. Given:
        for a row all of whose arms have seeds 3 and 4. A five-seed number of one arm alone is
        left to the report. A26: stands; a row has five seeds only at the steps it is read at (23).

### Place 19

Old:

    19. **The sign against 2D-P** (A.10). Taken: the sign of the mean of the d_i; said where both
        means are numbers and one is above 0, the other below.

New:

    19. **The sign against 2D-P** (A.10). Taken: the sign of the mean of the d_i; said where both
        means are numbers and one is above 0, the other below. Which difference against 2D-P: that
        on the twelve main scans. The difference of R in its own family is given (in the row S5)
        and its sign is not read. A26 (6): stands as taken. A26 (9): which runs the difference
        reads is 8.

### Place 20

Old:

    20. **The rate e where the pass was earned in L and in U** (addendum 2, 6.3: "on the L marks
        in every case, and on the U marks as well where the pass was earned in U"). Not silent: U
        is needed whenever U is among the scores of the pass. Written here because addendum 1 had
        "where L and U both pass, it has to hold in both", which 6.3 replaces with the same rule.

New:

    20. **The rate e where the pass was earned in L and in U** (addendum 2, 6.3: "on the L marks
        in every case, and on the U marks as well where the pass was earned in U"). Not silent: U
        is needed whenever U is among the scores of the pass. Written here because addendum 1 had
        "where L and U both pass, it has to hold in both", which 6.3 replaces with the same rule.
        A26 (6): no silence; the text decides.

### Place 21 (new)

New:

    21. **A row that is "not decided" by the reading taken and "fail" by the other reading of a
        place of FORMAT 2.8** (addendum 1, A.15, point 3). (a) It came out "not decided" and calls
        seeds 3 and 4 like any other. (b) By the other reading it was decided on three seeds and
        stands: no call. Under (a) a pass can be earned on five seeds where (b) has a fail that
        stands. Taken: (b), the harder one. `within_ends` and `within_size` read the other way
        together count as such a reading. A26 (1): (b); the four places of 2.8 stay ties. Before
        A26 the format had (a), unlisted.

### Place 22 (new)

New:

    22. **A half of S4-K on five seeds** (addendum 2, section 4, point 4, names S4-K as one
        reading with three arms; addendum 1, A.10, gives the depth half a pass, a fail and an
        "else not decided" of its own). (a) The row is one reading: where a half calls, both
        halves are read again on five seeds. (b) A half is a reading: only the half that called is
        read again. Under (a) a half that did not call can earn a pass on five seeds; under (b) a
        pass of three seeds stands that five seeds do not bear out. Taken: the harder word, half
        by half: a half that did not call keeps a pass or a fail only where three seeds and five
        seeds give the same word; else it is "not decided", and both words are given. A26 (2): so
        decided. Before A26 the format had (a), unlisted.

### Place 23 (new)

New:

    23. **Seeds 3 and 4 for a row at 2,000 steps whose arm was trained again** (section 5: "the
        same tests are applied to the five d_i"; harness/DEPARTURES.md, point 66). (a) Seeds 3 and
        4 of 4,000 steps are held against three seeds of 2,000: no reading of 4.2. (b) The row is
        not read on five seeds and stays "not decided". Taken: (b): steps are never mixed; the
        queue is mended to make the runs that the row needs. A26 (5): the format stood and stands;
        the report says for every row that called whether its seeds were trained at its steps.

### Place 24 (new)

New:

    24. **Whose twin of 8,000 steps** (4.2). (a) The twin of the arm that was not trained out at
        2,000 steps. (b) The twin of every arm of the row that was trained again. Taken: (b), the
        harder one: no word from an arm that is not trained out (section 5, guard 1). A26 (6): so
        decided; the format had (b).

### Place 25 (new)

New:

    25. **Which of the two guard words comes first** where one arm of a row is "not checked" and
        another "not trained out" at the steps the row is read at. Taken: "trained out: not
        checked". Neither is a hoped-for word. A26 (6): so decided; the format had it.

### Place 26 (new)

New:

    26. **A row that called while step 11 was started for another row only.** Taken: the word of
        three seeds, with the sentence that seeds 3 and 4 are called. A26 (6): so decided; the
        format had it.

### Place 27 (new)

New:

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

### Place 28 (new)

New:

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

### Place 29 (new)

New:

    29. **A word of the reading under the guard "trained out"** (section 5, guard 1; section 6: "is
        given no word"). (a) Only `word` holds the guard's word; the words of the halves and with
        the other thresholds are those of the differences. (b) No key of the row holds a word of
        the reading. Taken: (b), the harder one: a row that is given no word shows no "pass"
        anywhere. A26 (14): (b): `word`, `word_on_three_seeds`, `word_on_five_seeds` and, in
        `extra`, `wiring`, `depth` and `word_with_thresholds_from_eye_6006` hold the guard's word.
        Listed by the keeper and not decided by A26: where the row has no five seeds,
        `word_on_five_seeds` stays `null`, as for every row.

### Place 30 (new)

New:

    30. **Keys beside the word, under the guard, that are no words** (not decided by A26; listed
        by the keeper). `passes_on` of S5 and `tubes_teach_more` of S4 are read from the
        differences. (a) They are given under the guard as FORMAT 2.6 has them. (b) Under the
        guard `passes_on` is `[]` and `tubes_teach_more` is `false`. Taken: (a): A26 (14) names the
        keys that hold the guard's word, and these are not among them; the sentences that hang on
        them are not carried under the guard (FORMAT 2.9). The tie rule does not choose: no word
        is earned by them. No answer by construction sets `passes_on` under the guard.

### Place 31 (new)

New:

    31. **The digest of the helper** (addendum 2, section 4, point 1: both makings may call
        `protocol/power_of_the_rule.py`, which is frozen). (a) A making holds the digest and gives
        no number where the file is another. (b) The harness holds it. Taken: (b). A26 (15): the
        helper is named in `harness/reading.sha256` with its SHA-256; a making calls it as it
        stands and holds no digest of its own. The tie rule does not choose.

### Place 32 (new)

New:

    32. **The recall of a rule beside a difference that has no seeds** (FORMAT 2.3). The rule's
        one number, or `null`. Taken: the rule's one number, by the letter of 2.3. A26 (16): so
        decided; and `not_decided` of a difference on which no test can be made is true, its
        "stays" and "within" `null` where it has no bound and `false` where it has one. The tie
        rule does not choose.

### Place 33 (new)

New:

    33. **The sentence that 2D-P is not trained out** (4.2: "This is asked of R, H, N, Z, X, 2D-V
        and 2D-P"). A26 (9): S4-K and S5 carry the entry of 2D-P in `trained_out` and the sentence
        `2D-P_is_not_trained_out` where the word of 2D-P at the steps its runs are read at is
        another than "trained out". Listed by the keeper and not decided by A26: (a) the sentence
        is said only where `trained_out.json` has a word for 2D-P; (b) also where it has none.
        Taken: (b): what is not known to be trained out is not passed over in silence. And the
        sentence is carried under a word of the guard too: A26 puts no word of the row into its
        condition. The tie rule does not choose.

## 3. The cases

### 3.1 The generator, the answers and the tests

- `make_records.py`: a case can plant a record that the harness does not write, with the keys
  `without_runs` (runs that are not there), `without_files` (files taken away at the end),
  `no_json` (files whose text is no JSON), `scores_hold_no_runs`, `cut_written` (the cut that
  `test_eyes_begun.json` names) and, in `step_11`, `steps` (the steps of the runs of seeds 3
  and 4 of an arm). A case without these keys is made as before: the 65 old cases have the
  digests they had.
- `write_cases.py`, `cases.json`, `digests_of_the_cases.json`: 28 new cases after the 65 old
  ones, which are as they were.
- `answers/work.py`, `answers/WORKED.md`, `answers/<case>.json`: an answer for every new case
  with its working; the answer of `cut_6_N_trained_again_no_seeds` worked again. An answer with
  a row that cannot be read has the key `not_read_because` (by row the sentence, or `null`),
  the word `null` for that row and no key of that row in `extra`. Every other old answer has
  the bytes it had.
- `test_records.py`: 24 tests. New: the ways of a made-up record to lack a run or a file; the
  three states of the case of A26, point 5; 2D-P trained again by itself; the names and
  sentences of A26 in `FORMAT.md`, and places 1 to 33 in `SILENCES.md`. Changed: a file that a
  case plants as no JSON is held against its planted text; a row that cannot be read has no
  word and one of the three sentences, and all three sentences occur.

### 3.2 The one answer that changed: `cut_6_N_trained_again_no_seeds`

Cut 6 with N not trained out at 2,000 steps: the queue trained R, N and 2D-V with 4,000 steps
on three seeds.

| key | old | new |
|---|---|---|
| `word` of S4-K (and on three seeds) | `wiring: pass; depth: pass` | `wiring: not decided; depth: pass` |
| `extra`: `S4.word_with_thresholds_from_eye_6006` | `pass` | `not decided` |
| `word` of S4 | `not decided` (by its numbers) | `not decided` (by the rule, whatever its numbers) |
| seeds 3 and 4 | none called | none called |

Worked again by A26, point 13: after a cut of seeds 1 and 2 of N, S4 and the wiring half of
S4-K are `not decided` whatever runs stand; the runs of 4,000 steps are given beside and earn
no pass and no fail. At 4,000 steps R less N counts in both forms of K2 (0.11, 0.11, 0.10 and
0.10, 0.11, 0.08), which gave `wiring: pass` before. With the thresholds of eye 6006, R less N
in L is 0.08, 0.08, 0.07 and would count: that word is `not decided` too, because it is the
word of S4 by other thresholds (SILENCES 28). The depth half reads R and 2D-V and passes.

### 3.3 The 65 old cases, held against A26 point by point

No other answer changes. Why, by point:

- (1) No old case with a place of 2.8 calls seeds: `S2_fail_without_ceiling`,
  `S4_within_ends`, `S4_within_size` and `S5_fail_K2_first_form` have spreads at or below half
  their margins or no difference that is not decided. No old case is `fail` by the two places
  of "within" together and not by one.
- (2) No old case has S4-K called and trained. `five_seeds_beside` has five seeds of S4-K
  without a call: the word of three seeds stands, as before.
- (3) In `S1_nothing_to_learn`, `S2_H_no_ceiling` and `S2_fail_without_ceiling` the difference
  of the score that is not read stays or counts: it is decided and never called.
- (4) No old case has a comparison with two or four d_i: a cut leaves one d_i or none.
- (8) N counts above R only in `S4_tubes_teach_more`, where S4 is not decided.
- (9) Where a row is read at 4,000 steps in an old case, its comparisons with 2D-P have the
  same numbers at both steps (`not_trained_out_then_out`, `not_trained_out_at_4000`: S4-K and
  S5 are read at 2,000 steps) or no seeds (`cut_6_N_trained_again_no_seeds`: 2D-P was cut).
- (13) `cut_5_Z_seeds` and `cut_6_N_seeds` had the words of the rule already (one d_i has no
  standard deviation); their answers stand, and the rule is now why.
- (14) `guard_not_checked_N` already holds the guard's word in the three keys of `extra`.
- (11), (12), (15), (16): the answers list no sentences, no recall and no row of this kind.

The 13 cases that the first comparison added are among the 65 and were held in the same way:
12 stand as they were, and one changed (3.2).

### 3.4 The 28 new cases

Each has its working in `answers/WORKED.md` and its answer in `answers/<case>.json`.

| case | for | what its answer has that the base (`all_pass`) has not |
|---|---|---|
| `S4_within_size_does_not_call` | A26 (1): S4 is 'fail' by the other reading of 'the size': it calls no seeds, though its spread is above half the margin and five seeds would pass | S4: `not decided`; S4 on five seeds: `pass`; S4 two readings: `within_size` gives `fail`; `S4.word_with_thresholds_from_eye_6006`: `"not decided"` |
| `S5_fail_K2_first_form_does_not_call` | A26 (1): S5 is 'fail' by the other reading of its fail: it calls no seeds, though five seeds would pass; the depth half of S4-K reads the same difference and calls | S4-K: `wiring: pass; depth: not decided`; S5: `not decided`; S5 on five seeds: `pass`; S4-K calls seeds 3 and 4 for R, N, 2D-V; S5 two readings: `S5_fail_K2_first_form` gives `fail`; `S5.passes_on`: `[]` |
| `S4_within_both_places` | A26 (1): S4 is 'fail' only by both other readings of 'within' together: the pair is listed, and the row calls no seeds | S4: `not decided`; S4 two readings: `within_ends+within_size` gives `fail`; `S4.word_with_thresholds_from_eye_6006`: `"not decided"` |
| `S4_within_both_places_five_seeds` | A26 (1): the same with seeds 3 and 4 planted so that five seeds would pass | S4: `not decided`; S4 on five seeds: `pass`; S4 two readings: `within_ends+within_size` gives `fail`; `S4.word_with_thresholds_from_eye_6006`: `"not decided"` |
| `S4K_wiring_did_not_call` | A26 (2): S4-K on five seeds, called by its depth half: the wiring half did not call and would pass on five seeds; its word is 'not decided' | S4-K: `wiring: not decided; depth: not decided`; S4 on five seeds: `pass`; S4-K on five seeds: `wiring: pass; depth: not decided`; S5 on five seeds: `pass`; S4-K calls seeds 3 and 4 for R, N, 2D-V; `S5.passes_on`: `["P.large"]`; `S4-K.wiring`: `"not decided"`; `S4-K.depth`: `"not decided"` |
| `S4K_depth_did_not_call` | A26 (2): S4-K on five seeds, called by its wiring half: the depth half did not call, passed on three seeds and does not on five; its word is 'not decided' | S4-K: `wiring: pass; depth: not decided`; S4-K on three seeds: `wiring: not decided; depth: pass`; S4 on five seeds: `pass`; S4-K on five seeds: `wiring: pass; depth: not decided`; S5 on five seeds: `not decided`; S4-K calls seeds 3 and 4 for R, N, 2D-V; `S4-K.sign_against_2D-P_differs`: `["K2", "K2.without_largest"]`; `S4-K.wiring`: `"pass"`; `S4-K.depth`: `"not decided"` |
| `S2_not_read_does_not_call` | A26 (3): a score of S2 that is 'not read: H is no ceiling' calls no seeds, though H less R is not decided there with a spread above half the margin | S1: `not decided`; S2: `not decided`; `S2.word_of_the_score.L`: `"not read: H is no ceiling"` |
| `S2_not_read_does_not_call_five_seeds` | A26 (3): the same with seeds 3 and 4 planted so that five seeds would pass | S1: `not decided`; S2: `not decided`; S1 on five seeds: `not decided`; S2 on five seeds: `pass`; `S2.word_of_the_score.L`: `"not read: H is no ceiling"` |
| `edge_run_missing_two_seeds` | A26 (4): no test on two d_i: a run is missing without a cut | S4: `not decided`; S4-K: `wiring: not decided; depth: pass`; `S4.word_with_thresholds_from_eye_6006`: `"not decided"` |
| `S4_calls_and_R_was_trained_again` | A26 (5): S4 is read at 2,000 steps and calls seeds 3 and 4 while R was trained again for S1 and S2; before step 11 | S4: `not decided`; S4 calls seeds 3 and 4 for R, N; `S4.word_with_thresholds_from_eye_6006`: `"not decided"` |
| `S4_calls_and_R_was_trained_again_step_11_at_4000` | A26 (5): the same after a step 11 that made seeds 3 and 4 of R at 4,000 steps only: runs of other steps are not read as the row's | S4: `not decided`; S4 calls seeds 3 and 4 for R, N; `S4.word_with_thresholds_from_eye_6006`: `"not decided"` |
| `S4_calls_and_R_was_trained_again_step_11_at_2000` | A26 (5): the same after a step 11 that made seeds 3 and 4 of R at 2,000 steps, the steps of the row: five seeds | S4 on three seeds: `not decided`; S4 on five seeds: `pass`; S4 calls seeds 3 and 4 for R, N |
| `S4_pass_and_tubes_teach_more` | A26 (8): S4 passes in L while N counts above R in U: 'tubes teach more' is said beside the pass | `S4.tubes_teach_more`: `true` |
| `R_late_2D-P_is_held_against_R_at_4000` | A26 (9): R is not trained out at 2,000 steps: a comparison with 2D-P reads R at 4,000 steps, as the row does, and 2D-P at 2,000 | nothing: every word is the base's |
| `2D-P_trained_again` | A26 (9): 2D-P is not trained out at 2,000 steps and is at 4,000: a comparison with 2D-P reads its runs of 4,000 steps | `S5.sign_against_2D-P_differs`: `["P.large"]` |
| `2D-P_not_trained_out_at_4000` | A26 (9): 2D-P is not trained out at 2,000 steps nor at 4,000: no row loses its word, and S4-K and S5 say that 2D-P is not trained out | `S5.sign_against_2D-P_differs`: `["P.large"]` |
| `no_scores_json` | A26 (12): scores.json does not stand: no row can be read | S1: no word, `scores.json does not stand or holds no runs`; S2: no word, `scores.json does not stand or holds no runs`; S2x: no word, `scores.json does not stand or holds no runs`; S3: no word, `scores.json does not stand or holds no runs`; S4: no word, `scores.json does not stand or holds no runs`; S4-K: no word, `scores.json does not stand or holds no runs`; S5: no word, `scores.json does not stand or holds no runs` |
| `scores_json_holds_no_runs` | A26 (12): scores.json holds no runs: no row can be read | S1: no word, `scores.json does not stand or holds no runs`; S2: no word, `scores.json does not stand or holds no runs`; S2x: no word, `scores.json does not stand or holds no runs`; S3: no word, `scores.json does not stand or holds no runs`; S4: no word, `scores.json does not stand or holds no runs`; S4-K: no word, `scores.json does not stand or holds no runs`; S5: no word, `scores.json does not stand or holds no runs` |
| `scores_json_is_no_json` | A26 (12): scores.json cannot be read as JSON: it holds no runs | S1: no word, `scores.json does not stand or holds no runs`; S2: no word, `scores.json does not stand or holds no runs`; S2x: no word, `scores.json does not stand or holds no runs`; S3: no word, `scores.json does not stand or holds no runs`; S4: no word, `scores.json does not stand or holds no runs`; S4-K: no word, `scores.json does not stand or holds no runs`; S5: no word, `scores.json does not stand or holds no runs` |
| `no_test_eyes_begun_json` | A26 (12): test_eyes_begun.json does not stand: no row can be read | S1: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S2: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S2x: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S3: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S4: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S4-K: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S5: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6` |
| `cut_7` | A26 (12): the cut is no number from 0 to 6: no row can be read | S1: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S2: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S2x: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S3: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S4: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S4-K: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6`; S5: no word, `test_eyes_begun.json does not stand or its cut is no number from 0 to 6` |
| `no_trained_out_json` | A26 (12) and (14): trained_out.json does not stand: a rule says what follows, every row is 'trained out: not checked', and no key holds a word of the reading | S1: `trained out: not checked`; S2: `trained out: not checked`; S2x: `trained out: not checked`; S3: `trained out: not checked`; S4: `trained out: not checked`; S4-K: `trained out: not checked`; S5: `trained out: not checked`; `S3.pass_earned_in`: `[]`; `S3.shortcut`: `null`; `S4.word_with_thresholds_from_eye_6006`: `"trained out: not checked"`; `S4-K.wiring`: `"trained out: not checked"`; `S4-K.depth`: `"trained out: not checked"`; `S5.passes_on` is not set |
| `no_rules_json` | A26 (12): rules/rules.json does not stand: S1 and S2, which read the best rules, cannot be read; the other rows are given | S1: no word, `a record has a form that the harness does not write`; S2: no word, `a record has a form that the harness does not write` |
| `cut_6_N_trained_again_would_pass` | A26 (13): cut 6 with N not trained out: three seeds of N stand at 4,000 steps and their numbers would pass S4 and the wiring half of S4-K; both are 'not decided' | S3: `not decided`; S4: `not decided`; S4-K: `wiring: not decided; depth: pass`; `S2x.counts_in`: `[]`; `S3.pass_earned_in`: `[]`; `S3.shortcut`: `null`; `S4.word_with_thresholds_from_eye_6006`: `"not decided"` |
| `cut_5_Z_trained_again_would_fail` | A26 (13): cut 5 with Z not trained out: three seeds of Z stand at 4,000 steps and R less Z stays in L and in U; S3 is 'not decided', not 'fail' | S3: `not decided`; `S2x.counts_in`: `[]`; `S3.pass_earned_in`: `[]`; `S3.shortcut`: `null` |
| `cut_5_Z_trained_again_would_count` | A26 (13): the same where R less Z counts at 4,000 steps; S3 is 'not decided', not 'not decided: X was cut' | S3: `not decided`; `S2x.counts_in`: `[]`; `S3.pass_earned_in`: `[]`; `S3.shortcut`: `null` |
| `guard_not_checked_N_five_seeds` | A26 (14): the guard 'trained out' on a row that has five seeds: the word on five seeds is the guard's word too | S4: `trained out: not checked`; S4-K: `trained out: not checked`; S4 on five seeds: `trained out: not checked`; S4-K on five seeds: `trained out: not checked`; S5 on five seeds: `not decided`; `S4.word_with_thresholds_from_eye_6006`: `"trained out: not checked"`; `S4-K.wiring`: `"trained out: not checked"`; `S4-K.depth`: `"trained out: not checked"` |
| `guard_not_trained_out_N_at_4000` | A26 (14): the guard's other word on S4 and S4-K: N is not trained out at 4,000 steps, the numbers of 4,000 steps would pass, and no key holds a word of the reading | S4: `not decided: not trained out`; S4-K: `not decided: not trained out`; `S4.word_with_thresholds_from_eye_6006`: `"not decided: not trained out"`; `S4-K.wiring`: `"not decided: not trained out"`; `S4-K.depth`: `"not decided: not trained out"` |

## 4. Where A26 does not speak and the keeper of the records had to choose

Each is written into `FORMAT.md` or `SILENCES.md` as below, so that both makers read it alike.
None lets a hoped-for word be earned more easily; the coordinator may overrule each.

1. **Without `rules/rules.json`** (FORMAT 2.11; SILENCES 27; case `no_rules_json`): S1 and S2
   cannot be read (`a record has a form that the harness does not write`); the other rows are
   given. Both makings gave `not decided` for S1 and S2 on such a record in the first
   comparison. The harder reading was taken: a `not decided` of S1 says that S1 has not
   failed, and no score bears that out.
2. **A `scores.json` or `test_eyes_begun.json` that is no JSON** is read as a file that holds
   no runs, or no cut: the first or the second sentence of 2.11 (case
   `scores_json_is_no_json`).
3. **A cut of seeds and a guard together** (FORMAT 2.6; SILENCES 28): the guard's word stays.
   No case holds it.
4. **The word with the thresholds of eye 6006 after cut 6** is `not decided` too (FORMAT 2.6;
   SILENCES 28; cases `cut_6_N_trained_again_no_seeds`, `cut_6_N_trained_again_would_pass`).
5. **`word_on_five_seeds` under the guard** is the guard's word where the row has five seeds
   and `null` where it has none (FORMAT 2.5; SILENCES 29; case
   `guard_not_checked_N_five_seeds`). A26, point 14, says that the key holds the guard's word
   and does not speak of a row without five seeds.
6. **`passes_on` of S5 and `tubes_teach_more` of S4 under the guard** stay as 2.6 has them,
   read from the differences (SILENCES 30). The answer of `no_trained_out_json` does not set
   `S5.passes_on`.
7. **`2D-P_is_not_trained_out`** is said also where `trained_out.json` has no entry for 2D-P
   at the steps its runs are read at, and under a word of the guard (FORMAT 2.9; SILENCES
   33). After cut 2 the queue writes `not checked` for 2D-P: the sentence is then said.
8. **`S3.X_less_Z_counts.X_was_taught_a_hard_physics`** has the condition of A26 ("the word is
   not pass"); under a word of the guard it is not carried, by the last paragraph of 2.9.
9. **In `comparisons_at_2000_steps`** a comparison with 2D-P reads R at 2,000 steps and 2D-P
   as in `comparisons` (FORMAT 2.4).
10. **Where the new names stand in the order of 2.9**: a new "always" name after the last
    "always" name of its row; `S3.X_less_Z_counts...` at the end of the names of S3; the name
    of A26, point 2, where its words put it; `U.what_it_is_made_of...` and
    `2D-P_is_not_trained_out` before `rows_disagree_in_sign`, so that "the last six" are the
    six they were.

## 5. Where a case departs from the letter of `for_the_coordinator.md`

- a1, `S4_within_both_places`: with the numbers of a1 (U = 0.001, 0.002, 0.003) no two
  further seeds can make S4 pass: L holds d_i below 0, and U cannot count with three d_i near
  0.002. So the case stands on three seeds with those numbers, and
  `S4_within_both_places_five_seeds` has U = 0.015, 0.016, 0.017 and seeds 3 and 4 by which
  the format as it stood would have passed.
- a1, `S5_fail_K2_first_form_does_not_call`: the depth half of S4-K reads the same difference
  (K2 without the largest vessel, spread 0.03) and calls for itself. Its step 11 was started
  for S5 only, so S4-K shows `called` without `trained` (SILENCES 26).
- a3, `S2_not_read_does_not_call`: the numbers of a3 need R less the rule in L to be 0.042,
  0.032, 0.010, so R is planted, and N, X and Z are moved with it: S2x, S3 and S4 keep the
  differences of the base. S1 is `not decided` in this case.
- a2, `S4K_depth_did_not_call`: on five seeds the mean of R less 2D-V is below 0 in both
  forms of K2, so `sign_against_2D-P_differs` of S4-K lists both (its `extra` is of five
  seeds).
- b1: the three states are three cases, `S4_calls_and_R_was_trained_again` and the same name
  with `_step_11_at_4000` and `_step_11_at_2000`.
- c9: beside the case with R late there are two with 2D-P late (`2D-P_trained_again`,
  `2D-P_not_trained_out_at_4000`), because no case showed 2D-P read at 4,000 steps.
- A26, point 13: beside the case for S4 there are two for S3 after cut 5 (the numbers would
  give `fail`; the numbers would give `not decided: X was cut`).
- A26, point 14: two cases (`guard_not_checked_N_five_seeds`,
  `guard_not_trained_out_N_at_4000`) and `no_trained_out_json`.
- c8, c4 and the report's duties (A26, points 7 and 10) have no key in a making; c4 has no
  case, as A26 says.
