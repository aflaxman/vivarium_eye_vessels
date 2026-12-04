## 9. Tests

### 9.1 The tests, by module

Codable invariants. Files: `tests/test_octa_<module>.py`, `tests/test_octa_package.py` (what one module
hands another, and the rules of the sources), `tests/test_vnv_octa_measures.py`,
`tests/test_vnv_octa_graders.py`, `tests/test_vnv_octa_continuity.py`, `tests/test_vnv_octa_fit.py`.
Tests that need real pictures or networks from outside the package are skipped where those are absent;
none downloads anything. "Synthetic network" is a hand-made pair of tables with a flat `Surfaces` object.
Every tolerance below was either measured on a right chain (the run is named) or follows from counting.
A test keeps its number from version 2. Where the build found that a test could not hold as it was
worded, the wording here is the one that the built test has, and says "as built"; 9.2 says which tests
exist, by file; 9.3 lists the tests that are new in this version. Every test runs with numpy set to
raise where it would warn, as Vivarium sets it for a whole process, so that a file passes alone exactly
when it passes with the others.

**presets**
- T-P1 Every preset is frozen. `preset()` raises `ValueError` naming the entry for an unknown preset, an
  unknown field, a value of another kind, a tuple of another length, a second name among the changes.
- T-P2 Every field of every preset has an entry in `EVIDENCE` with a kind in P, D, F, E, A, R; an F or E entry
  names a data set or an experiment and a statistic; an entry that names ROSE holds the DOI and the part of
  the set; a number that a fit is to set says "start value"; `flow_v_ref` is A on every preset.
- T-P3 A preset holds only str, int, float, bool, None, pairs of numbers and the four records; importing
  `octa` opens no file but its own code.
- T-P4 `looks_gain(c, 8)` is 1.000, 1.427, 1.479, 1.741, 2.005 (+/- 0.002) at c = 0, 0.27, 0.30, 0.45, 0.60;
  `looks_gain(0.45, n)` is 1.000, 1.239, 1.288, 1.383, 1.487, 1.893, 2.003 at n = 1, 2, 2.3, 3, 4, 12, 16;
  with `speckle_depth_um` 0, `plateau_gain(preset, s)` equals `looks_gain(speckle_cv x s, looks_max)`
  under the law of the preset. (The log-normal law; T-P6 has the other.)
- T-P5 `overlap_b` (the function) is 0.32 up to 11.5 um, 0.47 +/- 0.01 at 17.4, 0.63 at 23.0 and above; the
  three presets that hold its value hold it to 1e-12.

**surfaces**
- T-S1 `from_layer_grid` returns the arrays at the grid points and is bilinear between; it refuses a grid
  without one of the six arrays it needs, by name, and a place outside the grid (1e-6 mm of slack).
  `flat` returns its constants at every place.
- T-S2 `slab_bounds`: bottom at or below top everywhere; `ZEISS_OPL` = `RPE` - 110; `ZEISS_IPL` = 0.7
  `ZEISS_OPL`; a slab from the ILM begins at `z_ilm`.

**raster**
- T-R1 A long straight vessel, moved across itself to 16 places within a fine pixel, at 0, 15, 30 and 45
  degrees; the sum of the largest `cover` over the cells, taken over 200 whole columns of fine pixels,
  against the true area (200 x 2 r / cos of the angle). Along an axis of the grid within 1.5 % at every
  place for a radius from 0.2 fine pixels and within 0.5 % from 0.6 (the rule is exact there; what is
  left is the rounding to uint8). At the other angles the mean over the 16 places within 1.5 % for every
  radius from 0.3 fine pixels, and a single place within 13 % from 0.3 to 1 fine pixel, 5 % from 1 to 2,
  2.5 % from 2 to 4 and 1.5 % above (A10: 0.90 to 1.12, 0.964 to 1.048, 0.975 to 1.020, 0.989 to 1.011).
  As built: a radius that lies on the border of two bands is held to the wider one (at exactly 2 fine
  pixels and 45 degrees the rule is 2.53 % off at one place, 5 % allowed), and 2.5 % is held at 2.6 and
  at 4.0 fine pixels. The test sums over whole columns, not over a square window, whose corners cut a
  slanted strip.
- T-R2 Under its axis a level vessel **of one piece** at depth z with radius r occupies exactly the cells
  floor((z - r) / 5) to floor((z + r) / 5), and its looks in those cells sum to 1 + 2 r / 5 within 0.01
  per cell, at twenty depths z = 60 + u; a sloped one follows its axis. (As built: where pieces meet,
  the sum is a little more: 3.2.)
- T-R3 Two crossing vessels in one cell give the larger coverage and the larger looks, not the sums.
  T-R4 `raster.py` imports numpy alone and uses no power and no `hypot` (additions, multiplications,
  divisions and square roots only: its arrays are then the same under every set of instructions tried).

**scene**
- T-C1 Each of the seventeen cases of the table in 2.1 is decided where the table says: `check_network`
  raises `ValueError` naming the entry for its ten cases before more than 50 MB is taken; `build_scene`
  for the field outside the network; `acquire` for the two bad seeds and the unknown slab; the constructor
  of `Acquisition` for the unknown setting; the baseline and the seed 2^64 + 5 give pictures, and that
  seed's picture differs from the picture of seed 5. As built it is not one test: the ten cases and the
  field are held in the tests of the scene, the setting and the seeds in those of the randomiser, the
  three cases of `acquire` in its own; the baseline is the scan of the core (2.1) until packages 6 and
  7 are in.
- T-C2 A field whose border (2.1) is not inside `meta["field"]` raises; one that lies just inside does not.
  T-C3 The tables hash the same before and after `build_scene`, `acquire` and `labels`.
- T-C4 A vessel at -40 um and one at 400 um are both inside the depth axis, also where its lumen ends on
  the border of two cells; the first is in the superficial picture and label.
- T-C5 A slab with a lumen fraction below 0.02 gives a note. T-C6 Unknown columns are ignored; an unknown
  `kind`, `bed` or `role` is refused.
- T-C7 A 3 mm scene of 90,000 segments stays under 0.9 GB, a 6 mm scene of 370,000 under 2 GB, measured
  as the high-water mark of a process of its own that builds the scene dense; skipped where a system
  keeps none. (A4: 0.55 to 0.76 and 0.74 to 1.35 GB for a whole process with one acquisition and the
  measures; the built core: 0.39 and 0.70 GB, 3.14.)
- T-C8 A network in the form of 2.3 is refused by `check_network` and accepted after `legacy_network`; the
  tables given to the adapter are not changed; `labels(..., policies=True)` raises for the scene.

**acquire**
- T-A1 The same call gives the same arrays; in a fresh process the same digests of `linear` and of every
  picture that is not a JPEG.
- T-A2 One slab asked alone equals the same slab asked with others, also on a preset with a white per
  picture. A scene with a deeper depth axis (one vessel added far below every slab) gives the same
  superficial picture. With `motion` 0 instead of 1, every line without an event or strip is unchanged
  (package 7).
- T-A3 With and without the scene's cache the arrays are the same. On `angiovue_3mm`, counted from after
  the third of 30 randomised acquisitions (when two beam widths are cached), the cache holds at most two
  beam widths and the process grows by less than 50 MB. As built the test has a small form (a pattern of
  100 A-scans, planted defocus, memory counted by `tracemalloc`), because the core takes no drawn scan;
  the test as worded belongs to package 7 and runs in a process of its own.
- T-A4 Two seeds: correlation of the background on an empty field below 0.02 in absolute value (package
  6); of the speckle on a wide vessel of at least 2,000 pixels below 0.08 (its standard error is 0.014 to
  0.022).
- T-A5 `QUIET` gives the display of the clean signal: grey 0 at every pixel that lies further from every
  lumen than four sigmas of the beam along its wider axis plus four sigmas of `smooth_px` plus one pixel
  (where the two filters end), and `shot.linear[S]` of that acquisition equals the flow gain of the slab
  times `shot.clean[S]`.
- T-A6 The law: on the fine grid, without travel of the beam, the axis of a long straight vessel of radius
  r reads o / (B (1 - o) + o) with o = erf(r / (sigma sqrt 2)), within 0.02 (0.84 for 6.5 um, 8.6 um, 0.32);
  the centre of a channel of 64 um reads 1 within 0.01. With `scan_duty` 0.85 the noise-free signal of a
  thin line across the fast axis is wider than that of one along it: **on the fine grid** by the
  difference of the two sigmas of 3.4 within 5 % (0.75 um); at the A-scans, where the reading of four
  fine pixels and the pitch widen both lines alike, by the variance of the travel within 5 % (5.99 for
  6.02 um2), in both volumes (as built; version 2 asked the first of the picture, where the sigmas
  differ by 0.695 um for 0.748).
- T-A7 B3 of 8.2 through the noise-free chain, **read without the smoothing of a preset**: 24 and 32 um
  within 0.05 of the published ratios (0.919, 0.949); 8 and 12 um reported. With `smooth_px` 0.5 the four
  values are pinned to 0.01 (0.607, 0.714, 0.876, 0.922) and not held against the published ones.
- T-A8 Flow: speed 0 gives no signal, NaN the saturated signal, a red-cell speed of 0.1 mm/s 0.54 +/- 0.01
  of it on A3.
- T-A9 Looks (A1), on vessels of pieces of 10 um. (a) The mean along the axis of a level vessel of 40,
  60 and 100 um, its top 6, 7, 8, 9 and 10 um under the ILM, is the plateau gain within 2 % with
  `looks_max` 8 (measured 0.995 to 1.005 of it); without a limit (through `project(..., looks_max=
  math.inf)`: a preset without a limit has no unit V and `acquire` refuses it) it is `looks_gain(c, 1 +
  d / 5)` for a diameter d within 3 % (A1: within 1.1 % from 40 to 100 um). (b) Twenty parallel
  capillaries of 6.5 um at depths of 60 + u um, u = 0, 0.25 ... 4.75, 8 seeds: the greatest mean over the
  least is at most 1.06 (measured 1.03; one look per touched cell gives 1.12). (c) In a cell with one
  look the autocorrelation of the speckle at one A-scan is `speckle_corr` +/- 0.03 along the fast axis
  and 0 +/- 0.03 along the slow one.
- T-A10 A vessel of 20 um whose lumen reaches two slabs is in both pictures. Of a level vessel of 80 um
  whose top lies 6 um under the ILM, a slab that begins 50 um under the ILM shows nothing without tails
  (below 0.02 V over its axis; A1: 0.000, version 1: 1.00) and `tail_weight` V within 5 % with them
  (package 6); a capillary under that vessel is in no picture. As built the slab is cut from another
  surface (`NFL_GCL`, 30 um deep under flat surfaces, plus 20 um), because a slab whose top is counted
  from the ILM takes every cell above its top (3.7). The record's share of lumen outside the slabs asked
  for is right for a vessel below them.
- T-A11 Tails, read on the linear signal before any gain. A wide vessel above an empty deep slab: the raw
  deep slab reads `tail_weight` V over it (mean within 5 %) and `removal_residue` times that after
  removal; `replica` marks it. A lone capillary above an empty deep slab: the mean of its copy is
  `tail_weight` times the mean of its own picture value within 5 % (version 1: 1.3 to 1.5 times too
  much). A deep capillary under a vessel of 20 um is kept where its flow is above the residue of the tail
  and removed, and marked, where below. With `tail_by_calibre_um` above 0 the copy of a wide vessel is
  the weight of 3.8 for its calibre within 5 %, and with 0 every array is the one without the option.
- T-A12 Noise on an empty field: mean and SD of each slab equal those of the law for the K of the place
  within 3 %; the share of zeros is tested where the zone has no thickness (K = `cells_min`; 0.5^K for
  the Laplace family, 26.6 % at 1.91) within 3 % of itself (in tissue the share is 1 % and varies by 3 %
  of itself between fields: no test there); the noise of `all` is nowhere below that of `superficial` or
  `deep`; with `signal` -0.1 the mean is 1 - 0.2164 of the nominal within 2 %, with -0.3 it is 0.55 of it.
  With `scale_per_um` above 0 the scale of a place is that of 3.9 for its thickness, and with 0 every
  array is the one without the option.
- T-A13 Motion with a fixed plan: the lines that differ from the picture without motion are those of the
  events and strips; a bright line of strength s raises a pixel of value L by s tau (V - L) on average; a
  displaced line shows a vessel shifted by the planted offset within a quarter pixel. On a preset with two
  volumes: a strip shifts the vessel in the merged picture by its offset (one vessel, not two), with
  `doubling_um` 0; an event of one volume shows the vessel twice at half weight; events along columns
  occur at the rate of the preset (200 seeds, within three standard errors) and a line shows at half
  strength. **New**: a B-scan displaced by the largest offset that its preset can draw, in a scan with
  the strongest defocus of the randomiser (20 um), reads no place outside the fine grid, and the record
  says `limited` where the reach of 3.5 cut an offset.
- T-A14 Display: monotone in the linear value; at most `levels` grey values; `export_pixels` gives the
  shape of pictures and labels. The gain of a slab scales its flow and nothing else: on an empty field the
  picture of a slab is the same for every gain; with `background` 0 and `tails` 0 the linear picture is
  proportional to the gain. On a preset with a white per picture the `white_percentile` of the superficial
  picture lies at `white_grey` +/- 1 before the JPEG step, and `display_gain` changes no picture.
- T-A15 A blink band is zero in volume 0. T-A16 Reflectance: a tilt lowers the noise on one side by the
  factor g, not below 0.55; flow is zero where Lr <= -1; on PLEX Elite `signal` -0.2 leaves a wide vessel's
  brightness within 1 % while a floater dims it; the plateau of a wide vessel is the same within 1 % at
  the speckle settings 0.8 and 1.25 (mean of 8 seeds).
- T-A17 (as a warning; prints its numbers, which go into 3.14) A 3 mm scene of 90,000 segments is built
  in 40 s, acquired in 10 s and labelled in 15 s on one core. As built the first two are warned by
  processor time and the clock is printed beside them; the third comes with package 8.
- T-A18 The first check, in two parts; each statistic is the mean over four seeds (1 to 4) of the
  superficial picture of `angiovue_3mm` (`speckle_cv` 0.45, `looks_max` 8, flow response off, flat
  surfaces, `Acquisition(background=0, tails=0, motion=0)`), measured with `vnv/octa_measures.py`.
  (a) Always run: the synthetic network of 10.1, which the test builds. Capillary ridges 0.441 to 0.465 V,
  beading 0.158 to 0.178, grain of wide vessels 0.101 to 0.125, ridges 17.7 to 18.9 um and wide vessels
  62.0 to 65.0 um wide at half height (A7, 24 seeds: 0.453, 0.168, 0.113, 18.3, 63.5; **the built core:
  0.4544, 0.1681, 0.1126, 18.26, 63.58**). What this part catches and what it does not, as built: it
  fails a speckle of 0.35 or 0.55, an overlap constant of 0.60, a smoothing of 0.8 px, one volume in
  place of two, 4 or 16 looks seen in place of 8, a beam of 11.8 um and, only just and by the width of
  the ridges alone, a beam that does not travel (17.61 um for a lower limit of 17.7); it passes another
  correlation of the speckle along the fast axis (0.5 or 0). Version 2 said that it passes a beam that
  does not travel, which was read from a table without widths. "No limit on the looks", "one whole look
  per touched cell" and version 1's chain cannot be run through `acquire`; T-A9 (b) and (c) and T-A6 are
  the tests of what this part does not catch.
  (b) Needs the three cached networks of 10.1, else skipped: through `legacy_network`, on each of them
  ridges 0.530 to 0.562 V, beading 0.147 to 0.169, grain 0.100 to 0.128, and a median of 0.265 to 0.288 V
  (mesh), 0.235 to 0.256 (units), 0.251 to 0.273 (growth) (A7, 16 seeds each; the built core, four seeds:
  ridges 0.547 to 0.550, beading 0.156 to 0.161, grain 0.117 to 0.118, medians 0.246 to 0.277).
- T-A19 (needs the 6 mm network of 10.1 with its layer file, else skipped; mean of two seeds) The trunks
  are not in the deep slab: on `angiovue_6mm_hd` the deep slab without removal reads 0.55 to 0.70 V on wide
  superficial vessels (A4: 0.62 to 0.63; real 0.63; version 1: 0.96); on `triton_6mm` the copy of wide
  superficial vessels in the deep slab with removal lies between -0.2 and +0.2 (A4: 0.00 to +0.03; real
  -0.05; version 1: +0.75). (Package 6.)

**randomise**
- T-D1 The same seed gives the same settings; the generator is in the same state after `draw` whatever
  `amount`, `population`, `only` and `params` are.
- T-D2 For 200 seeds every artifact present at `amount` 0.5 is present at 1, and every one present for
  "healthy" is present for "clinic" (it holds because every healthy rate of `PARAMS` is at or below the
  clinic's; `parameters` does not enforce that of other numbers). T-D3 `amount` 0 gives the nominal
  settings with `motion` 0 (every factor 1, every added size 0); outside 0 to 1, and an unknown name in
  `only`, raise.
- T-D4 Over the seeds 0 to 1,999 the rates of defocus, tilt, floaters, blinks and vignette are those of
  the table within three standard errors, at `amount` 1 and at 0.5.

**labels**
- T-L1 Registration (6.1) with 20 planted events of 30 um and 5 strips, on a preset with one volume and on
  one with two: every label within 0.2 px of the noise-free picture, in displaced lines and in the others.
- T-L2 `lumen_<slab>` is the block mean of the occupancy of the slab; a wide vessel whose axis lies below
  the superficial slab and whose lumen reaches it has a lumen label on at least 99 % of the pixels where
  the noise-free superficial picture is above 0.6 V.
- T-L3 (needs the cached networks of 10.1, else skipped) V3 of 8.5: Dice of `visible` against the
  threshold detector over 20 noise seeds at least 0.90 in the superficial and in the deep slab of
  `angiovue_3mm` (A5, with the label made on the picture grid: 0.946 to 0.949 and 0.931 to 0.946).
  T-L4 V5 of 8.5.
- T-L5 Centre lines are one pixel wide (no 2 x 2 block is set) and connected along a vessel, with a free
  straight line at 45 degrees among the cases; their length by the count of 6.3 is 0.97 to 1.09 of the
  true length for every straight line and within 0.02 of cos a + (sqrt 2 - 1) sin a in the mean over the
  places of a line, and 0.99 to 1.06 for curved synthetic vessels (as built in the raster's tests;
  version 2 asked 8 % of every line, which the count itself misses at 22.5 degrees).
- T-L6 On a synthetic ring `zone_<slab>` is the inside of the ring less its lumen, within one pixel;
  `zone_outline` is the inside of the polygon.
- T-L7 The picture lines that differ between a shot with motion and the same shot without are exactly
  those that `bright_lines`, `dark_lines`, `blink` or `displacement_um` mark.
- T-L8 Every array has an entry in `LABELS` with its dtype, and every entry an array.
- T-L9 A segment with speed 0 is absent from the noise-free picture and present in `lumen_*` and
  `no_flow`.
- T-L10 (needs networks of the capillary model: a legacy network has no vessels to keep or drop) V4 of
  8.5; the share of the line pixels of `policy_thin` that lie on `policy_thick` is 0.4 to 0.6 (real
  0.51); two pictures of one scene with `signal` 0 and -0.2 differ in the amount of `policy_thin` (a
  level, not a quota).

**dataset**
- T-DS1 A run on two synthetic networks through `--networks`, one preset, two scans, writes the tree of
  section 7 with equal stems and equal picture sizes; a second call writes nothing; a run into a fresh
  directory gives the same bytes (preset without JPEG). Two runs with disjoint `--eyes` and `--no-finish`
  into one directory, then `--finish`, give the same tables as one run.
- T-DS2 Each harness folder has `meta.json` with the six keys and allowed values, pictures and labels of
  one size, labels of 0 and 255, and only the label folders of its row of the table. For 25 eyes with 2
  scans, and for 7 eyes with 3, no eye has pictures on both sides of the harness's cut (the last
  max(1, n // 10) sorted identifiers), and identifiers sort by eye for the eyes 5, 50 and 100000.
- T-DS3 With an empty data directory the run succeeds: no real picture is read. (With `--networks`
  until the capillary model is in the package; without it from then on.)
- T-DS4 `tests/test_packaging.py`: the entry point `octa_dataset` exists and starts, and every import is
  a declared requirement.
- T-DS5 `check_dictionary` passes on a fresh data set and raises when a column is added to a row, a key to
  an npz or a file to a folder; the README names the format version and the package version without a
  local part, holds no path of the machine and no address of a repository; its lines of code run; a
  killed run (rows missing for the last scans) is taken up again and ends with the same data set.
- T-DS6 Fixation and side: over 200 scenes the offsets have an SD of 0.12 mm +/- 0.02 per axis and none
  beyond 0.3 mm; `mirrored` is true for 40 to 60 % of 200 eyes; a mirrored eye's files are the flipped
  files of the same eye with `--no-mirror`; a label still lies within 0.2 px of its picture.

**fit**
- T-F1 `vnv/octa_fit.py` raises for a list of real files that holds a file of a test part of the harness
  (a ROSE-1 test folder, an Edinburgh region above 30, any OCTA-500 file), `--labels` for one of a
  validation part as well, and any fit for a file of a check part of 4.3 unless it is given the frozen
  report of that fit; the test uses file names only and needs no data.

**measures**
- T-M1 The 74 checks of the judge's `test_measures.py`. T-M2 The line detector finds every planted bright
  line of a share of 0.4, and 8 of 10 breaks of 2 px (on synthetic pictures).
- T-M3 No function of `octa_measures` takes an argument that says whether a picture is real or rendered,
  and none branches on a file name: a picture, a pixel size, a mask, and for a deeper slab the reference of
  its superficial picture (V, zone) are all it is given; the mask of the slab icon is chosen by the
  caller, by device, for real and rendered pictures alike (`valid_mask(preset, shape)`; no measure calls
  it).
- T-M4 No picture of a real data set is in the repository: the tree is searched for files with the digests
  of the cached sets (where the cache exists); as built, every file that git tracks or would take up and
  that is neither `.py`, `.md` nor `.rst` must be named in `FILES_OF_THE_REPOSITORY` of the test with a
  line that says what it holds (where git does not answer, every picture file); and no file under
  `octa/`, `vnv/octa_*` or their tests holds a literal array of more than 64 numbers.

### 9.2 Which tests the built core has (new in version 3)

At f929a9f the suite of the branch has 2,210 tests, 940 of them of the instrument and its measures, and
passes (the last check: 2,210 passed with the cached networks and the HRF data; 2,178 passed and 32 were
skipped without a cache, as on the continuous integration; not run: Python 3.12 and 3.13, an installed
wheel). By file (the counts are of collected tests):

| File | Tests | Holds of the list above | Not yet, and with which package it comes |
|---|---|---|---|
| `tests/test_octa_presets.py` | 171 | T-P1 to T-P5; every number of the six presets a second time (`SPECIFIED`); the numbers that rest on all 39 scans of ROSE-1 | T-P6, T-P7, and of T-P1 the refusal of a second name, which is built and held by no test (C) |
| `tests/test_octa_surfaces.py` | 72 | T-S1, T-S2; a slab in a pit; what is refused | - |
| `tests/test_octa_raster.py` | 90 | T-R1 to T-R4; the occupancy against the rule written out piece by piece and cell by cell, to the last value; lines and strokes against their rules; the thinning methods on the lines of the raster (T-L5's numbers) | T-R5 (C) |
| `tests/test_octa_scene.py` | 153 | T-C1 (the ten cases of `check_network`, the field, the baseline), T-C2, T-C3 for `build_scene`, T-C4 to T-C7, T-C8 without its clause on labels; `test_every_lumen_lies_inside_the_depth_axis`, `test_nothing_of_a_scene_can_be_changed`, `test_the_scene_of_a_cached_network` | T-C9 (C); the clauses of T-C3 and T-C8 on `labels` (8) |
| `tests/test_octa_randomise.py` | 225 | T-D1 to T-D4; the rule of `draw` written out a second time; `NUMBERS`; `THE_SCAN_OF_THE_SEED`; of T-C1 the unknown setting and the seeds | - |
| `tests/test_octa_acquire.py` | 96 | T-A1; T-A2 without its sentence on motion; T-A3 in its small form; T-A4 for the speckle; T-A5 to T-A9; T-A10 without its clause on tails; T-A14 without the shape of labels; T-A17 without the labels; T-A18 (a) and (b) (`test_the_first_check_of_the_core_on_the_synthetic_network`, `..._on_a_cached_network`); `test_the_channels_of_the_bench_through_the_noise_free_chain`; `test_a_scene_keeps_the_cells_of_two_beams`; `test_a_setting_whose_step_the_chain_does_not_have_is_refused`; `test_the_nominal_scan_is_not_taken_yet`; `test_what_a_scan_costs` | T-A20, T-A21 (C); T-A11, T-A12, T-A16, T-A19 and the clauses on tails and background (6); T-A13, T-A15, T-A3 as worded, the sentence on motion of T-A2 (7) |
| `tests/test_octa_package.py` | 48 | what one module hands another: the names by which the measures know a device and a slab, a vessel of the bench drawn and pictured where the bench reads it, slabs cut where a layer file puts its surfaces, the beam of every scan that the randomiser draws inside the fine grid, every setting of a scan acted on or refused by its name, a picture made without Vivarium and without the growth engine; the ratio of the measured V to the unit V; rules of the sources: the 74 public names (`PUBLIC`), type hints on every function, every file that is no source and no document named with what it holds; and, at f929a9f, a list of words that no source and no document may say, which package C takes out of the repository (10.2) | the seams of every new module, by the package that adds it |
| `tests/test_vnv_octa_measures.py` | 85 | T-M1 to T-M4; `REFERENCE_NUMBERS`, `REFERENCE_SCAN_SHA256`; the rule of a comparison from both sides; labels; the phantoms and readings of the bench, with the published numbers a second time (`PUBLISHED`) | - |

Not built: T-A11 to T-A13, T-A15, T-A16, T-A19, every T-L, every T-DS, T-F1. Helpers that the new tests
are to use (`tests/octa_helpers.py`): `gate_network()` (10.1 (a)), `little_eye()`, `cached(name)` (the
networks of 10.1 (b) and (c) from the cache directory, or a skip), `CORE = Acquisition(background=0.0,
tails=0.0, motion=0.0)`.

### 9.3 Tests that are new in version 3

- T-P6 (C) The Weibull law: `looks_gain(0.60, n, "weibull", 1)` is 1.000, 1.125, 1.399, 1.961, 2.129 at
  n = 1, 1.3, 2.3, 8, 12, and `looks_gain(0.35, n, "weibull", 3)` 1.000, 1.076, 1.234, 1.536, 1.624
  (+/- 0.003); the quantile function of P = 2 and 3 has mean 1 and the asked coefficient of variation
  within 0.002; an unknown law and a P outside 1 to 3 raise; `looks_gain(c, n)` with two arguments is
  the log-normal gain it was, to the last bit; and no call of `looks_gain` or `largest_look` in a
  source of the package leaves the law or the pairs to their defaults.
- T-P7 (C) `EVIDENCE` and 4.7: every preset has an entry for each of the six places that package C adds;
  no entry of a number that 4.6 calls a start value says "fitted"; the entries of `look_law` of every
  preset say "lognormal" and name the raw volume with kind R only for the form that it supports; no entry
  of `plex_3mm` or `plex_6mm` names a fit on real pictures.
- T-R5 (C) `occupancy(..., looks_rule="at_least_one")`: under the axis of a level vessel of one piece
  the looks of its cells sum to max(1, 2 r / 5) within 0.01 per cell, at twenty depths; `cover` and
  `moving` are the arrays of `plus_one`; an unknown rule raises; with `plus_one` every array is the one
  of the call without the argument.
- T-C9 (C) Roles by what they are: a network whose `meta["roles"]` holds the twelve names of capillary
  specification 3 and whose pieces carry those numbers is accepted and gives the pictures of the same
  pieces under the thirteen roles of the base; `legacy_network`, the phantoms of the bench and the
  helpers of the tests write `interchange.TREE_ROLES[0]` and the first role whose only kind is the
  capillary and whose beds hold the superficial bed, under either table (the tables are given to the
  test, not read from the installed format alone); no source under `octa/`, `vnv/octa_*` or their tests
  finds a role by `ROLES.index` or by a literal number. A network with `flow["solved"]` false gives a
  note. `scene.counts` holds `segments_over_15um`.
- T-A20 (C) **The forms change no picture of the built core**: with the six presets as package C leaves
  them, the digests of `test_the_first_check_of_the_core_on_the_synthetic_network` and of T-A1 (every
  array of a shot of each preset on `little_eye()`, taken at the tip of the branch before the package is begun and
  stored as numbers in the test) are unchanged, and `SPECIFIED` differs from before by the new fields
  alone. And the other forms act: with `look_law` "weibull" and a `speckle_cv` of 0.60 the mean along a
  wide vessel is the unit V of that preset within 2 % (T-A9 (a)); and the speckle factor of a lone
  capillary of 6.5 um (the mean of `flow` over `clean` of the projection at the A-scans on its axis; 8
  seeds, twenty depths 60 + u um) over that of a vessel of 60 um is, within 0.04, 0.74 (lognormal 0.45,
  `plus_one`), 0.63 (lognormal 0.45, `at_least_one`), 0.71 (weibull 0.60, `plus_one`) and 0.57 (weibull
  0.60, `at_least_one`): the quotient of the gains of 2.3 or 1.3 looks and of 8 looks (3.7).
- T-A21 (C) The unit V with a correlation along depth: `plateau_gain` of a preset with `speckle_depth_um`
  above 0 is the mean of the reference column of 3.7 (200,000 columns from the stream `plateau`), the
  same number in two processes; it falls with the correlation and is the gain without correlation at 0
  to the last bit; a wide vessel of T-A9 (a) rendered with 11 um along depth reads that unit within 2 %.
- T-A22 (6) Reflectance, noise and tails leave the core as it is: for `Acquisition(background=0,
  tails=0, motion=0)` every array of a shot is the array of the built core (the digests of T-A20).
- T-A23 (7) The reach of a displaced B-scan (3.5): `motion.reach_px` is 17, 21, 16, 23, 17, 19 fine
  pixels for the six presets at a defocus of 20 um and 24 without defocus; a plan never holds an offset
  beyond it.
- T-L11 (8) Policies are data: `labels(..., policies={"x": record})` draws by the record and by nothing
  else (two records that differ in one field give labels that differ as the field says: `lumen_um`,
  `level`, `ring_um`, `draw`, `stroke`, `expected_level`, `grey`, `add`); a record of another kind in a
  field raises by the name of the field; no branch of `labels.py` names a policy.
- T-L12 (8) A policy label never marks a pixel that no true vessel explains: on 20 noise seeds of one
  scene every policy label is the same array (it does not read the noise), and every marked pixel lies
  within the stroke or the expected footprint of a piece of the network.
- T-L13 (8) `policy_large` on the phantom of the bench (lumens of 10 to 60 um): the vessels from
  `lumen_um` on are marked and no other; the stroke of a vessel of lumen d is max(1, sqrt(w0^2 +
  (a d)^2) / pixel - margin) px wide within 0.3 px by area over length.
- T-G1 (9; `tests/test_vnv_octa_graders.py`) The measuring instruments on planted pictures: the
  estimator of 6.7 returns the ridge grey and the width at half height of planted lines of 3, 5 and 8 px
  within 0.5 px; the picture form of the large rule marks the lines above Z_STAR and no other; the cut
  at T_ALL marks a planted line at the grey scale it is given and the test records that it does not at
  another (26 grey levels brighter); the stroke of the thick rule is held against the width at half
  height at three heights; the calibration returns a planted cut within 0.5 um on phantoms rendered by
  the chain; the readers refuse a file of a validation or test part by its name.
- T-K1 (11; `tests/test_vnv_octa_continuity.py`) The 58 checks of the continuity measures on synthetic
  pictures; a planted net of 80 um meshes with planted gaps returns its closed share and its free ends
  per mm at the cut for 15 mm/mm2 within the tolerances of the reference's tests.
- T-DS7 (10) The README says what 7.4 lists: for a run with each of the six presets the sentences on the
  forms, the labels, the slabs, the flow, the fields and the test data are present, each computed from
  the run (a run with `--flow` and one without differ in that sentence and in no other; a run whose
  `large` cut is not calibrated says so); `run.json` holds the forms, `randomise.PARAMS` and every
  policy record with its tag, and a second process with another policy record is refused by the digest.
- T-F2 (9) The joint fit on planted truths (4.3, step 2, rule 5): on renderings of the synthetic network
  that stand in for real pictures, each of the four forms planted at one point is fitted by all four
  candidates; the fit returns the planted `speckle_cv` within its interval for the planted form, writes
  "not decided" for a number whose interval is its box, and refuses to read a check part before its
  numbers are frozen. Needs no real picture.
