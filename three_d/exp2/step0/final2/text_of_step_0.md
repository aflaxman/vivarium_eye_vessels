# Step 0 of the second 3D experiment: the text that is fixed before the step is built

**Status.** Written 2026-12-06 15:06:52 (UTC; the clock was read in the command that put this
time here). This text replaces the draft of the same name (`draft/text_of_step_0.md`, SHA-256
`23573aa4043e8fd3cbb111251a4b6b461ec41c3cc0ed2a5ab031e8dc03f43a3b`),
the mended text that followed it (kept to the byte as `final/mended_text_of_step_0.md`,
SHA-256 `ab8e839b7c8809c6e13bc06890e8f2c99d0c184244f2bc1d6b66723133bde1dc`)
and the text that carried rulings 1 to 21 (kept to the byte as `final/text_of_step_0.md`,
SHA-256 `ab5621cad6a14e7f58e21568000c1698e18df04a16a990601843b566d59efa38`).
What two readings of the draft found, and what was changed for each finding, stands in
`attack_run/attack.json`, `attack_validity/attack.json` and `mend.json`. What the draft, its
readings and the mend had left to the coordinator is decided by the coordinator's rulings, which
stand in four files: rulings 1 to 15 in `RULINGS_OF_THE_COORDINATOR_0959.md` (SHA-256
`c690e0731ee76158a53f06f8c79800237aec40506fc3a25138dc233b08da423e`), rulings 16 to 21 in
`RULINGS_OF_THE_COORDINATOR_1045.md` (SHA-256
`611eaa8db625f4c7c82b6347ba12cf9cc2b8eccafff24c309b21855ce7205bbb`), rulings 22 to 33 in
`RULINGS_OF_THE_COORDINATOR_1207.md` (SHA-256
`dac092721eb98560a84dde129767922bae3847cca1d020204137a329a7a56fc2`) and rulings 34 to 38 in
`RULINGS_OF_THE_COORDINATOR_1402.md` (SHA-256
`67dc0388ea35418dccb3149ad6f52e1907ed0f0a3a3355bf055a7ee28cf3f683`).
Rulings 22 to 33 answer two checks of the text that carried rulings 1 to 21
(`final_check_rulings/check.json` and `final_check_builder/check.json`: thirty findings, each
with words to put instead). Rulings 34 to 38 answer two readings of the text that carried
rulings 1 to 33 (kept in `final2/as_the_two_readers_read_it/`; the readings are
`final2_check_carried/check.json` and `final2_check_builder/check.json`: thirty findings, each
with words to put instead).
This text carries all the rulings, and 0.4 says where. What was changed in the mended text for
each ruling stands in `final/apply.json`; what was changed for each finding of the two checks,
in `final2/apply.json` and `final2/changed_passages.md`; what was changed for each finding of
the two readings, in `final2/settled.json`.
**When this text was written, nothing of the step
had been built, grown, made, trained or scored.** It becomes the fixed text when a file with its
SHA-256 stands beside it. From then on it is not changed.

**An addendum.** A later need is an addendum beside this text, with a digest of its own. It is
written before the first eye of the step is grown, or not at all, and never to sections 7 and 8
once one of their inputs exists (ruling 10). From the first growth on, what is not as this text
says is written into `DISCLOSURES.md` and changes no rule. A stop of 7.1 or 7.4 is answered by a
written word of the coordinator. It says whether and how the step goes on, or, after a stop of
7.1, that the plan ends. It changes no seed, no asked scan, no bound and no sentence of sections
7 and 8. The word stands in `LOG.md`, written by a command that reads the clock, in these words
(ruling 26): "Word of the coordinator after the stop of 7.1: the plan ends. <time>"; or "Word
of the coordinator after the stop of 7.1 [or 7.4]: the step goes on: <how>. <time>"; or, after
a stop of 7.4, "Word of the coordinator after the stop of 7.4: the step does not go on.
<time>". Where the owner gave the word after a stop of 7.1, the coordinator writes it in the
same words with "of the owner" in the place of "of the coordinator" (ruling 37).

**What holds, and in which order.** First the ten rules that were decided for this step before
this text (0.3), as the coordinator's rulings changed them (0.4). Then the files. Then the
design that was judged for the second experiment. Where these part, the place is named. Where
neither the rules nor the rulings decide, the text proposes: such a sentence is marked
*(proposal)*, or stands in a passage that section 14 names as a proposal; section 14 lists
every one. A number that is a judgement is called a judgement.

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
| the page that went to the owner | `S/for_the_owner/options_for_a_second_3d_test.md`: the three options and the three questions that the owner was given |
| the rulings | `RULINGS_OF_THE_COORDINATOR_0959.md` (rulings 1 to 15), `RULINGS_OF_THE_COORDINATOR_1045.md` (rulings 16 to 21), `RULINGS_OF_THE_COORDINATOR_1207.md` (rulings 22 to 33) and `RULINGS_OF_THE_COORDINATOR_1402.md` (rulings 34 to 38), all four in `S/three_d/exp2/step0`; "ruling 5" names one of them |

The judged design, the page that went to the owner and the rulings are held by digest (2.5).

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
- *Level*, *move* and *spread*: a level is the value of a score itself. A move is the difference
  of the same score between two sets of weights of arm R; it holds no level. A spread is a
  standard deviation: of a score between eyes or between the scans of an eye, or of a move. It
  holds no level either. *Sealed*: written into the folder `sealed/` of the step and opened by
  nobody (6.5).
- *Family*: one set of forms by which the volume maker turns a scan into a volume in depth.
  *Random*: every number of the depth physics is drawn anew for every scan. *Held*: other forms,
  which no training of arm R sees. Both are assumed forms; neither is a device's.
- *Arm R*: a network that is trained on volumes of the random family. *Rule*: a hand-written
  method without learning; 3D-1 had seven.
- *Tail*: the copy that a vessel leaves in the depths below it in a volume. *Grain*: the speckle
  of a signal. *Noise*: what a volume holds where nothing flows.
- *Step*: one change of a network's weights, made from two windows of 16 x 64 x 64 voxels.
  *Loss*: the number that a training lowers. *The short run* and *the long run*: the trainings
  of 8,000 and of 16,000 steps. *End*: the last weights of a run. *Look*: what is made of the
  weights that the long run kept after every 1,000 steps (6.2). *Seed*: a whole number that
  names an eye, a scan or a training. *Digest*: the SHA-256 of a file. *The digest of the
  weights* is another thing: one SHA-256 over the tensors of a network (6.4).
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

They are quoted as they were decided. The rulings have since changed two of them. A note in
brackets marks each place, and 0.4 says what holds now.

1. Only arm R is trained: one run of 16,000 steps, with a training seed of its own that the
   later test will not use. *(Changed by ruling 6: two runs, of 8,000 and of 16,000 steps.)*
2. No hand-written rule (the seven rules of 3D-1) is scored on any eye of the package in this
   step. No second arm is trained. Nothing that the step prints or writes is a difference
   between two arms or between an arm and a rule. The step may print the level of R's own
   scores on development eyes. *(The last sentence is replaced by ruling 1: the levels are
   sealed.)*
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

### 0.4 The coordinator's rulings

Thirty-eight rulings stand in four files (named at the head of this text). Rulings 1 to 15 were
written after the draft and its two readings. Rulings 16 to 21 were written after the mend; they
answer the twenty points that the mend had put to the coordinator (`mend.json`). Rulings 22 to
33 were written after two checks of the text that carried rulings 1 to 21; they answer the
thirty findings of those checks. Rulings 34 to 38 were written after two readings of the text
that carried rulings 1 to 33; they answer the thirty findings of those readings. Together they
decide what had been left to the coordinator. Two of them change a rule of 0.3:

- **Ruling 6 changes rule 1.** R is trained twice with the training seed 90, each time from its
  first weights with a schedule of its own, as 3D-1 made its twins: one run of 8,000 steps and
  one of 16,000 (section 6). No second arm is trained.
- **Ruling 1 replaces the last sentence of rule 2.** The step shows of R's scores on the
  development eyes only how they move. The scores themselves are sealed (6.5). Ruling 17
  completes it: at the end of each of the two runs the step also shows how far the scores lie
  apart between eyes and between scans, and no mean of them.

Where each ruling is carried:

| ruling | in short | where |
|---|---|---|
| 1 | the levels of R are sealed; only moves are shown | 6.2, 6.5, section 9 |
| 2 | the judged design and the page that went to the owner are held by digest; the gate writes the lines and the design down before the first eye is grown; one fixed sentence in the result | 2.5, 9.3, 11.2 |
| 3 | what is already open of a rule on an eye of the package is told as a fact; three files are closed | 7.1, 11.1 |
| 4 | C4 stays for threshold and training eyes, without the L of a threshold; never on a development eye | 4.3, 4.4 |
| 5 | a failed check stops the step and does not end the plan by itself; the asked scans stay | 4.3, 7.1 |
| 6 | two trainings of R; the rule reads their two ends | section 6, section 8 |
| 7 | the fixed words of the rule, and what one pair of trainings can bear | section 8 |
| 8 | the stop for too few voxels is kept and called a backstop | 7.2 |
| 9 | the eyes are grown with the package's defaults; the count is made a second time on six eyes with every row drawn | 3.3, 5.2 |
| 10 | until when an addendum may be written | the head of this text |
| 11 | the gate's search for the test range | 11.2 |
| 12 | the small mends of the reading on the run | 2.1, 2.3, 2.4, 3.4, 6.3, 6.4, section 11 |
| 13 | what section 13 also says; a mark in the folder of the development volumes | section 13, 9.4 |
| 14 | the register gets the seeds and what was done on which eyes; of the folder with PyTorch only the Python is run | 3.2, 2.4 |
| 15 | the owner is told the hours that this text counts | 10.1 |
| 16 | the second count is made in two ways, with the parameters of the prototype's networks and with every row drawn alone: twelve networks, each grown twice, counted and removed | 3.3, 3.4, 5.2, 10.1 |
| 17 | spreads are shown, means are sealed: at the end of each run the spread of U and of L between the four development eyes and between the scans of an eye | section 1, 6.5, 9.2, 9.4, section 13 |
| 18 | the register's search in the closed folders was run; the gate writes the sentence and does not ask for the search again | 11.2 |
| 19 | the coordinator's written line comes twice; the short run is trained first; how a training on the machine is told stays | 6.1, 10.3, 11.2, 11.3 |
| 20 | eight points are confirmed as the mended text read them; the judged design is not edited before this text is fixed | 2.4, 2.5, 4.4, 6.2, 6.4, 6.5, 7.1, 9.4, 10.3 |
| 21 | nobody installs the package again in `/opt/vev` while the step runs; the coordinator names the three closed files as closed to whoever writes or reads for the second experiment later | 3.4, 7.1 |
| 22 | every finding of the two checks of the text that carried rulings 1 to 21 is taken, with the words that its check gives unless a ruling says otherwise | the places that rulings 23 to 32 name below; what the third rulings left to this text stands in 14.1; finding by finding in `final2/apply.json` |
| 23 | the seal: what the result can say of it, and what the step cannot show; a mark with the kept weights; the coordinator's part | 2.3, 6.3, 9.1, 9.2, 9.4, section 13 |
| 24 | a new script, `second_step0.py`, calls the second scorer once for every look and end, with `--cells`; what is written into `sealed/`; the moves, the spreads and m are formed from the scores of the first scorer | 2.3, 2.4, 6.2, 6.5, 10.1, 11.1 |
| 25 | the gate is called three times; what can only show after its third call is held by the program of the moves and by the result; what the runner writes and holds | 2.3, 6.4, 6.5, 9.1, 9.2, 10.4, 11.1, 11.2, 11.3 |
| 26 | what the gate reads has a file and fixed words: the reading of the changed copies, the coordinator's lines and words, what a process printed, that nothing under 3D-1 was written, and `legacy` of every field | the head of this text, 2.3, 4.2, 9.1, 10.3, 11.1, 11.2, 11.3 |
| 27 | the closed places are named by path | 2.3, 11.1 |
| 28 | a sixth role, `copy`; what a process of `make` may also read; the runner has no guard; which Python runs what | 2.3, 2.4, 11.1 |
| 29 | the memory of a training: measured in the rehearsal, written at the third call of the gate, and held before the two runs | 11.2 |
| 30 | the small things, each as its check words it | the head of this text, 0.4, section 1, 2.3, 3.3, 3.4, 4.4, 5.1, 5.2, 6.2 to 6.5, 7.1, 7.2, 7.4, 8.2, 9.1, 9.2, 9.4, 10.3, 10.4, 11.1, 11.2 |
| 31 | one clause in the fixed sentence of the second count: "as far as is known" | 3.3, 5.2 |
| 32 | the hours and the disk are worked out again | 10.1, 10.2, 10.4 |
| 33 | how this text is read once more before it is fixed | no sentence of the step; what that reading writes is among the files of 9.1 that are older than the digest file |
| 34 | every finding of the two readings of the text that carried rulings 1 to 33 is taken, with the words that its reader gives; where two findings speak of one sentence, one wording carries both | 6.2, 6.5, 9.2, 11.1, 11.2 and 11.3, and the places that rulings 36 and 37 name below; the fourth file of rulings is named at the head of this text and in 0.1, 2.5 and 9.1, and counted in 0.4; finding by finding in `final2/settled.json` |
| 35 | between rulings 30 and 32, ruling 30 holds for the three sentences of 7.1 and 7.2 that it changed; the two readings of ruling 17 that 14.1 calls decided stand, and this ruling confirms them | no word of this text changes for it; 7.1, 7.2 and 14.1 stand as they were |
| 36 | a stop of 7.4 that a word of the coordinator lets pass: whatever finds a stop prints one fixed line, which one function makes and the runner writes into `LOG.md`; after a word that the step goes on, the script or the call is run again and goes on past the stop; a point of the gate that fails by such a stop counts as held; every role may read `LOG.md`; the result tells every such stop with its word. No stop is mended in silence, and a word moves no bound, draws nothing again and takes no scan out | 2.3, 7.4, 9.1, 9.2, 11.1, 11.2 |
| 37 | the other findings, each as its reader words it: a call of the gate that does not hold; what the result, the gate and the records read and hold; who starts a training; one case more of "not read" in 8.2; and the small things | the head of this text, 2.3, 6.2, 8.2, 9.1, 9.4, 10.1, 10.3, 11.1, 11.2, 11.3, section 13 |
| 38 | the hours and the disk are looked at once more, and the head line of the hours changes only if a row moves; how the changes are held once more before this text is fixed | 10.4 (what the files written before the step add; no row of the hours or of the disk moved); what that holding writes is among the files of 9.1 that are older than the digest file |

## 1. What the step is for, and what it is not

The step counts, on 22 eyes that the package's capillary code grows at one commit, the voxels on
which the score U of a later experiment would rest. On six of them it counts again, in two ways,
with every row of the node table drawn. It runs the checks of the volume maker of 3D-1 on such
eyes, in the two families of depth physics that the later experiment would use. It trains the
main arm R twice, for 8,000 and for 16,000 steps. It scores both ends, and the long run after
every 1,000 steps, on four development eyes. Of these scores it shows how they move and, at the
two ends, how far they lie apart between eyes and between scans; the scores themselves are
sealed. It says what one step of training costs on this machine today. And it fixes, before any
of this runs, what stops the step, what ends the plan and what calls for the longer form of the
later experiment.

What it is not:

- **No protocol.** It fixes no rule of reading, no number of trainings, no test and no word of
  the second experiment. It writes down how the judged design and its lines stood before the
  first eye is grown (9.3), and it fixes none of that.
- **No test eye.** None exists, none is grown, none is named. No number from 444001 to 444999 is
  touched (rule 3).
- **No rule is scored**, but for what one check does inside itself. None of the seven rules of
  3D-1 is run on any eye of the step (rule 2). Check C4 of the maker holds a plain threshold
  against the truth inside itself. By ruling 4 it is run on threshold and training eyes, its
  inner L of a threshold, with and without the one-line rule, is dropped, and it is never
  computed on a development eye (4.4).
- **No second arm and no difference.** No arm but R is trained or scored. Nothing that the step
  writes or prints is a difference between two arms or between an arm and a rule.
- **No level of R is shown.** The scores of R on the development eyes are sealed (6.5). The step
  shows their moves and, at the two ends, their spreads between eyes and between scans. A
  spread holds no level, and no mean of a score is shown (ruling 17).
- **No line is chosen.** The lines of rule 6 are quoted there as the default. The step reads
  nothing against them, and no file of the step uses the words "clearly more" or "no more than a
  rule" of a number that the step measured.
- **No answer to the owner's question.** No rule is scored on the development eyes, and no
  level of R is shown. One score of a rule on one scan of one eye of the package existed before
  the step, in three files that are now closed (7.1). No file of the step repeats it.
- **Nothing about real scans.** Both sides are simulated. The depth physics of both families is
  assumed.

## 2. Inputs held by digest

### 2.1 The grower

The checkout `S/wt/eyes_8afc4d2` of the package's repository, at the commit
`8afc4d219422b5534d9229383d21939077735e21` (committed 2026-12-06T03:57:53+00:00 by its own
record; tree `4c88768bdacc122b58e5163e266c206faf5b9623`). It is the merge of the capillary code
with the instrument, on a side branch.

- It is held three ways: by the commit (`git rev-parse HEAD`), by a clean tree
  (`git --no-optional-locks status --porcelain` prints nothing; without that option `git status`
  may write the index file of the checkout, which lies in the package's repository), and by one
  digest over the 52 files of its package source:
  `bdb2da4ae3ac68f5aa58a10e3a587bc3c5b38109fa9a80025b49bda78f5af57f`. That digest is made in
  `S/wt/eyes_8afc4d2/src` by
  `LC_ALL=C find vivarium_eye_vessels -type f | LC_ALL=C sort | LC_ALL=C xargs sha256sum | sha256sum`.
- It is read only. Every process that reads it runs `/opt/vev/bin/python -B`, so that no
  compiled file is written into it. It is never moved to another commit. A `__pycache__` folder
  under its source changes the digest and stops the gate.
- Every sentence about an eye of the step says "grown by the package at commit 8afc4d2". If the
  development branch later grows other bytes for a seed, the eyes of the step are still those of
  this commit.
- The description of a network also names a version of the package, and that version is not the
  grower's. The grower's code writes what the installation in `/opt/vev` records: an
  installation in place of the main checkout, version `0.1.dev26+g76810c3c6` when this text was
  written. The grower is held by its commit and its digest, and not by that version (3.4, 3.5).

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

Byte copies in `frozen/harness/`, name and digest kept; nothing in them may change:

| original under `S/three_d/exp1/harness` | SHA-256 | what it is |
|---|---|---|
| `nets.py` | `f65dcccfdb30d71a697fa0629a5bc2d8a1503e7fe26efd3490bcda581ecde62c` | the 3D network of 88,869 parameters |
| `data.py` | `2ffeb5f083d49f5f2d3228e3532088c2dcbbb2435fc950a5b7e0d5b165595462` | the loader of volumes and truth |
| `scores.py` | `f57037c74140ec8f95da742a5c0ad3590febd5c992b0266167e5e1bca67a8120` | the first scorer |
| `scores_second.py` | `87cb09ff6432215c19aa74f4aa7b1246f91fdd1a7cfcac9670f47334d1bd7179` | the second scorer, which shares no code with the first |
| `selftest.py` | `42a1fedb187d1ef64320321d385a6438a485db0525f3da114de5b002f815318f` | planted fields whose scores are known |

`nets.py` and `data.py` read their places from a module called `places`. The step's scripts put
the changed copy `places_step0.py` under that name in memory; no file of the step is named
`places.py` *(proposal: a way to keep both files to the byte under rule 8)*. Of the byte copies
only these two import `places`.

Changed copies in `harness/` of the step's folder, each under a new name, each with a diff
against its original and the reason of every changed line in `harness/CHANGES.md`:

| original, SHA-256 | new name | may change | may not change |
|---|---|---|---|
| `places.py`, `9708a0639c1544bedc93d96404af4d8753a4f2f309e94d562d9aa164d669836f` | `places_step0.py` | the folders, which are fixed in the file: the two variables of the environment from which the original took its cache and its runs go out, so that a variable left in a shell cannot point the step at the closed cache of 3D-1; the three lists of eyes (section 3) and, as a fourth list, the eight numbers that are set aside (11.1, point 3); one arm, R, with the number 0 and the family `random`; the 136 volumes (section 4); the closed places, by the paths of 11.1, point 3; the six roles (below); the bounds on the disk (section 10); one function that makes the line of a stop of 7.4 (7.4); the guard does not start where no file is named for its list of opened files; everything that belongs to 3D-1's protocol alone goes out (its test eyes, tube fields, its file for the cache, its reading), but for four names that the byte copies read, which stay as names without content: `EYES_TEST = ()` (no test eye exists), `ARMS_2D = ()`, `is_a_job_of_the_queue()` (always false) and `MODELS_2D` (a path that the guard refuses) | the grid (16 samples of 12.5 um, 304 A-scans, pitch 3,000 / 304 um); the thresholds 0.05 to 0.95 in steps of 0.05 and the tie of 0.002; the form of the maker's digest; the names that the byte copies `nets.py` and `data.py` read of it; that every file which Python itself opens is noted (section 13, point 12) and that a refused path raises an error |
| `train.py`, `291da6954b8b257e2fba61b7e2d50ccbe89763bff8ec6503afbbd9268a38c0b3` | `train_step0.py` | the names under which it finds places, loader and network; one option that keeps the weights after every N-th step (6.3): N is 1,000 in the two runs and 100 in the rehearsal, and nothing else of the option differs; with the option a run writes the mark of 9.4 into `kept/` before its first kept file, and one line of its own into the log after every kept file; the record: the digest of this text in the place of 3D-1's protocol and addenda, the niceness, the two thread variables, the SHA-256 of the script as the runner took it (11.1, point 2) and the peak memory of the process, and for the final weights and for every kept file the digest of the weights (6.4) with the SHA-256 of the file beside it | the seeds and their order (`set_seed` before the network is built); the generator of windows `[arm number, seed, steps]`; the draws of a window and their order; the changes of the values; the three losses and their weights 1, 0.5, 0.5; AdamW with weight decay 0.0001 and top rate 0.002; the schedule (5 % warm-up in a line, then a cosine down to 1 %); window 16 x 64 x 64 and batch 2; the lines of the loss in the log, one every 50 steps; the 64 fixed windows with the generator `[arm number, 99]`, and the function that computes their loss (`fixed_windows_loss`), which a look calls as it is; two threads |
| `evaluate.py`, `61af31c4879a15cb0e3447cb32ed7fa31c8b6e8d52b310bf3b6d53cd4ef9cfbf` | `looks_step0.py` | thresholds are set on the twelve random scans of the two threshold eyes; the weights are read from a kept file; development volumes are scored in the place of test volumes; the scorer's score of a volume (`scores.score_volume`) is handed the two lumen marks and nothing else (no tail label, no answer on the kind, no projected answer), and the score without a threshold is made once, by `scores.area_under_precision_recall`, from the lumen answer before any cut; of what the scorer gives only the names of 6.2 are written; every score and every mark of a development volume is written into `sealed/` and nowhere else (6.5), and nothing of the threshold search is written at all; the path `test` of the original, its sealed part and its numbers for real volumes go out | `predict` (a whole volume in one pass, standardised with its own mean and standard deviation); `choose` (within 0.002 of the best the cut nearest 0.5, of two equally near the higher); a voxel is marked at or above its cut; every score is computed by `scores.py` as it is |
| `make_cache.py`, `0711568bd42a9173ba5c71bd4af43bd5bed204e1f6bc4ff25c30814cb5f65494` | `make_cache_step0.py` | the list of volumes; where the networks lie; no pictures and no tube fields are made; 3D-1's condition for the whole cache gives way to "the 22 eyes stand, each grown twice with the same digests"; the list of digests names this text; it reads `scene.legacy` of every field, stops where it is true and writes it into `cache/digests.json`; the mark of 9.4 is written before the first volume | a volume is written by `volumes.save` and by nothing else; the truth is written with `lumen` as half floats; the columns of the index; the maker's digest in every row; a file that the index holds with its digest and the maker's digest is not made again |

**The roles of the step.** The guard of 3D-1 knew four roles and refused a training nothing but
a file of a test eye. The step has no test eye, so its roles are made anew *(proposal)*; ruling
28 adds the role `copy` and what a process of `make` may also read:

| role | which processes | what it may open, beside its code and what it writes itself |
|---|---|---|
| `copy` | the copy script (2.6) | the originals that 2.2 and 2.3 hold by digest, where they lie, to read; it writes `frozen/` |
| `make` | growing; the cache; the checks; the counts; `stops_step0.py` | the grower, to read; `frozen/`; the networks, in `networks/` and in `scratch/`; `cache/`; and, to read, `eyes.json`, `checks/` and `counts/` |
| `train` | the two runs and the three runs of the rehearsal | the index of the cache; the 96 training volumes and the truth of the 16 training fields; no file of a threshold or development eye |
| `look` | `looks_step0.py`, and `second_step0.py`, which calls the second scorer | the kept weights; the index of the cache; the 96 training volumes and their truth, for the loss on the fixed windows; the 12 random volumes of the threshold eyes and the 16 held volumes of the development eyes, with the truth of these six fields; the networks of the development eyes, from which the second scorer makes "the scan could show" itself at every call; `sealed/`, to write scores and marks and, for the second scorer, to read the marks; `looks.json` of its run, to which each of the two scripts adds; never a held volume of a threshold eye |
| `moves` | `moves_step0.py`, the one program that forms the differences | `sealed/`, to read; `looks.json` of the two runs and of the rehearsal, for the digests of the sealed files; `record.json` and `log.jsonl` of the same runs, for the three ties of 6.4 |
| `gate` | the gate and `result_step0.py` | every file of the step's folder but `sealed/`, to read; the originals and the texts of this section, to take their digests; the register, to read; it writes into `gate/` and `result/` alone |

Every role is refused the closed places and every path of the closed range (11.1, point 3). No
role but `look` and `moves` may open a path under `sealed/`. Every role may read `eyes.json`:
`places_step0.py` looks there for the refusal of a seed (11.1, point 3). Every role may read
`LOG.md` too, for the stops and the words of the coordinator that stand there (7.1, 7.4;
ruling 36). The runner has no
guard and no role (ruling 28): beside the script that it starts, whose SHA-256 it takes (11.1,
point 2), it opens `LOG.md` and `opened/` alone.

Not copied, and not to be copied: `rules.py` and `rules_against_the_scorers.py` (rule 2);
`tube_fields.py` and `tube_lengths.py` (no tube field); `run_queue.py`, `gate.py`, `freeze.py`,
`print_scores.py`, `progress.py` and the two programs that read 3D-1's scores (they are 3D-1's
queue and reading). What the queue of 3D-1 set for each of its jobs, the runner of 11.1 sets for
every process that it starts.

### 2.4 The two Pythons, and where a process finds its code

- `/opt/vev/bin/python -B`, the instrument's Python, runs the grower, the maker, the truth, the
  checks, the counts and the second scorer. It also runs the runner, the copy script, the gate,
  `stops_step0.py`, `moves_step0.py`, `result_step0.py`, `second_step0.py` and the tests that
  need no PyTorch (ruling 28).
  The Python that holds PyTorch is `S/octa/eval/venv/bin/python -B`, as in 3D-1
  (its protocol, "Places"). The records of 3D-1 name PyTorch 2.15.0+cpu. It runs the trainings,
  the rehearsal and the looks, as far as `looks_step0.py` makes them; the tests of
  `train_step0.py` and of `looks_step0.py` are run by `run_torch_tests_step0.py` under it.
  That Python is run, with the libraries of its own folder
  `S/octa/eval/venv`, without which it cannot start. Nothing else under `S/octa/eval` is
  opened (rulings 14 and 20): the guard of `places_step0.py` refuses every other path under
  `S/octa`. The 2D network of the 2D harness is not loaded; arm R is a 3D network.
- A process finds its code on the path that the runner sets (11.1, point 2), and nowhere else:
  `harness/` of the step's folder, then `frozen/harness`, and for a process of the instrument's
  Python also `frozen/volumes` and `frozen/src_octa/src`. For growing, `src` of the grower
  stands in the place of `frozen/src_octa/src`. **No folder under `S/three_d/exp1` is ever on
  the path of a process**, and no process of the step writes there: the list of the processes
  that load PyTorch goes to the step's own folder. A digest cannot tell a copy from its
  original; the place can.
- Every process writes into its record the file from which each of these modules was loaded, as
  far as it loaded them: `vivarium_eye_vessels`, `volumes`, `checks`, `joined`, `field_truth`,
  `tubes`, `nets`, `data`, `scores`, `scores_second` and `places`. It stops if
  `vivarium_eye_vessels` does not lie under the grower (for growing) or under
  `frozen/src_octa/src` (for everything else), if another of them does not lie under `frozen/`,
  or if `places` is not `places_step0.py`. With a folder of 3D-1 on the path the original
  `places.py` would be loaded, and `nets.py` would then write a line into a log of 3D-1.
- Every process writes the versions of Python, NumPy, SciPy, pandas, pyarrow and, where loaded,
  PyTorch into its record.

### 2.5 The texts that this text quotes or leans on

The fixed texts of 3D-1:
`protocol.md` `6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4`,
`addendum_1.md` `be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e`,
`addendum_2.md` `afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007`.
They are read where they lie and not copied. The step takes from them: the grid (2.2); the
class, "the scan could show", "under another vessel" and the scores L and U (3.1 to 3.6); the
network, its training and its thresholds (4.2; addendum 2, 1.2 and 1.6); the two families
(addendum 1, E.2); and the checks C1 to C4 (addendum 1, B.6; addendum 2, 6.1, 6.4 to 6.6 and
8.5).

Other files are held by digest as well, as they stood when this text was written. They too are
read where they lie:

| file | SHA-256 | what it is here |
|---|---|---|
| `S/three_d/exp2_options/memo/judgement.md` | `cb39de0f556a1821fe08ba9599b1f03cd045bba2435c6fe2f4f85ef6224dbdd8` | the judged design (its section 3) |
| `S/for_the_owner/options_for_a_second_3d_test.md` | `c7af7669e9733debadcea007f0dd8cb450632e66157edbee4f17bfc5f88b4e14` | the page that went to the owner; `S/three_d/exp2_options/memo/options_for_the_owner.md` has the same bytes |
| `S/three_d/exp2/step0/RULINGS_OF_THE_COORDINATOR_0959.md` | `c690e0731ee76158a53f06f8c79800237aec40506fc3a25138dc233b08da423e` | rulings 1 to 15 (0.4) |
| `S/three_d/exp2/step0/RULINGS_OF_THE_COORDINATOR_1045.md` | `611eaa8db625f4c7c82b6347ba12cf9cc2b8eccafff24c309b21855ce7205bbb` | rulings 16 to 21 (0.4) |
| `S/three_d/exp2/step0/RULINGS_OF_THE_COORDINATOR_1207.md` | `dac092721eb98560a84dde129767922bae3847cca1d020204137a329a7a56fc2` | rulings 22 to 33 (0.4) |
| `S/three_d/exp2/step0/RULINGS_OF_THE_COORDINATOR_1402.md` | `67dc0388ea35418dccb3149ad6f52e1907ed0f0a3a3355bf055a7ee28cf3f683` | rulings 34 to 38 (0.4) |
| `tests/reference/params.json` of the grower | `5ff9a0844433dcb986b56523dc47723103ff0696942efea589862d3e3876e470` | the 164 parameters of the beds with which the package rebuilds the prototype's networks (3.3) |
| `tests/reference/layer_params.json` of the grower | `7728dabd67f6588949771d63a5573653df4a308e31042ac62dcd59561c69acc9` | the 77 parameters of the layers that go with them |
| `S/three_d/seeds/register_work/search_range.sh` | `c5d5633e9cdd6ff28b8fbac144be65353c48fb4e29641a6d4c338c04ffaa3111` | the register's own search; the gate takes its pattern (11.2, point 12) |

The judged design is not edited before this text is fixed (ruling 20). The gate takes these
digests again. Another digest of the design, of the page, of a file of the rulings or of the
two files of parameters stops the step (7.4): section 12 leans on the design as it
stood ("both forms and their lengths were named before this step"), and a later change of such a
file would not be noticed otherwise. Another digest of the search script stops nothing: the gate
says so and searches with the pattern as it stood, which is written out in the gate.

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

By rule 5 the lowest numbers of each range are taken first. Of the six numbers from 385001 to
385006 the two lowest set thresholds, and the other four serve development. The draft chose so,
and rulings 5 and 13 name the eyes so.

### 3.2 Every seed that the step takes

- **Eyes**, as above: 558001 to 558016 and 385001 to 385006. The number of an eye is also the
  number e of its field in every seed of a scan.
- **Scans.** The instrument's seed of scan q of field e is 100 e + q. Training: 55800100 to
  55800105, 55800200 to 55800205, and so on to 55801600 to 55801605 (96 seeds). Thresholds:
  38500100 to 38500105 and 38500200 to 38500205 (12 seeds; each serves the scan of the random
  and of the held family, and the six of eye 385001 also the control of 4.3). Development:
  38500300 to 38500303, 38500400 to 38500403, 38500500 to 38500503 and 38500600 to 38500603 (16
  seeds). Every other random field of a scan comes from
  `numpy.random.default_rng([e, q, family, stream])`, with the family number 2 for random, 3 for
  held and 0 for the control as built, and the streams 0 to 4, as the unchanged maker has it.
- **Trainings.** 90 for both runs (ruling 6). It sets Python, NumPy and PyTorch, so both runs
  start from the same first weights. Their windows come from the generators `[0, 90, 8000]` and
  `[0, 90, 16000]`, so they are other windows, as with the twins of 3D-1. 91 for the rehearsal
  (ruling 6): generator `[0, 91, 200]`. The fixed windows of the loss come from the generator
  `[0, 99]`, as in 3D-1; they are drawn from other volumes here, so they are other windows. 90
  and 91 are entered into the register as used by this step; rule 1 asks that the later test
  uses neither.
- **Set aside, and taken only by the rule of 3.3** *(proposal)*: 558017 to 558020 and 385007 to
  385010.
- **Not touched:** 444001 to 444999 and the scan seeds 44400100 to 44499999 (rule 3); 366001 to
  366050 (no tube field); 385035 and 385090 (rule 5).

They are entered into the register on the day this text is fixed, with what is done on which
eyes (ruling 14). The register lies outside the step's folder, and no process of the step writes
it. What the gate looks for in `register.json` *(proposal)*: entries whose `runs` hold the
numbers above, whose `use` names this step and the SHA-256 of this text, and whose `maker` names
the commit of the grower. There is one entry for each use, and it says what the step does with
its numbers:

| kind | numbers | what the entry says |
|---|---|---|
| eye | 558001 to 558016 | training eyes of step 0: grown; arm R is trained on their 96 random scans, twice, and three times for 200 steps in the rehearsal |
| eye | 385001, 385002 | threshold eyes of step 0: grown, and grown again in two ways with every row drawn for a count; the thresholds of every look and end are set on their random scans; the checks are asked of their 24 scans; six scans of 385001 as built are the control |
| eye | 385003 to 385006 | development eyes of step 0: grown, and grown again in two ways with every row drawn for a count; arm R is scored on their 16 held scans at the sixteen looks of the long run, at the end of the short run and at the two looks of the rehearsal, and the scores are sealed; the form of the later experiment is chosen with them |
| eye | 558017 to 558020, 385007 to 385010 | set aside by step 0 for a seed that the package refuses (3.3) |
| scan | the 124 seeds above | the scans of step 0 |
| training | 90, 91 | the two runs and the rehearsal of step 0; the later test uses neither |

The gate stops without these entries. When the step has ended, the same entries are completed
with what was done, and the result names them.

### 3.3 The field, and how an eye is grown

The field is 3 mm at the fovea: centre (0.0, 0.0) mm, side 3.0 mm. The eye is grown with the
package's defaults; the step sets no parameter for the 22 networks of its volumes (ruling 9).
That is a choice: rule 4 names the commit and the field, and no parameter.

What the choice bears on. One default is the rule for which arteries and veins a network draws
(`stems` = 1, "kept segments and stems"). It keeps what a fundus photograph shows and lets
thinner vessels end in short stems. By the package's own document at the commit this leaves too
few labelled vessels: 7.6 crossings of a labelled artery and a labelled vein in a field, as the
mean of eight eyes, where 17.2 are marked on real pictures; with every row drawn (`stems` = 0)
the same eyes have 20.2 (`docs/model.md`, section 10, the capillary beds, item 1; section 12.6).
U rests on places where one vessel lies under another. The prototype networks of 3D-1 were most
likely made with every row drawn; that could not be checked (the package note, 1.5).

The flow is not solved, which is the default, so a volume renders every vessel at full signal
and there is no label of speed. One process grows one eye, with the four lines of the package's
own document at that commit (`docs/model.md`, section 12):

    state = plexus.run(seed)
    table = network.vessel_network(state, seed)
    nodes, segments, meta, layer_grid = capillaries.network(state, table, (0.0, 0.0), 3.0)
    interchange.save(prefix, nodes, segments, meta, layer_grid)

The prefix is `networks/eye<seed>_3mm_fovea` in the step's folder; `interchange.save` writes four
files under it.

**Twelve networks with every row drawn** (rulings 9 and 16). For the two threshold eyes and the
four development eyes the network of the same field is built again from the same eye, in two
ways.

(a) With the parameters with which the package rebuilds the prototype's networks, as they are:
the two files of `tests/reference/` in the grower's checkout (2.5). Looked up for this text:
they differ from the defaults in two parameters of the beds, `stems` (0, every row drawn, for 1)
and `halo` (1.0 mm for 1.5 mm: what is built beyond the margin and not saved); the 77 parameters
of the layers are the defaults. Such a network is the like of the prototype fields as far as is
known (which rule drew the fields of 3D-1 could not be checked). The third line then reads:

    params = json.load(open("tests/reference/params.json"))
    layers = capillaries.eye_layers(state, json.load(open("tests/reference/layer_params.json")))
    nodes, segments, meta, layer_grid = capillaries.network(
        state, table, (0.0, 0.0), 3.0, params=params, layers=layers)

(b) With the package's defaults and every row drawn alone: `stems` is 0, and every other
parameter is the default, `halo` among them. The third line then reads:

    nodes, segments, meta, layer_grid = capillaries.network(
        state, table, (0.0, 0.0), 3.0, params={"stems": 0})

One process makes one of these networks: it grows the eye again and builds the network in one
way. The twelve networks, two of each of the six eyes, serve the count of 5.2 and nothing else:
no volume is made of them, no check is run on them and nothing is trained on them. Each is
written to a scratch place in the step's folder, `scratch/`, grown twice like every network of
the step (3.4), counted, and removed; its digests stay in `eyes.json`.

If the package refuses a seed (the eye is no finished eye, or the field cannot be built), the
refusal is written with the package's own words into `eyes.json` (11.1, point 3), and the
lowest number that is set aside for
that part is taken in its place *(proposal)*. Such a number is entered into the register when it
is taken. An eye that the package grows is never replaced.

### 3.4 Growing an eye twice gives the same bytes: how that is shown

Every one of the 22 eyes is grown twice, in two processes that are started apart
*(proposal: every eye, not a sample)*. The first writes the four files into `networks/`. The
second writes into `scratch/` inside the step's folder, takes the SHA-256 of its four
files, and removes them. The step goes on only if, for every eye, the four digests of the second
growth are those of the first. An eye whose two growths differ stops the step until the
coordinator has decided in writing; it is not grown a third time to see which pair agrees. The
twelve networks with every row drawn are held the same way.

One thing in the four files does not come from the grower. The description of a network names
the version of the package that `/opt/vev` has installed (2.1), and the main checkout behind
that installation is in work. Every growth writes into `eyes.json` what
`network.package_version()` gave, and the gate holds that version unchanged from the first
growth to the second (ruling 12). Nobody installs the package again in `/opt/vev` while the
step runs; the coordinator sees to that (ruling 21). If it is installed again between two
growths all the same, the description differs though no vessel does. Where the two growths of
an eye differ in the description alone, and there in that version alone, the step stops as for
any other difference (7.4); the record says that the version is what differs, and the
coordinator decides in writing.

What this shows: the same bytes on this machine, with these libraries, on this day. It does not
show them for another machine (the package's document names differences of a few nodes between
machines).

### 3.5 What is recorded of each eye

In `eyes.json`, one entry an eye, and one more for each of the twelve networks with every row
drawn, which names its way, (a) or (b):

- the seed and its part;
- the commit and the source digest of the grower, and the file from which the package was
  loaded;
- for both growths, what `network.package_version()` gave: the version that the description of
  the network names, which is not the grower's (2.1);
- for both growths, the SHA-256 and the size of each of the four files;
- the seconds of the growth, of the node table, of the network and of the writing, and the peak
  memory of the process;
- the numbers of nodes and of pieces, and the pieces by kind (artery, vein, capillary);
- from the description of the network: the field (centre, side, margin), the format version,
  that the flow is not solved, and by which rule the drawn vessels were taken from the node
  table (its entry `drawn`, and `stems` and `halo` among its parameters);
- of the growth: the number of steps, the day, that development is complete, and the edges that
  an artery and a vein still share;
- the versions of 2.4, and the time.

The result says in these words: "The description of a network names the version of the package
that is installed in the instrument's Python. It is not the version of the grower. The grower is
held by its commit and its digest."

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
  maker falls back to an adapter for old networks without saying so; `make_cache_step0.py`
  looks at the scene of every field (`scene.legacy` must be false), writes what it read into
  `cache/digests.json`, and stops at an eye that went through the adapter (ruling 26).
- The maker refuses an eye whose inner surface is not a plane at depth 0. An eye that the maker
  refuses stops the step until the coordinator has decided in writing. Such an eye is not
  replaced: it says something about eyes of the package.
- The truth of a field is made once by `joined.truth_of(eye)`: five draws of the scratch raster
  put together into the 13 arrays of 3D-1's protocol, 12.4, and "the scan could show" from the
  instrument's cells.
- Files: `cache/volumes/<family>/field<e>_q<q>.npz` (`volume` as bytes of the shape
  (16, 304, 304), `tail_bits`, `physics`), `cache/truth/field<e>.npz`, `cache/index.csv` (one row
  a volume: set, family, field, q, file, SHA-256, bytes, the drawn numbers, the maker's digest),
  `cache/digests.json` (the SHA-256 of every file of the cache, the maker's digest, the
  digest of this text, and `legacy` of every field) and the mark
  `cache/volumes/held/NO_RULE_BEFORE_THE_PROTOCOL.md` (9.4).

### 4.3 What the checks C1 to C4 are run on

The checks are the maker's, with the bounds of the maker's table and of no other place:

| check | what it asks, with its bound |
|---|---|
| C1 | where the tail shows in two neighbouring samples, its grain correlates at most 0.95, in every pair of samples with 500 such voxels or more |
| C2 | the noise of two samples of a zone has a rank correlation of at most 0.85 between neighbours (a) and of at most 0.5 three samples apart (b), in every pair with 5,000 A-scans or more; the mean and the standard deviation of the largest noise over a zone lie within 10 % of those of the instrument's own zone noise of the same scan (c) |
| C3 | every sample has noise: at least a quarter of the share of the fullest inner sample (i); of the voxels below the zones at most a tenth have a noise of exactly 0 (ii) |
| C4 | the one-line rule "same value in the next sample" finds the tail label at a Dice below 0.5, and lifts the L of a plain threshold by less than 0.05 |

By which code (ruling 4; 4.4). A scan of a threshold eye or of a training eye goes through the
maker's `checks.run` as it is, which computes C1 to C4. A scan of a development eye goes through
`checks.c1`, `checks.c2` and `checks.c3` alone, with the arguments that `checks.run` forms: the
factor f of the scan, and whether C2 (c) is asked, by the noise family of the scan. C1 to C3
take no class of a voxel, so the truth of a development eye is not handed to its checks at all.

In the held family, whose noise is of another law, C2 (c) is printed and not asked (addendum 1,
B.6). A scan that is checked is made in memory with the instrument's own pictures of it, which
C2 (c) needs. The bytes of its volume must be those of the cached volume of that scan.

- **Asked**: the 24 scans of the two threshold eyes, 12 in the random and 12 in the held family
  (ruling 5), as 3D-1 asked the scans of its threshold eye. C1 to C4 are asked of each. In each
  of them C1 and C2 (a) and (b) must read at least one pair of samples; a check that reads
  nothing has checked nothing (addendum 2, 8.5).
- **What these scans draw is known, and how.** The numbers that a scan draws follow from its
  field, its number and its family alone; no eye is opened for them (`volumes.scan_numbers`). A
  reader of the draft worked them out for the fields of the step before this text was fixed,
  without the maker and without an eye, and they were made again for this text
  (`attack_validity/drawn_numbers.py`; its output `drawn_numbers.txt` has the SHA-256
  `2c7aa401243ebacbf807bfbd6cdf7db689ef4c3d9bc32c39ebcdd8c5effbeda2`). 3D-1 printed the
  drawn numbers of its scans in the same way (addendum 2, 8.6). What they say:
  - Of the 24 asked scans one draws a grain G above 37 um: eye 385001, random, scan 5 (G 39.4
    um, W 35.8 um, m 1.80, a fade over 1,463 um, r 0.52). No asked scan has a long grain with a
    short fade.
  - Each family has an asked scan whose noise is drawn anew (r = 0), as 3D-1 asked for one in
    each family (addendum 2, 8.4): random, eye 385001, scans 1 and 2; held, eye 385002, scan 3.
  - The largest r of an asked random scan is 0.841 (eye 385002, scan 4), then 0.836 (eye 385001,
    scan 4).
  - Of the 96 training scans four draw G above 37 um, two of them with a short fade: 558009,
    scan 0 (G 39.8 um, fade 32 um); 558013, scan 5 (39.0, 26); 558012, scan 4 (38.8, 786);
    558014, scan 5 (39.3, 91). Five draw r above 0.85, the largest 0.898 (558001, scan 5). Of
    the 16 development scans none draws G above 37 um, and two draw r above 0.85 (385004, scans
    0 and 3: 0.882 and 0.874).
- **The asked scans stay as they are** (ruling 5). The draft of this text named them before
  anybody had worked the numbers out: the scans of the two threshold eyes, which are the two
  lowest numbers of their range. The set was not changed after the numbers were known. No scan
  is taken out, added or drawn again because of what it draws.
- **If a threshold eye is replaced** by the rule of 3.3, its scans draw other numbers. They are
  worked out and written into `checks/drawn_numbers_of_a_replacing_eye.json` before its first
  scan is made. If a family then has no asked scan with r = 0, the checks are also asked of the
  first scan of that family with r = 0, in the order field, then scan: C1 to C4 among the
  training eyes for the random family, C1 to C3 among the development eyes for the held family.
  If there is none there either, the result says that no scan of that family with r = 0 was
  checked.
- **Printed and not asked** (as 3D-1 did for its training scans: addendum 2, 8.3): C1 to C4 for
  the 96 training scans, and C1 to C3 for the 16 development scans. The result gives the least
  room of each bound and names every scan that lies outside one. It names the four training
  scans with the long grain with their readings of C1, whatever they read: two of them lie at
  the corner where 3D-1 found the least room, a long grain with a short fade, and no asked scan
  does. No scan is drawn again, and no range and no bound is moved.
- **The control** (ruling 5). The six scans of eye 385001 in the family `as_built` are made in
  memory and never written. Each must fail C1, C2, C3 (by its second half) and C4, as the gate
  of 3D-1 asked of its threshold eye (addendum 2, 8.5). If the control passes a check in a scan,
  the checks have not been shown to tell a shortcut on eyes of the package: the step stops, no
  training starts, and the coordinator decides in writing.
- C5 (no label writes the input) is a property of the maker's code. The copy has the digest
  that the gate of 3D-1 checked, so C5 is not run again.

What follows from a failing asked scan stands in 7.1.

### 4.4 Check C4 and rule 2

C4 asks whether the one-line rule "same value in the next sample" finds the tails, and whether
that rule, added to a plain threshold, lifts the threshold's L. To answer, the maker's code
computes inside itself the L of the best plain threshold on the scan's signal: the best of 40
levels, held against the truth of that scan. The maker's table calls that threshold rule 1 of
3D-1. The code returns two such numbers: `l_of_the_best_threshold`, the L of the best plain
threshold, and inside `forms`, once for each form of the one-line rule,
`l_of_the_best_threshold_with_the_rule`, the L of the best threshold with that rule added. Both
are the L of a threshold on the scan.

Rule 2 says that no rule of 3D-1 is scored on an eye of the package in this step. The step was
also decided with the checks of the maker in it. The coordinator has ruled where the two meet
(ruling 4): **C4 stays.**

- C4 is computed on threshold eyes and training eyes only, never on a development eye. A test
  holds that no development field reaches `checks.run` or `checks.c4`. So no score of a
  threshold exists, in memory or in a file, for an eye on which R is scored.
- Of C4 the step keeps pass or fail and the two numbers that addendum 2, 8.5, allows, the Dice
  on the tail label and the lift, with their two bounds: "Of C4 the maker's scripts write the
  Dice and the lift and not the L of a threshold". Everything else that `checks.c4` returns is
  dropped before anything is written or printed, the two names above among it. A test holds
  that neither name reaches a file.
- A test holds, on made-up arrays that are no eye, that the three calls of 4.3 give C1 to C3
  of `checks.run` to the bit. The same is held on every asked scan when the checks are run:
  `checks_step0.py` makes the three calls beside `checks.run`, and a difference stops the
  step (7.4). Both forms of this test stay (ruling 20).

## 5. The count

The count is the result of this part of the step (ruling 8): what eyes of the package give
under another vessel, before anything is fixed.

### 5.1 The count on the 22 eyes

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
| length in the field: capillaries; arteries and veins, mm | the pieces whose middle, in x and y, lies within 1.5 mm of the centre of the field; the length of a piece is the distance of its two nodes in space, depth included; a lumen ends at the depth of its deeper node plus its radius (the way of `S/three_d/exp2_options/package/contact_a.py`, lines 58 to 97, by which the package note counted eye 2001) |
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

### 5.2 The second count, with every row drawn (rulings 9 and 16)

**On which eyes.** The two threshold eyes and the four development eyes, each as its two
networks with every row drawn (3.3): (a) with the parameters with which the package rebuilds
the prototype's networks, as they are, and (b) with the package's defaults and every row drawn
alone. That is twelve networks.

**How.** As in 5.1, by the same code. The truth of the field is drawn by the scratch raster, and
"the scan could show" comes from `volumes.shown` on the scene that the frozen instrument builds
of that network. Both masks are made a second time. The truth is held in memory and not written
into the cache. No scan is made, no volume is written, no check is run, and nothing is trained
on such a network. If the package or the maker refuses such a network, its count is not made,
the result says so with the words of whichever refused, and the step goes on (ruling 30).

**Which difference each pair shows** (ruling 16). Each of the twelve networks is paired with
the network of the same eye with the defaults (5.1): six pairs of each way.

| pair | what differs between its two networks | what the pair shows |
|---|---|---|
| (b) against the defaults | the rule for which vessels are drawn (`stems` 0 for 1), and nothing else | what the drawing rule alone does to a count |
| (a) against the defaults | the drawing rule, and how far beyond the margin a network is built (`halo` 1.0 mm for 1.5 mm) | how far the like of the prototype fields lies from the networks of which the step makes its volumes |

The two ways differ from each other in that distance alone.

**What is written.** `counts/counts_every_row.json`: the numbers of 5.1 for the twelve networks,
and beside each the number of the same eye with the defaults. For the base of U the result gives
the twelve pairs and says in these words: "With every row of the node table drawn and nothing
else changed, the base of U of the same six eyes is A to B times that with the package's
default rule (the least and the greatest of the six ratios): this pair shows what the drawing
rule alone does. With the parameters with which the package rebuilds the prototype's networks,
which are the like of the prototype fields as far as is known (which rule drew the fields of
3D-1 could not be checked), it is C to D times that with the default rule: this
pair shows the drawing rule together with building 1.0 mm beyond the margin for 1.5 mm. The
prototype fields had 8,900 to 12,823. No volume was made of the twelve networks with every row
drawn, and no scan of them was checked." Where the package or the maker refused a network, its
pair is left out, and the sentence gives the number of the ratios that it has in the place of
six *(proposal)*.

No rule reads this count.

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
| pace | nice 5, two threads, one training at a time (rule 7; section 10); the short run first (ruling 19) |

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
are not scored (ruling 20).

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

Of what a scorer gives, only the names listed below are written, and they are written into
`sealed/`. For a full answer the first scorer would give far more: scores on the kind, on the
projected labels and on the tail, and beside each projected score the Dice of marking every
pixel, which is the floor of a rule. So each scorer's score of a volume (`scores.score_volume`,
`scores_second.score`) is handed the two lumen marks and nothing else: no tail label, no answer
on the kind, no projected answer. The score without a threshold is made once, by
`scores.area_under_precision_recall` of the first scorer, from the lumen answer before any cut;
the second scorer has none. Written into `sealed/`, and nothing else of what a scorer gives
(ruling 24): `L.all`, `L.wide`, `L.capillary`, `U.all`, `U.wide`, `U.capillary`, each with its
`.recall`; `U.10_15`, `U.15_25`, `U.25_up`, each with its `.positives`; and from the first
scorer `area_under_precision_recall.once`. The file that the byte copy of the second scorer
writes also says where it took "the scan could show" from and whether its masks agree with the
truth file; these are no scores. A test holds the list of the names (11.1).

Shown beside, and read by no rule *(proposal)*:

- the share of the top rate at which the last step before a look was made: 1.00 at 1,000 steps,
  0.55 at 8,000 and 0.01 at 16,000 of the long run; 0.01 at the end of the short run;
- from the losses of point 1, the ratio of the loss at each doubling inside the long run (2,000
  over 1,000, 4,000 over 2,000, 8,000 over 4,000 and 16,000 over 8,000), and the ratio of the
  two ends, the long run over the short. No line is held against these ratios. The line of 0.95
  of 3D-1 is not used.

**Twice.** The marks of every look and end on the 16 development volumes are saved into
`sealed/` and scored again by the byte copy `scores_second.py`. A new script calls it,
`second_step0.py` (11.1, point 10), once for every look and for every end (ruling 24): without
the volumes, so that it reads no tail label, and with `--cells`, so that the second scorer
makes "the scan could show" itself at every call, from the networks of the development eyes.
The two scorers must agree to 0.000001 in every L and U of every row, in the
recall of every row, in U of the bands and in the counts of the bands *(proposal)*. Where both
give no number for a score, because all its counts are 0, they agree, and such scores are
counted. Whether the two agree is found by the program that forms the differences (6.5). Where
they do not agree, it prints the names and the sizes of what differs and no score, and the rule
of section 8 is not read until the coordinator has decided in writing. A look writes the
SHA-256 of every file that it puts into `sealed/` into `looks.json` of its run, which lies
outside the sealed folder (ruling 20); a digest holds no score. The saved marks are kept for
the two ends; for the other looks, those of the rehearsal among them, they are removed once
both scorers have written, and their digests stay in `looks.json`.

A look that is cut is made again whole by the same command. What it had put into `sealed/` is
written over by the look itself, unread. `LOG.md` says so, and it is no stop. The same holds
for a call of the second scorer (ruling 30); where it had already removed marks of its look,
the look itself is made again first (ruling 37).

### 6.3 How a look is made without changing the training

The training of 3D-1 writes its last weights and keeps none inside a run. The copy
`train_step0.py` has one option more: it keeps the weights after every N-th step. In the two
runs N is 1,000 (ruling 12): after every 1,000th step it writes the weights as they then stand
under another name, renames the file to `kept/weights_<step>.pt` of the run, and then writes
one line of its own into `log.jsonl`: the step, the digest of the weights (6.4), the SHA-256 of
the file. The record holds the same at the end (ruling 30). In the rehearsal N is 100. Before
its first kept file a run with the option writes a mark into `kept/` (ruling 23; 9.4).
The option does nothing else: no pass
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
| B | the option off; nice 15 (ruling 20) | the same weights as A at the end: keeping weights changes nothing. Its seconds a step say what a step cost at nice 15 in those minutes; the load of the machine stands beside them, and on a quiet machine B is as fast as A |
| C | as A, killed when the line of step 100 for its kept weights stands in its log (6.3), moved aside, started again | the same weights as A at the end: a cut run that is started again is the same run |

**The digest of the weights** is one SHA-256 over every tensor of the network, in the order of
their names: the name, the type, the shape and the bytes. Everywhere in this text "the digest of
the weights" and "the same weights" mean this digest. `train_step0.py` writes it for every kept
file and for the final weights. The SHA-256 of each file is recorded beside it and is held
against that same file only. The training of 3D-1 recorded the SHA-256 of its one file
`weights.pt`; the same weights saved under another name need not have the same bytes, because
the library names the records inside a file after the file (a reading of the library, which was
not run for this text).

The digest of the weights must be the same for A, B and C at the end, and the weights that A
kept at step 200 must have it too. The logs of A and B are held against each other in the lines
that hold a loss: these must be the same but for the seconds.
The two looks of A are made as in 6.2, both scorers included, and their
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
7.4. `moves_step0.py` holds the three for each of the two runs before it forms a move (ruling
25; 11.1, point 11).
Of its own training 3D-1 showed that the same run gives the same weights twice with two
threads, for runs of 30 steps (addendum 2, section 5). Run C shows it for a cut run of 200
steps. That a run of 8,000 or 16,000 steps which is cut and started again gives the same weights
is not shown.

### 6.5 What is sealed, and what is shown (rulings 1 and 17)

**Sealed.** Every score of R on a development eye is written into the folder `sealed/` of the
step, and nowhere else: U and L in every row with the recalls, U in every band, the score
without a threshold, for every volume, at every look and at both ends, from both scorers, and
as means from the first scorer; the score without a threshold the first scorer alone has (6.2).
The sealed files hold their numbers at full precision, as the scorers computed them
and not rounded (ruling 20). The marks from which the second scorer scores lie there too, as
long as they are kept (6.2), and what the rehearsal's two looks wrote. The files of `sealed/`
are held by digest, and the digests stand outside the sealed folder (ruling 20): a look writes
the SHA-256 of each file that it puts there into `looks.json` (6.2), and the program that forms
the differences takes the digests again when it reads the files, holds them against those of
the looks, and writes them into `moves/sealed_digests.json`. The files are opened by nobody: no
person, and no program but the two scorers that write them and the one program that forms the
differences (`moves_step0.py`). The guard refuses every other role (2.3). They stay sealed
until the protocol of the second experiment is fixed, or the owner says otherwise.

**Shown: the moves.** Of R's scores on the development eyes the step shows how they move.
`moves_step0.py` writes into `moves/moves.json`, for U and for L in the rows "all", "wide" and
"capillary", for U in its three bands, and for the score without a threshold:

- the move between the two ends: the end of the long run less the end of the short run;
- for every look of the long run, the look less the end of the short run (ruling 20). The end
  of the short run is the look that the rule of section 8 starts from. The move of the
  sixteenth look is the move between the two ends, and for U in the row "all" it is the m of
  the rule.

A move is the mean over the 16 volumes of the difference volume by volume. The moves, the
spreads and m are formed from the scores of the first scorer. The second scorer's are held
against them and enter no number (ruling 24). Beside every move
stands its spread over the four eyes (the standard deviation of the four eyes' mean differences,
with n - 1) and over the scans of an eye. That spread is formed from the differences in the
same way as the spread between the scans of an eye is formed from the scores (below).
A volume in which one of the two scores is no number is left out of
that move and counted.

The program also writes: the fifteen steps between neighbouring looks of the long run for U in
the row "all", with their standard deviation, taken with n - 1; whether the two scorers agree
at every look and at both ends; the three ties of 6.4 for each of the two runs; how many scores
are no number; and what 6.4 asks of the rehearsal's two looks. `moves/moves.json` says the
forms of its spreads in words (ruling 30).

**Shown: the spreads at the two ends** (ruling 17). For the end of each of the two runs
`moves_step0.py` writes into `moves/spreads.json`, for U and for L:

- the spread between the four development eyes: the standard deviation, with n - 1, of the four
  eyes' mean scores, where the mean of an eye is taken over its four scans;
- the spread between the scans of an eye: the square root of S over D. S is the sum, over the
  four eyes, of the squared distances of every score from the mean of its own eye. D is the
  sum, over the four eyes, of one less than the number of the eye's scans that have a score:
  twelve where every scan has one;
- beside each, the count that it is of: the eyes, and the scans of each eye.

U and L are here the scores in the row "all", U at that end's threshold for U and L at its
threshold for L: this row and no other, and the two forms above, which are those of
the spreads of a move (decided since: 14.1). A volume whose score is no number is left out and
counted. A spread is formed of two numbers or more; where there are fewer, the file says so.
The file says the forms of its spreads in words (ruling 30). It holds no mean,
no single score and nothing from which a level follows. These are numbers for planning the
later experiment. No rule of this step reads them.

**Nothing else.** Nothing that the step prints, logs or writes outside `sealed/` holds a level
of U or L of R on a development eye, nor of another score of R there. No mean of a score is
shown; a move is a mean of differences and holds no level. Of the spread of a level nothing is
shown but the two spreads of U and of L at the two ends: none at another look, in another row
or band, or of another score. A test holds the list of what a look and the program of the moves
may write outside `sealed/` (11.1).

## 7. What stops the step before any training, and what ends the plan

By rule 9, what ends the plan is fixed here with numbers, each with where its number comes from.
By ruling 5 a failed check does not end the plan by itself: it stops the step, and the plan then
ends only by the coordinator's or the owner's word. The rules are read from the files of
sections 4 and 5, by a script, before the second call of the gate and before any training of
the step. They are written into `stops.json` with the fixed sentences below. **While a stop of
7.1 stands, and once the plan has ended, no run and no rehearsal starts.** Ending the plan
means: the judged design is not carried on as it stands; what follows is the owner's to decide,
with the step's numbers in hand. Nothing is drawn again, moved or mended so that a rule passes.

### 7.1 A family fails a check of the maker on eyes of the package: the step stops

**The rule** (ruling 5). The step stops before any training, and goes to the coordinator with
the numbers of the scan, when one asked scan (4.3) of the random or of the held family fails one
of C1 to C4 by the bounds of the maker's table, or when C1 or C2 (a) or (b) reads no pair in an
asked scan. In the held family C2 (c) is printed and not asked. Nothing is drawn again and no
scan is taken out. **The plan ends only by the coordinator's or the owner's word after such a
stop.** That word says that the plan ends, or that the step goes on with the failing scan named
in the result. It moves no bound, draws nothing again and takes no scan out (ruling 20). An
asked scan without a record in `checks.json` is no pass: it stops the step too (7.4).

**The fixed sentence, if the rule acts.** "The step stopped before any training by the rule of
7.1: scan Q of eye E in the family F failed check C (it read X; the bound is Y)", or "... read
no pair of samples for check C". Every scan that fails is named. Then the word that was given,
with its time and who gave it: "The plan ends", or "The step went on".

**Where the numbers come from.** The bounds are those of 3D-1 (addendum 1, B.6 and E.2; the
maker's table, `checks`). They were set on prototype eyes, to tell the formed families from the
stack as built. None is set anew here.

**Why nothing is mended.** The maker is unchanged by rule 4. 3D-1 took a failing scan for a
fault of a range (addendum 1, B.6). It also found another cause once, after the number was seen:
the place of a border in a tube field, where it then printed C2 (c) and did not ask it (addendum
2, 8.2). On eyes of the package, whose layers the maker has read once, a failure can come from
the eye as well. The step does not ask for the cause before it stops. Whatever the cause, a mend
is another table with another digest, or other eyes: another maker or another plan.

**What is known of the asked scans** (4.3). Two bounds have little room.

- C1, where the grain is long. With G = 40 um it read 0.919 to 0.937 on prototype eyes at the
  corners of the ranges, and up to 0.948 at one point inside them, against the bound of 0.95
  (addendum 2, 6.1). One asked scan draws such a grain: eye 385001, random, scan 5, with G
  39.4 um. By rough arithmetic on those readings and on the one scan of an eye of the package
  that was checked, its C1 may read 0.917 to 0.947 (`attack_validity/attack.json`, A2; the
  arithmetic was made again for this text; it is a rough guide and no forecast). Whether that
  scan fails on an eye of the package is not known.
- C2 (c), where r is high. The one drawn scan of 3D-1 that ever lay outside a bound failed
  there: a tube field with r 0.877 read 0.8975 where 0.90 is asked. On eyes the least room was
  0.033, at the corner r = 0.9 (addendum 2, 8.1 and 8.2). Two asked random scans draw r 0.841
  and 0.836. How an eye of the package reads there is not known.

**What is already open of a rule on an eye of the package** (ruling 3). An earlier check of one
eye of the package ran C4 as the maker has it and kept one of its inner numbers, the L of the
best plain threshold: eye 2001, family random, scan 0, which is no eye of the step. The number
stands in three files: `S/three_d/exp2_options/package/contact_b.json`, `contact_b.log` beside
it, and `S/three_d/exp2_options/package.json`. Those three files are closed from now on to
whoever writes or reads for the second experiment; the guard of the step refuses them (11.1,
point 3), and the coordinator names them as closed to whoever writes or reads for the second
experiment later (ruling 21). No file of the step repeats the number. That scan passed C1 to
C4, and its C1 read 0.848 (the package note, 3.4); the scan drew G 26.7 um and r 0.79, which
follow from its field, its number and its family. One held scan of that eye
was made and not checked. The register holds eye 2001 and its scan seed 200100 as seen.

### 7.2 Too few voxels in the base of U: the plan ends *(a backstop; its numbers are judgements)*

**The rule**, kept as the draft had it (ruling 8). Let B be the base of U of an eye (5.1), on
all 22 eyes as they are grown with the defaults. The plan ends

- when the median of B over the 22 eyes (the mean of the eleventh and the twelfth in order) is
  below 2,225 voxels, or
- when more than two of the 22 eyes have a B below 500 voxels.

**The fixed sentence, if the rule acts.** "The plan ends by the rule of 7.2: the median base of
U over the 22 eyes is B voxels, below 2,225", or "... N of the 22 eyes have fewer than 500
voxels in the base of U". Then: "No training was run. What follows is the owner's to decide."

**A backstop.** By what is known this rule can hardly act. One eye of the package was counted
before this text: 5,382 (the package note, 1.5). The rule was written with that number known,
and that eye alone would not end the plan. The rule guards against eyes of the package that have
far fewer such voxels than that one eye. The outcome to expect is the sentence "between the stop
and the prototypes" below. The count itself is the result (section 5).

**Where 2,225 comes from.** The least base among the eight prototype fields of 3D-1 was 8,900
(its protocol, 3.4: 8,900 to 12,823; a count of geometry). 2,225 is a quarter of it. Why a
quarter:

- Measured on prototype eyes, as a spread and nothing more: the U of single volumes of one eye
  lay 0.063 apart between scans, and the mean U of two eyes 0.028 apart (standard deviations;
  the pilot note, section 1). These were measured on the two test eyes of 3D-1. The base of
  those two eyes is not in the open texts; it lies between 8,900 and 12,823. So a quarter of the
  base at which the spreads were measured lies between 2,225 and 3,206. The rule has the lower
  end, at which the plan ends latest: a judgement.
- **Not measured by anybody:** how these spreads grow when the base shrinks.
- Assumed here, as one case: all of that spread is the noise of counting, which grows as one
  over the square root of the base. Then a quarter of the base doubles it. The truth may differ
  both ways. A part of the spread is the depth physics of a scan, which does not depend on the
  base: then the growth is slower. The part between eyes may grow faster: fewer vessels throw
  the mask, and by the package's own document its eyes differ more from each other than those
  of the prototype did (0.17 against 0.10 in the length of the superficial bed; `docs/model.md`
  at the commit, section 10, the capillary beds, item 9).
- The judged design gives a word nine times in ten only where the truth lies 0.018 to 0.028 from
  a line, "further if eyes differ [...], and further again by the shift for the move" (its section 3,
  the table of the ways to end without a yes or a no; the numbers come from simulated draws,
  which nobody has tested). So the two numbers are a floor. Doubled, they are 0.036 to 0.056:
  more than the 0.03 that lie between the two default lines.
- Judgement: an experiment that most likely gives no word for any gain within 0.036 of a line
  is not worth its 18 to 22 machine hours.
- At the one count that is known, 5,382, the same assumption gives 0.023 to 0.036 from a line
  (against the least prototype field) or 0.028 to 0.043 (against the greatest): arithmetic. So
  at the count that is to be expected the reach already comes near the limit of that judgement,
  and the plan goes on there. The result says so in numbers (below).

What is judgement in this: the assumed case; "doubled" as the place to stop; the lower end of
the quarter; the median as the number that is read. The reasoning uses the default lines as the
owner was given them. The number 2,225 stays as it is written if the owner sets other lines, and
the step reads no count against a line.

**Where 500 comes from.** 500 is a judgement and nothing else. The code of 3D-1 uses that number
for other things: a pair of samples of C1, the second half of C3, and a sample of the rate e
(the maker's table, `checks.least_voxels`; `scores.LEAST_OF_A_PART`; addendum 2, 6.1 and 6.3).
It asks no least number of voxels of U: U is a number whenever one of its counts is above 0.
"More than two of 22" is about one eye in ten: judgement.

**Between the stop and the prototypes.** Where the median of B lies from 2,225 to under 8,900,
the plan goes on, and the result says in these words: "Eyes of the package, grown with its
default rule for which vessels are drawn, have fewer voxels under another vessel than the
prototype fields had: a median of B, against 8,900 to 12,823. Every reach number of the judged
design was planned with the spreads of prototype fields. If a spread grows as one over the
square root of the base, which nobody has measured, its 0.018 to 0.028 from a line become X to
Y. The later protocol plans its reach anew." `stops_step0.py` works X and Y out from the
median: X is 0.018 x sqrt(8,900 / B) and Y is 0.028 x sqrt(12,823 / B); at B = 5,382 they are
0.023 and 0.043, and a test holds that.
The sentence sets them beside no line. The sentence of 5.2 on the six eyes
with every row drawn follows it. At 8,900 or more the result says that the median lies in or
above the range of the prototype fields.

### 7.3 What neither stops the step nor ends the plan

- The scores of R, at any look or end, high or low. They are sealed, and no rule but that of
  section 8 reads a move. No rule reads a spread of 6.5.
- The moves of the looks. Section 8 says what the two ends call for; it ends nothing.
- What a step costs. The result gives the seconds, and what the later trainings would then take.
- A training or development scan that lies outside a bound of a check. It is printed, named and
  not asked (4.3).
- A seed that the package refuses (3.3).
- A base of U between the stop and the prototypes (7.2).
- Any other count of section 5, the second count among them. They are printed, and no rule reads
  them.

### 7.4 What else stops the step

Each of these stops the step until the coordinator has decided in writing (see "An addendum" at
the head of this text for what such a word may change). None is mended in silence, and none ends
the plan:

- a digest that is not the one named in section 2;
- a module that was loaded from a place that is not the step's, or a module `places` that is
  not `places_step0.py` (2.4);
- an eye whose two growths differ, also where only the recorded version of the package differs
  (3.4);
- an eye that the maker refuses or reads through the adapter (4.2);
- a volume whose `physics` names another maker;
- a checked scan whose volume has other bytes than its cached volume (4.3);
- an asked scan without a record in `checks.json` (7.1);
- the control that passes a check (4.3);
- the three calls of 4.3 that do not give C1 to C3 of `checks.run` on an asked scan (4.4);
- a mask that its second making does not give again, or cannot make (5.1);
- two scorers that disagree (6.2);
- a rehearsal that does not show the same weights, a loss on the fixed windows that a look does
  not give again to the last digit, or a run that is not tied to the rehearsal (6.4);
- a level of R outside `sealed/`, or a file of `sealed/` that no longer has its digest (6.5);
- a number of the test range where a number is a seed, in a file or a command of the step
  (11.2, point 12);
- the disk below its floor or the step's folder above its bound (section 10).

Whatever finds one of these, a script or a call of the gate, prints as its last line "The step
stopped by 7.4: <the line of 7.4, with its numbers>." and ends with an error; the runner writes
that line with the time into `LOG.md`. One function of `places_step0.py` makes the line, so
that a script and the gate write the same line for the same stop. A word of the coordinator
answers the stops that stand in `LOG.md` before it and after the word before it. After a word
that the step goes on, the script or the call is run again: where it finds a stop whose line
stands in `LOG.md` with such a word after it, it goes on past that stop and writes the stop and
the word into its record (ruling 36).

## 8. What calls for the longer form

### 8.1 The rule

The rule reads the two ends (ruling 6). Let m be the move of R's own U between them (6.5): U at
the end of the run of 16,000 steps less U at the end of the run of 8,000 steps, on the
development eyes. m is a move. The two levels stay sealed, and the rule is read by the program
that forms the differences. The looks inside the long run are shown as moves and decide nothing.

**The longer form is called for when m is above 0.03.** This is the judged design's proposal,
read on two trainings in the place of two looks of one. Its word is "moves by more than 0.03".
The rule reads that as a rise: only a rise says that a longer training would give more. A fall
of more than 0.03 has words of its own in 8.2. 0.03 stays, and it is a judgement (ruling 7).

Why R alone is read. A rule is not trained. So for the first question of the judged design, the
gain of R over a rule, the gain moves with the length of training as R's own score moves. One
pair of trainings gives a coarse sign of that move. It gives nothing for the second question,
which reads another arm against R: that arm is not trained in this step.

**Where 0.03 comes from.** The judged design calls it "about what one seed can show". The
arithmetic behind that, from pilot information: in 3D-1 the U of a run lay 0.0114 apart between
trainings that differed in their seed alone (a standard deviation, pooled over its arms and its
two lengths; the pilot note, section 1). Two separate trainings then differ by 0.016 (the square
root of 2 times 0.0114), and twice that is 0.032. So at that spread 0.03 is about two standard
deviations of the difference between two separate trainings. The two runs of this step share
their seed and so their first weights, and draw other windows. How far two such trainings lie
apart by chance is not measured. The number is also the distance between the two default lines
of rule 6; that is no part of the rule, and the rule stays as it is written if the owner sets
other lines.

**What one pair of trainings can bear** (ruling 7). Arithmetic on spreads of prototype eyes,
worked out by a reader of the draft and made again for this text. It assumes normal noise, the
same at both ends, and two ends that lie as far apart by chance as two trainings of 3D-1 with
two seeds.

- With nothing moving, the pair still passes the line about 3 times in 100 at the pooled spread
  of 0.0114. The same note gives the spread of arm R by itself: 0.0187 at 2,000 steps and 0.0051
  at 4,000, each from three seeds and known within a factor of 0.58 to 4.4 (its appendix A). At
  0.0187 the pair passes the line 13 times in 100; at 0.0051, less than once in 10,000.
- Section 7.2 assumes that a spread grows as the base of U shrinks. With that assumption and the
  one count that is known (5,382), 0.0114 becomes 0.015 to 0.018, and a pair in which nothing
  moves passes the line 7 to 11 times in 100.
- A true rise is seen nine times in ten only from about 0.05 on. A true rise of 0.02 is seen
  about 27 times in 100: it is missed 7 times in 10.

So the pair can bear this much. Where no rise of more than 0.03 is seen, a true rise of about
0.05 or more would have been seen nine times in ten; a smaller rise may have been missed.
Where a rise is seen, the first two points say how often chance alone gives one. Nothing here
shows that the shorter form is enough.

### 8.2 The fixed words (ruling 7)

Every m falls into exactly one row.

| case | the result says |
|---|---|
| m above 0.03 | "A rise of more than 0.03 was seen between a training of 8,000 and one of 16,000 steps: the longer form is called for." |
| m below -0.03 | "A fall of more than 0.03 was seen: neither form is called for by this rule, and the coordinator looks before anything is decided." |
| m from -0.03 to 0.03 | "No rise of more than 0.03 was seen." |

Beside the sentence the result gives m with its spread over eyes and over scans (6.5: the
first with n - 1, the second pooled within the eyes; the result says both in words), and in
every case these two sentences: "One pair of trainings sees a true rise nine times in ten only
from about 0.05 on. Nothing here shows that the shorter form is enough."

After a fall the step picks no look and no weights and says no cause. In 3D-1 the loss on the
fixed windows fell at every doubling in every arm, and the loss of the batches fell to the end
of every run (the note on the trainings, sections 2 and 3); so a training loss that still falls
tells nothing apart.

**Shown beside, and read by no rule:**

- the moves of the sixteen looks of the long run, and the fifteen steps between neighbouring
  looks with their standard deviation, so that m can be held against the unrest of a run (6.5);
- the same moves for L, for the rows and for the bands (6.5);
- the spreads of U and of L between eyes and between scans at the two ends (6.5);
- the loss on the fixed windows at every look and at both ends (6.2).

If m is no number, because no volume gives a U at both ends, or if the program of the moves
formed no move (11.1, point 11: a tie that does not hold, two scorers that disagree at a look
or at an end, a sealed file with another digest), the rule is not read and the result says
"not read", with the reason (ruling 37).

### 8.3 Whose choice it is

The step says what its rule calls for. **The choice between the forms is the owner's, with the
hours in hand** (10.1). The default that the owner was given says that the curve comes back with
a proposal; what comes back of the curve are its moves. The step does not start a training of
the later experiment, and it does not write its protocol. A length other than the two forms is
no outcome of this step: whoever proposes one afterwards does so with the moves in view and says
so.

## 9. What the step writes and prints, and what it never writes or prints

All files lie in the step's folder. A file holds what was done and found, with times read from
the clock in the command that wrote them (rule 10). No file says how the work was organised.

### 9.1 The files

| file | holds |
|---|---|
| `text_of_step_0.md`, `text_of_step_0.sha256` | this text, fixed, and its digest. Every record below names the digest |
| `draft/`, `attack_run/`, `attack_validity/`, `RULINGS_OF_THE_COORDINATOR_0959.md`, `RULINGS_OF_THE_COORDINATOR_1045.md`, `RULINGS_OF_THE_COORDINATOR_1207.md`, `RULINGS_OF_THE_COORDINATOR_1402.md`, `mend/`, `mend.json`, `text_of_step_0.sha256.candidate`, `final/`, `COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, `final_check_rulings/`, `final_check_builder/`, `final2/`, and every other file of the step's folder that is older than `text_of_step_0.sha256` | written before the step was built: the draft of this text with its notes, two readings of the draft with their own arithmetic, the coordinator's four files of rulings, what was changed for each finding, in `final/` the mended text as it stood, with what was changed in it for each ruling, and the text that carried rulings 1 to 21, the coordinator's word on the nine points that the applying of the rulings left, two checks of that text, and in `final2/` what was changed for each of their findings. They name the closed range as closed or speak of it, and `attack_validity/drawn_numbers.txt` holds the drawn numbers of 4.3. No process of the step opens them but the gate, which lists them with their digests (11.2, point 12) |
| `frozen/`, `frozen/COPIES.json` | the byte copies of section 2, and the digests on both sides |
| `harness/`, `harness/CHANGES.md` | the runner, the changed copies and the new scripts; every change with its reason, and a diff of every changed copy against its original |
| `harness/READING.md` | the reading of 11.1: which file, when, what was found |
| `networks/` | the four files of each of the 22 fields |
| `scratch/` | the second growths and the twelve networks with every row drawn, while they stand (3.3, 3.4) |
| `eyes.json` | 3.5 |
| `cache/` | 4.2: 136 volumes, 22 truth files, `index.csv`, `digests.json`, and the mark of 9.4 |
| `checks/<family>_field<e>_q<q>.json`, `checks/checks.json` | the checks of every scan that was checked (C1 to C4, or C1 to C3 for a development scan; of C4 only what 4.4 keeps), and what the maker counts of the scan; which scans were asked; the control; the least room of each bound; every scan outside a bound |
| `checks/drawn_numbers_of_a_replacing_eye.json` | 4.3, only where a threshold eye was replaced |
| `counts/counts.json`, `counts/counts_every_row.json` | 5.1 and 5.2 |
| `stops.json` | the rules of section 7 as they were read, with their numbers and the fixed sentences |
| `gate/design_in_writing.md` | the default lines and the choices of the judged design, written before the first eye is grown (9.3) |
| `gate/gate.json`, `gate/report.md` | section 11.2, point by point, for each of the three calls and for every making of a call, with its time |
| `rehearsal/` | the three runs of 6.4, their digests of the weights, their logs, and `started.json` of every start |
| `run/R_s90_8000/`, `run/R_s90_16000/` | for each run `started.json` (the processes of the machine when the run was started: 10.3), `log.jsonl` (the loss every 50 steps with the seconds a step, and a line for every kept file: 6.3), `record.json`, `weights.pt` (the last weights), `kept/` (the weights after every 1,000th step, and the mark of 9.4) and `looks.json`: for every look or end the loss on the fixed windows, the two thresholds, the digest of the weights and the SHA-256 of every file that the look put into `sealed/`, and no score |
| `sealed/` | every score of R on a development eye, at full precision, and the marks behind it (6.5). Opened by nobody |
| `moves/moves.json`, `moves/spreads.json`, `moves/sealed_digests.json` | what is shown of R's scores: their moves, and their spreads between eyes and between scans at the two ends, each file with the forms of its spreads in words (6.5); the three ties of each run (6.4); the SHA-256 of every file of `sealed/` |
| `run/beside.log` | every five minutes while a training runs: the time, the load, and every process that takes more than a fifth of a processor *(proposal)* |
| `result/result.json`, `result/result.md` | the result of the step (9.2) |
| `torch_processes.log`, `opened/` | a line for every process that loads PyTorch before it computes, as 3D-1 had it; for every process the files that Python opened and its command line (section 13, point 12), and in `opened/<name>.out` what it printed |
| `LOG.md`, `DISCLOSURES.md` | what was run, in order, with times and command lines, with the coordinator's two lines (10.3), the line of every stop of 7.4 (7.4) and every written word of the coordinator, each in its fixed words; what was not as this text says |

### 9.2 What the result holds

- the counts of 5.1 with the sentence of 7.2, the second count with the sentence of 5.2, and
  the sentence of 3.5 on the version that the networks name;
- the checks, with the least room of each bound;
- for each of the sixteen looks of the long run and for the end of the short run: the loss on
  the fixed windows, and its ratios (6.2); the two thresholds, and whether one is the first or
  the last value of the grid;
- the moves of 6.5 with their spreads, whether the two scorers agreed, and the three ties of 6.4
  for each of the two runs;
- what `result_step0.py` found when it held points 10 and 12 of the gate once more, for every
  process that ran after the third call, and when it searched what they printed (11.2);
- the spreads of U and of L between eyes and between scans at the two ends (6.5), under the
  words "numbers for planning the later experiment";
- the number m and the sentences of 8.2;
- the seconds a step of each run (the median, the least and the greatest mean of 50 steps), the
  seconds of each whole run, the peak memory, the seconds a step of rehearsal run B, and what
  the later trainings would take at the pace of the two runs: 192,000 steps in the shorter form
  and 384,000 in the longer (arithmetic);
- the fixed sentence of 9.3, and the limits of section 13, word for word.

**The result holds no level of R** (ruling 1): no U and no L of R on a development eye, in no
row and no band, at no look and at no end, and no other score of R there. Beside the spreads at
the two ends it holds no mean of a score (ruling 17). It says where the sealed scores lie, that
their files have the digests that the looks recorded, and that by the lists of opened files no
process of the step but the two scorers and the program of the moves opened them. It cannot say
that no person did, nor a program that is not the step's (section 13, point 14).

If the plan ends, by 7.2 or by a word after a stop of 7.1, the result holds the counts, the
checks and `stops.json`, and says that no training was run.

For every stop of 7.4 that stands in `LOG.md` (7.4), the result says in these words: "The step
stopped by 7.4: <the line of 7.4, with its numbers>. Word of the coordinator: <the word, with
its time>." Where no word has been given yet, it says "none yet" in the place of the word.
Where the step did not go on, the result holds what was made until then and names every part of
11.3 that was not run (rulings 30 and 36).

**What the step prints.** What the files outside `sealed/` hold, and nothing else.

### 9.3 What is written down before the first eye is grown (ruling 2)

The gate writes the file `gate/design_in_writing.md`, with the time read from the clock in the
command that writes it, before the first eye is grown. The file holds:

- the default lines of the later experiment, as rule 6 quotes them, word for word, and the words
  "a default that the owner was given";
- the digests of the judged design and of the page that went to the owner (2.5);
- the choices of the judged design, by its section 3:
  - the score and the rows: its two questions are the gain, which is R less the best of 3D-1's
    seven rules, and the price of not knowing the physics, which is another arm, taught the
    test's physics, less R; both in U, in the held family; beside each stand L, the capillary
    row, the three bands of U and the score without a threshold;
  - the range: the estimate of a difference with its 90 % range over trainings, eyes and scans,
    and a word only where the whole range lies on one side of a line;
  - the check on the length: the move of each difference from the shorter to the longer
    length, on the development eyes, seed by seed;
  - the seeds, eyes and scans of the queue: eight seeds, each seed of each arm with 4,000 and
    with 8,000 steps, and words read at 8,000 (in the longer form 8,000 and 16,000); 16 eyes
    train with 6 scans each, 2 set thresholds, 4 serve development, 24 test with 3 scans each.

The step fixes none of this (section 1). It writes down how it stood. Three things are left open
on purpose, and the step is there to inform them: the form (section 8), the reach (the sentence
of 7.2) and the development eyes of the later check (section 12).

The result carries this fixed sentence: "Every choice of the later protocol that departs from
the judged design after this result was opened is named in that protocol as made with this
result in view." Beside it the result names the judged design by its SHA-256, and the time at
which `gate/design_in_writing.md` was written.

### 9.4 What the step never writes and never prints

- a score of one of the seven rules of 3D-1 on any eye; of check C4, anything but pass or fail,
  the Dice of its one-line rule on the tail label and the lift, with their two bounds (4.4);
- a score of R in its own family: the scores of the threshold search (6.2);
- outside `sealed/`: a level of U or L of R on a development eye, or of another score of R
  there, as a single score or as a mean; a spread of a level, but for the two spreads of U and
  of L at the two ends (6.5);
- a difference between two arms, or between an arm and a rule; a number of R beside a number of
  an arm or of a rule of 3D-1;
- a word of the later experiment about a number of this step, or a number of the step held
  against the lines of rule 6;
- a number from 444001 to 444999 as a seed, or anything made from one;
- a picture, an array or a label made with the preset, in anything that leaves the step's
  folder. The volumes, the truth files, the marks and the weights stay in the folder; numbers
  may be reported (rule 4);
- anything under `S/three_d/exp1`, into the grower, or into the package's repository;
- a time that was not read from the clock in the command that wrote it.

**After the step** (ruling 13). The step ends and its cache stays: 16 held volumes of the
development eyes with their truth. A written mark stays in their folder until the protocol of
the later experiment is fixed: "No rule without learning is scored on these volumes until the
protocol of the second experiment is fixed by its digest." `make_cache_step0.py` writes that
sentence, the time and the digest of this text into
`cache/volumes/held/NO_RULE_BEFORE_THE_PROTOCOL.md` before the first volume. The mark lies with
the held volumes (ruling 20): that folder also holds the 12 held volumes of the threshold eyes.
The step cannot enforce it.

A second mark lies with the kept weights of each of the two runs, from the moment the first of
them is written (ruling 23): "No look is made of these weights outside the step until the
protocol of the second experiment is fixed." `train_step0.py` writes that sentence, the time
and the digest of this text into `kept/NO_LOOK_BEFORE_THE_PROTOCOL.md` of the run before its
first kept file (6.3). The option is the same in the rehearsal, so its runs A and C write the
mark too. The step cannot enforce this mark either; what the coordinator does beside it stands
in section 13, point 14.

## 10. Cost and pace

### 10.1 Machine hours, part by part

Arithmetic on times of 3D-1 and of the one eye of the package that was timed, counted again with
the second run and with the second count in its two ways (rulings 6, 9 and 16). Sources: the
queue log of 3D-1 (`harness/runs/queue.log`) as `S/three_d/exp2_options/memo/cost.json` reads
it; the package note, 1.2 and 3.3; the cache log of 3D-1 as that note quotes it. The hours
were counted once more with the calls of the second scorer and the third call of the gate
(rulings 24, 25 and 32).

| part | count | each | hours | at nice |
|---|---|---|---|---|
| growing the eyes, twice | 44 growths, and 24 of the twelve networks with every row drawn | 20 to 30 s (for a network with every row drawn an estimate) | 0.38 to 0.57 | 15 |
| the truth of the fields | 22, and 12 for the second count | 14.7 to 23.3 s | 0.14 to 0.22 | 15 |
| the volumes | 22 first scans of a field (the maker pays for a field once, whatever the family); 114 further scans | 3.9 to 11.3 s; 1.8 to 3.1 s | 0.08 to 0.17 | 15 |
| the checks: every scan made again in memory, and checked | 136 scans, and the control | the same seconds, and 1.6 s a check | 0.16 to 0.25 (an estimate) | 15 |
| the counts, with the second making of two masks | 22 eyes, and 12 networks with every row drawn | 10 to 20 s (not timed: an estimate) | 0.09 to 0.19 | 15 |
| the rehearsal | 3 runs of 200 steps, one of them at nice 15; 2 looks | 0.26 to 0.34 s a step at nice 5; 0.37 to 1.94 s at nice 15 | 0.11 to 0.26 | 5 and 15 |
| **the short run** | 8,000 steps | a run of 8,000 steps of 3D-1 took 2,161 to 2,482 s | **0.60 to 0.69** | 5 |
| **the long run** | 16,000 steps | twice that | **1.20 to 1.38** | 5 |
| the looks and the ends | 17 x (thresholds on 12 scans, and 16 volumes scored) | 25 to 30 s for six scans; 2.5 to 3.9 s a volume | 0.45 to 0.61 | 15 |
| the scenes of the second scorer | 19 calls of `second_step0.py` with `--cells`: 17 for the looks and the ends, 2 for the looks of the rehearsal; each call builds the scenes of the four development eyes | 3.9 to 11.3 s a scene, taken as the first scan of a field (an estimate) | 0.08 to 0.24 | 15 |
| the scoring of the second scorer, the moves, the gate in its three calls, the result | | seconds to minutes (an estimate) | 0.05 to 0.15 | 15 |
| **sum** | | | **3.3 to 4.7** | |

No run of 3D-1 was 16,000 steps long; twice the time of 8,000 is worked out, not measured.
No call of the second scorer with `--cells` was timed by itself: a scene is counted with the
seconds of the first scan of a field, as an estimate; those seconds hold one scan and what the
maker keeps once for a field, and not the building of the scene, which the cache log of 3D-1
times by no line of its own (ruling 37).

The judged design gives this step 1.7 to 2.2 machine hours, and the page that went to the owner
says "about 2 machine hours, after half a day of building". This count differs because it has a
second training, every eye grown twice, a second count in two ways, the thresholds set at every
look, the checks on every scan, the rehearsal and the second scorer. **The owner is told the
hours that this text counts, 3.3 to 4.7, in the place of "about two"** (rulings 15 and 32).

These are hours of the machine. The building of section 11.1 comes before them: half a day by
the judged design, which is a judgement that nobody has tested.

### 10.2 What the hours rest on, and what they become without priority

The time of the two runs is that of trainings that ran at nice 5 with two threads, one at a
time, ahead of the other work (3D-1, `COORDINATOR.md`, A15; rule 7). At nice 15 a step of 3D-1's
harness took 0.37, 1.67 and 1.94 s in three measurements, at loads of 5.4, 5.9 and 6.6
(`harness/timing.json`; `harness/README.md`, section 6, which names the niceness). What else ran
decided it, not the load: by that README the load average "says little of what a step costs". At
the slow end the two runs take 11.1 to 12.9 hours together. In the same record a scored volume
took 5.9 to 6.5 s in the two slow measurements and 2.3 s in the third: 2.6 to 2.8 times as
long. The looks then take 1.2 to 1.7 hours, and the scenes of the second scorer, if they slow
as much, 0.2 to 0.7 hours. With the two runs, the rehearsal runs A and C, the looks and those
scenes at that pace, and every other part as in 10.1, the whole step takes about 14 to 17
hours of the machine (13.7 to 17.3 by the arithmetic).

### 10.3 Pace

- The two runs and the rehearsal runs A and C: nice 5, two threads. Everything else: nice 15,
  rehearsal run B among it (ruling 20). One job of the step at a time.
- A training of the step starts only while no other training runs on the machine. That holds
  for the two runs and for each of the three runs of the rehearsal. The command that starts one
  lists every process of the machine with its command line and its niceness, and writes the
  list into `started.json` in the folder of the run.
  It takes for a training every process whose memory map names
  PyTorch (`libtorch`) or whose command line names a script whose name begins with `train`;
  by ruling 19 a training on the machine is told so. It refuses while one of them is not the
  step's own. A command cannot tell every training by these two marks. So the coordinator also
  confirms in a written line in `LOG.md`, with its time, that no other training runs on the
  machine. That line comes twice (ruling 19): one line before the rehearsal, which covers its
  three trainings, and one before the two runs, which covers both, the short run first. The
  gate holds each line before the trainings that it covers start (11.2, point 14). Each line is
  written by a command that reads the clock, in these words (ruling 26): "No other training
  runs on this machine: before the rehearsal. <time>" and "No other training runs on this
  machine: before the two runs. <time>". In these lines and in the words of the coordinator at
  the head of this text, <time> is in UTC and has the form of `2026-12-06T12:52:14Z` (ruling
  37).
- The record holds the niceness that the process had. If another training starts while a run of
  the step is under way, `beside.log` shows it and the result says so; the run is not stopped
  for it, because no weight depends on the pace.
- A run is started detached, so that it lives on when the shell that started it ends, as the
  queue of 3D-1 was.

### 10.4 Disk

| kept | size | from |
|---|---|---|
| 136 volumes | 150 to 190 MB | 1.1 to 1.4 MB a volume in 3D-1 |
| 22 truth files | 29 to 33 MB | 1.3 to 1.5 MB a file in 3D-1 |
| the networks of 22 fields | 169 to 198 MB | 7.7 to 9.0 MB a field (the package note, 1.2) |
| 34 sets of weights: 17 of the long run, 9 of the short run, 8 of the rehearsal | 12 to 15 MB | 0.36 to 0.45 MB for one set of weights |
| `sealed/`: the scores, and the marks, counted for four looks of 16 volumes (those of the two ends are kept: 6.2) | 12 to 30 MB | 0.17 to 0.45 MB for the marks of a volume; about 1 MB for the scores at full precision (an estimate) |
| copies; scripts; records, logs and lists of opened files | 10 to 14 MB | 2.3 MB of copies, by the sizes of the originals; the rest is an estimate |
| what the processes printed (`opened/<name>.out`); `harness/READING.md`; `started.json` of every start of a training; the marks | 1 to 3 MB | an estimate; a list of the machine's processes weighed 0.07 MB when this text was written |
| **sum** | **about 380 to 480 MB** | arithmetic |

At the end `sealed/` keeps the scores and the marks of the two ends: about 6 to 15 MB. The
twelve networks with every row drawn are removed once they are counted (3.3); while they stand
they take 92 to 108 MB more in `scratch/`, if such a network is as large as a network of the
defaults, which nobody has measured. The second growth of an eye stands there too until its
digests are taken, one network at a time: 7.7 to 9.0 MB. So `scratch/` holds at most 100 to
117 MB, and nothing once the twelve are counted. At its fullest, with the 22 networks, the
whole cache and the twelve standing together, the folder holds about 450 to 550 MB: below its
bound. The files that were written before the step was built (9.1) add about
4 MB.

**The bound of the step's folder is 600 MB** *(proposal: the arithmetic with about a quarter of
room; a judgement)*. The machine's floor is 8 GB of free disk (rule 7). Before a job that writes
more than 50 MB, 8.3 GB must be free; before every other job, 8.1 GB; and before every job the
folder must hold less than 600 MB. These three numbers of gigabytes are 3D-1's (`COORDINATOR.md`,
A15; addendum 2, section 5). Before it starts a job the runner holds the free disk and the
size of the folder by these numbers, and refuses the job otherwise (ruling 25; 11.1, point 2).
11.5 GB (of 10^9 bytes, the unit of the floor) were free at 15:06:52 UTC on 6 December 2026
(`shutil.disk_usage` on the step's folder, as the guard of 3D-1 reads the disk; read with the
clock in one command).

## 11. What has to be built, and the gate

### 11.1 To build

Every script runs with `-B`, is started by the runner of point 2 under the guard of
`places_step0.py`, and writes a record with the time, the peak memory of the process and the
files that Python opened (ruling 37). The
runner itself has no guard (2.3); `start_run.sh`, which the runner does not start, and the
watcher have none either (point 12). Which Python runs which script stands in 2.4.

1. The copy script, in the role `copy` (2.3): `frozen/` with `COPIES.json` (2.6).
2. `run_step0.py`, the runner. It starts every process of the step that runs under the guard
   (the two of point 12 have none) and sets for it what the
   queue of 3D-1 set for each of its jobs (`run_queue.py`, which is not copied):
   `OMP_NUM_THREADS` and `MKL_NUM_THREADS` at 2; the file under `opened/` for the list of opened
   files; the path of 2.4; the niceness, 5 for the two runs and for the rehearsal runs A and
   C and 15 for everything else (10.3); and `harness/` of the step's folder as the working
   folder. Every record holds these settings. The guard does not start without the file for
   its list (2.3), so a script that is started by hand without these settings stops at once.
   Three things more (ruling 25). It writes the SHA-256 of the script that it starts into the
   record of the process: it takes the digest before the start, writes it into its line of
   `LOG.md`, and hands it to the process with the settings above, so that every record holds
   it. Before every job it holds the disk by 10.4 and refuses the job otherwise. And it writes
   what every process prints into `opened/<name>.out`.
3. `places_step0.py`: the three lists of eyes and nothing else as a field; every function that
   makes a path refuses a field that is not in the lists; the roles of 2.3, with `sealed/` open
   to two of them alone; the guard refuses every path whose name holds `eye` or `field` before
   a number from 444001 to 444999, every open for writing under `S/three_d/exp1` or under the
   grower, and every closed place, by these paths (ruling 27): every path under `S/octa` but
   `S/octa/eval/venv`; `S/three_d/depth_forms`; `S/three_d/exp1_kept`; the cache of real data
   in the home folder (`~/.cache/vivarium_eye_vessels`) and what `VEV_DATA_DIR` names; the
   three files of 7.1 that hold a number of C4 (ruling 3); and under `S/three_d/exp1` every
   path but the files that 2.2, 2.3 and 2.5 hold by digest, which are opened to read and for
   nothing else. The eight numbers that are set aside stand in the file as a fourth list. One
   of them is a field only where `eyes.json` holds the package's refusal of the seed that it
   replaces (ruling 30).
4. `grow_step0.py`: one eye a process (3.3), its entry in `eyes.json` (3.5), the second growth
   with its comparison (3.4), and the twelve networks with every row drawn, one a process and
   each grown twice.
5. `make_cache_step0.py` (2.3, 4.2).
6. `checks_step0.py`: `checks.run` on a scan of a threshold or training eye, of which C4 keeps
   only what 4.4 names; `checks.c1`, `c2` and `c3` on a scan of a development eye (4.3), and
   beside `checks.run` on every asked scan (4.4); the asked scans, the printed scans, the
   control; `checks.json`; and, where a threshold eye was replaced,
   `checks/drawn_numbers_of_a_replacing_eye.json`, in a call of its own before the first scan
   of that eye is made (4.3; ruling 37).
7. `count_step0.py` (5.1, 5.2).
8. `stops_step0.py`: reads `checks.json` and `counts.json`, writes `stops.json` with the fixed
   sentences (section 7). After a word of the coordinator on a stop of 7.1 it is run once more,
   reads the word in `LOG.md`, and writes it into `stops.json` with its time (ruling 36).
9. `train_step0.py` (2.3, 6.1, 6.3, 6.4).
10. `looks_step0.py`, which writes its scores and the marks into `sealed/` (6.2, 6.5); and
    `second_step0.py`, a new script under the instrument's Python (ruling 24). It starts the
    guard in the role `look` and calls `main()` of the byte copy `scores_second.py` with
    `--truth cache/truth`, with `--answers` and the folder of the look's marks in `sealed/`,
    with `--out` and a file in `sealed/`, with `--cells networks`, and without `--volumes`;
    the folders are those of the step's folder (9.1).
    Then it writes the SHA-256 of that file into `looks.json` and removes the marks that 6.2
    does not keep. It is called once for every look and end, and the line of 10.1 counts its 19
    calls.
11. `moves_step0.py`, the one program that forms the differences: it holds the two scorers
    against each other, writes the moves and the spreads at the two ends, reads the rule of
    section 8, and writes the digests of the sealed files (6.5). Before it forms a move it
    holds for each of the two runs the three ties of 6.4, from the record and the log of the
    run, from the records of the rehearsal and from `looks.json` (the role `moves` may read
    these), and writes them into `moves/moves.json`. Where a tie does not hold, the scorers
    disagree or a sealed file has another digest, it forms no move and the result names the
    stop of 7.4 (ruling 25). After a word that the step goes on it is run again and forms the
    moves (7.4). The program is called twice: after the two looks of the rehearsal, where it
    holds no tie, forms no move and writes into `moves/moves.json` what 6.4 asks of those
    looks, and after the looks of the two runs (ruling 36).
12. `start_run.sh`, which is not started by the runner and has no guard: it writes
    `started.json` and, only where `gate/gate.json` holds the call that covers the training
    (10.3, 11.2), has the runner start `train_step0.py`, so that the SHA-256 which the runner
    takes is that of `train_step0.py` (6.4); and the watcher that writes `beside.log` (10.3),
    which has no guard either (ruling 37).
13. `gate_step0.py` (11.2), with its first call before any eye is grown.
14. `result_step0.py`: reads the files of the step outside `sealed/` and, to take their
    digests once more for point 10, the originals of section 2, and nothing else; writes
    the result with the fixed sentences (9.2, 9.3); and holds points 10 and 12 of the gate once
    more for every process that ran after the third call, and searches what those processes
    printed (`opened/<name>.out`) for the names of the scores, by the rule of the test of
    point 15 (rulings 25 and 34; 11.2).
15. Tests. Each changed copy and each new script has tests. They run under the instrument's
    Python, but for those of `train_step0.py` and of `looks_step0.py`, which
    `run_torch_tests_step0.py` runs under the Python that holds PyTorch (ruling 28). Among
    them, on made-up input:
    - a field of the closed range is refused before any file is opened;
    - every open for writing under `S/three_d/exp1` is refused, whatever the role;
    - a scan that fails a check stops the step in `stops.json`, and an asked scan without a
      record stops it too;
    - a median of the base on either side of 2,225, and three eyes below 500; X and Y of 7.2 at
      B = 5,382, which are 0.023 and 0.043;
    - the three cases of 8.2 from made-up scores;
    - no development field reaches `checks.run` or `checks.c4`; the three calls `checks.c1`,
      `c2` and `c3` give C1 to C3 of `checks.run` to the bit, on made-up arrays that are no
      eye; of C4 neither L of a threshold reaches a file;
    - of what a scorer gives, only the names of 6.2 are written into `sealed/`;
    - the list of what a look and the program of the moves may write outside `sealed/`: outside
      `sealed/` a name of a score stands only inside the name of a move, of a spread or of a
      count (`move.U.all`, `spread_between_eyes.U.all`), or where the program of the moves
      names what differs between the two scorers (6.2), never as a key whose value is the
      score or a mean of it; and no score of the
      threshold search reaches any file; every role but `look` and `moves` is refused a path
      under `sealed/`;
    - from made-up scores, the file of the spreads holds the two standard deviations of U and
      of L at each of the two ends with their counts, and no other number: no mean and no
      single score; a score that is written into `sealed/` is read back to its last bit;
    - a process in the role of a training is refused every file of a threshold or development
      eye, and a look is refused a held volume of a threshold eye;
    - a run with N = 100 keeps weights after the steps 100 and 200; the digest of the weights is
      the same for one set of weights saved under two names;
    - the search of the gate (11.2, point 12) on planted files: a count of voxels inside the
      closed thousand is listed and stops nothing; a file name of each form (`eye<n>_3mm_fovea`
      and `field<n>_q0`), a command line of a process of the step, a column `field`
      and a key `seed` with such a number each stop the step;
    - the counts of section 5 on a planted field whose counts are known by construction.

    The self-test of the two scorers passes with the copies.
16. `harness/CHANGES.md`, `LOG.md`, `DISCLOSURES.md`.

Before the first call of the gate, every changed copy and every new script is read by someone
who did not write it, against the table of 2.3 and against this text, line by line for the
changed copies. That reading also holds the arguments of the three calls of point 6 against
lines 474 to 499 of `checks.py`. The reading is written into `harness/READING.md`: which file,
when, what was found (ruling 26). A doubt about this text is raised then, while an addendum can
still be written.

### 11.2 The gate

The gate is called three times (ruling 25). **Before the first eye is grown** it holds points
1 to 5 and point 9, and writes `gate/design_in_writing.md` (9.3). **Before the rehearsal** it
holds every point but point 11, with the coordinator's first line at point 14. **After the
rehearsal** it holds point 11, and points 10, 12, 13 and 14 again, with the coordinator's
second line. `start_run.sh` starts a training only where `gate/gate.json` holds the call that
covers it with every point held: the second call covers the three trainings of the rehearsal,
the third the two runs. A point that fails by a stop of 7.4 which a word of the coordinator has
let pass (7.4) is written with its numbers, the stop and the word, and counts as held (ruling
36). The gate
writes each point with its numbers.

A call that does not hold is made again once what kept it from holding has passed or been
mended; `gate/gate.json` keeps every making of a call with its time, and `start_run.sh` reads
the last making of the call that covers the training. Where point 14 did not hold, the
coordinator's line is written anew before the call is made again (ruling 37).

After the moves, `result_step0.py` holds points 10 and 12 once more for every process that ran
after the third call, and the result says what it found. It also makes the search of point 11
once more, in what the looks, both scorers included, and the program of the moves printed
after the third call; a name of a score that stands there otherwise than the test of 11.1,
point 15, allows is a stop of 7.4 (ruling 34). What else can only show after the
third call is held by `moves_step0.py` before it forms a move (11.1, point 11): the three ties
of 6.4 for each of the two runs, the digests of the sealed files, and that the two scorers
agree.

1. **This text.** It has the SHA-256 of its digest file. The register holds the entries of 3.2,
   with this digest and the commit of the grower. The gate does not ask for the register's
   search in the closed folders again. It writes this sentence of the coordinator, word for
   word (ruling 18): "The register's search in the closed folders was run by the coordinator
   from 08:08 to 08:10 UTC on 6 December 2026 (the closed folders of the project, the backups
   and the worktree of the published branch, for the four free ranges with the whole thousand
   of the test eyes and for the eight-digit scan seeds of their fields): no seed was found; what
   stands there of those digits are counts of rows and sizes of files." The two times in it are
   the coordinator's and are quoted. The gate adds the time at which it wrote the sentence, read
   from the clock.
2. **The grower** (2.1): the commit; the clean tree, by
   `git --no-optional-locks status --porcelain`; the digest of its source; no compiled file.
   Before the trainings also: every eye recorded the same version of the package in its first
   growth and in its second (3.4).
3. **The copies and the texts** (2.2, 2.3, 2.5, 2.6): every digest, on both sides. The maker's
   digest is `da11a0ae...3a2c` as written out in 2.2.
4. **The lines and the design in writing** (9.3): `gate/design_in_writing.md` stands, with its
   time and its digest, and it was written before the first eye was grown.
5. **The changed copies**: the diffs stand in `CHANGES.md`; the reading of 11.1 is written into
   `harness/READING.md`: which file, when, what was found.
6. **The eyes**: 22 entries; each grown twice with the same four digests; each read through the
   door of the format, by `legacy` of its field in `cache/digests.json` (4.2); and the twelve
   networks with every row drawn, each grown twice with the same digests.
7. **The cache**: 136 volumes and 22 truth files by the table of 4.1; every file has the digest
   of the cache's list; every volume names the maker's digest; every seed of a scan is 100 e + q
   of a field of the lists; the mark of 9.4 stands.
8. **The checks and the counts**: `checks.json` holds a record for each of the 24 asked scans,
   for a scan that 4.3 adds, for the 96 and the 16 printed scans and for the 6 scans of the
   control, each with its seed; the gate counts them, and an asked scan without a record stops
   the step. `stops.json` stands and says that 7.1 did not stop the step, or names the word
   that let it go on, and that 7.2 did not end the plan; the control failed as asked; both
   second makings of section 5 agree.
9. **The tests** of 11.1 pass: the gate reads what the two runs of the tests printed
   (`opened/<name>.out`; the last line of each counts the tests that passed and that failed).
10. **The processes** (2.4): every record names the files from which its modules were loaded;
    none lies outside the step's folder but the package of the grower, for growing; `places`
    was `places_step0.py` in every process; nothing under `S/three_d/exp1` was written: the
    guard refuses every open for writing there, a test holds that, and every original of
    section 2 still has its digest.
11. **The rehearsal** (6.4): the three digests of the weights are the same, and the weights
    that run A kept at step 200 have that digest; the lines of the loss in the logs of A and B
    are the same but for the seconds (ruling 37); both looks of run A
    were made; the loss on the fixed windows at the end of run A is the loss of its look at 200
    steps; the program of the moves says that the two scorers agree; no score was printed: the
    gate searches what the looks, both scorers included, and the program of the moves printed
    (`opened/<name>.out`) for the names of the scores, by the rule of the test of 11.1,
    point 15. The gate writes the peak memory of run A and of its looks, as their records hold
    it (ruling 29). A training of the step holds the 96 volumes and the truth of 16 fields:
    about 1 GB by arithmetic on the loader; nobody measured it before this step. The two runs
    start only where that much memory, the peak of run A, is free on the machine when point 14
    is held at the third call (the line `MemAvailable` of `/proc/meminfo`); `start_run.sh` reads
    the same line once more before it starts the long run, and refuses while less is free
    (ruling 37).
12. **No seed of the test range was touched.** Shown by four things.
    - The lists of `places_step0.py`, and the test that the guard refuses the range.
    - The lists of opened files and the command lines of every process of the step, searched.
      What such a list does not hold stands in section 13, point 12.
    - Every field and every seed of a scan in `index.csv` and `eyes.json`.
    - A search of every file name under the step's folder, and of every text file outside
      `sealed/`, for a number from 444001 to 444999 and for a seed of a scan from 44400100 to
      44499999, with the pattern of the register's own search (2.5), written out in the gate.
      That pattern takes a number that stands by itself or is glued to `eye`, `seed`, `e` or
      `_`, and not one that follows a point, a digit or another letter. The step names its
      cache and its checks `field<e>_q<q>`, and the register's pattern does not take a number
      that follows `field`. So for the names of files and folders the gate also takes a number
      of the range that follows `field` (ruling 30).

    What a hit means (ruling 11). A number of the range is a seed where it stands in the name of
    a file or of a folder; in a command line of a process of the step (the command lines of the
    other processes of the machine, which `started.json` and `beside.log` hold, are listed as
    such and stop nothing: ruling 37); in the column `field` or `instrument_seed` of
    `index.csv`; or in a record under a key that names a seed: `seed`, `field`, `e`, `eye`,
    `instrument_seed` or `generator_seed`. One such hit stops the step (7.4). Every other hit
    stops nothing. It is listed with its file, its line and its key, and with what the number
    is: a count of voxels, a size, a part of a digest, or a line that names the range as closed.
    The step writes hundreds of counts of six digits, and one of them may fall into that
    thousand by chance. The files that were written before the step was built name the range as
    closed or speak of it (9.1); they are listed as such.

    What this cannot show is a command that was typed outside the step's scripts.
13. **The disk** (10.4): at least 8.1 GB free, the folder below 600 MB.
14. **The machine** (10.3): the list of processes; no other training; the coordinator's line,
    in its fixed words.
    The point is held twice (ruling 19): at the second call, before the rehearsal, with the line
    that covers its three trainings, and at the third call, before the two runs, with the line
    that covers both and with the free memory of point 11.

### 11.3 The order

1. The text is fixed, and the seeds of 3.2 are entered into the register with what is done on
   which eyes.
2. The copies; the runner, the changed copies and the new scripts; their tests; their reading,
   written into `harness/READING.md`.
3. The first call of the gate: the lines and the design are written down (9.3).
4. The 22 eyes and the twelve networks with every row drawn, each grown twice. From the first
   growth on no addendum is written.
5. The cache.
6. The checks with the control, and the counts.
7. `stops.json`. If 7.1 stops the step, it goes to the coordinator here. If 7.2 ends the plan,
   the step ends here with its result.
8. The coordinator's first line; the second call of the gate; the rehearsal.
9. The coordinator's second line; the third call of the gate. Then the short run, then the long
   run.
10. The sixteen looks of the long run and the end of the short run, by both scorers, into
    `sealed/`: look by look, the first scorer and then the second, so that no more marks stand
    at once than 10.4 counts (ruling 37).
11. The three ties of 6.4; then the moves, the spreads at the two ends, and the rule of
    section 8.
12. The result, which holds points 10 and 12 of the gate once more and searches what was
    printed after the third call (11.2).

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

**What this step does.** It trains R at two lengths, as 3D-1 made its twins, and scores both
ends on development eyes. Its rule of section 8 reads the move of that score between the two
ends and says which of two forms the pair calls for.

**It answers A10 in part.**

- *It chooses no weights.* The kept weights serve the looks. The later experiment trains anew,
  from other seeds, and uses its last weights.
- *It chooses no number of steps by itself.* Both forms and their lengths were named before this
  step: 4,000 and 8,000 steps, or 8,000 and 16,000. The rule names one of two; the owner
  chooses. Whatever is chosen, every arm of the later experiment has the same lengths.
- *It reads no test eye.* None exists.
- *Its rule is fixed before the runs*, as A10 asks of every such rule.
- *It holds the same arm with twice the steps beside it*, as A10 asks, and reads the ends of
  both trainings and no point inside one.
- *It also reads the training side*, with no line: the loss on the fixed windows at every look
  and at both ends, and its ratios (6.2).

**Where it does not answer A10.** The number that the rule of section 8 reads is the move of a
score on development eyes, and A10 asked for the training side only. The length of the later
trainings is then chosen with a move of R's score in view. This text does not claim otherwise.

A10 also asks for "more than one initialisation". The rule reads one: both runs start from the
first weights of seed 90. The seeds of the later experiment are its initialisations.

**Why the step departs there.** The training side of 3D-1 could not say what a reading needs.
Its line "cannot be met with any assurance at a length that this machine can run", and no loss
on an eye outside the training was taken along a run, so nobody knows whether a network had
stopped gaining on new eyes (the note on the trainings, "In short", point 6, and section 8).

**What limits the departure.** The eyes are development eyes, apart from the threshold eyes. R is
scored and the later arm H is not; so the judged design keeps a check of its own inside the
later experiment: the move of each difference from one length to the next. The development eyes
385003 to 385006 will have served the choice of the form, and the later protocol takes other
development eyes for its own check on the length (ruling 13), so that the eyes that helped to
choose the form are not the eyes on which the move of a difference is measured. The register
says of each eye of the step what was done on it (3.2).

**What other eyes do not mend.** They do not make the later check blind for its first question.
There the move of the difference is the move of R (8.1), and R's own move between two lengths
is seen in this step before that check is written. By the judged design the later arm R trains
on the same 96 volumes. That is meant: the judged design wants the long training before anything
is fixed. The later protocol is to say it.

## 13. What the step cannot show, and what stays not known after it

**It cannot show:**

1. Whether R finds more than a rule on eyes of the package. No rule is scored on a development
   eye, and no level of R is shown. One score of a rule on one scan of one eye of the package
   existed before the step, in files that are now closed (7.1).
2. A small move. One pair of trainings sees a true rise nine times in ten only from about 0.05
   on. It cannot tell a smaller rise from none (8.1).
3. That the shorter form is enough, or that the longer form is long enough. A call for the
   longer form says that 8,000 steps may be too few; it does not show 16,000 steps to be enough.
   Nothing is trained beyond 16,000 steps.
4. More than one initialisation. The rule reads one: both runs start from the first weights of
   seed 90. How far two such trainings lie apart by chance on eyes of the package is not
   measured; the step has one pair.
5. What a look inside a run stands for. A look of the long run is made at a higher rate than the
   end of a run: 0.55 of the top rate at 8,000 steps, 0.01 at an end. The moves of the looks
   decide nothing. In 3D-1 the loss of the batches of a longer run, at the step where a shorter
   run ended, lay within 1.6 % of the shorter run's end (the note on the trainings, section 3).
   Of the loss on the fixed windows the same note says: "It may be the end of the schedule that
   the fixed windows gain from. Then a point inside a run would not stand for the end of a
   shorter run" (its 6.7). For a score on new eyes the step gives one such pair: the move of the
   look at 8,000 steps against the end of the short run.
6. How a difference between two arms moves with the length. It sees one arm.
7. How the spread of U grows as the base shrinks. A count is no spread. Of spreads the step
   shows those of the moves and, at the two ends, those of U and of L between the four
   development eyes and between the scans of an eye (ruling 17). Four eyes are three degrees
   of freedom, so these spreads are coarse. They are spreads at the base that these eyes have,
   of one training at each length, and they do not say how a spread grows as the base shrinks.
8. That a family passes its checks on scans that were not read: the corners of the ranges that
   no scan drew, the eyes of a later test, and C4 on a development eye.
9. Anything about real scans, or about eyes of real people. Every number of the step was made
   with the preset `angiovue_3mm`, which carries a notice of its own: numbers may be reported,
   and no picture, array or label goes out. The capillary beds of the package have been judged
   by no panel. The eyes are those of one commit on a side branch. They are grown with the
   package's default rule for which vessels a network draws; by the package's own document that
   rule leaves fewer labelled vessels than graders draw on real pictures, and fewer than half of
   the crossings of an artery and a vein that are marked there, and U rests on such places
   (3.3). The second count says what that rule costs in the base of U on six eyes; no volume
   was made with every row drawn, so nothing is known of scores there. The volumes are made by
   scratch code on a frozen copy of the instrument, which is not the package's instrument of
   today. The depth physics of both families is assumed. The flow is not solved. The retina is
   flat at its top.
10. The same bytes on another machine (3.4).
11. That nobody touched a seed of the test range outside the step's scripts (11.2, point 12).
12. Every file that a process opened. The list of opened files holds what Python itself opened.
    The two parquet tables of a network are opened by a library below it and are not in the
    list; the description and the layer file of the same network are. A process that is killed
    leaves no list; its command line stands in `LOG.md`. The guard of 3D-1 had the same limit.
13. That a run of 8,000 or 16,000 steps which is cut and started again gives the same weights
    (6.4).
14. That nobody knows a level before the later protocol is fixed. The guard refuses the sealed
    scores to every process of the step but three, and their digests are held; a digest shows
    that a file was not changed, not that it was not read, and a person can still open a file,
    and so can a program that is not the step's: a search over the scratch space, a backup.
    The kept weights, the development volumes and their truth are not sealed: whoever scores
    them again has the levels, and the step cannot prevent that. And the moves bound a level
    from both sides: no score lies under 0 or above 1, so the U of the end of the short run is
    at least the largest fall among the sixteen moves and at most 1 less the largest rise, and
    so for L and for every row (ruling 37). What stands against
    this is the coordinator's part and no part of the step (ruling 23). The coordinator names
    the folder `sealed/` and the kept weights of the step as closed to whoever writes or reads
    for the second experiment later, beside the three files of 7.1. No search and no backup is
    run over the scratch space that does not leave folders named `sealed` out by name. The
    script of the private notes archive leaves them out since 12:07 UTC on 6 December 2026 (the
    time is the coordinator's and is quoted). And the register's search script stays as its
    digest has it (2.5) and is not run again while sealed files stand. A written mark lies with
    the kept weights (9.4). No point of the gate hangs on any of this.

**Not known after the step:**

- Whether the spreads and the moves of prototype eyes at 2,000 and 4,000 steps carry to eyes of
  the package, to 8,000 steps and to 16 training eyes, beyond what one pair of trainings shows.
- Whether a check of the length on one doubling works at all. It is as untried as the line of
  0.95 was.
- What a step costs on another day, and what the whole later experiment costs when its trainings
  do not run ahead. The step has two runs at nice 5 and 200 steps at nice 15.
- What a mended maker gives on the package's instrument of today.
- How R scores on eyes that are grown with every row drawn. The step counts twelve such
  networks, of six eyes, and makes no volume of them.
- When the merge reaches the development branch, and whether that branch then grows the bytes of
  commit 8afc4d2.
- Whether the source of A10 holds a reason for "the training side only" that stands against
  section 12. What was read of it for this step gives the reason for "trained out" and none for
  that clause.
- The lines that the owner will set, and which form the owner will choose.

**After the step** (ruling 13). The development eyes 385003 to 385006 will have served the
choice of the form, and the later protocol takes other eyes for its own check on the length
(section 12). A written mark stays in the folder of the development volumes until the later
protocol is fixed: no rule without learning is scored on these volumes (9.4). A second mark
stays with the kept weights of the two runs: no look is made of them outside the step (ruling
23; 9.4).

## 14. What the rulings left to this text, and its proposals

### 14.1 Where this text reads a ruling

The mended text had taken a reading of the first rulings in seven places. The second rulings
decide all seven, and the text now says them as decided: against which look a move is taken
(ruling 20; 6.5); that the weights which the short run keeps before its end are not scored
(ruling 20; 6.2); with which parameters the second count is made, and that its networks are
grown twice, counted and removed (ruling 16; 3.3, 5.2); what is shown of the spread of a score
(ruling 17; 6.5); what the coordinator's word after a stop of 7.1 can say (ruling 20; 7.1); and
with which libraries the Python with PyTorch runs (ruling 20; 2.4).

In two places the second rulings left room, and the text took one reading: for which scores the
spreads at the two ends are written (U and L in the row "all", each at its own threshold of
that end), and how the two spreads are formed. Both are decided since and wait no longer: the
coordinator confirmed them in writing (`COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, point 1, which
stands beside this text), and ruling 30 has the forms said with n - 1 and with the pooling, as
6.5 now says them.

The third rulings leave room in eight places, and the text had to take one reading. Each stands
until the coordinator changes it before the text is fixed.

1. **The mark with the kept weights** (ruling 23; 6.3, 9.4). The ruling gives the sentence of
   the mark and says "in the form of the mark of 9.4". The text names the file
   `kept/NO_LOOK_BEFORE_THE_PROTOCOL.md`, has `train_step0.py` write it before its first kept
   file, and lets the rehearsal runs A and C write it too, because the option does not differ
   between the runs.
2. **What the third call of the gate holds** (ruling 25; 11.2). The words that the ruling takes
   name point 11, and points 12, 13 and 14 again. The text adds point 10, so that the
   processes of the rehearsal are held by a call of the gate as well.
3. **What the runner opens** (rulings 25 and 28; 2.3, 11.1). By ruling 28 it opens `LOG.md` and
   `opened/` alone; by ruling 25 it writes the SHA-256 of the script that it starts. The text
   lets it read that script for the digest, and has it hand the digest to the process with the
   other settings, so that every record holds it.
4. **How much memory must be free** (ruling 29; 11.2). The text reads "that much" as the peak
   of rehearsal run A, and "free" as the line `MemAvailable` of `/proc/meminfo`.
5. **The word after a stop of 7.4** (ruling 26; the head of this text). The fixed words that
   the ruling takes offer "the plan ends" or "the step goes on". By 7.4 none of its stops ends
   the plan. So the text gives a stop of 7.4 the words "the step goes on: <how>" or "the step
   does not go on", and lets the result say "none yet" where no word has been given (9.2).
6. **Where a name of a score may stand outside `sealed/`** (ruling 30; 11.1, point 15). The
   text adds one place that 6.2 already had: where the program of the moves names what differs
   between the two scorers. The gate searches what was printed by the same rule, and reads the
   output of the second scorer's calls as well (11.2, point 11).
7. **Who may read `eyes.json`, and `looks.json`** (rulings 24 and 30; 2.3). The fourth list of
   `places_step0.py` is read against `eyes.json`, so every role may read that file. Both
   scripts of a look add to `looks.json` of their run, so the role `look` names it.
8. **Which files of 3D-1 stay open to read** (ruling 27; 2.3; 11.1, point 3). The words that
   the ruling takes say "the files that 2.2, 2.3 and 2.5 name". Those sections also name files
   that are not copied and not opened. So the text says "hold by digest": 61 files, of which
   43 are the instrument's, and nothing else of that folder.

### 14.2 The proposals

Each is this text's and not a decided rule. Each stands until the coordinator strikes or changes
it before the text is fixed. Six proposals of the mended text have been decided since and are
no longer listed: which eyes set thresholds (rulings 5 and 13 name them; 3.1); training seed 91
for the rehearsal (ruling 6; 3.2); that the short run is trained first, and by what a command
tells a training on the machine (ruling 19; 6.1, 10.3); the three calls beside `checks.run` on
every asked scan, and the digests of the sealed files in `looks.json` (ruling 20; 4.4, 6.2).
The third rulings decide three more: that both scorers score every look and end (ruling 24;
6.2); the words of the fixed sentence of 5.2 (ruling 31); and what is done if a network with
every row drawn is refused (ruling 30; 5.2).

1. `nets.py` and `data.py` stay byte copies; the changed places are put under the name `places`
   in memory (2.3).
2. The roles of the step, and what each may open (2.3). Ruling 28 has decided the sixth role,
   `copy`, what a process of `make` may also read, and that the runner has no guard; the five
   other roles are still this text's.
3. What the gate looks for in the register, and what each entry says (3.2).
4. 558017 to 558020 and 385007 to 385010 are set aside; a seed that the package refuses is
   replaced by the lowest of them; an eye that the package grows is never replaced (3.2, 3.3).
5. Every eye is grown twice (3.4).
6. What is done if a threshold eye is replaced (4.3).
7. The second making of two masks, and the extra counts of section 5 (5.1); that the pair of a
   refused network is left out of the fixed sentence of 5.2.
8. With two threshold eyes the mean is taken over their twelve scans (6.2).
9. Shown beside the looks: the rate, and the ratios of the loss (6.2).
10. In which scores the two scorers must agree, and that they must agree to 0.000001 (6.2).
11. The looks are made after both trainings, from kept weights (6.3).
12. The loss on the fixed windows at the end of rehearsal run A is held against its look (6.4).
13. The sentence for a base between the stop and the prototypes, and the fixed sentences of 7.1
    and 7.2.
14. What else stops the step (7.4).
15. The watcher's log (9.1, 10.3).
16. The bound of 600 MB (10.4).
