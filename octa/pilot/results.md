# Pilot of the pre-training test: the prototype sets on the real development parts

Run on 3 December 2026 (08:21 to 10:19 UTC) on eight of the 18 sets that `pilot/sets.md` describes and
`pilot/check.md` checked. Written 2026-12-03 10:19 by `pilot/runs_work/write_report.py` from
`pilot/results.json`: every table, and every number in the text, is filled in from the run records when
the file is written; none is typed. The trail of the work, with every hypothesis and what came of it:
`pilot/runs_log.md`.

What this run is. Since the sets were made, both instrument prototypes have been judged and superseded
(the thin volume draws capillaries too dim, the picture plane draws every capillary bright), and the
capillary patterns are being redesigned. So this run chooses nothing between designs or instruments. It
takes the whole path once (set, harness, report, check) and leaves a "before" measurement that later
sets are held against. The coordinator set the queue (section 1); everything outside it is listed in
section 11 as not run. Everything here is the development mode: real training and validation parts, no
test image, no few-label run.

Names: `physics` is the thin-volume instrument, `export` the picture-plane instrument; `svc` the
superficial slab, `dvc` the deep complex; `units` and `mesh` are capillary designs, `trees` the drawn
arterioles and venules alone, `meshnotwigs` the design mesh on trees without the twigs under 12 um. A
"point" is 0.01 of a score.

## In short

1. **The path works.** All 22 trainings of the queue ran (20 on simulated sets, 2 on real labels for the
   reverse test); none failed, none had to be repeated, every saved network gives its record again, and
   nothing of the harness, the sets or the repository was changed. 83 minutes of CPU, one thread per
   process, no process above 713 MB.
2. **Against the bar** (primary score, whole development part; section 9.1 has the table). The prototype
   sets are clear of the null set on the two tests that can tell (OCTA-500: 0.644 to 0.736 against
   0.611; ROSE-1 superficial: 0.638 to 0.695 against 0.521). They are below the earlier simulator on
   OCTA-500 (0.791) and around it on ROSE-1 superficial (0.687). They are below the best filter on every
   superficial test (0.812, 0.740; Giarratano 0.837 against 0.861). ROSE-1 rows: instrument presets
   fitted on statistics of all 39 ROSE-1 pictures of the slab, the 9 test pictures among them; the
   prototypes' label constants on all 39 labels.
3. **Why OCTA-500 is low: the operating point, not the ranking.** The six networks mark 0.032 to 0.046
   of a real image where the graders mark 0.065. Marking as many pixels as the graders, the four sets
   with capillaries would score 0.792 to 0.817, where the earlier simulator stands by the same reading
   (0.804). The likeliest cause is the `large` label, which cuts by a lumen that the pictures do not
   show: a network trained on the real labels, read the other way, marks 1.0 to 2.0 times what that
   label marks in the simulated pictures. The slab (superficial against a projection of both plexuses)
   may add to it; this run cannot split the two.
4. **Capillaries against trees only.** With the picture-plane instrument the set with capillaries is
   ahead in both seeds on both tests (by 1.4 and 6.3 points on OCTA-500, 2.1 and 3.9 on ROSE-1
   superficial; the size follows the trees-only set, which is the unsteady one). With the thin-volume
   instrument (one training each) they add nothing or cost (-1.4 and -8.0 points on OCTA-500). In every
   pair the network of the set with capillaries ranks pixels better and no longer marks capillary clumps
   as large vessels; it also marks less, and that is what the rows show.
5. **The thin twigs** change nothing that this run can see (+1.2 and -0.4 points, one training each).
6. **One training per set does not order sets.** A second seed moved units_export_svc by 0.2 points and
   trees_export_svc by 4.7 on OCTA-500 (0.2 and 1.6 on ROSE-1 superficial). 12 of the 16 rows (a set on
   a test) are one training.
7. **The deep row is upside down.** On ROSE-1 deep the thin-volume set scores 0.444 (above the filter's
   0.367) and the picture-plane set 0.213: the network of the fainter pictures could not learn its label
   and kept the band round the avascular zone, which the test rewards.
8. **The reverse test.** The network trained on the real Giarratano labels reads the picture-plane
   pictures with capillaries as easily as real regions (0.896 against 0.884) and finds their label too
   wide; in the thin-volume pictures it leaves out 40 to 42 % of the capillary label, on pixels that are
   dark. The network trained on the real OCTA-500 labels agrees with no set's `large` label (0.625 to
   0.751 against 0.909 on real images).
9. **What went wrong or was awkward** (section 10): the `large` rule and the deep ring rule decided
   their rows; the harness's tables show one operating point and no ranking; its own check
   (`check_protocol.py`) fails after any development run until the protocol is filled again (1 of 139
   checks here); other sessions' load let only 5 of the 22 jobs run beside another.
10. **What this run cannot say** (section 9.6): anything about the simulator that is being built, an
    order of designs or instruments, a result on a test part, or whether such pictures help once a few
    real labels exist.

## 1. What was run

The queue, in the order it ran (`runs_work/run_queue.py`; one job is one training):

| stage | what | trainings | state |
|---|---|---|---|
| i | seed 0 on OCTA-500 and ROSE-1 superficial for the six superficial sets units_export_svc, trees_export_svc, units_physics_svc, trees_physics_svc, mesh_physics_svc, meshnotwigs_physics_svc | 12 | done, 12 of 12 |
| ii | seed 0 on Giarratano for units_export_svc and trees_export_svc | 2 | done, 2 of 2 |
| iii | seed 0 on ROSE-1 deep for units_export_dvc, then units_physics_dvc | 2 | done, 2 of 2 |
| iv | seed 1 on OCTA-500 and ROSE-1 superficial for units_export_svc and trees_export_svc | 4 | done, 4 of 4 |
| v | the reverse test: the harness's U-Net on the real Giarratano training labels and on the real OCTA-500 training labels, applied to the six superficial sets of stage i | 2, on real labels (no ROSE) | done, 2 of 2 |

- The command for a set, as the task gives it: `OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1
  eval/venv/bin/python -I eval/code/evaluate_simulated.py --set pilot/sets/<set> --tag pilot_<set>
  --nets unet --dev --seeds <seed> --tests <test>`; one call per set, test and seed, so that the queue
  could be ordered by test.
- Tags: `pilot_<set name>`, fresh. Every record carries the fingerprint of the images and labels it was
  made from, so these rows belong to the sets as the check left them (thin labels mended): before the
  first run all 8082 files of `pilot/sets/` were compared with the check's list of checksums of after
  its mend, and are identical.
- Before the queue: the harness's `--check-only` on the eight sets with these tags: exit 0 for all
  (`runs_work/check_only/`); the superficial sets carry one warning, for OCTA-500 (the slab).
- Records: `eval/runs_dev/dev__sim__pilot_*` (20 files); weights of these networks, which saw simulated
  pictures only: `eval/weights/pilot_*` (20 files); the harness's own tables with these rows:
  `eval/results_dev.md`. The harness's code, the sets and the repository were not changed.
- After the trainings, without any further training: `runs_work/diagnose.py` (each saved network on the
  development images again: it reproduces its record to 0.0006 or better in every score of every image;
  then the readings of sections 6 and 8), `runs_work/sheets.py`, `runs_work/collect.py` (the numbers of
  this file).

## 2. How to read the rows

- **Development parts.** A network trained on simulated pictures has seen no real label, so the real
  training and validation parts are unseen data for it: 150 eyes of OCTA-500, 30 images of each ROSE-1
  slab, 30 regions of Giarratano. No test part was read.
- **The bar** (`eval/results_dev.md`): the best classical filter, the U-Net trained on the null set
  (random bright curves, no anatomy), the U-Net trained on the earlier public simulator's set (Kreitner
  et al. 2024), and for orientation the U-Net trained on all real labels, which has a score on the
  validation part only. The filter's parameters were searched on images of the training part: its score
  on the whole development part is optimistic, its score on the validation part is clean but rests on 10
  eyes, 5 images and 9 regions.
- **Home ground.** The label rules of the prototypes and of the pilot were fitted on training parts (and
  some on more: next point), so the training parts, 140 of the 150 eyes and 25 and 21 of the 30 images
  and regions, are home ground for them. The Giarratano labels mark 0.434 of the training part and 0.371
  of the validation part: a rule that suits the one suits the other less.
- **ROSE-1 is not "no real test image was used".** The check of the sets found (`pilot/check.md`,
  section 5): both instruments' AngioVue presets were fitted on statistics of all 39 ROSE-1 pictures of
  each slab, the 9 test pictures of the harness among them, and the prototypes' own label constants on
  all 39 ROSE-1 labels (thin volume: also on all 55 Giarratano labels). The sentence holds for OCTA-500
  only. It stands again above each ROSE-1 table.
- **Label policies.** Only `labels/large` (OCTA-500) is one rule for both instruments. `all`, `thick`
  and `thin` are each prototype's own policy: a difference between the instruments on Giarratano and
  ROSE-1 is a difference of picture and label. The thin-volume labels mark more than its pictures show.
  The deep label is the pilot's ring rule, which by the check traces 2.6 to 3.3 times what the graders
  traced and, grown by a pixel as the harness trains it, fills 75 to 86 % of its ring (real: 38 %): a
  deep row says whether a network finds the ring, not how good a design or an instrument is.
- **OCTA-500 shows another slab.** The sets show the superficial slab, the test images the projection
  from the inner limiting membrane to the outer plexiform layer (both plexuses). The harness writes the
  warning into every record ("slab of the set is svc, of the test set inner_retina"). The mismatch is
  the same for every set of the pilot and does not hold for the earlier simulator, whose set is a
  projection of both.
- **Spread between trainings.** Most rows are one training. The bar has three, three, two and one seeds;
  the null set's seeds differ by up to 2.4 points; the two prototype sets with a second seed are in
  section 4. The protocol's yardstick is that a difference under a point between two sets (two points
  against the null row) is nothing; section 4 shows that for sets like these a point is not enough.
- **One network, one length of training.** Every row is the small U-Net (118305 parameters) after 2000
  steps of batch 4 on the 116 training pictures of a set (29 eyes), with the threshold taken from its 12
  validation pictures (three eyes).

## 3. The tables

In every table: the primary score of the test on the whole development part, on the training part and on
the validation part; in a cell with several seeds the mean stands first and the seeds in brackets. "The
set's own label marks" is the share of pixels of the training target on the simulated training pictures;
"marked / labelled" the share that the network marks on the real images and the share that the graders
marked. The tables of differences are on the same real images: mean +- standard deviation of the
per-image differences and, in brackets, the number of images on which the set is the better one; a set
or a row of the bar with several seeds enters with its mean over the seeds.

### 3.1 OCTA-500 3 mm: large vessels (Dice)

The one test on which both instruments carry the same label rule, and the one for which the check of the
sets found nothing of the test part in a preset or a label constant of a prototype (the stroke width of
the pilot's `large` rule, 2.3 px, is the protocol's, measured on all 200 labels and the same on the 140
training labels). The sets show the superficial slab only (section 2).

| trained on | seeds | Dice: whole development part (150) | training part (140) | validation part (10) | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | marked / labelled pixels | the set's own label marks | threshold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| best filter (adaptive threshold; optimistic on the training part) | - | 0.812 | 0.813 | 0.802 | 0.829 | 0.897 | 0.918 | 0.879 | 0.065 / 0.065 | - | - |
| NULL SET (no anatomy), U-Net | 0, 1, 2 | 0.611 (0.615 / 0.598 / 0.622) | 0.612 (0.615 / 0.598 / 0.623) | 0.600 (0.604 / 0.587 / 0.608) | 0.610 | 0.657 | 0.912 | 0.518 | 0.033 / 0.065 | 0.067 | 0.45, 0.45, 0.5 |
| earlier simulator, U-Net | 0, 1, 2 | 0.791 (0.788 / 0.791 / 0.793) | 0.791 (0.788 / 0.791 / 0.793) | 0.789 (0.787 / 0.790 / 0.791) | 0.870 | 0.912 | 0.934 | 0.893 | 0.082 / 0.065 | 0.091 | 0.55, 0.55, 0.55 |
| earlier simulator's pictures with a stroke label, U-Net | 0 | 0.831 | 0.832 | 0.825 | 0.872 | 0.911 | 0.930 | 0.894 | 0.060 / 0.065 | 0.067 | 0.5 |
| all real training labels, U-Net (2000 steps) | 0 | - | - | 0.909 | - | - | - | - | - | - | - |
| **units_export_svc** | 0, 1 | 0.719 (0.718 / 0.721) | 0.719 (0.718 / 0.720) | 0.721 (0.718 / 0.723) | 0.732 | 0.769 | 0.997 | 0.628 | 0.038 / 0.065 | 0.058 | 0.5, 0.5 |
| **trees_export_svc** | 0, 1 | 0.681 (0.705 / 0.657) | 0.681 (0.705 / 0.658) | 0.678 (0.703 / 0.653) | 0.716 | 0.775 | 0.986 | 0.643 | 0.035 / 0.065 | 0.057 | 0.5, 0.5 |
| **units_physics_svc** | 0 | 0.721 | 0.721 | 0.718 | 0.755 | 0.796 | 0.996 | 0.665 | 0.038 / 0.065 | 0.058 | 0.45 |
| **trees_physics_svc** | 0 | 0.736 | 0.736 | 0.724 | 0.775 | 0.833 | 0.933 | 0.757 | 0.046 / 0.065 | 0.057 | 0.5 |
| **mesh_physics_svc** | 0 | 0.656 | 0.657 | 0.641 | 0.689 | 0.735 | 0.996 | 0.585 | 0.033 / 0.065 | 0.057 | 0.5 |
| **meshnotwigs_physics_svc** | 0 | 0.644 | 0.644 | 0.637 | 0.676 | 0.724 | 0.994 | 0.572 | 0.032 / 0.065 | 0.057 | 0.5 |

| set (mean over its seeds) | minus best filter, whole development part (optimistic for the filter) | minus best filter, validation part (clean) | minus NULL SET | minus earlier simulator | minus earlier simulator's pictures with a stroke label |
|---|---|---|---|---|---|
| units_export_svc | -0.093 +- 0.036 (0 of 150) | -0.081 +- 0.034 (0 of 10) | +0.108 +- 0.044 (149 of 150) | -0.071 +- 0.039 (5 of 150) | -0.112 +- 0.032 (0 of 150) |
| trees_export_svc | -0.131 +- 0.042 (0 of 150) | -0.123 +- 0.038 (0 of 10) | +0.070 +- 0.045 (140 of 150) | -0.110 +- 0.046 (0 of 150) | -0.150 +- 0.039 (0 of 150) |
| units_physics_svc | -0.091 +- 0.035 (1 of 150) | -0.084 +- 0.042 (0 of 10) | +0.110 +- 0.051 (150 of 150) | -0.070 +- 0.043 (6 of 150) | -0.110 +- 0.032 (0 of 150) |
| trees_physics_svc | -0.077 +- 0.032 (1 of 150) | -0.077 +- 0.041 (0 of 10) | +0.124 +- 0.045 (150 of 150) | -0.055 +- 0.037 (8 of 150) | -0.096 +- 0.027 (0 of 150) |
| mesh_physics_svc | -0.157 +- 0.040 (0 of 150) | -0.161 +- 0.059 (0 of 10) | +0.044 +- 0.048 (129 of 150) | -0.135 +- 0.049 (1 of 150) | -0.176 +- 0.040 (0 of 150) |
| meshnotwigs_physics_svc | -0.168 +- 0.041 (0 of 150) | -0.165 +- 0.057 (0 of 10) | +0.033 +- 0.048 (117 of 150) | -0.147 +- 0.049 (0 of 150) | -0.188 +- 0.040 (0 of 150) |

- Above the null set: every set, by 3.3 to 12.4 points. The two smallest margins, 3.3 and 4.4 points
  (the two mesh sets, one training each, better on 117 of 150 and 129 of 150 eyes), are not safe against
  the spread between trainings that section 4 finds; the other four are. At the graders' number of
  pixels all six stand 13.7 to 19.2 points above the null set (section 6).
- Below the earlier simulator: every set, by 5.5 to 14.7 points; and by 9.6 to 18.8 points below the
  earlier simulator's pictures with a stroke label, which is the like-for-like row, because the pilot's
  `large` label is a stroke of constant width as well.
- Below the best filter: every set, by 7.7 to 16.8 points on the whole development part and 7.7 to 16.5
  on the validation part, where the filter's parameters were not searched. No set is better than the
  filter on more than 1 of the 150 eyes.
- What the six have in common is that they are precise and incomplete: cl-prec@3 0.933 to 0.997,
  cl-rec@3 0.572 to 0.757; they mark 0.032 to 0.046 of the pixels where the graders mark 0.065 and their
  own training labels 0.057 to 0.058. Section 6 takes this apart: it is the operating point, not the
  ranking of the pixels, that puts them below the earlier simulator.
- The order of the rows on this test: trees_physics_svc 0.736, units_physics_svc 0.721, units_export_svc
  0.719, trees_export_svc 0.681, mesh_physics_svc 0.656, meshnotwigs_physics_svc 0.644. It is an order
  of single trainings and, for two sets, of means of two that lie 0.2 and 4.7 points apart (section 4):
  not an order of the sets.

### 3.2 ROSE-1 superficial: thick vessels as pixels and centre lines (Dice)

Every row of a prototype set in this table: instrument presets fitted on statistics of all 39 ROSE-1
pictures of the slab, the 9 test pictures among them; the prototypes' label constants on all 39 labels.
A network of such a row has seen no ROSE image or label, but its training pictures were shaped by
statistics of the test pictures as well.

| trained on | seeds | Dice: whole development part (30) | training part (25) | validation part (5) | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | marked / labelled pixels | the set's own label marks | threshold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| best filter (multi-scale vesselness; optimistic on the training part) | - | 0.740 | 0.744 | 0.719 | 0.633 | 0.814 | 0.895 | 0.758 | 0.188 / 0.197 | - | - |
| NULL SET (no anatomy), U-Net | 0, 1 | 0.521 (0.509 / 0.532) | 0.523 (0.511 / 0.535) | 0.508 (0.499 / 0.517) | 0.416 | 0.575 | 0.874 | 0.439 | 0.093 / 0.197 | 0.193 | 0.45, 0.4 |
| earlier simulator, U-Net | 0, 1 | 0.687 (0.687 / 0.688) | 0.691 (0.691 / 0.692) | 0.668 (0.668 / 0.669) | 0.616 | 0.855 | 0.832 | 0.893 | 0.222 / 0.197 | 0.227 | 0.5, 0.5 |
| all real training labels, U-Net (1500 steps) | 0 | - | - | 0.772 | - | - | - | - | - | - | - |
| **units_export_svc** | 0, 1 | 0.695 (0.694 / 0.696) | 0.700 (0.699 / 0.701) | 0.672 (0.671 / 0.673) | 0.613 | 0.861 | 0.837 | 0.897 | 0.203 / 0.197 | 0.309 | 0.45, 0.5 |
| **trees_export_svc** | 0, 1 | 0.665 (0.673 / 0.657) | 0.670 (0.678 / 0.662) | 0.641 (0.650 / 0.632) | 0.647 | 0.853 | 0.832 | 0.886 | 0.239 / 0.197 | 0.192 | 0.5, 0.5 |
| **units_physics_svc** | 0 | 0.668 | 0.673 | 0.648 | 0.558 | 0.855 | 0.777 | 0.966 | 0.200 / 0.197 | 0.207 | 0.4 |
| **trees_physics_svc** | 0 | 0.668 | 0.671 | 0.650 | 0.573 | 0.856 | 0.822 | 0.906 | 0.171 / 0.197 | 0.131 | 0.5 |
| **mesh_physics_svc** | 0 | 0.638 | 0.642 | 0.620 | 0.534 | 0.845 | 0.756 | 0.974 | 0.197 / 0.197 | 0.202 | 0.4 |
| **meshnotwigs_physics_svc** | 0 | 0.642 | 0.646 | 0.624 | 0.538 | 0.853 | 0.774 | 0.964 | 0.184 / 0.197 | 0.197 | 0.45 |

| set (mean over its seeds) | minus best filter, whole development part (optimistic for the filter) | minus best filter, validation part (clean) | minus NULL SET | minus earlier simulator |
|---|---|---|---|---|
| units_export_svc | -0.045 +- 0.017 (0 of 30) | -0.047 +- 0.036 (0 of 5) | +0.175 +- 0.040 (30 of 30) | +0.008 +- 0.011 (24 of 30) |
| trees_export_svc | -0.075 +- 0.032 (0 of 30) | -0.078 +- 0.055 (0 of 5) | +0.145 +- 0.051 (30 of 30) | -0.022 +- 0.012 (0 of 30) |
| units_physics_svc | -0.071 +- 0.020 (0 of 30) | -0.071 +- 0.035 (0 of 5) | +0.148 +- 0.040 (30 of 30) | -0.019 +- 0.011 (3 of 30) |
| trees_physics_svc | -0.072 +- 0.014 (0 of 30) | -0.069 +- 0.021 (0 of 5) | +0.147 +- 0.032 (30 of 30) | -0.020 +- 0.017 (5 of 30) |
| mesh_physics_svc | -0.102 +- 0.023 (0 of 30) | -0.099 +- 0.034 (0 of 5) | +0.118 +- 0.040 (30 of 30) | -0.049 +- 0.012 (0 of 30) |
| meshnotwigs_physics_svc | -0.097 +- 0.019 (0 of 30) | -0.095 +- 0.028 (0 of 5) | +0.122 +- 0.037 (30 of 30) | -0.045 +- 0.013 (0 of 30) |

- Above the null set: every set, by 11.8 to 17.5 points, on all 30 images. This floor depends on which
  curves a null set traces: the protocol's quick null set, which has no row in the tables, scored 0.606
  on the test part (protocol, section 9.3); held against that floor, about 3.2 to 8.9 points remain,
  across two different parts of the data.
- Around the earlier simulator: from -4.9 to +0.8 points. Only units_export_svc is above it (+0.008,
  better on 24 of 30 images), by less than a point.
- Below the best filter: every set, by 4.5 to 10.2 points on the whole development part and 4.7 to 9.9
  on the validation part (five images); no set is better than the filter on a single image of the 30 (0
  of 180 comparisons).
- In the centre-line scores the sets are where the earlier simulator is and above the filter in cl-F1@3
  (0.845 to 0.861 against 0.855 and 0.814): they find the labelled vessels (cl-rec@3 0.886 to 0.974) and
  lose Dice by where and how wide they mark.
- The handicap that the check of the sets expected for the picture-plane sets does not show as
  over-marking: units_export_svc was trained on a label that marks 0.309 of its pictures and marks 0.203
  of the real ones (graders 0.197). Section 6 and section 8 say what it marks instead.

### 3.3 Giarratano: every visible vessel (Dice)

Two sets only (stage ii). Without labels this test cannot tell a simulator from the null set (protocol,
section 9.3), and the rows say so again.

| trained on | seeds | Dice: whole development part (30) | training part (21) | validation part (9) | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | marked / labelled pixels | the set's own label marks | threshold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| best filter (multi-scale vesselness; optimistic on the training part) | - | 0.861 | 0.867 | 0.848 | 0.885 | 0.987 | 0.979 | 0.995 | 0.440 / 0.415 | - | - |
| NULL SET (no anatomy), U-Net | 0, 1, 2 | 0.836 (0.842 / 0.834 / 0.834) | 0.843 (0.848 / 0.840 / 0.841) | 0.821 (0.826 / 0.819 / 0.817) | 0.871 | 0.979 | 0.964 | 0.998 | 0.445 / 0.415 | 0.436 | 0.5, 0.5, 0.5 |
| earlier simulator, U-Net | 0, 1, 2 | 0.839 (0.837 / 0.839 / 0.841) | 0.845 (0.843 / 0.845 / 0.846) | 0.826 (0.823 / 0.825 / 0.829) | 0.871 | 0.986 | 0.977 | 0.997 | 0.403 / 0.415 | 0.416 | 0.5, 0.5, 0.5 |
| all real training labels, U-Net (1000 steps) | 0 | - | - | 0.884 | - | - | - | - | - | - | - |
| **units_export_svc** | 0 | 0.837 | 0.848 | 0.812 | 0.881 | 0.990 | 0.983 | 0.998 | 0.540 / 0.415 | 0.572 | 0.5 |
| **trees_export_svc** | 0 | 0.573 | 0.561 | 0.602 | 0.566 | 0.794 | 0.997 | 0.675 | 0.179 / 0.415 | 0.186 | 0.5 |

| set (mean over its seeds) | minus best filter, whole development part (optimistic for the filter) | minus best filter, validation part (clean) | minus NULL SET | minus earlier simulator |
|---|---|---|---|---|
| units_export_svc | -0.024 +- 0.022 (5 of 30) | -0.036 +- 0.024 (0 of 9) | +0.001 +- 0.025 (16 of 30) | -0.002 +- 0.027 (16 of 30) |
| trees_export_svc | -0.288 +- 0.168 (4 of 30) | -0.246 +- 0.202 (2 of 9) | -0.263 +- 0.173 (5 of 30) | -0.266 +- 0.160 (5 of 30) |

- units_export_svc is level with the null set (+0.001, better on 16 of 30 regions) and with the earlier
  simulator (-0.002, 16 of 30), and 2.4 points below the filter (3.6 on the validation part). It marks
  0.540 of the pixels where the rater marked 0.415: here the wide marks of its training label (0.572) do
  come through (section 6).
- trees_export_svc, which has never seen a capillary, marks 0.179 of the pixels and scores 0.573: 26.4
  points below the set with capillaries and 26.3 below the null set. On this test the capillaries are
  the label.

### 3.4 ROSE-1 deep: centre lines at the avascular zone (cl-F1@3)

Every row of a prototype set in this table: instrument presets fitted on statistics of all 39 ROSE-1
pictures of the slab, the 9 test pictures among them; the prototypes' label constants on all 39 labels.
Two sets (stage iii), one training each, on a test that the protocol calls weak (section 11, point 3)
and with a label rule that the check of the sets calls a test of the ring only. Read cl-rec@1 and the
marked fraction in the zone beside cl-F1@3.

| trained on | seeds | cl-F1@3: whole development part (30) | training part (25) | validation part (5) | cl-rec@3 | cl-prec@3 | cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice | marked in zone | marked / labelled, whole image | the set's own label marks | threshold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| best filter (multi-scale vesselness; optimistic on the training part) | - | 0.367 | 0.369 | 0.353 | 0.454 | 0.357 | 0.593 | 0.364 | 0.331 | 0.062 | 0.021 / 0.035 | - | - |
| NULL SET (no anatomy), U-Net | 0 | 0.190 | 0.192 | 0.177 | 0.870 | 0.108 | 0.866 | 0.675 | 0.133 | 0.260 | 0.247 / 0.035 | 0.288 | 0.5 |
| earlier simulator, U-Net | 0 | 0.168 | 0.170 | 0.157 | 0.942 | 0.093 | 0.900 | 0.769 | 0.106 | 0.396 | 0.423 / 0.035 | 0.382 | 0.5 |
| all real training labels, U-Net (1500 steps) | 0 | - | - | 0.591 | - | - | - | - | - | - | - | - | - |
| **units_export_dvc** | 0 | 0.213 | 0.223 | 0.161 | 0.431 | 0.153 | 0.495 | 0.326 | 0.164 | 0.134 | 0.071 / 0.035 | 0.057 | 0.95 |
| **units_physics_dvc** | 0 | 0.444 | 0.457 | 0.379 | 0.742 | 0.353 | 0.769 | 0.544 | 0.337 | 0.304 | 0.086 / 0.035 | 0.057 | 0.7 |

| set (mean over its seeds) | minus best filter, whole development part (optimistic for the filter) | minus best filter, validation part (clean) | minus NULL SET | minus earlier simulator |
|---|---|---|---|---|
| units_export_dvc | -0.154 +- 0.194 (7 of 30) | -0.192 +- 0.186 (1 of 5) | +0.023 +- 0.178 (18 of 30) | +0.045 +- 0.164 (18 of 30) |
| units_physics_dvc | +0.078 +- 0.139 (21 of 30) | +0.026 +- 0.060 (2 of 5) | +0.255 +- 0.136 (29 of 30) | +0.276 +- 0.128 (29 of 30) |

- units_physics_dvc scores 0.444: above the best filter (+0.078 on the whole development part, better on
  21 of 30 images; +0.026 on the five validation images) and far above the null set and the earlier
  simulator, neither of which has a ring to learn. It is the only row of this pilot that is above a
  filter. The network trained on all real labels stands at 0.591 on the validation part (under-trained:
  protocol, section 11).
- units_export_dvc scores 0.213, with a spread over the images of 0.149: on some images it marks next to
  nothing. It is 15.4 points below the filter and 2.3 above the null set, which is inside what one seed
  leaves open on these 30 images (the protocol reads 3 points of cl-F1@3 as nothing there).
- So the instrument that the check called the weaker one for this test comes out ahead, by 23.1 points,
  on 27 of the 30 images. Section 8 says why this is no praise of its pictures: its network has learned
  the place of the ring, which the faint thin-volume pictures leave as the only thing to learn.

## 4. Spread between seeds

Two prototype sets have a second training (stage iv); the rows of the bar that have several stand beside
them. Primary score on the whole development part.

| trained on | test | primary score of each seed | largest minus smallest | SD between seeds |
|---|---|---|---|---|
| units_export_svc | octa500_3m | 0.718 / 0.721 | 0.002 | 0.002 |
| trees_export_svc | octa500_3m | 0.705 / 0.657 | 0.047 | 0.033 |
| NULL SET | octa500_3m | 0.615 / 0.598 / 0.622 | 0.024 | 0.012 |
| earlier simulator | octa500_3m | 0.788 / 0.791 / 0.793 | 0.004 | 0.002 |
| units_export_svc | rose1_svc | 0.694 / 0.696 | 0.002 | 0.001 |
| trees_export_svc | rose1_svc | 0.673 / 0.657 | 0.016 | 0.011 |
| NULL SET | rose1_svc | 0.509 / 0.532 | 0.023 | 0.016 |
| earlier simulator | rose1_svc | 0.687 / 0.688 | 0.001 | 0.001 |
| NULL SET | giarratano | 0.842 / 0.834 / 0.834 | 0.008 | 0.004 |
| earlier simulator | giarratano | 0.837 / 0.839 / 0.841 | 0.004 | 0.002 |

- The two trainings of units_export_svc are 0.2 points apart on OCTA-500 and 0.2 on ROSE-1 superficial:
  as close as the trainings on the earlier simulator's set (0.4 and 0.1).
- The two trainings of trees_export_svc are 4.7 points apart on OCTA-500 and 1.6 on ROSE-1 superficial;
  the trainings on the null set, the least steady row of the bar, are 2.4 and 2.3 points apart on the
  same two tests.
- The difference is again the operating point. On OCTA-500 the two networks of trees_export_svc mark
  0.037 and 0.033 of the pixels (units_export_svc: 0.038 and 0.038), on ROSE-1 0.225 and 0.254
  (units_export_svc: 0.207 and 0.198). At the graders' number of pixels (reading 3 of section 6) the two
  networks of trees_export_svc are still 2.0 points apart on OCTA-500 (0.783 and 0.763), those of
  units_export_svc 0.3 (0.805 and 0.808).
- What follows for the rows with one training. How far two trainings on one set lie apart depends on the
  set, and it was measured for two sets of one instrument. The protocol's yardstick (a difference under
  a point between two sets is nothing, under two points against the null row) fits units_export_svc and
  does not fit trees_export_svc. For the four thin-volume sets, for Giarratano and for the deep slab the
  spread was not measured (outside the scope). Until it is, a difference between two single trainings of
  up to about 4.7 points on OCTA-500 and 1.6 on ROSE-1 superficial can be the seed; on the 30 deep
  images the protocol reads three points of cl-F1@3 as nothing, from sets that are not these.

## 5. The factors

Each line is one set minus another on the same development images (the same 32 eyes and 128 acquisitions
on the simulated side). Two sets have two seeds; every other comparison is one training against one, and
section 4 says how little that can be worth. The last column is the share of pixels that each network
marks. No line of this section is a choice between designs or instruments: both instruments are
superseded.

| factor | a minus b | test | a / b | difference on the same images, seed by seed | mean over the common seeds | validation part | marks: a / b |
|---|---|---|---|---|---|---|---|
| capillaries against trees only, picture-plane instrument | units_export_svc minus trees_export_svc | octa500_3m | 0.719 / 0.681 | seed 0: +0.014 +- 0.016 (123 of 150); seed 1: +0.063 +- 0.020 (149 of 150) | +0.038 | +0.042 | 0.038 / 0.035 |
| capillaries against trees only, thin-volume instrument (design units) | units_physics_svc minus trees_physics_svc | octa500_3m | 0.721 / 0.736 | seed 0: -0.014 +- 0.023 (33 of 150) | -0.014 | -0.007 | 0.038 / 0.046 |
| capillaries against trees only, thin-volume instrument (design mesh; trees are the trees of this network) | mesh_physics_svc minus trees_physics_svc | octa500_3m | 0.656 / 0.736 | seed 0: -0.080 +- 0.029 (1 of 150) | -0.080 | -0.084 | 0.033 / 0.046 |
| thin twigs: mesh against mesh without twigs under 12 um, thin-volume instrument | mesh_physics_svc minus meshnotwigs_physics_svc | octa500_3m | 0.656 / 0.644 | seed 0: +0.012 +- 0.010 (131 of 150) | +0.012 | +0.003 | 0.033 / 0.032 |
| capillary design: units against mesh, thin-volume instrument | units_physics_svc minus mesh_physics_svc | octa500_3m | 0.721 / 0.656 | seed 0: +0.066 +- 0.017 (150 of 150) | +0.066 | +0.077 | 0.038 / 0.033 |
| instrument: picture plane against thin volume, design units | units_export_svc minus units_physics_svc | octa500_3m | 0.718 / 0.721 | seed 0: -0.003 +- 0.021 (70 of 150) | -0.003 | +0.000 | 0.038 / 0.038 |
| instrument: picture plane against thin volume, trees only | trees_export_svc minus trees_physics_svc | octa500_3m | 0.705 / 0.736 | seed 0: -0.031 +- 0.021 (9 of 150) | -0.031 | -0.021 | 0.037 / 0.046 |
| capillaries against trees only, picture-plane instrument | units_export_svc minus trees_export_svc | rose1_svc | 0.695 / 0.665 | seed 0: +0.021 +- 0.013 (30 of 30); seed 1: +0.039 +- 0.022 (30 of 30) | +0.030 | +0.031 | 0.203 / 0.239 |
| capillaries against trees only, thin-volume instrument (design units) | units_physics_svc minus trees_physics_svc | rose1_svc | 0.668 / 0.668 | seed 0: +0.001 +- 0.010 (17 of 30) | +0.001 | -0.002 | 0.200 / 0.171 |
| capillaries against trees only, thin-volume instrument (design mesh; trees are the trees of this network) | mesh_physics_svc minus trees_physics_svc | rose1_svc | 0.638 / 0.668 | seed 0: -0.029 +- 0.011 (0 of 30) | -0.029 | -0.030 | 0.197 / 0.171 |
| thin twigs: mesh against mesh without twigs under 12 um, thin-volume instrument | mesh_physics_svc minus meshnotwigs_physics_svc | rose1_svc | 0.638 / 0.642 | seed 0: -0.004 +- 0.005 (6 of 30) | -0.004 | -0.004 | 0.197 / 0.184 |
| capillary design: units against mesh, thin-volume instrument | units_physics_svc minus mesh_physics_svc | rose1_svc | 0.668 / 0.638 | seed 0: +0.030 +- 0.005 (30 of 30) | +0.030 | +0.028 | 0.200 / 0.197 |
| instrument: picture plane against thin volume, design units | units_export_svc minus units_physics_svc | rose1_svc | 0.694 / 0.668 | seed 0: +0.026 +- 0.009 (30 of 30) | +0.026 | +0.023 | 0.207 / 0.200 |
| instrument: picture plane against thin volume, trees only | trees_export_svc minus trees_physics_svc | rose1_svc | 0.673 / 0.668 | seed 0: +0.006 +- 0.019 (21 of 30) | +0.006 | +0.000 | 0.225 / 0.171 |
| capillaries against trees only, picture-plane instrument | units_export_svc minus trees_export_svc | giarratano | 0.837 / 0.573 | seed 0: +0.264 +- 0.166 (26 of 30) | +0.264 | +0.210 | 0.540 / 0.179 |
| instrument: picture plane against thin volume, design units, deep slab (the pilot's ring rule) | units_export_dvc minus units_physics_dvc | rose1_dvc | 0.213 / 0.444 | seed 0: -0.231 +- 0.166 (3 of 30) | -0.231 | -0.218 | 0.071 / 0.086 |

### 5.1 Capillaries against trees only

- Picture-plane instrument, units_export_svc minus trees_export_svc, two seeds each. OCTA-500: +1.4
  points with seed 0 and +6.3 with seed 1 (mean +3.8; the set with capillaries is better on 123 of 150
  and 149 of 150 eyes). ROSE-1 superficial: +2.1 and +3.9 (mean +3.0; better on 30 of 30 and 30 of 30
  images). The sign holds in both seeds on both tests; the size does not: the two seeds give 4.9 points
  apart on OCTA-500 and 1.8 on ROSE-1, because the trees-only set is the unsteady one (section 4). On
  OCTA-500 the label rule is the same for the two sets, so the difference is the picture; on ROSE-1 it
  is picture and label (the trees-only label holds no capillary line).
- Thin-volume instrument, one training each. units_physics_svc minus trees_physics_svc: -1.4 points on
  OCTA-500 and +0.1 on ROSE-1 superficial: nothing, by the spread of section 4. mesh_physics_svc minus
  trees_physics_svc, the pair made from one network: -8.0 (better on 1 of 150 eyes) and -2.9 (better on
  0 of 30 images): larger than any distance between two seeds seen in this run, against the capillaries,
  and without a second training on either side.
- The sign on OCTA-500 is made by the operating point of section 6, not by what the capillaries are
  worth: at the graders' number of pixels the set with capillaries is ahead in all three pairs, by 2.2
  points (picture plane, units; 4.5 with seed 1), 5.5 (thin volume, units) and 3.8 (thin volume, mesh).
  What the capillaries teach is what a large vessel is not: the networks of the sets with capillaries
  put 0.4 to 0.6 % of their centre line away from a labelled vessel, the two trees-only networks 1.8 %
  and 6.7 % (section 8). What they cost is recall: the same networks leave 33 to 43 % of the labelled
  lines out, the trees-only ones 24 % and 32 %.
- Giarratano (picture plane, one training each): +26.4 points. This is no measure of how well
  capillaries are drawn: the trees-only label holds none, and the null set, which has curves and no
  anatomy, scores what the set with capillaries scores.

### 5.2 The thin twigs: mesh against mesh without twigs under 12 um (thin volume)

- OCTA-500: +1.2 points for the set with twigs (better on 131 of 150 eyes; 0.8 points at the graders'
  number of pixels). ROSE-1 superficial: -0.4 (better on 6 of 30 images).
- One training each, the signs differ between the two tests, and both sizes are inside what two
  trainings on one set can differ by (section 4). The `large` labels of the two sets are the same files,
  so on OCTA-500 the difference is the picture alone. Read: the twigs under 12 um change nothing that
  this run can see; if they change anything, it is about a point.

### 5.3 Capillary design: units against mesh (thin volume)

- units_physics_svc minus mesh_physics_svc: +6.6 points on OCTA-500 (better on 150 of 150 eyes) and +3.0
  on ROSE-1 superficial (better on 30 of 30 images). On OCTA-500 most of it is again how much is marked
  (0.038 against 0.033 of the pixels): at the graders' number of pixels 1.7 points remain. On ROSE-1 the
  three readings agree, and the difference stays.
- One training each. Both sizes are above the largest distance between two seeds seen in this run (4.7
  and 1.6 points), and the sign is the same on every eye and image; that makes the difference likely,
  not established. What it would be a difference of is not separated here: in the thin-volume pictures a
  design also brings its own layer model and with it another background (check, section 5), and the two
  designs' `thick` and `thin` labels hold different vessels. The patterns are being redesigned.

### 5.4 Instrument: picture plane against thin volume

- OCTA-500, the one test with one label rule for both, one training each (seed 0): units_export_svc
  minus units_physics_svc -0.3 points; trees_export_svc minus trees_physics_svc -3.1. With capillaries
  the two instruments are level. For trees alone the thin volume is ahead by less than the two seeds of
  trees_export_svc differ, and section 8 shows what its network does to get there: it marks capillary
  clumps as well as vessels, which happens to pay on this label.
- ROSE-1 superficial, where each instrument brings its own label policy: units +2.6 points (better on 30
  of 30 images), trees +0.6. Picture and label together.
- ROSE-1 deep (the pilot's ring rule, one training each): units_export_dvc minus units_physics_dvc -23.1
  points of cl-F1@3 (section 3.4, section 8).

## 6. Label policy or picture: how much a network marks, and what that costs

The sets' labels were known to mark more than the graders did (`pilot/sets.md`, section 4;
`pilot/check.md`, section 4.1): `all` 0.54 to 0.60 of a picture against the rater's 0.43, thick or thin
of the picture-plane sets 0.28 to 0.31 against 0.198, and `large` a little less (0.057 against 0.066).
What a network makes of that on real pictures was measured here (`runs_work/diagnose.py`: every saved
network on the development images again, no training), in three readings:

1. its row: the score at the threshold that the simulated validation pictures gave;
2. the best threshold of the harness's grid, chosen with the real labels;
3. the Dice when the network marks, in each image, exactly as many pixels as the graders did (its most
   probable ones).

Readings 2 and 3 use real labels to move the operating point, so they are diagnoses and never rows.
Reading 3 takes the density of a label policy out of the score and leaves which pixels a network puts
first. The column after it is the Dice that the marked and the labelled share of each image would allow
if every mark were right. Seed 0 of every set, and of the bar. (Reading 3 does not hang on how equal
probabilities are ordered: tried for six networks of the mask tests on 20 images each, it is the same to
the last digit under random orders of tied pixels; `runs_work/logs/break_even_ties.json`.)

### OCTA-500

| trained on | seed | the set's own label marks | the network marks on real images | the graders mark | Dice at its threshold | best over the grid of thresholds (with real labels: a diagnosis) | Dice when it marks as many pixels as the label | Dice that its marked fraction allows at best | of its centre line: no labelled line within 3 px | of the labelled lines: no mark within 3 px |
|---|---|---|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.067 | 0.033 | 0.065 | 0.615 (at 0.45) | 0.652 (at 0.1) | 0.625 | 0.662 | 0.077 | 0.482 |
| earlier simulator | 0 | 0.091 | 0.081 | 0.065 | 0.788 (at 0.55) | 0.803 (at 0.85) | 0.804 | 0.896 | 0.062 | 0.120 |
| earlier simulator's pictures, stroke label | 0 | 0.067 | 0.060 | 0.065 | 0.831 (at 0.5) | 0.834 (at 0.35) | 0.837 | 0.954 | 0.070 | 0.106 |
| **units_export_svc** | 0 | 0.058 | 0.038 | 0.065 | 0.718 (at 0.5) | 0.779 (at 0.05) | 0.805 | 0.737 | 0.004 | 0.374 |
| **units_export_svc** | 1 | 0.058 | 0.038 | 0.065 | 0.721 (at 0.5) | 0.779 (at 0.05) | 0.808 | 0.739 | 0.003 | 0.370 |
| **trees_export_svc** | 0 | 0.057 | 0.037 | 0.065 | 0.705 (at 0.5) | 0.774 (at 0.05) | 0.783 | 0.730 | 0.018 | 0.319 |
| **trees_export_svc** | 1 | 0.057 | 0.033 | 0.065 | 0.657 (at 0.5) | 0.732 (at 0.05) | 0.763 | 0.671 | 0.010 | 0.395 |
| **units_physics_svc** | 0 | 0.058 | 0.038 | 0.065 | 0.721 (at 0.45) | 0.784 (at 0.05) | 0.817 | 0.740 | 0.004 | 0.335 |
| **trees_physics_svc** | 0 | 0.057 | 0.046 | 0.065 | 0.736 (at 0.5) | 0.760 (at 0.1) | 0.763 | 0.825 | 0.067 | 0.243 |
| **mesh_physics_svc** | 0 | 0.057 | 0.033 | 0.065 | 0.656 (at 0.5) | 0.739 (at 0.05) | 0.800 | 0.665 | 0.004 | 0.415 |
| **meshnotwigs_physics_svc** | 0 | 0.057 | 0.032 | 0.065 | 0.644 (at 0.5) | 0.731 (at 0.05) | 0.792 | 0.655 | 0.006 | 0.428 |

- Trained on labels that mark 0.057 to 0.058 of a simulated picture, the six networks mark 0.032 to
  0.046 of a real one, where the graders mark 0.065. They do so with confidence: for 5 of the six sets
  the best threshold of the grid is its lowest (0.05), and there they still mark 0.047 of the pixels
  (units_export_svc) and gain 6.1 points.
- At the graders' number of pixels the four sets with capillaries score 0.792 to 0.817: where the
  earlier simulator stands by the same reading (0.804), below its pictures with a stroke label (0.837)
  and far above the null set (0.625). The two trees-only sets score 0.783 and 0.763.
- So the 6.7 to 14.4 points by which the rows of the sets with capillaries lie below the earlier
  simulator's row (seed 0 of each) are the operating point: 8.6 to 14.8 points lie between their rows
  and reading 3, against 1.6 for the earlier simulator. Their marks are nearly all right (of their
  marked pixels only 1.5 to 2.6 % lie outside the label) and too few.
- Is the too-few label policy or picture? Both, and this pilot cannot split them. The rule marks a
  vessel from a lumen of 19.8 um whatever it looks like; the check of the sets found that in the
  simulated pictures the vessels just under the cut look like those just over it, and that both
  instruments draw the trees bolder than real pictures show them. A network that has to learn such a cut
  marks only what is unmistakably large; and the real images are projections of both plexuses, in which
  a large vessel may stand out less than in a superficial slab (not tested here). A set whose `large`
  label follows what a picture shows would tell label and picture apart.
- The between-set order of section 3.1 is mostly this operating point: by reading 3 the order is
  units_physics_svc 0.817, units_export_svc 0.805, mesh_physics_svc 0.800, meshnotwigs_physics_svc
  0.792, trees_export_svc 0.783, trees_physics_svc 0.763.

### ROSE-1 superficial

Every row of a prototype set: instrument presets fitted on statistics of all 39 ROSE-1 pictures of the
slab, the 9 test pictures among them; the prototypes' label constants on all 39 labels.

| trained on | seed | the set's own label marks | the network marks on real images | the graders mark | Dice at its threshold | best over the grid of thresholds (with real labels: a diagnosis) | Dice when it marks as many pixels as the label | Dice that its marked fraction allows at best | of its centre line: no labelled line within 3 px | of the labelled lines: no mark within 3 px |
|---|---|---|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.193 | 0.083 | 0.197 | 0.509 (at 0.45) | 0.599 (at 0.05) | 0.608 | 0.599 | 0.098 | 0.605 |
| earlier simulator | 0 | 0.227 | 0.219 | 0.197 | 0.687 (at 0.5) | 0.690 (at 0.65) | 0.696 | 0.933 | 0.167 | 0.109 |
| **units_export_svc** | 0 | 0.309 | 0.207 | 0.197 | 0.694 (at 0.45) | 0.697 (at 0.6) | 0.700 | 0.953 | 0.168 | 0.096 |
| **units_export_svc** | 1 | 0.309 | 0.198 | 0.197 | 0.696 (at 0.5) | 0.697 (at 0.6) | 0.700 | 0.956 | 0.159 | 0.110 |
| **trees_export_svc** | 0 | 0.192 | 0.225 | 0.197 | 0.673 (at 0.5) | 0.675 (at 0.65) | 0.676 | 0.925 | 0.158 | 0.129 |
| **trees_export_svc** | 1 | 0.192 | 0.254 | 0.197 | 0.657 (at 0.5) | 0.659 (at 0.7) | 0.655 | 0.870 | 0.179 | 0.098 |
| **units_physics_svc** | 0 | 0.207 | 0.200 | 0.197 | 0.668 (at 0.4) | 0.669 (at 0.5) | 0.674 | 0.954 | 0.223 | 0.034 |
| **trees_physics_svc** | 0 | 0.131 | 0.171 | 0.197 | 0.668 (at 0.5) | 0.670 (at 0.25) | 0.674 | 0.926 | 0.178 | 0.094 |
| **mesh_physics_svc** | 0 | 0.202 | 0.197 | 0.197 | 0.638 (at 0.4) | 0.638 (at 0.45) | 0.644 | 0.948 | 0.244 | 0.026 |
| **meshnotwigs_physics_svc** | 0 | 0.197 | 0.184 | 0.197 | 0.642 (at 0.45) | 0.643 (at 0.4) | 0.648 | 0.939 | 0.226 | 0.036 |

- Here the three readings agree for every set to 0.6 points or less: the networks mark 0.171 to 0.225 of
  the pixels where the graders mark 0.197, and the shares would allow a Dice of 0.925 to 0.954. What is
  lost between that and 0.638 to 0.695 is which pixels, not how many.
- The excess of the picture-plane label does not come through: units_export_svc was trained on a label
  that marks 0.309 of a picture and marks 0.207 of a real one; trees_export_svc, trained on 0.192, marks
  0.225. The real pictures show fewer of the bright, unbroken capillaries that the set's thin and thick
  policies taught the network to trace (in the picture-plane pictures a capillary has 0.77 of the grey
  of a wide vessel, in ROSE-1 0.42: check, section 7). Two faults that cancel in the count of pixels,
  not a label that fits.
- Which pixels: section 8. In short, the wide vessels and most traced capillaries are found, and 19 to
  26 % of the marks lie on capillaries that the graders did not trace or beside a line.

### Giarratano

| trained on | seed | the set's own label marks | the network marks on real images | the graders mark | Dice at its threshold | best over the grid of thresholds (with real labels: a diagnosis) | Dice when it marks as many pixels as the label | Dice that its marked fraction allows at best | of its centre line: no labelled line within 3 px | of the labelled lines: no mark within 3 px |
|---|---|---|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.436 | 0.454 | 0.415 | 0.842 (at 0.5) | 0.842 (at 0.55) | 0.844 | 0.946 | 0.028 | 0.002 |
| earlier simulator | 0 | 0.416 | 0.402 | 0.415 | 0.837 (at 0.5) | 0.840 (at 0.4) | 0.850 | 0.948 | 0.024 | 0.003 |
| **units_export_svc** | 0 | 0.572 | 0.540 | 0.415 | 0.837 (at 0.5) | 0.866 (at 0.9) | 0.867 | 0.866 | 0.017 | 0.002 |
| **trees_export_svc** | 0 | 0.186 | 0.179 | 0.415 | 0.573 (at 0.5) | 0.661 (at 0.05) | 0.775 | 0.620 | 0.003 | 0.325 |

- Here the excess does come through, as width: units_export_svc, trained on a label that marks 0.572 of
  a picture, marks 0.540 of a region where the rater marked 0.415. Marking as many pixels as the rater
  it would score 0.867 instead of 0.837: 3.0 points of its Dice are the width of its label's marks. By
  that reading it is 2.3 points above the null set (0.844) and 1.7 above the earlier simulator (0.850),
  and at the level of the best filter at its own operating point (0.861). One training, 30 regions: a
  direction to look in, not a result.
- trees_export_svc marks 0.179; even at the rater's number of pixels it reaches 0.775.

### ROSE-1 deep

Every row of a prototype set: instrument presets fitted on statistics of all 39 ROSE-1 pictures of the
slab, the 9 test pictures among them; the prototypes' label constants on all 39 labels.

| trained on | seed | the set's own label marks | the network marks on real images | the graders mark | cl-F1@3 at its threshold | best over the grid of thresholds (with real labels: a diagnosis) | Dice when it marks as many pixels as the label | Dice that its marked fraction allows at best | of its centre line: no labelled line within 3 px | of the labelled lines: no mark within 3 px |
|---|---|---|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.288 | 0.247 | 0.035 | 0.190 (at 0.5) | 0.293 (at 0.95) | 0.208 | 0.247 | 0.892 | 0.130 |
| earlier simulator | 0 | 0.382 | 0.423 | 0.035 | 0.168 (at 0.5) | 0.251 (at 0.95) | 0.193 | 0.153 | 0.907 | 0.058 |
| **units_export_dvc** | 0 | 0.057 | 0.071 | 0.035 | 0.213 (at 0.95) | 0.213 (at 0.95) | 0.165 | 0.625 | 0.847 | 0.569 |
| **units_physics_dvc** | 0 | 0.057 | 0.086 | 0.035 | 0.444 (at 0.7) | 0.444 (at 0.7) | 0.310 | 0.572 | 0.647 | 0.258 |

- Both sets were trained on a grown label that marks 0.057 of a picture; the graders' lines, grown
  alike, mark 0.035 of a real image. The networks mark 0.071 and 0.086: 2.0 and 2.4 times the graders'
  share (the check expected about twice). The null set and the earlier simulator mark 0.247 and 0.423.
- The thresholds from the simulated validation pictures are 0.95 (the top of the grid) and 0.7; the best
  thresholds of the grid on the real images are 0.95 and 0.7. The break-even column is a Dice against
  lines grown to three pixels and says little on this test.

## 7. The reverse test: networks trained on real labels read the simulated pictures

The harness's U-Net was trained on real labels, once on the Giarratano training part (every visible
vessel; 21 regions, 1000 steps) and once on the OCTA-500 training part (large vessels; 140 eyes, 2000
steps), with the harness's own training function and the settings of its rows "all real labels" (seed 0,
learning rate 0.002, window and standardisation of the test, threshold from the real validation part).
The test parts were not loaded; ROSE was not used. Each network was then applied to all 128 pictures of
each of the six superficial sets of stage i and scored by the harness's `metrics.score` against the
set's own label of the same policy (`runs_work/reverse_test.py`).

Are they the harness's networks? Compared with its records of the rows "all real labels": the OCTA-500
network has the threshold (0.3), the validation Dice (0.9095) and the losses of the harness's own record
`sup__octa500_3m__unet__s0` to the last digit; the Giarratano network is near the harness's own record
`sup__giarratano__unet__s0` and not identical with it: the same threshold, validation Dice 0.8836
against 0.8844 (that record is from the first session and does not say with how many threads it was
trained; this one had one).

A picture that such a network reads as it reads real ones is, for that network, in the distribution of
the real ones. The yardstick is the network's score on real images that it has not seen: the validation
part, first row of each table.

### 7.1 The network of OCTA-500 (large vessels), whole pictures, against `labels/large`

| pictures | n | Dice | clDice | cl-prec@3 | cl-rec@3 | marked / labelled | of its marks: on the large label / on the set's thick label only / on the rest of its `all` label (capillaries, thin tree vessels) / on nothing labelled | large label found | of its centre line: no large vessel within 3 px | of that: on the thick label / on the rest of the `all` label / on nothing |
|---|---|---|---|---|---|---|---|---|---|---|
| REAL OCTA-500, validation part (unseen by the network; its threshold was chosen there) | 10 | 0.909 | 0.931 | 0.969 | 0.956 | 0.060 / 0.062 | - | - | - | - |
| units_export_svc | 128 | 0.706 +- 0.032 | 0.755 | 0.756 | 0.907 | 0.058 / 0.058 | 0.71 / 0.29 / 0.00 / 0.00 | 0.71 | 0.24 | 1.00 / 0.00 / 0.00 |
| trees_export_svc | 128 | 0.625 +- 0.040 | 0.651 | 0.550 | 0.991 | 0.113 / 0.057 | 0.47 / 0.52 / 0.01 / 0.00 | 0.94 | 0.45 | 1.00 / 0.00 / 0.00 |
| units_physics_svc | 128 | 0.751 +- 0.054 | 0.804 | 0.761 | 0.957 | 0.077 / 0.058 | 0.66 / 0.29 / 0.04 / 0.00 | 0.88 | 0.24 | 0.76 / 0.24 / 0.00 |
| trees_physics_svc | 128 | 0.696 +- 0.050 | 0.754 | 0.678 | 0.974 | 0.095 / 0.057 | 0.56 / 0.34 / 0.08 / 0.02 | 0.94 | 0.32 | 0.63 / 0.36 / 0.00 |
| mesh_physics_svc | 128 | 0.720 +- 0.045 | 0.781 | 0.716 | 0.974 | 0.089 / 0.057 | 0.59 / 0.34 / 0.06 / 0.01 | 0.93 | 0.28 | 0.71 / 0.29 / 0.00 |
| meshnotwigs_physics_svc | 128 | 0.722 +- 0.043 | 0.788 | 0.725 | 0.977 | 0.090 / 0.057 | 0.59 / 0.35 / 0.06 / 0.01 | 0.94 | 0.28 | 0.75 / 0.25 / 0.00 |

- On real images that it has not seen the network scores 0.909 (cl-prec@3 0.969, cl-rec@3 0.956; it
  marks 0.060 of the pixels, the graders 0.062). On the simulated pictures it scores 0.625 to 0.751
  against the sets' own `large` label: none of the six sets is read as real pictures are.
- What it does there: it finds the labelled vessels (cl-rec@3 0.907 to 0.991) and goes on where the
  label stops. It marks 0.058 to 0.113 of a picture where the label marks 0.057 to 0.058; 24 to 45 % of
  its centre line has no labelled large vessel within 3 px, and that part lies on vessels of the
  picture, not on background: on vessels of the set's own thick label or, in the thin-volume pictures,
  of the rest of its `all` label; 2 % of its marks or less lie on nothing that any label of the set
  holds. On the sheets these are the continuations and side branches of the labelled vessels.
- Most where there is no capillary bed: in the trees-only pictures it marks 2.0 (picture plane) and 1.7
  (thin volume) times the label: every drawn tree vessel on a dark ground looks large to it.
- Least in units_export_svc, where it marks as much as the label (0.058 and 0.058) and still agrees with
  it no better (0.706): among capillaries drawn as bright as wide vessels it finds 71 % of the large
  label and puts 29 % of its marks on smaller vessels.
- So a network that has learned the graders' idea of a large vessel disagrees with the sets' `large`
  label by 15.8 to 28.4 points of Dice more than it disagrees with the graders, in the direction of
  marking more. That is the same fault seen from the other side as in section 6, where networks taught
  by this label mark too little on real pictures: by the look of the simulated pictures more vessels are
  large than a lumen of 19.8 um allows, because the rule does not look and because both instruments draw
  small arterioles and venules bold (check, section 7).

### 7.2 The network of Giarratano (every visible vessel), against `labels/all`

This network has only ever seen regions of 91 x 91 px, each standardised by its own grey values. A whole
picture of 304 px, standardised as a whole, is not what it was trained on, so each picture was read as
nine tiles of 91 px (a 3 x 3 grid about the middle: the tile at the fovea and eight beside it); the last
column gives the whole pictures for comparison. Of the nine real validation regions, 2 hold the
avascular zone.

| pictures | n | Dice, all tiles | tile at the fovea | the eight tiles beside it | clDice | cl-F1@1 | marked / labelled | of its marks on the label | label found: all / wide vessels / capillary part | surplus marks within 2 px of the label | grey (sd) of capillary label found / missed | whole pictures: Dice, marked / labelled |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REAL Giarratano, validation part (unseen by the network; its threshold was chosen there) | 9 regions | 0.884 | 0.879 (2 regions with the zone) | 0.885 (7 regions beside it) | 0.916 | 0.949 | 0.403 / 0.371 | - | - | - | - | - |
| units_export_svc | 1152 tiles | 0.896 | 0.910 | 0.895 | 0.943 | 0.950 | 0.456 / 0.554 | 0.99 | 0.82 / 0.91 / 0.77 | 0.98 | 0.71 / -0.20 | 0.876, 0.449 / 0.573 |
| trees_export_svc | 1152 tiles | 0.880 | 0.481 | 0.929 | 0.898 | 0.898 | 0.200 / 0.177 | 0.85 | 0.96 / 0.97 / 0.74 | 0.74 | 1.27 / 0.55 | 0.947, 0.186 / 0.185 |
| units_physics_svc | 1152 tiles | 0.772 | 0.789 | 0.770 | 0.812 | 0.852 | 0.365 / 0.525 | 0.93 | 0.66 / 0.94 / 0.58 | 0.85 | 0.62 / -0.30 | 0.728, 0.331 / 0.542 |
| trees_physics_svc | 1152 tiles | 0.867 | 0.607 | 0.899 | 0.891 | 0.894 | 0.173 / 0.152 | 0.82 | 0.95 / 0.97 / 0.91 | 0.77 | 1.63 / 0.25 | 0.916, 0.168 / 0.161 |
| mesh_physics_svc | 1152 tiles | 0.780 | 0.803 | 0.777 | 0.824 | 0.872 | 0.378 / 0.541 | 0.94 | 0.67 / 0.96 / 0.60 | 0.91 | 0.53 / -0.32 | 0.735, 0.340 / 0.551 |
| meshnotwigs_physics_svc | 1152 tiles | 0.771 | 0.798 | 0.768 | 0.816 | 0.866 | 0.369 / 0.536 | 0.94 | 0.66 / 0.96 / 0.59 | 0.91 | 0.51 / -0.31 | 0.722, 0.329 / 0.547 |

- On real regions that it has not seen the network scores 0.884 (0.879 on the 2 regions with the zone,
  0.885 on the 7 beside it; cl-F1@1 0.949; it marks 0.403 of the pixels, the rater 0.371).
- units_export_svc is read as real regions are, or more easily: 0.896 over all tiles (0.910 at the
  fovea, 0.895 beside it), cl-F1@1 0.950. 99 % of its marks lie on the set's label. Where the two
  differ, the label is the larger: the network marks 0.456 of a tile and the label 0.554. A network that
  has learned the rater's width finds the set's `all` label 22 % too large. Easy is not the same as
  real: a clean, closed, bright net is the easiest picture there is for this network, and the test
  cannot see what such a picture lacks (grain, broken capillaries).
- The three thin-volume sets with capillaries are read worse than real regions: 0.771 to 0.780. The
  network finds the wide vessels of the label (0.94 to 0.96) and 0.58 to 0.60 of its capillary part; the
  capillary label that it does not mark lies on pixels darker than the mean of the tile (grey -0.32 to
  -0.30 sd; 0.51 to 0.62 where it marks). It marks 0.365 to 0.378 of a tile where the label marks 0.525
  to 0.541. This is the check's finding (the thin-volume labels mark more than its pictures show)
  measured by another road: 40 to 42 % of that label's capillary part is not there for a network that
  reads real capillaries well.
- The two trees-only sets are read well beside the fovea (0.929 and 0.899: wide vessels on a dark
  ground) and badly at it (0.481 and 0.607): in a tile that holds next to no vessel (the label marks
  0.034 and 0.029 of it) the network marks 0.150 and 0.069: grains of the noise, which a tile
  standardised by its own grey values turns into structure. No real region is as empty.
- Read as whole pictures (last column) the sets with capillaries score 2.1 to 4.9 points lower than as
  tiles, and the two trees-only sets higher (0.947 and 0.916), because their empty middle is then a
  ninth of a picture and no tile of its own. The network was not trained on that reading; the tiles are
  the like-for-like one.

### 7.3 What the reverse test says

- For the reading "every visible vessel" the picture-plane pictures with capillaries are inside what the
  real-trained network can read, and easier than real ones. The thin-volume sets score lower, and what
  is lost is capillary label on pixels darker than their surroundings: a disagreement with a label that
  marks what the picture does not show, more than a failure to read the picture.
- For the reading "large vessels" none of the six sets agrees with a network that learned from the
  graders: the sets' label stops at a lumen that the pictures do not show.
- Both disagreements are with labels at least as much as with pictures. The reverse test cannot tell a
  wrong label from a wrong picture any better than the forward test can; it can say on which side of the
  label the real-trained network stands (it marks more large vessels and fewer faint capillaries than
  the sets do), and that is the direction in which the next label rules have to move.
- It says nothing about what the simulated pictures lack. A real-trained network is not asked to miss
  grain, broken capillaries or artifacts that are not there.

Sheets (simulated pictures only): `pilot/runs_sheets/reverse_octa500_3m__e6001_a1.png`,
`reverse_octa500_3m__e6030_a2.png`, `reverse_giarratano__e6001_a1.png`,
`reverse_giarratano__e6030_a2.png`.

## 8. What the networks mark that the graders did not, and miss that they marked

Measured on every development image (`runs_work/diagnose.py`, seed 0) and looked at on sheets of
validation images (`runs_work/sheets.py`; green: marked and labelled, red: marked, not labelled, blue:
labelled, missed). In the tables: the surplus is the share of a network's marked pixels that the label
does not hold, and how much of it lies within 2 px of the label (a wider stroke, or the pixel beside a
line) rather than on something else; the missing is the share of the label's pixels left unmarked, and
how much of it lies within 2 px of a mark (a narrower stroke) rather than on a vessel not marked at all;
"extra lines" are pieces of the marks' centre line with no labelled line within 3 px, and the share of
them that hangs on a labelled vessel; grey values are in standard deviations above the mean of the
image.

### OCTA-500 (sheets: `pilot/runs_sheets/real_octa500_3m__best_and_worst.png`, `..._crop.png`)

| trained on | seed | surplus: marked pixels outside the label | of the surplus within 2 px of the label | missing: label pixels not marked | of the missing within 2 px of a mark | extra lines that hang on a labelled vessel | grey (sd above the image mean) on: lines marked and labelled / marked, not labelled / labelled, missed / background |
|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.072 | 0.330 | 0.538 | 0.348 | 0.164 | 2.40 / 1.14 / 1.91 / -0.14 |
| earlier simulator | 0 | 0.285 | 0.882 | 0.119 | 0.441 | 0.472 | 2.23 / 1.44 / 1.62 / -0.17 |
| earlier simulator's pictures, stroke label | 0 | 0.133 | 0.661 | 0.199 | 0.702 | 0.485 | 2.23 / 1.39 / 1.62 / -0.15 |
| **units_export_svc** | 0 | 0.025 | 0.935 | 0.430 | 0.419 | 0.463 | 2.40 / 2.07 / 1.80 / -0.14 |
| **units_export_svc** | 1 | 0.025 | 0.947 | 0.427 | 0.421 | 0.440 | 2.40 / 2.02 / 1.80 / -0.14 |
| **trees_export_svc** | 0 | 0.033 | 0.685 | 0.443 | 0.545 | 0.148 | 2.40 / 2.00 / 1.75 / -0.14 |
| **trees_export_svc** | 1 | 0.020 | 0.722 | 0.504 | 0.470 | 0.133 | 2.43 / 2.03 / 1.81 / -0.14 |
| **units_physics_svc** | 0 | 0.026 | 0.927 | 0.426 | 0.488 | 0.435 | 2.37 / 1.86 / 1.78 / -0.14 |
| **trees_physics_svc** | 0 | 0.104 | 0.536 | 0.371 | 0.606 | 0.221 | 2.31 / 1.64 / 1.72 / -0.15 |
| **mesh_physics_svc** | 0 | 0.015 | 0.879 | 0.507 | 0.439 | 0.317 | 2.40 / 2.21 / 1.83 / -0.14 |
| **meshnotwigs_physics_svc** | 0 | 0.017 | 0.841 | 0.520 | 0.427 | 0.230 | 2.41 / 1.78 / 1.84 / -0.14 |

- The networks of the four sets with capillaries mark next to nothing that the graders did not: 0.4 to
  0.6 % of their centre line has no labelled line within 3 px, and what little surplus there is (1.5 to
  2.6 % of the marks) is rim (84 to 94 % of it within 2 px of the label).
- They miss 33 to 43 % of the labelled lines: the finer and dimmer labelled branches (grey 1.78 to 1.84
  sd on the missed lines against 2.33 to 2.38 on the found ones). On the sheets the main trunks are
  green and their side branches blue, and a vessel is dropped along its course where it thins. Of the
  label pixels they leave unmarked, 42 to 49 % lie beside a mark; the rest belong to branches without
  any mark.
- The trees-only network of the thin-volume instrument, which has never seen a capillary, marks what it
  should not: 6.7 % of its centre line is away from any label, 10.4 % of its marks are surplus and only
  54 % of that is rim; on the sheets the rest are clumps of bright capillaries and horizontal line
  artifacts taken for vessels. It also misses the least (24 %), which is why its row is the highest. The
  trees-only network of the picture-plane instrument stands between (1.8 %; 32 % missed).
- For comparison, the earlier simulator's network misses 12 % of the labelled lines and has 28.5 % of
  surplus, nearly all of it rim (88 %): strokes wider than the graders', which its stroke-label variant
  halves (13.3 %).

### ROSE-1 superficial (sheets, restricted: `restricted/_sheets/pilot/runs_real_rose1_svc__best_and_worst.png`, `..._crop.png`)

Every row of a prototype set: instrument presets fitted on statistics of all 39 ROSE-1 pictures of the
slab, the 9 test pictures among them; the prototypes' label constants on all 39 labels. The last three
columns use the pixel label of the wide vessels (`thick_gt`) apart from the centre lines that lie off it
("thin-only lines").

| trained on | seed | surplus: marked pixels outside the label | of the surplus within 2 px of the label | missing: label pixels not marked | of the missing within 2 px of a mark | extra lines that hang on a labelled vessel | grey (sd above the image mean) on: lines marked and labelled / marked, not labelled / labelled, missed / background | thick label found | thin-only lines found within 1 px | marks: in thick / on thin-only lines / elsewhere |
|---|---|---|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.149 | 0.682 | 0.634 | 0.304 | 0.305 | 2.40 / 1.15 / 0.51 / -0.32 | 0.454 | 0.099 | 0.835 / 0.044 / 0.121 |
| earlier simulator | 0 | 0.349 | 0.787 | 0.266 | 0.800 | 0.790 | 1.58 / 0.94 / 0.11 / -0.42 | 0.843 | 0.698 | 0.590 / 0.167 / 0.242 |
| **units_export_svc** | 0 | 0.324 | 0.786 | 0.283 | 0.833 | 0.428 | 1.78 / 1.34 / -0.06 / -0.42 | 0.834 | 0.666 | 0.621 / 0.153 / 0.226 |
| **units_export_svc** | 1 | 0.308 | 0.794 | 0.296 | 0.815 | 0.403 | 1.82 / 1.39 / -0.02 / -0.41 | 0.823 | 0.634 | 0.638 / 0.147 / 0.215 |
| **trees_export_svc** | 0 | 0.369 | 0.717 | 0.273 | 0.808 | 0.483 | 1.76 / 1.21 / -0.02 / -0.44 | 0.828 | 0.669 | 0.567 / 0.183 / 0.251 |
| **trees_export_svc** | 1 | 0.417 | 0.702 | 0.243 | 0.844 | 0.586 | 1.65 / 1.09 / -0.04 / -0.47 | 0.845 | 0.743 | 0.513 / 0.204 / 0.284 |
| **units_physics_svc** | 0 | 0.338 | 0.684 | 0.320 | 0.945 | 0.497 | 1.61 / 1.07 / -0.22 / -0.43 | 0.785 | 0.808 | 0.603 / 0.163 / 0.234 |
| **trees_physics_svc** | 0 | 0.283 | 0.679 | 0.372 | 0.872 | 0.407 | 1.77 / 1.20 / -0.08 / -0.40 | 0.737 | 0.652 | 0.664 / 0.145 / 0.191 |
| **mesh_physics_svc** | 0 | 0.363 | 0.646 | 0.355 | 0.962 | 0.495 | 1.60 / 1.03 / -0.28 / -0.44 | 0.742 | 0.821 | 0.578 / 0.167 / 0.255 |
| **meshnotwigs_physics_svc** | 0 | 0.337 | 0.661 | 0.372 | 0.948 | 0.472 | 1.64 / 1.09 / -0.23 / -0.42 | 0.727 | 0.788 | 0.605 / 0.161 / 0.234 |

- Found: the wide vessels (of the thick label 0.73 to 0.83; earlier simulator 0.84) and most traced
  capillaries (0.65 to 0.82 of the thin-only lines have a mark within a pixel). Only 3 to 13 % of the
  labelled lines have no mark within 3 px.
- Marked and not labelled: 16 to 24 % of the centre line of the marks has no labelled line within 3 px,
  and 19 to 26 % of the marked pixels lie neither in the thick label nor within a pixel of a traced
  line. These are capillaries that the picture shows and the graders did not trace (grey 1.03 to 1.34 sd
  on those lines, against -0.44 to -0.40 for the unmarked background), and the rims of marks that are
  wider than a one-pixel line.
- Missed: 27 to 37 % of the label's pixels, of which 81 to 96 % lie within 2 px of a mark: for the
  greater part not vessels that were overlooked but marks that sit a pixel beside the traced line or
  cover a wide vessel less widely than `thick_gt` does. The labelled lines without any mark near them
  are the faintest (grey -0.28 to -0.02 sd: at the image mean).
- On the sheets (three validation images, the best set and the two lowest): the picture-plane network
  marks bright blotches, tufts of capillaries and blocks of line artifacts, as patches; the thin-volume
  networks trace many fine lines on capillaries that the graders left out and draw the wide vessels
  narrower than `thick_gt` (blue rims); all three leave parts of the traced capillary loops unmarked.
- Between the instruments: the thin-volume sets with capillaries find more of the traced capillaries
  (0.79 to 0.82 against 0.67) and less of the thick label (0.73 to 0.79 against 0.83), as their label
  policies would have it (thin volume: thick from a lumen of 15 um and many lines; picture plane: thick
  from 9 um).

### Giarratano (sheet: `pilot/runs_sheets/real_giarratano__units_and_trees_export.png`)

| trained on | seed | surplus: marked pixels outside the label | of the surplus within 2 px of the label | missing: label pixels not marked | of the missing within 2 px of a mark | extra lines that hang on a labelled vessel | grey (sd above the image mean) on: lines marked and labelled / marked, not labelled / labelled, missed / background |
|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.195 | 0.930 | 0.113 | 0.994 | 0.798 | 0.94 / 0.13 / -0.17 / -0.76 |
| earlier simulator | 0 | 0.154 | 0.947 | 0.163 | 0.989 | 0.750 | 0.99 / 0.16 / -0.21 / -0.73 |
| **units_export_svc** | 0 | 0.259 | 0.960 | 0.032 | 0.994 | 0.766 | 0.86 / 0.08 / -0.14 / -0.83 |
| **trees_export_svc** | 0 | 0.070 | 0.988 | 0.553 | 0.594 | 0.290 | 1.78 / 1.91 / 0.38 / -0.67 |

- units_export_svc finds everything the rater marked (3 % of the label's pixels unmarked) and marks 26 %
  more than they did, 96 % of it within 2 px of the label: wider marks, which close the gaps between
  neighbouring capillaries into patches. On the sheet it also marks grains inside the avascular zone, as
  the null set's network does with strokes.
- trees_export_svc leaves 55 % of the label unmarked: it marks the wide vessels and the edge of the zone
  and no capillary bed.

### ROSE-1 deep (sheet, restricted: `restricted/_sheets/pilot/runs_real_rose1_dvc__units.png`)

Every row of a prototype set: instrument presets fitted on statistics of all 39 ROSE-1 pictures of the
slab, the 9 test pictures among them; the prototypes' label constants on all 39 labels. The zone is the
convex hull of the labelled lines, grown by 3 px (12 % of an image).

| trained on | seed | surplus: marked pixels outside the label | of the surplus within 2 px of the label | missing: label pixels not marked | of the missing within 2 px of a mark | extra lines that hang on a labelled vessel | grey (sd above the image mean) on: lines marked and labelled / marked, not labelled / labelled, missed / background | zone's share of the image | marks inside the zone | marked fraction inside / outside the zone |
|---|---|---|---|---|---|---|---|---|---|---|
| NULL SET | 0 | 0.912 | 0.032 | 0.390 | 0.764 | 0.207 | 1.48 / 1.17 / 0.43 / -0.31 | 0.120 | 0.128 | 0.260 / 0.244 |
| earlier simulator | 0 | 0.930 | 0.035 | 0.157 | 0.819 | 0.882 | 1.10 / 0.89 / 0.35 / -0.39 | 0.120 | 0.112 | 0.396 / 0.427 |
| **units_export_dvc** | 0 | 0.876 | 0.055 | 0.702 | 0.314 | 0.089 | 0.97 / 0.65 / 1.16 / -0.06 | 0.120 | 0.186 | 0.134 / 0.065 |
| **units_physics_dvc** | 0 | 0.721 | 0.198 | 0.394 | 0.554 | 0.271 | 0.82 / 0.65 / 1.05 / -0.05 | 0.120 | 0.460 | 0.304 / 0.058 |

- The thin-volume network has learned where the ring is: 46 % of its marks lie in the zone; it marks
  0.30 of the zone and 0.06 of the rest (the graders' grown lines cover 0.30 of the zone). It finds
  0.742 of the labelled lines within 3 px and 0.544 within one, and more than half of its centre line
  (65 %) has no labelled line near it.
- The picture-plane network marks less of the zone (0.13) and about as much of the rest (0.07): 19 % of
  its marks lie in the zone, and it misses 57 % of the labelled lines.
- On the sheet (three validation images): in two of them the picture-plane network leaves the ring
  unmarked and marks clumps elsewhere; the thin-volume network marks the inner edge of the ring in all
  three, with a band beyond it where it marks more than the graders traced, and in one image a bright
  patch away from the ring.
- Neither the null set nor the earlier simulator prefers the zone (13 % and 11 % of their marks, for a
  zone of 12 % of the image); they score on recall alone.
- Why the weaker pictures give the better row. On their own simulated validation pictures the
  thin-volume network reaches a cl-F1@3 of 0.452 and the picture-plane one 0.701 (final training loss
  0.81 against 0.43). The thin-volume label marks lines that its pictures show poorly (check, section
  4.2), so its network could not learn to follow them and learned the band round the dark zone instead;
  the picture-plane network learned to follow a clean wire net, which a real, speckled deep picture does
  not show. The real test rewards the band (protocol, section 11, point 3b). This is a statement about
  the ring rule and the test, not about either instrument's deep pictures.

## 9. Answers, and what this run cannot say

### 9.1 Does a network trained on these prototype pictures alone come near the filter, the null set and the earlier simulator?

Primary score on the whole development part (in brackets the filter on the validation part, where it is
clean); the prototype rows are single trainings or means of two.

| test | best filter | null set | earlier simulator | prototype sets |
|---|---|---|---|---|
| OCTA-500, Dice | 0.812 (0.802) | 0.611 | 0.791; with a stroke label 0.831 | 0.644 to 0.736 (six sets) |
| ROSE-1 superficial, Dice | 0.740 (0.719) | 0.521 | 0.687 | 0.638 to 0.695 (six sets) |
| Giarratano, Dice | 0.861 (0.848) | 0.836 | 0.839 | units_export_svc 0.837; trees_export_svc 0.573 |
| ROSE-1 deep, cl-F1@3 | 0.367 (0.353) | 0.190 | 0.168 | units_export_dvc 0.213; units_physics_dvc 0.444 |

(ROSE-1 rows: instrument presets fitted on statistics of all 39 ROSE-1 pictures of the slab, the 9 test
pictures among them; the prototypes' label constants on all 39 labels.)

- **The null set: yes, clear of it** on the two tests that can tell a simulator from curves without
  anatomy: by 3.3 to 12.4 points on OCTA-500 and 11.8 to 17.5 on ROSE-1 superficial. Two of the twelve
  margins (the two mesh sets on OCTA-500) are inside what trainings can differ by. On Giarratano the set
  with capillaries is level with the null set, as the earlier simulator is: that test cannot tell. On
  ROSE-1 deep one set is far above and one level.
- **The earlier simulator: reached on ROSE-1 superficial, not on OCTA-500.** Below it on OCTA-500 by 5.5
  to 14.7 points (9.6 to 18.8 below its pictures with a stroke label, the like-for-like row); around it
  on ROSE-1 superficial (-4.9 to +0.8 points, one set above it by less than a point); level on
  Giarratano; at or above it on ROSE-1 deep, where it has no ring to learn.
- **The filter: no.** Below it on every superficial test: by 7.7 to 16.8 points on OCTA-500, 4.5 to 10.2
  on ROSE-1 superficial and 2.4 on Giarratano (set with capillaries); on the validation parts, where the
  filter is clean, by 7.7 to 16.5, 4.7 to 9.9 and 3.6. The one row above a filter, units_physics_dvc on
  ROSE-1 deep, is there for a reason that is no merit of its pictures (section 8).
- **Why, on OCTA-500.** Not because these pictures teach a network to rank pixels worse: marking as many
  pixels as the graders, the four sets with capillaries score 0.792 to 0.817 and the earlier simulator's
  set 0.804. Their networks mark 49 to 70 % of what the graders mark; the likeliest cause is the `large`
  label, which cuts by a lumen that the pictures do not show (sections 6 and 7), and the slab of the
  test images may add to it.

### 9.2 What do capillaries add over trees only?

- **With the picture-plane instrument** (two seeds each) the set with capillaries is ahead on both tests
  in both seeds: by 1.4 and 6.3 points on OCTA-500 and by 2.1 and 3.9 on ROSE-1 superficial. The sign is
  safe, the size is not: it follows the trees-only set, whose two trainings lie 4.7 and 1.6 points
  apart.
- **With the thin-volume instrument** (one training each) they add nothing to a row (units: -1.4 and
  +0.1 points) or take from it (mesh: -8.0 and -2.9).
- **What they change in a network**, on OCTA-500, in every pair: it stops taking clumps of capillaries
  for large vessels (0.4 to 0.6 % of its centre line away from a labelled vessel, against 1.8 % and
  6.7 % for trees only), it ranks pixels better (at the graders' number of pixels 2.2, 5.5 and 3.8
  points ahead), and it marks less, which is what the rows show. In the one pair with two seeds it is
  also the steadier between trainings (0.2 against 4.7 points).
- **On Giarratano** the set with capillaries is 26.4 points ahead, and that measures the label: a set
  without capillaries has no capillary to mark, and random curves do as well as the capillaries here.

### 9.3 What do the thin twigs change?

Nothing that this run can see. mesh_physics_svc minus meshnotwigs_physics_svc: +1.2 points on OCTA-500
and -0.4 on ROSE-1 superficial, one training each, with opposite signs and both inside what two
trainings on one set can differ by.

### 9.4 What went wrong or was awkward?

Section 10 has the list. The five that a next run should not repeat or should know:

1. a `large` label cut by a lumen that the picture does not show (it decided the OCTA-500 rows);
2. one training per set (a second moved one set by 0.2 points and another by 4.7);
3. tables without a column that is free of the threshold (the harness shows a score at one operating
   point; the ranking had to be dug out of the saved weights);
4. a deep label that fills the ring (the faintest pictures got the best row);
5. the harness's own check fails after any development run until its protocol is filled again, and the
   protocol says the development mode does not touch it.

### 9.5 The three questions of the pilot as first asked

- *Does a network trained only on these pictures do better on real labels than a classical filter, a set
  without anatomy and the earlier simulator?* Than the set without anatomy: yes, on the two tests that
  can tell. Than the earlier simulator: no; level on ROSE-1 superficial. Than the filter: no.
- *Which combination does best?* Not to be chosen from this run: the instruments are superseded, and one
  training per set does not order sets (section 4). As the rows stand: units_export_svc on ROSE-1
  superficial (0.695, the only set above the earlier simulator there), trees_physics_svc on OCTA-500
  (0.736, one training, by marking capillary clumps as vessels); at the graders' number of pixels on
  OCTA-500 units_physics_svc (0.817).
- *How much do the capillaries matter?* Section 9.2: by the rows, 1.4 to 6.3 points with the
  picture-plane instrument and nothing or less with the thin-volume one; by what the networks do, in
  every pair.

### 9.6 What this run cannot say

- Anything about the simulator that is being built. Both instruments are prototypes that passed neither
  measurement nor a blind panel and are superseded; neither was calibrated for this; the capillary
  patterns are being redesigned.
- How good the pictures are apart from their labels. No label rule was tuned, and two of them (the
  `large` cut, the deep ring) decided their rows. A row here is a rule's row as much as a picture's.
- A result in the protocol's sense. Development parts only: home ground for the label rules, with clean
  validation parts of 10, 5, 9 and 5 images; the ROSE-1 rows are not free of the test pictures; no test
  part was read.
- An order of the sets. One small network, 2,000 steps, one training for 12 of the 16 rows, and a second
  seed that moved one set by 4.7 points.
- Whether pre-training on such pictures helps once a few real labels exist, which is what the project
  wants from them: there was no few-label run (it belongs to the test mode).
- Which design or instrument is better. It was not asked, and sections 4 and 5 show that this run could
  not have answered it.
- What a picture that looks real would score. The reverse test (section 7) says the real-trained
  networks read the picture-plane capillaries easily and disagree with the sets' labels; it does not say
  that any of these pictures passes for real, and two blind panels have said that they do not.

## 10. What went wrong or was awkward on the path

Nothing failed: every job of the queue ended with its record, and every saved network gives its record
again. What follows is what a later run on new sets should know. In order of weight.

**The sets and their labels**

1. *The `large` label teaches a network to stop at the main trunks.* Trained on a cut by lumen (19.8 um)
   that the picture does not show, the six networks mark 0.032 to 0.046 of a real OCTA-500 image against
   the graders' 0.065, and this operating point, not the pictures' worth, orders the rows of the one
   test that can tell simulators apart (section 6); the reverse test points the same way (section 7),
   and the slab of the test images may add to it. The next sets need a `large` rule that follows what a
   picture shows, and the rule should be tried on training-part images before 20 trainings depend on it.
2. *The deep ring rule rewards the worse picture.* The row of the thin-volume deep set is the best of
   this pilot because its network could not learn its own label and kept the band round the zone
   (section 8). Until the deep rule traces what a grader would trace and marks only what an acquisition
   shows, a deep row cannot be read as a property of a simulator.
3. *The picture-plane label's excess is hidden, not absent.* On ROSE-1 the count of marked pixels comes
   out right for the wrong reason (section 6); the predicted-against-labelled fraction alone would have
   passed it.
4. *`pilot/sets.md` still carries the numbers of `labels/thin` from before the check mended the lines*
   (it does not say so itself; `meta.json` and `pilot/check.md` do). The records were made from the
   mended files: "the set's own label marks" in the tables above is measured by the harness on the 116
   training pictures and agrees with the check's table of after the mend (thick or thin of
   units_export_svc: 0.309).
5. *The threshold of a set comes from 12 pictures of three eyes.* It came out at 0.4 to 0.5 for every
   superficial run and at 0.7 and 0.95 for the two deep runs, the last at the top of the grid.

**The harness**

6. *Its tables cannot tell an operating point from a ranking.* A row gives the score at one threshold
   and the two fractions. On OCTA-500 that hid that the prototypes rank pixels as well as the earlier
   simulator (section 6). A column that does not depend on the threshold (the Dice at the label's number
   of pixels, as `runs_work/diagnose.py` computes it from the saved weights, or the best threshold on
   the validation part as a marked diagnosis) would have shown it in the first table.
7. *The grid of thresholds ends too early at both ends for sets like these:* on OCTA-500 the best
   threshold on the real images is the lowest of the grid (0.05) for 5 of the six sets, and the top
   (0.95) was chosen for units_export_dvc.
8. *No way to train on real labels and keep the network.* `experiments.supervised()` scores the test
   part and saves no weights, so the reverse test could not be a call of the harness; it is
   `runs_work/reverse_test.py`, which runs the harness's own lines without the test part (section 7: the
   OCTA-500 network has the threshold (0.3), the validation Dice (0.9095) and the losses of the
   harness's own record `sup__octa500_3m__unet__s0` to the last digit; the Giarratano network is near
   the harness's own record `sup__giarratano__unet__s0` and not identical with it: the same threshold,
   validation Dice 0.8836 against 0.8844 (that record is from the first session and does not say with
   how many threads it was trained; this one had one)).
9. *Every `--dev` call writes `eval/results_dev.md` and `.json` anew, in place.* With two calls at a
   time the later writer can lack the other's row. It did not happen here: after the last job the
   harness's table held all 16 rows of the pilot with the seeds of the 20 records; `report_dev.py` was
   run once after the last job all the same, and the table is complete.
10. *The log of a call stays empty until its first training has ended:* the first lines are printed
    without flushing. No effect on a number.
11. *`train_time_s` in a record is wall time.* On a shared machine it measures the neighbours: 200 to
    360 s of wall time for 188 to 252 s of CPU here, and for the 2 jobs that this queue paused it holds
    the pause (trees_physics_svc on octa500_3m: 70 s, meshnotwigs_physics_svc on octa500_3m: 100 s).
    `runs_work/logs/queue_jobs.jsonl` has CPU time and pauses per job.
12. *A network scored from its weights file is not bit for bit the network scored after training:* the
    pilot's records are reproduced to 0.0006 or better in every score of every image, the bar's exactly
    (the verification of the harness had noted the fourth or fifth digit).
13. *The harness's own check does not pass after a development run.* `eval/code/check_protocol.py` (it
    compares the harness's tables and protocol with its records and writes nothing), run after the
    queue: 138 checks passed, 1 failed: "protocol.md is the template filled with results.json (643
    values)". The protocol's text is filled from the development records too: the rows "development:
    simulated" of its table of run times and the sum under it (section 8), and the list of spreads
    between seeds in section 9.4, which would now name `pilot_trees_export_svc` and
    `pilot_units_export_svc`. So every `--dev` run of a new set leaves `protocol.md` behind its own
    template until `fill_protocol.py` is run, while the protocol says of the development mode (section
    6) that it does not touch the protocol. The difference is 5 lines for 6
    (`runs_work/logs/protocol_diff_after_pilot.txt`, made in memory, nothing written). I did not run
    `fill_protocol.py`: it rewrites the harness's protocol and would put rows of prototype sets into it;
    whoever owns the protocol should decide whether they belong there or whether its template should
    take the bar's records only. The checks that concern this run pass: `results_dev.json` is what the
    records of the development mode give, `results_dev.md` is its rendering, and the saved weights all
    come from runs on simulated images alone.

**The queue and the machine**

14. The load rule cost time, not results: other sessions' work shared the machine throughout. 5 of the
    22 jobs could be started beside another, the last of them at 08:59; every later job ran alone, at a
    load average of up to 5.8 (section 12). A background command ends after two hours here; the queue is
    resumable and stage v was started as a second call; no job was cut off.
15. My own diagnosis run at 08:58 raised the load above 3 and made the queue pause a job for 100 s.
    Inference beside the queue was run at low priority afterwards.

**The report**

16. Most comparisons of this run are one training against one, and the second seed showed that this can
    be worth little: it moved the rows of units_export_svc by 0.2 points and those of trees_export_svc
    by up to 4.7 (section 4). Which kind a set is cannot be told beforehand; a comparison of sets needs
    two trainings of each at least, as the protocol asks.
17. The whole development part is home ground for label rules, and the ROSE-1 rows are not free of the
    test pictures (section 2). Neither can be mended by a run; both have to stand beside the numbers.

## 11. Not run

The coordinator's queue was run and nothing after it. Not run:

- set mesh_physics_dvc: every run (harness check, development mode, reverse test): outside the scope;
  the check of the sets calls it trainable only as a test of the pilot's ring rule.
- set mesh_export_svc: every run (harness check, development mode, reverse test): outside the scope.
- set mesh_export_dvc: every run (harness check, development mode, reverse test): outside the scope; the
  check of the sets calls it trainable only as a test of the pilot's ring rule.
- set growth_physics_svc: every run (harness check, development mode, reverse test): outside the scope.
- set growth_physics_dvc: every run (harness check, development mode, reverse test): outside the scope;
  the check of the sets calls it trainable only as a test of the pilot's ring rule.
- set growth_export_svc: every run (harness check, development mode, reverse test): outside the scope.
- set growth_export_dvc: every run (harness check, development mode, reverse test): outside the scope;
  the check of the sets calls it trainable only as a test of the pilot's ring rule.
- set trees_physics_dvc: every run (harness check, development mode, reverse test): outside the scope;
  and not fit for training by the check of the sets: its label is empty in all 128 pictures.
- set trees_export_dvc: every run (harness check, development mode, reverse test): outside the scope;
  and not fit for training by the check of the sets: its label is empty in all 128 pictures.
- set meshnotwigs_physics_dvc: every run (harness check, development mode, reverse test): outside the
  scope; the check of the sets calls it trainable only as a test of the pilot's ring rule.
- units_physics_svc on giarratano (seed 0): outside the scope.
- units_physics_svc: a second seed on octa500_3m and rose1_svc: outside the scope.
- trees_physics_svc on giarratano (seed 0): outside the scope.
- trees_physics_svc: a second seed on octa500_3m and rose1_svc: outside the scope.
- mesh_physics_svc on giarratano (seed 0): outside the scope.
- mesh_physics_svc: a second seed on octa500_3m and rose1_svc: outside the scope.
- meshnotwigs_physics_svc on giarratano (seed 0): outside the scope.
- meshnotwigs_physics_svc: a second seed on octa500_3m and rose1_svc: outside the scope.
- units_export_svc and trees_export_svc: a second seed on giarratano: outside the scope.
- units_export_dvc and units_physics_dvc: a second seed on rose1_dvc: outside the scope.
- a third seed for the two best and the two worst sets (step 2): outside the scope.
- the reverse test with ROSE labels: the task forbids ROSE for this test.
- the reverse test for the deep sets, and on the earlier simulator's and the null set's pictures (which
  would give the scale between real and nothing): outside the scope.
- the full-resolution network (frnet) for any set: outside the scope (the command names --nets unet).
- the test mode: no pilot set was scored on a test part: rule of the pilot: development mode only.
- few-label runs (--few-labels): rule of the pilot: no few-label run; they belong to the test mode.
- more than 2,000 steps, other learning rates, any tuning of a set or of a label rule: outside the
  scope.

## 12. Compute

- 20 trainings on simulated sets and 2 on real labels, from 08:27 to 09:56 UTC; 83 minutes of CPU in the
  training jobs (sum of their wall times 100 minutes, of which 3 paused). A training on a simulated set
  took 200 to 360 s of wall time (mean 273 s) with its scoring of the development part; the largest
  process held 713 MB.
- One thread per process (`OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1`), at most two training processes at a
  time and one while the load average was above 3: the queue started a second job only at a load of 2.0
  or less and stopped it (SIGSTOP) while the load was above 3.0; 2 jobs were paused so. Other sessions'
  work shared the machine throughout: the load average was above 3 at the start of 9 of the 22 jobs
  (highest 5.8), and 6 jobs started at a load of 2.0 or less.
- No job failed and none had to be run again.
- Diagnoses, sheets and the application of the reverse test are inference only (seconds per network and
  set) and ran at low priority beside the queue.

| stage | job | started | wall, s | of it paused, s | CPU, s | peak memory, MB | load average at start |
|---|---|---|---|---|---|---|---|
| i | units_export_svc on octa500_3m, seed 0 | 08:27:49 | 260 | 0 | 239 | 706 | 0.39 |
| i | units_export_svc on rose1_svc, seed 0 | 08:29:19 | 230 | 0 | 218 | 640 | 1.42 |
| i | trees_export_svc on octa500_3m, seed 0 | 08:32:29 | 270 | 0 | 252 | 707 | 1.91 |
| i | trees_export_svc on rose1_svc, seed 0 | 08:33:59 | 260 | 0 | 245 | 637 | 1.69 |
| i | units_physics_svc on octa500_3m, seed 0 | 08:38:19 | 260 | 0 | 244 | 707 | 2.30 |
| i | units_physics_svc on rose1_svc, seed 0 | 08:42:39 | 240 | 0 | 227 | 636 | 2.29 |
| i | trees_physics_svc on octa500_3m, seed 0 | 08:44:09 | 330 | 70 | 246 | 707 | 1.67 |
| i | trees_physics_svc on rose1_svc, seed 0 | 08:49:39 | 240 | 0 | 224 | 638 | 3.49 |
| i | mesh_physics_svc on octa500_3m, seed 0 | 08:53:39 | 250 | 0 | 235 | 713 | 2.55 |
| i | mesh_physics_svc on rose1_svc, seed 0 | 08:57:49 | 240 | 0 | 220 | 638 | 2.37 |
| i | meshnotwigs_physics_svc on octa500_3m, seed 0 | 08:59:19 | 360 | 100 | 235 | 705 | 1.99 |
| i | meshnotwigs_physics_svc on rose1_svc, seed 0 | 09:05:19 | 250 | 0 | 229 | 635 | 2.66 |
| ii | units_export_svc on giarratano, seed 0 | 09:09:29 | 200 | 0 | 188 | 601 | 2.99 |
| ii | trees_export_svc on giarratano, seed 0 | 09:12:49 | 210 | 0 | 194 | 601 | 2.39 |
| iii | units_export_dvc on rose1_dvc, seed 0 | 09:16:19 | 260 | 0 | 230 | 636 | 4.70 |
| iii | units_physics_dvc on rose1_dvc, seed 0 | 09:20:39 | 320 | 0 | 228 | 636 | 3.50 |
| iv | units_export_svc on octa500_3m, seed 1 | 09:25:59 | 310 | 0 | 236 | 706 | 5.55 |
| iv | units_export_svc on rose1_svc, seed 1 | 09:31:09 | 320 | 0 | 230 | 637 | 5.52 |
| iv | trees_export_svc on octa500_3m, seed 1 | 09:36:29 | 340 | 0 | 242 | 707 | 4.59 |
| iv | trees_export_svc on rose1_svc, seed 1 | 09:42:09 | 300 | 0 | 239 | 635 | 5.19 |
| v | U-Net on the real giarratano training labels | 09:47:57 | 140 | 0 | 106 | 418 | 5.16 |
| v | U-Net on the real octa500_3m training labels | 09:50:17 | 380 | 0 | 266 | 676 | 5.80 |

## 13. Files

| what | where |
|---|---|
| this report, and its numbers | `pilot/results.md`, `pilot/results.json` |
| running log: every hypothesis, what was run, what came out | `pilot/runs_log.md` |
| scripts (queue, reverse test, diagnosis, sheets, collection, tables, report text; the checks of the harness's table and folders) | `pilot/runs_work/` (`run_queue.py`, `reverse_test.py`, `diagnose.py`, `sheets.py`, `collect.py`, `tables.py`, `write_report.py`, `template_parts/`; `check_only.sh`, `check_tables.py`, `check_untouched.sh`) |
| logs of the queue and of every job; checksums of the harness's folders and of the sets before and after the run; the harness's consistency check after the run and the difference of its protocol | `pilot/runs_work/logs/` (`queue.log`, `queue_jobs.jsonl`, `eval_untouched.json`, `check_protocol_after_pilot.log`, `protocol_diff_after_pilot.txt`) |
| the harness's check of the eight sets | `pilot/runs_work/check_only/` |
| diagnoses per record (numbers only) | `pilot/runs_work/diagnose/` |
| reverse test: records per network and set; weights of the two networks trained on real open labels (Giarratano, OCTA-500; no ROSE) | `pilot/runs_work/reverse/`, `pilot/runs_work/reverse/weights/` |
| sheets without ROSE images | `pilot/runs_sheets/` |
| sheets that show ROSE-1 images (restricted: not to leave that folder) | `restricted/_sheets/pilot/runs_real_rose1_svc__best_and_worst.png`, `..._crop.png`, `runs_real_rose1_dvc__units.png` |
| the harness's records of these runs, its weights (networks trained on simulated pictures only), its tables | `eval/runs_dev/dev__sim__pilot_*`, `eval/weights/pilot_*`, `eval/results_dev.md`, `eval/results_dev.json` |

No weights of a network that saw ROSE images or labels exist: the 20 networks of the harness saw
simulated pictures only, and the two networks of the reverse test saw Giarratano and OCTA-500. No ROSE
image or label is under `pilot/`; the JSON files under `pilot/` hold numbers measured on ROSE-1 (Ma et
al. 2021, IEEE Trans Med Imaging 40:928-939), no picture.
