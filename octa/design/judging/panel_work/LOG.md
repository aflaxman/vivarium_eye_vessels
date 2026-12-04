# Running log: blind panel of the capillary designs (tiles and key)

Kept while the work runs, newest entry last. Times are the machine's clock (3 December 2026).
This folder (`panel_work/`) holds scripts, intermediate pictures and this log. It reveals the
key: raters get `../tiles/` only.

## 00:27 Start (the earlier run was cut off by a restart; only `inspect_nets.py` was left)

Plan:
1. Read the instrument prototype and its design; copy the prototype to `../instrument/`.
2. Inspect the eight networks (three designs x seeds 2001 and 57, two stand-ins): columns,
   depths per bed, form of the layer files. Decide one rule for assigning vessels to slabs.
3. Render each network with the Topcon 3 mm and the Zeiss 3 mm preset: superficial slab and the
   deep slab as the device delivers it. Same settings, strengths and seeds for every design.
4. Pick real slabs: OCTAGON (Topcon, healthy, 3 mm) and AROMA (Zeiss, 3 mm, good grades).
5. Find the marks on real exports; one crop and one resampling for all tiles.
6. Measure what could trivially separate the groups; equalise or report.
7. Shuffle with a fixed seed; write tiles, manifest, key; look at a sample.

Questions to settle (hypotheses are marked H):
- H1: the three designs' layer files differ in form, so slabs must be cut by bed label.
- H2: real exports differ from renderings in something trivial (JPEG compression, size,
  grey-level histogram) that a rater or a script could use without looking at vessels.

## 00:31 Networks inspected (`inspect_nets.py`)

- All eight networks load. Segments per 3 mm network: mesh 129k / 141k, units 174k / 184k,
  growth 74k / 90k, stand-in 22k / 23k.
- **H1 confirmed: the layer files differ in form.** mesh: `_layers.npz` with seven maps
  (nfl ... pr) on a 77 x 77 grid; units: `_layers.npz` with six boundary depths
  (z_nfl_gcl ... z_rpe) on a 211 x 211 grid; growth: no file (traits in the JSON, a class in
  its prototype); stand-in: nothing (flat depths 45 / 67 / 115 / 157 um).
  (Corrected at 01:03: the mesh maps are the depths of the outer boundaries of seven layers,
  not thicknesses, as its designer's summary says and as their order confirms. The two files
  still differ in names, grid and set of boundaries, and two networks have none.)
  -> Slabs are cut by bed label, as the task says for this case: superficial = beds 0 and 1,
  deep = beds 2 and 3.
- Bed 4 (vessels that connect beds) means different things: mesh ties of all kinds (1,083
  segments), units arterioles, venules and capillaries between beds (6,900), growth collecting
  venules only (133), stand-in none. A rule is needed that does not depend on that (below).
- The stand-in carries no speeds (NaN: the instrument treats every lumen as saturated); the
  three designs carry speeds, so the instrument's flow response dims their slow capillaries.

## 00:37 Real data looked at (`scripts/census_real.py`, `aroma_table.py`, `marks_real.py`, `jpeg_history.py`)

- OCTAGON healthy 3 mm: 36 eyes (18 right), 320 x 320, RGB with R = G = B. No pixel is constant
  over the images: no logo, scale bar or annotation. But the first and the last column are
  darker (mean 46 against 79): a border of one pixel.
- AROMA 3 mm: 137 scans, 109 graded "Good" (90 of them right eyes), 300 x 300,
  8-bit grey PNG, no marks; the outermost rows and columns are a little brighter than the rest.
- **H2 confirmed for JPEG:** 46 of the 72 OCTAGON files are JPEG, 26 are TIFF, and the TIFF
  files carry the same trace: 99 % of their 8 x 8 DCT coefficients are multiples of the steps of
  the standard JPEG table of quality 75 (random image: 40 %, AROMA: 50 to 55 %). Every OCTAGON
  image has been through JPEG at quality 75; AROMA images have not.
  -> Simulated Topcon tiles must pass the same JPEG step, or a script could separate them.
- The fovea is often off the centre of real scans (by eye: up to about 0.5 mm in OCTAGON);
  the simulated fields are centred exactly. To measure and to reproduce (H3).
- One OCTAGON scan is blurred and a few show horizontal lines; real scans are chosen by rule,
  not by look.

## 00:41 Slabs by bed label: can a surface do it? (`scripts/bed_gaps.py`, `scripts/panel_slabs.py`)

The instrument projects the voxels between two surfaces; a bed label is not a surface.
H4: a surface that lies midway between the superficial complex (beds 0, 1) and the deep complex
(beds 2, 3) of a network assigns every vessel as its label says.
- Gap between the deepest lumen of beds 0-1 and the shallowest lumen of beds 2-3, on 20 um
  cells: mesh 26 um or more everywhere (median 45 to 49 um); stand-in 41 um or more; units
  27 um at the 5th percentile, negative in 0.1 to 0.2 % of cells, all within 0.5 mm of the
  fovea, where its superficial and intermediate beds converge; growth negative in 3 to 4 % of
  cells at every eccentricity, because it cuts a vessel between two beds in its middle and
  gives each half the label of its bed: there the surface passes through the place where the
  label changes, which is what the label says.
- No design has negative speeds (speed is unsigned, flow is signed). Deep complex below
  181 um (the Triton preset's lower boundary): none but growth (0.3 % of its samples in eye
  2001), so the lower boundary is taken down to the deepest lumen where needed.
- Rule adopted (one for every network; `panel_slabs.py`):
  superficial slab = the preset's own upper boundary down to CUT; deep slab = CUT down to
  BOTTOM. CUT = min(the preset's own boundary between its slabs in the instrument's layer
  model, the surface midway between the two complexes); BOTTOM = max(the preset's own lower
  boundary, deepest lumen of beds 2-3 plus 10 um). Outside the avascular zone CUT is the
  network's midway surface; inside the zone, where no vessel is, it is the preset's boundary in
  the pit, so the zone background is the one the instrument was fitted with. Vessels with
  label 4 are cut where they pass the surface.
- Layer model for tissue reflectance and noise: the instrument's own (flat layers, a pit
  inside the avascular zone: the recipe its designer used for the stand-in), for every
  network. The designs' own layers are not used; their vessels rise toward the fovea, so near
  the fovea the instrument takes a vessel to lie in a brighter layer than its design means.

## 00:44 First render (mesh, eye 2001, Triton preset; `scripts/first_render.py`)

- 47 s, 944 MB peak; with every lumen saturated 25 s (the instrument rasterises once).
- H4 holds on this network: 100 % of the length of beds 0 and 1 in the superficial slab,
  100 % of beds 2 and 3 in the deep slab; label 4 is split 52 : 48.
- H5: the flow response dims the designs' capillaries (their speeds are 2 to 3 times too
  slow by their own reports). Measured on this network: mean grey 47.9 with the speeds, 53.9
  with every lumen saturated (superficial); 35.6 against 42.7 (deep). Real Topcon slabs:
  74 and 81. So the speeds cost a tenth to a sixth of the brightness; most of the gap to real
  slabs has another cause (thin lumens, the preset's display scale, the layer reflectances).
  The panel renders with the speeds, as the networks give them.

## 00:47 Real scans: where is the fovea, how bright are they (`scripts/real_centres.py`, `real_grey.py`)

- **H3 confirmed.** The avascular zone lies off the picture centre by 0.12 mm (median),
  0.32 to 0.40 mm at the 90th percentile, 0.7 to 0.8 mm at most; only one scan in ten is
  within 0.05 mm. Simulated fields centred on the fovea would be recognisable by that alone.
  -> Simulated fields are displaced as real scans are (below).
- Grey levels of real exports. Topcon: superficial mean 74 +- 3, deep 81 +- 4; every picture
  uses the whole range (max 255, superficial 1.7 % black). Zeiss: superficial 54 +- 4, deep
  28 +- 3, a fifth of the pixels black, deep slabs mostly do not reach 255 (median of the
  maxima 210, 99.9th percentile 158).
  The first simulated Topcon slabs are darker (48 and 36). To measure on all tiles.

## 00:51 Plan fixed by rule and one seed (`scripts/plan_panel.py`, `plan.json`)

- Real candidates: right eyes (simulated eyes are right eyes), fovea within 0.25 mm of the
  centre on both axes, sharpness at least 0.75 of the median of the set; AROMA also graded
  "Good", one scan per person. OCTAGON: 15 of 18 right eyes (two too far off centre, one
  blurred); AROMA: 80 of 90. Shuffled with seed 20261203, the first 8 of each taken.
- Simulated fields: per eye and device the displacement of one candidate real scan drawn
  with the same generator; all designs of an eye share it and the instrument's seed
  (Triton 101, 102, 103 and Zeiss 201, 202, 203 for eyes 2001, 57, 2003). Displacements 0.04
  to 0.18 mm. The seeds give one to three motion lines per scan and no blink.
- Networks are complete to 1.9 mm from the fovea (stand-in: to 1.8 mm), enough for a field
  moved by 0.25 mm (`scripts/margin_cover.py`).

## 00:53 All sixteen renders started (`scripts/render_one.py`, `render_all.sh`, one process at a time)

- Triton preset done by 00:59: 13 to 60 s and 0.7 to 1.0 GB per render, under a load of 10 on
  four cores from other jobs.
- H4 on all eight networks (share of lumen length by bed in the slab its label names):
  mesh 100 / 100 %; stand-in 100 / 100 %; units 99.9 % of bed 1 and 99.97 % of bed 2;
  growth 99.1 to 99.2 % of bed 1, 99.7 to 99.9 % of bed 0, 99.3 to 99.5 % of bed 2, 100 % of
  bed 3. Label 4 is split by the surface: mesh 52 : 48, units 22 : 78, growth 36 to 39 : 61 to 64.
- Mean grey as rendered (Triton): superficial 40 to 51, deep 34 to 41, against 74 and 81 in
  real Topcon slabs. The stand-in is as dark as the designs.
- The first four renders were made before the script saved the slab ahead of the export
  step; they are repeated at the end (same seeds: the pictures must come out identical).

## 00:59 Open question: grey levels (H6)

H6: the real Topcon export sets its grey scale per picture, the preset has one scale for both
slabs. Evidence: over 36 OCTAGON eyes the superficial slab has 1.7 +- 0.3 % of pixels at 0 and
0.2 % at 255 and a 99th percentile of 239 +- 2.5; the deep slab a 99th percentile of 215 +- 3.
Such tight numbers over eyes of 10 to 69 years and scans of different quality are what a
per-picture scale gives. The Zeiss export is not like that (99th percentile of the deep slab
124 +- 11). The preset's display scale was fitted on the wide vessels of the superficial
slab; the deep slab has none, and comes out at less than half the real brightness.
Plan: keep real slabs untouched; export simulated slabs through the instrument's own export
step with the display scale times one factor per device and kind of slab (same for every
design and the stand-in), fitted so that the median 99th percentile of the design slabs
equals that of the real slabs; keep the tiles with factor 1 beside them as an alternative.

## 01:03 Which beds does a device's deep slab hold? (reading, no experiment yet)

The task fixes it: superficial = beds 0 and 1, deep = the intermediate and the deep bed
together. The sources on disk do not agree on what the two devices deliver:
- the mesh designer writes that "the deep slabs of the devices hold both beds";
- the instrument's design (section 9) writes that "the superficial slabs of Triton and Zeiss
  contain the intermediate plexus", and its presets cut at IPL/INL + 15.6 um (Triton) and at
  0.7 x (RPE - 110 um) (Zeiss), which is below the intermediate bed of all three designs.
The panel follows the task. Because the answer changes how full the deep tiles are, every
render also keeps the other cut (intermediate bed in the superficial slab, deep bed alone),
and a second set of tiles with the same numbers is made from it as an alternative.
To measure (H7): the share of each design's intermediate bed that the presets' own depth
rules would put into the superficial slab (`scripts/device_rule_shares.py`).

## 01:05 Renders complete; repeats identical

- All sixteen renders done (12 to 60 s each, at most 1.0 GB). The four early renders were
  repeated: all twenty pictures identical to the first run (same network, preset, seed and
  centre give the same pictures).
- **H7 confirmed** (`scripts/device_rule_shares.py`): in the designs' own layers (mesh, units)
  the Triton rule (IPL/INL + 15.6 um) puts 100 % of the intermediate bed into the superficial
  slab and none of the deep bed; the Zeiss rule (0.7 x (RPE - 110 um)) puts 100 % of the
  intermediate bed there too, and in the units design also 78 to 89 % of the deep bed (its
  retina is thicker than the rule assumes). So by the presets' own rules the intermediate bed
  would show in the superficial tiles, not in the deep ones as the task defines them.

## 01:08 First assembly, first look, first check (`scripts/assemble_panel.py`, `check_tiles.py`, `sheet_tiles.py`)

- 64 tiles: 32 real (8 eyes x 2 slabs x 2 devices), 24 of the designs, 8 of the stand-in.
- Format is equal for every tile: 608 x 608, 8-bit grey, 370,455 bytes, PNG chunks IHDR, IDAT,
  IEND only.
- Display factors by the rule of 00:59: Triton superficial 1.07, Triton deep 1.80, Zeiss
  superficial 1.04, Zeiss deep 1.17. (H6 fits: only the Topcon deep slab needs a large one.)
- **Looking at the sheets (key open; I am not a rater):**
  1. Simulated superficial tiles are recognisable at a glance in both devices: capillaries are
     far dimmer than in real slabs and wide vessels crowd the fovea. Mean grey 48 against 74
     (Topcon), 36 against 55 (Zeiss). With the intermediate bed added to the superficial slab
     they are fuller (median grey 32 to 40 instead of 22 to 28) but still far from real (63).
  2. Simulated deep tiles of the designs show dark patches without capillaries.
  3. In the simulated Zeiss deep tiles the avascular zone is not dark: it is filled with noise,
     and in its middle sits a small black disc. Real Zeiss deep slabs have a wide dark zone.
- H8: the dark patches of the deep tiles are capillaries with slow flow, dimmed by the
  instrument's flow response, not missing vessels. Test: growth, eye 57, Triton, once with
  the speeds and once with every lumen saturated. Result: confirmed. A third of its
  capillaries have a flow response below 0.5 and an eighth below 0.25; saturated, the net is
  complete and even (mean grey of the deep slab 33.6 -> 42.9). The uneven flow that all three
  designers report is what a rater will see first in the deep tiles. -> An alternative set
  of tiles with the speeds ignored is worth having beside the panel.
- H9: point 3 is made by my slab rule, not by the instrument or the networks. Reasoning: the
  Zeiss preset puts noise into 40 % of all tissue voxels, so the background of a slab grows
  with its thickness. My surface between the complexes lies at about 55 um round the fovea
  and the slab runs down to the preset's lower boundary at 200 um: 29 depth bins, where the
  preset's own deep slab has 12 and its pit 4. The designer's own stand-in renders show the
  disc only faintly. So the surface rule changes the background the instrument was fitted
  with. This must be repaired before the panel is delivered.

## 01:16 Slab rule, second form: vessels by label, tissue by the preset's own slabs (`scripts/panel_render.py`)

H9 acted on. A bed label says to which slab a vessel belongs; it says nothing about tissue,
and the background of a slab is tissue. New rule, one for every network:
- every voxel belongs to the slab that the preset's own rule gives it in the instrument's own
  layer model (so the background, in the zone and between vessels, is the one the preset was
  fitted with);
- but a voxel in which beam and gate see 1 % of lumen or more belongs to the slab of the beds
  seen most in it: beds 0 and 1 superficial, beds 2 and 3 deep, wherever it lies;
- a piece with label 4 counts with the beds above or below the surface midway between the
  beds (the surfaces of the first form are kept for this alone).
How much lumen each group of beds puts into each voxel comes from the instrument's own
acquisition (same beam, scan, gate, seed and scan plan) run on that group alone without noise.
Projection and export are the instrument's own functions; with the preset's own masks they
reproduce its own en-face picture exactly (asserted in every render).
- Test on the stand-in, Zeiss: the composition "beds 0-2 / bed 3" by label equals the
  preset's own depth rule to the last grey level (mean 42.7 and 22.8 both ways): expected,
  because the stand-in is flat, and a check that moving voxels by label does what it should.
- Test on growth, eye 57, Zeiss: 99.8 % of the lumen of beds 2-3 is seen in the deep slab;
  what is seen of it in the superficial slab is 3 % (fringes below the 1 % threshold); 7.8 %
  of the voxels of the preset's superficial slab moved to the deep slab (the intermediate
  bed and its surroundings). The black disc in the zone of the deep slab is now as faint as
  in the designer's own pictures.
- Cost: one render 23 s (stand-in) to 75 s (designs), below 1 GB: three more acquisitions.
- The first renders are kept in `renders_surface_rule/`, their script in `superseded/`.
- All sixteen renders are being repeated with the new rule, then the twelve design renders
  once more with the speeds ignored (H8) into `renders_saturated/`.

## 01:31 The sixteen renders with the second form of the rule are done

- 19 to 93 s each, at most 1.02 GB.
- Lumen seen in the slab it does not belong to (strongest sight per A-scan, summed): beds 2-3
  in the superficial slab 1.6 to 3.7 %, beds 0-1 in the deep slab 0 to 1.0 %: fringes below
  the threshold of 1 % lumen and voxels where vessels of both groups meet.
- Stand-in, both presets: "beds 0-2 / bed 3" by label gives the same mean grey as the preset's
  own depth rule to a tenth of a grey level (61.5 / 24.1, 57.3 / 23.6, 42.7 / 22.8, 40.5 / 22.9).
- **H9 confirmed on a design** (units, eye 2001, Zeiss, first form beside second): black
  share of the deep slab 5 % -> 11 % (real: 23 %), the disc in the zone faint, capillaries
  stand out against a darker ground. Mean grey as rendered now: Topcon superficial 42 to 52,
  deep 31 to 39; Zeiss superficial 35 to 40, deep 26 to 29 (real: 74, 81, 54, 28).
- Running: the twelve design renders with the speeds ignored.

## 01:37 All renders of the second form done; speeds ignored as well

- Twelve design renders with every lumen saturated (24 to 43 s): mean grey as rendered rises
  from 42-52 to 47-56 (Topcon superficial), 31-39 to 41-46 (Topcon deep), 35-40 to 36-41
  (Zeiss superficial), 26-29 to 30-33 (Zeiss deep).
- H10: the instrument and the networks do not mean the same speed. The interchange format
  defines `speed` as the mean over the lumen; the instrument's flow response divides it by a
  reference of 1.3 mm/s, which its design takes from adaptive-optics measurements, i.e. the
  speed of red cells (depth_flow_verified, row 33: 1.18 to 1.49 mm/s); red cells run in a
  column narrower than the lumen and about twice as fast as the mean. All three capillary
  designers write that the instrument should convert. Effect at the Triton interscan time: a
  capillary with a mean speed of 0.1 mm/s gets 0.43 of its signal where 0.68 would follow from
  the red-cell speed; at 0.3 mm/s 0.82 instead of 0.97. The designs' own speeds are already 2
  to 3 times too slow, so the two faults add up to the dark patches of H8.
  -> A third rendering of the designs, with speed x radius^2 / (radius - 0.9 um)^2 (the rule
  of the units design), is running; it becomes the alternative `red_cell_speed`.

## 01:40 Second assembly, check and look

- Display factors with the new renders: Topcon superficial 1.07, Topcon deep 1.81, Zeiss
  superficial 1.05, Zeiss deep 1.15.
- JPEG trace at the device grid: real Topcon 0.990 (0.975 to 1.000), simulated Topcon 0.984
  (0.971 to 0.991): equalised. Zeiss real 0.52, simulated 0.59 (no JPEG step either side).
- Equal for every tile: 608 x 608, 8 bit grey, 370,455 bytes, chunks IHDR + IDAT + IEND.
- What still separates real from simulated within a device and kind of slab
  (`trivial_check.json`; AUC of 0 or 1 = complete):
  - mean grey: Topcon superficial 73.5 +- 2.9 against 50.0 +- 4.0; Topcon deep 82.0 +- 3.3
    against 63.3 +- 4.8; Zeiss superficial 55.4 +- 2.6 against 39.0 +- 1.9: complete. Zeiss
    deep 29.7 +- 2.2 against 31.8 +- 1.3: overlapping (AUC 0.19).
  - black level of the Topcon deep slab (1st percentile 14 against 1) and the share of black
    pixels of the Zeiss slabs (0.13 against 0.07; deep 0.14 against 0.06);
  - fine detail: share of the spectrum's power in fine structure 0.28 to 0.43 in real tiles,
    0.15 to 0.29 in the designs: complete in all four kinds;
  - grain along rows against columns in Zeiss deep slabs (1.70 against 1.19): complete.
  A display factor cannot remove these: the superficial slabs are darker because their
  capillaries are dim beside the wide vessels, not because of their scale.
- Looked at thirty tiles in panel order at full size (7 to 24, 37 to 42, 55 to 60; tiles 1
  to 6 of the first assembly before) and at all 64 at half size, the four kinds side by side
  (`sheets/`): no border, no mark, no text; real and simulated in one format.
  What I see with the key open:
  1. simulated superficial tiles: capillaries faint, wide vessels crowd the fovea (fact 2);
  2. simulated Topcon deep tiles: a round speckled disc in the middle of the zone with a dark
     ring round it. It is the pit of the instrument's layer model (no inner layers inside
     0.75 of the zone radius, so the deep slab there lies in the outer nuclear layer, which
     the Triton preset gives the most noise voxels); the designer's own pictures show it too.
     Same in every design and in the stand-in;
  3. grey bands in simulated Topcon deep tiles where wide superficial vessels run above: the
     residual of the preset's removal of projections; real Topcon deep slabs show dark traces
     there;
  4. the two tiles of one eye, preset and slab from two designs share wide vessels and the
     motion line at the same row (tiles 019 and 022).

## 01:50 Red-cell speeds rendered; final assembly

- Twelve design renders with the speed of the red cells (49 to 72 s). Mean grey as rendered,
  deep slab: Topcon 36 to 42 (mean speed: 31 to 39; saturated: 41 to 46), Zeiss 28 to 31
  (26 to 29; 30 to 33). So the unit of the speed accounts for about two fifths of what the
  flow response takes away; the rest is the designs' slow and uneven flow itself.
- Final assembly (`scripts/assemble_panel.py`): the 64 tiles of the panel are byte for byte
  those of the second assembly (same SHA-256 over the tiles in order, 65e0aedf...).
  Four alternative sets with the same numbers and the same real tiles, one thing changed each
  (`alternatives/`): `as_rendered` (display factor 1), `intermediate_in_superficial` (beds 0-2
  / bed 3), `speeds_ignored` (every lumen saturated), `red_cell_speed`.
  Mean grey of the design tiles, real beside it (Topcon superficial, Topcon deep, Zeiss
  superficial, Zeiss deep; real 74, 82, 55, 30):
  panel 50, 63, 39, 32; as rendered 47, 35, 37, 28; intermediate in superficial 58, 50, 42, 31;
  speeds ignored 55, 70, 41, 33; red-cell speed 52, 67, 40, 32.
- Delivered and verified: `../tiles/` holds tile_001.png to tile_064.png and manifest.json
  (file, slab, field) and nothing else; `../key/` holds key.json and nothing else; 64 distinct
  tiles, 32 superficial and 32 deep; 32 real (16 Topcon, 16 Zeiss), 24 of the designs (4 per
  design and device), 8 of the stand-in; files written in the order of their numbers within
  2 s; the instrument copy has the checksum of the designer's file (2a826e44...).

## Where each hypothesis ended

| | Hypothesis | Outcome |
|---|---|---|
| H1 | The designs' layer files differ in form | confirmed: slabs by bed label |
| H2 | Real exports differ in something trivial | confirmed: JPEG history of OCTAGON, a border of one pixel (Topcon) and brighter edge rows (Zeiss); equalised by a JPEG step for simulated Topcon slabs and a crop of 8 pixels |
| H3 | Real scans are not centred on the fovea | confirmed (median 0.12 mm): simulated fields displaced by drawn real displacements, real scans limited to 0.25 mm |
| H4 | A surface midway between the complexes cuts by label | confirmed for the vessels (99 to 100 %), but see H9 |
| H5 | The flow response dims the designs' capillaries | confirmed: a tenth to a quarter of the mean grey |
| H6 | The Topcon export scales every picture, the preset has one scale | supported by the tight grey statistics of 36 eyes; simulated slabs get one display factor per device and kind (Topcon deep 1.81, the others 1.05 to 1.15) |
| H7 | The presets' own depth rules put the intermediate bed into the superficial slab | confirmed on the designs' own layers (100 %) |
| H8 | Dark patches in the deep tiles are slow capillaries, not missing ones | confirmed (growth, eye 57) |
| H9 | The noise-filled zone with a black disc was made by my first slab rule | confirmed; repaired by the second form (vessels by label, tissue by the preset's own slabs) |
| H10 | Instrument and networks do not mean the same speed | confirmed by the sources; not changed in the panel, rendered as an alternative |

## What a rater will probably see (key open, my reading; not a rating)

Simulated tiles of all three designs are easy to tell from real ones, for reasons that are
mostly not the capillary beds: dim capillaries beside bright wide vessels in the superficial
slab, too many wide vessels at the fovea, a speckled disc in the zone of Topcon deep slabs,
grey copies of superficial vessels in deep slabs, smoother grain. The deep beds of the three
designs differ visibly from each other (even net / bright knots / stars with gaps), which is
what the panel can still rank.

## 01:56 Closed

- Each alternative folder got a copy of the manifest, so that it can be handed to raters as it
  is. Bytecode caches removed from `../instrument/` and `scripts/`: `../instrument/` holds the
  copied prototype only.
- Where things are: panel `../tiles/` (64 tiles, manifest.json), key `../key/key.json`;
  alternatives `alternatives/<name>/`; what was done to every tile of every set
  `assemble_record.json`; display factors `display_fit.json`; the check `trivial_check.json`
  and `.txt`; settings of every render `renders*/<network>__<preset>/render.json`; sheets for
  looking (they show the key) `sheets/`; first form of the slab rule `renders_surface_rule/`
  and `superseded/`.
- To repeat: `scripts/render_all.sh`, `scripts/render_redcell.sh`, then
  `python -I scripts/assemble_panel.py` (it refuses to write into a tiles or key folder that
  is not empty) and `python -I scripts/check_tiles.py TILES KEY OUT`.
