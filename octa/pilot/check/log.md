# Running log: checking the 18 pilot training sets before training

Kept while the check is done, newest entry at the bottom. Each entry says what was looked at or run,
what was expected (the hypothesis), and what came out. Times are UTC of this machine (3 December
2026). Scripts: `pilot/check/` (this folder); their outputs: `pilot/check/out/`; sheets:
`pilot/check/sheets/` (no ROSE image; the sheets that show ROSE-1 are only under
`octa/restricted/_sheets/pilot/`). The verdict is `pilot/check.md`.

Rules kept: one process at a time, under 2 GB, every script skips what exists; nothing is written
outside `pilot/` and `restricted/_sheets/pilot/`; nothing under `eval/`, the designers' folders or
the repository is changed; real test parts are not used to set anything.

## 06:17 Start

- Machine: 4 cores, 15 GB memory (14 available), 14 GB disk free, load 2.5 from other jobs.
- Read whole: the colleague's `sets.md`, `log.md`, `code/README.md`; the harness's `protocol.md`.
- Stance: the colleague's summary is orientation only. Every claim that matters for training is
  measured again from the stored files with code of my own, and the code that made the sets is read
  for what the files cannot show (which real images a rule or a preset was fitted on).

Hypotheses to test, in the order of the task (each gets an entry below when it is answered):

- R1. Every label lies on its picture: the offset is under half a pixel on both axes in every set,
  for mirrored and unmirrored eyes alike. Counter-hypotheses: a half-pixel or whole-pixel offset
  in one instrument or one label kind; picture mirrored and label not (or the reverse) in the even
  seeds.
- R2. A deep label belongs to the deep picture of the same acquisition (not to the superficial one,
  not to another acquisition or eye).
- P1. Each label policy marks what the real label marks: pixel fraction, stroke width and labelled
  length per area near the real training labels, measured by one code on both.
- P2. Labels mark what the picture shows: no labelled vessel that is invisible, no plain vessel
  left out (overlays, and a count by contrast under the label).
- L1. Nothing in the sets comes from real test images: label rules from training parts only; the
  AngioVue presets of the two instruments fitted on which ROSE-1 images?
- L2. The sets differ by design and instrument only: same eyes, same acquisition seeds, same label
  rule where the colleague wrote one for both instruments.
- F1. Every folder passes the harness's check and is what it says (size, bit depth, pixel size,
  names, the validation tenth holds only eyes that the training part does not).
- V1. The 32 eyes and 4 acquisitions differ as real scans differ (mean grey, vessel density, zone
  size), and are not near copies.

## 06:35 What the code and the designs say (reading, before any measurement)

Read: the colleague's `common.py`, `label_rules.py`, `03_render_physics.py`, `04_render_export.py`,
`05_finish_sets.py`, `measure_real_labels.py`; the harness's `simset.py`, `datasets.py`,
`evaluate_simulated.py`, `paths.py`; both instrument designs (`design.md`) and the scripts with which
their designers read real data (`realdata.py`, `measure_real.py`, `measure_rose_labels.py`,
`labels.py` of both).

- The harness splits a simulated set as `ids[:-n]` / `ids[-n:]` with `n = max(1, len(ids) // 10)`:
  12 of 128 names. Importing the harness's loaders makes its folders under `OCTA_EVAL_ROOT` (default:
  the real `eval/`), with `exist_ok`, and writes bytecode unless `-B` is given. So every script of
  mine that uses the loaders runs as `eval/venv/bin/python -I -B` (reads only), and the harness's
  check runs with `OCTA_EVAL_ROOT` pointed into `check/out/harness_root`.
- L1, first answer from the code. Both instrument designers read ROSE-1 from BOTH folders:
  `physics/proto/realdata.py` (`for part in ("train", "test")`) and `export/proto/realdata.py`
  (`for split in ("train", "test")`): all 39 pictures of each slab, the nine test pictures of the
  harness among them. Their design tables say the same ("ROSE-1 (39 eyes)", "39 pictures, ROSE-1").
  And not only unlabelled pictures: `physics/proto/measure_rose_labels.py` measures the 39 ROSE-1
  labels (share, line length, stroke width, grey under thin and thick labels) and the 55 Giarratano
  labels (the 25 test regions among them); `export/proto/labels.py` says of its policy numbers
  "ROSE-1, measured on its 39 SVC labels ... thick strokes 2.6 px ..., one-pixel lines along
  10.0 mm/mm^2; deep slab ... 1.07 mm/mm^2". Neither read OCTA-500. To be measured below: whether
  the policy numbers would be others from the training parts alone.
- The colleague's own two rules: reach of the deep ring 245 um from the 25 training labels
  (`measure_real_labels.py` computes train, val and test, the code comment names the training
  value); stroke 2.3 px from the protocol (measured there on all 200 OCTA-500 labels and confirmed
  on the 140 training labels); cut 19.8 um from Kreitner et al.
- The labels of the thin-volume instrument do not depend on the acquisition's geometry at all
  (drawn in the geometry of the eye); those of the picture-plane instrument follow the displaced
  B-scans of the first of two merged volumes. To be measured: how often and by how much a label
  then lies beside what the picture shows.

## 06:40 Experiment F1: format of the stored files (`01_format.py`, `02_harness_check.sh`)

Hypothesis F1: all 18 folders are what `sets.md` says and pass the harness's check.

Result (`out/format.json`, `out/harness_check/summary.txt`, `logs/01_format.log`):

- 18 sets, 128 pictures each, 8,082 files, 200.0 MB. Every picture and every label: PNG header
  304 x 304, bit depth 8, colour type 0 (grey), not interlaced; Pillow mode L. Labels hold the values
  0 and 255 only. Names are exactly `e6001_a0` ... `e6032_a3`. `meta.json` has the required keys,
  pixel size 9.868421 um, device `optovue_rtvue_xr`, slab as the folder says.
- Split as the harness makes it: 116 training names, 12 validation names; the validation names are
  the eyes 6030, 6031, 6032 and no eye is on both sides. F1 holds for the split.
- The harness's `--check-only`: exit 0 for all 18, same lines as the colleague reports (a
  superficial set satisfies the policies all, large, thick_thin, thin, thick, with the two slab
  warnings; a deep set only thin). Nothing under `eval/` was written by it (the files there that are
  newer than my start are another job's, under `eval/verify/`).
- Found, not in `sets.md`:
  1. Every thin-volume set holds byte-identical pictures under two names: `e6019_a0` = `e6019_a2`,
     `e6025_a0` = `e6025_a2`, `e6031_a0` = `e6031_a3` (125 distinct pictures of 128). These are
     acquisitions that the sampler drew as "clean" (one in ten): a clean scan of this instrument has
     no noise at all, so two clean scans of one eye are one picture. Hypothesis to check with the
     records: the 12 clean scans are noise-free renderings (V1, look).
  2. `trees_physics_dvc`: four pictures of three eyes are identical (`e6007_a1`, `e6013_a1`,
     `e6019_a0`, `e6019_a2`), one of them with a single grey level: clean scans of a slab without
     vessels are black pictures.
  3. `labels/large` is NOT the same for every network, as `sets.md` says it is ("the same for every
     network, because the wide vessels are the trees'"): identical in mesh, meshnotwigs and trees
     (128 of 128), but growth differs from mesh in 124 of 128 pictures and units in all 128. To be
     measured: by how much (L2).
  4. Thin-volume sets: one `large` label and one deep label per eye (32 distinct of 128): the label
     is the same for the four acquisitions whatever the acquisition did. Picture-plane sets: 83 and
     75 to 77 distinct. Between the instruments the `large` label is identical in 75 of 128
     pictures and the deep label in 81 to 83 (the rest differ by the displaced B-scans).
  5. Picture-plane pictures hold at most 84 grey levels (its preset imitates a histogram comb),
     thin-volume pictures up to 256.

## 06:50 Experiment: can my registration measure be trusted? (`00_selftest.py`)

Before any set is judged, the measure gets cases with known answers: a picture is made from a
stored label (blurred, noise added) and moved by a known amount. First version (a curve along each
axis, parabola through its three highest points): right for dense labels, wrong for `labels/large`
(a move of +0.3 rows came out as +0.20; a move of one row showed as +0.16 px in columns). Cause: a
label of few vessels that run one way cannot tell a move along them from none, so the two axes must
be fitted together. Second version (mean grey under the label on a 7 x 7 grid of fractional moves,
one quadratic surface fitted to the 49 values): right to 0.06 px for moves up to 0.4 px for all
four label kinds tried; a move of half a pixel shows as 0.6 (so it cannot hide); whole pixels are
found by the whole-pixel grid. Sign: positive = the picture's content lies below / right of the
label. A label flipped without its picture scores 0.10 sd against 0.81 sd. `logs/00_selftest.log`:
PASSED. The registration run uses the second version.

## 06:55 Running: R1 on all 18 sets (`03_registration.py`, about 3 minutes per superficial set)

While it runs (one process at a time), reading and looking:

- What the two samplers drew, from the records (`work/records/render_*`). Thin-volume instrument:
  12 "clean" scans of 128 (every strength 0, the preset unchanged); motion strength up to 8.7, and
  the strength multiplies the size of the displacement as well as the number of events, so single
  scan lines are displaced by up to 261 um (26 px) in `e6029_a0`, 148 um in `e6016_a2`, 113 um in
  `e6008_a2`, where the design gives 30 um as the device's residual; 11 acquisitions have a motion
  strength over 3. Picture-plane instrument: mild draws (display gain +-5 %, speckle +-10 %).
- First overlays looked at (`06_overlays.py`, `sheets/overlay_mesh_physics_svc_1.png`, `_2.png`):
  1. `labels/all` of the thin-volume instrument marks the whole capillary mesh; many of the marked
     capillaries are barely visible even with the grey stretched (peak signal from 0.08 of the
     plateau counts as visible).
  2. `labels/thin` of the thin-volume instrument is dashes: short pieces scattered over the mesh,
     not capillaries traced from branch to branch (the policy picks segments one by one by their
     peak signal). To be measured against the real lines: number and length of connected pieces.
  3. `labels/large` leaves out vessels that look as bright and nearly as wide as the marked ones
     (lumen just under the 19.8 um cut), and holds short isolated pieces where a vessel tapers
     through the cut.
  4. `e6019_a0` (clean): a noise-free rendering, smooth vessels on black. `e6029_a0` (motion x 8.7):
     the picture is smeared round the fovea while the label shows a crisp mesh there.
- Hypothesis D1 for the deep label, from arithmetic on the colleague's own numbers: the rule traces
  37 to 49 mm of line per mm2 of ring, i.e. lines 2 to 2.7 px apart; the harness grows the lines by
  one pixel for training, so the training target should be a nearly solid ring (mesh: grown fraction
  0.076 of the picture where the ring is 0.087 of it), where the real grown label covers about half
  of its ring. To be measured (share of the ring that the grown label covers, real and simulated).

## 07:02 Result R1: registration of every label on its picture (`03_registration.py`, `03b_registration_table.py`)

Hypothesis R1: every label lies on its picture to well under half a pixel, mirrored eyes included.
Result (`out/registration/<set>.json`, `out/registration_table.md`, `logs/03_registration.log`):

- R1 holds for the whole picture, in every set. The fraction by which the picture's content lies
  below / right of the label (medians over 128 pictures; odd seeds, the even ones in brackets):
  - thin-volume instrument, the prototype's strokes (`all`, `thick`): rows +0.11, columns +0.10
    (-0.10); the pilot's drawings (`large`, `thin`, deep `thin`): rows +0.04 to +0.05, columns +0.04
    to +0.05 (-0.04 to -0.05);
  - picture-plane instrument, every label: rows -0.09 to -0.13, columns -0.09 to -0.12 (+0.10 to
    +0.13).
  A tenth of a pixel (1 um), of opposite sign in the two instruments; the colleague's numbers
  (+0.04 to +0.11, -0.09 to -0.10) are confirmed with another method.
- Mirror: the column offset turns its sign in the even seeds and the row offset does not, in every
  set and label; on the picture flipped left to right no label of any picture scores as high as on
  the picture as stored (0 of 128 everywhere). Picture and labels were mirrored together.
- Whole pixels: the best whole-pixel place is not (0, 0) in 0 to 4 pictures per label and set, and
  they are exactly the pictures the colleague names: thin-volume `e6003_a2`, `e6013_a2`, `e6015_a2`,
  `e6030_a0` (the four acquisitions whose second volume the sampler misregistered by 24 to 35 um);
  picture-plane `e6001_a1`, `e6013_a0`, `e6016_a0`, `e6019_a3`, `e6030_a1` (second volume displaced
  by 1 to 1.25 px, which the labels do not follow).
- Bands of 16 scan lines (a label a pixel or more beside the best place in a band): thin-volume, the
  dense labels: 1.0 to 1.8 % of the bands, in 2 to 9 pictures; picture-plane, line labels: 4.8 % of the
  bands of `thin` in 35 to 37 pictures, 5 to 7 % of the bands of the deep label in 24 to 30 pictures,
  none for `all` (which the prototype draws from the mean of both volumes). For the sparse labels
  (`large`, `thick`) the band count is not reliable (one straight vessel in a band cannot tell a
  move along itself) and is not used.

## 07:05 Result L2: same eyes, same acquisitions (`05_fairness.py`)

Hypothesis L2: two sets differ by capillary design or instrument only.
Result (`out/fairness.json`, `logs/05_fairness.log`):

- Records: all 1,152 have acquisition seed 10 x seed + acquisition and mirror = even seed; what the
  sampler drew is identical for every network of an instrument (0 differing samples).
- From the pictures, without the records: the grey values in the middle of the avascular zone
  (disc of 12 px) of two networks of one instrument are correlated for the same sample (picture
  plane: 0.9996 to 1.0; thin volume: 1.0 for mesh / trees / meshnotwigs, 0.3 to 0.8 between designs)
  and not for another acquisition of the same eye (-0.006 to +0.02). The noise is the same draw.
  It is not the same field between designs in the thin-volume pictures because each design brings
  its own layer model, and the noise of that instrument follows the layers: part of what a "design"
  changes in a thin-volume picture is the background, not the vessels.
- `labels/large` between networks: mesh = meshnotwigs = trees in all 128 pictures; growth differs
  from them in 124 pictures by a few pixels (Dice 0.9993, smallest 0.997); units differs in all 128
  (Dice 0.987, smallest 0.93; 2.7 % more label). Not "the same for every network", but near.
- The pilot's two rules between the instruments (same network, same sample): `large` and the deep
  label are pixel-identical in all 75 acquisitions without a displaced B-scan in the first volume
  (37 odd and 38 even seeds: the mirror is the same in both instruments); in the 53 with one they
  differ (Dice 0.86 to 0.90 for `large`, 0.69 to 0.72 for the deep lines). The rule is one; the
  picture-plane labels follow that instrument's displaced scan lines.

## 07:10 Result R2: the deep label and its picture (`07_deep_identity.py`, `07b_same_acquisition.py`)

Hypothesis R2: a deep label belongs to the deep picture of its name.
Result (`out/deep_identity.json`, `out/same_acquisition.json`):

- In all 7 deep sets with labels the picture is brighter under the deep label than 3 px beside it
  (picture plane +0.92 to +1.05 sd, thin volume +0.39 to +0.58 sd) and not on the superficial
  picture of the same name (0.00 to +0.05) nor on the deep picture of the next eye (0.00): the own
  deep picture wins in 128 of 128 pictures, both ways, in every set.
- No deep picture is identical to its superficial picture. The wide superficial vessels show in the
  deep picture (replicas) in 30 to 33 of 128 thin-volume pictures (the draws without projection
  removal) and in none of the picture-plane ones.
- Same acquisition: what one acquisition did to its scan lines (row and column profiles, the eye's
  mean removed) pairs a superficial picture with the deep picture of the same name in 100 to 112 of
  128 thin-volume pictures and 70 to 102 of 128 picture-plane ones (by chance 32). Not all, because
  many acquisitions leave no mark on a scan line; none points to another name.
- The thin-volume deep label is one per eye (the same file for its four acquisitions); the
  picture-plane deep label is the same but for the displaced scan lines of its acquisition, and is
  identical to the thin-volume one wherever the record says no line was displaced.

## 07:15 Result P1: what the labels mark, beside the real training labels (`04_policies.py`, `04b_ring_cover.py`)

Hypothesis P1: each label marks what the real label marks. Real labels: TRAINING parts only
(Giarratano 1-21, ROSE-1 train 01-25, OCTA-500 10301-10440), through the harness's loaders, by the
same functions as the simulated ones. Result (`out/policies.json`, `out/ring_cover.json`):

| label | real (training part) | thin volume | picture plane |
|---|---|---|---|
| `all`: fraction; skeleton mm/mm2; width px; area kept by a 3 x 3 opening | 0.434; 26.1; 1.69; 0.35 | 0.54-0.55; 24-27; 2.1-2.3; 0.58-0.71 | 0.57-0.60; 25-29; 2.2-2.4; 0.67-0.76 |
| `large`: fraction; skeleton; width; share of the length 3-4 px wide | 0.066; 2.8; 2.37; 0.26 | 0.057; 2.6; 2.22; 0.05 | the same |
| `thick`: fraction; skeleton; width | 0.157; 6.2; 2.57 | 0.11-0.13; 3.8-4.2; 3.0-3.1 | 0.19-0.24; 6.9-8.2; 2.8-3.0 |
| `thin`: mm/mm2, of it off the thick label | 9.9, 4.5 | 13.0-17.3, 7.3-11.8 | 19.3-21.1, 7.7-8.9 |
| thick or thin, fraction | 0.198 | 0.18-0.22 | 0.29-0.32 |
| deep: lines grown; mm/mm2 of picture; edge of the zone um | 0.036; 1.1; 326 (sd 76) | 0.060-0.077; 3.1-3.9; 280-386 | the same |

The colleague's table is confirmed number for number. Found in addition:

1. The line labels are not one pixel wide. Thinning removes 10 to 15 % of the pixels of a
   superficial `thin` label and 14 to 23 % of a deep one; of the real ROSE-1 lines 0.0 %, of the
   harness's own baseline sets (`kreitner2024`, `null_curves`, checked on 20 files each) 2 %. Cause:
   `label_rules.draw_lines` joins every segment with its own line, which leaves corners and merges
   neighbours. Counted on thinned lines the labels are shorter than stated (mesh, thin volume: 15.3
   mm/mm2, not 17.3; deep 3.0, not 3.6). A fault of the pilot's own drawer; cheap to mend: see 07:25.
2. The capillary lines of `thin` are dashes. Off the thick label the real lines fall into 20 pieces
   per mm2 with a median of 9.4 px; the simulated ones into 35 to 53 (thin volume) and 62 to 91
   (picture plane) pieces per mm2 with medians of 4 to 7 px; a quarter to a third of the picture-plane
   capillary lines are in pieces shorter than 10 px (real: 0.14).
3. `large` is strokes of one width (95 % of its length 1 to 2 px wide); the real label is not: a
   quarter of its length is 3 to 4 px wide, and a 3 x 3 opening keeps half of its area (simulated:
   a tenth). On the sheet beside OCTA-500 the real strokes follow the vessel's width.
4. D1 holds: the deep label as the harness trains on it (grown by one pixel) covers 78 to 87 % of its
   ring (68 to 94 % over the pictures); the real grown label covers 38 % (12 to 55 %). The unmarked
   gaps have a median of 3 to 5 px (real: 13 px). The training target of every deep set is a nearly
   solid band 25 px wide round the zone, not vessels.
5. Where the zone lies: the centre of the real deep ring is 134 um from the middle of the picture on
   average, the simulated one 7 to 19 um (the field is centred on the fovea in every picture).

## 07:18 Result P2: do the labels mark what the pictures show? (`08_visibility.py`, overlays)

Measure: share of a label's centre line at which the standardised, lightly smoothed picture is not
above its local median (one half for a line laid at random; `00`-style reasoning in the script's
head), real pairs by the same code. Result (`out/visibility.json`):

| label | real (training part) | thin volume | picture plane |
|---|---|---|---|
| `all` | 0.144 | 0.23-0.25 (worst picture 0.35-0.41) | 0.13-0.15 |
| `large` | 0.001 | 0.001-0.008 | 0.001 |
| `thick` | 0.011 | 0.003-0.004 | 0.014-0.019 |
| `thin` off thick | 0.259 | 0.08-0.10 | 0.12-0.14 |
| deep `thin` | 0.074 | 0.21-0.29 (worst 0.37-0.43) | 0.07-0.10 |

- Thin-volume instrument: about a fifth of the centre-line length of `labels/all` and a third to
  nearly a half of the deep label lies on picture that shows nothing there (twice the excess over
  the real share). In the worst deep pictures the label is as good as random to the picture (0.43).
  Seen on the overlays: `e6031_a2` and `e6012_a0` deep are a noise field with a ring drawn in it.
- Picture-plane instrument: labels and pictures agree as the real ones do or better; the label of
  every vessel is too easy there (a marked pixel is brighter than an unmarked one with probability
  0.975 to 0.98; real 0.92; thin volume 0.86 to 0.89).
- Vessels shown and not marked: (a) thin-volume pictures with motion: 2.0 % of all scan lines are
  displaced by a pixel or more (1.4 % by 3 px or more; largest 351 um), nearly all in 19 of the 128
  acquisitions, which show copies of vessels beside the labelled ones (`e6008_a2`, `e6016_a2`,
  `e6029_a0` on the sheets); the sampler multiplies the device's 30 um by a factor up to 8.7
  (`05b_motion_from_records.py`). (b) `large`: vessels just under the 19.8 um cut look like the
  marked ones. (c) `thin`: of the picture away from the capillary lines a fifth to a third is as
  bright as the lines themselves, as in the real label (0.32): graders also traced a part.

All 27 overlay sheets were looked at (six samples per set: `sheets/overlay_<set>*.png`).

## 07:20 Result: look and variety (`09_look.py`, `10_sheets_beside_real.py`)

Sheets: `sheets/look_giarratano.png`, `sheets/look_octa500.png`; with ROSE-1 pictures, in the
restricted folder only: `restricted/_sheets/pilot/check_rose_svc.png`, `check_rose_dvc.png`.
Numbers: `out/look.json` (real: training parts).

| superficial | real ROSE-1 / Giarratano / OCTA-500 | thin volume | picture plane |
|---|---|---|---|
| median grey | 45 / 59 / 87 | 25-27 | 78-83 |
| pixels at 0 | 0.02 / 0.01 / 0.00 | 0.08-0.10 | 0.01 |
| capillary lines over wide vessels (grey) | 0.42 (ROSE-1) | 0.41-0.50 | 0.73-0.77 |
| between vessels over wide vessels | 0.18 | 0.07-0.08 | 0.11-0.17 |
| bright area (Otsu) | 0.25 / 0.32 / 0.35 | 0.18-0.21 | 0.47-0.49 |
| neighbour correlation of the fine grain | 0.46 / 0.42 / 0.34 | 0.56-0.57 | 0.49-0.53 |
| grey levels | 224 / 179 / 132 | 240 | 84 |
| scan lines that stand out, rows / columns per picture | 2.2 / 4.3 (ROSE-1) | 4.9-7.0 / 5.5-7.0 | 0.8-1.8 / 0.9-1.9 |

| deep | real ROSE-1 | thin volume | picture plane |
|---|---|---|---|
| mean grey; sd; 99th percentile | 69; 49; 202 | 47-51; 26-29; 128-138 | 86-87; 46-49; 184-191 |
| grey on the labelled lines over the 99th percentile | 0.58 | 0.38-0.47 | 0.68-0.71 |
| single hot pixels | 0.0010 | 0.0024-0.0030 | 0.0001-0.0002 |

Variety (sd between pictures; simulated: between eyes / within an eye):
mean grey, superficial: real 6.1 (ROSE-1), 7.8 (OCTA-500); thin volume 9.0 (5.5 / 7.2); picture
plane 5.8-7.6 (4.6-6.6 / 3.5). Bright area: real 0.035-0.043; simulated 0.023-0.042. Radius of the
dark zone found in the picture: real 347 um, sd 61 (ROSE-1), 338, sd 54 (OCTA-500); picture plane 273
to 408 by design, sd 46-62; thin volume 457-483 (the capillaries at the zone are too faint to bound
it), sd 50-70. Distance of the zone from the middle: real 121 um (sd 53) and 93 (64); simulated 14 to
59. Deep, thin volume: mean grey sd 15.4-15.9 (within an eye 12.8) against the real 7.7, and the zone
cannot be found reliably in the picture (sd 102-145 um, most of it between the acquisitions of one
eye). No two eyes are copies; within an eye the four acquisitions share the anatomy (one `large`
label and one deep label per eye in the thin-volume sets), so a set is 32 anatomies, not 128.
Three pairs of pictures per thin-volume set are byte-identical (two "clean" draws of one eye).

## 07:25 Decision: one fault of the pilot's own code is mended (the line labels); the rest is reported

- Mended: `label_rules.draw_lines` now ends with `skimage.morphology.skeletonize` (the function the
  harness's own baseline sets are made with), and the stored `labels/thin` of all 18 sets are brought
  to what the changed code writes (`11_fix_thin_lines.py`: un-mirror, skeletonize, mirror; the files
  as they were are kept under `out/thin_before_fix/`). Reason: the layout asks for lines one pixel
  wide, the real label and the baseline sets have them, and the pilot's rows are to be read against
  the baselines'. No real test image enters: the property was measured on training labels and on the
  harness's sets. Then: the harness's check again, the numbers again, and a rerun of the label code
  on the kept eye 6001 to show that the changed code gives the stored files (`12_reproduce_6001.py`).
- Not mended, reported in `check.md`: the dense deep ring (a rule, not a slip; a new rule would be a
  new design made in a hurry), the labels of the thin-volume instrument on vessels its pictures do
  not show and its displaced copies (the prototypes' samplers and policies, which the pilot is to
  compare as they are), the two empty deep sets.

## 07:30 Experiment: the mend carried out, and shown to be what the changed code writes

(Written at 07:55 from the outputs; the steps ran between 07:11 and 07:26, one after the other.)

- 07:11 `code/label_rules.py` changed: one import, `return skeletonize(out)` at the end of
  `draw_lines`, a comment, a docstring line. Nothing else in the colleague's code.
- 07:13 state of before kept: `out/before_fix/` (measurements, `sha256_sets.txt` of all 8,082 files of
  the sets) and, by the mending script, every `labels/thin` file as it was (`out/thin_before_fix/`).
- 07:15 `11_fix_thin_lines.py`: two passes, always from the kept copies. First pass computes and
  checks, second writes. Hypothesis M1: thinning removes pixels only and breaks no line. Result:
  holds. 2,048 files of 16 sets rewritten; 0 pixels added; the number of connected pieces the same
  before and after in every set. Line pixels removed: growth 8.6 to 9.7 %, mesh 14.2 to 18.6 %,
  mesh without twigs 14.9 and 18.4 %, units 12.7 to 19.0 %, trees (superficial) 2.1 and 2.8 %; the two
  trees-only deep sets have no line and were not touched (`out/fix_thin.json`).
- 07:16 to 07:23 `12_reproduce_6001.py`, hypothesis M2: the colleague's render code with the changed
  drawer gives exactly the files that are now stored. Run for the one eye whose networks were kept
  (6001), all nine combinations of network and instrument, four acquisitions each. Result: holds,
  bit for bit, for every picture and every label (`all`, `thick`, `large`, `thin`, deep `thin`):
  `out/reproduce_6001_*.json`, `all_identical: true` nine times. This shows two things: the stored
  pictures and untouched labels are what the code gives (nothing else moved), and the rewritten
  `labels/thin` are what the changed code writes. Largest process of the whole check: 1.12 GB
  (thin-volume render), 41 to 80 s per network.
- 07:24 `13_update_meta.py`: in `meta.json` of all 18 sets the entries of the free key
  `label_fraction_mean` that come from `labels/thin` measured again (for example `mesh_physics_svc`:
  thin 0.1478 to 0.1268, thick or thin 0.2199 to 0.2024, 17.3 to 15.2 mm/mm2; `mesh_export_dvc`: deep
  lines 0.0291 to 0.0237, grown 0.0759 to 0.0717), key `changed_by_check` added. The keys that the
  harness reads are as they were. The files as they were: `out/before_fix/meta/`.
- 07:24 `01_format.py` again: no problem in any set. 07:25 `02_harness_check.sh` again: exit 0 for
  all 18, the same policies and warnings as before.
- 07:26 checksums again (`out/sha256_sets_after_fix.txt`): of 8,082 files, 2,066 differ from before:
  2,048 under `labels/thin` and the 18 `meta.json`. No picture and no other label changed.
- Not changed, and now out of date for `labels/thin`: the colleague's `sets.md` (its tables of
  `thin`), `work/fractions.json`, `work/fractions.md`, `work/summary.json`, `work/report_rows.json`
  and the entry `fractions` of every record under `work/records/`. I did not edit another person's
  account; `check.md` says which numbers replace them.

## 07:40 Results again on the sets as they are now (`04`, `04b`, `06`, `08`, `09`, `10` after the mend)

- P1 again (`out/policies.json`, `out/ring_cover.json`; before: `out/before_fix/`). Only the numbers
  of `thin` move. Superficial lines: thin volume 11.9 to 15.2 mm/mm2 (6.3 trees only), picture plane
  17.5 to 18.2 (7.3), real 9.9. Thick or thin: thin volume 0.176 to 0.207 (0.131 trees only),
  picture plane 0.283 to 0.309 (0.191), real 0.198. Thinning would now remove 2.3 to 2.9 % of a
  superficial line label and 5.4 to 5.9 % of a deep one, as it does of the harness's baseline sets
  (2 %); of the real lines 0.0 %.
- D1 again: the deep label is still a band after the mend. Lines per area of the ring 33.7 (mesh),
  35.1 (units), 43.2 (growth) mm/mm2 against the real 13.0; the label grown by one pixel covers 75 %
  (mesh, units) and 86 % (growth) of its ring, real 38 %; median unmarked gap 3.0 to 4.7 px, real
  12.7. Thinner lines do not make a sparser rule.
- P2 again (`out/visibility.json`): unchanged in what it says. Deep label of the thin-volume sets:
  0.215 (units), 0.217 (mesh), 0.220 (mesh without twigs), 0.294 (growth) of the centre line not
  above its surroundings; real 0.074; picture plane 0.064 to 0.098.
- Overlay sheets and the sheets beside real pictures drawn again from the changed labels.

## 07:44 Experiment Z1: is the avascular zone itself seen in the thin-volume deep pictures? (`08c_zone_contrast.py`)

Why: the verdict on the four thin-volume deep sets hangs on it. If neither the vessels of the ring
nor the zone were seen, the label would be noise to a network; if the zone is seen, the band can be
learned although its single vessels cannot.

Measure: mean of the standardised picture in the band of the label (label grown, hull of the ring)
minus the mean inside the zone, in standard deviations of the picture; real pairs by the same code
(ROSE-1 deep, training part).

Result: the zone IS seen. Real 0.93 sd (smallest 0.73); picture plane 1.19 to 1.40 (smallest 0.97);
thin volume 0.79 (growth), 0.86 (mesh without twigs), 0.87 (mesh), 0.89 (units), smallest 0.33 to
0.48, under 0.5 sd in 1 to 6 of 128 pictures, none under 0.25. So I do not call these four sets
unfit: they can teach where the band is. They cannot teach single vessels, and that is what is
said of them.

Same script, a question about ablation b: is `meshnotwigs` the same net as `mesh`? No: Dice of the
two `all` labels 0.82 (smallest 0.74), correlation of the pictures 0.89, no identical picture; the
`thick` labels agree (Dice 0.98). It is another capillary net of the same kind on the same trees.

## 07:45 Running: registration once more on the changed files (`03_registration.py`, all 18 sets)

The four sets measured right after the mend (`mesh_physics_svc`, `units_export_svc`,
`mesh_export_dvc`, `growth_physics_dvc`) showed that thinning moves a line by 0.01 to 0.02 px at
most; the table of the report is to be of the files as they are, so all 18 are measured again.

## 07:55 A slip of mine found while checking the report against the outputs

`out/fairness.json` and `out/deep_identity.json` are of 06:50 and 06:53, before the mend; I had
taken them for measurements of after. Both use `labels/thin` of the deep sets (the label between the
two instruments; the deep label on its picture). Both are run again once the registration has
ended (one process at a time); the outputs of before go to `out/before_fix/`.

## 08:01 Result R1 again, on the files as they are now (`03_registration.py`, `out/registration_table.md`)

All 18 sets measured again after the mend (the measurements of before: `out/before_fix/registration/`).
Hypothesis R1 holds as before; thinning moved no label by more than 0.02 px.

- Thin volume: rows +0.10 to +0.11 px and columns +0.10 to +0.11 (odd seeds) / -0.09 to -0.11 (even)
  for `all` and `thick`; +0.04 to +0.09 px for `large`, `thin` and the deep label.
- Picture plane: rows -0.06 to -0.13 px, columns the same with the sign turned in the even seeds.
- Flipped picture wins in 0 of 128 for every label of every set.
- Whole-pixel best not at "no move": the same nine acquisitions as before (thin volume `e6003_a2`,
  `e6013_a2`, `e6015_a2`, `e6030_a0`; picture plane `e6001_a1`, `e6013_a0`, `e6016_a0`, `e6019_a3`,
  `e6030_a1`), 0 to 4 pictures per label and set.
- Bands a pixel or more off: picture plane line labels 3.9 to 5.4 % of the bands in 22 to 36 pictures
  (trees only 7.6 % in 50), `all` none; thin volume 0.9 to 1.8 % in 2 to 9 pictures (trees only 2.6 %
  in 14), deep label 1.8 to 7.1 % in 22 to 55.
- New from the table: in the picture-plane sets the offset of single pictures varies by 0.22 to
  0.31 px in rows for `large`, `thick`, `thin` and the deep label, by 0.01 to 0.02 px for `all`; in the
  thin-volume sets by 0.02 to 0.08 px. The picture-plane labels follow the first of the two merged
  volumes, the picture is the mean of both.

## 08:02 Results L2 and R2 again on the changed labels (`05_fairness.py`, `07_deep_identity.py`)

The slip of 07:55 put right. Outputs of before: `out/before_fix/fairness.json`, `deep_identity.json`.

- L2: nothing changed but the deep lines between the instruments. They are still pixel-identical in
  all 75 acquisitions without a displaced scan line (this is also a check of the mend: both
  instruments' labels were thinned to the same lines); in the 53 others the Dice is 0.62 to 0.66
  (thicker lines before: 0.69 to 0.72).
- R2: the picture is brighter under its deep label than 3 px beside it by +0.92 to +1.09 sd (picture
  plane) and +0.37 to +0.60 sd (thin volume); on the superficial picture of the same name 0.00 to
  +0.04, on the next eye's deep picture 0.00; the own deep picture wins in 128 of 128, both ways, in
  all seven deep sets with a label.

## 08:05 Experiment: the baseline sets' lines, with a stored result (`16_baseline_lines.py`)

The comment in `label_rules.py` and my notes quoted "2 %" for the harness's baseline sets from a
measurement that had left no file. Measured again and stored (`out/baseline_lines.json`): of the line
labels of `kreitner2024` `thin` removes 2.2 % (1.7 to 2.7 over 20 files), of `null_curves` 2.5 % (1.9
to 3.0); `skeletonize` removes 0.00 % of both. The pilot's lines now: 2.4 to 2.8 % (superficial) and
5.0 to 5.4 % (deep) under `thin` in the first 12 files of four sets, 0.2 to 0.4 % under `skeletonize`
(the mirrored half: `skeletonize` is not the same from the right as from the left). So the mended
superficial lines stand where the baselines' stand; the dense deep rings keep more corner pixels.

## 08:10 Reading the colleague's account once more against my list of what it gets wrong

Before writing "does not hold" into the report I searched `sets.md` for each point. Three of my notes
were wrong and are withdrawn:

- "`labels/large` is not the same for every network": `sets.md` says the rule is the same and that
  units "adds a few". That is what I measured (units 2.4 % more label; growth a few pixels). Not a
  fault.
- "The colleague does not say that the trees-only deep labels are empty": it says so four times, and
  keeps the sets "as the floor of the deep test". I confirm the fact and differ in the verdict.
- "Motion displaces by more than the colleague says": no. The rule is 30 um times the motion strength
  per axis, the largest strength is 8.73, the largest component in the records is 262 um; my 351 um
  is the length of that displacement over both axes. The earlier entries of this log that say "up to
  351 um" mean the length.

What stands: the lines were not one pixel wide; not said were the identical noise-free pictures,
the dashes of `thin`, that the grown deep label fills its ring, how much of the thin-volume labels
lies on what the pictures show poorly, how many scan lines the motion displaces, and which real
pictures the presets and label constants rest on.

## 08:12 Hypotheses closed, and one reading made more careful

- R1 holds. R2 holds. F1 holds (with: empty labels in two sets, identical pictures in the thin-volume
  sets). L2 holds for eyes, seeds and the pilot's rules; the instruments bring their own policies for
  `all`, `thick`, `thin`. L1 does not hold for ROSE-1: presets on all 39 pictures, label constants on
  all 39 labels (and 55 Giarratano labels); it holds for OCTA-500 and for the pilot's own two rules.
  P1 does not hold for the picture-plane thick label, for both `thin` policies (dashes, too long) and
  for the deep ring (2.6 to 3.3 times the real length; the grown label fills the ring). P2 does not
  hold for the thin-volume instrument's `all` and deep labels. V1 holds between eyes; within an eye
  the picture-plane acquisitions are near copies and the thin-volume ones differ more than real
  scans do.
- P2, the reading. At 07:18 I wrote "about a fifth of `all` and a third to nearly a half of the deep
  label lies on picture that shows nothing". The measure does not carry that: a raised share of
  dark centre-line pixels is also what a label gives whose vessels are all there but faint. The
  report now gives both readings. First: a part u of the label on nothing, the rest shown as well
  as the real label, u = (share - real share) / (0.5 - real share): `all` 0.24 to 0.31, deep 0.33 to
  0.52 (my "fifth" for `all` was too low by this reading). Second: all of it faint: the centre line
  of `all` stands out by 0.26 to 0.39 sd against 0.59 real, the deep lines by 0.24 to 0.46 sd against
  0.97. The overlays show both kinds.

## 08:15 Verdicts (`pilot/check.md`, section 1)

- Fit for training: the nine superficial sets. Reservations per set in the report: thin volume, `all`
  on faint capillaries, 12 noise-free pictures, 19 with displaced copies; picture plane, thick or
  thin half as much again as the real label (its own policy).
- Can be trained, as a test of the pilot's ring rule only: the seven deep sets with a label. The
  picture-plane three lie on what their pictures show; the thin-volume four are the weaker ones
  (`growth_physics_dvc` the weakest). I went back and forth on calling the thin-volume four "not
  fit". What decided it: experiment Z1 (the zone is seen, so the place of the ring can be learned),
  the second reading above (their vessels are faint rather than shown to be absent), and that the
  remaining fault, a rule that suits one instrument's pictures better than the other's, is what the
  report says of the deep comparison as a whole. They are last in the order of training.
- Not fit: `trees_physics_dvc`, `trees_export_dvc` (empty labels in all 128 pictures).
- Not done, and why: no new deep rule (a design decision; and the networks of 31 of the 32 eyes are
  not kept); no change to a prototype's policy or sampler (the pilot compares them as they are);
  `sets.md` not edited (the colleague's account; the report lists which of its numbers the mend
  replaces).

## 08:16 Report written

`15_write_report.py` writes `pilot/check.md` from `check_template.md` and the tables of
`14_report_tables.py` (`out/report_tables.json`); no table is typed. Disk: the 18 sets 198.9 MB;
`pilot/check/` 45 MB; the two restricted sheets 2.6 MB; 14 GB free. Nothing was written under `eval/`,
into the designers' folders or into the repository; the only pictures that show ROSE-1 are the two
sheets under `restricted/_sheets/pilot/`.

## 08:18 Two last checks of my own statements

- The harness's code changed while I worked (`eval/code/simset.py` 06:25, `evaluate_simulated.py`
  06:27; someone else is checking the harness). My first run of its check may have straddled that;
  the run after the mend (07:25) was later than both. Run once more now (08:17) with the code as it
  stands: exit 0 for all 18 sets, the summary identical to the one of 07:25, and no file under `eval/`
  newer than the start of the run. The bytecode files that appeared under `eval/code/__pycache__` at
  06:53 are not mine: every run of mine with the harness's interpreter has `-I -B`, and they cover
  modules I never import.
- Correction to the entry of 07:30: the labels of the two trees-only deep sets were not "not
  touched". `11_fix_thin_lines.py` wrote their 256 empty files again, with the same bytes (their
  checksums before and after agree; only the time of the files changed). Files with other content
  than before: 2,048 labels and 18 `meta.json`, as said.
- Written outside `pilot/` by this check: the two sheets under `restricted/_sheets/pilot/`
  (`check_rose_svc.png`, `check_rose_dvc.png`) and nothing else. The repository is as it was
  (`git status` empty). Under `pilot/` outside `check/`: `code/label_rules.py`, the `labels/thin` and
  `meta.json` of the sets, and `check.md`.
- Correction to the entry of 07:30, its last point: `work/summary.json` holds no number of
  `labels/thin` and is not out of date; out of date are `work/fractions.json`, `work/fractions.md`,
  `work/report_rows.json`, the colleague's registration of the lines (`work/label_registration.json`)
  and the entry `fractions` of the records.

## 08:20 Final state

`pilot/check.md` written a last time (816 lines; after the entry of 08:16 it gained the note on the
harness's changed code, the exact list of the colleague's files that the mend leaves out of date, and
the note on the slab of OCTA-500 in the advice for the training runs). Verdicts as in the entry of
08:15: 9 superficial sets fit; 7 deep sets trainable as a test of the ring rule only, the four of the
thin-volume instrument the weaker; 2 trees-only deep sets not fit. Nothing is running; no process of
this check is left.
