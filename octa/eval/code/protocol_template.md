# Protocol: does training on simulated OCTA images help on real, hand-labelled OCTA?

Written in the night of 2 to 3 December 2026. Code: `eval/code/` (start with `code/README.md`). Numbers: `eval/results.md`
and `eval/results.json`, made by `code/report.py` from one record per run in `eval/runs/` (test parts);
`eval/results_dev.md` and `eval/results_dev.json`, made by `code/report_dev.py` from the records in
`eval/runs_dev/` (development mode: real training and validation parts, section 9.4). Everything
below was run on this machine with the code of that folder; no number is copied from a paper unless
the sentence says so. STATUS-PLACEHOLDER

## 1. What is tested

A simulator of en face OCTA images is useful for pre-training if a network trained on its images does
well on real images that a human has labelled. Two questions are asked of every simulated set, on
four real test sets, with one command (section 6):

1. No real label. A network is trained on the simulated images alone and scored on the real test
   images. It is to be read against four things made in the same code: classical filters (a), the
   same network trained on all real training labels (b), the same network trained on the 500
   public images of the earlier simulator of Kreitner et al. 2024 (c), and the same network trained
   on a set that holds no anatomy at all, the null set (e; section 6).
2. Few real labels. A network gets k = 1, 2, 5, 10, 20 real labelled images, three draws of the k
   images each, once from scratch and once starting from the network of question 1 (d).

The baselines a, b, c, e and the from-scratch half of d need no simulator of ours and are in the tables.

The test parts answer these questions once, for a few chosen sets. While a simulator is being built
and its sets are compared and changed, question 1 is put to the real training and validation parts
instead, which a network that has seen no real label has not seen either (the development mode of
the command, section 6; its bar, section 9.4).

## 2. Data, labels and splits

All splits are fixed in `code/datasets.py` (`SPLITS`) and written out, with the few-label draws, in
`eval/splits.json`. Nothing is split at random.

| set (name in the code) | images | pixel | slab | what the label is | training / validation / test | unit that is not split |
|---|---|---|---|---|---|---|
| Giarratano (`giarratano`), CC BY 4.0 | 55 regions of 91 x 91 px cut from 3 mm scans, Optovue RTVue-XR | 9.87 um | superficial (ILM-IPL) | every visible vessel, as pixels, one rater | files 1-21 / 22-30 / 31-55 | the scan (see below) |
| ROSE-1 superficial (`rose1_svc`), restricted | 39 images of 304 x 304 px, 39 subjects, Optovue | 9.87 um | superficial complex | `gt` = wide vessels as pixels (`thick_gt`) plus hand-drawn centre lines of all labelled vessels (`thin_gt`) | train folder 01-25 / train folder 26-30 / test folder 01-09 | subject (one eye each) |
| ROSE-1 deep (`rose1_dvc`), restricted | the same subjects | 9.87 um | deep complex | hand-drawn centre lines, one pixel wide, only around the avascular zone | the same | subject |
| OCTA-500 3 mm (`octa500_3m`), provisional copy | 200 eyes of 304 x 304 px, Optovue | 9.87 um | maximum projection ILM-OPL | large vessels as strokes | 10301-10440 / 10441-10450 / 10451-10500 (the split of the data set's paper) | eye |

Loaders exist also for the ROSE-1 image of both complexes (`rose1_svc_dvc`), ROSE-2 (`rose2`),
OCTA-500 6 mm (`octa500_6m`) and the ROSE-O avascular-zone masks (`load_rose_o_faz`); none of them
was used in a run.

Giarratano: which files belong together. The task for this harness assumed that the inventory tells
how the files map to the 11 participants. It does not ("files do not map to participant, eye or
region"), and the archive holds only numbered files. What the files do reveal is the scan. The five
regions of a scan are tiles around the foveal one, and a tile shares one row or one column of pixels
with the foveal tile: the last row or column of one file is identical, value for value, to the first
row or column of another in 34 pairs (`code/inspect_giarratano_groups.py`). That joins 46 of the 55 files into 12 scans; regions 10, 11, 12
(two matching corner pixels, weak evidence), 15, 16, 27, 30, 46 and 47 have no neighbour. The numbering
runs scan by scan, with the foveal region first. The split is therefore contiguous in the file
numbers and cut between scans: 1-21 training, 22-30 validation, 31-55 test (the sizes of the authors'
30 / 25 split; which files they used is not published). No scan is on both sides. Whether the two eyes
of one participant are on both sides of a cut cannot be told from the files; with two cuts in a
numbering that most likely runs participant by participant, at most two participants can be affected.
This is weaker than a split by subject and is the best the public files allow.

ROSE-1: three facts that the loader depends on (`code/inspect_rose.py`).
(i) Every image carries the slab icon of the instrument: the same 360 pixels in all 39 images of a
slab (rows 273-296, columns 7-21). Those pixels, with a margin of one, are taken out of the loss and
out of every score (0.48 % of the image); published values include them. (ii) `gt` is exactly
`thick_gt` or `thin_gt` in all 39 superficial images; `thin_gt` is one pixel wide and holds the centre
lines of the wide vessels too (48 % of its pixels lie inside `thick_gt`). It is used as the centre
line of the label, so no skeleton has to be computed from the label. (iii) The deep-complex label is
not a label of the deep complex. It marks 225 to 1,582 pixels per image (mean 828; 0.9 % of the
image), all in a ring around the image centre: of the marked pixels of the 39 images together, 90 %
lie between 24 and 73 pixels from the centre and 82 % between 26 and 65 pixels (26 and 65 are the
means of the per-image 5th and 95th percentiles; an earlier version of this text gave them as the
range of 90 % of the pixels, which holds for the average image and not for the pixels taken
together). The label is the capillaries bordering the
avascular zone and nothing else, while the image shows capillaries everywhere. A method that finds
every deep capillary is therefore wrong by this label almost everywhere. Section 3 says how that is
handled. The same file number is the same subject in the three slabs (the superficial image
correlates 0.83 with the image of both complexes of the same number and at most 0.10 with any other),
and no test image resembles a training image (largest correlation 0.09).

OCTA-500: where the copy came from. The projection images and large-vessel labels are those inside the
public repository github.com/nhjydywd/OCTA-FRNet (commit 53e87f8 of 9 January 2024, folder
`dataset/OCTA500_3M`), found at `research/repos/octa-frnet`. The data set itself is CC BY 4.0, but its
official download needs a login and a password from the authors, so this copy is provisional. Every
OCTA-500 number is in its own table in `results.md` and its own block (`"octa500"`) in `results.json`
and can be dropped without touching the rest. About 20 % of the eyes are diseased; which, the copy
does not say.

## 3. Label kinds and scores

Every score is computed per test image and then averaged (`code/metrics.py`; checked on cases with
known answers by `code/selftest.py`).

- Dice: on pixels, against the label mask.
- clDice (Shit et al. 2021): harmonic mean of the share of the prediction's skeleton that lies in the
  label and the share of the label's centre line that lies in the prediction. No tolerance.
- cl-F1@3 with cl-prec@3 and cl-rec@3: detection of centre lines with a tolerance of three pixels in
  both directions. The skeleton of the prediction and the centre line of the label are compared:
  precision is the share of predicted centre-line pixels within three pixels of a labelled one, recall
  the share of labelled ones within three pixels of a predicted one. Widths do not enter. cl-F1@1 is
  the same with one pixel.
- Predicted fraction and labelled fraction: the share of pixels marked. Their ratio is the error a
  vessel-density measurement would make.
- The centre line of the label is the hand-drawn one where the set has it (ROSE-1), else the skeleton
  of the label mask (scikit-image `skeletonize`).

| set | the network is trained on | primary score (threshold is chosen by it) | also reported |
|---|---|---|---|
| Giarratano | the label mask | Dice | clDice, cl-F1@1, fractions; cl-F1@3 is near 1 for any dense prediction here, because in a label that marks 40 % of the pixels every pixel is within three pixels of a centre line |
| OCTA-500 3 mm | the label mask | Dice | clDice, cl-F1@3, fractions |
| ROSE-1 superficial | `gt` as it is: wide vessels as pixels, capillaries as lines one pixel wide | Dice | clDice and cl-F1@3 against `thin_gt` |
| ROSE-1 deep | the centre lines grown by one pixel (strokes three pixels wide) | cl-F1@3 | see below |

ROSE-1 deep. Because the label covers only a ring around the avascular zone, four things are reported:
cl-rec@3 (does the method find the labelled capillaries: meaningful for any method); cl-prec@3 over the
whole image (as the data set intends: everything outside the ring counts as false); cl-prec@3 and
cl-F1@3 "in zone", where only predicted centre lines inside the labelled zone are judged, the zone
being the convex hull of the labelled centre lines grown by three pixels (on average 10.6 % of the
image; it contains the avascular zone, so vessels predicted there still count as false); and the score
of the public ROSE code ("ROSE-code Dice"): the label is dilated with a 3 x 3 cross, predicted pixels
inside it are true positives, outside it false positives, undetected label pixels false negatives.
That is what the ROSE paper calls a three-pixel tolerance, and the only one of our numbers that may be
set beside its Table II. A simulated deep-slab set should be judged by cl-rec@3 and the in-zone scores.

## 4. Methods

Classical filters (`code/filters.py`), both with all parameters from a grid search on training images
(at most 30, taken evenly from the sorted list; 10 for ROSE-1 deep, where every candidate needs a
skeleton), by the primary score of the set. The search is joint: every combination of the filter's
parameters, the cut and the smallest component is compared and the best on the training images is
taken. (Until the check of the harness the smallest component was tried last, for the one combination
that was best without it; the filter rows were too low for that reason and were made again:
section 11, point 13.) "The best filter" of a set is, everywhere in this text and in the tables, the
one of the two whose search reached the higher score on the training images; no test image chooses it.

- adaptive threshold: Gaussian pre-smoothing (sigma 0 to 2 px), minus the local mean (Gaussian window,
  sigma 2 to 64 px), in units of the image's standard deviation, cut at c (-0.5 to 1.5), connected
  components below a minimal size (0 to 40 px) removed;
- multi-scale vesselness: the 2D filter of Frangi et al. 1998 for bright ridges, written with Gaussian
  derivatives; ten sets of scales between 0.5 and 5 px, beta 0.5 to 2, c as a fraction (0.125 to 0.5)
  of the largest Hessian norm, cut at t (0.005 to 0.6), small components removed.

Networks (`code/models.py`), one grey channel in, one logit per pixel out:

- `unet`: U-Net with two poolings, 16 / 32 / 64 channels, group normalisation, bilinear up-sampling;
  118,305 parameters. The main network: every experiment was run with it.
- `frnet`: no down-sampling anywhere; six residual blocks of 32 channels with dilations 1, 1, 2, 2,
  4, 1 (receptive field 47 px), group normalisation; 111,745 parameters. Three times the cost of the
  U-Net per pixel, because all its weights work at full resolution.

Training (`code/train.py`), the same for every run: windows of 96 x 96 px (88 x 88 from the 91 px
regions of Giarratano; 64 x 64 in the few-label runs), batch 4; flips and quarter turns; on the grey
values gamma (exp of U(-0.35, 0.35), half of the windows), Gaussian blur (sigma 0.3 to 0.8 px, a fifth),
additive noise (SD up to 0.08 of full scale, half), gain (exp of U(-0.25, 0.25)) and offset (U(-0.25,
0.25) SD); loss = cross-entropy + soft Dice over the valid pixels; AdamW, weight decay 1e-4, learning
rate 2e-3 (3e-4 when starting from pre-trained weights, section 7) with 5 % linear warm-up and cosine
decay to 1 %; a fixed number of steps, the last weights are used (no early stopping, no model selection). An
image is standardised to mean 0 and SD 1 with its own statistics; for Giarratano with those of the
window, because there the region is all there is. No post-processing of network outputs.

Thresholds. Every threshold comes from the training side. Filters: all parameters from training
images. Networks trained on all real labels: the probability threshold (0.05 to 0.95 in steps of 0.05)
with the best mean primary score on the validation part. Networks trained on simulated images: the
same on the last tenth of the simulated images; no real label of any kind is used before scoring.
Few labels: on the k training images themselves, since someone with k labels has no others. Where
several thresholds are within 0.002 of the best the one nearest 0.5 is taken. Test labels are used
for scoring only.

Seeds. Runs on all labels: seed 0. Runs on a simulated set: seed 0 unless the command is given
others (`--seeds`, section 6); every seed is a training and a record of its own, and a set with
several seeds stands in the tables as the mean over its seeds with the standard deviation between
them. {TEST_SEEDS} Few-label runs: seed 100 + draw; the k
images of a draw are chosen by a generator seeded with the CRC-32 of "name|k=..|draw=..", so the
draws are the same for every method and are listed in `splits.json`. The seed sets Python, NumPy and
PyTorch; windows and augmentations come from one NumPy generator. DETERMINISM-PLACEHOLDER

## 5. The earlier simulator as a baseline

Source: github.com/TUM-AIMED/OCTA-seg, commit 9cdc3137, folder `datasets/` (MIT licence): 500 images
of 304 x 304 px, their labels at 1216 x 1216 px (every simulated vessel) and the vessel graphs.
`code/prepare_kreitner.py` reads them as data (no code of that repository is run or copied) and writes
`eval/simsets/kreitner2024` in the layout of section 6. Three things about it must be known.

1. The images are the published ones after the authors' GAN, which was trained on real OCTA images
   without labels (the repository's README: a "pretrained GAN model ... trained for the OCTA-500
   dataset"; which eyes, it does not say). "No real label" holds for this baseline; "no real image"
   does not, and the 50 OCTA-500 test eyes may be among the images the GAN saw.
2. The authors cut the label by vessel radius for each test set and leave the image unchanged
   (their configs: `min_radius` 0.0033 for OCTA-500, 0.0015 for ROSE-1, 0 for Giarratano, in units of
   3 mm: radius > 9.9 um, > 4.5 um, all vessels). The same cuts are used here.
3. The authors train and predict at 1216 px. This harness works at the sampling of the real images,
   so each label had to be brought to 304 px. `all`: a pixel is vessel when at least 7/16 of it is
   covered in the shipped label. `large` and `thick`: own rasterisation of the graph (it reproduces the
   shipped all-vessel label with Dice 0.96), a pixel is vessel when at least half is covered. `thin`:
   centre lines of the vessels of radius > 4.5 um, one pixel wide.

| label of the converted set | pixel fraction | real training labels of the test set it is used for |
|---|---|---|
| `all` (Giarratano) | 0.416 | 0.434 |
| `large` (OCTA-500) | 0.091 | 0.066 |
| `thick` or `thin` (ROSE-1 superficial) | 0.227 | 0.197 |
| `thin` grown by one pixel (ROSE-1 deep) | 0.382 | 0.036 |

The 7/16 of the `all` label is the one place where a number measured on real labels entered the
synthetic baseline: it is the cover at which the simulated label marks about as many pixels as the
real training labels (the authors chose their radius cuts likewise "by manually analyzing a few
samples from each set"). With "any cover" the label would mark 64 % of the pixels, with half cover
37 %. The mismatch of the `large` label is the earlier simulator's own: at its cut the labelled length
is right, but its wide vessels are wider than the strokes of the graders (prior_work_verified.md,
row 25). For the deep complex the set has neither a deep-slab image nor a label of the ring; the row
is there to show what a wrong slab and a wrong label policy cost, not as a fair baseline.

A second converted set, `eval/simsets/kreitner2024_strokes` (`prepare_kreitner.py --strokes`), has the
same images and one label, `large`: the centre lines of the vessels of radius > 9.9 um drawn 2.3 px
wide whatever their calibre, which is how the OCTA-500 graders' strokes measure (pixel fraction
0.067; real training labels 0.066). It is this harness's label, not the authors', and its row in the
OCTA-500 table is marked 'kreitnerstroke'. The 2.3 px were measured on all 200 OCTA-500 labels, the
50 test eyes among them, which the rule of section 6 forbids for any new set. The check of the
harness measured the 140 training labels alone and found the same width (2.735 px against 2.730 px
on all 200, by its estimator: label area over skeleton length), so the row stands.

The numbers of this baseline are not a reproduction of the authors' paper: small networks at native
resolution instead of an nnU-Net at four times the resolution, other label rasterisation, no removal
of small components, one fixed split instead of five folds.

## 6. A simulated training set: folder layout and the command

    SET/
      meta.json
      images/<id>.png            one en face image per sample; 8-bit or 16-bit grey PNG
      labels/all/<id>.png        every visible vessel, as pixels               (Giarratano policy)
      labels/large/<id>.png      large vessels only, as strokes                (OCTA-500 policy)
      labels/thick/<id>.png      the wider vessels as pixels                   (ROSE-1 thick_gt)
      labels/thin/<id>.png       centre lines, one pixel wide, of every labelled vessel, the wide
                                 ones included                                 (ROSE-1 thin_gt)

Labels are PNG files of the size of their image, vessel where the value is above 127. The stems
`<id>` must be the same under `images/` and under each label folder that exists. A set needs only the
folders of the tests it is meant for; the others are skipped with a message.

| test | label policy | folders used | the images of the set should show |
|---|---|---|---|
| `giarratano` | `all` | `labels/all` | the superficial slab (ILM-IPL) of a 3 mm Optovue scan |
| `octa500_3m` | `large` | `labels/large` | the maximum projection ILM-OPL |
| `rose1_svc` | `thick_thin` | union of `labels/thick` and `labels/thin` | the superficial complex |
| `rose1_dvc` | `thin` | `labels/thin` grown by one pixel | the deep complex; label what a grader would trace |

One folder is one slab: a simulator that renders a superficial and a deep image of the same eye
writes two sets.

`meta.json`, required keys:

    {
      "layout": "octa-simset-1",
      "name": "short name",
      "pixel_size_um": 9.87,           micrometres per pixel of images and labels (square pixels)
      "device": "optovue_rtvue_xr",    the instrument whose images the set imitates: optovue_rtvue_xr,
                                       zeiss_plex_elite, zeiss_cirrus, topcon_triton,
                                       heidelberg_spectralis or generic
      "slab": "svc",                   svc, dvc or inner_retina (both complexes projected)
      "labels": {"all": "how this label was made", "large": "...", "thick": "...", "thin": "..."}
    }

One optional key: `"role": "null"` marks a set that holds no anatomy (the null set below); its rows
are named NULL SET in every table. A set without the key is a simulator's.

Pixel size and device are declared there and nowhere else. A set whose pixel size is within 5 % of
the test set's (9.87 um for all four) is used as it is; otherwise images and labels are resampled to
the test set's pixel size (images by area averaging, masks thresholded at half cover, centre lines
thinned again). That path is exercised by `selftest.py` only; a simulator should render at the pixel
size of the test. Device and slab are compared with the test set's, and a difference is written into
the run record and the table row as a warning; it is not refused, because training on the wrong slab
is itself a check that the task asks for. The first 90 % of the sorted identifiers are trained on,
the last 10 % give the threshold.

Label rules come from training parts only. Whatever in a simulated set is fitted to real labels (which
vessels a label holds, how wide a stroke is drawn, at which cover a pixel counts, how dense a label
is) is to be set from the TRAINING parts of the real sets and from nothing else. The validation and
test parts are not measured for it, not even their label fractions, and a set whose rule is changed
after it has been scored on real images gets a new tag. `datasets.load(name, "train")` gives the
training part of a set. The earlier simulator's baseline kept to this but for the stroke width
(section 5); the null set below keeps to it.

The command, with its two modes:

    PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
    OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 $PY -I /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/code/evaluate_simulated.py \
        --set /path/to/SET --tag NAME [--dev] [--seeds 0,1,2] \
        [--tests giarratano,rose1_svc,rose1_dvc,octa500_3m] [--nets unet,frnet] \
        [--few-labels] [--check-only]

It checks the folder, trains each network on the simulated images with the label of each test's
policy, takes the threshold from the simulated validation images and scores real images. Every set
is trained for the same 2,000 steps, and every row of every table states its number of steps. Each
seed of `--seeds` (default 0) is a training and a record of its own.

- `--dev`, the development mode, is for the time while a simulator is being built. The network is
  scored on the real training and validation parts of each test set (Giarratano files 1-30, ROSE-1
  train folder 01-30, OCTA-500 eyes 10301-10450); the test part is not read. Records go to
  `eval/runs_dev/dev__sim__NAME__<test>__<net>__s<seed>.json` (the prefix and the folder belong to
  this mode alone), and the call ends by writing `eval/results_dev.md` and `eval/results_dev.json`
  again, with the bar of this mode beside the set (section 9.4). `results.md`, `results.json` and
  this protocol are not touched. There are no few-label runs in this mode: they train on real
  training images, the very images it scores on.
- Without `--dev`, the test mode, for the final comparison of a few chosen sets: the real test part
  is scored. Records go to `eval/runs/sim__NAME__<test>__<net>__s<seed>.json`; with `--few-labels`
  the U-Net of seed 0 is trained further on k real images for exactly the draws of the stored
  from-scratch runs (`few__<test>__unet__k<k>__d<draw>__NAME.json`). `code/report.py` then rebuilds
  `results.md`, and `code/report.py --pair NAME OTHER` adds the difference between two sets on the
  same few-label draws (section 7).

A network that one mode has trained is not trained again by the other: its saved weights are loaded,
shown to be the network of the first record (the same threshold and the same score on the simulated
validation images, or nothing is written) and scored. Runs that exist are not repeated, so a set that
has changed needs a new `--tag`; the command refuses a tag whose records were made from another set
(a record carries a fingerprint of the images and labels it was made from; for the records of the
baselines, which were made before that, the folder and the name of the set are compared). A set with
several seeds stands in the tables as the mean over its seeds with the standard deviation between
them. The earlier simulator's rows were made by this code path with
`--set eval/simsets/kreitner2024 --tag kreitner`.

The null set. `code/make_null_set.py` writes `eval/simsets/null_curves`: {NULL_N} pictures of 304 x 304 px
at 9.87 um per pixel that hold no anatomy. A picture is about {NULL_CURVES} random walks (40 to 160 steps
of 2 px with a random turn at every step) of four width classes between 1.2 and 4.5 px, the brightest
on top, blurred, on a grey ground with noise that grows with the signal. There is no tree, no
branching, no avascular zone and no mesh in it. Its labels follow the four policies by class: `all`
is every curve at its width, `thin` the centre lines of the three wider classes, `thick` the two
widest classes at their width, `large` the centre lines of the widest class drawn 2.3 px wide. The
number of curves of each class was set so that each label marks the share of pixels that the real
training labels mark (training parts only: {NULL_TARGETS}; the set: {NULL_FRACTIONS}). Widths, lengths,
brightness, blur and noise were written down once and fitted to nothing, and nothing was changed after
the set had been scored. Its `meta.json` says `"role": "null"` and `"device": "generic"`; its tag in
the records is `nullcurves`. It is evaluated like any simulated set, and what it scores is what a test
gives for bright curves of the right width and density and nothing of a retina (section 9.3). For
ROSE-1 deep its label cannot be right, as the earlier simulator's cannot: the real label covers a
ring around the avascular zone, and the set has no such zone.

What it costs. For the earlier simulator's set the four U-Net runs without real labels took
{SIM_UNET_MIN} minutes together and the 60 U-Net runs that go on with few labels {FEW_PRE_MIN} minutes,
training and scoring, on this machine under load with one thread; idle and with two threads a step is
about three times faster (section 8). For the null set the four runs took {NULL_SIM_MIN} minutes and the
15 few-label runs on Giarratano {NULL_FEW_MIN}. The development mode costs the same training and, per
network, the scoring of 30, 30 or 150 real images instead of 25, 9 or 50; scoring a saved network there
took {DEV_SCORE_MIN_S} to {DEV_SCORE_MAX_S} seconds. `--nets unet` leaves the full-resolution network out, which
costs three times the U-Net per step.

## 7. Few labels

k real labelled images are drawn from the training part (for Giarratano one "image" is one region of
0.9 mm, a ninth of the area of the others); three draws for each k; all k up to 20 exist for every set.
The U-Net is trained on them for 500, 500, 600, 800 and 1,000 steps (k = 1, 2, 5, 10, 20) with windows
of 64 px, once from scratch (learning rate 2e-3) and once from the weights trained on the simulated
set with the label policy of the test (3e-4), same steps, same windows, same draws. The threshold comes
from the k images. The table gives the mean over the three draws and the standard deviation between
draws, and the difference pre-trained minus scratch on the same draws. Where two simulated sets are
compared with few labels, their difference on the same draws is the number to read
(`code/report.py --pair A B` puts it into the tables): every set is trained further on the same k
images with the same seed, so the difference between two pre-trained networks on a draw is free of
what that draw's images do to every network (section 9.3 gives it for the earlier simulator and the
null set).

The learning rate for training further was chosen on validation parts, not on test images
(`code/pilot_finetune.py`, `eval/pilot_finetune.json`; draw 0, pre-trained on the earlier simulator's
set; Dice on the validation part):

| | not trained further | k = 1: 1e-3 | 3e-4 | 1e-4 | k = 5: 1e-3 | 3e-4 | 1e-4 |
|---|---|---|---|---|---|---|---|
| Giarratano (9 validation regions) | 0.823 | 0.715 | 0.787 | 0.817 | 0.816 | 0.830 | 0.832 |
| OCTA-500 (10 validation eyes) | 0.787 | 0.890 | 0.885 | 0.876 | 0.899 | 0.892 | 0.884 |

The two sets pull apart: one region of Giarratano is 8,281 pixels, and 500 steps go over it a
thousand times, so the pre-trained network forgets what it knew unless it moves slowly; on OCTA-500
the pre-trained network has to move far, because the earlier simulator's label is wider than the
graders' strokes. 3e-4 is the compromise used for every set. Note the first column against the
others for Giarratano: with one labelled region, training further makes the network of the earlier
simulator worse on the validation part than leaving it alone, at every rate tried; on the test regions
the two are level ({GIARRATANO_FEW1_PRE} after one region, {GIARRATANO_SIM0_UNET_DICE} with none).

The rate decides what the Giarratano column of section 9.3 shows, and it was not the first one used.
The queue began with 1e-3. {LR1E3_RUNS} pre-trained runs on Giarratano (draws 0 and 1) were made with
it and scored on the test regions; against the from-scratch runs of the same draws they stood at
{LR1E3_GAIN1}, {LR1E3_GAIN2}, {LR1E3_GAIN5} and {LR1E3_GAIN10} Dice for k = 1, 2, 5 and 10: no gain. Only
then was the rate put to the validation parts (the table above), 3e-4 taken, and those runs moved to
`eval/runs_superseded/finetune_lr1e-3/`. With 3e-4 the same two draws give {LR3E4_GAIN1},
{LR3E4_GAIN2}, {LR3E4_GAIN5} and {LR3E4_GAIN10}. The choice of the rate used no test image, but the
reason to choose again came from test scores, and the gain from pre-training on Giarratano with one to
five regions is there at 3e-4 and not at 1e-3.

How far from converged the from-scratch runs are was measured before the sizes were fixed (U-Net,
OCTA-500, draw 0, windows of 96 px): one image, 140 / 280 / 560 steps: Dice 0.838 / 0.864 / 0.884; five
images, 300 / 600 / 1,200 steps: 0.879 / 0.892 / 0.901. These six pilot runs were scored on the 50 test
eyes (`code/pilot_few.py`); the step counts were not chosen by those scores, since more steps were
better at every size and the counts used are below the pilot's best, for time. Training from scratch
was still gaining two points per doubling with one image and one with five, and pre-trained weights
start nearer their optimum. A gain from pre-training of a point or two at equal steps is therefore
partly a saving of training time; only gains well above that, or gains that remain at k = 20, speak
for better use of labels.

## 8. Time, and what was cut

TIME-PLACEHOLDER

## 9. How to read the numbers

READING-PLACEHOLDER

## 10. A later test: the avascular zone on another instrument (OCTAGON)

Not run. How it plugs in: OCTAGON (Topcon Triton; 144 images of 18 healthy subjects, both eyes, 3 mm and
6 mm, superficial and deep; 320 x 320 px, 9.4 and 18.8 um per pixel; CC BY-NC 4.0, so it stays out of
the package) has two expert masks of the avascular zone per image. They are stored as 960 x 960
pictures in two colours (zone and background; a few at 630 or 320 px), so a loader reads the zone
colour, averages down to 320 px and thresholds at half. The pieces to add: (i) that loader in
`datasets.py`, with the split by subject (the folders are age range / subject / eye), and a check that
it reproduces the published agreement of the two experts (Jaccard 0.83 for 3 mm superficial, 0.72 for
3 mm deep and 6 mm superficial, 0.68 for 6 mm deep); (ii) a label policy `faz` in `simset.py`
(`labels/faz/<id>.png`, the exact zone of the simulated slab) and a set declared with
`"device": "topcon_triton"`, `"pixel_size_um": 9.375` or `18.75` and the slab; (iii) a region score in
`metrics.py` (Dice, Jaccard, relative error of the area; no centre lines), each expert as reference in
turn; (iv) a network that sees the whole fovea: the present windows of 96 px and receptive fields of
about 50 px are too small for a zone 60 px across, so the image goes in whole and half-sized, or the
U-Net gets two more poolings. The comparison rows would be a threshold-and-largest-dark-region filter,
the network trained on the ROSE-O zone masks of the Optovue images (another device: `load_rose_o_faz`
is there), and the network trained on OCTAGON itself by leaving subjects out. The ceiling is the
agreement of the two experts.

## 11. Problems and open points

PROBLEMS-PLACEHOLDER
