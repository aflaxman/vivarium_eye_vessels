# Tables: does the sunburst matter for pre-training?

Written by `code/tt_tables.py` from the records in `runs/` on 2026-12-04 06:45:03 UTC. Addendum SHA-256 `ad88bacc21d9b0157e1af9f1728fd01f34d3cdf635624aa5701c2638c63fbe1b`. 9 of 12 trainings have a record; 0 reference readings; 1 version(s) of the code among the records.

U: the engine as it is. S: the studied closing stage. B\*: the bound with a slack of 0.3, stopped at 40 rounds (under the slack the eye depends on the round at which the stage is stopped). Every network was trained on simulated pictures only, with no real label. Scored: the real VALIDATION parts alone. Reading 1: the threshold as the harness chooses it (on the simulated validation pictures, grid 0.05 to 0.95). Reading 2: the threshold with the best score on the real TRAINING part, on the wider grid. A star marks a threshold at the end of its grid. No number is formed across tests. A judgement is made by the rule of the addendum and by nothing else.

## Summary

| test | score, floor | U | copy | shift | changed | copy minus U | shift minus U | reads | existing set of the same recipe |
|---|---|---|---|---|---|---|---|---|---|
| OCTA-500 3 mm, large vessels | Dice, 0.01 | 0.8214 (0.8143 / 0.8376 / 0.8123); reading 2: 0.8436 (0.8421 / 0.8554 / 0.8333) | 0.8214 (0.8143 / 0.8376 / 0.8123); reading 2: 0.8436 (0.8421 / 0.8554 / 0.8333) | 0.4912 (0.5022 / 0.4796 / 0.4918); reading 2: 0.5841 (0.5736 / 0.5529 / 0.6258) | - (- / - / -); reading 2: - (- / - / -) | +0.0000 (sd 0.0000; +0.0000 / +0.0000 / +0.0000); reading 2: +0.0000 (sd 0.0000; +0.0000 / +0.0000 / +0.0000): **nothing** | -0.3302 (sd 0.0245; -0.3121 / -0.3580 / -0.3205); reading 2: -0.2595 (sd 0.0482; -0.2685 / -0.3025 / -0.2074): **worse** | not yet | - |

In a cell of a kind of trees: the mean of the training seeds (seed 0 / seed 1 / seed 2) in reading 1, then the same in reading 2. In a difference: the mean of the three per-seed differences (their standard deviation; the three), reading 1, then reading 2, then what the pair reads by the rule. In the last column: the trainings of the existing set that the grader stage's queue made (seeds 0 and 1 where there are two), scored on the same validation part.

## OCTA-500 3 mm, large vessels (Dice, 10 validation eyes 10441 to 10450)

Set recipe: `g1lumen_units_inner`. Floor of the rule: 0.01. The validation eyes of OCTA-500 were not used to fit the renderer or a label rule of these sets.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0623) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8214 | 0.8143 | 0.8376 | 0.8123 | 0.0141 | 0.25 / 0.2 / 0.3 | 0.0768 / 0.0718 / 0.0744 |
| copy | `tbt_copy_g1lumen_units_inner` | 0.8214 | 0.8143 | 0.8376 | 0.8123 | 0.0141 | 0.25 / 0.2 / 0.3 | 0.0768 / 0.0718 / 0.0744 |
| shift | `tbt_shift_g1lumen_units_inner` | 0.4912 | 0.5022 | 0.4796 | 0.4918 | 0.0113 | 0.2 / 0.1 / 0.15 | 0.1562 / 0.1683 / 0.1605 |
| changed | `tbt_changed_g1lumen_units_inner` | - | - | - | - | - |  |  |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| copy minus U | +0.0000 | +0.0000 | +0.0000 | +0.0000 | 0.0000 | no | no | no | nothing |
| shift minus U | -0.3121 | -0.3580 | -0.3205 | -0.3302 | 0.0245 | yes | yes | yes | worse |

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0623) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8436 | 0.8421 | 0.8554 | 0.8333 | 0.0111 | 0.55 / 0.5 / 0.55 | 0.0652 / 0.0618 / 0.0638 |
| copy | `tbt_copy_g1lumen_units_inner` | 0.8436 | 0.8421 | 0.8554 | 0.8333 | 0.0111 | 0.55 / 0.5 / 0.55 | 0.0652 / 0.0618 / 0.0638 |
| shift | `tbt_shift_g1lumen_units_inner` | 0.5841 | 0.5736 | 0.5529 | 0.6258 | 0.0376 | 0.5 / 0.5 / 0.7 | 0.1153 / 0.1087 / 0.0692 |
| changed | `tbt_changed_g1lumen_units_inner` | - | - | - | - | - |  |  |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| copy minus U | +0.0000 | +0.0000 | +0.0000 | +0.0000 | 0.0000 | no | no | no | nothing |
| shift minus U | -0.2685 | -0.3025 | -0.2074 | -0.2595 | 0.0482 | yes | yes | yes | worse |

By the rule (both readings, one direction): copy minus U: **nothing**; shift minus U: **worse**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.0768, copy 0.0768, shift 0.0756, changed -.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.

