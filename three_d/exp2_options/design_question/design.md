# A second 3D experiment, question first

One of three designs for the owner. Written 2026-12-06 05:15 UTC. It fixes no protocol; nothing was trained. 3D-1 decided nothing: every number of its test eyes below is a spread, a size without its sign, or a move of one arm against itself: pilot information only, used in sections 2 to 5 and 8.

Sources, all under `three_d/exp2_options`. **P**: `pilot/what_a_successor_must_see.md`, `pilot/spread.json`. **D**: `dynamics/how_they_trained.md`, `dynamics.json`. **K**: `package/what_it_can_supply.md`. **T**: `texts/what_follows.md`. **N**: `design_question/figures.json` and `check_by_draws.json`, my arithmetic on these and a check of the test by draws. *Judgement* marks what is mine.

Words. *Arm*: one kind of training. *Seed*: one training of an arm. *Twin*: a seed trained anew with twice the steps. *Tail*: the copy a vessel's signal leaves below it. *Held family*: depth physics that only the test and arm H use. *Range*: a 90 % confidence range.

## 1. In brief

It asks two things of a small 3D network that is taught the exact voxel labels of simulated eyes: does it find vessels that lie under other vessels, in scans whose depth physics it never saw, better than the best rule (Q1), and how much does it lose against a network taught the test's own physics (Q2)? It trains two arms only, R (physics drawn at random) and H (the test's physics), eight seeds each at 8,000 steps, and reads them once on 24 eyes that are not grown until the rule is fixed. The length is dealt with before a test eye exists: five seeds an arm have a twin of 16,000 steps, the move of each difference with twice the steps is measured on four development eyes and written into the rule, and no guard can take a word away afterwards. Left out are the eye model against tubes, the stack as built, one fixed physics, arteries and veins, and picture against volume; their 3D arms took 63 % of 3D-1's 3D steps (N: `cost.steps_of_3D_1`). It costs 24 to 31 hours of this machine, about a day of building, and 0.6 to 1.0 GB of disk.

## 2. The questions

**One score carries both: U** (protocol, 3.4 and 3.6). It is the Dice (agreement, 0 to 1) of marked against true lumen voxels, counted only where a vessel of 10 um or more lies above in the same A-scan (a column along depth). There a real vessel and the tail of the vessel above look alike, a projection shows neither, and no person can label it. L (all lumen voxels) is printed beside with its range; no word reads it. All scores are in the held family.

**Q1, the gain: R less the best rule, in U, margin 0.05.** A rule is a method without learning; this is the best of 3D-1's seven, its numbers set on the threshold eyes in the held family, which favours it.
- *Pass*: the whole range lies above +0.05. Taught on simulated truth, the network tells vessels from tails under a physics it never saw, better than any rule we could write.
- *Fail*: the whole range lies below +0.05, and H less the rule lies above it. What the truth taught did not carry that far.
- *Why.* If a rule reads what the network finds, simulated 3D truth is not worth making. The other rows of 3D-1 ask how to make the volumes; this one asks whether to.
- *Can it be decided?* Pilot: this difference spread by 0.005 and 0.019 between seeds (4,000 and 2,000 steps), 0.044 between the scans of an eye and 0 between the two eyes (`spread.json`, `2_test_eyes_by_comparison` -> `R-rule.U.all`). With 8 seeds and 24 eyes of 3 scans the range is ±0.010 to ±0.015 (N: `ranges_by_the_parts_of_the_pilot`), and a word comes nine times in ten where the truth lies further than 0.018 to 0.028 from 0.05 (N, by draws). Its size in the pilot was 0.025 at 4,000 steps, and R's own U rose by 0.012 from 2,000 to 4,000 (P, 2.2 and 3.1). So it may end near the margin; the estimate with its range is then the result.

**Q2, the price of not knowing the physics: H less R, in U, margin 0.05** (S2's).
- *Pass*: the whole range lies below +0.05, and H less the rule lies above +0.05. Drawing the physics at random was nearly as good as knowing it.
- *Fail*: the whole range lies above +0.05. What a network learns from these volumes hangs on the depth physics, and those are assumed.
- *Why.* Nobody has measured the depth physics of a clinical device; Q2 says how much the owner's claim hangs on that. And without H a fail of Q1 cannot be read: was there anything to learn?
- *Can it be decided?* Pilot: 0.008 and 0.022 between seeds, 0.040 between the eyes, 0.048 between scans (`H-R.U.all`); range ±0.018 to ±0.022 (N). A word comes nine times in ten where the truth lies further than 0.034 to 0.042 from 0.05 (N, by draws); its size in the pilot was 0.20, four margins (P, 2.2).

**Left out, and what is lost.**

| of 3D-1 | arms saved | lost |
|---|---|---|
| S4, S4-K wiring | N | whether the eye model is needed where random tubes might do (pilot: its margin, 0.02, was the size of its spread: P, 5) |
| S3; S2x | Z; X | whether the stack as built teaches a shortcut (it is never written anyway: T, 1.5); whether one fixed physics carries |
| S5, S4-K depth; R0 | 2D-V, 2D-P; R0 | what a volume adds to a projection, and the weights without tails for real volumes: that stage gets a protocol and arms of its own |
| arteries and veins | - | no word: at the pilot's spread of K2, 0.05 to 0.18, no number of seeds decides (P, 5). K2 is printed |

## 3. The eyes

All eyes are grown by the package's capillary code on its side branch (commit cdc6cc3; the merge commit grew the same bytes for the one eye tried: K, run D): 3 mm at the fovea, flow not solved, about 20 s a field (K, 1.2). Volumes come from the maker of 3D-1 on its frozen copy of the instrument, which reads such an eye as it stands (K, runs B and E): families `random` and `held`, grid 16 x 304 x 304, truth by 3D-1's raster.

| part | eyes (seeds) | scans; families | volumes | use |
|---|---|---|---|---|
| train | 8: 8101 to 8108 | 6; random for R, held for H | 96 | training |
| threshold | 2: 8111, 8112 | 6; random and held | 24 | a network's thresholds in its own family; the rule's numbers in the held one |
| development | 4: 8121 to 8124 | 4; held | 16 | the length stage; never a threshold |
| test | 24: 8201 to 8224 | 3; held | 72 | scores, once |

*Why 24 test eyes of 3 scans.* In the pilot another draw of eyes and scans moved a difference two to three times as far as another seed did, and 3D-1's rule did not read that (P, 1 and 2.4); eyes and scans cost no training. The pilot's part of the eyes rests on two eyes, so part 2 of the protocol confirms 24 or raises it (48 at most) from the spread among the development eyes. Eight training eyes, not five, so that a twin passes less often over the same volumes (D, 5.1); *judgement*.

*Why unseen.* The seeds are named in part 1 and were never grown. The eyes are grown after part 2 is fixed, so nothing is defined with their truth in view and no trial can read them (in 3D-1 both happened: T, 2.4; `three_d/exp1/DISCLOSURES.md`, items 1 and 12). The harness refuses their files to all but the one test job. The coordinator confirms that the seeds were never looked at (K, 5.3).

*The spent eyes 6007 and 6008* take no part: they are prototype eyes. They gave the pilot's spreads; the new programs of the reading may be tried on their frozen scores, and what they print there is no result.

## 4. The training

*Network and training as in 3D-1* (protocol, 4.2; D, 1): the U-Net of 88,869 parameters, the same windows, rate, schedule and loss, the last weights. So the pace (0.30 s a step: D, 7) and, as far as other eyes allow, the pilot's spreads apply. Training seeds 10 to 17 give new first weights, shared by both arms of a seed, so differences are paired.

*8,000 steps* for every training that the test reads: the longest length that 3D-1 ran. A longer run was the better-trained one at every length tried, and R's scores still rose by about 0.01 from 2,000 to 4,000 steps (D, 5.1; P, 3.1), so a short training would understate Q1. Seeds 10 to 14 of both arms have a twin of 16,000 steps. A twin never reads a test eye.

*The guard of 3D-1 is dropped.* Its line asked each arm's training loss to fall by less than 5 % a doubling. The 3D arms fell by 5 to 6 %, and R at 8,000 steps would earn the word with a chance of 0.23 to 0.59 (D, 5.4): "nothing measured says that the line is met with assurance at any length".

*In its place: the length stage, on development eyes alone* (D, 6.3 and 6.8). Seeds 10 to 14 at 8,000 and at 16,000 steps are read on the 16 development volumes. For each difference the five moves d_i(16,000) - d_i(8,000) give the range of the move with twice the steps, fixed in part 2 before a test eye is grown. Every word is said "after 8,000 steps", and "also with twice the steps" only if it still holds when the test's range is shifted by either end of the move's range; else it stands with "twice the steps could move it by up to ...". So how far each arm has come is neither assumed nor gated: it is measured, as a move of the difference itself, before any test eye is read.

*How sharp?* By the pilot's moves, five seeds know a move within ±0.007 to ±0.015 for Q1 and ±0.011 to ±0.023 for Q2 (N: `from_2000_to_4000`): up to half of the margin. *It can miss* a slow drift beyond one doubling, a move on four development eyes that is not the test eyes' move, and two arms equally unfinished that part later. *It is checked* once, after the ten twins; if a move is known no better than to ±0.025, half the margin, the owner may stop with every test eye unseen.

## 5. The rule

*Part 1, fixed before any training:* the questions, U, 0.05, the words, all seeds, the steps, the formulas, a helper that simulates the test by draws, and what part 2 may fill: the moves' ranges, the number of test eyes, the owner's go. No margin moves, nothing is trained again, each run is read once.

*The test.* d_i is the difference of seed i over the test volumes, e_j that of eye j over seeds and scans. The range is the mean ± sqrt(h_s^2 + h_e^2), with h_s = 1.895 sd(d) / sqrt(8) and h_e = 1.714 sd(e) / sqrt(24) (Student's t). It reads the error of the mean, and it reads the eyes (P, 5). 3D-1's test asked for twice the spread, and no number of seeds let it see a difference of its margin's size (P, 2.1). By draws with the pilot's parts it holds the true difference in 0.90 to 0.92 of sets (N).

*Read when.* (1) The gate, on training, threshold and development eyes. (2) The length stage; part 2; the owner's go. (3) Seeds 15 to 17. (4) The test eyes are grown, each run is read once, the scores are frozen, the words are made.

*Who reads.* Scores: the two scorers of 3D-1, which share no code; grid and truth arrays are unchanged (K, 4.3). Moves and words: two programs written apart, fixed by digest before a test eye is grown, held against each other blind; where they differ, nothing is read until it is mended.

*Every way to "not decided"* (how likely is *judgement*):

| way | how likely | learned all the same |
|---|---|---|
| Q1's range holds 0.05 | one in three: the pilot's size, 0.025, plus what more steps add may lie near the margin | the gain within ±0.010 to ±0.015, and whether it lies above 0 |
| Q2's range holds 0.05 | one in ten, if its size is like the pilot's 0.20 | the price with its range |
| H less the rule is not above 0.05 | one in twenty (pilot: 0.23, ±0.014) | the held family leaves little to learn |
| the owner stops after the length stage: a move too uncertain, or U on too few voxels in package eyes | one in five | how the differences move with the steps; what package eyes give; the test eyes stay unseen |
| a family fails the gate's checks on package eyes | one in ten (one scan passed: K, run B) | no training starts |
| "not trained out" | cannot happen: no such guard | - |

## 6. The cost

At the fastest, median and slowest pace of 3D-1, whose trainings ran at nice 5 with two threads (`dynamics.json`, `4_the_cost`; D, 9; K, 1.2 and 3.3; N: `cost`).

| item | count | each | hours |
|---|---|---|---|
| fields with their truth; volumes | 38; 208 (72 of them test) | 33 to 53 s; a scan 1.8 to 11 s | 0.5 to 0.85 |
| trainings of 8,000 steps: R, H, seeds 10 to 17 | 16 | 0.59 / 0.67 / 0.77 h | 9.4 / 10.6 / 12.3 |
| twins of 16,000 steps: R, H, seeds 10 to 14 | 10 | 1.17 / 1.33 / 1.53 h (worked out) | 11.7 / 13.3 / 15.3 |
| thresholds (12 scans); development eyes (16 volumes) | 26; 20 | 50 to 60 s; 40 to 63 s | 0.58 to 0.78 |
| test eyes (72 volumes) | 16 | 180 to 282 s | 0.80 to 1.25 |
| rules; second scorer; freeze | - | - | 0.75 |
| **sum** | 288,000 steps | | **23.7 / 27.0 / 31.2** |

Not in the sum: the gate (not timed in the files I read), the wait for the owner's go, restarts. *Cheaper*: 4,000 steps with twins of 8,000 takes 13 to 17.5 hours; R is then less trained.

*Disk.* Volumes and truth 0.28 to 0.35 GB; answers on threshold and test eyes 0.30 to 0.66 GB (205 to 449 KB a volume: harness `README.md`, section 6): 0.6 to 1.0 GB. Answers on development eyes and networks are not kept (a seed gives the same bytes again: K, 1.1). `df` showed 11 GB free at 04:44 UTC on 6 December; 8 stay free, so 2 to 3 GB may be used.

*A restart of the machine* loses the training in flight, which starts again: at most 0.77 h, or 1.53 h for a twin (`train.py` keeps no weights inside a run: D, 9).

*To build first, and who checks it.* (1) Part 1: a reader who did not write it. (2) A grower of eyes at one commit: grown twice, same digests. (3) The maker's table and places, with the test eyes refused and no number of a family moved: the gate (C1 to C5 on the threshold eyes; counts of U's voxels and of the faults of depth). (4) The harness: two arms, the steps, no line "trained out", a job for the development eyes, a stop between the stages: its self-test and a reader of the code. (5) The two programs and the helper: each against the other. *Judgement*: about a day of work, little of it the machine's.

## 7. What the owner could say after it

*After a pass of both.* "In simulation, a small 3D network taught exact voxel labels of simulated eyes found vessels lying under other vessels better than the best of seven rules, by [estimate, range] in Dice, above a margin of 0.05 fixed beforehand: on 24 simulated eyes that did not exist when the rule was fixed, in 72 scans whose depth physics were of a form it was never taught, after 8,000 steps, over eight trainings. Against a network taught the test's own physics it lost [estimate, range], less than 0.05. The rule's numbers were set in the test's physics; the network's thresholds were not. With twice the steps the differences moved by [range] on other eyes."

*After a fail of Q1.* "In simulation, the network taught on simulated truth was not ahead of the best rule by 0.05 under other vessels [estimate, range], though a network taught the test's own physics was. What the truth taught did not carry to depth physics that the network had not seen. The physics of a clinical device are not measured, so our simulated 3D truth is not shown to teach more than a rule there; measuring the physics comes first." A fail of Q2 alone adds this last sentence to the first paragraph.

*Still not.* That any of it holds on real scans: both sides are simulated, and the held family is our own (protocol, 1). That the depth physics are right: they are assumed, and held against one volume of a research system. Anything about another network or length, the disc, 6 mm, motion, disease, arteries and veins, the eye model or projections. That the eyes are the released package's: they come from a side branch whose capillary beds nobody has judged, through a frozen copy of the instrument. No picture can be shown: the preset is under a notice. A test on real volumes waits for data, and it can refute voxels, never confirm them.

## 8. What I am least sure of

1. **Whether the pilot's spreads carry.** They come from two prototype eyes, three seeds and shorter trainings; in the one package eye counted, U rests on half as many voxels (5,382 against 8,900 at least: K, 1.5). If eyes differ twice as much as in the pilot, Q2's range is about ±0.03. The length stage measures this first, but four eyes know a spread only within a factor of 0.6 to 2.9 (N: `beside`).
2. **Whether a measured move can stand for a guard.** Five seeds and one doubling say nothing of 32,000 steps, and the move may be known no better than ±0.02; then "twice the steps could change it" stands beside most words of Q1. And seeds 10 to 14 are in the test though their development scores are seen first; fresh seeds in their place cost 6.7 hours more (N: `beside`).
3. **U alone, at 0.05.** The margin is the plan's, from 2D; the pilot's size of Q1's difference was half of it. I did not move it: a margin chosen from those scores would be fitted to them. Whether 0.05 in U is the smallest gain that matters is the owner's to say, before any new score exists.
