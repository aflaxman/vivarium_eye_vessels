# Tables: does the sunburst matter for pre-training?

Written by `code/tt_tables.py` from the records in `runs/` on 2026-12-04 09:43:22 UTC. Addendum SHA-256 `ec1684ddc4cb1eff0ccfc37ffe8019b8371f98e7067b0e57368ed2da4508602c`. 18 of 18 trainings have a record; 0 reference readings; 1 version(s) of the code among the records.

U: the engine as it is. S: the studied closing stage. B\*: the bound with a slack of 0.3, stopped at 40 rounds (under the slack the eye depends on the round at which the stage is stopped). Every network was trained on simulated pictures only, with no real label. Scored: the real VALIDATION parts alone. Reading 1: the threshold as the harness chooses it (on the simulated validation pictures, grid 0.05 to 0.95). Reading 2: the threshold with the best score on the real TRAINING part, on the wider grid. A star marks a threshold at the end of its grid. No number is formed across tests. A judgement is made by the rule of the addendum and by nothing else.

## Summary

| test | score, floor | U | S | B\* | S minus U | B\* minus U | reads | existing set of the same recipe |
|---|---|---|---|---|---|---|---|---|
| OCTA-500 3 mm, large vessels | Dice, 0.01 | 0.8000 (0.8000 / 0.8100 / 0.7900); reading 2: 0.8000 (0.8000 / 0.8100 / 0.7900) | 0.8250 (0.8200 / 0.8400 / 0.8150); reading 2: 0.8250 (0.8200 / 0.8400 / 0.8150) | 0.8250 (0.8200 / 0.8400 / 0.8150); reading 2: 0.8163 (0.7990 / 0.8400 / 0.8100) | +0.0250 (sd 0.0050; +0.0200 / +0.0300 / +0.0250); reading 2: +0.0250 (sd 0.0050; +0.0200 / +0.0300 / +0.0250): **better** | +0.0250 (sd 0.0050; +0.0200 / +0.0300 / +0.0250); reading 2: +0.0163 (sd 0.0158; -0.0010 / +0.0300 / +0.0200): **nothing** | S better | - |
| Giarratano, every visible vessel | Dice, 0.01 | 0.8000 (0.8000 / 0.8100 / 0.7900); reading 2: 0.8000 (0.8000 / 0.8100 / 0.7900) | 0.7750 (0.7800 / 0.7850 / 0.7600); reading 2: 0.7817 (0.7850 / 0.7900 / 0.7700) | 0.8050 (0.8040 / 0.8150 / 0.7960); reading 2: 0.8050 (0.8040 / 0.8150 / 0.7960) | -0.0250 (sd 0.0050; -0.0200 / -0.0250 / -0.0300); reading 2: -0.0183 (sd 0.0029; -0.0150 / -0.0200 / -0.0200): **worse** | +0.0050 (sd 0.0010; +0.0040 / +0.0050 / +0.0060); reading 2: +0.0050 (sd 0.0010; +0.0040 / +0.0050 / +0.0060): **nothing** | S worse | - |

In a cell of a kind of trees: the mean of the training seeds (seed 0 / seed 1 / seed 2) in reading 1, then the same in reading 2. In a difference: the mean of the three per-seed differences (their standard deviation; the three), reading 1, then reading 2, then what the pair reads by the rule. In the last column: the trainings of the existing set that the grader stage's queue made (seeds 0 and 1 where there are two), scored on the same validation part.

EVERY number of Giarratano and of ROSE-1, in this table and in the tables below, is of a validation part that is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder; the stroke of an 'all' label on Giarratano's regions 1 to 30). These parts are clean for THIS comparison, because the three sets of a test share one renderer and one label rule. No number here is of a test part.

## OCTA-500 3 mm, large vessels (Dice, 10 validation eyes 10441 to 10450)

Set recipe: `g1lumen_units_inner`. Floor of the rule: 0.01. The validation eyes of OCTA-500 were not used to fit the renderer or a label rule of these sets.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1000) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8000 | 0.8000 | 0.8100 | 0.7900 | 0.0100 | 0.5 / 0.5 / 0.5 | 0.1000 / 0.1000 / 0.1000 |
| S | `tbt_S_g1lumen_units_inner` | 0.8250 | 0.8200 | 0.8400 | 0.8150 | 0.0132 | 0.5 / 0.5 / 0.5 | 0.1000 / 0.1000 / 0.1000 |
| B\* | `tbt_Bs_g1lumen_units_inner` | 0.8250 | 0.8200 | 0.8400 | 0.8150 | 0.0132 | 0.5 / 0.5 / 0.5 | 0.1000 / 0.1000 / 0.1000 |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0200 | +0.0300 | +0.0250 | +0.0250 | 0.0050 | yes | yes | yes | better |
| B\* minus U | +0.0200 | +0.0300 | +0.0250 | +0.0250 | 0.0050 | yes | yes | yes | better |

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1000) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8000 | 0.8000 | 0.8100 | 0.7900 | 0.0100 | 0.4 / 0.4 / 0.4 | 0.1000 / 0.1000 / 0.1000 |
| S | `tbt_S_g1lumen_units_inner` | 0.8250 | 0.8200 | 0.8400 | 0.8150 | 0.0132 | 0.4 / 0.4 / 0.4 | 0.1000 / 0.1000 / 0.1000 |
| B\* | `tbt_Bs_g1lumen_units_inner` | 0.8163 | 0.7990 | 0.8400 | 0.8100 | 0.0212 | 0.4 / 0.4 / 0.4 | 0.1000 / 0.1000 / 0.1000 |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0200 | +0.0300 | +0.0250 | +0.0250 | 0.0050 | yes | yes | yes | better |
| B\* minus U | -0.0010 | +0.0300 | +0.0200 | +0.0163 | 0.0158 | no | yes | yes | nothing |

By the rule (both readings, one direction): S minus U: **better**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.1000, S 0.1000, B\* 0.1000.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.

## Giarratano, every visible vessel (Dice, 9 validation regions 22 to 30)

Set recipe: `g1_units_svc`. Floor of the rule: 0.01. The validation part of Giarratano is NOT clean for this project's pictures (the stroke of an 'all' label was fitted on regions 1 to 30); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1000) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8000 | 0.8000 | 0.8100 | 0.7900 | 0.0100 | 0.5 / 0.5 / 0.5 | 0.1000 / 0.1000 / 0.1000 |
| S | `tbt_S_g1_units_svc` | 0.7750 | 0.7800 | 0.7850 | 0.7600 | 0.0132 | 0.5 / 0.5 / 0.5 | 0.1000 / 0.1000 / 0.1000 |
| B\* | `tbt_Bs_g1_units_svc` | 0.8050 | 0.8040 | 0.8150 | 0.7960 | 0.0095 | 0.5 / 0.5 / 0.5 | 0.1000 / 0.1000 / 0.1000 |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | -0.0200 | -0.0250 | -0.0300 | -0.0250 | 0.0050 | yes | yes | yes | worse |
| B\* minus U | +0.0040 | +0.0050 | +0.0060 | +0.0050 | 0.0010 | yes | yes | no | nothing |

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1000) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8000 | 0.8000 | 0.8100 | 0.7900 | 0.0100 | 0.4 / 0.4 / 0.4 | 0.1000 / 0.1000 / 0.1000 |
| S | `tbt_S_g1_units_svc` | 0.7817 | 0.7850 | 0.7900 | 0.7700 | 0.0104 | 0.4 / 0.4 / 0.4 | 0.1000 / 0.1000 / 0.1000 |
| B\* | `tbt_Bs_g1_units_svc` | 0.8050 | 0.8040 | 0.8150 | 0.7960 | 0.0095 | 0.4 / 0.4 / 0.4 | 0.1000 / 0.1000 / 0.1000 |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | -0.0150 | -0.0200 | -0.0200 | -0.0183 | 0.0029 | yes | yes | yes | worse |
| B\* minus U | +0.0040 | +0.0050 | +0.0060 | +0.0050 | 0.0010 | yes | yes | no | nothing |

By the rule (both readings, one direction): S minus U: **worse**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.1000, S 0.1000, B\* 0.1000.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.

