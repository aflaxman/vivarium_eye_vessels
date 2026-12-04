# Tables: does the sunburst matter for pre-training?

Written by `code/tt_tables.py` from the records in `runs/` on 2026-12-04 04:36:03 UTC. Addendum SHA-256 `1e0da2c662bc4d54fa1ca8c71c23854f82c9b4c69cce753756e4993e6ec36dc9`. 1 of 1 trainings have a record; 0 reference readings; 1 version(s) of the code among the records.

U: the engine as it is. S: the studied closing stage. B\*: the bound with a slack of 0.3, stopped at 40 rounds (under the slack the eye depends on the round at which the stage is stopped). Every network was trained on simulated pictures only, with no real label. Scored: the real VALIDATION parts alone. Reading 1: the threshold as the harness chooses it (on the simulated validation pictures, grid 0.05 to 0.95). Reading 2: the threshold with the best score on the real TRAINING part, on the wider grid. A star marks a threshold at the end of its grid. No number is formed across tests. A judgement is made by the rule of the addendum and by nothing else.

## Summary

| test | score, floor | U |  | reads | existing set of the same recipe |
|---|---|---|---|---|
| Giarratano, every visible vessel | Dice, 0.01 | 0.8434 (0.8434); reading 2: 0.8448 (0.8448) |  | not yet | - |

In a cell of a kind of trees: the mean of the training seeds (seed 0 / seed 1 / seed 2) in reading 1, then the same in reading 2. In a difference: the mean of the three per-seed differences (their standard deviation; the three), reading 1, then reading 2, then what the pair reads by the rule. In the last column: the trainings of the existing set that the grader stage's queue made (seeds 0 and 1 where there are two), scored on the same validation part.

## Giarratano, every visible vessel (Dice, 9 validation regions 22 to 30)

Set recipe: `g1_units_svc`. Floor of the rule: 0.01. The validation part of Giarratano is NOT clean for this project's pictures (the stroke of an 'all' label was fitted on regions 1 to 30); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.3713) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8434 | 0.8434 | - | 0.2 | 0.4310 |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.3713) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8448 | 0.8448 | - | 0.25 | 0.4235 |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|

By the rule (both readings, one direction): .

Label fraction of the training pictures of the set (the target the network is trained on): U 0.4492.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.

