## 6. The two runs

### 6.1 The runs

| | |
|---|---|
| arm | R: the 3D network of 3D-1 (`nets.py`), trained on the 96 random volumes of the 16 training eyes |
| runs | two, each in one go from the first weights of seed 90 (ruling 6): the short run of 8,000 steps and the long run of 16,000. They are twins as 3D-1 made them: the same first weights, other windows |
| schedule | stretched over each run: 5 % of its steps as warm-up (400 and 800 steps), then a cosine down to 1 % of the top rate at its last step |
| seed | 90 for both (3.2) |
| windows | two of 16 x 64 x 64 voxels a step, drawn uniformly from the 96 volumes and in the plane; the changes of the values of 3D-1 |
| the windows of the loss | 64 windows of the 96 training volumes, drawn once with the generator `[0, 99]`, without changes of the values; the same 64 for both runs. The loss is the lumen loss as the training computes it (cross-entropy plus soft Dice; the class voxels that the scan could not show are left out), as the mean over 32 batches of two |
| names | `run/R_s90_8000` and `run/R_s90_16000` |
| pace | nice 5, two threads, one training at a time (rule 7; section 10); the short run first *(proposal)* |

Why two runs. The schedule of 3D-1's training is stretched over the run. A look at 8,000 steps
inside a run of 16,000 is made at 0.55 of the top rate, and the end of a run at 0.01: such a
look is not the end of a training of 8,000 steps. The later experiment would read the ends of
trainings. So the step trains both lengths and reads their ends (section 8).

The long run's 32,000 windows are 14.8 passes over the 96 volumes, the short run's 16,000 are
7.4 (arithmetic); a run of 8,000 steps of 3D-1 passed 23.6 times over its 30.

A run that is cut, by a restart of the machine or otherwise, is moved aside whole under a name
with the time, and the run is started again from its first step with the same command. That is
one run. No look of a cut run is made or read. A process that is killed leaves no list of the
files that it opened; its command line stands in `LOG.md` (section 13, point 12).

### 6.2 What a look is, and an end

The long run keeps its weights after every 1,000 steps. **A look** is made of each of these
sixteen sets of weights, at 1,000, 2,000, ... , 16,000 steps. **An end** is the last weights of
a run. The sixteenth look is the end of the long run; the end of the short run is made as a look
is. So seventeen sets of weights are scored. The weights that the short run keeps before its end
are not scored *(proposal)*.

For each of the seventeen:

1. **The loss on the fixed windows** (6.1), with those weights, computed by the function of
   `train_step0.py` that the training itself calls at its end. It is a number of the training
   side and is shown as it is (ruling 1).
2. **Two thresholds**, by the rule of 3D-1's protocol, 4.2, as addendum 2, 1.2, reads it. The
   lumen answer is cut at 0.05, 0.10, ... , 0.95. The threshold for L is the cut with the best
   mean L (row "all") over the 12 random scans of the two threshold eyes; within 0.002 of the
   best it is the cut nearest 0.5, and of two equally near the higher. The threshold for U is set
   the same way by the best mean U. 3D-1 had one threshold eye; with two, the mean is taken over
   the twelve scans *(proposal)*. The scores of this search are scores of R in its own family.
   They are used to choose and are not written, into a file or onto a screen (9.4). The two
   thresholds are shown, and it is said where one of them is the first or the last value of the
   grid, 0.05 or 0.95: the best cut may then lie outside the grid.
3. **R's own scores on the development eyes**: on each of the 16 held volumes, L and U in the
   rows "all", "wide" and "capillary" with the recall of each row, U in its three bands, and
   the score without a threshold (the area under precision against recall of the lumen answer:
   3D-1's protocol, 3.6). **R's own U** of a set of weights is the mean over the 16 volumes of U
   in the row "all", at that set's own threshold for U. **These scores are sealed** (6.5). A
   volume whose U is no number is left out of a mean and counted (addendum 2, 1.5).

Of what a scorer gives, only the names of point 3 are written, and they are written into
`sealed/`. For a full answer the first scorer would give far more: scores on the kind, on the
projected labels and on the tail, and beside each projected score the Dice of marking every
pixel, which is the floor of a rule. So each scorer is handed the two lumen marks of a volume
and nothing else, and a test holds the list of the names (11.1).

Shown beside, and read by no rule *(proposal)*:

- the share of the top rate at which the last step before a look was made: 1.00 at 1,000 steps,
  0.55 at 8,000 and 0.01 at 16,000 of the long run; 0.01 at the end of the short run;
- from the losses of point 1, the ratio of the loss at each doubling inside the long run (2,000
  over 1,000, 4,000 over 2,000, 8,000 over 4,000 and 16,000 over 8,000), and the ratio of the
  two ends, the long run over the short. No line is held against these ratios. The line of 0.95
  of 3D-1 is not used.

**Twice.** The marks of every look and end on the 16 development volumes are saved into
`sealed/` and scored again by `scores_second.py`. It is called without the volumes, so it reads
no tail label. The two scorers must agree to 0.000001 in every L and U of every row, in the
recall of every row, in U of the bands and in the counts of the bands *(proposal)*. Where both
give no number for a score, because all its counts are 0, they agree, and such scores are
counted. Whether the two agree is found by the program that forms the differences (6.5). Where
they do not agree, it prints the names and the sizes of what differs and no score, and the rule
of section 8 is not read until the coordinator has decided in writing. A look writes the
SHA-256 of every file that it puts into `sealed/` into `looks.json` of its run; a digest
holds no score. The saved marks are kept for the two ends; for the other looks, those of
the rehearsal among them, they are removed once both scorers have written, and their
digests stay in `looks.json`.

### 6.3 How a look is made without changing the training

The training of 3D-1 writes its last weights and keeps none inside a run. The copy
`train_step0.py` has one option more: it keeps the weights after every N-th step. In the two
runs N is 1,000 (ruling 12): after every 1,000th step it writes the weights as they then stand
into `kept/weights_<step>.pt` of the run, and into the log the digest of the weights (6.4) with
the SHA-256 of the file. In the rehearsal N is 100. The option does nothing else: no pass
through the network, no change of the network's mode, no random number, no change of the
optimiser. So the numbers that the training computes are those of a run without the option.

The looks and the ends are made by another process, `looks_step0.py`, at nice 15, after both
trainings have ended *(proposal)*. The kept weights serve the looks and nothing else. No look
and no weights are picked for any use: the later experiment trains anew, from other seeds, and
uses its last weights.

### 6.4 How it is shown that a run with looks trains to the same weights as a run without

By a rehearsal before the two runs (ruling 6: it stands as the draft proposed it). It is a trial
of the code and no training of the step: three runs of arm R of 200 steps on the 96 training
volumes, seed 91.

| run | how | what it shows |
|---|---|---|
| A | the option on, with N = 100: weights kept after the steps 100 and 200; nice 5 | |
| B | the option off; nice 15 | the same weights as A at the end: keeping weights changes nothing. Its seconds a step say what a step cost at nice 15 in those minutes; the load of the machine stands beside them, and on a quiet machine B is as fast as A |
| C | as A, killed after the weights of step 100 are written, moved aside, started again | the same weights as A at the end: a cut run that is started again is the same run |

**The digest of the weights** is one SHA-256 over every tensor of the network, in the order of
their names: the name, the type, the shape and the bytes. Everywhere in this text "the digest of
the weights" and "the same weights" mean this digest. `train_step0.py` writes it for every kept
file and for the final weights. The SHA-256 of each file is recorded beside it and is held
against that same file only. The training of 3D-1 recorded the SHA-256 of its one file
`weights.pt`; the same weights saved under another name need not have the same bytes, because
the library names the records inside a file after the file (a reading of the library, which was
not run for this text).

The digest of the weights must be the same for A, B and C at the end, and the weights that A
kept at step 200 must have it too. The lines of the loss in the logs of A and B must be the same
but for the seconds. The two looks of A are made as in 6.2, both scorers included, and their
scores are sealed like all others (6.5). The program that forms the differences says of each of
the two looks whether U and L of the row "all" are numbers between 0 and 1 in every volume, how
many other scores are no number, and whether the two scorers agree. It prints no value. Nobody
reads a score of the rehearsal.

One number of run A is no score and is held openly: the loss on the fixed windows that the
training wrote at its end must be, to the last digit, the loss that the look at 200 steps
computes. A look runs with the two threads and the thread variables of the training (11.1,
point 2). If the two losses differ in a last digit all the same, that is found here and not
after the two runs, and it is a stop of 7.4.

For the two runs themselves there is no second run of the same length to hold either against.
Three things tie each to the rehearsal: the same file `train_step0.py` by its digest; the last
kept weights of the run have the digest of the weights that its final weights have; and the
loss on the fixed windows that the training wrote at its end is, to the last digit, the loss
that the look at its last step computes. If one of the three does not hold, that is a stop of
7.4. Of its own training 3D-1 showed that the same run gives the same weights twice with two
threads, for runs of 30 steps (addendum 2, section 5). Run C shows it for a cut run of 200
steps. That a run of 8,000 or 16,000 steps which is cut and started again gives the same weights
is not shown.

### 6.5 What is sealed, and what is shown (ruling 1)

**Sealed.** Every score of R on a development eye is written into the folder `sealed/` of the
step, and nowhere else: U and L in every row with the recalls, U in every band, the score
without a threshold, for every volume and as means, at every look and at both ends, from both
scorers. The marks from which the second scorer scores lie there too, as long as they are kept
(6.2), and what the rehearsal's two looks wrote. The files of `sealed/` are held by digest: a
look writes the SHA-256 of each file that it puts there into `looks.json` (6.2), and the
program that forms the differences takes the digests again when it reads the files, holds
them against those of the looks, and writes them into `moves/sealed_digests.json`. The files
are opened by nobody: no person, and no program but the two scorers that write them and the
one program that forms the differences (`moves_step0.py`). The guard refuses every other role
(2.3). They stay sealed until the protocol of the second experiment is fixed, or the owner
says otherwise.

**Shown.** Of R's scores on the development eyes the step shows only how they move.
`moves_step0.py` writes into `moves/moves.json`, for U and for L in the rows "all", "wide" and
"capillary", for U in its three bands, and for the score without a threshold:

- the move between the two ends: the end of the long run less the end of the short run;
- for every look of the long run, the look less the end of the short run. The end of the short
  run is the look that the rule of section 8 starts from. The move of the sixteenth look is the
  move between the two ends *(proposal: that the looks are held against this end)*.

A move is the mean over the 16 volumes of the difference volume by volume. Beside every move
stands its spread over the four eyes (the standard deviation of the four eyes' mean differences,
with n - 1) and over the scans of an eye (the standard deviation of the four differences of an
eye, pooled over the eyes). A volume in which one of the two scores is no number is left out of
that move and counted.

The program also writes: the fifteen steps between neighbouring looks of the long run for U in
the row "all", with their standard deviation; whether the two scorers agree at every look and
at both ends; how many scores are no number; and what 6.4 asks of the rehearsal's two looks.

**Nothing else.** Nothing that the step prints, logs or writes outside `sealed/` holds a level
of U or L of R on a development eye, nor of another score of R there. That holds for the spread
of a level between eyes as well: it is not shown. A test holds the list of what a look and the
program of the moves may write outside `sealed/` (11.1).
