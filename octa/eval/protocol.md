# Protocol: does training on simulated OCTA images help on real, hand-labelled OCTA?

Written in the night of 2 to 3 December 2026. Code: `eval/code/` (start with `code/README.md`). Numbers: `eval/results.md`
and `eval/results.json`, made by `code/report.py` from one record per run in `eval/runs/` (test parts);
`eval/results_dev.md` and `eval/results_dev.json`, made by `code/report_dev.py` from the records in
`eval/runs_dev/` (development mode: real training and validation parts, section 9.4). Everything
below was run on this machine with the code of that folder; no number is copied from a paper unless
the sentence says so. What ran and what did not is in section 8. The
work was done in three sessions: the machine restarted near the end of the first, and the third came
after an independent check of the harness and made the changes that check called for (section 8;
section 11, point 13).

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
them. All rows of the test tables have one seed so far (the bar of the development mode has more: section 9.4). Few-label runs: seed 100 + draw; the k
images of a draw are chosen by a generator seeded with the CRC-32 of "name|k=..|draw=..", so the
draws are the same for every method and are listed in `splits.json`. The seed sets Python, NumPy and
PyTorch; windows and augmentations come from one NumPy generator. One run was repeated with the same seed and thread count (few__giarratano__unet__k5__d0__scratch): the scores of all test images were identical. Across thread
counts a run is not reproduced bit for bit: the deep-complex U-Net on all labels was trained twice
with seed 0, once with two threads and once with one, and scored 0.600 and 0.627 (cl-F1@3). That
difference, about a quarter of the spread between the nine test images, is the size of the training
noise that the test tables do not show, because their runs on all labels and on simulated sets were
made once. For the rows "simulated set only" the check of the harness measured it (records in
`eval/check/out/extra_runs/`; test parts, U-Net on the earlier simulator's set): with seeds 0, 1 and 2
the Dice is 0.785 / 0.788 / 0.789 on OCTA-500 and 0.846 / 0.850 / 0.850 on Giarratano, a standard deviation of
0.002 to 0.003; and with 6,000 steps instead of 2,000 it is 0.796 on OCTA-500
(+1.2 points) and 0.842 on Giarratano (-0.4). The number of steps moves such a row
more than the seed does, and not in one direction: 2,000 steps is a setting of the test, not a
converged state, and simulated sets are to be compared at the same number of steps.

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

The null set. `code/make_null_set.py` writes `eval/simsets/null_curves`: 300 pictures of 304 x 304 px
at 9.87 um per pixel that hold no anatomy. A picture is about 253 random walks (40 to 160 steps
of 2 px with a random turn at every step) of four width classes between 1.2 and 4.5 px, the brightest
on top, blurred, on a grey ground with noise that grows with the signal. There is no tree, no
branching, no avascular zone and no mesh in it. Its labels follow the four policies by class: `all`
is every curve at its width, `thin` the centre lines of the three wider classes, `thick` the two
widest classes at their width, `large` the centre lines of the widest class drawn 2.3 px wide. The
number of curves of each class was set so that each label marks the share of pixels that the real
training labels mark (training parts only: `all` 0.434, `large` 0.066, `thick` 0.156, `thin` 0.082; the set: 0.436, 0.067, 0.161, 0.083). Widths, lengths,
brightness, blur and noise were written down once and fitted to nothing, and nothing was changed after
the set had been scored. Its `meta.json` says `"role": "null"` and `"device": "generic"`; its tag in
the records is `nullcurves`. It is evaluated like any simulated set, and what it scores is what a test
gives for bright curves of the right width and density and nothing of a retina (section 9.3). For
ROSE-1 deep its label cannot be right, as the earlier simulator's cannot: the real label covers a
ring around the avascular zone, and the set has no such zone.

What it costs. For the earlier simulator's set the four U-Net runs without real labels took
16 minutes together and the 60 U-Net runs that go on with few labels 38 minutes,
training and scoring, on this machine under load with one thread; idle and with two threads a step is
about three times faster (section 8). For the null set the four runs took 14 minutes and the
15 few-label runs on Giarratano 8. The development mode costs the same training and, per
network, the scoring of 30, 30 or 150 real images instead of 25, 9 or 50; scoring a saved network there
took 3 to 52 seconds. `--nets unet` leaves the full-resolution network out, which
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
the two are level (0.843 after one region, 0.846 with none).

The rate decides what the Giarratano column of section 9.3 shows, and it was not the first one used.
The queue began with 1e-3. Nine pre-trained runs on Giarratano (draws 0 and 1) were made with
it and scored on the test regions; against the from-scratch runs of the same draws they stood at
-0.007, -0.007, +0.003 and -0.015 Dice for k = 1, 2, 5 and 10: no gain. Only
then was the rate put to the validation parts (the table above), 3e-4 taken, and those runs moved to
`eval/runs_superseded/finetune_lr1e-3/`. With 3e-4 the same two draws give +0.060,
+0.022, +0.010 and 0.000. The choice of the rate used no test image, but the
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

Time of one run, measured first on an idle machine (`code/bench_speed.py`, two threads): one training
step of batch 4 x 96 x 96 px takes 0.047 s with the U-Net and 0.15 s with the full-resolution network;
one 304 x 304 image is predicted in 0.08 and 0.11 s. A first full run (U-Net on all OCTA-500 labels,
3,000 steps) gave Dice 0.9087 and, at the validation images, 0.891 / 0.896 / 0.905 / 0.911 / 0.910 /
0.912 after 500 to 3,000 steps. On that basis the plan was: U-Net 1,000 to 2,000 steps on all labels,
2,000 on a simulated set, 500 to 1,000 with few labels; the same for the full-resolution network
without the few-label runs; about 1.5 hours of training on the idle machine, 3 hours allowed.

The machine was not idle. Other jobs kept all four cores busy for the whole evening (load average 5 to
10), and with two threads a step took 0.2 to 0.4 s instead of 0.047 s. From 22:03 the queue ran with
one thread, which was 2.5 times faster than two under that load (0.13 s against 0.33 s per U-Net step,
`code/bench_threads.py`); runs before that used two. The times below are therefore times on a crowded
machine and say little about the cost of the methods; the step counts do.

| kind of run | test set | network or filter | steps | window, px | threads | runs | training or search per run, s (median; range) | scoring per run, s (median) |
|---|---|---|---|---|---|---|---|---|
| filter | giarratano | adaptive_threshold | - | - | - | 1 | 4; 4-4 | 0 |
| filter | giarratano | vesselness | - | - | - | 1 | 9; 9-9 | 0 |
| filter | octa500_3m | adaptive_threshold | - | - | - | 1 | 35; 35-35 | 2 |
| filter | octa500_3m | vesselness | - | - | - | 1 | 94; 94-94 | 2 |
| filter | rose1_dvc | adaptive_threshold | - | - | - | 1 | 367; 367-367 | 0 |
| filter | rose1_dvc | vesselness | - | - | - | 1 | 731; 731-731 | 0 |
| filter | rose1_svc | adaptive_threshold | - | - | - | 1 | 37; 37-37 | 0 |
| filter | rose1_svc | vesselness | - | - | - | 1 | 94; 94-94 | 1 |
| supervised | giarratano | frnet | 1000 | 88 | 1 | 1 | 283; 283-283 | 1 |
| supervised | giarratano | unet | 1000 | 88 | 2 | 1 | 185; 185-185 | 0 |
| supervised | octa500_3m | frnet | 2000 | 96 | 1 | 1 | 1409; 1409-1409 | 42 |
| supervised | octa500_3m | unet | 2000 | 96 | 1 | 1 | 267; 267-267 | 6 |
| supervised | rose1_dvc | unet | 1500 | 96 | 1 | 1 | 208; 208-208 | 3 |
| supervised | rose1_svc | unet | 1500 | 96 | 2 | 1 | 596; 596-596 | 3 |
| simulated | giarratano | frnet | 2000 | 88 | 1 | 1 | 521; 521-521 | 17 |
| simulated | giarratano | unet | 2000 | 88 | 1 | 2 | 203; 198-207 | 4 |
| simulated | octa500_3m | frnet | 2000 | 96 | 1 | 1 | 1224; 1224-1224 | 63 |
| simulated | octa500_3m | unet | 2000 | 96 | 1 | 3 | 203; 163-220 | 7 |
| simulated | rose1_dvc | unet | 2000 | 96 | 1 | 2 | 227; 210-244 | 15 |
| simulated | rose1_svc | unet | 2000 | 96 | 1 | 2 | 227; 216-238 | 5 |
| few_labels | giarratano | unet | 500 | 64 | 1 | 18 | 25; 21-40 | 0 |
| few_labels | giarratano | unet | 600 | 64 | 1 | 9 | 30; 28-49 | 0 |
| few_labels | giarratano | unet | 800 | 64 | 1 | 9 | 38; 33-65 | 0 |
| few_labels | giarratano | unet | 1000 | 64 | 1 | 9 | 46; 40-70 | 0 |
| few_labels | octa500_3m | unet | 500 | 64 | 1 | 12 | 27; 21-40 | 7 |
| few_labels | octa500_3m | unet | 600 | 64 | 1 | 6 | 35; 22-40 | 6 |
| few_labels | octa500_3m | unet | 800 | 64 | 1 | 6 | 45; 30-58 | 7 |
| few_labels | octa500_3m | unet | 1000 | 64 | 1 | 6 | 51; 45-68 | 6 |
| few_labels | rose1_dvc | unet | 500 | 64 | 1 | 12 | 21; 17-30 | 1 |
| few_labels | rose1_dvc | unet | 600 | 64 | 1 | 6 | 25; 19-30 | 1 |
| few_labels | rose1_dvc | unet | 800 | 64 | 1 | 6 | 31; 26-37 | 2 |
| few_labels | rose1_dvc | unet | 1000 | 64 | 1 | 6 | 41; 36-71 | 4 |
| few_labels | rose1_svc | unet | 500 | 64 | 1 | 12 | 20; 19-33 | 1 |
| few_labels | rose1_svc | unet | 600 | 64 | 1 | 6 | 29; 22-51 | 1 |
| few_labels | rose1_svc | unet | 800 | 64 | 1 | 6 | 40; 29-54 | 1 |
| few_labels | rose1_svc | unet | 1000 | 64 | 1 | 6 | 50; 38-61 | 2 |
| extra | giarratano | unet | 600 | 64 | 1 | 1 | 23; 23-23 | 0 |
| extra | rose1_dvc | unet | 1500 | 96 | 2 | 1 | 63; 63-63 | 1 |
| extra | rose1_dvc | unet | 3000 | 96 | 2 | 1 | 130; 130-130 | 1 |
| extra | rose1_svc_thick | unet | 1500 | 96 | 1 | 1 | 117; 117-117 | 1 |
| pilot | giarratano | unet | 500 | 64 | 1 | 3 | 33; 30-35 | 0 |
| pilot | giarratano | unet | 600 | 64 | 1 | 3 | 40; 38-48 | 0 |
| pilot | octa500_3m | unet | 140 | 96 | 2 | 1 | 7; 7-7 | 3 |
| pilot | octa500_3m | unet | 280 | 96 | 2 | 1 | 19; 19-19 | 8 |
| pilot | octa500_3m | unet | 300 | 96 | 2 | 1 | 72; 72-72 | 9 |
| pilot | octa500_3m | unet | 500 | 64 | 1 | 3 | 33; 27-33 | 2 |
| pilot | octa500_3m | unet | 560 | 96 | 2 | 1 | 137; 137-137 | 8 |
| pilot | octa500_3m | unet | 600 | 64 | 1 | 3 | 44; 36-45 | 2 |
| pilot | octa500_3m | unet | 600 | 96 | 2 | 1 | 189; 189-189 | 18 |
| pilot | octa500_3m | unet | 1200 | 96 | 2 | 1 | 336; 336-336 | 10 |
| pilot | octa500_3m | unet | 3000 | 96 | 2 | 1 | 451; 451-451 | 7 |
| development: filter | giarratano | adaptive_threshold | - | - | - | 1 | 0; 0-0 | 0 |
| development: filter | giarratano | vesselness | - | - | - | 1 | 0; 0-0 | 0 |
| development: filter | octa500_3m | adaptive_threshold | - | - | - | 1 | 0; 0-0 | 4 |
| development: filter | octa500_3m | vesselness | - | - | - | 1 | 0; 0-0 | 6 |
| development: filter | rose1_dvc | adaptive_threshold | - | - | - | 1 | 0; 0-0 | 1 |
| development: filter | rose1_dvc | vesselness | - | - | - | 1 | 0; 0-0 | 1 |
| development: filter | rose1_svc | adaptive_threshold | - | - | - | 1 | 0; 0-0 | 1 |
| development: filter | rose1_svc | vesselness | - | - | - | 1 | 0; 0-0 | 1 |
| development: simulated | giarratano | unet | 2000 | 88 | 1 | 18 | 182; 169-202 | 1 |
| development: simulated | octa500_3m | unet | 2000 | 96 | 1 | 38 | 226; 192-339 | 16 |
| development: simulated | rose1_dvc | unet | 2000 | 96 | 1 | 6 | 214; 208-306 | 6 |
| development: simulated | rose1_svc | unet | 2000 | 96 | 1 | 22 | 217; 204-301 | 4 |
| development: simulated, saved weights | giarratano | frnet | 2000 | 88 | 1 | 1 | 0; 0-0 | 13 |
| development: simulated, saved weights | giarratano | unet | 2000 | 88 | 1 | 2 | 0; 0-0 | 4 |
| development: simulated, saved weights | octa500_3m | frnet | 2000 | 96 | 1 | 1 | 0; 0-0 | 52 |
| development: simulated, saved weights | octa500_3m | unet | 2000 | 96 | 1 | 3 | 0; 0-0 | 21 |
| development: simulated, saved weights | rose1_dvc | unet | 2000 | 96 | 1 | 2 | 0; 0-0 | 18 |
| development: simulated, saved weights | rose1_svc | unet | 2000 | 96 | 1 | 2 | 0; 0-0 | 7 |

Sum over all records in runs/ and runs_dev/: 585 min.

The queue was stopped and started again four times (new threshold rule and wider filter grids at
21:40; new order at 22:00; one thread at 22:03; learning rate for training further at 22:50); runs made
under a superseded rule were moved to `eval/runs_superseded/` and are not in the tables.

The restart. At 00:20 on 3 December the queue was started a fifth time, with a budget of 0.6 hours, for
what was left of the plan: the full-resolution network on OCTA-500, ROSE-1 superficial and ROSE-1 deep
(six runs). At about 00:22 the machine restarted and that queue was lost before it had written a
record. A second session took the work over at 00:27. It found every run record, the saved weights and
both simulated sets intact, ran the self-test once (all 38 checks passed; `logs/selftest_after_restart.log`),
and started the same queue again at 00:40 with the same budget, as the only training process, with one
thread: the other jobs were back (load 5 to 7), and one thread was again the faster setting (0.13 s
against 0.48 to 0.60 s per U-Net step, 0.35 to 0.45 s against 1.4 to 1.6 s for the full-resolution
network). Of its six runs two were made (`sup__octa500_3m__frnet__s0`, `sim__kreitner__octa500_3m__frnet__s0`) and four were not (`sup__rose1_svc__frnet__s0`, `sim__kreitner__rose1_svc__frnet__s0`, `sup__rose1_dvc__frnet__s0`, `sim__kreitner__rose1_dvc__frnet__s0`). The budget admitted no more: the other jobs took more of the machine than at 00:36 (load 4 to 12
while the queue ran), the process had about half a core, a step took 0.61 to 0.70 s, and the two runs
filled 46 minutes; no run is started once the budget is used up, so the four on ROSE-1 were left out
(`runs/_not_run.json`). The process stayed below 1.4 GB. That session also checked this text against the records
(`code/check_protocol.py`) and corrected it where a sentence written by hand did not hold; its log is
`eval/worklog.md`.

The third session (3 December, from 03:32) made the changes that the check of the harness called for
(section 11, point 13). Three other jobs held three of the four cores, so everything went through one
queue with one thread again, one process at a time (`logs/run_all_third_session.log`): the eight
filter rows with the joint search (23 minutes of search and scoring, most of it for the two
rows of the deep complex); the null set, made in three minutes, with its four U-Net runs without real
labels (14 minutes) and its 15 few-label runs on Giarratano (8 minutes); the bar of the
development mode (19 records, 3 minutes of scoring, no training); and 10 further trainings of
the bar's U-Nets with seeds 1 and 2, scored on the development parts only (34 minutes). No run
failed. The queue's process stayed below 1.3 GB (`logs/queue_memory_third_session.log`). Its log is the last part of `eval/worklog.md`.

What was cut for time:

- The full-resolution network was planned for all labels and for the earlier simulator's set on all
  four test sets. It was run both ways on Giarratano and OCTA-500; not at all on ROSE-1 superficial and ROSE-1 deep. It was never run with few labels.
- Training lengths: 1,000 to 2,000 steps on all labels (the first run of 3,000 steps on OCTA-500 was
  0.002 better: 0.9087 against 0.906), 2,000 steps on a simulated set (not checked
  for convergence), 500 to 1,000 steps with few labels (from scratch not converged: section 7).
- Windows of 64 px instead of 96 px in the few-label runs.
- One training per row for all labels and for simulated sets in the test tables (the bar of the
  development mode has more for some rows: section 9.4); three draws, not five or more, with few
  labels.
- One fixed split of Giarratano (25 test regions) instead of cross-validation over the scans, which
  would test all 55.
- Two classical filters; no optimally oriented flux, Gabor or COSFIRE filter. The parameter search for
  ROSE-1 deep used 10 training images, not 25.
- The earlier simulator only as its published images (after the authors' GAN) at native resolution;
  not its hand-made noise model, not training at four times the resolution.
- No run on the ROSE-1 image of both complexes, on ROSE-2 or on OCTA-500 6 mm (loaders only); the
  avascular-zone test on OCTAGON is described, not run (section 10).
- No test-time augmentation, no ensembles, no post-processing of network outputs.

## 9. How to read the numbers

### 9.1 The human ceiling

Giarratano. The data set's paper gives Cohen's kappa 0.77 between two graders and 0.80 for one grader
twice (20 regions each). At the label fraction of this set that is a Dice of about 0.86 and 0.88
(Dice = 1 - (1 - kappa)(1 - p) for equal label fractions p; prior_work_verified.md, correction 8).
The public files allow one more measurement, made here (`code/giarratano_shared_lines.py`,
`eval/giarratano_shared_lines.json`): neighbouring regions share a line of pixels and each region was
labelled on its own, so 34 lines of 91 pixels were labelled twice by the same rater. The rater's two labels
agree with a Dice of 0.851 (kappa 0.724; 86.3 % of the 3,094 pixels; on the
17 lines of the test side 0.856). These are border pixels, where a rater sees least, so it
is a lower bound of the rater's consistency; it lands on the same value as the paper's two graders. A Dice
above about 0.86 against this label measures agreement with one rater's habits, not accuracy. The
U-Net trained on the rater's labels reaches 0.899; the tuned vesselness filter, at
0.867, is already at the ceiling. On this set Dice cannot show that a simulator is
better than a filter. What can: clDice (filter 0.892, all labels
0.925), cl-F1@1 (0.934 and
0.958), the predicted against the labelled fraction, and the few-label curve. But
none of the label-free scores credits anatomy on this set: the null set of section 9.3, which holds
none, reaches the filter in clDice (0.889) and passes it in cl-F1@1 (0.942).

ROSE-1 and OCTA-500. No agreement between graders is published for either; there is no ceiling to
quote. For OCTA-500 the copy holds one accident that says a little: one eye is in the training part
twice, with two labels, and the two agree with a Dice of 0.952 (section 11, point 9). One image is no
ceiling, but the network trained on all labels (0.906) is not far below what a second labelling of
the same image gives. Two properties of the ROSE-1 label bound what a method can score. It holds 0.082 centre-line
pixels per pixel where the Giarratano label, same instrument and slab, holds 0.216 (training parts,
the skeleton of the Giarratano masks): the ROSE-1 graders traced four tenths of the vessel length that
the Giarratano rater marked. Part of that may lie in the images (the ROSE-1 subjects are older and two
thirds of them have Alzheimer's disease), but a method that finds every visible capillary loses
precision by this label. And its capillaries are one pixel wide, which pixel-wise Dice punishes for a
shift of one pixel: hence a Dice near 0.78 for a network trained on these very labels.

### 9.2 Published values

May be set beside ours: the same test images and label files, but other code and other thresholds,
and our ROSE-1 scores leave out the icon pixels.

| set and score | published | here |
|---|---|---|
| OCTA-500 3 mm, eyes 10451-10500, Dice | U-Net 0.9102 (LSENet 2026, Table 1) and 0.9204 (the data set's paper, Table S4, several projections as input); 0.9115 for a full-resolution network of 0.12 M parameters (Ning 2024) | U-Net 0.906; full-resolution network 0.909 |
| Giarratano, 25 test regions, Dice | U-Net 0.89; adaptive threshold 0.86; OOF 0.86 (the data set's paper, Table 1; which 25 regions is not published) | U-Net 0.899; full-resolution network 0.904; adaptive threshold 0.840; vesselness 0.867 |
| ROSE-1 superficial, `gt`, Dice | U-Net 0.7116, OCTA-Net 0.7697 (ROSE paper, Table I); 0.7903 with 68 k parameters (Galdran 2022) | U-Net 0.778; full-resolution network not run |
| ROSE-1 deep, ROSE-code Dice | U-Net 0.6605, OCTA-Net 0.7074 (ROSE paper, Table II); 0.7082 (Galdran 2022); COSFIRE filter 0.2405 | U-Net 0.465 as planned, 0.639 with twice the steps, 0.674 after pre-training (extra runs); filters 0.326 and 0.353 |

On three of the four our small U-Net is at the published level. On the deep complex the planned run
is far below it and the two extra runs are near it (section 11, point 3).

Must not be set beside ours:

- Kreitner et al. 2024, Table IV, every row (supervised 0.912 / 0.717 / 0.907; filters 0.807 and
  0.734 on OCTA-500; synthetic training 0.841 to 0.866, 0.650 to 0.670, 0.842 to 0.845): five folds
  over all images, an nnU-Net at four times the image resolution, small components removed, filters
  tuned per fold. That our U-Net on their public images gives 0.846 on Giarratano
  and 0.671 on ROSE-1 superficial, where they report 0.842 to 0.845 and 0.650 to
  0.670, is reassuring and no more; on OCTA-500 it gives 0.785, not their 0.841 to
  0.866 (section 11, point 4).
- LSENet 2026 on "ROSE-1 SVC" (U-Net 0.8675, best 0.8822) and SAM-OCTA on "ROSE" (0.83 to 0.84): not
  the `gt` label. A U-Net trained on `thick_gt` alone and scored against it gives Dice 0.866
  (clDice 0.872) in this code (`runs/extra__sup__rose1_svc_thick__unet.json`), which is where
  those values lie; the open question of prior_work_verified.md (d, 1) is most likely answered by
  that: the two groups of ROSE-1 values score against different label files.
- UniVG's five-label values (OCTA-500 6 mm, 295 test images, its own re-implementations) and Menten's
  gain of two Dice points from pre-training on ROSE-1 (five random splits, 32 real images, another
  network): direction only.
- Results without OCTA labels by adaptation from fundus labels (AdaptDiff and others): other subsets
  of the images.

### 9.3 What the baselines say, and what a new simulator has to beat

No real label. In this code the earlier simulator's images, with its authors' label cuts, do not beat
the better of two tuned classical filters in Dice on any of the three sets with mask labels. The
null set (section 6) holds no anatomy at all:

| | best filter | NULL SET, U-Net | earlier simulator, U-Net | all real labels, U-Net |
|---|---|---|---|---|
| Giarratano, Dice / clDice | 0.867 / 0.892 (vesselness filter) | 0.852 / 0.889 | 0.846 / 0.879 | 0.899 / 0.925 |
| ROSE-1 superficial, Dice / clDice / cl-F1@3 | 0.735 / 0.614 / 0.784 (vesselness filter) | 0.536 / 0.414 / 0.554 | 0.671 / 0.589 / 0.838 | 0.778 / 0.660 / 0.824 |
| OCTA-500 3 mm, Dice / clDice | 0.813 / 0.829 (adaptive threshold); 0.811 / 0.844 (vesselness) | 0.613 / 0.610 | 0.785 / 0.862 | 0.906 / 0.927 |
| ROSE-1 deep, cl-F1@3 / cl-rec@3 / cl-F1@3 in zone | 0.378 / 0.361 / 0.508 (vesselness filter) | 0.181 / 0.888 / 0.872 | 0.155 / 0.943 / 0.896 | 0.627 / 0.920 / 0.879 |

The filter rows are those of the joint search (section 4). With the search in two steps the best
filters stood at 0.868 (Giarratano), 0.723 (ROSE-1 superficial), 0.800 (OCTA-500) and 0.291
(ROSE-1 deep); section 11, point 13, has the whole comparison.

The earlier simulator against the filter. It is ahead of the filters only where width does not count
(clDice on OCTA-500, cl-F1@3 on ROSE-1 superficial, where it is also ahead of the network trained on
all labels). The differences are not noise between test images: the filter is better on
21 of the 25 regions of Giarratano, on 9 of the 9 images of ROSE-1 superficial and on
42 of the 50 eyes of OCTA-500 (tables of differences in `results.md`). The pixel fractions say why it
loses Dice: it marks 0.083 of the OCTA-500 pixels where the graders mark
0.068 (its wide vessels are wider than their strokes) and
0.216 of the ROSE-1 pixels against 0.185 (it
finds capillaries the graders left out).

How much of that is label policy was checked once. With the same 500 images and a label of strokes
of constant width (section 5, `kreitner2024_strokes`) the OCTA-500 Dice rises from
0.785 to 0.830 (clDice 0.870, predicted fraction 0.061):
4.6 of the 12 points to the network trained on all labels were the label, not the images, and with
the stroke label the earlier simulator's images are above both filters (0.830 against 0.813 and
0.811). For a simulator of ours this
is the cheapest gain there is: export, for the large-vessel policy, centre lines drawn 2.3 pixels
wide, not lumens.

The null set, and what each test can tell. The network of the null set has seen bright curves of
the right widths with labels of the right density, and nothing of a retina (section 6). Where it
reaches the earlier simulator, the test cannot credit a simulator's anatomy:

- Giarratano cannot tell the earlier simulator from the null set. The null set scores
  0.852 in Dice and the earlier simulator 0.846 (earlier simulator minus null
  set, region by region: -0.005 +- 0.015; the earlier simulator is better on 10 of the 25), and the null
  set is ahead in clDice (0.889 against 0.879) and in cl-F1@1 (0.942 against
  0.933). Half a point of Dice is within what seeds and steps do (section 11, point 7): the two
  are level, and both are below the filter (0.867). The development part says the same with more
  trainings: the null set stands at 0.836 +- 0.004 over 3 seeds there and the earlier simulator at
  0.839 +- 0.002 over 3 seeds (section 9.4). What this test rewards without labels is
  finding bright ridges of capillary width at the right density, and random curves teach that as
  well as simulated capillaries do. The few-label test on the same set does tell the two apart
  (below).
- OCTA-500 tells them apart by 17.2 points of Dice, on 50 of the 50 eyes. The null set's
  network finds half of the labelled vessels (cl-rec@3 0.514; it marks 0.033 of the
  pixels where the graders mark 0.068). Without labels this is the test on which a row says
  most about a simulator.
- ROSE-1 superficial tells the earlier simulator from this null set by 13.5 points of Dice, on
  9 of the 9 images, but the distance depends on the null set's label rule. Here only the three
  wider classes of curves are traced as centre lines, and the network then leaves most real
  capillaries out (it marks 0.086 of the pixels against a labelled 0.185). The quick
  null set of the check, whose few curves are all traced, scored 0.606 in Dice and 0.842 in
  cl-F1@3 on this test, where the earlier simulator has 0.671 and 0.838. Hold a simulator
  against the higher of the two floors here: 0.606 in Dice, and in cl-F1@3 a floor that the
  earlier simulator does not clear.
- ROSE-1 deep tells nothing: the null set (0.181 in cl-F1@3) is above the earlier simulator
  (0.155), and the two mark 0.241 and 0.419 of the image where the label,
  grown to strokes, marks 0.033.

The quick null set of the check (11 training pictures of 128 px with 17 curves each, whose `all`
label marks 0.14 of the pixels; not in the tables) scored 0.714 on Giarratano, 0.606 on ROSE-1
superficial, 0.388 on OCTA-500 and 0.150 (cl-F1@3) on ROSE-1 deep. The null set of the tables
is higher on Giarratano and on OCTA-500, where its labels have the density of the real ones, and
lower on ROSE-1 superficial, for the reason given. A null set is one of a family: this one was
fixed before it was scored and was not changed after, and a floor is only as high as the null sets
that were tried.

A new simulator passes the first test on a set when its row is above the best filter and above the
earlier simulator's rows (on OCTA-500 the stroke-label row) in Dice and in clDice, with a predicted
fraction near the labelled one, and when the distance to the null set's row is more than seeds and
steps explain (a point; section 11, point 7). Reaching the earlier simulator alone proves little, and
on a test where the null set reaches it, it proves nothing.

Where both networks were run (4 pairs of rows) the full-resolution network is +0.001 to +0.010 from the U-Net in the primary score, and on Giarratano and OCTA-500, where both have both rows, the two put best filter, earlier simulator and all labels in the same order. The margin to the filter is not the same for the two, though. On OCTA-500 the U-Net trained on the
earlier simulator's set is 0.029 below the best filter in Dice (better on
8 of the 50 eyes) and the full-resolution network 0.018 (better on
9 of the 50). Both are below it by several times what another seed changes (section 4). The
earlier text of this section called the full-resolution network "level with" the filter; that was
the filter row being too low (section 11, point 13). The U-Net suffices to rank simulators against
each other and against the filter.

Few labels (U-Net; mean over three draws; the difference is pre-trained minus scratch on the same
draws, +- its standard deviation over the draws):

| k | Giarratano, Dice: scratch / pre-trained / difference | OCTA-500, Dice | ROSE-1 superficial, Dice | ROSE-1 deep, cl-F1@3 |
|---|---|---|---|---|
| 1 | 0.794 / 0.843 / +0.049 +- 0.034 | 0.872 / 0.886 / +0.014 +- 0.010 | 0.754 / 0.752 / -0.002 +- 0.002 | 0.521 / 0.682 / +0.161 +- 0.163 |
| 2 | 0.823 / 0.860 / +0.038 +- 0.028 | 0.878 / 0.887 / +0.009 +- 0.009 | 0.758 / 0.756 / -0.002 +- 0.004 | 0.347 / 0.654 / +0.308 +- 0.228 |
| 5 | 0.854 / 0.876 / +0.022 +- 0.029 | 0.880 / 0.889 / +0.010 +- 0.006 | 0.762 / 0.759 / -0.003 +- 0.002 | 0.456 / 0.695 / +0.239 +- 0.238 |
| 10 | 0.887 / 0.883 / -0.004 +- 0.007 | 0.889 / 0.893 / +0.004 +- 0.007 | 0.765 / 0.761 / -0.004 +- 0.001 | 0.400 / 0.699 / +0.298 +- 0.229 |
| 20 | 0.894 / 0.890 / -0.004 +- 0.002 | 0.894 / 0.896 / +0.002 +- 0.004 | 0.769 / 0.763 / -0.006 +- 0.002 | 0.447 / 0.711 / +0.264 +- 0.161 |
| no real label / all real labels | 0.846 / 0.899 | 0.785 / 0.906 | 0.671 / 0.778 | 0.155 / 0.627 |

Giarratano (capillary level). Pre-training on the earlier simulator's images is worth
+0.049 +- 0.034, +0.038 +- 0.028 and +0.022 +- 0.029 in Dice with 1, 2 and 5 labelled regions
and nothing from 10 regions on (ten regions are about the area of one 3 mm image). The spread between
draws is as large as the gain: three draws show the direction, not the size. And the gain hangs on the
learning rate for training further: with the first rate tried there was none (section 7). Two further readings:
the pre-trained network that has seen no real label (0.846) is as good as the one
trained further on one region (0.843), so the first label adds nothing; and from
scratch it takes between two and five regions to reach the label-free network. clDice moves with Dice
(+0.057 +- 0.049 at k = 1, -0.001 +- 0.002 at k = 20).

OCTA-500 (large vessels). One labelled image from scratch gives 0.872: nine points
above the earlier simulator without labels and three below all 140 labelled images. Pre-training adds
about one point up to k = 5 (+0.014 +- 0.010 at k = 1) and nothing at k = 20, and one point is what
longer training from scratch would add as well (section 7). For this label, in this code, pre-training
on simulated images has almost no room; what a simulator can show on OCTA-500 is its label-free row.

ROSE-1 superficial. One labelled image from scratch gives 0.754: eight points above
the earlier simulator without labels and two below all 25 labelled images. Pre-training on the earlier
simulator's set does not help Dice at any k; it costs a little (-0.002 +- 0.002 at k = 1,
-0.006 +- 0.002 at k = 20): the difference is negative in 13 of the 15 pairs of runs, and in
every draw from k = 5 on. The centre-line scores do not lose: clDice differs by +0.000 to +0.003 and
cl-F1@3 by +0.002 to +0.007 over the five k. The likely reason for the loss in Dice is the label
policy of the earlier simulator's set, with wider strokes and more capillaries than the graders
traced, which has to be unlearned. The one published gain of this kind (Menten et al. 2022: two Dice
points on ROSE-1 with 32 real images) is not seen with these images in this code.

ROSE-1 deep. Here the two halves differ widely, and the reason is the from-scratch half. Trained from
scratch on these sparse centre-line labels for 500 to 1,000 steps, 8 of the 15 runs had not converged:
they mark 10 to 24 % of the image where the label, grown to strokes, marks 3 %, and score 0.20 to
0.35; the other seven score 0.52 to 0.65. Started from the earlier simulator's weights every run
converges (0.682 at k = 1, 0.711 at k = 20; spread between draws 0.01 to
0.03; ROSE-code Dice 0.59 to 0.65). The difference in the table is therefore a gain in the
reliability and speed of training on few, sparse labels, earned with images that do not even show
the deep slab. How much of it would remain against from-scratch runs trained to convergence was not
measured; with all 25 labels the two are level (0.744 after 3,000 steps from scratch,
0.752 after 1,500 steps from the pre-trained weights).

Across the three sets with mask labels the picture is the same: one labelled 3 mm image, or ten
regions of Giarratano, brings a small U-Net within 1.2 to 3.4 Dice points of all labels, and from
there on pre-training on the earlier simulator's images adds a point at most (OCTA-500) or nothing. Segmentation of en face vessels
under these label policies is a task with little room for pre-training once a single labelled image
exists. Room is left below one image (Giarratano, one to five regions), in the label-free rows, and
where labels are sparse and training is hard (the deep complex).

The null set with few labels. On Giarratano the null set's network was trained further as the
earlier simulator's was, on the same draws with the same steps (Dice; in brackets the difference to
scratch on the same draws; the last column is the difference between the two pre-trained networks on
the same draws, `code/report.py --pair kreitner nullcurves`):

| k | from scratch | after the NULL SET | after the earlier simulator | earlier simulator minus NULL SET |
|---|---|---|---|---|
| 1 | 0.794 | 0.802 (+0.009 +- 0.009) | 0.843 (+0.049 +- 0.034) | +0.041 +- 0.031 |
| 2 | 0.823 | 0.834 (+0.011 +- 0.009) | 0.860 (+0.038 +- 0.028) | +0.026 +- 0.021 |
| 5 | 0.854 | 0.865 (+0.011 +- 0.014) | 0.876 (+0.022 +- 0.029) | +0.011 +- 0.015 |
| 10 | 0.887 | 0.887 (+0.000 +- 0.008) | 0.883 (-0.004 +- 0.007) | -0.004 +- 0.009 |
| 20 | 0.894 | 0.891 (-0.002 +- 0.002) | 0.890 (-0.004 +- 0.002) | -0.001 +- 0.001 |

Pre-training on the null set is worth about a point with one, two and five regions and nothing from
ten on: a part of the earlier simulator's gain at one to five regions is what any network brings
that has already learned to find bright curves. What the earlier simulator adds beyond that is the
last column: +0.041 +- 0.031 with one region, +0.026 +- 0.021 with two and +0.011 +- 0.015 with five, positive in
every one of the three draws at k = 1 and 2 and in two of the three at k = 5, and nothing from ten
regions on. So with few labels Giarratano does tell the earlier simulator from the null set, which it
cannot do without labels; with three draws the size of the difference is uncertain by nearly its own
amount. The null set's network is worse after one labelled region (0.802) than before any
(0.852), more clearly than the earlier simulator's (section 7). And a null set's pre-training is
not worth the same whatever its labels: the quick null set of the check, whose labels are a third as
dense, lost 0.3 to 2.0 points to scratch over the five k, where this one gains or holds level.

What a new simulator has to beat in this second test is the pre-trained column of the earlier
simulator, above all at k = 1, 2 and 5 on Giarratano, and by more than the spread between draws (0.01
to 0.04 there). Two sets are set against each other on the same draws (`code/report.py --pair`), not
through their two differences to scratch. Three draws will not resolve a difference of a point or
two; with a run of half a minute, ten draws on Giarratano are affordable and should be made for the
final comparison.

### 9.4 While a simulator is being developed: the development mode and its bar

The test parts are small (25 regions, 9 images, 50 eyes), and a simulator that is improved by looking
at its rows on them is fitted to them; the pilot of this project alone has 18 sets waiting. So every
choice between sets, and every change to a simulator that a score suggests, is to be made on the real
training and validation parts (`evaluate_simulated.py --dev`, section 6). They are unseen data for a
network that has seen no real label, and they hold more images (30 regions, 30 images, 150 eyes).
The test parts are scored once, at the end, for the few sets that were chosen.

The bar of this mode was computed once (`code/run_all.py --only dev_bar`; every score is in
`eval/results_dev.md`): the best filter with the parameters of its test-part record, the saved
networks of the earlier simulator, and the network of the null set. Primary score on the whole
development part and, after the slash, on the validation part alone:

| set, primary score | best filter: whole development part / validation part | NULL SET, U-Net | earlier simulator, U-Net | all real labels, U-Net: validation part |
|---|---|---|---|---|
| Giarratano, Dice | 0.861 / 0.848 (multi-scale vesselness) | 0.836 / 0.821 (3 seeds, +- 0.004 between them) | 0.839 / 0.826 (3 seeds, +- 0.002 between them) | 0.884 |
| OCTA-500, Dice | 0.812 / 0.802 (adaptive threshold) | 0.611 / 0.600 (3 seeds, +- 0.012 between them) | 0.791 / 0.789 (3 seeds, +- 0.002 between them) | 0.909 |
| ROSE-1 superficial, Dice | 0.740 / 0.719 (multi-scale vesselness) | 0.521 / 0.508 (2 seeds, +- 0.016 between them) | 0.687 / 0.668 (2 seeds, +- 0.001 between them) | 0.772 |
| ROSE-1 deep, cl-F1@3 | 0.367 / 0.353 (multi-scale vesselness) | 0.190 / 0.177 | 0.168 / 0.157 | 0.591 |

How to read it.

- The filter is optimistic on the whole development part: its parameters were searched on images of
  the training part (all 21 regions of Giarratano, 30 of the 140 eyes of OCTA-500, all 25 images of ROSE-1 superficial and 10 of the 25 images of ROSE-1 deep). Its number on the validation part is clean, but that
  part is small (9 regions, 5 images, 10 eyes). Read a simulated set against the filter on the
  validation part, and against the null set and the earlier simulator on the whole development part.
- The network trained on all real labels has no development score, because it was trained on the
  training part. Its primary score on the validation part, where its threshold was chosen, is the last
  column.
- The spread between trainings on the development parts (U-Net, 2,000 steps; the primary score of each seed on the whole development part, then the standard deviation between the seeds): Giarratano, null set, seeds 0, 1 and 2: 0.842 / 0.834 / 0.834 (SD 0.004); Giarratano, earlier simulator, seeds 0, 1 and 2: 0.837 / 0.839 / 0.841 (SD 0.002); Giarratano, set 'r2_fitted_loss_svc', seeds 0 and 1: 0.824 / 0.833 (SD 0.007); Giarratano, set 'r2_lobules_loss_svc', seeds 0 and 1: 0.848 / 0.842 (SD 0.004); Giarratano, set 'r2_sprouts_all_svc', seeds 0 and 1: 0.843 / 0.839 (SD 0.003); Giarratano, set 'r2_sprouts_loss_svc', seeds 0 and 1: 0.821 / 0.821 (SD 0.001); Giarratano, set 'r2_units_all_svc', seeds 0 and 1: 0.856 / 0.854 (SD 0.001); Giarratano, set 'r2_units_loss_svc', seeds 0 and 1: 0.842 / 0.840 (SD 0.002); OCTA-500, null set, seeds 0, 1 and 2: 0.615 / 0.598 / 0.622 (SD 0.012); OCTA-500, earlier simulator, seeds 0, 1 and 2: 0.788 / 0.791 / 0.793 (SD 0.002); OCTA-500, set 'pilot_trees_export_svc', seeds 0 and 1: 0.705 / 0.657 (SD 0.033); OCTA-500, set 'pilot_units_export_svc', seeds 0 and 1: 0.718 / 0.721 (SD 0.002); OCTA-500, set 'r2_fitted_loss_inner', seeds 0 and 1: 0.761 / 0.759 (SD 0.001); OCTA-500, set 'r2_fitted_loss_svc', seeds 0 and 1: 0.618 / 0.617 (SD 0.001); OCTA-500, set 'r2_lobules_loss_inner', seeds 0 and 1: 0.749 / 0.753 (SD 0.003); OCTA-500, set 'r2_lobules_loss_svc', seeds 0 and 1: 0.594 / 0.652 (SD 0.041); OCTA-500, set 'r2_sprouts_all_inner', seeds 0 and 1: 0.810 / 0.812 (SD 0.001); OCTA-500, set 'r2_sprouts_loss_inner', seeds 0 and 1: 0.763 / 0.768 (SD 0.003); OCTA-500, set 'r2_sprouts_loss_inner_large2', seeds 0 and 1: 0.865 / 0.864 (SD 0.001); OCTA-500, set 'r2_sprouts_loss_svc', seeds 0 and 1: 0.653 / 0.653 (SD 0.000); OCTA-500, set 'r2_units_all_inner', seeds 0 and 1: 0.806 / 0.805 (SD 0.001); OCTA-500, set 'r2_units_all_svc', seeds 0 and 1: 0.702 / 0.713 (SD 0.007); OCTA-500, set 'r2_units_loss_inner', seeds 0 and 1: 0.768 / 0.765 (SD 0.002); OCTA-500, set 'r2_units_loss_inner_large2', seeds 0 and 1: 0.862 / 0.858 (SD 0.003); OCTA-500, set 'r2_units_loss_svc', seeds 0 and 1: 0.674 / 0.679 (SD 0.003); ROSE-1 superficial, null set, seeds 0 and 1: 0.509 / 0.532 (SD 0.016); ROSE-1 superficial, earlier simulator, seeds 0 and 1: 0.687 / 0.688 (SD 0.001); ROSE-1 superficial, set 'pilot_trees_export_svc', seeds 0 and 1: 0.673 / 0.657 (SD 0.011); ROSE-1 superficial, set 'pilot_units_export_svc', seeds 0 and 1: 0.694 / 0.696 (SD 0.001); ROSE-1 superficial, set 'r2_fitted_loss_svc', seeds 0 and 1: 0.681 / 0.678 (SD 0.002); ROSE-1 superficial, set 'r2_lobules_loss_svc', seeds 0 and 1: 0.685 / 0.687 (SD 0.002); ROSE-1 superficial, set 'r2_sprouts_all_svc', seeds 0 and 1: 0.667 / 0.667 (SD 0.000); ROSE-1 superficial, set 'r2_sprouts_loss_svc', seeds 0 and 1: 0.669 / 0.669 (SD 0.000); ROSE-1 superficial, set 'r2_units_all_svc', seeds 0 and 1: 0.673 / 0.672 (SD 0.001); ROSE-1 superficial, set 'r2_units_loss_svc', seeds 0 and 1: 0.671 / 0.673 (SD 0.001). The trainings of the null set differ more from each other than those of the earlier
  simulator wherever both have several seeds: a row of the null set is a floor known to a point or so,
  and a set is clear of it only by more than that.
- The development parts give the same picture as the test parts for the methods of the bar (primary
  score; for a row with several seeds the seed-0 network, which is the one the test part has):

| set | method | development part (training and validation) | test part |
|---|---|---|---|
| Giarratano, Dice | best filter | 0.861 | 0.867 |
| Giarratano, Dice | NULL SET, U-Net | 0.842 (seed 0; 3 seeds: 0.836) | 0.852 |
| Giarratano, Dice | earlier simulator, U-Net | 0.837 (seed 0; 3 seeds: 0.839) | 0.846 |
| Giarratano, Dice | earlier simulator, full-resolution network | 0.838 | 0.848 |
| OCTA-500, Dice | best filter | 0.812 | 0.813 |
| OCTA-500, Dice | NULL SET, U-Net | 0.615 (seed 0; 3 seeds: 0.611) | 0.613 |
| OCTA-500, Dice | earlier simulator, U-Net | 0.788 (seed 0; 3 seeds: 0.791) | 0.785 |
| OCTA-500, Dice | earlier simulator, full-resolution network | 0.798 | 0.795 |
| OCTA-500, Dice | earlier simulator with the stroke label, U-Net | 0.831 | 0.830 |
| ROSE-1 superficial, Dice | best filter | 0.740 | 0.735 |
| ROSE-1 superficial, Dice | NULL SET, U-Net | 0.509 (seed 0; 2 seeds: 0.521) | 0.536 |
| ROSE-1 superficial, Dice | earlier simulator, U-Net | 0.687 (seed 0; 2 seeds: 0.687) | 0.671 |
| ROSE-1 deep, cl-F1@3 | best filter | 0.367 | 0.378 |
| ROSE-1 deep, cl-F1@3 | NULL SET, U-Net | 0.190 | 0.181 |
| ROSE-1 deep, cl-F1@3 | earlier simulator, U-Net | 0.168 | 0.155 |

  Development part minus test part lies between -0.027 (NULL SET, U-Net on ROSE-1 superficial) and +0.016 (earlier simulator, U-Net on ROSE-1 superficial) over these 15 rows; for half of the rows the two parts are 0.008 apart or less. The order of filter, null set and earlier simulator is the same on both parts wherever two of them are more than a point apart.

What to do with a set in this mode. Run it with `--dev`, at the 2,000 steps of every set and with two
or three seeds; read it against the null set and the earlier simulator on the whole development part
and against the filter on the validation part; and read a difference of less than about a point of
Dice between two sets as nothing (section 11, point 7). Set its label rules from the training parts
only (section 6). There are no few-label runs in this mode. When the choice is made, the chosen sets
are run once without `--dev`: their saved networks are scored on the test parts without being trained
again, and `--few-labels` adds the second test.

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

1. Giarratano cannot be split by subject. The files carry numbers only; the inventory says so, and the
   statement in the task that it gives the mapping to the 11 participants is mistaken. The split is by
   scan, reconstructed from shared pixel lines, and contiguous in the numbering (section 2). If the
   authors can supply the participant of each file the split should be made again.
2. The machine was crowded, and it restarted near the end (section 8). No run failed and no record was
   lost, but the last queue had to be started a second time, and every time in the tables is a time
   under load. The full-resolution network did not get all its planned runs (section 8).
3. ROSE-1 deep: the planned reference had not converged, and the set is a weak test.
   (a) With the planned 1,500 steps the U-Net on all labels finds the labelled capillaries (cl-rec@3
   0.920) and as many again outside the ring (cl-prec@3
   0.493, cl-F1@3 0.627, ROSE-code Dice
   0.465). Two runs made afterwards show that this is under-training:
   3,000 steps from scratch give cl-F1@3 0.744 (ROSE-code Dice
   0.639), and 1,500 steps starting from the earlier simulator's weights give
   0.752 (0.674; published networks trained on all labels: 0.66 to
   0.71). The planned row stays the reference of the tables because it was fixed beforehand; the two
   later runs are listed under the table as extra runs, and they are the numbers to keep in mind.
   Eight of the 15 few-label runs from scratch on this set did not converge either (section 9.3).
   From-scratch runs on this set need at least 3,000 steps.
   (b) The label marks only the capillaries around the avascular zone, so a method that finds every
   deep capillary is wrong by it almost everywhere; and inside the labelled zone the three-pixel
   tolerance is too wide to separate methods: outside the zone's line-free centre about four fifths of
   its pixels (0.79 on the nine test images) lie within three pixels of a labelled line, and the
   network trained on the earlier simulator's images alone, which
   marks 0.419 of the whole image, scores 0.896
   in zone against 0.879 for the planned reference. For a simulated deep slab
   read cl-rec@1 and the predicted fraction in zone beside cl-rec@3. A deep-slab test worth the name
   needs labels of the whole image.
   (c) The thresholds of the better runs on this set sit at the upper end of the grid (0.95); a finer
   grid above 0.9 might add a little.
4. The earlier simulator's published OCTA-500 value is not reached here with its authors' label cut
   (U-Net 0.785, full-resolution network 0.795, against 0.841
   to 0.866); its Giarratano and ROSE-1 values are (section 9.2). With strokes of constant width as the label the same images give 0.830; the rest of
   the distance (network, resolution, post-processing, folds) was not traced.
5. cl-F1@3 is near 1 for any dense prediction on Giarratano and inside the labelled zone of ROSE-1
   deep (section 3). cl-F1@1 and clDice are the scores to read there.
6. With one labelled region of Giarratano the threshold chosen on that region sits at the lower end of
   the grid (0.05) when the region is a foveal one: the network has learned from one image that most
   pixels are background, and no threshold corrects that. It is part of what "one label" means and
   shows in the spread between draws.
7. One training per row in the test tables for all-label and simulated-only runs: the spread given
   there is over test images. What a second training changes has been measured since for the rows
   "simulated set only" (section 4, seeds; section 9.4): between seeds 0.002 to 0.003 in Dice for the
   earlier simulator's set and up to a point or so for the null set, and about a point for three
   times the steps, up on one set and down on another. So simulated sets are to be
   compared at the same number of steps and with two or three seeds each, and a difference between
   two sets of less than about a point in Dice (0.03 in cl-F1@3 on the nine deep-complex images) is
   to be read as nothing.
8. The learning rate for training further is a compromise between two sets that want opposite things
   (section 7). A simulator whose network already matches the label policy of the test would profit
   from a lower rate than 3e-4 on OCTA-500 as well; the comparison between simulators is fair, the
   absolute size of a gain is tied to this choice. On Giarratano the tie is strong: with the first
   rate, 1e-3, the gain at one to five regions was absent (-0.007, -0.007, +0.003
   on two draws), and that was seen on test regions before the rate was chosen again on validation
   parts.
9. The OCTA-500 copy was not compared with the official files (the research pass compared it with the
   repository it comes from). The image files have 81 to 167 distinct grey values, so they may have
   been processed by the repository's authors. And the copy holds one eye twice (found by the check of
   the harness): identifiers 10333 and 10388, both in the training part, are the same image byte for
   byte with two different labels, so the training part has 139 distinct eyes. The two labels agree
   with a Dice of 0.952: the only measurement there is of how well this label repeats, on one image.
10. ROSE: numbers measured on it are in the tables and may be published with a citation of Ma et al.
    2021; pictures that show its images are only in `restricted/_sheets/eval/`; no weights of a
    network that saw ROSE labels or images were saved (the only saved weights, `eval/weights/`, come
    from runs on simulated images alone).
11. Test images were seen before some settings were fixed. As far as the records show no setting was
    picked by its test score, but the test parts were not untouched when the plan took its final form:
    (a) OCTA-500: the first full run (3,000 steps) and six few-label pilot runs were scored on the 50
    test eyes before the sizes of the runs were fixed (sections 7 and 8); the sizes were then set
    below the pilots' best, for time.
    (b) Giarratano: the runs with the first learning rate for training further (point 8).
    (c) The first start of the queue (21:28) scored the eight filter rows and three U-Nets on all
    labels under an earlier rule for ties between thresholds and narrower filter grids. Why the two
    were changed is not recorded beyond the comment on ties in `code/train.py`; the rows moved by at
    most 0.004 in Dice, in both directions (`eval/runs_superseded/`; the deep complex
    apart, section 4).
    (d) The two extra runs on the deep complex were made after its planned row had been seen
    (point 3).
    (e) The filter rows were made a third time, with the joint search (point 13), after the rows of
    the search in two steps had stood in the tables and had been read. The new parameters come from
    training images alone and the reason for the change is a fault that shows on the training
    images (a search that cannot be worse there), but the decision to search again was taken with
    test rows in view, as with the learning rate.
    A final comparison of simulators should be run with the settings as they now stand and without
    further changes.
12. Numbers typed by hand. Most numbers of this text are filled in from `results.json` when it is
    written out (`code/fill_protocol.py`). The others (counts, ranges, pilot values, facts about the
    data) are recomputed from the run records and the data by `code/check_protocol.py`, which fails
    if a sentence and its number disagree. When that check was first made, after the restart, these
    sentences of the earlier text did not hold and were corrected: pre-training lowered Dice on
    ROSE-1 superficial "in every draw" (in 13 of the 15 pairs); "4.5 of the 12 points" for the
    stroke label (4.6); training further made the network worse "with one or two
    labelled regions" (measured for one only); "within one to three Dice points of all labels"
    (1.2 to 3.4); "four fifths of the ring's pixels" (true of the
    zone without its line-free centre, 0.53 of the whole zone); pre-training "adds nothing" from one
    image on (a point on OCTA-500 up to k = 5). Three values were off in the last digit: two pilot
    values of section 7 (0.880 and 0.893 for 0.879 and 0.892) and the share of the centre-line pixels
    inside `thick_gt` (47 for 48 %). Two things were added that the earlier text left out: what the
    first learning rate gave on Giarratano (section 7), and which pilot runs were scored on test
    images (point 11). And "the two networks agree" was made exact once the full-resolution network
    had run on OCTA-500 (section 9.3).
13. The check of the harness, and what was changed after it (third session, 3 December). An
    independent check (`eval/check/`; its verdict: ready with caveats) trained four runs again and
    got the records bit for bit, made the two Giarratano rows again with code of its own, and found
    no leak and no error in the scores. It corrected the layout check of a simulated set, a tag that
    collided with the from-scratch records and two checks of `code/check_protocol.py`, and it named
    six caveats. What became of each:
    (1) The row "best filter" was too low. `filters.py` chose parameters and cut without the removal
    of small components and tried the smallest component only afterwards. The search is now joint
    (section 4), and the eight filter rows were made again; the records of the search in two steps
    are kept in `eval/runs_superseded/filter_search_two_step/`:

| set | filter | score on the training images: two steps -> joint | test score: two steps -> joint | test images on which the joint row is better | parameters now (cut, smallest component) |
|---|---|---|---|---|---|
| Giarratano (Dice) | adaptive threshold | 0.860 -> 0.860 | 0.840 -> 0.840 | the same parameters | sigma_pre 0.0, sigma_win 64.0 (-0.1, 3 px) |
| Giarratano (Dice) | vesselness | 0.866 -> 0.867 | 0.868 -> 0.867 | 9 of 25 | sigmas [0.5, 1.0], beta 1.0, c_rel 0.25 (0.15, 10 px) |
| OCTA-500 (Dice) | adaptive threshold | 0.794 -> 0.814 | 0.800 -> 0.813 | 39 of 50 | sigma_pre 0.5, sigma_win 8.0 (0.9, 40 px) |
| OCTA-500 (Dice) | vesselness | 0.790 -> 0.810 | 0.794 -> 0.811 | 39 of 50 | sigmas [1.0, 2.0, 3.0], beta 1.0, c_rel 0.5 (0.3, 20 px) |
| ROSE-1 superficial (Dice) | adaptive threshold | 0.709 -> 0.713 | 0.703 -> 0.710 | 8 of 9 | sigma_pre 1.0, sigma_win 4.0 (0.3, 40 px) |
| ROSE-1 superficial (Dice) | vesselness | 0.738 -> 0.744 | 0.723 -> 0.735 | 9 of 9 | sigmas [1.0, 2.0, 3.0], beta 0.5, c_rel 0.5 (0.1, 20 px) |
| ROSE-1 deep (cl-F1@3) | adaptive threshold | 0.233 -> 0.363 | 0.255 -> 0.364 | 9 of 9 | sigma_pre 1.0, sigma_win 2.0 (0.3, 40 px) |
| ROSE-1 deep (cl-F1@3) | vesselness | 0.291 -> 0.380 | 0.291 -> 0.378 | 8 of 9 | sigmas [1.0], beta 1.0, c_rel 0.5 (0.2, 40 px) |

    The joint search ends at the largest component size that the grid offers (40 px) for the adaptive threshold on OCTA-500, adaptive threshold on ROSE-1 superficial, adaptive threshold on ROSE-1 deep and vesselness on ROSE-1 deep. The check tried sizes up to 320 px on OCTA-500 and ROSE-1 superficial and found
    no better filter there. On the deep complex a longer grid would probably give more: with
    parameters and cut kept, a smallest component of 80 px lifts the adaptive threshold's score on
    the ten training images of the search from 0.363 to 0.397 (the vesselness filter's falls from
    0.380 to 0.360), so the best filter of that set may still be about two points too low. The grid
    was left as section 4 states it. The sentence of the earlier text that the full-resolution
    network trained on the earlier simulator's set was "level with" the filter on OCTA-500
    (0.005 below the old row) did not survive: against the present row it is
    0.018 below (section 9.3).
    (2) The tables had no null row. The null set (section 6) now has a row in every table, on all
    four tests without real labels and on Giarratano with few labels. Its rows changed how two tests
    are read (section 9.3): without labels Giarratano cannot tell the earlier simulator from a set
    without anatomy, and on ROSE-1 superficial the floor depends on which curves a null set traces.
    (3) Every simulated set was scored on the test images, with many sets waiting. The command has a
    development mode that scores on the real training and validation parts, with its own records,
    its own tables and its own bar (sections 6 and 9.4); the test parts are for the final comparison.
    (4) A row "simulated set only" was one training of 2,000 steps. The command takes seeds, the
    tables give the mean and the spread over them, every row states its steps (section 6), and the
    spread that the check measured is quoted in section 4; the number of steps is unchanged.
    (5) With few labels the tables gave each set's difference to scratch only. `code/report.py --pair`
    adds the difference between two sets on the same draws (sections 7 and 9.3).
    (6) Data. Giarratano is split by scan (point 1), the OCTA-500 copy is provisional and holds one
    eye twice (point 9), ROSE-1 deep is a weak test with an under-trained planned reference (point 3):
    none of this can be mended from here. The loose sentence on where the deep-complex label lies is
    corrected (section 2), and section 6 now says that label rules of simulated sets are to be set
    from training parts only; the pilot's notes had quoted label fractions of test parts beside those
    of the training parts.
