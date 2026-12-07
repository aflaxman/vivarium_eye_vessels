# The answers by construction

For every made-up case of `../cases.json`: the word of every row, set by hand from
the sentences of the protocol and its addenda, and the arithmetic of the row the
case is for (d_i, mean, standard deviation with n - 1, from the planted numbers).
Rows that a case does not speak of have the word of the base, `all_pass`: nothing
that they read was changed, or the reason says why the word holds.

In the files `<case>.json`: `word`, `word_on_three_seeds`, `word_on_five_seeds` and
`two_readings` by row; `seeds_3_and_4_called_for` (the arms, or none); `extra`, whose
keys are `<row>.<key>` of the row's `extra` in `../FORMAT.md` (the base's value where
a case does not speak of it; `S2.word_of_the_score.L` is one entry of that object,
and `S4.rows_disagree_in_sign` is the key of the comparison `R-N.L.all`); and the
arithmetic. Sentences are not listed: they follow from the word and from `extra`.

A case with a row that cannot be read (`../FORMAT.md`, 2.11) has the key
`not_read_because` as well: by row the sentence, or `null`; such a row has the
word `null` and no entry in `extra`. The cases from `S4_within_size_does_not_call`
on were added for amendment A26 of the coordinator, and the answer of
`cut_6_N_trained_again_no_seeds` was worked again by it (`../CHANGED_BY_A26.md`).
The cases from `step_11_two_rows_at_different_steps` on are for its points 17, 19
and 20. A line of arithmetic that ends in `(not read)` shows what a reading would
hold if it read runs that the rule does not read: no comparison has these d_i.
The last two cases were added by the comparison of round 3:
`best_rule_is_the_prior` for a place where the two makings parted and that A26
does not decide, `best_rule_is_an_empty_text_with_an_entry` for its point 21 (b)
(`../CHANGED_BY_A26.md`, part 7). Points 22 and 23 of A26 have since decided the
place of `best_rule_is_the_prior` as its answer has it. The two cases after them
were added by the comparison of round 4: `best_rule_with_a_leading_zero` for a
place where the two makings parted and that A26 does not decide, and
`best_rule_with_a_line_end` for its point 22 (a) (`../CHANGED_BY_A26.md`, part 8).
Point 24 of A26 has since decided the place of `best_rule_with_a_leading_zero` as
its answer has it (one of seven words). The last five cases were added by the
comparison of round 5 for point 24 (a): `best_rules_are_four_other_rules` (each of
the seven words is a name; a record that the queue can write) and four words that
are none of the seven (`../CHANGED_BY_A26.md`, part 9).

## all_pass

For: every row with its pass; the base of every other case.

S1: the four differences from the best rules are 0.11 to 0.14 in every seed, all count at +0.05. S2: H less R is 0.02, 0.03, 0.02 in L and in U, stays at or below 0.05, and H less the rule counts in both. S2x: R less X counts at +0.05 in L. S3: R less Z and X less Z count in L, and e of Z less e of X and of R counts at +0 on the L marks: pass, 'shortcut'. S4: R less N counts at +0.02 in L. S4-K: both halves count in both forms. S5: P.large and K2 count at +0.02 against 2D-V.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.all`: d = +0.12, +0.13, +0.14; mean +0.13000; sd 0.01000; mean + 2 sd +0.15000
- `H-R.L.all`: d = +0.02, +0.03, +0.02; mean +0.02333; sd 0.00577; mean + 2 sd +0.03488
- `H-rule.L.all`: d = +0.14, +0.16, +0.16; mean +0.15333; sd 0.01155; mean + 2 sd +0.17643
- `R-X.L.all`: d = +0.07, +0.07, +0.06; mean +0.06667; sd 0.00577; mean + 2 sd +0.07821
- `R-Z.L.all`: d = +0.17, +0.16, +0.18; mean +0.17000; sd 0.01000; mean + 2 sd +0.19000
- `X-Z.L.all`: d = +0.1, +0.09, +0.12; mean +0.10333; sd 0.01528; mean + 2 sd +0.13388
- `R-Z.U.all`: d = +0.025, +0.025, +0.04; mean +0.03000; sd 0.00866; mean + 2 sd +0.04732
- `Z-X.e.L`: d = +0.2, +0.19, +0.21; mean +0.20000; sd 0.01000; mean + 2 sd +0.22000
- `Z-R.e.L`: d = +0.25, +0.25, +0.28; mean +0.26000; sd 0.01732; mean + 2 sd +0.29464
- `R-N.L.all`: d = +0.05, +0.05, +0.04; mean +0.04667; sd 0.00577; mean + 2 sd +0.05821
- `R-N.K2`: d = +0.11, +0.11, +0.1; mean +0.10667; sd 0.00577; mean + 2 sd +0.11821
- `R-N.K2.without_largest`: d = +0.1, +0.11, +0.08; mean +0.09667; sd 0.01528; mean + 2 sd +0.12722
- `R-2D-V.K2`: d = +0.05, +0.05, +0.04; mean +0.04667; sd 0.00577; mean + 2 sd +0.05821
- `R-2D-V.K2.without_largest`: d = +0.04, +0.05, +0.03; mean +0.04000; sd 0.01000; mean + 2 sd +0.06000
- `R-2D-V.P.large`: d = +0.05, +0.06, +0.04; mean +0.05000; sd 0.01000; mean + 2 sd +0.07000
- `R-2D-V.P.lumen`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## S1_fail

For: S1 fails in L (and S2 fails with it).

S1: R less the rule in L.all is -0.025, -0.015, -0.005: every d_i at or below 0.02, mean + 2 sd = -0.015 + 0.02 = 0.005 <= 0.02: stays. H less the rule is 0.055, 0.075, 0.065: all above 0, mean 0.065 > 0.05, 2 sd = 0.02 < 0.065: counts. Fail, in L. S2: H less R in L is 0.08, 0.09, 0.07: counts at +0.05, and H is a ceiling in L: fail.

| row | word |
|---|---|
| S1 | fail |
| S2 | fail |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.all`: d = -0.025, -0.015, -0.005; mean -0.01500; sd 0.01000; mean + 2 sd +0.00500
- `H-rule.L.all`: d = +0.055, +0.075, +0.065; mean +0.06500; sd 0.01000; mean + 2 sd +0.08500
- `H-R.L.all`: d = +0.08, +0.09, +0.07; mean +0.08000; sd 0.01000; mean + 2 sd +0.10000

## S1_not_decided

For: S1 not decided: R less the rule neither counts nor stays in L.

S1: R less the rule in L.all is 0.02, 0.03, 0.04: mean 0.03 is not above 0.05, and 0.03 and 0.04 are above 0.02: neither counts nor stays. Not decided. Its spread 0.01 is not above 0.025: no seeds. S2: H less the rule in L is 0.04, 0.06, 0.06, mean 0.0533 > 0.05 and > 2 sd = 0.0231: H is still a ceiling, S2 passes.

| row | word |
|---|---|
| S1 | not decided |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.all`: d = +0.02, +0.03, +0.04; mean +0.03000; sd 0.01000; mean + 2 sd +0.05000
- `H-rule.L.all`: d = +0.04, +0.06, +0.06; mean +0.05333; sd 0.01155; mean + 2 sd +0.07643

## S1_nothing_to_learn

For: S1 where the held family leaves nothing to learn in L; S2 where H is no ceiling in L.

S1: R less the rule in L.all stays (as in S1_fail), and H less the rule is -0.005, 0.015, 0.015: a d_i below 0, it does not count. No fail: not decided, with 'the held family leaves nothing to learn' in L. No comparison of S1 is itself not decided: no seeds. S2: H less R stays in both scores, H is no ceiling in L: no pass; nothing counts: not decided, 'not read: H is no ceiling' for L.

| row | word |
|---|---|
| S1 | not decided |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.all`: d = -0.025, -0.015, -0.005; mean -0.01500; sd 0.01000; mean + 2 sd +0.00500
- `H-rule.L.all`: d = -0.005, +0.015, +0.015; mean +0.00833; sd 0.01155; mean + 2 sd +0.03143

## S1_capillary_row_decides

For: the guard of the rows alone decides S1: every row 'all' counts, L capillary does not.

S1: the three other differences count; R less the rule in L.capillary is 0.01, 0.02, 0.03: mean 0.02 is not above 0.05. No pass. No row 'all' stays: no fail. Not decided, by the capillary row alone. Spread 0.01, not above 0.025: no seeds.

| row | word |
|---|---|
| S1 | not decided |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.capillary`: d = +0.01, +0.02, +0.03; mean +0.02000; sd 0.01000; mean + 2 sd +0.04000

## S2_fail

For: S2 fails: H less R counts at +0.05 in L.

S2: H less R in L is 0.08, 0.09, 0.07: all above 0, mean 0.08 > 0.05, 2 sd = 0.02 < 0.08: counts; H less the rule is 0.20, 0.22, 0.21: a ceiling. Fail. S1 reads H only in a fail and passes.

| row | word |
|---|---|
| S1 | pass |
| S2 | fail |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-R.L.all`: d = +0.08, +0.09, +0.07; mean +0.08000; sd 0.01000; mean + 2 sd +0.10000

## S2_not_decided

For: S2 not decided: H less R neither counts nor stays in L.

S2: H less R in L is 0.04, 0.06, 0.04: mean 0.0467 is not above 0.05, and 0.06 is above 0.05: neither. Not decided. Spread 0.0115, not above 0.025: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-R.L.all`: d = +0.04, +0.06, +0.04; mean +0.04667; sd 0.01155; mean + 2 sd +0.06976

## S2_H_no_ceiling

For: S2 where H is no ceiling in U and both scores stay; S1 passes beside it.

S2: in U, H less R is -0.07, -0.07, -0.075: stays at or below 0.05. H less the rule is 0.04, 0.05, 0.055: mean 0.0483 is not above 0.05: H is no ceiling in U. No pass, no fail: not decided, 'not read: H is no ceiling' for U. S1 passes: R is as in the base.

| row | word |
|---|---|
| S1 | pass |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-R.U.all`: d = -0.07, -0.07, -0.075; mean -0.07167; sd 0.00289; mean + 2 sd -0.06589
- `H-rule.U.all`: d = +0.04, +0.05, +0.055; mean +0.04833; sd 0.00764; mean + 2 sd +0.06361

## S2_fail_without_ceiling

For: two readings of S2: H less R counts in L, where H is no ceiling.

S2: H less R in L is 0.08, 0.09, 0.07 and counts at +0.05. H less the rule in L is 0.02, 0.04, 0.03: mean 0.03, no ceiling. The table's cell 'fail' says 'either counts': fail. Its cell 'not decided' says that such a score is 'not read': then L cannot fail the row, U stays with a ceiling, and the row is not decided. Fail against not decided: the word is not decided, and the other word is given. S1: R less the rule in L is -0.06, -0.05, -0.04, stays, and H does not count: not decided, nothing to learn in L.

| row | word |
|---|---|
| S1 | not decided |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-R.L.all`: d = +0.08, +0.09, +0.07; mean +0.08000; sd 0.01000; mean + 2 sd +0.10000
- `H-rule.L.all`: d = +0.02, +0.04, +0.03; mean +0.03000; sd 0.01000; mean + 2 sd +0.05000
- `R-rule.L.all`: d = -0.06, -0.05, -0.04; mean -0.05000; sd 0.01000; mean + 2 sd -0.03000

## S2x_bought_nothing

For: S2x: both scores within 0.02 of 0.

S2x: R less X is 0.005, 0.01, 0.005 in L and 0.005, 0.005, 0.01 in U: every d_i strictly inside 0.02, |mean| + 2 sd = 0.00667 + 0.00577 = 0.0124 <= 0.02: both within. 'Drawing the physics at random bought nothing.' S3 still passes in L: X less Z is 0.165, 0.15, 0.175.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-X.L.all`: d = +0.005, +0.01, +0.005; mean +0.00667; sd 0.00289; mean + 2 sd +0.01244
- `R-X.U.all`: d = +0.005, +0.005, +0.01; mean +0.00667; sd 0.00289; mean + 2 sd +0.01244
- `X-Z.L.all`: d = +0.165, +0.15, +0.175; mean +0.16333; sd 0.01258; mean + 2 sd +0.18850

## S2x_neither

For: S2x: neither sentence.

S2x: R less X in L is 0.03, 0.03, 0.04: mean 0.0333, not above 0.05; not within 0.02. In U it is 0.01, 0.01, 0.02 as in the base: |mean| + 2 sd = 0.0249 > 0.02, not within. Neither sentence. S3 still passes (X less Z in L: 0.14, 0.13, 0.14).

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-X.L.all`: d = +0.03, +0.03, +0.04; mean +0.03333; sd 0.00577; mean + 2 sd +0.04488
- `R-X.U.all`: d = +0.01, +0.01, +0.02; mean +0.01333; sd 0.00577; mean + 2 sd +0.02488

## S3_fail

For: S3 fails: R less Z stays at or below +0.02 in L and in U.

S3: R less Z is 0.01, 0.005, 0.01 in L and in U: every d_i at or below 0.02, mean + 2 sd = 0.00833 + 0.00577 = 0.0141 <= 0.02: both stay. Fail. X is not read.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | fail |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411
- `R-Z.U.all`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## S3_not_decided

For: S3 not decided: R less Z counts in L and X less Z does not.

S3: in L, R less Z counts (0.17, 0.16, 0.18) and X less Z is 0.02, 0.01, 0.01: mean 0.0133, it does not count. In U nothing counts. No pass; R less Z does not stay: no fail. Not decided, and 'the loss of Z cannot be told from that of any one fixed physics'. X less Z in L does not stay either (mean + 2 sd = 0.0249 > 0.02); its spread 0.0058 is not above 0.025: no seeds. S2x: R less X in L is 0.15, 0.15, 0.17, counts.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all`: d = +0.17, +0.16, +0.18; mean +0.17000; sd 0.01000; mean + 2 sd +0.19000
- `X-Z.L.all`: d = +0.02, +0.01, +0.01; mean +0.01333; sd 0.00577; mean + 2 sd +0.02488

## S3_pass_no_shortcut

For: S3 where the pass is earned and the rate e decides the word: no 'shortcut'.

S3: the pass is earned in L as in the base. e of Z less e of X on the L marks is 0.20, -0.01, 0.21: a d_i below 0, it does not count at +0. Pass, without the word 'shortcut'.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `Z-X.e.L`: d = +0.2, -0.01, +0.21; mean +0.13333; sd 0.12423; mean + 2 sd +0.38180
- `Z-R.e.L`: d = +0.25, +0.25, +0.28; mean +0.26000; sd 0.01732; mean + 2 sd +0.29464

## S3_pass_in_U_shortcut

For: S3 passes in L and in U; the word 'shortcut' needs e on the U marks too and has it.

S3: in U, R less Z is 0.11, 0.10, 0.12 and X less Z 0.10, 0.09, 0.10: both count; in L as in the base. The pass is earned in L and in U, so the word needs e on the L marks and on the U marks: Z less X on U is 0.11, 0.13, 0.12, Z less R 0.17, 0.19, 0.18: all four count at +0. Pass, 'shortcut', and the sentence that for U the second part lies outside the mask.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.U.all`: d = +0.11, +0.1, +0.12; mean +0.11000; sd 0.01000; mean + 2 sd +0.13000
- `X-Z.U.all`: d = +0.1, +0.09, +0.1; mean +0.09667; sd 0.00577; mean + 2 sd +0.10821
- `Z-X.e.U`: d = +0.11, +0.13, +0.12; mean +0.12000; sd 0.01000; mean + 2 sd +0.14000
- `Z-R.e.U`: d = +0.17, +0.19, +0.18; mean +0.18000; sd 0.01000; mean + 2 sd +0.20000

## S3_pass_in_U_e_U_fails

For: S3 passes in L and in U; e holds on the L marks and not on the U marks.

S3: the pass is earned in L and in U. e of Z less e of R on the U marks is 0.17, -0.01, 0.18: it does not count. On the L marks both count. The pass was earned in U too, so the word needs the U marks: pass, no 'shortcut'.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `Z-R.e.U`: d = +0.17, -0.01, +0.18; mean +0.11333; sd 0.10693; mean + 2 sd +0.32719
- `Z-R.e.L`: d = +0.25, +0.25, +0.28; mean +0.26000; sd 0.01732; mean + 2 sd +0.29464

## cut_1_own_family

For: cut 1: no own-family test volumes.

Cut 1 takes the own-family volumes: no word changes; the comparisons R.own_family-2D-P.* have no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## cut_2_2D-P

For: cut 2: 2D-P was cut.

Cut 2 takes 2D-P: no word of stage S changes (addendum 1, A.15); every comparison with 2D-P has no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## cut_3_X

For: cut 3: arm X was cut where R less Z counts.

Cut 3 takes X. S3 cannot pass; R less Z counts at +0.05 in L (0.17, 0.16, 0.18): 'not decided: X was cut' (addendum 1, A.9). S2x has no X: no sentence but 'X was cut'.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided: X was cut |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all`: d = +0.17, +0.16, +0.18; mean +0.17000; sd 0.01000; mean + 2 sd +0.19000

## cut_3_X_fail_stands

For: cut 3: a fail of S3 stands without X.

Cut 3, and R less Z stays at or below 0.02 in L and in U (0.01, 0.005, 0.01): a fail stands without X (addendum 1, A.9).

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | fail |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## cut_4_R0

For: cut 4: arm R0 was cut.

Cut 4 takes R0 as well, which enters no reading: the words are those of cut 3.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided: X was cut |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## cut_5_Z_seeds

For: cut 5: seeds 1 and 2 of Z were cut.

Cut 5: Z has seed 0 alone. One d_i has no standard deviation: no test holds, R less Z does not count, so the word is 'not decided' (protocol, section 6: 'S3 is then not decided'), not 'X was cut'. No seeds are called: Z has no three seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## cut_6_N_seeds

For: cut 6: seeds 1 and 2 of N were cut.

Cut 6: N has seed 0 alone. S4 is not decided (section 6: 'S4 likewise'); the wiring half of S4-K reads N and is not decided; the depth half reads R and 2D-V and passes. S3 as in cut 5.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | not decided |
| S4-K | wiring: not decided; depth: pass |
| S5 | pass |


## S4_fail

For: S4 fails: both scores within 0.02 of 0.

S4: R less N is 0.005, 0.01, 0.005 in L and 0.005, 0.005, 0.01 in U: strictly inside 0.02, |mean| + 2 sd = 0.0124 <= 0.02: both within. Fail. With the thresholds of eye 6006 both are within too (0.01, 0.005, 0.01): the same word.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | fail |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.005, +0.01, +0.005; mean +0.00667; sd 0.00289; mean + 2 sd +0.01244
- `R-N.U.all`: d = +0.005, +0.005, +0.01; mean +0.00667; sd 0.00289; mean + 2 sd +0.01244

## S4_calls_seeds

For: S4 not decided with a spread above half the margin: seeds 3 and 4 are called.

S4: R less N in L is 0.02, 0.01, 0.04: mean 0.0233 > 0.02 and all above 0, but 2 sd = 0.0306 is above the mean: it does not count; 0.04 is not within 0.02. In U (0.015, 0.015, 0.01) it is within and does not count. Not decided. The spread of L, 0.0153, is above half the margin, 0.01: seeds 3 and 4 are called for R and N.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.02, +0.01, +0.04; mean +0.02333; sd 0.01528; mean + 2 sd +0.05388
- `R-N.U.all`: d = +0.015, +0.015, +0.01; mean +0.01333; sd 0.00289; mean + 2 sd +0.01911

## S4_five_seeds_pass

For: the same on five seeds, decided by them: pass.

S4 on three seeds: not decided, seeds called (as S4_calls_seeds). On five seeds R less N in L is 0.02, 0.01, 0.04, 0.04, 0.04: all above 0, mean 0.03 > 0.02, sd 0.01414, 2 sd = 0.0283 < 0.03: counts. Pass, decided on five seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all on five seeds`: d = +0.02, +0.01, +0.04, +0.04, +0.04; mean +0.03000; sd 0.01414; mean + 2 sd +0.05828

## S4_five_seeds_not_decided

For: the same on five seeds, still not decided.

S4 on five seeds: R less N in L is 0.02, 0.01, 0.04, 0.05, 0.005: mean 0.025, sd 0.01936, 2 sd = 0.0387 above the mean: it does not count, and 0.04 and 0.05 are not within. U is within. Still not decided: that is the result.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all on five seeds`: d = +0.02, +0.01, +0.04, +0.05, +0.005; mean +0.02500; sd 0.01936; mean + 2 sd +0.06373

## five_seeds_beside

For: five seeds of arms whose readings were decided on three: printed beside, no word changes.

Every row was decided on three seeds and stands (addendum 1, A.15, point 3). S4, S4-K and S5 have five seeds of all their arms: the five-seed numbers are given beside. On five seeds the depth half of S4-K would not count (R less 2D-V in K2: 0.05, 0.05, 0.04, -0.12, -0.12) and S5 would not pass (P.large: 0.05, 0.06, 0.04, -0.07, -0.07; it does not stay either): 'wiring: pass; depth: not decided' and 'not decided' on five seeds, and no word changes.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-2D-V.K2 on five seeds`: d = +0.05, +0.05, +0.04, -0.12, -0.12; mean -0.02000; sd 0.09138; mean + 2 sd +0.16276
- `R-2D-V.P.large on five seeds`: d = +0.05, +0.06, +0.04, -0.07, -0.07; mean +0.00200; sd 0.06611; mean + 2 sd +0.13421
- `R-N.L.all on five seeds`: d = +0.05, +0.05, +0.04, +0.05, +0.05; mean +0.04800; sd 0.00447; mean + 2 sd +0.05694

## S4_not_decided_no_call

For: S4 not decided with a small spread: no seeds are called.

S4: R less N in L is 0.012, 0.024, 0.018: mean 0.018 is not above 0.02; 0.024 is not within. U is within. Not decided. The spread 0.006 is not above 0.01: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.012, +0.024, +0.018; mean +0.01800; sd 0.00600; mean + 2 sd +0.03000

## S4_tubes_teach_more

For: S4 where N counts above R.

S4: R less N in L is -0.04, -0.04, -0.025: all below 0, mean -0.035 < -0.02, 2 sd = 0.0173 < 0.035: it counts at -0.02. Not decided, and 'tubes teach more'. A comparison that counts with the sign turned is itself decided: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = -0.04, -0.04, -0.025; mean -0.03500; sd 0.00866; mean + 2 sd -0.01768

## S4_depends_on_threshold

For: S4 passes with the thresholds of tube field 7006 and fails with those of eye 6006.

S4 passes with N's own thresholds (the base). With the thresholds of eye 6006, R less N is 0.005, 0.01, 0.005 in L and 0.005, 0.005, 0.01 in U: both within, a fail. The reading holds with the first and not with the second: the word stays pass, and the report says that it depends on where the threshold was set.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all.eye6006`: d = +0.005, +0.01, +0.005; mean +0.00667; sd 0.00289; mean + 2 sd +0.01244

## S4_within_ends

For: two readings of 'within': every d_i of L exactly at +0.02.

S4: R less N in L is 0.02 three times: the mean is not above 0.02, it does not count. 'Every d_i lies between -b and +b': with the ends it is within (sd 0, size 0.02 <= 0.02) and S4 fails, U being within; without the ends it is not, and S4 is not decided. Fail against not decided: not decided, and the other word is given.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.02, +0.02, +0.02; mean +0.02000; sd 0.00000; mean + 2 sd +0.02000

## S4_within_size

For: two readings of 'the size of the mean plus twice the standard deviation'.

S4: R less N in L is -0.018, -0.004, -0.011: mean -0.011, sd 0.007. |mean| + 2 sd = 0.025 > 0.02: not within. |mean + 2 sd| = 0.003 <= 0.02: within by the other reading, and then S4 fails, U being within. It does not count at -0.02 (mean -0.011). Not decided, and the other word is given. Spread 0.007: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = -0.018, -0.004, -0.011; mean -0.01100; sd 0.00700; mean + 2 sd +0.00300

## S4K_wiring_fail

For: S4-K wiring fails: stays at or below +0.02 in both forms.

S4-K, wiring: R less N is 0.01, 0.005, 0.01 in K2 and in K2 without the largest vessel: mean + 2 sd = 0.0141 <= 0.02 in both forms: fail. Depth as in the base.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: fail; depth: pass |
| S5 | pass |

- `R-N.K2`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411
- `R-N.K2.without_largest`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## S4K_largest_vessel_decides

For: the guard of the largest vessel alone decides: wiring counts in the first form of K2 and not without the largest vessel (the two forms disagree).

S4-K, wiring: K2 counts (0.11, 0.11, 0.10). Without the largest vessel R less N is 0.005, 0.02, -0.015: it does not count, and it does not stay (mean + 2 sd = 0.0385). A difference in K counts only in both forms: not decided. Spread 0.0176, not above 0.025: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: not decided; depth: pass |
| S5 | pass |

- `R-N.K2.without_largest`: d = +0.005, +0.02, -0.015; mean +0.00333; sd 0.01756; mean + 2 sd +0.03845

## S4K_depth_fail

For: S4-K depth fails: counts at -0.02 in both forms.

S4-K, depth: R less 2D-V is -0.04, -0.05, -0.03 in K2 and -0.05, -0.04, -0.06 without the largest vessel: both count at -0.02: depth hurts, fail. S5: K2 does not count; P.large counts: pass, on P.large alone. Against 2D-P, R less the reference stays above 0 in K2 (0.03, 0.02, 0.02; 0.02, 0.03, 0.01): the signs differ in both forms, and both rows say '2D-P was tested in the physics it was taught in'.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: fail |
| S5 | pass |

- `R-2D-V.K2`: d = -0.04, -0.05, -0.03; mean -0.04000; sd 0.01000; mean + 2 sd -0.02000
- `R-2D-V.K2.without_largest`: d = -0.05, -0.04, -0.06; mean -0.05000; sd 0.01000; mean + 2 sd -0.03000

## S4K_depth_forms_disagree

For: S4-K depth not decided: the two forms of K2 disagree.

S4-K, depth: R less 2D-V in K2 is 0.01, 0.01, 0.015: mean 0.0117, not above 0.02; without the largest vessel it counts (0.04, 0.05, 0.03). The two forms disagree: not decided. Spread 0.0029: no seeds. S5 passes on P.large alone.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | pass |

- `R-2D-V.K2`: d = +0.01, +0.01, +0.015; mean +0.01167; sd 0.00289; mean + 2 sd +0.01744

## S5_fail

For: S5 fails: every one of the four stays at or below +0.02.

S5: against 2D-V every difference is 0.005 to 0.01 (P.lumen, P.large, P.capillary, K2 in both forms): mean + 2 sd = 0.0141 <= 0.02 in each: all four stay. Fail. S4-K depth: K2 counts in neither direction: not decided.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | fail |

- `R-2D-V.P.large`: d = +0.005, +0.01, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411
- `R-2D-V.K2`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411
- `R-2D-V.K2.without_largest`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## S5_not_decided

For: S5 not decided.

S5: P.large is 0.02, 0.02, 0.01: mean 0.0167, not above 0.02; mean + 2 sd = 0.0282 > 0.02: neither. K2 does not count in its first form. No label counts and one does not stay: not decided. Spread 0.0058, not above 0.01: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | not decided |

- `R-2D-V.P.large`: d = +0.02, +0.02, +0.01; mean +0.01667; sd 0.00577; mean + 2 sd +0.02821

## S5_passes_against_2D-V_only

For: S5 where one label passes against one reference only: against 2D-V, not 2D-P.

S5: P.large counts against 2D-V (0.05, 0.06, 0.04). Against 2D-P it is -0.02, -0.02, -0.015. 2D-V decides (addendum 1, A.10): pass, and the sentence '2D-P was tested in the physics it was taught in', because the signs differ.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-2D-P.P.large`: d = -0.02, -0.02, -0.015; mean -0.01833; sd 0.00289; mean + 2 sd -0.01256

## S5_counts_against_2D-P_only

For: S5 where one label counts against 2D-P only: 2D-P is read by no rule.

S5: against 2D-V all four stay (as S5_fail). Against 2D-P, P.large is 0.10, 0.11, 0.09 and counts; no rule reads 2D-P. Fail.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | fail |

- `R-2D-P.P.large`: d = +0.1, +0.11, +0.09; mean +0.10000; sd 0.01000; mean + 2 sd +0.12000

## S5_fail_K2_first_form

For: two readings of the fail of S5: K2 stays in its first form only.

S5: the three labels and K2 in its first form stay. K2 without the largest vessel is 0.02, 0.025, 0.01: 0.025 is above 0.02, it does not stay, and its mean 0.0183 does not count. If the fail reads K2 in its first form: fail. If in both forms: not decided. Not decided, and the other word is given.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | not decided |

- `R-2D-V.K2.without_largest`: d = +0.02, +0.025, +0.01; mean +0.01833; sd 0.00764; mean + 2 sd +0.03361

## not_trained_out_then_out

For: an arm that is not trained out at 2,000 steps and is at 4,000: S3 from 4,000 steps.

Z is not trained out at 2,000 steps: S3 is read from the runs of 4,000 steps of R, Z and X, which are trained out. There R less Z is 0.01, 0.005, 0.01 in L and in U: both stay: fail. The numbers of 2,000 steps (a pass) stand beside. The other rows have arms that are trained out and are read at 2,000 steps.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | fail |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all at 4,000 steps`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## not_trained_out_at_4000

For: the guard 'trained out' alone decides: the numbers of 4,000 steps would pass S3.

Z is not trained out at 4,000 steps either. At 4,000 steps R less Z (0.16, 0.15, 0.17) and X less Z (0.10, 0.09, 0.11) count in L: the numbers would pass. The word is 'not decided: not trained out' (protocol, 4.2).

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided: not trained out |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all at 4,000 steps`: d = +0.16, +0.15, +0.17; mean +0.16000; sd 0.01000; mean + 2 sd +0.18000

## trained_out_not_checked

For: an arm of a reading without its twin: no word.

Z has no word: S3 says 'trained out: not checked' and is given no word (protocol, section 6).

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | trained out: not checked |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## edge_d_exactly_0

For: a d_i of exactly 0.

S1: R less the rule in U.capillary is 0, 0.01, 0.02. The first d_i is not above 0, and the mean 0.01 is not above 0.05: it does not count. Not decided. (With three seeds a d_i of 0 never decides alone: the mean is then never above twice the standard deviation.) It does not stay (mean + 2 sd = 0.03); spread 0.01: no seeds.

| row | word |
|---|---|
| S1 | not decided |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.U.capillary`: d = +0, +0.01, +0.02; mean +0.01000; sd 0.01000; mean + 2 sd +0.03000

## edge_mean_at_margin

For: a mean exactly at its margin: R less N in L is 0.015, 0.02, 0.025.

S4: R less N in L is 0.015, 0.02, 0.025: all above 0, 2 sd = 0.01, and the mean is exactly 0.02, which is not above 0.02: it does not count. 0.025 is not within. U is within. Not decided. (In binary floating point the three differences sum to a mean a hair above 0.02; the decimal numbers of the record decide.) No seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.015, +0.02, +0.025; mean +0.02000; sd 0.00500; mean + 2 sd +0.03000

## edge_mean_twice_sd

For: a mean exactly twice the standard deviation: R less N in L is 0.02, 0.04, 0.06.

S4: R less N in L is 0.02, 0.04, 0.06: mean 0.04, sd 0.02, and the mean is exactly twice the standard deviation, not above it: it does not count. Not within. Not decided. The spread 0.02 is above 0.01: seeds 3 and 4 are called for R and N.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.02, +0.04, +0.06; mean +0.04000; sd 0.02000; mean + 2 sd +0.08000

## edge_d_at_b

For: a d_i exactly at b: R less Z is 0.02 in every seed, in L and in U.

S3: R less Z is 0.02 in every seed, in L and in U. 'At or below b' holds at b: every d_i is at 0.02 and mean + 2 sd = 0.02 <= 0.02: both stay. Fail. (Three seeds with one d_i at b and the others below cannot stay: mean + 2 sd is then above b.)

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | fail |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all`: d = +0.02, +0.02, +0.02; mean +0.02000; sd 0.00000; mean + 2 sd +0.02000
- `R-Z.U.all`: d = +0.02, +0.02, +0.02; mean +0.02000; sd 0.00000; mean + 2 sd +0.02000

## edge_three_equal_d

For: three equal d_i: H less R in L is 0.03 three times, R less N in L 0.05 three times.

S2: H less R in L is 0.03 three times: sd 0, mean + 2 sd = 0.03 <= 0.05: stays; pass as in the base. S4: R less N in L is 0.05 three times: all above 0, mean 0.05 > 0.02 and above twice a standard deviation of 0: counts; pass.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-R.L.all`: d = +0.03, +0.03, +0.03; mean +0.03000; sd 0.00000; mean + 2 sd +0.03000
- `R-N.L.all`: d = +0.05, +0.05, +0.05; mean +0.05000; sd 0.00000; mean + 2 sd +0.05000

## edge_no_number_one_seed

For: a score that is no number in one seed.

S3: L.all of seed 1 of Z is no number. R less Z and X less Z in L have no d_i for that seed: no test on them holds (the harder of two readings). No pass in L; in U nothing counts; no fail, because L does not stay. Not decided. No spread: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## edge_rows_disagree_in_sign

For: a row where 'all' and 'capillary' disagree in sign.

S4: R less N counts in the row 'all' of L (0.05, 0.05, 0.04); in the capillary row it is -0.02 in every seed. The word is the row 'all''s: pass. The comparison says that the rows disagree in sign, and the sentence is attached.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.capillary`: d = -0.02, -0.02, -0.02; mean -0.02000; sd 0.00000; mean + 2 sd -0.02000

## guard_not_checked_N

For: the guard 'trained out' on S4 and S4-K: arm N has no twin, and no key of the two rows holds a word of the reading.

N has no twin. S4 and S4-K read N: each says 'trained out: not checked' and is given no word (protocol, section 6; section 5, guard 1: no word from arms that were not trained out). That holds for every key that holds a word of the reading: the word with the thresholds of eye 6006, and the two halves of S4-K, the depth half too, because the guard holds for the row. The differences are given all the same. No seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | trained out: not checked |
| S4-K | trained out: not checked |
| S5 | pass |


## S3_e_not_decided_no_seeds

For: the rate e calls no seeds: S3 not decided with small spreads, and a test on e that is not decided.

S3 as in S3_not_decided: R less Z counts in L, X less Z (0.02, 0.01, 0.01) does not; not decided, and no difference in L or U has a spread above 0.025. e of Z less e of X on the L marks is 0.20, -0.01, 0.21: it does not count at +0, and its spread is above half of its margin 0. The rate e calls no seeds (addendum 2, section 4, point 4): none are called.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `X-Z.L.all`: d = +0.02, +0.01, +0.01; mean +0.01333; sd 0.00577; mean + 2 sd +0.02488
- `Z-X.e.L`: d = +0.2, -0.01, +0.21; mean +0.13333; sd 0.12423; mean + 2 sd +0.38180

## S3_counts_in_different_scores

For: S3: R less Z counts in L only and X less Z counts in U only: no pass.

S3: in L, R less Z counts (0.17, 0.16, 0.18) and X less Z does not (0.02, 0.01, 0.01). In U, X less Z counts (0.06, 0.06, 0.07) and R less Z does not (0.025, 0.025, 0.04: mean 0.03). The pass needs both in one score (addendum 1, A.9): no pass. R less Z does not stay: no fail. Not decided, with 'the loss of Z cannot be told' for L. Spreads 0.0087 and 0.0058, not above 0.025: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `X-Z.U.all`: d = +0.06, +0.06, +0.07; mean +0.06333; sd 0.00577; mean + 2 sd +0.07488
- `R-Z.U.all`: d = +0.025, +0.025, +0.04; mean +0.03000; sd 0.00866; mean + 2 sd +0.04732
- `X-Z.L.all`: d = +0.02, +0.01, +0.01; mean +0.01333; sd 0.00577; mean + 2 sd +0.02488

## S3_stays_in_one_score

For: S3: R less Z stays in U only: no fail.

S3: in U, R less Z is 0.01, 0.005, 0.01 and stays at or below 0.02. In L it is 0.03 in every seed: not above 0.05, and above 0.02: neither. The fail needs L and U (addendum 1, A.9): no fail. Nothing counts: no pass. Not decided. The spread of L is 0: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all`: d = +0.03, +0.03, +0.03; mean +0.03000; sd 0.00000; mean + 2 sd +0.03000
- `R-Z.U.all`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## S4K_depth_hurts_in_one_form

For: S4-K depth: counts at -0.02 in the first form of K2 only; a difference that is decided calls no seeds, whatever its spread.

S4-K, depth: R less 2D-V in K2 is -0.05, -0.07, -0.10: every d_i below 0, mean -0.0733 below -0.02, 2 sd = 0.0503 below 0.0733: it counts at -0.02. Without the largest vessel it counts at +0.02 (0.04, 0.05, 0.03). 'Depth hurts' needs both forms (addendum 1, A.10): not decided. Each of the two differences is decided by itself, so none calls seeds, though the spread 0.0252 is above 0.01. S5 passes on P.large alone. The sign against 2D-P differs in K2.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | pass |

- `R-2D-V.K2`: d = -0.05, -0.07, -0.1; mean -0.07333; sd 0.02517; mean + 2 sd -0.02300
- `R-2D-V.K2.without_largest`: d = +0.04, +0.05, +0.03; mean +0.04000; sd 0.01000; mean + 2 sd +0.06000

## S5_K2_first_form_counts_alone

For: the guard of the largest vessel alone decides S5: K2 counts in its first form only, and no label counts.

S5: the three labels stay (P.large 0.005, 0.01, 0.01). K2 counts in its first form (0.05, 0.05, 0.04) and stays without the largest vessel (0.01, 0.005, 0.01): K2 does not count in both forms, so it is none of 'at least one of the four' (addendum 1, A.10; guard 2). No pass. K2 does not stay in its first form: no fail, by either reading of the fail. Not decided. Every difference of S5 is decided by itself: no seeds. S4-K depth: not decided, spread 0.0029: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | not decided |

- `R-2D-V.K2`: d = +0.05, +0.05, +0.04; mean +0.04667; sd 0.00577; mean + 2 sd +0.05821
- `R-2D-V.K2.without_largest`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## S4K_depth_calls_seeds

For: a half of S4-K that is not decided calls seeds 3 and 4, for the three arms of the row.

S4-K, depth: R less 2D-V in K2 is 0.01, 0.05, 0.02: mean 0.0267 above 0.02, but 2 sd = 0.0416 is above the mean: it counts in neither direction. Not decided, and its spread 0.0208 is above half the margin, 0.01: seeds 3 and 4 are called, for the three arms of the row (addendum 2, section 4, point 4). The wiring half passes and stands. S5 passes on P.large alone: it was decided and calls none.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | pass |

- `R-2D-V.K2`: d = +0.01, +0.05, +0.02; mean +0.02667; sd 0.02082; mean + 2 sd +0.06830

## S3_five_seeds_e_on_five

For: S3 called and decided on five seeds: the tests on e read five d_i too.

S3 on three seeds: R less Z in L is 0.17, 0.05, 0.18: mean 0.1333, 2 sd = 0.1447 above the mean: it does not count, and it does not stay. Not decided; spread 0.0723 above 0.025: seeds 3 and 4 are called for R, Z and X. On five seeds R less Z in L is 0.17, 0.05, 0.18, 0.18, 0.18 (mean 0.152, 2 sd = 0.1144) and X less Z is 0.10, 0.04, 0.12, 0.11, 0.11 (mean 0.096, 2 sd = 0.0642): both count in L: pass, decided on five seeds. The tests on e read five d_i too (addendum 2, section 4, point 4): e of Z less e of X on the L marks is 0.20, 0.19, 0.21, -0.02, 0.20: a d_i below 0, it does not count: no 'shortcut', though the three seeds alone would give it. S2x has five seeds of R and X beside it and no word; on three seeds R less X in L is 0.07, 0.01, 0.06, mean 0.0467: it does not count.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all`: d = +0.17, +0.05, +0.18; mean +0.13333; sd 0.07234; mean + 2 sd +0.27802
- `R-Z.L.all on five seeds`: d = +0.17, +0.05, +0.18, +0.18, +0.18; mean +0.15200; sd 0.05718; mean + 2 sd +0.26637
- `X-Z.L.all on five seeds`: d = +0.1, +0.04, +0.12, +0.11, +0.11; mean +0.09600; sd 0.03209; mean + 2 sd +0.16019
- `Z-X.e.L on five seeds`: d = +0.2, +0.19, +0.21, -0.02, +0.2; mean +0.15600; sd 0.09864; mean + 2 sd +0.35328
- `Z-R.e.L on five seeds`: d = +0.25, +0.25, +0.28, +0.05, +0.26; mean +0.21800; sd 0.09471; mean + 2 sd +0.40742

## S1_calls_seeds

For: S1 not decided with a spread above half the margin: seeds 3 and 4 are called.

S1: R less the rule in L.capillary is 0.02, 0.10, 0.13: mean 0.0833, 2 sd = 0.1137 above the mean: it does not count; 0.10 is above 0.02: it does not stay. The other three count. Not decided, and the spread 0.0569 is above 0.025: seeds 3 and 4 are called for R and H.

| row | word |
|---|---|
| S1 | not decided |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.capillary`: d = +0.02, +0.1, +0.13; mean +0.08333; sd 0.05686; mean + 2 sd +0.19706

## S2_calls_seeds

For: S2 not decided with a spread above half the margin: seeds 3 and 4 are called.

S2: H less R in L is 0.04, 0.11, 0.04: mean 0.0633, 2 sd = 0.0808 above the mean: it does not count; 0.11 is above 0.05: it does not stay. H is a ceiling in L (H less the rule 0.16, 0.24, 0.18 counts). Not decided, and the spread 0.0404 is above 0.025: seeds 3 and 4 are called for H and R.

| row | word |
|---|---|
| S1 | pass |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-R.L.all`: d = +0.04, +0.11, +0.04; mean +0.06333; sd 0.04041; mean + 2 sd +0.14416
- `H-rule.L.all`: d = +0.16, +0.24, +0.18; mean +0.19333; sd 0.04163; mean + 2 sd +0.27660

## S5_calls_seeds

For: S5 not decided with a spread above half the margin: seeds 3 and 4 are called.

S5: P.large is 0.005, 0.07, 0.01: mean 0.0283, 2 sd = 0.0723 above the mean: it does not count; 0.07 is above 0.02: it does not stay. K2 counts in its first form only. No pass, no fail: not decided, and the spread 0.0362 is above 0.01: seeds 3 and 4 are called for R and 2D-V. S4-K depth: not decided, spread 0.0029: no seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | not decided |

- `R-2D-V.P.large`: d = +0.005, +0.07, +0.01; mean +0.02833; sd 0.03617; mean + 2 sd +0.10068

## guard_not_checked_Z_sentences

For: a word of the guard 'trained out' carries no sentence of a word: Z has no twin where R less Z counts and X less Z does not.

Z has no twin: S3 says 'trained out: not checked' and is given no word. The numbers are those of S3_not_decided (R less Z counts in L, X less Z does not), but the sentence 'the loss of Z cannot be told from that of any one fixed physics' belongs to a word 'not decided' and is not said beside the guard's word: S3 carries 'the stack as built is not written' and nothing else. No seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | trained out: not checked |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `X-Z.L.all`: d = +0.02, +0.01, +0.01; mean +0.01333; sd 0.00577; mean + 2 sd +0.02488

## cut_6_N_trained_again_no_seeds

For: cut 6 with N not trained out: the queue trains seeds 1 and 2 of N with 4,000 steps, S4 is read on three seeds and is not decided with a large spread; the cut took seeds of N, so no seeds 3 and 4 are called (the queue refuses them).

Cut 6 took seeds 1 and 2 of N (and X whole). N is not trained out at 2,000 steps, so R, N and 2D-V are trained with 4,000 steps on three seeds (queue, step 7b). A26, point 13: after a cut of seeds 1 and 2 of N, S4 and the wiring half of S4-K are 'not decided' whatever runs stand (protocol, section 6: 'S4 likewise'); the runs of 4,000 steps are given beside and earn no pass and no fail. So S4 is not decided, with either set of thresholds (with those of eye 6006 R less N in L would count: 0.08, 0.08, 0.07), and S4-K is 'wiring: not decided; depth: pass', though R less N counts in both forms of K2 at 4,000 steps; the depth half reads R and 2D-V and is read as it is. In L, R less N is 0.02, 0.01, 0.04 with a spread of 0.0153, above 0.01: no seeds 3 and 4 all the same, for either row: the cut took seeds of an arm of the row, and the queue refuses step 11 for it (run_queue.arms_of_step_11: 'seeds 1 and 2 of arm N were cut'). S3: from cut 5 it is not decided. S2x has no X.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | not decided |
| S4-K | wiring: not decided; depth: pass |
| S5 | pass |

- `R-N.L.all at 4,000 steps`: d = +0.02, +0.01, +0.04; mean +0.02333; sd 0.01528; mean + 2 sd +0.05388
- `R-N.U.all at 4,000 steps`: d = +0.015, +0.015, +0.01; mean +0.01333; sd 0.00289; mean + 2 sd +0.01911

## S4_within_size_does_not_call

For: A26 (1): S4 is 'fail' by the other reading of 'the size': it calls no seeds, though its spread is above half the margin and five seeds would pass.

S4 on three seeds: R less N in L is -0.019, -0.019, 0.002: mean -0.012, sd 0.0121. |mean| + 2 sd = 0.0362 > 0.02: not within; a d_i is above 0, so it does not count at -0.02. In U (0.015, 0.016, 0.017) it is within and does not count. Not decided. By the other reading of 'the size', |mean + 2 sd| = 0.0122 <= 0.02: L is within too and S4 fails: the other word is given. L is not decided and its spread is above half the margin, 0.01: as the format stood, seeds 3 and 4 were called, and on five seeds U counts (0.015, 0.016, 0.017, 0.03, 0.03: mean 0.0216, 2 sd = 0.0154): 'pass'. By A26, point 1, a row that is 'fail' on three seeds by another reading of a place of FORMAT 2.8 was decided by that reading and calls none: not called, the word is that of three seeds, and the word of five seeds stands beside. The thresholds of eye 6006 give the same numbers and the same word.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = -0.019, -0.019, +0.002; mean -0.01200; sd 0.01212; mean + 2 sd +0.01225
- `R-N.U.all`: d = +0.015, +0.016, +0.017; mean +0.01600; sd 0.00100; mean + 2 sd +0.01800
- `R-N.U.all on five seeds`: d = +0.015, +0.016, +0.017, +0.03, +0.03; mean +0.02160; sd 0.00770; mean + 2 sd +0.03700
- `R-N.L.all on five seeds`: d = -0.019, -0.019, +0.002, -0.01, -0.01; mean -0.01120; sd 0.00864; mean + 2 sd +0.00609

## S5_fail_K2_first_form_does_not_call

For: A26 (1): S5 is 'fail' by the other reading of its fail: it calls no seeds, though five seeds would pass; the depth half of S4-K reads the same difference and calls.

S5 on three seeds: the three labels are 0.019 in every seed: they stay and do not count. K2 is 0, 0.005, 0.01: it stays. K2 without the largest vessel is -0.02, 0.01, 0.04: 0.04 is above 0.02, it does not stay, and it does not count. No pass; the fail in both forms of K2 does not hold: not decided. If the fail reads K2 in its first form only: fail, and the other word is given. K2 without the largest vessel is not decided with a spread of 0.03, above 0.01: as the format stood, seeds were called, and on five seeds P.lumen counts (0.019 three times, 0.03, 0.03: mean 0.0234, 2 sd = 0.0120): 'pass'. By A26, point 1: not called; the word of five seeds stands beside. S4-K: the wiring half passes; the depth half reads the same two differences and is not decided, and K2 without the largest vessel calls for it (no place of FORMAT 2.8 is a place of S4-K): seeds 3 and 4 are called for R, N and 2D-V. Step 11 was started for S5 only: N has no seeds 3 and 4, S4-K keeps the word of three seeds and says that seeds are called.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | not decided |

- `R-2D-V.P.lumen`: d = +0.019, +0.019, +0.019; mean +0.01900; sd 0.00000; mean + 2 sd +0.01900
- `R-2D-V.K2`: d = +0, +0.005, +0.01; mean +0.00500; sd 0.00500; mean + 2 sd +0.01500
- `R-2D-V.K2.without_largest`: d = -0.02, +0.01, +0.04; mean +0.01000; sd 0.03000; mean + 2 sd +0.07000
- `R-2D-V.P.lumen on five seeds`: d = +0.019, +0.019, +0.019, +0.03, +0.03; mean +0.02340; sd 0.00602; mean + 2 sd +0.03545

## S4_within_both_places

For: A26 (1): S4 is 'fail' only by both other readings of 'within' together: the pair is listed, and the row calls no seeds.

S4: R less N in L is -0.02, -0.02, 0.005: mean -0.0117, sd 0.0144. Two d_i lie exactly at -0.02, and |mean| + 2 sd = 0.0405: not within. With the ends alone the size is still 0.0405; with the other size alone (|mean + 2 sd| = 0.0172) the ends still lie outside: neither place alone changes the word. Both together make L within; U (0.001, 0.002, 0.003) is within: fail. So the pair is listed (A26, point 1; FORMAT 2.8). The word is not decided; L is not decided with a spread above 0.01, and the row calls no seeds all the same, because it is 'fail' by another reading of 2.8.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = -0.02, -0.02, +0.005; mean -0.01167; sd 0.01443; mean + 2 sd +0.01720
- `R-N.U.all`: d = +0.001, +0.002, +0.003; mean +0.00200; sd 0.00100; mean + 2 sd +0.00400

## S4_within_both_places_five_seeds

For: A26 (1): the same with seeds 3 and 4 planted so that five seeds would pass.

S4 on three seeds as in S4_within_both_places, with U 0.015, 0.016, 0.017 (within; with U 0.001, 0.002, 0.003 no two further seeds can make U count): not decided, 'fail' by the two other readings of 'within' together, no seeds called. Seeds 3 and 4 stand all the same, and on five seeds U counts (mean 0.0216, 2 sd = 0.0154): the word of five seeds, 'pass', stands beside and changes nothing.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = -0.02, -0.02, +0.005; mean -0.01167; sd 0.01443; mean + 2 sd +0.01720
- `R-N.U.all`: d = +0.015, +0.016, +0.017; mean +0.01600; sd 0.00100; mean + 2 sd +0.01800
- `R-N.U.all on five seeds`: d = +0.015, +0.016, +0.017, +0.03, +0.03; mean +0.02160; sd 0.00770; mean + 2 sd +0.03700

## S4K_wiring_did_not_call

For: A26 (2): S4-K on five seeds, called by its depth half: the wiring half did not call and would pass on five seeds; its word is 'not decided'.

S4-K on three seeds. Wiring: R less N is 0.03, 0.035, 0.04 in both forms of K2: mean 0.035 is not above 0.05, and no d_i is at or below 0.02: not decided; spread 0.005, not above 0.025: this half does not call. Depth: R less 2D-V in K2 is 0, 0.02, 0.04: a d_i is not above 0 and the mean 0.02 is not above 0.02: not decided; spread 0.02, above 0.01: this half calls, for R, N and 2D-V. On five seeds the wiring half counts in both forms (0.03, 0.035, 0.04, 0.08, 0.08: mean 0.053, 2 sd = 0.0498): 'pass'; the depth half does not count (0, 0.02, 0.04, 0.02, 0.02): 'not decided'. A26, point 2: the half that called takes its word from five seeds: depth not decided. The half that did not call keeps its word of three seeds only where five seeds give the same; here they differ (not decided, pass), so its word is 'not decided', and both words are shown. S5 passed on three seeds on P.large alone and stands; S4 passed and stands.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: not decided; depth: not decided |
| S5 | pass |

- `R-N.K2`: d = +0.03, +0.035, +0.04; mean +0.03500; sd 0.00500; mean + 2 sd +0.04500
- `R-2D-V.K2`: d = +0, +0.02, +0.04; mean +0.02000; sd 0.02000; mean + 2 sd +0.06000
- `R-N.K2 on five seeds`: d = +0.03, +0.035, +0.04, +0.08, +0.08; mean +0.05300; sd 0.02490; mean + 2 sd +0.10280
- `R-N.K2.without_largest on five seeds`: d = +0.03, +0.035, +0.04, +0.08, +0.08; mean +0.05300; sd 0.02490; mean + 2 sd +0.10280
- `R-2D-V.K2 on five seeds`: d = +0, +0.02, +0.04, +0.02, +0.02; mean +0.02000; sd 0.01414; mean + 2 sd +0.04828

## S4K_depth_did_not_call

For: A26 (2): S4-K on five seeds, called by its wiring half: the depth half did not call, passed on three seeds and does not on five; its word is 'not decided'.

S4-K on three seeds. Wiring: R less N in K2 is 0.02, 0.10, 0.06: mean 0.06, 2 sd = 0.08 above the mean: it does not count, and it does not stay: not decided; spread 0.04, above 0.025: this half calls. Depth: 0.05, 0.05, 0.04 and 0.04, 0.05, 0.03 count: pass; this half does not call. On five seeds the wiring half counts in both forms (K2: 0.02, 0.10, 0.06, 0.07, 0.07: mean 0.064, 2 sd = 0.0576): 'pass', decided on five seeds. The depth half on five seeds: 0.05, 0.05, 0.04, -0.12, -0.12: it counts in neither direction: 'not decided'. A26, point 2: the half that did not call keeps its pass only where five seeds give the same word; they do not, so its word is 'not decided', and both words are shown. The row was decided on five seeds, so what stands beside its word is of five seeds: there the mean of R less 2D-V is below 0 in both forms of K2 and that of R less 2D-P (three seeds) above 0: the sign differs. S5 passed on three seeds and stands; on five seeds it would not.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: not decided |
| S5 | pass |

- `R-N.K2`: d = +0.02, +0.1, +0.06; mean +0.06000; sd 0.04000; mean + 2 sd +0.14000
- `R-N.K2 on five seeds`: d = +0.02, +0.1, +0.06, +0.07, +0.07; mean +0.06400; sd 0.02881; mean + 2 sd +0.12162
- `R-N.K2.without_largest on five seeds`: d = +0.1, +0.11, +0.08, +0.09, +0.09; mean +0.09400; sd 0.01140; mean + 2 sd +0.11680
- `R-2D-V.K2 on five seeds`: d = +0.05, +0.05, +0.04, -0.12, -0.12; mean -0.02000; sd 0.09138; mean + 2 sd +0.16276
- `R-2D-V.K2.without_largest on five seeds`: d = +0.04, +0.05, +0.03, -0.13, -0.13; mean -0.02800; sd 0.09338; mean + 2 sd +0.15876

## S2_not_read_does_not_call

For: A26 (3): a score of S2 that is 'not read: H is no ceiling' calls no seeds, though H less R is not decided there with a spread above half the margin.

S2: H less the best rule in L is 0.03, 0.04, 0.05: mean 0.04, not above 0.05: H is no ceiling in L, and L is 'not read: H is no ceiling'. H less R in L is -0.012, 0.008, 0.04: it does not count and does not stay (mean + 2 sd = 0.0645), spread 0.0262, above 0.025. In U, H is a ceiling (0.12, 0.14, 0.16) and H less R (0.01, 0.02, 0.03) stays. No pass, no fail: not decided. A26, point 3: the difference of a score that is not read does not call: no seeds. S1: R less the rule in L is 0.042, 0.032, 0.01: it does not count and does not stay: not decided; spread 0.0164, not above 0.025: no seeds. N, X and Z were moved with R: S2x, S3 and S4 have the differences of the base.

| row | word |
|---|---|
| S1 | not decided |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-rule.L.all`: d = +0.03, +0.04, +0.05; mean +0.04000; sd 0.01000; mean + 2 sd +0.06000
- `H-R.L.all`: d = -0.012, +0.008, +0.04; mean +0.01200; sd 0.02623; mean + 2 sd +0.06446
- `H-R.U.all`: d = +0.01, +0.02, +0.03; mean +0.02000; sd 0.01000; mean + 2 sd +0.04000
- `R-rule.L.all`: d = +0.042, +0.032, +0.01; mean +0.02800; sd 0.01637; mean + 2 sd +0.06074
- `R-N.L.all`: d = +0.05, +0.05, +0.04; mean +0.04667; sd 0.00577; mean + 2 sd +0.05821
- `R-Z.L.all`: d = +0.17, +0.16, +0.18; mean +0.17000; sd 0.01000; mean + 2 sd +0.19000
- `R-X.L.all`: d = +0.07, +0.07, +0.06; mean +0.06667; sd 0.00577; mean + 2 sd +0.07821

## S2_not_read_does_not_call_five_seeds

For: A26 (3): the same with seeds 3 and 4 planted so that five seeds would pass.

S2 on three seeds as in S2_not_read_does_not_call: not decided, no seeds called (A26, point 3). Seeds 3 and 4 of H and R stand all the same. On five seeds H is a ceiling in L (0.03, 0.04, 0.05, 0.09, 0.09: mean 0.06, 2 sd = 0.0566) and H less R stays in L (-0.012, 0.008, 0.04, 0.01, 0.01: mean + 2 sd = 0.0484) and in U: the word of five seeds is 'pass'. It stands beside and changes nothing: as the format stood, the row would have called and passed. S1 on five seeds: R less the rule in L is 0.042, 0.032, 0.01, 0.08, 0.08: mean 0.0488, not above 0.05: not decided.

| row | word |
|---|---|
| S1 | not decided |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `H-R.L.all`: d = -0.012, +0.008, +0.04; mean +0.01200; sd 0.02623; mean + 2 sd +0.06446
- `H-rule.L.all on five seeds`: d = +0.03, +0.04, +0.05, +0.09, +0.09; mean +0.06000; sd 0.02828; mean + 2 sd +0.11657
- `H-R.L.all on five seeds`: d = -0.012, +0.008, +0.04, +0.01, +0.01; mean +0.01120; sd 0.01858; mean + 2 sd +0.04836
- `H-R.U.all on five seeds`: d = +0.01, +0.02, +0.03, +0.02, +0.02; mean +0.02000; sd 0.00707; mean + 2 sd +0.03414
- `R-rule.L.all on five seeds`: d = +0.042, +0.032, +0.01, +0.08, +0.08; mean +0.04880; sd 0.03074; mean + 2 sd +0.11029

## edge_run_missing_two_seeds

For: A26 (4): no test on two d_i: a run is missing without a cut.

The run N_s2 is not there, and no cut took it. R less N has two d_i: in L 0.05, 0.06 (mean 0.055, sd 0.0071), which would count at +0.02 if two were enough. The tests of section 5 take three (or five) runs of an arm (protocol, 12.7; A26, point 4): every test of a comparison with two d_i is false. S4: not decided, with both sets of thresholds. S4-K: the wiring half reads N: not decided; the depth half passes. No seeds are called: N has no three seeds.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: not decided; depth: pass |
| S5 | pass |


## S4_calls_and_R_was_trained_again

For: A26 (5): S4 is read at 2,000 steps and calls seeds 3 and 4 while R was trained again for S1 and S2; before step 11.

H is not trained out at 2,000 steps: R and H are trained again, and S1 and S2 are read at 4,000 steps, where both pass (H less R is 0.02, 0.03, 0.02 in L and in U). S4 reads R and N, which are trained out at 2,000 steps: it is read at 2,000 steps, and is not decided with a spread above half the margin, as in S4_calls_seeds: seeds 3 and 4 are called for R and N. Step 11 has not run: called, not trained.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.02, +0.01, +0.04; mean +0.02333; sd 0.01528; mean + 2 sd +0.05388
- `H-R.L.all at 4,000 steps`: d = +0.02, +0.03, +0.02; mean +0.02333; sd 0.00577; mean + 2 sd +0.03488

## S4_calls_and_R_was_trained_again_step_11_at_4000

For: A26 (5): the same after a step 11 that made seeds 3 and 4 of R at 4,000 steps only: runs of other steps are not read as the row's.

As S4_calls_and_R_was_trained_again, after a step 11 that gave R its seeds 3 and 4 with 4,000 steps, the steps of its three scored seeds (R_s3_4000, R_s4_4000), and N its seeds at 2,000. S4 is read at 2,000 steps and never reads runs of other steps (A26, point 5): it has no five seeds. Called, not trained, the word of three seeds. Had the runs of 4,000 steps been read as the row's, R less N in L would be 0.02, 0.01, 0.04, 0.04, 0.04 and count.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.02, +0.01, +0.04; mean +0.02333; sd 0.01528; mean + 2 sd +0.05388

## S4_calls_and_R_was_trained_again_step_11_at_2000

For: A26 (5): the same after a step 11 that made seeds 3 and 4 of R at 2,000 steps, the steps of the row: five seeds.

As S4_calls_and_R_was_trained_again, after a step 11 that gave R its seeds 3 and 4 at 2,000 steps, the steps of the row. S4 has five seeds: R less N in L is 0.02, 0.01, 0.04, 0.04, 0.04: mean 0.03, 2 sd = 0.0283 < 0.03: counts. Pass, decided on five seeds; with the thresholds of eye 6006 it counts too (0.02, 0.01, 0.035, 0.035, 0.035: mean 0.027, 2 sd = 0.0230).

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all on five seeds`: d = +0.02, +0.01, +0.04, +0.04, +0.04; mean +0.03000; sd 0.01414; mean + 2 sd +0.05828

## S4_pass_and_tubes_teach_more

For: A26 (8): S4 passes in L while N counts above R in U: 'tubes teach more' is said beside the pass.

S4: R less N in L is 0.03 in every seed: it counts at +0.02: pass. In U it is -0.03 in every seed: N counts above R (it counts at -0.02). A26, point 8: 'tubes teach more' is said wherever N counts above R, beside a pass too: a pass that is earned in one score while the tubes win in the other does not stand without that sentence. The thresholds of eye 6006 give the same numbers.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all`: d = +0.03, +0.03, +0.03; mean +0.03000; sd 0.00000; mean + 2 sd +0.03000
- `R-N.U.all`: d = -0.03, -0.03, -0.03; mean -0.03000; sd 0.00000; mean + 2 sd -0.03000

## R_late_2D-P_is_held_against_R_at_4000

For: A26 (9): R is not trained out at 2,000 steps: a comparison with 2D-P reads R at 4,000 steps, as the row does, and 2D-P at 2,000.

R is not trained out at 2,000 steps: every arm of every row but 2D-P is trained again, and every row is read at 4,000 steps, where the numbers are those of the base but for K2: R less 2D-V is 0.03 in every seed and counts; every row passes. A26, point 9: a comparison with 2D-P reads R as the row reads it, at 4,000 steps, and 2D-P at 2,000 steps, where it is trained out: R less 2D-P in K2 is 0.02 in every seed, above 0 like R less 2D-V: the sign does not differ, and nothing is said of it. (With R at 2,000 steps it would be -0.01 in every seed, and the sentence would be said.)

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-2D-V.K2 at 4,000 steps`: d = +0.03, +0.03, +0.03; mean +0.03000; sd 0.00000; mean + 2 sd +0.03000
- `R at 4,000 steps less 2D-P at 2,000, K2`: d = +0.02, +0.02, +0.02; mean +0.02000; sd 0.00000; mean + 2 sd +0.02000
- `R at 2,000 steps less 2D-P at 2,000, K2 (not read)`: d = -0.01, -0.01, -0.01; mean -0.01000; sd 0.00000; mean + 2 sd -0.01000

## 2D-P_trained_again

For: A26 (9): 2D-P is not trained out at 2,000 steps and is at 4,000: a comparison with 2D-P reads its runs of 4,000 steps.

2D-P is not trained out at 2,000 steps; it enters no row, so it is trained again by itself and no row changes its steps. A26, point 9: a comparison with 2D-P then reads its runs of 4,000 steps: R less 2D-P in P.large is -0.02, -0.02, -0.015, below 0, where R less 2D-V is above 0: the sign differs, and S5 says '2D-P was tested in the physics it was taught in'. (With its runs of 2,000 steps: 0.03, 0.04, 0.02, and nothing would be said.) At 4,000 steps 2D-P is trained out. No word changes: 2D-P is read by no rule.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R less 2D-P at 4,000 steps, P.large`: d = -0.02, -0.02, -0.015; mean -0.01833; sd 0.00289; mean + 2 sd -0.01256
- `R less 2D-P at 2,000 steps, P.large (not read)`: d = +0.03, +0.04, +0.02; mean +0.03000; sd 0.01000; mean + 2 sd +0.05000

## 2D-P_not_trained_out_at_4000

For: A26 (9): 2D-P is not trained out at 2,000 steps nor at 4,000: no row loses its word, and S4-K and S5 say that 2D-P is not trained out.

As 2D-P_trained_again, and the twin of 8,000 steps says that 2D-P is not trained out at 4,000 steps either. 2D-P is an arm of no row: the guard takes no word. Its runs of 4,000 steps are read, and S4-K and S5 carry the sentence that 2D-P is not trained out (A26, point 9).

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R less 2D-P at 4,000 steps, P.large`: d = -0.02, -0.02, -0.015; mean -0.01833; sd 0.00289; mean + 2 sd -0.01256

## no_scores_json

For: A26 (12): scores.json does not stand: no row can be read.

scores.json does not stand. No row can be read: each has the two keys of A26, point 12, and no word.

| row | word |
|---|---|
| S1 | no word: scores.json does not stand or holds no runs |
| S2 | no word: scores.json does not stand or holds no runs |
| S2x | no word: scores.json does not stand or holds no runs |
| S3 | no word: scores.json does not stand or holds no runs |
| S4 | no word: scores.json does not stand or holds no runs |
| S4-K | no word: scores.json does not stand or holds no runs |
| S5 | no word: scores.json does not stand or holds no runs |


## scores_json_holds_no_runs

For: A26 (12): scores.json holds no runs: no row can be read.

scores.json stands and has nothing under 'runs'. No row can be read (A26, point 12).

| row | word |
|---|---|
| S1 | no word: scores.json does not stand or holds no runs |
| S2 | no word: scores.json does not stand or holds no runs |
| S2x | no word: scores.json does not stand or holds no runs |
| S3 | no word: scores.json does not stand or holds no runs |
| S4 | no word: scores.json does not stand or holds no runs |
| S4-K | no word: scores.json does not stand or holds no runs |
| S5 | no word: scores.json does not stand or holds no runs |


## scores_json_is_no_json

For: A26 (12): scores.json cannot be read as JSON: it holds no runs.

scores.json stands and its text is no JSON: it holds no runs. No row can be read (A26, point 12).

| row | word |
|---|---|
| S1 | no word: scores.json does not stand or holds no runs |
| S2 | no word: scores.json does not stand or holds no runs |
| S2x | no word: scores.json does not stand or holds no runs |
| S3 | no word: scores.json does not stand or holds no runs |
| S4 | no word: scores.json does not stand or holds no runs |
| S4-K | no word: scores.json does not stand or holds no runs |
| S5 | no word: scores.json does not stand or holds no runs |


## no_test_eyes_begun_json

For: A26 (12): test_eyes_begun.json does not stand: no row can be read.

test_eyes_begun.json does not stand: no cut is known, and a reading whose cut is not known is none. No row can be read (A26, point 12).

| row | word |
|---|---|
| S1 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2x | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S3 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4-K | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S5 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |


## cut_7

For: A26 (12): the cut is no number from 0 to 6: no row can be read.

test_eyes_begun.json names cut 7; the cuts are 0 to 6. No row can be read (A26, point 12).

| row | word |
|---|---|
| S1 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2x | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S3 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4-K | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S5 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |


## no_trained_out_json

For: A26 (12) and (14): trained_out.json does not stand: a rule says what follows, every row is 'trained out: not checked', and no key holds a word of the reading.

trained_out.json does not stand. A rule of the format says what follows (FORMAT 2.5; A26, point 12): no arm has an entry, and every row says 'trained out: not checked' and is given no word. A26, point 14: no key of a row holds a word of the reading: the word with the thresholds of eye 6006 and the two halves of S4-K hold the guard's word. The differences are given all the same. (What passes_on of S5 holds under the guard is not set here: SILENCES 30.)

| row | word |
|---|---|
| S1 | trained out: not checked |
| S2 | trained out: not checked |
| S2x | trained out: not checked |
| S3 | trained out: not checked |
| S4 | trained out: not checked |
| S4-K | trained out: not checked |
| S5 | trained out: not checked |


## no_rules_json

For: A26 (12): rules/rules.json does not stand: S1 and S2, which read the best rules, cannot be read; the other rows are given.

rules/rules.json does not stand: the best rule of no number is known, and no rule of the format says what follows. S1 and S2 read the best rules and cannot be read: a 'not decided' of S1 would say that S1 has not failed, which no score bears out. The other rows read no rule and are given: the words of the base (A26, point 12; SILENCES 27).

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## cut_6_N_trained_again_would_pass

For: A26 (13): cut 6 with N not trained out: three seeds of N stand at 4,000 steps and their numbers would pass S4 and the wiring half of S4-K; both are 'not decided'.

Cut 6 took seeds 1 and 2 of N. N is not trained out at 2,000 steps, so the queue trained R, N and 2D-V with 4,000 steps on three seeds, and at 4,000 steps R less N counts in L (0.05, 0.05, 0.04) and in both forms of K2. A26, point 13: after a cut of seeds 1 and 2 of N, S4 and the wiring half of S4-K are 'not decided' whatever runs stand (protocol, section 6: 'S4 likewise'): the runs are given beside and earn no pass and no fail, with either set of thresholds. The depth half reads R and 2D-V and is read as it is: pass. No seeds are called. S3: cut 5 holds too: not decided. S2x has no X.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | not decided |
| S4-K | wiring: not decided; depth: pass |
| S5 | pass |

- `R-N.L.all at 4,000 steps`: d = +0.05, +0.05, +0.04; mean +0.04667; sd 0.00577; mean + 2 sd +0.05821
- `R-N.K2 at 4,000 steps`: d = +0.11, +0.11, +0.1; mean +0.10667; sd 0.00577; mean + 2 sd +0.11821

## cut_5_Z_trained_again_would_fail

For: A26 (13): cut 5 with Z not trained out: three seeds of Z stand at 4,000 steps and R less Z stays in L and in U; S3 is 'not decided', not 'fail'.

Cut 5 took seeds 1 and 2 of Z (and X whole). Z is not trained out at 2,000 steps, so the queue trained R and Z with 4,000 steps on three seeds, and there R less Z stays at or below 0.02 in L and in U (0.01, 0.005, 0.01): by the numbers a fail, which stands without X. A26, point 13: after a cut of seeds 1 and 2 of Z, S3 is 'not decided' whatever runs stand (protocol, section 6): the runs earn no fail. No seeds are called.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all at 4,000 steps`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411
- `R-Z.U.all at 4,000 steps`: d = +0.01, +0.005, +0.01; mean +0.00833; sd 0.00289; mean + 2 sd +0.01411

## cut_5_Z_trained_again_would_count

For: A26 (13): the same where R less Z counts at 4,000 steps; S3 is 'not decided', not 'not decided: X was cut'.

As cut_5_Z_trained_again_would_fail, but at 4,000 steps R less Z counts in L (0.16, 0.15, 0.17): by the numbers 'not decided: X was cut'. A26, point 13: the word is 'not decided' whatever runs stand; the row says that seeds 1 and 2 of Z were cut.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-Z.L.all at 4,000 steps`: d = +0.16, +0.15, +0.17; mean +0.16000; sd 0.01000; mean + 2 sd +0.18000

## guard_not_checked_N_five_seeds

For: A26 (14): the guard 'trained out' on a row that has five seeds: the word on five seeds is the guard's word too.

N has no twin: S4 and S4-K say 'trained out: not checked'. Seeds 3 and 4 of R, N and 2D-V stand, so both rows have five seeds and their differences on five seeds are given; by the numbers S4 would pass on five seeds. A26, point 14: no key of the row holds a word of the reading: the word on five seeds is the guard's word too, as are the word with the thresholds of eye 6006 and the two halves of S4-K. S5 does not read N: it passed on three seeds and stands; on five seeds it would not be decided.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | trained out: not checked |
| S4-K | trained out: not checked |
| S5 | pass |

- `R-N.L.all on five seeds`: d = +0.05, +0.05, +0.04, +0.05, +0.05; mean +0.04800; sd 0.00447; mean + 2 sd +0.05694

## guard_not_trained_out_N_at_4000

For: A26 (14): the guard's other word on S4 and S4-K: N is not trained out at 4,000 steps, the numbers of 4,000 steps would pass, and no key holds a word of the reading.

N is not trained out at 2,000 steps: R, N and 2D-V are trained again, and S4 and S4-K are read at 4,000 steps, where the numbers are those of the base and would pass. The twin of 8,000 steps says that N is not trained out at 4,000 steps either: both rows say 'not decided: not trained out' (protocol, 4.2). A26, point 14: the word with the thresholds of eye 6006 and the two halves of S4-K hold that word too. S5 reads R and 2D-V, which are trained out at 2,000 steps: it is read at 2,000 steps and passes.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided: not trained out |
| S4-K | not decided: not trained out |
| S5 | pass |

- `R-N.L.all at 4,000 steps`: d = +0.05, +0.05, +0.04; mean +0.04667; sd 0.00577; mean + 2 sd +0.05821

## step_11_two_rows_at_different_steps

For: A26 (17): two rows call that read R at different steps (H late: S1 at 4,000 steps, S4 at 2,000); R has runs of step 11 at both steps, and each row finds its own five seeds.

H is not trained out at 2,000 steps: R and H are trained again, and S1 and S2 are read at 4,000 steps; S4 reads R and N at 2,000 steps. S1 at 4,000 steps: R less the rule in L.capillary is 0.02, 0.06, 0.08: mean 0.0533, 2 sd = 0.0611 > mean, it does not count; 0.06 is above 0.02, it does not stay. The other three count, no row 'all' stays: not decided; sd 0.0306 is above 0.025: S1 calls seeds 3 and 4 of R and H. S4 at 2,000 steps: R less N in L is 0.02, 0.01, 0.04, not decided, sd 0.0153 above 0.01: S4 calls seeds 3 and 4 of R and N. A26, point 17: step 11 trains each arm at the steps of the row that called it, so R has runs of step 11 at both steps (R_s3, R_s4 and R_s3_4000, R_s4_4000), H at 4,000 steps and N at 2,000, and each row takes seeds 3 and 4 at its own steps and no others. S1 on five seeds at 4,000 steps: L.capillary 0.02, 0.06, 0.08, 0.06, 0.07: mean 0.058 > 0.05, 2 sd = 0.0456 < mean, all above 0: counts, and the other three count: pass, decided on five seeds. S4 on five seeds at 2,000 steps: 0.02, 0.01, 0.04, 0.04, 0.04: mean 0.03, 2 sd = 0.0283: counts: pass, decided on five seeds. (With R's runs of 4,000 steps in the place of seeds 3 and 4, S4 would read 0.08 and 0.08.) S2 reads H and R at 4,000 steps and passed on three seeds; it has five seeds too, H less R is 0.02, 0.03, 0.02, 0.02, 0.02 in L and in U and stays: pass on five seeds, shown beside. No other row has seeds 3 and 4 of all its arms.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.capillary at 4,000 steps`: d = +0.02, +0.06, +0.08; mean +0.05333; sd 0.03055; mean + 2 sd +0.11443
- `R-rule.L.capillary on five seeds`: d = +0.02, +0.06, +0.08, +0.06, +0.07; mean +0.05800; sd 0.02280; mean + 2 sd +0.10361
- `H-R.L.all on five seeds`: d = +0.02, +0.03, +0.02, +0.02, +0.02; mean +0.02200; sd 0.00447; mean + 2 sd +0.03094
- `R-N.L.all on five seeds`: d = +0.02, +0.01, +0.04, +0.04, +0.04; mean +0.03000; sd 0.01414; mean + 2 sd +0.05828

## best_rule_without_an_entry

For: A26 (19 (a)): rules/rules.json names a best rule for L.all and scores.json has no entry for it under rules -> main: S1 and S2 cannot be read.

rules/rules.json names rule7 as the best rule of L.all, and scores.json has no entry rule7_L.all under rules -> main. A26, point 19 (a): the row is read as where rules.json names no best rule for that number: S1 and S2, which read the best rule of L.all, cannot be read and have no word. (With d_i that are no numbers S1 would come out 'not decided', which says that S1 has not failed; no score bears that out.) The other rows read no rule and have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_without_a_number

For: A26 (19 (a)): the entry of the best rule of L.capillary stands and its score is no number: S1, which reads that number, cannot be read; S2 does not read it and is given.

The entry rule6_L.capillary stands under rules -> main and its score L.capillary is no number. A26, point 19 (a): 'no entry for that rule, or no number'. S1 reads the four numbers and cannot be read. S2 reads the best rules of L.all and of U.all alone (FORMAT 2.11): it is read, and passes as in the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## five_seeds_asked_three_d_i

For: A26 (19 (b)): a difference asked on five seeds that has three d_i (seeds 0, 3 and 4) gets no test: three numbers of five seeds earn no word.

The runs N_s1 and N_s2 are not there. On three seeds R less N has one d_i: no test, S4 is not decided, and the wiring half of S4-K too; no seeds are called for a row whose arm lacks seeds 1 and 2. Seeds 3 and 4 of R and N stand all the same, so S4 has five seeds: R less N in L has the three d_i 0.02, 0.04, 0.04 (seeds 0, 3 and 4). A26, point 19 (b): a test is made on five d_i where five seeds are asked, and on nothing else: no test, and the word on five seeds is 'not decided'. (As a test on three d_i it would count: mean 0.0333, 2 sd = 0.0231.) The depth half of S4-K reads R and 2D-V and passes.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | not decided |
| S4-K | wiring: not decided; depth: pass |
| S5 | pass |

- `R-N.L.all on five seeds`: d = +0.02, +0.04, +0.04; mean +0.03333; sd 0.01155; mean + 2 sd +0.05643

## cut_written_as_3.0

For: A26 (19 (c)): the cut is a whole number written as one: a cut written 3.0 is no number of cuts, and no row is read.

test_eyes_begun.json has the cut written 3.0. A26, point 19 (c): the cut is a whole number written as one, without a point and without an exponent; 3.0 is no number of cuts. No row is read, with the second sentence of point 12.

| row | word |
|---|---|
| S1 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2x | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S3 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4-K | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S5 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |


## cut_written_as_true

For: A26 (19 (c)): a truth value is no number of cuts: no row is read.

test_eyes_begun.json has the cut written true. A26, point 19 (c): a truth value is no number of cuts (it is not cut 1). No row is read.

| row | word |
|---|---|
| S1 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S2x | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S3 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S4-K | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |
| S5 | no word: test_eyes_begun.json does not stand or its cut is no number from 0 to 6 |


## 2D-P_not_trained_out_without_runs_of_4000

For: A26 (20 (a)): 2D-P is not trained out at 2,000 steps and has no scored runs of 4,000 steps (a record that the queue has not finished): its differences have no seeds, its runs of 2,000 steps are not read in their place, and S4-K and S5 say that 2D-P is not trained out.

2D-P is not trained out at 2,000 steps, and of its runs of 4,000 steps only the twin stands, trained and not scored: scores.json has no run of 2D-P at 4,000 steps. A26, point 20 (a): the differences against 2D-P have no seeds, and its runs of 2,000 steps are not read in their place. So no sign against 2D-P is known and nothing is said of one. (With its runs of 2,000 steps R less 2D-P in P.large would be -0.02, -0.02, -0.015, below 0 where R less 2D-V is above 0.) S4-K and S5 say that 2D-P is not trained out. No word changes: 2D-P is read by no rule.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R less 2D-P at 2,000 steps, P.large (not read)`: d = -0.02, -0.02, -0.015; mean -0.01833; sd 0.00289; mean + 2 sd -0.01256

## no_rules_json_and_H_without_twin

For: A26 (20 (b)): a row that cannot be read and stands under a word of the guard as well: it cannot be read, with the two keys and no word of the guard.

rules/rules.json does not stand, and H has no twin. S1 and S2 read H and the best rules: by the guard they would say 'trained out: not checked', and by the record they cannot be read. A26, point 20 (b): such a row cannot be read; it has the two keys of point 12 and no word of the guard. The other rows do not read H and have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_is_an_empty_text

For: A26 (12, 19 (a)): rules/rules.json names an empty text as the best rule of L.all: no rule is named and no entry of the scores is its: S1 and S2 cannot be read.

rules/rules.json names the empty text as the best rule of L.all. The harness writes a word such as rule7 there; an empty text names no rule (FORMAT 2.11), and scores.json has no entry '_L.all' under rules -> main (A26, point 19 (a)): by either sentence S1 and S2, which read the best rule of L.all, cannot be read. The other rows have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## S4K_wiring_stays_in_one_form

For: the fail of the wiring half asks both forms of K2: R less N stays in the first form and counts in the second: not decided.

S4-K, wiring: R less N in K2 is 0.01, 0.015, 0.01: every d_i at or below 0.02, mean + 2 sd = 0.0117 + 0.0058 = 0.0174 <= 0.02: it stays. Without the largest vessel it is 0.10, 0.11, 0.08 and counts at +0.05. The pass asks that both forms count and the fail that both stay (protocol, section 5, row S4-K: 'in both forms'): neither holds, the wiring half is not decided. Neither difference is itself not decided (one stays, one counts): no seeds. The depth half and S5 read R and 2D-V and are as in the base.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: not decided; depth: pass |
| S5 | pass |

- `R-N.K2`: d = +0.01, +0.015, +0.01; mean +0.01167; sd 0.00289; mean + 2 sd +0.01744
- `R-N.K2.without_largest`: d = +0.1, +0.11, +0.08; mean +0.09667; sd 0.01528; mean + 2 sd +0.12722

## S2x_within_in_one_score

For: S2x: 'both within 0.02 of 0': R less X is within in L and not in U, and the sentence that drawing the physics at random bought nothing is not said.

S2x: R less X in L is 0.005, 0.005, 0.01: every d_i strictly between -0.02 and +0.02, |mean| + 2 sd = 0.0067 + 0.0058 = 0.0124 <= 0.02: within. In U it is 0.01, 0.01, 0.02 as in the base: 0.02 is not strictly between, not within. 'Both within 0.02 of 0' (protocol, section 5, row S2x) does not hold, and nothing counts: neither sentence of S2x is said. S3: X less Z in L is 0.165, 0.155, 0.17 and still counts: pass, as in the base.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-X.L.all`: d = +0.005, +0.005, +0.01; mean +0.00667; sd 0.00289; mean + 2 sd +0.01244
- `R-X.U.all`: d = +0.01, +0.01, +0.02; mean +0.01333; sd 0.00577; mean + 2 sd +0.02488
- `X-Z.L.all`: d = +0.165, +0.155, +0.17; mean +0.16333; sd 0.00764; mean + 2 sd +0.17861

## S1_fail_in_U

For: S1 fails in U, not in L (and S2 fails with it): the fail reads 'the row all of L, or of U'.

S1: R less the rule in U.all is -0.015, -0.005, 0.005: every d_i at or below 0.02, mean + 2 sd = -0.005 + 0.02 = 0.015 <= 0.02: stays. H less the rule in U is 0.065, 0.085, 0.075: all above 0, mean 0.075 > 0.05, 2 sd = 0.02 < 0.075: counts. Fail, in U; in L nothing stays. S2: H less R in U is 0.08, 0.09, 0.07: counts at +0.05, and H is a ceiling in U: fail.

| row | word |
|---|---|
| S1 | fail |
| S2 | fail |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.U.all`: d = -0.015, -0.005, +0.005; mean -0.00500; sd 0.01000; mean + 2 sd +0.01500
- `H-rule.U.all`: d = +0.065, +0.085, +0.075; mean +0.07500; sd 0.01000; mean + 2 sd +0.09500
- `H-R.U.all`: d = +0.08, +0.09, +0.07; mean +0.08000; sd 0.01000; mean + 2 sd +0.10000

## S1_nothing_to_learn_in_U

For: S1 where the held family leaves nothing to learn in U; S2 where H is no ceiling in U.

S1: R less the rule in U.all stays (as in S1_fail_in_U), and H less the rule in U is 0.005, 0.025, 0.025: mean 0.0183 is not above 0.05, it does not count. No fail: not decided, with 'the held family leaves nothing to learn' in U. No difference of S1 is itself not decided: no seeds. S2: H less R stays in both scores, H is no ceiling in U: no pass; nothing counts: not decided, 'not read: H is no ceiling' for U.

| row | word |
|---|---|
| S1 | not decided |
| S2 | not decided |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.U.all`: d = -0.015, -0.005, +0.005; mean -0.00500; sd 0.01000; mean + 2 sd +0.01500
- `H-rule.U.all`: d = +0.005, +0.025, +0.025; mean +0.01833; sd 0.01155; mean + 2 sd +0.04143

## best_rule_is_the_prior

For: what names a best rule: rules/rules.json names the word prior as the best rule of L.all, and the scores hold the entry prior_L.all of the prior by sample, which stands beside the rules (addendum 1, A.13) and is none of the seven (protocol, 4.4): no best rule is named, and S1 and S2 cannot be read.

rules/rules.json names the word prior as the best rule of L.all. The best rule of a number is one of the seven rules (protocol, 4.4: 'The best rule for each number is the one with the highest score on eye 6006'), and the prior by sample is none of them: it stands beside the rules (addendum 1, A.13: 'Beside the rules stands a floor that reads no volume: the prior by sample'). So the record names no best rule of L.all (FORMAT 1.3 and 2.11), and S1 and S2, which read it, cannot be read. The other reading takes the word for a name because scores.json holds the entry prior_L.all (L.all 0.15): R less the prior in L.all would be 0.47, 0.48, 0.49 and H less the prior 0.49, 0.51, 0.51, both count at +0.05, and S1 and S2 would pass against a floor that reads no volume. The harder reading is taken (addendum 2, the head: a pass of S1 and of S2 is harder to earn); A26 does not decide this place. The other rows have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_is_an_empty_text_with_an_entry

For: A26 (21 (b)): an empty text as a best rule names no rule, also where the scores hold an entry under the key that an empty text makes (_L.all): S1 and S2 cannot be read.

rules/rules.json names the empty text as the best rule of L.all, and scores.json holds an entry under the key '_L.all' with the numbers that rule7_L.all has in the base (L.all 0.5). A26, point 21 (b): an empty text as a best rule names no rule, and the rows that read that number cannot be read. The entry does not make the text a name: point 19 (a) speaks of a best rule that is named. So S1 and S2 cannot be read. A reading that took the key '_L.all' would hold the d_i of the base and give 'pass' for both. The other rows have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_with_a_leading_zero

For: what the digits of a rule's word are (A26, 22 (a): 'the word rule and digits, as the harness names its rules'): rules/rules.json names rule07 as the best rule of L.all and the scores hold an entry rule07_L.all; the harness writes rule7 and never a zero before the number: no best rule is named, and S1 and S2 cannot be read.

rules/rules.json names rule07 as the best rule of L.all, and scores.json holds an entry rule07_L.all with the numbers that rule7_L.all has in the base (L.all 0.5). A26, point 22 (a): 'THE NAME OF A BEST RULE is the word rule and digits, as the harness names its rules (rules.py: rule1 to rule7). Any other word under best_rule names no best rule'. The harness names rule 7 rule7: the word rule and the digits of the rule's number (FORMAT 1.3), and it never writes a zero before the number. Read by its first words alone, the point would take rule07 for a name; read with 'as the harness names its rules' it does not. The harder reading is taken (addendum 2, the head; section 4, point 4): the record names no best rule of L.all, and S1 and S2, which read it, cannot be read. By the other reading the rows would hold the d_i of the base against an entry that the harness cannot write, and both would pass. A26 does not decide this place (SILENCES 44). The other rows have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_with_a_line_end

For: A26 (22 (a)): any other word than rule and digits names no best rule, also a rule's word with something after it: rules/rules.json names rule6 with a line end after it as the best rule of L.capillary, and the scores hold an entry under the key that it makes: S1, which reads that number, cannot be read; S2 does not read it and is given.

rules/rules.json names, as the best rule of L.capillary, the word rule6 with a line end after it, and scores.json holds an entry under the key that this word makes with the numbers that rule6_L.capillary has in the base (L.capillary 0.4). A26, point 22 (a): the name of a best rule is the word rule and digits, and any other word names no best rule. A rule's word with something after it is another word. So the record names no best rule of L.capillary, and S1, which reads the four numbers, cannot be read (FORMAT 2.11). S2 reads L.all and U.all, whose best rules are named and scored: it is read row by row (A26, point 21 (a)) and has the word of the base. A reading that took the start of the word for the name would hold the d_i of the base in S1 and give 'pass'.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rules_are_four_other_rules

For: A26 (24 (a)): the name of a best rule is one of seven words, and each of the seven is read: the search chose rule1, rule2, rule4 and rule5, the four that no other case names, as the best rules of the four numbers (a record that the queue can write: rules.best_rule may choose any of the seven). S1 and S2 are read against their entries: S1 is not decided in L, S2 passes.

The search chose rule1, rule2, rule4 and rule5 as the best rules of L.all, L.capillary, U.all and U.capillary. A26, point 24 (a): the name of a best rule is one of seven words, rule1 to rule7, and each of the seven is a name (protocol, 4.4: 'The best rule for each number is the one with the highest score on eye 6006'; addendum 2, 1.4). So S1 and S2 are read against the entries of these four rules. S1: R less rule1 in L.all is 0.02, 0.03, 0.04: mean 0.03 is not above 0.05, and 0.03 and 0.04 are above 0.02: neither counts nor stays; the three other differences count (0.12 to 0.14 against rule2, 0.10 to 0.12 against rule4, 0.12 to 0.14 against rule5). The pass asks all four: not decided. Its spread 0.01 is not above 0.025: no seeds. S2: H less rule1 in L.all is 0.04, 0.06, 0.06, mean 0.0533 > 0.05 and > 2 sd = 0.0231, and H less rule4 in U.all is 0.12, 0.14, 0.14: H is a ceiling in both scores, H less R stays in both: pass. A reading that took the entries of rule7 where the record names rule1 would hold 0.329 to 0.349 in L.all and give 'pass' for S1.

| row | word |
|---|---|
| S1 | not decided |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-rule.L.all`: d = +0.02, +0.03, +0.04; mean +0.03000; sd 0.01000; mean + 2 sd +0.05000
- `R-rule.L.capillary`: d = +0.12, +0.13, +0.14; mean +0.13000; sd 0.01000; mean + 2 sd +0.15000
- `R-rule.U.all`: d = +0.1, +0.11, +0.12; mean +0.11000; sd 0.01000; mean + 2 sd +0.13000
- `R-rule.U.capillary`: d = +0.12, +0.13, +0.14; mean +0.13000; sd 0.01000; mean + 2 sd +0.15000
- `H-rule.L.all`: d = +0.04, +0.06, +0.06; mean +0.05333; sd 0.01155; mean + 2 sd +0.07643
- `H-rule.U.all`: d = +0.12, +0.14, +0.14; mean +0.13333; sd 0.01155; mean + 2 sd +0.15643

## best_rule_is_rule8

For: A26 (24 (a)): 'not rule07, rule0, rule8 or rule10': rules/rules.json names rule8 as the best rule of L.all and the scores hold an entry rule8_L.all; the rules are seven, and rule8 is none of the seven words: S1 and S2 cannot be read.

rules/rules.json names rule8 as the best rule of L.all, and scores.json holds an entry rule8_L.all with the numbers that rule7_L.all has in the base (L.all 0.5). A26, point 24 (a): 'THE NAME OF A BEST RULE IS ONE OF SEVEN WORDS: rule1, rule2, rule3, rule4, rule5, rule6, rule7 ..., spelled exactly so. Nothing else under best_rule names a best rule: not rule07, rule0, rule8 or rule10'. The rules are seven (protocol, 4.4). So the record names no best rule of L.all, and S1 and S2, which read it, cannot be read. By the form 'the word rule and digits' of point 22 (a), whose place point 24 (a) takes, the rows would hold the d_i of the base against an entry that is none of the seven rules', and both would pass. The other rows have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_is_rule10

For: A26 (24 (a)): rule10 is none of the seven words, though it begins with one: rules/rules.json names rule10 as the best rule of U.capillary and the scores hold an entry rule10_U.capillary: S1, which reads that number, cannot be read; S2 does not read it and is given.

rules/rules.json names rule10 as the best rule of U.capillary, and scores.json holds an entry rule10_U.capillary with the numbers that rule3_U.capillary has in the base (U.capillary 0.25). A26, point 24 (a): rule10 is none of the seven words, and a word with anything after one of them is none either. The record names no best rule of U.capillary: S1, which reads the four numbers, cannot be read. S2 reads L.all and U.all, whose best rules are named and scored: it is read (A26, point 21 (a)) and has the word of the base. A reading that took the word by its form, or by its first five letters, would hold the d_i of the base in S1 and give 'pass'.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_is_rule0

For: A26 (24 (a)): rule0 is none of the seven words: rules/rules.json names rule0 as the best rule of U.all and the scores hold an entry rule0_U.all: S1 and S2 cannot be read.

rules/rules.json names rule0 as the best rule of U.all, and scores.json holds an entry rule0_U.all with the numbers that rule7_U.all has in the base (U.all 0.3). A26, point 24 (a): rule0 is none of the seven words (the rules are numbered 1 to 7: protocol, 4.4). The record names no best rule of U.all, and S1 and S2, which read it, cannot be read. By the form of point 22 (a) both would pass. The other rows have the words of the base.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | no word: a record has a form that the harness does not write |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |


## best_rule_with_a_blank_before

For: A26 (24 (a)): 'not a word with anything before or after it': rules/rules.json names rule6 with a blank before it as the best rule of L.capillary, and the scores hold an entry under the key that it makes: S1, which reads that number, cannot be read; S2 does not read it and is given.

rules/rules.json names, as the best rule of L.capillary, the word rule6 with a blank before it, and scores.json holds an entry under the key that this word makes with the numbers that rule6_L.capillary has in the base (L.capillary 0.4). A26, point 24 (a): one of seven words, 'spelled exactly so ... not a word with anything before or after it'. The record names no best rule of L.capillary: S1 cannot be read; S2 does not read that number and has the word of the base (A26, point 21 (a)). A reading that took the end of the word for the name, or took the blanks away first, would hold the d_i of the base in S1 and give 'pass'.

| row | word |
|---|---|
| S1 | no word: a record has a form that the harness does not write |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | pass |
| S4 | pass |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

