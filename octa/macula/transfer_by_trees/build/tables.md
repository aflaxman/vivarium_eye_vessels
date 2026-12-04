# Tables: does the sunburst matter for pre-training?

Written by `code/tt_tables.py` from the records in `runs/` on 2026-12-04 09:43:24 UTC. Addendum SHA-256 `8553805c0bfaf732efc46b0c9d70fe611b4aa35208bbe5167c84b187461880a3`. 36 of 36 trainings have a record; 7 reference readings; 1 version(s) of the code among the records.

U: the engine as it is. S: the studied closing stage. B\*: the bound with a slack of 0.3, stopped at 40 rounds (under the slack the eye depends on the round at which the stage is stopped). Every network was trained on simulated pictures only, with no real label. Scored: the real VALIDATION parts alone. Reading 1: the threshold as the harness chooses it (on the simulated validation pictures, grid 0.05 to 0.95). Reading 2: the threshold with the best score on the real TRAINING part, on the wider grid. A star marks a threshold at the end of its grid. No number is formed across tests. A judgement is made by the rule of the addendum and by nothing else.

## Summary

| test | score, floor | U | S | B\* | S minus U | B\* minus U | reads | existing set of the same recipe |
|---|---|---|---|---|---|---|---|---|
| OCTA-500 3 mm, large vessels | Dice, 0.01 | 0.8675 (0.8663 / 0.8664 / 0.8697); reading 2: 0.8701 (0.8712 / 0.8680 / 0.8713) | 0.8766 (0.8754 / 0.8775 / 0.8768); reading 2: 0.8762 (0.8750 / 0.8769 / 0.8768) | 0.8758 (0.8753 / 0.8769 / 0.8752); reading 2: 0.8765 (0.8764 / 0.8770 / 0.8760) | +0.0091 (sd 0.0020; +0.0091 / +0.0111 / +0.0071); reading 2: +0.0061 (sd 0.0026; +0.0038 / +0.0090 / +0.0055): **nothing** | +0.0083 (sd 0.0026; +0.0090 / +0.0104 / +0.0054); reading 2: +0.0063 (sd 0.0024; +0.0052 / +0.0091 / +0.0047): **nothing** | nothing | `g1lumen_units_inner`: 0.8737 / 0.8764; reading 2: 0.8737 / 0.8764 |
| Giarratano, every visible vessel | Dice, 0.01 | 0.8470 (0.8498 / 0.8474 / 0.8436); reading 2: 0.8536 (0.8537 / 0.8551 / 0.8520) | 0.8479 (0.8468 / 0.8484 / 0.8483); reading 2: 0.8487 (0.8493 / 0.8484 / 0.8483) | 0.8461 (0.8451 / 0.8473 / 0.8458); reading 2: 0.8494 (0.8487 / 0.8519 / 0.8475) | +0.0009 (sd 0.0039; -0.0030 / +0.0010 / +0.0047); reading 2: -0.0049 (sd 0.0016; -0.0044 / -0.0067 / -0.0037): **nothing** | -0.0009 (sd 0.0036; -0.0048 / -0.0001 / +0.0022); reading 2: -0.0042 (sd 0.0009; -0.0050 / -0.0032 / -0.0045): **nothing** | nothing | `g1_units_svc`: 0.8434 / 0.8419; reading 2: 0.8448 / 0.8457 |
| ROSE-1 superficial | Dice, 0.01 | 0.6642 (0.6663 / 0.6644 / 0.6620); reading 2: 0.6740 (0.6744 / 0.6735 / 0.6740) | 0.6677 (0.6674 / 0.6700 / 0.6658); reading 2: 0.6754 (0.6753 / 0.6767 / 0.6742) | 0.6659 (0.6657 / 0.6670 / 0.6649); reading 2: 0.6741 (0.6748 / 0.6749 / 0.6726) | +0.0035 (sd 0.0023; +0.0011 / +0.0056 / +0.0038); reading 2: +0.0015 (sd 0.0015; +0.0009 / +0.0032 / +0.0003): **nothing** | +0.0016 (sd 0.0019; -0.0006 / +0.0026 / +0.0029); reading 2: +0.0001 (sd 0.0014; +0.0004 / +0.0014 / -0.0014): **nothing** | nothing | `g1s_units_svc`: 0.6725; reading 2: 0.6743 |
| ROSE-1 deep | cl-F1 within 3 px, 0.066 | 0.5045 (0.3774 / 0.5663\* / 0.5698\*); reading 2: 0.5073 (0.3774 / 0.5628 / 0.5819) | 0.6008 (0.4762 / 0.6781\* / 0.6480\*); reading 2: 0.6052 (0.4762 / 0.6781 / 0.6612) | 0.5668 (0.3980 / 0.6482\* / 0.6541\*); reading 2: 0.5700 (0.3980 / 0.6533 / 0.6587) | +0.0963 (sd 0.0169; +0.0988 / +0.1118 / +0.0782); reading 2: +0.0978 (sd 0.0180; +0.0988 / +0.1153 / +0.0793): **better** | +0.0622 (sd 0.0361; +0.0206 / +0.0819 / +0.0843); reading 2: +0.0626 (sd 0.0371; +0.0206 / +0.0905 / +0.0768): **nothing** | S better | `g1_units_dvc`: 0.5817 / 0.6624\*; reading 2: 0.5817 / 0.6573 |

In a cell of a kind of trees: the mean of the training seeds (seed 0 / seed 1 / seed 2) in reading 1, then the same in reading 2. In a difference: the mean of the three per-seed differences (their standard deviation; the three), reading 1, then reading 2, then what the pair reads by the rule. In the last column: the trainings of the existing set that the grader stage's queue made (seeds 0 and 1 where there are two), scored on the same validation part.

EVERY number of Giarratano and of ROSE-1, in this table and in the tables below, is of a validation part that is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder; the stroke of an 'all' label on Giarratano's regions 1 to 30). These parts are clean for THIS comparison, because the three sets of a test share one renderer and one label rule. No number here is of a test part.

## OCTA-500 3 mm, large vessels (Dice, 10 validation eyes 10441 to 10450)

Set recipe: `g1lumen_units_inner`. Floor of the rule: 0.01. The validation eyes of OCTA-500 were not used to fit the renderer or a label rule of these sets.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0623) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8675 | 0.8663 | 0.8664 | 0.8697 | 0.0020 | 0.1 / 0.1 / 0.15 | 0.0661 / 0.0644 / 0.0643 |
| S | `tbt_S_g1lumen_units_inner` | 0.8766 | 0.8754 | 0.8775 | 0.8768 | 0.0011 | 0.35 / 0.35 / 0.35 | 0.0616 / 0.0613 / 0.0618 |
| B\* | `tbt_Bs_g1lumen_units_inner` | 0.8758 | 0.8753 | 0.8769 | 0.8752 | 0.0010 | 0.25 / 0.25 / 0.25 | 0.0635 / 0.0634 / 0.0641 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1lumen_units_inner` | 0.8750 | 0.8737 | 0.8764 | none | - | 0.5 / 0.5 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0091 | +0.0111 | +0.0071 | +0.0091 | 0.0020 | yes | yes | no | nothing |
| B\* minus U | +0.0090 | +0.0104 | +0.0054 | +0.0083 | 0.0026 | yes | yes | no | nothing |

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0623) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8701 | 0.8712 | 0.8680 | 0.8713 | 0.0019 | 0.4 / 0.3 / 0.45 | 0.0594 / 0.0593 / 0.0587 |
| S | `tbt_S_g1lumen_units_inner` | 0.8762 | 0.8750 | 0.8769 | 0.8768 | 0.0011 | 0.5 / 0.45 / 0.5 | 0.0595 / 0.0599 / 0.0598 |
| B\* | `tbt_Bs_g1lumen_units_inner` | 0.8765 | 0.8764 | 0.8770 | 0.8760 | 0.0005 | 0.5 / 0.5 / 0.5 | 0.0597 / 0.0595 / 0.0601 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1lumen_units_inner` | 0.8750 | 0.8737 | 0.8764 | none | - | 0.5 / 0.5 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0038 | +0.0090 | +0.0055 | +0.0061 | 0.0026 | yes | yes | no | nothing |
| B\* minus U | +0.0052 | +0.0091 | +0.0047 | +0.0063 | 0.0024 | yes | yes | no | nothing |

By the rule (both readings, one direction): S minus U: **nothing**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.0768, S 0.0727, B\* 0.0788.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set -0.0076 in reading 1 and -0.0049 in reading 2; near means within 2 floors (0.02) in reading 1: **near**.

## Giarratano, every visible vessel (Dice, 9 validation regions 22 to 30)

Set recipe: `g1_units_svc`. Floor of the rule: 0.01. The validation part of Giarratano is NOT clean for this project's pictures (the stroke of an 'all' label was fitted on regions 1 to 30); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.3713) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8470 | 0.8498 | 0.8474 | 0.8436 | 0.0031 | 0.2 / 0.1 / 0.1 | 0.4389 / 0.4471 / 0.4531 |
| S | `tbt_S_g1_units_svc` | 0.8479 | 0.8468 | 0.8484 | 0.8483 | 0.0009 | 0.15 / 0.25 / 0.25 | 0.4317 / 0.4146 / 0.4227 |
| B\* | `tbt_Bs_g1_units_svc` | 0.8461 | 0.8451 | 0.8473 | 0.8458 | 0.0011 | 0.15 / 0.1 / 0.2 | 0.4414 / 0.4404 / 0.4307 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_svc` | 0.8426 | 0.8434 | 0.8419 | none | - | 0.2 / 0.15 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | -0.0030 | +0.0010 | +0.0047 | +0.0009 | 0.0039 | no | no | no | nothing |
| B\* minus U | -0.0048 | -0.0001 | +0.0022 | -0.0009 | 0.0036 | no | no | no | nothing |

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.3713) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8536 | 0.8537 | 0.8551 | 0.8520 | 0.0015 | 0.35 / 0.3 / 0.25 | 0.4187 / 0.4121 / 0.4214 |
| S | `tbt_S_g1_units_svc` | 0.8487 | 0.8493 | 0.8484 | 0.8483 | 0.0005 | 0.2 / 0.25 / 0.25 | 0.4223 / 0.4146 / 0.4227 |
| B\* | `tbt_Bs_g1_units_svc` | 0.8494 | 0.8487 | 0.8519 | 0.8475 | 0.0023 | 0.25 / 0.2 / 0.25 | 0.4246 / 0.4192 / 0.4226 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_svc` | 0.8452 | 0.8448 | 0.8457 | none | - | 0.25 / 0.25 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | -0.0044 | -0.0067 | -0.0037 | -0.0049 | 0.0016 | yes | yes | no | nothing |
| B\* minus U | -0.0050 | -0.0032 | -0.0045 | -0.0042 | 0.0009 | yes | yes | no | nothing |

By the rule (both readings, one direction): S minus U: **nothing**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.4522, S 0.4445, B\* 0.4476.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set +0.0043 in reading 1 and +0.0084 in reading 2; near means within 2 floors (0.02) in reading 1: **near**.

## ROSE-1 superficial, thick vessels and thin lines (Dice, 5 validation images train_26 to train_30)

Set recipe: `g1s_units_svc`. Floor of the rule: 0.01. The validation part of ROSE-1 is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the training folder); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1899) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1s_units_svc` | 0.6642 | 0.6663 | 0.6644 | 0.6620 | 0.0022 | 0.5 / 0.5 / 0.5 | 0.1452 / 0.1427 / 0.1409 |
| S | `tbt_S_g1s_units_svc` | 0.6677 | 0.6674 | 0.6700 | 0.6658 | 0.0021 | 0.5 / 0.5 / 0.5 | 0.1462 / 0.1470 / 0.1450 |
| B\* | `tbt_Bs_g1s_units_svc` | 0.6659 | 0.6657 | 0.6670 | 0.6649 | 0.0010 | 0.5 / 0.5 / 0.5 | 0.1457 / 0.1452 / 0.1445 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1s_units_svc` | 0.6725 | 0.6725 | none | none | - | 0.25 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0011 | +0.0056 | +0.0038 | +0.0035 | 0.0023 | yes | yes | no | nothing |
| B\* minus U | -0.0006 | +0.0026 | +0.0029 | +0.0016 | 0.0019 | no | no | no | nothing |

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1899) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1s_units_svc` | 0.6740 | 0.6744 | 0.6735 | 0.6740 | 0.0004 | 0.25 / 0.25 / 0.2 | 0.1709 / 0.1695 / 0.1752 |
| S | `tbt_S_g1s_units_svc` | 0.6754 | 0.6753 | 0.6767 | 0.6742 | 0.0013 | 0.25 / 0.3 / 0.25 | 0.1729 / 0.1673 / 0.1712 |
| B\* | `tbt_Bs_g1s_units_svc` | 0.6741 | 0.6748 | 0.6749 | 0.6726 | 0.0013 | 0.25 / 0.25 / 0.25 | 0.1720 / 0.1725 / 0.1698 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1s_units_svc` | 0.6743 | 0.6743 | none | none | - | 0.2 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0009 | +0.0032 | +0.0003 | +0.0015 | 0.0015 | yes | no | no | nothing |
| B\* minus U | +0.0004 | +0.0014 | -0.0014 | +0.0001 | 0.0014 | no | no | no | nothing |

By the rule (both readings, one direction): S minus U: **nothing**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.1898, S 0.1789, B\* 0.1878.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set -0.0083 in reading 1 and -0.0003 in reading 2; near means within 2 floors (0.02) in reading 1: **near**.

## ROSE-1 deep, centre lines about the zone (cl-F1 within 3 px, 5 validation images train_26 to train_30)

Set recipe: `g1_units_dvc`. Floor of the rule: 0.066. The validation part of ROSE-1 is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the training folder); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0305) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_dvc` | 0.5045 | 0.3774 | 0.5663 | 0.5698 | 0.1101 | 0.75 / 0.95\* / 0.95\* | 0.0679 / 0.0258 / 0.0279 |
| S | `tbt_S_g1_units_dvc` | 0.6008 | 0.4762 | 0.6781 | 0.6480 | 0.1089 | 0.75 / 0.95\* / 0.95\* | 0.0588 / 0.0279 / 0.0324 |
| B\* | `tbt_Bs_g1_units_dvc` | 0.5668 | 0.3980 | 0.6482 | 0.6541 | 0.1462 | 0.75 / 0.95\* / 0.95\* | 0.0745 / 0.0306 / 0.0290 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_dvc` | 0.6221 | 0.5817 | 0.6624 | none | - | 0.85 / 0.95\* | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0988 | +0.1118 | +0.0782 | +0.0963 | 0.0169 | yes | yes | yes | better |
| B\* minus U | +0.0206 | +0.0819 | +0.0843 | +0.0622 | 0.0361 | yes | yes | no | nothing |

### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0305) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_dvc` | 0.5073 | 0.3774 | 0.5628 | 0.5819 | 0.1129 | 0.75 / 0.98 / 0.98 | 0.0679 / 0.0173 / 0.0176 |
| S | `tbt_S_g1_units_dvc` | 0.6052 | 0.4762 | 0.6781 | 0.6612 | 0.1120 | 0.75 / 0.95 / 0.98 | 0.0588 / 0.0279 / 0.0227 |
| B\* | `tbt_Bs_g1_units_dvc` | 0.5700 | 0.3980 | 0.6533 | 0.6587 | 0.1490 | 0.75 / 0.98 / 0.98 | 0.0745 / 0.0215 / 0.0207 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_dvc` | 0.6195 | 0.5817 | 0.6573 | none | - | 0.85 / 0.96 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0988 | +0.1153 | +0.0793 | +0.0978 | 0.0180 | yes | yes | yes | better |
| B\* minus U | +0.0206 | +0.0905 | +0.0768 | +0.0626 | 0.0371 | yes | yes | no | nothing |

By the rule (both readings, one direction): S minus U: **better**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.0410, S 0.0403, B\* 0.0413.
Networks whose output has a ceiling on the validation pictures: U seed 0, S seed 0, B\* seed 0. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set -0.1175 in reading 1 and -0.1121 in reading 2; near means within 2 floors (0.132) in reading 1: **near**.

## The pictures of the three sets beside real pictures (no training)

One superficial picture per eye and kind of trees (the first acquisition as it lies in the sets), 24 eyes, measured by `measure_picture` of the macula harness (`octa/macula/harness/mh_pictures.py`, unchanged). In a cell: mean +- SD between eyes. In a difference: mean +- SD of the 24 differences eye by eye. Real: the harness's own reference of ROSE-1 (the 30 scans of the training folder, which hold this project's training and validation parts and no test image; numbers only). These pictures are the sets' own (renderer of round 2, form 'all'), not the harness's instrument: the counts of bright lines hang on how bright a renderer shows a thin vessel, and neither renderer is fitted for that.

| quantity | real | U | S | B\* | S minus U, eye by eye | B\* minus U, eye by eye |
|---|---|---|---|---|---|---|
| bright lines at or above 0.50 of the plateau across the circle of 1.2 mm | 20.0 +- 4.1 (mean and SD of 30 scans) | 42.5 +- 5.5 (24 eyes) | 31.8 +- 5.8 (24 eyes) | 38.7 +- 5.6 (24 eyes) | -10.7 +- 5.2; lower in 22 of 24 eyes, higher in 1 | -3.8 +- 4.5; lower in 17 of 24 eyes, higher in 4 |
| the same across the circle of 0.8 mm | 15.2 +- 3.5 (mean and SD of 30 scans) | 23.1 +- 3.8 (24 eyes) | 18.1 +- 3.7 (24 eyes) | 21.6 +- 4.7 (24 eyes) | -5.0 +- 3.9; lower in 21 of 24 eyes, higher in 0 | -1.5 +- 4.6; lower in 17 of 24 eyes, higher in 7 |
| bright lines at or above 0.60 of the plateau across the circle of 1.2 mm | 14.9 +- 2.8 (mean and SD of 30 scans) | 30.2 +- 4.3 (24 eyes) | 21.0 +- 3.2 (24 eyes) | 27.1 +- 3.9 (24 eyes) | -9.2 +- 3.5; lower in 24 of 24 eyes, higher in 0 | -3.2 +- 2.8; lower in 21 of 24 eyes, higher in 2 |
| spokes among all crossings of the circle of 1.2 mm (the thin-twigs counter: straight over 200 um, within 20 degrees of the radius) | 4.0 +- 2.0 (mean and SD of 30 scans) | 12.4 +- 3.8 (24 eyes) | 7.6 +- 2.3 (24 eyes) | 11.1 +- 2.8 (24 eyes) | -4.8 +- 3.4; lower in 21 of 24 eyes, higher in 1 | -1.2 +- 3.2; lower in 14 of 24 eyes, higher in 6 |
| the same on the circle of 0.8 mm | 1.7 +- 1.3 (mean and SD of 30 scans) | 6.4 +- 2.6 (24 eyes) | 3.8 +- 2.1 (24 eyes) | 5.7 +- 2.8 (24 eyes) | -2.6 +- 2.6; lower in 19 of 24 eyes, higher in 4 | -0.8 +- 2.5; lower in 14 of 24 eyes, higher in 9 |
| straight radial lines among all crossings of the circle of 1.2 mm (the verification's counter: 3 um rms from a line over 150 um); a row the addendum does not name | 2.1 +- 1.6 (mean and SD of 30 scans) | 8.8 +- 2.8 (24 eyes) | 5.7 +- 2.0 (24 eyes) | 8.0 +- 2.9 (24 eyes) | -3.1 +- 2.8; lower in 19 of 24 eyes, higher in 2 | -0.8 +- 2.0; lower in 14 of 24 eyes, higher in 5 |
| vessels that stand out from the local bed on the circle of 1.2 mm (the thin-twigs counter) | 13.7 +- 2.9 (mean and SD of 30 scans) | 24.0 +- 5.5 (24 eyes) | 23.5 +- 4.5 (24 eyes) | 27.4 +- 3.9 (24 eyes) | -0.5 +- 7.5; lower in 10 of 24 eyes, higher in 13 | +3.4 +- 5.7; lower in 5 of 24 eyes, higher in 18 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (median; SD 0.035; 30 scans) | 0.414 +- 0.034 (24 eyes) | 0.415 +- 0.036 (24 eyes) | 0.411 +- 0.031 (24 eyes) | +0.001 +- 0.052; lower in 13 of 24 eyes, higher in 11 | -0.003 +- 0.029; lower in 14 of 24 eyes, higher in 10 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (median; SD 0.006; 30 scans) | 0.348 +- 0.090 (24 eyes) | 0.279 +- 0.096 (24 eyes) | 0.318 +- 0.096 (24 eyes) | -0.070 +- 0.045; lower in 23 of 24 eyes, higher in 1 | -0.030 +- 0.037; lower in 20 of 24 eyes, higher in 4 |
| share of the line in links at 14 mm/mm2 | 0.312 (median; SD 0.026; 25 scans) | 0.492 +- 0.032 (24 eyes) | 0.453 +- 0.028 (24 eyes) | 0.478 +- 0.028 (24 eyes) | -0.040 +- 0.034; lower in 20 of 24 eyes, higher in 4 | -0.014 +- 0.024; lower in 17 of 24 eyes, higher in 7 |
| length of line at 0.5 W (mm/mm2) | 7.6 (median; SD 1.3; 30 scans) | 9.4 +- 1.0 (24 eyes) | 8.3 +- 1.0 (24 eyes) | 9.1 +- 0.9 (24 eyes) | -1.1 +- 0.5; lower in 24 of 24 eyes, higher in 0 | -0.4 +- 0.3; lower in 20 of 24 eyes, higher in 4 |

