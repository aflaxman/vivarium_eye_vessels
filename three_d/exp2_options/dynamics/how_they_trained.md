# How the trainings of 3D-1 ran, from their own records

Written 2026-12-06 03:43 UTC. Made by `write_up.py` from `curves.json`, which `curves.py` makes from the frozen records of the queue. Both can be run again.

**Read.** Of each of the 50 trainings under `three_d/exp1/harness/runs`: `record.json`, of which ten keys were kept (`curve`, `loss_first`, `loss_last`, `fixed_windows_lumen_loss`, `steps`, `rate`, `seconds`, `seconds_a_step_median`, `started`, `finished`), and `log.jsonl`. Beside them `trained_out.json`, `queue.log`, the harness's `train.py`, `nets.py` and `data.py`, and what the protocol (4.2, 6, 8), its addenda and `COORDINATOR.md` say on the guard.

**Not read.** `scores.json`, a making, any answers, the keys `threshold` and `test` that the queue added to a record, any file of a test eye.

**What the numbers are.** Every number here is of the training side: a loss on the volumes that an arm was trained on, or a time. None is a score. None comes from a test eye or from a threshold field. The loss of an arm is taken on its own training volumes, so the level of one arm's loss cannot be held against another's: nothing here says which arm does better. 3D-1 decided nothing. Where a number is used below to plan a successor, it is pilot information from an experiment that decided nothing.

**Words.**
- *Rate*: the learning rate, the size of the change of the weights in one step. *Schedule*: how the rate runs over the steps of a training.
- *Twin*: the same arm and seed trained again from its first weights, with twice the steps (protocol, 4.2).
- *A-scan*: one column of a volume along depth. *Lumen, kind, tail*: the three things a 3D network answers for a voxel (inside a vessel or not; artery, vein or capillary; the copy that a vessel leaves below itself in depth).
- *sd*: standard deviation. *se*: standard error.
- *The loss of the guard*: `fixed_windows_lumen_loss` of a record. The lumen loss (cross-entropy plus soft Dice) on 64 fixed windows of the arm's own training volumes, without changes of the values, after the last step. One number a run.
- *The batch loss*: the lumen loss of the batches that the network was trained on, with the changes of the values (turns, gamma, blur, noise, gain). `log.jsonl` has its mean over every 50 steps.
- *Ratio*: a loss after twice the steps over the loss before. The line of the guard is 0.95: at or above it an arm is 'trained out' (protocol, 4.2).

Measured, assumed and judged are kept apart: a sentence that is not marked is measured or is arithmetic on what was measured; *assumed* and *judgement* are written where they apply.

## In short

1. With each doubling of the steps the loss of the guard fell by 3.0 to 5.8 % in the 3D arms and by 2.3 to 3.0 % in the 2D references (seed 0, both doublings). Fitted over all runs of an arm the fall is 5.8 % for R and 5.5 % for H; by seed 0 alone, as the mean of its two doublings, 5.3 and 4.7 %. The line of the guard allows 5 %.
2. A power of the steps describes the three lengths of every arm within the noise (exponent 0.07 to 0.11 for the 3D arms, 0.04 for 2D-V). A slowing of the fall is not shown: the second ratio less the first is +0.005 with a standard error of 0.007 (mean of five 3D arms).
3. By that power the loss of the guard of R would be about 0.281 after 16,000 steps and 0.265 after 32,000 (it was 0.299 after 8,000; by seed 0's own two ratios 0.283 and 0.268). Everything between these numbers and no further fall is open: one run of 8,000 steps an arm, and no run longer.
4. One ratio of the guard moves by 0.011 (sd) from seed to seed. 10 of the 11 ratios of the 3D arms lay within 0.012 of the line. At 2,000 steps the twins that seeds 1 and 2 also have give the other word for H (two seeds of three 'not trained out') and for X (two of three 'trained out'); R, N and Z lie below the line on all three seeds. At 4,000 steps there is one twin an arm, and R, H, N, Z lie within 0.006 of the line: there the word of an arm is close to a coin.
5. Doubling the steps stretches the whole schedule by two. The twin starts from the same first weights and draws other windows. At the step where a shorter run ended, the batch loss of a run twice as long was within 1.6 % of the shorter run's end, though its rate stood at 55 % of the top and not at 1 %. The batch loss followed the steps done; the end of the schedule bought nothing that these logs show.
6. The line cannot be met with any assurance at a length that this machine can run. If the fall does not slow, the true ratio of R stays at 0.942 to 0.947 and that of H at 0.945 to 0.953: a twin then gives the word 'trained out' with a chance of 0.23 to 0.41 for R and 0.32 to 0.60 for H, at every length. If the fall slows as the mean of five arms says, the chance for R is 0.39 to 0.59 at 8,000 steps, 0.57 to 0.76 at 16,000 and 0.74 to 0.88 at 32,000, whose twin of 64,000 steps takes 5.3 hours. A row needs the word for each of its arms.
7. The guard read the lumen loss only. In the batches of the arms trained on eyes the kind loss fell by 12 to 24 % with each doubling and the tail loss by 4 to 11 % (R0: 23 %), against 3 to 6 % for the lumen loss. The output for the vessel kind was further from its end than the number of the guard says.
8. A seed is the first weights, the same for every 3D arm. Seed 0 ended lowest in 5 of 6 3D arms at 2,000 steps (1.8 % below the mean of the seeds). The guard read seed 0 alone.
9. A 3D step took 0.26 to 0.34 s by run (median 0.30), a 2D step about 0.08 to 0.09 s. One 3D training: 0.67 hours for 8,000 steps (measured: 0.60 to 0.69), about 1.3 for 16,000 and 2.7 for 32,000. Thresholds, test eyes and rules took 0.9 of the queue's 13.6 hours and do not grow with the steps.

![The lumen loss against the step, every arm](curves.png)

## 1. What was trained, and how

From `train.py` and `nets.py`. The 3D network is a U-Net of 88,869 parameters (widths 8, 16, 32). A step takes 2 windows of 16 x 64 x 64: 8,192 A-scans. A 2D reference takes 4 windows of 96 x 96: 36,864 A-scans, 4.5 times as many. The optimiser is AdamW (weight decay 0.0001), the top rate 0.002, with two threads. The loss that is minimised is lumen + 0.5 kind + 0.5 tail (2D: lumen + 0.5 kind + 0.5 large + 0.5 capillary). The last weights are kept and no others.

50 trainings: three seeds of 2,000 steps for each of eight arms (24); a twin of 4,000 steps of seed 0 for each arm (8); seeds 1 and 2 at 4,000 steps for R, H, N, Z, X and 2D-V (12); a twin of 8,000 steps of seed 0 for those six (6). R0 and 2D-P have nothing beyond their twin of 4,000 steps. Every log is the curve of its record (checked: true).

## 2. The loss of the guard at 2,000, 4,000 and 8,000 steps

Seed 0, as the guard read it. Source: `record.json`, key `fixed_windows_lumen_loss`, of the runs `{arm}_s0`, `{arm}_s0_4000`, `{arm}_s0_8000`; the ratios and words are those of `trained_out.json` to the last digit (largest difference 0.0). In `curves.json`: `guard`.

| arm | loss at 2,000 | at 4,000 | at 8,000 | ratio 2,000 to 4,000 | word at 2,000 | ratio 4,000 to 8,000 | word at 4,000 |
|---|---|---|---|---|---|---|---|
| R | 0.3328 | 0.3153 | 0.2987 | 0.9474 | not trained out | 0.9474 | not trained out |
| H | 0.3601 | 0.3464 | 0.3271 | 0.9619 | trained out | 0.9442 | not trained out |
| N | 0.4092 | 0.3870 | 0.3698 | 0.9457 | not trained out | 0.9555 | trained out |
| Z | 0.3305 | 0.3113 | 0.2959 | 0.9420 | not trained out | 0.9505 | trained out |
| X | 0.3505 | 0.3310 | 0.3210 | 0.9443 | not trained out | 0.9699 | trained out |
| R0 | 0.3276 | 0.3134 | - | 0.9564 | trained out | - | - |
| 2D-V | 0.3761 | 0.3649 | 0.3566 | 0.9702 | trained out | 0.9772 | trained out |
| 2D-P | 0.2839 | 0.2757 | - | 0.9711 | trained out | - | - |

H was 'trained out' at 2,000 steps by its own ratio and was trained again all the same, because a row that holds it against R needs both arms at the same length (4.2). At 4,000 steps H was the one 3D arm besides R that was not.

The same loss for all three seeds, with the ratio that each seed would have given. A run of 4,000 steps of seed 1 or 2 is a twin of that seed in every respect. Spread is the standard deviation over the mean. In `curves.json`: `spread_between_seeds`, `ratios_by_seed`.

| arm | loss at 2,000, seeds 0, 1, 2 | spread % | loss at 4,000, seeds 0, 1, 2 | spread % | ratio by seed | mean | sd |
|---|---|---|---|---|---|---|---|
| R | 0.3328, 0.3406, 0.3369 | 1.2 | 0.3153, 0.3169, 0.3185 | 0.5 | 0.947, 0.930, 0.945 | 0.941 | 0.009 |
| H | 0.3601, 0.3705, 0.3689 | 1.5 | 0.3464, 0.3448, 0.3480 | 0.5 | 0.962, 0.931, 0.943 | 0.945 | 0.016 |
| N | 0.4092, 0.4168, 0.4114 | 0.9 | 0.3870, 0.3927, 0.3898 | 0.7 | 0.946, 0.942, 0.948 | 0.945 | 0.003 |
| Z | 0.3305, 0.3615, 0.3465 | 4.5 | 0.3113, 0.3285, 0.3220 | 2.7 | 0.942, 0.909, 0.929 | 0.927 | 0.017 |
| X | 0.3505, 0.3502, 0.3541 | 0.6 | 0.3310, 0.3343, 0.3366 | 0.8 | 0.944, 0.954, 0.951 | 0.950 | 0.005 |
| R0 | 0.3276, 0.3361, 0.3412 | 2.0 | 0.3134, -, - | - | 0.956, -, - | - | - |
| 2D-V | 0.3761, 0.3753, 0.3779 | 0.4 | 0.3649, 0.3628, 0.3673 | 0.6 | 0.970, 0.967, 0.972 | 0.970 | 0.003 |
| 2D-P | 0.2839, 0.2823, 0.2850 | 0.5 | 0.2757, -, - | - | 0.971, -, - | - | - |

## 3. The lumen loss along each run

The batch loss, from `log.jsonl` (key `lumen`). 'End' is the mean over the last tenth of the steps of a run, and over the seeds that have the length. One point of a log (the mean of 50 steps) moves by about 1.8 % from the next, late in a run. In `curves.json`: `along_the_runs`, and under `curves` every point.

| arm | batch loss, end of 2,000 | end of 4,000 | end of 8,000 | ratio 2,000 to 4,000 | ratio 4,000 to 8,000 | run of 4,000 at step 2,000 over end of 2,000 | run of 8,000 at step 4,000 over end of 4,000 |
|---|---|---|---|---|---|---|---|
| R | 0.373 | 0.356 | 0.341 | 0.954 | 0.959 | 1.003 | 0.987 |
| H | 0.412 | 0.394 | 0.378 | 0.955 | 0.962 | 0.994 | 0.984 |
| N | 0.447 | 0.428 | 0.410 | 0.957 | 0.957 | 0.993 | 0.998 |
| Z | 0.387 | 0.372 | 0.350 | 0.961 | 0.941 | 1.005 | 0.989 |
| X | 0.395 | 0.378 | 0.367 | 0.955 | 0.973 | 0.989 | 1.002 |
| R0 | 0.372 | 0.355 | - | 0.955 | - | 1.016 | - |
| 2D-V | 0.427 | 0.416 | 0.414 | 0.973 | 0.994 | 0.996 | 1.012 |
| 2D-P | 0.333 | 0.320 | - | 0.961 | - | 0.992 | - |

Three things show.

- **The loss falls to the last step.** In no run does it turn up: the lowest mean over 200 steps lies at 0.74 of the run or later in all 50 runs.
- **The batch loss follows the steps done, not the place in the schedule.** The last two columns hold a longer run, at the step where the shorter run ended, against the end of the shorter run. There the rate of the longer run stands at 55 % of the top, the rate of the shorter at 1 %. The 14 numbers lie between 0.984 and 1.016; their mean is 0.997 and their standard deviation 0.009. So the end of a schedule, where the rate is near nothing, left the batch loss no lower than a run that was still at more than half its top rate.
- **The loss of the guard falls faster than the batch loss.** For R the loss of the guard was 0.903 of the batch loss at the end of 2,000 steps, 0.891 at 4,000 and 0.876 at 8,000; the share falls with the length in every arm but 2D-P. By the batch loss the five 3D arms with three lengths lie on the other side of the line from 2,000 to 4,000 steps (ratios 0.954 to 0.961, where the loss of the guard has 0.927 to 0.950 as the mean of three seeds). The fixed windows have no changes of the values; the network came to fit such windows faster than changed ones. Which loss a guard reads decided its word here.

The parts of the loss, as the fall in % with each doubling (batch loss, end of the runs, mean of the seeds). The guard reads the first part only.

| arm | lumen: 2,000 to 4,000 | 4,000 to 8,000 | kind: 2,000 to 4,000 | 4,000 to 8,000 | tail (2D: large): 2,000 to 4,000 | 4,000 to 8,000 | whole loss: 2,000 to 4,000 | 4,000 to 8,000 |
|---|---|---|---|---|---|---|---|---|
| R | 4.6 | 4.1 | 18.6 | 15.7 | 11.4 | 8.1 | 9.5 | 7.5 |
| H | 4.5 | 3.8 | 18.3 | 19.0 | 10.4 | 9.3 | 8.7 | 7.9 |
| N | 4.3 | 4.3 | 3.5 | 5.8 | 6.5 | 7.3 | 4.5 | 5.3 |
| Z | 3.9 | 5.9 | 24.1 | 13.1 | 7.6 | 7.4 | 9.7 | 7.7 |
| X | 4.5 | 2.7 | 20.3 | 12.0 | 8.3 | 3.7 | 8.7 | 4.7 |
| R0 | 4.5 | - | 14.4 | - | 23.3 | - | 13.7 | - |
| 2D-V | 2.7 | 0.6 | 5.5 | 11.8 | 7.0 | 10.8 | 3.4 | 3.2 |
| 2D-P | 3.9 | - | 7.4 | - | 8.8 | - | 4.9 | - |

In the arms that were trained on eyes (R, H, Z, X, R0) the kind loss fell by 12 to 24 % with each doubling. For R it went from 0.344 to 0.280 to 0.236. The kind loss fell about 4 times as fast (2 to 6 times by arm and doubling) as the lumen loss of the same batches. *Judgement:* the output for the vessel kind was much further from its end than the lumen output, and a guard on the lumen loss does not see that.

## 4. Is a power of the steps a fair description?

**The loss of the guard at three lengths.** A straight line of ln(loss) against ln(steps), by least squares over every run of an arm (seven runs; four for R0 and 2D-P). The standard error takes the noise of one run from the spread between seeds (3D arms but Z: 1.4 % at 2,000 steps and 0.65 % at 4,000; Z: 4.5 and 2.7 %; 2D: 0.43 and 0.61 %), and *assumes* the noise at 8,000 steps to be that at 4,000. In `curves.json`: `power_of_the_steps`, `noise_of_the_guard`.

| arm | runs | fall a doubling, % | ratio a doubling | exponent | loss at 8,000 over the power through 2,000 and 4,000 | that, in sd of its noise |
|---|---|---|---|---|---|---|
| R | 7 | 5.8 | 0.942 (se 0.005) | 0.087 | 1.002 | 0.2 |
| H | 7 | 5.5 | 0.945 (se 0.005) | 0.082 | 0.999 | -0.1 |
| N | 7 | 5.4 | 0.946 (se 0.005) | 0.079 | 1.004 | 0.3 |
| Z | 7 | 7.5 | 0.925 (se 0.018) | 0.112 | 0.996 | -0.1 |
| X | 7 | 4.6 | 0.954 (se 0.005) | 0.068 | 1.012 | 1.0 |
| R0 | 4 | 6.4 | 0.936 (se 0.010) | 0.096 | - | - |
| 2D-V | 7 | 2.8 | 0.972 (se 0.003) | 0.040 | 1.008 | 0.8 |
| 2D-P | 4 | 2.8 | 0.972 (se 0.006) | 0.042 | - | - |

The last two columns are the test of the form: the loss at 8,000 steps against the power drawn through the means at 2,000 and 4,000. Every arm lies within one standard deviation of its noise. So a power of the steps is a fair description of what was measured. It is a weak test: three lengths, and one run at the longest.

One fault of these fits has to be known. The longest length has seed 0 alone, and seed 0 ran low (section 5.2: 1.0 % below the mean of the seeds at 4,000 steps). Held against three seeds at the shorter lengths that makes a fitted fall a little too steep. By seed 0 alone the ratio a doubling, as the mean of its two doublings, is R 0.947, H 0.953, N 0.951, Z 0.946, X 0.957, 2D-V 0.974. The truth of an arm lies between its two numbers or near them.

**Does the fall slow?** Three views, none of them sharp. (a) The guard's own two ratios, seed 0: the second less the first is R +0.000, H -0.018, N +0.010, Z +0.009, X +0.026; mean +0.0052, standard error 0.0071. (b) The ends of the batch loss (table of section 3), the same difference: R +0.005, H +0.006, N -0.001, Z -0.019, X +0.018; mean +0.0018. (c) The curve inside the run of 8,000 steps, 140 points from step 1,000 on:

| arm | ratio a doubling, steps 1,000 to 8,000 | spread about the line, % | square term over its se | the same from step 2,000 | next doubling, with the square term | next doubling, with the best floor | floor that fits, as a share of the loss at the end |
|---|---|---|---|---|---|---|---|
| R | 0.951 (se 0.002) | 2.0 | 1.4 | 2.0 | 0.964 | 0.958 | 0.00 to 0.87 |
| H | 0.956 (se 0.003) | 2.7 | 0.6 | 2.4 | 0.963 | 0.958 | 0.00 to 0.83 |
| N | 0.961 (se 0.002) | 2.0 | 2.1 | 1.2 | 0.981 | 0.968 | 0.00 to 0.91 |
| Z | 0.951 (se 0.002) | 2.2 | 4.2 | 1.8 | 0.992 | 0.969 | 0.70 to 0.94 |
| X | 0.964 (se 0.002) | 1.9 | 0.6 | 0.9 | 0.970 | 0.966 | 0.00 to 0.87 |
| 2D-V | 0.976 (se 0.002) | 2.0 | 1.7 | 0.8 | 0.993 | 0.977 | 0.00 to 0.89 |

Inside a run of 8,000 steps the batch loss of a 3D arm fell by a ratio of 0.951 to 0.964 a doubling. The square term, which says whether the fall slows, is above zero in all six runs (1.4, 0.6, 2.1, 4.2, 0.6, 1.7 standard errors). That speaks for a slight slowing. But inside one run the rate falls towards the end, which by itself slows the last steps; these fits cannot part the two. A floor under the loss fits anywhere from none to nine tenths of the last loss (Z from step 1,000: 0.70 to 0.94). In `curves.json`: `inside_the_runs`.

**At 16,000 and 32,000 steps.** The loss of the guard, for a fresh training of that length with the same schedule stretched. 'A power of the steps' is the fitted line; its range is two standard deviations for one new run, by the noise alone. 'Slowing' lets the ratio rise by the five arms' mean (+0.0052) with every further doubling, 'slowing much' by that mean plus two standard errors (+0.0194); both start from seed 0 at 8,000 steps and are *judgement*, not fits.

| arm | at 8,000 (measured, seed 0) | 16,000: a power of the steps (one new run) | 16,000: slowing | 16,000: slowing much | 32,000: a power of the steps (one new run) | 32,000: slowing | 32,000: slowing much |
|---|---|---|---|---|---|---|---|
| R | 0.299 | 0.281 (0.274 to 0.288) | 0.283 | 0.287 | 0.265 (0.256 to 0.274) | 0.269 | 0.281 |
| H | 0.327 | 0.309 (0.301 to 0.317) | 0.311 | 0.315 | 0.292 (0.282 to 0.302) | 0.297 | 0.310 |
| N | 0.370 | 0.349 (0.341 to 0.358) | 0.352 | 0.357 | 0.331 (0.319 to 0.343) | 0.337 | 0.352 |
| Z | 0.296 | 0.274 (0.249 to 0.302) | 0.275 | 0.280 | 0.254 (0.223 to 0.289) | 0.258 | 0.270 |
| X | 0.321 | 0.305 (0.297 to 0.313) | 0.308 | 0.312 | 0.291 (0.281 to 0.301) | 0.297 | 0.310 |
| 2D-V | 0.357 | 0.346 (0.339 to 0.353) | 0.349 | 0.354 | 0.336 (0.328 to 0.344) | 0.343 | 0.354 |

How uncertain this is. The range in brackets is the small part: it knows the noise of a run and nothing else. The large part is the form. Between 'a power of the steps' and 'no further fall' (the number at 8,000 steps) nothing is ruled out by what was measured: each arm has one run at 8,000 steps and none beyond, and the schedule is stretched with the steps, so no run shows what a longer one does after its own last step. For R that is 0.265 to 0.299 at 32,000 steps. By seed 0's own two ratios carried on, R would stand at 0.283 and 0.268, H at 0.312 and 0.297. *Judgement:* the likeliest is the power or a little above it.

## 5. The guard itself

### 5.1 What the schedule does when the steps are doubled

`train.py`, `rate_factor(step, steps)`: for the first 5 % of the steps the rate rises in a line from nearly nothing to the top rate; after that it falls as half a cosine to 1 % of the top at the last step. Both parts are given as shares of the whole. So with twice the steps every part lasts twice as long, and nothing else changes: the top rate, the last rate and the shape are the same. In `curves.json`: `fixed_by_the_code.schedule`.

| steps | warm-up steps | steps at half the top rate or more | steps below a tenth of it, after warm-up | sum of the rate over the run, in steps at the top rate | rate at half the run, share of the top | rate at the last step | passes over the 30 volumes, 3D | 2D |
|---|---|---|---|---|---|---|---|---|
| 2,000 | 100 | 1,008 | 370 | 1,010 | 0.55 | 0.000020 | 5.9 | 26.6 |
| 4,000 | 200 | 2,014 | 740 | 2,020 | 0.55 | 0.000020 | 11.8 | 53.2 |
| 8,000 | 400 | 4,026 | 1,481 | 4,039 | 0.55 | 0.000020 | 23.6 | 106.4 |
| 16,000 | 800 | 8,050 | 2,963 | 8,077 | 0.55 | 0.000020 | 47.3 | 212.7 |
| 32,000 | 1,600 | 16,099 | 5,927 | 16,153 | 0.55 | 0.000020 | 94.6 | 425.5 |

The twin is another training, not the same one carried on. It has the first weights of its seed (`set_seed(seed)` before the network is built) and a generator of windows of its own (`[arm, seed, steps]`). So a ratio of the guard holds two things at once: twice the steps at every rate, and another draw of windows and changes. The second is noise.

With such a schedule a longer run is a better-trained network at every length that was tried. 'Falls by less than 5 % when the steps are doubled' then asks that the curve of loss against steps has flattened to an exponent below 0.074 (2 to the power -0.074 is 0.95). The fitted exponents of the 3D arms are 0.068 to 0.112.

### 5.2 How much of a ratio is noise

The guard has one run at each length. The other seeds say how far such a ratio moves: the three ratios of an arm from 2,000 to 4,000 steps (table of section 2) have a standard deviation of R 0.009, H 0.016, N 0.003, Z 0.017, X 0.005, 2D-V 0.003. Pooled over the five 3D arms: **0.0114**. From 4,000 to 8,000 steps it is not measured; the spread between seeds was 0.60 times as large at 4,000 steps as at 2,000, so it is *assumed* to lie between 0.0068 and 0.0114. A part of the spread is shared by the arms of a seed (the ratios of seeds 0, 1 and 2 lie at +0.007, -0.008, +0.002 about the mean of their arm); with that part taken out a ratio still moves by 0.0094.

Against that noise, seed 0 lay this far from the line (ratio less 0.95): R -0.003, -0.003; H +0.012, -0.006; N -0.004, +0.005; Z -0.008, +0.001; X -0.006, +0.020; R0 +0.006; 2D-V +0.020, +0.027; 2D-P +0.021. 10 of the 11 ratios of the 3D arms lie within 0.012 of the line, about one standard deviation. The two 2D references lie 0.020 to 0.027 above it, with a noise of 0.003: for them the line was not close.

What the other seeds would have said at 2,000 steps: R: not trained out, not trained out, not trained out; H: trained out, not trained out, not trained out; N: not trained out, not trained out, not trained out; Z: not trained out, not trained out, not trained out; X: not trained out, trained out, trained out; 2D-V: trained out, trained out, trained out.

The chance of the word 'trained out', by the true ratio of an arm and the noise of its measurement (*arithmetic on a normal spread*). In `curves.json`: `the_line`.

| true ratio of the arm | one twin, sd 0.0114 (measured) | one twin, sd 0.0068 | mean of three twins, sd measured |
|---|---|---|---|
| 0.930 | 0.04 | 0.00 | 0.00 |
| 0.940 | 0.19 | 0.07 | 0.06 |
| 0.945 | 0.33 | 0.23 | 0.22 |
| 0.950 | 0.50 | 0.50 | 0.50 |
| 0.955 | 0.67 | 0.77 | 0.78 |
| 0.960 | 0.81 | 0.93 | 0.94 |
| 0.965 | 0.91 | 0.99 | 0.99 |
| 0.970 | 0.96 | 1.00 | 1.00 |
| 0.980 | 1.00 | 1.00 | 1.00 |

An arm whose true ratio is 0.945, as R's and H's fitted ratios nearly are, is called 'trained out' about one time in three. R stands in every row. *Assuming* the same true ratio at both doublings and draws that do not depend on each other, the chance that R passes at neither 2,000 nor 4,000 steps, so that no row has a word, is 0.45 to 0.51. The two ratios share the run of 4,000 steps, so they lean against each other; with that the chance is 0.39 to 0.46. The chance of a word for a row of R and another 3D arm is 0.16 to 0.21. *Judgement:* for arms that fall by 5 to 6 % a doubling, a line at 5 % made 'every row not decided' about as likely as not, whatever the arms would have shown.

A seed is also a start. Every 3D arm of a seed has the same first weights. At 2,000 steps seed 0 ended lowest in R, H, N, Z, R0 (5 of 6); the seeds lie at -1.8 %, +1.3 %, +0.5 % about the mean of their arm. Shuffling the seeds inside every arm gives as much in 0.7 % of the 7,776 ways. At 4,000 steps: -1.0 %, +0.6 %, +0.4 % (4.9 % of the ways). The twin shares its start with its base, so this does not bias a ratio; it says that three seeds are three starts for the whole experiment. In `curves.json`: `seed_effect`.

### 5.3 What the line would have had to be

For the arms as they trained. By seed 0, as the guard reads: every arm passes at 2,000 steps with a line at 0.942 or below (Z is the lowest), and at 4,000 steps with a line at 0.944 or below (H): a fall of 5.8 % and 5.6 % allowed in the place of 5 %. R alone needs 0.947 at both lengths. For every seed at 2,000 steps: 0.909 (Z, seed 1); without Z 0.930. For an arm with a true ratio of 0.945 to pass nine times in ten, the line would have to lie at 0.930: a fall of about 7 % allowed.

*Judgement:* this is no advice to move the line. A line of 7 % would have passed arms that still fall by 5 to 6 % with every doubling. It would say that their fall is below 7 %, not that a difference between two of them holds. A line drawn after the ratios are known is fitted to them.

### 5.4 Can the line be met at a length that this machine can run?

For R and H. Each number is given twice, for the two readings of where the arm stands: the ratio fitted over all its runs (R 0.942, H 0.945) and the ratio of seed 0 alone (R 0.947, H 0.953). 'Does not slow' keeps the ratio; 'slows' lets it rise by the five arms' mean with every doubling after 8,000 steps (*judgement*). One twin has the measured noise (0.0114). In `curves.json`: `reach_of_the_line`.

| arm | doubling | hours of the twin | ratio if the fall does not slow | chance of 'trained out', one twin | ratio if it slows as the five arms' mean | chance, one twin | chance, mean of three twins (sd low) |
|---|---|---|---|---|---|---|---|
| R | 8,000 to 16,000 | 1.3 | 0.942 to 0.947 | 0.23 to 0.41 | 0.947 to 0.953 | 0.39 to 0.59 | 0.21 to 0.75 |
| H | 8,000 to 16,000 | 1.3 | 0.945 to 0.953 | 0.32 to 0.60 | 0.950 to 0.958 | 0.50 to 0.77 | 0.50 to 0.98 |
| R | 16,000 to 32,000 | 2.7 | 0.942 to 0.947 | 0.23 to 0.41 | 0.952 to 0.958 | 0.57 to 0.76 | 0.70 to 0.98 |
| H | 16,000 to 32,000 | 2.7 | 0.945 to 0.953 | 0.32 to 0.60 | 0.955 to 0.963 | 0.68 to 0.88 | 0.91 to 1.00 |
| R | 32,000 to 64,000 | 5.3 | 0.942 to 0.947 | 0.23 to 0.41 | 0.957 to 0.963 | 0.74 to 0.88 | 0.97 to 1.00 |
| H | 32,000 to 64,000 | 5.3 | 0.945 to 0.953 | 0.32 to 0.60 | 0.960 to 0.969 | 0.82 to 0.95 | 1.00 to 1.00 |
| R | 64,000 to 128,000 | 10.6 | 0.942 to 0.947 | 0.23 to 0.41 | 0.962 to 0.968 | 0.86 to 0.95 | 1.00 to 1.00 |
| H | 64,000 to 128,000 | 10.6 | 0.945 to 0.953 | 0.32 to 0.60 | 0.966 to 0.974 | 0.92 to 0.98 | 1.00 to 1.00 |

The line can be hit at any length, as H hit it at 2,000 steps: the arms stand at it or just below it. It cannot be met with assurance. The word nine times in ten needs a true ratio of 0.959 to 0.965 with one twin, so the fall has to slow by 0.01 to 0.02 from where it is. If it does not slow, that never comes. If it slows as the mean of five arms says (and that mean is itself not told from zero), it comes at 32,000 to 64,000 steps. A row needs the arm on three seeds at that length and the twin at twice the length: for R alone at 32,000 steps that is 8 hours and 5.3 hours, and R is one arm of five. *Judgement:* not on this machine in the time that 3D-1 had; and nothing measured says that the line is met with assurance at any length.

## 6. What the guard is for, and other ways to serve that purpose

Protocol, 4.2: 'A difference between two arms after the same number of steps can be a difference in how far each has come.' The guard answers with a line on each arm by itself: an arm has arrived when its own training loss falls by less than 5 % for twice the steps.

What the records say about that answer. The 3D arms had not arrived by that line, and nothing measured shows them on the way to it: their loss fell by 5 to 6 % with every doubling, at both doublings. The line asks of each arm something that these trainings do not give at any length tried. And it does not ask what a row needs: whether the difference that the row reads would move if both arms were trained on. Two arms that fall at the same rate can hold a steady difference while neither has 'arrived'; two arms that pass the line can still drift apart in a score that the line never saw (the guard read the lumen loss, and the kind loss fell about 4 times as fast (2 to 6 times by arm and doubling)).

Eight ways follow: the five that the task names, and three more. Costs are for this machine at the median pace of 3D-1 (section 7).

### 6.1 A much longer training with a rate that ends near nothing

**What.** Every arm is trained much longer, and the rate falls to nothing at the end, so that the last weights no longer move. A row is read at that length, with no twin or with the guard as it is.

**Cost.** One 3D training: 1.3 hours at 16,000 steps, 2.7 at 32,000 (median pace; 2.3 to 3.1). Five 3D arms on three seeds: 20 and 40 hours. If the guard stays, a twin of twice the length for each of five arms: 13 and 27 hours more.

**What the records of 3D-1 say.** The rate of 3D-1 already ended at 1 % of its top (0.00002), and 370 of 2,000 steps ran below a tenth of the top. The batch loss at the end of a run was within 1.6 % of the batch loss of a run twice as long at the same step. So a rate that ends near nothing was there, and it bought nothing these logs show. What is left of this way is the length. By the power of the steps the loss of the guard of R still falls by 5.3 to 5.8 % from 16,000 to 32,000 steps.

**How it can mislead.**
- Nothing shows that the length is enough. The fall did not slow between 2,000 and 8,000 steps, so a longer run is a better run and not a finished one. Without a guard 'long enough' is a claim; with the same guard the likely end is the same word.
- A 3D arm passes over its 30 training volumes 24 times in 8,000 steps and 95 times in 32,000. It can come to fit its five eyes and not eyes. The training side cannot see that: no loss on a field outside the training was taken along a run.
- If one arm begins to fit its own volumes sooner than another, a long equal length has the same fault turned round: a difference in how far each has over-fitted.

### 6.2 A line on the loss of the threshold eye and not of the training side

**What.** The twin stays. The number held against the line is the lumen loss, or the score itself, on the field that sets the thresholds (eye 6006 in the arm's own family; tube field 7006 for arm N). No training reads that field. A reader of the protocol proposed the score L on the threshold field; the protocol kept the training side, as amendment A10 asks (addendum 1, A.11).

**Cost.** No training more. One pass over the six scans of the field for each run and length. A threshold job of 3D-1, which also searched the thresholds, took 25 to 30 s for a 3D run (49 to 54 s for arm N) and 3 to 4 s for a 2D reference (queue.log).

**What the records of 3D-1 say.** Nothing. A training reads no threshold field (train.py: 'no threshold field, no test eye'). The frozen answers of the runs of 2,000 and 4,000 steps on the threshold fields exist; whoever may open them can say how such a loss moved. This reading did not open them.

**How it can mislead.**
- The line can be met because the network has stopped getting better on a new eye while it still fits its own volumes. The word then means 'more steps do not help', which is what a row needs. But two arms can stop at different places for different reasons, and the word hides that.
- One field of six scans. How far such a ratio moves from run to run is not known here. If it moves as the training side's did (sd 0.011), a line near the arms' own fall is a coin again.
- If the loss on a new eye falls by a power of the steps, as the training loss did, a line of 5 % is missed in the same way.
- The field is used twice: for the thresholds and for the guard.
- Arm N would be held to a tube field. Its word would say that N has arrived on tubes, not on eyes.

### 6.3 Holding the difference between two arms still when the steps are doubled, on the threshold eye

**What.** For a row of arms A and B the number is the difference of their scores on one field outside the training, after T steps and after 2T, on three seeds each. The row is read only where the difference after 2T lies within a tolerance of the difference after T. The tolerance is fixed before. 'Still' has to be shown (the range of the change lies inside the tolerance); a test that found no change does not show it. This asks the protocol's own question: a difference in how far each has come is a difference that moves when both get more steps. A fall that both arms share drops out.

**Cost.** Every arm of the row at two lengths on three seeds. Five 3D arms: 7.5 hours for 2,000 and 4,000 steps, 15 for 4,000 and 8,000, 30 for 8,000 and 16,000. The passes over the field take seconds.

**What the records of 3D-1 say.** The training side cannot say how still the differences were. It says that trainings of the kind this way needs were run in 3D-1 for R, H, N, Z, X and 2D-V at 2,000 and 4,000 steps, three seeds each; R0 and 2D-P have one run of 4,000 steps. (They are no test for a successor: the test eyes are spent.) It also says that the fitted falls of the five 3D arms with three lengths (4.6 to 7.5 % a doubling, standard errors 0.5 to 1.8 points) lie within 1.7 standard errors of each other: on the training side no 3D arm is shown to be further along than another. That is pilot information and says nothing of the scores.

**How it can mislead.**
- Still over one doubling is not still for ever. A difference that shrinks a little with every doubling passes each time. The tolerance has to be small against the margin of the row, and the direction of the change belongs beside the word.
- The change of a difference carries the noise of four means of three runs. Whether three seeds can show 'still' within a useful tolerance depends on how far the scores of the seeds lie apart. That is in the scores, which this reading did not open. With too few seeds the word is 'not shown to hold still', and the row is undecided again, for a better reason.
- The two arms need one field. In 3D-1 the threshold field of an arm is in its own family, and N's is a tube field. A field in the family of the test lets the check see that family. A designer has to name the field; a spent test eye of 3D-1 (6007, 6008) may serve as such a development eye, never as a test.
- A fault that does not change over the doubling tried is not seen.

### 6.4 Early stopping by the threshold eye

**What.** A run is scored on the threshold field every so many steps, and the weights with the best score are kept. Each arm is read at its own best.

**Cost.** The passes. At 25 to 30 s each, 16 of them add 7 to 8 minutes to a run: about 18 % of a 3D run of 8,000 steps, 73 % of one of 2,000. The harness has to keep weights along a run; train.py keeps the last weights only.

**What the records of 3D-1 say.** In no run did the batch loss turn up before the end: its lowest mean over 200 steps lay at 0.74 of the run or later in all 50 runs. If the loss on a new eye runs the same way, the best weights are the last, and early stopping changes nothing but adds a choice. Whether it runs the same way is not known.

**How it can mislead.**
- Where the curve still falls, the best is the last weights or a lucky point near the end. The stop then picks noise.
- The pick is made on the field that also sets the thresholds. Its score there is too good, by another amount for each arm: the field of H is in the family of the test, the field of N is a tube field.
- It does not say how far each arm has come unless the curve on the new eye peaks inside the length.
- The protocol of 3D-1 used the last weights so that nothing is chosen (4.2). This brings a choice into every run.

### 6.5 Reading every row at two lengths and giving a word only where both agree

**What.** The rule of reading is applied to the runs of T steps and again to the runs of 2T. A row has a word where both give the same word. Otherwise the word is 'it depends on the length', with both numbers, as amendment A10 has it for two rates.

**Cost.** As the way before: T and 2T on three seeds for every arm. 7.5 hours for five 3D arms at 2,000 and 4,000 steps, 15 at 4,000 and 8,000.

**What the records of 3D-1 say.** The trainings of 3D-1 at 2,000 and 4,000 steps are this set for six arms. They cannot be read again as a test: the test eyes are spent.

**How it can mislead.**
- Two readings can agree while the difference moves. An arm that is ahead only because it learns faster is ahead after T and after 2T, by less. Agreement does not see the shrinking; it needs the way before beside it.
- Both readings have to pass, so a word is harder to get: with a chance of 0.8 each and nothing shared, 0.64. Seeds and margins have to be planned for both.
- There is a third ending, 'it depends on the length'. It is true and useful, and it is no decision.
- Two lengths are two points. Agreement at 2,000 and 4,000 steps says nothing of 32,000.

### 6.6 The guard as it is, taken on all three seeds

**What.** A twin for each of the three seeds, and the mean of the three ratios held against the line.

**Cost.** Two more twins an arm. 3D-1 trained them at 2,000 steps for six arms: its runs of 4,000 steps of seeds 1 and 2.

**What the records of 3D-1 say.** The mean ratios at 2,000 steps are R 0.941, H 0.945, N 0.945, Z 0.927, X 0.950, 2D-V 0.970. No 3D arm lies above the line. The mean of three moves by 0.0066 (sd). So noise is not what kept the 3D arms from the line: their fall was a little more than 5 %.

**How it can mislead.**
- It makes the word steadier and leaves the question as it was: a line on each arm's own fall, not on what a row reads.

### 6.7 One long run read along its way, in the place of twins

**What.** The loss of the guard is taken every 500 steps inside one run of the longest length. The ratio from T to 2T is read off that one curve.

**Cost.** No training beside the longest run: 8,000 steps in the place of 14,000 for the three lengths of 3D-1. The 64 windows take seconds (all that a job did beside its steps took 6 to 10 s).

**What the records of 3D-1 say.** The batch loss of a longer run, at the step where a shorter run ended, matched the shorter run's end within 1.6 % (14 pairs, mean 0.997). If the loss of the guard does the same, one curve tells what the twins told.

**How it can mislead.**
- It was shown for the batch loss, not for the loss of the guard, which was taken at the end of a run only. One pilot run can check it.
- The loss of the guard stood lower against the batch loss the longer the run (R: 0.903, 0.891, 0.876 of it). It may be the end of the schedule that the fixed windows gain from. Then a point inside a run would not stand for the end of a shorter run.
- It is still a line on an arm's own fall.

### 6.8 No gate: the length stands in every word, with how the difference moved

**What.** Every word says 'after N steps of this training'. Beside it stands the difference after half and after twice the steps. No row is held back.

**Cost.** As for two lengths.

**What the records of 3D-1 say.** Nothing more than for the two ways before.

**How it can mislead.**
- The reader has to judge whether the difference holds. A hasty reader takes the word at one length for the answer. It never ends undecided for this reason: that is its strength and its risk.

*Judgement, for a designer.* The purpose is a statement about a difference, so the check belongs on the difference: the third way, with the fifth as its plain form, on a field that is no test, with a tolerance fixed from the margin of the row before any training. It needs trainings of the kind that 3D-1 ran, every arm at two lengths on three seeds, with eyes of its own for the test. The guard on an arm's own loss measures something else, and at 5 % it sat on the rate at which every 3D arm was still falling. If a guard on the arm's own loss is kept beside it, it should be taken on all three seeds and its line should come from a pilot that has measured a doubling.

## 7. The cost

From `queue.log` (start and end of every job, with the load of the machine) and from the logs (seconds a step, as the mean of every 50 steps). Trainings ran one at a time at nice 5 with two threads, on four processors that three other runs shared. In `curves.json`: `cost`.

| network | steps | trainings | seconds of the job | median | seconds a step, mean of a run |
|---|---|---|---|---|---|
| 3D | 2,000 | 18 | 534 to 695 | 610 | 0.264 to 0.344 |
| 3D | 4,000 | 16 | 1,113 to 1,369 | 1,196 | 0.277 to 0.340 |
| 3D | 8,000 | 5 | 2,161 to 2,482 | 2,353 | 0.269 to 0.309 |
| 2D | 2,000 | 6 | 190 to 342 | 197 | 0.093 to 0.168 |
| 2D | 4,000 | 4 | 320 to 328 | 322 | 0.079 to 0.081 |
| 2D | 8,000 | 1 | 653 | 653 | 0.081 |

**Seconds a step.** 3D: the mean of a run lies between 0.264 and 0.344 s (median 0.298); the median that a record keeps (`seconds_a_step_median`) between 0.251 and 0.353. By arm the median of those medians is R 0.290, H 0.283, N 0.282, Z 0.270, X 0.284, R0 0.322: the arms do not differ in pace beyond what the hour of the day did. 2D: 0.079 to 0.093 s (one run at 0.168: the first training of the queue). A job spent 6 to 10 s beside its steps (3D; 2D 4 to 6).

**The load.** The slowest 3D run took 1.30 times as long a step as the fastest. Inside the runs, 50 steps took between 0.231 and 0.435 s a step. The load that `queue.log` notes at the start and the end of a job (it counts the training's own two threads) ran from 2.6 to 6.4 as the mean of the two; a step took 8 ms more for each 1 of load (correlation 0.33: two looks at the load say little about a run of 10 to 40 minutes). The 12 3D runs that started before 16:45 UTC on 5 December took 0.323 s a step on average, the 27 later ones 0.295. *Judgement:* plan with the median and allow 15 % either way.

**Hours of one training** (steps times the pace of a run, plus what a job spends beside its steps):

| network | steps | hours at the fastest run's pace | at the median run's | at the slowest run's |  |
|---|---|---|---|---|---|
| 3D | 2,000 | 0.15 | 0.17 | 0.19 | measured |
| 3D | 4,000 | 0.29 | 0.33 | 0.38 | measured |
| 3D | 8,000 | 0.59 | 0.67 | 0.77 | measured |
| 3D | 16,000 | 1.17 | 1.33 | 1.53 | worked out |
| 3D | 32,000 | 2.34 | 2.65 | 3.06 | worked out |
| 3D | 64,000 | 4.69 | 5.31 | 6.11 | worked out |
| 2D | 2,000 | 0.05 | 0.05 | 0.09 | measured |
| 2D | 4,000 | 0.09 | 0.10 | 0.19 | measured |
| 2D | 8,000 | 0.18 | 0.21 | 0.38 | measured |
| 2D | 16,000 | 0.35 | 0.41 | 0.75 | worked out |
| 2D | 32,000 | 0.70 | 0.83 | 1.50 | worked out |
| 2D | 64,000 | 1.40 | 1.65 | 3.00 | worked out |

**Hours of a set of trainings** (median pace; arithmetic):

| base steps | five 3D arms, three seeds | a twin of twice the steps for each of five | five 3D arms, three seeds, at the base and at twice | the set of 3D-1's first pass at this base (18 3D runs, 6 3D twins, 6 2D runs, 2 2D twins) |
|---|---|---|---|---|
| 2,000 | 2.5 | 1.7 | 7.5 | 5.5 |
| 4,000 | 5.0 | 3.3 | 15.0 | 11.0 |
| 8,000 | 10.0 | 6.6 | 29.9 | 22.0 |
| 16,000 | 19.9 | 13.3 | 59.7 | 44.0 |

The queue of 3D-1 ran 13.6 hours: 11.8 in 39 3D trainings (140,000 steps), 0.9 in 11 2D trainings (36,000 steps), 0.9 in everything else.

**The jobs that are no training** do not grow with the steps; they grow with the number of runs and of volumes:

| job | jobs | seconds each | seconds in all |
|---|---|---|---|
| rules: search on eye 6006 | 1 | 53 | 53 |
| thresholds: 2D | 9 | 3 to 4 | 29 |
| thresholds: 3D, not N | 27 | 25 to 30 | 726 |
| thresholds: 3D, arm N | 6 | 49 to 54 | 303 |
| the second scorer on the threshold fields | 1 | 43 | 43 |
| the search of the rules against the two scorers | 1 | 142 | 142 |
| rules: the test eyes | 1 | 264 | 264 |
| test eyes: 2D | 9 | 3 to 5 | 37 |
| test eyes: 3D, not N | 27 | 30 to 47 | 1,052 |
| test eyes: 3D, arm N | 6 | 74 to 80 | 458 |
| the second scorer | 1 | 102 | 102 |
| the freeze | 1 | 2 | 2 |

A threshold job reads the six scans of the threshold field and searches the thresholds; a test job read the twelve scans of the two test eyes. Arm N takes about twice as long in both.

## 8. Not known

- The loss of the guard inside a run. It was taken once, after the last step. So it is not known whether the loss of the guard of a longer run, at the step where a shorter run ended, equals the shorter run's end, as the batch loss did.
- How far a ratio from 4,000 to 8,000 steps moves between seeds: one run of 8,000 steps an arm. Taken here as between 0.0068 and 0.0114.
- Whether the fall slows beyond 8,000 steps. No run is longer. The three views (the guard's two ratios, the ends of the batch loss, the curve inside a run of 8,000 steps) allow a fall that does not slow and one that slows a little.
- Any loss on a field outside the training along a run. A training reads no such field. So the training side cannot say whether a network came to fit its own volumes more than eyes, nor whether the loss on a new eye flattens before the training loss.
- What a fall of 5 % of the lumen loss is in the scores of the rows. The scores of the same arms at 2,000 and 4,000 steps hold that; this reading did not open them.
- Why seed 0 trained lower in most 3D arms. The first weights are shared; three seeds cannot tell a lucky start from chance in the windows.
- Why the seeds of arm Z lie three to four times as far apart as those of the other 3D arms.
- The pace of a step on a machine that is free. In the queue the load was never below 1.9; the fastest 50 steps of any 3D run took 0.231 s a step.
- Whether two trainings side by side would finish sooner than one after the other. Not tried.
- How the fall depends on the rate, the batch, the window or the size of the network. One setting was run.
- The memory of a training. It is not among the keys that were read.
- Whether a doubling of the steps had been measured before the line of 5 % was fixed. The trial runs of before the rule are closed to this reading.

## 9. For the coordinator

- The runs of 4,000 steps of seeds 1 and 2 are twins of those seeds in every respect (same first weights as their seed, generator [arm, seed, 4000]). They give two more ratios of the guard at 2,000 steps for R, H, N, Z, X and 2D-V. By them the word of H would be 'not trained out' for two seeds of three and the word of X 'trained out' for two of three. This changes no word of 3D-1 (the rule reads seed 0) and says nothing about an arm: it measures the noise of the guard.
- The words 'trained out' of R0 and of 2D-P rest on one twin each. R0's ratio lies 0.0064 above the line, where one ratio moves by 0.011 between seeds.
- The guard read the lumen loss. A successor that reads rows on the vessel kind should know that the kind loss of the batches fell about 4 times as fast (2 to 6 times by arm and doubling) with each doubling as the lumen loss, in the arms trained on eyes.
- A seed sets the first weights, and every 3D arm of a seed starts from the same weights (train.py: set_seed before nets.build). Differences between arms at the same seed are paired by that; the spread between seeds holds a part that all arms share. With three seeds there are three starts in the whole experiment.
- train.py keeps no weights inside a run. A restart of the machine loses the run that is in flight: up to 40 minutes at 8,000 steps, 2.7 hours at 32,000. No score along a run can be taken from the weights of 3D-1 either: only the last weights exist.
- The first training of the queue (2D-V, seed 0) took 342 s where its two siblings took 199 and 190 s; its slowest 50 steps ran at 0.69 s a step. A queue's first job is no measure of pace.
- The trainings ran at nice 5 with two threads (queue.log; DISCLOSURES, item 6). The paces here are for that setting, on a machine shared with three other runs.
- A cheap pilot would settle three of the unknowns before a protocol is written (judgement): one training of 16,000 steps of the main arm, with the loss of the guard and a loss on a development eye taken every 500 steps. It says whether the fall slows beyond 8,000 steps, whether one curve can stand for the twins, and whether a new eye stops gaining before the training side. About 1.3 hours. It needs a harness that takes these losses along a run; train.py does not.
- This reading used no number of a test eye and none of a threshold field. It opened record.json for ten keys and dropped every other key unread.

## 10. Files

- `how_they_trained.md`: the reading in full, with its tables
- `curves.py`: reads the records and writes curves.json and curves.png; runs in two seconds
- `curves.json`: every number: the guard, the seeds, the fits, the schedule, the cost, and the curve of every run
- `curves.png`: the lumen loss of the batches against the step for the eight arms, the three lengths over each other, with the loss of the guard at the end of each run
- `write_up.py`: writes how_they_trained.md and ../dynamics.json from curves.json
- `../dynamics.json`: the result in full for the next stage
