# Both OCTA instrument prototypes measured against real exports

One measurement code, written from definitions and tested on synthetic pictures (74 checks), was applied to real
exports of six devices and slabs and to renderings of both prototypes on the same twelve networks: the three
stand-ins and the nine networks of the capillary designs "mesh", "units" and "growth". "Thin volume" is the
prototype in `design/physics`, "export" the one in `design/export`. Counts of what was rendered and measured are
at the end of this summary; every number below is in `measure.json`, every step in `measure_log.md`.

## Summary

1. Real superficial slabs lie between the two prototypes on every device at 3 mm. Median grey level, real against
   thin volume against export, on the designs' networks: AngioVue 46 / 24 to 27 / 74 to 78; Triton 63 / 38 to 44
   / 72 to 76; PLEX Elite 43 / 26 to 27 / 70 to 76. Capillary ridges over the plateau of wide vessels: 0.556 /
   0.38 to 0.46 / 0.68 to 0.74 (AngioVue). Skeleton length by one fixed rule: 13.8 / 7.5 to 8.8 / 23.6 to 26.5
   mm/mm2. At 6 mm (same order): AngioVue HD 45 / 33 to 35 / 86 to 95; Triton 65 / 45 to 47 / 83 to 91; PLEX Elite 79 / 46 / 74 to 80. There the thin
   volume is near the sparse, dark AngioVue HD pictures of the Edmond controls (density 0.26 against 0.29) and the
   export prototype near the bright, dense PLEX pictures (0.71 against 0.68); neither is near the other's.
2. The darkness is not the stand-in's. The designs' networks render as dark as the stand-in in the thin-volume
   prototype and too bright in the export prototype. The thin-volume prototype is dark because a capillary fills
   a third of its 18 um axial gate: a lone 6 um capillary reads 0.23 of the plateau, against 0.52 in the export
   prototype; in a rendered eye 0.27 against 0.64 V; real ridges stand at 0.556 V. It reaches the superficial
   slab of ROSE-1 only with saturated capillaries of 8 to 9 um, and then its slab of both complexes is 25 to 40 %
   too bright. With a gate of 10 um (or B 0.15) capillaries of 6 um would do.
3. The export prototype's law (bench beam 8.6 um, B 0.32) agrees with Su's chip, comes within 0.5 um of Mo's
   mean widening on phantoms (+6.2 um) and gives the real ridge brightness for lumens of 4.5 to 6.5 um. What it lacks is any loss of capillaries:
   it reads no speeds at nominal, draws an unperfused capillary at full brightness, and shows every capillary of
   a slab (24 to 26 mm/mm2 where ROSE-1 shows 13.8). In a rendered eye it widens vessels by 6 to 10 um over Mo's
   lumens in the superficial slab and by 11.3 um in Mo's slab of both complexes, where Mo found 5.7, because its
   slabs are too full.
4. The network matters less than the instrument for everything that was asked of the pair: vessel density,
   skeleton length, distance to the nearest vessel and zone area move by 3 to 20 real SDs with the instrument
   and by 0.4 to 2 with the choice among the three designs. The network's own share of the darkness is its
   speeds, four to seven times slower than adaptive optics measures, which cost the thin-volume prototype 5 to
   10 grey levels.
5. The real target is a range. Two real AngioVue 3 mm sets, both called superficial, differ by a factor of 1.6
   in skeleton length (ROSE-1 13.8, Edinburgh regions 22.3 mm/mm2); the Edinburgh regions have the numbers of
   ROSE-1's slab of both complexes. Real deep exports are shown about 1.25 times brighter than the same structures
   in the combined slab, and the combined slab is not the plain maximum of the two. Neither prototype has these
   display scales, and neither can have the superficial and the combined slab right at once.
6. On the quantities that the instrument alone decides the two are close: over the 16 device slabs the thin
   volume is near on 332 of 428 such quantities and the export prototype on 324 (per superficial 3 mm slab, of
   30: 24, 20, 25 against 26, 24, 25 on AngioVue, Triton, PLEX). On the quantities that also depend on the
   network the export prototype is near more often (249 against 169 of 493). The thin volume has the real
   beading of capillaries on AngioVue and on PLEX Elite at 3 mm (CV along the course near in 4 of 7 real sets,
   the export prototype in 2; on Triton both are too smooth) and Mo's widening in the eye; the export prototype
   has the real grain of wide vessels at 3 mm (at 6 mm both are too grainy) and the real size of the zone at
   3 mm (0.29 to 0.30 mm2 against 0.28 to 0.51 real; thin volume 0.85 to 0.89).
7. Bench: both hold Su's law for wide channels and are 4 to 8 % low for thin ones; neither has Mo's independence
   of the lumen (slopes of -0.15 to -0.7 um per um); Mo's "smallest width of 11 um" is the pixel of the export
   grid and no miss of either; Yao's Otsu widths are missed by both; Gao's rise of the mean background is there
   in both, the published fall of its relative spread in neither.
8. Line events: real pictures hold 0.3 to 1.3 per picture. The thin volume is within two standard errors of the
   real rate in 9 of 12 cases (three times too many along AngioVue 3 mm columns, a third of the real rate on
   Triton); the export prototype in 8 of 12 (1.7 times too many on Triton, too few on PLEX Elite). The detector
   finds every planted bright line from a share of 0.2 to 0.4 on and 8 or 9 of 10 breaks of 2 px and more.
9. Flow: the thin volume reads speeds (a 6 um capillary at 0.1 mm/s reads 0.56 of saturated, at 0 nothing); the
   export prototype reads none at nominal and draws an unperfused capillary at full brightness.

### Verdict

Neither prototype can be taken as it is, and they fail in opposite directions on the one thing that decides how a
capillary bed looks: how bright a capillary is against a wide vessel and how many capillaries a slab shows.

- Thin volume: shows too little. Axial fill of capillaries (gate 18 um), a flow response fed with slow speeds, a
  black superficial zone on AngioVue 3 mm, a nearly empty deep Triton slab, wide vessels 30 to 100 % too grainy
  on AngioVue and PLEX Elite. Nearer where real pictures are sparse (ROSE-1 slab of both complexes, AngioVue HD
  6 mm, the deep slab of PLEX Elite 3 mm); has the real beading of capillaries on AngioVue and on PLEX Elite at
  3 mm and Mo's widening inside a rendered eye; the only one that can render a capillary without flow.
- Export: shows too much. No loss of capillaries at all, capillaries too smooth and too alike, a slab of both
  complexes that is far too full. Nearer where real pictures are full (Edinburgh regions, PLEX Elite 6 mm, Triton
  deep slabs) and on more of the quantities that depend on the network (249 against 169 of 493 near); a fifth of
  the time and under half the memory; its capillary law agrees with Su, comes within 0.5 um of Mo's mean on
  phantoms and gives the real ridge brightness for lumens of 4.5 to 6.5 um.
- The stand-in networks are the cause of neither failure, and no capillary design can be judged on density,
  skeleton length or zone area before the instrument is settled.

What has to be measured and built before either is used:

1. The brightness of a round capillary against its lumen: the two differ by a factor of 1.4 to 2.4 and no bench
   paper gives it.
2. A loss of capillaries that spans the real range (skeleton 13.8 mm/mm2 in ROSE-1, 22.3 in the Edinburgh
   regions, anatomy 21 to 27), with speeds from the network at the published level.
3. The display scale of each slab and the real way slabs combine.
4. Texture: beading in the export prototype (on Triton in both); grain of wide vessels in the thin volume (at
   6 mm in both); the black zone and the row offsets of the thin volume.

### What was run

- Renderings: 268 acquisitions of the thin-volume prototype and 366 of the export prototype (an acquisition is
  one scan with all its slabs), one process at a time: nominal on all twelve networks with seeds 1 to 3 for each of
  six presets, six (thin volume) and nine (export) more seeds on the 3 mm stand-ins, and the experiments of sections 3 to 7 (lumen series, flow,
  signal strength, defocus, B, beam, gate, tail, slab rules, no motion).
- Real exports measured: 1,318 pictures (39 ROSE-1 scans with three slabs, 55 Edinburgh regions, 159 Edmond
  pictures, 36 OCTAGON eyes at each size with two slabs, 137 and 144 AROMA scans with three slabs) and 183
  cut-outs of ROSE-1.
- Phantoms: seven tests per prototype (`work/bench_physics.json`, `work/bench_export.json`).
- Time per acquisition on the designs' networks (median): thin volume 24 s at 3 mm and 53 s at 6 mm, peak 1.2 and
  2.1 GB; export 5 s and 9 s, 0.5 and 0.9 GB in a single run.

Sheets: `sheets/compare_<device>_<slab>.png` (three real pictures above the renderings of both prototypes on the
four networks), `sheets/crops_*.png` (1 mm x 1 mm), `sheets/regions_angiovue_3mm_superficial.png` (Edinburgh
regions beside cut-outs of the renderings), `sheets/lumen_series_angiovue_3mm_<design>.png`, and four charts
(`sheets/chart_*.png`). Every sheet that shows a ROSE-1 picture is in the restricted folder
`restricted/_sheets/judging_instrument/` and nowhere else; `sheets/rendered_angiovue_3mm_*.png` hold the
renderings of that device alone. No UT-FSOCTA picture was read.

## 1. What was run and how to read the tables

### 1.1 Code

Everything is under `measure_code/` beside this file. I used none of the designers' measuring scripts; I read them
only to see why a number of theirs differs from mine.

| file | what it does |
|---|---|
| `measures.py` | every measurement of a picture, written from the definitions below |
| `test_measures.py` | 74 checks of `measures.py` on synthetic pictures with known answers (all pass; `work/test_measures.json`) |
| `realdata.py` | index of the real exports (which file is which device, slab and scan); reads AROMA's quality grades |
| `render_lib.py`, `render_batch.py` | load a network, give both prototypes the same tables, call one prototype with its own nominal acquisition |
| `measure_run.py` | applies `measures.py` to real and to rendered pictures, one line of results per picture |
| `tables.py`, `darkness.py`, `experiments.py`, `bench_summary.py` | from the lines of results to the tables of this report |
| `bench.py` | my own phantoms: straight channels of known lumen at each preset |
| `analytic_bench.py` | the overlap law calculated without either prototype |
| `insitu.py` | in a rendered eye: width and brightness of each ridge against the lumen and the speed of the vessel under it |
| `lines_validation.py` | the line detector on planted lines |
| `make_sheets.py`, `charts.py` | comparison sheets and charts |
| `queue.sh`, `run.sh` | one process at a time |

### 1.2 The networks and how the slabs were cut

Both prototypes were given the same twelve networks: the three stand-ins (eyes 2001 and 2003 at 3 mm, eye 2001 at
6 mm) and the nine of the capillary designs "mesh", "units" and "growth" (seeds 2001 and 57 at 3 mm at the fovea,
seed 2001 at 6 mm).

Neither prototype can read a design's layer file: the thin-volume prototype takes a parametric layer model of its
own, the export prototype three flat depths. So for both, the slabs of the designs' networks are cut by bed label:
every segment is given a depth that depends on its bed only (bed centres 14, 62, 115, 157 um, plus the segment's
own offset from the centre surface of its bed, so that the thickness of a bed is kept and the foveal pit of the
design is taken out; `render_lib.bed_coded`). Lumens, kinds, beds, flows and speeds are untouched. The slabs then
hold whole beds:

| prototype | device | superficial slab | deep slab |
|---|---|---|---|
| thin volume | AngioVue | nerve-fibre and superficial beds | intermediate and deep beds |
| thin volume | Triton, PLEX Elite | nerve-fibre, superficial and intermediate beds | deep bed |
| export | all | nerve-fibre and superficial beds | intermediate and deep beds |

This is each prototype's own slab rule. The two prototypes therefore do not put the same beds into a Triton or a
PLEX slab; section 3.3 shows what that choice does. The stand-ins are rendered as they are (their depths fit both
layer models).

Each prototype was run as its designer says (the export prototype with `python -I -B`), with its nominal
acquisition (`strengths=None`) and its fitted presets, noise seeds 1, 2 and 3 on every network (six more for the thin
volume and nine more for the export prototype on the 3 mm stand-ins, for the rate of lines).

### 1.3 Real pictures

| device and slab | data set | pictures |
|---|---|---|
| AngioVue 3 mm: superficial, deep, both complexes | ROSE-1 (restricted: measured only, no picture leaves the restricted folder) | 39 scans, three slabs each |
| AngioVue 3 mm: superficial, cut-outs of 91 x 91 px | Giarratano et al. (Edinburgh) | 55 |
| AngioVue HD 6 mm: superficial; deep without removal of projections | Edmond controls | 80 and 79 |
| Triton 3 mm and 6 mm: superficial, deep | OCTAGON | 36 eyes each |
| PLEX Elite 3 mm and 6 mm: superficial, deep, whole retina | AROMA, scans graded "Good" | 109 and 95 scans |

AROMA scans graded "Sufficient" or "Poor" (28 at 3 mm, 49 at 6 mm) were measured too and are in
`work/measured/`, but the tables use "Good" only. The Edmond pictures do not name their device; like both
designers I take them for AngioVue HD 6 mm exports. No UT-FSOCTA picture was read.

### 1.4 Definitions

All grey levels are those of the exported 8-bit picture. V is the plateau of wide vessels of the superficial
picture of a scan; brightness is given as a share of V, also in deeper slabs (a real device may scale each slab
on its own, so a deep slab "against V" compares exports as they are, not signals).

- Wide vessels: connected pixels above the level half way between the picture's median and its brightest
  structures, at least 3.2 px and 35 um wide and 250 um long. V is the median along their centre lines. From
  mean profiles across pieces of 100 um: width at half height, width of the edge from 10 to 90 % of the step,
  plateau; along the centre line, over pieces of 240 um, the coefficient of variation and the autocorrelation at 1, 2,
  3 px after a straight line is taken off.
- Avascular zone: the largest disc that fits between vessels near the centre of the fixed-rule mask, grown to the
  region where a disc of 30 um (or 0.3 of that radius) still fits. Its grey levels are read inside 0.6 of the
  inscribed radius.
- Capillary ridges: centre lines of thin bright lines (Hessian at 1 px; curvature below -0.05 V per px2; at
  least 60 um long; away from wide vessels and the zone). Per ridge pixel: brightness; width at half height of
  the mean profile of its piece; width between the steepest points; the same after an eightfold bicubic
  enlargement (the way Mo 2016 read exports); the darkest value within 60 um on each side of it (the gap); along a ridge
  the coefficient of variation and the autocorrelation (beading).
- Texture: autocorrelation at 1, 2, 3 px along rows and columns (whole picture, and background inside the zone);
  radial power spectrum in bands of cycles per mm; share of the variance that lies in whole rows or columns.
- Between slabs: correlation of the deep with the superficial picture outside the zone; the copy of wide
  superficial vessels in the deep picture: (deep on the vessel - deep beside it) / (superficial on the vessel -
  superficial beside it), so 0 is no copy, 1 a copy as strong as the vessel, negative a dark trace.
- Line events: a row (or column) that is brighter or darker than its neighbours by more than a robust threshold,
  or a break (a row whose correlation with the next falls out of the run of its neighbours). Validated on planted
  lines in section 7.
- Fixed rule for the quantities that depend on network and instrument together: a pixel is vessel if the picture
  smoothed by 0.5 px is above 0.35 V. From that mask: density (share of pixels), length of its skeleton per area,
  distance of background pixels to the nearest vessel, area of the avascular zone.

Known biases of my readings, from the tests: bilinear reading adds a blur of one pixel / sqrt(6) to widths; a
ridge is read 3 to 5 % under its true peak; the skeleton of a curved line is up to 8 % long; grain along 24-px
pieces is biased low for slow grain (CV 0.057 for a true 0.070). They act on real and rendered pictures alike.

### 1.5 The columns

- real: median over the real pictures, quartiles in brackets, then the number of pictures.
- physics, export: median over the pictures of the three capillary designs (median of the three design medians;
  18 pictures at 3 mm, 9 at 6 mm per prototype), then in square brackets the designs one by one [mesh, units,
  growth], then after the semicolon the stand-in. Rows with several numbers separated by " / " give them in the
  order of the row's name.
- nearer: the prototype whose value on the designs' networks is closer to the real median, in units of the
  robust SD of the real pictures (quartile range / 1.349; at least 5 % of the median). "tie": the two distances
  differ by less than half an SD. "neither is near": both are further than 2 SDs and further than 10 % of the
  real median.
- Rates of line events are means per picture over all pictures of the three designs; a rate is near if it
  lies within two standard errors of the difference from the real mean, and the number in brackets is that
  difference in standard errors.
- miss: for a prototype that is not near, whether no network helps ("instrument": the four families of networks
  differ among themselves by less than half the miss), whether one of the four networks reaches the real value
  ("network"), or neither ("both"); in brackets the miss in real SDs. This is a first reading from the spread
  between networks; sections 3 to 6 say what the lumen series, the flow experiments and the phantoms add.

## 2. Real exports against both prototypes, device by device

### Optovue AngioVue 3 mm (real: ROSE-1): superficial

Real pictures: 39. Rendered pictures: physics 36, export 42.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 46 (42 to 48), 39 | 27 [27, 27, 24]; 28 | 76 [78, 74, 76]; 68 | neither is near | physics: instrument (-3.9 SD); export: instrument (+6.1 SD) |
| 1 | median grey / V | 0.235 (0.211 to 0.246), 39 | 0.144 [0.144, 0.148, 0.135]; 0.145 | 0.389 [0.406, 0.389, 0.387]; 0.343 | neither is near | physics: instrument (-3.6 SD); export: instrument (+6.0 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.030 / 0.111 / 0.424 / 0.818, 39 | 0.005 / 0.047 / 0.311 / 0.820; 0.011 / 0.053 / 0.282 / 0.824 | 0.031 / 0.112 / 0.675 / 0.949; 0.030 / 0.112 / 0.619 / 0.941 | neither is near | physics: instrument (-16.4 SD); export: instrument (+5.3 SD) |
| 1 | 99th percentile (grey) | 209 (203 to 211), 39 | 198 [198, 197, 198]; 206 | 215 [215, 215, 215]; 214 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.019 / 0.0002, 39 | 0.032 / 0.0008; 0.023 / 0.0012 | 0.011 / 0.0003; 0.009 / 0.0004 | neither is near | physics: both (+23.4 SD); export: both (+4.0 SD) |
| 1 | avascular zone: mean / SD over V | 0.024 / 0.033, 39 | 0.005 / 0.021; 0.010 / 0.036 | 0.037 / 0.045; 0.033 / 0.040 | tie | - |
| 1 | avascular zone: share of black pixels | 0.397 (0.287 to 0.479), 39 | 0.833 [0.833, 0.872, 0.798]; 0.776 | 0.322 [0.322, 0.331, 0.320]; 0.361 | export | physics: instrument (+3.1 SD) |
| 2 | wide vessels: plateau V (grey) | 198 (196 to 201), 39 | 183 [184, 183, 183]; 188 | 197 [197, 194, 197]; 197 | export | - |
| 2 | wide vessels: apparent width at half height (um) | 42.2 (40.9 to 44.7), 39 | 41.9 [42.3, 41.9, 41.7]; 41.2 | 44.1 [44.1, 43.8, 45.7]; 42.9 | tie | - |
| 2 | wide vessels: edge, 10 to 90 % (um) | 20.2 (19.4 to 21.6), 39 | 20.8 [19.8, 21.6, 20.8]; 19.6 | 21.3 [21.3, 18.7, 22.3]; 17.9 | tie | - |
| 2 | wide vessels: grain along the centre line, CV | 0.098 (0.092 to 0.107), 39 | 0.144 [0.146, 0.137, 0.144]; 0.140 | 0.097 [0.097, 0.105, 0.091]; 0.094 | export | physics: instrument (+4.0 SD) |
| 2 | wide vessels: grain, autocorrelation at 1 / 2 px along the vessel | 0.17 / -0.13, 39 | 0.27 / -0.13; 0.26 / -0.12 | 0.15 / -0.10; 0.13 / -0.12 | tie | - |
| 3 | capillary ridges: brightness / V | 0.556 (0.512 to 0.575), 39 | 0.450 [0.382, 0.458, 0.450]; 0.300 | 0.702 [0.702, 0.739, 0.682]; 0.646 | neither is near | physics: both (-2.3 SD); export: network (+3.2 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.407 / 0.859, 39 | 0.261 / 0.822; 0.235 / 0.813 | 0.577 / 0.937; 0.558 / 0.924 | neither is near | physics: instrument (-3.4 SD); export: instrument (+4.0 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 20.9 / 17.5, 39 | 20.7 / 17.8; 19.7 / 17.1 | 19.7 / 17.3; 18.5 / 16.4 | tie | - |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 19.0 / 18.1 / 13.2 / 11.3, 39 | 17.9 / 16.6 / 13.0 / 11.9; 17.2 / 15.8 / 12.8 / 11.6 | 18.2 / 17.4 / 13.5 / 11.7; 16.8 / 15.7 / 12.9 / 11.4 | tie | - |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.753 (0.740 to 0.763), 39 | 0.823 [0.818, 0.823, 0.850]; 0.827 | 0.774 [0.768, 0.774, 0.786]; 0.798 | export | - |
| 3 | gap beside a ridge / V | 0.135 (0.126 to 0.143), 39 | 0.072 [0.072, 0.076, 0.066]; 0.058 | 0.161 [0.161, 0.172, 0.145]; 0.127 | export | physics: instrument (-4.8 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.177 / 0.02, 39 | 0.173 / 0.10; 0.171 / 0.07 | 0.116 / 0.01; 0.114 / -0.03 | neither is near | physics: network (+2.7 SD); export: instrument (-6.9 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.735 / 0.400 / 0.215, 39 | 0.824 / 0.549 / 0.350; 0.837 / 0.579 / 0.381 | 0.756 / 0.417 / 0.227; 0.731 / 0.370 / 0.175 | export | physics: instrument (+4.4 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.743 / 0.442 / 0.278, 39 | 0.827 / 0.557 / 0.363; 0.829 / 0.557 / 0.352 | 0.750 / 0.412 / 0.229; 0.740 / 0.391 / 0.201 | export | physics: instrument (+2.8 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.53 / 0.19 / 0.10, 39 | 0.44 / 0.20 / 0.13; 0.61 / 0.30 / 0.20 | 0.41 / 0.06 / -0.02; 0.41 / 0.06 / -0.01 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.52 / 0.19 / 0.12, 39 | 0.42 / 0.15 / 0.08; 0.61 / 0.33 / 0.27 | 0.35 / 0.01 / -0.00; 0.36 / 0.06 / 0.00 | physics | export: network (-2.0 SD) |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.500 / 0.352 / 0.139, 39 | 0.618 / 0.305 / 0.076; 0.580 / 0.343 / 0.076 | 0.545 / 0.324 / 0.116; 0.447 / 0.419 / 0.137 | export | physics: instrument (-2.5 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 12.3 (11.2 to 13.3), 39 | 9.4 [9.5, 9.4, 9.3]; 10.1 | 11.2 [11.2, 9.7, 11.6]; 12.7 | export | - |
| 4 | power at high frequency: across rows / along rows | 0.96 (0.85 to 1.09), 39 | 0.96 [0.96, 0.96, 0.92]; 1.00 | 0.90 [0.97, 0.85, 0.90]; 0.89 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0045 / 0.0053, 39 | 0.0040 / 0.0048; 0.0052 / 0.0053 | 0.0052 / 0.0066; 0.0110 / 0.0066 | tie | - |
| 6 | line events per picture along rows / along columns | 0.31 / 0.33, 39 | 0.39 / 1.00; 0.50 / 1.00 | 0.33 / 0.39; 0.08 / 0.12 | export | physics: instrument (+2.6 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.08 / 0.23, 39 | 0.33 / 0.06; 0.28 / 0.22 | 0.28 / 0.06; 0.04 / 0.04 | neither is near | physics: instrument (-2.0 SD); export: instrument (-2.0 SD) |
| 7 | vessel density (fixed rule) | 0.314 (0.269 to 0.339), 39 | 0.213 [0.194, 0.229, 0.213]; 0.185 | 0.548 [0.563, 0.548, 0.544]; 0.510 | physics | export: instrument (+4.5 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 13.8 (11.0 to 15.0), 39 | 8.1 [7.5, 8.8, 8.1]; 6.5 | 25.1 [26.5, 23.6, 25.1]; 27.8 | physics | export: instrument (+3.8 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 19.5 / 35.6, 39 | 37.5 / 74.7; 49.9 / 101.6 | 14.6 / 22.1; 13.4 / 19.7 | export | physics: both (+5.2 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.510 (0.367 to 0.597), 39 | 0.888 [0.888, 0.797, 0.915]; 0.764 | 0.292 [0.280, 0.344, 0.292]; 0.233 | export | physics: network (+2.2 SD) |
| 7 | avascular zone: inscribed radius (um) | 291 (249 to 344), 39 | 369 [369, 355, 400]; 377 | 254 [244, 271, 254]; 237 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 7.1 (6.3 to 7.8), 39 | 7.9 [8.1, 7.9, 7.9]; 8.1 | 9.9 [10.2, 9.9, 9.9]; 9.8 | physics | export: instrument (+2.7 SD) |

### Optovue AngioVue 3 mm (real: ROSE-1): deep, with the device's removal of projections

Real pictures: 39. Rendered pictures: physics 36, export 42.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 55 (50 to 60), 39 | 48 [48, 50, 48]; 52 | 77 [72, 77, 78]; 80 | physics | export: instrument (+3.0 SD) |
| 1 | median grey / V | 0.274 (0.261 to 0.300), 39 | 0.264 [0.257, 0.273, 0.264]; 0.277 | 0.398 [0.368, 0.398, 0.398]; 0.406 | physics | export: instrument (+4.2 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.059 / 0.149 / 0.495 / 0.824, 39 | 0.096 / 0.180 / 0.364 / 0.542; 0.106 / 0.197 / 0.356 / 0.484 | 0.091 / 0.218 / 0.624 / 0.812; 0.093 / 0.234 / 0.606 / 0.766 | neither is near | physics: instrument (-5.6 SD); export: instrument (+4.9 SD) |
| 1 | 99th percentile (grey) | 203 (196 to 206), 39 | 128 [122, 136, 128]; 111 | 184 [181, 190, 184]; 172 | export | physics: instrument (-7.4 SD) |
| 1 | share of black pixels / of saturated pixels | 0.008 / 0.0002, 39 | 0.000 / 0.0000; 0.000 / 0.0000 | 0.001 / 0.0000; 0.001 / 0.0000 | neither is near | physics: instrument (-9.4 SD); export: instrument (-9.0 SD) |
| 1 | avascular zone: mean / SD over V | 0.114 / 0.078, 39 | 0.137 / 0.088; 0.136 / 0.088 | 0.106 / 0.075; 0.106 / 0.073 | tie | - |
| 1 | avascular zone: share of black pixels | 0.028 (0.019 to 0.038), 39 | 0.000 [0.000, 0.000, 0.000]; 0.000 | 0.032 [0.030, 0.033, 0.032]; 0.032 | export | - |
| 3 | capillary ridges: brightness / V | 0.667 (0.633 to 0.701), 39 | 0.480 [0.457, 0.489, 0.480]; 0.437 | 0.694 [0.690, 0.730, 0.694]; 0.669 | export | physics: instrument (-3.7 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.523 / 0.843, 39 | 0.390 / 0.611; 0.391 / 0.490 | 0.601 / 0.801; 0.599 / 0.741 | export | physics: both (-5.5 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 19.9 / 16.3, 39 | 21.1 / 17.4; 20.7 / 17.2 | 20.9 / 16.3; 20.4 / 16.2 | tie | - |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 18.0 / 16.9 / 12.4 / 10.9, 39 | 18.1 / 16.8 / 12.6 / 11.3; 17.9 / 16.5 / 12.5 / 11.3 | 18.7 / 17.9 / 12.8 / 11.3; 18.2 / 17.2 / 12.7 / 11.1 | tie | - |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.708 (0.696 to 0.720), 39 | 0.578 [0.583, 0.575, 0.578]; 0.545 | 0.636 [0.645, 0.636, 0.631]; 0.624 | neither is near | physics: instrument (-3.7 SD); export: network (-2.0 SD) |
| 3 | gap beside a ridge / V | 0.185 (0.174 to 0.192), 39 | 0.196 [0.187, 0.205, 0.196]; 0.194 | 0.247 [0.239, 0.259, 0.247]; 0.245 | physics | export: instrument (+4.8 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.190 / -0.09, 39 | 0.147 / -0.08; 0.142 / -0.16 | 0.119 / -0.02; 0.120 / -0.06 | neither is near | physics: instrument (-4.5 SD); export: instrument (-7.5 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.560 / 0.203 / 0.091, 39 | 0.614 / 0.293 / 0.176; 0.517 / 0.151 / 0.038 | 0.650 / 0.279 / 0.129; 0.562 / 0.154 / 0.013 | neither is near | physics: network (+3.6 SD); export: network (+3.2 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.546 / 0.184 / 0.074, 39 | 0.612 / 0.290 / 0.168; 0.518 / 0.152 / 0.041 | 0.660 / 0.296 / 0.142; 0.588 / 0.194 / 0.051 | neither is near | physics: network (+4.0 SD); export: network (+4.2 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.47 / 0.11 / 0.08, 39 | 0.38 / 0.05 / 0.03; 0.40 / 0.08 / 0.03 | 0.34 / 0.04 / -0.01; 0.35 / 0.06 / 0.00 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.48 / 0.13 / 0.08, 39 | 0.36 / 0.04 / 0.04; 0.38 / 0.08 / 0.04 | 0.36 / 0.04 / -0.01; 0.35 / 0.04 / -0.02 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.336 / 0.424 / 0.238, 39 | 0.420 / 0.329 / 0.253; 0.320 / 0.372 / 0.306 | 0.537 / 0.305 / 0.173; 0.370 / 0.396 / 0.234 | neither is near | physics: both (-3.9 SD); export: network (-4.9 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 16.7 (15.6 to 17.6), 39 | 15.7 [16.4, 14.3, 15.7]; 18.1 | 11.6 [11.6, 10.0, 12.5]; 15.5 | physics | export: network (-3.4 SD) |
| 4 | power at high frequency: across rows / along rows | 1.03 (0.98 to 1.11), 39 | 1.02 [1.01, 1.02, 1.04]; 1.00 | 0.96 [0.95, 0.96, 0.97]; 0.92 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0069 / 0.0059, 39 | 0.0059 / 0.0053; 0.0111 / 0.0071 | 0.0054 / 0.0061; 0.0135 / 0.0064 | tie | - |
| 5 | correlation with the superficial slab (outside the zone) | 0.148 (0.042 to 0.224), 39 | 0.085 [0.085, 0.085, 0.115]; 0.052 | 0.100 [0.113, 0.096, 0.100]; 0.044 | tie | - |
| 5 | copy of wide superficial vessels / their own contrast | -0.051 (-0.122 to 0.080), 39 | 0.006 [0.006, -0.001, 0.011]; 0.011 | 0.022 [0.014, 0.022, 0.029]; 0.012 | tie | - |
| 6 | line events per picture along rows / along columns | 0.05 / 0.03, 39 | 0.33 / 0.61; 0.33 / 0.94 | 0.67 / 0.33; 0.08 / 0.12 | neither is near | physics: instrument (+3.1 SD); export: instrument (+3.1 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.05 / 0.00, 39 | 0.33 / 0.00; 0.33 / 0.00 | 0.44 / 0.22; 0.08 / 0.00 | physics | export: instrument (+2.4 SD) |
| 7 | vessel density (fixed rule) | 0.402 (0.368 to 0.441), 39 | 0.235 [0.215, 0.282, 0.235]; 0.214 | 0.589 [0.555, 0.589, 0.593]; 0.609 | neither is near | physics: instrument (-3.1 SD); export: instrument (+3.4 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 20.3 (18.1 to 22.8), 39 | 11.7 [11.2, 14.1, 11.7]; 11.5 | 27.8 [27.9, 25.9, 27.8]; 34.0 | neither is near | physics: network (-2.5 SD); export: network (+2.2 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 14.8 / 22.1, 39 | 22.8 / 43.0; 19.2 / 31.2 | 13.7 / 22.1; 12.2 / 19.7 | export | physics: both (+5.9 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.298 (0.228 to 0.413), 39 | 0.547 [0.625, 0.522, 0.547]; 0.300 | 0.489 [0.489, 0.494, 0.438]; 0.245 | tie | - |
| 7 | avascular zone: inscribed radius (um) | 225 (162 to 275), 39 | 255 [287, 252, 255]; 260 | 318 [318, 322, 316]; 250 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 5.4 (5.0 to 5.8), 39 | 4.7 [4.8, 4.7, 4.2]; 3.9 | 8.8 [9.3, 8.8, 8.5]; 8.2 | physics | export: instrument (+5.6 SD) |

### Optovue AngioVue 3 mm (real: ROSE-1): both complexes

Real pictures: 39. Rendered pictures: physics 36, export 42.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 67 (60 to 72), 39 | 65 [65, 68, 64]; 66 | 126 [126, 129, 126]; 123 | physics | export: instrument (+6.1 SD) |
| 1 | median grey / V | 0.335 (0.303 to 0.365), 39 | 0.352 [0.352, 0.377, 0.352]; 0.353 | 0.646 [0.646, 0.664, 0.643]; 0.624 | physics | export: instrument (+6.8 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.059 / 0.185 / 0.532 / 0.907, 39 | 0.133 / 0.249 / 0.504 / 0.870; 0.152 / 0.265 / 0.465 / 0.851 | 0.112 / 0.398 / 0.803 / 0.992; 0.127 / 0.406 / 0.758 / 0.964 | neither is near | physics: instrument (+7.7 SD); export: instrument (+7.9 SD) |
| 1 | 99th percentile (grey) | 226 (221 to 228), 39 | 201 [200, 201, 202]; 208 | 220 [216, 221, 220]; 215 | export | physics: network (-2.2 SD) |
| 1 | share of black pixels / of saturated pixels | 0.008 / 0.0012, 39 | 0.000 / 0.0009; 0.000 / 0.0013 | 0.001 / 0.0004; 0.001 / 0.0004 | neither is near | physics: instrument (-6.4 SD); export: instrument (-10.1 SD) |
| 1 | avascular zone: mean / SD over V | 0.114 / 0.075, 39 | 0.140 / 0.090; 0.142 / 0.092 | 0.110 / 0.076; 0.108 / 0.074 | tie | - |
| 1 | avascular zone: share of black pixels | 0.030 (0.022 to 0.045), 39 | 0.000 [0.000, 0.000, 0.000]; 0.000 | 0.031 [0.031, 0.032, 0.031]; 0.032 | export | - |
| 3 | capillary ridges: brightness / V | 0.652 (0.596 to 0.679), 39 | 0.661 [0.586, 0.670, 0.661]; 0.603 | 0.833 [0.829, 0.879, 0.833]; 0.788 | physics | export: both (+3.0 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.501 / 0.953, 39 | 0.455 / 0.926; 0.444 / 0.925 | 0.709 / 0.999; 0.701 / 0.985 | physics | export: instrument (+3.9 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 21.2 / 17.4, 39 | 22.7 / 18.5; 22.2 / 18.1 | 26.0 / 19.9; 25.5 / 19.9 | physics | export: instrument (+4.5 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 19.1 / 18.4 / 12.9 / 11.2, 39 | 19.8 / 18.8 / 13.0 / 11.5; 19.3 / 18.4 / 12.8 / 11.4 | 24.1 / 23.2 / 14.6 / 11.8; 23.6 / 22.8 / 14.6 / 11.6 | physics | export: instrument (+5.3 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.684 (0.672 to 0.698), 39 | 0.559 [0.557, 0.559, 0.577]; 0.548 | 0.540 [0.541, 0.536, 0.540]; 0.541 | neither is near | physics: instrument (-3.7 SD); export: instrument (-4.2 SD) |
| 3 | gap beside a ridge / V | 0.207 (0.185 to 0.218), 39 | 0.270 [0.264, 0.282, 0.270]; 0.270 | 0.383 [0.383, 0.402, 0.382]; 0.369 | neither is near | physics: instrument (+2.5 SD); export: instrument (+7.2 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.166 / -0.03, 39 | 0.137 / 0.01; 0.137 / 0.02 | 0.092 / -0.06; 0.095 / -0.06 | neither is near | physics: instrument (-3.5 SD); export: instrument (-8.9 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.675 / 0.344 / 0.174, 39 | 0.764 / 0.493 / 0.331; 0.767 / 0.503 / 0.336 | 0.719 / 0.404 / 0.246; 0.669 / 0.329 / 0.175 | neither is near | physics: instrument (+4.6 SD); export: network (+2.1 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.686 / 0.375 / 0.225, 39 | 0.765 / 0.496 / 0.338; 0.761 / 0.488 / 0.317 | 0.719 / 0.398 / 0.254; 0.683 / 0.353 / 0.203 | export | physics: instrument (+2.4 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.47 / 0.11 / 0.08, 39 | 0.40 / 0.08 / 0.05; 0.43 / 0.12 / 0.07 | 0.34 / 0.05 / 0.02; 0.35 / 0.02 / -0.02 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.47 / 0.12 / 0.08, 39 | 0.38 / 0.07 / 0.07; 0.41 / 0.12 / 0.09 | 0.32 / 0.01 / -0.06; 0.31 / 0.01 / -0.01 | physics | export: instrument (-2.2 SD) |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.407 / 0.400 / 0.193, 39 | 0.611 / 0.257 / 0.134; 0.573 / 0.291 / 0.137 | 0.660 / 0.232 / 0.120; 0.557 / 0.292 / 0.152 | neither is near | physics: instrument (-5.7 SD); export: instrument (-6.7 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 14.7 (13.8 to 15.8), 39 | 10.5 [10.6, 10.0, 10.5]; 11.3 | 8.8 [8.8, 7.8, 9.4]; 11.2 | neither is near | physics: instrument (-2.9 SD); export: both (-4.1 SD) |
| 4 | power at high frequency: across rows / along rows | 1.00 (0.91 to 1.12), 39 | 0.98 [0.99, 0.98, 0.96]; 0.98 | 0.91 [0.93, 0.89, 0.91]; 0.92 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0050 / 0.0057, 39 | 0.0041 / 0.0045; 0.0045 / 0.0050 | 0.0052 / 0.0059; 0.0079 / 0.0054 | tie | - |
| 5 | correlation with the superficial slab (outside the zone) | 0.827 (0.808 to 0.861), 39 | 0.856 [0.856, 0.838, 0.868]; 0.884 | 0.724 [0.751, 0.716, 0.724]; 0.726 | physics | export: network (-2.5 SD) |
| 6 | line events per picture along rows / along columns | 0.18 / 0.15, 39 | 0.28 / 0.28; 0.22 / 0.67 | 0.11 / 0.33; 0.08 / 0.08 | tie | - |
| 6 | along rows: bright lines / breaks per picture | 0.03 / 0.15, 39 | 0.22 / 0.06; 0.22 / 0.00 | 0.00 / 0.11; 0.04 / 0.04 | export | - |
| 7 | vessel density (fixed rule) | 0.488 (0.413 to 0.537), 39 | 0.504 [0.504, 0.562, 0.497]; 0.502 | 0.813 [0.813, 0.806, 0.827]; 0.833 | physics | export: instrument (+3.5 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 22.7 (19.1 to 25.2), 39 | 22.2 [22.2, 22.9, 20.4]; 22.4 | 27.9 [28.4, 25.0, 27.9]; 31.5 | physics | - |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 14.2 / 22.1, 39 | 15.7 / 27.9; 13.8 / 22.1 | 11.8 / 19.7; 10.7 / 14.0 | tie | - |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.299 (0.230 to 0.407), 39 | 0.376 [0.376, 0.375, 0.404]; 0.261 | 0.291 [0.279, 0.341, 0.291]; 0.221 | tie | - |
| 7 | avascular zone: inscribed radius (um) | 228 (166 to 266), 39 | 246 [249, 228, 246]; 245 | 253 [243, 260, 253]; 235 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 6.6 (6.1 to 7.0), 39 | 5.7 [5.6, 5.7, 5.7]; 5.3 | 8.0 [8.3, 8.0, 8.0]; 8.1 | physics | export: network (+2.1 SD) |

### Optovue AngioVue 3 mm (real: ROSE-1): superficial, cut-outs of 91 x 91 px of the same pictures

Real pictures: 183. Rendered pictures: physics 180, export 210.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 45 (32 to 51), 183 | 26 [26, 26, 22]; 28 | 71 [77, 70, 71]; 71 | tie | - |
| 1 | median grey / V | 0.235 (0.174 to 0.257), 183 | 0.155 [0.155, 0.156, 0.138]; 0.151 | 0.368 [0.419, 0.366, 0.368]; 0.355 | physics | export: network (+2.2 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.038 / 0.121 / 0.426 / 0.832, 183 | 0.007 / 0.052 / 0.324 / 0.799; 0.014 / 0.063 / 0.291 / 0.782 | 0.042 / 0.114 / 0.659 / 0.932; 0.043 / 0.120 / 0.627 / 0.923 | neither is near | physics: network (-2.3 SD); export: instrument (+2.5 SD) |
| 1 | 99th percentile (grey) | 205 (188 to 213), 183 | 179 [179, 176, 181]; 187 | 208 [208, 208, 206]; 209 | export | - |
| 1 | share of black pixels / of saturated pixels | 0.011 / 0.0001, 183 | 0.016 / 0.0002; 0.006 / 0.0006 | 0.004 / 0.0001; 0.003 / 0.0001 | tie | - |
| 3 | capillary ridges: brightness / V | 0.593 (0.554 to 0.635), 183 | 0.426 [0.407, 0.528, 0.426]; 0.338 | 0.726 [0.726, 0.766, 0.700]; 0.669 | neither is near | physics: network (-2.8 SD); export: network (+2.2 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.424 / 0.937, 183 | 0.271 / 0.857; 0.246 / 0.856 | 0.590 / 0.949; 0.570 / 0.944 | neither is near | physics: instrument (-2.5 SD); export: instrument (+2.7 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 20.9 / 17.7, 183 | 20.5 / 18.0; 19.8 / 17.2 | 19.7 / 17.4; 18.7 / 16.6 | tie | - |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 19.0 / 18.1 / 13.5 / 12.4, 183 | 18.1 / 16.7 / 13.2 / 12.5; 17.1 / 15.8 / 12.9 / 12.1 | 18.4 / 17.5 / 13.7 / 12.4; 16.9 / 15.8 / 13.0 / 11.9 | tie | - |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.763 (0.743 to 0.780), 183 | 0.837 [0.824, 0.837, 0.850]; 0.827 | 0.777 [0.760, 0.777, 0.799]; 0.789 | export | - |
| 3 | gap beside a ridge / V | 0.137 (0.124 to 0.151), 183 | 0.074 [0.074, 0.083, 0.069]; 0.066 | 0.160 [0.168, 0.160, 0.136]; 0.135 | export | physics: instrument (-3.2 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.176 / 0.01, 180 | 0.174 / 0.10; 0.168 / 0.06 | 0.119 / 0.03; 0.113 / -0.03 | physics | export: instrument (-3.4 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.715 / 0.353 / 0.167, 183 | 0.813 / 0.553 / 0.353; 0.825 / 0.558 / 0.347 | 0.741 / 0.398 / 0.209; 0.721 / 0.348 / 0.139 | export | physics: instrument (+2.1 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.725 / 0.408 / 0.237, 183 | 0.798 / 0.489 / 0.322; 0.793 / 0.502 / 0.293 | 0.765 / 0.405 / 0.228; 0.709 / 0.337 / 0.149 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.341 / 0.477 / 0.162, 183 | 0.444 / 0.427 / 0.100; 0.514 / 0.411 / 0.077 | 0.360 / 0.513 / 0.133; 0.300 / 0.509 / 0.153 | tie | - |
| 4 | power spectrum: centroid (cycles/mm) | 15.6 (13.0 to 17.1), 183 | 13.4 [13.4, 13.6, 12.3]; 11.4 | 14.4 [15.6, 14.2, 14.4]; 15.8 | tie | - |
| 4 | power at high frequency: across rows / along rows | 0.97 (0.73 to 1.33), 183 | 1.10 [0.96, 1.19, 1.10]; 1.01 | 1.00 [0.76, 1.00, 1.04]; 0.94 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0141 / 0.0172, 183 | 0.0132 / 0.0140; 0.0155 / 0.0146 | 0.0146 / 0.0201; 0.0214 / 0.0178 | tie | - |
| 6 | line events per picture along rows / along columns | 0.16 / 0.23, 183 | 0.28 / 0.40; 0.42 / 0.32 | 0.13 / 0.14; 0.00 / 0.02 | export | physics: instrument (+2.2 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.10 / 0.06, 183 | 0.21 / 0.07; 0.21 / 0.21 | 0.02 / 0.11; 0.00 / 0.00 | neither is near | physics: instrument (+2.0 SD); export: instrument (-3.0 SD) |
| 7 | vessel density (fixed rule) | 0.320 (0.222 to 0.365), 183 | 0.202 [0.202, 0.241, 0.198]; 0.180 | 0.534 [0.583, 0.527, 0.534]; 0.525 | physics | export: network (+2.0 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 13.8 (9.2 to 16.2), 183 | 8.4 [8.4, 9.6, 8.4]; 6.6 | 24.9 [27.4, 23.0, 24.9]; 28.4 | physics | export: network (+2.1 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 20.3 / 35.6, 183 | 37.8 / 76.1; 51.8 / 104.8 | 15.0 / 22.1; 13.5 / 19.7 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 6.9 (5.3 to 7.7), 183 | 8.0 [8.1, 7.6, 8.0]; 7.9 | 9.6 [9.5, 9.6, 9.6]; 9.7 | tie | - |

### Optovue AngioVue 3 mm, cut-outs of 91 x 91 px (real: Giarratano et al.): superficial

Real pictures: 55. Rendered pictures: physics 180, export 210. Rendered slabs: physics `superficial_region`, export `superficial_region`.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 64 (42 to 67), 55 | 26 [26, 26, 22]; 28 | 71 [77, 70, 71]; 71 | export | physics: network (-2.0 SD) |
| 1 | median grey / V | 0.323 (0.242 to 0.343), 55 | 0.155 [0.155, 0.156, 0.138]; 0.151 | 0.368 [0.419, 0.366, 0.368]; 0.355 | export | physics: instrument (-2.2 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.051 / 0.162 / 0.529 / 0.899, 55 | 0.007 / 0.052 / 0.324 / 0.799; 0.014 / 0.063 / 0.291 / 0.782 | 0.042 / 0.114 / 0.659 / 0.932; 0.043 / 0.120 / 0.627 / 0.923 | neither is near | physics: instrument (-6.1 SD); export: network (+2.5 SD) |
| 1 | 99th percentile (grey) | 210 (195 to 215), 55 | 179 [179, 176, 181]; 187 | 208 [208, 208, 206]; 209 | export | physics: network (-2.1 SD) |
| 1 | share of black pixels / of saturated pixels | 0.009 / 0.0002, 55 | 0.016 / 0.0002; 0.006 / 0.0006 | 0.004 / 0.0001; 0.003 / 0.0001 | neither is near | physics: network (+3.2 SD); export: instrument (-2.5 SD) |
| 2 | wide vessels: plateau V (grey) | 193 (171 to 197), 55 | 169 [169, 167, 173]; 177 | 193 [193, 194, 193]; 194 | export | - |
| 3 | capillary ridges: brightness / V | 0.681 (0.648 to 0.722), 55 | 0.426 [0.407, 0.528, 0.426]; 0.338 | 0.726 [0.726, 0.766, 0.700]; 0.669 | export | physics: both (-4.7 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.516 / 0.958, 55 | 0.271 / 0.857; 0.246 / 0.856 | 0.590 / 0.949; 0.570 / 0.944 | export | physics: instrument (-4.5 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 20.8 / 17.9, 55 | 20.5 / 18.0; 19.8 / 17.2 | 19.7 / 17.4; 18.7 / 16.6 | tie | - |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 19.2 / 18.3 / 13.6 / 12.6, 55 | 18.1 / 16.7 / 13.2 / 12.5; 17.1 / 15.8 / 12.9 / 12.1 | 18.4 / 17.5 / 13.7 / 12.4; 16.9 / 15.8 / 13.0 / 11.9 | tie | - |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.734 (0.715 to 0.765), 55 | 0.837 [0.824, 0.837, 0.850]; 0.827 | 0.777 [0.760, 0.777, 0.799]; 0.789 | export | physics: instrument (+2.8 SD) |
| 3 | gap beside a ridge / V | 0.177 (0.157 to 0.188), 55 | 0.074 [0.074, 0.083, 0.069]; 0.066 | 0.160 [0.168, 0.160, 0.136]; 0.135 | export | physics: instrument (-4.6 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.166 / -0.01, 55 | 0.174 / 0.10; 0.168 / 0.06 | 0.119 / 0.03; 0.113 / -0.03 | tie | - |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.661 / 0.260 / 0.079, 55 | 0.813 / 0.553 / 0.353; 0.825 / 0.558 / 0.347 | 0.741 / 0.398 / 0.209; 0.721 / 0.348 / 0.139 | export | physics: instrument (+3.8 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.681 / 0.326 / 0.151, 55 | 0.798 / 0.489 / 0.322; 0.793 / 0.502 / 0.293 | 0.765 / 0.405 / 0.228; 0.709 / 0.337 / 0.149 | neither is near | physics: instrument (+3.4 SD); export: network (+2.5 SD) |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.275 / 0.517 / 0.206, 55 | 0.444 / 0.427 / 0.100; 0.514 / 0.411 / 0.077 | 0.360 / 0.513 / 0.133; 0.300 / 0.509 / 0.153 | export | physics: instrument (-2.6 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 16.9 (14.5 to 18.2), 55 | 13.4 [13.4, 13.6, 12.3]; 11.4 | 14.4 [15.6, 14.2, 14.4]; 15.8 | tie | - |
| 4 | power at high frequency: across rows / along rows | 0.94 (0.74 to 1.19), 55 | 1.10 [0.96, 1.19, 1.10]; 1.01 | 1.00 [0.76, 1.00, 1.04]; 0.94 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0137 / 0.0187, 55 | 0.0132 / 0.0140; 0.0155 / 0.0146 | 0.0146 / 0.0201; 0.0214 / 0.0178 | tie | - |
| 6 | line events per picture along rows / along columns | 0.11 / 0.15, 55 | 0.28 / 0.40; 0.42 / 0.32 | 0.13 / 0.14; 0.00 / 0.02 | export | physics: instrument (+3.1 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.09 / 0.00, 55 | 0.21 / 0.07; 0.21 / 0.21 | 0.02 / 0.11; 0.00 / 0.00 | neither is near | physics: instrument (+2.4 SD); export: instrument (+3.2 SD) |
| 7 | vessel density (fixed rule) | 0.472 (0.374 to 0.497), 55 | 0.202 [0.202, 0.241, 0.198]; 0.180 | 0.534 [0.583, 0.527, 0.534]; 0.525 | export | physics: instrument (-2.9 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 22.3 (16.8 to 23.2), 55 | 8.4 [8.4, 9.6, 8.4]; 6.6 | 24.9 [27.4, 23.0, 24.9]; 28.4 | export | physics: instrument (-2.9 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 14.5 / 22.1, 55 | 37.8 / 76.1; 51.8 / 104.8 | 15.0 / 22.1; 13.5 / 19.7 | export | physics: both (+4.0 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 7.4 (6.2 to 8.0), 55 | 8.0 [8.1, 7.6, 8.0]; 7.9 | 9.6 [9.5, 9.6, 9.6]; 9.7 | physics | - |

### Optovue AngioVue HD 6 mm (real: Edmond controls): superficial

Real pictures: 80. Rendered pictures: physics 12, export 12.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 45 (42 to 49), 80 | 35 [35, 33, 35]; 32 | 92 [92, 86, 95]; 71 | physics | export: both (+9.1 SD) |
| 1 | median grey / V | 0.243 (0.222 to 0.261), 80 | 0.184 [0.184, 0.173, 0.185]; 0.169 | 0.484 [0.484, 0.460, 0.500]; 0.386 | neither is near | physics: network (-2.0 SD); export: instrument (+8.3 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.031 / 0.123 / 0.408 / 0.837, 80 | 0.021 / 0.084 / 0.372 / 0.941; 0.026 / 0.085 / 0.344 / 0.947 | 0.063 / 0.198 / 0.695 / 0.984; 0.064 / 0.168 / 0.626 / 0.968 | neither is near | physics: instrument (-2.2 SD); export: instrument (+6.4 SD) |
| 1 | 99th percentile (grey) | 202 (198 to 206), 80 | 220 [220, 221, 219]; 220 | 215 [215, 215, 218]; 215 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.021 / 0.0002, 80 | 0.008 / 0.0018; 0.005 / 0.0016 | 0.004 / 0.0006; 0.003 / 0.0005 | neither is near | physics: instrument (+54.0 SD); export: instrument (+13.5 SD) |
| 1 | avascular zone: mean / SD over V | 0.021 / 0.039, 80 | 0.013 / 0.042; 0.007 / 0.019 | 0.022 / 0.035; 0.024 / 0.036 | tie | - |
| 1 | avascular zone: share of black pixels | 0.526 (0.394 to 0.638), 80 | 0.733 [0.733, 0.811, 0.728]; 0.754 | 0.553 [0.553, 0.556, 0.553]; 0.532 | tie | - |
| 2 | wide vessels: plateau V (grey) | 189 (185 to 193), 80 | 190 [190, 191, 189]; 189 | 190 [190, 187, 190]; 187 | tie | - |
| 2 | wide vessels: apparent width at half height (um) | 64.9 (61.0 to 70.5), 80 | 68.4 [68.8, 68.4, 66.9]; 67.1 | 76.6 [76.6, 74.5, 77.6]; 70.7 | physics | - |
| 2 | wide vessels: edge, 10 to 90 % (um) | 30.7 (29.0 to 32.0), 80 | 28.9 [29.0, 27.5, 28.9]; 27.7 | 30.2 [30.2, 26.7, 33.1]; 28.4 | tie | - |
| 2 | wide vessels: grain along the centre line, CV | 0.086 (0.079 to 0.094), 79 | 0.114 [0.114, 0.120, 0.112]; 0.117 | 0.116 [0.115, 0.118, 0.116]; 0.117 | neither is near | physics: instrument (+2.5 SD); export: instrument (+2.6 SD) |
| 2 | wide vessels: grain, autocorrelation at 1 / 2 px along the vessel | 0.14 / -0.20, 79 | 0.09 / -0.18; 0.11 / -0.23 | 0.06 / -0.17; 0.13 / -0.12 | tie | - |
| 3 | capillary ridges: brightness / V | 0.492 (0.457 to 0.512), 80 | 0.503 [0.499, 0.511, 0.503]; 0.524 | 0.734 [0.734, 0.726, 0.734]; 0.625 | physics | export: instrument (+6.0 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.361 / 0.843, 80 | 0.268 / 0.892; 0.247 / 0.899 | 0.551 / 0.956; 0.505 / 0.933 | neither is near | physics: instrument (-2.8 SD); export: instrument (+5.7 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 30.1 / 25.1, 80 | 28.8 / 23.8; 27.8 / 22.8 | 30.2 / 23.0; 26.0 / 21.4 | tie | - |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 28.1 / 27.0 / 19.3 / 16.6, 80 | 25.0 / 22.9 / 18.4 / 17.1; 24.1 / 22.1 / 18.1 / 17.1 | 27.7 / 26.4 / 18.5 / 16.6; 23.5 / 21.8 / 18.1 / 16.6 | export | physics: instrument (-3.0 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.716 (0.704 to 0.726), 80 | 0.789 [0.778, 0.789, 0.791]; 0.789 | 0.692 [0.660, 0.692, 0.697]; 0.722 | export | physics: network (+2.0 SD) |
| 3 | gap beside a ridge / V | 0.139 (0.128 to 0.149), 80 | 0.103 [0.105, 0.102, 0.103]; 0.103 | 0.230 [0.240, 0.219, 0.230]; 0.178 | neither is near | physics: instrument (-2.3 SD); export: both (+5.7 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.164 / 0.01, 80 | 0.166 / 0.04; 0.165 / 0.06 | 0.132 / -0.04; 0.133 / -0.03 | physics | export: instrument (-3.8 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.725 / 0.400 / 0.236, 80 | 0.816 / 0.556 / 0.373; 0.814 / 0.549 / 0.363 | 0.688 / 0.367 / 0.227; 0.651 / 0.310 / 0.180 | export | physics: instrument (+4.2 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.715 / 0.384 / 0.217, 80 | 0.806 / 0.528 / 0.329; 0.804 / 0.520 / 0.322 | 0.660 / 0.322 / 0.188; 0.661 / 0.313 / 0.165 | export | physics: instrument (+3.6 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.54 / 0.21 / 0.11, 80 | 0.64 / 0.42 / 0.27; 0.42 / 0.17 / 0.15 | 0.48 / 0.11 / -0.00; 0.46 / 0.10 / 0.01 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.53 / 0.18 / 0.09, 80 | 0.48 / 0.25 / 0.17; 0.47 / 0.21 / 0.10 | 0.48 / 0.00 / -0.07; 0.51 / 0.03 / -0.03 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.523 / 0.420 / 0.055, 80 | 0.667 / 0.303 / 0.031; 0.674 / 0.297 / 0.029 | 0.513 / 0.408 / 0.066; 0.465 / 0.457 / 0.078 | export | physics: instrument (+3.7 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 10.6 (10.1 to 11.0), 80 | 8.4 [8.4, 8.5, 8.3]; 8.3 | 10.6 [11.0, 10.6, 10.4]; 11.5 | export | physics: instrument (-3.5 SD) |
| 4 | power at high frequency: across rows / along rows | 0.91 (0.82 to 1.01), 80 | 0.95 [0.94, 0.96, 0.95]; 0.95 | 0.98 [0.95, 0.98, 1.12]; 0.89 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0043 / 0.0040, 80 | 0.0032 / 0.0027; 0.0037 / 0.0027 | 0.0043 / 0.0037; 0.0063 / 0.0034 | export | - |
| 6 | line events per picture along rows / along columns | 0.34 / 0.51, 80 | 0.44 / 0.78; 0.00 / 0.33 | 0.11 / 0.33; 0.33 / 0.33 | tie | - |
| 6 | along rows: bright lines / breaks per picture | 0.17 / 0.12, 80 | 0.33 / 0.11; 0.00 / 0.00 | 0.00 / 0.11; 0.00 / 0.33 | tie | - |
| 7 | vessel density (fixed rule) | 0.291 (0.243 to 0.327), 80 | 0.258 [0.254, 0.258, 0.276]; 0.247 | 0.661 [0.661, 0.623, 0.667]; 0.549 | physics | export: instrument (+5.9 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 8.1 (6.6 to 9.4), 80 | 6.7 [6.4, 6.7, 7.1]; 6.3 | 21.4 [21.4, 20.6, 23.1]; 22.5 | physics | export: instrument (+6.4 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 33.0 / 61.8, 80 | 50.0 / 100.6; 54.7 / 108.2 | 19.1 / 30.0; 17.7 / 30.0 | neither is near | physics: instrument (+2.5 SD); export: instrument (-2.1 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.558 (0.464 to 0.645), 80 | 0.793 [0.853, 0.793, 0.651]; 0.728 | 0.252 [0.245, 0.252, 0.283]; 0.252 | physics | export: instrument (-2.3 SD) |
| 7 | avascular zone: inscribed radius (um) | 321 (269 to 353), 80 | 357 [382, 357, 356]; 382 | 240 [240, 229, 255]; 242 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 4.8 (4.5 to 5.0), 80 | 5.2 [5.1, 5.2, 5.7]; 5.2 | 6.7 [6.5, 6.8, 6.7]; 6.8 | physics | export: instrument (+5.4 SD) |

### Optovue AngioVue HD 6 mm (real: Edmond controls): deep, projections not removed

Real pictures: 79. Rendered pictures: physics 12, export 12.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 52 (42 to 56), 79 | 58 [57, 58, 58]; 59 | 89 [89, 89, 92]; 89 | physics | export: instrument (+3.6 SD) |
| 1 | median grey / V | 0.271 (0.221 to 0.295), 79 | 0.304 [0.300, 0.304, 0.307]; 0.312 | 0.476 [0.468, 0.476, 0.484]; 0.476 | physics | export: instrument (+3.7 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.052 / 0.142 / 0.445 / 0.778, 79 | 0.121 / 0.212 / 0.419 / 0.675; 0.143 / 0.233 / 0.407 / 0.651 | 0.134 / 0.321 / 0.610 / 0.786; 0.152 / 0.326 / 0.594 / 0.734 | neither is near | physics: instrument (+5.8 SD); export: instrument (+8.5 SD) |
| 1 | 99th percentile (grey) | 193 (187 to 198), 79 | 177 [177, 176, 178]; 178 | 172 [166, 172, 172]; 157 | physics | export: both (-2.2 SD) |
| 1 | share of black pixels / of saturated pixels | 0.012 / 0.0002, 79 | 0.000 / 0.0002; 0.000 / 0.0002 | 0.000 / 0.0000; 0.000 / 0.0000 | neither is near | physics: instrument (-5.1 SD); export: instrument (-8.5 SD) |
| 1 | avascular zone: mean / SD over V | 0.112 / 0.099, 79 | 0.134 / 0.086; 0.137 / 0.088 | 0.086 / 0.066; 0.087 / 0.066 | tie | - |
| 1 | avascular zone: share of black pixels | 0.054 (0.037 to 0.084), 79 | 0.000 [0.000, 0.000, 0.000]; 0.000 | 0.069 [0.078, 0.069, 0.066]; 0.072 | export | - |
| 3 | capillary ridges: brightness / V | 0.563 (0.505 to 0.604), 79 | 0.498 [0.480, 0.498, 0.506]; 0.465 | 0.668 [0.650, 0.668, 0.669]; 0.636 | tie | - |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.420 / 0.817, 79 | 0.400 / 0.650; 0.402 / 0.619 | 0.568 / 0.775; 0.575 / 0.701 | neither is near | physics: instrument (-2.4 SD); export: instrument (+2.3 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 29.0 / 23.2, 79 | 31.8 / 25.3; 31.2 / 24.8 | 30.9 / 24.0; 30.5 / 24.1 | tie | - |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 26.7 / 25.4 / 18.2 / 15.8, 79 | 28.3 / 26.5 / 18.6 / 16.7; 28.1 / 26.8 / 18.6 / 16.8 | 27.9 / 26.6 / 18.2 / 15.9; 27.8 / 26.7 / 18.4 / 15.8 | tie | - |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.681 (0.673 to 0.689), 79 | 0.542 [0.542, 0.542, 0.541]; 0.511 | 0.524 [0.515, 0.525, 0.524]; 0.508 | neither is near | physics: instrument (-4.1 SD); export: instrument (-4.6 SD) |
| 3 | gap beside a ridge / V | 0.177 (0.153 to 0.188), 79 | 0.223 [0.219, 0.223, 0.228]; 0.229 | 0.309 [0.309, 0.309, 0.315]; 0.308 | physics | export: instrument (+5.2 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.192 / -0.12, 79 | 0.133 / -0.06; 0.129 / -0.10 | 0.129 / -0.12; 0.126 / -0.15 | neither is near | physics: instrument (-6.1 SD); export: instrument (-6.5 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.553 / 0.237 / 0.150, 79 | 0.727 / 0.479 / 0.349; 0.712 / 0.469 / 0.354 | 0.492 / 0.168 / 0.073; 0.392 / 0.050 / -0.020 | export | physics: instrument (+3.9 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.541 / 0.205 / 0.108, 79 | 0.720 / 0.455 / 0.319; 0.707 / 0.449 / 0.322 | 0.508 / 0.190 / 0.091; 0.440 / 0.101 / 0.013 | export | physics: instrument (+5.0 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.53 / 0.14 / 0.06, 79 | 0.37 / 0.05 / -0.01; 0.39 / 0.08 / 0.03 | 0.58 / 0.11 / -0.06; 0.58 / 0.10 / 0.01 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.56 / 0.15 / 0.07, 79 | 0.33 / -0.02 / -0.02; 0.32 / 0.01 / -0.02 | 0.50 / 0.08 / 0.05; 0.50 / 0.09 / 0.07 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.331 / 0.532 / 0.139, 79 | 0.530 / 0.384 / 0.086; 0.458 / 0.437 / 0.105 | 0.428 / 0.449 / 0.122; 0.334 / 0.509 / 0.153 | neither is near | physics: instrument (+6.1 SD); export: network (-3.0 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 14.6 (14.2 to 14.9), 79 | 10.8 [11.1, 10.8, 10.7]; 12.0 | 12.3 [12.7, 11.8, 12.3]; 14.1 | neither is near | physics: instrument (-5.2 SD); export: network (-3.1 SD) |
| 4 | power at high frequency: across rows / along rows | 1.02 (0.95 to 1.08), 79 | 1.02 [1.03, 1.02, 1.02]; 1.00 | 0.95 [0.95, 0.90, 0.95]; 0.84 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0063 / 0.0049, 79 | 0.0029 / 0.0026; 0.0044 / 0.0024 | 0.0034 / 0.0047; 0.0098 / 0.0050 | export | physics: network (-2.3 SD) |
| 5 | correlation with the superficial slab (outside the zone) | 0.320 (0.202 to 0.378), 79 | 0.618 [0.628, 0.618, 0.615]; 0.628 | 0.350 [0.367, 0.348, 0.350]; 0.303 | export | physics: instrument (+2.3 SD) |
| 5 | copy of wide superficial vessels / their own contrast | 0.482 (0.365 to 0.554), 79 | 0.659 [0.665, 0.658, 0.659]; 0.639 | 0.291 [0.284, 0.291, 0.295]; 0.262 | tie | - |
| 6 | line events per picture along rows / along columns | 0.13 / 0.10, 79 | 0.33 / 0.78; 0.33 / 0.67 | 0.44 / 0.33; 0.00 / 0.67 | tie | physics: instrument (+2.3 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.05 / 0.03, 79 | 0.33 / 0.00; 0.33 / 0.00 | 0.44 / 0.00; 0.00 / 0.00 | tie | - |
| 7 | vessel density (fixed rule) | 0.346 (0.240 to 0.403), 79 | 0.361 [0.345, 0.361, 0.372]; 0.350 | 0.755 [0.755, 0.743, 0.766]; 0.771 | physics | export: instrument (+3.4 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 11.4 (7.5 to 13.9), 79 | 11.0 [10.7, 11.0, 11.4]; 10.8 | 24.6 [25.4, 23.5, 24.6]; 28.0 | physics | export: instrument (+2.8 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 26.6 / 45.0, 79 | 31.1 / 60.0; 25.3 / 45.0 | 16.6 / 21.2; 15.8 / 15.0 | tie | - |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.299 (0.226 to 0.413), 79 | 0.502 [0.554, 0.471, 0.502]; 0.328 | 0.374 [0.374, 0.336, 0.382]; 0.253 | tie | - |
| 7 | avascular zone: inscribed radius (um) | 215 (164 to 250), 79 | 309 [309, 299, 309]; 267 | 285 [285, 266, 304]; 255 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 3.8 (3.4 to 4.1), 79 | 4.0 [4.0, 4.1, 4.0]; 3.4 | 5.4 [5.4, 5.3, 5.4]; 5.4 | physics | export: instrument (+3.3 SD) |

### Topcon Triton 3 mm (real: OCTAGON): superficial

Real pictures: 36. Rendered pictures: physics 36, export 42.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 63 (60 to 65), 36 | 42 [42, 44, 38]; 46 | 73 [76, 72, 73]; 66 | neither is near | physics: instrument (-5.5 SD); export: network (+2.7 SD) |
| 1 | median grey / V | 0.262 (0.252 to 0.271), 36 | 0.193 [0.193, 0.200, 0.178]; 0.205 | 0.308 [0.321, 0.304, 0.308]; 0.282 | neither is near | physics: instrument (-4.9 SD); export: network (+3.3 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.034 / 0.140 / 0.426 / 0.782, 36 | 0.037 / 0.105 / 0.330 / 0.788; 0.049 / 0.129 / 0.307 / 0.797 | 0.038 / 0.143 / 0.558 / 0.907; 0.042 / 0.140 / 0.493 / 0.896 | neither is near | physics: both (-4.5 SD); export: both (+6.2 SD) |
| 1 | 99th percentile (grey) | 239 (238 to 241), 36 | 222 [222, 220, 222]; 229 | 250 [250, 251, 250]; 250 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.018 / 0.0022, 36 | 0.005 / 0.0017; 0.005 / 0.0024 | 0.016 / 0.0070; 0.014 / 0.0066 | neither is near | physics: instrument (-3.6 SD); export: instrument (+9.4 SD) |
| 1 | avascular zone: mean / SD over V | 0.027 / 0.040, 36 | 0.034 / 0.040; 0.027 / 0.036 | 0.028 / 0.040; 0.029 / 0.043 | tie | - |
| 1 | avascular zone: share of black pixels | 0.335 (0.290 to 0.384), 36 | 0.216 [0.216, 0.270, 0.190]; 0.269 | 0.351 [0.338, 0.351, 0.351]; 0.343 | export | - |
| 2 | wide vessels: plateau V (grey) | 239 (238 to 241), 36 | 219 [220, 219, 218]; 223 | 237 [238, 237, 237]; 237 | export | - |
| 2 | wide vessels: apparent width at half height (um) | 42.5 (41.3 to 47.3), 36 | 40.9 [40.6, 40.9, 41.0]; 39.8 | 42.8 [41.7, 42.8, 42.9]; 40.5 | tie | - |
| 2 | wide vessels: edge, 10 to 90 % (um) | 19.4 (18.4 to 20.4), 36 | 20.2 [20.2, 19.9, 20.7]; 20.1 | 18.7 [18.3, 18.7, 20.7]; 17.2 | tie | - |
| 2 | wide vessels: grain along the centre line, CV | 0.062 (0.056 to 0.071), 35 | 0.082 [0.079, 0.085, 0.082]; 0.075 | 0.070 [0.070, 0.070, 0.063]; 0.070 | export | - |
| 2 | wide vessels: grain, autocorrelation at 1 / 2 px along the vessel | 0.06 / -0.10, 35 | 0.46 / -0.04; 0.45 / -0.00 | 0.16 / -0.08; 0.13 / -0.12 | export | physics: instrument (+4.8 SD) |
| 3 | capillary ridges: brightness / V | 0.513 (0.494 to 0.525), 36 | 0.485 [0.405, 0.497, 0.485]; 0.376 | 0.590 [0.590, 0.634, 0.579]; 0.516 | physics | export: network (+3.0 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.390 / 0.731, 36 | 0.303 / 0.786; 0.289 / 0.833 | 0.476 / 0.891; 0.432 / 0.863 | neither is near | physics: instrument (-3.8 SD); export: instrument (+4.4 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 20.0 / 16.6, 36 | 21.4 / 18.5; 21.1 / 18.2 | 18.6 / 15.8; 17.8 / 15.4 | export | physics: network (+2.3 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 18.1 / 17.1 / 12.1 / 10.7, 36 | 18.5 / 17.3 / 13.3 / 11.5; 18.3 / 17.1 / 13.0 / 11.1 | 16.8 / 15.9 / 12.2 / 10.7; 15.9 / 14.9 / 11.9 / 10.6 | tie | physics: network (+2.1 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.685 (0.671 to 0.703), 36 | 0.708 [0.702, 0.708, 0.731]; 0.689 | 0.724 [0.714, 0.724, 0.735]; 0.726 | tie | - |
| 3 | gap beside a ridge / V | 0.159 (0.149 to 0.168), 36 | 0.126 [0.125, 0.139, 0.126]; 0.129 | 0.168 [0.168, 0.171, 0.153]; 0.142 | export | physics: network (-2.4 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.159 / -0.04, 36 | 0.119 / 0.27; 0.113 / 0.28 | 0.124 / 0.03; 0.127 / 0.03 | neither is near | physics: instrument (+9.1 SD); export: instrument (-4.3 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.760 / 0.466 / 0.276, 36 | 0.854 / 0.597 / 0.398; 0.861 / 0.615 / 0.414 | 0.774 / 0.470 / 0.285; 0.763 / 0.450 / 0.259 | export | physics: instrument (+2.5 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.725 / 0.467 / 0.313, 36 | 0.852 / 0.600 / 0.413; 0.849 / 0.587 / 0.381 | 0.732 / 0.425 / 0.255; 0.731 / 0.413 / 0.225 | export | physics: instrument (+3.5 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.43 / 0.13 / 0.05, 36 | 0.51 / 0.27 / 0.23; 0.48 / 0.21 / 0.13 | 0.36 / 0.09 / 0.04; 0.32 / 0.05 / 0.01 | export | physics: network (+3.0 SD) |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.42 / 0.07 / 0.05, 36 | 0.49 / 0.23 / 0.17; 0.47 / 0.20 / 0.11 | 0.30 / 0.03 / 0.03; 0.35 / 0.04 / -0.01 | export | physics: network (+2.9 SD) |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.503 / 0.321 / 0.178, 36 | 0.673 / 0.264 / 0.063; 0.609 / 0.323 / 0.068 | 0.542 / 0.306 / 0.146; 0.469 / 0.374 / 0.158 | export | physics: instrument (-4.6 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 13.0 (11.8 to 14.3), 36 | 8.1 [8.3, 8.1, 8.1]; 9.4 | 11.7 [11.7, 10.8, 11.8]; 13.1 | export | physics: network (-2.7 SD) |
| 4 | power at high frequency: across rows / along rows | 1.25 (1.15 to 1.44), 36 | 1.09 [1.12, 1.09, 1.02]; 1.11 | 1.39 [1.41, 1.39, 1.39]; 1.47 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0100 / 0.0045, 36 | 0.0053 / 0.0044; 0.0065 / 0.0042 | 0.0207 / 0.0049; 0.0110 / 0.0047 | physics | export: network (+2.9 SD) |
| 6 | line events per picture along rows / along columns | 0.97 / 0.06, 36 | 0.33 / 0.39; 0.28 / 0.00 | 2.11 / 0.06; 1.38 / 0.04 | neither is near | physics: instrument (-2.9 SD); export: instrument (+3.0 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.78 / 0.17, 36 | 0.33 / 0.00; 0.22 / 0.06 | 1.28 / 0.83; 1.21 / 0.17 | neither is near | physics: instrument (-2.1 SD); export: instrument (+2.9 SD) |
| 7 | vessel density (fixed rule) | 0.335 (0.317 to 0.355), 36 | 0.227 [0.211, 0.258, 0.227]; 0.189 | 0.463 [0.481, 0.462, 0.463]; 0.406 | neither is near | physics: both (-3.8 SD); export: both (+4.6 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 15.7 (14.3 to 16.6), 36 | 9.0 [8.5, 10.7, 9.0]; 6.8 | 25.3 [26.0, 22.8, 25.3]; 22.6 | neither is near | physics: both (-3.8 SD); export: instrument (+5.5 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 18.4 / 33.8, 36 | 32.5 / 65.6; 44.9 / 92.3 | 14.8 / 26.5; 14.5 / 26.5 | export | physics: both (+6.4 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.320 (0.262 to 0.366), 36 | 0.884 [0.884, 0.835, 0.929]; 0.733 | 0.297 [0.296, 0.347, 0.297]; 0.246 | export | physics: instrument (+7.3 SD) |
| 7 | avascular zone: inscribed radius (um) | 253 (223 to 281), 36 | 403 [417, 387, 403]; 344 | 256 [247, 271, 256]; 240 | export | physics: instrument (+3.4 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 7.5 (7.2 to 7.9), 36 | 8.1 [8.2, 8.1, 7.4]; 6.9 | 10.4 [10.6, 10.1, 10.4]; 10.1 | physics | export: instrument (+5.2 SD) |

### Topcon Triton 3 mm (real: OCTAGON): deep, with the device's removal of projections

Real pictures: 36. Rendered pictures: physics 36, export 42.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 68 (66 to 73), 36 | 18 [17, 19, 18]; 20 | 74 [70, 74, 74]; 75 | export | physics: instrument (-9.7 SD) |
| 1 | median grey / V | 0.287 (0.274 to 0.305), 36 | 0.081 [0.077, 0.087, 0.081]; 0.092 | 0.312 [0.292, 0.312, 0.316]; 0.314 | export | physics: instrument (-9.0 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.089 / 0.175 / 0.465 / 0.749, 36 | 0.014 / 0.041 / 0.145 / 0.291; 0.013 / 0.045 / 0.155 / 0.246 | 0.069 / 0.163 / 0.506 / 0.705; 0.076 / 0.173 / 0.464 / 0.624 | neither is near | physics: instrument (-12.2 SD); export: network (-2.4 SD) |
| 1 | 99th percentile (grey) | 215 (213 to 217), 36 | 95 [82, 110, 95]; 68 | 202 [192, 208, 202]; 171 | export | physics: instrument (-11.2 SD) |
| 1 | share of black pixels / of saturated pixels | 0.001 / 0.0001, 36 | 0.012 / 0.0000; 0.007 / 0.0000 | 0.002 / 0.0003; 0.002 / 0.0000 | neither is near | physics: instrument (+47.6 SD); export: instrument (+7.6 SD) |
| 1 | avascular zone: mean / SD over V | 0.073 / 0.028, 36 | 0.092 / 0.052; 0.099 / 0.049 | 0.096 / 0.047; 0.095 / 0.046 | neither is near | physics: instrument (+4.7 SD); export: instrument (+3.7 SD) |
| 1 | avascular zone: share of black pixels | 0.001 (0.000 to 0.004), 36 | 0.011 [0.011, 0.004, 0.021]; 0.004 | 0.008 [0.008, 0.008, 0.009]; 0.007 | neither is near | physics: network (+3.4 SD); export: network (+2.4 SD) |
| 3 | capillary ridges: brightness / V | 0.624 (0.611 to 0.635), 36 | 0.305 [0.260, 0.305, 0.330]; 0.238 | 0.582 [0.567, 0.601, 0.582]; 0.538 | export | physics: instrument (-10.2 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.496 / 0.760, 36 | 0.229 / 0.472; 0.208 / 0.276 | 0.483 / 0.707; 0.473 / 0.606 | export | physics: instrument (-10.8 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 18.9 / 15.7, 36 | 20.6 / 18.7; 19.5 / 17.8 | 19.4 / 15.6; 19.4 / 15.6 | export | physics: instrument (+3.8 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 16.7 / 15.7 / 11.7 / 10.5, 36 | 17.6 / 16.2 / 13.2 / 11.5; 16.5 / 15.2 / 12.4 / 11.1 | 17.3 / 16.4 / 12.1 / 10.6; 17.3 / 16.2 / 11.9 / 10.5 | export | physics: network (+2.4 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.633 (0.629 to 0.645), 36 | 0.801 [0.806, 0.789, 0.801]; 0.801 | 0.669 [0.673, 0.660, 0.669]; 0.646 | export | physics: instrument (+5.3 SD) |
| 3 | gap beside a ridge / V | 0.216 (0.208 to 0.224), 36 | 0.063 [0.049, 0.064, 0.063]; 0.046 | 0.186 [0.178, 0.197, 0.186]; 0.184 | neither is near | physics: instrument (-13.2 SD); export: network (-2.6 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.174 / -0.12, 36 | 0.139 / 0.23; 0.128 / 0.16 | 0.129 / -0.00; 0.129 / -0.05 | neither is near | physics: instrument (+10.4 SD); export: instrument (-5.2 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.628 / 0.307 / 0.177, 36 | 0.776 / 0.480 / 0.303; 0.688 / 0.295 / 0.089 | 0.690 / 0.328 / 0.166; 0.620 / 0.206 / 0.038 | export | physics: network (+4.7 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.578 / 0.283 / 0.167, 36 | 0.757 / 0.442 / 0.263; 0.674 / 0.277 / 0.073 | 0.641 / 0.284 / 0.136; 0.583 / 0.202 / 0.049 | neither is near | physics: both (+6.2 SD); export: network (+2.2 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.55 / 0.16 / 0.10, 36 | 0.54 / 0.30 / 0.22; 0.45 / 0.19 / 0.13 | 0.42 / 0.08 / 0.02; 0.41 / 0.06 / -0.01 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.54 / 0.14 / 0.09, 36 | 0.53 / 0.29 / 0.21; 0.43 / 0.15 / 0.08 | 0.46 / 0.06 / 0.01; 0.41 / 0.04 / -0.01 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.505 / 0.291 / 0.209, 36 | 0.440 / 0.390 / 0.162; 0.241 / 0.522 / 0.238 | 0.482 / 0.326 / 0.188; 0.345 / 0.408 / 0.246 | export | physics: network (+2.3 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 13.3 (12.3 to 14.6), 36 | 13.8 [14.9, 12.9, 13.8]; 18.0 | 13.3 [13.3, 11.6, 13.3]; 16.3 | tie | - |
| 4 | power at high frequency: across rows / along rows | 1.29 (1.20 to 1.37), 36 | 1.22 [1.12, 1.22, 1.32]; 1.17 | 1.56 [1.58, 1.53, 1.56]; 1.33 | physics | export: network (+2.1 SD) |
| 4 | share of variance in whole rows / whole columns | 0.0075 / 0.0042, 36 | 0.0074 / 0.0046; 0.0168 / 0.0054 | 0.0350 / 0.0045; 0.0219 / 0.0059 | physics | export: both (+16.0 SD) |
| 5 | correlation with the superficial slab (outside the zone) | 0.269 (0.236 to 0.295), 36 | 0.276 [0.276, 0.267, 0.310]; 0.268 | 0.127 [0.136, 0.115, 0.127]; 0.063 | physics | export: both (-3.2 SD) |
| 5 | copy of wide superficial vessels / their own contrast | -0.005 (-0.075 to 0.091), 36 | 0.121 [0.121, 0.116, 0.124]; 0.121 | 0.047 [0.042, 0.047, 0.057]; 0.040 | tie | - |
| 6 | line events per picture along rows / along columns | 0.36 / 0.03, 36 | 0.44 / 0.00; 0.39 / 0.00 | 2.50 / 0.00; 1.79 / 0.00 | physics | export: instrument (+5.5 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.36 / 0.00, 36 | 0.33 / 0.00; 0.33 / 0.00 | 2.00 / 0.50; 1.79 / 0.00 | physics | export: instrument (+4.7 SD) |
| 7 | vessel density (fixed rule) | 0.401 (0.370 to 0.433), 36 | 0.019 [0.008, 0.031, 0.019]; 0.000 | 0.460 [0.428, 0.460, 0.467]; 0.443 | export | physics: instrument (-8.2 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 20.7 (19.5 to 22.6), 36 | 1.0 [0.4, 1.6, 1.0]; 0.0 | 27.1 [27.1, 25.1, 28.4]; 29.6 | neither is near | physics: instrument (-8.7 SD); export: network (+2.8 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 15.2 / 26.5, 36 | 102.9 / 215.3; 1639.0 / 2619.7 | 14.3 / 23.7; 13.1 / 21.0 | export | physics: both (+81.4 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.496 (0.440 to 0.580), 36 | 5.282 [8.258, 1.527, 5.282]; - | 0.482 [0.482, 0.503, 0.433]; 0.262 | export | physics: both (+46.1 SD) |
| 7 | avascular zone: inscribed radius (um) | 322 (298 to 341), 36 | 434 [573, 428, 434]; 1426 | 317 [317, 320, 313]; 250 | export | physics: both (+3.5 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 6.6 (6.3 to 7.1), 36 | 4.6 [4.4, 4.6, 5.0]; 4.8 | 9.0 [9.7, 9.0, 9.0]; 8.2 | neither is near | physics: instrument (-3.2 SD); export: both (+3.8 SD) |

### Topcon Triton 6 mm (real: OCTAGON): superficial

Real pictures: 36. Rendered pictures: physics 12, export 12.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 65 (62 to 68), 36 | 46 [47, 46, 45]; 49 | 89 [89, 83, 91]; 72 | neither is near | physics: instrument (-4.1 SD); export: network (+5.2 SD) |
| 1 | median grey / V | 0.275 (0.261 to 0.290), 36 | 0.208 [0.216, 0.208, 0.208]; 0.227 | 0.384 [0.384, 0.358, 0.396]; 0.313 | neither is near | physics: instrument (-3.1 SD); export: network (+5.0 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.054 / 0.163 / 0.433 / 0.782, 36 | 0.060 / 0.127 / 0.371 / 0.884; 0.093 / 0.162 / 0.352 / 0.898 | 0.091 / 0.229 / 0.569 / 0.909; 0.091 / 0.196 / 0.487 / 0.904 | neither is near | physics: both (-2.9 SD); export: both (+6.3 SD) |
| 1 | 99th percentile (grey) | 236 (235 to 238), 36 | 231 [231, 232, 227]; 229 | 246 [246, 246, 246]; 244 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.010 / 0.0016, 36 | 0.001 / 0.0016; 0.001 / 0.0014 | 0.004 / 0.0046; 0.003 / 0.0040 | neither is near | physics: instrument (-3.0 SD); export: instrument (+8.0 SD) |
| 1 | avascular zone: mean / SD over V | 0.042 / 0.061, 35 | 0.034 / 0.038; 0.032 / 0.037 | 0.039 / 0.054; 0.046 / 0.058 | tie | - |
| 1 | avascular zone: share of black pixels | 0.264 (0.194 to 0.307), 35 | 0.211 [0.247, 0.209, 0.211]; 0.235 | 0.281 [0.291, 0.274, 0.281]; 0.261 | tie | - |
| 2 | wide vessels: plateau V (grey) | 238 (236 to 240), 36 | 218 [218, 221, 216]; 216 | 230 [231, 230, 230]; 230 | export | - |
| 2 | wide vessels: apparent width at half height (um) | 78.0 (73.7 to 83.5), 35 | 77.6 [77.6, 78.3, 76.2]; 73.4 | 92.4 [93.5, 92.4, 88.0]; 79.8 | physics | - |
| 2 | wide vessels: edge, 10 to 90 % (um) | 34.7 (34.0 to 36.7), 35 | 34.9 [34.7, 35.1, 34.9]; 33.3 | 35.7 [35.9, 34.3, 35.7]; 34.3 | tie | - |
| 2 | wide vessels: grain along the centre line, CV | 0.053 (0.047 to 0.059), 35 | 0.067 [0.068, 0.066, 0.067]; 0.066 | 0.076 [0.081, 0.076, 0.070]; 0.075 | physics | export: network (+2.6 SD) |
| 2 | wide vessels: grain, autocorrelation at 1 / 2 px along the vessel | 0.04 / -0.16, 35 | 0.11 / -0.16; 0.00 / -0.11 | 0.06 / -0.09; 0.10 / -0.11 | tie | - |
| 3 | capillary ridges: brightness / V | 0.512 (0.500 to 0.529), 36 | 0.550 [0.550, 0.538, 0.578]; 0.609 | 0.658 [0.664, 0.639, 0.658]; 0.625 | physics | export: instrument (+5.7 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.384 / 0.776, 36 | 0.360 / 0.907; 0.401 / 0.950 | 0.467 / 0.900; 0.397 / 0.885 | neither is near | physics: both (+3.4 SD); export: network (+3.3 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 33.0 / 26.5, 36 | 35.4 / 29.5; 34.1 / 29.2 | 36.2 / 28.3; 33.6 / 26.3 | tie | physics: network (+2.2 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 29.5 / 27.5 / 21.9 / 20.1, 36 | 30.4 / 27.9 / 22.8 / 21.1; 29.7 / 27.1 / 22.6 / 21.2 | 32.8 / 30.9 / 22.5 / 20.3; 30.1 / 28.0 / 22.1 / 20.5 | physics | export: network (+2.4 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.619 (0.600 to 0.631), 36 | 0.686 [0.686, 0.681, 0.695]; 0.673 | 0.617 [0.588, 0.618, 0.617]; 0.626 | export | physics: network (+2.2 SD) |
| 3 | gap beside a ridge / V | 0.189 (0.179 to 0.204), 36 | 0.168 [0.163, 0.168, 0.171]; 0.187 | 0.252 [0.256, 0.239, 0.252]; 0.219 | physics | export: network (+3.5 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.151 / -0.09, 36 | 0.118 / 0.09; 0.115 / 0.10 | 0.122 / 0.01; 0.129 / 0.01 | neither is near | physics: instrument (+5.5 SD); export: instrument (-3.2 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.667 / 0.408 / 0.306, 36 | 0.805 / 0.525 / 0.337; 0.796 / 0.506 / 0.315 | 0.715 / 0.409 / 0.252; 0.714 / 0.407 / 0.263 | export | physics: instrument (+2.8 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.625 / 0.362 / 0.225, 36 | 0.783 / 0.482 / 0.287; 0.773 / 0.461 / 0.267 | 0.639 / 0.342 / 0.198; 0.654 / 0.350 / 0.209 | export | physics: instrument (+3.5 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.40 / 0.18 / 0.13, 35 | 0.57 / 0.30 / 0.23; 0.49 / 0.24 / 0.20 | 0.43 / 0.15 / -0.04; 0.40 / 0.13 / 0.07 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.40 / 0.14 / 0.10, 35 | 0.52 / 0.25 / 0.18; 0.47 / 0.17 / 0.12 | 0.30 / -0.03 / 0.01; 0.22 / 0.00 / 0.02 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.584 / 0.391 / 0.026, 36 | 0.739 / 0.254 / 0.007; 0.733 / 0.260 / 0.007 | 0.631 / 0.354 / 0.016; 0.614 / 0.370 / 0.016 | neither is near | physics: instrument (-4.3 SD); export: network (-2.2 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 9.1 (8.2 to 9.6), 36 | 7.0 [7.0, 7.0, 6.9]; 7.0 | 8.6 [8.7, 8.6, 8.3]; 8.8 | export | - |
| 4 | power at high frequency: across rows / along rows | 0.99 (0.90 to 1.08), 36 | 1.06 [1.06, 1.11, 1.05]; 1.04 | 1.39 [1.39, 1.38, 1.48]; 1.31 | physics | export: instrument (+3.1 SD) |
| 4 | share of variance in whole rows / whole columns | 0.0158 / 0.0036, 36 | 0.0064 / 0.0034; 0.0070 / 0.0035 | 0.0223 / 0.0035; 0.0266 / 0.0034 | tie | - |
| 6 | line events per picture along rows / along columns | 1.31 / 0.03, 36 | 0.33 / 0.00; 0.33 / 0.00 | 2.33 / 0.00; 1.67 / 0.00 | export | physics: instrument (-3.1 SD) |
| 6 | along rows: bright lines / breaks per picture | 1.19 / 0.06, 36 | 0.33 / 0.00; 0.33 / 0.00 | 2.33 / 0.00; 1.67 / 0.00 | neither is near | physics: instrument (-2.9 SD); export: instrument (+2.0 SD) |
| 7 | vessel density (fixed rule) | 0.334 (0.308 to 0.361), 36 | 0.268 [0.258, 0.268, 0.285]; 0.259 | 0.566 [0.566, 0.520, 0.576]; 0.394 | physics | export: network (+5.8 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 9.4 (8.0 to 10.1), 36 | 6.3 [5.8, 6.3, 6.5]; 5.8 | 14.9 [14.9, 13.7, 15.5]; 9.8 | neither is near | physics: network (-2.1 SD); export: network (+3.6 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 40.3 / 77.3, 36 | 54.6 / 109.3; 59.8 / 118.6 | 26.5 / 41.9; 33.4 / 59.3 | tie | - |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.952 (0.756 to 1.505), 35 | 0.883 [0.883, 0.883, 0.674]; 0.754 | 0.418 [0.451, 0.418, 0.372]; 0.427 | tie | - |
| 7 | avascular zone: inscribed radius (um) | 367 (302 to 398), 36 | 385 [385, 385, 372]; 385 | 284 [268, 291, 284]; 319 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 4.0 (3.8 to 4.0), 36 | 4.3 [4.3, 4.2, 4.4]; 4.3 | 4.9 [4.7, 4.9, 5.1]; 5.0 | physics | export: instrument (+5.0 SD) |

### Topcon Triton 6 mm (real: OCTAGON): deep, with the device's removal of projections

Real pictures: 36. Rendered pictures: physics 12, export 12.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 71 (66 to 74), 36 | 20 [19, 20, 20]; 23 | 71 [71, 70, 73]; 73 | export | physics: instrument (-8.3 SD) |
| 1 | median grey / V | 0.301 (0.280 to 0.316), 36 | 0.090 [0.087, 0.090, 0.093]; 0.106 | 0.306 [0.306, 0.302, 0.317]; 0.317 | export | physics: instrument (-7.9 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.100 / 0.196 / 0.458 / 0.713, 36 | 0.018 / 0.050 / 0.149 / 0.281; 0.028 / 0.065 / 0.162 / 0.245 | 0.103 / 0.203 / 0.422 / 0.603; 0.122 / 0.226 / 0.404 / 0.537 | neither is near | physics: instrument (-12.1 SD); export: both (-3.1 SD) |
| 1 | 99th percentile (grey) | 203 (201 to 205), 36 | 84 [76, 86, 84]; 68 | 172 [163, 172, 172]; 150 | neither is near | physics: instrument (-11.7 SD); export: both (-3.1 SD) |
| 1 | share of black pixels / of saturated pixels | 0.002 / 0.0000, 36 | 0.005 / 0.0000; 0.001 / 0.0000 | 0.001 / 0.0000; 0.000 / 0.0000 | export | physics: network (+2.6 SD) |
| 1 | avascular zone: mean / SD over V | 0.085 / 0.048, 35 | 0.089 / 0.050; 0.092 / 0.050 | 0.094 / 0.046; 0.094 / 0.050 | tie | - |
| 1 | avascular zone: share of black pixels | 0.004 (0.002 to 0.009), 35 | 0.009 [0.010, 0.008, 0.009]; 0.008 | 0.011 [0.011, 0.011, 0.008]; 0.015 | tie | - |
| 3 | capillary ridges: brightness / V | 0.568 (0.562 to 0.584), 36 | 0.278 [0.260, 0.282, 0.278]; 0.239 | 0.507 [0.489, 0.508, 0.507]; 0.465 | neither is near | physics: instrument (-10.2 SD); export: both (-2.1 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.454 / 0.697, 36 | 0.218 / 0.347; 0.215 / 0.266 | 0.419 / 0.617; 0.416 / 0.524 | neither is near | physics: instrument (-10.0 SD); export: both (-2.3 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 31.1 / 25.2, 36 | 32.6 / 27.7; 32.0 / 27.0 | 35.2 / 28.3; 34.6 / 27.6 | neither is near | physics: network (+2.0 SD); export: network (+2.6 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 27.4 / 25.6 / 21.5 / 19.2, 36 | 27.4 / 25.3 / 22.3 / 21.5; 26.4 / 24.7 / 22.1 / 21.3 | 31.9 / 29.9 / 22.6 / 20.6; 31.6 / 29.8 / 22.6 / 20.5 | neither is near | physics: instrument (+2.4 SD); export: both (+3.4 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.559 (0.546 to 0.568), 36 | 0.745 [0.748, 0.745, 0.745]; 0.722 | 0.562 [0.554, 0.564, 0.562]; 0.527 | export | physics: instrument (+6.7 SD) |
| 3 | gap beside a ridge / V | 0.241 (0.233 to 0.255), 36 | 0.068 [0.064, 0.070, 0.068]; 0.064 | 0.213 [0.213, 0.212, 0.215]; 0.215 | export | physics: instrument (-10.6 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.198 / -0.27, 36 | 0.181 / -0.02; 0.121 / -0.15 | 0.152 / -0.13; 0.140 / -0.20 | neither is near | physics: both (+6.5 SD); export: instrument (-3.9 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.438 / 0.193 / 0.169, 36 | 0.686 / 0.384 / 0.261; 0.580 / 0.227 / 0.135 | 0.535 / 0.183 / 0.112; 0.466 / 0.097 / 0.053 | export | physics: instrument (+4.6 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.419 / 0.179 / 0.152, 36 | 0.658 / 0.346 / 0.223; 0.548 / 0.185 / 0.092 | 0.437 / 0.113 / 0.041; 0.331 / -0.018 / -0.048 | neither is near | physics: both (+4.7 SD); export: network (-2.3 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.54 / 0.26 / 0.24, 35 | 0.49 / 0.22 / 0.15; 0.49 / 0.17 / 0.12 | 0.41 / 0.05 / 0.06; 0.34 / 0.08 / 0.00 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.50 / 0.23 / 0.15, 35 | 0.51 / 0.25 / 0.11; 0.45 / 0.18 / 0.11 | 0.43 / 0.04 / -0.11; 0.39 / 0.07 / -0.13 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.465 / 0.492 / 0.042, 36 | 0.596 / 0.389 / 0.016; 0.385 / 0.587 / 0.028 | 0.478 / 0.493 / 0.029; 0.350 / 0.612 / 0.038 | export | physics: instrument (-3.7 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 11.0 (10.2 to 11.8), 36 | 8.9 [9.7, 8.7, 8.9]; 12.0 | 10.6 [11.2, 9.9, 10.6]; 12.4 | export | - |
| 4 | power at high frequency: across rows / along rows | 1.09 (1.01 to 1.11), 36 | 1.24 [1.19, 1.24, 1.39]; 1.13 | 1.52 [1.52, 1.57, 1.41]; 1.64 | neither is near | physics: network (+2.2 SD); export: both (+6.1 SD) |
| 4 | share of variance in whole rows / whole columns | 0.0071 / 0.0036, 36 | 0.0077 / 0.0039; 0.0142 / 0.0041 | 0.0718 / 0.0044; 0.1083 / 0.0043 | physics | export: both (+19.3 SD) |
| 5 | correlation with the superficial slab (outside the zone) | 0.241 (0.187 to 0.287), 36 | 0.441 [0.464, 0.434, 0.441]; 0.458 | 0.105 [0.105, 0.099, 0.107]; 0.061 | export | physics: instrument (+2.7 SD) |
| 5 | copy of wide superficial vessels / their own contrast | -0.048 (-0.174 to 0.048), 36 | 0.247 [0.247, 0.250, 0.224]; 0.226 | 0.010 [0.005, 0.027, 0.010]; -0.001 | export | - |
| 6 | line events per picture along rows / along columns | 0.78 / 0.00, 36 | 0.67 / 0.00; 0.33 / 0.00 | 2.78 / 0.00; 2.00 / 0.00 | physics | export: instrument (+3.4 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.72 / 0.00, 36 | 0.33 / 0.00; 0.33 / 0.00 | 2.78 / 0.00; 2.00 / 0.00 | physics | export: instrument (+3.5 SD) |
| 7 | vessel density (fixed rule) | 0.409 (0.366 to 0.451), 36 | 0.008 [0.003, 0.008, 0.008]; 0.001 | 0.367 [0.359, 0.367, 0.411]; 0.357 | export | physics: instrument (-6.4 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 13.1 (11.8 to 14.6), 36 | 0.2 [0.1, 0.2, 0.2]; 0.0 | 12.3 [12.3, 10.9, 13.8]; 11.9 | export | physics: instrument (-6.1 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 31.6 / 56.2, 36 | 315.6 / 612.2; 2447.4 / 4280.6 | 28.4 / 41.9; 25.8 / 41.9 | export | physics: both (+45.7 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.674 (0.515 to 0.830), 36 | - [-, -, -]; - | 0.443 [0.587, 0.410, 0.443]; 0.326 | export | physics: not measured |
| 7 | avascular zone: inscribed radius (um) | 363 (323 to 397), 36 | 944 [1129, 944, 702]; 3000 | 319 [372, 310, 319]; 279 | export | physics: both (+10.6 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 3.1 (2.9 to 3.2), 36 | 1.4 [1.0, 1.4, 1.7]; 0.4 | 3.7 [3.7, 3.6, 4.1]; 3.5 | neither is near | physics: both (-7.4 SD); export: network (+2.4 SD) |

### Zeiss PLEX Elite 3 mm (real: AROMA, scans graded Good): superficial

Real pictures: 109. Rendered pictures: physics 36, export 42.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 43 (39 to 45), 109 | 27 [27, 27, 26]; 28 | 71 [76, 70, 71]; 64 | neither is near | physics: instrument (-3.6 SD); export: instrument (+6.3 SD) |
| 1 | median grey / V | 0.205 (0.186 to 0.224), 109 | 0.137 [0.137, 0.140, 0.132]; 0.135 | 0.364 [0.383, 0.364, 0.362]; 0.325 | neither is near | physics: instrument (-2.4 SD); export: instrument (+5.6 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.000 / 0.034 / 0.408 / 0.781, 109 | 0.000 / 0.057 / 0.263 / 0.722; 0.000 / 0.060 / 0.240 / 0.671 | 0.000 / 0.072 / 0.634 / 0.926; 0.000 / 0.069 / 0.575 / 0.915 | neither is near | physics: instrument (-4.3 SD); export: instrument (+6.7 SD) |
| 1 | 99th percentile (grey) | 215 (203 to 222), 109 | 202 [202, 200, 202]; 211 | 208 [208, 210, 208]; 208 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.201 / 0.0007, 109 | 0.104 / 0.0017; 0.092 / 0.0025 | 0.154 / 0.0001; 0.147 / 0.0001 | export | physics: instrument (-4.0 SD) |
| 1 | avascular zone: mean / SD over V | 0.108 / 0.048, 109 | 0.100 / 0.066; 0.074 / 0.058 | 0.102 / 0.077; 0.101 / 0.073 | neither is near | physics: network (+3.2 SD); export: instrument (+5.3 SD) |
| 1 | avascular zone: share of black pixels | 0.008 (0.003 to 0.019), 109 | 0.069 [0.069, 0.081, 0.068]; 0.103 | 0.119 [0.110, 0.119, 0.140]; 0.123 | neither is near | physics: both (+5.3 SD); export: instrument (+9.6 SD) |
| 2 | wide vessels: plateau V (grey) | 206 (197 to 218), 109 | 195 [197, 194, 195]; 208 | 196 [196, 192, 196]; 196 | tie | - |
| 2 | wide vessels: apparent width at half height (um) | 44.0 (41.0 to 49.8), 106 | 41.2 [40.9, 41.2, 41.3]; 40.2 | 47.0 [45.8, 47.1, 47.0]; 43.8 | tie | - |
| 2 | wide vessels: edge, 10 to 90 % (um) | 21.9 (20.1 to 23.4), 106 | 20.7 [20.7, 20.3, 21.0]; 20.4 | 20.6 [20.6, 20.2, 22.5]; 20.0 | tie | - |
| 2 | wide vessels: grain along the centre line, CV | 0.076 (0.066 to 0.086), 89 | 0.137 [0.137, 0.112, 0.151]; 0.151 | 0.083 [0.083, 0.081, 0.083]; 0.085 | export | physics: both (+4.3 SD) |
| 2 | wide vessels: grain, autocorrelation at 1 / 2 px along the vessel | 0.42 / 0.01, 89 | 0.60 / 0.05; 0.59 / 0.05 | 0.21 / -0.07; 0.25 / -0.11 | tie | - |
| 3 | capillary ridges: brightness / V | 0.514 (0.488 to 0.536), 109 | 0.531 [0.457, 0.531, 0.545]; 0.472 | 0.652 [0.652, 0.701, 0.649]; 0.585 | physics | export: network (+3.8 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.385 / 0.820, 109 | 0.298 / 0.893; 0.272 / 0.865 | 0.536 / 0.914; 0.495 / 0.896 | neither is near | physics: instrument (-2.8 SD); export: instrument (+4.8 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 22.4 / 18.7, 109 | 23.6 / 20.1; 23.3 / 20.0 | 21.6 / 18.7; 20.5 / 18.3 | tie | - |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 20.7 / 20.0 / 14.3 / 11.8, 109 | 20.6 / 19.6 / 14.2 / 12.1; 20.3 / 19.1 / 13.8 / 12.0 | 19.7 / 18.9 / 14.4 / 11.8; 18.7 / 17.6 / 13.9 / 11.7 | tie | - |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.864 (0.850 to 0.875), 109 | 0.848 [0.838, 0.848, 0.864]; 0.844 | 0.831 [0.817, 0.831, 0.865]; 0.860 | tie | - |
| 3 | gap beside a ridge / V | 0.073 (0.066 to 0.079), 109 | 0.073 [0.073, 0.076, 0.070]; 0.071 | 0.114 [0.119, 0.114, 0.088]; 0.082 | physics | export: network (+4.3 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.171 / 0.14, 109 | 0.182 / 0.37; 0.178 / 0.38 | 0.106 / 0.10; 0.107 / 0.11 | neither is near | physics: instrument (+7.6 SD); export: instrument (-7.6 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.761 / 0.357 / 0.100, 109 | 0.822 / 0.504 / 0.264; 0.835 / 0.534 / 0.292 | 0.794 / 0.442 / 0.217; 0.775 / 0.396 / 0.159 | neither is near | physics: instrument (+3.5 SD); export: network (+2.5 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.715 / 0.361 / 0.162, 109 | 0.812 / 0.494 / 0.266; 0.811 / 0.484 / 0.238 | 0.764 / 0.418 / 0.232; 0.761 / 0.394 / 0.171 | export | physics: instrument (+3.4 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.64 / 0.24 / 0.10, 109 | 0.62 / 0.29 / 0.21; 0.57 / 0.21 / 0.12 | 0.74 / 0.34 / 0.12; 0.72 / 0.31 / 0.11 | tie | export: network (+2.1 SD) |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.40 / 0.04 / -0.05, 109 | 0.54 / 0.16 / 0.08; 0.47 / 0.03 / -0.03 | 0.46 / 0.05 / -0.03; 0.44 / 0.04 / -0.05 | export | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.307 / 0.531 / 0.162, 109 | 0.491 / 0.419 / 0.090; 0.476 / 0.445 / 0.079 | 0.501 / 0.394 / 0.106; 0.389 / 0.496 / 0.115 | neither is near | physics: instrument (+4.2 SD); export: network (+4.5 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 15.4 (14.6 to 16.0), 109 | 12.0 [12.1, 11.9, 12.0]; 12.0 | 11.3 [11.3, 10.7, 12.1]; 13.2 | neither is near | physics: instrument (-3.3 SD); export: both (-3.9 SD) |
| 4 | power at high frequency: across rows / along rows | 2.17 (1.83 to 2.45), 109 | 1.30 [1.41, 1.30, 1.27]; 1.33 | 1.40 [1.40, 1.38, 1.43]; 1.41 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0003 / 0.0063, 109 | 0.0164 / 0.0059; 0.0200 / 0.0052 | 0.0012 / 0.0063; 0.0020 / 0.0061 | neither is near | physics: instrument (+196.6 SD); export: both (+11.2 SD) |
| 6 | line events per picture along rows / along columns | 0.58 / 0.06, 109 | 0.50 / 0.06; 0.67 / 0.28 | 0.33 / 0.00; 0.04 / 0.00 | tie | - |
| 6 | along rows: bright lines / breaks per picture | 0.00 / 0.58, 109 | 0.06 / 0.44; 0.06 / 0.61 | 0.00 / 0.33; 0.00 / 0.04 | tie | - |
| 7 | vessel density (fixed rule) | 0.283 (0.260 to 0.316), 109 | 0.169 [0.157, 0.186, 0.169]; 0.141 | 0.523 [0.541, 0.523, 0.522]; 0.482 | neither is near | physics: instrument (-2.8 SD); export: instrument (+5.8 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 12.0 (10.7 to 13.6), 109 | 6.4 [5.9, 7.1, 6.4]; 5.3 | 26.1 [26.4, 23.1, 26.1]; 26.1 | neither is near | physics: instrument (-2.6 SD); export: instrument (+6.4 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 19.6 / 31.6, 109 | 38.0 / 71.4; 47.1 / 91.4 | 14.8 / 22.4; 14.0 / 22.4 | neither is near | physics: both (+8.9 SD); export: network (-2.1 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.282 (0.213 to 0.357), 109 | 0.845 [0.845, 0.799, 0.952]; 0.730 | 0.293 [0.277, 0.343, 0.293]; 0.236 | export | physics: instrument (+5.3 SD) |
| 7 | avascular zone: inscribed radius (um) | 238 (189 to 275), 109 | 395 [395, 361, 409]; 320 | 256 [240, 272, 256]; 238 | export | physics: network (+2.5 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 7.5 (7.1 to 7.8), 109 | 5.8 [5.8, 5.8, 5.7]; 5.5 | 9.8 [9.8, 9.8, 9.5]; 9.4 | neither is near | physics: instrument (-3.2 SD); export: instrument (+4.3 SD) |

### Zeiss PLEX Elite 3 mm (real: AROMA, scans graded Good): deep, with the device's removal of projections

Real pictures: 109. Rendered pictures: physics 36, export 42.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 19 (16 to 21), 109 | 19 [19, 18, 19]; 20 | 74 [66, 74, 74]; 76 | physics | export: instrument (+14.7 SD) |
| 1 | median grey / V | 0.093 (0.079 to 0.101), 109 | 0.095 [0.096, 0.095, 0.095]; 0.096 | 0.378 [0.337, 0.382, 0.378]; 0.388 | physics | export: instrument (+17.7 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.000 / 0.010 / 0.214 / 0.439, 109 | 0.000 / 0.048 / 0.154 / 0.286; 0.000 / 0.048 / 0.151 / 0.257 | 0.000 / 0.095 / 0.594 / 0.778; 0.008 / 0.133 / 0.556 / 0.709 | neither is near | physics: instrument (+4.7 SD); export: instrument (+16.2 SD) |
| 1 | 99th percentile (grey) | 125 (117 to 133), 109 | 88 [81, 100, 88]; 75 | 174 [167, 179, 174]; 157 | neither is near | physics: both (-3.2 SD); export: instrument (+4.2 SD) |
| 1 | share of black pixels / of saturated pixels | 0.228 / 0.0000, 109 | 0.071 / 0.0000; 0.069 / 0.0000 | 0.072 / 0.0000; 0.045 / 0.0000 | neither is near | physics: instrument (-5.9 SD); export: instrument (-5.9 SD) |
| 1 | avascular zone: mean / SD over V | 0.063 / 0.043, 109 | 0.069 / 0.061; 0.052 / 0.052 | 0.062 / 0.052; 0.063 / 0.053 | export | physics: network (+3.0 SD) |
| 1 | avascular zone: share of black pixels | 0.090 (0.068 to 0.119), 109 | 0.166 [0.166, 0.199, 0.152]; 0.229 | 0.198 [0.203, 0.198, 0.197]; 0.193 | physics | export: instrument (+2.8 SD) |
| 3 | capillary ridges: brightness / V | 0.382 (0.362 to 0.407), 109 | 0.336 [0.301, 0.336, 0.365]; 0.265 | 0.656 [0.636, 0.679, 0.656]; 0.615 | physics | export: instrument (+8.2 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.284 / 0.497, 109 | 0.246 / 0.514; 0.222 / 0.323 | 0.546 / 0.762; 0.540 / 0.684 | physics | export: instrument (+11.8 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 21.3 / 18.1, 109 | 22.4 / 19.4; 21.6 / 19.1 | 23.5 / 18.6; 23.8 / 18.7 | tie | export: network (+2.1 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 19.7 / 18.8 / 13.6 / 11.8, 109 | 19.3 / 17.8 / 13.7 / 12.3; 18.7 / 17.3 / 13.2 / 12.4 | 21.2 / 20.3 / 14.4 / 11.7; 21.4 / 20.5 / 14.2 / 11.5 | tie | - |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.901 (0.886 to 0.912), 109 | 0.842 [0.826, 0.842, 0.848]; 0.824 | 0.774 [0.787, 0.762, 0.774]; 0.744 | physics | export: instrument (-2.8 SD) |
| 3 | gap beside a ridge / V | 0.037 (0.032 to 0.041), 109 | 0.051 [0.049, 0.052, 0.051]; 0.045 | 0.142 [0.131, 0.156, 0.142]; 0.152 | neither is near | physics: network (+2.1 SD); export: instrument (+15.7 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.215 / 0.09, 109 | 0.188 / 0.25; 0.168 / 0.14 | 0.112 / 0.08; 0.112 / 0.05 | neither is near | physics: network (+4.1 SD); export: instrument (-9.6 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.712 / 0.272 / 0.041, 109 | 0.704 / 0.338 / 0.164; 0.669 / 0.267 / 0.088 | 0.736 / 0.333 / 0.120; 0.678 / 0.210 / -0.013 | neither is near | physics: both (+5.9 SD); export: both (+3.8 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.602 / 0.181 / 0.017, 109 | 0.658 / 0.252 / 0.076; 0.625 / 0.189 / 0.010 | 0.713 / 0.325 / 0.134; 0.671 / 0.250 / 0.054 | neither is near | physics: network (+2.8 SD); export: network (+5.6 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.58 / 0.11 / -0.04, 109 | 0.60 / 0.26 / 0.16; 0.55 / 0.20 / 0.11 | 0.57 / 0.15 / 0.06; 0.58 / 0.16 / 0.07 | export | physics: network (+2.6 SD) |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.36 / 0.00 / -0.04, 109 | 0.54 / 0.17 / 0.11; 0.49 / 0.06 / -0.00 | 0.26 / 0.02 / 0.01; 0.27 / 0.04 / -0.04 | export | physics: network (+3.1 SD) |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.332 / 0.482 / 0.184, 109 | 0.301 / 0.488 / 0.206; 0.244 / 0.522 / 0.234 | 0.522 / 0.365 / 0.113; 0.363 / 0.483 / 0.155 | physics | export: network (+4.4 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 15.2 (14.6 to 16.0), 109 | 16.6 [17.9, 15.5, 16.6]; 17.8 | 10.9 [10.9, 9.7, 11.2]; 13.9 | physics | export: network (-4.3 SD) |
| 4 | power at high frequency: across rows / along rows | 2.73 (2.47 to 3.17), 109 | 1.31 [1.29, 1.31, 1.44]; 1.33 | 1.40 [1.40, 1.44, 1.37]; 1.31 | neither is near | physics: instrument (-2.8 SD); export: instrument (-2.6 SD) |
| 4 | share of variance in whole rows / whole columns | 0.0004 / 0.0056, 109 | 0.0498 / 0.0055; 0.0729 / 0.0060 | 0.0009 / 0.0054; 0.0025 / 0.0076 | neither is near | physics: both (+522.9 SD); export: both (+5.7 SD) |
| 5 | correlation with the superficial slab (outside the zone) | -0.017 (-0.022 to -0.012), 109 | 0.066 [0.066, 0.061, 0.076]; 0.058 | 0.041 [0.054, 0.038, 0.041]; -0.013 | neither is near | physics: instrument (+10.4 SD); export: network (+7.2 SD) |
| 5 | copy of wide superficial vessels / their own contrast | -0.018 (-0.032 to -0.001), 109 | 0.007 [0.007, 0.012, 0.003]; 0.011 | -0.044 [-0.054, -0.044, -0.033]; -0.054 | tie | - |
| 6 | line events per picture along rows / along columns | 0.10 / 0.03, 109 | 0.00 / 0.00; 0.00 / 0.00 | 0.00 / 0.06; 0.00 / 0.04 | tie | - |
| 6 | along rows: bright lines / breaks per picture | 0.00 / 0.10, 109 | 0.00 / 0.00; 0.00 / 0.00 | 0.00 / 0.00; 0.00 / 0.00 | tie | - |
| 7 | vessel density (fixed rule) | 0.068 (0.052 to 0.086), 109 | 0.017 [0.010, 0.027, 0.017]; 0.003 | 0.536 [0.505, 0.536, 0.541]; 0.554 | neither is near | physics: network (-2.0 SD); export: instrument (+18.7 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 2.9 (2.3 to 3.8), 109 | 0.7 [0.4, 1.1, 0.7]; 0.1 | 27.7 [27.7, 25.2, 28.5]; 32.1 | physics | export: instrument (+21.4 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 41.0 / 76.2, 109 | 98.8 / 188.4; 165.4 / 327.4 | 14.3 / 22.4; 12.9 / 20.0 | neither is near | physics: both (+6.0 SD); export: instrument (-2.8 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 1.330 (1.160 to 1.468), 95 | 6.997 [6.997, 2.301, 7.194]; 8.601 | 0.485 [0.485, 0.500, 0.439]; 0.251 | neither is near | physics: both (+24.8 SD); export: instrument (-3.7 SD) |
| 7 | avascular zone: inscribed radius (um) | 530 (500 to 566), 109 | 423 [541, 423, 408]; 553 | 319 [318, 320, 319]; 246 | neither is near | physics: network (-2.2 SD); export: instrument (-4.3 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 5.4 (4.8 to 5.9), 109 | 2.7 [2.2, 2.7, 3.4]; 2.1 | 8.8 [9.2, 8.8, 8.7]; 8.0 | neither is near | physics: instrument (-3.5 SD); export: instrument (+4.4 SD) |

### Zeiss PLEX Elite 3 mm (real: AROMA, scans graded Good): whole retina

Real pictures: 109. Rendered pictures: physics 36, export 42. Rendered slabs: physics `retina`, export `all`.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 51 (47 to 55), 109 | 33 [33, 33, 32]; 33 | 122 [121, 124, 122]; 116 | neither is near | physics: instrument (-3.0 SD); export: instrument (+12.1 SD) |
| 1 | median grey / V | 0.247 (0.225 to 0.267), 109 | 0.168 [0.168, 0.171, 0.165]; 0.159 | 0.625 [0.615, 0.644, 0.625]; 0.589 | neither is near | physics: instrument (-2.5 SD); export: instrument (+12.2 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.000 / 0.080 / 0.424 / 0.761, 109 | 0.010 / 0.094 / 0.278 / 0.701; 0.014 / 0.094 / 0.254 / 0.654 | 0.046 / 0.391 / 0.770 / 0.962; 0.086 / 0.406 / 0.721 / 0.938 | neither is near | physics: both (+9756097.6 SD); export: both (+45893531.2 SD) |
| 1 | 99th percentile (grey) | 209 (198 to 216), 109 | 197 [197, 194, 197]; 206 | 211 [210, 212, 211]; 210 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.139 / 0.0004, 109 | 0.042 / 0.0014; 0.035 / 0.0021 | 0.028 / 0.0001; 0.015 / 0.0001 | neither is near | physics: instrument (-4.6 SD); export: instrument (-5.3 SD) |
| 1 | avascular zone: mean / SD over V | 0.121 / 0.042, 109 | 0.143 / 0.066; 0.124 / 0.063 | 0.120 / 0.088; 0.117 / 0.086 | neither is near | physics: instrument (+4.4 SD); export: instrument (+8.4 SD) |
| 1 | avascular zone: share of black pixels | 0.000 (0.000 to 0.003), 109 | 0.005 [0.004, 0.006, 0.005]; 0.011 | 0.116 [0.104, 0.116, 0.126]; 0.128 | neither is near | physics: network (+2.3 SD); export: instrument (+52.6 SD) |
| 3 | capillary ridges: brightness / V | 0.516 (0.493 to 0.541), 109 | 0.545 [0.489, 0.545, 0.555]; 0.522 | 0.804 [0.793, 0.845, 0.804]; 0.747 | physics | export: instrument (+8.0 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.404 / 0.809, 109 | 0.329 / 0.885; 0.301 / 0.865 | 0.674 / 0.970; 0.661 / 0.956 | neither is near | physics: instrument (-2.4 SD); export: instrument (+8.4 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 22.7 / 18.9, 109 | 23.7 / 20.3; 23.5 / 20.2 | 27.9 / 21.5; 27.5 / 22.0 | physics | export: instrument (+4.6 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 20.9 / 20.2 / 14.3 / 11.8, 109 | 20.6 / 19.5 / 14.0 / 12.1; 20.4 / 19.3 / 13.7 / 12.0 | 26.0 / 25.1 / 16.6 / 12.4; 26.0 / 25.3 / 16.9 / 12.3 | physics | export: instrument (+4.8 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.815 (0.796 to 0.829), 109 | 0.790 [0.780, 0.790, 0.809]; 0.801 | 0.570 [0.569, 0.570, 0.576]; 0.559 | physics | export: instrument (-6.0 SD) |
| 3 | gap beside a ridge / V | 0.099 (0.091 to 0.110), 109 | 0.103 [0.103, 0.104, 0.099]; 0.096 | 0.344 [0.344, 0.354, 0.341]; 0.338 | physics | export: instrument (+17.5 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.160 / 0.11, 109 | 0.172 / 0.36; 0.173 / 0.41 | 0.082 / 0.07; 0.083 / 0.07 | neither is near | physics: instrument (+9.3 SD); export: instrument (-9.8 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.743 / 0.334 / 0.091, 109 | 0.817 / 0.497 / 0.255; 0.832 / 0.529 / 0.288 | 0.778 / 0.442 / 0.250; 0.746 / 0.377 / 0.175 | neither is near | physics: instrument (+4.1 SD); export: network (+3.5 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.693 / 0.338 / 0.146, 109 | 0.804 / 0.481 / 0.252; 0.805 / 0.475 / 0.231 | 0.749 / 0.421 / 0.257; 0.723 / 0.368 / 0.184 | neither is near | physics: instrument (+3.8 SD); export: network (+3.1 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.61 / 0.25 / 0.14, 109 | 0.58 / 0.22 / 0.16; 0.57 / 0.19 / 0.12 | 0.72 / 0.31 / 0.12; 0.70 / 0.28 / 0.09 | tie | - |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | 0.35 / 0.01 / -0.06, 109 | 0.49 / 0.04 / -0.03; 0.50 / 0.05 / -0.04 | 0.47 / 0.11 / 0.00; 0.45 / 0.07 / -0.02 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.313 / 0.515 / 0.168, 109 | 0.463 / 0.437 / 0.101; 0.459 / 0.455 / 0.086 | 0.633 / 0.280 / 0.088; 0.551 / 0.336 / 0.113 | neither is near | physics: instrument (+3.4 SD); export: instrument (-8.3 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 15.3 (14.5 to 15.9), 109 | 12.6 [12.8, 12.6, 12.6]; 12.5 | 8.6 [8.6, 8.0, 9.0]; 10.4 | neither is near | physics: instrument (-2.5 SD); export: instrument (-6.1 SD) |
| 4 | power at high frequency: across rows / along rows | 2.14 (1.77 to 2.34), 109 | 1.34 [1.39, 1.32, 1.34]; 1.39 | 1.46 [1.43, 1.46, 1.49]; 1.36 | tie | - |
| 4 | share of variance in whole rows / whole columns | 0.0002 / 0.0063, 109 | 0.0204 / 0.0059; 0.0227 / 0.0054 | 0.0007 / 0.0053; 0.0012 / 0.0053 | neither is near | physics: instrument (+374.4 SD); export: both (+10.0 SD) |
| 5 | correlation with the superficial slab (outside the zone) | 0.909 (0.896 to 0.920), 109 | 0.970 [0.971, 0.960, 0.970]; 0.976 | 0.722 [0.752, 0.719, 0.722]; 0.734 | physics | export: instrument (-4.1 SD) |
| 6 | line events per picture along rows / along columns | 0.44 / 0.06, 109 | 0.50 / 0.06; 0.61 / 0.33 | 0.11 / 0.00; 0.00 / 0.00 | physics | export: instrument (-2.9 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.00 / 0.44, 109 | 0.00 / 0.50; 0.00 / 0.61 | 0.00 / 0.11; 0.00 / 0.00 | physics | export: instrument (-2.9 SD) |
| 7 | vessel density (fixed rule) | 0.318 (0.285 to 0.355), 109 | 0.173 [0.157, 0.193, 0.173]; 0.139 | 0.799 [0.799, 0.796, 0.806]; 0.822 | neither is near | physics: instrument (-2.8 SD); export: instrument (+9.3 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 13.7 (12.0 to 15.7), 109 | 6.4 [5.8, 7.3, 6.4]; 5.1 | 27.9 [27.9, 25.4, 27.9]; 30.5 | neither is near | physics: instrument (-2.6 SD); export: instrument (+5.2 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 17.9 / 30.0, 109 | 38.0 / 71.4; 47.7 / 92.2 | 12.1 / 20.0; 11.0 / 14.1 | neither is near | physics: both (+16.7 SD); export: both (-4.0 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.292 (0.227 to 0.366), 109 | 0.838 [0.838, 0.773, 0.872]; 0.714 | 0.292 [0.276, 0.330, 0.292]; 0.223 | export | physics: instrument (+5.3 SD) |
| 7 | avascular zone: inscribed radius (um) | 240 (190 to 273), 109 | 367 [406, 350, 367]; 322 | 256 [240, 267, 256]; 232 | export | physics: network (+2.1 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 7.4 (7.0 to 7.6), 109 | 5.2 [5.2, 5.5, 5.2]; 4.8 | 7.9 [8.2, 7.9, 7.9]; 7.9 | export | physics: instrument (-4.8 SD) |

### Zeiss PLEX Elite 6 mm (real: AROMA, scans graded Good): superficial

Real pictures: 95. Rendered pictures: physics 12, export 12.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 79 (74 to 82), 95 | 46 [46, 46, 46]; 46 | 78 [78, 74, 80]; 68 | export | physics: instrument (-5.2 SD) |
| 1 | median grey / V | 0.455 (0.431 to 0.480), 95 | 0.305 [0.305, 0.305, 0.305]; 0.299 | 0.481 [0.481, 0.460, 0.491]; 0.425 | export | physics: instrument (-4.2 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.043 / 0.263 / 0.667 / 0.956, 95 | 0.099 / 0.199 / 0.497 / 1.020; 0.098 / 0.201 / 0.464 / 1.007 | 0.123 / 0.290 / 0.741 / 1.056; 0.113 / 0.275 / 0.669 / 1.038 | neither is near | physics: instrument (-4.5 SD); export: instrument (+2.7 SD) |
| 1 | 99th percentile (grey) | 195 (190 to 201), 95 | 201 [201, 201, 199]; 202 | 203 [203, 203, 205]; 202 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.035 / 0.0000, 95 | 0.002 / 0.0011; 0.001 / 0.0011 | 0.005 / 0.0004; 0.006 / 0.0004 | neither is near | physics: instrument (+22.6 SD); export: instrument (+7.8 SD) |
| 1 | avascular zone: mean / SD over V | 0.234 / 0.093, 94 | 0.193 / 0.122; 0.194 / 0.123 | 0.262 / 0.123; 0.265 / 0.124 | neither is near | physics: instrument (+2.5 SD); export: network (+2.5 SD) |
| 1 | avascular zone: share of black pixels | 0.011 (0.001 to 0.021), 94 | 0.010 [0.010, 0.010, 0.009]; 0.009 | 0.049 [0.050, 0.049, 0.029]; 0.027 | physics | export: network (+2.5 SD) |
| 2 | wide vessels: plateau V (grey) | 171 (167 to 178), 95 | 151 [151, 151, 151]; 153 | 162 [162, 161, 163]; 160 | export | physics: instrument (-2.3 SD) |
| 2 | wide vessels: apparent width at half height (um) | 57.0 (53.9 to 60.7), 95 | 55.6 [55.4, 56.4, 55.6]; 52.2 | 60.4 [60.6, 60.0, 60.4]; 58.6 | tie | - |
| 2 | wide vessels: edge, 10 to 90 % (um) | 28.2 (26.2 to 30.6), 95 | 19.9 [19.2, 19.9, 20.0]; 18.2 | 23.6 [23.6, 21.5, 26.0]; 21.6 | export | physics: instrument (-2.6 SD) |
| 2 | wide vessels: grain along the centre line, CV | 0.107 (0.101 to 0.114), 95 | 0.197 [0.197, 0.186, 0.200]; 0.186 | 0.170 [0.165, 0.170, 0.170]; 0.177 | neither is near | physics: instrument (+9.3 SD); export: instrument (+6.5 SD) |
| 2 | wide vessels: grain, autocorrelation at 1 / 2 px along the vessel | -0.01 / -0.10, 95 | 0.06 / -0.15; 0.08 / -0.16 | -0.03 / -0.12; -0.05 / -0.15 | tie | - |
| 3 | capillary ridges: brightness / V | 0.718 (0.700 to 0.738), 95 | 0.640 [0.601, 0.640, 0.660]; 0.619 | 0.786 [0.786, 0.782, 0.788]; 0.687 | tie | physics: network (-2.2 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.586 / 0.919, 95 | 0.440 / 1.026; 0.417 / 1.033 | 0.626 / 0.994; 0.567 / 0.980 | export | physics: instrument (-4.8 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 22.7 / 18.2, 95 | 20.0 / 16.1; 19.6 / 16.0 | 21.5 / 16.7; 19.8 / 16.1 | export | physics: instrument (-2.4 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 21.1 / 20.3 / 14.4 / 12.0, 95 | 17.6 / 16.4 / 13.5 / 11.5; 17.4 / 16.3 / 13.4 / 11.7 | 18.9 / 17.6 / 14.0 / 11.9; 17.3 / 16.2 / 13.7 / 11.4 | neither is near | physics: instrument (-3.8 SD); export: both (-2.7 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.625 (0.607 to 0.642), 95 | 0.629 [0.620, 0.629, 0.640]; 0.623 | 0.610 [0.600, 0.610, 0.616]; 0.612 | tie | - |
| 3 | gap beside a ridge / V | 0.264 (0.249 to 0.275), 95 | 0.227 [0.225, 0.228, 0.227]; 0.222 | 0.291 [0.299, 0.291, 0.291]; 0.265 | tie | - |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.173 / -0.18, 95 | 0.210 / -0.10; 0.205 / -0.07 | 0.169 / -0.15; 0.175 / -0.18 | export | physics: instrument (+5.1 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.511 / 0.207 / 0.104, 95 | 0.607 / 0.378 / 0.242; 0.616 / 0.383 / 0.240 | 0.591 / 0.308 / 0.194; 0.573 / 0.301 / 0.181 | neither is near | physics: instrument (+4.7 SD); export: instrument (+3.1 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.403 / 0.158 / 0.096, 95 | 0.594 / 0.353 / 0.213; 0.604 / 0.360 / 0.210 | 0.508 / 0.272 / 0.168; 0.532 / 0.293 / 0.175 | neither is near | physics: instrument (+6.2 SD); export: instrument (+3.4 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.05 / 0.02 / 0.02, 89 | -0.04 / 0.01 / -0.00; -0.03 / -0.02 / -0.06 | -0.02 / -0.18 / -0.11; -0.02 / -0.04 / -0.02 | physics | export: network (-3.4 SD) |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | -0.03 / 0.01 / -0.02, 89 | -0.12 / -0.03 / 0.02; -0.12 / 0.00 / 0.02 | -0.04 / 0.06 / 0.10; -0.10 / 0.14 / 0.08 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.241 / 0.465 / 0.291, 95 | 0.388 / 0.388 / 0.223; 0.402 / 0.389 / 0.210 | 0.357 / 0.409 / 0.233; 0.340 / 0.415 / 0.245 | neither is near | physics: instrument (+4.3 SD); export: instrument (+3.4 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 18.6 (18.1 to 19.2), 95 | 15.7 [15.7, 15.9, 15.7]; 15.3 | 15.9 [16.6, 15.9, 15.9]; 16.6 | neither is near | physics: instrument (-3.1 SD); export: instrument (-2.9 SD) |
| 4 | power at high frequency: across rows / along rows | 1.36 (1.26 to 1.52), 95 | 1.01 [1.02, 0.98, 1.01]; 0.98 | 1.30 [1.30, 1.30, 1.43]; 1.20 | export | - |
| 4 | share of variance in whole rows / whole columns | 0.0000 / 0.0025, 95 | 0.0036 / 0.0021; 0.0043 / 0.0023 | 0.0000 / 0.0023; 0.0001 / 0.0024 | export | physics: instrument (+216.3 SD) |
| 6 | line events per picture along rows / along columns | 0.54 / 0.00, 95 | 0.33 / 0.00; 0.00 / 0.00 | 0.11 / 0.00; 0.00 / 0.00 | physics | export: instrument (-3.0 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.00 / 0.54, 95 | 0.00 / 0.33; 0.00 / 0.00 | 0.00 / 0.11; 0.00 / 0.00 | physics | export: instrument (-3.0 SD) |
| 7 | vessel density (fixed rule) | 0.677 (0.638 to 0.705), 95 | 0.383 [0.385, 0.383, 0.376]; 0.345 | 0.711 [0.711, 0.688, 0.716]; 0.657 | export | physics: instrument (-5.9 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 30.4 (29.4 to 31.5), 95 | 15.9 [16.4, 15.9, 15.5]; 13.8 | 28.7 [28.7, 28.4, 29.3]; 31.5 | export | physics: instrument (-9.3 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 13.7 / 17.0, 95 | 21.5 / 37.9; 21.1 / 36.0 | 14.3 / 24.0; 13.4 / 17.0 | export | physics: instrument (+11.4 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.198 (0.151 to 0.269), 94 | 0.220 [0.272, 0.203, 0.220]; 0.235 | 0.180 [0.165, 0.180, 0.227]; 0.184 | tie | - |
| 7 | avascular zone: inscribed radius (um) | 172 (127 to 213), 95 | 180 [180, 178, 188]; 188 | 102 [107, 102, 97]; 94 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 8.0 (7.6 to 8.2), 95 | 5.6 [5.6, 5.5, 5.6]; 5.3 | 8.1 [8.1, 8.0, 8.2]; 8.3 | export | physics: instrument (-5.4 SD) |

### Zeiss PLEX Elite 6 mm (real: AROMA, scans graded Good): deep, with the device's removal of projections

Real pictures: 95. Rendered pictures: physics 12, export 12.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 44 (41 to 48), 95 | 32 [32, 32, 32]; 32 | 54 [53, 54, 54]; 60 | tie | physics: instrument (-2.3 SD) |
| 1 | median grey / V | 0.257 (0.242 to 0.276), 95 | 0.212 [0.212, 0.211, 0.212]; 0.209 | 0.331 [0.327, 0.335, 0.331]; 0.375 | physics | export: both (+3.0 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.000 / 0.151 / 0.379 / 0.587, 95 | 0.066 / 0.139 / 0.305 / 0.497; 0.065 / 0.144 / 0.301 / 0.468 | 0.080 / 0.185 / 0.590 / 0.863; 0.094 / 0.212 / 0.581 / 0.812 | neither is near | physics: instrument (+5.0 SD); export: instrument (+9.4 SD) |
| 1 | 99th percentile (grey) | 127 (122 to 136), 95 | 105 [102, 105, 106]; 95 | 168 [165, 168, 170]; 155 | neither is near | physics: both (-2.2 SD); export: instrument (+4.1 SD) |
| 1 | share of black pixels / of saturated pixels | 0.055 / 0.0000, 95 | 0.003 / 0.0000; 0.002 / 0.0000 | 0.005 / 0.0000; 0.003 / 0.0000 | neither is near | physics: network (+4000.0 SD); export: network (+8000.0 SD) |
| 1 | avascular zone: mean / SD over V | 0.155 / 0.085, 94 | 0.146 / 0.113; 0.142 / 0.110 | 0.171 / 0.101; 0.163 / 0.102 | tie | physics: instrument (+2.8 SD) |
| 1 | avascular zone: share of black pixels | 0.068 (0.051 to 0.091), 94 | 0.055 [0.055, 0.058, 0.055]; 0.055 | 0.045 [0.041, 0.045, 0.062]; 0.062 | tie | - |
| 3 | capillary ridges: brightness / V | 0.482 (0.465 to 0.496), 95 | 0.426 [0.418, 0.426, 0.438]; 0.398 | 0.695 [0.690, 0.695, 0.707]; 0.670 | neither is near | physics: network (-2.3 SD); export: instrument (+8.8 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.396 / 0.577, 95 | 0.345 / 0.580; 0.337 / 0.463 | 0.577 / 0.832; 0.576 / 0.762 | neither is near | physics: instrument (-2.4 SD); export: instrument (+8.9 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 20.5 / 16.9, 95 | 18.3 / 15.3; 18.3 / 15.2 | 20.9 / 16.6; 21.3 / 16.8 | export | physics: network (-2.2 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 18.5 / 17.3 / 13.9 / 11.8, 95 | 16.1 / 15.2 / 13.2 / 11.3; 16.0 / 15.1 / 13.1 / 10.8 | 18.5 / 17.2 / 14.0 / 12.4; 18.8 / 17.5 / 14.0 / 12.3 | export | physics: instrument (-2.5 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.664 (0.633 to 0.683), 95 | 0.616 [0.613, 0.616, 0.626]; 0.593 | 0.681 [0.681, 0.667, 0.687]; 0.635 | tie | - |
| 3 | gap beside a ridge / V | 0.157 (0.144 to 0.172), 95 | 0.158 [0.158, 0.159, 0.158]; 0.155 | 0.210 [0.208, 0.219, 0.210]; 0.234 | physics | export: instrument (+2.6 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.232 / -0.25, 95 | 0.251 / -0.23; 0.245 / -0.36 | 0.190 / -0.17; 0.186 / -0.21 | physics | export: both (+4.2 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.282 / 0.007 / -0.009, 95 | 0.149 / 0.052 / 0.024; 0.070 / 0.006 / -0.000 | 0.466 / 0.118 / 0.021; 0.372 / 0.024 / -0.048 | neither is near | physics: both (-6.7 SD); export: both (+9.2 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.199 / 0.018 / -0.001, 95 | 0.145 / 0.045 / 0.017; 0.065 / 0.004 / -0.003 | 0.428 / 0.141 / 0.047; 0.328 / 0.054 / -0.014 | neither is near | physics: both (-2.4 SD); export: both (+10.4 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.04 / -0.01 / -0.01, 89 | -0.04 / -0.10 / -0.05; -0.06 / -0.09 / -0.03 | 0.09 / -0.12 / 0.13; 0.24 / -0.03 / -0.02 | physics | export: network (+2.1 SD) |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | -0.03 / -0.03 / -0.02, 89 | 0.05 / 0.04 / 0.04; 0.04 / 0.10 / 0.05 | 0.07 / -0.14 / -0.06; -0.04 / -0.09 / 0.00 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.156 / 0.426 / 0.419, 95 | 0.144 / 0.360 / 0.491; 0.087 / 0.336 / 0.577 | 0.242 / 0.472 / 0.284; 0.142 / 0.497 / 0.361 | neither is near | physics: both (+3.4 SD); export: both (-6.5 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 22.1 (21.6 to 22.4), 95 | 23.8 [25.2, 23.5, 23.8]; 26.1 | 18.3 [19.2, 17.4, 18.3]; 20.9 | physics | export: network (-3.4 SD) |
| 4 | power at high frequency: across rows / along rows | 1.34 (1.26 to 1.43), 95 | 1.02 [1.01, 1.02, 1.09]; 0.99 | 1.28 [1.27, 1.30, 1.28]; 1.22 | export | physics: network (-2.4 SD) |
| 4 | share of variance in whole rows / whole columns | 0.0000 / 0.0024, 95 | 0.0038 / 0.0024; 0.0044 / 0.0022 | 0.0000 / 0.0031; 0.0001 / 0.0031 | neither is near | physics: instrument (+367.1 SD); export: network (+2.8 SD) |
| 5 | correlation with the superficial slab (outside the zone) | 0.009 (-0.003 to 0.026), 95 | 0.001 [0.001, 0.001, -0.000]; -0.005 | -0.028 [-0.029, -0.028, -0.017]; -0.065 | physics | - |
| 5 | copy of wide superficial vessels / their own contrast | 0.089 (0.062 to 0.122), 95 | -0.009 [-0.009, -0.002, -0.017]; -0.013 | -0.207 [-0.207, -0.207, -0.180]; -0.191 | neither is near | physics: instrument (-2.2 SD); export: instrument (-6.6 SD) |
| 6 | line events per picture along rows / along columns | 0.01 / 0.00, 95 | 0.00 / 0.00; 0.00 / 0.00 | 0.22 / 0.00; 0.00 / 0.00 | tie | - |
| 6 | along rows: bright lines / breaks per picture | 0.00 / 0.01, 95 | 0.00 / 0.00; 0.00 / 0.00 | 0.00 / 0.22; 0.00 / 0.00 | tie | - |
| 7 | vessel density (fixed rule) | 0.229 (0.187 to 0.265), 95 | 0.060 [0.054, 0.060, 0.072]; 0.034 | 0.511 [0.507, 0.511, 0.519]; 0.572 | neither is near | physics: instrument (-2.9 SD); export: instrument (+4.8 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 11.7 (9.5 to 13.9), 95 | 3.1 [2.9, 3.1, 3.9]; 1.8 | 27.1 [27.8, 25.6, 27.1]; 33.4 | neither is near | physics: instrument (-2.6 SD); export: both (+4.7 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 22.2 / 37.9, 95 | 57.8 / 113.2; 61.6 / 110.6 | 16.3 / 24.0; 14.7 / 24.0 | export | physics: instrument (+8.0 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 1.022 (0.857 to 1.188), 91 | 0.878 [0.932, 0.878, 0.573]; 1.172 | 0.407 [0.407, 0.366, 0.428]; 0.247 | physics | export: instrument (-2.5 SD) |
| 7 | avascular zone: inscribed radius (um) | 457 (417 to 497), 95 | 276 [276, 283, 263]; 285 | 312 [312, 279, 312]; 253 | neither is near | physics: instrument (-3.0 SD); export: instrument (-2.4 SD) |
| 7 | length of capillary ridges per area (mm/mm2) | 5.8 (5.4 to 6.0), 95 | 2.8 [2.8, 2.7, 3.3]; 2.4 | 8.3 [8.6, 7.8, 8.3]; 7.4 | neither is near | physics: instrument (-6.5 SD); export: instrument (+5.3 SD) |

### Zeiss PLEX Elite 6 mm (real: AROMA, scans graded Good): whole retina

Real pictures: 95. Rendered pictures: physics 12, export 12. Rendered slabs: physics `all`, export `all`.

| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |
|---|---|---|---|---|---|---|
| 1 | median grey level (grey) | 86 (81 to 89), 95 | 50 [50, 50, 50]; 49 | 105 [105, 102, 108]; 98 | neither is near | physics: instrument (-6.1 SD); export: both (+3.2 SD) |
| 1 | median grey / V | 0.494 (0.474 to 0.515), 95 | 0.331 [0.331, 0.331, 0.331]; 0.320 | 0.648 [0.648, 0.634, 0.663]; 0.613 | neither is near | physics: instrument (-5.4 SD); export: instrument (+5.1 SD) |
| 1 | grey / V at the 5th / 25th / 75th / 95th percentile | 0.145 / 0.322 / 0.675 / 0.942, 95 | 0.126 / 0.225 / 0.517 / 1.013; 0.131 / 0.229 / 0.477 / 1.000 | 0.228 / 0.438 / 0.827 / 1.087; 0.237 / 0.438 / 0.787 / 1.062 | neither is near | physics: instrument (-4.4 SD); export: instrument (+4.3 SD) |
| 1 | 99th percentile (grey) | 193 (187 to 198), 95 | 200 [200, 200, 198]; 201 | 206 [206, 206, 208]; 203 | tie | - |
| 1 | share of black pixels / of saturated pixels | 0.004 / 0.0000, 95 | 0.000 / 0.0011; 0.000 / 0.0011 | 0.000 / 0.0004; 0.000 / 0.0004 | neither is near | physics: instrument (+44.0 SD); export: instrument (+16.2 SD) |
| 1 | avascular zone: mean / SD over V | 0.270 / 0.070, 94 | 0.220 / 0.121; 0.219 / 0.117 | 0.297 / 0.121; 0.285 / 0.126 | neither is near | physics: instrument (+7.4 SD); export: instrument (+7.3 SD) |
| 1 | avascular zone: share of black pixels | 0.000 (0.000 to 0.000), 94 | 0.000 [0.000, 0.000, 0.000]; 0.000 | 0.008 [0.008, 0.012, 0.000]; 0.014 | physics | export: network (+12.1 SD) |
| 3 | capillary ridges: brightness / V | 0.724 (0.706 to 0.741), 95 | 0.661 [0.623, 0.661, 0.673]; 0.659 | 0.882 [0.872, 0.882, 0.886]; 0.823 | physics | export: instrument (+4.4 SD) |
| 3 | capillary ridges: brightness / V, dimmest / brightest tenth | 0.608 / 0.908, 95 | 0.467 / 1.029; 0.445 / 1.044 | 0.741 / 1.041; 0.705 / 1.030 | neither is near | physics: instrument (-4.6 SD); export: instrument (+4.4 SD) |
| 3 | capillary ridges: width at half height, median / narrowest tenth (um) | 22.7 / 18.1, 95 | 20.1 / 16.1; 19.5 / 15.9 | 25.0 / 18.8; 24.1 / 18.5 | neither is near | physics: instrument (-2.3 SD); export: network (+2.0 SD) |
| 3 | capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest (um) | 21.1 / 20.2 / 14.3 / 12.1, 95 | 17.6 / 16.4 / 13.5 / 11.4; 17.3 / 16.2 / 13.4 / 10.9 | 22.8 / 22.0 / 14.4 / 12.1; 22.0 / 21.4 / 14.3 / 11.9 | export | physics: instrument (-3.7 SD) |
| 3 | capillary ridges: (ridge - gap) / ridge | 0.544 (0.532 to 0.559), 95 | 0.597 [0.585, 0.597, 0.606]; 0.597 | 0.493 [0.489, 0.497, 0.493]; 0.485 | tie | - |
| 3 | gap beside a ridge / V | 0.325 (0.308 to 0.338), 95 | 0.254 [0.253, 0.255, 0.254]; 0.250 | 0.438 [0.438, 0.433, 0.442]; 0.424 | neither is near | physics: instrument (-3.2 SD); export: instrument (+5.2 SD) |
| 3 | capillary ridges: beading, CV along the course / autocorrelation at 1 px | 0.158 / -0.19, 95 | 0.205 / -0.09; 0.205 / -0.06 | 0.145 / -0.20; 0.148 / -0.19 | export | physics: both (+6.3 SD) |
| 4 | whole picture: autocorrelation along rows at 1 / 2 / 3 px | 0.493 / 0.194 / 0.107, 95 | 0.593 / 0.369 / 0.238; 0.603 / 0.374 / 0.235 | 0.523 / 0.260 / 0.149; 0.488 / 0.225 / 0.124 | export | physics: instrument (+4.0 SD) |
| 4 | whole picture: autocorrelation along columns at 1 / 2 / 3 px | 0.397 / 0.158 / 0.096, 95 | 0.578 / 0.344 / 0.208; 0.590 / 0.352 / 0.206 | 0.442 / 0.221 / 0.135; 0.439 / 0.212 / 0.120 | export | physics: instrument (+5.9 SD) |
| 4 | background (zone): autocorrelation along rows at 1 / 2 / 3 px | 0.06 / 0.01 / 0.02, 89 | -0.03 / -0.02 / 0.04; -0.03 / 0.01 / -0.07 | 0.17 / 0.02 / -0.04; 0.25 / -0.04 / -0.03 | tie | export: network (+2.1 SD) |
| 4 | background (zone): autocorrelation along columns at 1 / 2 / 3 px | -0.03 / -0.00 / -0.01, 89 | -0.03 / 0.03 / -0.01; -0.07 / 0.04 / 0.04 | -0.04 / -0.01 / -0.01; -0.07 / -0.13 / 0.02 | tie | - |
| 4 | power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm | 0.253 / 0.447 / 0.297, 95 | 0.381 / 0.384 / 0.236; 0.395 / 0.387 / 0.221 | 0.344 / 0.387 / 0.265; 0.303 / 0.406 / 0.292 | neither is near | physics: instrument (+4.0 SD); export: network (+2.8 SD) |
| 4 | power spectrum: centroid (cycles/mm) | 18.5 (17.9 to 19.0), 95 | 16.1 [16.0, 16.2, 16.1]; 15.6 | 16.6 [17.1, 16.6, 16.6]; 17.7 | neither is near | physics: instrument (-2.7 SD); export: network (-2.1 SD) |
| 4 | power at high frequency: across rows / along rows | 1.30 (1.22 to 1.46), 95 | 1.02 [1.02, 1.00, 1.02]; 0.97 | 1.28 [1.27, 1.28, 1.37]; 1.23 | export | - |
| 4 | share of variance in whole rows / whole columns | 0.0000 / 0.0025, 95 | 0.0038 / 0.0021; 0.0042 / 0.0021 | 0.0000 / 0.0025; 0.0001 / 0.0025 | neither is near | physics: instrument (+4097.5 SD); export: both (+29.3 SD) |
| 5 | correlation with the superficial slab (outside the zone) | 0.907 (0.895 to 0.915), 95 | 0.961 [0.964, 0.961, 0.958]; 0.968 | 0.753 [0.764, 0.749, 0.753]; 0.743 | physics | export: instrument (-3.4 SD) |
| 6 | line events per picture along rows / along columns | 0.57 / 0.00, 95 | 0.11 / 0.00; 0.00 / 0.00 | 0.00 / 0.00; 0.00 / 0.00 | neither is near | physics: instrument (-3.2 SD); export: instrument (-4.0 SD) |
| 6 | along rows: bright lines / breaks per picture | 0.00 / 0.57, 95 | 0.00 / 0.11; 0.00 / 0.00 | 0.00 / 0.00; 0.00 / 0.00 | neither is near | physics: instrument (-3.2 SD); export: instrument (-4.0 SD) |
| 7 | vessel density (fixed rule) | 0.775 (0.741 to 0.801), 95 | 0.445 [0.446, 0.445, 0.444]; 0.404 | 0.911 [0.911, 0.903, 0.915]; 0.922 | neither is near | physics: instrument (-7.4 SD); export: instrument (+3.0 SD) |
| 7 | skeleton length per area (fixed rule) (mm/mm2) | 32.4 (31.6 to 33.2), 95 | 19.6 [20.1, 19.6, 19.6]; 17.5 | 25.2 [25.2, 25.8, 24.9]; 26.9 | neither is near | physics: instrument (-7.9 SD); export: instrument (-4.5 SD) |
| 7 | distance of background pixels to the nearest vessel: mean / 90th percentile (um) | 12.9 / 17.0, 95 | 18.3 / 33.9; 17.9 / 26.8 | 12.6 / 12.0; 12.4 / 12.0 | export | physics: instrument (+8.4 SD) |
| 7 | avascular zone: area (fixed rule) (mm2) | 0.174 (0.113 to 0.265), 94 | 0.178 [0.199, 0.170, 0.178]; 0.192 | 0.026 [0.026, 0.025, 0.036]; 0.028 | physics | - |
| 7 | avascular zone: inscribed radius (um) | 154 (95 to 208), 95 | 134 [134, 134, 129]; 134 | 60 [60, 60, 61]; 61 | tie | - |
| 7 | length of capillary ridges per area (mm/mm2) | 7.5 (7.2 to 7.7), 95 | 5.4 [5.4, 5.3, 5.5]; 5.0 | 6.9 [7.0, 6.9, 6.8]; 7.0 | export | physics: instrument (-5.5 SD) |

## 3. Quantities that depend on network and instrument together (item 7), and the two slabs (item 5)

### 3.1 Which moves them more

One fixed rule for every picture: vessel if the picture smoothed by 0.5 px is above 0.35 V. The table gives each
capillary design under each instrument, the real median with the spread between real pictures, and how far the
value moves when the instrument is changed (mean over the three designs of |thin volume - export|) and when the
network is changed (range over the three designs, mean of the two instruments), both in SDs of the real pictures.

The instrument moves all four quantities far more than the network does: on the superficial slabs by 3 to 9 real
SDs against 0.5 to 2. The three designs differ among themselves by less than the real pictures of one device
differ among themselves. So no verdict on vessel density, skeleton length, distance to the nearest vessel or the
area of the avascular zone can be passed on a capillary design before the instrument is settled; under the
thin-volume prototype every design is too sparse, under the export prototype every design is too dense.

The avascular zone is the plainest case. The outline is the same network in both columns, yet the fixed-rule area
is 0.80 to 0.92 mm2 under the thin-volume prototype (capillaries round the zone stay under the threshold) and
0.28 to 0.34 mm2 under the export prototype; real pictures: 0.51 mm2 (ROSE-1), 0.32 mm2 (Triton), 0.28 mm2 (PLEX).

| device, slab | quantity | real: median (SD between pictures), n | thin volume: mesh / units / growth | export: mesh / units / growth | moved by the instrument (real SDs) | moved by the network (real SDs) | moves more |
|---|---|---|---|---|---|---|---|
| AngioVue 3 mm, superficial | vessel density | 0.314 (0.052), 39 | 0.194 / 0.229 / 0.213 | 0.563 / 0.548 / 0.544 | 6.5 | 0.5 | instrument |
| AngioVue 3 mm, superficial | skeleton length (mm/mm2) | 13.8 (3.0), 39 | 7.5 / 8.8 / 8.1 | 26.5 / 23.6 / 25.1 | 5.7 | 0.7 | instrument |
| AngioVue 3 mm, superficial | distance to the nearest vessel (um) | 19.5 (3.6), 39 | 37.5 / 36.6 / 39.8 | 14.6 / 15.7 / 14.3 | 6.4 | 0.6 | instrument |
| AngioVue 3 mm, superficial | area of the avascular zone (mm2) | 0.510 (0.171), 39 | 0.888 / 0.797 / 0.915 | 0.280 / 0.344 / 0.292 | 3.3 | 0.5 | instrument |
| AngioVue 3 mm, deep | vessel density | 0.402 (0.055), 39 | 0.215 / 0.282 / 0.235 | 0.555 / 0.589 / 0.593 | 6.1 | 1.0 | instrument |
| AngioVue 3 mm, deep | skeleton length (mm/mm2) | 20.3 (3.5), 39 | 11.2 / 14.1 / 11.7 | 27.9 / 25.9 / 27.8 | 4.3 | 0.7 | instrument |
| AngioVue 3 mm, deep | distance to the nearest vessel (um) | 14.8 (1.4), 39 | 22.5 / 22.8 / 25.7 | 13.7 / 14.1 / 13.2 | 7.4 | 1.5 | instrument |
| AngioVue 3 mm, deep | area of the avascular zone (mm2) | 0.298 (0.137), 39 | 0.625 / 0.522 / 0.547 | 0.489 / 0.494 / 0.438 | 0.7 | 0.6 | about equal |
| AngioVue 3 mm, both complexes | vessel density | 0.488 (0.092), 39 | 0.504 / 0.562 / 0.497 | 0.813 / 0.806 / 0.827 | 3.2 | 0.5 | instrument |
| AngioVue 3 mm, both complexes | skeleton length (mm/mm2) | 22.7 (4.5), 39 | 22.2 / 22.9 / 20.4 | 28.4 / 25.0 / 27.9 | 1.2 | 0.7 | instrument |
| AngioVue 3 mm, both complexes | distance to the nearest vessel (um) | 14.2 (2.3), 39 | 15.1 / 15.7 / 17.3 | 11.8 / 12.1 / 11.4 | 1.9 | 0.6 | instrument |
| AngioVue 3 mm, both complexes | area of the avascular zone (mm2) | 0.299 (0.132), 39 | 0.376 / 0.375 / 0.404 | 0.279 / 0.341 / 0.291 | 0.6 | 0.4 | instrument |
| AngioVue 3 mm, Edinburgh cut-outs, superficial | vessel density | 0.472 (0.092), 55 | 0.202 / 0.241 / 0.198 | 0.583 / 0.527 / 0.534 | 3.6 | 0.5 | instrument |
| AngioVue 3 mm, Edinburgh cut-outs, superficial | skeleton length (mm/mm2) | 22.3 (4.7), 55 | 8.4 / 9.6 / 8.4 | 27.4 / 23.0 / 24.9 | 3.4 | 0.6 | instrument |
| AngioVue 3 mm, Edinburgh cut-outs, superficial | distance to the nearest vessel (um) | 14.5 (5.8), 55 | 37.8 / 34.6 / 44.4 | 14.1 / 15.9 / 15.0 | 4.1 | 1.0 | instrument |
| AngioVue HD 6 mm, superficial | vessel density | 0.291 (0.063), 80 | 0.254 / 0.258 / 0.276 | 0.661 / 0.623 / 0.667 | 6.2 | 0.5 | instrument |
| AngioVue HD 6 mm, superficial | skeleton length (mm/mm2) | 8.1 (2.1), 80 | 6.4 / 6.7 / 7.1 | 21.4 / 20.6 / 23.1 | 7.2 | 0.8 | instrument |
| AngioVue HD 6 mm, superficial | distance to the nearest vessel (um) | 33.0 (7.4), 80 | 50.2 / 50.0 / 49.4 | 19.1 / 19.1 / 17.8 | 4.2 | 0.1 | instrument |
| AngioVue HD 6 mm, superficial | area of the avascular zone (mm2) | 0.558 (0.134), 80 | 0.853 / 0.793 / 0.651 | 0.245 / 0.252 / 0.283 | 3.8 | 0.9 | instrument |
| AngioVue HD 6 mm, deep, no removal | vessel density | 0.346 (0.121), 79 | 0.345 / 0.361 / 0.372 | 0.755 / 0.743 / 0.766 | 3.3 | 0.2 | instrument |
| AngioVue HD 6 mm, deep, no removal | skeleton length (mm/mm2) | 11.4 (4.7), 79 | 10.7 / 11.0 / 11.4 | 25.4 / 23.5 / 24.6 | 2.9 | 0.3 | instrument |
| AngioVue HD 6 mm, deep, no removal | distance to the nearest vessel (um) | 26.6 (9.2), 79 | 28.4 / 31.2 / 31.1 | 16.6 / 17.1 / 16.4 | 1.5 | 0.2 | instrument |
| AngioVue HD 6 mm, deep, no removal | area of the avascular zone (mm2) | 0.299 (0.139), 79 | 0.554 / 0.471 / 0.502 | 0.374 / 0.336 / 0.382 | 1.0 | 0.5 | instrument |
| Triton 3 mm, superficial | vessel density | 0.335 (0.028), 36 | 0.211 / 0.258 / 0.227 | 0.481 / 0.462 / 0.463 | 8.5 | 1.2 | instrument |
| Triton 3 mm, superficial | skeleton length (mm/mm2) | 15.7 (1.7), 36 | 8.5 / 10.7 / 9.0 | 26.0 / 22.8 / 25.3 | 8.8 | 1.5 | instrument |
| Triton 3 mm, superficial | distance to the nearest vessel (um) | 18.4 (2.2), 36 | 32.5 / 30.8 / 37.7 | 14.8 / 16.1 / 14.5 | 8.4 | 1.9 | instrument |
| Triton 3 mm, superficial | area of the avascular zone (mm2) | 0.320 (0.077), 36 | 0.884 / 0.835 / 0.929 | 0.296 / 0.347 / 0.297 | 7.4 | 0.9 | instrument |
| Triton 3 mm, deep | vessel density | 0.401 (0.047), 36 | 0.008 / 0.031 / 0.019 | 0.428 / 0.460 / 0.467 | 9.3 | 0.7 | instrument |
| Triton 3 mm, deep | skeleton length (mm/mm2) | 20.7 (2.3), 36 | 0.4 / 1.6 / 1.0 | 27.1 / 25.1 / 28.4 | 11.4 | 1.0 | instrument |
| Triton 3 mm, deep | distance to the nearest vessel (um) | 15.2 (1.5), 36 | 165.0 / 102.9 / 102.2 | 14.3 / 15.1 / 13.7 | 74.1 | 21.8 | instrument |
| Triton 3 mm, deep | area of the avascular zone (mm2) | 0.496 (0.104), 36 | 8.258 / 1.527 / 5.282 | 0.482 / 0.503 / 0.433 | 43.9 | 32.8 | instrument |
| Triton 6 mm, superficial | vessel density | 0.334 (0.040), 36 | 0.258 / 0.268 / 0.285 | 0.566 / 0.520 / 0.576 | 7.1 | 1.0 | instrument |
| Triton 6 mm, superficial | skeleton length (mm/mm2) | 9.4 (1.5), 36 | 5.8 / 6.3 / 6.5 | 14.9 / 13.7 / 15.5 | 5.5 | 0.9 | instrument |
| Triton 6 mm, superficial | distance to the nearest vessel (um) | 40.3 (8.6), 36 | 57.6 / 54.6 / 54.4 | 26.5 / 27.2 / 25.3 | 3.4 | 0.3 | instrument |
| Triton 6 mm, superficial | area of the avascular zone (mm2) | 0.952 (0.555), 35 | 0.883 / 0.883 / 0.674 | 0.451 / 0.418 / 0.372 | 0.7 | 0.3 | instrument |
| Triton 6 mm, deep | vessel density | 0.409 (0.063), 36 | 0.003 / 0.008 / 0.008 | 0.359 / 0.367 / 0.411 | 5.9 | 0.4 | instrument |
| Triton 6 mm, deep | skeleton length (mm/mm2) | 13.1 (2.1), 36 | 0.1 / 0.2 / 0.2 | 12.3 / 10.9 / 13.8 | 5.8 | 0.7 | instrument |
| Triton 6 mm, deep | distance to the nearest vessel (um) | 31.6 (8.1), 36 | 395.9 / 315.6 / 315.6 | 28.4 / 32.0 / 26.7 | 38.5 | 5.3 | instrument |
| PLEX Elite 3 mm, superficial | vessel density | 0.283 (0.041), 109 | 0.157 / 0.186 / 0.169 | 0.541 / 0.523 / 0.522 | 8.6 | 0.6 | instrument |
| PLEX Elite 3 mm, superficial | skeleton length (mm/mm2) | 12.0 (2.2), 109 | 5.9 / 7.1 / 6.4 | 26.4 / 23.1 / 26.1 | 8.6 | 1.0 | instrument |
| PLEX Elite 3 mm, superficial | distance to the nearest vessel (um) | 19.6 (2.5), 109 | 38.0 / 36.1 / 41.1 | 14.8 / 16.0 / 14.5 | 9.2 | 1.3 | instrument |
| PLEX Elite 3 mm, superficial | area of the avascular zone (mm2) | 0.282 (0.107), 109 | 0.845 / 0.799 / 0.952 | 0.277 / 0.343 / 0.293 | 5.3 | 1.0 | instrument |
| PLEX Elite 3 mm, deep | vessel density | 0.068 (0.025), 109 | 0.010 / 0.027 / 0.017 | 0.505 / 0.536 / 0.541 | 20.3 | 1.1 | instrument |
| PLEX Elite 3 mm, deep | skeleton length (mm/mm2) | 2.9 (1.2), 109 | 0.4 / 1.1 / 0.7 | 27.7 / 25.2 / 28.5 | 22.8 | 1.7 | instrument |
| PLEX Elite 3 mm, deep | distance to the nearest vessel (um) | 41.0 (9.7), 109 | 148.8 / 98.8 / 81.4 | 14.3 / 14.9 / 13.7 | 9.9 | 3.5 | instrument |
| PLEX Elite 3 mm, deep | area of the avascular zone (mm2) | 1.330 (0.229), 95 | 6.997 / 2.301 / 7.194 | 0.485 / 0.500 / 0.439 | 22.0 | 10.8 | instrument |
| PLEX Elite 3 mm, whole retina | vessel density | 0.318 (0.052), 109 | 0.157 / 0.193 / 0.173 | 0.799 / 0.796 / 0.806 | 12.1 | 0.4 | instrument |
| PLEX Elite 3 mm, whole retina | skeleton length (mm/mm2) | 13.7 (2.7), 109 | 5.8 / 7.3 / 6.4 | 27.9 / 25.4 / 27.9 | 7.5 | 0.7 | instrument |
| PLEX Elite 3 mm, whole retina | distance to the nearest vessel (um) | 17.9 (2.2), 109 | 38.0 / 34.6 / 40.4 | 12.1 / 12.3 / 11.6 | 11.7 | 1.5 | instrument |
| PLEX Elite 3 mm, whole retina | area of the avascular zone (mm2) | 0.292 (0.103), 109 | 0.838 / 0.773 / 0.872 | 0.276 / 0.330 / 0.292 | 5.1 | 0.7 | instrument |
| PLEX Elite 6 mm, superficial | vessel density | 0.677 (0.049), 95 | 0.385 / 0.383 / 0.376 | 0.711 / 0.688 / 0.716 | 6.5 | 0.4 | instrument |
| PLEX Elite 6 mm, superficial | skeleton length (mm/mm2) | 30.4 (1.6), 95 | 16.4 / 15.9 / 15.5 | 28.7 / 28.4 / 29.3 | 8.3 | 0.6 | instrument |
| PLEX Elite 6 mm, superficial | distance to the nearest vessel (um) | 13.7 (0.5), 95 | 20.0 / 21.5 / 22.3 | 14.4 / 14.3 / 13.8 | 13.1 | 2.6 | instrument |
| PLEX Elite 6 mm, superficial | area of the avascular zone (mm2) | 0.198 (0.088), 94 | 0.272 / 0.203 / 0.220 | 0.165 / 0.180 / 0.227 | 0.5 | 0.7 | network |
| PLEX Elite 6 mm, deep | vessel density | 0.229 (0.058), 95 | 0.054 / 0.060 / 0.072 | 0.507 / 0.511 / 0.519 | 7.7 | 0.3 | instrument |
| PLEX Elite 6 mm, deep | skeleton length (mm/mm2) | 11.7 (3.3), 95 | 2.9 / 3.1 / 3.9 | 27.8 / 25.6 / 27.1 | 7.2 | 0.5 | instrument |
| PLEX Elite 6 mm, deep | distance to the nearest vessel (um) | 22.2 (5.0), 95 | 57.8 / 64.7 / 57.2 | 16.3 / 17.3 / 16.3 | 8.7 | 0.9 | instrument |
| PLEX Elite 6 mm, deep | area of the avascular zone (mm2) | 1.022 (0.246), 91 | 0.932 / 0.878 / 0.573 | 0.407 / 0.366 / 0.428 | 1.6 | 0.9 | instrument |
| PLEX Elite 6 mm, whole retina | vessel density | 0.775 (0.045), 95 | 0.446 / 0.445 / 0.444 | 0.911 / 0.903 / 0.915 | 10.4 | 0.1 | instrument |
| PLEX Elite 6 mm, whole retina | skeleton length (mm/mm2) | 32.4 (1.2), 95 | 20.1 / 19.6 / 19.6 | 25.2 / 25.8 / 24.9 | 4.6 | 0.6 | instrument |
| PLEX Elite 6 mm, whole retina | distance to the nearest vessel (um) | 12.9 (0.3), 95 | 17.4 / 18.3 / 18.4 | 12.6 / 12.6 / 12.7 | 16.3 | 1.8 | instrument |
| PLEX Elite 6 mm, whole retina | area of the avascular zone (mm2) | 0.174 (0.113), 94 | 0.199 / 0.170 / 0.178 | 0.026 / 0.025 / 0.036 | 1.4 | 0.2 | instrument |

### 3.2 Between slabs: correlation and copies of wide vessels, with and without removal of projections

Correlation: Pearson correlation of the deep with the superficial picture outside the avascular zone. Copy: (deep
on a wide superficial vessel - deep beside it) / (superficial on it - superficial beside it); 0 is no copy,
positive a bright copy, negative a dark trace. Real pictures exist with the device's removal for AngioVue 3 mm,
Triton and PLEX Elite, and without removal for AngioVue HD 6 mm (Edmond). Both prototypes give both kinds for
every preset, so the rendered value without removal is shown also where no real picture has it.

| device | deep slab | quantity | real: median (quartiles), n | thin volume: designs; stand-in | export: designs; stand-in |
|---|---|---|---|---|---|
| AngioVue 3 mm | with removal of projections | correlation with the superficial slab | 0.148 (0.042 to 0.224), 39 | 0.085 [0.085, 0.085, 0.115]; 0.052 | 0.100 [0.113, 0.096, 0.100]; 0.044 |
| AngioVue 3 mm | with removal of projections | copy of wide superficial vessels / their contrast | -0.051 (-0.122 to 0.080), 39 | 0.006 [0.006, -0.001, 0.011]; 0.011 | 0.022 [0.014, 0.022, 0.029]; 0.012 |
| AngioVue 3 mm | without removal | correlation with the superficial slab | no real pictures of this kind | 0.431 [0.431, 0.419, 0.448]; 0.449 | 0.311 [0.348, 0.311, 0.311]; 0.280 |
| AngioVue 3 mm | without removal | copy of wide superficial vessels / their contrast | no real pictures of this kind | 0.407 [0.413, 0.407, 0.397]; 0.382 | 0.253 [0.253, 0.247, 0.254]; 0.247 |
| AngioVue HD 6 mm | with removal of projections | correlation with the superficial slab | no real pictures of this kind | 0.618 [0.628, 0.618, 0.615]; 0.628 | 0.068 [0.068, 0.068, 0.071]; -0.001 |
| AngioVue HD 6 mm | with removal of projections | copy of wide superficial vessels / their contrast | no real pictures of this kind | 0.659 [0.665, 0.658, 0.659]; 0.639 | -0.052 [-0.066, -0.052, -0.043]; -0.073 |
| AngioVue HD 6 mm | without removal | correlation with the superficial slab | 0.320 (0.202 to 0.378), 79 | 0.618 [0.628, 0.618, 0.615]; 0.628 | 0.350 [0.367, 0.348, 0.350]; 0.303 |
| AngioVue HD 6 mm | without removal | copy of wide superficial vessels / their contrast | 0.482 (0.365 to 0.554), 79 | 0.659 [0.665, 0.658, 0.659]; 0.639 | 0.291 [0.284, 0.291, 0.295]; 0.262 |
| Triton 3 mm | with removal of projections | correlation with the superficial slab | 0.269 (0.236 to 0.295), 36 | 0.276 [0.276, 0.267, 0.310]; 0.268 | 0.127 [0.136, 0.115, 0.127]; 0.063 |
| Triton 3 mm | with removal of projections | copy of wide superficial vessels / their contrast | -0.005 (-0.075 to 0.091), 36 | 0.121 [0.121, 0.116, 0.124]; 0.121 | 0.047 [0.042, 0.047, 0.057]; 0.040 |
| Triton 3 mm | without removal | correlation with the superficial slab | no real pictures of this kind | 0.677 [0.677, 0.638, 0.692]; 0.699 | 0.404 [0.435, 0.394, 0.404]; 0.410 |
| Triton 3 mm | without removal | copy of wide superficial vessels / their contrast | no real pictures of this kind | 0.538 [0.532, 0.538, 0.539]; 0.513 | 0.358 [0.365, 0.357, 0.358]; 0.379 |
| Triton 6 mm | with removal of projections | correlation with the superficial slab | 0.241 (0.187 to 0.287), 36 | 0.441 [0.464, 0.434, 0.441]; 0.458 | 0.105 [0.105, 0.099, 0.107]; 0.061 |
| Triton 6 mm | with removal of projections | copy of wide superficial vessels / their contrast | -0.048 (-0.174 to 0.048), 36 | 0.247 [0.247, 0.250, 0.224]; 0.226 | 0.010 [0.005, 0.027, 0.010]; -0.001 |
| Triton 6 mm | without removal | correlation with the superficial slab | no real pictures of this kind | 0.808 [0.816, 0.808, 0.785]; 0.790 | 0.505 [0.528, 0.504, 0.505]; 0.531 |
| Triton 6 mm | without removal | copy of wide superficial vessels / their contrast | no real pictures of this kind | 0.975 [0.987, 0.975, 0.919]; 0.946 | 0.431 [0.428, 0.432, 0.431]; 0.405 |
| PLEX Elite 3 mm | with removal of projections | correlation with the superficial slab | -0.017 (-0.022 to -0.012), 109 | 0.066 [0.066, 0.061, 0.076]; 0.058 | 0.041 [0.054, 0.038, 0.041]; -0.013 |
| PLEX Elite 3 mm | with removal of projections | copy of wide superficial vessels / their contrast | -0.018 (-0.032 to -0.001), 109 | 0.007 [0.007, 0.012, 0.003]; 0.011 | -0.044 [-0.054, -0.044, -0.033]; -0.054 |
| PLEX Elite 3 mm | without removal | correlation with the superficial slab | no real pictures of this kind | 0.526 [0.526, 0.487, 0.533]; 0.528 | 0.329 [0.369, 0.329, 0.324]; 0.294 |
| PLEX Elite 3 mm | without removal | copy of wide superficial vessels / their contrast | no real pictures of this kind | 0.522 [0.522, 0.559, 0.517]; 0.483 | 0.260 [0.263, 0.251, 0.260]; 0.257 |
| PLEX Elite 6 mm | with removal of projections | correlation with the superficial slab | 0.009 (-0.003 to 0.026), 95 | 0.001 [0.001, 0.001, -0.000]; -0.005 | -0.028 [-0.029, -0.028, -0.017]; -0.065 |
| PLEX Elite 6 mm | with removal of projections | copy of wide superficial vessels / their contrast | 0.089 (0.062 to 0.122), 95 | -0.009 [-0.009, -0.002, -0.017]; -0.013 | -0.207 [-0.207, -0.207, -0.180]; -0.191 |
| PLEX Elite 6 mm | without removal | correlation with the superficial slab | no real pictures of this kind | 0.476 [0.479, 0.476, 0.451]; 0.469 | 0.301 [0.310, 0.301, 0.301]; 0.265 |
| PLEX Elite 6 mm | without removal | copy of wide superficial vessels / their contrast | no real pictures of this kind | 0.812 [0.812, 0.829, 0.784]; 0.731 | 0.266 [0.266, 0.272, 0.265]; 0.251 |


- With the device's removal the copy of wide superficial vessels in the deep slab is about zero in real pictures
  and scatters to both signs (AngioVue 3 mm -0.05, quartiles -0.12 to +0.08; Triton 3 mm -0.01; Triton 6 mm
  -0.05; PLEX 3 mm -0.02; PLEX 6 mm +0.09). Both prototypes are near at 3 mm (thin volume 0.01, 0.12, 0.01;
  export 0.02, 0.05, -0.04 on AngioVue, Triton, PLEX). At 6 mm the thin volume leaves a bright copy on Triton
  (0.25 against -0.05) and the export prototype a dark trace on PLEX (-0.21 against +0.09); their residual shares
  were fitted at 3 mm.
- Without removal (AngioVue HD 6 mm, Edmond controls): real copy 0.48 of the vessel's contrast and correlation
  0.32. Thin volume 0.66 and 0.62: the copy is near (+1.3 SD), the correlation twice the real one (+2.3 SD).
  Export 0.29 and 0.35: the copy is weak but near (-1.4 SD), the correlation right. Sign and size of the copy are
  right in both; the thin volume's deep slab is too much a copy of the superficial one.
- Correlation with removal: real 0.15 (AngioVue), 0.27 and 0.24 (Triton), about 0 (PLEX). Thin volume 0.09, 0.28
  and 0.44, 0.07 and 0.00; export 0.10, 0.13 and 0.11, 0.04 and -0.03. The thin volume has the Triton value at
  3 mm although its deep Triton slab is nearly empty (density 0.02 against 0.40): what correlates there is
  background, not vessels.
- The real slabs of one scan are not on one display scale (section 4.5), so these numbers compare exports as
  they are.


### 3.3 What the slab rule does (Triton and PLEX Elite, 3 mm)

The thin-volume prototype puts the intermediate bed into the superficial slab of Triton and PLEX Elite and the
deep bed alone into the deep slab; the export prototype cuts every device as AngioVue (superficial: nerve-fibre
and superficial beds; deep: intermediate and deep beds). I rendered each with the other's rule (designs'
networks, seed 2001, one noise seed; `slabrule_*.json`). Median grey and vessel density, ranges over the three
designs:

| device, slab | real | thin volume, its own rule | thin volume, AngioVue's rule | export, its own rule | export, the other rule |
|---|---|---|---|---|---|
| Triton, superficial | 63; 0.34 | 38 to 44; 0.21 to 0.26 | 28 to 30; 0.18 to 0.21 | 72 to 76; 0.46 to 0.48 | 105 to 107; 0.63 |
| Triton, deep | 68; 0.40 | 17 to 19; 0.01 to 0.03 | 30 to 33; 0.05 to 0.09 | 70 to 74; 0.43 to 0.47 | 48 to 50; 0.22 to 0.25 |
| PLEX Elite, superficial | 43; 0.28 | 26 to 27; 0.16 to 0.19 | 20 to 21; 0.15 to 0.17 | 70 to 76; 0.52 to 0.54 | 105 to 106; 0.69 to 0.70 |
| PLEX Elite, deep | 19; 0.07 | 18 to 19; 0.01 to 0.03 | 23 to 24; 0.04 to 0.07 | 66 to 74; 0.50 to 0.54 | 20 to 21; 0.26 to 0.29 |

- The slab rule moves a slab by as much as the instrument does (the export superficial slab gains 30 grey levels
  with the intermediate bed), so which beds a device's slab holds cannot be read off the pictures before the
  brightness of a capillary is settled: with bright capillaries the real Triton and PLEX superficial slabs look
  like two beds, with dim ones like three and more.
- The real PLEX deep export is nearly empty by the fixed rule (density 0.07, median 19) and the real Triton deep
  export is full (0.40, 68). No rule of either prototype gives both; this is again a matter of how each device
  shows its deep slab (section 4.5).

## 4. The darkness (item 8)

Both designers report dim renderings and point at the stand-in's capillaries. I rendered the three designs'
networks as they are, with capillary lumens times 1.2, 1.35 and 1.5, and with every capillary 5, 6, 7 or 8 um
wide, in both prototypes, and measured everything with the code of section 1 (`work/tables/darkness.md` has every
row; chart: `sheets/chart_lumen_series.png`).

### 4.1 What is dark and what is not

Median grey level of the superficial slab, nominal acquisition:

| device (real set) | real: median (quartiles) | thin volume: stand-in | thin volume: mesh / units / growth | export: stand-in | export: mesh / units / growth |
|---|---|---|---|---|---|
| AngioVue 3 mm (ROSE-1) | 46 (42 to 48) | 28 | 27 / 27 / 24 | 68 | 78 / 74 / 76 |
| AngioVue 3 mm, cut-outs (Edinburgh) | 64 (42 to 67) | 28 | 26 / 26 / 22 | 71 | 77 / 70 / 71 |
| Triton 3 mm (OCTAGON) | 63 (60 to 65) | 46 | 42 / 44 / 38 | 66 | 76 / 72 / 73 |
| PLEX Elite 3 mm (AROMA) | 43 (39 to 45) | 28 | 27 / 27 / 26 | 64 | 76 / 70 / 71 |
| AngioVue HD 6 mm (Edmond) | 45 (42 to 49) | 32 | 35 / 33 / 35 | 71 | 92 / 86 / 95 |
| Triton 6 mm (OCTAGON) | 65 (62 to 68) | 49 | 47 / 46 / 45 | 72 | 89 / 83 / 91 |
| PLEX Elite 6 mm (AROMA) | 79 (74 to 82) | 46 | 46 / 46 / 46 | 68 | 78 / 74 / 80 |

- Only the thin-volume prototype is too dark in the superficial slab. At 3 mm: by 27 to 41 % on the stand-in, by
  30 to 48 % on the designs' networks (and by 60 % against the Edinburgh regions). At 6 mm on the designs'
  networks: by 22 to 27 % on AngioVue HD (near by the spread of the real pictures), 28 to 31 % on Triton, 42 % on
  PLEX Elite.
- The export prototype is too bright there. At 3 mm: by 5 to 50 % on the stand-in, 14 to 77 % on the designs'
  networks (11 % against the Edinburgh regions). At 6 mm on the designs' networks: twice the real median on
  AngioVue HD (86 to 95 against 45), 28 to 40 % on Triton, and right on PLEX Elite (74 to 80 against 79). What its designer calls dim are the brightest structures of deep slabs
  (99th percentile of the deep AngioVue slab: real 203, stand-in 170, designs 181 to 190; Triton: 215, 176, 192
  to 208). Section 4.5 shows that a display factor, not the network, is the larger part of that.
- So the two prototypes do not share a darkness. One network set, one too dark and one too bright: the network
  cannot be the common cause.

### 4.2 Is it the stand-in's capillaries? No

The designs' capillaries are wider than the stand-in's (medians 6.5, 6.1, 6.8 um against 5.6 um) and no sparser
(20 to 23 mm/mm2 in the superficial slab against 25), yet the thin-volume prototype renders them as dark as the
stand-in (24 to 27 against 27 on AngioVue, 38 to 44 against 46 on Triton). Two things cancel: wider lumens are
brighter, but the designs carry speeds, and the prototype's flow response dims slow capillaries; the stand-in has
no speeds and is drawn saturated.

Thin-volume prototype, AngioVue 3 mm, ranges over the three designs (seed 2001; real ROSE-1 in the head):

| capillaries | superficial: median grey (46) | density (0.314) | skeleton, mm/mm2 (13.8) | both complexes: median grey (67) | density (0.488) |
|---|---|---|---|---|---|
| as built, their speeds | 24 to 27 | 0.19 to 0.23 | 7.5 to 8.8 | 64 to 68 | 0.50 to 0.56 |
| as built, speeds times 5 | 30 to 33 | 0.24 to 0.26 | 9.1 to 9.5 | 71 to 75 | 0.60 to 0.63 |
| as built, no speeds (all saturated) | 31 to 37 | 0.25 to 0.26 | 9.3 to 10.2 | 74 to 77 | 0.62 to 0.66 |
| times 1.2, saturated | 38 to 44 | 0.29 to 0.33 | 11.9 to 14.1 | 82 to 86 | 0.71 to 0.74 |
| times 1.35, saturated | 43 to 50 | 0.34 to 0.38 | 14.7 to 17.4 | 89 to 93 | 0.76 to 0.79 |
| times 1.5, saturated | 48 to 56 | 0.38 to 0.44 | 17.0 to 20.6 | 96 to 101 | 0.80 to 0.82 |
| every capillary 6 um, saturated | 31 to 34 | 0.23 to 0.24 | 8.4 to 8.7 | 69 to 74 | 0.57 to 0.63 |
| every capillary 8 um, saturated | 40 to 44 | 0.29 to 0.30 | 11.7 to 12.8 | 82 to 86 | 0.73 to 0.75 |
| stand-in as it is (5.6 um, no speeds) | 27 | 0.18 | 6.5 | 66 | 0.50 |
| stand-in times 1.35 | 37 | 0.24 | 9.2 | 82 | 0.73 |
| stand-in times 1.5 | 42 | 0.29 | 12.5 | 90 | 0.79 |

- The thin-volume designer's own experiment is reproduced to the grey level (stand-in times 1.35: 27 to 37).
- The designs' slow speeds cost 5 to 10 grey levels. With the speeds that adaptive optics measures in human
  capillaries (1.2 to 1.5 mm/s; the designs: 0.18 to 0.31 mm/s) or with none, the designs render at 30 to 37:
  3 to 10 grey levels above the stand-in, where 19 are missing.
- To reach the superficial slab of ROSE-1 this prototype needs saturated capillaries of 8 to 9 um. That is the
  upper edge of the lumens of histology (6.9 to 8.3 um) and well above the red-cell column that adaptive optics
  sees (4.3 to 5.8 um). And it is the wrong medicine for the slab of both complexes, which is right as built and
  becomes 25 to 40 % too bright and half again too dense with wider capillaries. No single lumen fits this
  prototype to both slabs of the same scans.
- Triton and PLEX Elite 3 mm (same prototype, seed 2001; real medians 63 and 43): as built with speeds 38 to 44
  and 26 to 27; without speeds 53 to 56 and 30 to 31; every capillary 8 um without speeds 66 to 70 and 35 to 37.
  On Triton, whose preset has an axial gate of 8 um and a shorter time between scans (3.7 ms), the darkness is
  mostly the speeds: without them the designs are within 16 % of the real median and at the real density (0.31
  to 0.32 against 0.335). On PLEX Elite the slab stays 15 to 30 % low at any lumen.

Export prototype, AngioVue 3 mm superficial (real ROSE-1: ridges 0.556 V, median grey 0.235 V, density 0.314,
skeleton 13.8 mm/mm2):

| capillaries | ridges / V (mesh, units, growth) | median grey / V | density | skeleton, mm/mm2 |
|---|---|---|---|---|
| as built (6.5, 6.1, 6.8 um) | 0.70, 0.74, 0.68 | 0.39 to 0.41 | 0.54 to 0.56 | 23.6 to 26.5 |
| every capillary 5 um | 0.61, 0.66, 0.60 | 0.36 to 0.37 | 0.51 to 0.53 | 20.6 to 23.0 |
| every capillary 6 um | 0.65, 0.71, 0.65 | 0.39 to 0.40 | 0.55 to 0.57 | 21.4 to 24.1 |
| every capillary 8 um | 0.72, 0.78, 0.73 | 0.45 | 0.61 to 0.63 | 21.5 to 24.7 |
| times 1.5 | 0.78, 0.82, 0.78 | 0.48 to 0.49 | 0.63 to 0.66 | 21.1 to 24.7 |
| as built, flow response switched on | 0.64, 0.70, 0.62 | 0.30 to 0.35 | 0.46 to 0.50 | 18.9 to 20.4 |
| flow response on, speeds times 5 | 0.66, 0.73, 0.66 | 0.38 to 0.40 | 0.54 to 0.56 | 20.9 to 23.1 |
| flow response on, every capillary 5 um | 0.55, 0.61, 0.56 | 0.27 to 0.30 | 0.41 to 0.45 | 16.1 to 18.1 |

Wider capillaries move every number of this prototype further from ROSE-1. It lacks what the other has too much
of: at nominal it does not read speeds, draws a capillary without flow at full brightness (section 6), and shows
every capillary of the slab within a narrow range of brightness (dimmest tenth of ridges 0.57 to 0.59 V against
0.41 real). With its alternative flow response switched on and the designs' slow speeds, the dim tail appears
(0.43 to 0.49) and median and density come a third of the way down; with the published speeds the gain is gone.

### 4.3 Which lumen, which B, which beam (and which gate)

The brightness of a capillary against a wide vessel is set by four numbers in these models: lumen, the constant
B of Su's overlap law, the beam, and in the thin-volume prototype the axial gate. Bench facts: Su's chip gives B
0.32 at a sampling step of 11.5 um (0.47 and 0.63 only at 17.4 and 23.0 um; an AngioVue 3 mm scan has 9.9 um);
Mo found a widening of +5.7 um (two standard errors 0.4 um) over lumens of mean 14.2 um, and no dependence on the
lumen. Real fact: capillary ridges of the superficial slab at 0.556 V (ROSE-1) and about 0.64 V on the same scale
(Edinburgh regions; section 4.4).

A lone noise-free capillary of 6 um reads 0.52 of the plateau in the export prototype and 0.23 in the thin-volume
prototype (AngioVue 3 mm; all presets in section 5.7). A ridge in the mesh of a rendered eye reads about 0.1 V
more than a lone capillary of its lumen (overlap of beds in a maximum projection, neighbours, speckle, the
choice of ridge pixels), so a real ridge brightness must be compared with renderings of a network, not with a
phantom.

Picture-plane law (the export prototype's; my grid of 20 pairs on phantoms, seven pairs in the rendered eye):

| beam FWHM | B | Mo's widening over Mo's lumens (5.7) | slope, um per um (none) | ridges in the eye at 5 / 6 / 7 / 8 um, V |
|---|---|---|---|---|
| 8.6 um | 0.20 | about 8 | -0.09 | 0.69 / 0.72 / 0.75 / 0.78 |
| 8.6 um | 0.32 (nominal) | 6.3 | -0.15 | 0.61 / 0.65 / 0.69 / 0.72 |
| 8.6 um | 0.47 | 4.8 | -0.21 | 0.53 / 0.57 / 0.62 / 0.65 |
| 8.6 um | 0.63 | 3.8 | -0.26 | 0.49 / 0.52 / 0.56 / 0.60 |
| 11.8 um | 0.32 | 8.2 | -0.15 | 0.59 / 0.64 / 0.68 / 0.72 (beam 12 um) |
| 11.8 um | 0.63 | 5.1 | -0.28 | 0.45 / 0.50 / 0.54 / 0.57 (beam 12 um) |
| 15 um | 0.32 | 10.5 | -0.15 | 0.59 / 0.63 / 0.66 / 0.70 |
| 15 um | 0.63 | 6.6 | -0.31 | 0.45 / 0.47 / 0.51 / 0.56 |

- Mo's mean fixes a line: beam 8.6 um with B about 0.38, 11.8 um with about 0.55, 15 um with about 0.75. Su's B
  allows only the short end of it.
- On that end (beam 8.6 um, B 0.32 to 0.38) the real ridge brightness stands for a lumen of about 4.5 um (ROSE-1)
  to 6.5 um (Edinburgh). With a beam of 11.8 um and B 0.55 it would be 6.6 um and about 9 um; with 15 um more
  than 8 um. Jointly consistent in this law: beam 8.6 to about 12 um, B 0.32 to 0.55, lumen 4.5 to 6.6 um. The
  export prototype's nominal pair lies inside; its excess against ROSE-1 is worth 1 to 2 um of lumen.
- No pair gives a widening that is independent of the lumen. A vessel thinner than the resolution is drawn about
  15 um wide whatever its lumen, so capillaries are widened by 9 to 11 um and arterioles by 5 to 6 um.

Volume law (the thin-volume prototype's; my grid of nine sets on phantoms, four in the rendered eye):

| axial gate | B | lone 6 um capillary / plateau | Mo's widening over Mo's lumens | lumen at which the rendered superficial slab has the median of ROSE-1 |
|---|---|---|---|---|
| 18 um (nominal) | 0.26 (nominal) | 0.23 | 5.0 | 8 to 8.5 um |
| 18 um | 0.15 | 0.33 | 5.8 | not rendered (about 6 um by the phantom) |
| 10 um | 0.26 | 0.35 | 5.3 | 6 um |
| 5 um | 0.26 | 0.49 | 6.0 | under 5 um |
| 5 um | 0.47 | 0.38 | 4.5 | 6 um |

- Mo's mean does not choose between these (all within 1.2 um of 5.7; only a beam of 15 um, 9.5 um, is out). The
  capillary brightness does: with the nominal gate of 18 um and B 0.26, real brightness needs capillaries of 8 um
  and more; a gate of 10 um, or B 0.15, brings that to 6 um.
- In every set the slab of both complexes is a quarter to a half too bright when the superficial slab is right.

### 4.4 The real target is a range: two AngioVue 3 mm sets

The same cut-outs of 91 x 91 px, the same rule:

| superficial cut-outs | ROSE-1 (183 from 39 scans) | Edinburgh regions (55) | ROSE-1, slab of both complexes (183) | thin volume, designs | export, designs |
|---|---|---|---|---|---|
| median grey | 45 | 64 | 66 | 26 | 71 |
| median grey / V | 0.235 | 0.323 | 0.318 | 0.155 | 0.368 |
| capillary ridges / V | 0.593 | 0.681 | 0.663 | 0.43 | 0.73 |
| dimmest tenth of ridges / V | 0.424 | 0.516 | 0.503 | 0.27 | 0.59 |
| gap beside a ridge / V | 0.137 | 0.177 | 0.191 | 0.074 | 0.160 |
| vessel density, fixed rule | 0.320 | 0.472 | 0.453 | 0.20 | 0.53 |
| skeleton length, mm/mm2 | 13.8 | 22.3 | 21.3 | 8.4 | 24.9 |
| distance to the nearest vessel, um | 20.3 | 14.5 | 15.4 | 37.8 | 15.0 |
| autocorrelation at 1 px along rows | 0.715 | 0.661 | 0.657 | 0.813 | 0.741 |
| beading of ridges, CV | 0.176 | 0.166 | 0.169 | 0.174 | 0.119 |

- The two real sets differ by a factor of 1.6 in skeleton length and by 0.09 V in the brightness of capillaries.
  On every row the Edinburgh regions, which are called superficial and show the wide superficial vessels, have
  the numbers of ROSE-1's slab of both complexes. I cannot tell from the pictures which slab rule or software
  either set used; the look sheet (restricted folder) shows a full bright mesh in the Edinburgh regions and
  thinner meshes with darker gaps in ROSE-1.
- Anatomy puts 21 to 27 mm of capillary per mm2 in each plexus (research table of this project); the designs have
  20 to 23 mm/mm2 in the superficial slab. ROSE-1 shows 13.8 mm/mm2 by my rule, the Edinburgh regions 22.3.
  A real instrument shows between six tenths and all of the length; the export prototype shows all of it (24 to
  26), the thin-volume prototype a third (7.5 to 8.8).
- Inside each real set the pictures with more skeleton are the pictures with brighter capillaries (rank
  correlation +0.94 in ROSE-1, +0.92 in OCTAGON, +0.92 in AROMA). Length by a fixed rule measures how far the
  capillaries stand above the threshold.
- Neither prototype has an acquisition setting that moves capillaries against wide vessels. A weaker signal (-0.2
  to -0.6 log units) lowers background and plateau and leaves ridges where they were (export 0.677, 0.677, 0.675
  V; thin volume 0.37 to 0.45 V); 10 um of defocus widens ridges by 3 um and fills gaps.

### 4.5 The three slabs of a scan are not on one display scale, and the combined slab is no plain maximum

Measured on the 39 ROSE-1 scans (`slab_union.py`, `slab_transfer.py`; numbers only):

- Where the superficial slab is clearly the brighter of the two, the combined picture equals it (grey 50, 90, 130,
  170 become 51, 93, 139, 183). Where the deep slab is the brighter, the combined picture is darker than it (50,
  90, 130, 170 become 39, 71, 105, 142). The deep export is shown about 1.25 times brighter than the same
  structures in the combined export.
- 9.2 % of the pixels are in the fixed-rule mask of a single slab but not in the mask of the combined slab; 1.3 %
  the other way.
- In both prototypes the combined picture is 1.03 to 1.04 times the maximum of the two single pictures. In the
  thin-volume prototype 12 to 15 % of the pixels are in the combined mask and in neither single mask (it applies
  removal to the deep slab only and keeps full replicas in the combined slab); in the export prototype 3 to 4 %.

Two consequences. First, a real deep slab read against the superficial plateau is inflated by about 1.25: its
capillaries at 0.667 V are about 0.53 V on the common scale, like the superficial 0.556 V. The dim deep slabs of
both designers (export: brightest structures 170 against 203 on the stand-in; thin volume: ridges 0.44 to 0.49
against 0.667) are in good part this factor, which neither preset has. That miss is the instrument's. Second,
neither prototype can have the superficial slab and the slab of both complexes right at once: where the single
slabs fit, the combined slab is a quarter to a half too bright and too dense, in every variant of lumen, B, beam,
gate and flow that I rendered.

### 4.6 Verdict on the darkness

- The stand-in is not the cause. The designs' networks render as dark as the stand-in in the thin-volume
  prototype and brighter than real in the export prototype.
- In the thin-volume prototype the darkness is the instrument's: a capillary fills a third of its 18 um axial
  gate and reads 0.23 of the plateau at 6 um where the export prototype reads 0.52 and real ridges need about
  0.45. The instrument has to change (gate about 10 um, or B about 0.15, with 6 um capillaries), or the network
  has to supply saturated capillaries of 8 um and more, which anatomy does not support and which breaks the
  combined slab.
- The network's share is its speeds, not its lumens: capillaries four to seven times slower than adaptive optics
  measures cost the thin-volume prototype 5 to 10 grey levels, and would cost the export prototype as much if
  its flow response were switched on.
- In the export prototype nothing is dark in the superficial slab. Against ROSE-1 it is too bright and too
  dense; against the Edinburgh regions it is near. Its instrument law (beam 8.6 um, B 0.32) agrees with Su, with
  Mo's mean and with real ridge brightness for lumens of 4.5 to 6.5 um; what it lacks is any loss of capillaries.
- For both: the display scale of each slab and the way slabs combine have to be measured on real scans and built
  into the instrument before any slab but the superficial one can be judged.

## 5. Bench: published numbers against my own phantoms (item 9)

### 5.1 The phantoms

Straight vessels of known lumen through an empty field, in the exchange format, rendered by each prototype with
its own preset (`bench.py`; a wide vessel of 64 um in every field gives the plateau). Su's chip in the thin-volume
prototype uses its own rectangular channels (17 um deep, one material), in the export prototype round lumens,
because it has no depth. Pictures are read by mean profiles across a vessel: width at half height, width between
the steepest points of the profile (Mo's rule), peak above the surroundings over the plateau, and the value my
ridge measure reads. "Noisy" is the prototype's nominal acquisition without eye motion. Mo's own reading (an
export enlarged about eight times, pieces of about 100 um) is done as a variant of its own.

Mo's 273 segments had lumens of 3.6 to 38.7 um with a mean of 14.2 um (SD 6.3 um). A model whose widening
depends on the lumen has to be averaged over lumens like these before it is compared with +5.7 um; the column
"mean over lumens like Mo's" does that (gamma distribution with that mean and SD), and "slope" is the regression
of the widening on the lumen under the same weights. With 273 segments and an SD of 3.2 um a slope beyond about
0.06 um per um would have shown in Mo's data.

### 5.2 Mo 2016: width between the steepest points minus the lumen (AngioVue 3 mm preset)

| prototype | picture and reading | mean over lumens like Mo's (um) | slope (um per um of lumen) | at 3.6 um | at 14.2 um | at 38.7 um | SD (um) | smallest piece (um) |
|---|---|---|---|---|---|---|---|---|
| published | 273 segments in 15 eyes, enlarged export, pieces of about 100 um | 5.7 | none found (under about 0.06 would pass) | | | | 3.2 | 11 |
| thin volume | clean picture | 6.19 | -0.228 | 10.9 | 5.3 | 5.3 | 1.63 | 14.5 |
| thin volume | clean linear | 4.95 | -0.107 | 9.2 | 4.3 | 5.3 | 1.01 | 12.8 |
| thin volume | clean picture enlarged as mo read it | 5.72 | -0.199 | 10.4 | 5.1 | 5.3 | 1.50 | 14.0 |
| thin volume | clean picture without the smoothing of the export | 4.95 | -0.105 | 8.7 | 4.3 | 5.3 | 0.99 | 12.2 |
| thin volume | clean picture without the smoothing enlarged as mo read it | 4.64 | -0.093 | 8.7 | 3.8 | 5.3 | 1.05 | 12.2 |
| thin volume | noisy pieces of 100um | 5.71 | -0.525 | 21.1 | 4.4 | 2.3 | 5.49 | 6.5 |
| thin volume | noisy pieces of 100um enlarged as mo read it | 5.10 | -0.502 | 20.3 | 3.7 | 2.1 | 5.42 | 10.0 |
| export | clean picture | 7.65 | -0.178 | 11.4 | 7.1 | 6.0 | 1.24 | 15.0 |
| export | clean linear | 7.59 | -0.186 | 11.4 | 7.1 | 6.0 | 1.28 | 15.0 |
| export | clean picture enlarged as mo read it | 7.23 | -0.147 | 11.2 | 6.6 | 6.0 | 1.07 | 14.8 |
| export | clean picture without the smoothing of the export | 6.96 | -0.105 | 10.2 | 6.3 | 6.3 | 0.83 | 13.8 |
| export | clean picture without the smoothing enlarged as mo read it | 6.67 | -0.075 | 9.7 | 6.1 | 6.3 | 0.74 | 13.2 |
| export | noisy pieces of 100um | 6.56 | -0.173 | 10.0 | 5.9 | 5.2 | 1.43 | 12.0 |
| export | noisy pieces of 100um enlarged as mo read it | 6.23 | -0.148 | 9.8 | 5.5 | 5.1 | 1.33 | 12.5 |

### 5.3 Su 2016: channels 8, 12, 24, 32 um wide against 64 um; plateau against sampling step

| prototype | variant | 8 um | 12 um | 24 um | 32 um | plateau at 17.4 um step | at 23.0 um step |
|---|---|---|---|---|---|---|---|
| published | chip, AngioVue | 0.768 | 0.837 | 0.934 | 0.945 | 0.892 | 0.838 |
| thin volume | nominal preset | 0.710 | 0.791 | 0.898 | 0.934 | 0.988 | 0.983 |
| thin volume | beam at rest during an A-scan (scan duty 0) | 0.713 | 0.865 | 0.953 | 0.980 | 1.028 | 0.985 |
| export | nominal preset | 0.614 | 0.721 | 0.875 | 0.924 | 0.969 | 0.935 |
| export | without the smoothing of the export | 0.709 | 0.809 | 0.917 | 0.948 | 0.983 | 0.963 |

### 5.4 Yao 2021 (PLEX Elite preset): Otsu width minus lumen, lumens 30 to 75 um

| prototype | sampling | picture | all (um) | below 45 um | 45 um and more | at half height (30 / 45 / 75 um) |
|---|---|---|---|---|---|---|
| published | 10 um | | 4.7 | 4.7 | 4.6 | |
| published | 18 um | | 4.2 | 6.1 | 2.7 | |
| thin volume | 10um | clean | 3.8 | 5.7 | 2.5 | 2.9 / 0.7 / -0.6 |
| thin volume | 10um | noisy | -1.0 | 0.4 | -1.9 | 0.4 / -1.6 / -2.5 |
| thin volume | 18um | clean | 8.1 | 10.9 | 6.2 | 9.2 / 3.0 / -2.4 |
| thin volume | 18um | noisy | 2.7 | 4.7 | 1.3 | 8.4 / 2.1 / -3.4 |
| export | 10um | clean | 7.9 | 8.0 | 7.9 | 6.2 / 5.5 / 5.3 |
| export | 10um | noisy | 7.7 | 7.7 | 7.7 | 6.1 / 5.3 / 5.3 |
| export | 18um | clean | 14.7 | 14.4 | 14.8 | 12.6 / 9.2 / 7.7 |
| export | 18um | noisy | 14.4 | 14.2 | 14.6 | 12.6 / 9.2 / 7.4 |

### 5.5 Gao 2016: background of a slab without vessels against signal strength S (relative to S = 1067)

| prototype | slab | mean at S = 767 / 917 / 992 / 1142 / 1217 | SD over mean at 917 / 1067 / 1217 | mean over plateau at 1067 |
|---|---|---|---|---|
| published | inner retina, raw decorrelation | 0.19 / 0.59 / 0.80 / 1.20 / 1.41 | 0.59 / 0.39 / 0.31 | 0.057 |
| thin volume | all, in the pit | 0.20 / 0.60 / 0.81 / 1.19 / 1.34 | 1.66 / 1.18 / 0.94 | 0.147 |
| thin volume | all, outside the pit | 0.22 / 0.64 / 0.83 / 1.16 / 1.30 | 1.20 / 0.90 / 0.74 | 0.230 |
| thin volume | retina, in the pit | 0.24 / 0.64 / 0.83 / 1.16 / 1.29 | 1.17 / 0.86 / 0.71 | 0.237 |
| thin volume | retina, outside the pit | 0.27 / 0.70 / 0.86 / 1.11 / 1.21 | 0.76 / 0.57 / 0.48 | 0.408 |
| export | all, in the pit | 0.19 / 0.59 / 0.80 / 1.20 / 1.41 | 0.70 / 0.70 / 0.70 | 0.107 |
| export | all, outside the pit | 0.19 / 0.59 / 0.80 / 1.20 / 1.41 | 0.64 / 0.64 / 0.64 | 0.115 |

### 5.6 Flow response: a straight vessel at several speeds, brightness over the same vessel without a speed

| prototype | setting | preset, lumen | 0 mm/s | 0.01 mm/s | 0.03 mm/s | 0.1 mm/s | 0.2 mm/s | 0.3 mm/s | 0.6 mm/s | 1 mm/s | 3 mm/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| thin volume | nominal | angiovue_3mm, 6 um | 0.00 | 0.08 | 0.21 | 0.56 | 0.81 | 0.92 | 0.99 | 1.00 | 1.00 |
| thin volume | nominal | angiovue_3mm, 30 um | 0.00 | 0.07 | 0.21 | 0.54 | 0.78 | 0.90 | 0.99 | 1.00 | 1.00 |
| thin volume | nominal | triton_3mm, 6 um | 0.00 | 0.06 | 0.16 | 0.45 | 0.70 | 0.85 | 0.98 | 1.00 | 1.00 |
| thin volume | nominal | triton_3mm, 30 um | 0.00 | 0.05 | 0.16 | 0.44 | 0.68 | 0.82 | 0.97 | 1.00 | 1.00 |
| thin volume | nominal | plex_3mm, 6 um | 0.00 | 0.05 | 0.15 | 0.43 | 0.68 | 0.83 | 0.97 | 1.00 | 1.00 |
| thin volume | nominal | plex_3mm, 30 um | 0.00 | 0.05 | 0.15 | 0.42 | 0.66 | 0.80 | 0.96 | 1.00 | 1.00 |
| export | nominal | angiovue_3mm, 6 um | 0.98 | 1.00 | 0.98 | 1.01 | 0.97 | 1.01 | 0.98 | 1.00 | 0.98 |
| export | nominal | angiovue_3mm, 30 um | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| export | nominal | triton_3mm, 6 um | 1.02 | 1.03 | 1.05 | 1.04 | 1.00 | 1.04 | 1.05 | 1.03 | 1.02 |
| export | nominal | triton_3mm, 30 um | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| export | nominal | plex_3mm, 6 um | 1.01 | 1.01 | 1.03 | 1.01 | 0.97 | 1.01 | 1.03 | 1.01 | 1.01 |
| export | nominal | plex_3mm, 30 um | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| export | with its alternative flow response switched on | angiovue_3mm, 6 um | 0.01 | 0.13 | 0.32 | 0.69 | 0.85 | 0.95 | 0.98 | 1.00 | 0.98 |
| export | with its alternative flow response switched on | angiovue_3mm, 30 um | 0.01 | 0.20 | 0.44 | 0.78 | 0.92 | 0.97 | 1.00 | 1.00 | 1.00 |
| export | with its alternative flow response switched on | triton_3mm, 6 um | 0.01 | 0.07 | 0.19 | 0.50 | 0.72 | 0.88 | 1.02 | 1.03 | 1.02 |
| export | with its alternative flow response switched on | triton_3mm, 30 um | 0.01 | 0.09 | 0.23 | 0.55 | 0.77 | 0.88 | 0.98 | 1.00 | 1.00 |
| export | with its alternative flow response switched on | plex_3mm, 6 um | 0.01 | 0.09 | 0.25 | 0.56 | 0.74 | 0.89 | 1.01 | 1.01 | 1.01 |
| export | with its alternative flow response switched on | plex_3mm, 30 um | 0.01 | 0.14 | 0.34 | 0.68 | 0.85 | 0.92 | 0.99 | 1.00 | 1.00 |

### 5.7 Brightness of a lone straight vessel against its lumen (noise-free, ridge reading over plateau)

| prototype | preset | bed | 4 | 5 | 5.6 | 6 | 6.5 | 7 | 8 | 9 | 10 | 12 | 15 | 20 | 30 | width at half height of 5 / 8 um |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| thin volume | angiovue_3mm | superficial bed, 62 um | 0.12 | 0.18 | 0.21 | 0.23 | 0.25 | 0.28 | 0.32 | 0.40 | 0.45 | 0.54 | 0.66 | 0.80 | 0.95 | 18.4 / 19.4 |
| thin volume | angiovue_3mm | intermediate bed, 115 um | 0.15 | 0.21 | 0.25 | 0.28 | 0.31 | 0.34 | 0.40 | 0.46 | 0.51 | 0.60 | 0.70 | 0.83 | 0.96 | 18.5 / 19.7 |
| thin volume | angiovue_3mm | deep bed, 157 um | 0.12 | 0.17 | 0.20 | 0.22 | 0.24 | 0.26 | 0.30 | 0.38 | 0.43 | 0.53 | 0.65 | 0.79 | 0.94 | 18.3 / 19.4 |
| thin volume | angiovue_6mm_hd | superficial bed, 62 um | 0.09 | 0.13 | 0.15 | 0.17 | 0.19 | 0.21 | 0.24 | 0.27 | 0.30 | 0.41 | 0.52 | 0.66 | 0.84 | 24.1 / 25.0 |
| thin volume | triton_3mm | superficial bed, 62 um | 0.09 | 0.15 | 0.18 | 0.20 | 0.22 | 0.25 | 0.29 | 0.36 | 0.41 | 0.50 | 0.63 | 0.79 | 0.93 | 18.7 / 19.9 |
| thin volume | triton_3mm | intermediate bed, 115 um | 0.10 | 0.16 | 0.19 | 0.22 | 0.25 | 0.28 | 0.34 | 0.41 | 0.47 | 0.57 | 0.68 | 0.82 | 0.95 | 18.9 / 20.3 |
| thin volume | triton_3mm | deep bed, 157 um | 0.07 | 0.12 | 0.15 | 0.17 | 0.19 | 0.21 | 0.25 | 0.31 | 0.36 | 0.45 | 0.59 | 0.75 | 0.92 | 18.4 / 19.6 |
| thin volume | triton_6mm | superficial bed, 62 um | 0.05 | 0.09 | 0.11 | 0.12 | 0.14 | 0.16 | 0.19 | 0.22 | 0.25 | 0.33 | 0.43 | 0.56 | 0.75 | 28.3 / 29.9 |
| thin volume | plex_3mm | superficial bed, 62 um | 0.16 | 0.24 | 0.29 | 0.32 | 0.35 | 0.38 | 0.44 | 0.50 | 0.55 | 0.65 | 0.77 | 0.92 | 1.05 | 20.8 / 21.5 |
| thin volume | plex_3mm | intermediate bed, 115 um | 0.16 | 0.24 | 0.28 | 0.32 | 0.36 | 0.40 | 0.47 | 0.55 | 0.62 | 0.72 | 0.83 | 0.96 | 1.07 | 20.9 / 21.7 |
| thin volume | plex_3mm | deep bed, 157 um | 0.14 | 0.20 | 0.25 | 0.27 | 0.30 | 0.33 | 0.39 | 0.45 | 0.50 | 0.60 | 0.73 | 0.88 | 1.03 | 20.6 / 21.3 |
| thin volume | plex_6mm | superficial bed, 62 um | 0.17 | 0.25 | 0.31 | 0.34 | 0.38 | 0.42 | 0.48 | 0.53 | 0.58 | 0.67 | 0.79 | 0.92 | 1.02 | 18.4 / 19.3 |
| export | angiovue_3mm | superficial bed, 62 um | 0.41 | 0.48 | 0.49 | 0.52 | 0.55 | 0.58 | 0.61 | 0.65 | 0.68 | 0.74 | 0.81 | 0.89 | 0.97 | 18.4 / 19.7 |
| export | angiovue_6mm_hd | superficial bed, 62 um | 0.31 | 0.37 | 0.39 | 0.41 | 0.42 | 0.43 | 0.48 | 0.51 | 0.55 | 0.59 | 0.68 | 0.77 | 0.89 | 24.6 / 25.5 |
| export | triton_3mm | superficial bed, 62 um | 0.28 | 0.34 | 0.37 | 0.38 | 0.41 | 0.43 | 0.48 | 0.53 | 0.56 | 0.63 | 0.72 | 0.83 | 0.95 | 19.0 / 19.6 |
| export | triton_6mm | superficial bed, 62 um | 0.18 | 0.21 | 0.23 | 0.24 | 0.26 | 0.28 | 0.31 | 0.33 | 0.36 | 0.41 | 0.47 | 0.58 | 0.75 | 34.1 / 33.4 |
| export | plex_3mm | superficial bed, 62 um | 0.34 | 0.42 | 0.44 | 0.46 | 0.49 | 0.51 | 0.55 | 0.59 | 0.62 | 0.68 | 0.75 | 0.85 | 0.95 | 19.5 / 20.8 |
| export | plex_6mm | superficial bed, 62 um | 0.35 | 0.42 | 0.46 | 0.47 | 0.51 | 0.54 | 0.57 | 0.60 | 0.64 | 0.70 | 0.77 | 0.86 | 0.96 | 18.9 / 20.4 |

### 5.8 Grid of the overlap constant B, the beam and the axial gate (AngioVue 3 mm preset otherwise unchanged)

| prototype | beam FWHM (um) | axial gate (um) | B | lone capillary of 5 / 6 / 7 / 8 um over plateau | noisy pieces read as Mo: mean widening over Mo's lumens | slope | at 3.6 um | at 14.2 um | smallest piece |
|---|---|---|---|---|---|---|---|---|---|
| thin volume | 8.6 | 18 | 0.26 | 0.18 / 0.23 / 0.27 / 0.32 | 4.99 | -0.467 | 18.0 | 3.4 | 10.0 |
| thin volume | 8.6 | 18 | 0.15 | 0.26 / 0.33 / 0.38 / 0.42 | 5.80 | -0.281 | 18.3 | 4.9 | 10.5 |
| thin volume | 8.6 | 18 | 0.47 | 0.11 / 0.15 / 0.18 / 0.21 | 5.05 | -0.767 | 18.5 | 2.2 | 9.5 |
| thin volume | 15 | 18 | 0.26 | 0.16 / 0.21 / 0.25 / 0.29 | 9.49 | -0.542 | 18.5 | 8.1 | 9.5 |
| thin volume | 8.6 | 10 | 0.26 | 0.28 / 0.35 / 0.41 / 0.45 | 5.32 | -0.324 | 17.8 | 4.4 | 10.5 |
| thin volume | 8.6 | 10 | 0.47 | 0.19 / 0.25 / 0.29 / 0.34 | 4.32 | -0.514 | 18.2 | 2.9 | 10.0 |
| thin volume | 8.6 | 5 | 0.26 | 0.41 / 0.49 / 0.55 / 0.60 | 5.98 | -0.285 | 14.4 | 5.1 | 12.0 |
| thin volume | 8.6 | 5 | 0.47 | 0.30 / 0.38 / 0.45 / 0.50 | 4.45 | -0.403 | 17.7 | 3.4 | 11.5 |
| thin volume | 8.6 | 5 | 0.75 | 0.23 / 0.30 / 0.36 / 0.42 | 3.49 | -0.523 | 18.4 | 2.2 | 10.5 |
| export | 8.6 | none | 0.15 | 0.62 / 0.66 / 0.69 / 0.73 | 9.19 | -0.065 | 11.0 | 8.7 | 13.5 |
| export | 8.6 | none | 0.26 | 0.52 / 0.57 / 0.60 / 0.64 | 7.06 | -0.119 | 10.0 | 6.4 | 12.5 |
| export | 8.6 | none | 0.32 | 0.48 / 0.53 / 0.56 / 0.61 | 6.30 | -0.145 | 9.6 | 5.6 | 12.5 |
| export | 8.6 | none | 0.47 | 0.41 / 0.46 / 0.49 / 0.54 | 4.84 | -0.206 | 9.0 | 4.0 | 11.5 |
| export | 8.6 | none | 0.63 | 0.35 / 0.40 / 0.44 / 0.49 | 3.83 | -0.257 | 8.7 | 3.0 | 11.0 |
| export | 11.8 | none | 0.15 | 0.63 / 0.67 / 0.70 / 0.74 | 12.09 | -0.053 | 13.4 | 11.7 | 15.0 |
| export | 11.8 | none | 0.26 | 0.52 / 0.56 / 0.60 / 0.64 | 9.26 | -0.117 | 11.6 | 8.6 | 13.5 |
| export | 11.8 | none | 0.32 | 0.48 / 0.52 / 0.56 / 0.61 | 8.21 | -0.149 | 11.2 | 7.5 | 13.5 |
| export | 11.8 | none | 0.47 | 0.39 / 0.44 / 0.48 / 0.53 | 6.38 | -0.220 | 10.3 | 5.7 | 12.5 |
| export | 11.8 | none | 0.63 | 0.33 / 0.38 / 0.41 / 0.47 | 5.08 | -0.280 | 10.1 | 4.4 | 11.5 |
| export | 15 | none | 0.15 | 0.62 / 0.67 / 0.70 / 0.74 | 15.23 | -0.046 | 15.8 | 14.9 | 16.5 |
| export | 15 | none | 0.26 | 0.50 / 0.55 / 0.59 / 0.63 | 11.77 | -0.113 | 13.7 | 11.3 | 15.0 |
| export | 15 | none | 0.32 | 0.46 / 0.50 / 0.54 / 0.59 | 10.49 | -0.149 | 13.1 | 9.9 | 14.5 |
| export | 15 | none | 0.47 | 0.37 / 0.42 / 0.45 / 0.50 | 8.21 | -0.232 | 12.1 | 7.6 | 13.0 |
| export | 15 | none | 0.63 | 0.31 / 0.35 / 0.39 / 0.44 | 6.62 | -0.310 | 13.1 | 6.0 | 12.0 |
| export | 20 | none | 0.15 | 0.60 / 0.64 / 0.67 / 0.72 | 20.50 | -0.025 | 19.8 | 20.3 | 19.5 |
| export | 20 | none | 0.26 | 0.47 / 0.52 / 0.55 / 0.60 | 15.90 | -0.111 | 16.9 | 15.6 | 17.0 |
| export | 20 | none | 0.32 | 0.42 / 0.47 / 0.50 / 0.55 | 14.27 | -0.154 | 16.1 | 14.0 | 15.0 |
| export | 20 | none | 0.47 | 0.33 / 0.38 / 0.41 / 0.46 | 11.41 | -0.253 | 16.2 | 11.0 | 13.0 |
| export | 20 | none | 0.63 | 0.27 / 0.31 / 0.34 / 0.39 | 9.44 | -0.342 | 17.4 | 9.1 | 12.0 |

### 5.9 In the rendered eye: width and brightness of a ridge against the lumen under it

A rendering comes from a known network, so every ridge and every piece of a wide vessel that `measures.py` finds
can be given the lumen and the speed of the vessel under it (`insitu.py`: the widest segment of the slab whose
axis passes within 8 um, or within its own radius). This is Mo's study done inside the simulated eye, with the
noise, the neighbours and the pixel grid of an exported picture: width by the rule of the steepest points on the
enlarged picture, minus the true lumen, for lumens of 3.6 to 38.7 um. Nominal renderings of the six 3 mm networks
of the designs, three seeds each. "Weighted to Mo's lumens" gives every vessel the weight that makes the lumens
distributed as in Mo's sample.

| prototype | preset, slab | vessels | their lumens: mean (SD), um | apparent width: mean (SD), smallest, um | widening: mean (SD), um | slope, um per um | weighted to Mo's lumens: widening mean (SD), slope |
|---|---|---|---|---|---|---|---|
| published (Mo 2016) | AngioVue 3 mm, both complexes | 273 | 14.2 (6.3) | 19.9 (5.9), 11 | 5.7 (3.2) | none found | |
| thin volume | AngioVue 3 mm, superficial | 8417 | 12.0 (6.7) | 18.2 (5.2), 11.4 | 6.2 (3.6) | -0.35 | 5.1 (3.7), -0.38 |
| thin volume | AngioVue 3 mm, both complexes | 7360 | 13.8 (6.9) | 19.7 (5.4), 10.9 | 5.9 (6.0) | -0.58 | 5.4 (5.9), -0.64 |
| thin volume | Triton 3 mm, superficial | 8314 | 12.2 (6.2) | 18.3 (4.4), 10.7 | 6.1 (4.6) | -0.52 | 4.7 (4.6), -0.55 |
| thin volume | PLEX Elite 3 mm, superficial | 6319 | 14.5 (7.4) | 20.1 (4.5), 11.6 | 5.7 (5.4) | -0.59 | 5.7 (5.1), -0.66 |
| export | AngioVue 3 mm, superficial | 11960 | 10.3 (6.3) | 20.1 (6.9), 11.3 | 9.9 (5.0) | -0.21 | 8.8 (5.6), -0.23 |
| export | AngioVue 3 mm, both complexes | 11427 | 11.3 (6.5) | 24.7 (8.1), 10.9 | 13.4 (8.4) | -0.57 | 11.3 (8.5), -0.62 |
| export | Triton 3 mm, superficial | 8971 | 9.9 (5.9) | 17.9 (5.8), 10.5 | 8.0 (5.0) | -0.38 | 6.0 (5.3), -0.37 |
| export | PLEX Elite 3 mm, superficial | 10698 | 10.5 (6.5) | 21.6 (6.9), 11.5 | 11.1 (5.2) | -0.25 | 9.9 (5.7), -0.29 |

Ridges of the AngioVue 3 mm superficial slab by the lumen of the vessel under them:

| true lumen of the vessel under the ridge, um | thin volume: ridges | brightness / V: median (10th to 90th percentile) | width by Mo's rule, um | export: ridges | brightness / V: median (10th to 90th percentile) | width by Mo's rule, um |
|---|---|---|---|---|---|---|
| 3.5 to 4.5 | 5 | 0.24 (0.20 to 0.32) | 13.1 | 244 | 0.55 (0.46 to 0.67) | 15.3 |
| 4.5 to 5.5 | 157 | 0.23 (0.19 to 0.30) | 14.4 | 973 | 0.60 (0.52 to 0.69) | 15.6 |
| 5.5 to 6.5 | 986 | 0.27 (0.22 to 0.35) | 14.7 | 2210 | 0.64 (0.56 to 0.73) | 16.1 |
| 6.5 to 7.5 | 1406 | 0.30 (0.24 to 0.38) | 15.2 | 2312 | 0.68 (0.60 to 0.77) | 16.7 |
| 7.5 to 9 | 1406 | 0.34 (0.27 to 0.44) | 15.5 | 1820 | 0.71 (0.63 to 0.81) | 17.2 |
| 9 to 12 | 1445 | 0.48 (0.35 to 0.61) | 16.5 | 1410 | 0.80 (0.69 to 0.90) | 19.0 |
| 12 to 16 | 1274 | 0.63 (0.51 to 0.75) | 18.2 | 1180 | 0.88 (0.79 to 0.96) | 20.8 |
| 16 to 24 | 1112 | 0.79 (0.66 to 0.91) | 21.4 | 1159 | 0.95 (0.87 to 1.02) | 25.6 |
| 24 to 40 | 696 | 0.95 (0.84 to 1.05) | 30.6 | 697 | 0.99 (0.92 to 1.05) | 35.1 |
| 40 and more | 233 | 1.03 (0.96 to 1.12) | 44.9 | 204 | 1.00 (0.94 to 1.04) | 50.2 |

- In the slab that Mo used (both complexes) the thin-volume prototype has Mo's numbers: widening +5.4 um over Mo's
  lumens (published 5.7), apparent widths of mean 19.7 um (19.9), SD 5.4 um (5.9), smallest 10.9 um (11). The
  export prototype widens twice as much there (+11.3 um; apparent mean 24.7 um): its combined slab is so full
  (density 0.81 against 0.49 real) that a vessel's flanks do not fall before the next vessel. In the superficial
  slab it is +8.8 um (AngioVue), +6.0 um (Triton), +9.9 um (PLEX); on its phantom +6.2 um. The bench alone
  flatters the export prototype on Mo; the picture decides, and there the widening follows how full the slab is.
- Neither has Mo's independence of the lumen: slopes of -0.23 to -0.66 um per um, where 273 segments would have
  shown 0.06. Vessels of 14 um and more are widened by +2.6 um (thin volume) and +7.2 um (export) in the
  superficial slab, capillaries by +7.6 and +10.5 um.
- The smallest width of a picture is 10.5 to 11.6 um in every row: the pixel, as in real pictures (11.3 um).
- Brightness by true lumen is the cleanest statement of the difference between the two instruments: a
  capillary of 6 um stands at 0.27 V in the thin-volume picture and at 0.64 V in the export picture; real ridges
  of the superficial slab stand at 0.556 V (ROSE-1). Under the export prototype's law that is a capillary of
  about 4 um, under the thin-volume prototype's a vessel of 10 to 13 um. The thin volume also finds far fewer
  thin capillaries as ridges at all (157 against 973 at 4.5 to 5.5 um).

### 5.10 What the bench says

- Su 2016, brightness of thin channels against a wide one. Both prototypes hold Su's law by construction and
  come out 4 to 8 % low for the two thinnest channels: thin volume 0.71, 0.79, 0.90, 0.93; export 0.71, 0.81,
  0.92, 0.95 without its blur of the eye and 0.61, 0.72, 0.88, 0.92 with it; published 0.77, 0.84, 0.93, 0.94.
- Su 2016, loss of the plateau with the sampling step (published 0.89 and 0.84 at 17.4 and 23.0 um against
  11.5 um): the thin volume has none of it (0.99, 0.98), the export prototype a third to a half (0.97, 0.93).
  This matters at 6 mm, where the step is 12 to 19 um: both are too bright there by this alone.
- Mo 2016, mean widening. On phantoms, averaged over lumens like Mo's: thin volume +5.7 um noise-free and +5.1 um
  in noisy pieces; export +7.2 and +6.2 um (published 5.7, two standard errors 0.4). In the rendered eye, in Mo's
  slab: thin volume +5.4 um, export +11.3 um (section 5.9). The thin volume meets it; the export prototype meets
  it only for vessels of 14 um and more on a phantom (+5.3 um).
- Mo 2016, independence of the lumen: neither. Slopes of -0.15 (export) and -0.20 to -0.50 (thin volume) um per
  um on phantoms, -0.2 to -0.7 in the eye. Capillaries are widened by 9 to 11 um, arterioles by 5 um, because
  nothing is drawn narrower than about 15 um. No pair of B and beam removes the slope while keeping the mean
  (section 5.8).
- Mo 2016, smallest drawn width of 11 um: this is the pixel of the 304 x 304 grid seen through a bicubic
  enlargement (a line one pixel wide reads 10/9 px = 11.0 um). Real ROSE-1 pictures read 11.3 um, renderings of
  both prototypes 11.4 to 11.9 um. It is no test of beam or B, and neither prototype misses it.
- Yao 2021 (PLEX Elite, Otsu's threshold): neither. Export +7.7 to +7.9 um at 10 um sampling and +14.4 to
  +14.7 um at 18 um (published +4.7 and +4.2); thin volume +3.8 um noise-free and -1.0 um with noise at 10 um,
  +8.1 and +2.7 um at 18 um. Otsu's threshold depends on everything else in the picture, so this test needs a
  whole eye, not a phantom; at half height the export prototype widens wide vessels by 5.3 to 6.2 um and the
  thin volume by -0.6 to +2.9 um.
- Gao 2016, rise of the background with signal strength: both have the published rise of the mean (export
  exactly, it is built in; thin volume 0.20, 0.60, 0.81, 1.19, 1.34 against 0.19, 0.59, 0.80, 1.20, 1.41). The
  spread is another matter: published SD over mean falls from 0.59 to 0.31 between S = 917 and 1217; export a
  flat 0.70 (0.64 outside the pit); thin volume 1.66 to 0.94 in the pit of the slab of all beds and 0.76 to 0.48
  in the whole-retina slab outside the pit.
- Signal strength does nothing else in either prototype: capillaries keep their brightness against wide vessels
  down to -0.6 log units (section 4.4).
- Brightness of a lone capillary (section 5.7): at 6 um, 0.23 (thin volume) against 0.52 (export) on AngioVue
  3 mm, 0.20 against 0.38 on Triton 3 mm, 0.32 against 0.46 on PLEX 3 mm; at 6 mm 0.17 against 0.41, 0.12
  against 0.24, 0.34 against 0.47. The two prototypes disagree by a factor of 1.4 to 2.4 on the one number that
  decides how a capillary bed looks, and no bench paper measures it for a round capillary: Su's channels are
  17 um deep, so they fill the axial gate that a capillary fills by a third.
- In the thin volume the brightness of a capillary also depends on the layer it lies in (B is scaled by the
  reflectance of the tissue): 0.23, 0.28, 0.22 at 6 um in the superficial, intermediate and deep bed.

## 6. Flow response (item 10)

Does each prototype use the speeds of the network?

- Thin-volume prototype: yes, at nominal. A segment's signal is multiplied by 1 - exp(-alpha t) with alpha = 2
  per ms times speed / 1.3 mm/s and t the time between repeated B-scans (5.0 ms AngioVue 3 mm, 3.7 ms Triton,
  3.5 ms PLEX). A segment without a speed in the table is drawn saturated, a segment with speed 0 not at all.
- Export prototype: no. Every fitted preset has its flow response switched off; speeds are not read, and a
  capillary with speed 0 is drawn at full brightness. Its alternative response (the same alpha, applied inside
  the overlap law) exists and works when switched on.

On the bench (section 5.6): a 6 um capillary at 0.01, 0.03, 0.1, 0.2, 0.3, 0.6 mm/s reads 0.08, 0.21, 0.56,
0.81, 0.92, 0.99 of the same capillary without a speed in the thin-volume prototype (AngioVue; Triton and PLEX
0.05 to 0.06, 0.15 to 0.16, 0.43 to 0.45, 0.68 to 0.70, 0.83 to 0.85, 0.97 to 0.98), and 0.98 to 1.05 at every
speed, zero included, in the export prototype at nominal. With the export prototype's response switched on:
0.13, 0.32, 0.69, 0.85, 0.95, 0.98 (chart: `sheets/chart_flow_response.png`).

In the rendered eye (designs' networks with their own speeds, superficial slab, capillaries under 9 um; number of
ridges found and their median brightness):

| speed of the blood under the ridge, mm/s | thin volume, AngioVue 3 mm: ridges, brightness / V | thin volume, Triton 3 mm: ridges, brightness / V | thin volume, PLEX Elite 3 mm: ridges, brightness / V | export, AngioVue 3 mm: ridges, brightness / V | export, Triton 3 mm: ridges, brightness / V | export, PLEX Elite 3 mm: ridges, brightness / V |
|---|---|---|---|---|---|---|
| 0 to 0.02 | 14, 0.25 | 17, 0.35 | 18, 0.28 | 347, 0.64 | 300, 0.54 | 312, 0.59 |
| 0.02 to 0.05 | 21, 0.27 | 30, 0.31 | 14, 0.33 | 467, 0.64 | 363, 0.53 | 386, 0.60 |
| 0.05 to 0.1 | 87, 0.25 | 66, 0.34 | 32, 0.32 | 802, 0.64 | 665, 0.54 | 722, 0.60 |
| 0.1 to 0.2 | 549, 0.26 | 229, 0.32 | 122, 0.30 | 1576, 0.65 | 1277, 0.55 | 1389, 0.61 |
| 0.2 to 0.4 | 1272, 0.29 | 898, 0.32 | 426, 0.32 | 1848, 0.66 | 1408, 0.56 | 1641, 0.61 |
| 0.4 to 0.8 | 1327, 0.32 | 1263, 0.35 | 657, 0.34 | 1595, 0.67 | 1164, 0.57 | 1359, 0.62 |
| 0.8 and more | 690, 0.35 | 842, 0.37 | 507, 0.36 | 924, 0.70 | 715, 0.60 | 853, 0.65 |
| share of the capillary ridges found that lie on capillaries slower than 0.05 mm/s | 0.9 % | 1.4 % | 1.8 % | 10.8 % | 11.3 % | 10.5 % |

What a slow or unperfused capillary looks like:

- Thin volume: at 0.1 mm/s half as bright as a saturated one, at 0.03 mm/s a fifth, at 0 gone. In the picture the
  slow capillaries are not dimmer ridges, they are missing: capillaries slower than 0.05 mm/s are 7 to 17 % of
  the capillary length of the designs and 0.9 to 1.8 % of the ridges found. The ones that are found are dim for
  another reason (their axial fill), so the speed shows only as 0.25 V against 0.35 V between the slowest and
  the fastest.
- Export: the same as any other capillary (0.64 V at under 0.02 mm/s, 0.70 V at over 0.8 mm/s, the difference
  being their lumens). Non-perfusion cannot be rendered at nominal settings.

Which is right depends on speeds that the networks do not have yet. Human capillaries run at 1.2 to 1.5 mm/s
(0.3 to 3.5; adaptive optics, research table of this project), at which both responses are saturated: then the
export prototype's nominal is the right picture of a healthy eye, and the flow response matters only for
unperfused or nearly stopped vessels. The designs' capillaries run at medians of 0.18 to 0.31 mm/s with a
quarter of their length under 0.08 to 0.13 mm/s; with those the thin-volume prototype loses 5 to 10 grey levels
of the median (section 4.2) and its slowest tenth of capillaries. The research file records no published link
from the decay rate to a speed in mm/s; both prototypes use the same linear rule, so the rule is not what
separates them.

## 7. Line artifacts (item 6)

### 7.1 The detector

`measures.line_events` looks at whole rows and, separately, at whole columns. For every line it takes the mean
difference to the median of the two lines before and the two after. A line is bright if that difference is above
5 robust SDs of the picture and above 0.03 V and more than 65 % of its pixels are above their neighbours; dark is
the mirror image. A break is a place where the correlation between consecutive lines falls below its running
median (13 lines) by more than 6 robust SDs and by more than 0.15, and the pairs before and after do not share
half of the fall. Lines next to each other are one event; a break beside a bright or dark line is not counted
again. A bright run next to a dark run is one event, so the three kinds can add up to more than the events.
Rows are the B-scans of one merged volume and columns of the other on an AngioVue; on Triton and PLEX Elite only
rows are B-scans.

### 7.2 Validation on planted lines

Three checks (`lines_validation.py`).

Lines that I planted on renderings made without eye motion (bright lines: a row raised towards the plateau by a
share of the way, with a texture, as bulk motion does; breaks: all rows from one on displaced along the row), and
what the detector reports on those renderings before anything is planted:

| prototype, preset | pictures without motion | false alarms per picture: rows / columns | bright lines found, by share of the way to the plateau: 0.03 / 0.05 / 0.1 / 0.2 / 0.4 | breaks found, by shift: 1 / 2 / 3 px |
|---|---|---|---|---|
| thin volume, AngioVue 3 mm | 6 | 0.17 / 0.00 | 0.00 / 0.04 / 0.83 / 1.00 / 1.00 | 0.17 / 1.00 / 1.00 |
| thin volume, PLEX Elite 3 mm | 6 | 0.50 / 0.50 | 0.00 / 0.00 / 0.00 / 0.79 / 1.00 | 0.33 / 0.94 / 1.00 |
| thin volume, Triton 3 mm | 6 | 0.00 / 0.00 | 0.00 / 0.00 / 0.71 / 1.00 / 1.00 | 0.06 / 0.89 / 1.00 |
| export, AngioVue 3 mm | 6 | 0.00 / 0.00 | 0.00 / 0.00 / 0.00 / 0.67 / 1.00 | 0.11 / 0.83 / 1.00 |
| export, AngioVue HD 6 mm | 3 | 0.00 / 0.00 | 0.00 / 0.00 / 0.00 / 0.00 / 1.00 | 0.00 / 0.78 / 0.89 |
| export, PLEX Elite 3 mm | 6 | 0.00 / 0.00 | 0.00 / 0.00 / 0.92 / 1.00 / 1.00 | 0.17 / 0.94 / 1.00 |
| export, PLEX Elite 6 mm | 3 | 0.00 / 0.00 | 0.00 / 0.00 / 0.00 / 1.00 / 1.00 | 0.00 / 0.44 / 0.67 |
| export, Triton 3 mm | 6 | 0.00 / 0.00 | 0.00 / 0.00 / 0.17 / 1.00 / 1.00 | 0.06 / 0.94 / 1.00 |
| export, Triton 6 mm | 3 | 0.00 / 0.00 | 0.00 / 0.00 / 0.08 / 1.00 / 1.00 | 0.00 / 0.89 / 0.67 |

Events that the prototypes planted themselves in their nominal renderings (from their own records), and how many
the detector found:

| prototype, preset | pictures | events planted per picture | found, by kind of event (found / planted) | detections where nothing was planted, per picture |
|---|---|---|---|---|
| thin volume, AngioVue 3 mm | 36 | 1.67 | line, share 0.1 to 0.3: 42 / 56; line, share below 0.1: 0 / 4 | 0.22 |
| thin volume, AngioVue HD 6 mm | 12 | 1.67 | line, share 0.1 to 0.3: 11 / 20 | 0.08 |
| thin volume, PLEX Elite 3 mm | 36 | 0.39 | line, share 0.1 to 0.3: 2 / 12; line, share below 0.1: 1 / 2 | 0.50 |
| thin volume, PLEX Elite 6 mm | 12 | 0.33 | line, share 0.1 to 0.3: 2 / 4 | 0.08 |
| thin volume, Triton 3 mm | 36 | 0.33 | line, share 0.1 to 0.3: 10 / 10; line, share below 0.1: 0 / 2 | 0.19 |
| thin volume, Triton 6 mm | 12 | 0.33 | line, share 0.1 to 0.3: 4 / 4 | 0.00 |
| export, AngioVue 3 mm | 42 | 2.33 | break, 1 pixel and more: 2 / 18; break, under 1 pixel: 0 / 30; line, share 0.1 to 0.3: 8 / 34; line, share 0.3 and more: 16 / 16 | 0.00 |
| export, AngioVue HD 6 mm | 12 | 3.33 | break, 1 pixel and more: 2 / 8; break, under 1 pixel: 0 / 12; line, share 0.1 to 0.3: 0 / 12; line, share 0.3 and more: 8 / 8 | 0.00 |
| export, PLEX Elite 3 mm | 42 | 1.33 | break, 1 pixel and more: 6 / 24; break, under 1 pixel: 0 / 32 | 0.02 |
| export, PLEX Elite 6 mm | 12 | 1.67 | break, 1 pixel and more: 1 / 12; break, under 1 pixel: 0 / 8 | 0.00 |
| export, Triton 3 mm | 42 | 2.48 | break, 1 pixel and more: 19 / 50; break, under 1 pixel: 0 / 4; line, share 0.1 to 0.3: 10 / 10; line, share 0.3 and more: 40 / 40 | 0.52 |
| export, Triton 6 mm | 12 | 4.00 | break, 1 pixel and more: 0 / 16; break, under 1 pixel: 0 / 4; line, share 0.1 to 0.3: 6 / 8; line, share 0.3 and more: 20 / 20 | 0.33 |

- A bright line is found always from a share of 0.2 to 0.4 on, in part at 0.1, never below; a break of 2 px and
  more is found in 8 or 9 of 10 cases (fewer at 6 mm), a break of 1 px in 1 of 10.
- On renderings without motion the detector reports nothing in the export prototype and in the thin-volume
  AngioVue and Triton presets (0 to 0.17 per picture). In the thin-volume PLEX preset it reports 0.5 per picture
  along rows and along columns: these are the preset's own row offsets, which are in the picture.
- Of the events planted by the prototypes, strong lines are found 16 of 16, 8 of 8, 40 of 40 and 20 of 20
  (export), lines of a share of 0.1 to 0.3 in 42 of 56, 10 of 10 (thin volume, AngioVue and Triton 3 mm) and 8 of
  34 (export, AngioVue). Of the export prototype's 218 planted breaks 90 are under one pixel and none of
  those is found; of its breaks of a pixel and more 30 of 128 are found. So the rates below are rates of events
  that leave a visible trace, the same for real and rendered pictures.

### 7.3 Rates per picture, nominal acquisition

All nominal pictures of each prototype, stand-ins included (superficial slab). The standard error of a rendered
rate treats the events as counts.

| device | along | real: events per picture (standard error), pictures | runs of bright lines / of dark lines / lone breaks | thin volume: events (SE), pictures | bright / dark / breaks | export: events (SE), pictures | bright / dark / breaks |
|---|---|---|---|---|---|---|---|
| AngioVue 3 mm | rows | 0.31 (0.09), 39 | 0.08 / 0.00 / 0.23 | 0.44 (0.11), 36 | 0.31 / 0.00 / 0.14 | 0.19 (0.07), 42 | 0.14 / 0.00 / 0.05 |
| AngioVue 3 mm | columns | 0.33 (0.09), 39 | 0.15 / 0.00 / 0.18 | 1.00 (0.17), 36 | 0.86 / 0.00 / 0.14 | 0.24 (0.08), 42 | 0.24 / 0.33 / 0.00 |
| AngioVue HD 6 mm | rows | 0.34 (0.06), 80 | 0.17 / 0.05 / 0.12 | 0.33 (0.17), 12 | 0.25 / 0.00 / 0.08 | 0.17 (0.12), 12 | 0.00 / 0.00 / 0.17 |
| AngioVue HD 6 mm | columns | 0.51 (0.08), 80 | 0.30 / 0.00 / 0.21 | 0.67 (0.24), 12 | 0.67 / 0.00 / 0.00 | 0.33 (0.17), 12 | 0.33 / 0.58 / 0.00 |
| Triton 3 mm | rows | 0.97 (0.16), 36 | 0.78 / 0.17 / 0.17 | 0.31 (0.09), 36 | 0.28 / 0.00 / 0.03 | 1.69 (0.20), 42 | 1.24 / 0.86 / 0.45 |
| Triton 3 mm | columns | 0.06 (0.04), 36 | 0.03 / 0.00 / 0.03 | 0.19 (0.07), 36 | 0.00 / 0.00 / 0.19 | 0.05 (0.03), 42 | 0.00 / 0.00 / 0.05 |
| Triton 6 mm | rows | 1.31 (0.19), 36 | 1.19 / 0.42 / 0.06 | 0.33 (0.17), 12 | 0.33 / 0.00 / 0.00 | 2.17 (0.42), 12 | 2.17 / 0.67 / 0.00 |
| Triton 6 mm | columns | 0.03 (0.03), 36 | 0.00 / 0.00 / 0.03 | 0.00 (0.08), 12 | 0.00 / 0.00 / 0.00 | 0.00 (0.08), 12 | 0.00 / 0.00 / 0.00 |
| PLEX Elite 3 mm | rows | 0.58 (0.07), 109 | 0.00 / 0.00 / 0.58 | 0.58 (0.13), 36 | 0.06 / 0.00 / 0.53 | 0.17 (0.06), 42 | 0.00 / 0.00 / 0.17 |
| PLEX Elite 3 mm | columns | 0.06 (0.02), 109 | 0.01 / 0.00 / 0.06 | 0.17 (0.07), 36 | 0.00 / 0.00 / 0.17 | 0.00 (0.02), 42 | 0.00 / 0.00 / 0.00 |
| PLEX Elite 6 mm | rows | 0.54 (0.08), 95 | 0.00 / 0.00 / 0.54 | 0.25 (0.14), 12 | 0.00 / 0.00 / 0.25 | 0.08 (0.08), 12 | 0.00 / 0.00 / 0.08 |
| PLEX Elite 6 mm | columns | 0.00 (0.01), 95 | 0.00 / 0.00 / 0.00 | 0.00 (0.08), 12 | 0.00 / 0.00 / 0.00 | 0.00 (0.08), 12 | 0.00 / 0.00 / 0.00 |

- Real pictures hold line events on every device: 0.3 per picture along rows and along columns on AngioVue
  3 mm (mostly breaks), 0.3 and 0.5 on AngioVue HD 6 mm, 1.0 and 1.3 along rows on Triton 3 and 6 mm (mostly
  bright lines), 0.5 to 0.6 along rows on PLEX Elite (breaks only, no bright line in 204 pictures).
- Thin volume: right on AngioVue rows (0.44 against 0.31) and on AngioVue HD (0.33 and 0.67 against 0.34 and
  0.51), three times too many along AngioVue 3 mm columns (1.00 against 0.33), a third of the real rate on
  Triton (0.31 and 0.33 against 0.97 and 1.31). Its events are bright lines where real AngioVue pictures show
  breaks. On PLEX 3 mm it has the real rate (0.58), but 0.5 per picture are there without any motion.
- Export: near on AngioVue (0.19 and 0.24 against 0.31 and 0.33; 0.17 and 0.33 against 0.34 and 0.51 at 6 mm),
  1.7 times too many on Triton (1.69 and 2.17 against 0.97 and 1.31, with more breaks than real: 0.45 against
  0.17 at 3 mm), too few on PLEX Elite (0.17 and 0.08 against 0.58 and 0.54). It also draws dark runs along
  AngioVue columns (0.33 and 0.58 per picture) that real pictures do not have (0.00).
- Neither prototype has the real mix of kinds on all three devices. Of the twelve rates (six devices, rows and
  columns) the thin volume is within two standard errors of the real one in 9 (not along AngioVue 3 mm columns
  and Triton rows) and the export prototype in 8 (not along Triton 3 mm rows and on PLEX Elite).

## 8. Claims of the designers that I could not reproduce

Claims that I did reproduce are not listed (among them: the export designer's fit of zone background, plateau,
widths and edges on the stand-in; both designers' Su ratios within 0.05; the thin-volume designer's Mo widening on
phantoms; the export designer's count of near quantities, 78 of 90 by my definitions against his 75 of 81).

| # | designer | claim | what I measured | verdict |
|---|---|---|---|---|
| 1 | both | Rendered slabs are 30 to 40 % darker than real ones because of the stand-in's capillaries (thin volume: 'rendered medians are 30 to 40 % low ... stand-in capillaries of 5.6 um lumen peak at 0.3 of the plateau'; export: brightest structures of deep slabs 144 against 180, 'depends on the network'). | Median grey of the superficial slab, stand-in / the three designs / real: thin volume 27 / 24 to 27 / 46 (AngioVue), 46 / 38 to 44 / 63 (Triton), 28 / 26 to 27 / 43 (PLEX); export 68 / 74 to 78 / 46, 66 / 72 to 76 / 63, 64 / 70 to 76 / 43. Only the thin-volume prototype is dark, the designs' networks (lumens 6.1 to 6.8 um) are as dark as the stand-in, and the export prototype is too bright on the same networks. Deep slabs: real deep exports are shown about 1.25 times brighter than the same structures in the combined slab (39 ROSE-1 scans). | Not reproduced as a cause. The darkness is the thin-volume instrument's (axial gate of 18 um: a lone 6 um capillary reads 0.23 of the plateau, 0.52 in the export prototype); the dim deep slabs are in good part a display factor. |
| 2 | thin volume | Peak of thin vessels / plateau: 0.669 rendered against 0.640 real (AngioVue, meets), 0.654 against 0.561 (Triton, near), 0.633 against 0.643 (PLEX, meets). | Capillary ridges by my rule on the same stand-in: 0.300 against 0.556 real (AngioVue), 0.371 against 0.513 (Triton), 0.464 against 0.514 (PLEX). His rule keeps only ridges whose flanks both fall by half the peak, which leaves out the capillary mesh; his own text says capillaries peak at 0.3. | Not reproduced. The typical capillary of his AngioVue rendering is about half as bright as a real one. |
| 3 | thin volume | Median grey of the superficial slab 27.5 against 46 (AngioVue), 45.5 against 63 (Triton), 28 against 43 (PLEX): verdict 'near'. | The numbers are right (27, 46, 28). They are 3.9, 4.6 and 3.4 SDs of the real pictures below the real median (41 %, 27 %, 35 %). | Numbers reproduced, verdict not: these are misses. |
| 4 | thin volume | Needs from the vessel model: anatomical lumens of 7 to 8 um; 'with lumens times 1.35 the superficial median grey rises from 27 to 37 (real 46)'. | 27 to 37 on the stand-in is reproduced exactly. On the designs' networks without speeds: 38 to 44 at times 1.2, 43 to 50 at times 1.35; every capillary 8 um: 40 to 44. But the slab of both complexes, right as built (64 to 68 against 67), then reads 82 to 93 and its density 0.71 to 0.79 against 0.49. | Reproduced for the superficial slab; as a cure it fails, because the same lumens make the combined slab 25 to 40 % too bright. |
| 5 | thin volume | Grain of wide vessels (SD of grey / plateau) 0.193 against 0.159 (AngioVue), 0.126 against 0.103 (Triton), 0.228 against 0.198 (PLEX): meets. | Coefficient of variation along the centre line of wide vessels: 0.141 against 0.098 real (AngioVue, +3.8 SD), 0.074 against 0.062 (Triton, near), 0.149 against 0.076 (PLEX, +5.1 SD); on the designs' networks 0.137 to 0.146, 0.079 to 0.085, 0.112 to 0.151. | Not reproduced for AngioVue and PLEX: wide vessels are 40 to 100 % too grainy along their course. |
| 6 | thin volume | Bench, brightness: a round vessel of 5 / 8 / 15 / 30 um peaks at 0.24 / 0.45 / 0.78 / 0.97 of the plateau (AngioVue 3 mm). | 0.19 / 0.33 / 0.68 / 0.96 at the depth of the superficial bed (62 um), 0.23 / 0.41 / 0.72 / 0.97 at 115 um, 0.18 / 0.32 / 0.67 / 0.95 at 157 um (peak above the surroundings over the plateau, noise-free export). | Reproduced only at the depth of the intermediate bed; in the superficial and deep beds a capillary is 0.05 to 0.13 dimmer than he states (his B scales with the reflectance of the layer). |
| 7 | thin volume | Bench, Yao 2021: Otsu width minus lumen +6.0 um at 3 mm (near the published +4.7) and +6.6 um at 6 mm. | +3.8 um noise-free and -1.0 um with its nominal noise at 10 um sampling; +8.1 and +2.7 um at 18 um sampling. At half height its vessels of 45 and 75 um are +0.7 and -0.6 um wider than their lumen. | Not reproduced. Otsu's threshold depends on what else the picture holds; with noise its wide vessels come out narrower than their lumen. |
| 8 | both | Smallest drawn width 15 um (13 um without smoothing or in the smallest noisy piece) against Mo's 11 um: misses. | Phantoms: 14.5 um (thin volume) and 15.0 um (export) noise-free, reproduced. But read as Mo read (export enlarged eight times, steepest points), the narrowest capillary ridge of a real ROSE-1 picture is 11.3 um (median of 39 pictures) and of a rendering 11.7 to 11.9 um (thin volume) and 11.4 to 11.7 um (export); a line one pixel wide reads 10/9 pixel = 11.0 um. Smallest noisy phantom piece read the same way: 10.0 um and 12.5 um. | The miss is not a miss: 11 um is the pixel of the 304 grid, and both prototypes have it. |
| 9 | export | Mo's widening is met: +5.5 um (SD 0.9) for lumens of 14 um and more. | Reproduced for those lumens (+5.3 to +5.4 um). Over lumens distributed like Mo's (mean 14.2 um): +6.2 to +6.6 um with a slope of -0.15 to -0.17 um per um (+10 um at 3.6 um, +5 um at 38.7 um); inside a rendered eye more (section 5.9). Mo found no dependence on the lumen. | Met for the wide half of Mo's sample only; the widening is not independent of the lumen in either prototype. |
| 10 | export | Deep slabs: brightest structures 144 against 180 (AngioVue) and 149 against 196 (Triton); depends on the network. | 99th percentile of the deep slab: real 203 and 215; stand-in 170 and 176; the designs' networks 181 to 190 and 192 to 208 (near). In real ROSE-1 scans the deep export is about 1.25 times brighter than the same structures in the export of both complexes; in this prototype 1.0 times. | Partly reproduced: the designs' networks close half of the gap, the rest is the display scale of the deep slab. |
| 11 | export | Motion lines, AngioVue 3 mm: real 0.00 bright rows per picture (no detectable lines to fit on). | My detector (validated on planted lines, section 7) finds 0.31 line events per picture along rows in ROSE-1 (0.08 bright lines, 0.23 breaks) and 0.33 along columns. | Not reproduced: real AngioVue pictures hold breaks at about one picture in four. |
| 12 | export | Cost at 3 mm: scene 1.0 to 1.5 s, acquisition 0.5 to 0.6 s, peak memory 0.4 GB; at 6 mm scene 1.8 to 3.5 s, acquisition 0.6 to 1.4 s, 0.4 to 0.7 GB. | One process, scene and acquisition together: stand-in 3 mm 0.9 to 2.6 s, peak 0.37 GB (standin_2001_3, 16302 segments in the field); stand-in 6 mm (PLEX) 1.6 to 7.8 s, peak 0.67 GB (standin_2001_6, 61488 segments in the field); design 'mesh' 3 mm 2.2 to 6.9 s, peak 0.48 GB (mesh_2001_3, 87649 segments in the field); design 'mesh' 6 mm (PLEX) 5.1 to 19.6 s, peak 0.92 GB (mesh_2001_6, 371025 segments in the field). | Reproduced on the stand-ins (0.9 s per acquisition once the scene exists, 0.37 and 0.67 GB); on the designs' networks 2 to 20 s and up to 0.9 GB. |
| 13 | thin volume | Cost: 3.7 to 4.8 s at 3 mm and 7.7 to 12.1 s at 6 mm per call; peak memory 0.71 to 0.87 GB at 3 mm, 1.0 to 1.6 GB at 6 mm. | One process: stand-in 3 mm 7.1 to 8.0 s, peak 0.84 GB (standin_2001_3, 16782 segments in the field); stand-in 6 mm (PLEX) 18.2 to 25.0 s, peak 1.54 GB (standin_2001_6, 61611 segments in the field). On the designs' networks (50,000 to 99,000 segments in the field at 3 mm, 214,000 to 370,000 at 6 mm) a call took 18 to 43 s at 3 mm and 43 to 70 s at 6 mm, with a peak of 1.2 and 2.1 GB over a batch (machine shared, load 3 to 6). | Memory reproduced on the stand-ins (0.84 and 1.54 GB), time about twice his on this shared machine; on the designs' networks, which hold five times the segments, three to five times the time and 2.1 GB at 6 mm, above the 2 GB asked of one process. |

## 9. Limits of this measurement

- Slabs are cut by bed label for both prototypes (section 1.2). A design's own layer surfaces, its foveal pit and
  any vessel that crosses a slab boundary are therefore not tested here; the thickness of each bed is kept.
- The Zeiss whole-retina slab is compared with the thin-volume prototype's `retina` slab at 3 mm and with its
  slab of all beds at 6 mm (it renders no `retina` slab there), and with the export prototype's slab of all beds
  at both sizes.
- A real deep export is not on the display scale of the superficial export of the same scan (section 4.5), so
  every deep-slab number "against V" compares exports as they are. Both prototypes are judged by the same reading,
  but a prototype can only meet it if its preset has the device's scale for that slab.
- Real pictures of one device and slab differ between data sets by as much as the two prototypes differ from
  each other (section 4.4). The tables use ROSE-1, OCTAGON, AROMA and the Edmond controls as they are; the
  Edinburgh regions have a table of their own.
- AROMA: scans graded "Good" only. Edmond: the device is not named in the files. OCTAGON holds healthy and
  diabetic eyes; I did not separate them.
- Three noise seeds per network (nine and twelve on the 3 mm stand-ins for the rate of lines). Medians over 18 pictures
  (3 mm) or 9 pictures (6 mm) per prototype and device; the spread between seeds is small against every miss
  reported here, but the two eyes per design are not a sample of eyes.
- Widths are read by bilinear interpolation (adds one pixel / sqrt(6) of blur), ridges 3 to 5 % under their true
  peak, skeletons up to 8 % long. The same code reads real and rendered pictures, so these biases cancel in a
  comparison but not in an absolute number.
- The ridge reading stands for capillaries only while capillaries are bright enough to be found: in the
  thin-volume prototype below 6 um it reads arterioles and crossings instead (section 4.2). The reading by true
  lumen inside a rendered eye (section 5.9) does not have this fault, but exists for renderings only.
- Both prototypes show the exported grey level as a straight line of the signal. If a device's export bends
  that line, the lumen that a real ridge brightness stands for shifts with it; nothing in the pictures settles
  this, and the two real AngioVue sets cannot be told apart by it.
- The lumen of a capillary has two published meanings (the red-cell column seen with adaptive optics, 4.3 to
  5.8 um; the lumen of histology, 6.9 to 8.3 um; Mo's fluorescein lumens include the plasma). Which of them an
  instrument should be given is a decision for the interface between network and instrument, and the statements
  of section 4.3 are given for both.
- Speeds: no published link from the decay rate of the signal to a speed in mm/s (research file of this project).
  Both prototypes use the same linear rule; I varied the speeds, not the rule.
- Not measured: blink, vignetting, tilt, floaters, doubling and the randomised acquisition of either prototype
  (only the nominal acquisition, signal strength and defocus were rendered); labels; anything at 6 mm on phantoms
  beyond brightness against lumen.

## 10. Sources

- Mo S, et al. 2016 (the comparison of AngioVue with adaptive-optics fluorescein angiography). According to
  PubMed, where I read the full text with the PubMed tool: segments "at least 30 pixels long on OCTA
  (corresponding to approximately 40 um)", which makes the pictures that were read about 1.3 um per pixel, an
  enlarged export; "the margins of the lumen are defined as the peak and trough in the derivative of the intensity
  profile". [DOI](https://doi.org/10.1167/iovs.15-18932). The sample statistics (273 segments, lumens 3.6 to
  38.7 um with mean 14.2 and SD 6.3 um, apparent widths 19.9 um with SD 5.9 um and range 11 to 42 um, widening
  +5.7 um with SD 3.2 um) are those of the verified research table of this project.
- Su 2016, Gao 2016, Yao 2021, Hwang 2023 ([DOI](https://doi.org/10.1364/BOE.488103)), the capillary speeds of
  adaptive optics, the lumens of histology and of adaptive optics, the capillary length per area of each plexus
  and the device skeleton density (Garrity 2017): numbers as recorded, with their sources and DOI links, in
  `research/imaging_verified.md`, `research/depth_flow_verified.md` and `research/plexuses_verified.md` of this
  project. I did not read those papers again.
- ROSE-1: Ma Y, et al. 2021, "ROSE: a retinal OCT-angiography vessel segmentation dataset and new model"
  (doi:10.5281/zenodo.12775880). Used for measurement only; no ROSE picture, and no array cut from one, is stored
  outside the restricted folder. The numbers measured on it are in this report and in `measure.json`.
- Edinburgh regions: Giarratano et al.; Edmond controls; OCTAGON; AROMA: the open sets in `data/` of this
  project, as listed there.
