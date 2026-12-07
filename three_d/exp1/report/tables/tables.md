# Tables of stage S of experiment 3D-1

Made by `report/tables/make_tables.py` from the frozen files of the queue, the making of the reading that holds (making 1) and the gate's file. The script computes no test and no word: the words, the sentence names and the differences are those of making 1, copied. `report/tables/numbers.json` holds every number of these tables with the digits that its file holds, and beside it the file and the key path it came from.

**Every row of the reading has the word `not decided: not trained out`.** The guard 'trained out' gave it (part 1). The guard gives the scores and the differences of parts 2 to 4 no word; each table of them stands under a sentence that says so. No table is ordered by a score, and nothing here holds one arm against another in words.

What the numbers are: scores on simulated volumes of the prototype eyes 6007 and 6008 (the test eyes), with depth physics that is assumed; the eyes are prototype networks whose flow is not solved. Nothing here is a number of a real volume.

How numbers are printed: with four decimals, as the printing command did; with six in the tables of the guard and of the rate e; a difference with six or more where a number that a test reads lies within 0.0005 of an edge of that test (each table says which); counts, seeds, margins, bounds and the numbers of the gate with the digits that the file holds. `null`, `true` and `false` are values of the files. A dash stands where a run or a rule does not have a score. Columns marked 'computed' were worked out by the script from the numbers beside them.

The parts: 1 the guard; 2 the rows of the reading; 3 the scores of every run; 4 the rules; 5 in how many volumes a score was no number; 6 the gate; 7 the freeze, the two scorers, the digests; 8 the differences at an edge. The annex after the marked line is not for the report.

## 1. The guard 'trained out'

File: `harness/runs/trained_out.json` (written `2026-12-06T01:48:27Z`). For every arm the file holds the loss of seed 0 after n steps and the loss of its twin, the run of seed 0 with 2 n steps, each on the fixed set of 64 windows of the arm's own training volumes (protocol, 4.2), their ratio and the word. The line is 0.95 (key `line`): by the protocol (4.2) an arm is trained out when the twin's loss is not below that share of the loss of seed 0. The column 'ratio less line' is computed here from the two numbers of the file; below 0 the ratio lies below the line. Every number of this table has six decimals, so that no ratio reads as lying on the line or on its other side and two ratios that differ do not read as one. No score of a threshold field or of a test eye enters these numbers (protocol, 4.2).

### 1.1 The losses, the ratios and the words of every arm at both steps

| arm | steps: n to 2 n | loss after n steps | loss after 2 n steps | ratio | line | ratio less line (computed) | word |
|---|---|---|---|---|---|---|---|
| R | 2,000 to 4,000 | 0.332826 | 0.315319 | 0.947398 | 0.95 | -0.002602 | `not trained out` |
| H | 2,000 to 4,000 | 0.360137 | 0.346419 | 0.961908 | 0.95 | +0.011908 | `trained out` |
| N | 2,000 to 4,000 | 0.409207 | 0.387000 | 0.945731 | 0.95 | -0.004269 | `not trained out` |
| Z | 2,000 to 4,000 | 0.330502 | 0.311326 | 0.941980 | 0.95 | -0.008020 | `not trained out` |
| X | 2,000 to 4,000 | 0.350518 | 0.331000 | 0.944318 | 0.95 | -0.005682 | `not trained out` |
| R0 | 2,000 to 4,000 | 0.327650 | 0.313365 | 0.956400 | 0.95 | +0.006400 | `trained out` |
| 2D-V | 2,000 to 4,000 | 0.376142 | 0.364920 | 0.970168 | 0.95 | +0.020168 | `trained out` |
| 2D-P | 2,000 to 4,000 | 0.283875 | 0.275659 | 0.971057 | 0.95 | +0.021057 | `trained out` |
| R | 4,000 to 8,000 | 0.315319 | 0.298737 | 0.947412 | 0.95 | -0.002588 | `not trained out` |
| H | 4,000 to 8,000 | 0.346419 | 0.327083 | 0.944184 | 0.95 | -0.005816 | `not trained out` |
| N | 4,000 to 8,000 | 0.387000 | 0.369768 | 0.955473 | 0.95 | +0.005473 | `trained out` |
| Z | 4,000 to 8,000 | 0.311326 | 0.295922 | 0.950522 | 0.95 | +0.000522 | `trained out` |
| X | 4,000 to 8,000 | 0.331000 | 0.321025 | 0.969864 | 0.95 | +0.019864 | `trained out` |
| 2D-V | 4,000 to 8,000 | 0.364920 | 0.356587 | 0.977163 | 0.95 | +0.027163 | `trained out` |

Keys: `at_2000` and `at_4000` -> arm -> `loss_at_2000`, `loss_at_4000`, `loss_at_8000`, `ratio`, `word`. No entry under `at_4000` for: R0, 2D-P.

### 1.2 The runs whose scores stand in the frozen scores

File: `harness/runs/scores.json`, key `runs` (the names `{arm}_s{seed}` for 2,000 steps and `{arm}_s{seed}_4000` for 4,000). The counts are computed here from the names. A twin of 8,000 steps has no scores. The words are those of table 1.1.

| arm | runs of 2,000 steps | runs of 4,000 steps | word at 2,000 steps | word at 4,000 steps |
|---|---|---|---|---|
| R | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `not trained out` |
| H | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `trained out` | `not trained out` |
| N | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `trained out` |
| Z | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `trained out` |
| X | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `trained out` |
| R0 | 3 (seeds 0, 1, 2) | 0 | `trained out` | - |
| 2D-V | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `trained out` | `trained out` |
| 2D-P | 3 (seeds 0, 1, 2) | 0 | `trained out` | - |

In all: 24 runs of 2,000 steps; 18 runs of 4,000 steps. A dash in the last column: the file has no entry for the arm at 4,000 steps.

## 2. The rows of the reading, as making 1 gives them

File: `harness/runs/makings/making_1.json`. Every word, sentence name, difference and number of this part is copied from it; nothing is tested or worded here. A difference is the score of the first less the score of the second, seed by seed (against a rule: less the rule's one score); `mean` and `sd` are of the d_i (n - 1); `m` and `b` are the margin and the bound of the row's tests; 'caught nine times in ten' is the making's `caught_nine_in_ten`, the smallest true difference that the test 'counts' would have caught nine times in ten at that spread, found by simulating the test with a normal form that is assumed (protocol, section 5). The outcome of the tests, and the keys of `extra` that the making fills from the differences, stand in the annex alone: under a word of the guard no key of a row holds a word of the reading, and the report gives the differences as numbers only (`COORDINATOR.md`, A26, points 14 and 18).

### 2.0 All seven rows

| row | `word` | `word_on_three_seeds` | `word_on_five_seeds` | `read_at_steps` | `cut` | seeds 3 and 4: `called` | `trained` | entries of `two_readings` | sentence names | `comparisons_on_five_seeds` |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S2 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S2x | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 2 | null |
| S3 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S4 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 6 | null |
| S4-K | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S5 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 3 | null |

Sentence names in all rows: 27, of which 15 different. No row has the key `not_read_because`: true (the keys of the rows: `comparisons`, `comparisons_at_2000_steps`, `comparisons_on_five_seeds`, `cut`, `extra`, `read_at_steps`, `seeds_3_and_4`, `sentences`, `trained_out`, `two_readings`, `word`, `word_on_five_seeds`, `word_on_three_seeds`).

### 2.1 Row S1

| key | value |
|---|---|
| `word` | `not decided: not trained out` |
| `word_on_three_seeds` | `not decided: not trained out` |
| `word_on_five_seeds` | null |
| `read_at_steps` | 4,000 |
| `cut` | 0 |
| `two_readings` | empty |
| `seeds_3_and_4` | `called`: false; `arms`: none; `trained`: false |
| `sentences` | `S1.rules_were_set_in_the_held_family`; `U.what_it_is_made_of_and_the_share_of_each_band`; `rows_disagree_in_sign`; `read_at_4000_steps` |
| `comparisons_on_five_seeds` | null |
| `extra` -> `best_rule` | `L.all`: `rule4`; `L.capillary`: `rule4`; `U.all`: `rule4`; `U.capillary`: `rule4` |
| keys of `extra` that the making fills from the differences (annex) | `fails_in`, `nothing_to_learn_in` |

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| H | `trained out` | 0.360137 | 0.346419 | 0.961908 | `not trained out` | 0.346419 | 0.327083 | 0.944184 |

**Row S1: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-rule.L.all` | `R` | `rule4_L.all` | `L.all` | 3 | 0.0791 | 0.0656 | 0.0765 | 0.0737 | 0.0071 | 0.05 | 0.02 | null |
| `R-rule.L.capillary` | `R` | `rule4_L.capillary` | `L.capillary` | 3 | 0.0307 | 0.0137 | 0.0277 | 0.0240 | 0.0091 | 0.05 | 0.02 | 0.057 |
| `R-rule.U.all` | `R` | `rule4_U.all` | `U.all` | 3 | 0.0207 | 0.0246 | 0.0309 | 0.0254 | 0.0051 | 0.05 | 0.02 | 0.054 |
| `R-rule.U.capillary` | `R` | `rule4_U.capillary` | `U.capillary` | 3 | -0.0272 | -0.0274 | -0.0215 | -0.0254 | 0.0034 | 0.05 | 0.02 | 0.053 |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1769 | 0.1782 | 0.1782 | 0.1778 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2261 | 0.2353 | 0.2258 | 0.2291 | 0.0054 | 0.05 | null | null |

Keys: `S1` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-rule.L.all` | all | 0.0737 | 0.6589 | 0.6371 | false |
|  | wide | 0.1816 | 0.8197 | 0.8142 |  |
|  | capillary | 0.0281 | 0.6093 | 0.5822 |  |
| `R-rule.U.all` | all | 0.0254 | 0.5140 | 0.4475 | true |
|  | wide | 0.0240 | 0.7027 | 0.7655 |  |
|  | capillary | -0.0193 | 0.4698 | 0.3735 |  |
| `H-rule.L.all` | all | 0.1778 | 0.7758 | 0.6371 | false |
|  | wide | 0.2603 | 0.8850 | 0.8142 |  |
|  | capillary | 0.1519 | 0.7422 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2291 | 0.6800 | 0.4475 | false |
|  | wide | 0.2083 | 0.8211 | 0.7655 |  |
|  | capillary | 0.2202 | 0.6470 | 0.3735 |  |

**Row S1: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-rule.L.all` | `R` | `rule4_L.all` | `L.all` | 3 | 0.0541 | 0.0666 | 0.0680 | 0.0629 | 0.0076 | 0.05 | 0.02 | null |
| `R-rule.L.capillary` | `R` | `rule4_L.capillary` | `L.capillary` | 3 | 0.0030 | 0.0142 | 0.0188 | 0.0120 | 0.0081 | 0.05 | 0.02 | 0.057 |
| `R-rule.U.all` | `R` | `rule4_U.all` | `U.all` | 3 | -0.0077 | 0.0271 | 0.0214 | 0.0136 | 0.0187 | 0.05 | 0.02 | 0.068 |
| `R-rule.U.capillary` | `R` | `rule4_U.capillary` | `U.capillary` | 3 | -0.0582 | -0.0172 | -0.0276 | -0.0343 | 0.0213 | 0.05 | 0.02 | 0.073 |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1705 | 0.1691 | 0.1695 | 0.1697 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2154 | 0.2074 | 0.2127 | 0.2118 | 0.0040 | 0.05 | null | null |

Keys: `S1` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-rule.L.all` | all | 0.0629 | 0.6463 | 0.6371 | false |
|  | wide | 0.1712 | 0.8132 | 0.8142 |  |
|  | capillary | 0.0161 | 0.5949 | 0.5822 |  |
| `R-rule.U.all` | all | 0.0136 | 0.5197 | 0.4475 | true |
|  | wide | 0.0061 | 0.7198 | 0.7655 |  |
|  | capillary | -0.0282 | 0.4730 | 0.3735 |  |
| `H-rule.L.all` | all | 0.1697 | 0.7775 | 0.6371 | false |
|  | wide | 0.2481 | 0.8919 | 0.8142 |  |
|  | capillary | 0.1444 | 0.7423 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2118 | 0.6684 | 0.4475 | false |
|  | wide | 0.1888 | 0.8260 | 0.7655 |  |
|  | capillary | 0.2034 | 0.6315 | 0.3735 |  |

### 2.2 Row S2

| key | value |
|---|---|
| `word` | `not decided: not trained out` |
| `word_on_three_seeds` | `not decided: not trained out` |
| `word_on_five_seeds` | null |
| `read_at_steps` | 4,000 |
| `cut` | 0 |
| `two_readings` | empty |
| `seeds_3_and_4` | `called`: false; `arms`: none; `trained`: false |
| `sentences` | `S2.easier_to_pass_than_in_version_2`; `S2.rules_were_set_in_the_held_family`; `U.what_it_is_made_of_and_the_share_of_each_band`; `read_at_4000_steps` |
| `comparisons_on_five_seeds` | null |
| keys of `extra` that the making fills from the differences (annex) | `word_of_the_score` |

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| H | `trained out` | 0.360137 | 0.346419 | 0.961908 | `not trained out` | 0.346419 | 0.327083 | 0.944184 |
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |

**Row S2: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `H-R.L.all` | `H` | `R` | `L.all` | 3 | 0.0978 | 0.1125 | 0.1017 | 0.1040 | 0.0076 | 0.05 | 0.05 | null |
| `H-R.U.all` | `H` | `R` | `U.all` | 3 | 0.2054 | 0.2106 | 0.1949 | 0.2037 | 0.0080 | 0.05 | 0.05 | null |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1769 | 0.1782 | 0.1782 | 0.1778 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2261 | 0.2353 | 0.2258 | 0.2291 | 0.0054 | 0.05 | null | null |

Keys: `S2` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `H-R.L.all` | all | 0.1040 | 0.7758 | 0.6589 | false |
|  | wide | 0.0787 | 0.8850 | 0.8197 |  |
|  | capillary | 0.1238 | 0.7422 | 0.6093 |  |
| `H-R.U.all` | all | 0.2037 | 0.6800 | 0.5140 | false |
|  | wide | 0.1843 | 0.8211 | 0.7027 |  |
|  | capillary | 0.2394 | 0.6470 | 0.4698 |  |
| `H-rule.L.all` | all | 0.1778 | 0.7758 | 0.6371 | false |
|  | wide | 0.2603 | 0.8850 | 0.8142 |  |
|  | capillary | 0.1519 | 0.7422 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2291 | 0.6800 | 0.4475 | false |
|  | wide | 0.2083 | 0.8211 | 0.7655 |  |
|  | capillary | 0.2202 | 0.6470 | 0.3735 |  |

**Row S2: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `H-R.L.all` | `H` | `R` | `L.all` | 3 | 0.1164 | 0.1025 | 0.1016 | 0.1068 | 0.0083 | 0.05 | 0.05 | null |
| `H-R.U.all` | `H` | `R` | `U.all` | 3 | 0.2231 | 0.1803 | 0.1913 | 0.1982 | 0.0222 | 0.05 | 0.05 | null |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1705 | 0.1691 | 0.1695 | 0.1697 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2154 | 0.2074 | 0.2127 | 0.2118 | 0.0040 | 0.05 | null | null |

Keys: `S2` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `H-R.L.all` | all | 0.1068 | 0.7775 | 0.6463 | false |
|  | wide | 0.0769 | 0.8919 | 0.8132 |  |
|  | capillary | 0.1283 | 0.7423 | 0.5949 |  |
| `H-R.U.all` | all | 0.1982 | 0.6684 | 0.5197 | false |
|  | wide | 0.1827 | 0.8260 | 0.7198 |  |
|  | capillary | 0.2316 | 0.6315 | 0.4730 |  |
| `H-rule.L.all` | all | 0.1697 | 0.7775 | 0.6371 | false |
|  | wide | 0.2481 | 0.8919 | 0.8142 |  |
|  | capillary | 0.1444 | 0.7423 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2118 | 0.6684 | 0.4475 | false |
|  | wide | 0.1888 | 0.8260 | 0.7655 |  |
|  | capillary | 0.2034 | 0.6315 | 0.3735 |  |

### 2.3 Row S2x

| key | value |
|---|---|
| `word` | `not decided: not trained out` |
| `word_on_three_seeds` | `not decided: not trained out` |
| `word_on_five_seeds` | null |
| `read_at_steps` | 4,000 |
| `cut` | 0 |
| `two_readings` | empty |
| `seeds_3_and_4` | `called`: false; `arms`: none; `trained`: false |
| `sentences` | `U.what_it_is_made_of_and_the_share_of_each_band`; `read_at_4000_steps` |
| `comparisons_on_five_seeds` | null |
| `extra` -> `x_was_cut` | false |
| keys of `extra` that the making fills from the differences (annex) | `counts_in`, `within_in` |

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| X | `not trained out` | 0.350518 | 0.331000 | 0.944318 | `trained out` | 0.331000 | 0.321025 | 0.969864 |

**Row S2x: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-X.L.all` | `R` | `X` | `L.all` | 3 | 0.0559 | 0.0334 | 0.0548 | 0.0480 | 0.0127 | 0.05 | 0.02 | 0.06 |
| `R-X.U.all` | `R` | `X` | `U.all` | 3 | 0.0898 | 0.0695 | 0.0611 | 0.0735 | 0.0148 | 0.05 | 0.02 | null |

Keys: `S2x` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-X.L.all` | all | 0.0480 | 0.6589 | 0.6443 | false |
|  | wide | 0.0931 | 0.8197 | 0.7532 |  |
|  | capillary | 0.0401 | 0.6093 | 0.6108 |  |
| `R-X.U.all` | all | 0.0735 | 0.5140 | 0.6137 | false |
|  | wide | 0.1186 | 0.7027 | 0.7807 |  |
|  | capillary | 0.0635 | 0.4698 | 0.5746 |  |

**Row S2x: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-X.L.all` | `R` | `X` | `L.all` | 3 | 0.0314 | 0.0402 | 0.0490 | 0.0402 | 0.0088 | 0.05 | 0.02 | 0.057 |
| `R-X.U.all` | `R` | `X` | `U.all` | 3 | 0.0619 | 0.0773 | 0.0743 | 0.0712 | 0.0082 | 0.05 | 0.02 | null |

Keys: `S2x` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-X.L.all` | all | 0.0402 | 0.6463 | 0.6383 | false |
|  | wide | 0.0922 | 0.8132 | 0.7407 |  |
|  | capillary | 0.0295 | 0.5949 | 0.6068 |  |
| `R-X.U.all` | all | 0.0712 | 0.5197 | 0.5925 | false |
|  | wide | 0.1073 | 0.7198 | 0.7633 |  |
|  | capillary | 0.0658 | 0.4730 | 0.5525 |  |

### 2.4 Row S3

| key | value |
|---|---|
| `word` | `not decided: not trained out` |
| `word_on_three_seeds` | `not decided: not trained out` |
| `word_on_five_seeds` | null |
| `read_at_steps` | 4,000 |
| `cut` | 0 |
| `two_readings` | empty |
| `seeds_3_and_4` | `called`: false; `arms`: none; `trained`: false |
| `sentences` | `S3.the_stack_as_built_is_not_written`; `U.what_it_is_made_of_and_the_share_of_each_band`; `rows_disagree_in_sign`; `read_at_4000_steps` |
| `comparisons_on_five_seeds` | null |
| `extra` -> `x_was_cut` | false |
| keys of `extra` that the making fills from the differences (annex) | `pass_earned_in`, `shortcut`, `z_loss_not_told` |

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| Z | `not trained out` | 0.330502 | 0.311326 | 0.941980 | `trained out` | 0.311326 | 0.295922 | 0.950522 |
| X | `not trained out` | 0.350518 | 0.331000 | 0.944318 | `trained out` | 0.331000 | 0.321025 | 0.969864 |

**Row S3: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-Z.L.all` | `R` | `Z` | `L.all` | 3 | 0.0590 | 0.0280 | 0.0476 | 0.0449 | 0.0157 | 0.05 | 0.02 | 0.063 |
| `R-Z.U.all` | `R` | `Z` | `U.all` | 3 | 0.0731 | 0.0714 | 0.0789 | 0.0744 | 0.0039 | 0.05 | 0.02 | null |
| `X-Z.L.all` | `X` | `Z` | `L.all` | 3 | 0.0031 | -0.0054 | -0.0072 | -0.0031 | 0.0055 | 0.05 | 0.02 | 0.055 |
| `X-Z.U.all` | `X` | `Z` | `U.all` | 3 | -0.0167 | 0.0018 | 0.0178 | 0.0010 | 0.0173 | 0.05 | 0.02 | 0.065 |
| `Z-X.e.L` | `Z` | `X` | `e.L` | 3 | -0.003168 | 0.000230 | -0.002442 | -0.001793 | 0.001789 | 0.0 | null | 0.006 |
| `Z-R.e.L` | `Z` | `R` | `e.L` | 3 | 0.0034 | 0.0070 | 0.0047 | 0.0050 | 0.0018 | 0.0 | null | null |
| `Z-X.e.U` | `Z` | `X` | `e.U` | 3 | -0.0183 | 0.0112 | 0.0093 | 0.0007 | 0.0165 | 0.0 | null | 0.054 |
| `Z-R.e.U` | `Z` | `R` | `e.U` | 3 | 0.0455 | 0.0603 | 0.0600 | 0.0553 | 0.0085 | 0.0 | null | null |

Keys: `S3` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `Z-X.e.L` (6). Differences of the rate e (part 3.7), with the margin 0 and no bound: `Z-X.e.L`, `Z-R.e.L`, `Z-X.e.U`, `Z-R.e.U`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-Z.L.all` | all | 0.0449 | 0.6589 | 0.6347 | false |
|  | wide | 0.0705 | 0.8197 | 0.8072 |  |
|  | capillary | 0.0443 | 0.6093 | 0.5817 |  |
| `R-Z.U.all` | all | 0.0744 | 0.5140 | 0.5843 | false |
|  | wide | 0.1275 | 0.7027 | 0.7460 |  |
|  | capillary | 0.0630 | 0.4698 | 0.5466 |  |
| `X-Z.L.all` | all | -0.0031 | 0.6443 | 0.6347 | true |
|  | wide | -0.0226 | 0.7532 | 0.8072 |  |
|  | capillary | 0.0042 | 0.6108 | 0.5817 |  |
| `X-Z.U.all` | all | 0.0010 | 0.6137 | 0.5843 | true |
|  | wide | 0.0089 | 0.7807 | 0.7460 |  |
|  | capillary | -0.0005 | 0.5746 | 0.5466 |  |

**Row S3: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-Z.L.all` | `R` | `Z` | `L.all` | 3 | 0.020152 | 0.027295 | 0.032752 | 0.026733 | 0.006319 | 0.05 | 0.02 | 0.055 |
| `R-Z.U.all` | `R` | `Z` | `U.all` | 3 | 0.0607 | 0.0863 | 0.0850 | 0.0773 | 0.0144 | 0.05 | 0.02 | null |
| `X-Z.L.all` | `X` | `Z` | `L.all` | 3 | -0.0112 | -0.0129 | -0.0162 | -0.0135 | 0.0025 | 0.05 | 0.02 | 0.052 |
| `X-Z.U.all` | `X` | `Z` | `U.all` | 3 | -0.0011 | 0.0089 | 0.0106 | 0.0062 | 0.0064 | 0.05 | 0.02 | 0.055 |
| `Z-X.e.L` | `Z` | `X` | `e.L` | 3 | -0.0078 | -0.0021 | 0.0006 | -0.0031 | 0.0043 | 0.0 | null | 0.014 |
| `Z-R.e.L` | `Z` | `R` | `e.L` | 3 | 0.0023 | 0.0039 | 0.0056 | 0.0040 | 0.0016 | 0.0 | null | null |
| `Z-X.e.U` | `Z` | `X` | `e.U` | 3 | -0.0230 | 0.0045 | 0.0267 | 0.0027 | 0.0249 | 0.0 | null | 0.08 |
| `Z-R.e.U` | `Z` | `R` | `e.U` | 3 | 0.0531 | 0.0568 | 0.0649 | 0.0583 | 0.0060 | 0.0 | null | null |

Keys: `S3` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R-Z.L.all` (6). Differences of the rate e (part 3.7), with the margin 0 and no bound: `Z-X.e.L`, `Z-R.e.L`, `Z-X.e.U`, `Z-R.e.U`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-Z.L.all` | all | 0.026733 | 0.6463 | 0.6507 | false |
|  | wide | 0.0558 | 0.8132 | 0.8208 |  |
|  | capillary | 0.0247 | 0.5949 | 0.5985 |  |
| `R-Z.U.all` | all | 0.0773 | 0.5197 | 0.5986 | false |
|  | wide | 0.1185 | 0.7198 | 0.7672 |  |
|  | capillary | 0.0708 | 0.4730 | 0.5595 |  |
| `X-Z.L.all` | all | -0.0135 | 0.6383 | 0.6507 | false |
|  | wide | -0.0364 | 0.7407 | 0.8208 |  |
|  | capillary | -0.0048 | 0.6068 | 0.5985 |  |
| `X-Z.U.all` | all | 0.0062 | 0.5925 | 0.5986 | false |
|  | wide | 0.0111 | 0.7633 | 0.7672 |  |
|  | capillary | 0.0049 | 0.5525 | 0.5595 |  |

### 2.5 Row S4

| key | value |
|---|---|
| `word` | `not decided: not trained out` |
| `word_on_three_seeds` | `not decided: not trained out` |
| `word_on_five_seeds` | null |
| `read_at_steps` | 4,000 |
| `cut` | 0 |
| `two_readings` | empty |
| `seeds_3_and_4` | `called`: false; `arms`: none; `trained`: false |
| `sentences` | `S4.words_by_the_gate`; `S4.against_short_random_tubes`; `S4.arm_N_stays_in_stage_R`; `U.what_it_is_made_of_and_the_share_of_each_band`; `rows_disagree_in_sign`; `read_at_4000_steps` |
| `comparisons_on_five_seeds` | null |
| `extra` -> `word_with_thresholds_from_eye_6006` | `not decided: not trained out` |
| keys of `extra` that the making fills from the differences (annex) | `depends_on_where_the_threshold_was_set`, `tubes_teach_more` |

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| N | `not trained out` | 0.409207 | 0.387000 | 0.945731 | `trained out` | 0.387000 | 0.369768 | 0.955473 |

**Row S4: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.L.all` | `R` | `N` | `L.all` | 3 | -0.0033 | -0.0173 | -0.0129 | -0.0112 | 0.0072 | 0.02 | 0.02 | 0.027 |
| `R-N.U.all` | `R` | `N` | `U.all` | 3 | 0.0211 | 0.0253 | 0.0190 | 0.0218 | 0.0032 | 0.02 | 0.02 | null |
| `R-N.L.all.eye6006` | `R` | `N` | `L.all` | 3 | -0.0030 | -0.0180 | -0.0122 | -0.0110 | 0.0076 | 0.02 | 0.02 | 0.028 |
| `R-N.U.all.eye6006` | `R` | `N` | `U.all` | 3 | 0.0186 | 0.0188 | 0.0190 | 0.0188 | 0.0002 | 0.02 | 0.02 | 0.021 |
| `R-N.area_under_precision_recall.once` | `R` | `N` | `area_under_precision_recall.once` | 3 | 0.000376 | -0.010198 | -0.020475 | -0.010099 | 0.010426 | 0.02 | 0.02 | 0.034 |

Keys: `S4` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R-N.area_under_precision_recall.once` (6). No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-N.area_under_precision_recall.once`. Read with the thresholds of eye 6006 for N (the set `eye6006`), beside the row: `R-N.L.all.eye6006`, `R-N.U.all.eye6006`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-N.L.all` | all | -0.0112 | 0.6589 | 0.7193 | true |
|  | wide | 0.0297 | 0.8197 | 0.8528 |  |
|  | capillary | -0.0156 | 0.6093 | 0.6781 |  |
| `R-N.U.all` | all | 0.0218 | 0.5140 | 0.5590 | false |
|  | wide | 0.0513 | 0.7027 | 0.7437 |  |
|  | capillary | 0.0251 | 0.4698 | 0.5160 |  |
| `R-N.L.all.eye6006` | all | -0.0110 | 0.6589 | 0.7048 | true |
|  | wide | 0.0229 | 0.8197 | 0.8414 |  |
|  | capillary | -0.0144 | 0.6093 | 0.6627 |  |
| `R-N.U.all.eye6006` | all | 0.0188 | 0.5140 | 0.5427 | false |
|  | wide | 0.0426 | 0.7027 | 0.7281 |  |
|  | capillary | 0.0234 | 0.4698 | 0.4995 |  |

**Row S4: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.L.all` | `R` | `N` | `L.all` | 3 | -0.0237 | -0.0089 | -0.0102 | -0.0143 | 0.0082 | 0.02 | 0.02 | 0.029 |
| `R-N.U.all` | `R` | `N` | `U.all` | 3 | -0.0030 | 0.0098 | 0.0290 | 0.0119 | 0.0161 | 0.02 | 0.02 | 0.052 |
| `R-N.L.all.eye6006` | `R` | `N` | `L.all` | 3 | -0.0240 | -0.0076 | -0.0101 | -0.0139 | 0.0088 | 0.02 | 0.02 | 0.03 |
| `R-N.U.all.eye6006` | `R` | `N` | `U.all` | 3 | -0.0095 | 0.0075 | 0.0255 | 0.0079 | 0.0175 | 0.02 | 0.02 | 0.057 |
| `R-N.area_under_precision_recall.once` | `R` | `N` | `area_under_precision_recall.once` | 3 | -0.0236 | -0.0036 | -0.0160 | -0.0144 | 0.0101 | 0.02 | 0.02 | 0.033 |

Keys: `S4` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-N.area_under_precision_recall.once`. Read with the thresholds of eye 6006 for N (the set `eye6006`), beside the row: `R-N.L.all.eye6006`, `R-N.U.all.eye6006`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-N.L.all` | all | -0.0143 | 0.6463 | 0.7152 | true |
|  | wide | 0.0203 | 0.8132 | 0.8638 |  |
|  | capillary | -0.0191 | 0.5949 | 0.6694 |  |
| `R-N.U.all` | all | 0.0119 | 0.5197 | 0.5753 | false |
|  | wide | 0.0355 | 0.7198 | 0.7814 |  |
|  | capillary | 0.0132 | 0.4730 | 0.5272 |  |
| `R-N.L.all.eye6006` | all | -0.0139 | 0.6463 | 0.6955 | true |
|  | wide | 0.0105 | 0.8132 | 0.8492 |  |
|  | capillary | -0.0168 | 0.5949 | 0.6481 |  |
| `R-N.U.all.eye6006` | all | 0.0079 | 0.5197 | 0.5526 | false |
|  | wide | 0.0233 | 0.7198 | 0.7602 |  |
|  | capillary | 0.0112 | 0.4730 | 0.5042 |  |

### 2.6 Row S4-K

| key | value |
|---|---|
| `word` | `not decided: not trained out` |
| `word_on_three_seeds` | `not decided: not trained out` |
| `word_on_five_seeds` | null |
| `read_at_steps` | 4,000 |
| `cut` | 0 |
| `two_readings` | empty |
| `seeds_3_and_4` | `called`: false; `arms`: none; `trained`: false |
| `sentences` | `S4-K.on_about_32_vessels_of_two_eyes`; `S4-K.the_references_see_4.5_times_the_A-scans`; `S4-K.wiring.words_by_the_gate`; `read_at_4000_steps` |
| `comparisons_on_five_seeds` | null |
| `extra` -> `wiring` | `not decided: not trained out` |
| `extra` -> `depth` | `not decided: not trained out` |
| `extra` -> `runs` | `artery`: 9.0; `vein`: 7.0 |
| `extra` -> `largest_run_share` | `artery`: 0.2070; `vein`: 0.3594 |
| keys of `extra` that the making fills from the differences (annex) | `sign_against_2D-P_differs` |

The guard for the arms of the row (2D-P is an arm of no row and stands after them): the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| N | `not trained out` | 0.409207 | 0.387000 | 0.945731 | `trained out` | 0.387000 | 0.369768 | 0.955473 |
| 2D-V | `trained out` | 0.376142 | 0.364920 | 0.970168 | `trained out` | 0.364920 | 0.356587 | 0.977163 |
| 2D-P | `trained out` | 0.283875 | 0.275659 | 0.971057 | null | - | - | - |

**Row S4-K: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.K2` | `R` | `N` | `K2` | 3 | 0.3722 | 0.1408 | 0.1056 | 0.2062 | 0.1448 | 0.05 | 0.02 | 0.466 |
| `R-N.K2.without_largest` | `R` | `N` | `K2.without_largest` | 3 | 0.3981 | 0.0999 | 0.0811 | 0.1930 | 0.1778 | 0.05 | 0.02 | 0.572 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | 0.2904 | 0.2212 | 0.1863 | 0.2326 | 0.0530 | 0.02 | null | null |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.3029 | 0.2422 | 0.1992 | 0.2481 | 0.0521 | 0.02 | null | null |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | 0.2690 | 0.2717 | 0.2338 | 0.2582 | 0.0211 | 0.02 | null | null |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.2926 | 0.2820 | 0.2606 | 0.2784 | 0.0163 | 0.02 | null | null |

Keys: `S4-K` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.K2`, `R-2D-P.K2.without_largest`. The wiring half reads `R-N.K2` and `R-N.K2.without_largest`, the depth half `R-2D-V.K2` and `R-2D-V.K2.without_largest` (`reading/records/FORMAT.md`, 2.4).

**Row S4-K: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.K2` | `R` | `N` | `K2` | 3 | -0.0287 | 0.1849 | 0.1048 | 0.0870 | 0.1079 | 0.05 | 0.02 | 0.347 |
| `R-N.K2.without_largest` | `R` | `N` | `K2.without_largest` | 3 | -0.0035 | 0.1760 | 0.1065 | 0.0930 | 0.0905 | 0.05 | 0.02 | 0.291 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | -0.0007 | 0.1981 | 0.0039 | 0.0671 | 0.1135 | 0.02 | null | 0.365 |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.0619 | 0.2005 | 0.0581 | 0.1068 | 0.0812 | 0.02 | null | 0.261 |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | -0.0141 | 0.1880 | -0.0226 | 0.0504 | 0.1193 | 0.02 | null | 0.384 |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.0149 | 0.1972 | 0.0431 | 0.0851 | 0.0981 | 0.02 | null | 0.316 |

Keys: `S4-K` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.K2`, `R-2D-P.K2.without_largest`. The wiring half reads `R-N.K2` and `R-N.K2.without_largest`, the depth half `R-2D-V.K2` and `R-2D-V.K2.without_largest` (`reading/records/FORMAT.md`, 2.4).

### 2.7 Row S5

| key | value |
|---|---|
| `word` | `not decided: not trained out` |
| `word_on_three_seeds` | `not decided: not trained out` |
| `word_on_five_seeds` | null |
| `read_at_steps` | 4,000 |
| `cut` | 0 |
| `two_readings` | empty |
| `seeds_3_and_4` | `called`: false; `arms`: none; `trained`: false |
| `sentences` | `S5.the_references_see_4.5_times_the_A-scans`; `S5.on_about_32_vessels_of_two_eyes`; `read_at_4000_steps` |
| `comparisons_on_five_seeds` | null |
| `extra` -> `every_pixel_marked` | `P.lumen`: 0.8103; `P.large`: 0.1647; `P.capillary`: 0.7061 |
| `extra` -> `runs` | `artery`: 9.0; `vein`: 7.0 |
| `extra` -> `largest_run_share` | `artery`: 0.2070; `vein`: 0.3594 |
| keys of `extra` that the making fills from the differences (annex) | `passes_on`, `stays_on`, `sign_against_2D-P_differs` |

The guard for the arms of the row (2D-P is an arm of no row and stands after them): the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| 2D-V | `trained out` | 0.376142 | 0.364920 | 0.970168 | `trained out` | 0.364920 | 0.356587 | 0.977163 |
| 2D-P | `trained out` | 0.283875 | 0.275659 | 0.971057 | null | - | - | - |

**Row S5: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-2D-V.P.lumen` | `R` | `2D-V` | `P.lumen` | 3 | -0.004613 | -0.012731 | -0.007792 | -0.008379 | 0.004090 | 0.02 | 0.02 | 0.024 |
| `R-2D-V.P.large` | `R` | `2D-V` | `P.large` | 3 | -0.0936 | -0.0886 | -0.0832 | -0.0885 | 0.0052 | 0.02 | 0.02 | 0.024 |
| `R-2D-V.P.capillary` | `R` | `2D-V` | `P.capillary` | 3 | -0.0361 | -0.0406 | -0.0341 | -0.0370 | 0.0033 | 0.02 | 0.02 | 0.023 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | 0.2904 | 0.2212 | 0.1863 | 0.2326 | 0.0530 | 0.02 | 0.02 | null |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.3029 | 0.2422 | 0.1992 | 0.2481 | 0.0521 | 0.02 | 0.02 | null |
| `R-2D-P.P.lumen` | `R` | `2D-P` | `P.lumen` | 3 | -0.0345 | -0.0437 | -0.0370 | -0.0384 | 0.0047 | 0.02 | 0.02 | 0.024 |
| `R-2D-P.P.large` | `R` | `2D-P` | `P.large` | 3 | -0.0687 | -0.0623 | -0.0538 | -0.0616 | 0.0075 | 0.02 | 0.02 | 0.027 |
| `R-2D-P.P.capillary` | `R` | `2D-P` | `P.capillary` | 3 | -0.0664 | -0.0739 | -0.0637 | -0.0680 | 0.0053 | 0.02 | 0.02 | 0.025 |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | 0.2690 | 0.2717 | 0.2338 | 0.2582 | 0.0211 | 0.02 | 0.02 | null |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.2926 | 0.2820 | 0.2606 | 0.2784 | 0.0163 | 0.02 | 0.02 | null |
| `R.own_family-2D-P.P.lumen` | `R.own_family` | `2D-P.four_pictures` | `P.lumen` | 3 | 0.001093 | -0.001078 | 0.000227 | 0.000081 | 0.001092 | 0.02 | 0.02 | 0.021 |
| `R.own_family-2D-P.P.large` | `R.own_family` | `2D-P.four_pictures` | `P.large` | 3 | -0.0612 | -0.0617 | -0.0638 | -0.0622 | 0.0014 | 0.02 | 0.02 | 0.022 |
| `R.own_family-2D-P.P.capillary` | `R.own_family` | `2D-P.four_pictures` | `P.capillary` | 3 | -0.0041 | -0.0082 | -0.0076 | -0.0066 | 0.0022 | 0.02 | 0.02 | 0.022 |
| `R.own_family-2D-P.K2` | `R.own_family` | `2D-P.four_pictures` | `K2` | 3 | 0.3301 | 0.2954 | 0.2954 | 0.3070 | 0.0200 | 0.02 | 0.02 | null |
| `R.own_family-2D-P.K2.without_largest` | `R.own_family` | `2D-P.four_pictures` | `K2.without_largest` | 3 | 0.3422 | 0.3032 | 0.3159 | 0.3204 | 0.0199 | 0.02 | 0.02 | null |

Keys: `S5` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R-2D-V.P.lumen` (6), `R.own_family-2D-P.P.lumen` (6). No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.P.lumen`, `R-2D-P.P.large`, `R-2D-P.P.capillary`, `R-2D-P.K2`, `R-2D-P.K2.without_largest`, `R.own_family-2D-P.P.lumen`, `R.own_family-2D-P.P.large`, `R.own_family-2D-P.P.capillary`, `R.own_family-2D-P.K2`, `R.own_family-2D-P.K2.without_largest`.

**Row S5: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-2D-V.P.lumen` | `R` | `2D-V` | `P.lumen` | 3 | -0.0150 | -0.0126 | -0.0096 | -0.0124 | 0.0027 | 0.02 | 0.02 | 0.022 |
| `R-2D-V.P.large` | `R` | `2D-V` | `P.large` | 3 | -0.0766 | -0.0618 | -0.0919 | -0.0767 | 0.0151 | 0.02 | 0.02 | 0.049 |
| `R-2D-V.P.capillary` | `R` | `2D-V` | `P.capillary` | 3 | -0.0441 | -0.0458 | -0.0352 | -0.0417 | 0.0057 | 0.02 | 0.02 | 0.025 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | -0.0007 | 0.1981 | 0.0039 | 0.0671 | 0.1135 | 0.02 | 0.02 | 0.365 |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.0619 | 0.2005 | 0.0581 | 0.1068 | 0.0812 | 0.02 | 0.02 | 0.261 |
| `R-2D-P.P.lumen` | `R` | `2D-P` | `P.lumen` | 3 | -0.0459 | -0.0440 | -0.0404 | -0.0434 | 0.0028 | 0.02 | 0.02 | 0.023 |
| `R-2D-P.P.large` | `R` | `2D-P` | `P.large` | 3 | -0.0545 | -0.0391 | -0.0623 | -0.0520 | 0.0118 | 0.02 | 0.02 | 0.038 |
| `R-2D-P.P.capillary` | `R` | `2D-P` | `P.capillary` | 3 | -0.0771 | -0.0797 | -0.0673 | -0.0747 | 0.0066 | 0.02 | 0.02 | 0.026 |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | -0.0141 | 0.1880 | -0.0226 | 0.0504 | 0.1193 | 0.02 | 0.02 | 0.384 |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.0149 | 0.1972 | 0.0431 | 0.0851 | 0.0981 | 0.02 | 0.02 | 0.316 |
| `R.own_family-2D-P.P.lumen` | `R.own_family` | `2D-P.four_pictures` | `P.lumen` | 3 | -0.004812 | -0.001364 | -0.002888 | -0.003021 | 0.001728 | 0.02 | 0.02 | 0.022 |
| `R.own_family-2D-P.P.large` | `R.own_family` | `2D-P.four_pictures` | `P.large` | 3 | -0.0676 | -0.0557 | -0.0651 | -0.0628 | 0.0062 | 0.02 | 0.02 | 0.026 |
| `R.own_family-2D-P.P.capillary` | `R.own_family` | `2D-P.four_pictures` | `P.capillary` | 3 | -0.0092 | -0.0141 | -0.0063 | -0.0098 | 0.0040 | 0.02 | 0.02 | 0.023 |
| `R.own_family-2D-P.K2` | `R.own_family` | `2D-P.four_pictures` | `K2` | 3 | -0.0136 | 0.2437 | 0.0699 | 0.1000 | 0.1313 | 0.02 | 0.02 | 0.422 |
| `R.own_family-2D-P.K2.without_largest` | `R.own_family` | `2D-P.four_pictures` | `K2.without_largest` | 3 | 0.0176 | 0.2548 | 0.1199 | 0.1308 | 0.1190 | 0.02 | 0.02 | 0.383 |

Keys: `S5` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R.own_family-2D-P.P.lumen` (6). No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.P.lumen`, `R-2D-P.P.large`, `R-2D-P.P.capillary`, `R-2D-P.K2`, `R-2D-P.K2.without_largest`, `R.own_family-2D-P.P.lumen`, `R.own_family-2D-P.P.large`, `R.own_family-2D-P.P.capillary`, `R.own_family-2D-P.K2`, `R.own_family-2D-P.K2.without_largest`.

## 3. The scores of every run

File: `harness/runs/scores.json`, keys `runs` -> run -> threshold set -> `main` (the mean over the twelve main test volumes: eyes 6007 and 6008, held family, six scans each), `per_eye`, `own_family`. Every score is one on simulated volumes of the two prototype test eyes, with depth physics that is assumed. The arms stand in the order in which `trained_out.json` names them; that is no order by a score. Thresholds: `own` is the set that the reading reads; arm N has a second set, with thresholds from eye 6006 (`eye6006`). A dash stands where a run does not have a score: a 2D reference has no L, U or K3 (the file printed at 02:48 UTC shows 'nan' there; no such score is 'no number', see part 5). No scores of runs of 4,000 steps stand for: R0, 2D-P.

### 3.1 The nine names that the printing command shows

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.capillary` | `U.all` | `U.capillary` | `K3` | `K2` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6100 | 0.4027 | 0.3984 | 0.5728 | 0.5867 | 0.8974 | 0.7991 | 0.8026 |
| R | 1 | 2,000 | own | 0.6576 | 0.6212 | 0.4375 | 0.4394 | 0.7759 | 0.8112 | 0.9000 | 0.8143 | 0.8005 |
| R | 2 | 2,000 | own | 0.6590 | 0.6258 | 0.4318 | 0.4290 | 0.6168 | 0.5942 | 0.9031 | 0.7867 | 0.8121 |
| H | 0 | 2,000 | own | 0.7615 | 0.7487 | 0.6258 | 0.6546 | 0.8223 | 0.8535 | 0.9274 | 0.7779 | 0.8497 |
| H | 1 | 2,000 | own | 0.7601 | 0.7469 | 0.6178 | 0.6520 | 0.6677 | 0.7352 | 0.9257 | 0.7799 | 0.8466 |
| H | 2 | 2,000 | own | 0.7606 | 0.7462 | 0.6230 | 0.6551 | 0.8473 | 0.8732 | 0.9262 | 0.8028 | 0.8469 |
| N | 0 | 2,000 | own | 0.6688 | 0.6384 | 0.4056 | 0.3988 | 0.5958 | 0.6154 | 0.9257 | 0.7910 | 0.8231 |
| N | 0 | 2,000 | of eye 6006 | 0.6691 | 0.6375 | 0.4121 | 0.4025 | 0.5958 | 0.6154 | 0.9227 | 0.8016 | 0.8231 |
| N | 1 | 2,000 | own | 0.6665 | 0.6368 | 0.4277 | 0.4257 | 0.5677 | 0.6263 | 0.9214 | 0.8053 | 0.8232 |
| N | 1 | 2,000 | of eye 6006 | 0.6652 | 0.6345 | 0.4300 | 0.4263 | 0.5677 | 0.6263 | 0.9157 | 0.8053 | 0.8209 |
| N | 2 | 2,000 | own | 0.6693 | 0.6391 | 0.4028 | 0.4027 | 0.5733 | 0.4894 | 0.9213 | 0.7859 | 0.8253 |
| N | 2 | 2,000 | of eye 6006 | 0.6691 | 0.6354 | 0.4062 | 0.4045 | 0.5733 | 0.4894 | 0.9145 | 0.7981 | 0.8237 |
| Z | 0 | 2,000 | own | 0.6250 | 0.5934 | 0.3419 | 0.3455 | 0.7557 | 0.8097 | 0.9167 | 0.7428 | 0.8149 |
| Z | 1 | 2,000 | own | 0.6303 | 0.5968 | 0.3512 | 0.3549 | 0.5510 | 0.6330 | 0.8996 | 0.7801 | 0.7923 |
| Z | 2 | 2,000 | own | 0.6263 | 0.5926 | 0.3468 | 0.3540 | 0.7032 | 0.7669 | 0.8992 | 0.7559 | 0.7926 |
| X | 0 | 2,000 | own | 0.6137 | 0.5880 | 0.3408 | 0.3365 | 0.6555 | 0.7499 | 0.9226 | 0.7537 | 0.8118 |
| X | 1 | 2,000 | own | 0.6174 | 0.5937 | 0.3601 | 0.3676 | 0.6902 | 0.7963 | 0.9189 | 0.7630 | 0.8146 |
| X | 2 | 2,000 | own | 0.6100 | 0.5867 | 0.3574 | 0.3651 | 0.7164 | 0.8055 | 0.9202 | 0.7438 | 0.8179 |
| R0 | 0 | 2,000 | own | 0.6329 | 0.5931 | 0.3843 | 0.3755 | 0.5288 | 0.5508 | 0.9067 | 0.8251 | 0.8036 |
| R0 | 1 | 2,000 | own | 0.6211 | 0.5754 | 0.4010 | 0.4001 | 0.4975 | 0.5136 | 0.8806 | 0.8044 | 0.7837 |
| R0 | 2 | 2,000 | own | 0.6390 | 0.5998 | 0.4149 | 0.4133 | 0.7360 | 0.7903 | 0.8910 | 0.7955 | 0.7983 |
| 2D-V | 0 | 2,000 | own | - | - | - | - | - | 0.5874 | 0.9124 | 0.8756 | 0.8467 |
| 2D-V | 1 | 2,000 | own | - | - | - | - | - | 0.6131 | 0.9126 | 0.8761 | 0.8464 |
| 2D-V | 2 | 2,000 | own | - | - | - | - | - | 0.5903 | 0.9127 | 0.8786 | 0.8473 |
| 2D-P | 0 | 2,000 | own | - | - | - | - | - | 0.6008 | 0.9433 | 0.8536 | 0.8797 |
| 2D-P | 1 | 2,000 | own | - | - | - | - | - | 0.6232 | 0.9440 | 0.8535 | 0.8803 |
| 2D-P | 2 | 2,000 | own | - | - | - | - | - | 0.6168 | 0.9435 | 0.8490 | 0.8794 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.capillary` | `U.all` | `U.capillary` | `K3` | `K2` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.6377 | 0.4311 | 0.4294 | 0.8472 | 0.8698 | 0.9088 | 0.7848 | 0.8133 |
| R | 1 | 4,000 | own | 0.6567 | 0.6207 | 0.4350 | 0.4291 | 0.8583 | 0.8948 | 0.9003 | 0.7912 | 0.8064 |
| R | 2 | 4,000 | own | 0.6675 | 0.6347 | 0.4413 | 0.4351 | 0.8238 | 0.8506 | 0.9065 | 0.7952 | 0.8156 |
| H | 0 | 4,000 | own | 0.7680 | 0.7544 | 0.6365 | 0.6707 | 0.8945 | 0.9166 | 0.9293 | 0.7833 | 0.8514 |
| H | 1 | 4,000 | own | 0.7692 | 0.7561 | 0.6456 | 0.6771 | 0.8921 | 0.9223 | 0.9282 | 0.7708 | 0.8500 |
| H | 2 | 4,000 | own | 0.7692 | 0.7539 | 0.6362 | 0.6642 | 0.9031 | 0.9267 | 0.9284 | 0.7893 | 0.8524 |
| N | 0 | 4,000 | own | 0.6735 | 0.6450 | 0.4100 | 0.4006 | 0.4554 | 0.4977 | 0.9259 | 0.7801 | 0.8228 |
| N | 0 | 4,000 | of eye 6006 | 0.6731 | 0.6438 | 0.4125 | 0.4021 | 0.4554 | 0.4977 | 0.9223 | 0.7913 | 0.8228 |
| N | 1 | 4,000 | own | 0.6740 | 0.6447 | 0.4097 | 0.4067 | 0.7342 | 0.7540 | 0.9269 | 0.7967 | 0.8244 |
| N | 1 | 4,000 | of eye 6006 | 0.6747 | 0.6442 | 0.4162 | 0.4104 | 0.7342 | 0.7540 | 0.9241 | 0.8127 | 0.8244 |
| N | 2 | 4,000 | own | 0.6804 | 0.6501 | 0.4222 | 0.4110 | 0.7288 | 0.7450 | 0.9199 | 0.7921 | 0.8254 |
| N | 2 | 4,000 | of eye 6006 | 0.6797 | 0.6483 | 0.4222 | 0.4110 | 0.7288 | 0.7450 | 0.9179 | 0.7999 | 0.8254 |
| Z | 0 | 4,000 | own | 0.6112 | 0.5757 | 0.3580 | 0.3607 | 0.8499 | 0.8754 | 0.9016 | 0.7890 | 0.7965 |
| Z | 1 | 4,000 | own | 0.6287 | 0.5989 | 0.3636 | 0.3679 | 0.7443 | 0.7869 | 0.9126 | 0.7852 | 0.8077 |
| Z | 2 | 4,000 | own | 0.6199 | 0.5856 | 0.3624 | 0.3760 | 0.8980 | 0.8988 | 0.8994 | 0.7944 | 0.7948 |
| X | 0 | 4,000 | own | 0.6142 | 0.5851 | 0.3413 | 0.3455 | 0.6056 | 0.6266 | 0.9225 | 0.7557 | 0.8112 |
| X | 1 | 4,000 | own | 0.6233 | 0.5943 | 0.3655 | 0.3733 | 0.6504 | 0.6875 | 0.9227 | 0.7542 | 0.8111 |
| X | 2 | 4,000 | own | 0.6127 | 0.5934 | 0.3802 | 0.3842 | 0.6848 | 0.7398 | 0.9201 | 0.6973 | 0.8208 |
| 2D-V | 0 | 4,000 | own | - | - | - | - | - | 0.5794 | 0.9134 | 0.8784 | 0.8494 |
| 2D-V | 1 | 4,000 | own | - | - | - | - | - | 0.6736 | 0.9130 | 0.8798 | 0.8470 |
| 2D-V | 2 | 4,000 | own | - | - | - | - | - | 0.6644 | 0.9143 | 0.8784 | 0.8498 |

### 3.2 L in three rows, each with its recall

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.all.recall` | `L.wide` | `L.wide.recall` | `L.capillary` | `L.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6406 | 0.6952 | 0.8000 | 0.6100 | 0.5913 |
| R | 1 | 2,000 | own | 0.6576 | 0.6469 | 0.7275 | 0.8279 | 0.6212 | 0.5912 |
| R | 2 | 2,000 | own | 0.6590 | 0.6515 | 0.7141 | 0.8117 | 0.6258 | 0.6021 |
| H | 0 | 2,000 | own | 0.7615 | 0.7784 | 0.7875 | 0.8835 | 0.7487 | 0.7460 |
| H | 1 | 2,000 | own | 0.7601 | 0.7797 | 0.7886 | 0.8958 | 0.7469 | 0.7440 |
| H | 2 | 2,000 | own | 0.7606 | 0.7745 | 0.7914 | 0.8965 | 0.7462 | 0.7369 |
| N | 0 | 2,000 | own | 0.6688 | 0.7275 | 0.6809 | 0.8721 | 0.6384 | 0.6828 |
| N | 0 | 2,000 | of eye 6006 | 0.6691 | 0.7134 | 0.6882 | 0.8607 | 0.6375 | 0.6680 |
| N | 1 | 2,000 | own | 0.6665 | 0.6981 | 0.6982 | 0.8360 | 0.6368 | 0.6556 |
| N | 1 | 2,000 | of eye 6006 | 0.6652 | 0.6827 | 0.7036 | 0.8236 | 0.6345 | 0.6392 |
| N | 2 | 2,000 | own | 0.6693 | 0.7201 | 0.6967 | 0.8833 | 0.6391 | 0.6698 |
| N | 2 | 2,000 | of eye 6006 | 0.6691 | 0.6905 | 0.7135 | 0.8633 | 0.6354 | 0.6372 |
| Z | 0 | 2,000 | own | 0.6250 | 0.6788 | 0.6433 | 0.8310 | 0.5934 | 0.6321 |
| Z | 1 | 2,000 | own | 0.6303 | 0.6359 | 0.6729 | 0.8102 | 0.5968 | 0.5823 |
| Z | 2 | 2,000 | own | 0.6263 | 0.6375 | 0.6532 | 0.8213 | 0.5926 | 0.5810 |
| X | 0 | 2,000 | own | 0.6137 | 0.6583 | 0.6061 | 0.7539 | 0.5880 | 0.6288 |
| X | 1 | 2,000 | own | 0.6174 | 0.6272 | 0.6325 | 0.7375 | 0.5937 | 0.5933 |
| X | 2 | 2,000 | own | 0.6100 | 0.6295 | 0.6216 | 0.7307 | 0.5867 | 0.5983 |
| R0 | 0 | 2,000 | own | 0.6329 | 0.6403 | 0.6868 | 0.8121 | 0.5931 | 0.5871 |
| R0 | 1 | 2,000 | own | 0.6211 | 0.5952 | 0.7095 | 0.8032 | 0.5754 | 0.5310 |
| R0 | 2 | 2,000 | own | 0.6390 | 0.6108 | 0.7121 | 0.7797 | 0.5998 | 0.5588 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.all.recall` | `L.wide` | `L.wide.recall` | `L.capillary` | `L.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.6742 | 0.7187 | 0.8376 | 0.6377 | 0.6236 |
| R | 1 | 4,000 | own | 0.6567 | 0.6318 | 0.7245 | 0.7900 | 0.6207 | 0.5829 |
| R | 2 | 4,000 | own | 0.6675 | 0.6708 | 0.7248 | 0.8315 | 0.6347 | 0.6212 |
| H | 0 | 4,000 | own | 0.7680 | 0.7782 | 0.7982 | 0.8878 | 0.7544 | 0.7445 |
| H | 1 | 4,000 | own | 0.7692 | 0.7774 | 0.7996 | 0.8830 | 0.7561 | 0.7450 |
| H | 2 | 4,000 | own | 0.7692 | 0.7718 | 0.8063 | 0.8843 | 0.7539 | 0.7372 |
| N | 0 | 4,000 | own | 0.6735 | 0.7175 | 0.6854 | 0.8400 | 0.6450 | 0.6798 |
| N | 0 | 4,000 | of eye 6006 | 0.6731 | 0.7034 | 0.6911 | 0.8281 | 0.6438 | 0.6649 |
| N | 1 | 4,000 | own | 0.6740 | 0.7366 | 0.6898 | 0.8772 | 0.6447 | 0.6932 |
| N | 1 | 4,000 | of eye 6006 | 0.6747 | 0.7222 | 0.6977 | 0.8669 | 0.6442 | 0.6776 |
| N | 2 | 4,000 | own | 0.6804 | 0.7038 | 0.7039 | 0.8414 | 0.6501 | 0.6614 |
| N | 2 | 4,000 | of eye 6006 | 0.6797 | 0.6888 | 0.7105 | 0.8290 | 0.6483 | 0.6455 |
| Z | 0 | 4,000 | own | 0.6112 | 0.6208 | 0.6515 | 0.7950 | 0.5757 | 0.5674 |
| Z | 1 | 4,000 | own | 0.6287 | 0.6615 | 0.6507 | 0.8168 | 0.5989 | 0.6138 |
| Z | 2 | 4,000 | own | 0.6199 | 0.6217 | 0.6542 | 0.8097 | 0.5856 | 0.5638 |
| X | 0 | 4,000 | own | 0.6142 | 0.6418 | 0.6329 | 0.7658 | 0.5851 | 0.6035 |
| X | 1 | 4,000 | own | 0.6233 | 0.6493 | 0.6467 | 0.7826 | 0.5943 | 0.6082 |
| X | 2 | 4,000 | own | 0.6127 | 0.6420 | 0.6091 | 0.7113 | 0.5934 | 0.6206 |

### 3.3 U in three rows, each with its recall

U is the score under another vessel. By the protocol (3.4) it is a score on about a tenth of the class, four fifths of it capillaries; those two numbers are the protocol's count on the eight eyes, and no file of the run holds them for the test volumes. What the frozen scores hold is the number of class voxels of U in each of the three bands (the calibre of the widest thick voxel above). The share of each band, computed here from the three counts of the run `R_s0_4000` (the counts are of the truth and the same in every 3D run and rule):

| where | voxels, 10 to under 15 um | share (computed) | voxels, 15 to under 25 um | share (computed) | voxels, 25 um and more | share (computed) |
|---|---|---|---|---|---|---|
| the mean over the twelve main test volumes | 5238.5 | 0.4610 | 2952.0 | 0.2598 | 3174.0 | 0.2793 |
| eye 6007 | 5491.0 | 0.4934 | 3057.0 | 0.2747 | 2582.0 | 0.2320 |
| eye 6008 | 4986.0 | 0.4299 | 2847.0 | 0.2455 | 3766.0 | 0.3247 |

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.all` | `U.all.recall` | `U.wide` | `U.wide.recall` | `U.capillary` | `U.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.4027 | 0.4985 | 0.3078 | 0.6775 | 0.3984 | 0.4566 |
| R | 1 | 2,000 | own | 0.4375 | 0.5341 | 0.3516 | 0.7404 | 0.4394 | 0.4861 |
| R | 2 | 2,000 | own | 0.4318 | 0.5264 | 0.3413 | 0.7414 | 0.4290 | 0.4763 |
| H | 0 | 2,000 | own | 0.6258 | 0.6655 | 0.5207 | 0.8036 | 0.6546 | 0.6331 |
| H | 1 | 2,000 | own | 0.6178 | 0.6711 | 0.5101 | 0.8380 | 0.6520 | 0.6321 |
| H | 2 | 2,000 | own | 0.6230 | 0.6686 | 0.5180 | 0.8365 | 0.6551 | 0.6293 |
| N | 0 | 2,000 | own | 0.4056 | 0.5904 | 0.2806 | 0.7839 | 0.3988 | 0.5453 |
| N | 0 | 2,000 | of eye 6006 | 0.4121 | 0.5575 | 0.2972 | 0.7512 | 0.4025 | 0.5123 |
| N | 1 | 2,000 | own | 0.4277 | 0.5730 | 0.3193 | 0.7702 | 0.4257 | 0.5270 |
| N | 1 | 2,000 | of eye 6006 | 0.4300 | 0.5555 | 0.3292 | 0.7553 | 0.4263 | 0.5089 |
| N | 2 | 2,000 | own | 0.4028 | 0.5625 | 0.2943 | 0.7901 | 0.4027 | 0.5094 |
| N | 2 | 2,000 | of eye 6006 | 0.4062 | 0.5448 | 0.3046 | 0.7742 | 0.4045 | 0.4914 |
| Z | 0 | 2,000 | own | 0.3419 | 0.6176 | 0.2113 | 0.7765 | 0.3455 | 0.5807 |
| Z | 1 | 2,000 | own | 0.3512 | 0.5663 | 0.2243 | 0.7386 | 0.3549 | 0.5262 |
| Z | 2 | 2,000 | own | 0.3468 | 0.6120 | 0.2097 | 0.7865 | 0.3540 | 0.5715 |
| X | 0 | 2,000 | own | 0.3408 | 0.6073 | 0.2111 | 0.7709 | 0.3365 | 0.5689 |
| X | 1 | 2,000 | own | 0.3601 | 0.5953 | 0.2356 | 0.7885 | 0.3676 | 0.5501 |
| X | 2 | 2,000 | own | 0.3574 | 0.5750 | 0.2321 | 0.7306 | 0.3651 | 0.5385 |
| R0 | 0 | 2,000 | own | 0.3843 | 0.5277 | 0.2828 | 0.6993 | 0.3755 | 0.4876 |
| R0 | 1 | 2,000 | own | 0.4010 | 0.5016 | 0.3106 | 0.6825 | 0.4001 | 0.4594 |
| R0 | 2 | 2,000 | own | 0.4149 | 0.4906 | 0.3228 | 0.6437 | 0.4133 | 0.4549 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.all` | `U.all.recall` | `U.wide` | `U.wide.recall` | `U.capillary` | `U.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.4311 | 0.5391 | 0.3341 | 0.7286 | 0.4294 | 0.4947 |
| R | 1 | 4,000 | own | 0.4350 | 0.5052 | 0.3520 | 0.6864 | 0.4291 | 0.4628 |
| R | 2 | 4,000 | own | 0.4413 | 0.4976 | 0.3684 | 0.6930 | 0.4351 | 0.4520 |
| H | 0 | 4,000 | own | 0.6365 | 0.6897 | 0.5185 | 0.8226 | 0.6707 | 0.6586 |
| H | 1 | 4,000 | own | 0.6456 | 0.6908 | 0.5442 | 0.8294 | 0.6771 | 0.6583 |
| H | 2 | 4,000 | own | 0.6362 | 0.6595 | 0.5447 | 0.8113 | 0.6642 | 0.6239 |
| N | 0 | 4,000 | own | 0.4100 | 0.5606 | 0.2929 | 0.7352 | 0.4006 | 0.5198 |
| N | 0 | 4,000 | of eye 6006 | 0.4125 | 0.5449 | 0.3006 | 0.7198 | 0.4021 | 0.5040 |
| N | 1 | 4,000 | own | 0.4097 | 0.5895 | 0.2900 | 0.7791 | 0.4067 | 0.5453 |
| N | 1 | 4,000 | of eye 6006 | 0.4162 | 0.5564 | 0.3082 | 0.7479 | 0.4104 | 0.5118 |
| N | 2 | 4,000 | own | 0.4222 | 0.5269 | 0.3178 | 0.7166 | 0.4110 | 0.4827 |
| N | 2 | 4,000 | of eye 6006 | 0.4222 | 0.5269 | 0.3178 | 0.7166 | 0.4110 | 0.4827 |
| Z | 0 | 4,000 | own | 0.3580 | 0.5600 | 0.2265 | 0.7150 | 0.3607 | 0.5239 |
| Z | 1 | 4,000 | own | 0.3636 | 0.5950 | 0.2259 | 0.7549 | 0.3679 | 0.5577 |
| Z | 2 | 4,000 | own | 0.3624 | 0.5979 | 0.2196 | 0.7682 | 0.3760 | 0.5583 |
| X | 0 | 4,000 | own | 0.3413 | 0.6120 | 0.2113 | 0.7723 | 0.3455 | 0.5744 |
| X | 1 | 4,000 | own | 0.3655 | 0.6152 | 0.2380 | 0.8030 | 0.3733 | 0.5713 |
| X | 2 | 4,000 | own | 0.3802 | 0.6140 | 0.2494 | 0.7669 | 0.3842 | 0.5782 |

### 3.4 U in three bands (read by no row)

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.10_15` | `U.10_15.recall` | `U.15_25` | `U.15_25.recall` | `U.25_up` | `U.25_up.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.4706 | 0.5883 | 0.3818 | 0.4948 | 0.3022 | 0.3529 |
| R | 1 | 2,000 | own | 0.5061 | 0.6202 | 0.4209 | 0.5362 | 0.3336 | 0.3889 |
| R | 2 | 2,000 | own | 0.5041 | 0.6198 | 0.4154 | 0.5211 | 0.3204 | 0.3749 |
| H | 0 | 2,000 | own | 0.6596 | 0.7175 | 0.6398 | 0.6832 | 0.5509 | 0.5632 |
| H | 1 | 2,000 | own | 0.6541 | 0.7188 | 0.6266 | 0.6941 | 0.5447 | 0.5703 |
| H | 2 | 2,000 | own | 0.6512 | 0.7196 | 0.6379 | 0.6936 | 0.5570 | 0.5620 |
| N | 0 | 2,000 | own | 0.4798 | 0.6600 | 0.3904 | 0.5919 | 0.3089 | 0.4724 |
| N | 0 | 2,000 | of eye 6006 | 0.4849 | 0.6267 | 0.3984 | 0.5597 | 0.3135 | 0.4393 |
| N | 1 | 2,000 | own | 0.4913 | 0.6557 | 0.4178 | 0.5767 | 0.3296 | 0.4315 |
| N | 1 | 2,000 | of eye 6006 | 0.4939 | 0.6382 | 0.4208 | 0.5591 | 0.3296 | 0.4141 |
| N | 2 | 2,000 | own | 0.4847 | 0.6336 | 0.3912 | 0.5697 | 0.2956 | 0.4376 |
| N | 2 | 2,000 | of eye 6006 | 0.4872 | 0.6160 | 0.3944 | 0.5507 | 0.2989 | 0.4211 |
| Z | 0 | 2,000 | own | 0.4473 | 0.6423 | 0.3245 | 0.6461 | 0.2447 | 0.5497 |
| Z | 1 | 2,000 | own | 0.4499 | 0.6110 | 0.3310 | 0.5822 | 0.2512 | 0.4785 |
| Z | 2 | 2,000 | own | 0.4661 | 0.6325 | 0.3271 | 0.6356 | 0.2442 | 0.5574 |
| X | 0 | 2,000 | own | 0.4237 | 0.6687 | 0.3312 | 0.6110 | 0.2424 | 0.4997 |
| X | 1 | 2,000 | own | 0.4374 | 0.6741 | 0.3496 | 0.6000 | 0.2572 | 0.4579 |
| X | 2 | 2,000 | own | 0.4337 | 0.6764 | 0.3451 | 0.5854 | 0.2462 | 0.3950 |
| R0 | 0 | 2,000 | own | 0.4613 | 0.5953 | 0.3641 | 0.5328 | 0.2867 | 0.4092 |
| R0 | 1 | 2,000 | own | 0.4673 | 0.5752 | 0.3845 | 0.5158 | 0.3052 | 0.3671 |
| R0 | 2 | 2,000 | own | 0.4847 | 0.5731 | 0.3954 | 0.4964 | 0.3111 | 0.3482 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.10_15` | `U.10_15.recall` | `U.15_25` | `U.15_25.recall` | `U.25_up` | `U.25_up.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.5050 | 0.6395 | 0.4158 | 0.5343 | 0.3151 | 0.3763 |
| R | 1 | 4,000 | own | 0.4989 | 0.5962 | 0.4275 | 0.5100 | 0.3224 | 0.3490 |
| R | 2 | 4,000 | own | 0.5058 | 0.5926 | 0.4283 | 0.4958 | 0.3327 | 0.3424 |
| H | 0 | 4,000 | own | 0.6680 | 0.7349 | 0.6480 | 0.7100 | 0.5689 | 0.5957 |
| H | 1 | 4,000 | own | 0.6710 | 0.7236 | 0.6576 | 0.7065 | 0.5898 | 0.6215 |
| H | 2 | 4,000 | own | 0.6667 | 0.7134 | 0.6546 | 0.6885 | 0.5604 | 0.5425 |
| N | 0 | 4,000 | own | 0.4830 | 0.6271 | 0.4019 | 0.5599 | 0.3089 | 0.4498 |
| N | 0 | 4,000 | of eye 6006 | 0.4849 | 0.6111 | 0.4049 | 0.5440 | 0.3107 | 0.4343 |
| N | 1 | 4,000 | own | 0.4882 | 0.6699 | 0.3982 | 0.5931 | 0.3004 | 0.4507 |
| N | 1 | 4,000 | of eye 6006 | 0.4956 | 0.6378 | 0.4058 | 0.5583 | 0.3022 | 0.4172 |
| N | 2 | 4,000 | own | 0.4884 | 0.5894 | 0.4140 | 0.5318 | 0.3253 | 0.4167 |
| N | 2 | 4,000 | of eye 6006 | 0.4884 | 0.5894 | 0.4140 | 0.5318 | 0.3253 | 0.4167 |
| Z | 0 | 4,000 | own | 0.4575 | 0.5912 | 0.3372 | 0.5822 | 0.2623 | 0.4898 |
| Z | 1 | 4,000 | own | 0.4650 | 0.6310 | 0.3496 | 0.6221 | 0.2601 | 0.5121 |
| Z | 2 | 4,000 | own | 0.4722 | 0.6099 | 0.3432 | 0.6306 | 0.2648 | 0.5483 |
| X | 0 | 4,000 | own | 0.4340 | 0.6846 | 0.3263 | 0.6119 | 0.2356 | 0.4904 |
| X | 1 | 4,000 | own | 0.4504 | 0.6969 | 0.3572 | 0.6169 | 0.2538 | 0.4758 |
| X | 2 | 4,000 | own | 0.4401 | 0.6869 | 0.3671 | 0.6242 | 0.2967 | 0.4816 |

### 3.5 K: artery against vein

K rests on about 32 vessels of two eyes (protocol, section 1). By the frozen scores (`per_eye` of the run `R_s0_4000`; the runs are of the truth and the same in every run): eye 6007: 8 artery runs and 6 vein runs; eye 6008: 10 artery runs and 8 vein runs; together 32 (computed). `K2` is the score at pixels and `K2.without_largest` the same with the largest run of each kind left out; the rows read these two. `K3` (voxels), `K3.without_largest`, `Kv` (one vote a vessel) and 'which is on top' (`on_top.right`, the share right at the `on_top.pixels` pixels with both kinds) are read by no row. The shares are those of the largest artery run and of the largest vein run among the voxels of K of their kind.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `K3` | `K3.without_largest` | `Kv` | `largest_run_share.artery` | `largest_run_share.vein` | `runs.artery` | `runs.vein` | `on_top.right` | `on_top.pixels` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.5867 | 0.6020 | 0.5728 | 0.5984 | 0.7865 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6963 | 121.0 |
| R | 1 | 2,000 | own | 0.8112 | 0.8126 | 0.7759 | 0.7752 | 0.9826 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8365 | 121.0 |
| R | 2 | 2,000 | own | 0.5942 | 0.6430 | 0.6168 | 0.6438 | 0.8559 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8023 | 121.0 |
| H | 0 | 2,000 | own | 0.8535 | 0.8605 | 0.8223 | 0.8393 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8806 | 121.0 |
| H | 1 | 2,000 | own | 0.7352 | 0.7629 | 0.6677 | 0.6887 | 0.9722 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7806 | 121.0 |
| H | 2 | 2,000 | own | 0.8732 | 0.8898 | 0.8473 | 0.8697 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9014 | 121.0 |
| N | 0 | 2,000 | own | 0.6154 | 0.6054 | 0.5958 | 0.6016 | 0.8427 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7188 | 121.0 |
| N | 0 | 2,000 | of eye 6006 | 0.6154 | 0.6054 | 0.5958 | 0.6016 | 0.8427 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7188 | 121.0 |
| N | 1 | 2,000 | own | 0.6263 | 0.6365 | 0.5677 | 0.5786 | 0.7448 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6380 | 121.0 |
| N | 1 | 2,000 | of eye 6006 | 0.6263 | 0.6365 | 0.5677 | 0.5786 | 0.7448 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6380 | 121.0 |
| N | 2 | 2,000 | own | 0.4894 | 0.5364 | 0.5733 | 0.5912 | 0.9236 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7597 | 121.0 |
| N | 2 | 2,000 | of eye 6006 | 0.4894 | 0.5364 | 0.5733 | 0.5912 | 0.9236 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7597 | 121.0 |
| Z | 0 | 2,000 | own | 0.8097 | 0.8104 | 0.7557 | 0.7685 | 0.9646 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7895 | 121.0 |
| Z | 1 | 2,000 | own | 0.6330 | 0.6246 | 0.5510 | 0.5400 | 0.5677 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4517 | 121.0 |
| Z | 2 | 2,000 | own | 0.7669 | 0.7774 | 0.7032 | 0.7156 | 0.9688 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7965 | 121.0 |
| X | 0 | 2,000 | own | 0.7499 | 0.7346 | 0.6555 | 0.6701 | 0.7743 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7376 | 121.0 |
| X | 1 | 2,000 | own | 0.7963 | 0.7942 | 0.6902 | 0.7021 | 0.8854 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.5815 | 121.0 |
| X | 2 | 2,000 | own | 0.8055 | 0.8063 | 0.7164 | 0.7262 | 0.9271 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6839 | 121.0 |
| R0 | 0 | 2,000 | own | 0.5508 | 0.5470 | 0.5288 | 0.5247 | 0.5042 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.5212 | 121.0 |
| R0 | 1 | 2,000 | own | 0.5136 | 0.5032 | 0.4975 | 0.4795 | 0.5000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4207 | 121.0 |
| R0 | 2 | 2,000 | own | 0.7903 | 0.8167 | 0.7360 | 0.7640 | 0.9688 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8475 | 121.0 |
| 2D-V | 0 | 2,000 | own | 0.5874 | 0.5401 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 1 | 2,000 | own | 0.6131 | 0.6120 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 2 | 2,000 | own | 0.5903 | 0.5848 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-P | 0 | 2,000 | own | 0.6008 | 0.5871 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-P | 1 | 2,000 | own | 0.6232 | 0.6153 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-P | 2 | 2,000 | own | 0.6168 | 0.5999 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `K3` | `K3.without_largest` | `Kv` | `largest_run_share.artery` | `largest_run_share.vein` | `runs.artery` | `runs.vein` | `on_top.right` | `on_top.pixels` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.8698 | 0.8796 | 0.8472 | 0.8614 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8109 | 121.0 |
| R | 1 | 4,000 | own | 0.8948 | 0.8974 | 0.8583 | 0.8657 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8272 | 121.0 |
| R | 2 | 4,000 | own | 0.8506 | 0.8605 | 0.8238 | 0.8392 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8593 | 121.0 |
| H | 0 | 4,000 | own | 0.9166 | 0.9243 | 0.8945 | 0.9054 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9215 | 121.0 |
| H | 1 | 4,000 | own | 0.9223 | 0.9280 | 0.8921 | 0.9014 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8808 | 121.0 |
| H | 2 | 4,000 | own | 0.9267 | 0.9336 | 0.9031 | 0.9185 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9098 | 121.0 |
| N | 0 | 4,000 | own | 0.4977 | 0.4816 | 0.4554 | 0.4345 | 0.5000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4109 | 121.0 |
| N | 0 | 4,000 | of eye 6006 | 0.4977 | 0.4816 | 0.4554 | 0.4345 | 0.5000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4109 | 121.0 |
| N | 1 | 4,000 | own | 0.7540 | 0.7975 | 0.7342 | 0.7801 | 0.8906 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8402 | 121.0 |
| N | 1 | 4,000 | of eye 6006 | 0.7540 | 0.7975 | 0.7342 | 0.7801 | 0.8906 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8402 | 121.0 |
| N | 2 | 4,000 | own | 0.7450 | 0.7795 | 0.7288 | 0.7608 | 0.8750 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8642 | 121.0 |
| N | 2 | 4,000 | of eye 6006 | 0.7450 | 0.7795 | 0.7288 | 0.7608 | 0.8750 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8642 | 121.0 |
| Z | 0 | 4,000 | own | 0.8754 | 0.8986 | 0.8499 | 0.8766 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9042 | 121.0 |
| Z | 1 | 4,000 | own | 0.7869 | 0.8269 | 0.7443 | 0.7889 | 0.8733 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6972 | 121.0 |
| Z | 2 | 4,000 | own | 0.8988 | 0.9021 | 0.8980 | 0.9043 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8272 | 121.0 |
| X | 0 | 4,000 | own | 0.6266 | 0.6222 | 0.6056 | 0.6062 | 0.6323 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.5777 | 121.0 |
| X | 1 | 4,000 | own | 0.6875 | 0.7095 | 0.6504 | 0.6850 | 0.8330 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6620 | 121.0 |
| X | 2 | 4,000 | own | 0.7398 | 0.7570 | 0.6848 | 0.7189 | 0.8073 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7385 | 121.0 |
| 2D-V | 0 | 4,000 | own | 0.5794 | 0.5767 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 1 | 4,000 | own | 0.6736 | 0.6552 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 2 | 4,000 | own | 0.6644 | 0.6613 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |

The reference of K, the rule 'every voxel (K2: every pixel) is of the kind that is commoner among the K voxels (the K2 pixels) of the truth of eye 6006' (`scores.json` -> `rules` -> `every_voxel_of_the_commoner_kind`). By the gate (`gate/gate.json` -> `steps` -> `9 printed for the report` -> `eye_6006`) the commoner kind is `vein` among the K voxels and `vein` among the K2 pixels. The guard 'trained out' gives these numbers no word.

| `K2` | `K2.without_largest` | `K3` | `K3.without_largest` | `Kv` | `on_top.right` |
|---|---|---|---|---|---|
| 0.3562 | 0.3375 | 0.3647 | 0.3402 | 0.5000 | 0.3211 |

### 3.6 P: the projected answers on the three 2D labels, each with its floor

Beside every P stands `every_pixel_marked`: the Dice that a method would have on that label if it marked every A-scan (addendum 1, A.10). On the label 'lumen' that floor is high, because the label holds most pixels of a field (protocol, 3.6).

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `P.lumen` | every pixel marked | `P.large` | every pixel marked | `P.capillary` | every pixel marked |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.8974 | 0.8103 | 0.7991 | 0.1647 | 0.8026 | 0.7061 |
| R | 1 | 2,000 | own | 0.9000 | 0.8103 | 0.8143 | 0.1647 | 0.8005 | 0.7061 |
| R | 2 | 2,000 | own | 0.9031 | 0.8103 | 0.7867 | 0.1647 | 0.8121 | 0.7061 |
| H | 0 | 2,000 | own | 0.9274 | 0.8103 | 0.7779 | 0.1647 | 0.8497 | 0.7061 |
| H | 1 | 2,000 | own | 0.9257 | 0.8103 | 0.7799 | 0.1647 | 0.8466 | 0.7061 |
| H | 2 | 2,000 | own | 0.9262 | 0.8103 | 0.8028 | 0.1647 | 0.8469 | 0.7061 |
| N | 0 | 2,000 | own | 0.9257 | 0.8103 | 0.7910 | 0.1647 | 0.8231 | 0.7061 |
| N | 0 | 2,000 | of eye 6006 | 0.9227 | 0.8103 | 0.8016 | 0.1647 | 0.8231 | 0.7061 |
| N | 1 | 2,000 | own | 0.9214 | 0.8103 | 0.8053 | 0.1647 | 0.8232 | 0.7061 |
| N | 1 | 2,000 | of eye 6006 | 0.9157 | 0.8103 | 0.8053 | 0.1647 | 0.8209 | 0.7061 |
| N | 2 | 2,000 | own | 0.9213 | 0.8103 | 0.7859 | 0.1647 | 0.8253 | 0.7061 |
| N | 2 | 2,000 | of eye 6006 | 0.9145 | 0.8103 | 0.7981 | 0.1647 | 0.8237 | 0.7061 |
| Z | 0 | 2,000 | own | 0.9167 | 0.8103 | 0.7428 | 0.1647 | 0.8149 | 0.7061 |
| Z | 1 | 2,000 | own | 0.8996 | 0.8103 | 0.7801 | 0.1647 | 0.7923 | 0.7061 |
| Z | 2 | 2,000 | own | 0.8992 | 0.8103 | 0.7559 | 0.1647 | 0.7926 | 0.7061 |
| X | 0 | 2,000 | own | 0.9226 | 0.8103 | 0.7537 | 0.1647 | 0.8118 | 0.7061 |
| X | 1 | 2,000 | own | 0.9189 | 0.8103 | 0.7630 | 0.1647 | 0.8146 | 0.7061 |
| X | 2 | 2,000 | own | 0.9202 | 0.8103 | 0.7438 | 0.1647 | 0.8179 | 0.7061 |
| R0 | 0 | 2,000 | own | 0.9067 | 0.8103 | 0.8251 | 0.1647 | 0.8036 | 0.7061 |
| R0 | 1 | 2,000 | own | 0.8806 | 0.8103 | 0.8044 | 0.1647 | 0.7837 | 0.7061 |
| R0 | 2 | 2,000 | own | 0.8910 | 0.8103 | 0.7955 | 0.1647 | 0.7983 | 0.7061 |
| 2D-V | 0 | 2,000 | own | 0.9124 | 0.8103 | 0.8756 | 0.1647 | 0.8467 | 0.7061 |
| 2D-V | 1 | 2,000 | own | 0.9126 | 0.8103 | 0.8761 | 0.1647 | 0.8464 | 0.7061 |
| 2D-V | 2 | 2,000 | own | 0.9127 | 0.8103 | 0.8786 | 0.1647 | 0.8473 | 0.7061 |
| 2D-P | 0 | 2,000 | own | 0.9433 | 0.8103 | 0.8536 | 0.1647 | 0.8797 | 0.7061 |
| 2D-P | 1 | 2,000 | own | 0.9440 | 0.8103 | 0.8535 | 0.1647 | 0.8803 | 0.7061 |
| 2D-P | 2 | 2,000 | own | 0.9435 | 0.8103 | 0.8490 | 0.1647 | 0.8794 | 0.7061 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `P.lumen` | every pixel marked | `P.large` | every pixel marked | `P.capillary` | every pixel marked |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.9088 | 0.8103 | 0.7848 | 0.1647 | 0.8133 | 0.7061 |
| R | 1 | 4,000 | own | 0.9003 | 0.8103 | 0.7912 | 0.1647 | 0.8064 | 0.7061 |
| R | 2 | 4,000 | own | 0.9065 | 0.8103 | 0.7952 | 0.1647 | 0.8156 | 0.7061 |
| H | 0 | 4,000 | own | 0.9293 | 0.8103 | 0.7833 | 0.1647 | 0.8514 | 0.7061 |
| H | 1 | 4,000 | own | 0.9282 | 0.8103 | 0.7708 | 0.1647 | 0.8500 | 0.7061 |
| H | 2 | 4,000 | own | 0.9284 | 0.8103 | 0.7893 | 0.1647 | 0.8524 | 0.7061 |
| N | 0 | 4,000 | own | 0.9259 | 0.8103 | 0.7801 | 0.1647 | 0.8228 | 0.7061 |
| N | 0 | 4,000 | of eye 6006 | 0.9223 | 0.8103 | 0.7913 | 0.1647 | 0.8228 | 0.7061 |
| N | 1 | 4,000 | own | 0.9269 | 0.8103 | 0.7967 | 0.1647 | 0.8244 | 0.7061 |
| N | 1 | 4,000 | of eye 6006 | 0.9241 | 0.8103 | 0.8127 | 0.1647 | 0.8244 | 0.7061 |
| N | 2 | 4,000 | own | 0.9199 | 0.8103 | 0.7921 | 0.1647 | 0.8254 | 0.7061 |
| N | 2 | 4,000 | of eye 6006 | 0.9179 | 0.8103 | 0.7999 | 0.1647 | 0.8254 | 0.7061 |
| Z | 0 | 4,000 | own | 0.9016 | 0.8103 | 0.7890 | 0.1647 | 0.7965 | 0.7061 |
| Z | 1 | 4,000 | own | 0.9126 | 0.8103 | 0.7852 | 0.1647 | 0.8077 | 0.7061 |
| Z | 2 | 4,000 | own | 0.8994 | 0.8103 | 0.7944 | 0.1647 | 0.7948 | 0.7061 |
| X | 0 | 4,000 | own | 0.9225 | 0.8103 | 0.7557 | 0.1647 | 0.8112 | 0.7061 |
| X | 1 | 4,000 | own | 0.9227 | 0.8103 | 0.7542 | 0.1647 | 0.8111 | 0.7061 |
| X | 2 | 4,000 | own | 0.9201 | 0.8103 | 0.6973 | 0.1647 | 0.8208 | 0.7061 |
| 2D-V | 0 | 4,000 | own | 0.9134 | 0.8103 | 0.8784 | 0.1647 | 0.8494 | 0.7061 |
| 2D-V | 1 | 4,000 | own | 0.9130 | 0.8103 | 0.8798 | 0.1647 | 0.8470 | 0.7061 |
| 2D-V | 2 | 4,000 | own | 0.9143 | 0.8103 | 0.8784 | 0.1647 | 0.8498 | 0.7061 |

### 3.7 The rate e with its two parts, for Z, X and R

For an arm and a volume, e is the marked share of the voxels with the tail label that are away from every vessel (the tail part) less the marked share of the voxels without the tail label that are away from every vessel (the empty part), sample by sample, over the samples that hold 500 voxels or more of each part (addendum 2, 6.3); `samples` is the mean number of such samples a volume. For the U marks the tail part is counted inside the mask of U and the empty part in the whole volume. Beside, read by no rule: e with both parts pooled over the volume, e as addendum 1 worded it with its two parts, and the old share of an arm's marks that lie in voxels with tail and no class voxel. Six decimals.

The L marks.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.L` | tail part | empty part | samples | `e_pooled.L` | `e_as_addendum_1.L` | its tail part | its empty part | `marks_in_tail_without_class` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.010289 | 0.010565 | 0.000276 | 14.25 | 0.010412 | -0.009271 | 0.024675 | 0.033946 | 0.178221 |
| R | 1 | 2,000 | own | 0.006362 | 0.006511 | 0.000148 | 14.25 | 0.006453 | -0.012369 | 0.021331 | 0.033699 | 0.157653 |
| R | 2 | 2,000 | own | 0.007878 | 0.008023 | 0.000145 | 14.25 | 0.007946 | -0.013546 | 0.021325 | 0.034871 | 0.155899 |
| Z | 0 | 2,000 | own | 0.012613 | 0.017578 | 0.004965 | 14.25 | 0.017093 | -0.025541 | 0.030314 | 0.055855 | 0.182829 |
| Z | 1 | 2,000 | own | 0.010297 | 0.011115 | 0.000818 | 14.25 | 0.010909 | -0.027358 | 0.020152 | 0.047510 | 0.140585 |
| Z | 2 | 2,000 | own | 0.013488 | 0.014934 | 0.001446 | 14.25 | 0.014613 | -0.020726 | 0.024274 | 0.045000 | 0.166489 |
| X | 0 | 2,000 | own | 0.020406 | 0.021231 | 0.000825 | 14.25 | 0.020900 | -0.001964 | 0.039574 | 0.041538 | 0.244636 |
| X | 1 | 2,000 | own | 0.012350 | 0.012721 | 0.000371 | 14.25 | 0.012552 | -0.008461 | 0.029965 | 0.038426 | 0.206135 |
| X | 2 | 2,000 | own | 0.012847 | 0.013644 | 0.000797 | 14.25 | 0.013381 | -0.008088 | 0.032706 | 0.040794 | 0.217175 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.L` | tail part | empty part | samples | `e_pooled.L` | `e_as_addendum_1.L` | its tail part | its empty part | `marks_in_tail_without_class` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.008879 | 0.008959 | 0.000081 | 14.25 | 0.008934 | -0.011430 | 0.023202 | 0.034632 | 0.163742 |
| R | 1 | 4,000 | own | 0.006861 | 0.007004 | 0.000143 | 14.25 | 0.006938 | -0.009637 | 0.020071 | 0.029708 | 0.155242 |
| R | 2 | 4,000 | own | 0.007241 | 0.007438 | 0.000198 | 14.25 | 0.007359 | -0.015260 | 0.021698 | 0.036958 | 0.153889 |
| Z | 0 | 4,000 | own | 0.012312 | 0.013200 | 0.000888 | 14.25 | 0.012992 | -0.030124 | 0.021324 | 0.051448 | 0.147023 |
| Z | 1 | 4,000 | own | 0.013892 | 0.014634 | 0.000742 | 14.25 | 0.014420 | -0.029502 | 0.024448 | 0.053950 | 0.157147 |
| Z | 2 | 4,000 | own | 0.011925 | 0.013174 | 0.001249 | 14.25 | 0.012947 | -0.025416 | 0.021107 | 0.046523 | 0.149396 |
| X | 0 | 4,000 | own | 0.015480 | 0.015958 | 0.000478 | 14.25 | 0.015652 | -0.001975 | 0.036245 | 0.038219 | 0.236469 |
| X | 1 | 4,000 | own | 0.013662 | 0.014250 | 0.000589 | 14.25 | 0.014014 | -0.007243 | 0.032942 | 0.040184 | 0.215786 |
| X | 2 | 4,000 | own | 0.014366 | 0.014990 | 0.000624 | 14.25 | 0.014752 | -0.006376 | 0.034984 | 0.041360 | 0.225459 |

The U marks.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.U` | tail part | empty part | samples | `e_pooled.U` | `e_as_addendum_1.U` | its tail part | its empty part | `marks_in_tail_without_class.U` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.046426 | 0.046663 | 0.000237 | 12.00 | 0.046486 | -0.172848 | 0.064591 | 0.237439 | 0.504906 |
| R | 1 | 2,000 | own | 0.033292 | 0.033426 | 0.000134 | 12.00 | 0.033344 | -0.185342 | 0.057831 | 0.243173 | 0.459923 |
| R | 2 | 2,000 | own | 0.040597 | 0.040728 | 0.000131 | 12.00 | 0.040622 | -0.193127 | 0.057913 | 0.251040 | 0.462939 |
| Z | 0 | 2,000 | own | 0.099552 | 0.109080 | 0.009528 | 12.00 | 0.108077 | -0.302566 | 0.134699 | 0.437265 | 0.594863 |
| Z | 1 | 2,000 | own | 0.090113 | 0.092088 | 0.001975 | 12.00 | 0.091492 | -0.298966 | 0.107964 | 0.406930 | 0.562401 |
| Z | 2 | 2,000 | own | 0.105463 | 0.108369 | 0.002906 | 12.00 | 0.107649 | -0.325957 | 0.125728 | 0.451686 | 0.578254 |
| X | 0 | 2,000 | own | 0.122547 | 0.123812 | 0.001264 | 12.00 | 0.123159 | -0.201079 | 0.140252 | 0.341332 | 0.629916 |
| X | 1 | 2,000 | own | 0.085661 | 0.086423 | 0.000763 | 12.00 | 0.085971 | -0.266663 | 0.115082 | 0.381745 | 0.573632 |
| X | 2 | 2,000 | own | 0.078779 | 0.080589 | 0.001810 | 12.00 | 0.079924 | -0.270710 | 0.110281 | 0.380992 | 0.572275 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.U` | tail part | empty part | samples | `e_pooled.U` | `e_as_addendum_1.U` | its tail part | its empty part | `marks_in_tail_without_class.U` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.043213 | 0.043278 | 0.000066 | 12.00 | 0.043225 | -0.182983 | 0.063022 | 0.246005 | 0.480196 |
| R | 1 | 4,000 | own | 0.035727 | 0.035857 | 0.000130 | 12.00 | 0.035766 | -0.145322 | 0.053507 | 0.198829 | 0.467458 |
| R | 2 | 4,000 | own | 0.030763 | 0.030916 | 0.000153 | 12.00 | 0.030828 | -0.157101 | 0.047950 | 0.205051 | 0.441958 |
| Z | 0 | 4,000 | own | 0.088689 | 0.090319 | 0.001630 | 12.00 | 0.089836 | -0.275016 | 0.101999 | 0.377014 | 0.557968 |
| Z | 1 | 4,000 | own | 0.096020 | 0.097320 | 0.001299 | 12.00 | 0.096842 | -0.287184 | 0.110382 | 0.397566 | 0.562024 |
| Z | 2 | 4,000 | own | 0.090773 | 0.092808 | 0.002035 | 12.00 | 0.092364 | -0.345633 | 0.106558 | 0.452191 | 0.538238 |
| X | 0 | 4,000 | own | 0.106986 | 0.107698 | 0.000713 | 12.00 | 0.107113 | -0.249245 | 0.137235 | 0.386479 | 0.614085 |
| X | 1 | 4,000 | own | 0.084801 | 0.085960 | 0.001159 | 12.00 | 0.085457 | -0.272574 | 0.117592 | 0.390166 | 0.573612 |
| X | 2 | 4,000 | own | 0.081502 | 0.082519 | 0.001018 | 12.00 | 0.082029 | -0.223625 | 0.111466 | 0.335091 | 0.574153 |

### 3.8 The score without a threshold (computed once)

`area_under_precision_recall.once`: the area under precision against recall of the lumen answer. It is the one score that the harness computed once: the second scorer did not compute it again (protocol, section 6). For arm N both threshold sets hold the same number; the set `own` is shown. The rules 1 to 3 have it under their key for `L.all`.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `area_under_precision_recall.once` |
|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.7042 |
| R | 1 | 2,000 | own | 0.7137 |
| R | 2 | 2,000 | own | 0.7166 |
| H | 0 | 2,000 | own | 0.8360 |
| H | 1 | 2,000 | own | 0.8369 |
| H | 2 | 2,000 | own | 0.8376 |
| N | 0 | 2,000 | own | 0.7278 |
| N | 1 | 2,000 | own | 0.7173 |
| N | 2 | 2,000 | own | 0.7326 |
| Z | 0 | 2,000 | own | 0.6560 |
| Z | 1 | 2,000 | own | 0.6753 |
| Z | 2 | 2,000 | own | 0.6784 |
| X | 0 | 2,000 | own | 0.6532 |
| X | 1 | 2,000 | own | 0.6582 |
| X | 2 | 2,000 | own | 0.6486 |
| R0 | 0 | 2,000 | own | 0.6806 |
| R0 | 1 | 2,000 | own | 0.6752 |
| R0 | 2 | 2,000 | own | 0.6903 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `area_under_precision_recall.once` |
|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.7350 |
| R | 1 | 4,000 | own | 0.7211 |
| R | 2 | 4,000 | own | 0.7248 |
| H | 0 | 4,000 | own | 0.8438 |
| H | 1 | 4,000 | own | 0.8483 |
| H | 2 | 4,000 | own | 0.8482 |
| N | 0 | 4,000 | own | 0.7346 |
| N | 1 | 4,000 | own | 0.7313 |
| N | 2 | 4,000 | own | 0.7452 |
| Z | 0 | 4,000 | own | 0.6535 |
| Z | 1 | 4,000 | own | 0.6771 |
| Z | 2 | 4,000 | own | 0.6728 |
| X | 0 | 4,000 | own | 0.6610 |
| X | 1 | 4,000 | own | 0.6716 |
| X | 2 | 4,000 | own | 0.6535 |

The rules 1 to 3 (`scores.json` -> `rules` -> `main`). The guard 'trained out' gives these numbers no word.

| rule, with the numbers set for | `area_under_precision_recall.once` |
|---|---|
| `rule1_L.all` | 0.4921 |
| `rule2_L.all` | 0.4688 |
| `rule3_L.all` | 0.5195 |

### 3.9 N with both sets of thresholds, and R beside

The reading reads N with the thresholds of tube field 7006 (`own`). Beside it stands N with thresholds set on eye 6006 in the random family (protocol, 4.2). The differences R less N with either set stand in part 2 (row S4).

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `P.lumen` | `P.large` | `P.capillary` | `area_under_precision_recall.once` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6952 | 0.6100 | 0.4027 | 0.3078 | 0.3984 | 0.8974 | 0.7991 | 0.8026 | 0.7042 |
| R | 1 | 2,000 | own | 0.6576 | 0.7275 | 0.6212 | 0.4375 | 0.3516 | 0.4394 | 0.9000 | 0.8143 | 0.8005 | 0.7137 |
| R | 2 | 2,000 | own | 0.6590 | 0.7141 | 0.6258 | 0.4318 | 0.3413 | 0.4290 | 0.9031 | 0.7867 | 0.8121 | 0.7166 |
| N | 0 | 2,000 | own | 0.6688 | 0.6809 | 0.6384 | 0.4056 | 0.2806 | 0.3988 | 0.9257 | 0.7910 | 0.8231 | 0.7278 |
| N | 0 | 2,000 | of eye 6006 | 0.6691 | 0.6882 | 0.6375 | 0.4121 | 0.2972 | 0.4025 | 0.9227 | 0.8016 | 0.8231 | 0.7278 |
| N | 1 | 2,000 | own | 0.6665 | 0.6982 | 0.6368 | 0.4277 | 0.3193 | 0.4257 | 0.9214 | 0.8053 | 0.8232 | 0.7173 |
| N | 1 | 2,000 | of eye 6006 | 0.6652 | 0.7036 | 0.6345 | 0.4300 | 0.3292 | 0.4263 | 0.9157 | 0.8053 | 0.8209 | 0.7173 |
| N | 2 | 2,000 | own | 0.6693 | 0.6967 | 0.6391 | 0.4028 | 0.2943 | 0.4027 | 0.9213 | 0.7859 | 0.8253 | 0.7326 |
| N | 2 | 2,000 | of eye 6006 | 0.6691 | 0.7135 | 0.6354 | 0.4062 | 0.3046 | 0.4045 | 0.9145 | 0.7981 | 0.8237 | 0.7326 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `P.lumen` | `P.large` | `P.capillary` | `area_under_precision_recall.once` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.7187 | 0.6377 | 0.4311 | 0.3341 | 0.4294 | 0.9088 | 0.7848 | 0.8133 | 0.7350 |
| R | 1 | 4,000 | own | 0.6567 | 0.7245 | 0.6207 | 0.4350 | 0.3520 | 0.4291 | 0.9003 | 0.7912 | 0.8064 | 0.7211 |
| R | 2 | 4,000 | own | 0.6675 | 0.7248 | 0.6347 | 0.4413 | 0.3684 | 0.4351 | 0.9065 | 0.7952 | 0.8156 | 0.7248 |
| N | 0 | 4,000 | own | 0.6735 | 0.6854 | 0.6450 | 0.4100 | 0.2929 | 0.4006 | 0.9259 | 0.7801 | 0.8228 | 0.7346 |
| N | 0 | 4,000 | of eye 6006 | 0.6731 | 0.6911 | 0.6438 | 0.4125 | 0.3006 | 0.4021 | 0.9223 | 0.7913 | 0.8228 | 0.7346 |
| N | 1 | 4,000 | own | 0.6740 | 0.6898 | 0.6447 | 0.4097 | 0.2900 | 0.4067 | 0.9269 | 0.7967 | 0.8244 | 0.7313 |
| N | 1 | 4,000 | of eye 6006 | 0.6747 | 0.6977 | 0.6442 | 0.4162 | 0.3082 | 0.4104 | 0.9241 | 0.8127 | 0.8244 | 0.7313 |
| N | 2 | 4,000 | own | 0.6804 | 0.7039 | 0.6501 | 0.4222 | 0.3178 | 0.4110 | 0.9199 | 0.7921 | 0.8254 | 0.7452 |
| N | 2 | 4,000 | of eye 6006 | 0.6797 | 0.7105 | 0.6483 | 0.4222 | 0.3178 | 0.4110 | 0.9179 | 0.7999 | 0.8254 | 0.7452 |

### 3.10 R0 beside R

R0 is R with no tail in half of its scans (addendum 1, A.12). It enters no row of stage S; its scores stand beside R's.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6952 | 0.6100 | 0.4027 | 0.3078 | 0.3984 | 0.5728 | 0.5867 | 0.6020 | 0.8974 | 0.7991 | 0.8026 |
| R | 1 | 2,000 | own | 0.6576 | 0.7275 | 0.6212 | 0.4375 | 0.3516 | 0.4394 | 0.7759 | 0.8112 | 0.8126 | 0.9000 | 0.8143 | 0.8005 |
| R | 2 | 2,000 | own | 0.6590 | 0.7141 | 0.6258 | 0.4318 | 0.3413 | 0.4290 | 0.6168 | 0.5942 | 0.6430 | 0.9031 | 0.7867 | 0.8121 |
| R0 | 0 | 2,000 | own | 0.6329 | 0.6868 | 0.5931 | 0.3843 | 0.2828 | 0.3755 | 0.5288 | 0.5508 | 0.5470 | 0.9067 | 0.8251 | 0.8036 |
| R0 | 1 | 2,000 | own | 0.6211 | 0.7095 | 0.5754 | 0.4010 | 0.3106 | 0.4001 | 0.4975 | 0.5136 | 0.5032 | 0.8806 | 0.8044 | 0.7837 |
| R0 | 2 | 2,000 | own | 0.6390 | 0.7121 | 0.5998 | 0.4149 | 0.3228 | 0.4133 | 0.7360 | 0.7903 | 0.8167 | 0.8910 | 0.7955 | 0.7983 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.7187 | 0.6377 | 0.4311 | 0.3341 | 0.4294 | 0.8472 | 0.8698 | 0.8796 | 0.9088 | 0.7848 | 0.8133 |
| R | 1 | 4,000 | own | 0.6567 | 0.7245 | 0.6207 | 0.4350 | 0.3520 | 0.4291 | 0.8583 | 0.8948 | 0.8974 | 0.9003 | 0.7912 | 0.8064 |
| R | 2 | 4,000 | own | 0.6675 | 0.7248 | 0.6347 | 0.4413 | 0.3684 | 0.4351 | 0.8238 | 0.8506 | 0.8605 | 0.9065 | 0.7952 | 0.8156 |

### 3.11 2D-P beside 2D-V

2D-V is tested on the largest value over the 16 samples of the held-family test volumes, 2D-P on the instrument's own pictures of the same twelve scans. The differences of R against either stand in part 2 (rows S4-K and S5).

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|
| 2D-V | 0 | 2,000 | own | 0.5874 | 0.5401 | 0.9124 | 0.8756 | 0.8467 |
| 2D-V | 1 | 2,000 | own | 0.6131 | 0.6120 | 0.9126 | 0.8761 | 0.8464 |
| 2D-V | 2 | 2,000 | own | 0.5903 | 0.5848 | 0.9127 | 0.8786 | 0.8473 |
| 2D-P | 0 | 2,000 | own | 0.6008 | 0.5871 | 0.9433 | 0.8536 | 0.8797 |
| 2D-P | 1 | 2,000 | own | 0.6232 | 0.6153 | 0.9440 | 0.8535 | 0.8803 |
| 2D-P | 2 | 2,000 | own | 0.6168 | 0.5999 | 0.9435 | 0.8490 | 0.8794 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|
| 2D-V | 0 | 4,000 | own | 0.5794 | 0.5767 | 0.9134 | 0.8784 | 0.8494 |
| 2D-V | 1 | 4,000 | own | 0.6736 | 0.6552 | 0.9130 | 0.8798 | 0.8470 |
| 2D-V | 2 | 4,000 | own | 0.6644 | 0.6613 | 0.9143 | 0.8784 | 0.8498 |

### 3.12 Read by no row: L with a tolerance, the tail label

`L.tolerant`: L with a tolerance of one voxel. `tail.dice`: the Dice of the tail label. The share of marks in voxels with tail and no class voxel stands in 3.7.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.tolerant` | `tail.dice` |
|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.9353 | 0.8604 |
| R | 1 | 2,000 | own | 0.9596 | 0.8727 |
| R | 2 | 2,000 | own | 0.9572 | 0.8723 |
| H | 0 | 2,000 | own | 0.9898 | 0.9269 |
| H | 1 | 2,000 | own | 0.9910 | 0.9241 |
| H | 2 | 2,000 | own | 0.9895 | 0.9272 |
| N | 0 | 2,000 | own | 0.9562 | 0.8707 |
| N | 0 | 2,000 | of eye 6006 | 0.9569 | 0.8707 |
| N | 1 | 2,000 | own | 0.9628 | 0.8721 |
| N | 1 | 2,000 | of eye 6006 | 0.9630 | 0.8721 |
| N | 2 | 2,000 | own | 0.9602 | 0.8709 |
| N | 2 | 2,000 | of eye 6006 | 0.9602 | 0.8709 |
| Z | 0 | 2,000 | own | 0.9529 | 0.8616 |
| Z | 1 | 2,000 | own | 0.9456 | 0.8549 |
| Z | 2 | 2,000 | own | 0.9480 | 0.8707 |
| X | 0 | 2,000 | own | 0.9438 | 0.8486 |
| X | 1 | 2,000 | own | 0.9557 | 0.8592 |
| X | 2 | 2,000 | own | 0.9555 | 0.8554 |
| R0 | 0 | 2,000 | own | 0.9562 | 0.8464 |
| R0 | 1 | 2,000 | own | 0.9406 | 0.8486 |
| R0 | 2 | 2,000 | own | 0.9590 | 0.8534 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.tolerant` | `tail.dice` |
|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.9599 | 0.8754 |
| R | 1 | 4,000 | own | 0.9502 | 0.8803 |
| R | 2 | 4,000 | own | 0.9532 | 0.8823 |
| H | 0 | 4,000 | own | 0.9902 | 0.9327 |
| H | 1 | 4,000 | own | 0.9901 | 0.9308 |
| H | 2 | 4,000 | own | 0.9914 | 0.9343 |
| N | 0 | 4,000 | own | 0.9606 | 0.8746 |
| N | 0 | 4,000 | of eye 6006 | 0.9614 | 0.8746 |
| N | 1 | 4,000 | own | 0.9618 | 0.8774 |
| N | 1 | 4,000 | of eye 6006 | 0.9626 | 0.8774 |
| N | 2 | 4,000 | own | 0.9547 | 0.8821 |
| N | 2 | 4,000 | of eye 6006 | 0.9553 | 0.8821 |
| Z | 0 | 4,000 | own | 0.9423 | 0.8566 |
| Z | 1 | 4,000 | own | 0.9533 | 0.8651 |
| Z | 2 | 4,000 | own | 0.9528 | 0.8562 |
| X | 0 | 4,000 | own | 0.9527 | 0.8463 |
| X | 1 | 4,000 | own | 0.9564 | 0.8641 |
| X | 2 | 4,000 | own | 0.9469 | 0.8637 |

### 3.13 The three numbers of R2 on the simulated test eyes

Made from the lumen marks at the L threshold, on the held-family volumes of eyes 6007 and 6008, with the 2D label 'large' in the place of the official label (protocol, 7.3; addendum 2, 1.5). The gates are the protocol's, for real volumes: (i) at most 0.293; (ii) at most 0.02; (iii) between 0.7 and 1.5. Of (ii) only the part that needs no 3D zone is made; `share_of_a_scans_read` is the share of A-scans that it read, and `places` the number of places of (iii) a volume.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | (i) share below the inner plexiform surface | (ii) share more than a sample below the outer plexiform | share of A-scans read | (iii) depth over width | places |
|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.1621 | 0.000076 | 0.2469 | 0.9483 | 490.2 |
| R | 1 | 2,000 | own | 0.2121 | 0.000000 | 0.2469 | 0.9151 | 489.9 |
| R | 2 | 2,000 | own | 0.2075 | 0.000009 | 0.2469 | 0.9077 | 498.7 |
| H | 0 | 2,000 | own | 0.2024 | 0.000010 | 0.2469 | 0.9818 | 501.3 |
| H | 1 | 2,000 | own | 0.1947 | 0.000032 | 0.2469 | 0.9798 | 496.3 |
| H | 2 | 2,000 | own | 0.1972 | 0.000203 | 0.2469 | 0.9937 | 500.2 |
| N | 0 | 2,000 | own | 0.2757 | 0.000634 | 0.2469 | 1.0271 | 507.8 |
| N | 1 | 2,000 | own | 0.2842 | 0.000976 | 0.2469 | 0.9142 | 500.4 |
| N | 2 | 2,000 | own | 0.2553 | 0.000539 | 0.2469 | 1.0671 | 507.9 |
| Z | 0 | 2,000 | own | 0.2414 | 0.001810 | 0.2469 | 1.0422 | 507.2 |
| Z | 1 | 2,000 | own | 0.2336 | 0.000420 | 0.2469 | 0.9772 | 503.2 |
| Z | 2 | 2,000 | own | 0.2612 | 0.000715 | 0.2469 | 1.0579 | 506.7 |
| X | 0 | 2,000 | own | 0.2630 | 0.000133 | 0.2469 | 0.8372 | 511.9 |
| X | 1 | 2,000 | own | 0.2803 | 0.000053 | 0.2469 | 0.8302 | 499.7 |
| X | 2 | 2,000 | own | 0.2638 | 0.000199 | 0.2469 | 0.7052 | 509.0 |
| R0 | 0 | 2,000 | own | 0.2565 | 0.000067 | 0.2469 | 0.9221 | 500.4 |
| R0 | 1 | 2,000 | own | 0.1749 | 0.000000 | 0.2469 | 0.8825 | 496.4 |
| R0 | 2 | 2,000 | own | 0.2050 | 0.000054 | 0.2469 | 0.8422 | 473.4 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | (i) share below the inner plexiform surface | (ii) share more than a sample below the outer plexiform | share of A-scans read | (iii) depth over width | places |
|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.1905 | 0.000000 | 0.2469 | 0.9366 | 487.7 |
| R | 1 | 4,000 | own | 0.2145 | 0.000008 | 0.2469 | 0.9094 | 481.7 |
| R | 2 | 4,000 | own | 0.2065 | 0.000032 | 0.2469 | 0.9503 | 494.7 |
| H | 0 | 4,000 | own | 0.1993 | 0.000009 | 0.2469 | 1.0161 | 493.8 |
| H | 1 | 4,000 | own | 0.1924 | 0.000018 | 0.2469 | 0.9868 | 492.7 |
| H | 2 | 4,000 | own | 0.1874 | 0.000096 | 0.2469 | 0.9878 | 492.9 |
| N | 0 | 4,000 | own | 0.3029 | 0.000935 | 0.2469 | 0.9620 | 495.3 |
| N | 1 | 4,000 | own | 0.3220 | 0.000737 | 0.2469 | 1.0268 | 511.2 |
| N | 2 | 4,000 | own | 0.2542 | 0.000773 | 0.2469 | 0.9738 | 499.2 |
| Z | 0 | 4,000 | own | 0.2306 | 0.000286 | 0.2469 | 0.9582 | 510.4 |
| Z | 1 | 4,000 | own | 0.2282 | 0.000246 | 0.2469 | 0.9723 | 512.4 |
| Z | 2 | 4,000 | own | 0.2248 | 0.000848 | 0.2469 | 1.0434 | 507.9 |
| X | 0 | 4,000 | own | 0.2449 | 0.000013 | 0.2469 | 0.8995 | 500.4 |
| X | 1 | 4,000 | own | 0.2785 | 0.000102 | 0.2469 | 0.8891 | 512.6 |
| X | 2 | 4,000 | own | 0.2716 | 0.000062 | 0.2469 | 0.7151 | 492.0 |

The rules 1 and 4 with the numbers set for `L.all`. The guard 'trained out' gives these numbers no word.

| rule | (i) share below the inner plexiform surface | (ii) share more than a sample below the outer plexiform | share of A-scans read | (iii) depth over width | places |
|---|---|---|---|---|---|
| `rule1_L.all` | 0.3096 | 0.000456 | 0.2469 | 2.9655 | 519.5 |
| `rule4_L.all` | 0.0675 | 0.002215 | 0.2469 | 1.0333 | 519.5 |

### 3.14 Every score for eye 6007 and for eye 6008 apart (read by no row)

Key `per_eye`: the mean over the six main test volumes of each eye.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | eye | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 6007 | 0.6480 | 0.6971 | 0.6164 | 0.4168 | 0.3083 | 0.4204 | 0.5830 | 0.6174 | 0.5882 | 0.6021 | 0.8646 | 0.8896 | 0.7890 | 0.7997 |
| R | 0 | 2,000 | own | 6008 | 0.6423 | 0.6933 | 0.6036 | 0.3885 | 0.3073 | 0.3764 | 0.5626 | 0.5793 | 0.5852 | 0.6018 | 0.7083 | 0.9053 | 0.8092 | 0.8055 |
| R | 1 | 2,000 | own | 6007 | 0.6652 | 0.7366 | 0.6314 | 0.4598 | 0.3629 | 0.4704 | 0.7617 | 0.7522 | 0.7976 | 0.7934 | 0.9653 | 0.8953 | 0.8161 | 0.7970 |
| R | 1 | 2,000 | own | 6008 | 0.6501 | 0.7183 | 0.6109 | 0.4152 | 0.3404 | 0.4084 | 0.7901 | 0.7981 | 0.8248 | 0.8318 | 1.0000 | 0.9048 | 0.8125 | 0.8041 |
| R | 2 | 2,000 | own | 6007 | 0.6651 | 0.7187 | 0.6351 | 0.4507 | 0.3441 | 0.4571 | 0.5786 | 0.6160 | 0.5699 | 0.6288 | 0.8056 | 0.8994 | 0.7783 | 0.8106 |
| R | 2 | 2,000 | own | 6008 | 0.6530 | 0.7096 | 0.6165 | 0.4128 | 0.3384 | 0.4008 | 0.6549 | 0.6717 | 0.6185 | 0.6571 | 0.9062 | 0.9067 | 0.7951 | 0.8136 |
| H | 0 | 2,000 | own | 6007 | 0.7450 | 0.7678 | 0.7319 | 0.6118 | 0.4853 | 0.6444 | 0.7821 | 0.8026 | 0.8197 | 0.8232 | 1.0000 | 0.9241 | 0.7708 | 0.8470 |
| H | 0 | 2,000 | own | 6008 | 0.7781 | 0.8072 | 0.7654 | 0.6398 | 0.5561 | 0.6649 | 0.8625 | 0.8760 | 0.8872 | 0.8979 | 1.0000 | 0.9308 | 0.7851 | 0.8524 |
| H | 1 | 2,000 | own | 6007 | 0.7481 | 0.7733 | 0.7352 | 0.6092 | 0.4853 | 0.6474 | 0.6820 | 0.6951 | 0.7320 | 0.7580 | 0.9861 | 0.9230 | 0.7704 | 0.8447 |
| H | 1 | 2,000 | own | 6008 | 0.7721 | 0.8038 | 0.7586 | 0.6263 | 0.5349 | 0.6565 | 0.6534 | 0.6823 | 0.7384 | 0.7679 | 0.9583 | 0.9284 | 0.7895 | 0.8485 |
| H | 2 | 2,000 | own | 6007 | 0.7470 | 0.7761 | 0.7321 | 0.6149 | 0.4929 | 0.6489 | 0.8272 | 0.8446 | 0.8554 | 0.8677 | 1.0000 | 0.9231 | 0.7951 | 0.8445 |
| H | 2 | 2,000 | own | 6008 | 0.7742 | 0.8066 | 0.7603 | 0.6312 | 0.5432 | 0.6613 | 0.8675 | 0.8947 | 0.8909 | 0.9119 | 1.0000 | 0.9293 | 0.8106 | 0.8493 |
| N | 0 | 2,000 | own | 6007 | 0.6827 | 0.6958 | 0.6572 | 0.4370 | 0.2985 | 0.4416 | 0.5829 | 0.5784 | 0.6026 | 0.5850 | 0.8021 | 0.9228 | 0.7804 | 0.8268 |
| N | 0 | 2,000 | own | 6008 | 0.6549 | 0.6660 | 0.6195 | 0.3742 | 0.2627 | 0.3560 | 0.6087 | 0.6248 | 0.6283 | 0.6259 | 0.8833 | 0.9285 | 0.8016 | 0.8195 |
| N | 0 | 2,000 | of eye 6006 | 6007 | 0.6829 | 0.7029 | 0.6563 | 0.4430 | 0.3166 | 0.4443 | 0.5829 | 0.5784 | 0.6026 | 0.5850 | 0.8021 | 0.9205 | 0.7926 | 0.8268 |
| N | 0 | 2,000 | of eye 6006 | 6008 | 0.6554 | 0.6734 | 0.6188 | 0.3813 | 0.2777 | 0.3607 | 0.6087 | 0.6248 | 0.6283 | 0.6259 | 0.8833 | 0.9248 | 0.8106 | 0.8195 |
| N | 1 | 2,000 | own | 6007 | 0.6784 | 0.7098 | 0.6527 | 0.4584 | 0.3378 | 0.4675 | 0.5866 | 0.5942 | 0.6287 | 0.6389 | 0.7812 | 0.9164 | 0.8000 | 0.8230 |
| N | 1 | 2,000 | own | 6008 | 0.6546 | 0.6866 | 0.6210 | 0.3970 | 0.3009 | 0.3839 | 0.5488 | 0.5631 | 0.6239 | 0.6341 | 0.7083 | 0.9264 | 0.8105 | 0.8233 |
| N | 1 | 2,000 | of eye 6006 | 6007 | 0.6770 | 0.7150 | 0.6501 | 0.4608 | 0.3486 | 0.4681 | 0.5866 | 0.5942 | 0.6287 | 0.6389 | 0.7812 | 0.9118 | 0.8000 | 0.8198 |
| N | 1 | 2,000 | of eye 6006 | 6008 | 0.6535 | 0.6921 | 0.6188 | 0.3992 | 0.3098 | 0.3845 | 0.5488 | 0.5631 | 0.6239 | 0.6341 | 0.7083 | 0.9196 | 0.8105 | 0.8220 |
| N | 2 | 2,000 | own | 6007 | 0.6795 | 0.7077 | 0.6534 | 0.4327 | 0.3093 | 0.4456 | 0.5694 | 0.5944 | 0.5059 | 0.5721 | 0.8889 | 0.9168 | 0.7752 | 0.8235 |
| N | 2 | 2,000 | own | 6008 | 0.6590 | 0.6857 | 0.6247 | 0.3729 | 0.2794 | 0.3598 | 0.5773 | 0.5880 | 0.4729 | 0.5007 | 0.9583 | 0.9259 | 0.7967 | 0.8272 |
| N | 2 | 2,000 | of eye 6006 | 6007 | 0.6791 | 0.7244 | 0.6494 | 0.4358 | 0.3197 | 0.4469 | 0.5694 | 0.5944 | 0.5059 | 0.5721 | 0.8889 | 0.9107 | 0.7899 | 0.8210 |
| N | 2 | 2,000 | of eye 6006 | 6008 | 0.6590 | 0.7026 | 0.6214 | 0.3767 | 0.2895 | 0.3620 | 0.5773 | 0.5880 | 0.4729 | 0.5007 | 0.9583 | 0.9184 | 0.8062 | 0.8264 |
| Z | 0 | 2,000 | own | 6007 | 0.6170 | 0.6418 | 0.5855 | 0.3528 | 0.2136 | 0.3620 | 0.7331 | 0.7474 | 0.7791 | 0.7746 | 0.9375 | 0.9115 | 0.7361 | 0.8118 |
| Z | 0 | 2,000 | own | 6008 | 0.6330 | 0.6448 | 0.6012 | 0.3310 | 0.2091 | 0.3289 | 0.7783 | 0.7896 | 0.8404 | 0.8462 | 0.9917 | 0.9219 | 0.7495 | 0.8179 |
| Z | 1 | 2,000 | own | 6007 | 0.6182 | 0.6692 | 0.5845 | 0.3565 | 0.2231 | 0.3654 | 0.5505 | 0.5354 | 0.6016 | 0.5864 | 0.5521 | 0.8916 | 0.7746 | 0.7869 |
| Z | 1 | 2,000 | own | 6008 | 0.6425 | 0.6765 | 0.6092 | 0.3459 | 0.2254 | 0.3445 | 0.5516 | 0.5445 | 0.6643 | 0.6629 | 0.5833 | 0.9077 | 0.7856 | 0.7977 |
| Z | 2 | 2,000 | own | 6007 | 0.6161 | 0.6508 | 0.5817 | 0.3531 | 0.2083 | 0.3655 | 0.6951 | 0.7034 | 0.7411 | 0.7518 | 0.9375 | 0.8941 | 0.7444 | 0.7865 |
| Z | 2 | 2,000 | own | 6008 | 0.6365 | 0.6556 | 0.6034 | 0.3404 | 0.2111 | 0.3426 | 0.7112 | 0.7277 | 0.7928 | 0.8029 | 1.0000 | 0.9044 | 0.7675 | 0.7987 |
| X | 0 | 2,000 | own | 6007 | 0.6282 | 0.6190 | 0.6065 | 0.3638 | 0.2166 | 0.3695 | 0.6357 | 0.6715 | 0.7142 | 0.7041 | 0.6944 | 0.9170 | 0.7432 | 0.8115 |
| X | 0 | 2,000 | own | 6008 | 0.5993 | 0.5933 | 0.5695 | 0.3178 | 0.2056 | 0.3036 | 0.6752 | 0.6688 | 0.7856 | 0.7651 | 0.8542 | 0.9282 | 0.7642 | 0.8122 |
| X | 1 | 2,000 | own | 6007 | 0.6301 | 0.6499 | 0.6078 | 0.3804 | 0.2397 | 0.3979 | 0.6764 | 0.7035 | 0.7714 | 0.7646 | 0.8750 | 0.9134 | 0.7596 | 0.8123 |
| X | 1 | 2,000 | own | 6008 | 0.6047 | 0.6151 | 0.5796 | 0.3399 | 0.2315 | 0.3373 | 0.7041 | 0.7006 | 0.8212 | 0.8238 | 0.8958 | 0.9244 | 0.7665 | 0.8169 |
| X | 2 | 2,000 | own | 6007 | 0.6219 | 0.6327 | 0.6017 | 0.3813 | 0.2358 | 0.4001 | 0.6963 | 0.7215 | 0.7788 | 0.7827 | 0.9167 | 0.9141 | 0.7320 | 0.8164 |
| X | 2 | 2,000 | own | 6008 | 0.5981 | 0.6105 | 0.5717 | 0.3335 | 0.2284 | 0.3301 | 0.7365 | 0.7309 | 0.8321 | 0.8299 | 0.9375 | 0.9264 | 0.7556 | 0.8193 |
| R0 | 0 | 2,000 | own | 6007 | 0.6530 | 0.7032 | 0.6188 | 0.4116 | 0.2955 | 0.4104 | 0.5167 | 0.5022 | 0.5317 | 0.5162 | 0.5000 | 0.9090 | 0.8203 | 0.8111 |
| R0 | 0 | 2,000 | own | 6008 | 0.6129 | 0.6703 | 0.5674 | 0.3571 | 0.2702 | 0.3406 | 0.5408 | 0.5472 | 0.5699 | 0.5778 | 0.5083 | 0.9044 | 0.8299 | 0.7962 |
| R0 | 1 | 2,000 | own | 6007 | 0.6301 | 0.7138 | 0.5900 | 0.4153 | 0.3117 | 0.4222 | 0.4815 | 0.4429 | 0.4681 | 0.4416 | 0.5000 | 0.8777 | 0.7936 | 0.7848 |
| R0 | 1 | 2,000 | own | 6008 | 0.6120 | 0.7053 | 0.5609 | 0.3868 | 0.3095 | 0.3780 | 0.5134 | 0.5160 | 0.5592 | 0.5648 | 0.5000 | 0.8835 | 0.8152 | 0.7827 |
| R0 | 2 | 2,000 | own | 6007 | 0.6465 | 0.7196 | 0.6100 | 0.4322 | 0.3241 | 0.4393 | 0.7034 | 0.7386 | 0.7618 | 0.7919 | 0.9375 | 0.8882 | 0.7877 | 0.7981 |
| R0 | 2 | 2,000 | own | 6008 | 0.6316 | 0.7046 | 0.5896 | 0.3975 | 0.3214 | 0.3872 | 0.7686 | 0.7894 | 0.8188 | 0.8414 | 1.0000 | 0.8938 | 0.8033 | 0.7986 |
| 2D-V | 0 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.5803 | 0.5151 | - | 0.9082 | 0.8708 | 0.8428 |
| 2D-V | 0 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.5946 | 0.5651 | - | 0.9166 | 0.8805 | 0.8506 |
| 2D-V | 1 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6236 | 0.6331 | - | 0.9085 | 0.8700 | 0.8426 |
| 2D-V | 1 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6026 | 0.5910 | - | 0.9167 | 0.8821 | 0.8501 |
| 2D-V | 2 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6152 | 0.6285 | - | 0.9085 | 0.8725 | 0.8433 |
| 2D-V | 2 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.5653 | 0.5411 | - | 0.9170 | 0.8847 | 0.8512 |
| 2D-P | 0 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.5954 | 0.5848 | - | 0.9431 | 0.8410 | 0.8793 |
| 2D-P | 0 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6062 | 0.5893 | - | 0.9435 | 0.8662 | 0.8800 |
| 2D-P | 1 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6373 | 0.6377 | - | 0.9438 | 0.8406 | 0.8800 |
| 2D-P | 1 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6090 | 0.5930 | - | 0.9441 | 0.8664 | 0.8805 |
| 2D-P | 2 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6284 | 0.6137 | - | 0.9432 | 0.8370 | 0.8791 |
| 2D-P | 2 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6052 | 0.5861 | - | 0.9437 | 0.8610 | 0.8796 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | eye | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 6007 | 0.6808 | 0.7236 | 0.6535 | 0.4562 | 0.3381 | 0.4641 | 0.8184 | 0.8499 | 0.8487 | 0.8707 | 1.0000 | 0.9075 | 0.7767 | 0.8171 |
| R | 0 | 4,000 | own | 6008 | 0.6595 | 0.7138 | 0.6218 | 0.4060 | 0.3301 | 0.3947 | 0.8760 | 0.8730 | 0.8910 | 0.8886 | 1.0000 | 0.9101 | 0.7929 | 0.8095 |
| R | 1 | 4,000 | own | 6007 | 0.6629 | 0.7315 | 0.6304 | 0.4551 | 0.3576 | 0.4589 | 0.8385 | 0.8521 | 0.8711 | 0.8752 | 1.0000 | 0.8928 | 0.7868 | 0.8042 |
| R | 1 | 4,000 | own | 6008 | 0.6505 | 0.7176 | 0.6110 | 0.4148 | 0.3464 | 0.3994 | 0.8782 | 0.8794 | 0.9185 | 0.9196 | 1.0000 | 0.9079 | 0.7955 | 0.8085 |
| R | 2 | 4,000 | own | 6007 | 0.6709 | 0.7260 | 0.6414 | 0.4564 | 0.3641 | 0.4607 | 0.7912 | 0.8336 | 0.8229 | 0.8547 | 1.0000 | 0.9011 | 0.7907 | 0.8129 |
| R | 2 | 4,000 | own | 6008 | 0.6641 | 0.7235 | 0.6281 | 0.4261 | 0.3727 | 0.4095 | 0.8563 | 0.8448 | 0.8784 | 0.8663 | 1.0000 | 0.9118 | 0.7997 | 0.8184 |
| H | 0 | 4,000 | own | 6007 | 0.7516 | 0.7799 | 0.7380 | 0.6241 | 0.4865 | 0.6628 | 0.8562 | 0.8676 | 0.8876 | 0.8919 | 1.0000 | 0.9261 | 0.7752 | 0.8502 |
| H | 0 | 4,000 | own | 6008 | 0.7844 | 0.8164 | 0.7708 | 0.6488 | 0.5505 | 0.6785 | 0.9328 | 0.9432 | 0.9456 | 0.9567 | 1.0000 | 0.9325 | 0.7913 | 0.8525 |
| H | 1 | 4,000 | own | 6007 | 0.7535 | 0.7829 | 0.7400 | 0.6313 | 0.5103 | 0.6679 | 0.8877 | 0.8856 | 0.9207 | 0.9171 | 1.0000 | 0.9236 | 0.7644 | 0.8461 |
| H | 1 | 4,000 | own | 6008 | 0.7849 | 0.8163 | 0.7722 | 0.6600 | 0.5782 | 0.6862 | 0.8965 | 0.9173 | 0.9239 | 0.9389 | 1.0000 | 0.9327 | 0.7772 | 0.8540 |
| H | 2 | 4,000 | own | 6007 | 0.7555 | 0.7915 | 0.7399 | 0.6277 | 0.5172 | 0.6594 | 0.8676 | 0.8854 | 0.9070 | 0.9068 | 1.0000 | 0.9261 | 0.7808 | 0.8520 |
| H | 2 | 4,000 | own | 6008 | 0.7830 | 0.8211 | 0.7679 | 0.6447 | 0.5722 | 0.6690 | 0.9386 | 0.9517 | 0.9464 | 0.9603 | 1.0000 | 0.9307 | 0.7977 | 0.8528 |
| N | 0 | 4,000 | own | 6007 | 0.6882 | 0.6999 | 0.6644 | 0.4394 | 0.3088 | 0.4400 | 0.4491 | 0.4100 | 0.4744 | 0.4468 | 0.5000 | 0.9244 | 0.7693 | 0.8262 |
| N | 0 | 4,000 | own | 6008 | 0.6587 | 0.6708 | 0.6257 | 0.3805 | 0.2770 | 0.3612 | 0.4617 | 0.4590 | 0.5210 | 0.5163 | 0.5000 | 0.9273 | 0.7910 | 0.8193 |
| N | 0 | 4,000 | of eye 6006 | 6007 | 0.6879 | 0.7058 | 0.6631 | 0.4417 | 0.3168 | 0.4409 | 0.4491 | 0.4100 | 0.4744 | 0.4468 | 0.5000 | 0.9214 | 0.7830 | 0.8262 |
| N | 0 | 4,000 | of eye 6006 | 6008 | 0.6583 | 0.6765 | 0.6245 | 0.3834 | 0.2844 | 0.3632 | 0.4617 | 0.4590 | 0.5210 | 0.5163 | 0.5000 | 0.9231 | 0.7996 | 0.8193 |
| N | 1 | 4,000 | own | 6007 | 0.6897 | 0.7071 | 0.6651 | 0.4428 | 0.3095 | 0.4526 | 0.7232 | 0.7500 | 0.7457 | 0.7788 | 0.8542 | 0.9236 | 0.7869 | 0.8242 |
| N | 1 | 4,000 | own | 6008 | 0.6583 | 0.6724 | 0.6242 | 0.3765 | 0.2705 | 0.3608 | 0.7452 | 0.8101 | 0.7623 | 0.8162 | 0.9271 | 0.9302 | 0.8065 | 0.8246 |
| N | 1 | 4,000 | of eye 6006 | 6007 | 0.6904 | 0.7153 | 0.6644 | 0.4495 | 0.3297 | 0.4558 | 0.7232 | 0.7500 | 0.7457 | 0.7788 | 0.8542 | 0.9213 | 0.8060 | 0.8242 |
| N | 1 | 4,000 | of eye 6006 | 6008 | 0.6590 | 0.6801 | 0.6239 | 0.3829 | 0.2868 | 0.3650 | 0.7452 | 0.8101 | 0.7623 | 0.8162 | 0.9271 | 0.9269 | 0.8193 | 0.8246 |
| N | 2 | 4,000 | own | 6007 | 0.6867 | 0.7126 | 0.6596 | 0.4488 | 0.3320 | 0.4484 | 0.7203 | 0.7415 | 0.7435 | 0.7732 | 0.8750 | 0.9143 | 0.7850 | 0.8235 |
| N | 2 | 4,000 | own | 6008 | 0.6742 | 0.6951 | 0.6406 | 0.3957 | 0.3035 | 0.3737 | 0.7372 | 0.7802 | 0.7466 | 0.7858 | 0.8750 | 0.9255 | 0.7992 | 0.8272 |
| N | 2 | 4,000 | of eye 6006 | 6007 | 0.6857 | 0.7189 | 0.6574 | 0.4488 | 0.3320 | 0.4484 | 0.7203 | 0.7415 | 0.7435 | 0.7732 | 0.8750 | 0.9124 | 0.7942 | 0.8235 |
| N | 2 | 4,000 | of eye 6006 | 6008 | 0.6738 | 0.7021 | 0.6391 | 0.3957 | 0.3035 | 0.3737 | 0.7372 | 0.7802 | 0.7466 | 0.7858 | 0.8750 | 0.9234 | 0.8055 | 0.8272 |
| Z | 0 | 4,000 | own | 6007 | 0.5973 | 0.6495 | 0.5610 | 0.3641 | 0.2258 | 0.3738 | 0.8329 | 0.8555 | 0.8629 | 0.8798 | 1.0000 | 0.8948 | 0.7853 | 0.7925 |
| Z | 0 | 4,000 | own | 6008 | 0.6250 | 0.6535 | 0.5904 | 0.3520 | 0.2272 | 0.3477 | 0.8669 | 0.8976 | 0.8879 | 0.9174 | 1.0000 | 0.9084 | 0.7926 | 0.8004 |
| Z | 1 | 4,000 | own | 6007 | 0.6193 | 0.6500 | 0.5896 | 0.3718 | 0.2256 | 0.3821 | 0.7336 | 0.7850 | 0.7776 | 0.8199 | 0.8611 | 0.9078 | 0.7749 | 0.8032 |
| Z | 1 | 4,000 | own | 6008 | 0.6381 | 0.6514 | 0.6081 | 0.3554 | 0.2261 | 0.3537 | 0.7550 | 0.7929 | 0.7963 | 0.8340 | 0.8854 | 0.9173 | 0.7956 | 0.8122 |
| Z | 2 | 4,000 | own | 6007 | 0.6087 | 0.6448 | 0.5762 | 0.3643 | 0.2135 | 0.3845 | 0.8819 | 0.8907 | 0.8836 | 0.8888 | 1.0000 | 0.8987 | 0.7869 | 0.7959 |
| Z | 2 | 4,000 | own | 6008 | 0.6311 | 0.6637 | 0.5951 | 0.3604 | 0.2256 | 0.3675 | 0.9142 | 0.9179 | 0.9140 | 0.9154 | 1.0000 | 0.9001 | 0.8019 | 0.7936 |
| X | 0 | 4,000 | own | 6007 | 0.6303 | 0.6468 | 0.6048 | 0.3626 | 0.2149 | 0.3760 | 0.6268 | 0.6242 | 0.6405 | 0.6269 | 0.5729 | 0.9193 | 0.7457 | 0.8127 |
| X | 0 | 4,000 | own | 6008 | 0.5981 | 0.6189 | 0.5654 | 0.3200 | 0.2076 | 0.3150 | 0.5845 | 0.5881 | 0.6127 | 0.6176 | 0.6917 | 0.9258 | 0.7657 | 0.8097 |
| X | 1 | 4,000 | own | 6007 | 0.6392 | 0.6618 | 0.6137 | 0.3881 | 0.2411 | 0.4074 | 0.6684 | 0.7197 | 0.6983 | 0.7259 | 0.8472 | 0.9174 | 0.7425 | 0.8083 |
| X | 1 | 4,000 | own | 6008 | 0.6074 | 0.6317 | 0.5750 | 0.3428 | 0.2349 | 0.3392 | 0.6325 | 0.6503 | 0.6767 | 0.6930 | 0.8188 | 0.9280 | 0.7658 | 0.8139 |
| X | 2 | 4,000 | own | 6007 | 0.6227 | 0.6228 | 0.6056 | 0.4001 | 0.2530 | 0.4142 | 0.6664 | 0.7447 | 0.7275 | 0.7707 | 0.7812 | 0.9112 | 0.6824 | 0.8173 |
| X | 2 | 4,000 | own | 6008 | 0.6028 | 0.5955 | 0.5813 | 0.3603 | 0.2457 | 0.3543 | 0.7031 | 0.6931 | 0.7520 | 0.7434 | 0.8333 | 0.9290 | 0.7122 | 0.8244 |
| 2D-V | 0 | 4,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.5906 | 0.5879 | - | 0.9093 | 0.8715 | 0.8450 |
| 2D-V | 0 | 4,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.5682 | 0.5655 | - | 0.9175 | 0.8854 | 0.8538 |
| 2D-V | 1 | 4,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6750 | 0.6669 | - | 0.9091 | 0.8692 | 0.8429 |
| 2D-V | 1 | 4,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6722 | 0.6434 | - | 0.9170 | 0.8903 | 0.8511 |
| 2D-V | 2 | 4,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6882 | 0.6847 | - | 0.9100 | 0.8728 | 0.8456 |
| 2D-V | 2 | 4,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6405 | 0.6379 | - | 0.9185 | 0.8841 | 0.8539 |

### 3.15 Every arm on the test volumes of its own family (read by no row)

Key `own_family`: the mean over the four test volumes of the family that the arm was taught on (eyes 6007 and 6008, scans 0 and 1). No own-family part (the key is empty) for: 2D-P, H.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.7576 | 0.7515 | 0.7591 | 0.5759 | 0.3812 | 0.6706 | 0.6124 | 0.6421 | 0.5858 | 0.6015 | 0.9563 | 0.9387 | 0.7859 | 0.8705 |
| R | 1 | 2,000 | own | 0.7637 | 0.7670 | 0.7621 | 0.5903 | 0.4015 | 0.6794 | 0.8194 | 0.8164 | 0.8634 | 0.8622 | 0.9844 | 0.9426 | 0.7978 | 0.8661 |
| R | 2 | 2,000 | own | 0.7589 | 0.7574 | 0.7590 | 0.5813 | 0.3936 | 0.6699 | 0.6550 | 0.6774 | 0.6862 | 0.7186 | 0.9688 | 0.9408 | 0.7845 | 0.8733 |
| N | 0 | 2,000 | own | 0.7508 | 0.7410 | 0.7527 | 0.5634 | 0.3678 | 0.6618 | 0.5607 | 0.5489 | 0.5417 | 0.5187 | 0.6250 | 0.9493 | 0.7977 | 0.8799 |
| N | 0 | 2,000 | of eye 6006 | 0.7523 | 0.7476 | 0.7526 | 0.5677 | 0.3885 | 0.6552 | 0.5607 | 0.5489 | 0.5417 | 0.5187 | 0.6250 | 0.9486 | 0.8024 | 0.8799 |
| N | 1 | 2,000 | own | 0.7500 | 0.7442 | 0.7506 | 0.5640 | 0.3690 | 0.6623 | 0.6161 | 0.6309 | 0.6068 | 0.6120 | 0.9531 | 0.9467 | 0.8093 | 0.8762 |
| N | 1 | 2,000 | of eye 6006 | 0.7509 | 0.7507 | 0.7498 | 0.5664 | 0.3783 | 0.6602 | 0.6161 | 0.6309 | 0.6068 | 0.6120 | 0.9531 | 0.9450 | 0.8093 | 0.8763 |
| N | 2 | 2,000 | own | 0.7461 | 0.7304 | 0.7504 | 0.5459 | 0.3475 | 0.6549 | 0.6068 | 0.6299 | 0.5699 | 0.6090 | 0.9406 | 0.9472 | 0.7880 | 0.8818 |
| N | 2 | 2,000 | of eye 6006 | 0.7481 | 0.7435 | 0.7487 | 0.5462 | 0.3562 | 0.6494 | 0.6068 | 0.6299 | 0.5699 | 0.6090 | 0.9406 | 0.9460 | 0.7984 | 0.8814 |
| Z | 0 | 2,000 | own | 0.7872 | 0.8044 | 0.7805 | 0.4847 | 0.4512 | 0.4985 | 0.8100 | 0.8309 | 0.8660 | 0.8781 | 1.0000 | 0.9525 | 0.7524 | 0.8923 |
| Z | 1 | 2,000 | own | 0.7645 | 0.7920 | 0.7541 | 0.4530 | 0.3975 | 0.4800 | 0.6199 | 0.6178 | 0.6515 | 0.6409 | 0.7469 | 0.9441 | 0.7792 | 0.8828 |
| Z | 2 | 2,000 | own | 0.7783 | 0.7971 | 0.7709 | 0.4696 | 0.4222 | 0.4912 | 0.7451 | 0.7668 | 0.7763 | 0.8100 | 0.9688 | 0.9487 | 0.7489 | 0.8842 |
| X | 0 | 2,000 | own | 0.7666 | 0.7849 | 0.7593 | 0.4104 | 0.3622 | 0.4242 | 0.7839 | 0.7988 | 0.8502 | 0.8527 | 1.0000 | 0.9483 | 0.7494 | 0.8877 |
| X | 1 | 2,000 | own | 0.7622 | 0.7850 | 0.7536 | 0.4033 | 0.3504 | 0.4223 | 0.8298 | 0.8548 | 0.8758 | 0.8932 | 1.0000 | 0.9454 | 0.7766 | 0.8853 |
| X | 2 | 2,000 | own | 0.7613 | 0.7815 | 0.7537 | 0.3968 | 0.3500 | 0.4138 | 0.8582 | 0.8823 | 0.8814 | 0.9052 | 1.0000 | 0.9453 | 0.7653 | 0.8859 |
| R0 | 0 | 2,000 | own | 0.7614 | 0.7556 | 0.7624 | 0.5922 | 0.3957 | 0.6799 | 0.5269 | 0.5213 | 0.4757 | 0.4676 | 0.5000 | 0.9448 | 0.8037 | 0.8722 |
| R0 | 1 | 2,000 | own | 0.7401 | 0.7411 | 0.7393 | 0.5631 | 0.3581 | 0.6669 | 0.5657 | 0.5591 | 0.5038 | 0.4951 | 0.5125 | 0.9329 | 0.7744 | 0.8613 |
| R0 | 2 | 2,000 | own | 0.7472 | 0.7494 | 0.7458 | 0.5667 | 0.3802 | 0.6504 | 0.7524 | 0.7792 | 0.8279 | 0.8459 | 0.9688 | 0.9373 | 0.7697 | 0.8686 |
| 2D-V | 0 | 2,000 | own | - | - | - | - | - | - | - | - | 0.5811 | 0.5339 | - | 0.9325 | 0.8796 | 0.8715 |
| 2D-V | 1 | 2,000 | own | - | - | - | - | - | - | - | - | 0.6636 | 0.6284 | - | 0.9333 | 0.8780 | 0.8720 |
| 2D-V | 2 | 2,000 | own | - | - | - | - | - | - | - | - | 0.5933 | 0.5683 | - | 0.9332 | 0.8773 | 0.8714 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.7735 | 0.7694 | 0.7744 | 0.5962 | 0.4088 | 0.6804 | 0.8996 | 0.9003 | 0.9295 | 0.9261 | 1.0000 | 0.9446 | 0.7923 | 0.8756 |
| R | 1 | 4,000 | own | 0.7653 | 0.7685 | 0.7637 | 0.5979 | 0.4253 | 0.6715 | 0.8780 | 0.8739 | 0.9150 | 0.9105 | 1.0000 | 0.9428 | 0.7919 | 0.8720 |
| R | 2 | 4,000 | own | 0.7676 | 0.7683 | 0.7667 | 0.6038 | 0.4275 | 0.6758 | 0.8723 | 0.8799 | 0.9118 | 0.9146 | 1.0000 | 0.9439 | 0.7858 | 0.8720 |
| N | 0 | 4,000 | own | 0.7666 | 0.7606 | 0.7672 | 0.5893 | 0.4080 | 0.6708 | 0.5118 | 0.4991 | 0.4906 | 0.4667 | 0.5625 | 0.9514 | 0.7949 | 0.8807 |
| N | 0 | 4,000 | of eye 6006 | 0.7678 | 0.7657 | 0.7672 | 0.5912 | 0.4170 | 0.6686 | 0.5118 | 0.4991 | 0.4906 | 0.4667 | 0.5625 | 0.9504 | 0.8012 | 0.8807 |
| N | 1 | 4,000 | own | 0.7594 | 0.7546 | 0.7595 | 0.5676 | 0.3805 | 0.6601 | 0.7400 | 0.7888 | 0.7630 | 0.8100 | 0.8958 | 0.9504 | 0.8014 | 0.8808 |
| N | 1 | 4,000 | of eye 6006 | 0.7610 | 0.7609 | 0.7596 | 0.5700 | 0.3998 | 0.6517 | 0.7400 | 0.7888 | 0.7630 | 0.8100 | 0.8958 | 0.9493 | 0.8112 | 0.8808 |
| N | 2 | 4,000 | own | 0.7672 | 0.7624 | 0.7675 | 0.5751 | 0.4011 | 0.6559 | 0.7347 | 0.7700 | 0.7720 | 0.8017 | 0.9479 | 0.9499 | 0.7952 | 0.8828 |
| N | 2 | 4,000 | of eye 6006 | 0.7676 | 0.7675 | 0.7665 | 0.5751 | 0.4011 | 0.6559 | 0.7347 | 0.7700 | 0.7720 | 0.8017 | 0.9479 | 0.9492 | 0.7998 | 0.8828 |
| Z | 0 | 4,000 | own | 0.7941 | 0.8124 | 0.7871 | 0.5057 | 0.4561 | 0.5260 | 0.8881 | 0.9113 | 0.9160 | 0.9260 | 1.0000 | 0.9519 | 0.7803 | 0.8901 |
| Z | 1 | 4,000 | own | 0.7855 | 0.8100 | 0.7764 | 0.4873 | 0.4504 | 0.5024 | 0.9112 | 0.9153 | 0.9241 | 0.9294 | 1.0000 | 0.9510 | 0.7752 | 0.8890 |
| Z | 2 | 4,000 | own | 0.7878 | 0.8090 | 0.7795 | 0.4868 | 0.4591 | 0.4982 | 0.9279 | 0.9279 | 0.9388 | 0.9391 | 1.0000 | 0.9515 | 0.7608 | 0.8893 |
| X | 0 | 4,000 | own | 0.7784 | 0.7985 | 0.7708 | 0.4303 | 0.3786 | 0.4494 | 0.9239 | 0.9328 | 0.9412 | 0.9464 | 1.0000 | 0.9513 | 0.7507 | 0.8938 |
| X | 1 | 4,000 | own | 0.7700 | 0.7873 | 0.7632 | 0.4233 | 0.3728 | 0.4406 | 0.9265 | 0.9328 | 0.9392 | 0.9439 | 1.0000 | 0.9479 | 0.7638 | 0.8852 |
| X | 2 | 4,000 | own | 0.7674 | 0.7879 | 0.7595 | 0.4153 | 0.3687 | 0.4296 | 0.8923 | 0.9103 | 0.9147 | 0.9311 | 1.0000 | 0.9463 | 0.7623 | 0.8880 |
| 2D-V | 0 | 4,000 | own | - | - | - | - | - | - | - | - | 0.6203 | 0.5999 | - | 0.9344 | 0.8811 | 0.8739 |
| 2D-V | 1 | 4,000 | own | - | - | - | - | - | - | - | - | 0.7008 | 0.6705 | - | 0.9347 | 0.8794 | 0.8735 |
| 2D-V | 2 | 4,000 | own | - | - | - | - | - | - | - | - | 0.7147 | 0.6900 | - | 0.9344 | 0.8803 | 0.8736 |

## 4. The seven rules without learning

Files: `harness/runs/rules/rules.json` (the search on the six scans of eye 6006 in the family `held`, written `2026-12-05T13:06:13Z`; the best rule) and `harness/runs/scores.json` -> `rules` -> `main` (the scores on the test eyes). A key `rule{r}_{number}` is rule r with the numbers that the search set for that number. The numbers of the rules were set in the held family, the family of the test; the thresholds of the networks were not (protocol, 4.2 and 4.4). The best rule of a number is the one with the highest mean score in the search on eye 6006; no test eye chose it, so another rule may score higher on the test eyes (`reading/records/FORMAT.md`, 1.3). The part `test` of `rules.json` holds the same numbers as `scores.json` -> `rules`: true.

### 4.1 The best rule of each number

| number | best rule (`best_rule`) |
|---|---|
| `L.all` | `rule4` |
| `L.capillary` | `rule4` |
| `U.all` | `rule4` |
| `U.capillary` | `rule4` |

### 4.2 Every rule: the score in the search on eye 6006 and the score on the test eyes

The guard 'trained out' gives these numbers no word.

| rule | `L.all`: search, eye 6006 | test eyes | `L.capillary`: search, eye 6006 | test eyes | `U.all`: search, eye 6006 | test eyes | `U.capillary`: search, eye 6006 | test eyes |
|---|---|---|---|---|---|---|---|---|
| rule1 | 0.4762 | 0.4748 | 0.4584 | 0.4587 | 0.3854 | 0.3624 | 0.4100 | 0.3907 |
| rule2 | 0.4569 | 0.4556 | 0.4428 | 0.4445 | 0.3596 | 0.3366 | 0.3793 | 0.3603 |
| rule3 | 0.4881 | 0.5055 | 0.4813 | 0.4960 | 0.3575 | 0.3688 | 0.4075 | 0.4221 |
| rule4 | 0.6179 | 0.5911 | 0.6334 | 0.6070 | 0.4329 | 0.4103 | 0.4768 | 0.4566 |
| rule5 | 0.4740 | 0.4714 | 0.4578 | 0.4574 | 0.3835 | 0.3596 | 0.4090 | 0.3885 |
| rule6 | 0.4874 | 0.4868 | 0.4569 | 0.4571 | 0.3930 | 0.3716 | 0.4099 | 0.3906 |
| rule7 | 0.5451 | 0.5372 | 0.4983 | 0.4879 | 0.3797 | 0.3647 | 0.3818 | 0.3728 |

Keys: `rules.json` -> `rules` -> rule -> number -> `mean_score_in_the_search`; `scores.json` -> `rules` -> `main` -> `rule{r}_{number}` -> number.

### 4.3 The numbers that the search set

| rule | for `L.all` | for `L.capillary` | for `U.all` | for `U.capillary` | choices searched |
|---|---|---|---|---|---|
| rule1 | level 29 | level 27 | level 37 | level 37 | 40 |
| rule2 | sigma_plane 0.5; sigma_depth 0.0; level 29 | sigma_plane 0.5; sigma_depth 0.0; level 26 | sigma_plane 0.5; sigma_depth 0.0; level 37 | sigma_plane 0.5; sigma_depth 0.0; level 37 | 360 |
| rule3 | beta 0.5; c 0.5; level 30 | beta 0.5; c 0.5; level 29 | beta 1.0; c 0.5; level 36 | beta 1.0; c 0.5; level 36 | 160 |
| rule4 | q 1.0; level 20 | q 1.0; level 17 | q 0.7; level 34 | q 0.7; level 33 | 400 |
| rule5 | r 0.02; level 29 | r 0.02; level 27 | r 0.02; level 37 | r 0.02; level 37 | 160 |
| rule6 | q 0.6; r 1; level 29 | q 0.5; r 1; level 27 | q 0.7; r 2; level 37 | q 0.5; r 1; level 37 | 720 |
| rule7 | sigma_plane 0.5; sigma_depth 0.0; low 23; high 38 | sigma_plane 0.5; sigma_depth 0.0; low 19; high 37 | sigma_plane 0.0; sigma_depth 0.0; low 36; high 39 | sigma_plane 0.0; sigma_depth 0.5; low 35; high 38 | 1,722 |

### 4.4 The rules on the test eyes: L in three rows with recall, and beside

The floor that reads no volume, the prior by sample (`prior_L.all`), stands with the rules. The guard 'trained out' gives these numbers no word.

| key | `L.all` | `L.all.recall` | `L.wide` | `L.wide.recall` | `L.capillary` | `L.capillary.recall` | `L.tolerant` | `marks_in_tail_without_class` |
|---|---|---|---|---|---|---|---|---|
| `prior_L.all` | 0.1742 | 0.6518 | 0.0930 | 0.6917 | 0.1541 | 0.6394 | 0.7084 | - |
| `rule1_L.all` | 0.4748 | 0.6342 | 0.4244 | 0.9544 | 0.4496 | 0.5351 | 0.8728 | 0.4087 |
| `rule1_L.capillary` | 0.4708 | 0.7047 | 0.3870 | 0.9707 | 0.4587 | 0.6224 | 0.8810 | 0.4310 |
| `rule2_L.all` | 0.4556 | 0.6155 | 0.4107 | 0.9547 | 0.4309 | 0.5106 | 0.8582 | 0.4138 |
| `rule2_L.capillary` | 0.4502 | 0.7192 | 0.3602 | 0.9771 | 0.4445 | 0.6394 | 0.8768 | 0.4423 |
| `rule3_L.all` | 0.5055 | 0.6420 | 0.4480 | 0.9331 | 0.4933 | 0.5520 | 0.9116 | 0.3437 |
| `rule3_L.capillary` | 0.5022 | 0.6791 | 0.4257 | 0.9439 | 0.4960 | 0.5973 | 0.9113 | 0.3616 |
| `rule4_L.all` | 0.5911 | 0.6371 | 0.5411 | 0.8142 | 0.6029 | 0.5822 | 0.9626 | 0.0982 |
| `rule4_L.capillary` | 0.5883 | 0.6697 | 0.5176 | 0.8166 | 0.6070 | 0.6242 | 0.9628 | 0.1052 |
| `rule5_L.all` | 0.4714 | 0.6150 | 0.4221 | 0.9202 | 0.4479 | 0.5206 | 0.8749 | 0.4029 |
| `rule5_L.capillary` | 0.4679 | 0.6830 | 0.3853 | 0.9360 | 0.4574 | 0.6047 | 0.8832 | 0.4254 |
| `rule6_L.all` | 0.4868 | 0.6017 | 0.4668 | 0.9149 | 0.4411 | 0.5048 | 0.8628 | 0.4228 |
| `rule6_L.capillary` | 0.4815 | 0.6958 | 0.4124 | 0.9640 | 0.4571 | 0.6128 | 0.8760 | 0.4403 |
| `rule7_L.all` | 0.5372 | 0.5476 | 0.5614 | 0.7869 | 0.4808 | 0.4737 | 0.9014 | 0.3177 |
| `rule7_L.capillary` | 0.5341 | 0.6004 | 0.5134 | 0.8353 | 0.4879 | 0.5279 | 0.8985 | 0.3468 |

### 4.5 The rules on the test eyes: U in three rows with recall, and in three bands

With the prior by sample (`prior_U.all`). The guard 'trained out' gives these numbers no word.

| key | `U.all` | `U.all.recall` | `U.wide` | `U.wide.recall` | `U.capillary` | `U.capillary.recall` | `U.10_15` | `U.10_15.recall` | `U.15_25` | `U.15_25.recall` | `U.25_up` | `U.25_up.recall` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `prior_U.all` | 0.1656 | 0.5128 | 0.0728 | 0.5909 | 0.1950 | 0.4945 | 0.2132 | 0.5615 | 0.1482 | 0.4969 | 0.1239 | 0.4499 |
| `rule1_U.all` | 0.3624 | 0.4487 | 0.2731 | 0.7507 | 0.3907 | 0.3786 | 0.4672 | 0.4079 | 0.3648 | 0.4611 | 0.2843 | 0.5071 |
| `rule1_U.capillary` | 0.3624 | 0.4487 | 0.2731 | 0.7507 | 0.3907 | 0.3786 | 0.4672 | 0.4079 | 0.3648 | 0.4611 | 0.2843 | 0.5071 |
| `rule2_U.all` | 0.3366 | 0.4288 | 0.2587 | 0.7420 | 0.3603 | 0.3561 | 0.4379 | 0.3730 | 0.3512 | 0.4439 | 0.2638 | 0.5105 |
| `rule2_U.capillary` | 0.3366 | 0.4288 | 0.2587 | 0.7420 | 0.3603 | 0.3561 | 0.4379 | 0.3730 | 0.3512 | 0.4439 | 0.2638 | 0.5105 |
| `rule3_U.all` | 0.3688 | 0.5129 | 0.2393 | 0.7938 | 0.4221 | 0.4475 | 0.4669 | 0.5300 | 0.3418 | 0.5279 | 0.2842 | 0.4712 |
| `rule3_U.capillary` | 0.3688 | 0.5129 | 0.2393 | 0.7938 | 0.4221 | 0.4475 | 0.4669 | 0.5300 | 0.3418 | 0.5279 | 0.2842 | 0.4712 |
| `rule4_U.all` | 0.4103 | 0.4475 | 0.3275 | 0.7655 | 0.4505 | 0.3735 | 0.5123 | 0.5933 | 0.3562 | 0.4113 | 0.2541 | 0.2357 |
| `rule4_U.capillary` | 0.4104 | 0.4643 | 0.3169 | 0.7738 | 0.4566 | 0.3923 | 0.5072 | 0.6274 | 0.3545 | 0.4152 | 0.2539 | 0.2359 |
| `rule5_U.all` | 0.3596 | 0.4370 | 0.2707 | 0.7276 | 0.3885 | 0.3696 | 0.4599 | 0.3962 | 0.3611 | 0.4505 | 0.2840 | 0.4944 |
| `rule5_U.capillary` | 0.3596 | 0.4370 | 0.2707 | 0.7276 | 0.3885 | 0.3696 | 0.4599 | 0.3962 | 0.3611 | 0.4505 | 0.2840 | 0.4944 |
| `rule6_U.all` | 0.3716 | 0.4174 | 0.3059 | 0.6837 | 0.3758 | 0.3555 | 0.4617 | 0.3723 | 0.3772 | 0.4337 | 0.3028 | 0.4792 |
| `rule6_U.capillary` | 0.3629 | 0.4486 | 0.2740 | 0.7505 | 0.3906 | 0.3785 | 0.4678 | 0.4078 | 0.3652 | 0.4610 | 0.2847 | 0.5071 |
| `rule7_U.all` | 0.3647 | 0.3768 | 0.3196 | 0.5498 | 0.3400 | 0.3366 | 0.4273 | 0.3435 | 0.3944 | 0.4134 | 0.2894 | 0.3982 |
| `rule7_U.capillary` | 0.3647 | 0.4815 | 0.2602 | 0.7485 | 0.3728 | 0.4195 | 0.4832 | 0.4559 | 0.3693 | 0.5116 | 0.2649 | 0.4973 |

### 4.6 The prior by sample: how it was set on eye 6006

The guard 'trained out' gives these numbers no word.

| number | level | samples marked (0 to 15) | score in the search, eye 6006 | score on the test eyes |
|---|---|---|---|---|
| `L.all` | 0.092931 | 1, 2, 4, 5, 6, 9, 10, 12 | 0.1794 | 0.1742 |
| `U.all` | 0.094623 | 1, 2, 3, 4, 9, 10, 12 | 0.1800 | 0.1656 |

## 5. In how many volumes a score was no number

A score of a volume whose counts are all 0 is no number; it is left out of the mean over the volumes (addendum 2, 1.5). Counted here from `per_volume` of `harness/runs/scores.json`: for every run, threshold set and volume (the twelve main test volumes and the own-family volumes), how often a score stands as a number, how often it is no number (`NaN`), and how often a volume lacks a key that another volume of the same run has. The 'nan' of the file printed at 02:48 UTC are not such scores: there a run does not have the name at all.

The scores that a difference of a row reads:

| score | stands in so many volumes | of them no number | key absent |
|---|---|---|---|
| `K2` | 732 | 0 | 0 |
| `K2.without_largest` | 732 | 0 | 0 |
| `L.all` | 600 | 0 | 0 |
| `L.capillary` | 600 | 0 | 0 |
| `P.capillary` | 732 | 0 | 0 |
| `P.large` | 732 | 0 | 0 |
| `P.lumen` | 732 | 0 | 0 |
| `U.all` | 600 | 0 | 0 |
| `U.capillary` | 600 | 0 | 0 |
| `area_under_precision_recall.once` | 600 | 0 | 0 |
| `e.L` | 600 | 0 | 0 |
| `e.U` | 600 | 0 | 0 |

Over every name of every run: 39,984 numbers of a volume, of which 0 are no number, and 0 absent keys. Over the rules (`rules` -> `per_volume`): 6,920 numbers of a volume, of which 0 are no number. No name of any run has a volume without a number or without its key.

## 6. From the gate

File: `gate/gate.json`, written `2026-12-05T12:44:27Z`, before the queue was started. `passes`: true; 16 of its 16 steps have `passes` true.

### 6.1 The word on 'anatomy': the tube fields beside the training eyes

Step `7 tube fields beside the training eyes`. The bound is the protocol's: the fields are matched when the mean number of class voxels of the tube fields lies within 10 % of that of the training eyes, for the six tube fields and for the five that train arm N (protocol, 2.8; addendum 2, section 3).

| key | value |
|---|---|
| `fields_are` | `not matched` |
| `the_word_anatomy_may_be_used_for_R_against_N` | false |
| mean class voxels, training eyes 6001 to 6005 | 117773.8 |
| the same by the count of version 2 of the protocol | 117774 |
| mean class voxels, tube fields 7001 to 7005 (they train arm N) | 130300.0 |
| mean class voxels, tube fields 7001 to 7006 | 130441.0 |
| tube fields 7001 to 7005 over the eyes, less 1 | 0.1064 |
| tube fields 7001 to 7006 over the eyes, less 1 | 0.1076 |
| within 10 % of the training eyes, 7001 to 7005 | false |
| within 10 % of the training eyes, 7001 to 7006 | false |

As percentages with one decimal (computed): 10.6 % more class voxels in the tube fields 7001 to 7005 than in the training eyes; 10.8 % more class voxels in the tube fields 7001 to 7006 than in the training eyes.

### 6.2 The class voxels of every training eye and of every tube field

| field | class voxels | voxels with any lumen |
|---|---|---|
| 6001 | 130,672 | 244,030 |
| 6002 | 117,440 | 217,541 |
| 6003 | 112,210 | 207,848 |
| 6004 | 109,887 | 209,373 |
| 6005 | 118,660 | 242,181 |
| 7001 | 130,237 | 249,648 |
| 7002 | 131,362 | 254,499 |
| 7003 | 130,311 | 250,998 |
| 7004 | 130,446 | 252,521 |
| 7005 | 129,144 | 249,173 |
| 7006 | 131,146 | 254,127 |

### 6.3 The tubes of every tube field

A drawn length below 30 um was set to 30 um (addendum 2, 1.1), so a share of the tubes is exactly 30 um long.

| tube field | tubes | pieces | share of tubes at 30 um | share shorter than 30 um | mean length, um |
|---|---|---|---|---|---|
| 7001 | 14,063 | 144,768 | 0.2357 | 0.0 | 102.9 |
| 7002 | 13,925 | 145,005 | 0.2335 | 0.0 | 104.1 |
| 7003 | 14,093 | 144,409 | 0.2351 | 0.0 | 102.5 |
| 7004 | 13,732 | 141,906 | 0.2361 | 0.0 | 103.3 |
| 7005 | 14,057 | 145,854 | 0.2329 | 0.0 | 103.8 |
| 7006 | 13,994 | 145,721 | 0.2337 | 0.0 | 104.1 |

### 6.4 The check C2 (c) in the 36 scans of the tube fields

Step `9 printed for the report` -> `by_the_maker` -> `C1_to_C4_of_the_training_scans_printed_and_not_asked` -> `rows` (the rows of fields 7001 to 7006) -> `C2c`. For each of the two noise zones the file holds the largest noise over the samples of the zone as a share of the chain's zone noise: of its mean and of its standard deviation. Each of the four numbers is to lie within 10 % of 1, from 0.90 to 1.10 (addendum 1, B.6, check C2 (c)); in a tube field the check is printed and not asked (addendum 2, 8.2). The file calls the zones `zone0` and `zone1`; addendum 2, 8.2, gives 0.8975 and 0.993 for the outer zone of field 7001, scan 1, which are the numbers of `zone1` in that row.

| field | scan | instrument seed | noise r | noise p | `zone0`: of the mean | `zone0`: of the standard deviation | `zone1`: of the mean | `zone1`: of the standard deviation | `C2c_within_its_bound` |
|---|---|---|---|---|---|---|---|---|---|
| 7001 | 0 | 700100 | 0.4657 | 1.5812 | 0.9843 | 1.0021 | 0.9316 | 0.9892 | true |
| 7001 | 1 | 700101 | 0.8769 | 1.3252 | 0.9865 | 0.9964 | 0.8975 | 0.993 | false |
| 7001 | 2 | 700102 | 0.0607 | 1.7211 | 0.9811 | 0.9971 | 0.9446 | 0.987 | true |
| 7001 | 3 | 700103 | 0.4579 | 1.7489 | 0.9742 | 0.991 | 0.9297 | 0.9919 | true |
| 7001 | 4 | 700104 | 0.6119 | 1.1973 | 0.9846 | 1.0038 | 0.9192 | 0.9883 | true |
| 7001 | 5 | 700105 | 0.0000 | 1.1724 | 0.9799 | 0.9902 | 0.9935 | 0.9957 | true |
| 7002 | 0 | 700200 | 0.4404 | 1.5572 | 0.9873 | 1.0069 | 0.9406 | 0.9939 | true |
| 7002 | 1 | 700201 | 0.7257 | 1.3647 | 0.978 | 0.9911 | 0.9188 | 0.9909 | true |
| 7002 | 2 | 700202 | 0.0000 | 1.6811 | 0.9783 | 0.9954 | 1.0002 | 1.0034 | true |
| 7002 | 3 | 700203 | 0.6215 | 1.0336 | 0.9796 | 0.9998 | 0.9176 | 0.9941 | true |
| 7002 | 4 | 700204 | 0.0880 | 1.1871 | 0.9761 | 0.9963 | 0.9416 | 0.9813 | true |
| 7002 | 5 | 700205 | 0.3584 | 1.2789 | 0.9792 | 0.9975 | 0.939 | 0.9856 | true |
| 7003 | 0 | 700300 | 0.7915 | 1.1495 | 0.9827 | 0.9937 | 0.9142 | 0.9976 | true |
| 7003 | 1 | 700301 | 0.7151 | 1.3848 | 0.9994 | 1.0064 | 0.9211 | 0.9993 | true |
| 7003 | 2 | 700302 | 0.0281 | 1.0408 | 0.9935 | 1.0083 | 0.9463 | 0.9881 | true |
| 7003 | 3 | 700303 | 0.7358 | 1.6112 | 0.9841 | 0.9978 | 0.9192 | 0.9997 | true |
| 7003 | 4 | 700304 | 0.4183 | 1.5255 | 0.9866 | 1.0055 | 0.9363 | 0.9944 | true |
| 7003 | 5 | 700305 | 0.0652 | 1.6419 | 0.9824 | 0.9936 | 0.9495 | 0.9904 | true |
| 7004 | 0 | 700400 | 0.1208 | 1.6624 | 0.9689 | 0.989 | 0.9563 | 0.9951 | true |
| 7004 | 1 | 700401 | 0.2711 | 1.4896 | 0.989 | 1.0028 | 0.9395 | 0.9899 | true |
| 7004 | 2 | 700402 | 0.0000 | 1.1320 | 0.9907 | 1.0041 | 0.9857 | 0.9962 | true |
| 7004 | 3 | 700403 | 0.4845 | 1.6659 | 0.9764 | 0.9959 | 0.9383 | 0.9986 | true |
| 7004 | 4 | 700404 | 0.0000 | 1.5637 | 0.9776 | 0.9947 | 0.9945 | 0.9996 | true |
| 7004 | 5 | 700405 | 0.3124 | 1.1261 | 0.9807 | 0.9944 | 0.9355 | 0.9877 | true |
| 7005 | 0 | 700500 | 0.4084 | 1.1216 | 0.9744 | 0.9925 | 0.9341 | 0.9891 | true |
| 7005 | 1 | 700501 | 0.1467 | 1.5658 | 0.9886 | 1.0063 | 0.9408 | 0.9824 | true |
| 7005 | 2 | 700502 | 0.4823 | 1.3686 | 0.9807 | 0.9977 | 0.9336 | 0.989 | true |
| 7005 | 3 | 700503 | 0.0000 | 1.6304 | 0.9722 | 0.988 | 0.9902 | 1.0022 | true |
| 7005 | 4 | 700504 | 0.5082 | 1.5806 | 0.9765 | 0.9903 | 0.9288 | 0.9888 | true |
| 7005 | 5 | 700505 | 0.6015 | 1.0370 | 0.9924 | 1.0039 | 0.9244 | 0.9969 | true |
| 7006 | 0 | 700600 | 0.7854 | 1.2440 | 0.9892 | 1.007 | 0.9093 | 0.9959 | true |
| 7006 | 1 | 700601 | 0.0609 | 1.6392 | 0.9704 | 0.9963 | 0.9375 | 0.9842 | true |
| 7006 | 2 | 700602 | 0.8817 | 1.4970 | 0.9944 | 1.0025 | 0.9001 | 0.9938 | true |
| 7006 | 3 | 700603 | 0.1906 | 1.0948 | 0.9792 | 0.9977 | 0.9455 | 0.9901 | true |
| 7006 | 4 | 700604 | 0.0000 | 1.7064 | 0.9723 | 0.9886 | 0.9858 | 0.9968 | true |
| 7006 | 5 | 700605 | 0.5334 | 1.0113 | 0.9848 | 1.0019 | 0.939 | 1.0003 | true |

### 6.5 The least room of each check over the 126 training scans

`least_room_of_each_bound`: how far the scan that lies nearest to a bound lies inside it (below 0: outside). The checks are printed for the training scans and not asked of them (addendum 2, 8.3).

| check | least room | the scan | scans read |
|---|---|---|---|
| C1 | 0.0183 | field 6005, `random`, scan 4 | 126 |
| C2a | 0.0814 | field 6004, `held`, scan 4 | 126 |
| C2b | 0.2615 | field 6001, `random`, scan 4 | 126 |
| C2c | -0.0025 | field 7001, `random`, scan 1 | 96 |
| C3i | 0.3092 | field 7006, `random`, scan 4 | 126 |
| C3ii | 0.1 | field 6001, `fixed`, scan 0 | 126 |
| C4_dice | 0.2367 | field 7004, `random`, scan 0 | 126 |
| C4_lift | 0.0303 | field 7004, `random`, scan 0 | 126 |

Scans printed: 126. Scans outside a bound (`scans_outside_a_bound`): 1: field 7001, random, scan 1 (instrument seed 700101), part C2c. A tube field trains arm N.

### 6.6 The share of the gathered signal in sources that throw no tail

Step `8 C1 to C5 on eye 6006` -> `share_of_gathered_signal_in_sources_without_a_piece`: the six scans of eye 6006 in each family (addendum 2, 8.6). `passes` of that step: true.

| family | scan 0 | scan 1 | scan 2 | scan 3 | scan 4 | scan 5 |
|---|---|---|---|---|---|---|
| fixed | 0.2337 | 0.2337 | 0.2337 | 0.2337 | 0.2337 | 0.2337 |
| random | 0.1787 | 0.0354 | 0.1021 | 0.0229 | 0.2435 | 0.125 |
| held | 0.033 | 0.0311 | 0.1149 | 0.0877 | 0.0718 | 0.0544 |
| random_notail | 0.1787 | 0.0354 | 0.1021 | 0.0229 | 0.2435 | 0.125 |

### 6.7 Eye 6006: the commoner kind, and the Dice of 'every A-scan marked'

| key | value |
|---|---|
| K voxels, artery and vein | 6,001 and 6,605 |
| `commoner_kind_among_the_K_voxels` | `vein` |
| K2 pixels, artery and vein | 3,593 and 4,239 |
| `commoner_kind_among_the_K2_pixels` | `vein` |
| Dice of every A-scan marked: lumen | 0.8043 |
| Dice of every A-scan marked: large | 0.1587 |
| Dice of every A-scan marked: capillary | 0.6993 |

## 7. The freeze, the two scorers, the digests

### 7.1 The two scorers held against each other

| when | file (key `two_scorers`) | written | numbers compared | largest difference | agree to 1e-6 | disagreements | the second scorer made what the scan could show itself | `agree` |
|---|---|---|---|---|---|---|---|---|
| on the answers of the threshold fields, before the test eyes were read | `harness/runs/scorers_on_the_threshold_fields.json` | `2026-12-06T02:06:52Z` | 7,974 | 5.204170427930421e-18 | true | 0 | true | true |
| on all answers, at the freeze | `harness/runs/freeze.json` | `2026-12-06T02:41:14Z` | 23,748 | 5.551115123125783e-17 | true | 0 | true | true |

Beside, the rates e that no rule reads (`two_scorers` -> `beside_e_read_by_no_rule`), at the freeze: 3,072 numbers compared, largest difference 0.0. The numbers by which the search of the rules chose were held against both scorers before any test eye was read (`harness/runs/rules_against_the_scorers.json`, written `2026-12-06T02:09:14Z`): 364 numbers compared, largest difference 1.1102230246251565e-16, `agree`: true.

### 7.2 The freeze and its digests

| key | value |
|---|---|
| SHA-256 of `harness/runs/freeze.json` (computed here) | `b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97` |
| `written` | `2026-12-06T02:41:14Z` |
| `queue_ended` | true |
| files named under `files` (counted here) | 1,798 |
| `protocol_sha256` | `6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4` |
| `addenda_in_force` -> `addendum_1.md` | `be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e` |
| `addenda_in_force` -> `addendum_2.md` | `afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007` |
| `reading` -> `sha256` (of `harness/reading.sha256`) | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` |
| `reading` -> `sha256_when_the_test_eyes_were_first_read` | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` |
| `reading` -> `as_when_the_test_eyes_were_first_read` | true |
| `cache` -> `list_sha256` | `95efb7524efff0d0635137cd93a159f90215ad38a9e58cf9f1b3df17e301f174` |
| `cache` -> `list_is_the_one_of_the_first_start` | true |

### 7.3 The files that these tables read, and their digests

The SHA-256 is taken by this script from the bytes that it read. Where the freeze names the file, its digest in the freeze stands beside (`freeze.json` -> `files`).

| file | SHA-256 (computed here) | digest in the freeze | bytes |
|---|---|---|---|
| `harness/runs/makings/making_1.json` | `57410f177510029f7eb996b4ca3784a12790a6676b2a342b0a04e7af93fbcbce` | - | 69,644 |
| `harness/runs/scores.json` | `f88a5bfd1072d041e82fbcf9592d85c4c75cf85656e494a2feabf8e9db5088be` | the same | 2,546,708 |
| `harness/runs/trained_out.json` | `3054ec49283416307d31e343e25fa7c229d1744f367cc41d7a1c23c8953f9e51` | the same | 2,218 |
| `harness/runs/test_eyes_begun.json` | `2131878ca9b313cec3f2fbbff3ce80cd17077a21d2b6193110ed4be076bfdc87` | the same | 168 |
| `harness/runs/freeze.json` | `b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97` | - | 211,408 |
| `harness/runs/rules/rules.json` | `77272c17d0312353b89adea98be4e057af014baae90e054995fb949e910735c9` | the same | 331,635 |
| `gate/gate.json` | `f1925475008820764f2a6598c826ac7ac78e6336d226b09b51214cd0a413dd5b` | - | 343,039 |
| `harness/runs/queue_start.json` | `b803ebff49e9b089fa8e374fd460a9c71dec5e2d013d1dac48cbde617c6e52aa` | the same | 261 |
| `harness/runs/scorers_on_the_threshold_fields.json` | `75a1dd0f516a9558a80ca6b8a1efd19f9709c829541a8c381380769004ad1b53` | the same | 8,265 |
| `harness/runs/rules_against_the_scorers.json` | `c168cf3fcf32537729e5fcd1a534eb629052d77d48e0aafac2a7d6939612fb51` | the same | 1,516 |
| `followup/hold_after_printing/hold.json` | `2903e4ddaa6af4cd4ebb9eceee28d2db0dce0dace9fa9a2c69e066efd1c66317` | - | 2,536 |
| `harness/runs/makings/making_2.json` (its bytes only) | `57410f177510029f7eb996b4ca3784a12790a6676b2a342b0a04e7af93fbcbce` | - | 69,644 |

`making_1.json` and `making_2.json` have one SHA-256: true. A dash: the freeze does not name the file (`harness/runs/makings/making_1.json`, `gate/gate.json`, `followup/hold_after_printing/hold.json`, `harness/runs/makings/making_2.json`; and it cannot name itself).

### 7.4 Every file that the freeze names, held against its digest again

Computed here: of the 1,798 files that `freeze.json` names, 1,796 have, as they stand under `harness/runs` when this script runs, the SHA-256 that the freeze holds for them. The others, each with its size now and, where a beginning of the file that ends with a line has the digest of the freeze, the length of that beginning:

| file | bytes now | bytes that have the digest of the freeze | the digest of the freeze is that |
|---|---|---|---|
| `logs/the_freeze.log` | 191 | 0 | of the empty file |
| `queue.log` | 20,848 | 20,727 | of its first bytes, which end with a line |

The coordinator's own hold after the scores were printed stands in `followup/hold_after_printing/hold.json` (`COORDINATOR.md`, amendment A28): held `2026-12-06T03:37:43Z`; files named by the freeze 1,798; with the digest of the freeze 1,796; missing 0; files that differ 2. It is another script than this one.

### 7.5 Cuts, the test eyes, step 11

| what | file and key | value |
|---|---|---|
| a budget of hours stood at the first start | `queue_start.json` -> `budget_stood` | false |
| the queue was first started | `queue_start.json` -> `written` | `2026-12-05T13:05:20Z` |
| cuts in force when the test eyes were first read | `test_eyes_begun.json` -> `cut` | 0 |
| the test eyes were first read | `test_eyes_begun.json` -> `written` | `2026-12-06T02:09:14Z` |
| the first job on the test eyes | `test_eyes_begun.json` -> `first_job` | `rules: the test eyes` |
| the digest of the reading at that time | `test_eyes_begun.json` -> `reading_sha256` | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` |
| the queue ended | `QUEUE_ENDED` (its text) | `2026-12-06T02:41:15Z` |
| the file `step_11.json` stands | (looked for here) | false |
| the file `STEP_11_ENDED` stands | (looked for here) | false |
| the file `scores_step_11.json` stands | (looked for here) | false |
| the file `cut.json` stands | (looked for here) | false |

### 7.6 The jobs of the queue, counted from its log

File: `harness/runs/queue.log` (one of the two files of 7.4 that gained lines after the freeze had taken their digests). Counted here from its lines; a job of a run is counted under its kind.

| job, as the log names it | started so many times |
|---|---|
| rules: search on eye 6006 | 1 |
| train of a run | 50 |
| the word 'trained out' at 2,000 steps | 1 |
| the word 'trained out' at 4,000 steps | 1 |
| thresholds of a run | 42 |
| the second scorer on the threshold fields | 1 |
| the two scorers on the threshold fields | 1 |
| the search of the rules against the two scorers | 1 |
| rules: the test eyes | 1 |
| test eyes of a run | 42 |
| the second scorer | 1 |
| the freeze | 1 |

Jobs started: 143. Jobs ended: 143, of which with another exit code than 0: 0.

### 7.7 The fixed texts and the file that fixes the reading, and their digests

The SHA-256 is taken here from the bytes of each file as it stands. Beside it: whether the digest file of the text names the same digest in its first line, the time that the digest file (for the reading: the file itself) gives for the fixing, and whether the freeze names the same digest (`freeze.json` -> `protocol_sha256`, `addenda_in_force`, `reading` -> `sha256`).

| file | SHA-256 (computed here) | its digest file names | fixed or written, by the file | the freeze names |
|---|---|---|---|---|
| `protocol/protocol.md` | `6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4` | the same | `2026-12-05T02:23:33Z` | the same |
| `protocol/addendum_1.md` | `be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e` | the same | `2026-12-05T04:02:22Z` | the same |
| `protocol/addendum_2.md` | `afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007` | the same | `2026-12-05T08:56:14Z` | the same |
| `harness/reading.sha256` | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` | - | `2026-12-05T21:05:08Z` | the same |

### 7.8 The command that printed the scores at 02:48 UTC

Files beside the experiment's folders: `report_printed_0248.txt` (what the command printed), `.started`, `.exit` and `.err`. Read here as text; the counts are computed here. `check_tables.py` holds every printed score against `harness/runs/scores.json` (`checks.json`).

| what | value |
|---|---|
| the first line of `.started` | `started 2026-12-06T02:48:06Z as report_printed_0248` |
| its second line | `ended 2026-12-06T02:51:05Z exit 0` |
| the text of `.exit` | `0` |
| bytes of `.err` (the error stream) | 0 |
| lines of `.txt` | 95 |
| rows for which it printed 'agree' for the two makings | 7 |
| rows whose printed word is the `word` of making 1 | 7 |

## 8. The differences that lie at an edge of a test

By amendment A26, point 7, a difference lies at an edge where one of these is at most 0.00001: a d_i and 0; a d_i and +b or -b; the mean and +m or -m; the mean (or minus the mean) less twice the standard deviation; b less the mean plus twice the standard deviation; b less the size of the mean plus twice the standard deviation. Computed here, in exact decimal arithmetic, from the d_i, the mean, the standard deviation, the margin and the bound that making 1 gives; `numbers.json` holds the least distance of every difference. No test is made and no word is read.

Differences held against the edges: 92 (the seven rows, both sets of runs). At an edge: 0.

The least distance of all: 0.000152 (row S3, `comparisons_at_2000_steps`, `R-Z.L.all`; d_i number 1 and +b; the d_i are numbered in the order of the seeds).

<!-- END OF THE TABLES FOR THE REPORT. What follows is not for the report. -->

## Annex. Not for the report: what making 1 holds beside the differences

**Every row has a word of the guard 'trained out'. Under such a word no key of a row holds a word of the reading, and the report gives no summary word of a row, only its differences as numbers (`COORDINATOR.md`, A26, points 14 and 18). The report therefore carries nothing of this annex.** It stands here because the order for these tables asks for it, so that whoever writes or checks the report can see what the making holds, and so that nothing of the making is left out. The truth values and words below are copied from `harness/runs/makings/making_1.json` under the making's own key names. None of them is a word of the reading, and none says what a word would have been: the guard gives the runs that they were read from no word.

### A.1 The keys of `extra` that the making fills from the differences

| row | key of `extra` | value, as the file holds it |
|---|---|---|
| S1 | `fails_in` | `[]` |
| S1 | `nothing_to_learn_in` | `[]` |
| S2 | `word_of_the_score` | `{"L": "counts", "U": "counts"}` |
| S2x | `counts_in` | `["U"]` |
| S2x | `within_in` | `[]` |
| S3 | `pass_earned_in` | `[]` |
| S3 | `shortcut` | `null` |
| S3 | `z_loss_not_told` | `true` |
| S4 | `depends_on_where_the_threshold_was_set` | `false` |
| S4 | `tubes_teach_more` | `false` |
| S4-K | `sign_against_2D-P_differs` | `[]` |
| S5 | `passes_on` | `["K2"]` |
| S5 | `stays_on` | `["P.lumen", "P.large", "P.capillary"]` |
| S5 | `sign_against_2D-P_differs` | `[]` |

### A.2 The outcome of every test of every difference

`null`: the difference has no bound, so the test is not made. The differences against 2D-P, those of R in its own family and the score without a threshold are read by no rule; their tests are the format's own (`reading/records/FORMAT.md`, 2.4).

`comparisons`:

| row | difference | `counts_at_plus_margin` | `counts_at_minus_margin` | `stays_at_or_below_bound` | `within_bound_of_0` | `not_decided` |
|---|---|---|---|---|---|---|
| S1 | `R-rule.L.all` | true | false | false | false | false |
| S1 | `R-rule.L.capillary` | false | false | false | false | true |
| S1 | `R-rule.U.all` | false | false | false | false | true |
| S1 | `R-rule.U.capillary` | false | false | true | false | false |
| S1 | `H-rule.L.all` | true | false | null | null | false |
| S1 | `H-rule.U.all` | true | false | null | null | false |
| S2 | `H-R.L.all` | true | false | false | false | false |
| S2 | `H-R.U.all` | true | false | false | false | false |
| S2 | `H-rule.L.all` | true | false | null | null | false |
| S2 | `H-rule.U.all` | true | false | null | null | false |
| S2x | `R-X.L.all` | false | false | false | false | true |
| S2x | `R-X.U.all` | true | false | false | false | false |
| S3 | `R-Z.L.all` | false | false | false | false | true |
| S3 | `R-Z.U.all` | true | false | false | false | false |
| S3 | `X-Z.L.all` | false | false | true | true | false |
| S3 | `X-Z.U.all` | false | false | false | false | true |
| S3 | `Z-X.e.L` | false | false | null | null | true |
| S3 | `Z-R.e.L` | true | false | null | null | false |
| S3 | `Z-X.e.U` | false | false | null | null | true |
| S3 | `Z-R.e.U` | true | false | null | null | false |
| S4 | `R-N.L.all` | false | false | true | false | true |
| S4 | `R-N.U.all` | true | false | false | false | false |
| S4 | `R-N.L.all.eye6006` | false | false | true | false | true |
| S4 | `R-N.U.all.eye6006` | false | false | true | true | false |
| S4 | `R-N.area_under_precision_recall.once` | false | false | true | false | true |
| S4-K | `R-N.K2` | false | false | false | false | true |
| S4-K | `R-N.K2.without_largest` | false | false | false | false | true |
| S4-K | `R-2D-V.K2` | true | false | null | null | false |
| S4-K | `R-2D-V.K2.without_largest` | true | false | null | null | false |
| S4-K | `R-2D-P.K2` | true | false | null | null | false |
| S4-K | `R-2D-P.K2.without_largest` | true | false | null | null | false |
| S5 | `R-2D-V.P.lumen` | false | false | true | true | false |
| S5 | `R-2D-V.P.large` | false | true | true | false | false |
| S5 | `R-2D-V.P.capillary` | false | true | true | false | false |
| S5 | `R-2D-V.K2` | true | false | false | false | false |
| S5 | `R-2D-V.K2.without_largest` | true | false | false | false | false |
| S5 | `R-2D-P.P.lumen` | false | true | true | false | false |
| S5 | `R-2D-P.P.large` | false | true | true | false | false |
| S5 | `R-2D-P.P.capillary` | false | true | true | false | false |
| S5 | `R-2D-P.K2` | true | false | false | false | false |
| S5 | `R-2D-P.K2.without_largest` | true | false | false | false | false |
| S5 | `R.own_family-2D-P.P.lumen` | false | false | true | true | false |
| S5 | `R.own_family-2D-P.P.large` | false | true | true | false | false |
| S5 | `R.own_family-2D-P.P.capillary` | false | false | true | true | false |
| S5 | `R.own_family-2D-P.K2` | true | false | false | false | false |
| S5 | `R.own_family-2D-P.K2.without_largest` | true | false | false | false | false |

`comparisons_at_2000_steps`:

| row | difference | `counts_at_plus_margin` | `counts_at_minus_margin` | `stays_at_or_below_bound` | `within_bound_of_0` | `not_decided` |
|---|---|---|---|---|---|---|
| S1 | `R-rule.L.all` | true | false | false | false | false |
| S1 | `R-rule.L.capillary` | false | false | false | false | true |
| S1 | `R-rule.U.all` | false | false | false | false | true |
| S1 | `R-rule.U.capillary` | false | false | true | false | false |
| S1 | `H-rule.L.all` | true | false | null | null | false |
| S1 | `H-rule.U.all` | true | false | null | null | false |
| S2 | `H-R.L.all` | true | false | false | false | false |
| S2 | `H-R.U.all` | true | false | false | false | false |
| S2 | `H-rule.L.all` | true | false | null | null | false |
| S2 | `H-rule.U.all` | true | false | null | null | false |
| S2x | `R-X.L.all` | false | false | false | false | true |
| S2x | `R-X.U.all` | true | false | false | false | false |
| S3 | `R-Z.L.all` | false | false | false | false | true |
| S3 | `R-Z.U.all` | true | false | false | false | false |
| S3 | `X-Z.L.all` | false | false | true | true | false |
| S3 | `X-Z.U.all` | false | false | true | true | false |
| S3 | `Z-X.e.L` | false | false | null | null | true |
| S3 | `Z-R.e.L` | true | false | null | null | false |
| S3 | `Z-X.e.U` | false | false | null | null | true |
| S3 | `Z-R.e.U` | true | false | null | null | false |
| S4 | `R-N.L.all` | false | false | true | false | true |
| S4 | `R-N.U.all` | false | false | false | false | true |
| S4 | `R-N.L.all.eye6006` | false | false | true | false | true |
| S4 | `R-N.U.all.eye6006` | false | false | false | false | true |
| S4 | `R-N.area_under_precision_recall.once` | false | false | true | false | true |
| S4-K | `R-N.K2` | false | false | false | false | true |
| S4-K | `R-N.K2.without_largest` | false | false | false | false | true |
| S4-K | `R-2D-V.K2` | false | false | null | null | true |
| S4-K | `R-2D-V.K2.without_largest` | false | false | null | null | true |
| S4-K | `R-2D-P.K2` | false | false | null | null | true |
| S4-K | `R-2D-P.K2.without_largest` | false | false | null | null | true |
| S5 | `R-2D-V.P.lumen` | false | false | true | true | false |
| S5 | `R-2D-V.P.large` | false | true | true | false | false |
| S5 | `R-2D-V.P.capillary` | false | true | true | false | false |
| S5 | `R-2D-V.K2` | false | false | false | false | true |
| S5 | `R-2D-V.K2.without_largest` | false | false | false | false | true |
| S5 | `R-2D-P.P.lumen` | false | true | true | false | false |
| S5 | `R-2D-P.P.large` | false | true | true | false | false |
| S5 | `R-2D-P.P.capillary` | false | true | true | false | false |
| S5 | `R-2D-P.K2` | false | false | false | false | true |
| S5 | `R-2D-P.K2.without_largest` | false | false | false | false | true |
| S5 | `R.own_family-2D-P.P.lumen` | false | false | true | true | false |
| S5 | `R.own_family-2D-P.P.large` | false | true | true | false | false |
| S5 | `R.own_family-2D-P.P.capillary` | false | false | true | true | false |
| S5 | `R.own_family-2D-P.K2` | false | false | false | false | true |
| S5 | `R.own_family-2D-P.K2.without_largest` | false | false | false | false | true |
