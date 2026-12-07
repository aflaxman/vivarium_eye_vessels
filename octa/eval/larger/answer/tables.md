# E35: the tables of the second computation (`an_second.py`), the corrected tables of the answer stage

Validation part of OCTA-500 (eyes 10441 to 10450), five labels, large-vessel label, networks of 0.12 and 0.47 million parameters; prototype pictures; no number here goes into a README. Written by `an_answer.py` from `second.json`. These tables agree with the build's `results.md` (table maker `eaae0ac0...`) in every number and word; they differ from it in one place: the build's tables print marks beside R6 (THIN at both sizes, OTHER WORD AT EACH RUN'S BEST THRESHOLD at the small one) that come from a number inside the compared sentence; by the rule no mark stands beside R6 (`answer.md`, section 4; the same correction in the table maker's own layout: `table_maker_corrected/results.md`).

### Table 1. S of every cell that a rule reads: mean Dice over the ten validation eyes at the threshold of the harness's rule

162 cells (the 163rd, the gate's `scratch_as_file`, is the small `scratch` cell of draw 0 again and no rule reads it). Draws 0 to 2 are the labelled images of the four earlier experiments, draws 3 to 5 are new; four eyes stand in two of the six draws (26 different of 30): the draws are not quite independent.

**Small network (`unet`), rate 0.002, 600 steps (`fast`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| `scratch` | 0.8864 | 0.8780 | 0.8686 | 0.8797 | 0.8676 | 0.8724 |
| `scratch_b` | 0.8708 | 0.8867 | 0.8759 | 0.8840 | 0.8652 | 0.8778 |
| **Scr** (their mean) | 0.8786 | 0.8823 | 0.8722 | 0.8818 | 0.8664 | 0.8751 |
| `scratch`, 1,200 steps (`fastlong`) | 0.8964 | 0.8988 | 0.8907 |  |  |  |
| `U_s0` | 0.9001 | 0.9011 | 0.8939 | 0.9025 | 0.9014 | 0.9000 |
| `U_s1` | 0.8993 | 0.9004 | 0.8958 | 0.9035 | 0.9014 | 0.9033 |
| `N_s0` | 0.8999 | 0.9006 | 0.8921 | 0.9000 | 0.9003 | 0.9009 |
| `N_s1` | 0.9022 | 0.9025 | 0.8974 | 0.9039 | 0.9022 | 0.9049 |
| **P** (the four of this project) | 0.9004 | 0.9011 | 0.8948 | 0.9025 | 0.9013 | 0.9023 |
| `C1_s0` | 0.8951 | 0.8968 | 0.8926 |  |  |  |
| `C1_s1` | 0.9012 | 0.9012 | 0.8970 |  |  |  |
| `C2_s0` | 0.8950 | 0.8960 | 0.8934 |  |  |  |
| `C2_s1` | 0.8999 | 0.9001 | 0.8967 |  |  |  |
| **C** (the four of the curves) | 0.8978 | 0.8985 | 0.8949 |  |  |  |
| **G = P - Scr** (R1) | +0.0218 | +0.0188 | +0.0225 | +0.0206 | +0.0349 | +0.0272 |
| P - `scratch` with 1,200 steps (the draws of G2) | +0.0040 | +0.0023 | +0.0041 |  |  |  |
| C - Scr (printed, no second finding) | +0.0192 | +0.0162 | +0.0227 |  |  |  |
| `scratch`, 1,200 steps, minus `scratch`, 600 steps (the draws of E, R6) | +0.0100 | +0.0208 | +0.0221 |  |  |  |
| P - C (R4) | +0.0026 | +0.0026 | -0.0002 |  |  |  |

**Small network (`unet`), rate 0.0003, 600 steps (`slow`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 |
|---|---|---|---|
| `scratch` | 0.8637 | 0.8699 | 0.8660 |
| `scratch_b` | 0.8612 | 0.8752 | 0.8772 |
| **Scr** (their mean) | 0.8624 | 0.8726 | 0.8716 |
| `U_s0` | 0.8944 | 0.8972 | 0.8885 |
| `U_s1` | 0.8964 | 0.8962 | 0.8924 |
| `N_s0` | 0.8952 | 0.8970 | 0.8863 |
| `N_s1` | 0.8961 | 0.8985 | 0.8949 |
| **P** (the four of this project) | 0.8955 | 0.8972 | 0.8905 |
| `C1_s0` | 0.8759 | 0.8771 | 0.8730 |
| `C1_s1` | 0.8815 | 0.8820 | 0.8777 |
| `C2_s0` | 0.8764 | 0.8767 | 0.8728 |
| `C2_s1` | 0.8765 | 0.8776 | 0.8754 |
| **C** (the four of the curves) | 0.8776 | 0.8783 | 0.8747 |
| P - Scr (no word: AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003) | +0.0331 | +0.0247 | +0.0189 |
| C - Scr (no word: the same sentence) | +0.0151 | +0.0058 | +0.0031 |
| P - C (R4) | +0.0180 | +0.0189 | +0.0158 |

**Wider network (`unet_w32`), rate 0.002, 600 steps (`fast`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| `scratch` | 0.8613 | 0.8796 | 0.8563 | 0.8633 | 0.8762 | 0.8620 |
| `scratch_b` | 0.8700 | 0.8641 | 0.8637 | 0.8687 | 0.8673 | 0.8803 |
| **Scr** (their mean) | 0.8657 | 0.8718 | 0.8600 | 0.8660 | 0.8718 | 0.8712 |
| `scratch`, 1,200 steps (`fastlong`) | 0.8864 | 0.8971 | 0.8866 |  |  |  |
| `U_s0` | 0.9021 | 0.9048 | 0.8983 | 0.9037 | 0.9021 | 0.9048 |
| `U_s1` | 0.9049 | 0.9047 | 0.9004 | 0.9069 | 0.9062 | 0.9048 |
| `N_s0` | 0.9011 | 0.9031 | 0.8974 | 0.9028 | 0.9021 | 0.9038 |
| `N_s1` | 0.9044 | 0.9043 | 0.8980 | 0.9077 | 0.9065 | 0.9063 |
| **P** (the four of this project) | 0.9031 | 0.9042 | 0.8985 | 0.9053 | 0.9042 | 0.9049 |
| `C1_s0` | 0.8993 | 0.9008 | 0.8974 |  |  |  |
| `C1_s1` | 0.8995 | 0.8996 | 0.8976 |  |  |  |
| `C2_s0` | 0.8998 | 0.9005 | 0.8959 |  |  |  |
| `C2_s1` | 0.9011 | 0.9017 | 0.8990 |  |  |  |
| **C** (the four of the curves) | 0.8999 | 0.9006 | 0.8975 |  |  |  |
| **G = P - Scr** (R1) | +0.0375 | +0.0324 | +0.0386 | +0.0393 | +0.0325 | +0.0338 |
| P - `scratch` with 1,200 steps (the draws of G2) | +0.0167 | +0.0071 | +0.0119 |  |  |  |
| C - Scr (printed, no second finding) | +0.0343 | +0.0288 | +0.0375 |  |  |  |
| `scratch`, 1,200 steps, minus `scratch`, 600 steps (the draws of E, R6) | +0.0251 | +0.0176 | +0.0304 |  |  |  |
| P - C (R4) | +0.0032 | +0.0036 | +0.0010 |  |  |  |

**Wider network (`unet_w32`), rate 0.0003, 600 steps (`slow`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 |
|---|---|---|---|
| `scratch` | 0.8764 | 0.8825 | 0.8838 |
| `scratch_b` | 0.8811 | 0.8786 | 0.8830 |
| **Scr** (their mean) | 0.8787 | 0.8805 | 0.8834 |
| `U_s0` | 0.8977 | 0.9032 | 0.8978 |
| `U_s1` | 0.8992 | 0.9031 | 0.8978 |
| `N_s0` | 0.8959 | 0.9008 | 0.8919 |
| `N_s1` | 0.8990 | 0.9022 | 0.8937 |
| **P** (the four of this project) | 0.8979 | 0.9023 | 0.8953 |
| `C1_s0` | 0.8816 | 0.8855 | 0.8810 |
| `C1_s1` | 0.8783 | 0.8821 | 0.8777 |
| `C2_s0` | 0.8816 | 0.8843 | 0.8797 |
| `C2_s1` | 0.8826 | 0.8842 | 0.8810 |
| **C** (the four of the curves) | 0.8810 | 0.8840 | 0.8798 |
| P - Scr (no word: AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003) | +0.0192 | +0.0218 | +0.0119 |
| C - Scr (no word: the same sentence) | +0.0023 | +0.0035 | -0.0036 |
| P - C (R4) | +0.0169 | +0.0183 | +0.0155 |

### Table 2. R6, R1 and R2 (Q1): the gain at 0.002 per size, and the gain of the wider network minus that of the small one

| | small network (`unet`) | wider network (`unet_w32`) |
|---|---|---|
| **R6** E, mean over draws 0 to 2 (n = 3) | +0.0176 (+0.0100, +0.0208, +0.0221) | +0.0243 (+0.0251, +0.0176, +0.0304) |
| R6, by the rule (line: under 0.005) | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176 | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243 |
| E in the twelve other readings (wider grid; best thresholds; without one eye) | +0.0176; +0.0201; +0.0162 to +0.0184 | +0.0243; +0.0243; +0.0219 to +0.0256 |
| end loss of `scratch`, 600 steps, draws 0 to 2 (decides nothing) | 0.260, 0.229, 0.269 | 0.251, 0.214, 0.261 |
| end loss of `scratch`, 1,200 steps, draws 0 to 2 | 0.177, 0.193, 0.185 | 0.190, 0.190, 0.188 |
| **R1** G per draw (draws 0 to 5) | +0.0218, +0.0188, +0.0225, +0.0206, +0.0349, +0.0272 | +0.0375, +0.0324, +0.0386, +0.0393, +0.0325, +0.0338 |
| G: mean m, standard deviation s, half width h (n = 6, t = 2.571) | +0.0243, 0.0059, 0.0062 | +0.0357, 0.0031, 0.0033 |
| m - h to m + h | +0.0181 to +0.0305 | +0.0324 to +0.0389 |
| G2, mean over draws 0 to 2 of P - S(`scratch`, 1,200 steps) (n = 3) | +0.0035 (+0.0040, +0.0023, +0.0041) | +0.0119 (+0.0167, +0.0071, +0.0119) |
| **word of R1** | **a gain over training from scratch at the same steps that twice the steps close** | **gain** |
| it carries (R6) | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176 | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243 |
| marks beside the word of R1 | none | none |
| G and G2 in the twelve other readings | G +0.0230 to +0.0254; G2 +0.0023 to +0.0039 | G +0.0333 to +0.0366; G2 +0.0114 to +0.0129 |
| the curves' gain against the same from-scratch runs, C - Scr, draws 0 to 2 (printed; no second finding) | +0.0194 (+0.0192, +0.0162, +0.0227) | +0.0335 (+0.0343, +0.0288, +0.0375) |
| G on the same three draws, for the eye | +0.0210 | +0.0361 |

| R2, Q1: DD(d) = G(wider, d) - G(small, d) | |
|---|---|
| DD per draw (draws 0 to 5) | +0.0157, +0.0136, +0.0160, +0.0186, -0.0025, +0.0066 |
| mean m, standard deviation s, half width h (n = 6, t = 2.571) | +0.0113, 0.0079, 0.0083 |
| m - h to m + h | +0.0030 to +0.0196 |
| the word before the replacement (m - h > 0 and m >= 0.010) | worth more with the wider network |
| E(wider) - E(small) of R6; half of \|m\| | +0.0067; 0.0057 |
| **word of R2** (\|E(wider) - E(small)\| is half of \|m\| or more) | **the gain changes with the size, and so does what twice the steps give training from scratch: not told apart** |
| mark | OTHER WORD AT EACH RUN'S BEST THRESHOLD ('worth more with the wider network' there: DD +0.0104, +0.0021 to +0.0186; E(wider) - E(small) +0.0043 against 0.0052) |
| without one validation eye (ten readings) | the same word in 10 of 10: DD +0.0103 to +0.0127, lower end +0.0025 to +0.0038, E(wider) - E(small) +0.0057 to +0.0084 against half of \|m\| 0.0052 to 0.0063 |
| printed beside it and deciding nothing: draws 0 to 2 alone (n = 3) | +0.0151, half width 0.0033 (+0.0118 to +0.0184) |
| draws 3 to 5 alone, the labelled images no experiment has used (n = 3) | +0.0076, half width 0.0263 (-0.0187 to +0.0339) |
| each start by itself (n = 6; agreeing counts are not confirmations) | `U_s0` +0.0112, `U_s1` +0.0124, `N_s0` +0.0111, `N_s1` +0.0107 |
| each initialisation by itself (n = 6; agreeing counts are not confirmations) | `scratch` +0.0120, `scratch_b` +0.0107 |
| DD at 0.0003 on draws 0 to 2 (n = 3), no word | -0.0079, half width 0.0138 (-0.0139, -0.0029, -0.0070); AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003 |

### Table 3. R4 (Q2): this project's pictures against random curves, draws 0 to 2 (n = 3); one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270

| | small, 0.002 | small, 0.0003 | wider, 0.002 | wider, 0.0003 |
|---|---|---|---|---|
| m(U), two seeds and three draws | 0.8984 | 0.8942 | 0.9025 | 0.8998 |
| m(N), two seeds and three draws | 0.8991 | 0.8947 | 0.9014 | 0.8972 |
| m(C1), two seeds and three draws | 0.8973 | 0.8779 | 0.8990 | 0.8810 |
| m(C2), two seeds and three draws | 0.8968 | 0.8759 | 0.8997 | 0.8822 |
| inside a kind: w_P = m(N) - m(U) | +0.0007 | +0.0005 | -0.0011 | -0.0026 |
| inside a kind: w_C = m(C2) - m(C1) | -0.0005 | -0.0020 | +0.0006 | +0.0012 |
| across: m(U) - m(C1) | +0.0011 | +0.0163 | +0.0035 | +0.0188 |
| across: m(U) - m(C2) | +0.0016 | +0.0183 | +0.0028 | +0.0176 |
| across: m(N) - m(C1) | +0.0018 | +0.0168 | +0.0023 | +0.0162 |
| across: m(N) - m(C2) | +0.0022 | +0.0188 | +0.0017 | +0.0150 |
| **D**, their mean | **+0.0017** | **+0.0175** | **+0.0026** | **+0.0169** |
| P - C per draw | +0.0026, +0.0026, -0.0002 | +0.0180, +0.0189, +0.0158 | +0.0032, +0.0036, +0.0010 | +0.0169, +0.0183, +0.0155 |
| h_K, the half width of P - C (t = 4.303) | 0.0040 | 0.0039 | 0.0034 | 0.0035 |
| D with seed 0 alone; with seed 1 alone | +0.0031; +0.0002 | +0.0178; +0.0173 | +0.0022; +0.0030 | +0.0156; +0.0182 |
| conditions (1) (2) (3) (4) (5) | holds holds FAILS FAILS holds | holds holds holds holds holds | holds holds FAILS FAILS holds | holds holds holds holds holds |
| **word of R4 at that rate** | **no difference shown between the kinds at that rate** | **the kinds differ at that rate (this project's above)** | **no difference shown between the kinds at that rate** | **the kinds differ at that rate (this project's above)** |
| beside 'no difference shown': the largest of \|w_P\|, \|w_C\|, h_K and 0.010 | 0.0100 |  | 0.0100 |  |
| marks | none | none | none | none |
| D in the twelve other readings | +0.0009 to +0.0035 | +0.0159 to +0.0192 | +0.0017 to +0.0043 | +0.0155 to +0.0181 |
| D at each run's best threshold (a bound, no reading) | +0.0035 | +0.0192 | +0.0043 | +0.0181 |

| after five labels, at a size | |
|---|---|
| small network | **it depends on the rate** (D +0.0017 at 0.002, +0.0175 at 0.0003) |
| wider network | **it depends on the rate** (D +0.0026 at 0.002, +0.0169 at 0.0003) |
| D(wider) - D(small) at 0.002 (n = 3) | +0.0009, half width 0.0008 (+0.0001 to +0.0017; per draw +0.0006, +0.0010, +0.0012); **no change of the difference between the kinds shown with the wider network at that rate**; beside it the largest of its half width, 0.010 and the four differences inside a kind: 0.0100; no mark |
| D(wider) - D(small) at 0.0003 (n = 3) | -0.0007, half width 0.0009 (-0.0016 to +0.0002; per draw -0.0011, -0.0006, -0.0003); **no change of the difference between the kinds shown with the wider network at that rate**; beside it the largest of its half width, 0.010 and the four differences inside a kind: 0.0100; no mark |

### Table 4. R3: two draws of one set after labels (the second draw's two trainings minus the first draw's two, per draw of the labelled images)

| kind | network | rate | draws | per draw | mean | half width | m - h to m + h | seed by seed (seed 0; seed 1) | word | beside it: the larger of h and 0.010 |
|---|---|---|---|---|---|---|---|---|---|---|
| this project (N minus U) | small | 0.002 | 0 to 2 (n = 3) | +0.0013, +0.0007, -0.0001 | +0.0007 | 0.0018 | -0.0011 to +0.0025 | -0.0009; +0.0022 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | small | 0.0003 | 0 to 2 (n = 3) | +0.0002, +0.0010, +0.0001 | +0.0005 | 0.0012 | -0.0007 to +0.0017 | -0.0005; +0.0015 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | small | 0.002 | 0 to 2 (n = 3) | -0.0007, -0.0010, +0.0002 | -0.0005 | 0.0015 | -0.0020 to +0.0011 | -0.0001; -0.0009 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | small | 0.0003 | 0 to 2 (n = 3) | -0.0022, -0.0025, -0.0013 | -0.0020 | 0.0016 | -0.0036 to -0.0004 | -0.0000; -0.0039 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | small | 0.002 | 0 to 5 (n = 6) | +0.0013, +0.0007, -0.0001, -0.0011, -0.0001, +0.0013 | +0.0003 | 0.0010 | -0.0006 to +0.0013 | -0.0009; +0.0015 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | wider | 0.002 | 0 to 2 (n = 3) | -0.0007, -0.0010, -0.0017 | -0.0011 | 0.0012 | -0.0023 to +0.0000 | -0.0012; -0.0011 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | wider | 0.0003 | 0 to 2 (n = 3) | -0.0011, -0.0017, -0.0050 | -0.0026 | 0.0053 | -0.0078 to +0.0027 | -0.0034; -0.0018 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | wider | 0.002 | 0 to 2 (n = 3) | +0.0011, +0.0009, -0.0000 | +0.0006 | 0.0014 | -0.0008 to +0.0021 | -0.0004; +0.0017 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | wider | 0.0003 | 0 to 2 (n = 3) | +0.0021, +0.0005, +0.0009 | +0.0012 | 0.0021 | -0.0009 to +0.0033 | -0.0009; +0.0032 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | wider | 0.002 | 0 to 5 (n = 6) | -0.0007, -0.0010, -0.0017, -0.0000, +0.0002, +0.0002 | -0.0005 | 0.0008 | -0.0013 to +0.0003 | -0.0009; -0.0001 | **no difference shown between the draws** | 0.0100 |

No mark stands beside any of the ten (the same word on the wider grid, at the best thresholds and in all ten readings without one validation eye).

### Table 5. R5: no label (the same recipe at both sizes, 2,000 steps on 87 pictures, not tuned to the size)

| network | start | threshold of its own record | Dice there | threshold from the 140 real training eyes | Dice there |
|---|---|---|---|---|---|
| small | `U_s0` | 0.1 | 0.8663 | 0.4 | 0.8712 |
| small | `U_s1` | 0.1 | 0.8664 | 0.3 | 0.8680 |
| small | `N_s0` | 0.2 | 0.8714 | 0.5 | 0.8730 |
| small | `N_s1` | 0.2 | 0.8715 | 0.5 | 0.8739 |
| small | `C1_s0` | 0.45 | 0.6040 | 0.1 | 0.6306 |
| small | `C1_s1` | 0.45 | 0.5873 | 0.1 | 0.6139 |
| small | `C2_s0` | 0.5 | 0.5720 | 0.1 | 0.5995 |
| small | `C2_s1` | 0.5 | 0.5685 | 0.1 | 0.5936 |
| wider | `U_s0` | 0.15 | 0.8677 | 0.45 | 0.8692 |
| wider | `U_s1` | 0.1 | 0.8692 | 0.45 | 0.8731 |
| wider | `N_s0` | 0.2 | 0.8706 | 0.5 | 0.8714 |
| wider | `N_s1` | 0.25 | 0.8727 | 0.5 | 0.8740 |
| wider | `C1_s0` | 0.45 | 0.5855 | 0.1 | 0.6088 |
| wider | `C1_s1` | 0.45 | 0.5849 | 0.15 | 0.6035 |
| wider | `C2_s0` | 0.5 | 0.5604 | 0.1 | 0.5846 |
| wider | `C2_s1` | 0.5 | 0.5645 | 0.15 | 0.5852 |

| | small network | wider network |
|---|---|---|
| lowest of this project's four minus highest of the curves' four, own thresholds | +0.2623 | +0.2822 |
| the same at the thresholds from the 140 training eyes | +0.2374 | +0.2605 |
| **word of R5** | **stands apart from random curves with no label at that size** | **stands apart from random curves with no label at that size** |
| the first gap without one validation eye (printed; no mark is formed for R5) | +0.2511 to +0.2672 | +0.2702 to +0.2876 |

Wider minus small, start by start for this project's four (n = 4, t = 3.182): at their own thresholds +0.0012, half width 0.0024 (+0.0014, +0.0028, -0.0008, +0.0012); at the thresholds from the training eyes +0.0005, half width 0.0052 (-0.0019, +0.0052, -0.0015, +0.0001): **no change with size shown with no label**.

### Table 6. What two initialisations of the from-scratch arm, and two seeds of a pre-training, lie apart after five labels

| network | rate | draws | `scratch` minus `scratch_b`, per draw | root mean square | mean |
|---|---|---|---|---|---|
| small | 0.002 | 0 to 5 (n = 6) | +0.0156, -0.0086, -0.0072, -0.0043, +0.0024, -0.0054 | 0.0084 | -0.0013 |
| small | 0.0003 | 0 to 2 (n = 3) | +0.0024, -0.0053, -0.0111 | 0.0072 | -0.0047 |
| wider | 0.002 | 0 to 5 (n = 6) | -0.0086, +0.0155, -0.0074, -0.0054, +0.0089, -0.0182 | 0.0116 | -0.0026 |
| wider | 0.0003 | 0 to 2 (n = 3) | -0.0047, +0.0039, +0.0008 | 0.0035 | +0.0000 |

| set | network | rate | draws | seed 0 minus seed 1: root mean square | mean | largest |
|---|---|---|---|---|---|---|
| U | small | 0.002 | 0 to 5 (n = 6) | 0.0017 | -0.0008 | 0.0032 |
| N | small | 0.002 | 0 to 5 (n = 6) | 0.0034 | -0.0032 | 0.0053 |
| C1 | small | 0.002 | 0 to 2 (n = 3) | 0.0050 | -0.0050 | 0.0062 |
| C2 | small | 0.002 | 0 to 2 (n = 3) | 0.0042 | -0.0041 | 0.0049 |
| U | small | 0.0003 | 0 to 2 (n = 3) | 0.0026 | -0.0016 | 0.0038 |
| N | small | 0.0003 | 0 to 2 (n = 3) | 0.0051 | -0.0037 | 0.0086 |
| C1 | small | 0.0003 | 0 to 2 (n = 3) | 0.0051 | -0.0051 | 0.0056 |
| C2 | small | 0.0003 | 0 to 2 (n = 3) | 0.0016 | -0.0012 | 0.0025 |
| U | wider | 0.002 | 0 to 5 (n = 6) | 0.0026 | -0.0020 | 0.0041 |
| N | wider | 0.002 | 0 to 5 (n = 6) | 0.0032 | -0.0028 | 0.0048 |
| C1 | wider | 0.002 | 0 to 2 (n = 3) | 0.0007 | +0.0003 | 0.0012 |
| C2 | wider | 0.002 | 0 to 2 (n = 3) | 0.0020 | -0.0018 | 0.0031 |
| U | wider | 0.0003 | 0 to 2 (n = 3) | 0.0009 | -0.0005 | 0.0015 |
| N | wider | 0.0003 | 0 to 2 (n = 3) | 0.0022 | -0.0021 | 0.0031 |
| C1 | wider | 0.0003 | 0 to 2 (n = 3) | 0.0033 | +0.0033 | 0.0034 |
| C2 | wider | 0.0003 | 0 to 2 (n = 3) | 0.0010 | -0.0007 | 0.0013 |

### Table 7. Thresholds, what a run loses to its threshold, the loss at the end, ceilings (printed for every cell; they decide nothing)

| network | arm | rate, steps | cells | thresholds chosen | lost to the threshold rule: mean (largest) | loss at the end (mean of the last 50 steps) |
|---|---|---|---|---|---|---|
| small | from scratch (two initialisations) | 0.002, 600 | 12 | 0.45 to 0.5 | 0.0008 (0.0033) | 0.205 to 0.328 |
| small | from scratch (`scratch` alone) | 0.002, 1,200 | 3 | 0.5 | 0.0040 (0.0056) | 0.177 to 0.193 |
| small | from scratch (two initialisations) | 0.0003, 600 | 6 | 0.45 to 0.6 | 0.0011 (0.0048) | 0.641 to 0.828 |
| small | this project's four starts | 0.002, 600 | 24 | 0.25 to 0.5 | 0.0018 (0.0057) | 0.168 to 0.232 |
| small | this project's four starts | 0.0003, 600 | 12 | 0.25 to 0.4 | 0.0031 (0.0065) | 0.185 to 0.203 |
| small | the curves' four starts | 0.002, 600 | 12 | 0.5 | 0.0011 (0.0032) | 0.184 to 0.203 |
| small | the curves' four starts | 0.0003, 600 | 12 | 0.4 to 0.5 | 0.0014 (0.0031) | 0.222 to 0.244 |
| wider | from scratch (two initialisations) | 0.002, 600 | 12 | 0.4 to 0.5 | 0.0015 (0.0055) | 0.214 to 0.340 |
| wider | from scratch (`scratch` alone) | 0.002, 1,200 | 3 | 0.4 to 0.5 | 0.0026 (0.0039) | 0.188 to 0.190 |
| wider | from scratch (two initialisations) | 0.0003, 600 | 6 | 0.5 | 0.0006 (0.0011) | 0.374 to 0.466 |
| wider | this project's four starts | 0.002, 600 | 24 | 0.4 to 0.5 | 0.0015 (0.0064) | 0.165 to 0.230 |
| wider | this project's four starts | 0.0003, 600 | 12 | 0.3 to 0.5 | 0.0030 (0.0069) | 0.177 to 0.196 |
| wider | the curves' four starts | 0.002, 600 | 12 | 0.5 | 0.0009 (0.0022) | 0.180 to 0.198 |
| wider | the curves' four starts | 0.0003, 600 | 12 | 0.4 to 0.5 | 0.0018 (0.0041) | 0.209 to 0.230 |

The wider grid (0.002 to 0.998) chooses the threshold of the harness's grid in 163 of 163 cells, so every number above is the same on both grids. 'Each run's best threshold' is the best of the 103 kept thresholds on the ten validation eyes themselves (a bound, never a reading): a run loses 0.0000 to 0.0069 to its threshold, 0.0017 on average. One cell has a ceiling by its record's own check: the small network from scratch at 0.0003, draw 0 (S 0.8637, end loss 0.797); it is named and its score stands; it is E27d's cell made again. No loss is not finite. Small network, draws 0 to 2: 'made again: equal' stands beside each of the 42 cells that E27c or E27d hold. The labelled share of the five trained images is 0.0605 to 0.0716 by draw; every run marks 0.92 to 1.03 times the labelled share on its five images. Every cell with all these columns: `table_maker_corrected/results.md`, section 'Every cell' (163 rows).
