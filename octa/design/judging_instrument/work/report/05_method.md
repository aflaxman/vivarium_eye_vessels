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
