# Running log of the audit of the OCTA evaluation harness

Auditor's log: each entry is a hypothesis under test (H), the experiment that tests it (E)
and the outcome (O). Times are the machine's clock on 2026-12-03. Scripts are in this
folder (`eval/check/`), their outputs in `eval/check/out/`.

## Where things stand (written last, 03:27)

Verdict: READY WITH CAVEATS. The mechanics of the harness hold; four things have to be put right
or kept in mind before a simulator is judged by its numbers.

What holds (each tested, entries below):
- Reproduction: four runs trained again from scratch with the colleague's code give the stored
  records bit for bit (E1); all eight filter rows come out of their stored parameters exactly
  (E2) and the search on training images gives those parameters again (E12); the saved weights
  give the stored scores (E10); results.json is the records, value for value (E8); the two
  Giarratano rows come out the same from code that shares nothing with the harness (E22).
- Leakage: no test image, and no other slab of a test subject, is trained on or used for a
  threshold, a filter parameter, the number of steps or the augmentation (E3, E4, E12, E18);
  the few-label draws come from the training parts only; pre-training uses no real label.
- Scores: 93 hand-made checks and an independent implementation find no error (E2); the
  "ROSE-code Dice" is the public ROSE code's score (read today).
- Labels: every label kind is what the protocol says, the loaders return it unchanged, the
  calibre cuts of the synthetic labels are the earlier simulator's (E5).
- The command for a simulated set works as described on a set made from the description (E7).

Faults found:
1. The filter rows are not the best the filters do on the training images: the search fixes the
   smallest component last (E13, E14). The floor "best filter" is 0.813 on OCTA-500 (tables:
   0.800) and 0.735 on ROSE-1 superficial (0.723); the earlier simulator is then 2 to 3 points
   below the filter on OCTA-500 with both networks, not "level with it" (E21). NOT corrected:
   it changes rows of the tables, which is the builder's to do.
2. `--check-only` let faulty sets through, one silently (labels written as 0 and 1 are read as
   empty); a one-bit label could crash the interpreter; the tag "scratch" collided with the
   from-scratch records; `check_protocol.py --data` failed for every newly evaluated set (E6,
   E7). CORRECTED, five small changes, listed at 02:33, verified at 02:33, 02:47 and 03:17.
3. No null row and no development split: random curves score 0.714 on Giarratano and 0.606 on
   ROSE-1 superficial (earlier simulator 0.846 and 0.671), so only OCTA-500 (0.388 against 0.785)
   and the few-label test on Giarratano separate a simulator from nothing (E7, E23); and every
   simulated set is scored on the test images, which a choice among many sets wears out, while
   the real training side gives the same picture (E16).
4. The simulated-only rows are one training of 2,000 steps: another seed moves them by 0.002 to
   0.005 Dice, three times the steps by +1.2 points (OCTA-500) and -0.4 (Giarratano) (E11).

Smaller: identifiers 10333 and 10388 of the OCTA-500 copy are one image with two labels (Dice
0.952 between them; both training eyes); the 2.3 px of the stroke label was measured on all 200
labels (the training labels alone give the same); one sentence on the deep-complex label is
loosely worded; the Giarratano split is by scan because the files do not name subjects (the
colleague is right about the task text).

Scripts: `eval/check/*.py`, `*.sh`. Outputs and logs: `eval/check/out/`. The colleague's files
as found: `eval/check/out/code_before_fix/`.

## 01:33 Start

- Task: assume the harness under `eval/` has faults and find them: leakage, metrics, label
  handling, reproduction of two runs, comparison with published values, usability of the
  command for a simulated set. Verdict at the end.
- Machine: 4 cores, load 5.7 to 7.5 from other jobs, 12 GB free. At most two threads, one
  training process at a time.
- Order of work: read prior_work_verified.md, protocol.md and all code; then tests of the
  metrics (cheap, independent), leakage (code reading plus checks on the stored splits and
  records), labels, the simulated-set command, and the two reproductions (the slow part,
  started early in the background).

## 01:36 Reading done; reproduction queue started

Read: prior_work_verified.md, protocol.md, README.md and every module of `eval/code/` that a run
passes through (paths, datasets, metrics, train, models, filters, experiments, run_all, simset,
evaluate_simulated, prepare_kreitner, report, selftest, the pilot scripts).

First observations from reading (each becomes a test below):

- Records `sup__giarratano__unet__s0` (21:50) and `sup__rose1_svc__unet__s0` (22:00) were written
  BEFORE the last change to `train.py` (22:02); they carry no `threads` field. H1: the present code
  still produces these rows.
- `prepare_kreitner.py --strokes` draws strokes 2.3 px wide; that number was measured on all 200
  OCTA-500 labels, the 50 test eyes among them (prior_work_verified.md, row 24). H2: a number from
  test labels entered the label of the 'kreitnerstroke' row.
- `evaluate_simulated.py --tag scratch` would collide with the from-scratch records
  (`few__..__scratch`). H3: the pre-trained column would then silently show from-scratch runs.
- `simset.check` compares image and label size for the first identifier only, and does not test
  the stated minimum of 96 px. H4: a faulty set gets through `--check-only`.
- `datasets.py` splits Giarratano by scan (1-21 / 22-30 / 31-55); the inventory indeed says the
  files do not map to participants. H5: no pixel content is shared across the cut.

E1 (running, background, one process): `check/repro_their_code.py` runs the colleague's functions
`supervised` and `simulated` again from scratch with the stored seed and the stored thread count,
writing into `check/out/repro_runs/` (nothing under `eval/runs`): sup giarratano unet (2 threads),
sim kreitner giarratano unet (1), sup octa500_3m unet (1), sim kreitner octa500_3m unet (1).
Log: `check/out/repro_queue.log`.

## 01:44 Metrics (task 2)

H: a score of `code/metrics.py` gives a wrong value on a case whose answer is known, or differs
from an independent implementation.

E2: `check/check_metrics.py` (log: `check/out/check_metrics_real.log`).
- 93 hand-made checks with answers worked out by hand: one-pixel lines shifted by 0 to 5 px;
  3 px strokes shifted by 1 to 3 px; a tree with a missing branch and with an extra branch; a
  vessel drawn 7 px wide against a 3 px label; empty prediction, empty label, both empty; pixels
  outside the valid mask; a label that covers a zone only; precision against recall; mean and SD.
- An implementation of my own that shares no code with the harness (own Dice, own Zhang-Suen
  thinning, k-d tree instead of distance transforms, own hull test, own ROSE-code count), on 60
  random drawings and on the filter predictions for all test images of the four sets.

O:
- Every hand-made case gives the known answer. My first run reported four failures; all four were
  my answers, not the harness: scikit-image's skeleton of a 3 x 80 bar has one end pixel off the
  middle row (so clDice of a bar shifted by one pixel is 0.9936, not 1), thinning removes the four
  corner pixels of a square ring, and my inner line ended exactly 3 px from the ring. Cases
  corrected, then all pass.
- Given the same skeleton, the harness and my implementation agree to 0 in every score on all 60
  random cases (the zone scores differ by up to 0.015 because the harness takes the hull of the
  pixel squares and I took the hull of the pixel centres: a matter of definition).
- With my own thinning instead of scikit-image's the centre-line scores move: on the real test
  images the means differ by at most 0.009 in cl-F1@3, 0.008 in clDice, 0.021 in cl-rec@3 (largest
  single image 0.04). So a clDice or cl-F1 of this harness is comparable between its own rows, and
  with a published clDice only to about 0.01 (another skeleton routine).
- By-product: all eight filter rows are reproduced exactly (difference 0) from their stored
  parameters; the stored per-image scores are what the present code gives.
- Not verified: that `dice_rose_tolerance` is what the public ROSE code computes. That code is not
  on this machine; the function does what the protocol's sentence says (checked by hand: a line
  shifted by one pixel scores 2/3, a prediction 7 px wide on a line scores 0.6).

## 01:46 First reproduction; leakage, part 1 (task 1)

O (E1, first run): `sup__giarratano__unet__s0` run again from scratch with the present code, seed 0
and two threads gives the stored record bit for bit: all 25 per-image Dice values identical,
threshold 0.55, the same first and last loss (442 s of training under load 7). H1 holds for this
record: the change to `train.py` at 22:02 did not change what the code computes.

E3: `check/check_leakage.py records` (log `check/out/check_leakage_records.log`).
O: split tables disjoint; the OCTA-500 test part is 10451-10500; all 60 few-label draws lie in the
training parts and are what `splits.json` lists; every one of the 164 records scored exactly the
test part (the 12 learning-rate pilots the validation part), trained on what its row says
(supervised: training part, threshold on the validation part; simulated: 450 simulated images,
threshold on 50 simulated images; few labels: the k drawn images for both), the 60 pairs scratch /
pre-trained use the same images and steps. The seven saved weight files all belong to
simulated-only runs; no weight file lies under `restricted/`.

E4: `check/check_leakage.py content` (log `check/out/check_leakage_content.log`): identical pixels
or the same eye on both sides of a split, with code of my own.
O:
- Giarratano: 34 pairs of files share a whole line of 91 pixels (the colleague's count), no pair
  shares a run of 24 pixels anywhere else, and no linked pair straddles a cut. The links give 21
  groups; the harness's table has 19 because it puts 10, 11 and 12 together on weaker evidence
  (all three are training files, so nothing hangs on it). At the cuts: [17-21] | [22-26] and
  [30] | [31-33]. No sign of the same tissue on both sides (largest correlation over all shifts
  0.55, between foveal tiles of different scans, which all show the dark avascular zone; a file
  against its own shifted, noisy copy gives 0.96). H5 holds. Subjects cannot be told from the files.
- ROSE-1: no test image resembles any training image of its own or another slab (largest 0.22;
  the same subject in SVC and SVC_DVC gives 0.88 to 0.93, in DVC and SVC_DVC 0.28 to 0.55), and the
  same file number is the same subject in the three slabs, as the protocol says.
- OCTA-500 copy: 200 identifiers, each once, the copy's own folders are the harness's parts. No
  test eye is a second recording of a training eye (labels: largest correlation over all shifts
  0.37; images 0.51 at the top of a distribution with median 0.34; an eye against its shifted
  copy 0.98). My first limit of 0.3 raised a false alarm here; corrected in the script.
- NEW: identifiers 10333 and 10388 of the OCTA-500 copy are the SAME image, byte for byte, with
  two different labels (Dice between the two labels 0.952). Both are training eyes, so it is no
  leak; but the training part holds 139 distinct eyes, not 140, and the pair is the only
  measurement there is of how well this label repeats: 0.952 on one image. The protocol (9.1) says
  no such number exists. Whether the official files have the duplicate too cannot be told here.

## 01:53 Second reproduction; labels (task 3)

O (E1, second run): `sim__kreitner__giarratano__unet__s0` (2,000 steps on the earlier simulator's
images, one thread) is also reproduced bit for bit: 25 identical per-image values, Dice 0.8465.

H: a label does not mean what the protocol says (strokes, centre lines, unions; pixel size), or
the calibre cut of the synthetic labels is not the earlier simulator's.

E5: `check/check_labels.py real` and `kreitner` (logs `check/out/check_labels_real.log`,
`check_labels_kreitner.log`): the label files read with PIL only, the loaders' samples compared
with the files, the converted synthetic labels compared with a rasteriser of my own (numpy
distances to the graph edges, no drawing library).

O, real sets:
- Giarratano: 55 one-bit masks of 91 x 91, fraction 0.4030 +- 0.1069 (prior work: 0.403 +- 0.107);
  training part 0.434, test part 0.389, as the protocol says. 91 px at 3 mm / 304 = 0.898 mm.
- ROSE-1 superficial: `gt` is exactly `thick_gt | thin_gt` in 39 of 39; `thin_gt` is one pixel
  wide (thinning removes 0.01 % of it) and half of it lies inside `thick_gt` (49 to 51 %; protocol:
  48 %). Deep: one-pixel lines, 225 to 1,582 pixels per image, mean 828, 0.9 % of the image;
  the central 90 % of them lie 24 to 74 px from the image centre (the protocol's "90 % between 26
  and 65 px" is narrower than what I measure; to be recounted).
- The loaders return exactly the stated label for every sample of every part (superficial:
  target `gt`, centre `thin_gt`; deep: centre `gt`, target `gt` grown by one pixel in the
  8-neighbourhood; test parts from the test folders). The icon: the same 360 pixels in all 39
  images of each slab, all inside the masked box.
- OCTA-500: labels are 0 / 255, fraction 0.0657 (train) and 0.0675 (test). Stroke width as area
  over skeleton pixels: 2.735 px on the 140 training labels, 2.730 px on all 200. H2 (the stroke
  width of the 'kreitnerstroke' label came from a measurement that included the test labels) is
  true in form and without effect: the training labels alone give the same number.

O, the earlier simulator's set:
- Its documentation (README, configs/README.md, config_ves_seg-S*.yml): `min_radius: [0, 0.0033]`
  for OCTA-500, `[0, 0.0015]` for ROSE-1, `[0, 0]` for Giarratano; the first number is for the
  image (all vessels), the second for the label; edges below it are left out. The graphs' radii are
  in units of the 3 mm field (smallest 2.50 um), so the cuts are 9.9 um and 4.5 um: what
  `prepare_kreitner.py` uses. The documentation also prescribes random crops for Giarratano (the
  harness trains on 88 px windows: done) and, in the configs, training at 1216 px, a label cut
  at 0.1 of an anti-aliased drawing and removal of objects under 160 px: not done, and said so in
  the protocol.
- 12 graphs: 'large' has Dice 0.974 and 'thick' 0.954 with my raster of the same cut; 'all' is
  exactly "at least 7/16 of the shipped label" in 12 of 12; 'thin' lies within one pixel of the
  edges above 4.5 um (99.6 %). Rows are the first coordinate, columns the second (0.969 against
  0.456 for the next best orientation); image and label are registered (correlation peak at zero
  shift). Label fractions 0.415, 0.091, 0.227, 0.382: the protocol's.
- Stroke variant: fraction 0.0665, width by the same estimator 2.54 px against 2.73 px in the real
  training labels, 9 % more centre line (0.0262 against 0.0240 px per px).

Side finding (matters for task 6): Pillow 13 hands a one-bit PNG to numpy as a bool array whose
bytes are 0 and 255; scikit-image's `skeletonize` crashes on it (segmentation fault in my script).
The harness's real-data loader is safe (it compares with 0.5 first). `simset._mask` passes such
an array on with `astype(bool)`; to be tested with a one-bit label in the fake set.

## 01:58 Third reproduction; the command for a simulated set, part 1 (task 6)

O (E1, third run): `sup__octa500_3m__unet__s0` (2,000 steps on the 140 training eyes, one thread)
reproduced bit for bit: 50 identical per-image values, Dice 0.9063, threshold 0.3.

H4: a faulty set gets through `--check-only`; and the description of the layout is enough to
build a set that the command accepts.

E6: `check/make_fake_set.py` writes a set from the description alone (12 images of 128 x 128 px,
random bright curves, the four label folders, meta.json) and 16 variants with one thing changed
each. `check/run_check_only.sh` runs the protocol's command with `--check-only` on each
(log `check/out/check_only.log`); `check/check_simset_behaviour.py` then reads each variant with
the harness's reader and draws training batches with its sampler (log
`check/out/check_simset_behaviour.log`), so that I see what a run would do without 2,000 steps.

O:
- The set made from the description is accepted at first try; the four tests are listed with
  their label policy; slab and device that differ are warned about; a set with `labels/all` only
  gets three "skipped" lines; 10.2 um per pixel is used as it is, 4.9 um is announced as resampled;
  16-bit and RGB images are read correctly (same mean grey as the 8-bit set).
- Refused with a clear last line (after a Python traceback): a missing meta key, an unknown
  device, a label file missing for one image, a label of another size for the FIRST image, a
  folder without meta.json.
- Passed by `--check-only` although faulty (H4 holds):
  1. 8-bit labels with values 0 and 1 (what `cv2.imwrite(mask.astype(uint8))` gives): every label is
     read as empty, label fraction 0.0000, no warning anywhere; the threshold choice then reports a
     score of 1.000 (empty against empty). A run would train 2,000 steps on nothing and report it.
  2. images of 80 x 80 px, below the stated minimum of 96: stops at the first training step
     ("image 80 x 80 is smaller than the window 88"), not at the check.
  3. a label of another size for a LATER image: only the first is compared; the run stops in the
     middle of training with "all input arrays must have the same shape".
  4. a set of one image: the training part is empty; stops with "high <= 0".
  5. 4.9 um per pixel with 128 px images: announced as resampled, then stops because 64 px is
     smaller than the window. (A label file without an image is ignored: harmless.)
- One-bit PNG labels (what PIL writes for a bool array, and what the Giarratano labels are):
  read with the right fraction and usable in training and in the threshold choice. But
  `simset._mask` hands on bool arrays with bytes 0 and 255, and `metrics.score` with such an
  array as the label kills the interpreter (segmentation fault, return code -11; shown in a
  subprocess). The command as it stands never scores against a simulated label, so it does not
  crash today; any use of `train.evaluate` on simulated samples would.

E7 (queued behind E1): `check/run_fake_set.sh`: the protocol's command on the fake set with
`--nets unet` (four tests), then `--tests giarratano --few-labels`, then report.py,
fill_protocol.py and check_protocol.py --data, all with OCTA_EVAL_ROOT set to a copy of the
evaluation folder (`check/out/shadow_root`: the data are linked, the 164 records and the
weights copied), so the colleague's runs/, weights/ and tables stay as they are. The code that
runs is the colleague's, unchanged. Log: `check/out/fake_set_run.log`.

## 02:02 All four reproductions done (task 4); results.json; the OCTA-500 gap (task 5, part 1)

O (E1, complete; `check/out/repro_queue.log`). Four runs trained again from scratch with the
colleague's present code, the stored seed and the stored thread count, compared per test image:

| run | stored | again | per-image values |
|---|---|---|---|
| sup__giarratano__unet__s0 (1,000 steps, 2 threads) | Dice 0.898726, thr 0.55 | 0.898726, 0.55 | 25 of 25 identical |
| sim__kreitner__giarratano__unet__s0 (2,000 steps, 1 thread) | 0.846500, thr 0.5 | 0.846500, 0.5 | 25 of 25 identical |
| sup__octa500_3m__unet__s0 (2,000 steps, 1 thread) | 0.906345, thr 0.3 | 0.906345, 0.3 | 50 of 50 identical |
| sim__kreitner__octa500_3m__unet__s0 (2,000 steps, 1 thread) | 0.784503, thr 0.55 | 0.784503, 0.55 | 50 of 50 identical |

So the tables can be made again from the code as it stands, to the last digit, when the thread
count is the stored one. (The first of the four was made before the last change to train.py;
it is reproduced all the same.)

E8: `check/check_results.py`: every mean, SD and count of results.json recomputed from the
per-image values of the records with lines of my own (2,014 values), the few-label gains and the
paired differences made again, and the 43 rows of the builder's summary compared.
O: 0 differences; the 43 summary rows are the rows of results.json.

E9: the protocol's own measurement of the Giarratano rater against themselves (34 shared lines)
made again with my code. O: Dice 0.851, kappa 0.724, 3,094 pixels; test side 0.856: confirmed.
Two hand-typed data facts recounted: "48 % of thin_gt inside thick_gt" is the pooled share
(0.475; the mean of the per-image shares is 0.505): fine. "90 % of [the deep-complex label]
between 26 and 65 pixels from the centre" is the mean of the per-image 5th and 95th percentiles;
pooled over the 39 images 82 % lie in that range (central 90 %: 24 to 73 px). A loose sentence,
of no consequence.

H: the distance between the earlier simulator's OCTA-500 row here (0.785) and its authors'
value (0.866 with the GAN, 0.841 without) comes from the threshold, from their post-processing
or from their scoring at 1216 px.
E10: `check/explain_octa500_sim.py`, with the saved weights and no training
(`check/out/explain_octa500_sim.log`). The saved weights give the stored Dice again (0.7845 and,
for the stroke label, 0.8302).
O: none of the three. The best threshold on the test eyes themselves would give 0.798 (+1.4
points; a diagnosis, not a row). Removing components under 10 px (their 160 px at 1216): +0.0002.
Scoring at 1216 px with interpolated probabilities and label: -0.0002. What the network does
wrong is not only width (0.083 predicted against 0.068 labelled): it finds 82 % of the labelled
centre line and 9 % of its own centre line lies outside the label. With the stroke label the
predicted fraction is right (0.061) and the centre-line recall is 84 %. Still open: training
length and seed (E11, queued), network size and training at four times the resolution (cannot
be run here).

E11 (queued behind E7, `check/run_extra_queue.sh`): the simulated-only U-Net rows on OCTA-500
and Giarratano with seeds 1 and 2 (2,000 steps) and with 6,000 steps (seed 0). H: (a) a second
training moves such a row by about 0.01 Dice, as the protocol estimates from one pair of runs on
another set; (b) 2,000 steps are enough, which the protocol says was not checked.

## 02:12 Filters: the search again, and a fault in it (tasks 1 and 5)

E12: `check/check_leakage.py filters`: the harness's own search run again on the training parts
for six of the eight filter rows (not the two of the deep complex, 5 minutes each).
O: the same parameters, cut and smallest size as stored, the same training score and the same
test Dice in all six. The filter parameters come from training images.

H: the vesselness rows are above the published Frangi values (Giarratano 0.868 against 0.769 in
Kreitner 2024; ROSE-1 superficial 0.723 against 0.670) because the harness searches the scales.
E13: `check/explain_filters.py`: the harness's filter with the usual defaults (scales 1, 2, 3 px,
beta 0.5, c at half the largest Hessian norm), only the cut and the smallest component from the
training images.
O: Giarratano 0.765 with the defaults: the published 0.769 is explained by fixed scales (the
search picks 0.5 and 1 px, which suit capillaries 1.6 px wide). But on ROSE-1 superficial the
defaults give 0.735 and on OCTA-500 0.798: MORE than the harness's rows (0.723, 0.794), although
the defaults are one point of the harness's own grid.

That is a fault of the search (`filters._search`): it takes parameters and cut by the training
score WITHOUT removal of small components and tries the smallest component only afterwards, for
that one combination. A combination that gains more from the removal is never seen.
E14: `check/filters_joint_search.py`: the harness's grid, maps, training images and score, but
every combination of parameters, cut and smallest component compared (`check/out/
filters_joint_search.json`).
O (test Dice, harness row -> joint search; chosen on training images in both):

| set | filter | training Dice | test Dice | test images on which the joint search is better |
|---|---|---|---|---|
| Giarratano | adaptive threshold | 0.8598 -> 0.8598 | 0.8403 -> 0.8403 | same parameters |
| Giarratano | vesselness | 0.8659 -> 0.8673 | 0.8684 -> 0.8674 | 9 of 25 |
| ROSE-1 superficial | adaptive threshold | 0.7094 -> 0.7132 | 0.7029 -> 0.7100 | 8 of 9 |
| ROSE-1 superficial | vesselness | 0.7375 -> 0.7440 | 0.7227 -> 0.7346 | 9 of 9 |
| OCTA-500 | adaptive threshold | 0.7942 -> 0.8142 | 0.8003 -> 0.8133 | 39 of 50 |

The floor "best filter" is therefore too low by 1.2 points on ROSE-1 superficial and by at least
1.3 on OCTA-500, and on both the joint search ends at the largest smallest-component size of the
grid (40 px, 20 px), so the grid is too short as well. Next: the same search with sizes up to
320 px (E15), and vesselness on OCTA-500 (running).

Also settled: the public ROSE code (github.com/iMED-Lab/OCTA-Net-OCTA-Vessel-Segmentation-Network,
`evaluation/utils.py`, fetched and read as text into `check/out/rose_code_fetched/`, nothing
run): for the deep complex it dilates the label with OpenCV's 3 x 3 "ellipse", which is the
cross, counts predicted pixels inside as true and outside as false positives and undetected label
pixels as false negatives; for the superficial complex the kernel is 1 x 1, plain Dice against
`gt`. `metrics.dice_rose_tolerance` is that score. (It scores all pixels; the harness leaves out
the icon, 0.48 % of the image.)

By-product of E7 (first two rows of the fake set, still running): a U-Net trained on 11 images
of random bright curves on noise scores Dice 0.714 on Giarratano and 0.606 on ROSE-1 superficial
(cl-F1@3 0.842, above the earlier simulator's 0.838 and the all-label network's 0.824) without a
real label. The tables have no such row; without it nobody can tell how much of the earlier
simulator's 0.846 and 0.671 is anatomy.

## 02:17 Filters on OCTA-500; a development split; the fix for the layout check, tried on a copy

O (E14, continued): OCTA-500 vesselness, joint search: training Dice 0.7901 -> 0.8104, test Dice
0.7939 -> 0.8105 (better on 39 of 50 eyes). With the adaptive threshold (0.8003 -> 0.8133) the
floor "best filter" on OCTA-500 is 0.813, not 0.800. The earlier simulator's rows (0.785 U-Net,
0.795 full-resolution network) are then 2 to 3 points below the filter with both networks, not
"level with it"; the stroke-label row (0.830) stays above. E15 (running): the same with smallest
components up to 320 px (`AUDIT_WIDE_MIN_SIZES=1`, `check/out/filters_joint_search_wide.json`).

H: the test parts will wear out. The command for a simulated set scores on the test images every
time; a simulator that is improved by looking at those numbers is fitted to 25 regions, 9 images
and 50 eyes. The label-free networks never see a real label, so the real training and validation
parts could serve while a simulator is developed.
E16: `check/dev_split_proxy.py`: the saved networks of the earlier simulator scored on the real
training and validation parts (no training; `check/out/dev_split_proxy.log`).
O: the training side gives the same picture as the test side, on more images:

| set, network, label | training and validation part | test part (stored) |
|---|---|---|
| Giarratano, U-Net | 0.837 (n = 30) | 0.846 (n = 25) |
| Giarratano, full-resolution net | 0.838 | 0.848 |
| OCTA-500, U-Net | 0.788 (n = 150) | 0.785 (n = 50) |
| OCTA-500, full-resolution net | 0.798 | 0.795 |
| OCTA-500, U-Net, stroke label | 0.831 | 0.830 |
| ROSE-1 superficial, U-Net | 0.687 (n = 30) | 0.671 (n = 9) |

A development mode that scores there, with the test parts kept for the final comparison, costs
nothing and is not in the command. (For few labels the training part is used up; there the
validation part would have to serve.)

E17: the fixes for the faults of E6, tried on a COPY of the code (`check/out/code_fixed_trial/`)
before the colleague's files are touched: `simset.check` compares the size of every label with
its image, refuses images under 96 px, sets of one image and a first label whose largest value
is between 1 and 127; `simset._mask` returns clean booleans for one-bit labels;
`evaluate_simulated.py` refuses the tag "scratch" and a set whose images are smaller than the
training window after resampling.
O: the colleague's self-test passes on the copy (my first version of the last check sat in
`simset.load` and broke the self-test's own resampling case, a toy set of 48 px after resampling;
moved to the command). The five faulty variants are refused with a sentence that names the fault;
the valid variants, the one-bit labels and both sets of the earlier simulator pass; scoring
against a one-bit label no longer crashes; the check of 500 images takes 0.22 s instead of 0.02 s.
To be applied to the colleague's files once the fake-set run (E7), which must see the code as
found, has finished.

## 02:18 The fake set through the command, first half (task 6); published values (task 5)

O (E7, first command: `--set .../fake_ok --tag auditfake --nets unet`): exit status 0 after 17
minutes (four runs of 2,000 steps, one thread, load 6). It validated the set, trained on the 11
fake images with the label of each test's policy, took the threshold from the twelfth, scored the
real test images and printed the set beside the stored baselines, its rows marked with a star.
The fake set's rows, U-Net, no real label (earlier simulator in brackets):

| test | Dice | clDice | cl-F1@3 | predicted / labelled fraction |
|---|---|---|---|---|
| Giarratano | 0.714 (0.846) | 0.749 (0.879) | 0.953 (0.991) | 0.237 / 0.389 |
| ROSE-1 superficial | 0.606 (0.671) | 0.522 (0.589) | 0.842 (0.838) | 0.153 / 0.185 |
| ROSE-1 deep | 0.111 (0.121) | 0.129 (0.131) | 0.150 (0.155) | 0.415 / 0.033 |
| OCTA-500 | 0.388 (0.785) | 0.430 (0.862) | 0.492 (0.905) | 0.033 / 0.068 |

Reading: random curves are a null simulator. OCTA-500 separates it from the earlier simulator by
40 Dice points, Giarratano by 13, ROSE-1 superficial by 6.5 (and not at all in cl-F1@3), ROSE-1
deep by 1. The tests differ a great deal in how much they can say about a simulator, and the
tables carry no null row to show it. Small things: the printed comparison repeats Dice twice where
Dice is the primary score, and for the deep complex it does not print the scores the protocol
says to read (cl-rec@3, in-zone); they appear after report.py.

Published values against the harness's rows (prior_work_verified.md, rows 10 to 15; a difference
of more than three Dice points is marked and explained):

| set | row here | published | difference | explanation |
|---|---|---|---|---|
| OCTA-500, all labels | U-Net 0.906, full-res 0.909 | U-Net 0.9102 (LSENet), 0.9204 (data set's paper, several projections in), 0.9068 (SAM-OCTA), 0.8835 (Ning); 0.9115 full-res (Ning); nnU-Net 5-fold 0.912 | -1.4 to +2.3 | within three points |
| OCTA-500, filters | 0.800, 0.794 (0.813, 0.811 with the joint search of E14) | Frangi 0.807, OOF 0.734 (Kreitner, 5-fold) | -1.3 to +0.6 | within three points |
| OCTA-500, earlier simulator only | 0.785, 0.795; stroke label 0.830 | 0.866 with the GAN (the public images), 0.841 without | **-7 to -8** | label policy 4.6 points (stroke label, colleague's run); not threshold, post-processing or scoring resolution (E10: +1.4 at best, +0.0, -0.0); rest (network at four times the resolution, 30 epochs, five folds over all 200 eyes) untraced; seed and steps: E11 |
| Giarratano, all labels | 0.899, 0.904 | U-Net 0.89 (data set's paper, 25 test regions); nnU-Net 5-fold 0.907 | -0.8 to +1.4 | within three points |
| Giarratano, filters | adaptive 0.840, vesselness 0.868 | adaptive threshold 0.86, OOF 0.86 (data set's paper); Frangi 0.769, OOF 0.812 (Kreitner) | -2.0; **+9.9** against Kreitner's Frangi | scales: with fixed scales of 1 to 3 px this filter gives 0.765 (E13); the search picks 0.5 and 1 px |
| Giarratano, earlier simulator only | 0.846, 0.848 | 0.842 (GAN), 0.845 | +0.1 to +0.6 | within three points. clDice 0.879 against 0.929 to 0.936: not comparable, theirs is taken at four times the resolution with another skeleton |
| ROSE-1 superficial, all labels | 0.778 | U-Net 0.7116, OCTA-Net 0.7697 (ROSE paper); 0.7903 (Galdran, 68 k parameters); nnU-Net 5-fold 0.717 (Kreitner) | **+6.7** and **+6.1** against the two U-Nets; +0.9 and -1.2 against the others | the row lies inside the published range for this label and split (0.71 to 0.79); the public ROSE code scores plain Dice against `gt` as the harness does (read today); what held the ROSE paper's own U-Net 6 points under its OCTA-Net cannot be told from here; Kreitner's value is five folds at 1216 px |
| ROSE-1 superficial, LSENet "official split" | 0.778 | 0.8675 to 0.8822 | **-9 to -10** | another label: against `thick_gt` alone the same U-Net gives 0.866 (colleague's extra run) |
| ROSE-1 superficial, filters | 0.703, 0.723 (0.710, 0.735 joint) | Frangi 0.670, OOF 0.594 (Kreitner); COSFIRE 0.7517 (ROSE paper) | **+3.3 to +6.5** against Frangi; -1.7 to -4.9 against COSFIRE | tuning of scales and smallest component on training images (Kreitner tuned threshold and object size); COSFIRE is another filter, not run here |
| ROSE-1 superficial, earlier simulator only | 0.671 | 0.670 (GAN), 0.650 | +0.1, +2.1 | within three points |
| ROSE-1 deep, all labels, ROSE-code Dice | 0.465 planned; 0.639 (3,000 steps), 0.674 (pre-trained) | 0.6605 U-Net, 0.7074 OCTA-Net, 0.7082 Galdran | **-20 to -24** planned; -2 to -7 for the extra runs | the planned run is under-trained (colleague's finding; the score is the public code's, confirmed today) |
| ROSE-1 deep, filters, ROSE-code Dice | 0.208, 0.234 | COSFIRE 0.2405 | -0.6, **-3.3** | another filter |

## 02:25 Was anything changed after test scores had been seen? (task 1)

H: between the first start of the queue (21:28, scored on test images) and the rows of the tables
the training (augmentation, loss, optimiser) or a score was changed, which the protocol does not
say (it names the threshold rule and the filter grids).
E18: the records of the first start in `runs_superseded/` against the records of the tables.
O:
- Training: the first and the last loss of the two U-Nets that were trained in both starts with
  the same thread count are identical to six digits (Giarratano 1.124162 / 0.386150; ROSE-1
  superficial 1.212298 / 0.492446), and my runs of today give the same again. Nothing in the
  training changed after the first test scores; the rows differ by the threshold only (0.6 ->
  0.55, 0.6 -> 0.5), as the protocol says.
- Scores: the five filter rows whose parameters are the same in both starts have identical values
  in every score the two records share; the change to metrics.py at 21:39 only added the scores
  with one pixel of tolerance.
- Filters: the first start had HIGHER training scores than the rows of the tables on two rows
  (Giarratano vesselness 0.8673 against 0.8659; OCTA-500 adaptive threshold 0.7983 against
  0.7942), with parameters that the joint search of E14 finds again. So the change of 21:40 made
  the search worse on the training images, in the way E14 describes; the test rows moved by at
  most 0.004, in both directions, as the protocol says. No sign of a choice by test score.

O (E15, wide grid of the smallest component, up to 320 px): no gain over the joint search with
the harness's sizes (OCTA-500 unchanged; ROSE-1 superficial adaptive threshold 0.7073 against
0.7100). The grid's length is not the fault; the order of the search is.

## 02:33 The fake set through the command, second half; the fixes applied (task 6)

O (E7, complete; `check/out/fake_set_run.log`):
- `--tests giarratano --nets unet --few-labels`: exit status 0 after 11 minutes; the stored
  from-scratch runs were found and not repeated, 15 runs were trained further from the fake set's
  network on exactly their draws, and the difference to scratch was printed per k: -0.003,
  -0.011, -0.014, -0.020, -0.009 Dice (k = 1, 2, 5, 10, 20; earlier simulator: +0.049, +0.038,
  +0.022, -0.004, -0.004). The few-label test tells the null set from the earlier simulator:
  pre-training on random curves costs one to two points, at every k.
- `report.py` and `fill_protocol.py` ran; results.md carries the new set's rows in every table,
  correctly named, and the protocol's sentences about the earlier simulator are unchanged (only
  the timing table and the time total moved).
- `check_protocol.py --data`, the last step of the described sequence, FAILED: 100 checks passed,
  2 failed, exit status 1. Both failures are the check's own: "three draws for each k and every k
  up to 20 for every set" counts ten few-label rows per test and found fifteen; "the saved
  weights all come from the earlier simulator's sets" looks at file names. Both fail for every
  simulated set that is evaluated after the baselines, so the described sequence always ended in
  a failure that says nothing about the set.

Verdict on task 6 as found: the command is usable as described for a set made as described
(first try, all four tests, few labels, tables); `--check-only` let five kinds of faulty set
through, one of them silently (labels written as 0 and 1); the last of the three follow-up
commands failed for any new set.

Corrections made to the colleague's files (copies of the files as found:
`check/out/code_before_fix/`); each fault was demonstrated first (E6, E7, H3):

1. `code/simset.py`, `check()`: refuses a set of fewer than two images; reads the size of EVERY
   image and label from the file headers (was: the first only) and refuses an image under 96 px
   (`MIN_SIDE`) and a label of another size than its image; refuses a first label that is not
   one-bit and whose largest value lies between 1 and 127; returns the smallest image side as
   `min_side`. Docstring says what is refused.
2. `code/simset.py`, `_mask()`: `a != 0` instead of `a.astype(bool)` for one-bit labels, so that
   the bool array has bytes 0 and 1 (with 0 and 255, `metrics.score` crashed the interpreter).
3. `code/evaluate_simulated.py`: `--tag scratch` is refused (it made the few-label step return the
   stored from-scratch records as if they were the set's: shown with one call, no training); a
   set whose images are smaller than the training window of a test after resampling is refused
   before training.
4. `code/check_protocol.py`: the draws check counts the rows the protocol speaks of (from scratch
   and after the earlier simulator); the weights check asks that every weight file has a record
   of a run on simulated images alone (stage "simulated") instead of looking at its name.
5. `code/protocol_parts/PROBLEMS.md`, problem 10: "(the only saved weights ... come from the
   earlier simulator's images)" now reads "... come from runs on simulated images alone", which
   stays true when a set is added. `protocol.md` was written again with `fill_protocol.py`: that
   phrase is its only change (diff against the copy as found: one line).

Not changed: `filters.py` (the search fault of E14). Correcting it changes six filter rows of
results.json and the sentences that quote them; that is the builder's to do. No record, no
weight file, results.json and results.md are as they were (01:27).

E19, the checks after the corrections:
- the colleague's `selftest.py`: 38 of 38;
- `check_protocol.py --data` in the evaluation folder: 102 of 102
  (`check/out/check_protocol_after_fix_real.log`); in the copy with the fake set's 19 records:
  102 of 102 (was 100 and 2 failed; `check_protocol_after_fix_shadow.log`);
- `--check-only` on the 16 variants (`check/out/check_only_after_fix.log`; as found:
  `check_only_as_found.log`): the five faulty sets that got through are refused with a sentence
  that names the fault (image under 96 px; label eye005 of another size; label without a value
  above 127; one image; 64 px after resampling), the valid ones pass as before, both sets of the
  earlier simulator pass, `--tag scratch` is refused, a relative path works;
- the stored simulated-only run on Giarratano once more with the corrected reader: queued (E20).

## 02:36 What the filter fault does to the reading of the tables

E21: `check/filters_joint_paired.py`: the rows of the tables against the best filter when its
parameters come from the joint search (E14; chosen by training score, test images scored once),
per test image (`check/out/filters_joint_paired.log`).
O (row minus best filter, Dice; in brackets against the filter row of the tables):

| set | best filter, tables -> joint search | earlier simulator, U-Net | full-resolution net | stroke label | all labels, U-Net |
|---|---|---|---|---|---|
| Giarratano | 0.868 -> 0.867 | -0.021, better on 4 of 25 (-0.022) | -0.020 (-0.021) | | +0.031 (+0.030) |
| ROSE-1 superficial | 0.723 -> 0.735 | -0.064, better on 0 of 9 (-0.052) | | | +0.044 (+0.056) |
| OCTA-500 | 0.800 -> 0.813 | -0.029, better on 8 of 50 (-0.016, 13) | -0.019, better on 9 of 50 (-0.005, 19) | +0.017, better on 41 of 50 (+0.030, 45) | +0.093 (+0.106) |

The order of the rows does not change anywhere. What changes is one sentence of the protocol
(9.3): on OCTA-500 the full-resolution network trained on the earlier simulator's images is not
"level with" the filter but 1.9 points below it (41 of 50 eyes), and the bar for a new simulator
is 0.813 there and 0.735 on ROSE-1 superficial.

O (E11, first run): the earlier simulator's U-Net row on OCTA-500 with seed 1 instead of 0:
Dice 0.7883 (seed 0: 0.7845), clDice 0.870 (0.862), same threshold.

E22 (queued last, `check/independent_run.py`): the two Giarratano rows made again without any
of the colleague's code: own reading of the files, own split table typed from the protocol, own
U-Net (183,061 parameters, other normalisation, other up-sampling), own augmentation and
training loop, own threshold choice, own Dice and clDice. H: about the same Dice (0.899, 0.846).

## 02:47 Seeds, the last filter rows, the corrected reader against the reader as found

O (E11, seeds, 2,000 steps on the earlier simulator's set, U-Net; `check/out/extra_queue.log`):
OCTA-500 seed 1: Dice 0.7883 (seed 0: 0.7845), clDice 0.870 (0.862). Giarratano seed 1: 0.8499
(0.8465), clDice 0.886 (0.879). Both thresholds as with seed 0. So far a second training moves
these rows by 0.003 to 0.004 Dice and 0.007 to 0.008 clDice: less than the protocol's estimate of
0.01. Seed 2 and the runs of 6,000 steps follow.

O (E12, completed): the two filter rows of the deep complex searched again on training images
give the stored parameters and scores as well (8 of 8 rows now).

O (E4 again with the corrected limits, clean log `check/out/check_leakage_content.log`; the log of
the first run with its false alarm is kept as `..._first_run_false_alarm.log`): no fault. The two
labels of the image that the OCTA-500 copy holds twice correlate at 0.991 over shifts; no label
of a test eye correlates above 0.37 with a label of the training side.

E20: `check/regress_simset.py`: every sample of both sets of the earlier simulator read with
`simset.py` as found and as corrected, for all five label policies and both parts.
O: 3,000 samples, 0 differ (images, targets, centre lines, warnings). The correction cannot have
changed a stored row. (A whole run with the corrected reader is queued as well.)

Seen in passing (not part of this audit): the project's pilot (`octa/pilot/sets.md`) is making 18
prototype sets for this harness and has measured the real labels with the harness's loaders; its
table gives the training parts and, in brackets, the test parts. Choosing among 18 sets by their
rows on the test images is the wear E16 is about.

## 03:00 Training length of the simulated-only rows; simulator against simulator on the same draws

O (E11, 6,000 steps instead of 2,000, seed 0, earlier simulator's set, U-Net, OCTA-500): Dice
0.7961 (2,000 steps: 0.7845), clDice 0.872 (0.862), predicted fraction 0.082 (0.083), same
threshold, loss at the end 0.290 (0.325). Three times the steps add 1.2 Dice points, three times
what another seed moves (0.004). H(b) is refuted: 2,000 steps are not enough for the row to stand
still. It stays below the filter (0.813 with the joint search) and explains 1.2 of the 7 to 8
points to the published value. For comparing simulated sets this means: the same number of steps
for all, and a difference of a point is within what training length does.

E23: the few-label records of the fake set and of the earlier simulator paired per draw
(Giarratano; from `check/out/shadow_root/eval/runs`).
O: earlier simulator minus null set on the same draws: +0.052 +- 0.019 (k = 1), +0.049 +- 0.017
(k = 2), +0.036 +- 0.032 (k = 5), +0.017 +- 0.026 (k = 10), +0.005 +- 0.001 (k = 20). Paired
between sets the spread is 0.02 at k = 1 and 2, where each set's difference to scratch has 0.03.
The command prints only the difference to scratch; the difference between two sets on the same
draws is the sharper number and can be taken from `few_label_gains[..].gain.dice.per_draw` of
results.json.

## 03:09 E11 complete: seeds and training length of the simulated-only rows

Earlier simulator's set, U-Net, no real label (`check/out/extra_queue.log`, records in
`check/out/extra_runs/`):

| test | 2,000 steps, seeds 0 / 1 / 2 (Dice) | mean, SD over seeds | clDice, seeds 0 / 1 / 2 | 6,000 steps, seed 0 (Dice / clDice / predicted fraction) |
|---|---|---|---|---|
| OCTA-500 | 0.7845 / 0.7883 / 0.7894 | 0.787, 0.003 | 0.862 / 0.870 / 0.871 | 0.7961 / 0.872 / 0.082 (+0.012 Dice) |
| Giarratano | 0.8465 / 0.8499 / 0.8499 | 0.849, 0.002 | 0.879 / 0.886 / 0.883 | 0.8422 / 0.879 / 0.361 (-0.004 Dice) |

Outcome for the two hypotheses:
(a) A second training moves a simulated-only row by 0.002 to 0.005 Dice (SD over three seeds 0.002
to 0.003; clDice 0.003 to 0.005), thresholds unchanged. The protocol's 0.01 is on the safe side.
The stored rows (seed 0) are the lowest of the three seeds on both sets.
(b) Training length moves the row more than the seed does and not in one direction: three times
the steps add 1.2 points on OCTA-500 and take 0.4 on Giarratano, where the predicted fraction
drifts from the labelled one (0.361 against 0.389) as the network fits the simulated label
longer. 2,000 steps is a setting of the test, not a converged state: simulated sets must be
compared at the same number of steps, and a difference of about a point between two sets is
within what the number of steps does.

## 03:17 A whole run with the corrected reader; the icon of ROSE-1

O (E20, second half; `check/out/final_queue.log`): the stored simulated-only run on Giarratano
trained once more after the correction of `simset.py`: 25 of 25 per-image values identical to the
record of the tables (Dice 0.8465, threshold 0.5). Together with the 3,000 identical samples
this closes the question whether the correction touched a result: it did not.

H: the harness's ROSE-1 superficial row (0.778) is above the ROSE paper's U-Net (0.7116) because
the harness leaves the icon pixels out of the score or takes a better threshold.
E24: `check/rose_icon_effect.py`: the supervised U-Net of ROSE-1 superficial trained once more
with the colleague's code (seed 0, 1,500 steps, one thread) and scored four ways; nothing saved
but numbers (`check/out/rose_icon_effect.json`).
O: as the harness scores 0.7778 (the stored row, made with two threads: 0.7783); every pixel
scored, icon included, 0.7775; at a fixed threshold of 0.5 0.7778 (0.5 is what the validation
part chose); at the best threshold on the test images themselves 0.7799. On average 18 label
pixels and 8 predicted pixels lie in the icon box. Neither the icon nor the threshold explains
anything: 0.778 is what this network gives on `gt` however it is scored. The difference to the
ROSE paper's U-Net lies in that paper's training of its U-Net, which cannot be examined here;
the same paper's OCTA-Net (0.7697) and Galdran's small network (0.7903) bracket the row.
(By-product: one thread against two changes this row by 0.0006.)

## 03:26 The two Giarratano rows without the colleague's code; closing checks

O (E22; `check/out/independent_queue.log`, `check/out/independent_run_sup.json`, `..._sim.json`):

| row | harness | independent implementation |
|---|---|---|
| U-Net on the 21 real training regions | Dice 0.899 +- 0.011, clDice 0.925 | Dice 0.901 +- 0.009, clDice 0.928 |
| U-Net on the earlier simulator's images only | Dice 0.846 +- 0.011, clDice 0.879 | Dice 0.844 +- 0.013, clDice 0.874 |

Another network (183,061 parameters, instance normalisation, transposed convolutions), another
augmentation, optimiser and schedule, own reading of the files, own split table, own threshold
choice and own scores give the same two numbers within 0.3 points. H holds: the rows are not a
product of the harness's code.

Closing state (03:25): `eval/runs/` holds its 164 records and `eval/weights/` its 7 files, none
added or changed; outside `eval/check/` five files differ from the state found: `code/simset.py`,
`code/evaluate_simulated.py`, `code/check_protocol.py`, `code/protocol_parts/PROBLEMS.md` and
`protocol.md` (one phrase). `selftest.py`: 38 of 38. `check_protocol.py --data`: 102 of 102. No
process of the audit is left running. Nothing of ROSE was written anywhere but numbers; no
picture was made; no weights of a network that saw ROSE were saved.
