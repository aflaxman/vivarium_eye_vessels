# The few-label test in its development form: tables

Written 2026-12-04 02:23:38 UTC by `code/fd_tables.py` from the records in `runs/` that carry the SHA-256 of the addendum (`92ea54ef60609ceede3c2d60a949664c81f1c7db875ae4e04b3562bfebd1cc6d`): 20 of 20 jobs of the plan have a record.

Development form: k real labelled images of the real TRAINING part, scored on the real VALIDATION part alone. No test image was opened. A table per test; there is no number across tests. How a cell is read is fixed in `addendum.md` and computed here, not chosen: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and all of that holds with the wider threshold grid too; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in 5 cells when there is no difference at all (addendum), so a single cell is weak: read what is CARRIED over two or more k. A gain over scratch of a point or two at equal steps is partly a saving of training time (protocol, end of section 7).

## planted

Scored on the 4 validation images (v00 to v03); Dice, mean over those images. Three draws of the k training images (k = 2, k = 4); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

**Networks whose output has a ceiling, and runs that mark nothing on a validation picture** (a network with a ceiling has one operating point; its score stands as measured, addendum rule 5; the cells of these runs are marked ^c and ^0):

- CEILING: scratch, k = 2, draw 0: highest output 0.547556 on 4.560% of the pixels
- CEILING: noise, k = 2, draw 0: highest output 0.490615 on 3.128% of the pixels
- CEILING: noise, k = 2, draw 1: highest output 0.489377 on 2.645% of the pixels
- CEILING: noise, k = 2, draw 2: highest output 0.490381 on 3.041% of the pixels
- CEILING: scratch, k = 4, draw 0: highest output 0.548444 on 3.819% of the pixels
- CEILING: noise, k = 4, draw 0: highest output 0.489722 on 2.376% of the pixels
- CEILING: noise, k = 4, draw 1: highest output 0.490276 on 2.447% of the pixels
- CEILING: noise, k = 4, draw 2: highest output 0.490615 on 3.271% of the pixels

**1. Dice of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 2 | k = 4 |
|---|---|---|---|
| from scratch | - | 0.822 ± 0.005 (0.817 / 0.823 / 0.826) ^c1 | 0.813 ± 0.017 (0.794 / 0.819 / 0.826) ^c1 |
| `noise` | 0.000 (0.5) | 0.729 ± 0.007 (0.723 / 0.728 / 0.737) ^c3 | 0.731 ± 0.007 (0.725 / 0.729 / 0.739) ^c3 |
| `leak` | 0.899 (0.5) | 0.895 ± 0.006 (0.888 / 0.900 / 0.897) | 0.896 ± 0.002 (0.897 / 0.896 / 0.894) |

**2. Pre-trained minus from scratch, on the same draw** (Dice; floor 0.010)

| a minus b | k = 2: mean ± SD (draw 0 / 1 / 2) → reading | k = 4: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|
| `noise` minus from scratch | -0.093 ± 0.003 (-0.094 / -0.095 / -0.089) → **down** ^c4 | -0.082 ± 0.012 (-0.068 / -0.091 / -0.087) → **down** ^c4 | carried, down |
| `leak` minus from scratch | +0.073 ± 0.003 (+0.071 / +0.077 / +0.071) → **up** ^c1 | +0.083 ± 0.019 (+0.104 / +0.076 / +0.068) → **up** ^c1 | carried, up |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- `noise`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- `leak`: speaks for better use of labels: the gain remains at k = 4 and the gain is well above a point or two at k = [2, 4]

**3. One pre-trained start minus another, on the same draw** (Dice)

| a minus b | k = 2: mean ± SD (draw 0 / 1 / 2) → reading | k = 4: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|
| `leak` minus `noise` | +0.166 ± 0.006 (+0.165 / +0.172 / +0.160) → **up** ^c3 | +0.165 ± 0.009 (+0.172 / +0.167 / +0.155) → **up** ^c3 | carried, up |

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; Dice; mean ± SD over the draws)

| | k = 2 | k = 4 |
|---|---|---|
| from scratch | 0.822 ± 0.005 | 0.813 ± 0.017 |
| `noise` | 0.729 ± 0.007 | 0.731 ± 0.007 |
| `leak` | 0.895 ± 0.006 | 0.896 ± 0.002 |
| `noise` minus from scratch | -0.093 ± 0.003 (-0.094 / -0.095 / -0.089) | -0.082 ± 0.012 (-0.068 / -0.091 / -0.087) |
| `leak` minus from scratch | +0.073 ± 0.003 (+0.071 / +0.077 / +0.071) | +0.083 ± 0.019 (+0.104 / +0.076 / +0.068) |
| `leak` minus `noise` | +0.166 ± 0.006 (+0.165 / +0.172 / +0.160) | +0.165 ± 0.009 (+0.172 / +0.167 / +0.155) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | clDice | cl-F1@1 | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|
| from scratch | 2 | 0.5 / 0.55 / 0.5; 0.5 / 0.55 / 0.5 | 0.974 | 0.956 | 0.060 | 0.052 | 0.5476 / 0.7333 / 0.5338 | 4.6e-02 / 2.7e-05 / 2.7e-05 CEILING in 1 | - |
| from scratch | 4 | 0.5 / 0.65 / 0.5; 0.5 / 0.65 / 0.5 | 0.969 | 0.953 | 0.060 | 0.052 | 0.5484 / 0.8678 / 0.5341 | 2.7e-05 / 2.7e-05 / 2.7e-05 CEILING in 1 | - |
| `noise` | 0 | 0.5 | 0.000 | 0.000 | 0.000 | 0.052 | 0.4382 | 2.7e-05 | |
| `noise` | 2 | 0.45 / 0.45 / 0.45; 0.45 / 0.45 / 0.45 | 0.932 | 0.902 | 0.068 | 0.052 | 0.4906 / 0.4894 / 0.4904 | 3.1e-02 / 2.6e-02 / 3.0e-02 CEILING in 3 | +0.729 |
| `noise` | 4 | 0.45 / 0.45 / 0.45; 0.45 / 0.45 / 0.45 | 0.925 | 0.900 | 0.065 | 0.052 | 0.4897 / 0.4903 / 0.4906 | 2.4e-02 / 2.4e-02 / 3.3e-02 CEILING in 3 | +0.731 |
| `leak` | 0 | 0.5 | 0.989 | 0.974 | 0.055 | 0.052 | 1.0000 | 2.7e-05 | |
| `leak` | 2 | 0.55 / 0.7 / 0.7; 0.55 / 0.7 / 0.7 | 0.983 | 0.966 | 0.054 | 0.052 | 1.0000 / 1.0000 / 1.0000 | 1.1e-04 / 8.1e-05 / 5.4e-05 | -0.004 |
| `leak` | 4 | 0.65 / 0.65 / 0.65; 0.65 / 0.65 / 0.65 | 0.985 | 0.969 | 0.055 | 0.052 | 1.0000 / 1.0000 / 1.0000 | 2.7e-05 / 5.4e-05 / 5.4e-05 | -0.003 |
