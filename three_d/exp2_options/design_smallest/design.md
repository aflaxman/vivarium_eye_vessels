# 3D-2, the smallest change: the same questions on new eyes, with a guard on the difference

Written 2026-12-06 04:29 UTC (clock read in the step that wrote this line). One design of three; it
fixes nothing, and nothing was trained or scored for it. Sources: **T** `texts/what_follows.md`, **D**
`dynamics/how_they_trained.md`, **P** `pilot/what_a_successor_must_see.md`, **K**
`package/what_it_can_supply.md`, **PR**/**A1**/**A2** the protocol of 3D-1 and its addenda, **M**
`design_smallest/moves.json` and `cost.json` (made from P and D by two scripts of this folder).
*Spread*: a standard deviation between seeds. **Every number of a test eye of 3D-1 is pilot
information from an experiment that decided nothing**; sizes of differences are given without sign.

## 1. In brief

3D-2 asks again the two questions of 3D-1 on which a product hangs: does a small 3D network taught
on simulated truth find vessel lumen better than the best rule without learning (S1), and does
training with depth physics drawn at random carry to a physics of another form (S2). It asks them of
arms R and H, trained anew on the same five prototype eyes with five new seeds at 4,000 and at 8,000
steps, and reads them once on eight new prototype eyes that do not exist yet. The guard "trained
out", which no 3D arm can be counted on to meet at any length this machine can run, is replaced by
a check on the difference itself: a word stands only if it would survive one more doubling of the
steps at the least favourable rate that two development eyes allow. All else stays as built: volume
maker, families, harness, both scorers, tests, margins, the reading by two programs. It costs 10.5 to
12.5 hours of this machine (3D-1: 13.6) after about two days of writing, building and checking.

## 2. The questions

Scores as in PR 3.6: L is the Dice of the marked voxels with the vessel voxels that the scan could
show; U the same under another vessel. Tests as in PR 5, on the differences d_i of five seeds:
*counts at +m* (every d_i above 0, the mean above m and above twice the spread); *stays at or below
b* (every d_i, and the mean plus twice the spread, at or below b).

| row | comparison | pass | fail |
|---|---|---|---|
| **S1** | R less the best rule; L and U, rows "all" and "capillary": four numbers | all four count at +0.05. **New word "small gain": all four count at +0.02** | L all or U all stays at or below +0.02, and H less the best rule counts at +0.05 there |
| **S2** | H less R; L and U, row "all" | both stay at or below 0.05; H less the best rule counts at +0.05 in both | either counts at +0.05 |

**S1.** Pass: in a physics it was never taught, the network finds clearly more lumen than any of
seven rules reads off the same volumes, in capillaries and under other vessels too. Small gain: more
than a rule, by less than 0.05 somewhere. Fail: no more than a rule, where a network that knows the
test's physics finds more. *Why:* it is the question of the experiment (PR 1). *Decidable?* Pass and
fail are; the band between the lines is not, by design. With five seeds "counts at +0.05" sees a
true 0.053 to 0.065 nine times in ten (PR 5). In the pilot the four numbers had the sizes 0.074,
0.024, 0.025, 0.025 at spreads of 0.003 to 0.009 (P 2.2): three lay in the band. So I add "small
gain", the one change beyond the brief, made with the pilot's sizes in view. It moves no line; at
+0.02 five seeds see a true 0.03 where the spread is at most 0.010 (P 2.1). Without it S1 most
likely ends "not decided" again; with it I judge a word as likely as not.

**S2.** Pass: a network taught on random physics comes within 0.05 of one taught in the test's own
physics. Fail: it does not; what our volumes teach is tied to their assumed physics. *Why:* the
package hangs on it: a pass allows a volume with random physics; after a fail the signal volume
waits for measurements on a device (PR 5; T 1.5). *Decidable?* Yes, by the pilot: sizes of 0.10 and
0.20 against one line at 0.05, where "counts" sees 0.056 to 0.075 (P 2.2, 5). Only a true difference
near 0.05 stays undecided.

**Left out** (hours to add: M). S5, volume against picture: arm 2D-V, 1.4 h; within reach, but the
threshold of its label "large" stood at the end of its grid in 21 of 42 runs (P 4). S3 (Z and X, 9.9 h): its
pass needs X less Z at +0.05; pilot sizes 0.001 and 0.003 (P 2.2). S4 (N, 4.9 h): its margin is as
small as its spread (P 5). Artery against vein: out of reach at any number of seeds (P 5); K2 is
printed, and no rule reads it.

## 3. The eyes

| part | eyes | volumes | state |
|---|---|---|---|
| train | 6001 to 6005 | 30 an arm | cache of 3D-1, read in place by digest |
| threshold | 6006 | 6 a family | cache; rules as frozen in `runs/rules/rules.json` |
| development | 6007, 6008 | 12, family "held" | cache; **spent as a test**; for the guard and trials only |
| test | **6201 to 6208** | 48: six scans each, "held", scan seeds 100 e + q | **to be made** |

**Where from.** The same prototype generator: its eleven modules at their recorded checksums, run
through `wt/port_base/tests/reference/remake.py` (`assemble.make(seed, (0, 0), 3.0, 0.4, prefix)` on
the eye that the package grows). Measured here: its source files are in the data directory (by
name); numpy 2.4.6 and networkx are installed; the probe of the numerical environment equals the
recorded one (`probe_environment.py`, 04:11 UTC), which is where the prototype gives its saved
networks again (the worktree's `docs/model.md`, 12.13). Eye 6001's network took 16.5 s and 395 MB
(its description in the data directory: `seconds`, `peak_memory_mb`).
**In the way.** (1) No command takes a new seed: about ten lines. (2) Nobody has run it for one;
the proof that it is the generator of the eight is eye 6004 made again with its recorded tables. (3)
3D-1 read its networks from a folder closed to this run; whoever may open it holds their digests
against the reference. (4) The generator is no part of the package. (5) I found 6201 to 6208 in no
text, but nobody keeps a register of seeds (K 5.3).
**Unseen:** they do not exist; every score is defined before they are grown (not so in 3D-1: A1,
A.17); the gate holds their files by digest and counts nothing in them; one job reads them, once.
**Why eight.** A test volume costs seconds. The rule reads seeds, so more eyes change its words
little (P 2.4). But L and U move by 0.05 to 0.07 between scans of an eye and by 0.017 to 0.039
between the two eyes (P 1): on 48 volumes the mean moves half as far with the draw of eyes and scans
as on 12 (arithmetic), and the report says on how many of eight eyes a word's sign holds.

## 4. The training

Unchanged (PR 4.2): the 3D U-Net of 88,869 parameters, its windows and loss, the rate 0.002 with
5 % warm-up and a cosine fall to 1 %, the last weights. **Seeds 10 to 14**: new first weights, so no
run repeats one whose pilot scores are known. Each seed is trained twice from its first weights,
with **4,000 and with 8,000 steps**: 20 trainings, at lengths that 3D-1 timed.

**Why the old guard goes.** It asked that an arm's training loss falls by less than 5 % for twice
the steps. R's fell by 5.3 to 5.8 % and H's by 4.7 to 5.5 % a doubling, with no slowing shown, and
one ratio moves by 0.011 between seeds. If the fall does not slow, a twin says "trained out" with a
chance of 0.23 to 0.41 for R and 0.32 to 0.60 for H at every length; if it slows as five arms' mean
says, nine times in ten at 32,000 to 64,000 steps (D "In short" 1, 4, 6; D 5.4). And it read a
training loss, not what a row reads (D 6).

**The new guard: "survives one more doubling".** For every comparison the queue computes, on the
twelve development volumes only, the move g (the mean over five seeds of d_i at 8,000 steps less d_i
at 4,000) and its range g ± 2 s, s the standard error of the five paired moves. Against a rule, g is
the move of the arm's own score. These numbers are frozen by digest before the first job on a test
eye. A word that a comparison then earns on the test eyes, at 8,000 steps, **stands only if its test
is still met after every d_i is moved by the end of that range that works against the word** (down
for "counts", up for "stays at or below"; by nothing where that end points with the word). Else the
row's word is "not decided: moves with the length", and the report gives both. So before a test eye
is read it is known by how much each word must clear its line: a difference that one more doubling
could take below its line, at the fastest rate the development eyes do not rule out, is not called
a difference.

**Can it be met?** By the pilot's moves from 2,000 to 4,000 steps (M
`the_guard_by_the_pilots_moves`; three seeds, s scaled to five):

| comparison | size of the move | spread of the moves | largest shift against a word | size at 4,000 | line |
|---|---|---|---|---|---|
| H less R: L; U | 0.003; 0.005 | 0.015; 0.024 | 0.016; 0.027 | 0.104; 0.204 | 0.05 |
| H less best rule: L; U | 0.008; 0.017 | 0.001; 0.009 | 0.009; 0.026 | 0.178; 0.229 | 0.05 |
| R less best rule: four | 0.009 to 0.012 | 0.013 to 0.021 | 0.023 to 0.028 | 0.074; 0.024; 0.025; 0.025 | 0.05, 0.02 |

The sizes of S2's and H's comparisons lay 0.05 to 0.18 from their line, against a shift of at most
0.03: there the guard has room. For R less the rule the shift is as large as the room, if it works
against the word. In the pilot R's own scores rose with the steps in all four numbers (P 3.1, an
arm against itself): a rise leaves a "counts" nearly as it is (shift 0.001 to 0.010) and bars a
"stays at or below" by 0.023 to 0.028. So a pass or small gain of S1 can stand, and a fail of S1
only once R has stopped gaining, which is what the guard is for.

**It can miss:** a catching-up that is slow now and lasts many doublings (it looks one doubling
ahead); a change that begins after 8,000 steps, as when an arm starts to fit its five eyes (23.6
passes over its 30 volumes: D 5.1); a move that shows on other eyes only. Its noise: 2 s from five
moves covers about 88 % under a normal spread (arithmetic), and s is known from the pilot within a
factor of 0.58 to 4.4 (P 2.1); a large s takes earned words away. **Checked** after the trainings
and thresholds, in a job of its own; the queue refuses the job on the test eyes without its file.

## 5. The rule

**Fixed in writing before any training**, in one new protocol with its digest, attacked by a reader
first: rows, tests, words; the guard; eyes, seeds, lengths; that scores, families, thresholds and
the rules' numbers are 3D-1's, by digest; what follows from each word, in one place (T 6, point 2);
no second try, no third length, no margin moved, no eye drawn again.
**Read when:** the gate; 20 trainings; thresholds on eye 6006; the development eyes (the two scorers
agree to 1e-6; the guard's numbers are frozen); the reading fixed by digest; the test eyes, once
(the ten runs of 8,000 steps and the rules); the freeze; the words.
**Who reads:** as in 3D-1 (A2, 4), two scorers that share no code, as they stand, and two programs
written apart that turn scores into words, amended for two rows, five seeds, "small gain" and the
guard, tried on made-up records and held against each other blind.

**How it can still end "not decided"** (likelihoods are my judgement):

| way | row | how likely | learned all the same |
|---|---|---|---|
| in the band, or one of four numbers does not count | S1 | 1 in 2; 3 in 4 without "small gain" | four differences with ranges on 48 unseen volumes |
| the true difference lies near 0.05 | S2 | 1 in 10 to 1 in 5 | how much of the ceiling random physics reaches |
| "moves with the length" | either | S2 under 1 in 10; S1 1 in 5; a fail of S1: likely | how fast each difference moves with a doubling: the length a third run needs |
| H is no ceiling; a fault (scorers disagree, a job fails) | both | 1 in 20 each | a fault stops the queue before the test eyes are read |

At least one row ends with a word in about 9 cases of 10; both in about 4 of 10.

## 6. The cost

| item | count | seconds each | hours |
|---|---|---|---|
| eight test networks, their truth, 48 volumes | 8 | network 25 to 30 (K 1.2 and eye 6001's description); truth 18 to 24, first scan 3.9, further scan 1.8 (`make_cache.log`) | 0.13 to 0.16 |
| the gate | 1 | 1,158 in 3D-1 (`gate.json`, `seconds`) | 0.3 |
| 3D training, 4,000 steps: R, H, seeds 10 to 14 | 10 | 1,113 to 1,369, median 1,196 (D 7) | 3.1 to 3.8 |
| 3D training, 8,000 steps: the same | 10 | 2,161 to 2,482, median 2,353 (D 7) | 6.0 to 6.9 |
| thresholds; development eyes | 20; 20 | 25 to 30; 30 to 47 (D 7) | 0.31 to 0.43 |
| rules and ten runs on 48 test volumes | 1; 10 | 4 x 264; 4 x 30 to 47 (D 7, times four) | 0.63 to 0.82 |
| second scorer three times; the freeze | 4 | 43; 43; 102 to 204; 2 | 0.05 to 0.08 |
| **sum** (M `sum_hours`, and the gate) | | | **10.5 to 12.5** |

Times are those of 3D-1's queue: one job at a time, two threads, three other runs on the machine.
**Disk:** 0.34 to 0.47 GB new (M `disk_megabytes`); 3D-1's cache is read in place. 10.45 GB were
free at 04:16 UTC on 6 December, so 2.4 GB may be used; the queue stops by itself below 8.1 GB (K
4.1). **A restart** loses the run in flight, at most 41 minutes (a training keeps no weights on its
way: D 9); the queue takes up at that job. **Dearer:** the lengths 8,000 and 16,000 cost 17.7 to
22.2 hours of training (16,000 worked out, not measured).

**To build first** (times are my judgement), each checked by someone who did not write it:
- the protocol of 3D-2, with its definitions taken from 3D-1 by digest, attacked by a reader in a
  run of its own: half a day to a day;
- a script for networks of new seeds; eye 6004 made again; 3D-1's networks held against the
  reference: one to two hours;
- a copy of the harness: the split and the guard on what a process may open (`places.py`), the queue
  (seeds, lengths, the development job, the guard's job, no line of 0.95). Volume maker and
  instrument copy stay untouched, so every volume of 3D-1 stands (K 4.4). Its tests and the gate
  check it: half a day;
- the guard's arithmetic and both makings of the reading, with made-up records: half a day.

From the owner's choice to the words: two to three days, half a day of it the queue.

## 7. What the owner could say after it

**After a pass** (S1 a pass or small gain, S2 a pass). "In a simulation with assumed depth physics, a
small 3D network taught the exact lumen of every voxel on five simulated eyes found the lumen of
eight unseen simulated eyes better than the best of seven rules without learning, by more than 0.05
(or 0.02) Dice, in capillaries and under other vessels too, in a depth physics of a form it had not
been taught; and it came within 0.05 of a network taught in that very physics. This held in five
trainings, and would hold after twice the training at the least favourable rate measured on two
other eyes."

**After a fail** (S2 fails). "In the same simulation, drawing the assumed depth physics at random
did not make up for not knowing the physics of the test: a network taught in the test's own physics
found clearly more lumen, by more than 0.05 Dice. What a network learns from our volumes is tied to
their assumed physics, so no such volume goes into the package yet; measuring the forms of depth on
a device comes first." If S1 fails too: "and it found no more than a rule, at a length of training
at which it had stopped gaining."

**Still not:** anything about real scans (both sides are simulated, and the test physics is of our
own making: PR 1); that a voxel called lumen under a tail in a real eye is lumen; that the physics
is a device's (assumed, held against one volume of a research system: A1, B.1); anything about the
package's own eyes, about artery against vein, about a volume against a picture; "trained out" (the
claim is one doubling wide). No picture can be shown: the preset is under a notice. Stage R on real
volumes waits for data, and 3D-2 trains no arm for it.

## 8. What I am least sure of

1. **That S1 ends with a word.** Three of its four numbers lay in the band in the pilot. "Small gain"
   is a change of the rule with the pilot's sizes in view; it moves no line, and eyes and trainings
   are new, but a reviewer may ask why it was added. If the owner strikes it, 3D-2 rests on S2.
2. **The new guard is as untried as the line of 0.95 was.** How differences move from 4,000 to 8,000
   steps is not known; at the high end of its noise it takes earned words away. It guards one
   doubling, not the end of training: a reader who asks for "converged" will not have it.
3. **That the new eyes are of the kind of the old and can be made as I say.** I ran no generator; I
   read its harness and checked its files, its libraries and the machine's arithmetic. They stay
   prototype eyes: a pass says nothing about the package's own eyes, where the voxels under another
   vessel were about half as many on the one eye tried (K 1.5).
