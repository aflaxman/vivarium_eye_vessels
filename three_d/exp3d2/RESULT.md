# Second 3D training test (3D-2): the result

Read once, on 30 December 2026, 08:08 UTC, by `code/evaluate.py read`, as `protocol/protocol.md` says.
Everything is simulated: nothing here is a statement about a real scan.

**Question 1: worse.** Under other vessels a network that was taught on many made-up kinds of depth
effects, but never on the kind of the test, scores 0.812; the best method without training, whose
numbers were set on that very kind, 0.845. The difference is -0.033 (90 % range -0.042 to -0.023).

**Question 2: large cost.** The same network taught on the kind of the test scores 0.976. That is
0.164 more (0.154 to 0.174).

24 test eyes, two scans each; the score is 2PR / (P + R) with a tolerance of one voxel, from 0 to 1.
Six trainings of each arm.

| region | taught on other kinds (R) | taught on the kind of the test (H) | without training | R less without | H less R | H less without |
|---|---|---|---|---|---|---|
| under another vessel (the main one) | 0.812 | 0.976 | 0.845 | -0.033 (-0.042 to -0.023) | +0.164 (0.154 to 0.174) | +0.131 (0.123 to 0.139) |
| under a vessel of 10 um or more | 0.750 | 0.959 | 0.755 | -0.006 (-0.018 to +0.007) | +0.209 (0.196 to 0.222) | +0.204 (0.193 to 0.214) |
| the whole volume | 0.917 | 0.992 | 0.817 | +0.101 (0.093 to 0.108) | +0.075 (0.069 to 0.080) | +0.175 (0.169 to 0.181) |

Only the first row decides the two words. Under another vessel, arm R lies below the method without
training in 23 of the 24 eyes; in the whole volume it lies above it in all 24, and arm H does so in
every region and every eye.

| under another vessel | precision | recall | Dice, voxel on voxel |
|---|---|---|---|
| taught on other kinds (R) | 0.707 | 0.955 | 0.298 |
| taught on the kind of the test (H) | 0.970 | 0.981 | 0.638 |
| without training | 0.824 | 0.869 | 0.281 |

16,000 steps instead of 8,000 gave arm R 0.006 more and arm H 0.002.

## What was looked at after the reading

It decides nothing.

- *The threshold is not the reason.* With the best threshold for the test scans themselves, which
  nobody could know, arm R would score 0.813 (`after/threshold.py`).
- *Arm R finds the vessels and marks false signal as well.* It finds 95 % of the vessels under others,
  more than the method without training, but 29 % of its marks there are wrong. The pictures of one eye
  (`after/pictures/`) show where: below the vessels of the upper layers, above all in the ring round the
  avascular zone, where the upper capillaries have nothing under them. In the test a thin vessel throws
  down about half of its signal, in the scans that arm R learned from about a fifth (section 3 of the
  protocol). The eye is the one in the middle of the 24 by the difference of question 1, the networks
  are the ones in the middle of their six (`after/middle.py`).

## What it does not say

- Nothing about a real scan. The effects along depth are assumed, and the kind of the test is one of many.
- Nothing about sick eyes, other devices or fields, or larger networks.
- One model grew the eyes of training and test: a network may have learned its habits. How much that
  helped is not measured.
- The method without training had an advantage that it would not have on a new device: its numbers were
  set on scans of the kind of the test.

## The files

`scores/result.json` holds every number, eye by eye and seed by seed; `scores/test_held/` the counts at
all thresholds; `data/test_eyes.json` the seeds of the test eyes; `runs/` the records and the weights.
The volumes and the networks of the eyes are not here; `test_rest.sh` and the code make them again.
