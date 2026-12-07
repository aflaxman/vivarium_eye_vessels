# 3D-2 on the package's own eyes and truth: one design

Written 6 December 2026, 04:41 UTC. It fixes no protocol; nothing was trained or scored for it. **3D-1 decided nothing**: a number of its test eyes is marked *pilot* and is used for spreads, moves and sizes only.

Sources, under `three_d/exp2_options`: **DYN** `dynamics/how_they_trained.md`; **PIL** `pilot/what_a_successor_must_see.md`, `pilot/spread.json`; **PKG** `package/what_it_can_supply.md`; **TXT** `texts/what_follows.md`; **PLAN** my arithmetic on PIL's spreads (`design_package/plan.json`, `plan_widened.json`, `plan_ten_seeds.json`). Words: an *arm* is one kind of training, a *seed* one training of an arm, a *rule* a method without learning, the *held family* a depth physics that only the test and arm H use. *L* is the Dice of marked voxels against the vessel voxels a scan could show, *U* the same under another vessel.

## 1. In brief

Four questions are asked of small 3D networks taught on eyes that the package grows itself, with voxel labels drawn by the package's own rule: does a network find vessel voxels better than the best rule (P1), does depth physics drawn at random carry to a physics that was held back (P2), does the grown eye teach more than random tubes with as much vessel (P3), do thirty eyes teach more than five (P4). It uses 46 package eyes (30 to train, 4 to develop, 12 to test; the test eyes are not grown before the rule is fixed), 32 tube fields and four arms of five seeds, each trained with 4,000 and with 8,000 steps. It costs 21 to 26 hours of this machine and under 0.9 GB of disk, after a pilot run of 1.5 to 2 hours (Stage 0), two merges and five pieces of experiment code. The guard "trained out" is replaced: the change of each difference over a doubling of the steps is measured on development eyes before any test eye is read, and a word must outlast one more such change. Every answer is a range over trainings, eyes and scans; by the pilot's spreads it reaches 0.02 to 0.06 either way, so large differences get a word and small ones a range.

## 2. The questions

Scores are taken in the held family on 48 test volumes. An *interval* is the 90 % range of section 5; a word is given where it lies wholly on one side of a *mark*.

| | comparison, scores | marks | a pass means | a fail means |
|---|---|---|---|---|
| **P1** more than a rule | R less the best of 3D-1's seven rules, set in the held family (which favours them); L and U, rows "all" and "capillary" | all four above 0.05: "clearly more"; above 0: "more". Fail: L all or U all below 0.02 while H less the rule is above 0.05 | taught on what the package writes, a network finds vessel voxels, in physics it never saw, that no rule here finds | it finds no more than a rule where a network taught on the test's physics does |
| **P2** the physics carries | H less R; L all, U all | pass: both below 0.05, H less the rule above 0.05. Fail: either above 0.05 | not knowing the physics costs less than 0.05 | it costs more: a signal volume waits for measurements |
| **P3** the grown eye | R less N; L all, U all | pass: either above 0.02. Fail: both inside ±0.02 | the eye model teaches more than tubes with as much vessel | tubes do as well, as in 2D |
| **P4** more eyes | R (30 eyes, one scan each) less R5 (5 eyes, six scans each) | as P3 | a data set needs many eyes | five eyes with many scans do |

**Why these.** P1 and P2 are the conditions that the texts of 3D-1 set for a signal volume in the package; 3D-1 earned neither word (TXT 1.5). P3 is the owner's expectation in its plainest form; in 3D-1 the tubes held 10.6 % more class voxels than the eyes, which barred the word "anatomy" (`gate.json`, step 7). P4 is new: an eye is grown in 20 to 30 s (PKG 1.2).

**Can they be decided?** PLAN: five seeds and 12 test eyes at the pilot's spreads, with the widening of section 4; package eyes may spread otherwise. One difference clears a mark nine times in ten when its true size is at least:

- P1: 0.036 to 0.068 for "more" (0.026 to 0.048 with ten seeds), 0.086 to 0.118 for "clearly more"; a fail needs −0.016 or lower. *Pilot*: the four differences were 0.024 to 0.074 in size. About an even chance of a word.
- P2: a fail from 0.10 to 0.13 (*pilot*: 0.10 and 0.20 in size). A pass needs H no better than R: **out of reach at these spreads.**
- P3: a pass from 0.054 to 0.072; a true 0 earns the fail in 0 to 14 % of sets. *Pilot*: 0.011 and 0.022. Most likely a range.
- P4: no pilot exists.

**Not asked.** Artery against vein (K2) is printed and decides nothing: *pilot*, it spread by 0.081 between seeds, which no number of seeds mends (PIL 1, 5). Arms Z, X, R0 and the 2D references are left out: none decides what the package may write.

## 3. The eyes

Every eye: 3 mm at the fovea, grown by the merged package with its default rule for the drawn vessels (PKG 1.1), on the grid of 3D-1 (304 x 304 A-scans, 16 samples of 12.5 um), to which the volume maker is tied (PKG 3.4).

| part | seeds | volumes | use |
|---|---|---|---|
| train | 8101 to 8130 | random: one scan each, six for 8101 to 8105 (55); held: one each (30) | R and H: all 30. R5: 8101 to 8105 |
| tubes | 8401 to 8430; 8451, 8452 | random: 30; 6 | N; its thresholds |
| development | 8201 to 8204 | held 3, random 3 each (24) | thresholds, the rules' numbers, the check of section 4, every trial |
| test | 8301 to 8312 | held, 4 each (48) | scores, once |

193 volumes of 78 fields. None of these seeds is among those the readers met as taken (PKG 5.3; TXT 6, point 7); nobody keeps a register.

**Why 12 test eyes.** *Pilot*: a run's lumen score would move two to three times as far with other eyes and scans as with another seed, and 3D-1's rule did not read that part (PIL 1, 2.4).

**Why unseen.** The protocol names their seeds, and nothing grows them until protocol, scorers and reading are fixed by digest. Every definition is set on other eyes; in 3D-1 the truth of the test eyes was known when the scores were defined (addendum 1, A.17). The gate prints of them only whether bounds fixed before hold; each run reads them once.

**The spent eyes** 6007 and 6008 may serve trials, timing and one described number: how a network taught on package eyes reads prototype eyes. Never a test.

## 4. The training

Network and training are 3D-1's, so that its times and spreads carry as far as they can: the 3D U-Net of 88,869 parameters, two windows of 16 x 64 x 64 a step, rate 0.002 with a cosine to 1 %, the last weights (DYN 1). Every arm has 30 volumes and seeds 0 to 4. Each arm and seed is trained twice from its first weights, with 4,000 and with 8,000 steps. Rows are read at 8,000.

**No guard on an arm's own loss.** It cannot be met: the guard's loss of R fell by 5.3 to 5.8 % a doubling where the line allows 5 %, and if the fall does not slow, R's chance of the word is 0.23 to 0.41 at every length (DYN, in short 1, 6). And it reads an arm's loss, not what a row reads.

**In its place, the check of the doubling** (DYN 6.3). Before any test eye is read, every run is scored on the 12 held volumes of the development eyes. For each difference that a row reads, the change from 4,000 to 8,000 steps is taken seed by seed, and its 90 % interval is frozen in a file. On the test eyes a word must still hold after the interval of the difference is widened by that change, on the side that could undo the word. A difference in how far each arm has come moves with more steps; the check measures that move. Where a change is shown to exceed the row's mark, the row's word is "depends on the length".

**Can it be met?** *Pilot*: from 2,000 to 4,000 steps these changes spread by 0.013 to 0.024 between seeds (`pilot/spread.json`, `2_the_deciding_differences`, each comparison, `from_2000_to_4000`), so five seeds know a change within 0.012 to 0.023 (PLAN). The check then widens an interval by one to two hundredths; the pilot's largest change in the lumen scores was 0.018 (PIL 3.2). It is untried.

**What it can miss.** A change that begins after 8,000 steps; two arms that are both far from their end and move in step; a change on other eyes than the four. Every word says "after 8,000 steps of this network".

## 5. The rule

**Fixed in writing before any training:** eyes and seeds; families, class, masks and scores as in 3D-1; the marks; the interval; the check of the doubling; the cuts (R5 first, then N; never R, H or the rules); in one place, what follows for a signal volume. By digest: maker, truth code, harness, two scorers and, as in 3D-1, two programs written apart that turn scores into words. The gate asks that the package's truth is the scratch truth on the development eyes, that the families pass the maker's checks there, and that the tubes lie within 5 % of the eyes in class voxels (else P3 may not say "anatomy").

**The interval.** d_i is the difference of seed i over the 48 test volumes, D_e that of test eye e over seeds and scans. The error is the root of var(d_i) / 5 + var(D_e) / 12, the half-width 2.13 times it (t, 4 degrees of freedom). The leftover is counted twice, which makes a word harder. With the pilot's spreads it holds the true difference in 94 to 95 % of drawn sets (PLAN).

**Order.** Gate; trainings; thresholds and development scores; the file of changes frozen; the test eyes once, for the runs of 8,000 steps; the freeze; the reading.

**How it can still end "not decided"** (chances are my judgement):

1. An interval straddles its mark. P1: about even. P2: one in four, and no pass at all. P3: two in three. P4: not known. Learned all the same: a range for each difference over trainings, eyes and scans, which 3D-1 could not give.
2. "Depends on the length": one in ten. Learned: how each difference moves with the steps.
3. Package eyes are unlike the prototypes: one had 5,382 voxels under another vessel where the prototypes had 8,900 to 12,823 (PKG 1.5). One in three that U spreads too far for a word. Stage 0 counts it.
4. The gate stops a part (the mended maker fails a check; the tubes cannot be matched): one in four. N is then cut, or the maker runs on the older copy of the instrument and says so.
5. Time or disk force the cuts: P4, then P3, are "not asked".

## 6. The cost

| what | count | seconds each (source) | hours |
|---|---|---|---|
| volumes: eyes grown; truths; scans | 46; 78; 193 | 20 to 30; 15 to 23; 1.8 to 11.3 (PKG 1.2, 3.3) | 0.7 to 1.2 |
| trainings, 4,000 steps: R, H, N, R5, seeds 0 to 4 | 20 | 1,113 to 1,369 (`queue.log`; DYN 7) | 6.2 to 7.6 |
| trainings, 8,000 steps, the same | 20 | 2,161 to 2,482 | 12.0 to 13.8 |
| thresholds and development scores | 40 | 80 to 107 (DYN 7, scaled by volumes) | 0.9 to 1.2 |
| test eyes | 20 runs of 48 volumes | 120 to 188; N 296 to 320 (DYN 7, scaled) | 0.9 to 1.2 |
| rules, second scorer, freeze | | DYN 7, scaled | 0.5 to 0.65 |
| **sum** | | | **21 to 26** |

One arm costs 4.5 to 5.3 hours: without R5 the sum is 16 to 20, with ten seeds of R and H 31 to 37. Stage 0 adds 1.5 to 2.1 hours before. Paces are those of 3D-1's queue on the shared machine; drawing a tube field is not timed.

**Disk:** 0.8 to 0.9 GB: the cache 0.31 to 0.39 GB (PKG 4.2), the answers about 0.45 GB (my estimate from the 303 MB of 3D-1's runs). 10.45 GB were free at 04:15 UTC on 6 December: about 1.6 GB stay above the floor of 8 GB. **A restart** costs the run in flight, 0.69 hours at the most; the queue takes up again, as in 3D-1.

**Built first, in this order.**

1. The capillary code in the development branch: commit 8afc4d2 stands on a side branch since 03:57 UTC on 6 December; the development branch was at d450498 at 04:27 UTC. Checked by the package's tests. How long: not known.
2. The truth branch on the merged tree with one table of roles; today its door refuses a package eye (PKG 2.3). The plan puts this step at 3 to 5 days after the merges; the experiment needs only `truth.volume` reading a package eye.
3. Experiment code, outside the package: (a) the experiment's own arrays from the package's `tubes.shares` (on one eye it agreed with the scratch truth but for 1 voxel in 108,358: PKG 2.3); (b) the volume maker mended for the merged instrument, where it stops today with `KeyError: 'zone0'` (PKG 3.4); (c) tube fields in the exchange format, matched by class voxels; (d) the harness, with the interval in both scorers and both programs; (e) the gate. Each is checked by a second builder and by the gate. In 3D-1, 10.7 hours lay between the fixed protocol and the start of the queue; my judgement: one to two days after the merges.
4. The protocol, fixed and attacked in a run of its own.

**What can start today: Stage 0**, on the merge commit, which grows the bytes of the capillary worktree for eye 2001 (PKG, run D). Nine eyes (development, and R5's five); their volumes by the maker on the older copy of the instrument, which reads a package eye (runs B, E); the truth by the package's rule (run C); the counts of PKG 1.5; and one run of R with 16,000 steps on a seed of its own, scored on the development eyes every 1,000 steps (DYN 9). If scores still rise much after 8,000 steps, the protocol takes 8,000 and 16,000: twice the training hours.

## 7. What the owner could say after it

**After a pass of P1:** "A small 3D network taught only on eyes grown by our package, with the package's label for every voxel and depth physics drawn at random, marked the vessel voxels of twelve further simulated eyes, in depth physics of a form it never saw, better than the best of seven rules set in that very physics: by a to b in Dice (a 90 % range over five trainings, twelve eyes and 48 scans). The gain held when the training was doubled. It stayed c to d below a network taught the test's own physics."

**After a fail of P1:** "On twelve unseen simulated eyes the network found no more than the best rule (the difference lies between a and b, below 0.02), while a network taught the test's own physics did. With depth physics that are not known in advance, our volumes taught no more than a rule can read. The package writes its truth volume, and no signal volume until a device's depth physics are measured."

**Still not, either way.** Anything about real scans or a device: both sides are simulated, the depth physics are assumed, the held family is our own, and stage R on real volumes waits for data. Nothing about arteries and veins, other fields, a larger network or a longer training. No picture or volume can be shown: the grid is that of a preset under a notice of its own. And the signal is made by scratch code: the result is about the package's eyes and truth, not about a signal volume that the package writes.

## 8. What I am least sure of

1. **Whether package eyes spread as the prototypes did.** Every reach number comes from three seeds and two prototype eyes at shorter trainings; such a spread is known within a factor of 0.58 to 4.4 (PIL 2.1). If true differences are as small as the pilot's sizes, P1 ends as a range; five more seeds of R and H (9 to 11 hours) are then the first thing to buy.
2. **The check of the doubling is untried**, as the guard of 3D-1 was. One more change at the last pace is my judgement of the right allowance; the noise of two fresh runs may widen every interval until only large differences earn a word.
3. **The marks, and the signal.** 0.05 and 0.02 are the plan's and come from 2D; the mark at 0 in P1 is mine; P2's pass cannot be earned at these spreads, so the owner has to say before any score whether a signal volume needs P2 passed or only not failed. The maker stays scratch code on assumed physics.
