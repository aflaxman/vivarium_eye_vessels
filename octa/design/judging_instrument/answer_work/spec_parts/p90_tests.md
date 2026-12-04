## 9. Tests

Codable invariants. Files: `tests/test_octa_<module>.py`, `tests/test_vnv_octa_measures.py`,
`tests/test_vnv_octa_fit.py`. Tests that need real pictures or networks from outside the package are
skipped where those are absent; none downloads anything. "Synthetic network" is a hand-made pair of
tables with a flat `Surfaces` object. Every tolerance below was either measured on a right chain in this
session (the run is named) or follows from counting; version 1 had ten tests that a right implementation
fails or that cannot be coded as worded (the attack's fault 16), and each is reworded here.

**presets**
- T-P1 Every preset is frozen. `preset()` raises `ValueError` naming the entry for an unknown preset, an
  unknown field, a value of another kind, a tuple of another length.
- T-P2 Every field of every preset has an entry in `EVIDENCE` with a kind in P, D, F, E, A; an F or E entry
  names a data set or an experiment and a statistic; an entry that names ROSE holds the DOI and the part of
  the set; `flow_v_ref` is A on every preset.
- T-P3 A preset holds only str, int, float, bool, None, pairs of numbers and the four records; importing
  `octa` opens no file.
- T-P4 `looks_gain(c, 8)` is 1.000, 1.427, 1.479, 1.741, 2.005 (+/- 0.002) at c = 0, 0.27, 0.30, 0.45, 0.60;
  `looks_gain(0.45, n)` is 1.000, 1.239, 1.288, 1.383, 1.487, 1.893, 2.003 at n = 1, 2, 2.3, 3, 4, 12, 16;
  `plateau_gain(preset, s)` equals `looks_gain(speckle_cv x s, looks_max)`.
- T-P5 `overlap_b` (the function) is 0.32 up to 11.5 um, 0.47 +/- 0.01 at 17.4, 0.63 at 23.0 and above.

**surfaces**
- T-S1 `from_layer_grid` returns the arrays at the grid points and is bilinear between; it refuses a grid
  without one of the six arrays it needs, by name. `flat` returns its constants at every place.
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
  The test sums over whole columns, not over a square window, whose corners cut a slanted strip.
- T-R2 Under its axis a level vessel at depth z with radius r occupies exactly the cells floor((z - r) / 5)
  to floor((z + r) / 5), and its looks in those cells sum to 1 + 2 r / 5 within 0.01 per cell, at twenty
  depths z = 60 + u; a sloped one follows its axis.
- T-R3 Two crossing vessels in one cell give the larger coverage and the larger looks, not the sums.
  T-R4 `raster.py` imports numpy alone. (There is no T-R5: lines are thinned by scikit-image, T-L5.)

**scene**
- T-C1 Each of the seventeen cases of the table in 2.1 is decided where the table says: `check_network`
  raises `ValueError` naming the entry for its ten cases before more than 50 MB is taken; `build_scene`
  for the field outside the network; `acquire` for the two bad seeds and the unknown slab; the constructor
  of `Acquisition` for the unknown setting; the baseline and the seed 2^64 + 5 give pictures, and that
  seed's picture differs from the picture of seed 5.
- T-C2 A field whose border (2.1) is not inside `meta["field"]` raises; one that lies just inside does not.
  T-C3 The tables hash the same before and after `build_scene`, `acquire` and `labels`.
- T-C4 A vessel at -40 um and one at 400 um are both inside the depth axis; the first is in the
  superficial picture and label.
- T-C5 A slab with a lumen fraction below 0.02 gives a note. T-C6 Unknown columns are ignored; an unknown
  `kind`, `bed` or `role` is refused.
- T-C7 (slow) A 3 mm scene of 90,000 segments stays under 0.9 GB, a 6 mm scene of 370,000 under 2 GB (A4:
  0.55 to 0.76 and 0.74 to 1.35 GB for the whole process with one acquisition and the measures).
- T-C8 A network in the form of 2.3 is refused by `check_network` and accepted after `legacy_network`; the
  tables given to the adapter are not changed; `labels(..., policies=True)` raises for the scene.

**acquire**
- T-A1 The same call gives the same arrays; in a fresh process the same digests of `linear` and of every
  picture that is not a JPEG.
- T-A2 One slab asked alone equals the same slab asked with others, also on a preset with a white per
  picture. A scene with a deeper depth axis (one vessel added far below every slab) gives the same
  superficial picture. With `motion` 0 instead of 1, every line without an event or strip is unchanged.
- T-A3 With and without the scene's cache the arrays are the same. On `angiovue_3mm`, counted from after
  the third of 30 randomised acquisitions (when two beam widths are cached), the cache holds at most two
  beam widths and the process grows by less than 50 MB.
- T-A4 Two seeds: correlation of the background on an empty field below 0.02 in absolute value; of the
  speckle on a wide vessel of at least 2,000 pixels below 0.08 (its standard error is 0.014 to 0.022).
- T-A5 `QUIET` gives the display of the clean signal: grey 0 at every pixel that lies further from every
  lumen than four sigmas of the beam along its wider axis plus four sigmas of `smooth_px` plus one pixel
  (where the two filters end), and `shot.linear[S]` of that acquisition equals the flow gain of the slab
  times `shot.clean[S]`.
- T-A6 The law: on the fine grid, without travel of the beam, the axis of a long straight vessel of radius
  r reads o / (B (1 - o) + o) with o = erf(r / (sigma sqrt 2)), within 0.02 (0.84 for 6.5 um, 8.6 um, 0.32);
  the centre of a channel of 64 um reads 1 within 0.01. With `scan_duty` 0.85 the noise-free picture of
  a thin line across the fast axis is wider than that of one along it, by the difference of the two
  sigmas of 3.4 within 5 %.
- T-A7 B3 of 8.2 through the noise-free chain: 24 and 32 um within 0.05 of the published ratios; 8 and 12
  um reported.
- T-A8 Flow: speed 0 gives no signal, NaN the saturated signal, a red-cell speed of 0.1 mm/s 0.54 +/- 0.01
  of it on A3.
- T-A9 Looks (A1). (a) The mean along the axis of a level vessel of 40, 60 and 100 um, its top 6, 7, 8, 9
  and 10 um under the ILM, is the plateau gain within 2 % with `looks_max` 8 (measured 0.995 to 1.005 of
  it); with `looks_max` infinite it is `looks_gain(c, 1 + d / 5)` for a diameter d within 3 % (A1: within
  1.1 % from 40 to 100 um). (b) Twenty parallel capillaries of 6.5 um at depths of 60 + u um, u = 0, 0.25
  ... 4.75, 8 seeds: the greatest mean over the least is at most 1.06 (measured 1.03; one look per
  touched cell gives 1.12). (c) In a cell with one look the autocorrelation of the speckle at
  one A-scan is `speckle_corr` +/- 0.03 along the fast axis and 0 +/- 0.03 along the slow one.
- T-A10 A vessel of 20 um whose lumen reaches two slabs is in both pictures. Of a level vessel of 80 um
  whose top lies 6 um under the ILM, a slab that begins 50 um under the ILM shows nothing without tails
  (below 0.02 V over its axis; A1: 0.000, version 1: 1.00) and `tail_weight` V within 5 % with them; a
  capillary under that vessel is in no picture. The record's share of lumen outside the slabs asked for is
  right for a vessel below them.
- T-A11 Tails, read on the linear signal before any gain. A wide vessel above an empty deep slab: the raw
  deep slab reads `tail_weight` V over it (mean within 5 %) and `removal_residue` times that after
  removal; `replica` marks it. A lone capillary above an empty deep slab: the mean of its copy is
  `tail_weight` times the mean of its own picture value within 5 % (version 1: 1.3 to 1.5 times too
  much). A deep capillary under a vessel of 20 um is kept where its flow is above the residue of the tail
  and removed, and marked, where below.
- T-A12 Noise on an empty field: mean and SD of each slab equal those of the law for the K of the place
  within 3 %; the share of zeros is tested where the zone has no thickness (K = `cells_min`; 0.5^K for
  the Laplace family, 26.6 % at 1.91) within 3 % of itself (in tissue the share is 1 % and varies by 3 %
  of itself between fields: no test there); the noise of `all` is nowhere below that of `superficial` or
  `deep`; with `signal` -0.1 the mean is 1 - 0.2164 of the nominal within 2 %, with -0.3 it is 0.55 of it.
- T-A13 Motion with a fixed plan: the lines that differ from the picture without motion are those of the
  events and strips; a bright line of strength s raises a pixel of value L by s tau (V - L) on average; a
  displaced line shows a vessel shifted by the planted offset within a quarter pixel. On a preset with two
  volumes: a strip shifts the vessel in the merged picture by its offset (one vessel, not two), with
  `doubling_um` 0; an event of one volume shows the vessel twice at half weight; events along columns
  occur at the rate of the preset (200 seeds, within three standard errors) and a line shows at half
  strength.
- T-A14 Display: monotone in the linear value; at most `levels` grey values; `export_pixels` gives the
  shape of pictures and labels. The gain of a slab scales its flow and nothing else: on an empty field the
  picture of a slab is the same for every gain; with `background` 0 and `tails` 0 the linear picture is
  proportional to the gain. On a preset with a white per picture the `white_percentile` of the superficial
  picture lies at `white_grey` +/- 1 before the JPEG step, and `display_gain` changes no picture.
- T-A15 A blink band is zero in volume 0. T-A16 Reflectance: a tilt lowers the noise on one side by the
  factor g, not below 0.55; flow is zero where Lr <= -1; on PLEX Elite `signal` -0.2 leaves a wide vessel's
  brightness within 1 % while a floater dims it; the plateau of a wide vessel is the same within 1 % at
  the speckle settings 0.8 and 1.25 (mean of 8 seeds).
- T-A17 (slow, as a warning; prints its three numbers, which go into 3.14) A 3 mm scene of 90,000 segments
  is built in 40 s, acquired in 10 s and labelled in 15 s on one core.
- T-A18 The first checkpoint, in two parts; each statistic is the mean over four seeds of the superficial
  picture of `angiovue_3mm` (`speckle_cv` 0.45, `looks_max` 8, flow response off, flat surfaces,
  `Acquisition(background=0, tails=0, motion=0)`), measured with `vnv/octa_measures.py`.
  (a) Always run: the synthetic network of 10.1, which the test builds. Capillary ridges 0.441 to 0.465 V,
  beading 0.158 to 0.178, grain of wide vessels 0.101 to 0.125, ridges 17.7 to 18.9 um and wide vessels
  62.0 to 65.0 um wide at half height (A7, 24 seeds: 0.453, 0.168, 0.113, 18.3, 63.5; SD between single
  seeds 0.004, 0.002, 0.004). What this part catches and what it does not (A7, eleven wrong chains, each
  as the mean of four seeds): it fails a speckle of 0.35 or 0.55 (ridges 0.477 and 0.429), no limit on
  the looks (0.413), version 1's chain (0.416), B 0.60 (0.360), a smoothing of 0.8 px (0.345), one volume
  in place of two (beading 0.214) and, only just, a beam of 11.8 um (ridges 0.438). It passes one whole
  look per touched cell with eight cells seen, no travel of the beam and a speckle correlation of 0.5:
  T-A9 (b), T-A6 and T-A9 (c) are the tests of those.
  (b) Needs the three cached networks of 10.1, else skipped: through `legacy_network`, on each of them
  ridges 0.530 to 0.562 V, beading 0.147 to 0.169, grain 0.100 to 0.128, and a median of 0.265 to 0.288 V
  (mesh), 0.235 to 0.256 (units), 0.251 to 0.273 (growth) (A7, 16 seeds each).
- T-A19 (needs the 6 mm network of 10.1 with its layer file, else skipped; mean of two seeds) The trunks
  are not in the deep slab: on `angiovue_6mm_hd` the deep slab without removal reads 0.55 to 0.70 V on wide
  superficial vessels (A4: 0.62 to 0.63; real 0.63; version 1: 0.96); on `triton_6mm` the copy of wide
  superficial vessels in the deep slab with removal lies between -0.2 and +0.2 (A4: 0.00 to +0.03; real
  -0.05; version 1: +0.75).

**randomise**
- T-D1 The same seed gives the same settings; the generator is in the same state after `draw` whatever
  `amount`, `population` and `only` are.
- T-D2 For 200 seeds every artifact present at `amount` 0.5 is present at 1, and every one present for
  "healthy" is present for "clinic". T-D3 `amount` 0 gives the nominal settings with `motion` 0 (every
  factor 1, every added size 0); outside 0 to 1, and an unknown name in `only`, raise.
- T-D4 Over 2,000 seeds the rates of defocus, tilt, floaters and blinks are those of the table within
  three standard errors.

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
- T-L5 Centre lines are one pixel wide (no 2 x 2 block is set), connected along a vessel, and their
  length by the count of 6.3 is within 8 % of the true length for straight and curved synthetic vessels.
- T-L6 On a synthetic ring `zone_<slab>` is the inside of the ring less its lumen, within one pixel;
  `zone_outline` is the inside of the polygon.
- T-L7 The picture lines that differ between a shot with motion and the same shot without are exactly
  those that `bright_lines`, `dark_lines`, `blink` or `displacement_um` mark.
- T-L8 Every array has an entry in `LABELS` with its dtype, and every entry an array.
- T-L9 A segment with speed 0 is absent from the noise-free picture and present in `lumen_*` and
  `no_flow`.
- T-L10 (needs networks of the capillary model: a legacy network has no vessels to keep or drop) V4 of
  8.5; the share of the pixels of `policy_thin` that lie inside `policy_thick` is 0.4 to 0.6 (public
  0.48 to 0.50); two pictures of one scene with `signal` 0 and -0.2 differ in the length of `policy_thin`
  (a level, not a quota).

**dataset**
- T-DS1 A run on two synthetic networks through `--networks`, one preset, two scans, writes the tree of
  section 7 with equal stems and equal picture sizes; a second call writes nothing; a run into a fresh
  directory gives the same bytes (preset without JPEG). Two runs with disjoint `--eyes` and `--no-finish`
  into one directory, then `--finish`, give the same tables as one run.
- T-DS2 Each harness folder has `meta.json` with the six keys and allowed values, pictures and labels of
  one size, labels of 0 and 255, and only the label folders of its row of the table. For 25 eyes with 2
  scans, and for 7 eyes with 3, no eye has pictures on both sides of the harness's cut (the last
  max(1, n // 10) sorted identifiers), and identifiers sort by eye for the eyes 5, 50 and 100000.
- T-DS3 With an empty data directory and no network the run succeeds: no real picture is read.
- T-DS4 `tests/test_packaging.py`: the three entry points exist and every import is a declared
  requirement.
- T-DS5 `check_dictionary` passes on a fresh data set and raises when a column is added to a row, a key to
  an npz or a file to a folder; the README names the format version and the package version without a
  local part, holds no path of the machine and no address of a repository; its lines of code run; a
  killed run (rows missing for the last scans) is taken up again and ends with the same data set.
- T-DS6 Fixation and side: over 200 scenes the offsets have an SD of 0.12 mm +/- 0.02 per axis and none
  beyond 0.3 mm; `mirrored` is true for 40 to 60 % of 200 eyes; a mirrored eye's files are the flipped
  files of the same eye with `--no-mirror`; a label still lies within 0.2 px of its picture.

**fit**
- T-F1 `vnv/octa_fit.py` raises for a list of real files that holds a file of a test part of the harness
  (a ROSE-1 test folder, an Edinburgh region above 30, any OCTA-500 file), and `--labels` for one of a
  validation part as well; the test uses file names only and needs no data.

**measures**
- T-M1 The 74 checks of the judge's `test_measures.py`. T-M2 The line detector finds every planted bright
  line of a share of 0.4, and 8 of 10 breaks of 2 px.
- T-M3 No function of `octa_measures` takes an argument that says whether a picture is real or rendered,
  and none branches on a file name: a picture, a pixel size, a mask, and for a deeper slab the reference of
  its superficial picture (V, zone) are all it is given; the mask of the slab icon is chosen by the
  caller, by device, for real and rendered pictures alike.
- T-M4 No picture of a real data set is in the repository: the tree is searched for files with the digests
  of the cached sets (where the cache exists); every picture file in the repository (png, jpg, tif, bmp,
  gif, npy, npz) must be on a list of named files in the test, with a line that says what it is; and no
  file under `octa/`, `vnv/octa_*` or their tests holds a literal array of more than 64 numbers.
