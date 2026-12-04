# Running log: engineering trial of the two OCTA instrument prototypes

Kept by the engineering judge. Newest entries at the bottom. Times are machine time (UTC) on 2026-12-03.
Every entry says what was run, why (the hypothesis or question), and what came out.
Deliverable: ../engineering.md. Working copies of the prototypes: physics/ and export/ beside this file.

## 01:38 Start

- Machine at start: 4 cores, load average 5.9 (other jobs of the same session are running: a
  measuring judge, a panel judge, a network builder, an evaluation job), 12.9 GB of memory available,
  14 GB of disk free. Consequence: every timing I take is on a loaded machine; I note the load beside
  each timing and run one process at a time.
- Plan: (0) read both designs, the designers' own summary, the evidence files and the harness
  protocol; (1) copy both prototypes; (2) run on the capillary designers' networks; (3) determinism;
  (4) labels; (5) code reading and data-use audit; (6) parameters; (7) randomisation; (8) package fit
  and cost; (9) room for later; (10) write engineering.md.

## 01:40 Read: both designs, the designers' summary, harness protocol (sections 2, 3, 6, 9.3), the restricted rules

Copied `physics/proto` and `export/proto` to `engineering/physics/proto` and `engineering/export/proto` (byte copies;
the designers' folders are only read). Sizes: thin-volume 3,913 lines of Python in 21 files, of which the model is
`octa_instrument.py` (969 lines) + `labels.py` (245) and the labels need `channels.py` (137) and `measure.py` (455);
export 4,503 lines in 30 files, of which the model is `instrument.py` (729) + `raster.py` (295) + `labels.py` (259) +
`randomise.py` (111) + `presets_fitted.json`.

First things seen in the code that I will test (hypotheses, each to be confirmed or dropped by a run):

- H-E1 (export): position-dependent layer boundaries cannot be given. `Scene` takes a layer object with
  `boundaries()` = two flat depths and `slab_of(depth)`; `raster.split_at_depths` cuts at flat depths; the preset's
  `slab_rule` is a text string that no code reads (grep: defined, never used), so the three devices cut the same slabs.
- H-E2 (export): `_rng(seed, stream)` hashes the stream name by `sum(ord(c) * (i + 1))`. Two streams with the same sum
  would share one random field. To enumerate over the stream names the code uses.
- H-E3 (export): `randomise.draw` says "every draw is made whatever `amount` and `only` are, so that a seed means the
  same scan at every setting", but `rng.uniform(...) if rng.random() < rate * amount else 0` draws the second number only
  when the first passes, and `rng.poisson(lam * amount)` uses a different number of raw draws for different lam.
  Prediction: the motion and tails factors of one seed change with `amount` and with `population`.
- H-E4 (export): the presets live twice, as Python defaults in `instrument.py` and in `presets_fitted.json`, which
  silently overrides them at import; the two differ (beam 11.8 against 8.6 um on Triton and PLEX, axial gate 18 against
  0 um, removal rule). A missing JSON file gives other pictures without any message.
- H-P1 (thin volume): the volume is a module constant, 45 um above to 205 um below the ILM (50 bins of 5 um), and
  the lumen loop skips bins beyond it even with `outer=True`. Prediction: where the retina is thick (disc rim: the
  designs put vessels down to 0.30 to 0.44 mm) deep vessels vanish, and deep slabs can be empty.
- H-P2 (thin volume): the labels are drawn at the undisplaced position of the network (`labels._draw` knows no scan
  offsets), so when B-scans are displaced by motion the label does not follow the picture; `displacement_um` is given as
  a map instead. To measure, and to compare with the export prototype, which says its labels follow.
- H-P3 (thin volume): `labels.make(..., centre=(0, 0))` defaults to the fovea; a field elsewhere needs the centre passed
  a second time (render has its own `centre`). A forgotten argument would give labels of the wrong place without error.
- H-P4 (thin volume): labels of a randomised preset need a new response table (15 straight vessels = 5 renders of the
  whole field); `labels.make` recomputes it when no table is passed. Cost to measure.
- H-B1 (both): per-segment Python loops (PIL polygons in export, the capsule loop for wide vessels in the thin volume):
  cost should rise roughly in proportion to the number of segments; the designs' networks have 66,000 to 459,000 segments
  against 22,000 to 72,000 of the stand-ins.

## 01:44 The networks the prototypes are given (tools/look_networks.py -> out/look_networks.txt)

15 networks of the three capillary designs: 2 foveal 3 mm fields, one 6 mm, one 3 mm field 6 mm from the fovea
(temporal superior), one 4.5 mm field on the disc, each. 66,527 to 458,913 segments, median segment length 7 to 15 um
(stand-in: 46 um). All have speeds (mesh: 153 to 568 unsolved, NaN; 735 to 2,485 exactly zero), extra columns
(`pressure`, `role`, `strand`, `path`, `unit`, `link`, `edge`, `arterial_side`, `exact`, `tree_node`, `lowered`), and
node depths that follow their own layers: down to 0.17 to 0.22 mm at the fovea, 0.24 to 0.30 mm in the 6 mm field,
0.30 to 0.44 mm at the disc. Layer descriptions differ per design: mesh and units ship `PREFIX_layers.npz` (different
keys), growth an object `Layers(anat, seed)`.

Decision on layers (one adapter, `tools/eng_lib.py`, no change to either prototype):
- `GridLayers` reads each design's layers onto a grid and offers `boundary(name, x_mm, y_mm)`; the thin-volume prototype
  accepts it in place of its own `LayerModel` (duck typing; it also reads `depths_um["BM"]` and `uniform_reflectance`).
- The export prototype cannot take it (H-E1). For it, `flat_depth_nodes` maps every node's depth so that the device's
  local slab boundaries (the same three rules both designs quote: Lavia 2019, Li 2018, Zeiss) land on the prototype's flat
  91 and 200 um. This is 15 lines outside the prototype; the slab rule lives in my adapter, not in the prototype.
- A second mode, "asis", gives each prototype the raw network as delivered (thin volume: its designer's flat layers
  with a pit; export: raw depths against 91 and 200 um), on a few networks, to see what an unprepared user gets.

First two runs (units_fovea3, AngioVue 3 mm, seed 1, load average 7.3 to 7.9 on 4 cores):
- export: scene 8.6 s (4.2 CPU s), acquisition 5.8 s (2.8 CPU s), all labels with fine grid 18.1 s (8.7 CPU s),
  peak 1,150 MB (594 MB before the labels). 87,002 segments in the field.
- thin volume: render 46.9 s (24.0 CPU s), labels of three slabs 18.9 s (11.0 CPU s), peak 1,122 MB. 89,268 segments.
Both pictures look sane (sheet out/try/_sheet_try.png): zone dark, vessels where the network has them.

A sequential queue (`tools/queue.sh`, lines in `out/queue.txt`, log `out/queue.log`) now runs my jobs one at a time and
waits for 3.5 GB of free memory before each. Batch 1: 3 designs x 3 presets at the fovea, 3 mm, both prototypes.

## 01:55 A failure of my own adapter, not of a prototype

The three export runs on the growth network failed in two seconds with `KeyError: 'faz'`. Cause: my adapter builds the
growth design's `Layers(anat, seed)`, and that code calls the engine's private `plexus._faz_outline(q, anat["faz"])`,
whose argument is now the whole `anat` in the repository. Nothing of the instrument was reached. Fixed in
`tools/eng_lib.py` (the zone dict is given under both names); the three records were moved to
`out/matrix/adapter_failures.jsonl` and the runs queued again. Worth a line for whoever merges: the growth
prototype depends on a private function of the engine that has already changed under it.

Check of the adapter (all three designs, 3 mm fovea): the capillaries of the intermediate bed lie on the IPL/INL
border of the design's own layers (median offset +0.6 to +3.2 um, 5th to 95th percentile -8 to +11 um), those of the
deep bed on the INL/OPL border (median -1.0 to +2.0 um). So the layer objects I hand to the prototypes are the ones the
networks were built in. Consequence to keep in mind: AngioVue's cut 9 um above IPL/INL passes through the upper
fringe of the intermediate bed, as it does in a real eye.

## 02:08 Batch 1 done (3 mm at the fovea, 18 runs); determinism; public labels; an environment trap

**Runs on the designs' 3 mm foveal networks (`out/matrix/runs.jsonl`; table with `tools/matrix_table.py`).**
All 18 runs finished and every picture is finite, 8 bit, of the device's size (304, 320, 300 px), no empty slab.
Load average 5.5 to 7.5 on 4 cores throughout, so wall times are about 1.5 to 2 times the CPU times.
- export (87,000 to 88,000 segments in the field; growth 50,000): scene 5.5 to 7.4 s, one acquisition of four pictures
  3.0 to 4.7 s (2.0 to 2.9 CPU s), all labels with the fine grid 12 to 19 s (7.2 to 9.7 CPU s); peak 0.92 to 1.14 GB.
- thin volume (89,000 to 90,000; growth 50,000): render 23 to 41 s (17 to 23 CPU s), labels 8 to 18 s
  (6 to 11 CPU s); peak 0.92 to 1.11 GB.
- H-B1 (cost follows the number of segments) is only half right. Thin volume: 22 CPU s with 50,000 segments and
  21 to 23 CPU s with 90,000, so its time is in the volume (noise fields, filters), not in the rasteriser.
  Export: scene and labels do grow with the segments (labels 6.7 CPU s at 50,000, 7.2 to 9.7 at 87,000).

**Determinism (`tools/determinism.py`, units_fovea3, AngioVue 3 mm, seed 7; `out/determinism/`).**
- Two fresh processes with different PYTHONHASHSEED: all arrays byte-identical. export: 82 entries (4 pictures,
  4 linear, 3 noise-free, 71 labels incl. fine grid). thin volume: 101 entries (4 pictures, decorrelations, signals,
  the labels of 3 slabs, the event list).
- The same call after other work in the same process (other seeds, a randomised acquisition, another preset; for
  export on a Scene that had been used with a defocused beam): byte-identical for both. Network tables untouched.
- One slab alone gives the same picture as with the other slabs, for both. But in the thin volume the picture of a
  slab changes when `outer=True` is passed (needed for the "retina" slab): the noise is drawn for the whole volume, and
  a taller volume gets other numbers. A seed is one acquisition only for one value of `outer`. New finding.
- Independence between seeds on a field without vessels (92,416 px): r = 0.001, -0.004, -0.003 (thin volume, three
  slabs); 0.017, -0.005, -0.007 (export; the 0.017 of the superficial slab is the shared pit profile of the mean, not
  shared random numbers). Speckle on wide vessels between seeds: r = 0.027 (thin volume, 8,032 px), 0.021 (export,
  13,515 px). Independent.
- Slabs of one acquisition: in the thin volume the picture of all beds correlates 0.99 with the maximum of the
  superficial and the deep picture (one volume, as in a device). In the export prototype the same correlation is
  0.002 on an empty field: each slab gets a background of its own stream. Vessels and their speckle are shared between
  the slabs of an export acquisition, the background is not. Matters if several slabs of one scan are used together.
- H-E2 (hash collisions between random streams): dropped. The 76 stream names the code uses with up to 16 layers
  give 76 different sums. The hash is still home-made and would collide for other names; `numpy.random.SeedSequence`
  with a tuple would be safe.
- H-E3 confirmed: `randomise.draw` promises that a seed is the same scan at every `amount` and population; of 200
  seeds, the motion factor differs between amount 1 and 0.5 in 32, and between "clinic" and "healthy" in 39. Cause: the
  draws that follow a rate test are made only when the test passes.
- New: the export Scene keeps every noise-free layer signal per (layer, beam width, fast axis) and never drops one.
  After four acquisitions with three beam widths the cache held 96 arrays of 6.6 MB (630 MB). Every randomised
  defocus is a new beam width. To be measured in the randomisation run (prediction: memory grows by about
  200 MB per defocused acquisition at 3 mm).

**Public labels, measured by me (`tools/public_labels.py`, `tools/label_measures.py`; `out/public_labels.json`).**
Median over pictures (quartiles); pixel 9.87 um; length = skeleton, or the line itself where the label is a line.
| set | n | pixel fraction | length mm/mm2 | stroke width px (area / length) |
|---|---|---|---|---|
| Giarratano, every visible vessel | 55 | 0.453 (0.326 to 0.479) | 28.0 (20.6 to 29.4) | 1.64 (1.59 to 1.69) |
| OCTA-500 3 mm, large vessels (provisional copy) | 200 | 0.065 (0.060 to 0.073) | 2.82 (2.57 to 3.05) | 2.35 (2.26 to 2.46) |
| ROSE-1 superficial, thick | 39 | 0.150 (0.133 to 0.167) | 5.80 (5.09 to 6.80) | 2.55 (2.48 to 2.70) |
| ROSE-1 superficial, thin (lines) | 39 | 0.079 (0.064 to 0.100) | 9.36 (7.65 to 12.3) | one pixel |
| ROSE-1 superficial, gt (thick or thin) | 39 | 0.204 (0.172 to 0.215) | | |
| ROSE-1 deep (lines round the zone) | 39 | 0.009 (0.006 to 0.011) | 1.10 (0.71 to 1.30) | one pixel |
Half of the thin label lies inside the thick label (0.50, quartiles 0.40 to 0.60): the thin label carries the centre
lines of the wide vessels too; outside the thick label it has 4.0 mm/mm2 (2.9 to 6.4). The deep label lies in a ring:
5th, 50th, 95th percentile of the distance from the picture centre 25, 47, 63 px.
These agree with the numbers both designers quote (thick 5.8 to 5.9, thin 9.4 to 10.0, deep 1.07, Giarratano 0.453).

**An environment trap, not a fault of either prototype.** My first run of the label measurement died with a
segmentation fault. A 1-bit PNG read with Pillow 13 becomes a numpy bool array whose bytes are 255, and
scikit-image 0.26 `skeletonize` crashes on it. Reading through 8-bit grey avoids it. Both prototypes' measurement
scripts call `skeletonize`; the package would need the same care. Also found: my first queue script printed
"status 0" for every job (the date command reset `$?`); the crash was only seen because the output file was missing.
The queue was restarted with a corrected script (`tools/queue2.sh`), jobs re-ordered so that the slow thin-volume
runs come early.

**Parameters counted (`tools/parameters.py`, classes are my reading of code and design tables).** Thin volume:
112 numbers that shape pictures or labels (20 published, 10 derived from published, 41 fitted on pictures, 41 assumed),
plus 11 numerical settings. Export: 136 (18 published, 11 derived, 47 fitted, 60 assumed), plus 8 settings.

## 02:14 Labels of the export prototype against its picture (`tools/registration.py`, `out/registration_export.json`)

Question: is every label registered to the picture (offset in pixels, both axes, flips), and does it follow B-scans
that motion displaced? Method: noise-free picture of a slab against each label at shifts of -6 to 6 px in both axes,
peak refined by a parabola; the same for the label flipped and transposed (seven orientations).

- Orientation: right. Correlation at the true orientation 0.28 to 0.92 (lines lowest, lumen highest), at the best of
  the seven others 0.03 to 0.15. Only the zone labels cannot tell (a round zone at the centre looks the same flipped).
- Offset: every block-reduced label (lumen, centre line, visible, policies, beds, kinds, calibre) lies +0.09 to
  +0.15 px below and right of the picture, in both axes and both presets (Triton, one volume; AngioVue, two merged).
  The one label taken by subsampling, `visible_kind`, has offset 0.00. Cause read from the code: the picture is
  sampled at fine pixel 4k + 2 of each block of 4 (`raster.Grid.sample_index`), whose centre is half a fine pixel
  (1/8 px, 1.2 um at 3 mm) from the centre of the block that the labels average. A real, constant, harmless 1/8 px.
- Displaced B-scans (Triton, one volume, steps enlarged to 30 um SD, motion x 4: 253 of 320 rows displaced by
  2.7 px on average): offset between label and picture 0.14 px in the displaced rows and 0.14 px in the others,
  largest block 0.19 px, for lumen, visible, centre line, ROSE thick and ROSE thin. The labels follow the picture,
  as the design says (section 5).
- Two merged volumes with displacement (AngioVue): the soft lumen label is the mean of the two displaced maps and
  keeps r = 0.93 with the picture; centre lines and policy labels are drawn in the geometry of the first volume only
  (stated in `labels.py`), and `doubling_um` (mean 20 um, max 39 um in this draw) says where the two disagree.
- Artifact maps: in the motion draw every row of the picture changed and every row is marked (displacement map);
  no row changed without a mark. (Not a sharp test: a step displaces all rows after it.)
- One thing the test showed about the model, not the labels: a displacement step in the export prototype lasts
  until the next step (two steps here: rows 67 to 285 are 2.5 px off, rows 286 to 319 by (1.0, 4.0) px); in the
  thin-volume prototype an offset is held for 2 to 11 lines and then returns.

## 02:20 Labels of the thin-volume prototype against its picture (`out/registration_physics.json`)

Same method as for the export prototype (noise-free picture against each label at shifts; units_fovea3).

- Orientation: right (true orientation r = 0.22 to 0.90; best of the seven others 0.03 to 0.08).
- Offset of the labels drawn as strokes (lumen, visible, the policies with strokes, kind, bed): -0.05 px in both axes
  on Triton, -0.09 to -0.10 px on AngioVue (the label lies above and left of the picture). Two causes read from the
  code and matching the numbers: Pillow cuts line coordinates down to whole numbers, half a fine pixel of the
  8-times finer drawing grid = 1/16 px; and on AngioVue the box that stands for the beam's travel during an A-scan is
  4 fine pixels wide, an even number, which `uniform_filter1d` centres half a sample off (1 um, 0.1 px along the fast
  axis of each of the two volumes, 0.05 px in each axis after merging). Triton's box is 3 wide: no second term.
- **Offset of the one-pixel line labels (`centreline.line`, `rose_thin`): -0.46 to -0.60 px in both axes, on both
  presets and all three slabs.** These are drawn straight on the label grid with the same coordinate rule
  (position - 0.5, then cut down by Pillow), so every line sits half a label pixel (5 um) up and left of its vessel.
  Not stated anywhere; a fault for any centre-line score with a tolerance of one pixel. The export prototype draws
  its lines on its fine grid without the -0.5 and has no such shift (+0.09 px like its other labels).
- **Displaced B-scans (H-P2 confirmed).** Triton, one volume, displacement enlarged to 40 um and 6 events: 42 rows
  displaced by 3.9 px on average. In those rows the lumen label lies 3.9 px from the picture (largest block 5.0 px),
  and its measured offset equals the planted one to 0.1 px: the label stays where the vessel is in the eye, the
  picture moves. Rows that were not displaced: 0.07 px. Same for `visible`. The design does not say so; it lists
  "offset of every scan line" among the artifact labels (`displacement_um`, here up to 38 um), with which the labels
  of a one-volume device could be shifted row by row afterwards. For merged volumes that map is the mean of the
  two volumes' offsets and cannot be used that way.
  At nominal settings this touches about 6 of 304 to 320 lines per volume by up to 1 px (Triton) or 3 px (AngioVue).
- Artifact maps: the picture with motion differs from the one without in 46 rows; the maps mark the same 46 rows.
- Zone labels: correlation with the dark of the picture is 0.11 to 0.22 at every orientation, so this method
  cannot give their offset (same for the export prototype).

## 02:17 Second fault of my adapter: the growth design lowers its beds under wide vessels

(Clock note: the two entries above were written at 02:12 and 02:14 by the machine's clock, not 02:14 and 02:20.)

The first export run on the growth network away from the fovea reported 10 % of its segments below both slabs.
Cause: the growth design pushes every bed down where a wide vessel bulges into the retina and stores the amount per
node (`lowered`: 30 % of the nodes of that field, 95th percentile 89 um, up to 225 um), but its layer object
`Layers.boundaries(x, y)` returns the boundaries without it. With the raw depths the share of segments below
"OPL/ONL + 9 um" is 8.2 % (temporal field), 2.9 % (6 mm), 0.7 % (disc), 0.05 % (3 mm fovea); with `lowered` taken off
it is 0.00 to 0.02 %, and the beds lie on their boundaries again (intermediate bed -8 to +8 um, deep bed -3 to +2 um).
Decision: `eng_lib.load` now gives both prototypes the growth nodes at depth minus `lowered` (mode "design"); the raw
tables stay for mode "asis". The six growth runs at the fovea and the three export runs of the temporal field are
queued again; in the tables the later record of a run replaces the earlier one.
For whoever writes the specification: the layer object that the instrument is given has to contain everything that
moves a bed in depth. Neither prototype can find out by itself that a bed was moved: the export prototype dropped the
segments in silence, the thin volume would have shown them in no slab.

## 02:22 First look at a field away from the fovea: the export prototype loses wide vessels from the superficial slab

Sheet `out/sheets/temporal3_units.png` (units network, 3 mm field 6 mm temporal superior, both prototypes, three devices).
In the export AngioVue superficial picture the arcade vessels are missing or in pieces; they are in its deep picture.
The thin-volume pictures show them in both slabs.

Hypothesis: the export prototype sorts a segment into the slab that holds its axis (segments are cut only where the
axis crosses a boundary); in thin retina a vessel of 60 to 120 um has its axis below AngioVue's cut (9 um above
IPL/INL, about 55 um there) while its lumen fills the slab above.
Test without rendering (`tools/wide_in_slab.py`, `out/wide_in_slab.json`): of the length of vessels with a lumen of
20 um or more, the share whose axis lies below the superficial slab of each device, per network:
- 3 mm at the fovea: 0.00 in all nine cases. The simplification costs nothing where the presets were fitted.
- 6 mm at the fovea: 0.00 to 0.04.
- 6 mm temporal superior: AngioVue rule 0.10 (mesh), 0.39 (units), 0.40 (growth); Triton 0.02 to 0.13; Zeiss 0.02 to 0.03.
  In 79 to 88 % of that length the lumen reaches at least 5 um up into the slab.
- disc: mesh 0.26 (AngioVue), 0.09 (Triton), 0.35 (Zeiss, and 0.27 lie below the deep slab too, so the export
  prototype draws them nowhere); units and growth 0.00 to 0.02.
Confirmed. A fault of the layered design outside the fovea: up to 40 % of the wide-vessel length is drawn in the wrong
slab or not at all. The stand-in networks could not show it (all their wide vessels sit at 45 um).
The thin-volume prototype has the mirror fault in its labels only: `labels.in_slab` also sorts by the middle of the
axis, so such a vessel is in the superficial picture but not in the superficial label. To be measured
(`tools/misc_physics.py`).

## 02:30 Policy labels of the export prototype against the public labels; harness layout

`tools/policy_stats.py export` (six foveal 3 mm networks: two eyes of each capillary design; AngioVue 3 mm, seed 1;
`out/policy/policy_export.json`). Median (quartiles) over scenes; public values from the 02:08 entry.

| label | measure | public | export prototype |
|---|---|---|---|
| Giarratano (91 px regions) | pixel fraction | 0.453 (0.326 to 0.479) | 0.662 (0.587 to 0.722) |
| | length mm/mm2 | 28.0 | 24.5 |
| | stroke width px | 1.64 | 2.70 |
| OCTA-500 large | pixel fraction | 0.065 (0.060 to 0.073) | 0.087 (0.069 to 0.104) |
| | length mm/mm2 | 2.82 | 2.62 |
| | stroke width px | 2.35 | 3.31 |
| ROSE-1 thick | pixel fraction | 0.150 | 0.239 |
| | length mm/mm2 | 5.80 | 7.80 |
| | stroke width px | 2.55 | 2.98 |
| ROSE-1 thin | pixel fraction | 0.079 | 0.117 |
| | length mm/mm2 | 9.36 (7.65 to 12.3) | 12.4 (12.3 to 12.5) |
| ROSE-1 gt (thick or thin) | pixel fraction | 0.204 | 0.336 |
| ROSE-1 deep | pixel fraction; length | 0.009; 1.10 | 0.013; 1.28 |
| ROSE-1 deep | distance from the centre, 5th / 50th / 95th percentile, px | 25 / 47 / 63 | 60 / 121 / 179 |

Reading: lengths are near, strokes are too wide, so every pixel fraction is 34 to 65 % above the public one (the harness
protocol, section 9.3: pixel fractions decide much of the Dice). The visible mask, which is the Giarratano policy, covers
0.66 of the pixels where the grader marked 0.45. The thin label is pinned to 10.0 mm/mm2 by construction (the widest
capillaries are chosen until that length is reached), yet measures 12.4 mm/mm2: reduced from the fine grid with "any",
the line is two pixels thick at steps. Only 0.20 of the thin label lies inside the thick one (ROSE-1: 0.50): the wide
vessels' own centre lines are missing from it. The deep label is spread over the whole field, not a ring round the zone,
as its designer said.
Harness check: the three sets written in the layout of protocol section 6 (`out/policy/simset_export_{svc,inner,dvc}`)
pass `evaluate_simulated.py --check-only` (giarratano, rose1_svc, rose1_dvc from the svc set with a slab warning;
octa500_3m from the inner set; rose1_dvc from the dvc set). For `labels/thin` I had to join the prototype's thin label
with its centre lines inside the thick label, because the layout wants the wide vessels' centre lines too.
Weight of one 3 mm scene: 4 pictures of 69 kB as PNG; all 67 label arrays 110 MB raw, 8.1 MB as compressed npz;
the five policy labels as PNG 2 to 14 kB each.

## 02:33 Policy labels of the thin-volume prototype; both side by side (`tools/compile_labels.py`)

Same six scenes, same measures (`out/policy/policy_physics.json`). Median over scenes.

| label | measure | public | thin volume | export |
|---|---|---|---|---|
| Giarratano (91 px regions) | pixel fraction | 0.453 | 0.523 | 0.662 |
| | length mm/mm2; stroke px | 28.0; 1.64 | 25.2; 2.07 | 24.5; 2.70 |
| OCTA-500 large | pixel fraction | 0.065 | 0.086 | 0.087 |
| | length mm/mm2; stroke px | 2.82; 2.35 | 2.61; 3.33 | 2.62; 3.31 |
| ROSE-1 thick | pixel fraction | 0.150 | 0.125 | 0.239 |
| | length mm/mm2; stroke px | 5.80; 2.55 | 4.14; 3.05 | 7.80; 2.98 |
| ROSE-1 thin | pixel fraction; length mm/mm2 | 0.079; 9.36 | 0.108; 12.4 | 0.117; 12.4 |
| ROSE-1 gt | pixel fraction | 0.204 | 0.227 | 0.336 |
| ROSE-1 deep | pixel fraction; length mm/mm2 | 0.009; 1.10 | 0.122; 14.3 (no such policy: its thin rule on the deep slab) | 0.013; 1.28 |
| share of thin inside thick | | 0.50 | 0.15 | 0.20 |

- Both give the OCTA-500 label the right length with the cut of Kreitner (lumen 19.8 um) and strokes a pixel too
  wide (3.3 against 2.35 px), so a third too many pixels: both draw the apparent width of the vessel where the public
  label is a pen stroke. The harness protocol (9.3) names exactly this as the cheapest gain; neither took it.
- Thin volume: nearer on Giarratano (0.52) and on the ROSE-1 union (0.23 against 0.20); its thick label has too little
  length (4.1 against 5.8 mm/mm2: its cut at a lumen of 15 um is too high for these networks) with strokes half a
  pixel too wide. It has no policy for the ROSE-1 deep label at all.
- Neither puts the centre lines of the wide vessels into the thin label (0.15 and 0.20 inside thick, ROSE-1 0.50).
- All of this is on networks whose capillary density and lumens are not final, and with instruments whose capillary
  brightness the measuring judge finds too low (thin volume) and too high (export): the visible mask follows both.
Harness check: the thin-volume sets pass `--check-only` too. One 3 mm scene of it weighs 63 label arrays, 10.3 MB
raw, 1.15 MB as compressed npz (it has no fine grid); pictures 72 to 77 kB as PNG.

## 02:38 Is the label "visible" what is above the noise? (`tools/visible_check.py`, `out/visible_*.json`)

One scene (units_fovea3, AngioVue 3 mm, nominal noise, no motion), 20 noise seeds for the export prototype, 8 for the
thin volume. Detector, the same for both: a pixel is found in a scan when its grey level is above the 97.5th percentile
of the same slab rendered without vessels; "above the noise" = found in at least half of the scans.

| | export, superficial | export, deep | thin volume, superficial | thin volume, deep complex |
|---|---|---|---|---|
| detector threshold (grey) | 37 | 61 | 27 | 73 |
| share of pixels above the noise / labelled visible | 0.60 / 0.53 | 0.59 / 0.59 | 0.49 / 0.52 | 0.18 / 0.57 |
| Dice of the two | 0.94 | 0.94 | 0.86 | 0.49 |
| labelled pixels that are above the noise | 0.995 | 0.94 | 0.83 | 0.32 |
| centre-line pixels labelled visible but not found | 0.000 | 0.004 | 0.159 | 0.588 |
| centre-line pixels found but not labelled | 0.000 | 0.000 | 0.006 | 0.000 |

- Export: the label's own threshold (the 97.5th percentile of the slab's background at the scan's signal strength,
  computed from the preset: 35.9 and 60.0 grey) is the one my empty renders give (37 and 61 grey). The label is what a
  threshold detector finds; it is a little narrower (half height) than the footprint above the noise.
  In this scene every centre-line pixel of the export prototype is visible, because it draws every capillary bright
  (the measuring judge: too bright), so the test cannot show how the label behaves near the limit.
- Thin volume: the label asks for a peak of 0.08 of the plateau, one number for every slab and scan, whatever the
  noise. In its superficial slab 16 % of the labelled centre line is above the noise in fewer than half of the scans;
  in its deep complex, whose background reaches 73 grey at the 97.5th percentile (0.46 of the plateau), 59 %. There
  the label marks 0.57 of the pixels and the detector finds 0.18. So in the thin-volume deep slab "visible" is not
  what stands above the noise. Its designer checked the label against the noise-free signal only (Dice 0.91).
  Caveat: its noise is sparse bright voxels, which an eye or a network sees through better than a threshold does.

## 02:46 Room for later: other devices, disease, a volume (`tools/later.py`, `out/later_*.json`)

Each trial inside try/except on units_fovea3; what ran and what came out.

| trial | thin volume | export |
|---|---|---|
| 245 x 245 A-scans exported at 1024 px (Cirrus-like) | runs (13 s); picture and labels 1024 px | runs; picture 1024 px, labels 245 px (980 fine): they do not fit |
| 512 x 512 over 2.9 mm (Spectralis-like) | runs (26 s) | runs; labels fit |
| 384 A-scans x 256 B-scans | acquisition runs, picture comes out 384 x 576, labels raise IndexError | cannot be written (one number `pixels`) |
| mean projection | a setting; runs; mean grey 13 against 45 | cannot be written (maximum is in the code) |
| capillaries without flow in a patch, nominal preset | signal in the patch 0.21 -> 0.14 of the plateau; visible label 0.50 -> 0.21; lumen label stays | no change at all (0.366 -> 0.366): speeds are not read (`alpha0_per_ms` None in all six presets) |
| the same with the export's flow response switched on (`alpha0_per_ms = 2`) | - | 0.33 -> 0.17; visible 0.50 -> 0.20; `policy_rose_thin` still marks the capillaries without flow |
| all speeds x 0.2 | mean signal 0.238 -> 0.188 (saturated: 0.256) | as fitted no change; with the response on 0.358 -> 0.285 |
| microaneurysm (sphere of 60 um as a segment of no length) | drawn, labelled, visible | drawn, labelled, visible |
| a volume | exists inside `render` (2 volumes x 7 arrays of 50 x 304 x 304, 259 MB); no merge or export of it | none, and none possible |

H3 of the measuring judge ("the flow response is unused by both at nominal settings") holds for the export prototype
only. Neither has a label for lumen without flow (the thin volume gives a count per slab).
My own slip: `later.py export` peaked at 2.5 GB, above the 2 GB asked for, because it kept several scenes alive at
once (512 x 512 with a fine grid of 2,048); the thin-volume run of the same script peaked at 1.6 GB.

## 02:50 Small trials of the thin volume; artery/vein labels; time of the export labels

`tools/misc_physics.py` (`out/misc_physics.json`):
- H-P4 confirmed. The response table that the labels of a preset need costs 29.6 to 31.3 CPU s at 3 mm (five renders
  of the field). `randomise` changes the preset (beam, smoothing, display) in nine draws of ten, so labels that are to
  share the instrument of their picture cost another 30 CPU s per scan. With the nominal table instead, the drawn width
  of a 6 um vessel is off by -3.5 to +2.8 um and its peak by -6 to +1 % in three draws.
- H-P3 confirmed, mildly: `labels.make` without `centre` on the field at (-4.24, 4.24) raises nothing and returns
  empty labels (lumen fraction 0.000 against 0.170).
- New: the label of the zone "as graded" in that field is 3.5 mm2 (39 % of the field): the search starts at the pixel
  of the fovea, clamped to the corner, and takes the vessel-free component it finds there.
- The mirror of the export prototype's slab fault, in the labels only: in that field 51 % of the bright wide-vessel
  pixels of the superficial picture have no lumen label (52 % no visible label, 61 % no thick label).

`tools/av_check.py` (pixels that are more than half artery, or vein, lumen; `out/av_*.json`):
- thin volume `kind`: arteries 78 % artery, 22 % capillary; veins 80 % vein, 19 % capillary; overlap of both 58 % / 33 %.
  The label is "the visible vessel on top", so every capillary that crosses above cuts a hole into the artery.
- export `visible_kind`: arteries 94 % artery, 6 % capillary; veins 82 % vein, 13 % artery, 5 % capillary; overlap 97 %
  artery. Its exact `lumen_artery` and `lumen_vein` are the labels to use.

`tools/time_export_labels.py`: scene 4.2 CPU s; first acquisition 4.6 CPU s (it fills the cache of layer signals),
later ones 2.8 to 3.0 CPU s; labels 8.4 CPU s on the picture grid (45 arrays, 10.6 MB) and 8.5 CPU s with the fine grid
(67 arrays, 110 MB): the fine grid costs memory and disk, not time. Peak 1.14 GB.

## 03:00 The 6 mm fields: export results; a nearly empty PLEX deep slab; a memory incident of mine and its real cause

**Export prototype, 6 mm fovea field, three designs (215,000 to 382,000 segments in the field), design layers.**
CPU seconds: AngioVue (400 px) scene 7.8 to 9.4, acquisition 4.2 to 5.2, labels 17.2 to 21.4, peak 1.76 to 1.96 GB;
Triton (320 px) 5.1 to 6.7 / 2.1 to 2.5 / 10.9 to 14.2, peak 1.10 to 1.22 GB; PLEX (500 px) 10.1 to 13.1 / 5.7 to 6.6 /
25.3 to 28.3, peak 2.30 to 2.45 GB. The peak is in the labels (the fine grid of 2,000 px, 22 arrays); scene and
acquisition alone stay near 1.0 GB. So the PLEX 6 mm labels with the fine grid do not fit the 2 GB asked for here.
All pictures finite, 8 bit, device size, no empty slab by my numeric check (but see the next point).

**Looking at the sheet `out/sheets/fovea6_export_units.png`: the PLEX deep slab is nearly empty.** With the slab rule
of the Zeiss devices (deep slab from 0.7 x (RPE - 110 um) to RPE - 110 um) the deep slab holds a lumen area fraction of
0.007 to 0.074 on the units and growth networks (0.11 to 0.13 on mesh), against 0.17 to 0.26 with the AngioVue rule.
Both prototypes agree on these numbers, so this is the meeting of that rule with the depths the capillary designs
give their deep beds, not a fault of either instrument. In the export picture the left two thirds of the units field
have no vessels in the deep slab and the switch is a sharp line. A fault for the report all the same: neither
prototype warns when a slab of a device holds almost no vessels, and my own "no empty slab" check (mean grey) did not
catch it because the background fills the picture.

**Memory incident (mine).** The first thin-volume run at 6 mm (`mesh_fovea6`, AngioVue HD) recorded: render peak
1.84 GB, labels 42 s, and a process peak of 6.08 GB. I stopped the queue and killed the next run at 3.5 GB.
What I found, in the order I found it:
1. The designer's cached response tables for the three 6 mm presets are stale: the key stored in
   `response_angiovue_6mm_hd.json`, `response_triton_6mm.json` and `response_plex_6mm.json` lacks fields that the
   presets in the code now have (`speckle_beam`; for PLEX 6 mm also `line_gain_sd`, `noise_line`). `labels.response`
   compares the key, finds no match and recomputes without a word: 88 s at 6 mm.
2. Hypothesis: the recomputation keeps the rendering of three vessels while it makes the next. I wrote
   `eng_lib.safe_response` (one group of three per call) and moved the table before the render. **Wrong, or at least
   not the main cause:** the next run (`mesh_fovea6`, Triton 6 mm) still peaked at 4.59 GB in the table alone. Killed
   the run after it (PLEX 6 mm, 4.3 GB) as well.
3. The real cause, by reading `channels.py`: `widening` measures, for every group, an "Otsu width" after upsampling
   the whole picture to 0.8 um per pixel (`otsu_width`). At 6 mm that is 7,500 x 7,500 pixels with two integer and
   four float coordinate grids of that size, about 4 GB; at 3 mm 3,750 x 3,750, about 1 GB. The response table does
   not use the Otsu width at all (it takes `picture_fwhm_um` and `peak`).
4. Fix in my tools (the prototype copy is unchanged): `safe_response` now makes the table with the prototype's own
   `parallel_vessels`, `render`, `cross_sections` and `profile_measures`, without the Otsu step.
   Test `tools/test_safe_response.py` (Triton 3 mm, nothing cached, both in one process, peak counter reset between):
   the table is identical (15 rows, largest difference 0.0); 10.5 CPU s against 24.8 CPU s, peak 0.59 GB against
   1.63 GB. So more than half of the cost of a response table, and nearly all of its memory, is a measurement that
   the table throws away. This lowers my 02:50 figure: a table for a randomised 3 mm preset would cost about
   10 CPU s, not 30, once that step is taken out.
5. `run_one.py` now resets the peak-memory counter after the table (`/proc/self/clear_refs`), so the table and the
   acquisition get separate peaks. The records of the two 6 mm runs so far keep their peaks of 6.08 and 4.59 GB: they
   are what the prototype's own path needs when its cache is stale, and they go into the report as such.

For the report: (a) a stale cache that silently costs 4.6 to 6.1 GB at 6 mm is a fault of the thin-volume prototype
that I only found because the designer's caches were out of date; with fresh caches I would have missed it. (b) The
design's own statement "up to 1.6 GB for a 6 mm field" holds for the render (1.84 GB here) and not for the labels of
a preset without a table.
Queue restarted at 03:05 with the PLEX 6 mm run first.

## 03:10 Thin volume at 6 mm with the table made without the Otsu step; order of the remaining runs; a new question

- `mesh_fovea6`, PLEX 6 mm (500 x 500 A-scans), 370,000 segments in the field: response table 25.7 CPU s with a
  peak of 1.18 GB (it was 4.59 GB by the prototype's own path one run earlier); render 45.9 CPU s; labels of three
  slabs 42.6 CPU s; peak of render and labels 2.02 GB. So a 6 mm scan with labels by the thin volume costs
  77 to 90 CPU s and about 2.0 GB once the table exists (three presets, one network so far).
- Order of what is left, most needed first (`out/queue2.txt` rewritten after the running line): disc field with the
  export prototype (15 runs), a profile of each prototype, disc field with the thin volume (12), 30 randomised
  acquisitions on two networks with each prototype (3 presets for the export prototype, AngioVue for the thin
  volume, which needs about 25 min for its 60), the runs "as delivered" (14), the thin volume at 6 mm on the other
  two designs (6), the export randomiser with the rates of healthy volunteers, the check of the designers' pictures
  outside the restricted folder.
- **New question H-C1 (cost).** The thin volume needs 17 to 23 CPU s for a 3 mm acquisition whatever the number of
  segments. If most of that is geometry that an eye keeps between acquisitions (lumen per depth bin, blurred by the
  beam), a split into scene and acquisition as in the export prototype would make it several times cheaper; if it is
  noise and voxel arithmetic, it would not. `tools/profile_cost.py` (cProfile of one scan with labels, both
  prototypes, units_fovea3, AngioVue 3 mm) is queued to find out.

## 03:12 The disc field: first pictures of the export prototype, and what the designs' layers say there

Sheet `out/sheets/disc_export_mesh.png` (export prototype, mesh design, all five presets). It runs and every
picture is finite and of the device's size. What I see:
- With the AngioVue and Triton rules the trunks on the disc are **cut into pieces**: capsule-shaped bits in the
  superficial picture and the complementary bits in the deep one. A segment is in exactly one slab, chosen by the
  depth of its axis; a trunk that dives through the boundary switches slab along its course.
- With the Zeiss rule **the whole disc is black in both slabs**, vessels included, with a sharp round edge.

`tools/disc_layers.py` (`out/disc_layers.json`), no rendering, to see why:
- mesh design: its layer file lets all inner boundaries end at one depth inside the disc (NFL/GCL = IPL/INL =
  OPL/ONL = 64 to 146 um, RPE 80 um below). The Zeiss rule then ends the superficial slab at 24 to 81 um and the deep
  slab at 34 to 116 um, while the trunks lie at 57 to 225 um (5th to 95th percentile): most are below both slabs,
  and the export prototype drops what is below its deep slab without a word.
- units design: the nerve fibre layer is 236 to 395 um thick on the disc, the AngioVue superficial slab ends at
  205 to 430 um, the RPE is at 400 to 625 um. growth design: superficial slab to 153 to 242 um.
- Share of segments whose axis lies below 205 um, the floor of the thin volume, in rings of 0 to 0.5, 0.5 to 1.0,
  1.0 to 1.5 and 1.5 to 2.25 mm round the disc centre: mesh 0.11, 0.02, 0.09, 0.04; units 0.14, 0.23, 0.27, 0.05;
  growth 0.10, 0.24, 0.16, 0.04. So **H-P1 will hold**: the thin volume cannot hold a fifth to a quarter of the
  vessels round the disc of two designs, and on the units design its floor is above the bottom of the superficial
  slab itself. The thin-volume disc runs (queued) will show what the pictures do.
- Neither design claims the disc, and how a device's software draws slabs across a disc is not in either model.
  For the report the engineering point is what happens without a message: pieces, a black disc, lost vessels.

## 03:13 Is anything from restricted pictures stored that is more than a fitted number? (reading, no run)

Walked every JSON file of both designers' folders for lists of more than 16 numbers.
- Presets: none. `export/proto/presets_fitted.json` has no list longer than 2; the thin volume's presets are
  scalars in the code; its six `response_*.json` are model output.
- Not in presets or code, but on disk in the designers' working folders: the export designer's
  `work/real_part0.json` and `work/real_part1.json` hold, per real picture, three grey-level histograms of 256 bins
  (whole picture, zone, zone core) beside scalar measures: 117 entries of ROSE-1 pictures and 167 of UT-FSOCTA
  among 1,730. `work/real_summary.json` holds the same pooled per set. The thin-volume designer's
  `work/real_measures.json` holds per set (pooled, not per picture) a median profile across thin vessels (121
  points) and a median spectrum (24 points), ROSE-1 among the sets.
- These are statistics, not pixels in place, and no model code reads them. For the package: per-picture histograms
  of restricted pictures should not be shipped; pooled numbers with the citation are what the rules allow.

## 03:16 Where the time goes (`tools/profile_cost.py`, `out/profile_*.json`): H-C1 answered

One scan with labels under cProfile, units_fovea3, AngioVue 3 mm, load 4.1 to 4.3. The profiler adds a few seconds
to the parts that make many Python calls; shares, not absolute times, are the result.

**Thin volume, render 24.0 CPU s under the profiler (about 20 without):**
- lumen per depth bin on the fine canvas: `thin_bin` 6.5 s (68 calls), `rasterise_wide` 6.8 s (2 calls, with 128,000
  small numpy calls inside), `thin_samples` 0.5 s;
- the beam: Gaussian blur of every occupied bin 3.3 s (74 calls), the sweep of the A-scan 2.1 s (136 calls);
- everything that belongs to one acquisition: voxel arithmetic in `acquire` 2.4 s, `assemble` 1.2 s, sampling at the
  A-scan positions 0.8 s, correlated speckle 0.4 s, slabs and export under 0.5 s: about 5 s.
- **So about three quarters of an acquisition is geometry that does not depend on the seed** (it depends on the eye,
  the field, the sampling and the beam width). H-C1: a split into scene and acquisition would bring a further
  acquisition of the same eye to about 5 CPU s. The 3:1 difference in cost between the prototypes is one of
  organisation, not of the model.
- labels 19.4 s under the profiler (6 to 11 without): 1.84 million Pillow line calls and 1.80 million ellipse calls,
  one segment at a time from Python, for 8 stroke labels in each of 3 slabs.

**Export prototype:** scene 5.0 CPU s (coverage of 17 layers on the fine grid; block means 2.3 s);
first acquisition 4.6 s (2.9 s gamma random fields, 1.5 s beam blur of the layer signals, then cached);
further acquisition 3.0 s, of which 2.97 s is `_gamma_field`: 49 fields of gamma numbers on the fine grid
(1,216 x 1,216), the speckle and background of every layer. Labels 10.3 s: reductions of fine-grid arrays 2.5 s,
coverage 2.4 s, `_sample_fine` 1.6 s, centre lines 1.1 s, distance transforms 0.9 s.

For the cost of a data set: with both, the labels cost more than a further acquisition; most label arrays do not
depend on the acquisition (unless B-scans are displaced) and could be made once per scene.

## 03:21 The disc field with the thin volume: H-P1 confirmed; the export prototype on the other two designs

Nine thin-volume runs (three designs, three 3 mm presets, the central 3 mm of the disc field), all without error,
pictures finite and of the device's size. Sheets `out/sheets/disc_physics_mesh.png` and
`out/sheets/disc_physics_units_growth.png`.

| design | segments in the field below the floor of the volume (205 um) | share of black pixels in the deep-complex picture (AngioVue / Triton / PLEX) |
|---|---|---|
| mesh | 0.076 | 0.06 / 0.18 / 0.25 |
| units | 0.184 | 0.51 / 0.62 / 0.57 |
| growth | 0.123 | 0.27 / 0.39 / 0.32 |

- **H-P1 confirmed.** Where the design's deep slab lies below 205 um the picture is black with a sharp edge: no
  vessels, no background, no noise (an hourglass over more than half of the units picture, two lobes above and below
  the disc in the growth picture). Nothing is raised or reported. Reading `acquire` again: lumen is deposited only
  into the bins above 205 um even with `outer=True`, which adds bins for tissue and noise only.
- What the thin volume does better on the same field: with the AngioVue and Triton rules the trunks are whole in
  the superficial picture (their lumen reaches through the boundary), where the export prototype on the mesh design
  shows pieces. With the Zeiss rule on the mesh design (whose layer file lets the slab shrink to 24 to 81 um on the
  disc) the thin volume shows pieces too: what is inside the slab; the export prototype shows a black disc.
- Export prototype on the units and growth designs (`out/sheets/disc_export_units_growth.png`): whole trunks in the
  superficial slab, grey copies in the deep slab, a few capsule-shaped pieces where an axis dips through the
  boundary; a round dark region without capillaries on the disc. Plausible as pictures; I do not judge realism.
- Times on the disc field are those of any 3 mm field: thin volume 16 to 26 CPU s and 5 to 10 CPU s for labels;
  export 1.8 to 2.8 and 6.7 to 9.8 CPU s.

Next in the queue: the thin volume with a 4.5 mm field (a preset made with `replace`, needs a response table of its
own), then a new small experiment:

**H-X1 (edge cases, `tools/edge_cases.py`).** Neither prototype checks its input, so I expect both to go on without
a word on most malformed input. 17 cases on a 1 mm acquisition of 100 x 100 A-scans: negative, huge and fractional
seed; a field outside the network; an empty segment table; a NaN coordinate; radius 0 and negative; signed speeds;
unknown kind and bed; missing `speed` or `bed` column; depths in micrometres; an unknown strength; an unknown slab.

## 03:26 Edge cases (`tools/edge_cases.py`, `out/edge_*.json`): H-X1 mostly confirmed, and one case that eats memory

17 cases on a 1 mm acquisition (100 x 100 A-scans, made from Triton 3 mm), 18,616 segments given, both prototypes.

| case | thin volume | export |
|---|---|---|
| seed -1 | `ValueError: expected non-negative integer` (numpy's) | the same |
| seed 2^64 + 5 | runs, another picture | runs, another picture |
| seed 1.5 | `TypeError: seed must be integer` (numpy's) | the same |
| field 30 mm outside the network | no message; a picture of noise (mean grey 12), empty labels | no message; a picture of background (mean grey 33), empty labels |
| segment table without rows | the same, no message | the same, no message |
| one node with x = NaN | its two segments dropped, no message | its two segments dropped, no message |
| radius 0 on a tenth of the segments | runs, no message | runs, no message |
| negative radius on a tenth | runs, no message; drawn in part (mean grey 56.6 against 54.9 with radius 0) | runs, no message; the same picture as with radius 0 |
| signed speed (negative on a tenth) | runs; numpy warnings (invalid cast, overflow in exp); picture finite and wrong (mean grey 51.4 against 56.8) | no change at all (speeds are not used) |
| kind 7 on a tenth | picture unchanged; those vessels fall out of the `kind` label | drawn as large vessels (anything that is not kind 3 is "large"); 7 appears in `centreline_kind` |
| bed 9 on a tenth | picture unchanged; those vessels fall out of the `bed` label | a layer and a label `bed_9` are made |
| no `speed` column | runs, flow saturated (mean grey 62.8 against 56.8) | runs, no change |
| no `bed` column | `KeyError: 'bed'` | `KeyError: 'bed'` |
| depths in micrometres where millimetres are meant | **no message; 15.8 CPU s and 5.5 GB for a 1 mm field**; a picture of noise, empty labels | `ValueError: zero-size array to reduction operation maximum which has no identity` (an accident, not a check: every segment is below both slabs) |
| a strength that does not exist | `TypeError` naming it | **ignored without a word**, same picture |
| a slab that does not exist | `KeyError: 'choroid'` after the acquisition | `KeyError: 'choroid'` |

- H-X1 holds: neither checks its input. The messages that do come are numpy's or Python's and name no entry.
- **The memory case, and a slip of mine.** The thin-volume run peaked at 5.5 GB, above the 2 GB I was asked to keep.
  I did not expect a wrong unit to cost memory. Cause, read in `thin_samples`: thin vessels are sampled every half
  fine pixel along their length in three dimensions; with depths a thousand times too large every segment is
  thousands of samples long, and the arrays grow with the input without bound. On a 3 mm field the same mistake
  would ask for about nine times as much. An instrument in the package has to refuse depths outside the retina
  before it allocates.
- Side remark on cost from the same reading: `thin_bin` scans all samples once per depth bin (twice, with four
  `bincount`s of the whole canvas), which is the 6.3 s it showed in the profile; sorting the samples by bin once
  would remove most of it.

## 03:29 Randomised acquisitions, first result (export prototype, AngioVue 3 mm); the cache of a `Scene` on record

`tools/randomise_run.py`: 30 draws of `randomise.draw(preset, seed, amount=1, population="clinic")` on each of two
networks (units_fovea3, mesh_fovea3b), superficial slab; statistics of `tools/spread_stats.py` against the 39
ROSE-1 superficial pictures (measured, not shown). `tools/compile_spread.py` gives the ratio SD rendered / SD real.

| statistic | real: median (SD) | export: median (SD) | ratio |
|---|---|---|---|
| median grey | 46 (6.2) | 77 (6.7) | 1.08 about right |
| 99th percentile of grey | 210 (8.3) | 218 (12) | 1.44 about right |
| mean grey in the zone core | 2.69 (2.13) | 4.72 (1.44) | 0.68 about right |
| share of black pixels in the zone core | 0.545 (0.205) | 0.437 (0.079) | 0.38 too narrow |
| sharpness | 0.123 (0.0096) | 0.158 (0.0089) | 0.92 about right |
| power beyond 0.25 cycles per pixel | 0.138 (0.024) | 0.091 (0.028) | 1.16 about right |
| banding of rows (grey) | 2.46 (0.43) | 3.02 (0.37) | 0.86 about right |
| line events in rows, per picture | mean 0.23 | mean 0.48, in 32 % of pictures | twice as many |
| line events in columns, per picture | mean 0.36 | none in 60 pictures | missing |

- The levels (median grey 77 against 46) are the measuring judge's subject; the spread is mine. Seven of nine
  about right or near; the zone core is too uniform from scan to scan; and **no picture has a line event along
  the columns**, where the real AngioVue pictures have them as often as along the rows (the device acquires an
  x-fast and a y-fast volume; the prototype draws lines from the first volume only, which its labels say).
- **`Scene._signal_cache` on record (H-E... confirmed in a long run).** Entries 32 -> 288 and memory of the
  process 574 -> 2,180 MB over the 30 acquisitions of one scene: about 200 MB for each of the 8 acquisitions that
  drew a defocus, each a new beam width, none ever dropped. Peak of the process 2.2 GB, above the 2 GB I was asked
  to keep. For the remaining export runs my script empties the cache from outside above 1.5 GB (no picture depends
  on it; acquisitions after a clearing cost 1.5 CPU s more).
- A slip of mine: I edited `randomise_run.py` in two steps while the queue was starting the Triton run, which read
  the half-edited file and failed after 8 s (`NameError`). Queued again; nothing lost.

## 03:32 Randomised acquisitions of the export prototype on Triton and PLEX

Same script, 60 acquisitions per preset; ratio = SD over rendered pictures / SD over real pictures of the device
(Triton: 36 healthy OCTAGON pictures; PLEX: 137 AROMA pictures of all grades).

| statistic | AngioVue (ROSE-1) | Triton (OCTAGON) | PLEX (AROMA) |
|---|---|---|---|
| median grey | 1.08 | 1.97 too wide | 6.27 too wide |
| 99th percentile of grey | 1.44 | 3.49 too wide | 2.91 too wide |
| mean grey in the zone core | 0.68 | 0.55 too narrow | 1.60 too wide |
| share of black pixels in the zone core | 0.38 too narrow | 0.60 too narrow | 1.05 |
| sharpness | 0.92 | 0.97 | 1.45 |
| power beyond 0.25 cycles per pixel | 1.16 | 0.61 too narrow | 0.44 too narrow |
| banding of rows | 0.86 | 0.89 | 2.16 too wide |
| line events in rows per picture, real / rendered | 0.23 / 0.48 | 0.72 / 1.32 | 0.09 / 0.37 |
| line events in columns per picture, real / rendered | 0.36 / 0 | 1.81 / 0 | 0.18 / 0 |

- **Brightness of PLEX pictures varies six times too much** (median grey 122 with SD 32; real 43 with SD 5, although
  the real set holds scans of every quality grade). Reading the preset: the PLEX flow signal follows reflectance
  (`flow_amplitude_coupling`), so the drawn signal strength of the scan scales the whole picture, where the device's
  exports are levelled. Triton: twice too much.
- Line events along rows are two (AngioVue, Triton) to four (PLEX) times as frequent as in the real pictures at
  the "clinic" rates. None of the 180 pictures has one along the columns. (For Triton the real count of 1.8 per
  picture is two columns in nearly every picture, probably a frame of the export, not motion.)
- The grain of the pictures (power at high frequencies) and the zone core vary too little on Triton and PLEX: no
  draw touches the background's grain or level.
- The comparison is hard on "too wide" and soft on "too narrow": the rendered pictures are two eyes, the real ones
  36 to 137 eyes.
- The cache again: 14 -> 126 entries on one scene, 449 -> 1,228 MB (Triton); it stayed below my bound of 1.5 GB,
  so nothing was emptied in these two runs.
Now running: the thin volume's 60 randomised acquisitions (about 25 minutes).

## 03:53 Randomised acquisitions of the thin volume (AngioVue 3 mm, 60 draws of its `randomise`)

19.6 CPU s per acquisition (superficial slab alone), peak of the process 1.6 GB, 6 of the 60 draws "clean".
Ratio = SD rendered / SD of the 39 ROSE-1 superficial pictures; the export prototype's column from 03:29 beside it.

| statistic | real: median (SD) | thin volume: median (SD) | ratio | export: ratio |
|---|---|---|---|---|
| median grey | 46 (6.2) | 25 (9.9) | 1.61 too wide | 1.08 |
| 99th percentile of grey | 210 (8.3) | 196 (35) | 4.24 too wide | 1.44 |
| mean grey in the zone core | 2.69 (2.13) | 0 (0.07) | 0.03 too narrow | 0.68 |
| share of black pixels in the zone core | 0.545 (0.205) | 1.00 (0.011) | 0.06 too narrow | 0.38 too narrow |
| sharpness | 0.123 (0.0096) | 0.102 (0.0101) | 1.05 | 0.92 |
| power beyond 0.25 cycles per pixel | 0.138 (0.024) | 0.054 (0.041) | 1.72 too wide | 1.16 |
| banding of rows | 2.46 (0.43) | 1.75 (0.48) | 1.13 | 0.86 |
| line events in rows per picture | 0.23 | 0.38 (in 22 % of pictures) | 1.7 times as many | twice as many |
| line events in columns per picture | 0.36 | 0.47 (in 27 %) | about right | none |

- Brightness varies too much: the white point is drawn x U(0.8, 1.25) and gamma U(0.8, 1.2), which moves the
  99th percentile four times as much as real pictures differ.
- It has line events along the columns at about the real rate: it acquires the second volume with the fast axis
  turned, which the export prototype's lines do not.
- **The zone core is black in all 60 pictures** (real: 45 % of its pixels are not black). New question H-Z1: is that
  the prototype, or my giving it the designs' layers? In the designs' layer files the superficial slab has no
  thickness at the centre of the pit, so the slab mask is empty there and no noise voxel can fall into it; the
  prototype's own `LayerModel`, with which its zone noise was fitted on ROSE-1, may keep some thickness. The runs "as
  delivered" (in the queue now) use its own layer model: I will measure the zone core on their pictures.

## 03:55 H-Z1 answered: the black zone core is the thin volume's, not my adapter's

`spread_stats.picture_statistics` on the nominal superficial pictures of seed 1 (AngioVue 3 mm):

| | zone core: mean grey | share of black pixels |
|---|---|---|
| real ROSE-1 (39 pictures, median) | 2.69 | 0.545 |
| thin volume, designs' layers (units / mesh / growth) | 0.07 / 0.00 / 0.00 | 0.95 / 1.00 / 1.00 |
| thin volume as delivered, its own `LayerModel` (units network) | 0.00 | 1.00 |
| export, designs' layers (units / mesh / growth) | 5.49 / 5.54 / 5.69 | 0.42 / 0.41 / 0.40 |
| export as delivered (units network) | 5.55 | 0.39 |

So the core of the zone (a disc of 80 um radius at the darkest place) is empty in the thin volume with its own
layer model as well: at the centre of the pit its superficial slab has no thickness, so no noise voxel falls into
it. Real pictures have noise there. The export prototype, which gives the background a fitted profile across the
pit, is near the real level. This is a point of realism (the measuring judge's subject) that my randomisation
statistic ran into; for the report it means that the "too narrow" of the thin volume's zone core is not a matter
of its randomiser.

## 04:04 The prototypes as delivered (raw depths, their own layer handling), and the designers' own cost figures

14 runs (`out/tables/asis_*.md`), all without error.

- **Export as delivered: AngioVue, Triton and PLEX cut the same slabs.** On the units network the superficial slab
  holds a lumen area fraction of 0.303 and the deep slab 0.238 to 0.239 with all three presets (H-E1 seen in
  numbers). With each device's rule applied through my mapping: 0.284 / 0.261, 0.385 / 0.139, 0.456 / 0.015. The
  thin volume, which applies the rules itself on the design's layers: 0.291 / 0.265, 0.397 / 0.144, 0.466 / 0.015.
  The two prototypes agree to 0.01 on what a slab holds once layers and rules are the same; this also checks my
  mapping against an independent implementation.
- Thin volume as delivered: its own `LayerModel` does not know the design's boundaries; the superficial slab then
  holds 0.330, 0.411 and 0.432 instead of 0.291, 0.397, 0.466.
- **Disc as delivered:** the export prototype drops 20.2 % of the segments (below its flat deep boundary at 200 um)
  without a word and puts most of the rest into the deep slab (mean grey 58 superficial, 93 deep); the thin volume
  loses the same 18.4 % below its floor.
- **Cost on the stand-ins against the designs' own figures.** Thin volume, AngioVue: 7.1 CPU s per 3 mm acquisition
  and 3.3 for labels (design: 4 to 5 s and 2.0 to 2.5 s), 19.7 and 9.6 at 6 mm (8 to 12 and 5.1 to 7.7).
  Export: scene 1.3, acquisition 0.9, labels 4.8 CPU s (design: 1.0 to 1.5, 0.5 to 0.6, 3.3 to 4.9).
  On the capillary designs' networks both cost about three times as much as on the stand-ins (thin volume 15 to 26
  CPU s per acquisition; export scene 2.8 to 4.6, acquisition 1.7 to 2.9, labels 5.9 to 9.8). I had written at 02:08
  that the thin volume's time does not follow the network (H-B1 "half right"): that holds between the three
  designs (28,000 to 90,000 segments) and not against the stand-in (17,000 longer segments in fewer depth bins).
  Corrected in the report.

## 04:14 Last runs: thin volume at 6 mm on the other designs; "healthy" rates; pictures outside the restricted folder

**The run matrix is complete: 95 runs, none failed** (39 thin volume and 42 export with the designs' layers, 14 as
delivered). Thin volume at 6 mm over the three designs (214,000 to 370,000 segments in the field): acquisition
41 to 60 CPU s, labels 21 to 43 CPU s, peak of acquisition and labels 1.56 to 2.02 GB (Triton 1.6, AngioVue 1.8,
PLEX 2.0). Tables in `out/tables/`.

**Export randomiser with the rates of healthy volunteers** (Triton 3 mm, 60 acquisitions, against the 36 healthy
OCTAGON pictures): brightness still twice too wide (1.89; 3.35 for the 99th percentile); line events along rows
1.28 per picture against 0.72 real, the same as with the "clinic" rates (1.32), because motion does not depend on
the population; sharpness now varies too little (0.53) since defocus is rare.

**Do the designers' pictures outside the restricted folder show restricted images?** (`tools/audit_pictures.py`:
the central 96 x 96 px of each of the 39 ROSE-1 superficial images searched by normalised cross-correlation in 11
working pictures of both designers at three scales; only correlation values are written.)
- No peak above 0.8: the peaks are 0.44 to 0.53. I looked at the picture with the highest peak
  (`export/work/look_compare.png`): every real tile is captioned with an open set (Edmond CC0, OCTAGON, AROMA,
  Giarratano), so 0.5 is the level of unrelated real pictures. The method cannot find a copy at an arbitrary scale,
  so I also read the sheet scripts: both designers send every sheet with a ROSE image to
  `restricted/_sheets/<design>/` (`export/proto/look.py` refuses any other place), and those folders hold them.
- **Two working pictures of the export designer show UT-FSOCTA images** outside any restricted place:
  `export/work/look_faz_crops.png` (seen: two crops of 100 x 100 px round the zone, captioned "UT-FSOCTA") and
  `export/work/look_angiovue_open.png` (by its script and caption: three UT-FSOCTA pictures, "internal viewing
  only"). They are working files, not sheets of the design, and nothing in the prototype reads them; they must not
  travel with it. I made no sheet with UT-FSOCTA or ROSE pictures.

The queue is empty. What is left is writing: the report is assembled from `report_parts/` by
`tools/assemble_report.py`.

## 04:16 Report assembled; where the hypotheses ended

`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/engineering.md`
(626 lines: verdict, what was done, a section per prototype with nine parts each, the comparison table, the list
of parts to build on, limits, files). No file of a designer, of a capillary design or of the repository was changed
(checked: no file in those folders is newer than my start; `git status` of the repository is empty).

| hypothesis | outcome |
|---|---|
| H-E1 the export prototype cannot take layers that change over the field; its slab rule is unread | confirmed by reading and in numbers: as delivered all three devices cut the same slabs (0.303 / 0.239) |
| H-E2 its stream names collide | none among the 76 in use; anagrams would |
| H-E3 its randomiser's promise about seeds does not hold | confirmed: 32 and 39 of 200 seeds |
| H-E4 its presets exist twice | confirmed: 23 to 35 of 84 values differ without the JSON |
| H-P1 the thin volume's fixed height loses deep vessels at the disc | confirmed: 8 to 18 % of segments, up to 62 % of a deep picture black |
| H-P2 its labels do not follow displaced B-scans | confirmed: 3.9 px, equal to the planted offset |
| H-P3 the field centre given twice can go wrong | confirmed: empty labels without a word |
| H-P4 its response table is costly | confirmed, and worse than thought: 4.6 GB at 6 mm, stale caches, most of the cost an unused Otsu measurement |
| H-B1 cost follows the number of segments | not between the designs; yes against the stand-ins (three times cheaper) |
| H-C1 most of the thin volume's time is geometry of the eye | confirmed: about three quarters; about 5 CPU s belong to the acquisition |
| H-X1 neither checks its input | confirmed; depths in the wrong unit cost the thin volume 5.5 GB on a 1 mm field |
| H-Z1 the black zone core comes from my layer adapter | wrong: it is black with the prototype's own layer model too |

Wrong turns of mine, for the record: a queue driver that reported every job as succeeded; a growth-layer adapter
that hid 10 % of a network; the first explanation of the 6 GB event (renderings held) when the cause was the Otsu
step; an edge case that took 5.5 GB; a script edited while the queue was reading it; log stamps a minute or two
ahead of the clock in places.
