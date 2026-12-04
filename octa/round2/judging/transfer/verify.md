# Verification of the pre-training test of the round 2 designs (`transfer/results.md`)

Made on 3 December 2026 (22:12 to 23:28 UTC) by a second person, on the report as it was delivered at 22:07 (`results.md`, 113,337 characters), its `results.json`, its log and the harness's records `eval/runs_dev/dev__sim__r2_*`. Scripts: `transfer/verify/` (section 9 lists them); their outputs: `transfer/verify/out/`; the trail of the work with clock times: `transfer/verify/log.md`. Every number below was computed by those scripts on this machine, and this file is written from their outputs by `verify/v9_write_report.py`, not typed; where a number of the colleague's report is quoted it is named as the report's. The colleague's summary was used for orientation only. Development parts only: no script of this verification has a path to a test part (one slip of mine at the keyboard, which measured nothing, is in section 8).

A "point" is 0.01 of a score. "Rows" are scores at each network's own threshold (the harness's); "the graders' fraction" is the one threshold per network at which it marks on average what the graders mark; "equal marked fractions" moves one network of a pair to what the other marks. The yardstick of a difference is what two trainings of one of the two sets differ by.

## Verdict

**The numbers stand, the run kept the rules of evidence, and the sets are what they say. Of the six answers four stand (Q1, Q2, Q4, Q6), one stands in sign only as the report itself rates it (Q5), and one stands in sign only where the report rates it "yes" (Q3, the form). The report's conclusion for the next training sets goes further than its numbers: of the three sizes it hands on, two are already in the best sets, and the third (+4.2) has 1.0 to 1.4 points of room there at the most.** Accept the report as the measurement of round 2 on the development parts, with the corrections of section 7.

1. **Numbers.** Of 1,671 cells (4,560 numbers) of the report's tables and of the 29 rows of the colleague's summary, made again with code of my own from the run records and from the saved weights, 1,670 agree: 4,511 numbers at their printed precision, 44 within 1.5 units of their last digit and 3 thresholds within a step of the grid on which the report finds them. The 1 that differs is a reading that is not defined for its network (a network of the pilot with a flat top; section 1). No number of an answer rests on it.
2. **Rules.** Every one of the 54 records is one of the 54 planned trainings, was trained on the set it names as that set is on disk now (fingerprint made again), on 87 pictures with the threshold from the 9 pictures of two eyes that are not trained on (chosen again from the weights: the record's in 54 of 54), in the call that wrote it, and scored exactly the real development part of its test: every score of every image is made again to the last digit from the weights (54 of 54 records, 4,740 images). No test image is scored, no real label entered a training, no few-label run and no test-mode run exist, and the test wrote no weights but the 54 of networks that saw simulated pictures only (section 2). Two things were done to the machine beyond the task's rules, both said in the report: the harness's `protocol.md` was filled again by the harness's own script, and the queue's scheduling group was given more weight.
3. **A run trained again.** `r2_sprouts_loss_inner_large2` on OCTA-500, seed 0 (the best inner set, the row behind "the first simulated sets above the filter"), from scratch in a shadow root: 150 of 150 images identical in every score, and the two weights files hold the same 118,305 numbers. Bit for bit (section 3). A second one, the first training of the one unsteady set (`r2_lobules_loss_svc`, the lower of two rows that lie 5.8 points apart): 150 of 150 images identical, 32 of 32 tensors of the weights identical.
4. **The sets.** 4,800 labels in 26 sets lie on their pictures (none fits better moved by a pixel or two, mirrored, upside down or on the next eye; none is empty). The validation tenth of every set is the two eyes 6323 and 6324, whole, and no label of theirs resembles a training eye's. The second large-vessel rule's stored measurements hold the 140 training eyes of OCTA-500 and no other, and give its two numbers again (1.61 SD; 0.51 px). Two eyes grown, built and rendered again by my own calls give the stored superficial, inner and deep pictures pixel for pixel (54 of 54), and by the tables of the network alone each picture shows the capillary beds of its slab and not the other's (section 4).
5. **The six questions** (section 5):

| question | the report's own rating | this verification | in one line |
|---|---|---|---|
| Q1, the slab | yes | **stands** | inner minus superficial +11.8 (+8.6 to +16.0) points in the rows and +3.5 (+2.5 to +4.9) at the graders' fraction, in every one of 16 pairings and in all four designs; above the yardstick at both readings; +0.9 with both marking equally much |
| Q2, the pattern | in sign only | **stands** (as "the test does not part the designs by anything that can be put on a pattern") | where the label is the same, the designs lie within what two trainings differ by at the graders' fraction; where they part by a point (Giarratano), their labels part with them |
| Q3, the form | yes | **stands in sign only** | every capillary is ahead or level at every reading where both mark equally much, but the size is +4.2 in the rows of OCTA-500 and +0.3 at equal marked fractions; on ROSE-1 superficial the rows show nothing (-0.2 to +0.2), which the report's own rule does not rate "yes"; on ROSE-1 and Giarratano the label changes with the form |
| Q4, the label | yes | **stands** | second rule minus the pilot's on the same picture files +9.6 (+9.0 to +10.2) in the rows, +3.7 (+3.3 to +4.1) at the graders' fraction, the same on the ten eyes the rule was not set on (+9.6, +4.0); both designs |
| Q5, the renderer | in sign only | **stands in sign only** | what is compared is renderer, eyes, number of pictures and label fraction together; the lift on OCTA-500 is the slab of Q1; superficial against superficial there is no gain |
| Q6, the deep slab | yes | **stands** as a reading of four single trainings | the four networks put most of their marks into the ring that the graders traced in; no order of designs, no yardstick, rows at the end of the grid, as the report says |

6. **What the evidence does not carry** (section 6): the sizes of the report's point 3 as gains for the next sets (with the second label a network stands 0.4 and 0.7 points under its best single threshold, so the form's +4.2, which is a gain of marking more, has 1.0 to 1.4 points left to give there by the test's own numbers; and the slab and the second label are both in the two best sets already, so their sizes are not gains still to be had over those rows); the rating "yes" for the form; "16 %" and "18 % less on real images than on their own pictures" as the measure of what carries over (the own pictures are two eyes whose labels mark a fifth less than the training labels: against what the label asks in training it is 32 and 31 %); the validation part as clean ground for ROSE-1 and Giarratano rows of these sets; and five smaller wordings.

## 1. The tables, made again (task 1)

Own code throughout: `mylib.py` (readers of the real development parts and of a set, the standardisation, every score of the protocol by other means than the harness's code where a means exists: centre-line matching by nearest-neighbour distances from a k-d tree, the labelled zone by a convex hull from scipy and a half-plane test), `v4_rescore.py` (all 82 networks of the report applied again), `model.py` (readings, pairs, yardsticks), `v1_tables.py`, `v7_summary.py`, `v8_wrong.py`. Nothing of the harness is imported but the definition of the network; nothing of the colleague's `tlib.py`, `rescore.py`, `report.py`, `results.json` or `out/rescore/` is read, and nothing of the earlier verifier's `vlib.py`. The report is parsed from its markdown, each cell is taken apart into its numbers, and each number is held against mine.

| tables of the report | made again from | cells | numbers | at the printed precision | within 1.5 units of the last digit | thresholds within a grid step | differ |
|---|---|---|---|---|---|---|---|
| the rows of OCTA-500, ROSE-1 superficial and Giarratano (three tables) | records and weights | 311 | 1037 | 1010 | 25 | 2 | 0 |
| "against the bar" (three tables) | records and weights | 147 | 285 | 284 | 1 | 0 | 0 |
| ROSE-1 deep: the rows, and cl-F1@3 over the thresholds | records and weights | 173 | 248 | 246 | 0 | 0 | 2 |
| the yardstick | records and weights | 198 | 305 | 305 | 0 | 0 | 0 |
| Q1: the slab | records and weights | 40 | 140 | 138 | 2 | 0 | 0 |
| Q2: the pattern (four tables of designs, four of pairs) | records and weights | 288 | 928 | 920 | 8 | 0 | 0 |
| Q3, Q4, Q5: form, label, renderer | records and weights | 184 | 628 | 628 | 0 | 0 | 0 |
| what the networks get wrong (20 measures, three sets, two operating points) | weights of six networks | 127 | 217 | 211 | 6 | 0 | 0 |
| the 29 rows of the colleague's summary (six strings each) | records and weights | 203 | 772 | 769 | 2 | 1 | 0 |
| all | | 1671 | 4560 | 4511 | 44 | 3 | 2 |

- **The cell that differs** (2 numbers of one cell): ROSE-1 deep, `pilot_units_physics_dvc` (the pilot's thin-volume network), "at the fraction of the graders' grown lines": the report has cl-F1@3 0.143 with 0.001 of an image marked, mine 0.484 with 0.063 marked. Neither is at the graders' fraction (0.035): this network's output has a flat top (no pixel above 0.756), the marked share jumps over the graders' share at one value of the output, the report's search ends on one side of the jump and mine on the other. The reading is not defined for this network; the earlier verification found the same of it. It is a row of the pilot, not of round 2.
- **Why some numbers agree only within 1.5 units.** The colleague's readings come from networks loaded from their weights files in PyTorch's default memory format, mine from the same files put into the format in which the harness scored them (channels last), which gives the records to the last digit (section 2); and "the threshold at which a network marks what the graders mark" is in the report the nearest edge of a grid of 0.02 in logits. Computed exactly (the k-th largest output of the pooled pixels) that reading differs from the grid's by 0.02 points of Dice at most over all sets, and the best single threshold on a grid twice as fine by 0.01: the grid decides nothing.
- **Definitions used**, as the report states them: best filter = the one whose search reached the higher score on its training images; a row with several seeds = the mean of the seeds' means; a difference of two sets = the mean over every pairing of a training of one with a training of the other, its range over the pairings; the yardstick = per reading the pair of trainings of one set that lies farthest apart.
- **What the networks get wrong.** The 20 measures of that table were written again from their descriptions (`v8_wrong.py`) for the six networks: 127 of 127 cells agree (211 numbers at the printed precision, 6 within 1.5 units, 0 thresholds within a grid step, 0 differ). The trial that the answer to Q1 cites (units, seed 0, at the graders' fraction) made again: 104 marked pieces per image that touch no labelled vessel from the superficial slab against 27 from the slab of both, and 0.13 against 0.05 of the marks' centre line off the label (the report: 104 against 27, 0.13 against 0.05).
- **The summary and the sentences.** The six answers, the six paragraphs on size and the verdict of the summary that was sent (`out/structured_compact.json`) are, character for character, in `results.md`. 38 pieces of those sentences that carry numbers (the sizes, ranges, marked shares and bars of the six answers and of the verdict) were looked up with my own numbers in their place: 38 are found, and of their 205 numbers 200 agree at the printed precision, 5 within 1.5 units of the last digit, 0 differ (`out/v9_sentences.json`). One of those numbers agrees only when it is read as another quantity than its sentence names (section 6, point 6 (e)).

## 2. Every record: what was trained on, where the threshold came from, what was scored (task 2)

By the records' own statements and by the files (`v2_records_audit.py`: 17 checks per record, all hold for 54 of 54), and by the weights (`v4_rescore.py`).

| set | test | seed | threshold: record / chosen again from the 9 simulated validation pictures | its score there: record / mine | real development images scored (no test identifier) | images identical in every score, network from its weights file (channels last) | fingerprint of the set now is the record's |
|---|---|---|---|---|---|---|---|
| r2_fitted_loss_inner | octa500_3m | 0 | 0.5 / 0.5 | 0.8952 / 0.8952 | 150 | 150 of 150 | yes |
| r2_fitted_loss_inner | octa500_3m | 1 | 0.5 / 0.5 | 0.9022 / 0.9022 | 150 | 150 of 150 | yes |
| r2_fitted_loss_svc | octa500_3m | 0 | 0.5 / 0.5 | 0.9155 / 0.9155 | 150 | 150 of 150 | yes |
| r2_fitted_loss_svc | octa500_3m | 1 | 0.5 / 0.5 | 0.9165 / 0.9165 | 150 | 150 of 150 | yes |
| r2_lobules_loss_inner | octa500_3m | 0 | 0.5 / 0.5 | 0.9034 / 0.9034 | 150 | 150 of 150 | yes |
| r2_lobules_loss_inner | octa500_3m | 1 | 0.5 / 0.5 | 0.9091 / 0.9091 | 150 | 150 of 150 | yes |
| r2_lobules_loss_svc | octa500_3m | 0 | 0.5 / 0.5 | 0.9155 / 0.9155 | 150 | 150 of 150 | yes |
| r2_lobules_loss_svc | octa500_3m | 1 | 0.5 / 0.5 | 0.9196 / 0.9196 | 150 | 150 of 150 | yes |
| r2_sprouts_all_inner | octa500_3m | 0 | 0.5 / 0.5 | 0.8868 / 0.8868 | 150 | 150 of 150 | yes |
| r2_sprouts_all_inner | octa500_3m | 1 | 0.5 / 0.5 | 0.8946 / 0.8946 | 150 | 150 of 150 | yes |
| r2_sprouts_loss_inner | octa500_3m | 0 | 0.5 / 0.5 | 0.8984 / 0.8984 | 150 | 150 of 150 | yes |
| r2_sprouts_loss_inner | octa500_3m | 1 | 0.5 / 0.5 | 0.9018 / 0.9018 | 150 | 150 of 150 | yes |
| r2_sprouts_loss_inner_large2 | octa500_3m | 0 | 0.5 / 0.5 | 0.8799 / 0.8799 | 150 | 150 of 150 | yes |
| r2_sprouts_loss_inner_large2 | octa500_3m | 1 | 0.5 / 0.5 | 0.8844 / 0.8844 | 150 | 150 of 150 | yes |
| r2_sprouts_loss_svc | octa500_3m | 0 | 0.5 / 0.5 | 0.9105 / 0.9105 | 150 | 150 of 150 | yes |
| r2_sprouts_loss_svc | octa500_3m | 1 | 0.5 / 0.5 | 0.9152 / 0.9152 | 150 | 150 of 150 | yes |
| r2_units_all_inner | octa500_3m | 0 | 0.5 / 0.5 | 0.8914 / 0.8914 | 150 | 150 of 150 | yes |
| r2_units_all_inner | octa500_3m | 1 | 0.5 / 0.5 | 0.8932 / 0.8932 | 150 | 150 of 150 | yes |
| r2_units_all_svc | octa500_3m | 0 | 0.5 / 0.5 | 0.9118 / 0.9118 | 150 | 150 of 150 | yes |
| r2_units_all_svc | octa500_3m | 1 | 0.5 / 0.5 | 0.9156 / 0.9156 | 150 | 150 of 150 | yes |
| r2_units_loss_inner | octa500_3m | 0 | 0.5 / 0.5 | 0.8978 / 0.8978 | 150 | 150 of 150 | yes |
| r2_units_loss_inner | octa500_3m | 1 | 0.55 / 0.55 | 0.9035 / 0.9035 | 150 | 150 of 150 | yes |
| r2_units_loss_inner_large2 | octa500_3m | 0 | 0.5 / 0.5 | 0.8975 / 0.8975 | 150 | 150 of 150 | yes |
| r2_units_loss_inner_large2 | octa500_3m | 1 | 0.5 / 0.5 | 0.9040 / 0.9040 | 150 | 150 of 150 | yes |
| r2_units_loss_svc | octa500_3m | 0 | 0.5 / 0.5 | 0.9160 / 0.9160 | 150 | 150 of 150 | yes |
| r2_units_loss_svc | octa500_3m | 1 | 0.5 / 0.5 | 0.9204 / 0.9204 | 150 | 150 of 150 | yes |
| r2_fitted_loss_svc | rose1_svc | 0 | 0.5 / 0.5 | 0.8350 / 0.8350 | 30 | 30 of 30 | yes |
| r2_fitted_loss_svc | rose1_svc | 1 | 0.5 / 0.5 | 0.8370 / 0.8370 | 30 | 30 of 30 | yes |
| r2_lobules_loss_svc | rose1_svc | 0 | 0.45 / 0.45 | 0.8460 / 0.8460 | 30 | 30 of 30 | yes |
| r2_lobules_loss_svc | rose1_svc | 1 | 0.5 / 0.5 | 0.8475 / 0.8475 | 30 | 30 of 30 | yes |
| r2_sprouts_all_svc | rose1_svc | 0 | 0.45 / 0.45 | 0.8121 / 0.8121 | 30 | 30 of 30 | yes |
| r2_sprouts_all_svc | rose1_svc | 1 | 0.45 / 0.45 | 0.8144 / 0.8144 | 30 | 30 of 30 | yes |
| r2_sprouts_loss_svc | rose1_svc | 0 | 0.45 / 0.45 | 0.8189 / 0.8189 | 30 | 30 of 30 | yes |
| r2_sprouts_loss_svc | rose1_svc | 1 | 0.45 / 0.45 | 0.8216 / 0.8216 | 30 | 30 of 30 | yes |
| r2_units_all_svc | rose1_svc | 0 | 0.45 / 0.45 | 0.8544 / 0.8544 | 30 | 30 of 30 | yes |
| r2_units_all_svc | rose1_svc | 1 | 0.45 / 0.45 | 0.8553 / 0.8553 | 30 | 30 of 30 | yes |
| r2_units_loss_svc | rose1_svc | 0 | 0.5 / 0.5 | 0.8575 / 0.8575 | 30 | 30 of 30 | yes |
| r2_units_loss_svc | rose1_svc | 1 | 0.5 / 0.5 | 0.8582 / 0.8582 | 30 | 30 of 30 | yes |
| r2_fitted_loss_svc | giarratano | 0 | 0.45 / 0.45 | 0.9327 / 0.9327 | 30 | 30 of 30 | yes |
| r2_fitted_loss_svc | giarratano | 1 | 0.5 / 0.5 | 0.9354 / 0.9354 | 30 | 30 of 30 | yes |
| r2_lobules_loss_svc | giarratano | 0 | 0.4 / 0.4 | 0.9270 / 0.9270 | 30 | 30 of 30 | yes |
| r2_lobules_loss_svc | giarratano | 1 | 0.35 / 0.35 | 0.9313 / 0.9313 | 30 | 30 of 30 | yes |
| r2_sprouts_all_svc | giarratano | 0 | 0.5 / 0.5 | 0.9500 / 0.9500 | 30 | 30 of 30 | yes |
| r2_sprouts_all_svc | giarratano | 1 | 0.45 / 0.45 | 0.9513 / 0.9513 | 30 | 30 of 30 | yes |
| r2_sprouts_loss_svc | giarratano | 0 | 0.4 / 0.4 | 0.9264 / 0.9264 | 30 | 30 of 30 | yes |
| r2_sprouts_loss_svc | giarratano | 1 | 0.4 / 0.4 | 0.9280 / 0.9280 | 30 | 30 of 30 | yes |
| r2_units_all_svc | giarratano | 0 | 0.5 / 0.5 | 0.9481 / 0.9481 | 30 | 30 of 30 | yes |
| r2_units_all_svc | giarratano | 1 | 0.45 / 0.45 | 0.9497 / 0.9497 | 30 | 30 of 30 | yes |
| r2_units_loss_svc | giarratano | 0 | 0.35 / 0.35 | 0.9254 / 0.9254 | 30 | 30 of 30 | yes |
| r2_units_loss_svc | giarratano | 1 | 0.35 / 0.35 | 0.9273 / 0.9273 | 30 | 30 of 30 | yes |
| r2_fitted_loss_dvc | rose1_dvc | 0 | 0.95 / 0.95 | 0.8907 / 0.8907 | 30 | 30 of 30 | yes |
| r2_lobules_loss_dvc | rose1_dvc | 0 | 0.95 / 0.95 | 0.8411 / 0.8411 | 30 | 30 of 30 | yes |
| r2_sprouts_loss_dvc | rose1_dvc | 0 | 0.95 / 0.95 | 0.9062 / 0.9062 | 30 | 30 of 30 | yes |
| r2_units_loss_dvc | rose1_dvc | 0 | 0.95 / 0.95 | 0.8124 / 0.8124 | 30 | 30 of 30 | yes |

- **Trained on.** Each record names its set, the folder `round2/judging/sets/<set>` and the stage `simulated_dev`; the fingerprint it carries is the fingerprint of that folder made again now by my own recipe (the four entries of `meta.json` that enter a run, then name and bytes of every picture and of every label file of the test's policy); 87 pictures trained on and 9 for the threshold by the names of the folder; 2,000 steps, batch 4, one thread, the U-Net of 118,305 values; trained in the call that wrote the record (no `weights_from_run`, a training time, a weights file written within a minute before the record). The share of pixels of each set's training target, read by my own reader with the policy of the test (thick or thin for ROSE-1 superficial, the lines grown by a pixel for the deep slab), is the record's `sim_label_fraction` (difference under 1e-12): the label policies are the ones stated.
- **No real label in a training.** By the code that ran (the harness's 35 code files are, by checksum, those of the colleague's list of before his first run; the 54 job logs each show a call in DEVELOPMENT mode with exit 0; the one log with two starts is the training that the first colleague stopped after 18 seconds, as his log says), by the harness's design (a development run reads a set's folder and the real development part, and uses the real labels for scoring only), and by the 2 trainings made again from the set alone, which give record and weights bit for bit (section 3). The other 52 were not trained again; what holds for them is the same command, the same code, and thresholds and scores that their weights give again.
- **Threshold.** Chosen again from each network's weights on the set's 9 validation pictures by the protocol's rule: the record's threshold in 54 of 54, its score there exactly (difference 0). The thresholds are 0.35, 0.4, 0.45, 0.5, 0.55, 0.95; 4 lie at an end of the grid, the four deep sets at 0.95, as the report marks them. The 9 pictures are the eyes 6323 and 6324 in every set.
- **Scored.** Each record lists exactly the training and validation identifiers of my own split table (typed from the task), in order, and no test identifier; the labelled fraction of every image of every record is that of the real development image of that name by my own reader (difference under 1e-12). Every score of every image was made again from the weights with my own scores: identical to the last digit (difference 0) for 54 of 54 records (4,740 images, 12 to 18 scores each). So the images named are the images scored, the weights files are the networks of the records, and my scores are the harness's.
- **The bar's records.** Of the 28 networks of the bar and of the pilot that the report tables, 21 are made again to the last digit as well; 7 to 8e-04 only (`kreitner__octa500_3m__unet__s0`, `kreitner__rose1_dvc__unet__s0`, `kreitner__rose1_svc__unet__s0`, `kreitnerstroke__octa500_3m__unet__s0`, `nullcurves__octa500_3m__unet__s0`, `nullcurves__rose1_dvc__unet__s0`, `nullcurves__rose1_svc__unet__s0`): the seed 0 networks of the bar, which the harness scored from their weights files in the default memory format (the cause that the earlier verification found). Not a matter of round 2.
- **Test mode, few labels, weights.** `eval/runs` (test parts, few labels) holds 186 files, the newest of 06:53 on 3 December (before this test), none names a round 2 set. `eval/runs_dev` held 103 records when it was audited (22:21), of the stages `filter_dev` and `simulated_dev` only, none with a test identifier, none of another tag written since the test began (since the report was delivered another session has added 4 development records of its own to that folder, tags `g1_units_dvc`, `g1_units_inner`, `g1lumen_units_inner`, `g1old_units_dvc`: not of this test, and no record of round 2 has changed, by checksum). Weights written anywhere under `octa/` between 16:29 and that audit: the 54 `eval/weights/r2_*` (networks of simulated pictures only) and no other network; none under `restricted/`. Since then, under `eval/weights/`: `g1_units_dvc__rose1_dvc__unet__s0.pt`, `g1_units_inner__octa500_3m__unet__s0.pt`, `g1lumen_units_inner__octa500_3m__unet__s0.pt`, `g1old_units_dvc__rose1_dvc__unet__s0.pt` (the other session's development trainings on sets of its own; not of this test and not audited here). The three pictures under `restricted/_sheets/round2_judging/` are of 20:14 and, by the colleague's log, not of this test; I did not open them.
- **The machine's rules, by the queue's log.** 54 trainings, exit 0 each, 194.6 minutes of CPU, largest process 666 MB; by their own start and end times no two overlap (0 overlaps among 54). Beyond the task's rules, and said in the report: (a) the harness's `fill_protocol.py` was run in the closing step and rewrote `eval/protocol.md` (11 lines against the colleague's copy of 16:29: the timing rows of the development runs, the sum of minutes and the list of spreads, which now names round 2 sets); (b) the queue's scheduling group was given more weight (`/proc/<pid>/autogroup`, -5), because `nice` orders nothing between sessions here (`sched_autogroup_enabled` is 1: confirmed). Neither touches a number. I used `nice -n 5` as told and changed nothing of the scheduling; my trainings had 0.66 and 0.97 of a core.

## 3. A run trained again from scratch (task 3)

The queue's command, unchanged (`evaluate_simulated.py --set ... --tag ... --nets unet --dev --seeds 0 --tests octa500_3m`, `nice -n 5`, one thread), with the harness's own switch `OCTA_EVAL_ROOT` pointed at a shadow root (`verify/shadow`: links to the data and the code, a copy of the bar's 29 development records, no record of the pilot or of round 2, no weights), so that the network is trained from nothing and nothing under `eval/` is written; a fresh tag (`vfy_<set>`). A training was started only when no process on the machine had PyTorch loaded, and what appeared beside it was written down (looked at every 5 s): 1 such process beside the 2 trainings. The second waited 3 minutes 41 seconds for a training of another session (a development run of a set of its own with the same harness) to end before it began. The one process seen was beside the second training: the other session's queue started its next training in the same second as mine (23:11:44), saw mine at its first look and ended its own after 5 seconds, with nothing written (its log, `grader/runs/logs/queue.log`; not checked further). For those 5 of 235 seconds two trainings were on the machine; the rule of one training at a time was otherwise kept, and the result is the record bit for bit all the same.

| trained again | pictures | steps | wall / CPU time, load | compared with | images identical in every score | largest difference of a score | threshold, score on the simulated validation pictures, first and last loss, fingerprint | weights: tensors identical, largest difference |
|---|---|---|---|---|---|---|---|---|
| `r2_sprouts_loss_inner_large2`, OCTA-500, seed 0 | 87 + 9 | 2000 | 387 s / 258 s, load 6.24 to 7.15 | `dev__sim__r2_sprouts_loss_inner_large2__octa500_3m__unet__s0` and its weights | 150 of 150 | 0 | identical (0.5, 0.8799259752) | 32 of 32, 0 |
| `r2_lobules_loss_svc`, OCTA-500, seed 0 | 87 + 9 | 2000 | 235 s / 227 s, load 3.97 to 5.21 | `dev__sim__r2_lobules_loss_svc__octa500_3m__unet__s0` and its weights | 150 of 150 | 0 | identical (0.5, 0.9154889958) | 32 of 32, 0 |

- The choice: the best inner set, because the report's headline (the first simulated set above the filter, Dice 0.865) and the largest effect of the test (Q4) rest on it. It is what the set, the seed and the code give; the load of the machine, the takeover and the changed scheduling left no trace in it.
- A second one, the unsteady set: `r2_lobules_loss_svc` on OCTA-500, seed 0, whose record (0.594) lies 5.8 points from the other training of the same set: 150 of 150 images identical, weights 32 of 32 tensors identical. The distance between its two trainings is what the seeds give.

## 4. The sets (task 4)

`v5_sets.py` (the files of the 26 sets as they are), `v5c_slabs.py` (two eyes grown, built and rendered again).

### 4.1 The validation tenth

- Every one of the 26 sets holds 96 pictures of 24 eyes under the same 96 names: four acquisitions per eye, three of eye 6322 and five of eye 6324. The harness takes the last 9 sorted names for the threshold: in every set these are `e6323_a0` to `e6324_a4`, the eyes 6323 and 6324, whole; the 87 others are the eyes 6301 to 6322. No eye is on both sides (0 sets with one).
- Are they eyes of their own? Every label of a validation eye against every label of the 22 training eyes, as it is and mirrored: the largest Dice is 0.12 for `large`, 0.30 for `thin`, 0.28 for `thick` and 0.59 for `all`. That is about what two different eyes give: the two validation eyes overlap with each other by 0.09, 0.25, 0.25 and 0.55 at the most (two `all` labels each cover half a picture and both spare the fovea). Every validation picture against every training picture, as it is and mirrored: the largest correlation is 0.18; two acquisitions of one eye correlate with 0.86 or more. Every acquisition of an eye carries the same label, as the set maker says: a set is 24 anatomies.

### 4.2 Do the labels lie on their pictures?

Per picture and label: the mean standardised grey under the label where it is, against the label moved by one or two pixels in any direction (24 shifts), mirrored left to right, turned upside down, and laid on the picture of the next eye. 4,800 labels (26 sets, every acquisition): 0 empty; 0 for which a moved label lies on brighter pixels; 0 that fit mirrored as well, 0 upside down, 0 on the next eye. This is a test of whole pixels on the stored files, by code of mine; the set maker's finer test (to 0.08 px) was not made again.

### 4.3 The second large-vessel rule

- **Set on the training part only?** By the code: the three scripts of the rule load real images by `datasets.load("octa500_3m", "train")` alone, with an assert that the identifiers are 10301 to 10440; no script of `sets/code/` asks the harness for a validation or a test part. By content: the rule's stored measurements (`work/large2/real_pieces.npz`) hold 140 eyes, numbered 10301 to 10440, and the labelled fraction stored for each is that of the training label of that number by my own reader (largest difference 0). The ten validation eyes (10441 to 10450) and the test eyes are not in it.
- **Its two numbers, made again from those stored measurements** (not from the pictures: the profiles across the vessels are the set maker's): the half point of a logistic fit, weighted by length, of "the graders marked the piece" on the grey of its ridge in SDs of the picture: 1.606 over 103,994 pieces (the rule: 1.61); the median of apparent width less the graders' stroke: 0.505 px over 37,390 pieces (the rule: 0.51).
- **The sets that carry it.** The pictures of `r2_units_loss_inner_large2` and `r2_sprouts_loss_inner_large2` are the files of the `_inner` sets (96 and 96 of 96 identical byte for byte). Their label marks 0.082 and 0.084 of a picture over the 24 eyes where the pilot's marks 0.061 and 0.062 (on the two validation eyes 0.067 and 0.070 against 0.051); the two labels of an eye overlap with a Dice of 0.85 and 0.84, and 0.8 % of the pilot's label lies outside the second. That the label is the lumen cut and the width curve that the README states was not made again.
- **What "set on the training part" does not cover.** The development mode scores eyes 10301 to 10450, so 140 of the 150 images of every OCTA-500 row of these two sets are the images whose labels gave the rule its two numbers. The protocol allows this (label rules from training parts); the report says it and gives the ten other eyes beside every difference of Q4 (made again in section 5). The rule's form (a cut by brightness in SDs of the picture, strokes as wide as the vessel looks) was also chosen on those labels.
- **The pilot's rule, an old and stated matter.** The stroke of 2.3 px that the `large` label of the superficial and inner sets draws (the pilot's rule, imported as it stands) was first measured by the harness on all 200 OCTA-500 labels, the 50 test eyes among them. `eval/protocol.md` says so itself (section 5: "which the rule of section 6 forbids for any new set") and that the 140 training labels alone give the same width (2.735 against 2.730 px by its estimator); the set maker's README repeats it. It is not of this test and not new; the report under verification does not mention it; I did not measure it again. The second rule does not use that number: its strokes are the apparent width less a margin from the 140 training labels.

### 4.4 Do the superficial, inner and deep pictures hold the slabs they say?

Two roads, for two eyes of two designs, both validation eyes, one of them stored mirrored (`v5c_slabs.py`).

| eye | the eye grown again, the network built again by the design's own `assemble.make` | renderer | stored pictures against my render (`_svc` = superficial, `_inner` = all, `_dvc` = deep; both forms, every acquisition) | `labels/all` against the renderer's own traced label |
|---|---|---|---|---|
| sprouts 6323 | 121,518 segments; checksum of what the renderer reads the same as the set maker's record | version 1 (`round3/render_v1/octa_render.py`): the checksum that every `meta.json` carries | 24 of 24 identical pixel for pixel | 2 of 2 identical |
| units 6324 (mirrored) | 186,846 segments; checksum of what the renderer reads the same as the set maker's record | version 1 (`round3/render_v1/octa_render.py`): the checksum that every `meta.json` carries | 30 of 30 identical pixel for pixel | 2 of 2 identical |

The eye was grown again on the pinned engine with the prototypes' cache pointed into my folder (nothing of the set maker's cache was read), the network built by the design's own code with the margin of the set maker's record, and rendered through the renderer's Python calls (`build_scene(net, "angiovue_3mm")`, `render(scene, 10 x seed + acquisition, form)`), not through the set maker's scripts. The file `round2/judging/render/octa_render.py` is version 2 by now; version 1 is kept beside it and is the file the sets recorded. A stored picture is its own slab of the renderer and no other (the two other slabs of the same shot differ from it in tens of thousands of pixels).

And without the renderer, from the exchange tables of the network alone (positions of the nodes, kind and bed of the segments): pixels through which only capillaries of the superficial beds (bed 0 and 1) run, pixels through which only capillaries of the deeper beds (2 and 3) run, and pixels with no vessel within 2 px; the mean grey of each kind on the stored pictures, in SDs of the picture about its mean (means over the acquisitions):

| set | superficial capillaries only | deeper capillaries only | no vessel within 2 px |
|---|---|---|---|
| `r2_sprouts_loss_svc`, eye 6323 | +0.14 | -0.86 | -1.01 |
| `r2_sprouts_loss_inner`, eye 6323 | -0.34 | -0.21 | -1.24 |
| `r2_sprouts_loss_dvc`, eye 6323 | -0.86 | +0.51 | -0.96 |
| `r2_sprouts_all_svc`, eye 6323 | +0.48 | -1.03 | -1.17 |
| `r2_sprouts_all_inner`, eye 6323 | -0.07 | -0.00 | -1.52 |
| `r2_sprouts_all_dvc`, eye 6323 | -0.94 | +0.78 | -1.11 |
| `r2_units_loss_svc`, eye 6324 | +0.22 | -0.83 | -0.94 |
| `r2_units_loss_inner`, eye 6324 | -0.26 | -0.22 | -1.17 |
| `r2_units_loss_dvc`, eye 6324 | -0.80 | +0.48 | -0.91 |
| `r2_units_all_svc`, eye 6324 | +0.47 | -0.95 | -1.06 |
| `r2_units_all_inner`, eye 6324 | -0.07 | -0.01 | -1.41 |
| `r2_units_all_dvc`, eye 6324 | -0.88 | +0.77 | -1.04 |

A superficial picture is bright on the superficial capillaries and as dark on the deeper ones as where there is no vessel; a deep picture the other way round; an inner picture is bright on both. In both forms, both designs, the mirrored eye included. So the three kinds of set hold the slabs they are named for, by the renderer's naming and by the networks' own beds. (The device cuts at a bed-coded depth of 102 um; whether that is where an AngioVue cuts is the renderer's matter, not checked here.)

## 5. The six questions (task 5)

`v6_effects.py` on `model.py`. For every pair of sets: the difference at the networks' own thresholds and at the graders' fraction with its range over the pairings of the trainings, beside the yardstick (the farther two trainings of one of the two sets, by the same reading); the difference with both marking equally much; the difference on the validation part of the real set alone; and what else differs between the two sets.

### 5.0 What two trainings of one set differ by

| kind of set | sets with two trainings | rows: largest / median distance | rows: SD of one training (without the largest distance) | graders' fraction: largest / median | graders' fraction: SD of one training (without the largest) | equal marked fractions: largest |
|---|---|---|---|---|---|---|
| OCTA-500, inner sets (the slab of the test) | 8 | 0.5 / 0.3 | 0.22 (0.20) | 0.7 / 0.2 | 0.20 (0.12) | 0.2 |
| OCTA-500, superficial sets (the other slab) | 5 | 5.8 / 0.4 | 1.88 (0.41) | 2.2 / 0.6 | 0.82 (0.48) | 0.2 |
| ROSE-1 superficial | 6 | 0.3 / 0.1 | 0.12 (0.10) | 0.2 / 0.1 | 0.08 (0.07) | 0.2 |
| Giarratano | 6 | 0.9 / 0.3 | 0.36 (0.25) | 0.3 / 0.1 | 0.11 (0.07) | 0.4 |

- The report reads every difference against the farther two trainings of one of the two sets and says that two draws give a range, not a bound. Pooled over the sets of a kind the distances give more: an inner set on OCTA-500 repeats with an SD of 0.22 points in the rows and 0.20 at the graders' fraction (8 sets), so the mean of two trainings of one inner set against that of another is known to about a quarter of a point. A point between two inner sets is therefore not nothing by the spread; it is "nothing" by the report's convention, which I keep.
- One set of 25 is unsteady: `r2_lobules_loss_svc` on OCTA-500, 5.8 points between its two trainings in the rows, 2.2 at the graders' fraction, 0.2 with both marking equally much (they mark 0.028 and 0.032 of a real image). It is a superficial set read on the other slab. Its first training was made again from scratch and is the record bit for bit (section 3). The inner sets, on which Q2, Q3 and Q4 rest for OCTA-500, show nothing of the kind.

### 5.1 Q1, the slab: stands

| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |
|---|---|---|---|---|---|---|---|---|
| `r2_units_loss_inner` minus `r2_units_loss_svc` | octa500_3m | +9.0 (+8.6 to +9.4) | 0.4 | +3.6 (+3.1 to +4.0) | 0.6 | +0.8 | +9.7 / +4.2 | yes / yes |
| `r2_lobules_loss_inner` minus `r2_lobules_loss_svc` | octa500_3m | +12.8 (+9.7 to +16.0) | 5.8 | +3.7 (+2.5 to +4.9) | 2.2 | +0.8 | +14.7 / +3.8 | yes / yes |
| `r2_sprouts_loss_inner` minus `r2_sprouts_loss_svc` | octa500_3m | +11.3 (+11.0 to +11.6) | 0.5 | +3.1 (+2.6 to +3.6) | 0.7 | +0.8 | +13.0 / +3.3 | yes / yes |
| `r2_fitted_loss_inner` minus `r2_fitted_loss_svc` | octa500_3m | +14.3 (+14.1 to +14.4) | 0.2 | +3.7 (+3.1 to +4.2) | 1.1 | +1.0 | +16.7 / +4.1 | yes / yes |
| `r2_units_all_inner` minus `r2_units_all_svc` | octa500_3m | +9.8 (+9.2 to +10.4) | 1.1 | +2.8 (+2.5 to +3.1) | 0.3 | +1.0 | +10.1 / +3.3 | yes / yes |

| a / b | pictures trained on (and for the threshold) | the label files | label marks, training pictures: a / b | label marks, validation pictures: a / b | mean grey of the training pictures (0 to 255): a / b | networks mark on real images: a / b |
|---|---|---|---|---|---|---|
| `r2_units_loss_inner` / `r2_units_loss_svc` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 23 of 24 eyes, Dice 1.000 over all | 0.062 / 0.062 | 0.051 / 0.051 | 87 / 58 | 0.043 / 0.034 |
| `r2_lobules_loss_inner` / `r2_lobules_loss_svc` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 23 of 24 eyes, Dice 0.999 over all | 0.062 / 0.062 | 0.051 / 0.051 | 86 / 58 | 0.041 / 0.030 |
| `r2_sprouts_loss_inner` / `r2_sprouts_loss_svc` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 19 of 24 eyes, Dice 0.993 over all | 0.063 / 0.062 | 0.051 / 0.051 | 89 / 61 | 0.043 / 0.032 |
| `r2_fitted_loss_inner` / `r2_fitted_loss_svc` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 23 of 24 eyes, Dice 0.999 over all | 0.062 / 0.062 | 0.051 / 0.051 | 90 / 61 | 0.043 / 0.030 |
| `r2_units_all_inner` / `r2_units_all_svc` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 23 of 24 eyes, Dice 1.000 over all | 0.062 / 0.062 | 0.051 / 0.051 | 100 / 65 | 0.049 / 0.037 |

- **Does the answer follow?** Yes. Inner minus superficial is positive in every one of the 16 pairings at every reading: +11.8 (+8.6 to +16.0) in the rows, +3.5 (+2.5 to +4.9) at the graders' fraction, +0.9 (+0.7 to +1.1) with both marking equally much, +13.5 and +3.9 on the ten validation eyes.
- **Against the yardstick.** Above it in every design at both readings; narrowly for lobules at the graders' fraction (smallest pairing +2.5 against 2.2), whose superficial set is the unsteady one. **Both sources:** all four designs, and units in the form "all" as well.
- **What else differs.** Nothing that matters: the same 24 eyes, noise seeds and number of pictures; the `large` label is the same file in 19 to 23 of 24 eyes (the inner label also holds the few vessels of 19.8 um and more that lie in the deep slab) and marks the same share; the pictures differ in what the question asks about, the slab, and with it in grey (mean grey of the training pictures 86 to 90 against 58 to 61 of 255; the harness standardises every picture).
- **What the size is.** The report says it: most of the +11.8 points is how much the networks mark on real images (0.043 against 0.032); with both marking equally much it is +0.9. As a statement about which slab to train on for OCTA-500 it stands at any reading.

### 5.2 Q2, the pattern: stands (as "nothing that can be put on a pattern")

OCTA-500, the inner sets:

| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |
|---|---|---|---|---|---|---|---|---|
| `r2_units_loss_inner` minus `r2_lobules_loss_inner` | octa500_3m | +1.6 (+1.2 to +1.9) | 0.5 | +0.4 (+0.2 to +0.6) | 0.2 | +0.2 | +1.9 / +0.5 | yes / no |
| `r2_units_loss_inner` minus `r2_sprouts_loss_inner` | octa500_3m | +0.1 (-0.3 to +0.5) | 0.5 | -0.1 (-0.6 to +0.3) | 0.7 | +0.0 | +0.4 / -0.2 | no / no |
| `r2_units_loss_inner` minus `r2_fitted_loss_inner` | octa500_3m | +0.6 (+0.4 to +0.9) | 0.3 | +0.1 (+0.0 to +0.3) | 0.2 | +0.2 | +1.0 / +0.1 | yes / no |
| `r2_lobules_loss_inner` minus `r2_sprouts_loss_inner` | octa500_3m | -1.5 (-1.9 to -1.0) | 0.5 | -0.5 (-1.0 to -0.1) | 0.7 | -0.1 | -1.5 / -0.7 | yes / no |
| `r2_lobules_loss_inner` minus `r2_fitted_loss_inner` | octa500_3m | -0.9 (-1.3 to -0.6) | 0.5 | -0.3 (-0.4 to -0.1) | 0.2 | +0.0 | -0.9 / -0.4 | yes / no |
| `r2_sprouts_loss_inner` minus `r2_fitted_loss_inner` | octa500_3m | +0.5 (+0.2 to +0.9) | 0.5 | +0.3 (-0.0 to +0.6) | 0.7 | +0.2 | +0.6 / +0.3 | no / no |

ROSE-1 superficial:

| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |
|---|---|---|---|---|---|---|---|---|
| `r2_units_loss_svc` minus `r2_lobules_loss_svc` | rose1_svc | -1.4 (-1.6 to -1.2) | 0.3 | -0.2 (-0.4 to -0.1) | 0.2 | -0.1 | -1.4 / -0.3 | yes / no |
| `r2_units_loss_svc` minus `r2_sprouts_loss_svc` | rose1_svc | +0.3 (+0.3 to +0.4) | 0.1 | -0.0 (-0.1 to +0.1) | 0.1 | +0.3 | +0.2 / -0.1 | yes / no |
| `r2_units_loss_svc` minus `r2_fitted_loss_svc` | rose1_svc | -0.8 (-0.9 to -0.6) | 0.3 | +0.0 (-0.1 to +0.1) | 0.1 | +0.2 | -1.0 / -0.2 | yes / no |
| `r2_lobules_loss_svc` minus `r2_sprouts_loss_svc` | rose1_svc | +1.7 (+1.6 to +1.9) | 0.3 | +0.2 (+0.1 to +0.3) | 0.2 | +0.3 | +1.6 / +0.2 | yes / no |
| `r2_lobules_loss_svc` minus `r2_fitted_loss_svc` | rose1_svc | +0.6 (+0.4 to +0.9) | 0.3 | +0.2 (+0.1 to +0.4) | 0.2 | +0.2 | +0.5 / +0.1 | yes / no |
| `r2_sprouts_loss_svc` minus `r2_fitted_loss_svc` | rose1_svc | -1.1 (-1.2 to -1.0) | 0.3 | +0.0 (-0.0 to +0.1) | 0.1 | -0.1 | -1.1 / -0.1 | yes / no |

Giarratano:

| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |
|---|---|---|---|---|---|---|---|---|
| `r2_units_loss_svc` minus `r2_lobules_loss_svc` | giarratano | -0.3 (-0.8 to +0.1) | 0.6 | -0.3 (-0.4 to -0.2) | 0.2 | -0.4 | -0.6 / -0.5 | no / yes |
| `r2_units_loss_svc` minus `r2_sprouts_loss_svc` | giarratano | +2.0 (+1.8 to +2.2) | 0.2 | +0.8 (+0.7 to +0.9) | 0.1 | +0.5 | +2.7 / +1.1 | yes / yes |
| `r2_units_loss_svc` minus `r2_fitted_loss_svc` | giarratano | +1.3 (+0.7 to +1.9) | 0.9 | +1.2 (+1.0 to +1.4) | 0.3 | +1.0 | +1.3 / +1.6 | no / yes |
| `r2_lobules_loss_svc` minus `r2_sprouts_loss_svc` | giarratano | +2.4 (+2.0 to +2.7) | 0.6 | +1.1 (+0.9 to +1.2) | 0.2 | +0.9 | +3.3 / +1.6 | yes / yes |
| `r2_lobules_loss_svc` minus `r2_fitted_loss_svc` | giarratano | +1.6 (+0.9 to +2.4) | 0.9 | +1.5 (+1.3 to +1.7) | 0.3 | +1.4 | +2.0 / +2.1 | no / yes |
| `r2_sprouts_loss_svc` minus `r2_fitted_loss_svc` | giarratano | -0.7 (-1.2 to -0.2) | 0.9 | +0.4 (+0.2 to +0.6) | 0.3 | +0.5 | -1.4 / +0.5 | no / no |

| design | `large` (inner set): label marks, training pictures | mean grey, inner / superficial pictures | `all`: label marks | `thick` or `thin`: label marks | networks mark on real images: OCTA-500 (inner) / ROSE-1 superficial / Giarratano |
|---|---|---|---|---|---|
| units | 0.0622 | 87 / 58 | 0.449 | 0.311 | 0.043 / 0.241 / 0.498 |
| lobules | 0.0619 | 86 / 58 | 0.460 | 0.278 | 0.041 / 0.216 / 0.500 |
| sprouts | 0.0627 | 89 / 61 | 0.517 | 0.303 | 0.043 / 0.241 / 0.537 |
| fitted | 0.0619 | 90 / 61 | 0.501 | 0.288 | 0.043 / 0.224 / 0.506 |

- **OCTA-500.** The `large` label is the same vessels in all four designs (the same file in 19 to 23 of 24 eyes for any two designs, Dice 0.991 or more), so the designs differ by their pictures alone. At the graders' fraction the four lie within 0.5 points and no pair is above its yardstick in every pairing. In the rows lobules stands under units by 1.6 (+1.2 to +1.9), which is real by the spread (0.22 for one training) and is the marked share (0.0414 against 0.0432): +0.2 with both marking equally much. The report says exactly this.
- **ROSE-1 superficial.** Within 0.2 points at the graders' fraction; 1.7 in the rows, with labels that differ between the designs (`thick` or `thin` marks 0.278 to 0.311 of a picture). One wording is not exact: the rows are not "in the order of how little each design's label marks" (units' label marks most and sprouts scores lowest); they are in the order of how little each design's networks mark on the real images, with units and sprouts level.
- **Giarratano.** Units and lobules above sprouts and fitted by 0.8 to 1.5 points at the graders' fraction, in every one of the 16 pairings, above the yardstick in each of the four pairs. The labels part with the pictures: `all` marks 0.449 and 0.460 of a picture in units and lobules and 0.517 and 0.501 in sprouts and fitted (two designs' `all` labels of one eye overlap with a Dice of 0.62 to 0.65: they hold different capillaries, as they must). The report's reading, a finding about the label before one about a pattern, is the most that follows.
- **Rating.** The answer is a negative one and follows from the tables; "stands". The report's own "in sign only" names the same thing from the other side: differences exist (lobules' rows on OCTA-500, the two pairs on Giarratano), none can be put on a pattern.

### 5.3 Q3, the form: stands in sign only

| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |
|---|---|---|---|---|---|---|---|---|
| `r2_units_all_inner` minus `r2_units_loss_inner` | octa500_3m | +3.9 (+3.7 to +4.1) | 0.3 | +0.8 (+0.6 to +1.0) | 0.2 | +0.3 | +3.7 / +0.9 | yes / yes |
| `r2_sprouts_all_inner` minus `r2_sprouts_loss_inner` | octa500_3m | +4.5 (+4.1 to +4.8) | 0.5 | +0.6 (+0.2 to +0.9) | 0.7 | +0.3 | +4.4 / +0.7 | yes / no |
| `r2_units_all_svc` minus `r2_units_loss_svc` | rose1_svc | +0.1 (-0.0 to +0.2) | 0.1 | +0.7 (+0.6 to +0.8) | 0.2 | +1.0 | +0.1 / +0.7 | no / yes |
| `r2_sprouts_all_svc` minus `r2_sprouts_loss_svc` | rose1_svc | -0.2 (-0.2 to -0.2) | 0.0 | +1.3 (+1.2 to +1.3) | 0.1 | +1.6 | -0.2 / +1.3 | yes / yes |
| `r2_units_all_svc` minus `r2_units_loss_svc` | giarratano | +1.4 (+1.2 to +1.6) | 0.2 | +0.4 (+0.3 to +0.5) | 0.1 | +0.5 | +2.0 / +0.4 | yes / yes |
| `r2_sprouts_all_svc` minus `r2_sprouts_loss_svc` | giarratano | +2.0 (+1.8 to +2.3) | 0.4 | +0.5 (+0.4 to +0.6) | 0.1 | +0.5 | +2.2 / +0.2 | yes / yes |
| `r2_units_all_svc` minus `r2_units_loss_svc` | octa500_3m | +3.1 (+2.3 to +3.8) | 1.1 | +1.5 (+1.1 to +2.0) | 0.6 | +0.2 | +3.2 / +1.9 | yes / yes |

| a / b | pictures trained on (and for the threshold) | the label files | label marks, training pictures: a / b | label marks, validation pictures: a / b | mean grey of the training pictures (0 to 255): a / b | networks mark on real images: a / b |
|---|---|---|---|---|---|---|
| `r2_units_all_inner` / `r2_units_loss_inner` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 96 of 96 pictures | 0.062 / 0.062 | 0.051 / 0.051 | 100 / 87 | 0.049 / 0.043 |
| `r2_sprouts_all_inner` / `r2_sprouts_loss_inner` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 96 of 96 pictures | 0.063 / 0.063 | 0.051 / 0.051 | 104 / 89 | 0.050 / 0.043 |
| `r2_units_all_svc` / `r2_units_loss_svc` (rose1_svc) | 87 (9) / 87 (9) | `thick` or `thin`: no eye the same, Dice 0.948 (the lines alone 0.88) | 0.317 / 0.311 | 0.288 / 0.283 | 65 / 58 | 0.257 / 0.241 |
| `r2_sprouts_all_svc` / `r2_sprouts_loss_svc` (rose1_svc) | 87 (9) / 87 (9) | `thick` or `thin`: no eye the same, Dice 0.931 (the lines alone 0.87) | 0.311 / 0.303 | 0.289 / 0.281 | 71 / 61 | 0.268 / 0.241 |
| `r2_units_all_svc` / `r2_units_loss_svc` (giarratano) | 87 (9) / 87 (9) | `all`: no eye the same, Dice 0.978 | 0.469 / 0.449 | 0.465 / 0.446 | 65 / 58 | 0.467 / 0.498 |
| `r2_sprouts_all_svc` / `r2_sprouts_loss_svc` (giarratano) | 87 (9) / 87 (9) | `all`: no eye the same, Dice 0.979 | 0.539 / 0.517 | 0.523 / 0.499 | 71 / 61 | 0.499 / 0.537 |
| `r2_units_all_svc` / `r2_units_loss_svc` (octa500_3m) | 87 (9) / 87 (9) | `large`: the same file in 96 of 96 pictures | 0.062 / 0.062 | 0.051 / 0.051 | 65 / 58 | 0.037 / 0.034 |

- **The sign.** "All" minus "loss" is positive in every pairing on every test once the two networks mark equally much (+0.3 on OCTA-500, +1.3 on ROSE-1 superficial, +0.5 on Giarratano) and at the graders' fraction (+0.7, +1.0, +0.4), in both designs. "On no test the worse form" holds.
- **The size, against the yardstick.** OCTA-500: +4.2 (+3.7 to +4.8) in the rows, above the yardstick in both designs; at the graders' fraction +0.8 for units (above its yardstick of 0.2) and +0.6 for sprouts (smallest pairing +0.2, yardstick 0.7: not above). ROSE-1 superficial: nothing in the rows (-0.2 to +0.2, the two designs with opposite signs), +1.0 (+0.6 to +1.3) at the graders' fraction, above the yardstick in both designs. Giarratano: +1.7 (+1.2 to +2.3) in the rows, above the yardstick; +0.4 (+0.3 to +0.6) at the graders' fraction, above the yardstick and under a point.
- **The report's own rule.** "Yes" asks for the same sign in every pairing at the networks' own thresholds, the smallest pairing above a point and above the yardstick, and the sign kept at the graders' fraction. OCTA-500 and Giarratano meet it; ROSE-1 superficial does not (rows -0.2 to +0.2). Rated over the three tests the answer is "in sign only" by that rule.
- **What the rows of OCTA-500 measure.** The label is the same file in both forms; the pictures differ, and with them how much a network marks on real images: 0.049 against 0.043 (graders 0.065). Of the +4.2 points +0.3 remain with both marking equally much. The gain is real as a row and is a gain of marking more; section 6 says why it cannot be handed on as a size.
- **What else differs, and the report does not say.** On Giarratano and on ROSE-1 superficial the LABEL changes with the form, because every rule marks what the form shows: the `all` labels of the two forms overlap with a Dice of 0.978 (they mark 0.468 against 0.448 of a picture in units, 0.537 against 0.515 in sprouts), `thick` or `thin` with 0.93 to 0.95, the thin lines alone with 0.87. On those two tests "the form" is picture and label together, as the pattern is in Q2. Only on OCTA-500 is it the picture alone.

### 5.4 Q4, the label: stands

| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |
|---|---|---|---|---|---|---|---|---|
| `r2_units_loss_inner_large2` minus `r2_units_loss_inner` | octa500_3m | +9.3 (+9.0 to +9.7) | 0.4 | +3.7 (+3.5 to +4.0) | 0.2 | +2.3 | +9.3 / +4.0 | yes / yes |
| `r2_sprouts_loss_inner_large2` minus `r2_sprouts_loss_inner` | octa500_3m | +9.9 (+9.5 to +10.2) | 0.5 | +3.7 (+3.3 to +4.1) | 0.7 | +2.3 | +9.9 / +3.9 | yes / yes |

| a / b | pictures trained on (and for the threshold) | the label files | label marks, training pictures: a / b | label marks, validation pictures: a / b | mean grey of the training pictures (0 to 255): a / b | networks mark on real images: a / b |
|---|---|---|---|---|---|---|
| `r2_units_loss_inner_large2` / `r2_units_loss_inner` (octa500_3m) | 87 (9) / 87 (9) | pictures: the same 96 files; labels: Dice 0.85 | 0.083 / 0.062 | 0.067 / 0.051 | 87 / 87 | 0.057 / 0.043 |
| `r2_sprouts_loss_inner_large2` / `r2_sprouts_loss_inner` (octa500_3m) | 87 (9) / 87 (9) | pictures: the same 96 files; labels: Dice 0.84 | 0.085 / 0.063 | 0.069 / 0.051 | 89 / 89 | 0.058 / 0.043 |

- **Does the answer follow?** Yes: +9.6 (+9.0 to +10.2) in the rows, +3.7 (+3.3 to +4.1) at the graders' fraction, +2.3 with both marking equally much, in all 8 pairings; many times the yardstick at every reading; the same in units and in sprouts. On the ten validation eyes alone, which the rule's two numbers were not set on: +9.6 (+9.0 to +10.3) and +4.0 (+3.5 to +4.4).
- **What else differs.** Nothing in the pictures: the two sets of a design hold the same 96 files. The label is the whole difference: it marks a third more of a picture, and it changes two things at once, the cut (18.2 against 19.8 um) and the strokes (as wide as the vessel looks, against 2.3 px). Which of the two carries the gain was not separated; the report does not claim it was.
- **How much of it is asking for more.** The second label marks 0.082 to 0.084 of a picture where the graders mark 0.065; its networks then mark 0.058 of a real image, the pilot's 0.043. With the two networks of a pair marking equally much, +2.3 points remain; at the graders' fraction +3.7. So 24 % of the +9.6 is WHICH pixels are marked (wide vessels drawn wide, and the vessels between the two cuts); the rest is HOW MANY: a label that asks on its training pictures for 29 % more than the graders mark meets a network that marks 32 % less on real pictures than its label asks, and the network ends 12 % under the graders' amount where the pilot's label leaves it 34 % under.
- **Home ground.** Section 4.3. The rule was set on the labels of 140 of the 150 images scored, by two numbers and a form chosen on them; the ten other eyes agree. That makes the gain a gain of knowing how THESE graders label, which is what a label rule is for and what the test part, labelled by the same graders, would reward as well; it says nothing about another data set's graders.

### 5.5 Q5, the renderer: stands in sign only

| a minus b | test | rows: mean (range over the pairings) | yardstick | graders' fraction: mean (range) | yardstick | equal marked fractions | validation part alone: rows / graders' fraction | every pairing of one sign and beyond the yardstick: rows / graders' fraction |
|---|---|---|---|---|---|---|---|---|
| `r2_units_all_svc` minus `pilot_units_export_svc` | octa500_3m | -1.2 (-1.8 to -0.6) | 1.1 | +0.6 (+0.3 to +0.8) | 0.3 | -0.1 | -1.8 / +0.6 | no / no |
| `r2_units_all_svc` minus `pilot_units_physics_svc` | octa500_3m | -1.4 (-1.9 to -0.9) | 1.1 | -0.5 (-0.6 to -0.3) | 0.3 | -0.1 | -1.5 / -0.1 | no / yes |
| `r2_units_loss_svc` minus `pilot_units_export_svc` | octa500_3m | -4.3 (-4.6 to -4.0) | 0.4 | -1.0 (-1.4 to -0.6) | 0.6 | -0.4 | -5.0 / -1.3 | yes / no |
| `r2_units_loss_svc` minus `pilot_units_physics_svc` | octa500_3m | -4.5 (-4.7 to -4.2) | 0.4 | -2.0 (-2.3 to -1.7) | 0.6 | -0.4 | -4.7 / -1.9 | yes / yes |
| `r2_units_loss_inner` minus `pilot_units_export_svc` | octa500_3m | +4.7 (+4.5 to +5.0) | 0.3 | +2.6 (+2.3 to +2.8) | 0.3 | +0.6 | +4.6 / +3.0 | yes / yes |
| `r2_units_loss_inner` minus `pilot_units_physics_svc` | octa500_3m | +4.5 (+4.4 to +4.7) | 0.3 | +1.6 (+1.4 to +1.7) | 0.2 | +0.5 | +4.9 / +2.3 | yes / yes |
| `r2_units_all_inner` minus `pilot_units_export_svc` | octa500_3m | +8.6 (+8.4 to +8.7) | 0.2 | +3.4 (+3.1 to +3.6) | 0.3 | +1.2 | +8.3 / +3.9 | yes / yes |
| `r2_units_all_inner` minus `pilot_units_physics_svc` | octa500_3m | +8.4 (+8.4 to +8.5) | 0.1 | +2.3 (+2.2 to +2.4) | 0.2 | +0.8 | +8.6 / +3.2 | yes / yes |
| `r2_units_all_svc` minus `pilot_units_export_svc` | rose1_svc | -2.2 (-2.4 to -2.1) | 0.2 | +0.2 (+0.1 to +0.3) | 0.2 | -0.0 | -2.1 / +0.3 | yes / no |
| `r2_units_all_svc` minus `pilot_units_physics_svc` | rose1_svc | +0.4 (+0.4 to +0.5) | 0.1 | +3.0 (+2.9 to +3.0) | 0.2 | +2.5 | +0.3 / +2.9 | yes / yes |
| `r2_units_loss_svc` minus `pilot_units_export_svc` | rose1_svc | -2.3 (-2.4 to -2.2) | 0.2 | -0.5 (-0.5 to -0.4) | 0.1 | -0.8 | -2.2 / -0.4 | yes / yes |
| `r2_units_loss_svc` minus `pilot_units_physics_svc` | rose1_svc | +0.4 (+0.3 to +0.4) | 0.1 | +2.3 (+2.2 to +2.3) | 0.1 | +1.8 | +0.2 / +2.2 | yes / yes |
| `r2_units_all_svc` minus `pilot_units_export_svc` | giarratano | +1.7 (+1.7 to +1.8) | 0.2 | -0.8 (-0.9 to -0.8) | 0.1 | -0.8 | +2.4 / -1.1 | yes / yes |
| `r2_units_loss_svc` minus `pilot_units_export_svc` | giarratano | +0.4 (+0.3 to +0.5) | 0.2 | -1.2 (-1.3 to -1.1) | 0.1 | -1.4 | +0.4 / -1.5 | yes / yes |

| a / b | pictures trained on (and for the threshold) | the label files | label marks, training pictures: a / b | label marks, validation pictures: a / b | mean grey of the training pictures (0 to 255): a / b | networks mark on real images: a / b |
|---|---|---|---|---|---|---|
| `r2_units_all_svc` / `pilot_units_export_svc` (octa500_3m) | 87 (9) / 116 (12) |  | 0.062 / 0.058 | 0.051 / 0.056 | 65 / not measured | 0.037 / 0.038 |
| `r2_units_loss_svc` / `pilot_units_export_svc` (octa500_3m) | 87 (9) / 116 (12) |  | 0.062 / 0.058 | 0.051 / 0.056 | 58 / not measured | 0.034 / 0.038 |
| `r2_units_loss_inner` / `pilot_units_export_svc` (octa500_3m) | 87 (9) / 116 (12) |  | 0.062 / 0.058 | 0.051 / 0.056 | 87 / not measured | 0.043 / 0.038 |
| `r2_units_all_inner` / `pilot_units_export_svc` (octa500_3m) | 87 (9) / 116 (12) |  | 0.062 / 0.058 | 0.051 / 0.056 | 100 / not measured | 0.049 / 0.038 |

- The report's three statements follow from its tables, and it rates them "in sign only" itself. (a) The lift of round 1 units on OCTA-500 is the inner slab: against the pilot's sets the inner sets are ahead in every pairing at every reading, above the yardstick. That is Q1's effect seen from the pilot's side, not a property of the renderer's chain. (b) The deep row: section 5.6. (c) Superficial against superficial there is no common sign over tests and readings: no gain is shown.
- **What else differs** is most of it, as the report says: 24 other eyes, 87 pictures against 116, a `large` label that marks 0.062 against 0.058 of a training picture, and on ROSE-1 superficial and Giarratano other label policies. Nothing here is the renderer alone.

### 5.6 Q6, the deep slab: stands as a reading of four single trainings

| set | cl-F1@3 at its threshold (0.95, the end of the grid) | on the validation part | best threshold tried beyond the grid | at the fraction of the graders' grown lines | share of its marks in the labelled zone: by the report's formula / exactly | marks of a real image (graders' grown lines) | its grown label marks, training / validation pictures | the network marks there |
|---|---|---|---|---|---|---|---|---|
| `r2_units_loss_dvc` | 0.656 | 0.547 | 0.673 at 0.98 | 0.664 at 0.9618 | 0.772 / 0.776 | 0.038 (0.035) | 0.062 / 0.072 | 0.051 / 0.060 |
| `r2_lobules_loss_dvc` | 0.648 | 0.562 | 0.741 at 0.995 | 0.719 at 0.9856 | 0.683 / 0.686 | 0.051 (0.035) | 0.064 / 0.074 | 0.064 / 0.074 |
| `r2_sprouts_loss_dvc` | 0.660 | 0.584 | 0.729 at 0.995 | 0.719 at 0.9884 | 0.702 / 0.706 | 0.052 (0.035) | 0.072 / 0.082 | 0.066 / 0.078 |
| `r2_fitted_loss_dvc` | 0.620 | 0.548 | 0.738 at 0.998 | 0.722 at 0.9944 | 0.634 / 0.637 | 0.060 (0.035) | 0.068 / 0.079 | 0.067 / 0.079 |

- **The numbers** of the report's deep tables are mine (section 1). The four records are made again from their weights to the last digit, with thresholds chosen again at 0.95.
- **What can be read**, as the report says: these four networks put 0.64 to 0.78 of their marks into the zone in which the graders traced (0.119 of an image), where the pilot's two networks put 0.18 and 0.46 and the null set's 0.13. Four of four single trainings of four designs do it, which is some repetition; none is a second training of the same set.
- **What cannot be read**, as the report says: an order of the designs (one training each, no yardstick; the order turns between 0.95 and the best threshold); a row inside the grid (beyond 0.95 the score rises by 1.7 to 11.8 points); how a deep bed looks; a win over the filter as a segmentation.
- **Two wordings.** "At about the graders' amount": the networks mark 0.038 to 0.060 of an image where the graders' grown lines mark 0.035, that is 1.1 to 1.7 times as much. And the share of the marks in the zone is computed in the report from two fractions with different denominators (the zone's over all pixels, the marks' over the valid ones), which makes every share 0.5 % too small; the table gives both. Neither changes a reading.
- **Rating.** The report's "yes" here rates a reading, not an effect; as a reading it stands. The validation part is no cleaner than the rest for these rows (section 6, point 4).

## 6. What the report claims and the evidence does not carry (task 6)

1. **The sizes handed on "for the next training sets"** (In short, points 3 and 4; the verdict of the summary): "the second label rule (+9.6 in the rows of OCTA-500), the slab of both (+11.8) and every capillary in place of the stand-in loss (+4.2). No set has all three; ... whether the three add up is not known." The sentence is careful, and the report's own tables say more than "not known".
   - Two of the three are already together in the two best sets: the sets of the second rule are inner sets. From the superficial set of the same design with the pilot's label to them it is +18.4 (units) and +21.2 points (sprouts) in the rows: the slab's step under the pilot's label (+9.0 and +11.3) and the label's step on the inner pictures (+9.3 and +9.9). That two steps sum to the whole is arithmetic, not a finding: the fourth corner, the second label on superficial pictures, was not trained, so the test does not say whether the label's step is the same on both slabs. What it does say is that +9.6 and +11.8 are not gains still to be had over the rows of 0.860 to 0.864: those rows hold both. Of the three only the form is still to be had there.
   - The form cannot be expected to add its size there. A network's row cannot lie above its Dice at its best single threshold:

   | set (means of two trainings, OCTA-500) | marks on real images (graders 0.065) | Dice at its own threshold | at its best single threshold | room left to a better operating point, points |
   |---|---|---|---|---|
   | `r2_units_loss_svc` | 0.034 | 0.677 | 0.801 | 12.5 |
   | `r2_units_loss_inner` | 0.043 | 0.767 | 0.832 | 6.5 |
   | `r2_units_all_inner` | 0.049 | 0.805 | 0.838 | 3.3 |
   | `r2_units_loss_inner_large2` | 0.057 | 0.860 | 0.868 | 0.7 |
   | `r2_sprouts_loss_svc` | 0.032 | 0.653 | 0.805 | 15.2 |
   | `r2_sprouts_loss_inner` | 0.043 | 0.766 | 0.833 | 6.7 |
   | `r2_sprouts_all_inner` | 0.050 | 0.811 | 0.838 | 2.7 |
   | `r2_sprouts_loss_inner_large2` | 0.058 | 0.864 | 0.869 | 0.4 |
   | `kreitnerstroke` (the earlier simulator, stroke labels) | 0.060 | 0.831 | 0.834 | 0.3 |

     The form's +4.2 points were earned by marking more (+0.3 at equal marked fractions). A set with the second label stands 0.4 and 0.7 points under its best single threshold; under the pilot's label the form lifts the best single threshold by 0.7 (units) and 0.5 points (sprouts). If it does the same under the second label, a set with all three stands 1.0 to 1.4 points above the two best sets at the most, not 4.2. That set was not trained: this is what the test's own numbers let one expect, not a measurement. What the three effects share is one currency, the marked share on real images; each buys part of the same gap, and the gap is nearly closed in the two best sets.
2. **"Carried by the evidence: yes" for the form** (Q3). By the report's own rule it is "yes" on OCTA-500 and Giarratano and not on ROSE-1 superficial; at the graders' fraction on OCTA-500 it is +0.7 with a yardstick of 0.7; and on ROSE-1 superficial and Giarratano the label changes with the form, which the report states for the pattern (Q2) and not for the form (section 5.3). "Every capillary is the better or the level form at equal marking, on every test and in both designs" is what stands.
3. **"On their own pictures" as the measure of what carries over** (Q1: "19 % less on real images than on their own pictures"; Q4: "16 % less ..., as those of the pilot's label do (18 %)", from which: "what the rule changes is what is asked of the network, not what carries over to real pictures"). The own pictures are the 9 validation pictures of two eyes, and those two eyes carry less label than the 22 that are trained on:

   | sets (means) | label marks: 87 training pictures | 9 validation pictures | networks mark: training pictures | validation pictures | real images | graders | real against validation pictures | real against the training label | real against the graders |
   |---|---|---|---|---|---|---|---|---|---|
   | the four inner sets, form "loss", pilot's label | 0.062 | 0.051 | 0.059 | 0.052 | 0.043 | 0.065 | -19 % | -31 % | -35 % |
   | the two inner sets, form "all", pilot's label | 0.062 | 0.051 | 0.060 | 0.053 | 0.049 | 0.065 | -7 % | -21 % | -24 % |
   | the two sets of the second label | 0.084 | 0.068 | 0.077 | 0.069 | 0.058 | 0.065 | -16 % | -32 % | -12 % |
   | the four superficial sets on OCTA-500, pilot's label | 0.062 | 0.051 | 0.059 | 0.051 | 0.032 | 0.065 | -38 % | -49 % | -52 % |

     The percentages of the report are right as computed, and they are percentages against two sparse eyes. Against what the label asks on the pictures a network is trained on, the networks of the pilot's label mark 31 % less on real images and those of the second label 32 % less: the report's conclusion (the same shortfall under both labels) holds on that footing too, with a shortfall of a third, not a sixth. And it has a second side that the sentence leaves out: measured against the graders, the networks of the second label are 12 % short and those of the pilot's 34 %. The rule closes most of the gap to the graders' amount by asking for more than the graders mark.
4. **The validation part as the clean part.** The report reads every set against the filter "on the validation part, where its parameters were not searched". That is right of the filter. Of the sets it holds for OCTA-500 only (the second rule did not see eyes 10441 to 10450). The renderer's AngioVue numbers, the number of the stand-in loss among them, were fitted on statistics of all 30 scans of the ROSE-1 training folders (`render/real_reference.py`; its maker's account), which are the training AND the validation part of the split; and the stroke of the renderer's `all` label was set on Giarratano regions 1 to 30, again both parts (README of the sets). So for ROSE-1 and Giarratano a set's score on the validation part is no cleaner than on the rest. The report says that ROSE-1 rows are rows of a renderer fitted to ROSE-1; it does not say that this takes the validation part with it. No bar is crossed on either test, so no conclusion hangs on it.
5. **"The first simulated sets of this project above the best filter and above both rows of the earlier simulator in Dice."** True of the rows (0.860 to 0.864 against 0.812, 0.791 and 0.831), and the report adds the two limits itself (clDice; the earlier simulator's pictures never had this rule). Two things belong beside it when it is quoted. Under ONE label rule, the pilot's, the earlier simulator's pictures are ahead of every round 2 picture set in the rows (0.831 against 0.751 to 0.811) and level with the best of them at the graders' fraction (0.834 against 0.826 to 0.837): what round 2 has shown above the earlier simulator is a label rule fitted to the OCTA-500 graders, not yet pictures. And the rule's two numbers come from real labels of the set that is scored (section 4.3): "trained on simulated pictures alone" is true of the pictures and of every training; the label rule was read off 140 real labels.
6. **Smaller wordings.** (a) ROSE-1 superficial, Q2: "in the order of how little each design's label marks" (section 5.2). (b) Q6: "at about the graders' amount" for 1.1 to 1.7 times (section 5.6). (c) Q1: "Trainings of this question with a record: 12 of 12" beside an answer that rests on 16 trainings (the count is the queue's bookkeeping, which books four of them under Q2). (d) The deep table's cell for the pilot's thin-volume network "at the fraction of the graders' grown lines" is printed with 0.001 marked: it is not at that fraction, and no threshold is (section 1). (e) Q6: "inside it a tolerance of 3 px separates little: the null set's network has 0.866 there": 0.866 is that network's centre-line F1 inside the zone; its precision inside the zone, which the sentence and the bullet above it are about, is 0.870, as the bullet has it.

What the report could have claimed and did not: that every round 2 record is reproducible to the last digit from its weights when the network is put into the memory format of the harness (it reports 2e-04).

## 7. Corrections before the report is quoted

In order of weight. None changes a number of a table.

1. In short, points 3 and 4, and the verdict of the summary: do not hand the three sizes on as gains to be had together. Say that the two sets of the second rule already hold the slab of both and the second label (+18.4 and +21.2 points over the superficial sets with the pilot's label), so that of the three only the form is still to be had over them, and that with the second label a network stands 0.4 to 0.7 points under its best single threshold: by the test's own numbers the form has 1.0 to 1.4 points to add there at the most, not 4.2. "Every capillary" remains the form to render; its +4.2 is not a forecast.
2. Q3: "in sign only" by the report's own rule; add that on ROSE-1 superficial and Giarratano the label changes with the form.
3. Q1 and Q4: where "on their own pictures" is the yardstick of what carries over, say that these are two eyes whose labels mark a fifth less than the training labels, and give the shortfall against the training label (a third, under both labels) and against the graders (a third with the pilot's label, an eighth with the second).
4. Beside "above the best filter and above the earlier simulator": the earlier simulator's pictures under the pilot's rule against round 2's pictures under the same rule (point 5 of section 6).
5. "What is weak", point 6: the ROSE-1 fit of the renderer took all 30 scans of the training folders, so the validation part of ROSE-1 is not clean for these sets; the same for Giarratano and the stroke of `all`.
6. The wordings of section 6, point 6.

For the coordinator, not for the report: `eval/protocol.md` now carries round 2 sets in its list of spreads (written by the harness's own `fill_protocol.py`); `round2/judging/render/octa_render.py` is version 2 by now, and the file the sets were made with is `round3/render_v1/octa_render.py`; at the top of `restricted/_sheets/` lies `rose1_test_01_05_08.png` of 2 December 19:28, by its name a picture of three ROSE-1 TEST images, older than the harness's folder (not opened by me, not of this test); and since 22:02 another session runs development trainings of sets of its own with the same harness (records `dev__sim__g1*` in `eval/runs_dev/`): they are not of this test; every one of them rewrites `eval/results_dev.json` and `eval/results_dev.md`. Whether the harness's protocol check still passes with them I did not test (that check reads the test parts).

## 8. Limits of this verification

- 2 of the 54 trainings were made again. That the others are what their sets give rests on the same code, the same command, and on weights that give their records to the last digit.
- No further seed was trained. Where section 5 says "in sign only", the size stays open.
- The readings at the graders' fraction, at equal marked fractions and at the best single threshold are diagnoses, the colleague's and mine; they take rows apart and are not rows. "At the graders' fraction" uses the mean labelled fraction of the real images, "best single threshold" their labels.
- The sets: the label POLICIES were not made again from the networks (that `thick`, `thin`, the ring and the second label hold the vessels their rules name); what was checked is that the labels lie on their pictures, what they mark, what is the same between sets, the split, and for two eyes of 96 that network, pictures and the renderer's own label come out again. The second rule's two numbers were made again from the set maker's stored profiles, not from the real pictures. The set maker's comparison of the pictures with real ones (his section 6) was not made again.
- The harness itself was not verified again (its own check and the earlier verification stand for it); that my scores, written independently, give its records to the last digit for 54 records is a check of its scoring on this data.
- No sheet was looked at: nothing here rests on a picture. The sentences of the report that describe its sheets are one AI model's reading, as it says.
- No test part was read by any script, so nothing here says how a set would score there. One slip at the keyboard: when I looked up the FORMAT of the real files (22:20, a few lines typed into the interpreter, not a script), the listing went over the three folders of the OCTA-500 copy, `test` among them, and asked each file for its mode, size and data type. No pixel value was looked at, printed, kept or used.
- Unverified, and passed on as such where used: the renderer's maker's account of what its device numbers were fitted on (I read the line of his script and his summary, I did not run the fit), the continuity and twigs experiments, the anatomy judging.

## 9. Scripts, compute, what was changed

| script (`transfer/verify/`) | what it does | output (`transfer/verify/out/`) |
|---|---|---|
| `mylib.py` | own readers (development parts only), the network from its weights file, own scores | |
| `v2_records_audit.py` | every record by its statements and by the files; test mode, few labels, weights, job logs | `v2_audit.json` |
| `make_shadow.sh`, `retrain.py`, `v3_compare_retrained.py` | trainings from scratch in a shadow root; records and weights compared | `v3_retrained.json`; `verify/shadow/` |
| `v4_rescore.py` | all 82 networks applied again: thresholds, every score of every image, readings, histograms of the outputs | `v4/` |
| `model.py`, `v1_tables.py`, `v7_summary.py` | my own readings, pairs and yardsticks; every table of the report and the 29 rows of the summary against them | `v1_tables.json`, `v7_summary.json` |
| `v8_wrong.py` | the table of what the networks get wrong, by my own code | `v8_wrong.json` |
| `v5_sets.py`, `v5c_slabs.py` | the sets on disk: split, validation eyes, registration, what is the same between sets, the second rule; two eyes grown, built and rendered again, and the slabs by the networks' own beds | `v5_sets.json`, `v5c_slabs__*.json` |
| `v6_effects.py` | every question's pairs by every reading, the spread between trainings, what each network marks where | `v6_effects.json` |
| `v9_write_report.py`, `v9_part2.py` | this file; the sentences of the report's answers against my numbers | `transfer/verify.md`, `v9_sentences.json` |
| `chain.sh`, `chain2.sh` | the order in which the above ran, one process after the other | `logs/chain.log` |
| `v10_state_after.py` | what has changed since the checksums of 22:17 in the folders that were read | `state_after.txt`, `state_after.json` |

- **Trainings:** 2, the first never beside another process that had PyTorch loaded, the second for its first 5 seconds beside a training of another session that began in the same second and gave way (section 3) (`r2_sprouts_loss_inner_large2` seed 0: 387 s wall, 258 s CPU, 661 MB; `r2_lobules_loss_svc` seed 0: 235 s wall, 227 s CPU, 665 MB). Everything else was inference and arithmetic, one process at a time at `nice -n 5`, one thread: the reading of the 82 networks took 29 minutes, the two eyes 3, the rest under 15 together. The load average stood between about 4 and 7 throughout (other sessions' work); I did not wait for it, as the coordinator's note says, and changed nothing of the scheduling. No process of mine was built to hold more than about 1 GB (the trainings, measured: under 0.7 GB).
- **Weights:** the 2 of the shadow root (`verify/shadow/eval/weights/`, networks that saw simulated pictures only). No network of this verification saw a real label in training, none a ROSE image or label. No picture was written by any script of mine, so none shows ROSE; the outputs hold numbers per image and histograms of network outputs without positions. Nothing was put under `restricted/`.
- **Changed by me:** nothing outside `transfer/verify/` and this file. My scripts write under `transfer/verify/` only; the trainings wrote into the shadow root, whose `eval/` is a folder of its own (only the data, the restricted data, `research/` and the harness's code are links there, and they were read). By checksum (lists of 22:17 in `verify/out/state_before/`, compared again at 23:27: `verify/out/state_after.txt`, `v10_state_after.py`): the harness's code 47 of 47 files the same bytes, the 26 sets with their code 7,361 of 7,361, the colleague's files under `transfer/` 294 of 294, the renderer's top folder 20 of 20, the harness's records, weights and tables 388 of 390. What differs there is another session's, not mine: `eval/results_dev.json`, `eval/results_dev.md`, `eval/runs_dev/dev__sim__g1_units_dvc__rose1_dvc__unet__s0.json`, `eval/runs_dev/dev__sim__g1_units_inner__octa500_3m__unet__s0.json`, `eval/runs_dev/dev__sim__g1lumen_units_inner__octa500_3m__unet__s0.json`, `eval/runs_dev/dev__sim__g1old_units_dvc__rose1_dvc__unet__s0.json`, `eval/weights/g1_units_dvc__rose1_dvc__unet__s0.pt`, `eval/weights/g1_units_inner__octa500_3m__unet__s0.pt`, `eval/weights/g1lumen_units_inner__octa500_3m__unet__s0.pt`, `eval/weights/g1old_units_dvc__rose1_dvc__unet__s0.pt` (its development trainings of sets of its own rewrote the development table and added records and weights; no record or weight of round 2 or of the bar changed). By the time of the files: none under `round2/fitted`, `round2/lobules`, `round2/sprouts`, `round2/judging/sets`, `round2/judging/render`, `round2/judging/transfer`, `round3/render_v1`, `pilot`, `design/kit`, `design/units`, `eval/code`, `eval/runs`, `wt/engine_pin` has been written since I began at 22:13 (0 files), my own folder apart. The repository is named by no script of mine. The two networks built for section 4.4 were deleted when their eyes were done, the two eyes grown for them before this file was written.
- **Disk:** `transfer/verify/` holds 34 MB (out 28 MB, shadow 6 MB, logs 1 MB); 10G free on the disk when this was written.

