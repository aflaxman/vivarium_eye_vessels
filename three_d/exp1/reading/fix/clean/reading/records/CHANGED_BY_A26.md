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

## 6. Points 17, 19 and 20 of A26, brought in by the comparison of round 2

Written between 16:10 and 16:22 UTC on 5 December 2026, by the stage that held the two makings against
each other for the second time. Points 17, 19 and 20 of A26 were written at 14:23, 15:39 and
15:49 UTC, after the keeper of the records had brought in points 1 to 16; point 18 lets the
comparison bring in what was still to come. No score existed and no record of the queue was
opened. The records as they stood before this part are kept in
`reading/compare/round2/records_as_they_stood` (digests:
`reading/compare/round2/records_as_they_stood.sha256`).

### 6.1 FORMAT.md: every place that changed

- The head: one sentence says that points 17, 19 and 20 were brought in later.
- 1.6 (A26, point 17). Before: the runs of seeds 3 and 4 are `{arm}_s3`, `{arm}_s4`, "or
  with `_4000` where the arm's three seeds were scored at 4,000 steps". Now: a run of step 11
  has the steps of the row that called it; one arm may have runs of both steps; for each row
  a making takes the runs of seeds 3 and 4 at the steps that row is read at, and no others.
- 2.1 (point 19 (d)): a making that cannot load the helper ends with an error (an exit code
  that is not 0) and writes no reading.
- 2.2, the fourth point (point 19 (b)): a difference asked on five seeds that has three d_i
  (seeds 0, 3 and 4) gets no test either.
- 2.4, below the table (point 20 (a)): where 2D-P is `not trained out` in `at_2000` and its
  runs of 4,000 steps do not stand in `scores.json`, a comparison with 2D-P has no seeds; its
  runs of 2,000 steps are not read in their place.
- 2.7 (point 17): runs of seeds 3 and 4 at other steps are not the row's, also where the same
  arm has them for another row.
- 2.11, the second sentence of the table (point 19 (c)): the cut is a whole number written as
  one, a JSON number without a point and without an exponent; a cut written `2.0`, a truth
  value or a text is no number of cuts.
- 2.11, the third sentence of the table (point 19 (a)): a row cannot be read either where
  `rules/rules.json` names a best rule for a number that the row reads and `scores.json` has
  no entry `{best}_{number}` under `rules` -> `main`, or no number `{number}` in it.
- 2.11, below the table (point 20 (b)): a row that cannot be read and would stand under a word
  of the guard as well cannot be read; it has the two keys and no word of the guard.

Point 20 (c) changes no word: 2.5 already has the guard's word in `word_on_five_seeds` "where
the row has five seeds (2.7; else `null`)". The cases `guard_not_checked_N` (no five seeds:
`null`) and `guard_not_checked_N_five_seeds` (the guard's word) show both halves of it.

### 6.2 SILENCES.md: places 34 to 41 (new)

34: the steps of the runs of step 11 (point 17). 35: a best rule that is named and has no
score (19 (a)). 36: fewer d_i than were asked (19 (b)). 37: how the cut is written (19 (c)).
38: a helper that cannot be loaded (19 (d)). 39: 2D-P not trained out at 2,000 steps and
without runs of 4,000 steps (20 (a)). 40: a row that cannot be read and stands under a word of
the guard (20 (b)). 41: `word_on_five_seeds` under the guard for a row without five seeds
(18, 20 (c)). Each has both readings, the one taken and the point of A26 that decided it. The
head says when they were listed. Places 1 to 33 are as they were.

### 6.3 The generator, the answers and the tests

- `make_records.py`: four more ways to plant what the harness does not write, and one for
  step 11. `best_rule_written`: what the record of the rules names as the best rule of a
  number. `not_scored`: runs that were trained and not scored (a record without a test
  part). `rules_without`: entries that the test scores of the rules lack. `rules_no_number`:
  a score of a rule that is no number. In `step_11`, `steps` of an arm may be a list (runs of
  step 11 at both steps), and `scores_4000` plants its runs of 4,000 steps. A case without
  these keys is made as before: the 93 cases that stood have the digests they had
  (`reading/compare/round2/digests_before_this_round.json`).
- `write_cases.py`, `cases.json`, `digests_of_the_cases.json`: thirteen new cases after the 93.
- `answers/work.py`, `answers/WORKED.md`, `answers/<case>.json`: an answer with its working
  for each new case. The arithmetic can be shown at 4,000 steps on five seeds, and on the
  seeds for which both runs stand where a case takes runs away. A line of arithmetic that
  ends in "(not read)" shows d_i that no comparison may hold. Every answer that stood has the
  bytes it had.
- `test_records.py`: 26 tests. Changed, as point 18 asks: no test rests on
  `run_queue.steps_of_the_three_seeds` any more (two places); the tests hold what a making
  reads from the made-up record: which runs stand in `scores.json` and in
  `scores_step_11.json`. New: the runs of step 11 of one arm at both steps; the records of
  points 19 and 20; the new words of `FORMAT.md` and places 1 to 41 of `SILENCES.md`.

### 6.4 The thirteen new cases

| case | for | what the answer by construction has |
|---|---|---|
| `step_11_two_rows_at_different_steps` | point 17 | H late: S1 and S2 are read at 4,000 steps, S4 at 2,000. S1 and S4 are `not decided` on three seeds and call. Step 11 left R at both steps, H at 4,000 and N at 2,000. S1 `pass` on five seeds at 4,000 steps, S4 `pass` on five seeds at 2,000; S2 has five seeds beside (`pass`) and did not call |
| `best_rule_without_an_entry` | point 19 (a) | `scores.json` has no entry `rule7_L.all`: S1 and S2 cannot be read (third sentence); the other rows as the base |
| `best_rule_without_a_number` | point 19 (a) | the score `L.capillary` of `rule6_L.capillary` is no number: S1 cannot be read; S2 does not read that number and passes |
| `best_rule_is_an_empty_text` | points 12 and 19 (a); the two makings differ here | `rules/rules.json` names the empty text as the best rule of `L.all`: S1 and S2 cannot be read; the other rows as the base |
| `five_seeds_asked_three_d_i` | point 19 (b) | the runs `N_s1` and `N_s2` are not there and seeds 3 and 4 of R and N stand: S4 is `not decided` on three seeds and on five (three d_i of five seeds: no test; as a test on three it would count); no call; S4-K `wiring: not decided; depth: pass` |
| `cut_written_as_3.0` | point 19 (c) | no row is read (second sentence) |
| `cut_written_as_true` | point 19 (c) | no row is read (second sentence): a truth value is not cut 1 |
| `2D-P_not_trained_out_without_runs_of_4000` | point 20 (a) | every word as the base; the differences against 2D-P have no seeds, no sign against 2D-P is said (with its runs of 2,000 steps P.large would differ in sign), and S4-K and S5 say that 2D-P is not trained out |
| `no_rules_json_and_H_without_twin` | point 20 (b) | S1 and S2 cannot be read (third sentence) and hold no word of the guard; the other rows as the base |
| `S4K_wiring_stays_in_one_form` | a planted fault that no case noticed ('either' for 'both' in the fail of the wiring half) | R less N stays in K2 and counts without the largest vessel: `wiring: not decided; depth: pass`; no call |
| `S2x_within_in_one_score` | a planted fault that no case noticed ('either' for 'both' in the sentence of S2x on random physics) | R less X is within 0.02 of 0 in L and not in U: `within_in` is `["L"]`, `counts_in` is `[]`, and neither sentence of S2x is said |
| `S1_fail_in_U` | two sentences of 2.9 that no case said, and a planted fault that no case noticed (the fail of S1 read in L alone) | the best rule of `U.all` scores 0.425 and H is far above it in U: S1 `fail` with `fails_in` `["U"]`, S2 `fail` |
| `S1_nothing_to_learn_in_U` | the same for "the held family leaves nothing to learn" | S1 `not decided` with `nothing_to_learn_in` `["U"]`; S2 `not decided`, `not read: H is no ceiling` for U |

Point 19 (d) has no case: no record shows a helper that cannot be loaded. It is tried by
running a making from a place from which the helper is not found
(`reading/compare/round2/as_the_harness.py --no-helper`).

### 6.5 Where this part had to choose

- `best_rule_without_a_number`: point 19 (a) says "S1 and S2 cannot be read". Read with FORMAT
  2.11 ("the rows that read it"; S2 reads `L.all` and `U.all`), a number that S1 alone reads
  leaves S2 readable. The case is built so; `best_rule_without_an_entry` has the number that
  both read.
- `2D-P_not_trained_out_without_runs_of_4000`: the twin of 4,000 steps is trained and not
  scored, and the twin of 8,000 steps is not there, so `trained_out.json` has `not checked`
  for 2D-P in `at_4000`. That is the record that the queue has not finished.
- `five_seeds_asked_three_d_i`: S4 does not call on three seeds (N lacks seeds 1 and 2), so
  the five seeds stand beside and `word` is the word of three seeds; the case shows the point
  in `word_on_five_seeds` and in the tests of `comparisons_on_five_seeds`.

## 7. Point 21 of A26, and two places that it does not decide, brought in by the comparison of round 3

Written between 17:04 and 17:21 UTC on 5 December 2026, by the stage that held the two makings
against each other for the third time. Point 21 of A26 was written at 16:38 UTC, after part
6. No score existed and no record of the queue was opened. Of the records as they stood before
this part, the files that changed are kept in
`reading/compare/round3/records_as_they_stood.tar.xz`, and the digests of all 117 files in
`reading/compare/round3/records_as_they_stood.sha256`.

### 7.1 FORMAT.md: every place that changed

- The head: one sentence says that point 21 and the two places of 7.5 were brought in after
  the third comparison.
- 2.1 (SILENCES 43). New, after the sentence on a making that cannot load the helper: "The
  helper is the function `caught_nine_in_ten` of that file: it is not loaded either where the
  file gives no function of that name, or ends in an error or ends the process while it is
  loaded (`SILENCES.md`, 43)."
- 1.3 (point 21 (b); SILENCES 42). New, after the sentence that says where the best rule of a
  number stands: "A best rule is one of the rules: its word is `rule` and the digits of the
  rule's number. An empty text names no rule (A26, point 21 (b)), and neither does a word that
  is no rule's: the prior by sample stands beside the rules (`prior_L.all`, `prior_U.all`;
  addendum 1, A.13) and is the best rule of no number (`SILENCES.md`, 42)."
- 2.11, the third sentence of the table. Before: "names no best rule for a number that the
  row reads (S1 reads the four numbers, S2 `L.all` and `U.all`)". Now the bracket goes on: "an
  empty text names none, A26, point 21 (b), and neither does a word that is no rule's, such
  as `prior`: 1.3".

Points 21 (a), (c) and (d) change no word. 2.11 has "the rows that read it" (21 (a)); 2.1 has
"whatever the records hold" (21 (c)); the answers hold no sentences, as the head of
`answers/WORKED.md` says (21 (d)).

### 7.2 SILENCES.md: places 42 and 43 (new)

42: what names a best rule. 43: what "a helper that cannot be loaded" covers. Each has both
readings, the one taken (the harder one) and the words "NOT DECIDED BY A26". The head says
when they were listed. Places 1 to 41 are as they were.

### 7.3 The generator, the answers and the tests

- `make_records.py`: one more way to plant what the harness does not write. `rules_beside`:
  entries that the scores of the rules hold under a key which the harness does not write. A
  case without this key is made as before: the 106 cases that stood have the digests they
  had (every case was made anew for its digest at the end of this round).
- `write_cases.py`, `cases.json`, `digests_of_the_cases.json`: two new cases after the 106.
- `answers/work.py`, `answers/WORKED.md`, `answers/<case>.json`: an answer for each new case.
  Every answer that stood has the bytes it had.
- `test_records.py`: 26 tests, as before. The test of the records of points 19 and 20 holds
  the two new records as well; the test of the format holds the two new sentences of 1.3,
  the new one of 2.1 and places 1 to 43 of `SILENCES.md`.

### 7.4 The two new cases

| case | for | what the answer by construction has |
|---|---|---|
| `best_rule_is_the_prior` | SILENCES 42 (not decided by A26); the two makings differ here | `rules/rules.json` names `prior` as the best rule of `L.all`, and `scores.json` holds `prior_L.all` as the harness writes it (`L.all` 0.15): S1 and S2 cannot be read (third sentence); the other rows as the base. By the other reading R less the prior is 0.47, 0.48, 0.49 and H less the prior 0.49, 0.51, 0.51, and S1 and S2 pass |
| `best_rule_is_an_empty_text_with_an_entry` | point 21 (b); a planted fault that no case noticed (an empty text taken for the name of a best rule) | the best rule of `L.all` is written `""` and an entry `_L.all` stands under `rules` -> `main` with the numbers of `rule7_L.all`: S1 and S2 cannot be read; the other rows as the base |

### 7.5 Where this part had to choose

- **What names a best rule** (SILENCES 42). A26 decides the empty text (point 21 (b)) and a
  best rule without a score (point 19 (a)). It does not speak of a word that is no rule's and
  has an entry in the scores all the same; in the harness's layout that is `prior`. One making
  read the row against that entry, the other took the word for no best rule. Taken: no best
  rule, so the rows cannot be read. Reasons: the best rule is one of the seven rules (protocol,
  4.4), the prior by sample stands beside the rules (addendum 1, A.13), and by the other
  reading a pass of S1 and of S2 is earned against a floor that reads no volume (addendum 2,
  the head: the harder reading). The coordinator confirms or turns it. The queue cannot write
  this state.
- **The word of a rule** is `rule` and digits. The format holds no list of the seven rules:
  a word such as `rule10` with an entry of its own would be read. Which rules there are is the
  harness's.
- `best_rule_is_an_empty_text_with_an_entry`: the case `best_rule_is_an_empty_text` cannot
  tell point 21 (b) from point 19 (a), because no entry stands under `_L.all` there. This case
  plants one, with the numbers of `rule7_L.all`, so that a reading which took the empty text
  for a name would give the words of the base.
- **What "a helper that cannot be loaded" covers** (SILENCES 43; FORMAT 2.1). A26, points 19
  (d) and 21 (c), say what a making does where it cannot load the helper, not which states
  that covers. Both makings end with an error where the file is not there, is no Python,
  ends in an error while it is loaded or has no name `caught_nine_in_ten`. Where that name
  is no function, one making went on and wrote a reading, and where the file ends the
  process with exit code 0, one ended with exit code 0. Taken: these are states of a helper
  that cannot be loaded as well: an exit code that is not 0 and no reading. Reason: the
  helper is the function (protocol, section 5), and no word of a row should come from a
  reading that was made without it. No made-up record can show it; it has no case. The
  coordinator confirms or turns it.

## 8. Points 22 and 23 of A26, and three places that it does not decide, brought in by the comparison of round 4

Written between 18:19 and 18:39 UTC on 5 December 2026, by the stage that held the two makings
against each other for the fourth time. Points 22 and 23 of A26 were written at 17:08 and
17:40 UTC, after part 7. No score existed and no record of the queue was opened. Of the
records as they stood before this part, the files that changed are kept in
`reading/compare/round4/records_as_they_stood.tar.xz`, and the digests of all 119 files in
`reading/compare/round4/records_as_they_stood.sha256`.

### 8.1 FORMAT.md: every place that changed

- The head: the two places that part 7 marked as not decided were decided by points 22 and
  23 as they stood; one sentence says so, and that two places which A26 does not decide
  were brought in after the fourth comparison.
- 1.3 (point 22 (a); SILENCES 44). After "(`SILENCES.md`, 42": "; A26, point 22 (a): any other
  word than `rule` and digits names no best rule). The digits are those of the rule's number
  as the harness writes it, without a zero before it: `rule07` names no rule (`SILENCES.md`,
  44), and neither does a rule's word with something after it." The sentence that follows
  had "`scores.json` does not hold it" and now names what it speaks of: "does not hold
  `best_rule`".
- 2.1 (points 22 (c) and 23; SILENCES 46). After "(`SILENCES.md`, 43": "; A26, points 22 (c)
  and 23). A name that can be called and is no function (an object with a call, a class, a
  built-in) is no function of that name (`SILENCES.md`, 46). A helper that was loaded and
  then fails in a call makes the row that asked for it a row that cannot be read (2.11; A26,
  point 22 (c))."
- 2.11, the third sentence of the table (points 22 (b) and 22 (c)). After "(A26, point 19
  (a)": "; no number is also an infinite value, a value that is not a number, a truth value,
  a text, and an entry that is no object: point 22 (b))"; and after "or the reading of the
  row ends in an error": ", also where the helper, once loaded, fails in a call (A26, point
  22 (c))".

No rule of the format changes for a record that the queue can write.

### 8.2 SILENCES.md: places 35, 42 and 43 (what A26 decided), places 44 to 47 (new)

- The head says when places 42 to 47 were listed and what A26 decided of them.
- 35: two sentences more, for points 21 (a) (row by row) and 22 (b) (what is no number).
- 42 and 43: the words "NOT DECIDED BY A26 ... the coordinator confirms or turns it" are
  replaced by what points 22 (a), 22 (c) and 23 decided: both stand as they were taken.
- 44 (new): the digits of a rule's word (`rule07`). 45 (new): which numbers a rule's word may
  hold (`rule10`). 46 (new): what a function of the helper's file is. 47 (new): a helper that
  ends the process and cannot be stopped from it. Each has both readings, the one taken and
  the words "NOT DECIDED BY A26". Places 1 to 34 and 36 to 41 are as they were.

### 8.3 The generator, the answers and the tests

- `write_cases.py`, `cases.json`, `digests_of_the_cases.json`: two new cases after the 108.
  `make_records.py` did not change. The 108 cases that stood have the digests they had
  (every case was made anew for its digest in this round).
- `answers/work.py`, `answers/WORKED.md`, `answers/<case>.json`: an answer for each new case,
  and four lines more in the head of `WORKED.md`. Every answer that stood has the bytes it
  had.
- `test_records.py`: 26 tests, as before. The test of the records of points 19 and 20 holds
  the two new records as well; the test of the format holds the new sentences of 1.3, 2.1
  and 2.11, places 1 to 47 of `SILENCES.md`, and that four places say "NOT DECIDED BY A26".

### 8.4 The two new cases

| case | for | what the answer by construction has |
|---|---|---|
| `best_rule_with_a_leading_zero` | SILENCES 44 (not decided by A26); the two makings differ here | `rules/rules.json` names `rule07` as the best rule of `L.all`, and `scores.json` holds `rule07_L.all` with the numbers of `rule7_L.all` (`L.all` 0.5): S1 and S2 cannot be read (third sentence); the other rows as the base. By the other reading the rows hold the d_i of the base and pass |
| `best_rule_with_a_line_end` | point 22 (a); two planted faults that no case noticed (the word of a rule matched at its start only; a line end after it let through) | the best rule of `L.capillary` is written `rule6` with a line end after it, and an entry under the key that this word makes stands under `rules` -> `main` with the numbers of `rule6_L.capillary` (`L.capillary` 0.4): S1 cannot be read; S2, which does not read that number, has the word of the base (point 21 (a)) |

### 8.5 Where this part had to choose

- **The digits of a rule's word** (SILENCES 44). A26, point 22 (a), has "the word 'rule' and
  digits, as the harness names its rules (rules.py: rule1 to rule7)". One making read "digits"
  alone and took `rule07` for a name; the other read "as the harness names its rules" with it
  and did not. Taken: `rule07` names no rule, and the rows cannot be read. Reasons: the
  harness writes `rule` and the number, never a zero before it (`rules.py`, `f"rule{rule}"`);
  `FORMAT.md`, 1.3, has "the digits of the rule's number"; and by the other reading a pass of
  S1 and of S2 is read from an entry that the harness cannot write (addendum 2, the head: the
  harder reading; section 4, point 4: where the two makers read differently, both take it).
  The coordinator confirms or turns it. The queue cannot write this state.
- **Which numbers a rule's word may hold** (SILENCES 45). Left as part 7.5 has it: by the
  form of point 22 (a), `rule10` or `rule0` with an entry of its own is read, and both
  makings do so. The harder reading, `rule1` to `rule7` alone, is not taken and is named for
  the coordinator. No case holds it, so that no answer has to be turned.
- **What a function of the helper's file is** (SILENCES 46; FORMAT 2.1). Points 22 (c) and 23
  say "loads without its function" and "whose function is no function". Where the name
  `caught_nine_in_ten` can be called and is no function (an object with a call, a class, a
  built-in function, a function with some arguments set), one making ends with an error and
  the other goes on and writes a reading. Taken: only a function is the helper; anything
  else is a helper that cannot be loaded. Reason: as in part 7.5, no word of a row should
  come from a reading that was made with something else than the function of the frozen
  file. No made-up record can show it; it has no case. The coordinator confirms or turns it.
- **A helper that ends the process and cannot be stopped from it** (SILENCES 47). Named, not
  chosen: both makings end alike, and no reading is written.
- `best_rule_with_a_line_end`: no case told a making that reads the start of the word (or
  lets a line end through) from one that reads the whole word: `prior` and the empty text do
  not begin with a rule's word. The word is planted for `L.capillary`, which S1 alone reads,
  so that the case holds point 21 (a) as well.

## 9. Point 24 of A26, brought in by the comparison of round 5

Written between 19:53 and 20:22 UTC on 5 December 2026, by the stage that held the two makings
against each other for the fifth time. Point 24 of A26 was written at 19:09 UTC, after part
8. No score existed and no record of the queue was opened. Of the records as they stood
before this part, the files that changed are kept in
`reading/compare/round5/records_as_they_stood.tar.xz`, and the digests of all 121 files in
`reading/compare/round5/records_as_they_stood.sha256`.

### 9.1 FORMAT.md: every place that changed

- The head: one sentence more: point 24 decided the two places that part 8 marked as not
  decided, and was brought in after the fifth comparison.
- 1.3 (point 24 (a); SILENCES 44 and 45). "A best rule is one of the rules: its word is `rule`
  and the digits of the rule's number", "(...; A26, point 22 (a): any other word than `rule`
  and digits names no best rule)" and "The digits are those of the rule's number as the
  harness writes it, without a zero before it: `rule07` names no rule (`SILENCES.md`, 44), and
  neither does a rule's word with something after it." are replaced by: "A best rule is one
  of the seven rules: its name is one of the seven words `rule1`, `rule2`, `rule3`, `rule4`,
  `rule5`, `rule6`, `rule7`, spelled exactly so (A26, point 24 (a); protocol, 4.4;
  `rules.RULES`), and each of the seven is a name. Nothing else under `best_rule` names a best
  rule. ... `rule07`, `rule0`, `rule8` and `rule10` name no rule either, nor does one of the
  seven words with anything before or after it, also where `scores.json` holds an entry under
  the key that the word makes (`SILENCES.md`, 44 and 45). The seven words take the place of
  the form "the word `rule` and digits" of A26, point 22 (a)." The sentences on the empty
  text and on the prior by sample stand.
- 2.1 (point 24 (b) and (c); SILENCES 46 to 49). "A name that can be called and is no function
  (an object with a call, a class, a built-in) is no function of that name (`SILENCES.md`,
  46)." is replaced by: "What stands under the name is taken only if it is a function of
  Python defined in that file (a `def`): a class, an object that can be called, a built-in or
  anything else under the name is a helper that cannot be loaded (A26, point 24 (b);
  `SILENCES.md`, 46 and 49). A helper that ends the process, while it is loaded or in a call,
  ends the making with the exit code that the helper gave, 0 among them, and without a
  reading: no making can do otherwise, and "an exit code that is not 0" does not hold in that
  one state (A26, point 24 (c); `SILENCES.md`, 47). Where the file asks Python for the end of
  the process while it is loaded (`sys.exit`), a making can do otherwise: it ends with an
  error (points 22 (c) and 23; `SILENCES.md`, 48)."
- 2.11, the third sentence of the table: "a word that is no rule's, such as `prior`: 1.3"
  became "a word that is none of the seven words `rule1` to `rule7`, such as `prior` or
  `rule8`: 1.3; A26, point 24 (a)".

One rule of the format changes, and only for records that the queue cannot write: `rule0`,
`rule8`, `rule10` and every other word of the form "rule and digits" that is none of the seven
name no best rule now (before: such a word with an entry of its own was read). For a record
that the queue can write nothing changes: `rules.best_rule` names one of `rule1` to `rule7`.

### 9.2 SILENCES.md: places 42 and 44 to 47 (what A26 decided), places 48 to 50 (new)

- The head says that point 24 decided places 44 to 47, and what places 48 to 50 are.
- 42: one sentence more (the seven words take the place of the form of point 22 (a)).
- 44 to 47: the words "NOT DECIDED BY A26 ... the coordinator confirms or turns it" are
  replaced by what point 24 (a), (b) and (c) decided. 45 turns: the reading taken was (a),
  the form; point 24 (a) decided (b), the seven words, and the place now names its cases.
- 48 (new): a file that asks Python for the end of the process while it is loaded. 49 (new):
  what "(a def)" of point 24 (b) covers. 50 (new): a name that the file gives only when it is
  asked. Each has both readings and the words "NOT DECIDED BY A26". None can be reached by a
  record of the queue or by a run under the harness: by point 24 (d) they are for the
  report, no making changes for them and none has a case. In 48 and 49 the two makings read
  alike; in 50 they part.

### 9.3 The generator, the answers and the tests

- `make_records.py`: one key more that a case may plant, `best_rule_in_the_search`: for a
  number, another of the seven rules has the highest score in the search and is named as the
  best rule, as `rules.best_rule` would name it. That is a record that the queue can write.
  Nothing else changed: the 110 cases that stood have the digests they had (the digest of
  every case was computed anew in this round with the file as it stands now).
- `write_cases.py`, `cases.json`, `digests_of_the_cases.json`: five new cases after the 110.
- `answers/work.py`, `answers/WORKED.md`, `answers/<case>.json`: an answer for each new case,
  and five lines more in the head of `WORKED.md`. Every answer that stood has the bytes it
  had.
- `test_records.py`: one test more (27), for the five new records: the best rules of the new
  record that the queue can write are those that `rules.best_rule` gives for its search
  scores, the cases name all seven words between them, and each of the four other records
  names a word that is none of the seven with an entry under its key. The test of the format
  holds the new sentences of 1.3 and 2.1, places 1 to 50 of `SILENCES.md`, that three places
  say "NOT DECIDED BY A26", and that the form of point 22 (a) stands in `FORMAT.md` no more.

### 9.4 The five new cases

| case | for | what the answer by construction has |
|---|---|---|
| `best_rules_are_four_other_rules` | point 24 (a): each of the seven words is a name; a record that the queue can write; four planted faults that no case noticed (one of `rule1`, `rule2`, `rule4`, `rule5` left out of a making's seven words) | the search chose `rule1` (`L.all`), `rule2` (`L.capillary`), `rule4` (`U.all`) and `rule5` (`U.capillary`); on the test eyes they score 0.60, 0.39, 0.31 and 0.24: S1 is `not decided` (R less `rule1` in `L.all` is 0.02, 0.03, 0.04: neither counts nor stays; the three others count; spread 0.01, no seeds), S2 passes (H is a ceiling in both scores); `S1.best_rule` names the four; the other rows as the base |
| `best_rule_is_rule8` | point 24 (a); SILENCES 45; planted faults that no case noticed (the form "rule and digits"; eight words) | `rules/rules.json` names `rule8` as the best rule of `L.all`, with an entry `rule8_L.all` (the numbers of `rule7_L.all`): S1 and S2 cannot be read (third sentence) |
| `best_rule_is_rule10` | point 24 (a); SILENCES 45; a word that begins with one of the seven | `rule10` as the best rule of `U.capillary`, with an entry `rule10_U.capillary` (the numbers of `rule3_U.capillary`): S1 cannot be read; S2, which does not read that number, has the word of the base (point 21 (a)) |
| `best_rule_is_rule0` | point 24 (a); SILENCES 45; a planted fault that no case noticed (the rules counted from 0) | `rule0` as the best rule of `U.all`, with an entry `rule0_U.all` (the numbers of `rule7_U.all`): S1 and S2 cannot be read |
| `best_rule_with_a_blank_before` | point 24 (a): "not a word with anything before or after it"; a planted fault that no case noticed (the word matched at its end only) | `rule6` with a blank before it as the best rule of `L.capillary`, with an entry under the key that it makes: S1 cannot be read; S2 has the word of the base |

### 9.5 Where this part had to choose

- **A file that asks for the end while it is loaded** (SILENCES 48; FORMAT 2.1). Point 24 (c)
  by its letter covers every end "while it is loaded"; points 22 (c) and 23 call the same
  state a helper that cannot be loaded, "an error". Both makings end with exit code 1 where
  Python hands them the end (`sys.exit`) and with the file's own code where it does not
  (`os._exit`). The format is written as both makings read it. No reading is written by
  either reading, and the tie rule does not choose.
- **What "(a def)" covers** (SILENCES 49). Named, not chosen: both makings read it alike, the
  harder way.
- **A name that the file gives only when it is asked** (SILENCES 50). Named, not chosen: the
  two makings part, no run under the harness can reach the state, and by point 24 (d) it is
  for the report.
- `best_rules_are_four_other_rules`: the four words that no case named are planted together,
  each for another number, so that a making that leaves one of them out cannot read S1; the
  score of `rule1` in `L.all` is planted so that the word of S1 is another than the base's
  (a reading that took the entry of `rule7` in its place would pass).
- The three words that are none of the seven stand in three cases and not in one: in one
  case a making that took one of them and not the others would still give a row that cannot
  be read.
