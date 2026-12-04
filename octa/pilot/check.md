# Check of the 18 pilot training sets, before training

Made on 3 December 2026 (06:17 to 08:18 UTC) by a second person, on the sets under `pilot/sets/` that
`pilot/sets.md` describes. Scripts: `pilot/check/` (section 12 lists them); their outputs:
`pilot/check/out/`; sheets: `pilot/check/sheets/`; the trail of the work, with every experiment and
hypothesis and what came of it: `pilot/check/log.md`. Every number below was measured on this machine
by those scripts from the stored files; the colleague's summary was used for orientation only. Real
labels and pictures were read through the harness's loaders, the TRAINING parts only (Giarratano files
1-21, ROSE-1 train folder 01-25, OCTA-500 eyes 10301-10440); no validation or test part was opened.
The tables are written from the measurements by `check/14_report_tables.py`, not typed.

In the names of the sets `physics` is the thin-volume instrument and `export` the picture-plane
instrument; `svc` is the superficial slab and `dvc` the deep complex; `trees` is ablation a (trees
only) and `meshnotwigs` ablation b (mesh on trees without twigs under 12 um).

## In short

1. Format, registration and fairness hold. All 18 folders pass the harness's check and are what they
   say; every label lies on its picture to 0.13 px or better and was mirrored with it; every set is
   made from the same 32 eyes and the same 128 acquisitions. Where I measured the colleague's numbers
   again, they hold.
2. One fault of the pilot's own code was mended, and the sets were changed for it: the lines of
   `labels/thin` were not one pixel wide. They are thinned now, in 2,048 files of 16 sets (9 to 19 %
   of the line pixels of a set with capillaries went); `meta.json` of all 18 sets says so (section 2).
   Nothing had been trained on the sets before.
3. Verdicts (section 1). The 9 superficial sets are fit for training. The 7 deep sets that have a
   label can be trained, but only as a test of the pilot's ring rule: what they will score is whether
   a network finds the ring round the avascular zone, not how good a capillary design or an
   instrument is; the four of the thin-volume instrument are the weaker ones. The 2 trees-only deep
   sets are not fit: their labels are empty.
4. Three things decide how the rows are to be read, whatever the training gives:
   - The two instruments come with different label policies for `all`, `thick` and `thin` (their own).
     A difference between the instruments on Giarratano and ROSE-1 superficial is a difference of
     picture AND label. Only `labels/large` (OCTA-500) is one rule for both.
   - The labels of the thin-volume instrument mark more than its pictures show. On 0.23 to 0.25 of the
     centre line of `all` (real 0.14) and on 0.22 to 0.29 of the deep label (real 0.07) the picture
     is not brighter than its surroundings. Read as "a part of the label lies on nothing", that is a
     quarter to a third of `all` and a third to a half of the deep label; read as "all of it lies on
     faint vessels", its lines stand out from their surroundings half as far as real ones do, or less
     (section 4.2).
   - Both instruments' AngioVue presets were fitted on all 39 ROSE-1 pictures of each slab, the nine
     test pictures of the harness among them, and the prototypes' own label policies took their
     constants from all 39 ROSE-1 labels (thin volume: also all 55 Giarratano labels). "No real test
     image was used" does not hold for the ROSE-1 tests; it holds for OCTA-500 (section 5).

## 1. Verdict per set

"Fit" means: the folder can be given to the harness as it is, and its rows can be read for the
pilot's question with the reservations named. The third column is what to pass with `--tests`
(without it a superficial folder is also trained for ROSE-1 deep, from the wrong slab).

| set | verdict | `--tests` | why, and what to keep in mind when its rows are read |
|---|---|---|---|
| `mesh_physics_svc` | fit | giarratano,rose1_svc,octa500_3m | Labels lie on their pictures (0.04 to 0.11 px). Thick or thin 0.202 (real 0.198); `large` 0.057 (0.066); `all` 0.551 (0.434), drawn 2.1 px wide (rater 1.7). On 0.24 of the centre line of `all` the picture is not brighter than its surroundings (real 0.14): the label marks capillaries that the picture shows faintly or not at all. 12 of the 128 pictures are noise-free renderings (three pairs of them are identical files); 19 show displaced copies of vessels that no label follows. |
| `units_physics_svc` | fit | the same | As above (thick or thin 0.207; `all` 0.542; 0.23 of its centre line). Capillaries are open twigs, not a net; `large` holds 2.4 % more than in the other designs. |
| `growth_physics_svc` | fit | the same | As above (thick or thin 0.176; `all` 0.547). The faintest capillaries of the three designs: 0.25 of the centre line of `all` is not brighter than its surroundings. |
| `meshnotwigs_physics_svc` | fit, as ablation b | the same | As `mesh_physics_svc` (thick or thin 0.197; `all` 0.547; 0.23). Its capillary net is another net than mesh's (Dice of the two `all` labels 0.82), of the same kind: a difference to mesh smaller than the spread between seeds says nothing. |
| `trees_physics_svc` | fit, as ablation a | the same | Trees alone; label and picture agree (0.003 of the centre line of `all`). `all` 0.161, thick or thin 0.131, lines 6.3 mm/mm2: it has never seen a capillary, which is the point. 0.45 of its pixels are at grey 0. |
| `mesh_export_svc` | fit; on ROSE-1 superficial with a known handicap | the same | Labels lie on their pictures (0.08 to 0.13 px) and on what the pictures show. `all` 0.598 (0.434), 2.2 px wide. Thick or thin 0.297 against 0.198: its `thick` takes every arteriole and venule from a lumen of 9 um (7.7 mm/mm2 of strokes; real 6.2) and its lines are 18.0 mm/mm2 (real 9.9). A network that reproduces this label marks half as much again as the ROSE-1 graders did, whatever the capillaries look like. Capillaries nearly as bright as wide vessels (0.77 of their grey; real 0.42). In 35 of the 128 pictures a line label lies a pixel beside the picture in some band (the second volume's displaced scan lines). |
| `units_export_svc` | fit; the same handicap | the same | As above (thick or thin 0.309; `all` 0.573; 33 pictures). |
| `growth_export_svc` | fit; the same handicap | the same | As above (thick or thin 0.283; `all` 0.603; 36 pictures). The most regular net of the three. |
| `trees_export_svc` | fit, as ablation a | the same | Trees alone; every drawn vessel is "thick" here, so thick or thin (0.191) and `all` (0.185) are nearly one label, and the lines (7.3 mm/mm2) lie on the thick label only. |
| `mesh_export_dvc` | can be trained, as a test of the ring rule only | rose1_dvc | The label lies on vessels that the picture shows (0.06 of its centre line not brighter than its surroundings; real 0.07). But the rule traces every vessel of the ring: 33.7 mm per mm2 of ring where the graders traced 13.0, and grown by one pixel, as the harness trains, the label covers 75 % of its ring (real 38 %). Its row says whether a network finds the ring and fills it, not how the capillaries look (section 4.3). |
| `units_export_dvc` | the same | rose1_dvc | The same (35.1 mm/mm2; 75 %; 0.08). |
| `growth_export_dvc` | the same | rose1_dvc | The same (43.2 mm/mm2; 86 %; 0.10). |
| `mesh_physics_dvc` | can be trained, as a test of the ring rule only; the weaker instrument for it | rose1_dvc | The same ring (75 %). In addition the label marks what the picture shows poorly: 0.22 of its centre line is not brighter than its surroundings (real 0.07, no real picture above 0.12), in 77 of the 128 pictures more than 0.20, and its lines stand out by 0.44 sd where the real ones stand out by 0.97. The zone itself is seen in every picture (0.87 sd darker than its ring; real 0.93), so the place of the ring can be learned, single vessels hardly. Pictures dimmer and flatter than real deep pictures (sd of grey 27; real 49); in 30 the superficial vessels show through. |
| `units_physics_dvc` | the same | rose1_dvc | The same (0.22; over 0.20 in 69 pictures; 0.46 sd). |
| `growth_physics_dvc` | the same; the weakest of the seven | rose1_dvc | The same ring (86 %); 0.29 of the centre line not brighter than its surroundings, in 61 of the 128 pictures more than 0.30; the lines stand out by 0.24 sd. |
| `meshnotwigs_physics_dvc` | the same, as ablation b | rose1_dvc | As `mesh_physics_dvc` (0.22; over 0.20 in 78 pictures). |
| `trees_physics_dvc` | NOT fit | none | The label is empty in all 128 pictures (a trees-only network has no vessel in the deep slab), as `sets.md` says. A network trained on it learns to mark nothing; the harness's check does not see this. Four clean scans are entirely black. `sets.md` keeps the set "as the floor of the deep test"; the harness has its floor in the null set, and an empty label trains nothing. |
| `trees_export_dvc` | NOT fit | none | The same: the label is empty in all 128 pictures, while 127 of the pictures show the superficial trees. |

If hours are short: the nine superficial sets first; of the deep sets the three picture-plane ones; the
four thin-volume deep sets last or not at all. No deep set can say how much capillaries matter (the
trees-only deep sets have no label), and a difference between designs on the deep row is a difference
of where the ring lies and how full it is drawn (section 4.3).

## 2. What this check changed, exactly

One fault, in the pilot's own code (not in a prototype), demonstrated by `04_policies.py` before
anything was touched (`out/before_fix/policies.json`):

- Fault. `code/label_rules.py`, `draw_lines`, joined every segment of a vessel with a line of its own.
  Where segments meet at a corner, or two vessels run side by side, the result is not one pixel wide.
  By one measure on all sides (the share of the line pixels that `skimage.morphology.thin` removes):
  10 to 15 % of a superficial `labels/thin` with capillaries and 14 to 23 % of a deep one, against
  0.0 % of the real ROSE-1 lines (training part) and 2.2 and 2.5 % of the line labels of the harness's
  own baseline sets (`kreitner2024`, `null_curves`; `16_baseline_lines.py`). The layout of the harness
  asks for "centre lines, one pixel wide", and the pilot's rows are to be read beside the baselines'.
- Change 1, code: `draw_lines` now ends with `skimage.morphology.skeletonize`, the function with which
  the harness makes its baseline sets, thins a resampled set and takes the centre line of a
  prediction. One import, one return line, a comment and a docstring line; nothing else.
- Change 2, sets: `labels/thin/*.png` of the 16 sets that have lines were rewritten to what the changed
  code writes (`11_fix_thin_lines.py`: the stored label is put back into the orientation in which it
  was drawn, skeletonized, mirrored again). 2,048 files; no pixel added; every line still in one piece
  (the number of connected pieces is the same in every set). The two trees-only deep sets have no
  line: their 256 empty labels were written again with the same bytes (the checksums agree). By the
  measure above the superficial lines now stand where the baselines' stand (2.3 to 2.9 % would go
  under `thin`); of the dense deep rings 5.3 to 5.9 % would go, pixels at corners and junctions that
  `skeletonize` keeps and `thin` does not.
- Change 3, `meta.json` of all 18 sets (`13_update_meta.py`): the entries of the free key
  `label_fraction_mean` that come from `labels/thin` were measured again, and a key `changed_by_check`
  says what was done. The keys that the harness reads are untouched.
- Shown afterwards. The colleague's render code, run again with the changed drawer on the eye whose
  networks were kept (seed 6001; all nine combinations of network and instrument, four acquisitions
  each), gives every stored picture and every stored label of that eye bit for bit, the changed
  `labels/thin` included (`12_reproduce_6001.py`, `out/reproduce_6001_*.json`). The harness's check
  passes on all 18 sets again, and the format check finds nothing. Between the two instruments the
  deep label is still pixel-identical wherever no scan line is displaced (75 of 128 acquisitions).
- Kept: the files as they were (`out/thin_before_fix/<set>/`, `out/before_fix/meta/`), checksums of
  every file of the sets before and after (`out/before_fix/sha256_sets.txt`,
  `out/sha256_sets_after_fix.txt`: of 8,082 files 2,048 label files and 18 `meta.json` differ, nothing
  else), and the measurements of before (`out/before_fix/`).
- No real test image entered: the property was measured on training labels and on the harness's sets.
- No run record of the harness names a pilot set (`eval/runs`, `eval/runs_dev`: none), so no training
  is out of date; should one exist elsewhere, the changed sets need another `--tag`.

| set | files of `labels/thin` changed | line pixels before | after | removed | pixels added | connected pieces before / after |
|---|---|---|---|---|---|---|
| `mesh_physics_svc` | 128 of 128 | 1748003 | 1500136 | 14.2 % | 0 | 24613 / 24613 |
| `units_physics_svc` | 128 of 128 | 1623775 | 1418221 | 12.7 % | 0 | 13605 / 13605 |
| `growth_physics_svc` | 128 of 128 | 1267913 | 1158571 | 8.6 % | 0 | 11980 / 11980 |
| `meshnotwigs_physics_svc` | 128 of 128 | 1678113 | 1428695 | 14.9 % | 0 | 27687 / 27687 |
| `trees_physics_svc` | 128 of 128 | 641724 | 628376 | 2.1 % | 0 | 2908 / 2908 |
| `mesh_export_svc` | 128 of 128 | 2107992 | 1794155 | 14.9 % | 0 | 45391 / 45391 |
| `units_export_svc` | 128 of 128 | 2085138 | 1789175 | 14.2 % | 0 | 23047 / 23047 |
| `growth_export_svc` | 128 of 128 | 1880930 | 1713354 | 8.9 % | 0 | 28521 / 28521 |
| `trees_export_svc` | 128 of 128 | 737519 | 716978 | 2.8 % | 0 | 2683 / 2683 |
| `mesh_physics_dvc` | 128 of 128 | 344408 | 280580 | 18.5 % | 0 | 300 / 300 |
| `units_physics_dvc` | 128 of 128 | 281168 | 227804 | 19.0 % | 0 | 280 / 280 |
| `growth_physics_dvc` | 128 of 128 | 353440 | 319780 | 9.5 % | 0 | 248 / 248 |
| `meshnotwigs_physics_dvc` | 128 of 128 | 342716 | 279524 | 18.4 % | 0 | 280 / 280 |
| `trees_physics_dvc` | 0 of 128 | 0 | 0 | 0.0 % | 0 | 0 / 0 |
| `mesh_export_dvc` | 128 of 128 | 344693 | 280729 | 18.6 % | 0 | 306 / 306 |
| `units_export_dvc` | 128 of 128 | 281253 | 227927 | 19.0 % | 0 | 293 / 293 |
| `growth_export_dvc` | 128 of 128 | 353584 | 319447 | 9.7 % | 0 | 249 / 249 |
| `trees_export_dvc` | 0 of 128 | 0 | 0 | 0.0 % | 0 | 0 / 0 |

What the change does to numbers that others quote. `pilot/sets.md` is not edited (it is the
colleague's account), and its tables of `labels/thin` are those of before; so are
`work/fractions.json`, `work/fractions.md`, `work/report_rows.json`, the colleague's own registration
of the lines (`work/label_registration.json`) and the entry `fractions` of the records under
`work/records/`. In their place: thick or thin 0.181 to 0.320 becomes
0.176 to 0.309 (sets with capillaries); the line lengths, which were counted on lines that were too
thick, fall by a tenth to a fifth (superficial 13.0 to 21.1 becomes 11.9 to 18.2 mm/mm2; deep 3.1 to
4.0 becomes 2.5 to 3.5 mm per mm2 of picture, 40 to 48 becomes 34 to 43 per mm2 of ring); the deep
label grown by one pixel 0.060 to 0.077 becomes 0.057 to 0.075. The number of pieces of the lines and
what the pictures show are as they were.

Not changed, although faults of a kind: sections 4 and 9 say what and why.

## 3. Registration (task 1)

How measured (`03_registration.py`; known answers first: `00_selftest.py`). For every stored label
and its stored picture: (a) the mean grey of the picture under the label moved by whole pixels, -3 to
3 on both axes; the best place should be no move; (b) the same on a grid of fractions of a pixel
(-0.9 to 0.9 in steps of 0.3; the picture resampled with a cubic spline) and the top of a quadratic
surface fitted to the 49 means, both axes together; (c) the same label on the picture flipped left to
right; (d) the whole-pixel test in bands of 16 rows and 16 columns. Sign: positive = the picture's
content lies below (rows) or right (columns) of the label. The self-test (a picture made from a
stored label and moved by a known amount, with noise) returns moves up to 0.4 px to 0.06 px for
strokes and lines alike, shows a half pixel as 0.6, and finds whole pixels; a first version that
fitted each axis alone was wrong for the sparse `large` label and was replaced (log, 06:50). The
table is of the files as they are now, after the change of section 2.

Results:

- No label is misplaced. The largest median offset of any set and label is 0.13 px (1.3 um). The
  thin-volume instrument: +0.10 to +0.11 px in rows and in columns for the prototype's own strokes
  (`all`, `thick`), +0.04 to +0.09 px for the pilot's drawings (`large`, `thin`, deep `thin`). The
  picture-plane instrument: -0.06 to -0.13 px in rows and columns for every label. The two
  instruments differ by 0.2 px in where a picture lies under the same label: nothing for a label of
  whole pixels, and a fact for whoever builds one of them into the package.
- Single pictures. Over the pictures of a thin-volume set the row offset varies by 0.02 to 0.08 px
  (half the range from the 5th to the 95th percentile; in columns the mirrored half of the eyes has
  the other sign, which adds a tenth). In the picture-plane sets that holds for `all` (0.01 to
  0.02 px), which the prototype draws from the mean of both volumes; `large`, `thick`, `thin` and the
  deep label follow the first of the two merged volumes and vary by 0.22 to 0.31 px against the
  picture.
- Mirror. In the even seeds the column offset has the opposite sign and the row offset the same, in
  every set and label; and no label of any picture scores as high on the flipped picture as on the
  stored one (0 of 128 in every set and label). Picture and label were mirrored together. Between the
  two instruments `labels/large` and the deep label are pixel-identical in all 75 acquisitions
  without a displaced scan line (37 odd, 38 even seeds), so the mirror is also the same in both.
- Whole pixels. The best place is not "no move" in 0 to 4 pictures per label and set, and they are
  the acquisitions that show every vessel twice: thin volume `e6003_a2`, `e6013_a2`, `e6015_a2`,
  `e6030_a0` (second volume misregistered by 24 to 35 um); picture plane `e6001_a1`, `e6013_a0`,
  `e6016_a0`, `e6019_a3`, `e6030_a1` (second volume displaced by 1 to 1.25 px). The colleague names the
  same nine (`out/registration_table.md` lists every case).
- Parts of pictures. Picture plane: in 22 to 36 pictures of a set (50 in the trees-only set) a line
  label (`thin`, deep `thin`) lies a pixel or more beside the best place in some band, 3.9 to 5.4 % of
  all bands (7.6 % trees only); `all` in none. Thin volume: 0.9 to 1.8 % of the bands of the dense
  superficial labels in 2 to 9 pictures (trees only: 2.6 % in 14); of the deep label 1.8 to 7.1 % in 22
  to 55 pictures, which says as much about how faint that label's vessels are in those pictures as
  about where they lie. For the sparse labels (`large`, `thick`) the count is not reliable (one
  straight vessel in a band cannot tell a move along itself) and is left out.
- The deep label and its picture (`07_deep_identity.py`, `07b_same_acquisition.py`; table in section
  4.2). In all seven deep sets with labels the picture is brighter under the deep label than 3 px
  beside it in 128 of 128 pictures (picture plane +0.92 to +1.09 sd, thin volume +0.37 to +0.60 sd);
  the same label on the superficial picture of the same name gives 0.00 to +0.04 sd and on the deep
  picture of the next eye 0.00: the own deep picture wins 128 times of 128, both ways, in every set.
  No deep picture is its superficial picture. Superficial and deep picture of one name come from one
  acquisition: what the acquisition did to its scan lines pairs them in 100 to 112 of 128 thin-volume
  and 70 to 102 of 128 picture-plane pictures (by chance 32; the rest have no marked scan line to tell
  by). The thin-volume deep label is one per eye (32 distinct files of 128: it does not depend on the
  acquisition at all); the picture-plane one is the same label but for the displaced scan lines of
  its own acquisition.

| set | label | pictures with a label | best whole-pixel place not (0, 0) | rows, px: odd / even seeds | columns, px: odd / even seeds | spread over pictures (half the 5-95 % range): rows / columns | 16-line bands a pixel or more off | pictures with such a band |
|---|---|---|---|---|---|---|---|---|
| `mesh_physics_svc` | all | 128 | 2 | +0.11 / +0.11 | +0.11 / -0.11 | 0.02 / 0.12 | 1.3 % | 5 |
| `mesh_physics_svc` | large | 128 | 4 | +0.05 / +0.05 | +0.05 / -0.04 | 0.03 / 0.07 | (not reliable for a sparse label) | - |
| `mesh_physics_svc` | thick | 128 | 4 | +0.10 / +0.11 | +0.10 / -0.10 | 0.02 / 0.12 | (not reliable for a sparse label) | - |
| `mesh_physics_svc` | thin | 128 | 1 | +0.06 / +0.07 | +0.07 / -0.07 | 0.03 / 0.09 | 1.0 % | 3 |
| `units_physics_svc` | all | 128 | 2 | +0.11 / +0.11 | +0.11 / -0.11 | 0.02 / 0.12 | 1.8 % | 9 |
| `units_physics_svc` | large | 128 | 3 | +0.05 / +0.05 | +0.04 / -0.04 | 0.03 / 0.07 | (not reliable for a sparse label) | - |
| `units_physics_svc` | thick | 128 | 4 | +0.11 / +0.11 | +0.10 / -0.10 | 0.02 / 0.12 | (not reliable for a sparse label) | - |
| `units_physics_svc` | thin | 128 | 1 | +0.06 / +0.07 | +0.06 / -0.06 | 0.02 / 0.08 | 0.9 % | 2 |
| `growth_physics_svc` | all | 128 | 1 | +0.11 / +0.11 | +0.10 / -0.10 | 0.03 / 0.12 | 1.5 % | 9 |
| `growth_physics_svc` | large | 128 | 4 | +0.05 / +0.05 | +0.04 / -0.04 | 0.03 / 0.07 | (not reliable for a sparse label) | - |
| `growth_physics_svc` | thick | 128 | 4 | +0.11 / +0.11 | +0.10 / -0.09 | 0.03 / 0.12 | (not reliable for a sparse label) | - |
| `growth_physics_svc` | thin | 128 | 1 | +0.05 / +0.06 | +0.06 / -0.06 | 0.03 / 0.08 | 1.2 % | 6 |
| `meshnotwigs_physics_svc` | all | 128 | 2 | +0.11 / +0.11 | +0.11 / -0.11 | 0.02 / 0.12 | 1.3 % | 6 |
| `meshnotwigs_physics_svc` | large | 128 | 4 | +0.05 / +0.05 | +0.05 / -0.05 | 0.03 / 0.07 | (not reliable for a sparse label) | - |
| `meshnotwigs_physics_svc` | thick | 128 | 4 | +0.10 / +0.11 | +0.10 / -0.10 | 0.02 / 0.12 | (not reliable for a sparse label) | - |
| `meshnotwigs_physics_svc` | thin | 128 | 1 | +0.07 / +0.07 | +0.07 / -0.07 | 0.02 / 0.09 | 1.0 % | 3 |
| `trees_physics_svc` | all | 128 | 3 | +0.11 / +0.11 | +0.11 / -0.11 | 0.02 / 0.13 | 2.6 % | 14 |
| `trees_physics_svc` | large | 128 | 4 | +0.05 / +0.05 | +0.05 / -0.05 | 0.03 / 0.07 | (not reliable for a sparse label) | - |
| `trees_physics_svc` | thick | 128 | 4 | +0.11 / +0.11 | +0.10 / -0.10 | 0.02 / 0.13 | (not reliable for a sparse label) | - |
| `trees_physics_svc` | thin | 128 | 2 | +0.05 / +0.06 | +0.05 / -0.06 | 0.03 / 0.08 | 1.7 % | 7 |
| `mesh_export_svc` | all | 128 | 0 | -0.11 / -0.11 | -0.11 / +0.11 | 0.02 / 0.13 | 0.0 % | 0 |
| `mesh_export_svc` | large | 128 | 1 | -0.12 / -0.13 | -0.12 / +0.13 | 0.29 / 0.32 | (not reliable for a sparse label) | - |
| `mesh_export_svc` | thick | 128 | 1 | -0.11 / -0.12 | -0.12 / +0.12 | 0.27 / 0.30 | (not reliable for a sparse label) | - |
| `mesh_export_svc` | thin | 128 | 0 | -0.08 / -0.08 | -0.08 / +0.09 | 0.23 / 0.27 | 4.3 % | 35 |
| `units_export_svc` | all | 128 | 0 | -0.11 / -0.11 | -0.11 / +0.11 | 0.02 / 0.13 | 0.0 % | 0 |
| `units_export_svc` | large | 128 | 1 | -0.11 / -0.13 | -0.12 / +0.13 | 0.27 / 0.32 | (not reliable for a sparse label) | - |
| `units_export_svc` | thick | 128 | 2 | -0.12 / -0.12 | -0.11 / +0.12 | 0.27 / 0.30 | (not reliable for a sparse label) | - |
| `units_export_svc` | thin | 128 | 0 | -0.09 / -0.09 | -0.09 / +0.09 | 0.22 / 0.30 | 4.2 % | 33 |
| `growth_export_svc` | all | 128 | 0 | -0.12 / -0.11 | -0.11 / +0.11 | 0.02 / 0.13 | 0.0 % | 0 |
| `growth_export_svc` | large | 128 | 1 | -0.12 / -0.13 | -0.11 / +0.13 | 0.27 / 0.32 | (not reliable for a sparse label) | - |
| `growth_export_svc` | thick | 128 | 1 | -0.11 / -0.11 | -0.11 / +0.12 | 0.26 / 0.30 | (not reliable for a sparse label) | - |
| `growth_export_svc` | thin | 128 | 0 | -0.10 / -0.10 | -0.10 / +0.10 | 0.23 / 0.28 | 4.5 % | 36 |
| `trees_export_svc` | all | 128 | 0 | -0.11 / -0.11 | -0.11 / +0.11 | 0.01 / 0.12 | 0.0 % | 0 |
| `trees_export_svc` | large | 128 | 1 | -0.12 / -0.13 | -0.12 / +0.13 | 0.30 / 0.32 | (not reliable for a sparse label) | - |
| `trees_export_svc` | thick | 128 | 2 | -0.11 / -0.11 | -0.11 / +0.12 | 0.25 / 0.30 | (not reliable for a sparse label) | - |
| `trees_export_svc` | thin | 128 | 3 | -0.13 / -0.11 | -0.11 / +0.12 | 0.27 / 0.30 | 7.6 % | 50 |
| `mesh_physics_dvc` | thin | 128 | 1 | +0.07 / +0.09 | +0.08 / -0.09 | 0.04 / 0.13 | 1.8 % | 22 |
| `units_physics_dvc` | thin | 128 | 1 | +0.06 / +0.06 | +0.07 / -0.06 | 0.07 / 0.11 | 3.5 % | 38 |
| `growth_physics_dvc` | thin | 128 | 1 | +0.05 / +0.06 | +0.06 / -0.05 | 0.08 / 0.11 | 7.1 % | 55 |
| `meshnotwigs_physics_dvc` | thin | 128 | 1 | +0.08 / +0.08 | +0.08 / -0.09 | 0.04 / 0.12 | 2.2 % | 27 |
| `trees_physics_dvc` | thin | 0 (every label empty) | - | - | - | - | - | - |
| `mesh_export_dvc` | thin | 128 | 3 | -0.06 / -0.06 | -0.06 / +0.06 | 0.31 / 0.31 | 3.9 % | 22 |
| `units_export_dvc` | thin | 128 | 4 | -0.07 / -0.08 | -0.07 / +0.07 | 0.30 / 0.33 | 5.4 % | 29 |
| `growth_export_dvc` | thin | 128 | 2 | -0.08 / -0.07 | -0.07 / +0.08 | 0.29 / 0.31 | 4.5 % | 28 |
| `trees_export_dvc` | thin | 0 (every label empty) | - | - | - | - | - | - |

## 4. Label policies (task 2)

### 4.1 What each label marks, beside the real training labels

One code for both sides (`04_policies.py`, `04b_ring_cover.py`); width = area over the length of the
skeleton; the numbers of `labels/thin` are those of after the change of section 2.

| set | `all`: fraction; skeleton mm/mm2; width px; area kept by a 3 x 3 opening | `large`: the same four | share of the `large` skeleton 1-2 / 3-4 / 5+ px wide | `thick`: the same four |
|---|---|---|---|---|
| REAL, training parts | Giarratano: 0.434; 26.1; 1.69; 0.35 | OCTA-500: 0.066; 2.8; 2.37; 0.51 | 0.71 / 0.26 / 0.03 | ROSE-1 `thick_gt`: 0.157; 6.2; 2.57; 0.65 |
| `mesh_physics_svc` | 0.551; 26.6; 2.10; 0.60 | 0.057; 2.6; 2.22; 0.10 | 0.95 / 0.05 / 0.00 | 0.113; 3.8; 3.02; 0.75 |
| `units_physics_svc` | 0.542; 24.2; 2.28; 0.71 | 0.058; 2.6; 2.26; 0.12 | 0.94 / 0.06 / 0.00 | 0.130; 4.2; 3.11; 0.74 |
| `growth_physics_svc` | 0.547; 26.7; 2.08; 0.59 | 0.057; 2.6; 2.22; 0.10 | 0.95 / 0.05 / 0.00 | 0.116; 3.9; 2.99; 0.74 |
| `meshnotwigs_physics_svc` | 0.547; 26.7; 2.08; 0.58 | 0.057; 2.6; 2.22; 0.10 | 0.95 / 0.05 / 0.00 | 0.113; 3.8; 3.01; 0.75 |
| `trees_physics_svc` | 0.161; 6.1; 2.67; 0.61 | 0.057; 2.6; 2.22; 0.10 | 0.95 / 0.05 / 0.00 | 0.111; 3.7; 3.01; 0.75 |
| `mesh_export_svc` | 0.598; 27.4; 2.22; 0.69 | 0.057; 2.6; 2.22; 0.10 | 0.95 / 0.05 / 0.00 | 0.224; 7.7; 2.93; 0.67 |
| `units_export_svc` | 0.573; 24.5; 2.37; 0.76 | 0.058; 2.6; 2.26; 0.12 | 0.94 / 0.06 / 0.00 | 0.240; 8.2; 2.96; 0.78 |
| `growth_export_svc` | 0.603; 28.5; 2.15; 0.67 | 0.057; 2.6; 2.22; 0.10 | 0.95 / 0.05 / 0.00 | 0.216; 7.6; 2.88; 0.72 |
| `trees_export_svc` | 0.185; 6.8; 2.76; 0.67 | 0.057; 2.6; 2.22; 0.10 | 0.95 / 0.05 / 0.00 | 0.191; 6.9; 2.80; 0.67 |

| set | `thin`: pixel fraction | length, mm/mm2 | of it off the thick label | share of the line pixels on the thick label | capillary lines (off thick): pieces per mm2; median pixels of a piece; share in pieces under 10 px | pixels that thinning would still remove | thick or thin, fraction (what `rose1_svc` trains on) |
|---|---|---|---|---|---|---|---|
| REAL ROSE-1 `thin_gt`, `gt` (training part) | 0.0825 | 9.9 | 4.5 | 0.51 | 20; 9.4; 0.14 | 0.000 | 0.198 |
| `mesh_physics_svc` | 0.1268 | 15.2 | 10.2 | 0.30 | 49; 6.1; 0.16 | 0.025 | 0.202 |
| `units_physics_svc` | 0.1199 | 14.5 | 8.8 | 0.36 | 39; 6.8; 0.15 | 0.026 | 0.207 |
| `growth_physics_svc` | 0.0979 | 11.9 | 6.7 | 0.40 | 35; 5.5; 0.17 | 0.024 | 0.176 |
| `meshnotwigs_physics_svc` | 0.1208 | 14.4 | 9.4 | 0.31 | 52; 5.9; 0.19 | 0.023 | 0.197 |
| `trees_physics_svc` | 0.0531 | 6.3 | 2.2 | 0.63 | 13; 11.2; 0.17 | 0.009 | 0.131 |
| `mesh_export_svc` | 0.1517 | 18.0 | 7.6 | 0.52 | 89; 4.2; 0.45 | 0.023 | 0.297 |
| `units_export_svc` | 0.1513 | 18.2 | 7.3 | 0.55 | 60; 4.8; 0.29 | 0.029 | 0.309 |
| `growth_export_svc` | 0.1448 | 17.5 | 7.2 | 0.53 | 62; 4.1; 0.34 | 0.026 | 0.283 |
| `trees_export_svc` | 0.0606 | 7.3 | 0.0 | 1.00 | 0; -; - | 0.011 | 0.191 |

| set | lines, pixel fraction | grown by one pixel (what `rose1_dvc` trains on) | lines, mm per mm2 of picture | edge of the zone, um (sd between pictures) | reach beyond the edge: 50 / 90 / 95 % of the line pixels, um | lines per area of the ring, mm/mm2 | share of the ring that the grown label covers (smallest - largest picture) | median unmarked gap in the ring, px | centre of the ring from the middle of the picture, um | pictures with an empty label |
|---|---|---|---|---|---|---|---|---|---|---|
| REAL ROSE-1 deep (training part) | 0.0094 | 0.036 | 1.11 | 326 (76) | 117 / 223 / 244 | 13.0 | 0.38 (0.12 - 0.55) | 12.7 | 134 | - |
| `mesh_physics_dvc` | 0.0237 | 0.072 | 2.98 | 387 (73) | 147 / 227 / 237 | 33.7 | 0.75 (0.65 - 0.84) | 4.6 | 19 | 0 of 128 |
| `units_physics_dvc` | 0.0193 | 0.057 | 2.46 | 282 (45) | 141 / 227 / 236 | 35.1 | 0.75 (0.71 - 0.79) | 4.6 | 8 | 0 of 128 |
| `growth_physics_dvc` | 0.0270 | 0.075 | 3.53 | 344 (48) | 133 / 226 / 237 | 43.3 | 0.86 (0.80 - 0.92) | 3.0 | 7 | 0 of 128 |
| `meshnotwigs_physics_dvc` | 0.0236 | 0.071 | 2.97 | 387 (73) | 147 / 227 / 237 | 33.6 | 0.75 (0.64 - 0.84) | 4.7 | 18 | 0 of 128 |
| `trees_physics_dvc` | 0.0000 | 0.000 | 0.00 | - | - / - / - | - | - | - | - | 128 of 128 |
| `mesh_export_dvc` | 0.0237 | 0.072 | 2.98 | 387 (73) | 147 / 227 / 237 | 33.7 | 0.75 (0.65 - 0.84) | 4.7 | 19 | 0 of 128 |
| `units_export_dvc` | 0.0193 | 0.057 | 2.46 | 281 (45) | 141 / 227 / 237 | 35.1 | 0.75 (0.70 - 0.80) | 4.6 | 9 | 0 of 128 |
| `growth_export_dvc` | 0.0270 | 0.075 | 3.52 | 344 (48) | 133 / 226 / 237 | 43.2 | 0.86 (0.79 - 0.92) | 3.0 | 7 | 0 of 128 |
| `trees_export_dvc` | 0.0000 | 0.000 | 0.00 | - | - / - / - | - | - | - | - | 128 of 128 |

What the tables say, label by label:

- `all` (Giarratano). 0.54 to 0.60 of the pixels against 0.434. The skeleton is as long as the
  rater's (24 to 29 against 26 mm/mm2), the marks are wider (2.1 to 2.4 px against 1.7) and run
  together: an opening with a 3 x 3 square keeps 0.58 to 0.76 of the marked area, of the rater's 0.35.
  As the colleague says; confirmed.
- `large` (OCTA-500). 0.057 against 0.066: a little less length (2.6 against 2.8 mm/mm2) and strokes of
  one width. The real strokes are not of one width: a quarter of their length is 3 to 4 px wide
  (simulated: a twentieth), and on the sheet beside OCTA-500 they follow the vessel. The rule marks by
  lumen (19.8 um), and a vessel just under the cut looks like one just over it; a grader marks by
  look. Both cost Dice on real pictures, alike for every design and both instruments.
- `thick` (ROSE-1). Thin volume: 0.11 to 0.13 against 0.157, fewer vessels (3.7 to 4.2 mm/mm2 against
  6.2), drawn wider (3.0 to 3.1 px against 2.6). Picture plane: 0.19 to 0.24, more vessels (6.9 to
  8.2 mm/mm2), 2.8 to 3.0 px.
- `thin` (ROSE-1). Thin volume 11.9 to 15.2 mm/mm2, picture plane 17.5 to 18.2, real 9.9; off the
  thick label 6.7 to 10.2 and 7.2 to 7.6 against 4.5. And the capillary lines are dashes: off the
  thick label the real lines fall into 20 pieces per mm2 with a median of 9 px, the simulated into 35
  to 52 (thin volume) and 60 to 89 (picture plane) pieces per mm2 with medians of 4 to 7 px. A grader
  traces a capillary from branch to branch; both prototypes pick segments one by one (by peak signal,
  or the widest up to a length). A network cannot tell from the picture which piece of a capillary is
  in.
- Thick or thin, what `rose1_svc` trains on: thin volume 0.18 to 0.21 (near the real 0.198, by fewer
  thick vessels and more lines), picture plane 0.28 to 0.31.
- Deep `thin` (ROSE-1 deep). The ring is where the real one is (the line pixels reach 133 to 147 /
  226 to 227 / 236 to 237 um beyond the edge of the zone at their 50th / 90th / 95th percentile against
  117 / 223 / 244; edge of the zone 281 to 387 um by design against 326), and holds 2.6 to 3.3 times
  the real line length per area. Grown by one pixel, as the harness trains, the label covers 75 to
  86 % of its ring and the unmarked gaps have a median of 3 to 5 px; the real grown label covers 38 %
  of its ring, with gaps of 13 px. The real rings are also not centred (134 um from the middle of the
  picture on average); the simulated are (7 to 19 um).

### 4.2 Do the labels mark what the pictures show?

Measure (`08_visibility.py`). The picture is standardised as the harness standardises it and
smoothed with 0.7 px; its local level is its median over about 22 x 22 px. For the centre line of a
label (the label itself for lines, its skeleton for masks): the share of its pixels at which the
picture is not above its local level, and how far above it the centre line stands (median, in
standard deviations of the picture). A line laid at random gives about one half and 0. The real
pairs are measured by the same code.

A raised share can be read in two ways, and the measure cannot tell them apart. First reading: a part
u of the label lies where the picture shows nothing, and the rest is shown as well as the real label
is; then the share is u / 2 + (1 - u) x the real share, and the tables give u. Second reading: the
whole label lies on vessels that are faint against the noise; then the column "stands out" says how
faint. The overlays show both: nets drawn on through parts of superficial pictures that stay black
when the grey is stretched (plainest in `growth_physics_svc`, `e6001_a0` and `e6016_a2`), and deep
rings that can be followed in the cleaner acquisitions and are lost in the noise of others
(`mesh_physics_dvc`, `e6031_a2`). All 27 overlay sheets were looked at (six samples per set, the same
six in every set: `sheets/overlay_<set>_1.png`, `_2.png`, `overlay_<set>.png`).

| set | `all`: share of the centre line not above its surroundings | how far the centre line of `all` stands out, sd | first reading: share of `all` on nothing | probability that a pixel of `all` is brighter than one outside it | `large` | `thick` | `thin`, whole | `thin` off the thick label |
|---|---|---|---|---|---|---|---|---|
| REAL, training parts | 0.144 (worst 0.19; over 0.20 in 0 of 21, over 0.30 in 0) | 0.59 | 0 by definition | 0.923 | 0.001 | 0.011 | 0.126 | 0.259 |
| `mesh_physics_svc` | 0.236 (worst 0.39; over 0.20 in 100 of 128, over 0.30 in 12) | 0.33 | 0.26 | 0.879 | 0.008 | 0.003 | 0.060 | 0.089 |
| `units_physics_svc` | 0.228 (worst 0.35; over 0.20 in 100 of 128, over 0.30 in 5) | 0.39 | 0.24 | 0.891 | 0.006 | 0.004 | 0.063 | 0.104 |
| `growth_physics_svc` | 0.254 (worst 0.41; over 0.20 in 125 of 128, over 0.30 in 10) | 0.26 | 0.31 | 0.856 | 0.001 | 0.003 | 0.046 | 0.081 |
| `meshnotwigs_physics_svc` | 0.232 (worst 0.39; over 0.20 in 93 of 128, over 0.30 in 11) | 0.31 | 0.25 | 0.877 | 0.006 | 0.003 | 0.061 | 0.093 |
| `trees_physics_svc` | 0.003 (worst 0.04; over 0.20 in 0 of 128, over 0.30 in 0) | 2.05 | 0.00 | 0.989 | 0.007 | 0.002 | 0.002 | 0.004 |
| `mesh_export_svc` | 0.150 (worst 0.27; over 0.20 in 26 of 128, over 0.30 in 0) | 0.49 | 0.02 | 0.978 | 0.001 | 0.018 | 0.056 | 0.113 |
| `units_export_svc` | 0.134 (worst 0.22; over 0.20 in 2 of 128, over 0.30 in 0) | 0.57 | 0.00 | 0.980 | 0.001 | 0.019 | 0.058 | 0.120 |
| `growth_export_svc` | 0.132 (worst 0.25; over 0.20 in 6 of 128, over 0.30 in 0) | 0.49 | 0.00 | 0.975 | 0.001 | 0.014 | 0.070 | 0.145 |
| `trees_export_svc` | 0.001 (worst 0.00; over 0.20 in 0 of 128, over 0.30 in 0) | 2.18 | 0.00 | 0.998 | 0.000 | 0.001 | 0.000 | no label |

| set | deep `thin`: share of the centre line not above its surroundings | how far the centre line stands out, sd | first reading: share of the label on nothing | share of the picture away from the label that is brighter than the label's median | how much darker the zone is than its ring, sd: mean (smallest; pictures under 0.5) | picture brighter under the label than 3 px beside it, sd: own deep picture / superficial picture of the same name / deep picture of the next eye | own deep picture wins | superficial and deep picture paired by their scan lines (of 128; by chance 32) | deep pictures in which the wide superficial vessels are plain |
|---|---|---|---|---|---|---|---|---|---|
| REAL ROSE-1 deep, training part | 0.074 (worst 0.12; over 0.20 in 0 of 25, over 0.30 in 0) | 0.97 | 0 by definition | 0.15 | 0.93 (0.73; 0) | not measured | | | not measured |
| `mesh_physics_dvc` | 0.217 (worst 0.39; over 0.20 in 77 of 128, over 0.30 in 12) | 0.44 | 0.34 | 0.37 | 0.87 (0.47; 2) | +0.60 / +0.04 / +0.00 | 128 and 128 of 128 | 105 | 30 |
| `units_physics_dvc` | 0.215 (worst 0.37; over 0.20 in 69 of 128, over 0.30 in 9) | 0.46 | 0.33 | 0.36 | 0.89 (0.48; 1) | +0.57 / +0.04 / -0.00 | 128 and 128 of 128 | 112 | 30 |
| `growth_physics_dvc` | 0.294 (worst 0.44; over 0.20 in 114 of 128, over 0.30 in 61) | 0.24 | 0.52 | 0.48 | 0.79 (0.33; 6) | +0.37 / +0.04 / -0.00 | 128 and 128 of 128 | 109 | 33 |
| `meshnotwigs_physics_dvc` | 0.220 (worst 0.39; over 0.20 in 78 of 128, over 0.30 in 12) | 0.44 | 0.34 | 0.38 | 0.86 (0.45; 2) | +0.59 / +0.04 / +0.00 | 128 and 128 of 128 | 109 | 30 |
| `trees_physics_dvc` | no label | - | - | - | - | no label | - | 100 | 50 |
| `mesh_export_dvc` | 0.064 (worst 0.17; over 0.20 in 0 of 128, over 0.30 in 0) | 0.73 | 0.00 | 0.27 | 1.19 (0.97; 0) | +1.09 / -0.00 / +0.00 | 128 and 128 of 128 | 70 | 0 |
| `units_export_dvc` | 0.075 (worst 0.18; over 0.20 in 0 of 128, over 0.30 in 0) | 0.75 | 0.00 | 0.27 | 1.25 (1.02; 0) | +1.01 / +0.01 / +0.00 | 128 and 128 of 128 | 80 | 0 |
| `growth_export_dvc` | 0.098 (worst 0.23; over 0.20 in 3 of 128, over 0.30 in 0) | 0.57 | 0.06 | 0.25 | 1.40 (1.07; 0) | +0.92 / +0.01 / +0.00 | 128 and 128 of 128 | 73 | 0 |
| `trees_export_dvc` | no label | - | - | - | - | no label | - | 102 | 127 |

- Marked, but shown poorly or not at all. The thin-volume instrument's `all`: 0.23 to 0.25 of its
  centre line against the real 0.14 and the picture-plane 0.13 to 0.15; in 93 to 125 of its 128
  pictures above 0.20, which no real region reaches; its centre line stands out by 0.26 to 0.39 sd
  (real 0.59, picture plane 0.49 to 0.57). Its policy counts a vessel as visible from 0.08 of the
  plateau signal. The thin-volume deep label: 0.22 to 0.29 against 0.07, standing out by 0.24 to
  0.46 sd against 0.97 (picture plane 0.57 to 0.75). The pilot's two rules (`large`, deep `thin`) do
  not ask whether an acquisition shows a vessel, as the colleague says; for `large` that costs nothing
  (0.001 to 0.008), for the deep label of the thin-volume instrument a third to a half of the label by
  the first reading, or more than half of its contrast by the second.
- The simulated capillary lines of `thin`, on the contrary, lie on plainer vessels than the real
  ones do (0.08 to 0.15 off the thick label against 0.26): both prototypes pick the most visible
  segments, and the graders' lines are less exactly on their capillaries.
- Shown, but not marked. (a) Thin-volume pictures with motion: 2.0 % of all scan lines are displaced
  by a pixel or more against the label, 1.4 % by 3 px or more, most of them in 19 of the 128
  acquisitions (those with 20 or more lines displaced by 3 px or more), which show a second copy of
  vessels beside the labelled one (`e6008_a2`, `e6016_a2`, `e6029_a0` on the sheets). The sampler
  multiplies the device's residual of 30 um by its motion strength, up to 8.7: single lines are
  displaced by up to 262 um along an axis, 351 um in all (`05b_motion_from_records.py`). (b) `large`: vessels just under the cut
  (sheet `look_octa500.png`: the unmarked vessels of the simulated pictures look like the marked
  ones; the unmarked ones of the real pictures are visibly finer). (c) Capillary lines: of the
  picture away from the lines a fifth to a third is as bright as the lines themselves; so it is in
  the real label (0.32), whose graders traced a part.
- Too easy. In the picture-plane sets a pixel of `all` is brighter than a pixel outside it with a
  probability of 0.975 to 0.98; in the real regions 0.92, in the thin-volume sets 0.86 to 0.89. A
  threshold does most of that label there.

### 4.3 What the deep sets can and cannot test

The protocol's table of policies says of `rose1_dvc`: "label what a grader would trace" (section 6),
and of the test itself that it is a weak one (section 11, point 3). The pilot's rule traces every
vessel of the ring, 2.6 to 3.3 times the length that the graders traced per area of ring; grown by
one pixel, as the harness trains, three quarters or more of the ring is marked, in lines 3 to 5 px
apart. A network trained on that is asked to fill a band about 25 px wide round a dark zone with a
fine net. In the picture-plane pictures the net is there to be followed; in the thin-volume pictures
it is faint or missing, and what remains to be learned is the band, whose place both instruments
show: the zone is 0.8 to 0.9 sd darker than its ring in the thin-volume pictures (in 1 to 6 of 128
pictures less than 0.5 sd, in none less than 0.25), 1.2 to 1.4 sd in the picture-plane ones, 0.93 sd
in the real ones (`08c_zone_contrast.py`; table above).

On the real test the primary score, cl-F1@3, credits a net drawn anywhere in the ring: outside the
zone's line-free centre about four fifths of its pixels lie within three pixels of a labelled line
(protocol, section 11, point 3b). So a deep row can come out high for every design and both
instruments, and well above the earlier simulator and the null set, which have no ring at all,
without saying anything about capillaries. Read it, as the protocol asks, by cl-rec@1 and the
predicted fraction in the zone; a network that reproduces its training target will mark about twice
what the graders marked there. Between designs the label also differs for a reason that is not the
look of the capillary bed: where the ring lies (edge of the zone 281 um in units, 344 um in growth,
387 um in mesh; real 326 um) and how full it is (75 % and 86 %).

I did not write another rule. Which vessels of a dense bed a grader would trace, and whether a label
may mark what an acquisition does not show, are design decisions with consequences for the package,
not slips to be mended in a check; and making the deep labels again needs the networks of all 32
eyes, of which one eye's were kept, as the task asked.

## 5. Leakage and fairness (task 3)

Is anything in the sets derived from real test images?

- In the files: no. No real pixel is in a set: every picture is rendered, every label is computed
  from the network and the acquisition (the code was read; the reproduction of eye 6001 shows that
  the stored files are what that code gives).
- In the instruments' presets: yes, weakly. Both designers fitted the AngioVue 3 mm preset on ROSE-1
  pictures from BOTH folders: `design/physics/proto/realdata.py` (`for part in ("train", "test")`) and
  `design/export/proto/realdata.py` (`for split in ("train", "test")`), all 39 pictures of each slab
  (superficial, deep, both); their tables say "ROSE-1 (39 eyes)" and "39 pictures". In the harness's
  split that is 25 training, 5 validation and the 9 test pictures. What was taken from them are
  statistics of unlabelled pictures (medians over the 39): grey of wide vessels, mean, spread,
  skewness, zero share and grain of the avascular zone (found in the picture, not from a label), width
  and edge of vessels, spectrum, line events, the copy of superficial vessels in the deep slab; about
  twenty fitted numbers per instrument. No picture or label was copied. As far as their code and
  `design.md` show, the picture-plane preset was also fitted on UT-FSOCTA and Edmond pictures, the
  thin-volume one on Edmond; neither designer read OCTA-500 (its stroke width comes from the
  literature). Giarratano pictures were measured by the picture-plane designer (grey, spectrum,
  widths) but are not a target of any fit.
- In the prototypes' own label policies: yes, as constants. Picture plane (`labels.py`): "ROSE-1,
  measured on its 39 SVC labels": thick strokes 2.6 px, lines 10.0 mm/mm2, deep lines 1.07 mm/mm2; the
  first two are in the picture-plane sets' `thick` and `thin`. Thin volume (`measure_rose_labels.py`,
  `measured.json`: "rose1 pictures 39", "giarratano pictures 55"): stroke of the Giarratano label
  1.64 px (its policy's least stroke, 1.6 px), ROSE-1 thick strokes 2.55 px and line lengths, and the
  grey under the labelled lines; in the thin-volume sets' `all`, `thick` and `thin`. These label
  statistics include the 9 ROSE-1 test labels and the 25 Giarratano test regions, which the protocol
  (section 6) forbids for any rule. From the training parts alone the same kind of measurement gives
  2.57 px, 9.9 mm/mm2 and 1.11 mm/mm2 for ROSE-1 and 1.69 px for Giarratano: the constants would be the
  same to the digit used, or differ by a tenth of a pixel. Nothing was gained by it; it has to be said
  with the results.
- In the pilot's two rules: no. The reach of the deep ring, 245 um, is the value of the 25 training
  labels (`code/measure_real_labels.py`: the reach within which 90 % of the real line pixels lie; my
  own measurement of the training part, with the edge of the zone constructed a little differently,
  gives 223 um for the 90th percentile and 244 um for the 95th). The stroke of `large`, 2.3 px, is the protocol's (measured
  there on all 200 OCTA-500 labels and found the same on the 140 training labels); the cut, 19.8 um,
  is Kreitner's.
- In the notes: `sets.md` and every `meta.json` (`real_label_fraction`) quote the label fractions of
  the test parts beside those of the training parts. The colleague's script measured training,
  validation and test parts; no rule was set by a test number (the code shows it), but the protocol
  asks that they not be measured at all. I measured training parts only.

What this means for the tests: on ROSE-1 (superficial and deep) a row of these sets is "trained on
simulated pictures whose instrument was fitted to statistics of the 39 ROSE-1 pictures, the 9 test
pictures among them", not "has seen no real picture". On Giarratano the pictures are clean of the
test regions as far as I could find, the thin-volume label constant is not. On OCTA-500 nothing of
the test set entered anything. The earlier simulator's baseline has a flaw of the same kind in its
stroke width (protocol, sections 5 and 6).

Are the label rules the same for both instruments where the colleague wrote them? Yes: `large` and the
deep ring are one function for both (`code/label_rules.py`), and the stored labels are pixel-identical
between the instruments in every acquisition without a displaced scan line (75 of 128; in the 53
others they differ in the displaced lines only: Dice 0.86 to 0.90 for `large`, 0.62 to 0.66 for the
deep lines). The centre lines of `thin` are drawn by one drawer for both; which vessels they hold is
each prototype's choice. `all` and `thick` are each prototype's own policy and code and differ
(section 4). One rule is not equally right for both, though: the deep rule marks what the thin-volume
pictures show poorly (section 4.2), so on the deep test the two instruments are not on an equal
footing.

Were all sets made from the same eyes and acquisition seeds? Yes (`05_fairness.py`):

- Records: all 1,152 have acquisition seed 10 x seed + acquisition, mirror for the even seeds, and the
  same draw of the sampler for every network of an instrument.
- From the pictures alone: the grey values in the middle of the avascular zone of two networks are
  correlated for the same sample (picture plane 0.9996 to 1.0; thin volume 1.0 for mesh, mesh without
  twigs and trees, 0.3 to 0.8 between designs) and not for another acquisition of the same eye (-0.01
  to +0.02). The noise is the same draw. Between designs it is not the same field in the thin-volume
  pictures, because each design brings its own layer model and that instrument's noise follows the
  layers: there a "design" changes the background of a picture as well as its vessels. (In the
  thin-volume superficial sets only 25 to 51 of the 128 pairs of pictures hold any noise in the
  middle of the zone; in the others the zone is black there.)
- `labels/large` between networks of one instrument: identical in mesh, mesh without twigs and trees
  (128 of 128); growth differs by a few pixels in 124 pictures (Dice 0.9993); units in all 128 (Dice
  0.987, smallest 0.93: it holds 2.7 % that mesh's does not and lacks 0.3 % of mesh's). `sets.md`
  says as much of units ("it adds a few"); of no weight for the comparison.
- The two instruments do not get acquisitions of the same kind: the thin-volume sampler draws strong
  variation (12 clean scans, motion up to 8.7 times the device's, noise 0.5 to 1.6 times), the
  picture-plane sampler mild variation. That is each prototype's own sampler with its defaults, as
  the pilot intends, and part of what "instrument" means in its results.

## 6. Format (task 4)

`01_format.py` (PNG headers read from the files, not from what a library converts to) and
`02_harness_check.sh` (the harness's own `evaluate_simulated.py --check-only` with its own
interpreter, `-I -B`, its folders pointed into `check/out/harness_root`; nothing under `eval/` was
written). Both were run again after the change of section 2; the table is of after. The harness's
own code changed while this check ran (`simset.py` at 06:25, `evaluate_simulated.py` at 06:27, by the
check of the harness), so its check of the sets was run a last time at 08:17 with the code as it
then stood: the same result.

- Harness check: exit 0 for all 18. A superficial set satisfies the policies all, large, thick_thin,
  thin and thick, with two warnings (its slab is not ROSE-1 deep's, and not the inner-retina
  projection of OCTA-500); a deep set satisfies thin. The check does not notice empty labels.
- Every picture and label: PNG, 304 x 304, bit depth 8, grey (colour type 0), not interlaced. Labels
  hold 0 and 255 only. `meta.json`: the required keys, pixel size 9.868421 um (3 mm over 304), device
  `optovue_rtvue_xr`, slab as the folder says.
- Names: exactly `e6001_a0` to `e6032_a3` in every folder, the same stems under every label folder.
  Sorted, the harness takes the first 116 for training and the last 12 (128 // 10) for the threshold:
  the eyes 6030, 6031 and 6032, none of which is in the training part.
- Of the 12 validation pictures of a thin-volume set, two are one noise-free picture (`e6031_a0` =
  `e6031_a3`) and one shows every vessel twice (`e6030_a0`).
- Identical pictures: three pairs in every thin-volume set (`e6019_a0` = `e6019_a2`, `e6025_a0` =
  `e6025_a2`, `e6031_a0` = `e6031_a3`; two "clean" draws of one eye are one picture); in
  `trees_physics_dvc` four clean scans of three eyes are entirely black. None in the picture-plane
  sets, whose pictures hold at most 84 grey levels (real: 132 to 224 on average).

| set | pictures | files | MB | labels | split train / validation | validation eyes | eyes on both sides | distinct pictures | pictures of fewest / most grey levels | empty labels | problems |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `mesh_physics_svc` | 128 | 641 | 12.7 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 158 / 256 | none | none |
| `units_physics_svc` | 128 | 641 | 12.5 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 157 / 256 | none | none |
| `growth_physics_svc` | 128 | 641 | 12.5 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 157 / 256 | none | none |
| `meshnotwigs_physics_svc` | 128 | 641 | 12.6 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 158 / 256 | none | none |
| `trees_physics_svc` | 128 | 641 | 9.3 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 158 / 256 | none | none |
| `mesh_export_svc` | 128 | 641 | 14.4 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 79 / 84 | none | none |
| `units_export_svc` | 128 | 641 | 14.1 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 78 / 84 | none | none |
| `growth_export_svc` | 128 | 641 | 14.1 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 79 / 84 | none | none |
| `trees_export_svc` | 128 | 641 | 11.4 | all, large, thick, thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 78 / 84 | none | none |
| `mesh_physics_dvc` | 128 | 257 | 9.4 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 139 / 256 | none | none |
| `units_physics_dvc` | 128 | 257 | 9.3 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 129 / 256 | none | none |
| `growth_physics_dvc` | 128 | 257 | 9.3 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 134 / 256 | none | none |
| `meshnotwigs_physics_dvc` | 128 | 257 | 9.4 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 125 | 139 / 256 | none | none |
| `trees_physics_dvc` | 128 | 257 | 7.9 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 123 | 1 / 256 | thin: 128 | none |
| `mesh_export_dvc` | 128 | 257 | 10.6 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 66 / 84 | none | none |
| `units_export_dvc` | 128 | 257 | 10.5 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 67 / 84 | none | none |
| `growth_export_dvc` | 128 | 257 | 10.5 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 71 / 84 | none | none |
| `trees_export_dvc` | 128 | 257 | 8.6 | thin | 116 / 12 | 6030, 6031, 6032 | 0 | 128 | 28 / 70 | thin: 128 | none |

All 18 sets: 8082 files, 198.9 MB.

## 7. Look (task 5)

Sheets: `check/sheets/look_giarratano.png` (real Giarratano regions beside simulated regions of 91 x
91 px, grey as stored and standardised as the harness standardises), `check/sheets/look_octa500.png`
(real OCTA-500 pictures and labels beside simulated ones); with ROSE-1 pictures, in the restricted
folder only: `restricted/_sheets/pilot/check_rose_svc.png` and `check_rose_dvc.png`. Numbers by one
code on both sides (`09_look.py`; real: training parts).

| pictures | mean grey | median | 99th percentile | pixels at 0 | grey levels | neighbour correlation of the fine grain | single hot pixels | bright area (Otsu) | scan lines that stand out: rows / columns per picture | grey in the zone over the 99th percentile | capillary lines over wide vessels | between vessels over wide vessels |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REAL giarratano (train, 21 regions) | 70 | 59 | 208 | 0.009 | 179 | 0.42 | 0.0002 | 0.32 | 0.2 / 0.9 | - | - | - |
| REAL rose1_svc (train, 25) | 59 | 45 | 208 | 0.020 | 224 | 0.46 | 0.0001 | 0.25 | 2.2 / 4.3 | 0.044 | 0.42 | 0.18 |
| REAL octa500 (train, 140; ILM-OPL) | 95 | 87 | 255 | 0.001 | 132 | 0.34 | 0.0005 | 0.35 | 1.1 / 1.2 | 0.085 | - | - |
| `mesh_physics_svc` | 42 | 27 | 191 | 0.084 | 240 | 0.56 | 0.0003 | 0.18 | 5.7 / 6.4 | 0.026 | 0.42 | 0.07 |
| `units_physics_svc` | 41 | 27 | 186 | 0.104 | 238 | 0.57 | 0.0004 | 0.21 | 4.9 / 5.5 | 0.018 | 0.47 | 0.07 |
| `growth_physics_svc` | 41 | 25 | 192 | 0.083 | 240 | 0.57 | 0.0003 | 0.19 | 6.9 / 7.0 | 0.032 | 0.49 | 0.08 |
| `meshnotwigs_physics_svc` | 41 | 26 | 191 | 0.086 | 240 | 0.56 | 0.0003 | 0.17 | 6.6 / 6.2 | 0.026 | 0.40 | 0.07 |
| `trees_physics_svc` | 24 | 2 | 190 | 0.448 | 240 | 0.60 | 0.0005 | 0.15 | 17.3 / 14.4 | 0.009 | 0.56 | 0.00 |
| `mesh_export_svc` | 86 | 83 | 215 | 0.011 | 84 | 0.49 | 0.0000 | 0.49 | 0.8 / 1.0 | 0.042 | 0.77 | 0.13 |
| `units_export_svc` | 83 | 78 | 216 | 0.013 | 84 | 0.53 | 0.0000 | 0.47 | 1.8 / 1.9 | 0.051 | 0.77 | 0.11 |
| `growth_export_svc` | 84 | 81 | 215 | 0.010 | 84 | 0.51 | 0.0000 | 0.48 | 1.0 / 0.9 | 0.037 | 0.72 | 0.17 |
| `trees_export_svc` | 42 | 16 | 212 | 0.031 | 84 | 0.58 | 0.0000 | 0.18 | 13.7 / 11.2 | 0.049 | - | - |

| pictures | mean grey | sd of grey | 99th percentile | pixels at 0 | neighbour correlation of the fine grain | single hot pixels | bright area (Otsu) | grey in the zone over the 99th percentile | grey on the labelled lines over the 99th percentile |
|---|---|---|---|---|---|---|---|---|---|
| REAL rose1_dvc (train, 25) | 69 | 49 | 202 | 0.008 | 0.32 | 0.0010 | 0.33 | 0.111 | 0.58 |
| `mesh_physics_dvc` | 50 | 27 | 129 | 0.018 | 0.39 | 0.0028 | 0.38 | 0.124 | 0.47 |
| `units_physics_dvc` | 51 | 29 | 138 | 0.018 | 0.40 | 0.0024 | 0.35 | 0.110 | 0.45 |
| `growth_physics_dvc` | 47 | 26 | 128 | 0.014 | 0.38 | 0.0030 | 0.33 | 0.115 | 0.37 |
| `meshnotwigs_physics_dvc` | 50 | 27 | 129 | 0.018 | 0.39 | 0.0028 | 0.38 | 0.124 | 0.47 |
| `trees_physics_dvc` | 28 | 18 | 86 | 0.125 | 0.27 | 0.0076 | 0.27 | 0.067 | - |
| `mesh_export_dvc` | 87 | 47 | 184 | 0.001 | 0.39 | 0.0002 | 0.48 | 0.133 | 0.71 |
| `units_export_dvc` | 87 | 48 | 191 | 0.001 | 0.41 | 0.0001 | 0.47 | 0.109 | 0.68 |
| `growth_export_dvc` | 85 | 46 | 184 | 0.001 | 0.39 | 0.0001 | 0.48 | 0.125 | 0.69 |
| `trees_export_dvc` | 30 | 18 | 80 | 0.006 | 0.26 | 0.0057 | 0.34 | 0.084 | - |

What differs at a glance:

- Capillaries. Real superficial capillaries are a fine, grainy texture of broken strokes, uneven in
  brightness, dimmer than the wide vessels (0.42 of their grey). Thin volume: thin, faint, smooth
  lines, right in brightness beside the wide vessels (0.40 to 0.49) but many too faint to see; between
  them the picture is black (between vessels 0.07 to 0.08 of the wide vessels' grey; real 0.18).
  Picture plane: a crisp, closed net of even lines nearly as bright as the wide vessels (0.72 to
  0.77), and a bright area of 0.47 to 0.49 of the picture against 0.25 to 0.35.
- Designs. mesh: polygons of uneven size; growth: the most regular honeycomb; units: open, branching
  twigs with bright knots where vessels dive, and no closed net. No real picture looks like units'
  twigs or growth's honeycomb at this pixel size; mesh is nearest.
- Wide vessels. Both instruments draw the trees bolder and more numerous near the fovea than the real
  pictures show them: arterioles of 9 to 15 um come out 2 to 3 px wide and as bright as the main
  branches, so the simulated field is full of "spokes" where the real one is capillary texture.
- Grain and background. Real pictures are grainy everywhere, also in the zone (neighbour correlation
  of the fine grain 0.34 to 0.46). Thin volume: smooth vessels (0.56 to 0.57) on black (0.08 to 0.10
  of the pixels at grey 0; real 0.00 to 0.02), in which single bright dots stand out; 12 of 128
  pictures have no noise at all. Picture plane: smooth (0.49 to 0.53), an even fine grain, no hot
  pixel, and 84 grey levels (real: 132 to 224).
- The avascular zone. Real: a soft-edged dark disc filled with grain, 93 to 127 um off the middle of
  the picture on average. Simulated: a sharp polygon edge, black with single dots (thin volume) or
  evenly grey (picture plane), in the middle of the picture (the deep ring 7 to 19 um off it).
- Deep pictures. Real: harsh, speckled, short bright strokes everywhere, and a plainly brighter ring
  of loops at the zone (grey on the labelled lines 0.58 of the 99th percentile). Thin volume: a dim,
  flat noise field in which the bed is barely seen (sd of grey 26 to 29 against 49; two to three times
  the hot pixels; labelled lines at 0.37 to 0.47); in 30 to 33 of 128 pictures the superficial vessels
  show through (draws without projection removal). Picture plane: a clean, even wire net with a
  sharp zone (labelled lines at 0.68 to 0.71), no speckle.
- Line artifacts. Rows or columns that stand out: 2 to 4 per real ROSE-1 picture, 5 to 7 per
  thin-volume picture, 1 to 2 per picture-plane picture.
- Brightness. Median grey: real 45 (ROSE-1), 59 (Giarratano), 87 (OCTA-500, both plexuses); thin
  volume 25 to 27; picture plane 78 to 83. The harness standardises every picture, so the level itself
  is not seen by a network; the relations above are.
- The real ROSE-1 pictures carry the device's slab icon in a corner; no simulated picture does.

What a network could use to tell simulated from real (and so may not carry over): the black
background and the dots of the thin-volume pictures; the closed, even net and equal brightness of the
picture-plane ones; the sharp edge of the zone; the missing grain; in the deep slab nearly
everything.

What would teach it something wrong:

1. That a capillary is a continuous bright line of even grey (picture plane): real capillaries are
   broken and uneven, and a threshold-like rule learned here will mark the brightest strokes only.
2. That a net is to be drawn where little or nothing is seen (thin volume, `all`).
3. That a vessel that looks like a capillary is "thick" (picture plane, from 9 um) and that pieces of
   capillaries are to be traced one here, one there (both `thin` policies).
4. That every large vessel is 2.3 px wide and that a vessel like its neighbour is not large (`large`).
5. That the deep label is a ring to be filled (every deep set).
6. That a second, displaced copy of a vessel is background (thin volume with motion, 19 pictures;
   picture plane, parts of 33 to 36 pictures by a pixel).
7. That a deep picture which shows the superficial trees is to be left unmarked there (30 to 33
   thin-volume deep pictures; harmless, the real label does the same).

## 8. Variety (task 6)

| pictures | mean grey: sd between pictures (between eyes / within an eye) | bright area (Otsu): the same | radius of the dark zone found in the picture, um: mean; sd (between eyes / within an eye) | its distance from the middle of the picture, um: mean (sd) |
|---|---|---|---|---|
| REAL giarratano (train, 21 regions) | 9.8 | 0.047 | - | - |
| REAL rose1_svc (train, 25) | 6.1 | 0.035 | 347; 61 | 121 (53) |
| REAL octa500 (train, 140; ILM-OPL) | 7.8 | 0.043 | 338; 54 | 93 (64) |
| REAL rose1_dvc (train, 25) | 7.7 | 0.037 | 269; 62 | 127 (52) |
| `mesh_physics_svc` | 9.0 (5.2 / 7.3) | 0.030 (0.019 / 0.024) | 457; 61 (58 / 19) | 59 (29) |
| `units_physics_svc` | 9.2 (5.7 / 7.2) | 0.035 (0.023 / 0.026) | 463; 50 (49 / 11) | 52 (32) |
| `growth_physics_svc` | 9.1 (5.7 / 7.1) | 0.023 (0.015 / 0.017) | 483; 70 (66 / 25) | 101 (54) |
| `meshnotwigs_physics_svc` | 8.9 (5.2 / 7.2) | 0.027 (0.017 / 0.021) | 467; 71 (69 / 16) | 67 (32) |
| `trees_physics_svc` | 5.5 (3.6 / 4.2) | 0.019 (0.012 / 0.014) | 736; 99 (83 / 53) | 216 (116) |
| `mesh_export_svc` | 7.6 (6.6 / 3.7) | 0.042 (0.038 / 0.018) | 313; 62 (60 / 14) | 45 (26) |
| `units_export_svc` | 5.8 (4.6 / 3.5) | 0.029 (0.025 / 0.014) | 408; 46 (46 / 5) | 24 (11) |
| `growth_export_svc` | 6.7 (5.7 / 3.5) | 0.031 (0.027 / 0.015) | 273; 55 (54 / 4) | 14 (10) |
| `trees_export_svc` | 3.8 (2.8 / 2.7) | 0.014 (0.013 / 0.007) | 540; 112 (83 / 76) | 148 (131) |
| `mesh_physics_dvc` | 15.8 (9.2 / 12.8) | 0.053 (0.026 / 0.046) | 276; 145 (87 / 115) | 39 (48) |
| `units_physics_dvc` | 15.9 (9.5 / 12.8) | 0.049 (0.026 / 0.042) | 204; 102 (65 / 78) | 46 (52) |
| `growth_physics_dvc` | 15.4 (8.6 / 12.8) | 0.052 (0.030 / 0.042) | 235; 133 (81 / 106) | 62 (72) |
| `meshnotwigs_physics_dvc` | 15.8 (9.3 / 12.8) | 0.052 (0.026 / 0.046) | 276; 145 (88 / 115) | 40 (49) |
| `trees_physics_dvc` | 16.9 (9.8 / 13.8) | 0.111 (0.065 / 0.090) | 31; 84 (38 / 75) | 186 (197) |
| `mesh_export_dvc` | 7.1 (6.0 / 3.8) | 0.045 (0.039 / 0.024) | 369; 74 (73 / 8) | 19 (9) |
| `units_export_dvc` | 5.5 (4.1 / 3.8) | 0.024 (0.014 / 0.019) | 268; 47 (46 / 7) | 11 (6) |
| `growth_export_dvc` | 6.0 (4.7 / 3.7) | 0.036 (0.029 / 0.022) | 317; 52 (51 / 5) | 8 (5) |
| `trees_export_dvc` | 4.9 (2.4 / 4.3) | 0.071 (0.034 / 0.062) | 19; 55 (26 / 48) | 201 (142) |

- Between eyes the sets vary about as real pictures do. Mean grey: sd 6 to 8 between real pictures
  (10 between the Giarratano regions), 5 to 7 between the eyes of a set. Bright area: 0.035 to 0.047
  real, 0.015 to 0.038 between eyes. Size of the zone (where the measure is trustworthy: the
  picture-plane superficial pictures and the labels): sd 46 to 60 um between eyes against 54 to 61 um
  between real eyes; the mean is the design's (growth 273, mesh 313, units 408 um; real 338 to 347).
  The deep ring: edge 281 to 387 um, sd 45 to 73 um, against 326 um, sd 76.
- The thin-volume instrument makes the zone look larger than it is (mesh 457 um against 313 um on the
  picture-plane pictures of the same eyes, units 463 against 408, growth 483 against 273): the
  capillaries next to the zone are too faint to bound it.
- Within an eye the four acquisitions share everything but the acquisition: one `large` label and one
  deep label per eye in the thin-volume sets. A set is 32 anatomies seen four times, not 128. The
  picture-plane acquisitions of an eye are near copies (mean grey sd 3.5 to 3.7 within an eye; the
  sampler draws little); the thin-volume ones differ more than real scans do (superficial 7, deep 13
  against 6 to 8 between real pictures), by noise-free scans at one end and scans with a tenth of the
  lines displaced at the other.
- No two eyes are copies (no identical picture or label between eyes, but the black pictures of
  `trees_physics_dvc`). Exact copies within an eye: the three pairs of section 6.
- What does not vary and does in real scans: the place of the fovea (always the middle; real 93 to
  127 um off), the field (always 3 mm at the fovea of a healthy eye), the eye's side but for the
  mirror. With training windows of 88 to 96 px this is of little weight.

## 9. The colleague's account: what holds, what does not

Holds (measured again or shown by other means): the 18 folders, sizes, names, split and harness
check; the seeds and the sampler's draws; the mirror; the offsets of a tenth of a pixel with their
signs, and the nine acquisitions that fail the whole-pixel test, exactly; the label fractions,
skeleton lengths and stroke widths of its tables (as they were before the change); that units'
`large` holds a little more than the others'; that the pilot's two rules do not ask whether an
acquisition shows a vessel; the pictures that show vessels twice (4 acquisitions of the thin-volume
instrument; parts of 69 of the picture-plane one, where the second volume is displaced); that the
trees-only deep labels are empty; the prototype copies (110 files, checksums unchanged; the
instrument files identical to the designers'); that the stored files are what the code gives (eye
6001, nine combinations, bit for bit).

Does not hold:

1. The centre lines were not one pixel wide (`sets.md`, section 3.3: "joined by a line one pixel
   wide"), and the line lengths quoted were counted on the thick lines (mended; section 2).

Was not said, or not in its size:

2. The 12 "clean scans" of each thin-volume set are pictures without any noise, and two clean draws
   of one eye are the same file (three pairs per set).
3. The capillary lines of `thin` are dashes (two to four times the pieces of the real lines).
4. The deep label grown by one pixel fills its ring (75 to 86 %; real 38 %). `sets.md` gives the length
   (three times the real) and the pixel fraction (twice), not that the target becomes a band.
5. How much of the thin-volume labels lies on what the pictures show poorly (section 4.2), and how
   much the motion sampler displaces: 2 % of all scan lines by a pixel or more, most of it in 19
   acquisitions, single lines by up to 262 um along an axis (30 um times a motion strength of 8.7,
   as `sets.md` gives the rule).
6. The presets and the prototypes' label constants rest on ROSE-1 test pictures and labels (and
   Giarratano test labels); and `sets.md` and `meta.json` quote label fractions of the test parts,
   which the protocol asks not to measure.
7. The trees-only deep sets are kept "as the floor of the deep test"; I call them not fit (section 1).

## 10. For the training runs

- Train the 9 superficial sets with `--tests giarratano,rose1_svc,octa500_3m`, the 7 deep sets that
  have a label with `--tests rose1_dvc`, and leave `trees_physics_dvc` and `trees_export_dvc` out. If
  hours are short, the order of section 1. By the protocol's times (section 6: four U-Net runs in 16
  minutes under load) a superficial set with three tests is about 12 minutes per seed for the U-Net
  and a deep set 4; the full-resolution network costs three times that.
- Use the development mode first (`--dev`, protocol section 9.4): 16 sets are compared, and a choice
  among them made on test rows is fitted to the test parts.
- Two or three seeds per set; a difference under a point of Dice between two sets is nothing
  (protocol, section 11, point 7). mesh against mesh without twigs is such a pair by construction.
- Which comparison answers what:
  - capillary designs against each other: within one instrument, the three superficial tests; clean
    (same eyes, acquisitions and label rules; in the thin-volume pictures a design also brings its
    own layers, and with them another background: section 5);
  - how much capillaries matter: trees only against the designs, within one instrument, superficial
    only. On OCTA-500 the label is the same in both (`large`), so the difference is the picture
    alone; on Giarratano and ROSE-1 the trees-only label holds no capillary, so the difference is
    label and picture;
  - instruments against each other: only on OCTA-500 is the label one rule for both. On Giarratano and
    ROSE-1 superficial the instruments bring their own label policies; a difference there may be the
    policy (above all `thick` from 9 um in the picture-plane sets, and `all` on faint capillaries in
    the thin-volume sets);
  - the deep test: the ring (section 4.3), for every set alike, and not on an equal footing for the
    two instruments.
- OCTA-500: every superficial set shows the superficial slab, the test pictures project both
  plexuses (inner limiting membrane to outer plexiform layer). The harness warns of it and `sets.md`
  names it; the mismatch is the same for every set of the pilot.
- Say with every ROSE-1 row that the instruments were fitted on statistics of all 39 ROSE-1 pictures.
- Before the deep test is used for more than this: a deep rule that traces what a grader would trace
  and marks only what the acquisition shows, set from the training part, for both instruments alike.

## 11. Limits of this check

- No network was trained. Whether a fault named here costs a point or ten is not known, and what a
  network makes of the deep label is a prediction.
- The whole chain was run again for one eye only (6001, the eye whose networks were kept). That the
  other 31 eyes were made by the same code is taken from the records and from the measurements on
  the files (registration, fairness), not from a second run.
- "Shown by the picture" is one measure (centre line against local median) and my eyes on six
  samples per set. It ranks sets and labels and cannot tell a label that lies partly on nothing from
  one that lies on faint vessels; its unit is not a share of vessels.
- The size of the zone found in a picture is not trustworthy for the thin-volume pictures (the
  measure needs a zone darker than half the picture's median); for the deep slab the zone was
  measured from the labels and its visibility by another measure (`08c_zone_contrast.py`).
- Registration in fractions of a pixel is right to about 0.06 px; in bands it is a count of whole
  pixels and unreliable for sparse labels, which the table leaves out.
- The prototypes themselves (capillary designs, instruments, their samplers) were not checked; the
  engineer's and the designers' reports stand for them. What a design's vessels are like was looked
  at, not measured against anatomy. Which pictures the designers used was read from their code and
  texts, not traced through every fit.
- Validation and test parts of the real sets were not opened, so nothing here says how the sets will
  score.

## 12. Scripts, outputs, time, disk

| script (`pilot/check/`) | what it does | output (`pilot/check/out/`) |
|---|---|---|
| `checklib.py` | paths, readers, length of lines | |
| `00_selftest.py` | the registration measure on known moves | `logs/00_selftest.log` |
| `01_format.py` | files, PNG headers, values, names, split, identical files | `format.json` |
| `02_harness_check.sh` | the harness's own check of every set | `harness_check/` |
| `03_registration.py`, `03b_registration_table.py` | offsets, mirror, bands | `registration/`, `registration_table.md` |
| `04_policies.py`, `04b_ring_cover.py`, `16_baseline_lines.py` | what the labels mark, real and simulated; the baseline sets' lines | `policies.json`, `ring_cover.json`, `baseline_lines.json` |
| `05_fairness.py`, `05b_motion_from_records.py` | same eyes, acquisitions, rules; displaced scan lines | `fairness.json`, `motion.json` |
| `06_overlays.py` | every label over its picture, six samples per set | `sheets/overlay_*.png` |
| `07_deep_identity.py`, `07b_same_acquisition.py` | the deep label and its picture | `deep_identity.json`, `same_acquisition.json` |
| `08_visibility.py`, `08c_zone_contrast.py` | do labels mark what pictures show; is the zone seen | `visibility.json`, `zone_contrast.json` |
| `09_look.py`, `10_sheets_beside_real.py` | look and variety in numbers; sheets beside real pictures | `look.json`; `sheets/look_*.png`; restricted: `check_rose_*.png` |
| `11_fix_thin_lines.py`, `13_update_meta.py` | the change of section 2 | `fix_thin.json`, `thin_before_fix/`, `before_fix/` |
| `12_reproduce_6001.py` | the colleague's code again on eye 6001 | `reproduce_6001_*.json` |
| `14_report_tables.py`, `15_write_report.py` | the tables of this file; this file from `check_template.md` | `report_tables.json` |

The long scripts (registration, policies, overlays, visibility, look, the mend) skip what exists and
write as they go; the others take under two minutes and are simply run again. Logs: `check/logs/`;
measurements of before the change: `out/before_fix/`. Scripts that read
real data run with the harness's interpreter (`eval/venv/bin/python -I -B`, loaders only, nothing
written under `eval/`); the others with `/opt/vev/bin/python -I -B`. One process at a time throughout;
the largest was the rerun of the thin-volume render for eye 6001 (1.12 GB). About an hour and a
quarter of computing in all. Disk: the 18 sets hold 198.9 MB (200.0 MB before the lines were
thinned); `pilot/check/` 45 MB (sheets, measurements, and 17 MB of labels as they were); the two
restricted sheets 2.6 MB. No ROSE picture or label is under `pilot/`; the only pictures of
this check that show ROSE-1 are `restricted/_sheets/pilot/check_rose_svc.png` and `check_rose_dvc.png`.
