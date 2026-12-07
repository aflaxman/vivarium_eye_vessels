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

Cut 6 took seeds 1 and 2 of N (and X whole). N is not trained out at 2,000 steps, so R, N and 2D-V are trained with 4,000 steps on three seeds (queue, step 7b) and S4 and S4-K are read from those. S4: R less N in L is 0.02, 0.01, 0.04: it does not count (2 sd = 0.0306 above the mean 0.0233) and 0.04 is not within; U is within. Not decided, spread 0.0153 above 0.01. No seeds 3 and 4 all the same: the cut took seeds of an arm of the row, and the queue refuses step 11 for it (run_queue.arms_of_step_11: 'seeds 1 and 2 of arm N were cut'); the harder of two readings of 'no arm of the row was cut'. S4-K passes in both halves at 4,000 steps. S3: X was cut and R less Z cannot count on one seed of Z: not decided. S2x has no X.

| row | word |
|---|---|
| S1 | pass |
| S2 | pass |
| S2x | no pass and no fail |
| S3 | not decided |
| S4 | not decided |
| S4-K | wiring: pass; depth: pass |
| S5 | pass |

- `R-N.L.all at 4,000 steps`: d = +0.02, +0.01, +0.04; mean +0.02333; sd 0.01528; mean + 2 sd +0.05388
- `R-N.U.all at 4,000 steps`: d = +0.015, +0.015, +0.01; mean +0.01333; sd 0.00289; mean + 2 sd +0.01911
