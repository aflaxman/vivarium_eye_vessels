### 9.1 The human ceiling

Giarratano. The data set's paper gives Cohen's kappa 0.77 between two graders and 0.80 for one grader
twice (20 regions each). At the label fraction of this set that is a Dice of about 0.86 and 0.88
(Dice = 1 - (1 - kappa)(1 - p) for equal label fractions p; prior_work_verified.md, correction 8).
The public files allow one more measurement, made here (`code/giarratano_shared_lines.py`,
`eval/giarratano_shared_lines.json`): neighbouring regions share a line of pixels and each region was
labelled on its own, so 34 lines of 91 pixels were labelled twice by the same rater. The rater's two labels
agree with a Dice of {SHARED_DICE} (kappa {SHARED_KAPPA}; {SHARED_AGREE} % of the 3,094 pixels; on the
17 lines of the test side {SHARED_TEST_DICE}). These are border pixels, where a rater sees least, so it
is a lower bound of the rater's consistency; it lands on the same value as the paper's two graders. A Dice
above about 0.86 against this label measures agreement with one rater's habits, not accuracy. The
U-Net trained on the rater's labels reaches {GIARRATANO_SUP_UNET_DICE}; the tuned vesselness filter, at
{GIARRATANO_VESSEL_DICE}, is already at the ceiling. On this set Dice cannot show that a simulator is
better than a filter. What can: clDice (filter {GIARRATANO_VESSEL_CLDICE}, all labels
{GIARRATANO_SUP_UNET_CLDICE}), cl-F1@1 ({GIARRATANO_VESSEL_CL_F1_T1} and
{GIARRATANO_SUP_UNET_CL_F1_T1}), the predicted against the labelled fraction, and the few-label curve. But
none of the label-free scores credits anatomy on this set: the null set of section 9.3, which holds
none, reaches the filter in clDice ({GIARRATANO_NULL_UNET_CLDICE}) and passes it in cl-F1@1 ({GIARRATANO_NULL_UNET_CL_F1_T1}).

ROSE-1 and OCTA-500. No agreement between graders is published for either; there is no ceiling to
quote. For OCTA-500 the copy holds one accident that says a little: one eye is in the training part
twice, with two labels, and the two agree with a Dice of 0.952 (section 11, point 9). One image is no
ceiling, but the network trained on all labels ({OCTA500_3M_SUP_UNET_DICE}) is not far below what a second labelling of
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
| OCTA-500 3 mm, eyes 10451-10500, Dice | U-Net 0.9102 (LSENet 2026, Table 1) and 0.9204 (the data set's paper, Table S4, several projections as input); 0.9115 for a full-resolution network of 0.12 M parameters (Ning 2024) | U-Net {OCTA500_3M_SUP_UNET_DICE}; full-resolution network {OCTA500_3M_SUP_FRNET_DICE} |
| Giarratano, 25 test regions, Dice | U-Net 0.89; adaptive threshold 0.86; OOF 0.86 (the data set's paper, Table 1; which 25 regions is not published) | U-Net {GIARRATANO_SUP_UNET_DICE}; full-resolution network {GIARRATANO_SUP_FRNET_DICE}; adaptive threshold {GIARRATANO_ADAPT_DICE}; vesselness {GIARRATANO_VESSEL_DICE} |
| ROSE-1 superficial, `gt`, Dice | U-Net 0.7116, OCTA-Net 0.7697 (ROSE paper, Table I); 0.7903 with 68 k parameters (Galdran 2022) | U-Net {ROSE1_SVC_SUP_UNET_DICE}; full-resolution network {ROSE1_SVC_SUP_FRNET_DICE} |
| ROSE-1 deep, ROSE-code Dice | U-Net 0.6605, OCTA-Net 0.7074 (ROSE paper, Table II); 0.7082 (Galdran 2022); COSFIRE filter 0.2405 | U-Net {ROSE1_DVC_SUP_UNET_DICE_ROSE_TOL} as planned, {EXTRA_DVC3000_DICE_ROSE_TOL} with twice the steps, {EXTRA_DVCPRE_DICE_ROSE_TOL} after pre-training (extra runs); filters {ROSE1_DVC_ADAPT_DICE_ROSE_TOL} and {ROSE1_DVC_VESSEL_DICE_ROSE_TOL} |

On three of the four our small U-Net is at the published level. On the deep complex the planned run
is far below it and the two extra runs are near it (section 11, point 3).

Must not be set beside ours:

- Kreitner et al. 2024, Table IV, every row (supervised 0.912 / 0.717 / 0.907; filters 0.807 and
  0.734 on OCTA-500; synthetic training 0.841 to 0.866, 0.650 to 0.670, 0.842 to 0.845): five folds
  over all images, an nnU-Net at four times the image resolution, small components removed, filters
  tuned per fold. That our U-Net on their public images gives {GIARRATANO_SIM_UNET_DICE} on Giarratano
  and {ROSE1_SVC_SIM_UNET_DICE} on ROSE-1 superficial, where they report 0.842 to 0.845 and 0.650 to
  0.670, is reassuring and no more; on OCTA-500 it gives {OCTA500_3M_SIM_UNET_DICE}, not their 0.841 to
  0.866 (section 11, point 4).
- LSENet 2026 on "ROSE-1 SVC" (U-Net 0.8675, best 0.8822) and SAM-OCTA on "ROSE" (0.83 to 0.84): not
  the `gt` label. A U-Net trained on `thick_gt` alone and scored against it gives Dice {THICK_DICE}
  (clDice {THICK_CLDICE}) in this code (`runs/extra__sup__rose1_svc_thick__unet.json`), which is where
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
| Giarratano, Dice / clDice | {GIARRATANO_BEST_DICE} / {GIARRATANO_BEST_CLDICE} ({GIARRATANO_BEST_NAME}) | {GIARRATANO_NULL_UNET_DICE} / {GIARRATANO_NULL_UNET_CLDICE} | {GIARRATANO_SIM_UNET_DICE} / {GIARRATANO_SIM_UNET_CLDICE} | {GIARRATANO_SUP_UNET_DICE} / {GIARRATANO_SUP_UNET_CLDICE} |
| ROSE-1 superficial, Dice / clDice / cl-F1@3 | {ROSE1_SVC_BEST_DICE} / {ROSE1_SVC_BEST_CLDICE} / {ROSE1_SVC_BEST_CL_F1} ({ROSE1_SVC_BEST_NAME}) | {ROSE1_SVC_NULL_UNET_DICE} / {ROSE1_SVC_NULL_UNET_CLDICE} / {ROSE1_SVC_NULL_UNET_CL_F1} | {ROSE1_SVC_SIM_UNET_DICE} / {ROSE1_SVC_SIM_UNET_CLDICE} / {ROSE1_SVC_SIM_UNET_CL_F1} | {ROSE1_SVC_SUP_UNET_DICE} / {ROSE1_SVC_SUP_UNET_CLDICE} / {ROSE1_SVC_SUP_UNET_CL_F1} |
| OCTA-500 3 mm, Dice / clDice | {OCTA500_3M_ADAPT_DICE} / {OCTA500_3M_ADAPT_CLDICE} (adaptive threshold); {OCTA500_3M_VESSEL_DICE} / {OCTA500_3M_VESSEL_CLDICE} (vesselness) | {OCTA500_3M_NULL_UNET_DICE} / {OCTA500_3M_NULL_UNET_CLDICE} | {OCTA500_3M_SIM_UNET_DICE} / {OCTA500_3M_SIM_UNET_CLDICE} | {OCTA500_3M_SUP_UNET_DICE} / {OCTA500_3M_SUP_UNET_CLDICE} |
| ROSE-1 deep, cl-F1@3 / cl-rec@3 / cl-F1@3 in zone | {ROSE1_DVC_BEST_CL_F1} / {ROSE1_DVC_BEST_CL_RECALL} / {ROSE1_DVC_BEST_ZONE_CL_F1} ({ROSE1_DVC_BEST_NAME}) | {ROSE1_DVC_NULL_UNET_CL_F1} / {ROSE1_DVC_NULL_UNET_CL_RECALL} / {ROSE1_DVC_NULL_UNET_ZONE_CL_F1} | {ROSE1_DVC_SIM_UNET_CL_F1} / {ROSE1_DVC_SIM_UNET_CL_RECALL} / {ROSE1_DVC_SIM_UNET_ZONE_CL_F1} | {ROSE1_DVC_SUP_UNET_CL_F1} / {ROSE1_DVC_SUP_UNET_CL_RECALL} / {ROSE1_DVC_SUP_UNET_ZONE_CL_F1} |

The filter rows are those of the joint search (section 4). With the search in two steps the best
filters stood at {GIARRATANO_VESSEL_OLD_PRIMARY} (Giarratano), {ROSE1_SVC_VESSEL_OLD_PRIMARY} (ROSE-1 superficial), {OCTA500_3M_ADAPT_OLD_PRIMARY} (OCTA-500) and {ROSE1_DVC_VESSEL_OLD_PRIMARY}
(ROSE-1 deep); section 11, point 13, has the whole comparison.

The earlier simulator against the filter. It is ahead of the filters only where width does not count
(clDice on OCTA-500, cl-F1@3 on ROSE-1 superficial, where it is also ahead of the network trained on
all labels). The differences are not noise between test images: the filter is better on
{GIARRATANO_UNET_FILTER_WINS} regions of Giarratano, on {ROSE1_SVC_UNET_FILTER_WINS} images of ROSE-1 superficial and on
{OCTA500_3M_UNET_FILTER_WINS} eyes of OCTA-500 (tables of differences in `results.md`). The pixel fractions say why it
loses Dice: it marks {OCTA500_3M_SIM_UNET_PRED_FRACTION} of the OCTA-500 pixels where the graders mark
{OCTA500_3M_SIM_UNET_LABEL_FRACTION} (its wide vessels are wider than their strokes) and
{ROSE1_SVC_SIM_UNET_PRED_FRACTION} of the ROSE-1 pixels against {ROSE1_SVC_SIM_UNET_LABEL_FRACTION} (it
finds capillaries the graders left out).

How much of that is label policy was checked once. With the same 500 images and a label of strokes
of constant width (section 5, `kreitner2024_strokes`) the OCTA-500 Dice rises from
{OCTA500_3M_SIM_UNET_DICE} to {STROKE_DICE} (clDice {STROKE_CLDICE}, predicted fraction {STROKE_PRED}):
{STROKE_GAIN_POINTS} of the {SUP_GAP_POINTS} points to the network trained on all labels were the label, not the images, and with
the stroke label the earlier simulator's images are above both filters ({STROKE_DICE} against {OCTA500_3M_ADAPT_DICE} and
{OCTA500_3M_VESSEL_DICE}). For a simulator of ours this
is the cheapest gain there is: export, for the large-vessel policy, centre lines drawn 2.3 pixels
wide, not lumens.

NULLSET-PLACEHOLDER

A new simulator passes the first test on a set when its row is above the best filter and above the
earlier simulator's rows (on OCTA-500 the stroke-label row) in Dice and in clDice, with a predicted
fraction near the labelled one, and when the distance to the null set's row is more than seeds and
steps explain (a point; section 11, point 7). Reaching the earlier simulator alone proves little, and
on a test where the null set reaches it, it proves nothing.

{NETWORKS_AGREE} NETWORKS-PLACEHOLDER

Few labels (U-Net; mean over three draws; the difference is pre-trained minus scratch on the same
draws, +- its standard deviation over the draws):

| k | Giarratano, Dice: scratch / pre-trained / difference | OCTA-500, Dice | ROSE-1 superficial, Dice | ROSE-1 deep, cl-F1@3 |
|---|---|---|---|---|
| 1 | {GIARRATANO_FEW1_SCRATCH} / {GIARRATANO_FEW1_PRE} / {GIARRATANO_GAIN1} | {OCTA500_3M_FEW1_SCRATCH} / {OCTA500_3M_FEW1_PRE} / {OCTA500_3M_GAIN1} | {ROSE1_SVC_FEW1_SCRATCH} / {ROSE1_SVC_FEW1_PRE} / {ROSE1_SVC_GAIN1} | {ROSE1_DVC_FEW1_SCRATCH} / {ROSE1_DVC_FEW1_PRE} / {ROSE1_DVC_GAIN1} |
| 2 | {GIARRATANO_FEW2_SCRATCH} / {GIARRATANO_FEW2_PRE} / {GIARRATANO_GAIN2} | {OCTA500_3M_FEW2_SCRATCH} / {OCTA500_3M_FEW2_PRE} / {OCTA500_3M_GAIN2} | {ROSE1_SVC_FEW2_SCRATCH} / {ROSE1_SVC_FEW2_PRE} / {ROSE1_SVC_GAIN2} | {ROSE1_DVC_FEW2_SCRATCH} / {ROSE1_DVC_FEW2_PRE} / {ROSE1_DVC_GAIN2} |
| 5 | {GIARRATANO_FEW5_SCRATCH} / {GIARRATANO_FEW5_PRE} / {GIARRATANO_GAIN5} | {OCTA500_3M_FEW5_SCRATCH} / {OCTA500_3M_FEW5_PRE} / {OCTA500_3M_GAIN5} | {ROSE1_SVC_FEW5_SCRATCH} / {ROSE1_SVC_FEW5_PRE} / {ROSE1_SVC_GAIN5} | {ROSE1_DVC_FEW5_SCRATCH} / {ROSE1_DVC_FEW5_PRE} / {ROSE1_DVC_GAIN5} |
| 10 | {GIARRATANO_FEW10_SCRATCH} / {GIARRATANO_FEW10_PRE} / {GIARRATANO_GAIN10} | {OCTA500_3M_FEW10_SCRATCH} / {OCTA500_3M_FEW10_PRE} / {OCTA500_3M_GAIN10} | {ROSE1_SVC_FEW10_SCRATCH} / {ROSE1_SVC_FEW10_PRE} / {ROSE1_SVC_GAIN10} | {ROSE1_DVC_FEW10_SCRATCH} / {ROSE1_DVC_FEW10_PRE} / {ROSE1_DVC_GAIN10} |
| 20 | {GIARRATANO_FEW20_SCRATCH} / {GIARRATANO_FEW20_PRE} / {GIARRATANO_GAIN20} | {OCTA500_3M_FEW20_SCRATCH} / {OCTA500_3M_FEW20_PRE} / {OCTA500_3M_GAIN20} | {ROSE1_SVC_FEW20_SCRATCH} / {ROSE1_SVC_FEW20_PRE} / {ROSE1_SVC_GAIN20} | {ROSE1_DVC_FEW20_SCRATCH} / {ROSE1_DVC_FEW20_PRE} / {ROSE1_DVC_GAIN20} |
| no real label / all real labels | {GIARRATANO_SIM0_UNET_DICE} / {GIARRATANO_SUP_UNET_DICE} | {OCTA500_3M_SIM0_UNET_DICE} / {OCTA500_3M_SUP_UNET_DICE} | {ROSE1_SVC_SIM0_UNET_DICE} / {ROSE1_SVC_SUP_UNET_DICE} | {ROSE1_DVC_SIM0_UNET_PRIMARY} / {ROSE1_DVC_SUP_UNET_CL_F1} |

Giarratano (capillary level). Pre-training on the earlier simulator's images is worth
{GIARRATANO_GAIN1}, {GIARRATANO_GAIN2} and {GIARRATANO_GAIN5} in Dice with 1, 2 and 5 labelled regions
and nothing from 10 regions on (ten regions are about the area of one 3 mm image). The spread between
draws is as large as the gain: three draws show the direction, not the size. And the gain hangs on the
learning rate for training further: with the first rate tried there was none (section 7). Two further readings:
the pre-trained network that has seen no real label ({GIARRATANO_SIM0_UNET_DICE}) is as good as the one
trained further on one region ({GIARRATANO_FEW1_PRE}), so the first label adds nothing; and from
scratch it takes between two and five regions to reach the label-free network. clDice moves with Dice
({GIARRATANO_GAIN1_CLDICE} at k = 1, {GIARRATANO_GAIN20_CLDICE} at k = 20).

OCTA-500 (large vessels). One labelled image from scratch gives {OCTA500_3M_FEW1_SCRATCH}: nine points
above the earlier simulator without labels and three below all 140 labelled images. Pre-training adds
about one point up to k = 5 ({OCTA500_3M_GAIN1} at k = 1) and nothing at k = 20, and one point is what
longer training from scratch would add as well (section 7). For this label, in this code, pre-training
on simulated images has almost no room; what a simulator can show on OCTA-500 is its label-free row.

ROSE-1 superficial. One labelled image from scratch gives {ROSE1_SVC_FEW1_SCRATCH}: eight points above
the earlier simulator without labels and two below all 25 labelled images. Pre-training on the earlier
simulator's set does not help Dice at any k; it costs a little ({ROSE1_SVC_GAIN1} at k = 1,
{ROSE1_SVC_GAIN20} at k = 20): the difference is negative in {ROSE1_SVC_NEG_PAIRS} pairs of runs, and in
every draw from k = 5 on. The centre-line scores do not lose: clDice differs by +0.000 to +0.003 and
cl-F1@3 by +0.002 to +0.007 over the five k. The likely reason for the loss in Dice is the label
policy of the earlier simulator's set, with wider strokes and more capillaries than the graders
traced, which has to be unlearned. The one published gain of this kind (Menten et al. 2022: two Dice
points on ROSE-1 with 32 real images) is not seen with these images in this code.

ROSE-1 deep. Here the two halves differ widely, and the reason is the from-scratch half. Trained from
scratch on these sparse centre-line labels for 500 to 1,000 steps, 8 of the 15 runs had not converged:
they mark 10 to 24 % of the image where the label, grown to strokes, marks 3 %, and score 0.20 to
0.35; the other seven score 0.52 to 0.65. Started from the earlier simulator's weights every run
converges ({ROSE1_DVC_FEW1_PRE} at k = 1, {ROSE1_DVC_FEW20_PRE} at k = 20; spread between draws 0.01 to
0.03; ROSE-code Dice 0.59 to 0.65). The difference in the table is therefore a gain in the
reliability and speed of training on few, sparse labels, earned with images that do not even show
the deep slab. How much of it would remain against from-scratch runs trained to convergence was not
measured; with all 25 labels the two are level ({EXTRA_DVC3000_CL_F1} after 3,000 steps from scratch,
{EXTRA_DVCPRE_CL_F1} after 1,500 steps from the pre-trained weights).

Across the three sets with mask labels the picture is the same: one labelled 3 mm image, or ten
regions of Giarratano, brings a small U-Net within {ONE_IMAGE_SHORT_MIN} to {ONE_IMAGE_SHORT_MAX} Dice points of all labels, and from
there on pre-training on the earlier simulator's images adds a point at most (OCTA-500) or nothing. Segmentation of en face vessels
under these label policies is a task with little room for pre-training once a single labelled image
exists. Room is left below one image (Giarratano, one to five regions), in the label-free rows, and
where labels are sparse and training is hard (the deep complex).

NULLFEW-PLACEHOLDER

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

{DEV_BAR_TABLE}

DEVMODE-PLACEHOLDER

What to do with a set in this mode. Run it with `--dev`, at the 2,000 steps of every set and with two
or three seeds; read it against the null set and the earlier simulator on the whole development part
and against the filter on the validation part; and read a difference of less than about a point of
Dice between two sets as nothing (section 11, point 7). Set its label rules from the training parts
only (section 6). There are no few-label runs in this mode. When the choice is made, the chosen sets
are run once without `--dev`: their saved networks are scored on the test parts without being trained
again, and `--few-labels` adds the second test.
