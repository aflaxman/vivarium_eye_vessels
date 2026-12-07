# Step 0 of the second 3D experiment: the text that is fixed before the step is built

**Status.** Draft, written 2026-12-06 08:57:40 (UTC; the clock was read in the command that put this
time here). **When it was written, nothing of the step had been built, grown, made, trained or
scored.** The draft becomes the fixed text when a file with its SHA-256 stands beside it. From
then on it is not changed. A later need is an addendum beside it with a digest of its own,
written before the first look of section 6 is made, or not at all *(proposal; the protocol of
3D-1 had a like rule in its section 6)*.

**What holds, and in which order.** First the ten rules that were decided for this step before
this text (0.3). Then the files. Then the design that was judged for the second experiment.
Where the three part, the place is named. Where the rules do not decide, the text proposes: such
a sentence is marked *(proposal)*, and section 14 lists every one. A number that is a judgement
is called a judgement.

## 0. Places, words, and what was decided before this text

### 0.1 Places

`S` is `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad`.

| name in this text | place |
|---|---|
| the step's folder | `S/three_d/exp2/step0` |
| 3D-1 | `S/three_d/exp1`: the first 3D experiment, frozen. Its fixed texts are `protocol/protocol.md`, `protocol/addendum_1.md` and `protocol/addendum_2.md`; "3D-1's protocol, 3.4" names a section |
| the grower | `S/wt/eyes_8afc4d2`: a checkout of the package at one commit |
| the register | `S/three_d/seeds/register.json` and `seeds_register.md` |
| the judged design | `S/three_d/exp2_options/memo/judgement.md`, section 3 |
| the package note | `S/three_d/exp2_options/package/what_it_can_supply.md` |
| the pilot note | `S/three_d/exp2_options/pilot/what_a_successor_must_see.md` |
| the note on the trainings | `S/three_d/exp2_options/dynamics/how_they_trained.md` |

### 0.2 Words

- *Voxel*: one box of a volume. *A-scan*: one place in the plane with all its depths. *Sample*:
  one step of 12.5 um in depth. The grid is that of 3D-1 (its protocol, 2.2): 304 x 304 A-scans
  over 3 mm, 16 samples from the inner surface down to 200 um, 1,478,656 voxels.
- *Class voxel*: a voxel that counts as vessel: at least half of it is lumen, or a centre line
  passes through it (3D-1's protocol, 3.1). *The scan could show*: its 3.3.
- *L*: the Dice (an agreement from 0 to 1) of the voxels that a method marks with the class
  voxels that the scan could show. *U*: the same, counted only inside the mask "under another
  vessel" (its 3.4 and 3.6). *The base of U* of an eye: its class voxels inside that mask that
  the scan could show.
- *Family*: one set of forms by which the volume maker turns a scan into a volume in depth.
  *Random*: every number of the depth physics is drawn anew for every scan. *Held*: other forms,
  which no training of arm R sees. Both are assumed forms; neither is a device's.
- *Arm R*: a network that is trained on volumes of the random family. *Rule*: a hand-written
  method without learning; 3D-1 had seven.
- *Tail*: the copy that a vessel leaves in the depths below it in a volume. *Grain*: the speckle
  of a signal. *Noise*: what a volume holds where nothing flows.
- *Step*: one change of a network's weights, made from two windows of 16 x 64 x 64 voxels.
  *Loss*: the number that a training lowers. *Look*: what is read of the long run after every
  1,000 steps (6.2). *Seed*: a whole number that names an eye, a scan or a training. *Digest*:
  the SHA-256 of a file.
- *Threshold eye*: an eye on which the cuts of a network's answers are set. *Development eye*:
  an eye on which a network is scored before any test. *Test eye*: an eye that is scored once,
  for the answer of an experiment. The step has none.
- *The plan*: the judged design, carried out on eyes of the package with the unchanged maker of
  3D-1. *The longer form*: that design with trainings of 8,000 and 16,000 steps in the place of
  4,000 and 8,000.
- *Nice 5, nice 15*: how the machine shares its processors; the lower number goes first.
- *3D-1 decided nothing.* Where a number of its scores stands below, it is a spread, a time or
  a count: pilot information from an experiment that decided nothing.

### 0.3 The ten rules that were decided before this text

1. Only arm R is trained: one run of 16,000 steps, with a training seed of its own that the
   later test will not use.
2. No hand-written rule (the seven rules of 3D-1) is scored on any eye of the package in this
   step. No second arm is trained. Nothing that the step prints or writes is a difference
   between two arms or between an arm and a rule. The step may print the level of R's own
   scores on development eyes.
3. No test eye exists in this step. The test eyes of the second experiment are named later,
   from the digest of its fixed protocol. The step does not grow, draw the anatomy of, or
   otherwise look at any seed of the range that the register sets aside for test eyes.
4. Eyes: grown by the package at the merge commit 8afc4d2, 3 mm at the fovea, from a checkout
   that is read only and never moved to another commit. Volumes: by the volume maker of 3D-1,
   unchanged, on its frozen copy of the instrument. Truth: by the scratch truth of 3D-1. The
   maker's digest is recorded and held. The preset is `angiovue_3mm`, which is under a notice of
   its own: numbers made with it may be reported; no picture, array or label made with it goes
   to the owner or to anything public.
5. Seeds come from the register. Training eyes from 558001 to 558200. Eyes for thresholds and
   development from 385001 to 385100, without 385035 and 385090 (two counts of rows in old
   records have these digits, and no number of a record is to be mistaken for an eye). Tube
   fields from 366001 to 366050; this step makes none. The seed of a scan is 100 e + q, the rule
   of 3D-1, so that its maker runs as it is. The thousand 444001 to 444999 is kept for the test
   eyes of the later experiment; the step touches no number of it. The training seed of the long
   run is 90, which no run has used and no design proposes for the test. The text names every
   seed it takes, lowest numbers first, and they are entered into the register on the day the
   text is fixed.
6. The lines of the later experiment are not chosen in this step. The default stands in
   writing: on the score U, an agreement from 0 to 1, a gain of more than 0.05 over the best
   rule is "clearly more", and one of 0.02 or less "no more than a rule". The step quotes them
   as that default and reads nothing against them.
7. Pace. The step's training runs at nice 5 with two threads, ahead of all other work on the
   machine, and only while no other training runs. Everything else of the step runs at nice 15.
   The machine has 4 processors and about 15 GB of memory, shared with other runs. 8 GB of disk
   stay free on the machine, and the step has a bound of its own on the size of its folder.
8. 3D-1 is frozen. Nothing under `S/three_d/exp1` is changed, moved or run in place. What the
   step needs of it is copied into the step's folder, with the SHA-256 of the copy held against
   the original. A copy that has to be changed gets a new name, and the change is written down
   with its reason.
9. What ends the plan and what calls for the longer form are rules with numbers, each with
   where the number comes from. A number that is a judgement is called a judgement.
10. Every time that is written into a file is read from the clock in the command that writes
    it. No sentence of this text, and no file of the step, says how the work was organised.

## 1. What the step is for, and what it is not

The step counts, on 22 eyes that the package's capillary code grows at one commit, the voxels on
which the score U of a later experiment would rest. It runs the checks C1 to C4 of the volume
maker of 3D-1 on such eyes, in the two families of depth physics that the later experiment would
use. It trains one network of the main arm R for 16,000 steps and reads, after every 1,000
steps, that network's own scores on four development eyes. It says what one step of training
costs on this machine today. And it fixes, before any of this runs, what ends the plan and what
calls for the longer form of the later experiment.

What it is not:

- **No protocol.** It fixes no rule of reading, no number of trainings, no test and no word of
  the second experiment.
- **No test eye.** None exists, none is grown, none is named. No number from 444001 to 444999 is
  touched (rule 3).
- **No rule is scored.** None of the seven rules of 3D-1 is run on any eye of the step (rule 2).
  One place needs a sentence of its own: check C4 of the maker holds a plain threshold against
  the truth inside itself. Section 4.4 says how the step keeps rule 2 there.
- **No second arm and no difference.** The step prints levels of R alone. Nothing that it
  writes or prints is a difference between two arms or between an arm and a rule.
- **No line is chosen.** The lines of rule 6 are quoted there as the default. The step reads
  nothing against them, and no file of the step uses the words "clearly more" or "no more than a
  rule" of a number.
- **No answer to the owner's question.** A level of R says nothing about a gain: no rule is
  scored on these eyes, and the levels of 3D-1's rules are of other eyes with another base of U.
- **Nothing about real scans.** Both sides are simulated. The depth physics of both families is
  assumed.

## 2. Inputs held by digest

### 2.1 The grower

The checkout `S/wt/eyes_8afc4d2` of the package's repository, at the commit
`8afc4d219422b5534d9229383d21939077735e21` (committed 2026-12-06T03:57:53+00:00 by its own
record; tree `4c88768bdacc122b58e5163e266c206faf5b9623`). It is the merge of the capillary code
with the instrument, on a side branch.

- It is held three ways: by the commit (`git rev-parse HEAD`), by a clean tree
  (`git status --porcelain` prints nothing), and by one digest over the 52 files of its package
  source: `bdb2da4ae3ac68f5aa58a10e3a587bc3c5b38109fa9a80025b49bda78f5af57f`. That digest is
  made in `S/wt/eyes_8afc4d2/src` by
  `LC_ALL=C find vivarium_eye_vessels -type f | LC_ALL=C sort | LC_ALL=C xargs sha256sum | sha256sum`.
- It is read only. Every process that reads it runs `/opt/vev/bin/python -B`, so that no
  compiled file is written into it. It is never moved to another commit. A `__pycache__` folder
  under its source changes the digest and stops the gate.
- Every sentence about an eye of the step says "grown by the package at commit 8afc4d2". If the
  development branch later grows other bytes for a seed, the eyes of the step are still those of
  this commit.

### 2.2 The maker, its instrument and the truth

All are byte copies in `frozen/` of the step's folder, in the same places relative to each other
as in 3D-1 (the maker looks for the truth beside itself). Nothing in them may change.

| original under `S/three_d/exp1` | SHA-256 |
|---|---|
| `volumes/volumes.py` | `9ea7325731dfe4b3ca1d4f654d60bd980fe2ce29e27b80fb09dd7be8304168ca` |
| `volumes/families.json` | `aff170e9e9cdf81ca8571d78ea214aba7e77f535b08ee442022b6124eafb5863` |
| `volumes/checks.py` | `8957e670bb2bafcb66d4cdb21d651148c6cf82279978b431e2505ca1fa16b653` |
| `volumes/joined.py` | `d196c3f75afc88b15b16dc27b5e1b0d66a2b363931845df24de541eb0beb30b9` |
| `volumes/field_truth.py` | `77b755293f1585b0ba292be88db92a20347ed97bfe374f6df8d5de558fe19f01` |
| `truth/tubes.py` | `c1cd2ef25d0dcf7f9a450c1a9d7a025b4b7e43127f66e80b277dc968d1a472ed` |
| `src_octa/src/vivarium_eye_vessels/` (43 files; the instrument's branch at f02855b) | one digest over the 43 files, made as in 2.1 from `src_octa/src`: `2e89998caa01cfb86c77e9f07c30adc115585b7a08c6337ebeadc32fa2258c9f` |

- **The maker's digest** is `da11a0aee90f98a8e08533f9c7507b0446be797f8a5a3f377f65213bbb7a3a2c`.
  3D-1 forms it in `volumes.maker_digest()`: the SHA-256 of the text `volumes.py:<digest>` and
  `families.json:<digest>`, one a line. Every volume carries it in its `physics`, and the index
  of the cache holds it for every row. A volume of the step with another digest stops the step.
- The digest does not cover the instrument. So the copy of the instrument is held by its own
  digest above. It is not the package's instrument of today: on today's instrument the maker
  stops at its first scan (`KeyError: 'zone0'`; the package note, 3.4).
- The maker's table is unchanged, so every volume of the step names in its `physics` the
  protocol of 3D-1 and its two addenda, and not this text. The step's own index names this text.
- `volumes/trial_eyes.py` is not copied: it names the prototype eyes.

### 2.3 The harness

Byte copies, name and digest kept; nothing in them may change:

| original under `S/three_d/exp1/harness` | SHA-256 | what it is |
|---|---|---|
| `nets.py` | `f65dcccfdb30d71a697fa0629a5bc2d8a1503e7fe26efd3490bcda581ecde62c` | the 3D network of 88,869 parameters |
| `data.py` | `2ffeb5f083d49f5f2d3228e3532088c2dcbbb2435fc950a5b7e0d5b165595462` | the loader of volumes and truth |
| `scores.py` | `f57037c74140ec8f95da742a5c0ad3590febd5c992b0266167e5e1bca67a8120` | the first scorer |
| `scores_second.py` | `87cb09ff6432215c19aa74f4aa7b1246f91fdd1a7cfcac9670f47334d1bd7179` | the second scorer, which shares no code with the first |
| `selftest.py` | `42a1fedb187d1ef64320321d385a6438a485db0525f3da114de5b002f815318f` | planted fields whose scores are known |

`nets.py` and `data.py` read their places from a module called `places`. The step's scripts put
the changed copy `places_step0.py` under that name in memory; no file of the step is named
`places.py` *(proposal: a way to keep both files to the byte under rule 8)*.

Changed copies, each under a new name, each with a diff against its original and the reason of
every changed line in `harness/CHANGES.md`:

| original, SHA-256 | new name | may change | may not change |
|---|---|---|---|
| `places.py`, `9708a0639c1544bedc93d96404af4d8753a4f2f309e94d562d9aa164d669836f` | `places_step0.py` | the folders; the three lists of eyes (section 3); one arm, R, with the number 0 and the family `random`; the 136 volumes (section 4); the closed places; the bounds on the disk (section 10); everything that belongs to 3D-1's protocol alone goes out (its test eyes, tube fields, its file for the cache, its reading) | the grid (16 samples of 12.5 um, 304 A-scans, pitch 3,000 / 304 um); the thresholds 0.05 to 0.95 in steps of 0.05 and the tie of 0.002; the form of the maker's digest; the names that the byte copies `nets.py` and `data.py` read of it; that every opened file is noted and that a refused path raises an error |
| `train.py`, `291da6954b8b257e2fba61b7e2d50ccbe89763bff8ec6503afbbd9268a38c0b3` | `train_step0.py` | the names under which it finds places, loader and network; one option that keeps the weights after every 1,000th step (section 6.3); the record: the digest of this text in the place of 3D-1's protocol and addenda, the niceness and the peak memory of the process, the digests of the kept weights | the seeds and their order (`set_seed` before the network is built); the generator of windows `[arm number, seed, steps]`; the draws of a window and their order; the changes of the values; the three losses and their weights 1, 0.5, 0.5; AdamW with weight decay 0.0001 and top rate 0.002; the schedule (5 % warm-up in a line, then a cosine down to 1 %); window 16 x 64 x 64 and batch 2; the log every 50 steps; the 64 fixed windows with the generator `[arm number, 99]` and their loss; two threads |
| `evaluate.py`, `61af31c4879a15cb0e3447cb32ed7fa31c8b6e8d52b310bf3b6d53cd4ef9cfbf` | `looks_step0.py` | thresholds are set on the twelve scans of two threshold eyes; the weights are read from a kept file; development volumes are scored in the place of test volumes; which numbers are written (section 9); the path `test` of the original, its sealed part and its numbers for real volumes go out | `predict` (a whole volume in one pass, standardised with its own mean and standard deviation); `choose` (within 0.002 of the best the cut nearest 0.5, of two equally near the higher); a voxel is marked at or above its cut; every score is computed by `scores.py` as it is |
| `make_cache.py`, `0711568bd42a9173ba5c71bd4af43bd5bed204e1f6bc4ff25c30814cb5f65494` | `make_cache_step0.py` | the list of volumes; where the networks lie; no pictures and no tube fields are made; 3D-1's condition for the whole cache gives way to "the 22 eyes stand, each grown twice with the same digests"; the list of digests names this text | a volume is written by `volumes.save` and by nothing else; the truth is written with `lumen` as half floats; the columns of the index; the maker's digest in every row; a file that the index holds with its digest and the maker's digest is not made again |

Not copied, and not to be copied: `rules.py` and `rules_against_the_scorers.py` (rule 2);
`tube_fields.py` and `tube_lengths.py` (no tube field); `run_queue.py`, `gate.py`, `freeze.py`,
`print_scores.py`, `progress.py` and the two programs that read 3D-1's scores (they are 3D-1's
queue and reading).

### 2.4 The two Pythons

- `/opt/vev/bin/python -B` runs the grower, the maker, the truth, the checks, the counts and the
  second scorer. Every script names its sources by their full path and writes into its record
  the file from which `vivarium_eye_vessels` was loaded; it stops if that file does not lie
  under the grower (for growing) or under `frozen/src_octa/src` (for everything else).
- The Python that holds PyTorch is `S/octa/eval/venv/bin/python -B`, as in 3D-1 (its protocol,
  "Places"). The records of 3D-1 name PyTorch 2.15.0+cpu. It runs the training, the rehearsal and
  the looks. Of `S/octa/eval` nothing else is opened: the guard of `places_step0.py` refuses it.
  The 2D network of the 2D harness is not loaded; arm R is a 3D network.
- Every process writes the versions of Python, NumPy, SciPy, pandas, pyarrow and, where loaded,
  PyTorch into its record.

### 2.5 The fixed texts of 3D-1 that this text quotes

`protocol.md` `6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4`,
`addendum_1.md` `be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e`,
`addendum_2.md` `afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007`.
They are read where they lie and not copied. The step takes from them: the grid (2.2); the
class, "the scan could show", "under another vessel" and the scores L and U (3.1 to 3.6); the
network, its training and its thresholds (4.2; addendum 2, 1.2 and 1.6); the two families
(addendum 1, E.2); and the checks C1 to C4 (addendum 1, B.6; addendum 2, 6.1, 6.4 to 6.6 and
8.5).

### 2.6 How a copy is made and held

One script copies. For every file it writes into `frozen/COPIES.json`: the path of the original,
the SHA-256 of the original, the path and the SHA-256 of the copy, and the time. The gate takes
all digests again, of the originals and of the copies, and holds them against each other and
against the digests of this section. A digest that differs from this text stops the step: either
3D-1 was changed, or the copy is not a copy. The copies in `frozen/` are made read only.

## 3. Eyes and seeds

### 3.1 How many, and which

The numbers are the judged design's: 16 eyes train, 2 set thresholds, 4 serve development. Its
24 test eyes do not exist in this step.

| part | eyes | seeds |
|---|---|---|
| training | 16 | 558001, 558002, ... , 558016 |
| thresholds | 2 | 385001, 385002 |
| development | 4 | 385003, 385004, 385005, 385006 |

By rule 5 the lowest numbers of each range are taken first. Which of the six numbers from 385001
to 385006 set thresholds and which serve development is this text's choice *(proposal)*: the two
lowest set thresholds.

### 3.2 Every seed that the step takes

- **Eyes**, as above: 558001 to 558016 and 385001 to 385006. The number of an eye is also the
  number e of its field in every seed of a scan.
- **Scans.** The instrument's seed of scan q of field e is 100 e + q. Training: 55800100 to
  55800105, 55800200 to 55800205, and so on to 55801600 to 55801605 (96 seeds). Thresholds:
  38500100 to 38500105 and 38500200 to 38500205 (12 seeds; each serves the scan of the random
  and of the held family). Development: 38500300 to 38500303, 38500400 to 38500403, 38500500 to
  38500503 and 38500600 to 38500603 (16 seeds). Every other random field of a scan comes from
  `numpy.random.default_rng([e, q, family, stream])`, with the family number 2 for random and 3
  for held and the streams 0 to 4, as the unchanged maker has it.
- **Trainings.** 90 for the long run: it sets Python, NumPy and PyTorch, and its windows come
  from the generator `[0, 90, 16000]`. 91 for the rehearsal *(proposal)*: generator
  `[0, 91, 200]`. The fixed windows of the loss come from the generator `[0, 99]`, as in 3D-1;
  they are drawn from other volumes here, so they are other windows. 90 and 91 are entered into
  the register as used by this step; rule 1 asks that the later test uses neither.
- **Set aside, and taken only by the rule of 3.3** *(proposal)*: 558017 to 558020 and 385007 to
  385010.
- **Not touched:** 444001 to 444999 and the scan seeds 44400100 to 44499999 (rule 3); 366001 to
  366050 (no tube field); 385035 and 385090 (rule 5).

They are entered into the register on the day this text is fixed, with the commit of the grower
and the digest of this text. The gate reads the register for that entry and stops without it.

### 3.3 The field, and how an eye is grown

The field is 3 mm at the fovea: centre (0.0, 0.0) mm, side 3.0 mm. The eye is grown with the
package's defaults; the step sets no parameter. The flow is not solved, which is the default, so
a volume renders every vessel at full signal and there is no label of speed. One process grows
one eye, with the four lines of the package's own document at that commit (`docs/model.md`,
section 12):

    state = plexus.run(seed)
    table = network.vessel_network(state, seed)
    nodes, segments, meta, layer_grid = capillaries.network(state, table, (0.0, 0.0), 3.0)
    interchange.save(prefix, nodes, segments, meta, layer_grid)

The prefix is `networks/eye<seed>_3mm_fovea` in the step's folder; `interchange.save` writes four
files under it.

If the package refuses a seed (the eye is no finished eye, or the field cannot be built), the
refusal is written with the package's own words, and the lowest number that is set aside for
that part is taken in its place *(proposal)*. Such a number is entered into the register when it
is taken. An eye that the package grows is never replaced.

### 3.4 Growing an eye twice gives the same bytes: how that is shown

Every one of the 22 eyes is grown twice, in two processes that are started apart
*(proposal: every eye, not a sample)*. The first writes the four files into `networks/`. The
second writes into a scratch place inside the step's folder, takes the SHA-256 of its four
files, and removes them. The step goes on only if, for every eye, the four digests of the second
growth are those of the first. An eye whose two growths differ stops the step until the
coordinator has decided in writing; it is not grown a third time to see which pair agrees.

What this shows: the same bytes on this machine, with these libraries, on this day. It does not
show them for another machine (the package's document names differences of a few nodes between
machines).

### 3.5 What is recorded of each eye

In `eyes.json`, one entry an eye:

- the seed and its part;
- the commit and the source digest of the grower, and the file from which the package was
  loaded;
- for both growths, the SHA-256 and the size of each of the four files;
- the seconds of the growth, of the node table, of the network and of the writing, and the peak
  memory of the process;
- the numbers of nodes and of pieces, and the pieces by kind (artery, vein, capillary);
- from the description of the network: the field (centre, side, margin), the format version,
  and that the flow is not solved;
- of the growth: the number of steps, the day, that development is complete, and the edges that
  an artery and a vein still share;
- the versions of 2.4, and the time.

No picture of an eye is drawn.

## 4. Volumes and the checks of the maker

### 4.1 Which volumes

The judged design counts 136 volumes in 22 fields for this step. They add up so:

| set | eyes | family | scans q | volumes |
|---|---|---|---|---|
| training | 558001 to 558016 | random | 0 to 5 | 96 |
| thresholds | 385001, 385002 | random | 0 to 5 | 12 |
| thresholds | 385001, 385002 | held | 0 to 5 | 12 |
| development | 385003 to 385006 | held | 0 to 3 | 16 |
| | 22 fields | | | 136 |

What each set is for in this step. Arm R trains on the 96. Its thresholds are set on the 12
random volumes of the threshold eyes: a network's threshold never sees the held family (3D-1's
protocol, 4.2). The 12 held volumes of the threshold eyes are there for the checks of 4.3. R's
own scores are read on the 16 held volumes of the development eyes.

Not made: volumes of the families `fixed`, `as_built` and `random_notail`; pictures of a slab;
tube fields. One exception is the control of 4.3, which is made in memory and not written.

### 4.2 How a volume is made

By the unchanged maker: `volumes.open_eye(prefix, e)`, then `volumes.scan(eye, family, q)`, then
`volumes.save`. The preset is `angiovue_3mm`; the scan is taken without motion; the grid is that
of 0.2.

- An eye must be read through the door of the exchange format, as the package wrote it. The
  maker falls back to an adapter for old networks without saying so; the step looks at the scene
  (`legacy` must be false) and stops at an eye that went through the adapter.
- The maker refuses an eye whose inner surface is not a plane at depth 0. An eye that the maker
  refuses stops the step until the coordinator has decided in writing. Such an eye is not
  replaced: it says something about eyes of the package.
- The truth of a field is made once by `joined.truth_of(eye)`: five draws of the scratch raster
  put together into the 13 arrays of 3D-1's protocol, 12.4, and "the scan could show" from the
  instrument's cells.
- Files: `cache/volumes/<family>/field<e>_q<q>.npz` (`volume` as bytes of the shape
  (16, 304, 304), `tail_bits`, `physics`), `cache/truth/field<e>.npz`, `cache/index.csv` (one row
  a volume: set, family, field, q, file, SHA-256, bytes, the drawn numbers, the maker's digest)
  and `cache/digests.json` (the SHA-256 of every file of the cache, the maker's digest, the
  digest of this text).

### 4.3 What the checks C1 to C4 are run on

The checks are the maker's `checks.run`, with the bounds of the maker's table and of no other
place:

| check | what it asks, with its bound |
|---|---|
| C1 | where the tail shows in two neighbouring samples, its grain correlates at most 0.95, in every pair of samples with 500 such voxels or more |
| C2 | the noise of two samples of a zone has a rank correlation of at most 0.85 between neighbours (a) and of at most 0.5 three samples apart (b), in every pair with 5,000 A-scans or more; the mean and the standard deviation of the largest noise over a zone lie within 10 % of those of the instrument's own zone noise of the same scan (c) |
| C3 | every sample has noise: at least a quarter of the share of the fullest inner sample (i); of the voxels below the zones at most a tenth have a noise of exactly 0 (ii) |
| C4 | the one-line rule "same value in the next sample" finds the tail label at a Dice below 0.5, and lifts the L of a plain threshold by less than 0.05 |

In the held family, whose noise is of another law, C2 (c) is printed and not asked (addendum 1,
B.6). A scan that is checked is made in memory with the instrument's own pictures of it, which
C2 (c) needs. The bytes of its volume must be those of the cached volume of that scan.

- **Asked** *(proposal: which scans)*: the 24 scans of the two threshold eyes, 12 in the random
  and 12 in the held family. In each of them C1 and C2 (a) and (b) must read at least one pair
  of samples; a check that reads nothing has checked nothing (addendum 2, 8.5).
- **A scan whose noise is drawn anew** (r = 0; one scan in five draws it). The chance that none
  of 12 scans draws it is 0.07 (0.8 to the power 12). Each family must have such a scan among
  those that are asked, as 3D-1 had it (addendum 2, 8.4).
  - Random: if none of the 12 asked scans has r = 0, C1 to C4 are also asked of the first random
    scan with r = 0 among the training eyes, in the order field, then scan.
  - Held: if none of the 12 asked scans has r = 0, C1 to C3 are also asked of the first held
    scan with r = 0 among the development eyes, in the same order. C4 is not computed there
    (4.4). The result then says that C4 read no held scan with r = 0.
  - If a family has no scan with r = 0 there either, nothing is drawn for it. The result says
    that no scan of that family with r = 0 was checked. For the held family the chance of that
    is 0.002 (0.8 to the power 28).
- **Printed and not asked** (as 3D-1 did for its training scans: addendum 2, 8.3): C1 to C4 for
  the 96 training scans, and C1 to C3 for the 16 development scans. The result gives the least
  room of each bound and names every scan that lies outside one. No scan is drawn again, and no
  range and no bound is moved.
- **The control** *(proposal)*. The six scans of eye 385001 in the family `as_built` are made in
  memory and not written. Each must fail C1, C2, C3 (by its second half) and C4, as the gate of
  3D-1 asked of its threshold eye (addendum 2, 8.5). If the control passes a check in a scan,
  the checks have not been shown to tell a shortcut on eyes of the package: the step stops, no
  long run starts, and the coordinator decides in writing.
- C5 (no label writes the input) is a property of the maker's code. The copy has the digest
  that the gate of 3D-1 checked, so C5 is not run again.

### 4.4 Check C4 and rule 2

C4 asks whether the one-line rule "same value in the next sample" finds the tails, and whether
that rule, added to a plain threshold, lifts the threshold's L. To answer, the maker's code
computes inside itself the L of the best plain threshold on the scan's signal, and returns it
under two names (`l_of_the_best_threshold`, `l_of_the_best_threshold_with_the_rule`). The
maker's table calls that threshold rule 1 of 3D-1. Rule 2 says that no rule of 3D-1 is scored on
an eye of the package. The two meet here, and the step holds both as far as it can
*(proposal; the coordinator's to confirm)*:

- C4 is computed on threshold eyes and training eyes only, never on a development eye. So no
  score of a threshold exists, in memory or in a file, for an eye on which R is read.
- The two numbers named above are dropped before anything is written or printed. Of C4 the step
  keeps the Dice on the tail label, the lift, the bounds, the counts and the verdict. A test
  holds that neither name reaches a file.
- Rule 2 can also be read so that C4 may not be computed at all. This text does not read it so,
  because the step was decided with the checks C1 to C4 in it. If that reading is taken before
  the text is fixed, C4 goes out of 4.3 and 7.1, C1 to C3 stand, and the result says that C4 was
  not run.

## 5. The count

**On which eyes.** All 22. A count is of the truth of a field and of what a scan could show; it
does not depend on the family or on the scan.

**On which grid.** The grid of 0.2. The arrays are those of `cache/truth/field<e>.npz`, by the
names of 3D-1's protocol, 12.4.

**By which code.** The truth is drawn by the byte copies of `tubes.py`, `field_truth.py` and
`joined.py`. "The scan could show" comes from `volumes.shown`. The numbers are counted by a new
script, `count_step0.py`, which only counts. Two masks are made a second time by other code, and
the two makings must be the same array for every eye, or the step stops:

- "under another vessel", by `scores_second.under_another(klass, calibre_um)`;
- "the scan could show", by `scores_second.shown_by_the_cells`, which reads the network through
  the adapter for old networks and gives every piece a role by its kind. The maker reads the
  same network through the door of the format, with the roles as the package wrote them. The
  package at this commit has 12 roles and the frozen instrument 13, with other names. By a
  reading of the frozen `scene.py`, a role is checked for its range and carried with a piece,
  and no cell is computed from it. This second making tests that on every eye. It was not tried
  on an eye of the package before this text; if it cannot read such a network at all, that is a
  stop of 7.4.

**Which numbers, for every eye.**

| number | how it is counted |
|---|---|
| nodes and pieces of the network; pieces by kind | the two tables of the network |
| pieces in the scene | `scene.counts["segments_in_field"]` |
| length in the field: capillaries; arteries and veins, mm | pieces whose middle lies in the field, as the package note counted eye 2001 |
| share of that length whose lumen ends below 200 um; the deepest end of a lumen, um | the same pieces |
| class voxels; by kind (artery, vein, capillary); wide (artery or vein) | `klass > 0`; `klass` 1, 2, 3; `klass` 1 or 2 |
| class voxels by sample (16 numbers); the first and the deepest sample with one | `klass > 0` |
| voxels with any lumen | `lumen > 0` |
| class voxels that the scan could not show, and their share | `(klass > 0) & ~shown` |
| of these: with signal in a cell and no looks left; with no signal in any cell that overlaps the voxel | `volumes.cells` of both volumes |
| voxels of K: artery, vein; runs of each kind, runs of 200 voxels or more, share of the largest run, voxels in runs below 200 | `k` 1 and 2; runs by 26 neighbours |
| thick voxels (a holder of 10 um or more); of them held by capillaries | `(klass > 0) & (calibre_um >= 10)` |
| voxels of the mask "under another vessel" | `under` |
| class voxels inside that mask, shown or not | `under & (klass > 0)` |
| **the base of U** | `under & (klass > 0) & shown` (3D-1's protocol, 3.4 and 3.6) |
| the base of U apart: capillary, wide; by sample (16 numbers) | `klass` 3; `klass` 1 or 2 |
| the base of U in the three bands of addendum 1, A.13 | `scores.widest_above`: from 10 to under 15 um, from 15 to under 25 um, 25 um and more |
| share of A-scans with the 2D labels lumen, large, capillary | the three label arrays |

**What is written.** `counts/counts.json`: every number for every eye, and for each number the
least, the median and the greatest over the 22 eyes and over each part. Beside the base of U
stand the numbers of 3D-1's eight prototype fields, 8,900 to 12,823 (its protocol, 3.4), and of
the one eye of the package that was counted before this text: eye 2001, 5,382 (the package note,
1.5). No rule but that of 7.2 reads a count.

## 6. The long run

### 6.1 The run

| | |
|---|---|
| arm | R: the 3D network of 3D-1 (`nets.py`), trained on the 96 random volumes of the 16 training eyes |
| steps | 16,000, in one run from the first weights. The schedule is stretched over the run: 800 steps of warm-up, then a cosine down to 1 % of the top rate at the last step |
| seed | 90 (3.2) |
| windows | two of 16 x 64 x 64 voxels a step, drawn uniformly from the 96 volumes and in the plane; the changes of the values of 3D-1 |
| the windows of the loss | 64 windows of the 96 training volumes, drawn once with the generator `[0, 99]`, without changes of the values. The loss is the lumen loss as the training computes it (cross-entropy plus soft Dice; the class voxels that the scan could not show are left out), as the mean over 32 batches of two |
| name | `run/R_s90_16000` |
| pace | nice 5, two threads, one training at a time (rule 7; section 10) |

32,000 windows are 14.8 passes over the 96 volumes (arithmetic); a run of 8,000 steps of 3D-1
passed 23.6 times over its 30.

A run that is cut, by a restart of the machine or otherwise, is moved aside whole under a name
with the time, and the run is started again from its first step with the same command. That is
one run. No look of a cut run is made or read.

### 6.2 What a look is

After every 1,000 steps, at 1,000, 2,000, ... , 16,000: sixteen looks. A look is made of the
weights as they stood after that step, and holds:

1. **The loss on the fixed windows** (6.1), with those weights.
2. **Two thresholds**, by the rule of 3D-1's protocol, 4.2, as addendum 2, 1.2, reads it. The
   lumen answer is cut at 0.05, 0.10, ... , 0.95. The threshold for L is the cut with the best
   mean L (row "all") over the 12 random scans of the two threshold eyes; within 0.002 of the
   best it is the cut nearest 0.5, and of two equally near the higher. The threshold for U is set
   the same way by the best mean U. 3D-1 had one threshold eye; with two, the mean is taken over
   the twelve scans *(proposal)*. The scores of this search are used to choose and are not
   written.
3. **R's own scores on the development eyes**: on each of the 16 held volumes, L and U in the
   rows "all", "wide" and "capillary" with the recall of each row, and U in its three bands with
   the voxels of each. **R's own U of a look** is the mean over the 16 volumes of U in the row
   "all", at the look's own threshold for U. A volume whose U is no number is left out of the
   mean and counted (addendum 2, 1.5).

Printed beside, and read by no rule *(proposal)*:

- the score without a threshold: the area under precision against recall of the lumen answer
  (3D-1's protocol, 3.6). It does not depend on the cuts;
- the spread of R's own U and of its L between the four eyes (the standard deviation of the
  four eyes' means, with n - 1), and between the scans of an eye (the standard deviation of the
  four scans of an eye, pooled over the eyes);
- the share of the top rate at which the last step before the look was made: 1.00 at 1,000
  steps, 0.55 at 8,000 and 0.01 at 16,000;
- from the losses of point 1, the ratio of the loss at each doubling inside the run: 2,000 over
  1,000, 4,000 over 2,000, 8,000 over 4,000 and 16,000 over 8,000. No line is held against these
  ratios. The line of 0.95 of 3D-1 is not used.

**Twice.** The marks of every look on the 16 development volumes are saved and scored again by
`scores_second.py`. The two scorers must agree to 0.000001 in every L and U of every row, in
every recall, in the bands and in their counts *(proposal)*. Where they do not, the names and the
sizes of what differs are printed and no score, and the rule of section 8 is not read until the
coordinator has decided in writing. The saved marks are kept for the looks at 8,000 and 16,000
steps; for the others they are removed once both scorers have written, and their digests stay.

### 6.3 How a look is made without changing the training

The training of 3D-1 writes its last weights and keeps none inside a run. The copy
`train_step0.py` has one option more. After the steps 1,000, 2,000, ... , 16,000 it writes the
weights as they then stand into `looks/weights_<step>.pt`, and their digest into the log. It
does nothing else there: no pass through the network, no change of the network's mode, no
random number, no change of the optimiser. So the numbers that the training computes are those
of a run without the option.

The looks are made by another process, `looks_step0.py`, at nice 15, after the training has
ended *(proposal)*. Nobody opens a file of a look before the file `looks/ALL_LOOKS_MADE` stands,
which is written after the sixteenth look and after the second scorer has written. The kept
weights serve the looks and nothing else. No look and no weights are picked for any use: the
later experiment trains anew, from other seeds, and uses its last weights.

### 6.4 How it is shown that a run with looks trains to the same weights as a run without

By a rehearsal before the long run *(proposal: its form)*. It is a trial of the code and no
training of the step: three runs of arm R of 200 steps on the 96 training volumes, seed 91.

| run | how | what it shows |
|---|---|---|
| A | the option on: weights kept after the steps 100 and 200; nice 5 | |
| B | the option off; nice 15 | the same weights as A at the end: keeping weights changes nothing. Its seconds a step say what a step costs today when a training does not run ahead |
| C | as A, killed after the weights of step 100 are written, moved aside, started again | the same weights as A at the end: a cut run that is started again is the same run |

"The same weights" is one digest over every tensor of the network, in the order of their names:
the name, the type, the shape and the bytes. It must be the same for A, B and C at the end, and
the weights that A kept at step 200 must have it too. The lines of the loss in the logs of A and
B must be the same but for the seconds. The two looks of A are made as in 6.2, both scorers
included. Their scores are sealed: the gate prints that each is a number between 0 and 1 and
that the two scorers agree, and no value. Nobody reads a score of the rehearsal.

For the long run itself there is no second run to hold it against (rule 1). Three things tie it
to the rehearsal: the same file `train_step0.py` by its digest; the last kept weights of the
long run have the digest of its final weights; and the loss on the fixed windows that the
training wrote at its end is, to the last digit, the loss that the look at 16,000 steps
computes. If one of the three does not hold, that is a stop of 7.4. Of its own training 3D-1
showed that the same run gives the same weights twice with two threads (addendum 2, section 5).

## 7. What ends the plan

By rule 9, what ends the plan is fixed here as rules with numbers, each with where its number
comes from. The rules are read from the files of sections 4 and 5, by a script, before the gate
and before any training of the step. They are written into `stops.json` with the words below.
**When a rule ends the plan, no long run and no rehearsal starts.** Ending the plan means: the
judged design is not carried on as it stands; what follows is the owner's to decide, with the
step's numbers in hand. Nothing is drawn again, moved or mended so that a rule passes.

### 7.1 A family fails a check of the maker on eyes of the package

**The rule.** The plan ends when one asked scan (4.3) of the random or of the held family fails
one of C1 to C4 by the bounds of the maker's table, or when C1 or C2 (a) or (b) reads no pair in
an asked scan.

**Where the numbers come from.** The bounds are those of 3D-1 (addendum 1, B.6 and E.2; the
maker's table, `checks`). They were set on prototype eyes, to tell the formed families from the
stack as built. None is set anew here.

**Why it ends the plan and is not mended.** The maker is unchanged by rule 4. A family that
fails is a fault of a range (addendum 1, B.6). A mended range is another table and another
digest: another maker, and so another plan.

**What the rule risks.** C1 has little room where the grain is long. With G = 40 um it read
0.919 to 0.937 on prototype eyes at the corners of the ranges, and up to 0.948 at one point
inside them, against the bound of 0.95 (addendum 2, 6.1). One scan in 27 draws a G above 37 um
(0.0375: arithmetic on the range of G). With 24 asked scans the chance that at least one does is
0.60. Whether such a scan fails on an eye of the package is not known. If it does, the plan ends
by this rule. That is the rule of 3D-1, carried over: a failing scan is a fault of the range,
and no scan is drawn again.

**Known before this text.** One scan of one eye of the package was checked: eye 2001, random,
scan 0, passed C1 to C4. One held scan of that eye was made and not checked (the package note,
3.4).

### 7.2 Too few voxels in the base of U *(proposal; its numbers are judgements)*

**The rule.** Let B be the base of U of an eye (section 5), on all 22 eyes. The plan ends

- when the median of B over the 22 eyes (the mean of the eleventh and the twelfth in order) is
  below 2,225 voxels, or
- when more than two of the 22 eyes have a B below 500 voxels.

**Where 2,225 comes from.** The least base among the eight prototype fields of 3D-1 was 8,900
(its protocol, 3.4: 8,900 to 12,823; a count of geometry). 2,225 is a quarter of it. Why a
quarter:

- Measured on the prototype fields, as a spread and nothing more: the U of single volumes of
  one eye lay 0.063 apart between scans, and the mean U of two eyes 0.028 apart (standard
  deviations; the pilot note, section 1).
- **Not measured by anybody:** how these spreads grow when the base shrinks.
- Assumed here, as the least favourable case: all of that spread is the noise of counting, which
  grows as one over the square root of the base. Then a quarter of the base doubles it.
- The judged design gives a word nine times in ten only where the truth lies 0.018 to 0.028 from
  a line (its section 3, the table of the ways to end without a yes or a no; the numbers come
  from simulated draws, which nobody has tested). Doubled, that is 0.036 to 0.056: more than the
  0.03 that lie between the two default lines.
- Judgement: an experiment that most likely gives no word for any gain within 0.036 of a line
  is not worth its 18 to 22 machine hours.

What is judgement in this: the least favourable case itself (a part of the spread is the depth
physics of a scan, which does not depend on the base, so the true growth is slower); "doubled"
as the place to stop; the median as the number that is read.

**Where 500 comes from.** It is the least number of voxels at which the code of 3D-1 reads a
part at all (the maker's table, `checks.least_voxels`; the scorers, addendum 2, 6.3). "More than
two of 22" is about one eye in ten: judgement.

**Between the stop and the prototypes.** Where the median of B lies from 2,225 to under 8,900,
the plan goes on, and the result says in these words: "Eyes of the package have fewer voxels
under another vessel than the prototype fields had. Every reach number of the judged design was
planned with the spreads of prototype fields. The later protocol plans its reach anew, with the
spreads that this step measured on eyes of the package." At 8,900 or more the result says that
the median lies in or above the range of the prototype fields.

**Known before this text.** One eye of the package was counted: 5,382. The rule was written with
that number known. By it, that eye alone would not end the plan.

### 7.3 What does not end the plan

- The level of R's own U or L, at any look, high or low.
- The shape of R's curve. Section 8 says what it calls for; it ends nothing.
- What a step costs. The result gives the seconds, and what the later trainings would then take.
- A training or development scan that lies outside a bound of a check. It is printed, named and
  not asked (4.3).
- A seed that the package refuses (3.3).
- A base of U between the stop and the prototypes (7.2).
- Any other count of section 5. They are printed, and no rule reads them.

### 7.4 What stops the step without ending the plan

Each of these stops the step until the coordinator has decided in writing. None is mended in
silence, and none is a rule that ends the plan: a digest that is not the one named in section 2;
an eye whose two growths differ (3.4); an eye that the maker refuses or reads through the adapter
(4.2); a volume whose `physics` names another maker; the control that passes a check (4.3); a
mask that its second making does not give again, or cannot make (section 5); two scorers that
disagree (6.2); a rehearsal that does not show the same weights, or a long run that is not tied
to it (6.4); a number of the test range in any file or command of the step (11.2); the disk
below its floor or the step's folder above its bound (section 10).

## 8. What calls for the longer form

### 8.1 The rule

Let u(k) be R's own U (6.2) at the look after k thousand steps. Three numbers are taken from the
looks:

- m = u(16) - u(8): the move from 8,000 to 16,000 steps;
- p: the largest of u(8), u(9), ... , u(16), and the look at which it stands (the earliest, if
  several);
- d = p - u(16): how far the last look lies below the highest.

**The run calls for the longer form when m is above 0.03.** This is the judged design's
proposal, kept. Its word is "moves by more than 0.03". This text reads that as a rise: only a
rise says that a longer training would give more. A fall of more than 0.03 has words of its own
in 8.2 *(proposal)*.

Why it is kept. A rule is not trained. So the gain of R over a rule moves with the length of
training exactly as R's own score moves, and R alone can show whether a word that is read after
8,000 steps would still stand after 16,000.

**Where 0.03 comes from.** The judged design calls it "about what one seed can show". The
arithmetic behind that, from pilot information: in 3D-1 the U of a run lay 0.0114 apart between
trainings that differed in their seed alone (a standard deviation, pooled over its arms and its
two lengths; the pilot note, section 1). Two separate trainings then differ by 0.016 (the square
root of 2 times 0.0114), and twice that is 0.032. So 0.03 is about two standard deviations of
the difference between two separate trainings. Two looks of one run share their first weights
and their first 8,000 steps, so they should lie nearer to each other than two trainings do. How
near is not measured. The number is a judgement. It is also the distance between the two
default lines of rule 6; that is no part of the rule, and the rule stays as it is written if
the owner sets other lines.

What the look at 8,000 steps is, and what it is not, stands in section 13, point 3.

### 8.2 What the step says, case by case

Every pair of m and d falls into exactly one row. (d is never below 0 and never below -m,
because u(8) is one of the looks from which p is taken. So a fall of more than 0.03 from 8,000
to 16,000 steps always stands in the third row.) The words are fixed.

| case | the result says |
|---|---|
| m above 0.03, d at most 0.03 | "R's own U rose by m from 8,000 to 16,000 steps: more than 0.03. This calls for the longer form." |
| m from -0.03 to 0.03, d at most 0.03 | "R's own U moved by m from 8,000 to 16,000 steps: not more than 0.03. This run does not call for the longer form. One run cannot show a move of 0.03 or less." |
| d above 0.03, m at most 0.03 | "The curve is not monotone. R's own U was highest after P steps (p) and stood at u(16) after 16,000: lower by d, more than 0.03. The step picks no look and no weights. This run does not call for the longer form and does not clear the shorter one." |
| d above 0.03, m above 0.03 | both sentences of the first row, then the first three sentences of the third row |

**If the curve is not monotone.** The words "not monotone" are used only as the table uses
them: the last look lies more than 0.03 below an earlier look from 8,000 steps on. A fall of
0.03 or less is not told from the noise of one run and is not called a fall. In that case the
step gives the whole curve of the sixteen looks, the number of looks that lie below the look
before them, and the loss on the fixed windows at every look. A training whose score on new eyes
falls while its training loss still falls fits its 16 training eyes more than eyes; whether the
loss still fell is in those numbers. The step proposes nothing further.

Beside the rule, with no rule reading them: the same three numbers for L, and u(8) - u(4).

If u(8) or u(16) is no number, or the two scorers disagree at a look that the rule reads, the
rule is not read and the result says "not read", with the reason.

### 8.3 Whose choice it is

The step says what its rule calls for. **The choice between the forms is the owner's.** The
default that the owner was given says that the curve comes back with a proposal. The step does
not start a training of the later experiment, and it does not write its protocol.

## 9. What the step writes and prints, and what it never writes or prints

All files lie in the step's folder. A file holds what was done and found, with times read from
the clock in the command that wrote them (rule 10). No file says how the work was organised.

| file | holds |
|---|---|
| `text_of_step_0.md`, `text_of_step_0.sha256` | this text, fixed, and its digest. Every record below names the digest |
| `frozen/`, `frozen/COPIES.json` | the byte copies of section 2, and the digests on both sides |
| `harness/`, `harness/CHANGES.md` | the changed copies and the new scripts; every change with its reason, and a diff of every changed copy against its original |
| `networks/` | the four files of each of the 22 fields |
| `eyes.json` | 3.5 |
| `cache/` | 4.2: 136 volumes, 22 truth files, `index.csv`, `digests.json` |
| `checks/<family>_field<e>_q<q>.json`, `checks/checks.json` | C1 to C4 of every scan that was checked, without the two numbers of 4.4, and what the maker counts of the scan; which scans were asked; the control; the least room of each bound; every scan outside a bound |
| `counts/counts.json` | section 5 |
| `stops.json` | the rules of section 7 as they were read, with their numbers and the fixed words |
| `gate/gate.json`, `gate/report.md` | section 11.2, point by point |
| `rehearsal/` | the three runs of 6.4, their digests of weights, their logs; the sealed looks of run A |
| `run/R_s90_16000/log.jsonl`, `record.json`, `weights.pt` | the long run: the loss every 50 steps with the seconds a step; the record of the run; the last weights |
| `run/R_s90_16000/looks/` | the sixteen kept weights; `looks.json` with the sixteen looks of 6.2; the marks at 8,000 and 16,000 steps; what the second scorer wrote; `ALL_LOOKS_MADE` |
| `run/R_s90_16000/beside.log` | every five minutes: the time, the load, and every process that takes more than a fifth of a processor *(proposal)* |
| `result/result.json`, `result/result.md` | the result of the step: numbers, the fixed sentences of sections 7 and 8, and the limits of section 13. If a rule of section 7 ends the plan, the result holds the counts, the checks and `stops.json`, and says that no training was run |
| `torch_processes.log`, `opened/` | a line for every process that loads PyTorch before it computes, as 3D-1 had it; for every process the files that it opened and its command line |
| `LOG.md`, `DISCLOSURES.md` | what was run, in order, with times; what was not as this text says |

**What the result holds.** The counts with the sentence of 7.2. The checks with the least room
of each bound. The sixteen looks: the loss on the fixed windows, the two thresholds, R's own U
and L with their rows, the bands, the spreads between eyes and between scans. The three numbers
and the sentence of section 8. The seconds a step of the long run (the median, the least and the
greatest mean of 50 steps), the seconds of the whole run, the peak memory, the seconds a step of
rehearsal run B, and what the later trainings would take at the long run's pace: 192,000 steps
in the shorter form and 384,000 in the longer (arithmetic). The limits of section 13, word for
word.

**What it prints.** What the files hold, and nothing else. Before the long run starts, the gate
writes the lines of the later experiment as they then stand in writing, with the time
*(proposal)*: the default of rule 6, or the owner's own lines if the owner has set them by then.
A line that changes after the first look was made is named in the result as changed after a
level of R could be seen.

**What the step never writes and never prints:**

- a score of a rule on any eye, the two numbers of 4.4 among them;
- a difference between two arms, or between an arm and a rule; a level of R beside a number of
  an arm or of a rule of 3D-1;
- a word of the later experiment about a number of this step, or a level of R held against the
  lines of rule 6;
- a number from 444001 to 444999 as a seed, or anything made from one;
- a score of the rehearsal;
- a picture, an array or a label made with the preset, in anything that leaves the step's
  folder. The volumes, the truth files, the marks and the weights stay in the folder; numbers
  may be reported (rule 4);
- anything under `S/three_d/exp1`, into the grower, or into the package's repository;
- a time that was not read from the clock in the command that wrote it.

## 10. Cost and pace

### 10.1 Machine hours, part by part

Arithmetic on times of 3D-1 and of the one eye of the package that was timed. Sources: the queue
log of 3D-1 (`harness/runs/queue.log`) as `S/three_d/exp2_options/memo/cost.json` reads it; the
package note, 1.2 and 3.3; the cache log of 3D-1 as that note quotes it.

| part | count | each | hours | at nice |
|---|---|---|---|---|
| growing the eyes, twice | 44 growths | 20 to 30 s | 0.24 to 0.37 | 15 |
| the truth of the fields | 22 | 14.7 to 23.3 s | 0.09 to 0.14 | 15 |
| the volumes | 24 first scans of a field and family; 112 further scans | 3.9 to 11.3 s; 1.8 to 3.1 s | 0.08 to 0.17 | 15 |
| the checks: every scan made again in memory, and checked | 136 scans, and the control | the same seconds, and 1.6 s a check | 0.16 to 0.25 (an estimate) | 15 |
| the counts, with the second making of two masks | 22 eyes | 10 to 20 s (not timed: an estimate) | 0.06 to 0.12 | 15 |
| the rehearsal | 3 runs of 200 steps, one of them at nice 15; 2 looks | 0.26 to 0.34 s a step at nice 5; 1.67 to 1.94 s at nice 15 | 0.11 to 0.26 | 5 and 15 |
| **the long run** | 16,000 steps | twice a run of 8,000 steps of 3D-1 (2,161 to 2,482 s) | **1.20 to 1.38** | 5 |
| the sixteen looks | 16 x (thresholds on 12 scans, and 16 volumes scored) | 25 to 30 s for six scans; 2.5 to 3.9 s a volume | 0.42 to 0.57 | 15 |
| the second scorer, the gate | | seconds to minutes (an estimate) | 0.05 to 0.12 | 15 |
| **sum** | | | **2.4 to 3.4** | |

No run of 3D-1 was 16,000 steps long; twice the time of 8,000 is worked out, not measured.

The judged design gives this step 1.7 to 2.2 machine hours. This count differs because it has
every eye grown twice, the thresholds set at every look, the checks on every scan, the rehearsal
and the second scorer.

These are hours of the machine. The building of section 11.1 comes before them: half a day by
the judged design, which is a judgement that nobody has tested.

### 10.2 What the hours rest on, and what they become without priority

The time of the long run is that of trainings that ran at nice 5 with two threads, one at a
time, ahead of the other work (3D-1, `COORDINATOR.md`, A15; rule 7). When a training of 3D-1's
harness did not run ahead, a step took 1.67 and 1.94 s at loads of 5.9 and 6.6
(`harness/timing.json`, `earlier_measurements`). At that pace the long run takes 7.4 to 8.6
hours. In the same record a scored volume took 5.9 to 6.5 s at those loads, against 2.3 s in a
quieter hour: 2.6 to 2.8 times as long. The looks then take 1.1 to 1.6 hours.

### 10.3 Pace

- The long run and the rehearsal runs A and C: nice 5, two threads. Everything else: nice 15.
  One job of the step at a time.
- The long run starts only while no other training runs on the machine. The command that starts
  it writes the list of processes into the run's record and refuses while another process trains
  a network; the coordinator confirms in one written line. The record holds the niceness that
  the process had. If another training starts while the run is under way, `beside.log` shows it
  and the result says so; the run is not stopped for it, because no weight depends on the pace.
- The long run is started detached, so that it lives on when the shell that started it ends, as
  the queue of 3D-1 was.

### 10.4 Disk

| kept | size | from |
|---|---|---|
| 136 volumes | 150 to 190 MB | 1.1 to 1.4 MB a volume in 3D-1 |
| 22 truth files | 29 to 33 MB | 1.3 to 1.5 MB a file in 3D-1 |
| the networks of 22 fields | 169 to 198 MB | 7.7 to 9.0 MB a field (the package note, 1.2) |
| weights, marks of four looks, copies, records | 29 to 54 MB | 0.36 to 0.45 MB for one set of weights; 0.17 to 0.45 MB for the marks of a volume |
| **sum** | **about 380 to 475 MB** | arithmetic |

**The bound of the step's folder is 600 MB** *(proposal: the arithmetic with about a quarter of
room; a judgement)*. The machine's floor is 8 GB of free disk (rule 7). Before a job that writes
more than 50 MB, 8.3 GB must be free; before every other job, 8.1 GB; and before every job the
folder must hold less than 600 MB. These three numbers of gigabytes are 3D-1's (`COORDINATOR.md`,
A15; addendum 2, section 5). 11.4 GB were free at 08:19:04 UTC on 6 December 2026 (`df`, read
with the clock in one command).

## 11. What has to be built, and the gate

### 11.1 To build

Every script runs with `-B`, under the guard of `places_step0.py`, and writes a record with the
time and the files it opened.

1. `frozen/` with `COPIES.json` (2.6).
2. `places_step0.py`: the three lists of eyes and nothing else as a field; every function that
   makes a path refuses a field that is not in the lists; the guard refuses every path whose
   name holds `eye` or `field` before a number from 444001 to 444999, every open for writing
   under `S/three_d/exp1` or under the grower, and every closed place (the folders of the 2D
   experiments but for the Python of 2.4, the real data, the sealed folders of 3D-1).
3. `grow_step0.py`: one eye a process (3.3), its entry in `eyes.json` (3.5), and the second
   growth with its comparison (3.4).
4. `make_cache_step0.py` (2.3, 4.2).
5. `checks_step0.py`: C1 to C4 on a scan (4.3), without the two numbers of 4.4; the asked scans,
   the printed scans, the control; `checks.json`.
6. `count_step0.py` (section 5).
7. `stops_step0.py`: reads `checks.json` and `counts.json`, writes `stops.json` (section 7).
8. `train_step0.py` (2.3, 6.1, 6.3).
9. `looks_step0.py`, with the call of the second scorer (6.2).
10. `start_long_run.sh` and the watcher that writes `beside.log` (10.3).
11. `gate_step0.py` (11.2).
12. `result_step0.py`: reads the files of the step and nothing else; writes the result with the
    fixed sentences.
13. Tests. Each changed copy and each new script has tests. Among them, on made-up input: a
    field of the closed range is refused before any file is opened; a scan that fails a check
    ends the plan in `stops.json`; a median of the base on either side of 2,225, and three eyes
    below 500; the four cases of 8.2 from made-up looks; the two numbers of 4.4 reach no file; a
    process in the role of a training is refused every file of a threshold or development eye;
    the counts of section 5 on a planted field whose counts are known by construction. The
    self-test of the two scorers passes with the copies.
14. `harness/CHANGES.md`, `LOG.md`, `DISCLOSURES.md`.

Before the gate, every changed copy and every new script is read by someone who did not write
it, against the table of 2.3 and against this text, line by line for the changed copies.

### 11.2 The gate before the long run

The long run starts only when every point holds. The gate writes each with its numbers.

1. **This text.** It has the SHA-256 of its digest file. The register holds the seeds of 3.2
   with this digest and the commit of the grower. The gate also writes whether the search of the
   register for these numbers was run in the folders that were closed to the register, and what
   it found; that line does not stop the step, which has no test eye.
2. **The grower** (2.1): the commit, the clean tree, the digest of its source, no compiled file.
3. **The copies** (2.2, 2.3, 2.6): every digest, on both sides. The maker's digest is
   `da11a0ae...3a2c` as written out in 2.2.
4. **The changed copies**: the diffs stand in `CHANGES.md`; the reading of 11.1 is written, with
   what it found.
5. **The eyes**: 22 entries; each grown twice with the same four digests; each read through the
   door of the format.
6. **The cache**: 136 volumes and 22 truth files by the table of 4.1; every file has the digest
   of the cache's list; every volume names the maker's digest; every seed of a scan is 100 e + q
   of a field of the lists.
7. **The checks and the counts**: `stops.json` stands and says that no rule of section 7 ended
   the plan; the control failed as asked; both second makings of section 5 agree.
8. **The tests** of 11.1 pass.
9. **The rehearsal** (6.4): the three digests of weights are the same; both looks of run A were
   made; the two scorers agree; no score was printed.
10. **No seed of the test range was touched.** Shown by four things: the lists of
    `places_step0.py` and the test that the guard refuses the range; the files that every
    process of the step opened and every command line, searched; every field and every seed of
    a scan in `index.csv` and `eyes.json`; and a search of every text file and every file name
    under the step's folder for a number from 444001 to 444999, alone or after `eye`, `seed`,
    `field`, `e` or `_`, and for a seed of a scan from 44400100 to 44499999. The search finds no
    line but those that name the range as closed (this text, `places_step0.py`, the gate, the
    tests); these are listed by file and line. What this cannot show is a command that was typed
    outside the step's scripts.
11. **The disk** (10.4): at least 8.1 GB free, the folder below 600 MB.
12. **The machine** (10.3): the list of processes; no other training; the coordinator's line.
13. **The lines** of the later experiment as they stand in writing, with the time (section 9).

### 11.3 The order

1. The text is fixed, and the seeds of 3.2 are entered into the register.
2. The copies; the changed copies and the new scripts; their tests; their reading.
3. The 22 eyes, each grown twice.
4. The cache.
5. The checks with the control, and the counts.
6. `stops.json`. If a rule of section 7 ends the plan, the step ends here with its result.
7. The gate, with the rehearsal inside it.
8. The long run.
9. The sixteen looks, by both scorers.
10. The result.

## 12. How this step answers amendment A10 of 3D-1

**What A10 asked** (3D-1, `COORDINATOR.md`, A10). An arm that is trained from nothing has a rate
and a number of steps of its own, "fixed by a rule that is written now and that reads the
training side only (the loss on the volumes it is trained on, never a score on validation or
test eyes)". And
"trained out" is asked of every arm from which a difference is read. 3D-1's protocol, 4.2, made
that a line of 0.95 on a training loss, and says: "No score on a threshold or test field enters
this decision."

**Why A10 was written**, as far as its source was read for this step: in the earlier 2D tests an
arm that had not finished training made gains unreadable, so "trained out" was asked of every
arm from which a difference is read, by a rule fixed before the first training. That source
gives no reason for the number 0.95.

**What this step does.** It reads scores of development eyes along one run, and its rule of
section 8 says which of two forms that run calls for.

**It answers A10 in part.**

- *It chooses no weights.* The kept weights serve the looks. The later experiment trains anew,
  from other seeds, and uses its last weights.
- *It chooses no number of steps by itself.* Both forms and their lengths were named before this
  step: 4,000 and 8,000 steps, or 8,000 and 16,000. The rule names one of two; the owner
  chooses. Whatever is chosen, every arm of the later experiment has the same lengths.
- *It reads no test eye.* None exists.
- *Its rule is fixed before the run*, as A10 asks of every such rule.
- *It also reads the training side*, with no line: the loss on the fixed windows at every look,
  and its ratio at each doubling inside the run.

**Where it does not answer A10.** The number that the rule of section 8 reads is a score on
development eyes, and A10 asked for the training side only. The length of the later trainings
is then chosen with a score of R in view. This text does not claim otherwise.

**Why the step departs there.** The training side of 3D-1 could not say what a reading needs.
Its line "cannot be met with any assurance at a length that this machine can run", and no loss
on an eye outside the training was taken along a run, so nobody knows whether a network had
stopped gaining on new eyes (the note on the trainings, "In short", point 6, and section 8).

**What limits the departure.** The eyes are development eyes, apart from the threshold eyes. R is
seen and the later arm H is not; so the judged design keeps a check of its own inside the later
experiment: the move of each difference from one length to the next. And *(proposal for the
later protocol, which this text cannot fix)* the later experiment takes other development eyes
for that check than 385003 to 385006, so that the eyes that helped to choose the form are not
the eyes on which the move of a difference is measured.

## 13. What the step cannot show, and what stays not known after it

**It cannot show:**

1. Whether R finds more than a rule on eyes of the package. No rule is scored.
2. A small move. One run with one seed shows a move of R's own U above 0.03 and not one below.
3. What a training of 8,000 steps gives at its end. The look at 8,000 steps lies inside a run of
   16,000: the rate stands at 0.55 of its top there, and at 0.01 at the end of a run. So the move
   from 8,000 to 16,000 steps holds two things at once, more steps and the end of the schedule,
   and the step cannot part them. In 3D-1 the loss of the batches of a longer run, at the step
   where a shorter run ended, lay within 1.6 % of the shorter run's end (the note on the
   trainings, section 3); for a score on new eyes that is not known.
4. How a difference between two arms moves with the length. It sees one arm.
5. How far two trainings lie apart on eyes of the package. It has one.
6. How the spread of U grows as the base shrinks. A count is no spread. The step gives R's own
   spread between four eyes, which is three degrees of freedom.
7. That a family passes its checks on scans that were not read: the corners of the ranges that
   no scan drew, and the eyes of a later test.
8. Anything about real scans, or about eyes of real people. The capillary beds of the package
   have been judged by no panel. The eyes are those of one commit on a side branch. The volumes
   are made by scratch code on a frozen copy of the instrument, which is not the package's
   instrument of today. The depth physics of both families is assumed. The flow is not solved.
   The retina is flat at its top.
9. The same bytes on another machine (3.4).
10. That nobody touched a seed of the test range outside the step's scripts (11.2, point 10).

**Not known after the step:**

- Whether the spreads and the moves of prototype eyes at 2,000 and 4,000 steps carry to eyes of
  the package, to 8,000 steps and to 16 training eyes, beyond what one run of R shows.
- Whether a check of the length on one doubling works at all. It is as untried as the line of
  0.95 was.
- What a step costs on another day, and what the whole later experiment costs when its trainings
  do not run ahead. The step has one run at nice 5 and 200 steps at nice 15.
- What a mended maker gives on the package's instrument of today.
- When the merge reaches the development branch, and whether that branch then grows the bytes of
  commit 8afc4d2.
- Whether the source of A10 holds a reason for "the training side only" that stands against
  section 12. What was read of it for this step gives the reason for "trained out" and none for
  that clause.
- The lines that the owner will set, and which form the owner will choose.

## 14. The proposals of this text, in one place

Each is this text's and not a decided rule. Each stands until the coordinator strikes or changes
it before the text is fixed.

1. An addendum is written before the first look is made, or not at all (status).
2. `nets.py` and `data.py` stay byte copies; the changed places are put under the name `places`
   in memory (2.3).
3. 385001 and 385002 set thresholds; 385003 to 385006 serve development (3.1).
4. Training seed 91 for the rehearsal (3.2).
5. 558017 to 558020 and 385007 to 385010 are set aside; a seed that the package refuses is
   replaced by the lowest of them; an eye that the package grows is never replaced (3.2, 3.3).
6. Every eye is grown twice (3.4).
7. Which scans the checks are asked of, which are printed, and the scan with r = 0 (4.3).
8. The control in the family `as_built`, in memory (4.3).
9. How check C4 and rule 2 are both held (4.4).
10. The second making of two masks, and the extra counts of section 5.
11. With two threshold eyes the mean is taken over their twelve scans (6.2).
12. Printed beside the looks: the score without a threshold, the spreads, the rate, the ratios of
    the loss (6.2).
13. Both scorers on every look (6.2).
14. The looks are made after the run, from kept weights, and nobody opens one before all are
    made (6.3).
15. The form of the rehearsal: three runs of 200 steps, one of them at nice 15, one of them cut
    and started again; its scores sealed (6.4).
16. The rule of 7.2 with its two numbers, and the sentence for a base between the stop and the
    prototypes.
17. What stops the step without ending the plan (7.4).
18. The judged design's 0.03 is kept, and its "moves" is read as a rise; the numbers p and d,
    the four cases and their words are added (section 8).
19. The watcher's log (section 9).
20. The lines of the later experiment are written down at the gate, with the time (section 9).
21. The bound of 600 MB (10.4).
22. The later experiment takes other development eyes for its own check (section 12).
