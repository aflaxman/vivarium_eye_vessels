# E35, a wider network in the few-label test: tables

Written 2026-12-05 00:07:45 UTC by `code/lg_tables.py` (SHA-256 `eaae0ac0f91e4a89384cb42a3b9fbbaad64830eec985e05b0a1956f0fee7d39c`) from the records of `runs/` under the addendum `57f770944a18e30c2d8f92f94cb9c12a718804e15a4ca3db566fe05d07c2c927`. 163 of 163 cells have a record. Every word below is printed by the code from the rule of the addendum (section 4); a mark stands beside a word and decides nothing. Every sentence carries: five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters. four eyes stand in two of the six draws of the labelled images (26 different of 30): the draws are not quite independent. A point is 0.01 of Dice.

Cells made again that are not the earlier record: none. Cells with a ceiling: ['unet slow d0 scratch']. Cells with a loss that is not finite: none. Every S is its record's own mean: True.

## R6. Is training from scratch trained out at 0.002?

- `unet`: E, what twice the steps give: **AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176**; +0.0176; draws [0, 1, 2]; marks: OTHER WORD AT EACH RUN'S BEST THRESHOLD, THIN; Four times the steps were not run
- `unet_w32`: E, what twice the steps give: **AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243**; +0.0243; draws [0, 1, 2]; marks: THIN; Four times the steps were not run

## R1. The gain at one size, at 0.002 (the four starts of this project's kind against the same from-scratch runs: ONE finding)

- `unet`: G: **a gain over training from scratch at the same steps that twice the steps close**; +0.0243; half width 0.0062 (+0.0181 to +0.0305); draws [0, 1, 2, 3, 4, 5]; AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176
  - per draw [0.0218, 0.0188, 0.0225, 0.0206, 0.0349, 0.0272]; against scratch with twice the steps (draws [0, 1, 2]): +0.0035; the curves' gain against the same runs (printed, no second finding): +0.0194
- `unet_w32`: G: **gain**; +0.0357; half width 0.0033 (+0.0324 to +0.0389); draws [0, 1, 2, 3, 4, 5]; AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243
  - per draw [0.0375, 0.0324, 0.0386, 0.0393, 0.0325, 0.0338]; against scratch with twice the steps (draws [0, 1, 2]): +0.0119; the curves' gain against the same runs (printed, no second finding): +0.0335

## R2. Q1: the gain of the wider network minus the gain of the small one

- DD: **the gain changes with the size, and so does what twice the steps give training from scratch: not told apart**; +0.0113; half width 0.0083 (+0.0030 to +0.0196); draws [0, 1, 2, 3, 4, 5]; marks: OTHER WORD AT EACH RUN'S BEST THRESHOLD
  - per draw [0.0157, 0.0136, 0.016, 0.0186, -0.0025, 0.0066]; E(wider) - E(small) +0.0067
  - draws 0 to 2 alone: +0.0151, half width 0.0033
  - draws 3 to 5 alone (the labelled images no experiment has used): +0.0076, half width 0.0263
  - each start by itself (agreeing counts are not confirmations): U_s0 +0.0112, U_s1 +0.0124, N_s0 +0.0111, N_s1 +0.0107
  - each initialisation by itself (agreeing counts are not confirmations): scratch +0.0120, scratch_b +0.0107
  - DD at 0.0003 on draws 0 to 2 (no word): -0.0079, half width 0.0138; AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003

## R3. Two draws of one set after labels (the second draw's two trainings minus the first draw's two)

- project, unet, fast, draws 0 to 2: **no difference shown between the draws**; +0.0007; half width 0.0018 (-0.0011 to +0.0025); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0009, 0.0022]
- project, unet, fast, draws 0 to 5: **no difference shown between the draws**; +0.0003; half width 0.0010 (-0.0006 to +0.0013); draws [0, 1, 2, 3, 4, 5]; resolves 0.0100; seed by seed [-0.0009, 0.0015]
- project, unet, slow, draws 0 to 2: **no difference shown between the draws**; +0.0005; half width 0.0012 (-0.0007 to +0.0017); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0005, 0.0015]
- project, unet_w32, fast, draws 0 to 2: **no difference shown between the draws**; -0.0011; half width 0.0012 (-0.0023 to +0.0000); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0012, -0.0011]
- project, unet_w32, fast, draws 0 to 5: **no difference shown between the draws**; -0.0005; half width 0.0008 (-0.0013 to +0.0003); draws [0, 1, 2, 3, 4, 5]; resolves 0.0100; seed by seed [-0.0009, -0.0001]
- project, unet_w32, slow, draws 0 to 2: **no difference shown between the draws**; -0.0026; half width 0.0053 (-0.0078 to +0.0027); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0034, -0.0018]
- curves, unet, fast, draws 0 to 2: **no difference shown between the draws**; -0.0005; half width 0.0015 (-0.0020 to +0.0011); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0001, -0.0009]
- curves, unet, slow, draws 0 to 2: **no difference shown between the draws**; -0.0020; half width 0.0016 (-0.0036 to -0.0004); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0, -0.0039]
- curves, unet_w32, fast, draws 0 to 2: **no difference shown between the draws**; +0.0006; half width 0.0014 (-0.0008 to +0.0021); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0004, 0.0017]
- curves, unet_w32, slow, draws 0 to 2: **no difference shown between the draws**; +0.0012; half width 0.0021 (-0.0009 to +0.0033); draws [0, 1, 2]; resolves 0.0100; seed by seed [-0.0009, 0.0032]

## R4. Q2: this project's pictures against random curves (one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270)

- `unet`, fast: D: **no difference shown between the kinds at that rate**; +0.0017; half width 0.0040; draws [0, 1, 2]; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270; resolves 0.0100
  - set means {U 0.8984, N 0.8991, C1 0.8973, C2 0.8968}; inside a kind: w_P +0.0007, w_C -0.0005; across: U minus C1 +0.0011, U minus C2 +0.0016, N minus C1 +0.0018, N minus C2 +0.0022; seed 0 alone +0.0031, seed 1 alone +0.0002; conditions (1) holds, (2) holds, (3) fails, (4) fails, (5) holds
- `unet`, slow: D: **the kinds differ at that rate (this project's above)**; +0.0175; half width 0.0039; draws [0, 1, 2]; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270
  - set means {U 0.8942, N 0.8947, C1 0.8779, C2 0.8759}; inside a kind: w_P +0.0005, w_C -0.0020; across: U minus C1 +0.0163, U minus C2 +0.0183, N minus C1 +0.0168, N minus C2 +0.0188; seed 0 alone +0.0178, seed 1 alone +0.0173; conditions (1) holds, (2) holds, (3) holds, (4) holds, (5) holds
- `unet`, after five labels: **it depends on the rate** (D +0.0017 at 0.002, +0.0175 at 0.0003)
- `unet_w32`, fast: D: **no difference shown between the kinds at that rate**; +0.0026; half width 0.0034; draws [0, 1, 2]; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270; resolves 0.0100
  - set means {U 0.9025, N 0.9014, C1 0.8990, C2 0.8997}; inside a kind: w_P -0.0011, w_C +0.0006; across: U minus C1 +0.0035, U minus C2 +0.0028, N minus C1 +0.0023, N minus C2 +0.0017; seed 0 alone +0.0022, seed 1 alone +0.0030; conditions (1) holds, (2) holds, (3) fails, (4) fails, (5) holds
- `unet_w32`, slow: D: **the kinds differ at that rate (this project's above)**; +0.0169; half width 0.0035; draws [0, 1, 2]; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270
  - set means {U 0.8998, N 0.8972, C1 0.8810, C2 0.8822}; inside a kind: w_P -0.0026, w_C +0.0012; across: U minus C1 +0.0188, U minus C2 +0.0176, N minus C1 +0.0162, N minus C2 +0.0150; seed 0 alone +0.0156, seed 1 alone +0.0182; conditions (1) holds, (2) holds, (3) holds, (4) holds, (5) holds
- `unet_w32`, after five labels: **it depends on the rate** (D +0.0026 at 0.002, +0.0169 at 0.0003)
- D(wider) - D(small), fast: **no change of the difference between the kinds shown with the wider network at that rate**; +0.0009; half width 0.0008 (+0.0001 to +0.0017); draws [0, 1, 2]; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270; resolves 0.0100
- D(wider) - D(small), slow: **no change of the difference between the kinds shown with the wider network at that rate**; -0.0007; half width 0.0009 (-0.0016 to +0.0002); draws [0, 1, 2]; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270; resolves 0.0100

## R5. No label (the same recipe at both sizes, 2,000 steps on 87 pictures, not tuned to the size)

- `unet`: **stands apart from random curves with no label at that size**; lowest of this project's four minus highest of the curves' four: +0.2623 at their own thresholds, +0.2374 at the threshold from the 140 training eyes; own threshold: U_s0 0.8663, U_s1 0.8664, N_s0 0.8714, N_s1 0.8715, C1_s0 0.6040, C1_s1 0.5873, C2_s0 0.5720, C2_s1 0.5685; from the training eyes: U_s0 0.8712, U_s1 0.8680, N_s0 0.8730, N_s1 0.8739, C1_s0 0.6306, C1_s1 0.6139, C2_s0 0.5995, C2_s1 0.5936
- `unet_w32`: **stands apart from random curves with no label at that size**; lowest of this project's four minus highest of the curves' four: +0.2822 at their own thresholds, +0.2605 at the threshold from the 140 training eyes; own threshold: U_s0 0.8677, U_s1 0.8692, N_s0 0.8706, N_s1 0.8727, C1_s0 0.5855, C1_s1 0.5849, C2_s0 0.5604, C2_s1 0.5645; from the training eyes: U_s0 0.8692, U_s1 0.8731, N_s0 0.8714, N_s1 0.8740, C1_s0 0.6088, C1_s1 0.6035, C2_s0 0.5846, C2_s1 0.5852
- wider minus small, this project's four starts: **no change with size shown with no label**; +0.0012 (half width 0.0024) at their own thresholds, +0.0005 (half width 0.0052) at the threshold from the training eyes

## What two initialisations, and two seeds of a pre-training, lie apart (root mean square over the draws)

- unet_w32, fast, scratch against scratch_b: 0.0116 over 6 draws (mean -0.0026)
- unet_w32, slow, scratch against scratch_b: 0.0035 over 3 draws (mean +0.0000)
- unet, fast, scratch against scratch_b: 0.0084 over 6 draws (mean -0.0013)
- unet, slow, scratch against scratch_b: 0.0072 over 3 draws (mean -0.0047)
- unet_w32, fast, U_s0 against U_s1: 0.0026 over 6 draws (mean -0.0020)
- unet_w32, fast, N_s0 against N_s1: 0.0032 over 6 draws (mean -0.0028)
- unet_w32, fast, C1_s0 against C1_s1: 0.0007 over 3 draws (mean +0.0003)
- unet_w32, fast, C2_s0 against C2_s1: 0.0020 over 3 draws (mean -0.0018)
- unet_w32, slow, U_s0 against U_s1: 0.0009 over 3 draws (mean -0.0005)
- unet_w32, slow, N_s0 against N_s1: 0.0022 over 3 draws (mean -0.0021)
- unet_w32, slow, C1_s0 against C1_s1: 0.0033 over 3 draws (mean +0.0033)
- unet_w32, slow, C2_s0 against C2_s1: 0.0010 over 3 draws (mean -0.0007)
- unet, fast, U_s0 against U_s1: 0.0017 over 6 draws (mean -0.0008)
- unet, fast, N_s0 against N_s1: 0.0034 over 6 draws (mean -0.0032)
- unet, fast, C1_s0 against C1_s1: 0.0050 over 3 draws (mean -0.0050)
- unet, fast, C2_s0 against C2_s1: 0.0042 over 3 draws (mean -0.0041)
- unet, slow, U_s0 against U_s1: 0.0026 over 3 draws (mean -0.0016)
- unet, slow, N_s0 against N_s1: 0.0051 over 3 draws (mean -0.0037)
- unet, slow, C1_s0 against C1_s1: 0.0051 over 3 draws (mean -0.0051)
- unet, slow, C2_s0 against C2_s1: 0.0016 over 3 draws (mean -0.0012)

## Every cell

| network | variant | start | draw | S | threshold | S, wider grid | best threshold | lost to the rule | end loss | labelled share (5) | marked share (5) | marked share (val) | ceiling | made again |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| unet | fast | scratch | 0 | 0.8864 | 0.5 | 0.8864 | 0.3 | 0.0033 | 0.260 | 0.0605 | 0.0584 | 0.0578 | no | made again: equal |
| unet | fast | scratch_as_file | 0 | 0.8864 | 0.5 | 0.8864 | 0.3 | 0.0033 | 0.260 | 0.0605 | 0.0584 | 0.0578 | no | new |
| unet_w32 | fast | scratch | 0 | 0.8613 | 0.45 | 0.8613 | 0.21 | 0.0038 | 0.251 | 0.0605 | 0.0579 | 0.0577 | no | new |
| unet_w32 | fast | scratch_b | 0 | 0.8700 | 0.5 | 0.8700 | 0.39 | 0.0018 | 0.248 | 0.0605 | 0.0587 | 0.0590 | no | new |
| unet | fast | scratch_b | 0 | 0.8708 | 0.5 | 0.8708 | 0.34 | 0.0019 | 0.244 | 0.0605 | 0.0584 | 0.0582 | no | new |
| unet_w32 | fast | U_s0 | 0 | 0.9021 | 0.5 | 0.9021 | 0.29 | 0.0026 | 0.180 | 0.0605 | 0.0586 | 0.0586 | no | new |
| unet | fast | U_s0 | 0 | 0.9001 | 0.45 | 0.9001 | 0.27 | 0.0024 | 0.186 | 0.0605 | 0.0580 | 0.0584 | no | made again: equal |
| unet_w32 | fast | U_s1 | 0 | 0.9049 | 0.5 | 0.9049 | 0.27 | 0.0023 | 0.179 | 0.0605 | 0.0582 | 0.0583 | no | new |
| unet | fast | U_s1 | 0 | 0.8993 | 0.4 | 0.8993 | 0.16 | 0.0039 | 0.183 | 0.0605 | 0.0576 | 0.0576 | no | made again: equal |
| unet_w32 | fast | N_s0 | 0 | 0.9011 | 0.5 | 0.9011 | 0.33 | 0.0014 | 0.184 | 0.0605 | 0.0588 | 0.0589 | no | new |
| unet | fast | N_s0 | 0 | 0.8999 | 0.4 | 0.8999 | 0.19 | 0.0020 | 0.182 | 0.0605 | 0.0586 | 0.0591 | no | made again: equal |
| unet_w32 | fast | N_s1 | 0 | 0.9044 | 0.5 | 0.9044 | 0.27 | 0.0028 | 0.178 | 0.0605 | 0.0585 | 0.0587 | no | new |
| unet | fast | N_s1 | 0 | 0.9022 | 0.35 | 0.9022 | 0.21 | 0.0019 | 0.183 | 0.0605 | 0.0587 | 0.0591 | no | made again: equal |
| unet_w32 | fast | C1_s0 | 0 | 0.8993 | 0.5 | 0.8993 | 0.38 | 0.0011 | 0.196 | 0.0605 | 0.0594 | 0.0596 | no | new |
| unet | fast | C1_s0 | 0 | 0.8951 | 0.5 | 0.8951 | 0.36 | 0.0011 | 0.201 | 0.0605 | 0.0596 | 0.0600 | no | made again: equal |
| unet_w32 | fast | C1_s1 | 0 | 0.8995 | 0.5 | 0.8995 | 0.32 | 0.0009 | 0.193 | 0.0605 | 0.0596 | 0.0597 | no | new |
| unet | fast | C1_s1 | 0 | 0.9012 | 0.5 | 0.9012 | 0.38 | 0.0007 | 0.194 | 0.0605 | 0.0590 | 0.0600 | no | made again: equal |
| unet_w32 | fast | C2_s0 | 0 | 0.8998 | 0.5 | 0.8998 | 0.38 | 0.0008 | 0.194 | 0.0605 | 0.0595 | 0.0596 | no | new |
| unet | fast | C2_s0 | 0 | 0.8950 | 0.5 | 0.8950 | 0.32 | 0.0021 | 0.201 | 0.0605 | 0.0591 | 0.0596 | no | new |
| unet_w32 | fast | C2_s1 | 0 | 0.9011 | 0.5 | 0.9011 | 0.37 | 0.0012 | 0.190 | 0.0605 | 0.0599 | 0.0600 | no | new |
| unet | fast | C2_s1 | 0 | 0.8999 | 0.5 | 0.8999 | 0.46 | 0.0003 | 0.195 | 0.0605 | 0.0597 | 0.0605 | no | new |
| unet_w32 | fast | scratch | 1 | 0.8796 | 0.5 | 0.8796 | 0.49 | 0.0001 | 0.214 | 0.0685 | 0.0676 | 0.0621 | no | new |
| unet | fast | scratch | 1 | 0.8780 | 0.5 | 0.8780 | 0.45 | 0.0005 | 0.229 | 0.0685 | 0.0652 | 0.0607 | no | made again: equal |
| unet_w32 | fast | scratch_b | 1 | 0.8641 | 0.5 | 0.8641 | 0.41 | 0.0008 | 0.242 | 0.0685 | 0.0655 | 0.0611 | no | new |
| unet | fast | scratch_b | 1 | 0.8867 | 0.5 | 0.8867 | 0.48 | 0.0002 | 0.213 | 0.0685 | 0.0674 | 0.0615 | no | new |
| unet_w32 | fast | U_s0 | 1 | 0.9048 | 0.5 | 0.9048 | 0.42 | 0.0006 | 0.175 | 0.0685 | 0.0662 | 0.0614 | no | new |
| unet | fast | U_s0 | 1 | 0.9011 | 0.4 | 0.9011 | 0.38 | 0.0002 | 0.176 | 0.0685 | 0.0663 | 0.0604 | no | made again: equal |
| unet_w32 | fast | U_s1 | 1 | 0.9047 | 0.5 | 0.9047 | 0.44 | 0.0010 | 0.171 | 0.0685 | 0.0658 | 0.0605 | no | new |
| unet | fast | U_s1 | 1 | 0.9004 | 0.3 | 0.9004 | 0.18 | 0.0011 | 0.177 | 0.0685 | 0.0650 | 0.0599 | no | made again: equal |
| unet_w32 | fast | N_s0 | 1 | 0.9031 | 0.5 | 0.9031 | 0.55 | 0.0005 | 0.176 | 0.0685 | 0.0671 | 0.0621 | no | new |
| unet | fast | N_s0 | 1 | 0.9006 | 0.45 | 0.9006 | 0.32 | 0.0012 | 0.174 | 0.0685 | 0.0660 | 0.0604 | no | made again: equal |
| unet_w32 | fast | N_s1 | 1 | 0.9043 | 0.5 | 0.9043 | 0.39 | 0.0011 | 0.169 | 0.0685 | 0.0658 | 0.0604 | no | new |
| unet | fast | N_s1 | 1 | 0.9025 | 0.4 | 0.9025 | 0.28 | 0.0007 | 0.174 | 0.0685 | 0.0656 | 0.0602 | no | made again: equal |
| unet_w32 | fast | C1_s0 | 1 | 0.9008 | 0.5 | 0.9008 | 0.49 | 0.0002 | 0.183 | 0.0685 | 0.0662 | 0.0625 | no | new |
| unet | fast | C1_s0 | 1 | 0.8968 | 0.5 | 0.8968 | 0.53 | 0.0002 | 0.188 | 0.0685 | 0.0669 | 0.0626 | no | made again: equal |
| unet_w32 | fast | C1_s1 | 1 | 0.8996 | 0.5 | 0.8996 | 0.53 | 0.0002 | 0.184 | 0.0685 | 0.0667 | 0.0627 | no | new |
| unet | fast | C1_s1 | 1 | 0.9012 | 0.5 | 0.9012 | 0.56 | 0.0002 | 0.184 | 0.0685 | 0.0667 | 0.0627 | no | made again: equal |
| unet_w32 | fast | C2_s0 | 1 | 0.9005 | 0.5 | 0.9005 | 0.58 | 0.0006 | 0.185 | 0.0685 | 0.0663 | 0.0625 | no | new |
| unet | fast | C2_s0 | 1 | 0.8960 | 0.5 | 0.8960 | 0.49 | 0.0002 | 0.191 | 0.0685 | 0.0667 | 0.0627 | no | new |
| unet_w32 | fast | C2_s1 | 1 | 0.9017 | 0.5 | 0.9017 | 0.58 | 0.0004 | 0.180 | 0.0685 | 0.0676 | 0.0631 | no | new |
| unet | fast | C2_s1 | 1 | 0.9001 | 0.5 | 0.9001 | 0.56 | 0.0001 | 0.186 | 0.0685 | 0.0671 | 0.0633 | no | new |
| unet_w32 | fast | scratch | 2 | 0.8563 | 0.5 | 0.8563 | 0.27 | 0.0040 | 0.261 | 0.0674 | 0.0638 | 0.0584 | no | new |
| unet | fast | scratch | 2 | 0.8686 | 0.5 | 0.8686 | 0.42 | 0.0010 | 0.269 | 0.0674 | 0.0659 | 0.0596 | no | made again: equal |
| unet_w32 | fast | scratch_b | 2 | 0.8637 | 0.45 | 0.8637 | 0.21 | 0.0055 | 0.242 | 0.0674 | 0.0625 | 0.0574 | no | new |
| unet | fast | scratch_b | 2 | 0.8759 | 0.45 | 0.8759 | 0.25 | 0.0025 | 0.249 | 0.0674 | 0.0644 | 0.0587 | no | new |
| unet_w32 | fast | U_s0 | 2 | 0.8983 | 0.45 | 0.8983 | 0.21 | 0.0041 | 0.188 | 0.0674 | 0.0646 | 0.0578 | no | new |
| unet | fast | U_s0 | 2 | 0.8939 | 0.3 | 0.8939 | 0.12 | 0.0051 | 0.191 | 0.0674 | 0.0652 | 0.0577 | no | made again: equal |
| unet_w32 | fast | U_s1 | 2 | 0.9004 | 0.4 | 0.9004 | 0.15 | 0.0047 | 0.181 | 0.0674 | 0.0647 | 0.0575 | no | new |
| unet | fast | U_s1 | 2 | 0.8958 | 0.35 | 0.8958 | 0.16 | 0.0057 | 0.188 | 0.0674 | 0.0649 | 0.0578 | no | made again: equal |
| unet_w32 | fast | N_s0 | 2 | 0.8974 | 0.45 | 0.8974 | 0.22 | 0.0042 | 0.188 | 0.0674 | 0.0651 | 0.0579 | no | new |
| unet | fast | N_s0 | 2 | 0.8921 | 0.3 | 0.8921 | 0.11 | 0.0050 | 0.185 | 0.0674 | 0.0653 | 0.0574 | no | made again: equal |
| unet_w32 | fast | N_s1 | 2 | 0.8980 | 0.45 | 0.8980 | 0.18 | 0.0064 | 0.179 | 0.0674 | 0.0648 | 0.0571 | no | new |
| unet | fast | N_s1 | 2 | 0.8974 | 0.35 | 0.8974 | 0.14 | 0.0055 | 0.183 | 0.0674 | 0.0648 | 0.0576 | no | made again: equal |
| unet_w32 | fast | C1_s0 | 2 | 0.8974 | 0.5 | 0.8974 | 0.3 | 0.0022 | 0.196 | 0.0674 | 0.0662 | 0.0595 | no | new |
| unet | fast | C1_s0 | 2 | 0.8926 | 0.5 | 0.8926 | 0.35 | 0.0017 | 0.203 | 0.0674 | 0.0667 | 0.0594 | no | made again: equal |
| unet_w32 | fast | C1_s1 | 2 | 0.8976 | 0.5 | 0.8976 | 0.41 | 0.0006 | 0.196 | 0.0674 | 0.0671 | 0.0599 | no | new |
| unet | fast | C1_s1 | 2 | 0.8970 | 0.5 | 0.8970 | 0.28 | 0.0032 | 0.197 | 0.0674 | 0.0653 | 0.0584 | no | made again: equal |
| unet_w32 | fast | C2_s0 | 2 | 0.8959 | 0.5 | 0.8959 | 0.3 | 0.0020 | 0.198 | 0.0674 | 0.0661 | 0.0593 | no | new |
| unet | fast | C2_s0 | 2 | 0.8934 | 0.5 | 0.8934 | 0.37 | 0.0018 | 0.201 | 0.0674 | 0.0660 | 0.0592 | no | new |
| unet_w32 | fast | C2_s1 | 2 | 0.8990 | 0.5 | 0.8990 | 0.38 | 0.0012 | 0.193 | 0.0674 | 0.0669 | 0.0598 | no | new |
| unet | fast | C2_s1 | 2 | 0.8967 | 0.5 | 0.8967 | 0.36 | 0.0014 | 0.197 | 0.0674 | 0.0665 | 0.0597 | no | new |
| unet_w32 | fastlong | scratch | 0 | 0.8864 | 0.5 | 0.8864 | 0.25 | 0.0039 | 0.190 | 0.0605 | 0.0577 | 0.0576 | no | new |
| unet | fastlong | scratch | 0 | 0.8964 | 0.5 | 0.8964 | 0.21 | 0.0052 | 0.177 | 0.0605 | 0.0573 | 0.0574 | no | new |
| unet_w32 | fastlong | scratch | 1 | 0.8971 | 0.5 | 0.8971 | 0.39 | 0.0007 | 0.190 | 0.0685 | 0.0680 | 0.0609 | no | new |
| unet | fastlong | scratch | 1 | 0.8988 | 0.5 | 0.8988 | 0.35 | 0.0014 | 0.193 | 0.0685 | 0.0671 | 0.0601 | no | new |
| unet_w32 | fastlong | scratch | 2 | 0.8866 | 0.4 | 0.8866 | 0.19 | 0.0032 | 0.188 | 0.0674 | 0.0646 | 0.0585 | no | new |
| unet | fastlong | scratch | 2 | 0.8907 | 0.5 | 0.8907 | 0.23 | 0.0056 | 0.185 | 0.0674 | 0.0651 | 0.0578 | no | new |
| unet_w32 | fast | scratch | 3 | 0.8633 | 0.5 | 0.8633 | 0.51 | 0.0001 | 0.243 | 0.0687 | 0.0669 | 0.0628 | no | new |
| unet | fast | scratch | 3 | 0.8797 | 0.5 | 0.8797 | 0.47 | 0.0002 | 0.216 | 0.0687 | 0.0666 | 0.0624 | no | new |
| unet_w32 | fast | scratch_b | 3 | 0.8687 | 0.5 | 0.8687 | 0.38 | 0.0011 | 0.216 | 0.0687 | 0.0663 | 0.0611 | no | new |
| unet | fast | scratch_b | 3 | 0.8840 | 0.5 | 0.8840 | 0.49 | 0.0001 | 0.205 | 0.0687 | 0.0675 | 0.0627 | no | new |
| unet_w32 | fast | U_s0 | 3 | 0.9037 | 0.5 | 0.9037 | 0.57 | 0.0005 | 0.171 | 0.0687 | 0.0669 | 0.0628 | no | new |
| unet | fast | U_s0 | 3 | 0.9025 | 0.4 | 0.9025 | 0.39 | 0.0001 | 0.172 | 0.0687 | 0.0661 | 0.0614 | no | new |
| unet_w32 | fast | U_s1 | 3 | 0.9069 | 0.5 | 0.9069 | 0.43 | 0.0001 | 0.168 | 0.0687 | 0.0658 | 0.0615 | no | new |
| unet | fast | U_s1 | 3 | 0.9035 | 0.4 | 0.9035 | 0.36 | 0.0002 | 0.173 | 0.0687 | 0.0657 | 0.0615 | no | new |
| unet_w32 | fast | N_s0 | 3 | 0.9028 | 0.5 | 0.9028 | 0.59 | 0.0006 | 0.170 | 0.0687 | 0.0670 | 0.0627 | no | new |
| unet | fast | N_s0 | 3 | 0.9000 | 0.5 | 0.9000 | 0.36 | 0.0007 | 0.168 | 0.0687 | 0.0655 | 0.0606 | no | new |
| unet_w32 | fast | N_s1 | 3 | 0.9077 | 0.5 | 0.9077 | 0.47 | 0.0001 | 0.165 | 0.0687 | 0.0661 | 0.0618 | no | new |
| unet | fast | N_s1 | 3 | 0.9039 | 0.4 | 0.9039 | 0.33 | 0.0008 | 0.168 | 0.0687 | 0.0651 | 0.0608 | no | new |
| unet_w32 | fast | scratch | 4 | 0.8762 | 0.5 | 0.8762 | 0.47 | 0.0005 | 0.215 | 0.0716 | 0.0678 | 0.0617 | no | new |
| unet | fast | scratch | 4 | 0.8676 | 0.5 | 0.8676 | 0.46 | 0.0002 | 0.240 | 0.0716 | 0.0682 | 0.0620 | no | new |
| unet_w32 | fast | scratch_b | 4 | 0.8673 | 0.5 | 0.8673 | 0.49 | 0.0000 | 0.233 | 0.0716 | 0.0686 | 0.0629 | no | new |
| unet | fast | scratch_b | 4 | 0.8652 | 0.5 | 0.8652 | 0.5 | 0.0000 | 0.250 | 0.0716 | 0.0684 | 0.0624 | no | new |
| unet_w32 | fast | U_s0 | 4 | 0.9021 | 0.45 | 0.9021 | 0.32 | 0.0004 | 0.176 | 0.0716 | 0.0682 | 0.0607 | no | new |
| unet | fast | U_s0 | 4 | 0.9014 | 0.4 | 0.9014 | 0.29 | 0.0012 | 0.179 | 0.0716 | 0.0674 | 0.0597 | no | new |
| unet_w32 | fast | U_s1 | 4 | 0.9062 | 0.4 | 0.9062 | 0.31 | 0.0004 | 0.172 | 0.0716 | 0.0684 | 0.0604 | no | new |
| unet | fast | U_s1 | 4 | 0.9014 | 0.25 | 0.9014 | 0.2 | 0.0005 | 0.179 | 0.0716 | 0.0685 | 0.0605 | no | new |
| unet_w32 | fast | N_s0 | 4 | 0.9021 | 0.45 | 0.9021 | 0.36 | 0.0004 | 0.175 | 0.0716 | 0.0686 | 0.0611 | no | new |
| unet | fast | N_s0 | 4 | 0.9003 | 0.35 | 0.9003 | 0.22 | 0.0020 | 0.177 | 0.0716 | 0.0681 | 0.0597 | no | new |
| unet_w32 | fast | N_s1 | 4 | 0.9065 | 0.4 | 0.9065 | 0.43 | 0.0001 | 0.171 | 0.0716 | 0.0689 | 0.0611 | no | new |
| unet | fast | N_s1 | 4 | 0.9022 | 0.3 | 0.9022 | 0.23 | 0.0012 | 0.175 | 0.0716 | 0.0682 | 0.0601 | no | new |
| unet_w32 | fast | scratch | 5 | 0.8620 | 0.4 | 0.8620 | 0.36 | 0.0006 | 0.340 | 0.0641 | 0.0595 | 0.0614 | no | new |
| unet | fast | scratch | 5 | 0.8724 | 0.5 | 0.8724 | 0.47 | 0.0001 | 0.328 | 0.0641 | 0.0617 | 0.0622 | no | new |
| unet_w32 | fast | scratch_b | 5 | 0.8803 | 0.5 | 0.8803 | 0.5 | 0.0000 | 0.291 | 0.0641 | 0.0594 | 0.0605 | no | new |
| unet | fast | scratch_b | 5 | 0.8778 | 0.45 | 0.8778 | 0.45 | 0.0000 | 0.293 | 0.0641 | 0.0591 | 0.0607 | no | new |
| unet_w32 | fast | U_s0 | 5 | 0.9048 | 0.45 | 0.9048 | 0.38 | 0.0007 | 0.230 | 0.0641 | 0.0596 | 0.0606 | no | new |
| unet | fast | U_s0 | 5 | 0.9000 | 0.35 | 0.9000 | 0.33 | 0.0003 | 0.230 | 0.0641 | 0.0602 | 0.0619 | no | new |
| unet_w32 | fast | U_s1 | 5 | 0.9048 | 0.4 | 0.9048 | 0.37 | 0.0003 | 0.224 | 0.0641 | 0.0596 | 0.0607 | no | new |
| unet | fast | U_s1 | 5 | 0.9033 | 0.3 | 0.9033 | 0.28 | 0.0000 | 0.232 | 0.0641 | 0.0602 | 0.0611 | no | new |
| unet_w32 | fast | N_s0 | 5 | 0.9038 | 0.45 | 0.9038 | 0.39 | 0.0001 | 0.230 | 0.0641 | 0.0604 | 0.0611 | no | new |
| unet | fast | N_s0 | 5 | 0.9009 | 0.45 | 0.9009 | 0.37 | 0.0005 | 0.227 | 0.0641 | 0.0597 | 0.0603 | no | new |
| unet_w32 | fast | N_s1 | 5 | 0.9063 | 0.4 | 0.9063 | 0.3 | 0.0003 | 0.222 | 0.0641 | 0.0601 | 0.0613 | no | new |
| unet | fast | N_s1 | 5 | 0.9049 | 0.35 | 0.9049 | 0.3 | 0.0003 | 0.227 | 0.0641 | 0.0595 | 0.0608 | no | new |
| unet_w32 | slow | U_s0 | 0 | 0.8977 | 0.5 | 0.8977 | 0.29 | 0.0031 | 0.188 | 0.0605 | 0.0577 | 0.0580 | no | new |
| unet | slow | U_s0 | 0 | 0.8944 | 0.35 | 0.8944 | 0.17 | 0.0027 | 0.196 | 0.0605 | 0.0575 | 0.0580 | no | made again: equal |
| unet_w32 | slow | U_s1 | 0 | 0.8992 | 0.4 | 0.8992 | 0.21 | 0.0034 | 0.186 | 0.0605 | 0.0574 | 0.0578 | no | new |
| unet | slow | U_s1 | 0 | 0.8964 | 0.25 | 0.8964 | 0.1 | 0.0027 | 0.195 | 0.0605 | 0.0583 | 0.0584 | no | made again: equal |
| unet_w32 | slow | N_s0 | 0 | 0.8959 | 0.5 | 0.8959 | 0.3 | 0.0025 | 0.190 | 0.0605 | 0.0575 | 0.0579 | no | new |
| unet | slow | N_s0 | 0 | 0.8952 | 0.35 | 0.8952 | 0.24 | 0.0029 | 0.190 | 0.0605 | 0.0578 | 0.0584 | no | made again: equal |
| unet_w32 | slow | N_s1 | 0 | 0.8990 | 0.45 | 0.8990 | 0.21 | 0.0039 | 0.184 | 0.0605 | 0.0574 | 0.0577 | no | new |
| unet | slow | N_s1 | 0 | 0.8961 | 0.4 | 0.8961 | 0.21 | 0.0040 | 0.193 | 0.0605 | 0.0571 | 0.0575 | no | made again: equal |
| unet_w32 | slow | C1_s0 | 0 | 0.8816 | 0.45 | 0.8816 | 0.3 | 0.0018 | 0.228 | 0.0605 | 0.0578 | 0.0587 | no | new |
| unet | slow | C1_s0 | 0 | 0.8759 | 0.45 | 0.8759 | 0.31 | 0.0019 | 0.244 | 0.0605 | 0.0575 | 0.0585 | no | made again: equal |
| unet_w32 | slow | C1_s1 | 0 | 0.8783 | 0.5 | 0.8783 | 0.29 | 0.0041 | 0.226 | 0.0605 | 0.0574 | 0.0582 | no | new |
| unet | slow | C1_s1 | 0 | 0.8815 | 0.4 | 0.8815 | 0.39 | 0.0001 | 0.233 | 0.0605 | 0.0590 | 0.0605 | no | made again: equal |
| unet_w32 | slow | C2_s0 | 0 | 0.8816 | 0.4 | 0.8816 | 0.32 | 0.0005 | 0.230 | 0.0605 | 0.0586 | 0.0594 | no | new |
| unet | slow | C2_s0 | 0 | 0.8764 | 0.45 | 0.8764 | 0.32 | 0.0019 | 0.240 | 0.0605 | 0.0577 | 0.0588 | no | new |
| unet_w32 | slow | C2_s1 | 0 | 0.8826 | 0.5 | 0.8826 | 0.34 | 0.0028 | 0.220 | 0.0605 | 0.0577 | 0.0585 | no | new |
| unet | slow | C2_s1 | 0 | 0.8765 | 0.5 | 0.8765 | 0.33 | 0.0021 | 0.230 | 0.0605 | 0.0570 | 0.0585 | no | new |
| unet_w32 | slow | U_s0 | 1 | 0.9032 | 0.5 | 0.9032 | 0.51 | 0.0000 | 0.187 | 0.0685 | 0.0658 | 0.0610 | no | new |
| unet | slow | U_s0 | 1 | 0.8972 | 0.4 | 0.8972 | 0.29 | 0.0011 | 0.192 | 0.0685 | 0.0658 | 0.0600 | no | made again: equal |
| unet_w32 | slow | U_s1 | 1 | 0.9031 | 0.45 | 0.9031 | 0.39 | 0.0005 | 0.183 | 0.0685 | 0.0652 | 0.0602 | no | new |
| unet | slow | U_s1 | 1 | 0.8962 | 0.3 | 0.8962 | 0.23 | 0.0012 | 0.195 | 0.0685 | 0.0650 | 0.0600 | no | made again: equal |
| unet_w32 | slow | N_s0 | 1 | 0.9008 | 0.5 | 0.9008 | 0.41 | 0.0006 | 0.184 | 0.0685 | 0.0658 | 0.0606 | no | new |
| unet | slow | N_s0 | 1 | 0.8970 | 0.4 | 0.8970 | 0.28 | 0.0013 | 0.185 | 0.0685 | 0.0663 | 0.0598 | no | made again: equal |
| unet_w32 | slow | N_s1 | 1 | 0.9022 | 0.5 | 0.9022 | 0.32 | 0.0023 | 0.177 | 0.0685 | 0.0653 | 0.0594 | no | new |
| unet | slow | N_s1 | 1 | 0.8985 | 0.4 | 0.8985 | 0.3 | 0.0014 | 0.188 | 0.0685 | 0.0656 | 0.0603 | no | made again: equal |
| unet_w32 | slow | C1_s0 | 1 | 0.8855 | 0.5 | 0.8855 | 0.59 | 0.0005 | 0.212 | 0.0685 | 0.0655 | 0.0626 | no | new |
| unet | slow | C1_s0 | 1 | 0.8771 | 0.5 | 0.8771 | 0.5 | 0.0000 | 0.230 | 0.0685 | 0.0652 | 0.0619 | no | made again: equal |
| unet_w32 | slow | C1_s1 | 1 | 0.8821 | 0.5 | 0.8821 | 0.53 | 0.0003 | 0.213 | 0.0685 | 0.0659 | 0.0621 | no | new |
| unet | slow | C1_s1 | 1 | 0.8820 | 0.5 | 0.8820 | 0.54 | 0.0006 | 0.223 | 0.0685 | 0.0655 | 0.0624 | no | made again: equal |
| unet_w32 | slow | C2_s0 | 1 | 0.8843 | 0.5 | 0.8843 | 0.51 | 0.0000 | 0.215 | 0.0685 | 0.0654 | 0.0621 | no | new |
| unet | slow | C2_s0 | 1 | 0.8767 | 0.5 | 0.8767 | 0.57 | 0.0003 | 0.229 | 0.0685 | 0.0654 | 0.0622 | no | new |
| unet_w32 | slow | C2_s1 | 1 | 0.8842 | 0.5 | 0.8842 | 0.55 | 0.0009 | 0.209 | 0.0685 | 0.0665 | 0.0626 | no | new |
| unet | slow | C2_s1 | 1 | 0.8776 | 0.5 | 0.8776 | 0.55 | 0.0004 | 0.222 | 0.0685 | 0.0656 | 0.0625 | no | new |
| unet_w32 | slow | U_s0 | 2 | 0.8978 | 0.35 | 0.8978 | 0.19 | 0.0023 | 0.196 | 0.0674 | 0.0654 | 0.0587 | no | new |
| unet | slow | U_s0 | 2 | 0.8885 | 0.3 | 0.8885 | 0.12 | 0.0055 | 0.203 | 0.0674 | 0.0641 | 0.0571 | no | made again: equal |
| unet_w32 | slow | U_s1 | 2 | 0.8978 | 0.3 | 0.8978 | 0.12 | 0.0044 | 0.190 | 0.0674 | 0.0645 | 0.0577 | no | new |
| unet | slow | U_s1 | 2 | 0.8924 | 0.25 | 0.8924 | 0.1 | 0.0040 | 0.203 | 0.0674 | 0.0641 | 0.0577 | no | made again: equal |
| unet_w32 | slow | N_s0 | 2 | 0.8919 | 0.5 | 0.8919 | 0.25 | 0.0057 | 0.195 | 0.0674 | 0.0639 | 0.0568 | no | new |
| unet | slow | N_s0 | 2 | 0.8863 | 0.35 | 0.8863 | 0.12 | 0.0065 | 0.194 | 0.0674 | 0.0645 | 0.0565 | no | made again: equal |
| unet_w32 | slow | N_s1 | 2 | 0.8937 | 0.4 | 0.8937 | 0.13 | 0.0069 | 0.185 | 0.0674 | 0.0644 | 0.0569 | no | new |
| unet | slow | N_s1 | 2 | 0.8949 | 0.3 | 0.8949 | 0.14 | 0.0038 | 0.195 | 0.0674 | 0.0644 | 0.0578 | no | made again: equal |
| unet_w32 | slow | C1_s0 | 2 | 0.8810 | 0.5 | 0.8810 | 0.33 | 0.0026 | 0.226 | 0.0674 | 0.0636 | 0.0577 | no | new |
| unet | slow | C1_s0 | 2 | 0.8730 | 0.45 | 0.8730 | 0.3 | 0.0030 | 0.244 | 0.0674 | 0.0637 | 0.0576 | no | made again: equal |
| unet_w32 | slow | C1_s1 | 2 | 0.8777 | 0.5 | 0.8777 | 0.28 | 0.0029 | 0.225 | 0.0674 | 0.0647 | 0.0582 | no | new |
| unet | slow | C1_s1 | 2 | 0.8777 | 0.45 | 0.8777 | 0.32 | 0.0031 | 0.236 | 0.0674 | 0.0639 | 0.0582 | no | made again: equal |
| unet_w32 | slow | C2_s0 | 2 | 0.8797 | 0.45 | 0.8797 | 0.29 | 0.0021 | 0.228 | 0.0674 | 0.0644 | 0.0582 | no | new |
| unet | slow | C2_s0 | 2 | 0.8728 | 0.45 | 0.8728 | 0.27 | 0.0024 | 0.241 | 0.0674 | 0.0639 | 0.0577 | no | new |
| unet_w32 | slow | C2_s1 | 2 | 0.8810 | 0.5 | 0.8810 | 0.29 | 0.0027 | 0.222 | 0.0674 | 0.0647 | 0.0579 | no | new |
| unet | slow | C2_s1 | 2 | 0.8754 | 0.45 | 0.8754 | 0.32 | 0.0015 | 0.232 | 0.0674 | 0.0646 | 0.0584 | no | new |
| unet_w32 | slow | scratch | 0 | 0.8764 | 0.5 | 0.8764 | 0.48 | 0.0000 | 0.466 | 0.0605 | 0.0618 | 0.0614 | no | new |
| unet | slow | scratch | 0 | 0.8637 | 0.45 | 0.8637 | 0.45 | 0.0000 | 0.797 | 0.0605 | 0.0621 | 0.0618 | CEILING | made again: equal |
| unet_w32 | slow | scratch_b | 0 | 0.8811 | 0.5 | 0.8811 | 0.47 | 0.0004 | 0.440 | 0.0605 | 0.0611 | 0.0604 | no | new |
| unet | slow | scratch_b | 0 | 0.8612 | 0.55 | 0.8612 | 0.54 | 0.0000 | 0.764 | 0.0605 | 0.0610 | 0.0608 | no | new |
| unet_w32 | slow | scratch | 1 | 0.8825 | 0.5 | 0.8825 | 0.53 | 0.0005 | 0.386 | 0.0685 | 0.0686 | 0.0639 | no | new |
| unet | slow | scratch | 1 | 0.8699 | 0.5 | 0.8699 | 0.6 | 0.0048 | 0.641 | 0.0685 | 0.0707 | 0.0667 | no | made again: equal |
| unet_w32 | slow | scratch_b | 1 | 0.8786 | 0.5 | 0.8786 | 0.55 | 0.0011 | 0.404 | 0.0685 | 0.0692 | 0.0644 | no | new |
| unet | slow | scratch_b | 1 | 0.8752 | 0.55 | 0.8752 | 0.58 | 0.0010 | 0.690 | 0.0685 | 0.0679 | 0.0635 | no | new |
| unet_w32 | slow | scratch | 2 | 0.8838 | 0.5 | 0.8838 | 0.44 | 0.0006 | 0.424 | 0.0674 | 0.0665 | 0.0604 | no | new |
| unet | slow | scratch | 2 | 0.8660 | 0.6 | 0.8660 | 0.61 | 0.0003 | 0.828 | 0.0674 | 0.0684 | 0.0623 | no | made again: equal |
| unet_w32 | slow | scratch_b | 2 | 0.8830 | 0.5 | 0.8830 | 0.46 | 0.0010 | 0.374 | 0.0674 | 0.0672 | 0.0603 | no | new |
| unet | slow | scratch_b | 2 | 0.8772 | 0.55 | 0.8772 | 0.57 | 0.0006 | 0.772 | 0.0674 | 0.0691 | 0.0633 | no | new |
