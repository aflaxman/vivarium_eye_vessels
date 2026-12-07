# What a successor of 3D-1 must be able to see

The scores of experiment 3D-1, read as a pilot. Written on 6 December 2026, from 03:35 to 04:00 UTC
(the clock was read in the step that wrote this time).

**3D-1 decided nothing.** Every row has the word "not decided: not trained out". Nothing below
says that one arm is better than another, or better than a rule. Every number of a test eye in
this file is pilot information from an experiment that decided nothing. It is used for four
things only: how much a score moves between seeds, eyes and scans; how much it moved from 2,000
to 4,000 steps; how large a difference the rule of a successor must be able to see; and what
limited the experiment besides its guard. Sizes of differences are given without their sign.
The two test eyes (6007 and 6008) are spent: they are no unseen eyes for anything that follows.

Nothing was trained, scored or evaluated for this file. It reads frozen JSON records and
computes. `spread.py` in this folder makes every number again (section 7).

## Words

- *Arm*: one way of training (R, H, N, Z, X, R0, 2D-V, 2D-P). *Seed*: one training of an arm;
  3D-1 has three (0, 1, 2) for each arm and number of steps.
- *Score of a run*: the mean over the 12 main test volumes (two eyes, six scans each).
- *Spread*: a standard deviation (with n - 1). *Between seeds*: of the score of a run over the
  three seeds. *Between eyes*: of the two eyes' means over six scans, inside one run.
  *Between scans*: of the six single volumes of one eye, inside one run.
- *Scan*: in the test family every scan of an eye is taken with another draw of the depth
  physics (width of the axial shape, grain, tail weight, noise: protocol 2.3; addendum 1, E.2).
  So "between scans" is the spread of the physics and the noise together.
- *d_i*: the score of seed i of one arm less that of seed i of another (or less a rule's
  score). *Margin* m and *bound* b: the 0.02 and 0.05 of the protocol's section 5.
- The three tests of section 5, on the d_i of n seeds. *Counts at +m*: every d_i above 0, the
  mean above m, the mean above twice the spread. *Stays at or below b*: every d_i at or below
  b, and mean plus twice the spread at or below b. *Within b of 0*: every d_i between -b and
  +b, and the size of the mean plus twice the spread at or below b.
- *Caught nine times in ten*: the smallest true difference at which "counts" comes out in at
  least nine of ten sets of n seeds. It is found as `protocol/power_of_the_rule.py` finds it:
  200,000 sets of normal draws, generator seeded [20261205, n]. The normal form is assumed.
- *Measured*: a number of a frozen record. *By the draws*: a number of that simulation.
  *Judgement*: the writer's, and marked so.

## Where the numbers come from

| file under `three_d/exp1/harness/runs` | key |
|---|---|
| `scores.json` | `runs` -> run -> `own` (arm N also `eye6006`) -> `main`, `per_eye`, `per_volume`; `rules` -> `main`, `per_volume` |
| `rules/rules.json` | `best_rule`; `rules` -> rule -> number -> `mean_score_in_the_search` |
| `makings/making_1.json` | row -> `comparisons` (4,000 steps) and `comparisons_at_2000_steps`: `d`, `mean`, `sd`, `margin`, `bound`, the tests, `caught_nine_in_ten` |
| `trained_out.json` | `at_2000`, `at_4000` -> arm -> `ratio`, `word` |
| `{run}/record.json` | `threshold` -> set -> `thresholds`, `scores` |

Every number of this file stands in `pilot/spread.json`, under the keys named in each section,
or follows from numbers there by the arithmetic that its sentence names (a count, a range, a
share of a margin).
The d_i that `spread.py` makes again from the volumes agree with those of the making (largest
gap 0 at six places).

## 0. In short

1. **For lumen (L, U) the scan is by far the largest source of spread; the eye and the seed
   follow. For artery against vein (K2) it is the seed, by far.** A single volume's L or U moves by
   0.05 to 0.07 between the scans of one eye; the score of a run moves by 0.006 to 0.013
   between seeds. K2 moves by 0.08 between seeds and by 0.02 to 0.03 between scans or eyes.
2. **The test as written cannot see a difference of the size of its margin nine times in ten
   with any number of seeds.** At a true difference equal to the margin, "counts" comes out in
   half of the sets at best (0.50 by the draws, with 3, 5, 10 or 20 seeds). What it can see is
   a difference of about 1.1 to 1.6 margins where the spread is below half the margin, and
   about three spreads where the spread is larger. More seeds change that little.
3. **A "no" at the bound 0.02 needs a spread between seeds of at most 0.006 to 0.0075.** The
   spreads of the pilot's differences in L and U that such a "no" reads lie between 0.003 and
   0.019, and 13 of 16 lie above 0.006. So most "fail" words of the table were out of reach,
   trained out or not.
4. **Doubling the steps moved K2 by 0.04 to 0.21 in every arm, and L and U by 0.0015 to
   0.017.** Of the 27 differences that a word reads, 11 moved by more than their spread and 4
   by more than twice it; in 4 a test came out otherwise at 4,000 steps than at 2,000.
5. **With spreads like the pilot's, a successor could not decide S4-K at all, nor the fail of
   S5, at any number of seeds; S4, the fails of S1 and S3 and the "nothing bought" of S2x
   are within reach only at the low end of the pilot's spreads.** The reason is the form of
   the test more than the number of seeds or of eyes.

## 1. The spread of each score: seed, eye, scan

Measured. `spread.json` -> `1_spread_of_each_score` -> `pooled_over_the_arms` (and
`by_score_and_arm` for each arm). Each number is the root mean square over the arms that have
the score: 6 3D arms at 2,000 steps and 5 at 4,000 for L and U (11 groups); 8 and 6 for K2 and
P (14 groups). In brackets the least and the most of a single arm.

| score | between seeds (score of a run) | between the two eyes (means of 6 scans) | between scans of an eye (single volumes) | largest |
|---|---|---|---|---|
| L, row all | 0.0056 (0.0007 to 0.0091) | 0.017 | 0.051 | scan |
| L, row capillary | 0.0068 (0.0011 to 0.0126) | 0.021 | 0.060 | scan |
| U, row all | 0.0114 (0.0029 to 0.0196) | 0.028 | 0.063 | scan |
| U, row capillary | 0.0131 (0.0017 to 0.0213) | 0.039 | 0.066 | scan |
| K2 | 0.081 (0.005 to 0.150) | 0.029 | 0.024 | seed |
| K2 without the largest vessel | 0.085 (0.005 to 0.177) | 0.034 | 0.022 | seed |
| P, lumen | 0.0052 (0.0002 to 0.0131) | 0.0065 | 0.014 | scan |
| P, large | 0.0133 (0.0008 to 0.0333) | 0.012 | 0.020 | scan, seed close |
| P, capillary | 0.0056 (0.0004 to 0.0129) | 0.0044 | 0.017 | scan |

Between seeds, apart by the number of steps (2,000 | 4,000): L all 0.0053 | 0.0059; L
capillary 0.0064 | 0.0071; U all 0.0124 | 0.0100; U capillary 0.0151 | 0.0104; K2 0.087 |
0.072; K2 without the largest 0.087 | 0.082; P lumen 0.0060 | 0.0038; P large 0.0121 | 0.0148;
P capillary 0.0064 | 0.0043. No score's spread between seeds halved with twice the steps.

The three columns are not of one kind: the first is of a mean over 12 volumes, the second of a
mean over 6, the third of single volumes. On one footing (the parts of the variance, by the
method of moments on the table seed x eye x scan; `component_*` in the same place):

| score | what another seed does to the score of a run | what another draw of two eyes and twelve scans would do to it |
|---|---|---|
| L all | 0.0056 | 0.015 |
| L capillary | 0.0068 | 0.018 |
| U all | 0.0114 | 0.021 |
| U capillary | 0.0131 | 0.028 |
| K2 | 0.081 | 0.017 |
| K2 without the largest | 0.085 | 0.019 |
| P lumen | 0.0052 | 0.0046 |
| P large | 0.0133 | 0.0086 |
| P capillary | 0.0056 | 0.0050 |

For a single volume, by the same parts: in L and U the scan (0.051 to 0.066) stands far above
the eye (0.005 to 0.030) and the seed's own part (0.005 to 0.013); the eye lies ahead of the
seed in three of the four scores and level with it in L capillary. In P the order is scan
(0.014 to 0.017), seed (0.005 to 0.013), eye (0.0001 to 0.010). In K2 it is seed (0.080 to
0.084), eye (0.024 to 0.027), scan (0.015 to 0.016).

Read: in L and U a run's score would move about two to three times as far with other test
eyes and scans as with another seed. The rule of 3D-1 does not see that part: it takes the 12
test volumes as given and reads the spread between seeds alone. In K2 it is the other way
round: the seed moves the score four to five times as far as the draw of eyes and scans.

How sure. The part of the eyes rests on two eyes, which is one degree of freedom: it could be
several times smaller or larger. A third eye exists for one arm: arm H is trained in the test
family, and its thresholds were set on eye 6006 in that family, so its record holds the same
scores on eye 6006 (`{run}/record.json` -> `threshold` -> `own` -> `scores`). Between the
three eyes 6006, 6007, 6008 arm H has a spread of 0.017 in L all, 0.019 in L capillary, 0.018
in U all, 0.014 in U capillary, 0.026 in K2, 0.031 in K2 without the largest, 0.0045 in P
lumen, 0.0097 in P large and 0.0030 in P capillary (root mean square over its six runs;
`4_limits` -> `a_third_eye_in_the_held_family`). That agrees in size with the column of the
two eyes. Eye 6006 is the eye the thresholds were set on, which favours it a little.

## 2. The deciding differences, beside the margins of their tests

### 2.1 What the test as written can see, whatever the score

By the draws, with the helper's own generator (`2_what_the_test_can_see`). The outcome of a
test depends only on the true difference over the margin and the spread over the margin, so
the table holds for both margins.

**A true difference of exactly the margin.** "Counts" asks that the mean of the d_i lies above
the margin. With a true difference equal to the margin that holds in half of all sets. Share
of sets that count: 0.50 with 3, 5, 10 and 20 seeds where the spread is up to a fifth of the
margin; 0.38, 0.37, 0.36, 0.32 where the spread is half the margin; 0.21, 0.12, 0.04, 0.004
where the spread equals the margin. **No number of seeds, and no number of test eyes, lets
this test see a difference of the size of its margin nine times in ten.**

**The smallest true difference that is caught nine times in ten, in margins:**

| spread between seeds, in margins | 3 seeds | 5 seeds | 10 seeds | 20 seeds |
|---|---|---|---|---|
| 0.1 | 1.08 | 1.06 | 1.06 | 1.04 |
| 0.2 | 1.16 | 1.12 | 1.10 | 1.06 |
| 0.3 | 1.24 | 1.18 | 1.14 | 1.10 |
| 0.4 | 1.40 | 1.30 | 1.20 | 1.14 |
| 0.5 | 1.64 | 1.50 | 1.38 | 1.34 |
| 0.75 | 2.42 | 2.22 | 2.04 | 2.00 |
| 1.0 | 3.22 | 2.96 | 2.72 | 2.66 |
| 2.0 | 6.44 | 5.92 | 5.42 | 5.30 |
| 3.0 | 9.66 | 8.88 | 8.14 | 7.96 |

Above a spread of about half the margin the test catches a difference of about 3.2 spreads
with three seeds and 2.7 spreads with ten or twenty. Seeds beyond ten buy almost nothing. The
reason is in the test: it asks that the mean lies above twice the spread of the d_i, not above
twice the error of their mean, and it asks that every single d_i is above 0, which gets harder
with every seed.

**The largest spread, in margins, at which a true difference of k margins is caught nine times
in ten:**

| true difference | 3 seeds | 5 seeds | 10 seeds | 20 seeds |
|---|---|---|---|---|
| 1.1 margins | 0.14 | 0.17 | 0.25 | 0.34 |
| 1.25 margins | 0.31 | 0.38 | 0.45 | 0.47 |
| 1.5 margins | 0.45 | 0.50 | 0.55 | 0.57 |
| 2 margins | 0.62 | 0.68 | 0.74 | 0.76 |
| 3 margins | 0.93 | 1.02 | 1.11 | 1.13 |

In plain numbers: at the margin 0.02, a true difference of 0.025 needs a spread between seeds
of at most 0.0062 with three seeds, 0.0075 with five, 0.0089 with ten; a difference of 0.03
needs at most 0.0090, 0.0100, 0.0111. At the margin 0.05, a difference of 0.0625 needs at
most 0.0155, 0.0188, 0.0223; a difference of 0.075 at most 0.0224, 0.0251, 0.0277.

**The words of a "no", for a true difference of 0.** The largest spread at which a true 0 is
called "stays at or below b" nine times in ten is 0.31 b with three seeds, 0.34 b with five,
0.37 b with ten, 0.38 b with twenty; for "within b of 0" it is 0.28, 0.31, 0.35 and 0.35 b.
At the bound 0.02 that is a spread of 0.0062 to 0.0075 (stays) and 0.0056 to 0.0071 (within);
at the bound 0.05 it is 0.0155 to 0.0189. Above about 0.4 b more seeds make a "no" less
likely, not more, because every d_i has to lie on the right side: at a spread of half the
bound a true 0 "stays" in 61 % of sets of three seeds, 57 % of five, 54 % of ten and 46 % of
twenty.

**How well three seeds know a spread.** A spread from three seeds is known within a factor of
0.58 to 4.4 (90 %, normal form assumed); from five within 0.65 to 2.4; from ten within 0.73 to
1.65. Every spread of a single difference below is from three seeds. Read them with that.

### 2.2 Every deciding difference

Measured: the spread of the d_i (`making_1.json` -> row -> `comparisons` -> name -> `sd`, and
`comparisons_at_2000_steps`), at 4,000 | 2,000 steps. By the draws: what "counts" would catch
nine times in ten at each of the two spreads, with 3 and with 10 seeds, and the chance that a
true 0 earns the "no" of the comparison with 3 and with 10 seeds
(`2_seen_by_comparison`). "Size in the pilot" is the size of the mean of the d_i at 4,000
steps, without sign: pilot information, no finding.

| row | difference, score | m | b | spread 4,000 / 2,000 | caught, 3 seeds | caught, 10 seeds | a true 0 gets its "no": 3 -> 10 seeds | size in the pilot |
|---|---|---|---|---|---|---|---|---|
| S1 | R less best rule, L all | 0.05 | 0.02 | 0.0071 / 0.0076 | 0.056 / 0.056 | 0.053 / 0.054 | 0.83 -> 0.93 / 0.79 -> 0.87 | 0.074 |
| S1 | R less best rule, L capillary | 0.05 | (0.02) | 0.0091 / 0.0081 | 0.057 / 0.057 | 0.054 / 0.054 | - | 0.024 |
| S1 | R less best rule, U all | 0.05 | 0.02 | 0.0051 / 0.0187 | 0.054 / 0.068 | 0.053 / 0.059 | 0.96 -> 1.00 / 0.27 -> 0.05 | 0.025 |
| S1 | R less best rule, U capillary | 0.05 | (0.02) | 0.0034 / 0.0213 | 0.053 / 0.073 | 0.052 / 0.061 | - | 0.025 |
| S1, S2 | H less best rule, L all | 0.05 | - | 0.0007 / 0.0007 | 0.051 / 0.051 | 0.051 / 0.051 | - | 0.178 |
| S1, S2 | H less best rule, U all | 0.05 | - | 0.0054 / 0.0040 | 0.054 / 0.053 | 0.053 / 0.052 | - | 0.229 |
| S2 | H less R, L all | 0.05 | 0.05 | 0.0076 / 0.0083 | 0.056 / 0.057 | 0.054 / 0.054 | 1.00 / 1.00 | 0.104 |
| S2 | H less R, U all | 0.05 | 0.05 | 0.0080 / 0.0222 | 0.056 / 0.075 | 0.054 / 0.063 | 1.00 / 0.69 -> 0.70 | 0.204 |
| S2x | R less X, L all | 0.05 | 0.02 within | 0.0127 / 0.0088 | 0.060 / 0.057 | 0.056 / 0.054 | 0.28 -> 0.10 / 0.55 -> 0.56 | 0.048 |
| S2x | R less X, U all | 0.05 | 0.02 within | 0.0148 / 0.0082 | 0.062 / 0.057 | 0.057 / 0.054 | 0.20 -> 0.04 / 0.61 -> 0.68 | 0.074 |
| S3 | R less Z, L all | 0.05 | 0.02 | 0.0157 / 0.0063 | 0.063 / 0.055 | 0.057 / 0.053 | 0.35 -> 0.11 / 0.89 -> 0.98 | 0.045 |
| S3 | R less Z, U all | 0.05 | 0.02 | 0.0039 / 0.0144 | 0.053 / 0.062 | 0.052 / 0.056 | 1.00 / 0.39 -> 0.16 | 0.074 |
| S3 | X less Z, L all | 0.05 | - | 0.0055 / 0.0025 | 0.055 / 0.052 | 0.053 / 0.052 | - | 0.003 |
| S3 | X less Z, U all | 0.05 | - | 0.0173 / 0.0064 | 0.065 / 0.055 | 0.058 / 0.053 | - | 0.001 |
| S4 | R less N, L all | 0.02 | 0.02 within | 0.0072 / 0.0082 | 0.027 / 0.029 | 0.024 / 0.024 | 0.73 -> 0.87 / 0.62 -> 0.68 | 0.011 |
| S4 | R less N, U all | 0.02 | 0.02 within | 0.0032 / 0.0161 | 0.023 / 0.052 | 0.022 / 0.044 | 1.00 / 0.16 -> 0.02 | 0.022 |
| S4-K wiring | R less N, K2 | 0.05 | 0.02 | 0.145 / 0.108 | 0.466 / 0.347 | 0.393 / 0.293 | 0.05 -> 0.00 / 0.06 -> 0.00 | 0.206 |
| S4-K wiring | R less N, K2 without the largest | 0.05 | 0.02 | 0.178 / 0.091 | 0.572 / 0.291 | 0.482 / 0.246 | 0.05 -> 0.00 / 0.06 -> 0.00 | 0.193 |
| S4-K depth, S5 | R less 2D-V, K2 | 0.02 | S5: 0.02 | 0.053 / 0.114 | 0.171 / 0.365 | 0.144 / 0.308 | S5: 0.09 -> 0.00 / 0.06 -> 0.00 | 0.233 |
| S4-K depth, S5 | R less 2D-V, K2 without the largest | 0.02 | S5: 0.02 | 0.052 / 0.081 | 0.168 / 0.261 | 0.142 / 0.220 | S5: 0.09 -> 0.00 / 0.07 -> 0.00 | 0.248 |
| S5 | R less 2D-V, P lumen | 0.02 | 0.02 | 0.0041 / 0.0027 | 0.024 / 0.022 | 0.022 / 0.022 | 0.99 -> 1.00 / 1.00 | 0.008 |
| S5 | R less 2D-V, P large | 0.02 | 0.02 | 0.0052 / 0.0151 | 0.024 / 0.049 | 0.023 / 0.041 | 0.96 -> 1.00 / 0.36 -> 0.13 | 0.089 |
| S5 | R less 2D-V, P capillary | 0.02 | 0.02 | 0.0033 / 0.0057 | 0.023 / 0.025 | 0.022 / 0.023 | 1.00 / 0.93 -> 0.99 | 0.037 |

The bound of a capillary row of S1 and of X less Z enters no word (FORMAT.md, 2.4). The rate
e of S3 (margin 0, read only inside a pass, for the word "shortcut") had spreads of 0.0018 |
0.0043 (Z less X, e of L), 0.0018 | 0.0016 (Z less R, e of L), 0.0165 | 0.0249 (Z less X, e
of U) and 0.0085 | 0.0060 (Z less R, e of U).

What the table says, as pilot information:

- **The margins sit where the differences are.** Of the 23 differences above that have a
  margin, 9 had a mean smaller than their margin at 4,000 steps, and 3 lay within a fifth of
  it (R less X in L, 0.96 margins; R less Z in L, 0.90; R less N in U, 1.09). A test that needs
  1.1 to 1.6 margins to say "counts", and a spread below a third of the bound to say "no",
  leaves such differences undecided by its form.
- **In L, U and P the spread of a difference between seeds was 0.0007 to 0.022.** Against the
  margin 0.05 that is 0.01 to 0.44 margins: "counts" can see a difference of 0.051 to 0.075
  with three seeds and 0.051 to 0.063 with ten. Against the margin 0.02 it is 0.14 to 0.81
  margins: "counts" can see 0.022 to 0.052 with three seeds and 0.022 to 0.044 with ten.
- **In K2 the spread of a difference was 0.052 to 0.178**, which is 1.8 to 5.7 margins. "Counts"
  can see a difference in K2 of 0.17 to 0.57 with three seeds and 0.14 to 0.48 with ten. K2
  runs from 0.36 (every pixel of the commoner kind: `scores.json` -> `rules` ->
  `every_voxel_of_the_commoner_kind` -> `K2`) to 1.
- **The same difference had quite another spread at the two numbers of steps** (0.0034 and
  0.0213 for R less the rule in U capillary; 0.0032 and 0.0161 for R less N in U all). That is
  what three seeds give: each spread is known within a factor of 0.58 to 4.4.

### 2.3 How many seeds

With the test as written:

- For a difference **of the size of the margin**: no number of seeds (2.1).
- For a difference **of 1.25 margins** to be seen nine times in ten, the spread may be at most
  0.31 margins with three seeds and 0.45 with ten. At the margin 0.05 (spread at most 0.0155
  with three seeds): met by 12 of the 14 differences in L and U at 4,000 steps (not by R less
  Z in L, 0.0157, and X less Z in U, 0.0173) and by 11 of 14 at 2,000 steps; met by all of
  them with ten seeds (at most 0.0223; the largest spread is 0.0222). At the margin 0.02 (at
  most 0.0062 with three seeds, 0.0075 with five, 0.0089 with ten, 0.0094 with twenty): R
  less N in L (0.0072, 0.0082) needs five to ten seeds; R less N in U (0.0032, 0.0161) is met
  with three seeds by one of its two spreads and with no number of seeds by the other; the
  three P labels are met with three seeds, but for P large at 2,000 steps (0.0151), which no
  number of seeds meets. **K2 is met by no number of seeds**: its spreads are 1.8 to 5.7
  margins, and the most that twenty seeds allow is 0.47.
- For a **"no" at the bound 0.02** (S1 fail, S3 fail, S4 fail, S5 fail, "nothing bought" in
  S2x): a spread of at most 0.0056 to 0.0075. Of the 16 spreads of the pilot that such a "no"
  reads in L and U (eight differences, two numbers of steps) 3 are at or below 0.0056, 7 lie
  from 0.0063 to 0.0088 and 6 from 0.0127 to 0.0187. Of the 6 on the P labels 4 are at or
  below 0.0056, one is 0.0057 and one 0.0151. More seeds do not mend the larger ones: beyond
  a spread of 0.4 bounds they make a "no" rarer.

What a seed costs here (measured: `{run}/record.json` -> `seconds`, the training alone): a 3D
training took 532 to 693 s for 2,000 steps (18 runs), 1,111 to 1,367 s for 4,000 (16 runs)
and 2,158 to 2,479 s for 8,000 (5 runs), on a machine that other work shared. Ten seeds of
five 3D arms are 50 trainings: 15 to 19 hours at 4,000 steps, 30 to 34 hours at 8,000
(arithmetic). That is
more than the whole queue of 3D-1 (13.6 hours), and by the tables above it would move the
smallest difference seen from about 1.16 to 1.10 margins at a spread of 0.2 margins, and from
3.2 to 2.7 spreads where the spread is large.

### 2.4 How many test eyes

Two answers, and they differ.

**For the test as written, more test eyes help little.** The test reads the spread between
seeds, and most of that spread is the part of a seed that is the same on every eye. By the
parts of the variance of each difference (`2_seen_by_comparison` -> `sd_predicted_with_eyes`;
rough: three seeds, two eyes), four test eyes in place of two would take the spread of R less
the rule in L all from 0.0071 to 0.0066, of R less N in L from 0.0072 to 0.0067, of H less R
in L from 0.0076 to 0.0068, of R less N in K2 from 0.1448 to 0.1445. With test eyes without
end these would be 0.0061, 0.0062, 0.0058 and 0.1441. Only where the spread between seeds is
already small does the part "seed by eye" matter (R less the rule in U all at 4,000 steps:
0.0051, 0.0037 with four eyes).

**For what the test does not see, test eyes and scans are the whole matter.** The mean
difference over the 12 test volumes would itself move if other eyes and other scans had been
drawn. By the parts of the variance (`2_test_eyes_by_comparison`), that movement has a
standard deviation of

- 0.009 to 0.017 for R less the best rule (the four numbers, both numbers of steps): a fifth
  to a third of the margin 0.05, and half to the whole of the bound 0.02;
- 0.014 to 0.027 for H less the best rule, and 0.020 to 0.032 for H less R: three to six
  tenths of the margin 0.05;
- 0.010 to 0.025 for R less Z and X less Z; 0.0025 to 0.007 for R less X;
- 0.005 to 0.012 for R less N in L and U: a quarter to six tenths of the margin 0.02;
- 0.002 to 0.004 for R less 2D-V on the three P labels;
- for K2: 0.000 to 0.036, not known better than that.

In L and U a large part of it comes from the scans: a single volume's difference moves by
0.009 to 0.058 between the scans of one eye (`sd_scan_within_eye`), because every scan is
another draw of the depth physics. The part of the eyes came out between 0 and 0.05 and rests
on one degree of freedom. The number of eyes, with six scans each, at which the movement would
be a quarter of the margin: 1 to 5 for R less the rule, R less X, R less Z, R less N in L and
the P labels; 3 to 13 for X less Z, R less N in U, H less R and H less the rule; for K2
against 2D-V anything from 1 to 101. These are sizes to plan with, not measurements: two eyes
cannot say how much eyes differ.

So, judgement: a successor that keeps the test as written gains little from more test eyes
for its words, and gains from them the right to say that a word holds beyond the eyes that
were read. If it wants that, it needs more scans and more eyes in the test, about 4 to 12
eyes for the lumen scores by the numbers above; and the scans count as much as the eyes.

## 3. From 2,000 to 4,000 steps

### 3.1 Each score of an arm

Measured (`3_from_2000_to_4000_steps`). The mean over the three seeds of the score at 4,000
steps less the score at 2,000 steps of the same seed, with its sign (a score of one arm
against itself). "Spread" is the spread between seeds, pooled over the two numbers of steps.
"Sure" marks a move in which every seed moved the same way and the mean move is above twice
the spread of the three moves.

| score | R | H | N | Z | X | 2D-V | spread between seeds, least to most |
|---|---|---|---|---|---|---|---|
| L all | +0.0109 | +0.0081 sure | +0.0078 sure | -0.0073 | +0.0030 | - | 0.0007 to 0.0074 |
| L capillary | +0.0120 | +0.0075 sure | +0.0085 sure | -0.0075 | +0.0015 | - | 0.0012 to 0.0086 |
| U all | +0.0118 | +0.0172 | +0.0019 | +0.0147 sure | +0.0095 | - | 0.0039 to 0.0157 |
| U capillary | +0.0090 | +0.0168 sure | -0.0029 | +0.0167 sure | +0.0113 | - | 0.0047 to 0.0187 |
| K2 | +0.208 | +0.101 | +0.089 | +0.117 sure | -0.099 sure | +0.042 | 0.038 to 0.116 |
| K2 without the largest | +0.193 | +0.091 | +0.093 | +0.138 sure | -0.082 sure | +0.052 sure | 0.042 to 0.131 |
| P lumen | +0.0050 | +0.0022 sure | +0.0014 | -0.0007 | +0.0012 | +0.0010 | 0.0005 to 0.0086 |
| P large | -0.0096 | -0.0058 | -0.0044 | +0.0299 | -0.0178 | +0.0021 | 0.0013 to 0.0245 |
| P capillary | +0.0067 | +0.0035 | +0.0003 | -0.0003 | -0.0004 | +0.0019 | 0.0011 to 0.0104 |

- **L and U.** The move was 0.0015 to 0.017 in size. In 7 of the 20 cases it was sure, and
  those 7 moves were +0.0075 to +0.017: 2.5 to 11 spreads of that arm. Three moves were down
  (none of them sure). Against the margins: up to a third of 0.05, and up to more than four
  fifths of 0.02. **So the length of training does matter for the lumen scores at the scale of
  the margin 0.02, and it is a small part of the margin 0.05.** The guard could not say this:
  it reads a training loss, and the scores moved by amounts of this size while the loss fell
  by 4 to 6 %.
- **K2.** Every arm moved by 0.04 to 0.21, which is 2 to 10 times the margin 0.02 and 1 to 4
  times the margin 0.05. Five arms rose and one fell. **The answer for artery against vein was
  not settled at 2,000 steps, nor at 4,000**: the spread between seeds of K2 at 4,000 steps
  was still 0.005 to 0.146 by arm (`1_spread_of_each_score` -> `by_score_and_arm` -> `K2`).
  It fell from 2,000 to 4,000 steps in three arms (0.128 to 0.022, 0.075 to 0.005, 0.092 to
  0.059) and rose in three (0.076 to 0.146, 0.030 to 0.057, 0.014 to 0.052). Whether it falls
  with still longer training is not known.
- **P.** P lumen and P capillary moved by 0.007 or less. P large moved by up to 0.030, with
  either sign, and none of its moves is sure.

### 3.2 The differences that the rows read

Measured (`2_the_deciding_differences` -> row -> `comparisons` -> name ->
`from_2000_to_4000`; counted in `3_moves_of_the_differences_counted`). The mean of the d_i at
4,000 steps less the mean at 2,000 steps, beside the spread of the d_i pooled over both.
Sizes without sign.

- Of the 27 different differences that a word reads (the 23 of 2.2 and the four of the rate
  e), 11 moved by more than their pooled spread and 4 by more than twice it. By chance alone
  about 22 % and 1.4 % would (three seeds on each side, normal form assumed; the 27 share arms
  and are not independent): so some differences did move with the steps, and most moved less
  than they spread.
- In L, U, P and e (23 differences) the move was 0.001 to 0.018. The four that moved by more
  than twice their spread are H less the rule in L (0.008 against a spread of 0.0007) and in U
  (0.017 against 0.0048), X less Z in L (0.010 against 0.0043), and R less 2D-V in K2 without
  the largest vessel (0.141 against 0.068).
- In K2 (4 differences) the move was 0.10 to 0.17.
- **In 4 of the 27 a test came out otherwise at 4,000 steps than at 2,000**: X less Z in U,
  R less N in U, and R less 2D-V in both forms of K2. Which way is not said here; the two
  sets stand side by side in `making_1.json`.

Read with care: the move of a difference between two arms mixes the moves of both arms, and
with three seeds a move of one spread is no rare event. The pilot says that a successor cannot
take the length of training as settled by a rule on the loss; it does not say which length is
enough.

## 4. What limited 3D-1 besides the guard

**Two test eyes.** Measured: inside a run the two eyes differ by a spread of 0.017 (L all) to
0.039 (U capillary), 0.029 to 0.034 in K2, and 0.004 to 0.012 in P (section 1). That is of the
size of the margins, and it rests on one degree of freedom. The rule reads no spread between
eyes, so no word of 3D-1 could have spoken for a third eye. Section 2.4 gives what follows for
the differences.

**Twelve scans, each another physics.** Measured: between the scans of one eye a single
volume's L or U moves by 0.05 to 0.07 (section 1), and a single volume's difference by 0.01 to
0.06 (2.4). This is the largest source of spread in the lumen scores, and the rule does not
read it either.

**About 32 vessels for artery against vein.** By the scores' own counts (`scores.json` ->
`per_volume` -> `runs.artery`, `runs.vein`, the same in every volume of an eye): eye 6007 has
8 artery runs and 6 vein runs of 200 voxels or more, eye 6008 has 10 and 8: 32 runs in all.
The largest run holds 19.0 % of the artery voxels and 45.8 % of the vein voxels of eye 6007,
and 22.4 % and 26.1 % of eye 6008 (`largest_run_share.*`). The scores do not hold the number
of pixels that K2 counts (the protocol, 3.6, gives 2,942 to 4,164 artery pixels and 3,051 to
5,927 vein pixels a field, by the count). What the numbers add: in 3D-1 it was not the 32
vessels that made K2 unreadable but the seed. K2 moved by 0.081 between seeds and by 0.024
between the scans of an eye and 0.029 between the two eyes. The 32 vessels limit how far a
word on K2 could carry; the seed decided that no word could be earned.

**Thresholds from one eye.** Measured (`4_limits` -> `thresholds`,
`thresholds_of_the_three_seeds`, `arm_N_scored_with_two_sets_of_thresholds`):

- A threshold is one of 19 values in steps of 0.05, set on the six scans of one field. The
  three seeds of an arm took the same value for L in 10 of 11 cases; for U, P lumen and P
  large they differ by one step in several cases and by two in one (U: 0.50, 0.55 and 0.60).
- The threshold of P large lies at 0.90 or 0.95 in 21 of 42 runs (all of them 3D arms), and
  one run took 0.95, the last value of the grid. The grid ends where this threshold wants to
  go.
- Arm N was scored with two sets of thresholds (tube field 7006 and eye 6006). On the test
  eyes the two differ, in the largest of its six runs, by 0.0013 in L all, 0.0037 in L
  capillary, 0.0065 in U all, 0.0037 in U capillary, 0.0068 in P lumen, 0.0160 in P large and
  0.0023 in P capillary (root mean square 0.0007, 0.0020, 0.0043, 0.0023, 0.0043, 0.0108,
  0.0011). K2 needs no threshold. So where a threshold is set moves P large by half the margin
  0.02 and U by a fifth of it; L hardly.
- The thresholds for U lie at 0.20 to 0.30 in two of the arms and at 0.45 to 0.60 in the
  others. Each arm's threshold is set in the family it was trained in and used in the test
  family, so the threshold is part of what a difference between two arms measures (the
  protocol says so, 4.2).

**Scores that were no number.** None. `scores.json` holds 732 entries of a volume (48 parts:
a run with a set of thresholds); in none is a score no number, and none in the rules'
entries (`4_limits` -> `scores_without_a_number`). The 2D references make no L and no U; those
keys are absent by design (96 entries of 2D-V, 36 of 2D-P). So the leaving out of volumes
(addendum 2, 1.5) never acted in 3D-1.

**The guard, for the record** (`trained_out.json`): ratio of the training loss with twice the
steps, line 0.95. From 2,000 to 4,000 steps: R 0.9474, H 0.9619, N 0.9457, Z 0.9420, X 0.9443,
R0 0.9564, 2D-V 0.9702, 2D-P 0.9711. From 4,000 to 8,000: R 0.9474, H 0.9442, N 0.9555,
Z 0.9505, X 0.9699, 2D-V 0.9772.

## 5. The rows a successor could not decide, even with arms that are trained out

Said plainly. "With spreads like the pilot's" means: if a successor's differences spread
between seeds as 3D-1's did, with the test of section 5 as it is written. A longer or other
training may change the spreads; whether it does is not known (section 6).

**S4-K, both halves: not decidable at any number of seeds.** Its differences in K2 spread by
0.052 to 0.178 between seeds, against margins of 0.05 and 0.02 and a bound of 0.02. The pass
of the wiring half needs a true difference of 0.29 to 0.57 in K2 with three seeds and 0.24 to
0.47 with twenty, in both forms. Its fail needs a spread of at most 0.0075; the pilot's is 12
to 24 times that, and a true 0 would be called "stays" in 0 to 6 % of sets. The depth half
needs a true difference of 0.17 to 0.37 with three seeds and 0.14 to 0.30 with twenty, with
either sign. Seeds do not mend this: the test asks for more than twice the spread whatever
their number. More test eyes do not mend it: nearly all of the spread is the seed's own part
(0.1448 with two eyes, 0.1441 with eyes without end). Only a much smaller spread of K2
between seeds would: about 0.02 to 0.03 for a pass of the wiring half at a true difference of
1.5 margins, about 0.01 for the depth half, and 0.0075 for a fail. The pilot's spreads are 3
to 24 times those.

**S5: its fail is not reachable; its pass is, on the P labels.** The fail asks that the
difference "stays at or below +0.02" on all four scores, K2 in both forms among them. With
K2's spread a true 0 stays in 6 to 9 % of sets of three seeds and in fewer than 1 in 500 of
ten. The pass asks one of four: on the three P labels the spread was 0.003 to 0.015, so a true
difference of 0.022 to 0.049 is seen with three seeds; on K2 a difference of 0.17 to 0.37.

**S4: within reach only at the low end of the pilot's spreads.** Margin and bound are both
0.02, and the spreads were 0.0032 to 0.0161 (0.16 to 0.81 margins). A pass needs a true
difference of 0.023 to 0.052 in L or in U with three seeds, 0.022 to 0.044 with ten. A fail
needs both differences "within 0.02 of 0", so a spread of at most 0.0056 to 0.0071 in both;
at the pilot's four spreads a true 0 is called "within" in 73 %, 62 %, 100 % and 16 % of sets
of three seeds. In the pilot the sizes of these two differences were 0.011 and 0.022: right
at the margin. A row whose margin is as small as the spread of its difference cannot be
counted on to end in a word.

**S2x: its sentence "bought nothing" is hardly reachable.** It needs both differences within
0.02 of 0. Spreads 0.0082 to 0.0148; a true 0 is called "within" in 20 to 61 % of sets of
three seeds, and in 4 to 68 % of ten. Its other sentence ("counts at +0.05") can see 0.057 to
0.062.

**S3: its fail is within reach only at the low end.** The fail needs R less Z to stay at or
below +0.02 in L and in U: spreads 0.0039 to 0.0157; a true 0 stays in 35 %, 89 %, 100 % and
39 % of sets of three seeds. Its pass (two differences count at +0.05 in one score) can see
0.052 to 0.065.

**S1: decidable for a pass; its fail hangs on the spread.** A pass needs four differences of
0.053 to 0.073 or more (three seeds; 0.052 to 0.061 with ten). A fail needs R less the rule to
stay at or below +0.02 in the row all of L or of U: at the pilot's spreads a true 0 stays in
83 % and 79 % of sets (L) and in 96 % and 27 % (U).

**S2: decidable**, if the true difference does not lie near 0.05: margin and bound are the
same number, so a band about it stays undecided by design. "Counts" can see 0.056 to 0.075;
"stays at or below 0.05" comes out for a true 0 in 69 to 100 % of sets.

In one sentence: with the test as written, every word that hangs on K2 and every "no" at the
bound 0.02 was out of reach in 3D-1 whether or not its arms were trained out, and would be
again; the passes at the margin 0.05 are within reach where the true difference is at least
about 0.055 to 0.075.

Judgement, for the designers of the options (nothing here is a rule): what would bring the
rows within reach is not more seeds of the same test. It is one or more of: a test on the
error of the mean in place of the spread; units that are each the mean of several trainings;
margins and bounds that are set from the spreads of this pilot before any new score is seen; a
score for artery against vein whose spread between seeds is known before the experiment
starts; and test volumes of more eyes and more scans, if a word is to hold beyond the eyes
read. Each is a change of the rule and belongs in a protocol, fixed before training.

## 6. What is not known

- The spread between seeds of an arm that is trained out. Every spread here is of arms at
  2,000 or 4,000 steps, most of which the guard called not trained out.
- Any spread between seeds better than within a factor of 0.58 to 4.4 for one difference
  (three seeds). The pooled numbers of section 1 are firmer (22 to 28 degrees of freedom) but
  assume that the arms spread alike, which their least and most (a factor of 7 to 65 apart) put
  in doubt.
- How much eyes differ. Two test eyes are one degree of freedom; the third eye exists for arm
  H alone.
- Whether K2's spread between seeds falls with longer training. It fell in three arms and
  rose in three from 2,000 to 4,000 steps.
- Whether the d_i are normal. The power numbers assume it; with three seeds it cannot be
  checked.
- What the spread is on eyes of the package's capillary code, on another grid, another
  network or another test family. The pilot is of eight prototype eyes and one small network.
- The number of pixels that K2 counts in each test eye: not in the scores.
- Whether seeds of two arms with the same number are tied (the same number sets the first
  weights of both). The spreads of the differences are measured as they are, so this does not
  bias them; it matters only for guessing a difference's spread from two arms' spreads.

## 7. To make the numbers again

    cd three_d/exp2_options/pilot
    nice -n 15 /opt/vev/bin/python -B spread.py            # writes spread.json, about five minutes

`power_of_the_rule_copy.py` is a byte copy of `three_d/exp1/protocol/power_of_the_rule.py`
(SHA-256 f1b6694c...dc485e, both); the script runs the copy and holds its own quick search
against the helper's function on five cases (all the same). It reads `scores.json`,
`rules/rules.json`, `makings/making_1.json`, `trained_out.json` and the `record.json` of the
runs. It opens no file of a test eye, no answers of a network and nothing of the folders that
are closed. `spread_first_run.json` is the output of the first run (03:41 to 03:46 UTC),
before three tables of counts were added to the script; the numbers that both hold are the
same. `make_pilot_json.py` writes `three_d/exp2_options/pilot.json`, the result in full, from
`spread.json`.

## Appendix A. The spread between the three seeds, arm by arm

Measured. The spread of the score of a run over seeds 0, 1 and 2, at 2,000 / 4,000 steps
(`spread.json` -> `1_spread_of_each_score` -> `by_score_and_arm` -> score -> arm ->
`sd_between_seeds_of_the_12_volume_mean`). A dash: the arm has no such runs or no such score.
Each number is from three seeds and is known within a factor of 0.58 to 4.4.

| score | R | H | N | Z | X | R0 | 2D-V | 2D-P |
|---|---|---|---|---|---|---|---|---|
| L.all | 0.0076 / 0.0071 | 0.0007 / 0.0007 | 0.0015 / 0.0039 | 0.0028 / 0.0088 | 0.0037 / 0.0057 | 0.0091 / - | - / - | - / - |
| L.capillary | 0.0081 / 0.0091 | 0.0013 / 0.0012 | 0.0011 / 0.0030 | 0.0023 / 0.0116 | 0.0037 / 0.0051 | 0.0126 / - | - / - | - / - |
| U.all | 0.0187 / 0.0051 | 0.0040 / 0.0054 | 0.0136 / 0.0072 | 0.0047 / 0.0029 | 0.0105 / 0.0196 | 0.0153 / - | - / - | - / - |
| U.capillary | 0.0213 / 0.0034 | 0.0017 / 0.0064 | 0.0145 / 0.0052 | 0.0052 / 0.0076 | 0.0172 / 0.0200 | 0.0192 / - | - / - | - / - |
| K2 | 0.1275 / 0.0222 | 0.0746 / 0.0051 | 0.0761 / 0.1455 | 0.0922 / 0.0590 | 0.0298 / 0.0566 | 0.1501 / - | 0.0141 / 0.0519 | 0.0115 / - |
| K2.without_largest | 0.1117 / 0.0184 | 0.0664 / 0.0047 | 0.0512 / 0.1774 | 0.0991 / 0.0424 | 0.0384 / 0.0684 | 0.1697 / - | 0.0363 / 0.0472 | 0.0142 / - |
| P.lumen | 0.0028 / 0.0044 | 0.0009 / 0.0006 | 0.0025 / 0.0038 | 0.0100 / 0.0071 | 0.0019 / 0.0014 | 0.0131 / - | 0.0002 / 0.0006 | 0.0003 / - |
| P.large | 0.0138 / 0.0052 | 0.0138 / 0.0094 | 0.0100 / 0.0085 | 0.0189 / 0.0046 | 0.0096 / 0.0333 | 0.0152 / - | 0.0016 / 0.0008 | 0.0026 / - |
| P.capillary | 0.0062 / 0.0048 | 0.0017 / 0.0012 | 0.0013 / 0.0013 | 0.0129 / 0.0070 | 0.0030 / 0.0056 | 0.0103 / - | 0.0004 / 0.0015 | 0.0005 / - |

Between the two eyes the spread lies, by arm and number of steps, from 0.008 to 0.022 in L
all, 0.013 to 0.026 in L capillary, 0.009 to 0.043 in U all, 0.011 to 0.060 in U capillary,
0.016 to 0.047 in K2, 0.018 to 0.060 in K2 without the largest vessel, 0.0003 to 0.009 in P
lumen, 0.008 to 0.018 in P large and 0.0004 to 0.007 in P capillary. Between the scans of an
eye it lies from 0.034 to 0.058 in L all, 0.040 to 0.070 in L capillary, 0.042 to 0.077 in U
all, 0.043 to 0.081 in U capillary, 0.007 to 0.050 in K2, 0.007 to 0.048 in K2 without the
largest, 0.0005 to 0.017 in P lumen, 0.004 to 0.056 in P large and 0.0006 to 0.020 in P
capillary (same place, `sd_between_the_two_eyes_of_the_6_scan_mean` and
`sd_between_scans_of_an_eye_single_volumes`).
