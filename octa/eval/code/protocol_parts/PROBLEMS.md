1. Giarratano cannot be split by subject. The files carry numbers only; the inventory says so, and the
   statement in the task that it gives the mapping to the 11 participants is mistaken. The split is by
   scan, reconstructed from shared pixel lines, and contiguous in the numbering (section 2). If the
   authors can supply the participant of each file the split should be made again.
2. The machine was crowded, and it restarted near the end (section 8). No run failed and no record was
   lost, but the last queue had to be started a second time, and every time in the tables is a time
   under load. {FRNET_SHORT} (section 8).
3. ROSE-1 deep: the planned reference had not converged, and the set is a weak test.
   (a) With the planned 1,500 steps the U-Net on all labels finds the labelled capillaries (cl-rec@3
   {ROSE1_DVC_SUP_UNET_CL_RECALL}) and as many again outside the ring (cl-prec@3
   {ROSE1_DVC_SUP_UNET_CL_PRECISION}, cl-F1@3 {ROSE1_DVC_SUP_UNET_CL_F1}, ROSE-code Dice
   {ROSE1_DVC_SUP_UNET_DICE_ROSE_TOL}). Two runs made afterwards show that this is under-training:
   3,000 steps from scratch give cl-F1@3 {EXTRA_DVC3000_CL_F1} (ROSE-code Dice
   {EXTRA_DVC3000_DICE_ROSE_TOL}), and 1,500 steps starting from the earlier simulator's weights give
   {EXTRA_DVCPRE_CL_F1} ({EXTRA_DVCPRE_DICE_ROSE_TOL}; published networks trained on all labels: 0.66 to
   0.71). The planned row stays the reference of the tables because it was fixed beforehand; the two
   later runs are listed under the table as extra runs, and they are the numbers to keep in mind.
   Eight of the 15 few-label runs from scratch on this set did not converge either (section 9.3).
   From-scratch runs on this set need at least 3,000 steps.
   (b) The label marks only the capillaries around the avascular zone, so a method that finds every
   deep capillary is wrong by it almost everywhere; and inside the labelled zone the three-pixel
   tolerance is too wide to separate methods: outside the zone's line-free centre about four fifths of
   its pixels (0.79 on the nine test images) lie within three pixels of a labelled line, and the
   network trained on the earlier simulator's images alone, which
   marks {ROSE1_DVC_SIM_UNET_PRED_FRACTION} of the whole image, scores {ROSE1_DVC_SIM_UNET_ZONE_CL_F1}
   in zone against {ROSE1_DVC_SUP_UNET_ZONE_CL_F1} for the planned reference. For a simulated deep slab
   read cl-rec@1 and the predicted fraction in zone beside cl-rec@3. A deep-slab test worth the name
   needs labels of the whole image.
   (c) The thresholds of the better runs on this set sit at the upper end of the grid (0.95); a finer
   grid above 0.9 might add a little.
4. The earlier simulator's published OCTA-500 value is not reached here with its authors' label cut
   (U-Net {OCTA500_3M_SIM_UNET_DICE}, full-resolution network {OCTA500_3M_SIM_FRNET_DICE}, against 0.841
   to 0.866); its Giarratano and ROSE-1 values are (section 9.2). With strokes of constant width as the label the same images give {STROKE_DICE}; the rest of
   the distance (network, resolution, post-processing, folds) was not traced.
5. cl-F1@3 is near 1 for any dense prediction on Giarratano and inside the labelled zone of ROSE-1
   deep (section 3). cl-F1@1 and clDice are the scores to read there.
6. With one labelled region of Giarratano the threshold chosen on that region sits at the lower end of
   the grid (0.05) when the region is a foveal one: the network has learned from one image that most
   pixels are background, and no threshold corrects that. It is part of what "one label" means and
   shows in the spread between draws.
7. One training per row in the test tables for all-label and simulated-only runs: the spread given
   there is over test images. What a second training changes has been measured since for the rows
   "simulated set only" (section 4, seeds; section 9.4): between seeds {CHECK_SEED_SD_MIN} to {CHECK_SEED_SD_MAX} in Dice for the
   earlier simulator's set and up to a point or so for the null set, and about a point for three
   times the steps, up on one set and down on another. So simulated sets are to be
   compared at the same number of steps and with two or three seeds each, and a difference between
   two sets of less than about a point in Dice (0.03 in cl-F1@3 on the nine deep-complex images) is
   to be read as nothing.
8. The learning rate for training further is a compromise between two sets that want opposite things
   (section 7). A simulator whose network already matches the label policy of the test would profit
   from a lower rate than 3e-4 on OCTA-500 as well; the comparison between simulators is fair, the
   absolute size of a gain is tied to this choice. On Giarratano the tie is strong: with the first
   rate, 1e-3, the gain at one to five regions was absent ({LR1E3_GAIN1}, {LR1E3_GAIN2}, {LR1E3_GAIN5}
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
    most {SUPERSEDED_MAX_DIFF} in Dice, in both directions (`eval/runs_superseded/`; the deep complex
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
    ROSE-1 superficial "in every draw" (in {ROSE1_SVC_NEG_PAIRS} pairs); "4.5 of the 12 points" for the
    stroke label ({STROKE_GAIN_POINTS}); training further made the network worse "with one or two
    labelled regions" (measured for one only); "within one to three Dice points of all labels"
    ({ONE_IMAGE_SHORT_MIN} to {ONE_IMAGE_SHORT_MAX}); "four fifths of the ring's pixels" (true of the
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

{FILTER_BEFORE_AFTER}

    {FILTER_EDGE} The check tried sizes up to 320 px on OCTA-500 and ROSE-1 superficial and found
    no better filter there. On the deep complex a longer grid would probably give more: with
    parameters and cut kept, a smallest component of 80 px lifts the adaptive threshold's score on
    the ten training images of the search from 0.363 to 0.397 (the vesselness filter's falls from
    0.380 to 0.360), so the best filter of that set may still be about two points too low. The grid
    was left as section 4 states it. The sentence of the earlier text that the full-resolution
    network trained on the earlier simulator's set was "level with" the filter on OCTA-500
    ({OCTA500_FRNET_BELOW_OLD_FILTER} below the old row) did not survive: against the present row it is
    {OCTA500_3M_FRNET_BELOW_FILTER} below (section 9.3).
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
