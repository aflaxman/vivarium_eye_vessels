# Running log: blind panel on the OCTA instrument (tiles and key)

Task: 48 rendered tiles (6 networks x 2 prototypes x 2 presets x 2 slabs) and 24 real tiles
(OCTAGON Topcon 3 mm, AROMA Zeiss 3 mm), made alike in format, shuffled, with a manifest and a key.
I make the tiles and keep the key; I do not rate.

Everything I write is under judging_instrument/panel_work/, judging_instrument/tiles/ and
judging_instrument/key/. Times are machine time (UTC) of 2026-12-03.

## 00:27 Start (after a machine restart)
- The machine came up 4 minutes ago (uptime 4 min, 14 GB free). The folders panel_work/{export,physics,scripts},
  tiles/ and key/ exist and are empty but for panel_work/scripts/inspect_networks.py (written 00:20, before the
  restart; a first look at the six networks, no results kept). Nothing else survives, so I start from the beginning.
- A neighbour job uses judging_instrument/{measure_code,work,sheets}; I stay out of those.
- Rule I keep: one process at a time, no pools, under about 2 GB.

## 00:30 Reading: what each prototype takes and what the networks give
- Read both instrument designs (design.md, the two main modules, the export README) and the kit.
- physics: `render(nodes, segments, layers, preset, centre, seed, strengths, slabs, rules)`; slabs are cut in the volume
  between two surfaces, each a named layer boundary plus an offset (`TRITON_SLABS`, `ZEISS_SLABS`); `layers` is an object
  with `boundary(name, x_mm, y_mm)`. A position-dependent layer model can be given without touching the prototype.
- export: `Scene(nodes, segments, meta, preset, layers)`; `layers` gives two FLAT depths (`boundaries()`); segments are cut
  where their axis crosses them. Its presets name the same device rules in words (`slab_rule`) but the prototype has
  only the flat stand-in boundaries (0.091 and 0.200 mm).
- Networks: mesh and units ship `PREFIX_layers.npz` (boundaries on a grid: mesh nfl..opl, onl, pr at 50 um; units
  z_nfl_gcl..z_opl_onl, z_rpe at 20 um). growth ships none; its layer model is the class `Layers` in growth/proto.
- Ran scripts/inspect_networks.py (output: scripts/inspect_networks.out): six networks, 74,000 to 184,000 segments,
  all with speeds; capillary lumens 5.7 to 6.8 um (median).

## 00:36 Experiment: can the growth design's layer model be evaluated for the instrument?
- Hypothesis: `Layers(state["anat"], seed).boundaries(x, y)` plus the node column `lowered` (beds pushed down under wide
  vessels) reproduces where the growth network puts its beds, so the growth networks can be cut by layer like the others.
- Ran scripts/make_growth_layers.py 2001 and 57 (writes layers/growth_<eye>_layers.npz: boundaries on a 20 um grid, the
  lowered amount on a 5 um grid by linear interpolation between capillary nodes of beds 1 to 3).
- Result: deep-bed nodes minus (INL/OPL + lowered): median -0.1 / +0.2 um, 5 to 95 % within +-2.6 um, largest 16 / 9 um
  (eye 2001 / 57); intermediate bed minus IPL/INL within +-8.3 um (its own waviness). The traits of the rebuilt model equal
  those in the network's json. Verdict: holds; growth is cut by layer like mesh and units, no fall-back to bed labels.

## 00:33 Real exports: format facts (scripts/scan_real.py -> real_scan.json)
- OCTAGON 3 mm (36 eyes, 72 files): all 320 x 320, RGB with equal channels; 46 are JPEG inside a .tif name (standard
  tables at quality 75, the same in all 46), 26 are TIFF without compression (but see 01:06: their pixels carry the
  same JPEG history). In every file the first and the last COLUMN are
  darker (about 0.55 of their neighbours): a border the prototypes do not have. Eight eyes show a row whose mean steps
  by 49 to 122 grey levels (strong motion lines); the others step by 13 to 40.
- AROMA 3 mm: 137 scans, 300 x 300 8-bit grey PNG; 109 graded "Good" (25 of them with no artifact grade at all).
  The outermost row and column are about 10 % brighter than the inside.
- Consequences for the tiles: crop real and rendered alike; one JPEG history for all Triton-kind tiles.

## 00:43 to 00:50 Both prototypes copied and called from the copies
- panel_work/physics/ and panel_work/export/ are byte copies of the designers' proto/ folders (checksums of
  octa_instrument.py, instrument.py, raster.py, presets_fitted.json equal). Nothing in them is edited.
- scripts/render_physics.py: one tile through physics. The design's layers are handed over as an object with
  `boundary(name, x, y)`; the four outer-retina boundaries the designs do not ship (Henle, ELM, EZ, BM) follow the
  prototype's own default spacings. The volume gets the depth the slab and the lumens need (the module constant
  INNER_BOTTOM_UM, 205 um, is set at run time to what the network needs: 205 to 290 um in the batch).
- scripts/render_export.py (python -I -B): one tile through export. The prototype cuts at two flat depths only, so the
  node depths are rewritten piecewise linearly (surface between the slabs -> 0.100 mm, bottom of the deep slab -> 0.200 mm).
  In this prototype depth is read for slab membership only (its fitted presets have no axial term).
- First renders (mesh 2001, test/look_first_renders.png): physics 40 to 50 s and 0.97 GB per tile; export 13 s, 0.5 GB.

## 00:38 to 00:56 Experiment: which slab does each bed fall into under the device rules? (scripts/where_beds_fall*.py)
- Hypothesis: the device rules that both prototypes state, laid on each design's own layers, put NFL + superficial +
  intermediate bed in the superficial slab and the deep bed in the deep slab.
- Triton rule (ILM + 2.6 um | IPL/INL + 15.6 um | IPL/INL + 70.2 um): holds in all six networks, 100 % / 100 %.
- Zeiss rule as both prototypes state it (ILM | 0.7 x (RPE - 110 um) | RPE - 110 um): FAILS in five of six. The deep
  bed lies 2 to 6 um (median) ABOVE the surface between the slabs; share of its length in the SUPERFICIAL slab:
  mesh 2001 5 %, mesh 57 100 %, units 2001 89 %, units 57 78 %, growth 2001 72 %, growth 57 69 %. A "deep" slab
  rendered that way shows almost no vessels, whatever the instrument.
- Variants tried: 0.6 x (RPE - 110 um) (the published form of Kim 2016): deep slab holds 83 to 100 % of the deep bed
  (what is lost is the deep bed inside about 0.7 mm of the fovea in the units and growth networks, nothing in mesh), the
  superficial slab 99.6 to 100 % of the intermediate bed. IPL/INL + 15.6 um for both devices: 100 % / 100 %, but the
  Zeiss slab would no longer follow the RPE and real PLEX deep slabs do show a dark centre wider than the superficial one.
- Decision: Triton as stated; PLEX with 0.6 in place of 0.7. Same surfaces for both prototypes. To be reported as a
  problem of the layer models against the Zeiss rule, not of the instruments.

## 00:52 Experiment: why is the deep PLEX slab of physics nearly empty (mesh 2001, first render)?
- Hypothesis A: my layer adapter leaves the deep bed outside the slab. Hypothesis B: the instrument itself.
- Ran scripts/diag_physics.py (deep slab then IPL/INL + 15.6 um to RPE - 110 um, 17 bins thick): the noise-free signal
  of the slab has its 90th percentile at 0.30 and its 99th at 0.57 of the plateau, so the vessels ARE in the slab (A is
  wrong). The decorrelation before export has a MEDIAN of 0.24: the maximum over 17 bins of noise voxels is as bright
  as the capillaries. With speeds hidden (every lumen saturated) the 90th percentile is 0.39 instead of 0.30: the flow
  response (median 0.73 for deep capillaries of 0.24 mm/s) dims them further. Verdict: B. The physics prototype uses
  the speeds the new networks carry; the export prototype's presets take every lumen as saturated.

## 00:46 to 00:57 Screen for "a good scan", one code for real and rendered (scripts/quality.py)
- Statistic: background level of a row or column (30th percentile) minus the median of its 8 neighbours.
- Real OCTAGON 3 mm: clear white lines give 65 to 177 grey levels; pictures without a visible line 12 to 49.
  Looked at eight pictures across that range (test/look_lines_a.png, _b.png). Threshold: 50 grey levels.
- Test renders: export Triton seeds 1 and 2 carry strong lines (127 and 132); the others 6 to 30.

(Note at 00:59: the times of the five entries above were first written from memory and ran ahead of the clock;
they now carry the times of the files each entry made. From here on every entry is stamped with `date`.)

## 00:58 Batch started: all 48 rendered tiles (scripts/run_renders.py, log run_renders.log, record renders.json)
- Order: physics then export; design mesh, units, growth; eye 2001, 57; device triton, plex; slab superficial, deep.
  Tile i gets the noise seed 4101 + i; a rendering that is not a good scan (blink, band of changed gain, a line
  above 50 grey levels) is rendered again with the seed raised by 100; every attempt is kept in raw/.
- One process at a time. The machine is busy with other jobs (load average 11.6 on 4 cores at 00:59), so the
  physics tiles will take longer than the 45 s measured at 00:44.

## 01:00 Real eyes chosen (scripts/select_real.py -> real_selection.json; seed 20261203)
- OCTAGON: one right eye from each of the six age groups (six subjects): 10-19/2, 20-29/3, 30-39/1, 40-49/3, 50-59/2,
  60-69/1. In every group the first subject of the seeded order passed the line screen in both slabs (largest
  statistic 33 grey levels). Right eyes because the simulated eyes are right eyes (disc at positive x).
- AROMA: 23 candidates (quality Good, no artifact grade of any kind, right eye, both slabs pass the line screen);
  six different subjects drawn. Subject codes stay in panel_work/real_selection.json and do not enter the key.

## 01:03 Measurement: how far off the middle is the avascular zone in real scans? (scripts/real_fixation.py)
- Question: the rendered fields are centred on the fovea exactly; is that a give-away?
- Real: the darkest place of the blurred superficial picture lies a median 0.12 mm (OCTAGON, 36 eyes) and 0.16 mm
  (AROMA, 109 Good scans) from the middle; the 12 chosen eyes 0.02 to 0.29 mm.
- Decision: fields are left as the networks define them (centred). It is not something an export step equalises;
  it goes into the report as a difference that remains (a single picture does not show it; a count over tiles would).

## 01:04 Note: how the neighbour job (measure_code/render_lib.py) cuts slabs
- It gives every segment a depth by its bed label (beds at 14, 62, 115, 157 um) and renders with flat layers.
  Content of the slabs is then the same as here (superficial: NFL + superficial + intermediate bed; deep: deep bed),
  except that here, on the PLEX presets, the deep bed round the pit of the units and growth networks belongs to
  the superficial slab, because the slab surface follows the RPE as the device's does.

## 01:06 Experiment: JPEG history of the Triton-kind pictures (scripts/jpeg_history.py)
- Hypothesis: the real Triton files stored as TIFF are uncompressed, so real tiles differ among themselves and from
  the renderings in compression traces.
- Measure: share of the 8 x 8 DCT coefficients that sit on a multiple of the quality-75 step.
  Real OCTAGON stored as JPEG 0.59 to 0.66; stored as TIFF 0.60 to 0.66 (!); one more round trip at quality 75 changes
  either by 0.03 grey levels on average. Export Triton renderings 0.61 to 0.66 (the prototype compresses them).
  Physics Triton renderings 0.48 to 0.53. AROMA 0.37 to 0.49, PLEX renderings 0.41 to 0.51: no JPEG history.
  Pillow's quality-75 table equals the table inside the OCTAGON files, all 64 entries.
- Verdict: hypothesis wrong. EVERY real Triton file carries one quality-75 compression, the TIFF ones too. Only the
  physics Triton pictures lack it. The tile export gives exactly those one round trip; nothing else is recompressed.
- Side effect to report: a dark, smooth picture shows the 8 x 8 blocks more (block measure 1.13 on physics test
  pictures after the round trip, 1.00 on real ones).

## 01:05 Batch progress
- 9 physics tiles kept so far, 41 to 53 s each, 0.96 to 0.99 GB. One seed refused: physics mesh 57 plex superficial,
  seed 4107 drew a blink; seed 4207 kept.

## 01:10 Measurement: the dark centre of real deep slabs (scripts/real_dark_centre.py)
- Question behind it: the Zeiss slab surface follows the RPE, so round the pit it dips below the deep bed. Do real PLEX
  deep slabs show that (a dark centre wider than the avascular zone), or is it an oddity of the rule on paper?
- Radius at which the radial grey profile reaches half of its level at 0.9 to 1.2 mm:
  OCTAGON (Triton, 36 eyes): superficial 338 um, deep 412 um (deep wider by a median 75 um).
  AROMA Good (PLEX, 109 scans): superficial 338 um, deep 612 um (deep wider by a median 275 um, in 107 of 109 scans).
- Reading: real PLEX deep slabs do lose their vessels within about 0.6 mm of the fovea. With 0.6 x (RPE - 110 um) the
  units and growth networks lose the deep bed inside about 0.7 mm (scripts/where_beds_fall_rings.out), the mesh
  networks nowhere. This supports keeping an RPE-following surface for the PLEX presets (0.6) over IPL/INL + 15.6 um.

## 01:10 Measurement: grey level towards the edges (scripts/edge_profiles.py)
- Real Triton: only the outermost column on each side is dark (0.59 to 0.65 of the next). Real PLEX: only the outermost
  line is brighter (about 1.2 against 1.1). Renderings: no systematic edge. Cutting 8 pixels from every side of every
  tile removes both with a margin.

## 01:10 Decision: tiles are written as PNG without deflate compression
- Every file then has exactly 370,455 bytes whatever it shows (checked on three very different pictures), so file
  size cannot tell groups apart.

## 01:24 Batch finished: 48 of 48 rendered tiles kept (run_renders.log, renders.json, raw/)
- No prototype failed on any network. physics: 27 to 53 s and at most 1.08 GB per tile; export: 10 to 20 s, 0.55 GB.
- 15 renderings were not kept and rendered again with the seed raised by 100:
  physics 1 of 25 (mesh 57, PLEX superficial, seed 4107: blink);
  export 14 of 38, all with the Triton preset (14 of 26): a line above 50 grey levels in 10, a band of changed gain
  in 4. Worst case export mesh 2001 Triton deep: seeds 4126 to 4626 refused, 4726 kept.
  For comparison, 8 of the 36 real OCTAGON superficial pictures and 5 of the 36 deep ones are above the same threshold.
- Kept seeds other than 4101 + i: physics mesh 57 plex superficial 4207; export mesh 2001 triton superficial 4225,
  deep 4726; mesh 57 triton superficial 4229, deep 4230; units 57 triton superficial 4237, deep 4238;
  growth 2001 triton deep 4242; growth 57 triton superficial 4345.

## 01:25 Check: both prototypes got the same slab rule (scripts/check_same_rule.py, .out)
- The surfaces the physics prototype computes from the rules handed to it equal the panel's surfaces to 0.0000 um
  on the A-scan grid, all six networks, both devices.
- Export: the slab that the flattened depth gives a segment equals the slab of its true middle in all but at most
  0.016 % of the vessel length; 0.5 to 1.5 % of the length belongs to segments that cross the surface and are cut
  in two by the prototype; nothing lies below the deep slab.

## 01:25 Tiles, manifest and key written (scripts/make_tiles.py); checks (scripts/check_tiles.py -> checks.out)
- 72 tiles, tile_001.png to tile_072.png, shuffled with seed 20261203; real tiles sit at 8, 10, 12, 14, 17, 20, 27,
  28, 30 to 34, 37, 39, 46, 47, 52, 53, 60, 62, 63, 64, 67.
- The same in all 72: 608 x 608, 8-bit grey, not interlaced, chunks IHDR + IDAT + IEND only, 370,455 bytes,
  one modification time. Outer frame against the inside, first and last rows and columns: ranges of the rendered
  groups overlap the real ones in every kind of tile. Smallest and largest grey value: overlap.
- What still separates a rendered group from the real tiles of its kind without overlap (medians):
  mean grey level  Triton superficial real 73, physics 56, export 106; Triton deep 82 / 25 / 61;
                   PLEX superficial 54 / 40 / 98; PLEX deep 28.5 / 24.3 / 39.4;
  share of black pixels  Triton deep 0.001 % / 1.4 % / 0.03 %; PLEX superficial 12.7 % / 6.9 % / 4.8 %; PLEX deep
                   14.5 % / 2.5 % / 8.5 %;
  fine detail (mean step between neighbouring pixels)  physics 0.33 to 0.68 of real, export 1.12 to 1.27 of real
                   (Triton deep 0.74);
  banding  PLEX: row-to-row over column-to-column change of the line means real 0.41 and 0.46, export 0.46 and 0.48,
                   physics 2.0 and 3.3 (rows banded, where the real export has smoothed its rows);
  JPEG blocks (Triton kind; step at block edges over step in mid-block) real 0.99 and 0.98, export 1.01 and 1.01,
                   physics 1.10 and 1.20: the one round trip shows more on its darker, smoother pictures.
  None of these is a matter of file format; they are the pictures themselves.

## 01:26 Looked at the tiles (review/keyed_*.png: real / physics / export per kind; review/blind_*.png; five tiles
   at full size: 003, 004, 008 and others)
- No tile is blank, mirrored or of the wrong slab; the same large vessels appear in the physics and the export tile
  of a network; no text, border or mark. The real tiles carry no logo or scale bar.
- What the eye sees first (not a rating): physics tiles are dark with dim capillaries and, on PLEX, horizontal
  bands; export tiles are bright with an even, wire-like mesh; real tiles lie between and are rougher.

## 01:28 Experiment: what the Zeiss rule as both prototypes state it (0.7) would have shown
   (scripts/render_variant.py; variant/; review/zeiss_rule_0p6_above_0p7_below.png)
- Same seeds as the panel tiles, PLEX deep slab, 0.6 against 0.7:
  export mesh 57: mean grey 43.4 -> 10.8, 99th percentile 150 -> 26 (the deep bed is gone from the slab);
  export units 57: 39.7 -> 18.9 (deep bed left only in the corners); physics mesh 57: 24.1 -> 19.2, 99th 82 -> 56;
  physics units 57: 25.3 -> 20.3, 99th 108 -> 72.
- Confirms the measurement of 00:55: with 0.7 the deep PLEX tiles of five networks would show noise and residue only.

## 01:33 Check: every kept rendering against its record (renders.json and the 48 json records in raw/)
- physics: 24 tiles, Strengths() with every multiplier at 1 and no offsets; removal "residual" 0.33 (Triton) and 0.26
  (PLEX); volume bottom 205 to 290 um; no blink; 14 tiles carry a motion event, the strongest decorrelates 0.26 of a
  line (line statistic 33.5 grey levels: faint).
- export: 24 tiles, DEFAULT_STRENGTHS; removal "resolved" 0.48 and 0.26; JPEG 75 inside the prototype for the
  Triton; no band, no blink, no line of the prototype's strong class; 4 tiles carry a faint line (strongest 0.28),
  largest small raise 0.18; 0 to 4 displacement steps per tile.

## 01:32 Experiment: how much of the darkness of the physics tiles is the flow response? (scripts/diag_physics.py)
- mesh 2001, Triton preset, speeds as given against speeds hidden (every lumen saturated):
  superficial: mean grey 58.7 against 66.7 (real tiles 68 to 78); deep: 22.8 against 27.2 (real 77 to 85).
- Reading: the speeds dim the capillaries by about a tenth to a sixth of the mean grey; the deep slab stays three
  times darker than real either way. The darkness is the prototype's, not the speeds'.

## 01:34 Check: is the row banding one pattern in every tile? (scripts/banding_shared.py)
- Correlation between the row-mean residuals of two tiles of a group: median -0.02 to 0.09 in every group (rendered
  and real). The banding is drawn anew with each seed; no seeding fault. (Pairs of tiles of one network correlate up
  to 0.8 in the superficial slab: the same vessels.)
- Size of the banding (SD of the row residual, grey levels): PLEX real 0.9 and 1.5, export 1.7 and 2.2, physics 4.6
  and 6.7; Triton real 4.7 and 5.5, export 5.1 and 6.1, physics 2.4 and 4.5 (deep and superficial).

## 01:34 State at delivery
- tiles/: tile_001.png to tile_072.png and manifest.json. key/: key.json and nothing else.
- To make everything again, one process at a time, from panel_work/:
    python scripts/make_growth_layers.py 2001 layers/growth_2001_layers.npz   (and 57; with the project's PYTHONPATH line)
    python -I -B scripts/scan_real.py real_scan.json ; python -I -B scripts/screen_real.py ; python -I -B scripts/select_real.py
    python -I -B scripts/run_renders.py          (48 tiles; calls render_physics.py and render_export.py)
    python -I -B scripts/make_tiles.py ; python -I -B scripts/check_tiles.py ; python -I -B scripts/review_sheets.py
- Private to the maker (they show the key in one form or another; raters get tiles/ only): renders.json, raw/,
  tiles_private.json, real_selection.json, checks.json, review/, variant/, test/.

## 01:37 Delivered
- Reported to the workflow: tiles folder, manifest, key, 72 tiles, how they were rendered, and the problems
  (the Zeiss rule on these layer models first; then growth's layers, the flat cut of export, the volume depth and
  the flow response of physics, the 15 refused seeds, what still separates the groups, the JPEG history, the
  give-aways over the whole set, the crop, the choice of real eyes).
- capillaries_spec.md had not appeared by 01:36; nothing here depends on it.
- Honest note on "one process at a time": the 48 renderings and every other rendering ran strictly one after the
  other; a few short measurement scripts on the real files (seconds each, small) ran while the batch was running.
