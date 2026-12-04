# Running log: training sets of round 2 for the main test

Folder: `octa/round2/judging/sets/`. Every entry: the clock (date -u), what was thought, what was run, what came out.
Times are UTC of 3 December 2026.

## 12:33 Start. Reading

- Read: the coordinator's note of 09:40, the renderer's README and module (`render/octa_render.py`), the
  report of its maker (`part1_renderer.json`), the pilot's `sets.md`, `check.md`, `results.md` section 10,
  `verify.md` (verdict, sections 4 and 7), the protocol (sections 1 to 3, 5, 6), the harness's `simset.py`,
  `evaluate_simulated.py`, `datasets.py`, the pilot's `code/` (common, label_rules, 01, 02, 04, 06), the
  instrument specification section 6 (labels), the measuring code (`measures.py`, `realdata.py`) and the
  READMEs and build scripts of the four prototypes.
- Machine at 12:42: load average 3.3, five heavy processes of other work (a renderer experiment, two test
  runs, a panel, a timing run). 11 GB of disk free.

### What I found that the task text does not say, and what I decided

1. **96 pictures and "the last tenth are whole eyes" cannot both hold with four pictures per eye.** The
   harness takes the last `96 // 10 = 9` sorted names for the threshold; with four acquisitions per eye that
   is eyes 6323 and 6324 and ONE picture of eye 6322, whose other three would be trained on. Decision: the
   purpose that the task names (whole eyes in the validation part) is kept and the sets stay at 96 pictures:
   eye 6322 gets three acquisitions (a0 to a2) and eye 6324 five (a0 to a4). Every other eye has four. The
   validation part of every set is then exactly eyes 6323 and 6324 (9 pictures), the training part eyes 6301
   to 6322 (87 pictures). It is one parameter of `code/common.py` (`ACQUISITIONS_OF`).
2. **The pilot has no instrument-independent policy for `all`, `thick` and `thin`.** `label_rules.py` holds
   two rules (`large_vessels`, `deep_ring`) and two drawers. `all`, `thick` and the choice of vessels of `thin`
   were each instrument prototype's own policy and code (`sets.md` 3.1 to 3.3), and those two instruments are
   what this task replaces by the renderer. Decision, per label (the README gives it in full):
   - `large`, deep `thin`: the pilot's rules and drawers, imported from `pilot/code/label_rules.py` as they
     stand (the file is not copied; its sha256 goes into every record).
   - `all`: the pilot's policy was "the instrument's own". The renderer's own is `traced_superficial`; used
     as the renderer gives it.
   - `thick`, `thin`: the renderer has none. The picture-plane ("export") prototype's two policies are
     ported, because the renderer's chain and its visibility rule descend from that prototype and because
     both policies are stated on quantities of the network (kind, lumen, slab, length), so the port is exact
     for the choice of vessels. The line drawing is the pilot's `draw_lines` (after the mend of the check).
   - Slab of a segment: the renderer's (bed-coded depth of the middle of its axis against the device's cut at
     102 um), not the prototypes' layer models, because that is the slab the picture shows.
3. **The labels do not depend on the noise seed** (the renderer has no motion; lumen, centre lines and the
   visibility level are geometry and expectation). So one label per network and form, written once per
   acquisition; to be confirmed by a test on two seeds.
4. All four prototypes carry the same `grow.py` (one sha256), so one folder of grown eyes serves all four:
   `work/eyes/`, set as `grow.CACHE` before anything is built. Each prototype is run in a process of its own
   (their module names collide).

## 12:46 to 12:58 Code of the chain, first eye, checks

Written: `code/common.py`, `build_network.py`, `policies.py`, `forms.py`, `render_sets.py`, `tests.py`,
`run_queue.py`, `py.sh`.

- 12:49 `build_network.py units 6301`: 10.3 s (7.2 s of it growing the eye into `work/eyes`), 310 MB,
  189,963 segments, 10.5 MB. Nothing written beside the prototype (`grow.CACHE` pointed away).
- 12:50 `render_sets.py units 6301`: scene 37 s, the 8 renders 9 s, labels 2 s, 53 s in all, peak 687 MB.
  Label fractions of the form "loss": `all` 0.475, `large` 0.058, `thick` 0.232, thin lines 17.7 mm/mm2,
  thick or thin 0.298, deep grown 0.062. The pilot's `units_export_svc` had `large` 0.058, `thick` 0.240,
  lines 18.2 mm/mm2, thick or thin 0.309, deep grown 0.057: the ported policies mark what the pilot's marked.
  Looked at the first-look strip (`work/logs/first_look_units_6301.png`): pictures and labels in place.
- 12:51 `tests.py units 6301` (82 s): all hold. T1 the 44 label arrays of the renderer are the same for two
  noise seeds, both forms. T2 a scene that is handed the weights of "loss" beside a third form gives the
  renderer's own "loss" pixel for pixel (0 of 3 x 92,416 pixels differ; labels identical): a third form can be
  added by name. T3 every label of the sets within 0.05 px of its picture (requirement 0.2). T4 the same seed
  gives the same pictures. T5 in the form "all" every vessel is shown (99,230 pieces, 0 not shown).
- 12:53 H: the queue runs the other three designs for eye 6301. R: refuted at once: every build failed with
  "ImportError: cannot import name Queue" from pyarrow. Cause: my script was named `queue.py` and the code
  folder is on the import path of the builds, so it hid the standard module `queue`. Renamed to
  `run_queue.py`; the three failure records removed. No file of a set was touched by the failed builds.
- 12:53 to 12:58 queue for eye 6301: sprouts 10 + 46 s, lobules 10 + 56 s, fitted 6 + 54 s; it waited 60 s
  once for the load (4.6). `all`, form "loss": sprouts 0.554, lobules 0.491, fitted 0.560.
- 12:58 the whole queue started in the background (92 jobs left, about a minute each, one process at a time).

## 13:22 TAKEN OVER after the restart of the session (a new colleague writes from here on)

The session was restarted at about 13:17; the colleague who wrote everything above was cut after 44 minutes.
I take over from the state on disk; nothing above is mine and nothing of it is assumed to be right before
it is checked.

State found at 13:22 (ps, the files and their times, work/logs/queue.log, work/records):
- No job of this task is running. Three processes of other work run (octa/continuity/model: batch2.sh,
  batch3b.sh, one run_models.py on one core); load average 1.1.
- The queue rendered eyes 6301, 6302 and 6303 for all four designs, both forms (24 render records; the
  last "done" line: fitted 6303 at 13:16:57). It then built units 6304 (record 13:18:08, network files
  13:18:08, eye6304.pkl 13:18:06) and was stopped with the session before or while rendering it: there is
  no picture of eye 6304 in any set.
- Files written 13:15 to 13:18, which may have been cut: work/eyes/eye6304.pkl, work/networks/units/e6304*,
  net_units_6304.json, the kept arrays, records and set files of lobules 6303 (13:15:11) and fitted 6303
  (13:16:56), work/large2/sim_units_loss.npz and sim_sprouts_loss.npz (13:15:50, 13:15:58).
- Not in the log above but on disk (13:00 to 13:15): label_measures.py, measure_labels.py,
  measure_pictures.py, apparent.py, large2_measure.py, alone.sh; work/real_labels.json (13:01),
  work/real_pictures.json (13:06), work/large2/real_pieces.npz (13:13). No sheet, no README, no meta.json of
  any set, no set of the second rule.

Plan: read the code and the documents it rests on; make eye 6304 again from nothing (eye, network, record);
verify the files of lobules 6303 and fitted 6303 by rendering them again and comparing; then the queue.

## 13:23 to 13:30 What was cut, what was kept, the queue started again

- The cut was at 13:18:43: `r2_units_all_svc/labels/all/e6304_a0.png.tmp` (0 bytes) is the file that was being
  written. The render of units 6304 had written 10 files of acquisition 0 before it. All 17 files of eye 6304
  (the 10, the temporary one, the network's four, its record, the grown eye) were removed
  (`work/logs/removed_after_restart.txt` lists them); the eye is made again from nothing by the queue.
- H: the files of eyes 6301 to 6303 are whole. R: holds. `code/integrity.py` (new): all 864 PNG files of the 24
  set folders decode to the last pixel (PNG carries checksums), 304 x 304, 8-bit grey, labels 0 and 255 only;
  every one of the 24 render records has its 36 files, no picture is without a record, no temporary file left
  (`work/logs/integrity.json`).
- H: the two eyes written inside the window 13:15 to 13:18 (lobules 6303, 13:15:11; fitted 6303, 13:16:56) are
  what the code gives. R: holds, bit for bit. `code/verify_eye.py` (new) builds the network again from the
  recipe of its record and renders it again with the writers of render_sets.py replaced by comparers:
  the network built again has the checksum of the first build (lobules 134,287 segments, fitted 176,105);
  72 of 72 pictures and labels, 32 of 32 kept arrays and the fractions and grey statistics of both render
  records are identical (`work/logs/verify_lobules_6303.json`, `verify_fitted_6303.json`). This also shows
  what a later form relies on: a deleted network is built again exactly, and a seed renders the same again.
- 13:29:50 the queue started again (run_queue.py, as the colleague wrote it; 84 of 96 jobs left). Nothing of
  the colleague's code was changed.
- Not yet checked, to be checked before use: work/real_labels.json, work/real_pictures.json,
  work/large2/real_pieces.npz (13:01 to 13:13, before the window); work/large2/sim_*_loss.npz (13:15, inside
  the window, and made when only three eyes existed: to be made again in any case).

## 13:31 to 13:45 Second rule of the large-vessel label: what the graders of OCTA-500 went by

Read first: the colleague's `apparent.py` and `large2_measure.py` (not in the log above; written 13:09 to
13:10) and the output they had left, `work/large2/real_pieces.npz` (13:13). The estimator: grey profiles
across a path, aligned, averaged over about 8 pixels of path, then the measuring judge's
`line_profile_measures` (width at half height between the ridge and the lowest point beside it; the grey
on the ridge). I rewrote `large2_measure.py` (same measurements; per eye also mean, SD, median, the grey of a
typical thin ridge; the simulated side also along the skeleton of a label) and ran `real` again myself
(13:39 to 13:41, 157 s, the queue paused for it): 140 eyes (10301 to 10440, asserted in the code), 37,895
pieces of label skeleton, 103,994 pieces of centre lines that the pictures show; widths, marks and strokes are
identical with the colleague's file (kept as `real_pieces_first_colleague.npz`).

- H (the task's): how far down the tree the graders went can be read from the apparent width of the vessels
  they marked. R: only weakly. Of the centre lines that a picture shows, the graders marked 6 % of the length
  that looks 15 to 20 um wide, 23 % (20 to 25), 47 % (25 to 30), 69 % (30 to 35), 80 % (35 to 40), 85 %
  (40 to 50): no cut, a slope over 20 um. As a predictor of "marked" the apparent width has an area under the
  curve of 0.83; the best single cut (27.5 um) puts 22 % of the length on the wrong side.
- H: the graders went by how bright a vessel is. R: holds. The grey on the ridge over the plateau V of the
  wide vessels of the same picture predicts "marked" with an area under the curve of 0.969 (0.976 as grey
  minus the picture's mean over its SD; 0.975 between the typical thin ridge and V). Marked share by grey / V:
  0.3 % below 0.5; 1 % (0.5 to 0.6); 7 % (0.6 to 0.7); 27 % (0.70 to 0.75); 54 % (0.75 to 0.80); 82 % (0.80 to
  0.85); 95 % (0.85 to 0.90); 99 % and more above. Within a class of grey the width adds little (grey 0.7 to
  0.8: 21 % marked at 15 to 20 um, 61 % at 35 to 40 um; below 0.7: 2 to 8 % at every width; above 0.9: 89 to
  100 %).
- The cut, three ways: logistic fit, half marked at grey / V = 0.762 (from a quarter to three quarters within
  0.091); the cut with the fewest pieces on the wrong side 0.766 (7.6 % of the length wrong); the cut that
  leaves as much length above it as the graders marked 0.748. Per eye the last has a median of 0.752
  (quartiles 0.722 and 0.770, range 0.61 to 0.85). As grey minus mean over SD: 1.61, 1.63, 1.55.
- The stroke: across a piece of their skeleton the graders' stroke is 0.83 of the apparent width of the vessel
  under it (median of the ratio; quartiles 0.68 and 0.94), or, as a straight line, 1.004 x the apparent width
  in pixels minus 0.57 px. By class of apparent width: 1.4 px (15 to 20 um), 1.75 (20 to 25), 2.1 (25 to 30),
  2.9 (30 to 35), 3.1 (35 to 40), 3.8 (40 to 50), 5.1 (50 to 60), 6.7 (60 to 80).
- So the rule will read: a vessel is in the label where the picture shows its ridge at grey / V of 0.76 or
  more, and it is drawn as wide as the picture shows it less the graders' margin. Both numbers from eyes 10301
  to 10440 and nothing else.
- First look at the simulated side (the colleague's file of 13:15, three eyes only, to be made again with
  all 24): on the stored inner pictures the grey on the ridge of an artery or vein rises steadily with its
  lumen (0.65 of V at 9 to 11 um, 0.71 at 13 to 15, 0.75 at 15 to 17, 0.81 at 17 to 19.8, 0.85 at 19.8 to 23,
  0.95 at 27 to 32), while its apparent width does not (25 to 27 um for every lumen from 9 to 23 um). So the
  picture tells a 10 um twig from a 20 um vessel by its grey, as the graders do, and not by its width; and
  the graders' cut of 0.76 lies near a lumen of 16 um, below the pilot's 19.8 um.

## 13:45 to 14:15 The reading of "as bright", the rule on training pictures, tools for the end

- H: the graders' cut is best read against the plateau V of the wide vessels of a picture (0.76 V; entry
  above). R: refuted by the eyes themselves. From eye to eye the cut (in grey levels; the cut that leaves as
  much length above it as the graders marked) follows the mean of the picture (correlation 0.65), its SD (0.54)
  and the grey of its typical thin ridge (0.78), not the plateau (-0.30); the plateau of these pictures sits at
  the top of their scale (median 238 of 255; 1 % of the pixels at 255). The spread of the cut between the 140
  eyes, in units of the band from a quarter to three quarters marked: 0.47 as grey / V, 0.38 as grey, 0.30
  between thin ridge and V, 0.29 as SDs of the picture above its mean, 0.24 as SDs above the thin ridge. Area
  under the curve: 0.969 (grey / V), 0.976 (SDs above the mean). So the look is read as the harness hands a
  picture to a network: (grey on the ridge - mean of the picture) / SD of the picture. Half marked at 1.606.
- Why it matters: on seven rendered eyes of units (inner, loss) the ridge of an artery or vein reaches 0.76 V
  at a lumen of about 16 um, but 1.61 SDs at about 19 um (the rendered pictures have a larger SD against their
  plateau: V lies 2.4 SDs above the mean, in the real pictures 2.7). The reading decides whether the second
  rule cuts 3 um below the pilot's 19.8 um or at it. `large2_rule.py calibrate` will report all readings.
- `large2_rule.py numbers` (-> `work/large2/rule.json`): Z_STAR 1.61; stroke = apparent width - 0.51 px (median
  of the difference; misses a single stroke by 0.69 px rms; 0.83 x the apparent width by 0.71 px; the pilot's
  one width of 2.3 px by 1.17 px).
- `large2_rule.py try-real` (13:49 and 13:53, 2 min each, queue paused): the rule on the 140 training
  pictures alone marks 0.0575 of a picture (graders 0.0657), skeleton 2.09 mm/mm2 (2.81), stroke by area over
  skeleton 2.80 px (2.37); Dice with the graders 0.753 (sd 0.031), precision 0.81, recall 0.71.
  H: the shortfall in length is the cut. R: mostly not. With the graders' OWN choice of pieces, drawn by the
  rule's stroke, the same machinery gives 0.0601, 2.22 mm/mm2, 2.75 px and a Dice of 0.790: finding centre
  lines piece by piece and drawing clean strokes loses a fifth of the skeleton (gaps at branch points and
  crossings) and reads wider by area over skeleton (a hand-drawn mask has a ragged, longer skeleton). The cut
  costs 0.04 of Dice and 6 % of length on top. Sheet `sheets/large2_on_octa500_training.png` looked at (by me,
  an AI model: weak evidence): the rule marks the vessels that the graders marked, stops earlier on their dim
  last stretches, breaks at crossings, adds short bright bits of capillary knots.
- `measure_pictures.py real` run again by me with added measures (14:10, 134 s): all 304 quantities of the
  colleague's file of 13:06 come out identical; `work/real_labels.json` (13:01) agrees with the table of the
  independent check of the pilot (pilot/check.md, 4.1) in every number that both hold.
- Written, tried on the partly filled sets: `finish_sets.py` (meta.json), `check_sets.sh` (the harness's check,
  as the pilot ran it), `registration.py` (tried on two sets: 0 faults; deep label +0.02/-0.03 px in columns
  for odd/even seeds, so mirrored with its picture), `sheets.py`, `tables.py` and `README_template.md` (every
  number of the README is filled in from the measurement files), `integrity.py`, `verify_eye.py`.
- Nothing was written into a designer's folder, the renderer's, the pilot's, the harness's code or the
  measuring code (no file there is newer than 12:33; my runs use -B).
- Queue at 14:13: 45 of 96 jobs done; it waits whenever the load average is above 4 (other work runs a model
  experiment on one core).

## 14:15 to 14:24 How the second rule is carried to a network

- H: the lumen from which the rendered pictures show an artery or vein at the graders' half point (the lumen
  class whose pieces reach 1.61 SD in half of the cases) is the cut of the label. R: replaced by a better
  reading. That lumen (18.7 um on the first seven units eyes, 19.4 on fourteen) answers "how bright is a vessel
  of this lumen", but the graders' number is of another kind: of all pieces of centre lines that a picture
  shows, the grey at which half are marked. Because a picture holds far more thin vessels than wide ones, a
  label that cuts at one lumen has its half point above the grey of that lumen. So the label is read back from
  the rendered pictures by the very analysis that was applied to the graders' label (pieces of every centre
  line that the stored picture shows; marked when half of the pixels lie on, or within a pixel of, a lumen of
  the cut or more, as "marked" on the real side has the label grown by a pixel; logistic fit on the grey in
  SDs), and the cut is the lumen whose label has its half point at 1.61 SD. One measurement on both sides.
- Tried on the 14 units eyes at hand (inner, loss): cut 18.7 um (SD 0.4 um when the pictures are drawn again
  with replacement; the graders' half point, 1.606 with an SD of 0.009 over the 140 eyes drawn again, adds
  0.1 um). The pilot's cut of 19.8 um reads back at 1.69 SD: a fifth of the graders' band (0.38 SD) above
  their half point. Without the tolerance of a pixel 18.2 um; as the cut that leaves as much length above it as
  is marked 18.2; against the plateau V 15.8; between thin ridges and V 17.1.
- Marked length: the graders marked 1,785 px of centre line per picture; a label from 18.7 um marks about
  2,060 px per rendered picture, the pilot's cut about 1,800. The rendered pictures hold more vessel at the
  graders' look than the real ones.
- A fault of mine: two of these analyses (30 s of CPU each) were run beside the queue instead of through
  `alone.sh`; the load went to 4.8 and the queue waited. From here on everything above a few seconds goes
  through `alone.sh`.

## 14:24 to 14:40 Trials of the closing steps on the eyes at hand (queue at 59 of 96)

Each through `alone.sh` (the queue paused for the seconds it takes), on partly filled sets; every trial output
was removed or will be written over by the closing run (`code/after_queue.sh a`, then `b`).
- The harness's own check on temporary copies of two sets with the `meta.json` of `finish_sets.py`: exit 0; a
  superficial set satisfies all five policies with the two slab warnings (hence `--tests`). The harness made
  its five empty folders under `work/harness_root`; nothing under `octa/eval` was touched.
- `visibility.py` (the measure of the check of the pilot, its three functions copied unchanged): on the real
  training pairs it gives the check's own table to the digit (all 0.144, worst 0.19, contrast 0.59; large
  0.001; thick 0.011; thin 0.126, off thick 0.259; deep 0.074, contrast 0.97), so the copy is the measure.
  First sets (units, 14 eyes): `all` 0.146 (loss) and 0.121 (all), contrast 0.57 and 0.56; deep lines 0.074 and
  0.078, contrast 0.78 and 0.72; inner `large` 0.000, contrast 1.74 (real 1.74).
- The second rule on three eyes of units with the cut of the 14 eyes (18.7 um): label fraction 0.077 against
  0.061 by the pilot's rule on the same eyes; 2.91 against 2.60 mm/mm2; mean stroke 2.64 px; Dice of the two
  labels 0.88. The rule in its picture form on the stored pictures marks 0.078 of a picture and overlaps the
  second label with a Dice of 0.74 (the pilot's label: 0.68). Sheet looked at: the second label is the pilot's
  with the vessels carried a little further and the trunks drawn wider.
- `measure_pictures.py sets` on units, both forms (15 eyes): the tables work. First reading, to be confirmed
  on 24 eyes and four designs: against OCTA-500 the form "loss" of the inner slab is within one SD in median
  grey, density and skeleton, the form "all" is brighter and fuller; against ROSE-1 the superficial and deep
  slab of "loss" hold the real density and skeleton (the renderer was fitted there) with a darker median;
  against Giarratano's regions "loss" is far too dark and sparse (density 0.32 against 0.48) and "all" the
  nearer form. In every slab the pictures use 84 grey levels (real 134 to 252) and hold more thin-ridge
  length than the real ones (8 to 10 against 5.6 to 7.5 mm/mm2).
- Found on the way: the OCTA-500 pictures all have 1.04 % of their pixels at 255 (quartiles 1.02 to 1.05 %):
  their makers stretched each picture to its 99th percentile. A stretch does not change a grey in SDs of the
  picture; the clipping of the top 1 % does, slightly, far above the graders' cut.
- Flags of distance in `tables.py`: where the real pictures do not vary in a quantity (SD under 2 % of the
  median) no distance in SDs is given; such a cell is flagged when it is more than 5 % away.

## 14:36 to 14:41 The estimators tested on known input; a fault of mine in the picture form of the rule

- H: `apparent.apparent` (the colleague's estimator that the second rule rests on) returns the width and the
  grey of a ridge. R: holds within limits. Synthetic Gaussian ridges on a flat ground (15, 20, 30, 45 um wide;
  with and without noise of 12 grey levels): along rows and along the diagonal the width comes back within
  1 um (15 um reads 14.1 and 15.4) and the grey exactly; at 30 degrees, where the pixel path is a staircase,
  a ridge of 15 or 20 um reads 2 um too wide and 6 to 9 % too dim (30 um: +1.5 um, -3 %). With noise +1 to
  +3 um. The same on real and rendered pictures, whose vessels run in all directions; no number of the rule
  is a difference between directions.
- H (mine, 13:53): the rule's strokes read wider than the graders' by area over skeleton because a hand-drawn
  mask has a ragged skeleton. R: wrong in its main part. A stroke of known width drawn by my `draw_path`
  round a slanted pixel path came out 0.4 px too wide (2.3 px drawn: 2.75 px across its skeleton, area 15 %
  above width x length): the band was drawn round the staircase of the path, not round its course. Mended:
  the path is smoothed over five pixels before it is drawn (`smooth_path`). Tested on straight strokes of five
  widths at four slopes beside the pilot's `draw_strokes`: both give the asked width in area per length on
  slanted lines (2.3 px: 2.25 to 2.42) and the same pixel quantisation on lines along the grid.
  The fault was in the picture form of the rule only (`try-real`, `try-sim`, the sheets); no label of a set is
  drawn by `draw_path`.
- `try-real` again (14:38, 118 s): the rule on the 140 training pictures marks 0.0548 (graders 0.0657),
  skeleton 2.07 mm/mm2 (2.81), stroke 2.69 px by area over skeleton (2.37), shares of the skeleton 1-2 / 3-4 /
  5+ px wide 0.66 / 0.30 / 0.04 (0.71 / 0.26 / 0.03); Dice 0.754 (sd 0.030), precision 0.83, recall 0.69. The
  graders' own pieces drawn by the rule's stroke: 0.0573, 2.20 mm/mm2, 2.64 px, Dice 0.793. So with correct
  strokes the marks are still fewer and on average wider than the graders': what this machinery does not find
  (branch points, crossings, short pieces, the dim last stretches) is the thin part of their label.

## 14:41 to 15:16 Waiting for the queue; the machine is loaded

- The load average has stayed at or above 4 since about 14:20 (other work: a model experiment, a package
  build that runs mutation tests, a verification's measurements). The queue waits before every build and every
  render, as the rule of the machine asks; one job took 510 s of waiting (units 6319). 73 of 96 jobs at 15:13;
  eye 6318 was complete at 15:03.
- 15:14: the queue was stopped by hand while it was waiting between two jobs (no build or render running, no
  temporary file, no network on disk), because its background command would have reached its two-hour limit at
  15:30 in the middle of a job; started again at 15:15 with a fresh limit. One change: while it waits it looks
  at the load every 10 s instead of every 30 s (`common.wait_for_load`); the limit of 4 is unchanged.
- Meanwhile, without a process of mine beside the queue: `README_template.md` and the hand-written parts under
  `code/README_parts/` drafted (their numbers are placeholders that `tables.py` fills), `after_queue.sh`
  written (the closing steps in two parts), `tables.py` extended (flags of distance, single values for
  sentences, the list of builds `builds.csv`, the summary of the sets).
- The logistic fit of `large2_rule.py` now stops when it has converged; on synthetic data with a half point of
  1.6 and a band of 0.374 it returns 1.597 and 0.367.

## 15:16 to 15:50 The queue ends; what the rendered pictures show; the cut of the second rule

- 15:46:33 "queue: end of the list": 96 of 96 jobs, 192 render records, 96 build records, no failure record, no
  network left on disk, 96 pictures in each of the 24 sets. Eyes 6319 to 6324 took 32 minutes after the
  restart of the queue (the load fell to 3 at about 15:38).
- `after_queue.sh a` (15:46 to 15:49):
  - `integrity.py`: 24 sets, 6,912 PNG files decoded, 192 render records with their files, 0 faults.
  - `large2_measure.py sim units loss`, `sim sprouts loss` (60 s each): 24 eyes each; 22,132 and 21,211 pieces
    of centre lines that the stored inner pictures show; 17,476 and 17,295 pieces of true centre lines of
    arteries and veins of 9 um and more.
  - `large2_rule.py calibrate` on the 48 pictures: the label that holds the arteries and veins from 18.24 um has
    its half point at 1.611 SD (band 0.329 SD; the graders 1.606 and 0.381). SD of the cut when the 48
    pictures are drawn again with replacement 0.15 um; the SD of the graders' half point adds 0.12 um. Each
    design by itself: units 18.5 um, sprouts 18.2 um. The pilot's cut of 19.8 um has its half point at
    1.73 SD.
  - Other readings: the cut that leaves as much length above it as is marked 18.1 um; without the tolerance
    of a pixel 18.1; the lumen class whose pieces reach 1.61 SD in half of the cases 18.9; against the
    plateau V 16.2; between thin ridges and V 17.4.
  - Marked length of centre lines per picture: graders 1,785 px; from 18.24 um 2,156 px (1.21 times); from
    19.8 um 1,856 px (1.04 times). Marked share of the length of centre lines: 0.317, 0.311, 0.268.
  - What a lumen looks like: grey on the ridge 0.85 SD above the mean at 9 to 10 um, 1.31 at 15 to 16, 1.61 at
    19 to 20, 2.04 at 24 to 27, 2.51 at 40 to 60; apparent width 25 to 27 um for every lumen up to 22 um, 29 um
    at 24 to 27, 36 at 32 to 40, 46 at 40 to 60; fitted sqrt(18.89^2 + (0.904 d)^2) from 15 um on (residual
    0.77 um rms). The renderer's noise-free signal reads 0.73 (9 to 10 um) to 0.995 (40 to 60 um) on the same
    lines and 29 to 51 um of width: flatter in grey and 4 to 6 um wider than the pictures show, which is why
    it was not used for the cut.
- D_STAR is set to 18.2 um. `after_queue.sh b` started at 15:50.

## 15:50 to 16:07 The closing steps (`after_queue.sh b`, one process after the other; log `work/logs/after_queue.log`)

Before the numbers came, what I expected: (a) the second label would cover about what the graders' labels
cover, since its cut was set where the graders stopped; (b) the labels of the four designs would stand on
their pictures alike, since the rules are the same. Both were wrong.

- 15:49:29 `large2_rule.py sets`: `r2_units_loss_inner_large2` fraction 0.0819 (the pilot's rule on the same
  eyes 0.0613), 3.12 mm/mm2 of vessel (2.63 above the pilot's cut), stroke 2.61 px (mean by length), Dice with
  the pilot's label 0.851, no capillary piece, 0.986 of its skeleton on the renderer's `visible_all`;
  `r2_sprouts_loss_inner_large2` 0.0838 (0.0617), 3.21 (2.65), 2.59 px, 0.842, none, 0.987.
  **(a) is refuted: the graders' labels cover 0.0657.** The label holds a quarter more.
- 15:50:45 `try-sim`: the rule in its picture form on the stored pictures marks 0.0729 (units) and 0.0736
  (sprouts); Dice with the label 0.739 and 0.745 (precision 0.78 / 0.80, recall 0.71 / 0.70), with the pilot's
  label 0.696 and 0.705.
- 15:51:26 `measure_labels.py sets` (59 s), 15:52:25 `finish_sets.py` (`meta.json` of 26 sets).
- 15:52:25 to 15:53:20 `check_sets.sh`: **26 of 26 sets exit 0** by `evaluate_simulated.py --check-only`.
- 15:53:20 to 15:55:49 `registration.py`: 26 sets, 4,800 labels on their pictures, 0 faults; no label fails
  the pilot's whole-pixel test; no label fits the flipped picture or the next eye's picture as well as its
  own; the largest shift of a single label by correlation 0.08 px. The line labels lie 0.01 to 0.04 px off
  in rows (same side for odd and even seeds) and 0.01 to 0.03 px off in columns (opposite sides for odd and
  even seeds, in all 16 line labels): the mirror, seen in the files.
- 15:55:49 `integrity.py`: 26 sets, 7,296 PNG files, 0 faults.
- 15:55:58 `visibility.py real` (the pilot's measure, on the training parts: 0.144, 0.001, 0.011, 0.126, 0.259,
  0.074 as in pilot/check.md), 15:56:14 `visibility.py sets`. **(b) is refuted for `all`:** share of the centre
  line at which the picture is not above its surroundings: units 0.146 (loss) / 0.119 (all), lobules 0.148 /
  0.113, sprouts 0.212 / 0.185, fitted 0.201 / 0.165 (Giarratano's tracings 0.144; over 0.20 in 17 and 12 of
  the 24 "loss" pictures of sprouts and fitted). The same two designs have 33 to 35 mm/mm2 of label skeleton
  against 26.1 in the tracings. Deep lines 0.063 to 0.097 (real 0.074); large-vessel labels 0.000 to 0.001.
- 15:58:04 to 16:06:05 `measure_pictures.py sets` (481 s, 24 sets), then the three sheets and `tables.py`.

Labels beside the real training labels (means of 96 pictures; all in `work/tables.json`):
`all` fraction 0.449 to 0.537 (real 0.434), skeleton 27.0 to 35.2 mm/mm2 (26.1), stroke 1.53 to 1.69 px
(1.69); `large` 0.061 to 0.062 (0.066), 2.72 to 2.74 mm/mm2 (2.81), 2.26 to 2.27 px (2.37); second rule 0.082
to 0.084, 3.22 to 3.28, 2.57 to 2.58; `thick` 0.21 to 0.25 (0.157), 7.2 to 8.5 mm/mm2 (6.2), 2.95 to 3.08 px
(2.57); `thin` lines 16.6 to 18.2 mm/mm2 (10.0); thick or thin 0.276 to 0.314 (0.198); deep lines 2.7 to
3.5 mm/mm2 (1.1), grown by a pixel 0.063 to 0.077 (0.036).

Why the second label holds more than the graders' (measured, section 4.5 of the README): at the graders'
half point the rendered pictures hold 1.21 times the marked length of centre lines per picture (2,156 px
against 1,785), and under the label a vessel looks 31 to 32 um wide where it looks 29 um under the graders'
label, so strokes drawn to the look are wider (2.57 against 2.37 px by area over skeleton).

Pictures against the real training pictures: 279 flags (2 real SDs or more) over 40 comparisons of a set with
a real set; the tables and the list are sections 6.1 to 6.5 of the README. The plain points: "loss" is far too
dark and sparse for Giarratano's regions in every design (median grey 37 to 44 against 64; density 0.32 to
0.34 against 0.48); "all" is too full for ROSE-1 in every design (superficial skeleton 20.5 to 27.0 against
14.1 mm/mm2); the slab of both lacks the clipped top of OCTA-500 (plateau 209 to 212 against 238) and shows
thin ridges 21.8 to 23.5 um wide against 20.4; every picture has 84 grey levels (real 134 to 252) and more
length of thin ridges than the real ones; "loss" superficial and deep have about half as much again of
15 to 30 um ridges that are as bright as marked large vessels (2.8 to 2.9 against 2.0; 2.3 to 2.5 against 1.6
mm/mm2).

## 16:07 to 16:26 Sheets looked at; other cuts; an eye grown again; the README

- The three sheets were looked at by me, an AI model, and by nobody else: weak evidence, and no number rests
  on it. `sheets/sets_e6301_a0.png`: every label lies on vessels of its picture; the four designs show the
  same trees; `all` of sprouts leaves wedge-shaped gaps; the deep label is a filled band round the zone in
  every row. `sheets/large2_on_octa500_training.png`: the rule on the picture marks the vessels that the
  graders marked, stops earlier on their dim ends, breaks at crossings and adds short bright bits.
  `sheets/large2_on_rendered.png`: the second label is the pilot's label with the next twigs added and wider
  strokes on wide vessels.
- 16:10:58 to 16:20:06 `code/large2_cuts.py` (new; one process, started at a load of 2.6): for cuts from 17
  to 23 um what a label of the second rule's kind would mark. It stops if the rule's own cut and the pilot's
  do not give the numbers of `calibrate`, or if the stored sets do not come out again at 18.2 um (they do:
  0.0819, 0.0838). The graders' marked length of centre lines is reached from 20.4 um (half point 1.76 SD);
  the graders' fraction of the picture, with the strokes of the second rule, from 21.2 um (1.82 SD). At the
  pilot's cut of 19.8 um the strokes by the look give 0.072 where the pilot's 2.3 px give 0.061. No set was
  made from these: the rule keeps the graders' cut, and the README says what that costs.
- 16:20:56 to 16:21:54 `verify_eye.py sprouts 6305`, with the grown eye taken out of the cache first: the eye
  grew again as the same file, byte for byte (`cmp`); the network has the same 131,071 segments and the
  checksum of its record; 72 pictures and labels, 32 kept arrays and 2 records compared, 0 differ. So a set can
  be made again from code and records alone on this machine. The copy of the first eye file was deleted
  after the comparison. With the two eyes of 13:45 that is 216 pictures and labels compared, 0 differ.
- 16:22 `integrity.py` once more: 26 sets, 7,296 files, 0 faults. No file of a set is newer than 15:53:30, so
  the harness's check and the registration check are of the files as they stand.
- Others' folders at the end: no file newer than 12:33 in the four prototypes, the pilot, `eval/code`, the
  measuring code, `restricted/` or the engine pin. In `round2/judging/render/` a colleague has been working
  since 15:07 (`update/`, his `LOG.md`): a second version of the renderer with further forms. Not mine, not
  verified. `octa_render.py` itself has the checksum that every `meta.json` records (0733...0b51).
- The grown eyes (251 MB) are kept: a further form builds every network again from them, and a node table
  is not the same to the last digit on every processor, so the cache is what makes a third form the same eyes
  wherever it is rendered.
- README.md written by `code/tables.py readme` from `code/README_template.md` and `code/README_parts/`; the
  run stops on a name it does not know and on a part left unwritten.
- Not done: no training was run. Nothing was written outside `round2/judging/sets/`.
