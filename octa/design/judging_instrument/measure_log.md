# Running log: measuring the two OCTA instrument prototypes against real exports

Kept while the work runs, newest entry last. Times are the machine's clock (3 December 2026).
Each entry says what was run, what it was meant to test, and what came out.
Final results are in `measure.md` and `measure.json` in this folder; this file is the trail.

## 00:27 Start (after a restart of the machine)

The machine had been up for 4 minutes when this session started; the folder already held one script of
an earlier start of the same task (`measure_code/look_networks.py`, a first look at the networks) and
nothing else of mine. The folders `panel_work/`, `tiles/` and `key/` belong to another judge (the blind
panel of the instrument); I do not touch them.

Rules I work under: one process at a time, under about 2 GB; never two 6 mm fields at once; write only
here and (for anything that shows a ROSE image) in `restricted/_sheets/judging_instrument/`; no
UT-FSOCTA image in any sheet; designers' folders and the repository are read only.

Read so far: both designs (`physics/design.md`, `export/design.md`), the designers' own tables
(`_results_instrument_designs.json`), `research/imaging_verified.md`, `data/inventory_checked.md`,
the rules of the restricted folder.

### Hypotheses to test (as stated before any measurement of mine)

H1 (both designers): rendered slabs are 30 to 40 % darker than real ones because the stand-in
   capillaries are too thin (5.6 um) and too sparse. Alternatives I will test against it:
   H1a the network is not at fault: a capillary of 5 to 6 um under each prototype's beam and overlap
       constant B is simply drawn too dim (instrument: B too small for a ridge, beam too wide, blur
       after the law), so any correct network would stay dark;
   H1b the capillary pattern is too sparse (length per area of the stand-in below histology), so the
       median, which sits between vessels in a sparse picture, is low whatever the ridge brightness;
   H1c the real median is raised by something that is not a vessel at all (background of the slab,
       display curve, local contrast processing of the export).
   Test: render the three capillary designs as they are, with lumens x1.2, x1.35, x1.5 and with every
   capillary at 5, 6, 7, 8 um; compare the median, the ridge brightness and the densities with real.
H2 Mo 2016 (widening +5.7 um whatever the lumen, smallest drawn width 11 um) and Su 2016 (plateau of
   narrow channels) pin the pair (beam, B) on the bench; the ridge brightness of real capillaries then
   pins the lumen. I expect one of the three (lumen 5 to 6 um, bench beam 8.6 um, B 0.32) to give.
H3 The flow response is unused by both prototypes at nominal settings (both say "saturated");
   to check by rendering a network with and without its speeds.
H4 The designers' agreement with real pictures on network-independent quantities (widths, edges, zone
   background, grain) holds under measurement code that is not theirs.

### Plan

1. Look at the networks, the layer files, the real exports (sizes, slabs, counts).
2. Learn each prototype's interface from its own README and code; render one field with each.
3. Write the measurement code from definitions; test every measure on synthetic pictures with a known
   answer (`measure_code/test_*.py`), before any real picture is measured.
4. Render: stand-ins and the three designs' networks (3 mm seeds 2001 and 57; 6 mm seed 2001), six
   presets where a real counterpart exists, three noise seeds each, both prototypes.
5. Measure real exports and renderings with the same code.
6. Darkness experiment (item 8), bench phantoms (item 9), flow response (item 10).
7. Tables, sheets, `measure.md`, `measure.json`.

## 00:40 Networks, real exports, first renders

Ran `measure_code/look_networks.py` (tables by kind and bed), `look_speeds.py`, `peek_real.py`, `peek_sheet.py`.

What the networks hold (3 mm fields, seed 2001):
- stand-in: 22,278 segments; capillary lumen 5.6 um (3.6 to 8.0); beds flat at 67, 115 and 157 um, wide vessels at 45 um; no speeds.
- mesh: 128,668 segments; capillary lumen median 6.5 um (4.2 to 13); speeds given, median 0.28 mm/s in capillaries, 1 % exactly 0.
- units: 173,998 segments; capillary lumen median 6.0 um (4.2 to 12.6); median speed 0.21 mm/s.
- growth: 74,073 segments; capillary lumen median 6.8 um (seed 57: 5.8 um); median speed 0.17 mm/s.
- Speeds are magnitudes (none negative). A quarter of all capillary segments are slower than 0.07 to 0.11 mm/s.
- Depths of the three designs follow their own foveal pits: at 6 mm a flat cut between the superficial and the
  intermediate bed would put about a quarter of each on the wrong side (mesh: bed 1 at 43 to 105 um, bed 2 at 80 to 142 um).

Layer files and the prototypes. Neither prototype reads a design's layer file: the thin-volume prototype takes a
parametric layer model (flat depths times a pit), the export prototype two flat boundaries (91 and 200 um).
Decision, as the task prescribes for this case: slabs are cut by bed label for both. `render_lib.bed_coded` makes
the copy of a network that both prototypes are given: same (x, y), lumens, kinds, beds, speeds; every segment gets
a depth that depends on its bed only (bed centres 14 / 62 / 115 / 157 um as in the stand-in, plus the segment's own
offset from the local centre surface of its bed, limited to a range that no slab boundary of either prototype
crosses). Share of segment ends that hit the limit: under 1 % per bed (mesh 2001). Stand-ins are rendered as they are.
What this means for slabs: physics, AngioVue: superficial = beds 0 and 1, deep = beds 2 and 3; physics, Triton and
PLEX: superficial = beds 0, 1 and 2, deep = bed 3 (its designer's reading of the slab rules of those devices);
export, every device: superficial = beds 0 and 1, deep = beds 2 and 3 (its flat boundary at 91 um).
The two prototypes therefore put the intermediate bed into different slabs on Triton and PLEX. To be kept in mind
for every Triton and PLEX row; a cross-check with the export prototype given the physics slab rule is planned.

Flow response read from the code (to be tested by rendering, H3): physics uses the speeds at nominal settings,
g = 1 - exp(-2/ms x v / 1.3 mm/s x interscan time); a segment without a speed is saturated, speed 0 gives no
signal. Export: `alpha0_per_ms` is None in all six fitted presets, so `flow_response` returns 1 for every segment
whatever its speed, also for speed 0.

First renders (`work/jobs/try.json`, AngioVue 3 mm, seed 1, four networks; sheets `work/look_try_*.png`):
- physics: 7 s (stand-in), 21 to 34 s (designs), peak 1.1 to 1.2 GB. export: 3 to 8 s, peak 0.4 to 0.7 GB.
- By eye the two prototypes give very different pictures of the same network: the physics capillaries are dim
  (dark picture, wide vessels stand out), the export capillaries are nearly as bright as wide vessels.
  New hypothesis H5: the "30 to 40 % too dark" is not one fault. In physics a 6 um lumen is dim for two reasons
  that the stand-in could not show (axial fill of an 18 um gate; slow speeds of the designs' networks); in export
  the same lumen is bright. If so, the same real median cannot be explained by the network for both.

## 01:20 Measurement code written and tested; real exports being measured

Code (all under `measure_code/`):
- `measures.py`: every measurement from a definition stated at the top of the file (plateau V of wide vessels,
  one fixed rule for the vessel mask: lightly smoothed picture above 0.35 V; zone = farthest point from the mask;
  mean profiles across wide vessels over 100 um; ridges of thin vessels by a second-derivative rule; texture;
  relation of two slabs; line events).
- `test_measures.py`: synthetic pictures with known answers. 71 of 71 checks pass (`work/test_measures.json`).
  Known, stated biases, equal on both sides: profiles are read by bilinear interpolation (adds pixel / sqrt 6 to
  every width in quadrature); a ridge is read on the pixels nearest its centre line (3 to 5 % under the true peak);
  skeleton lengths on a pixel grid are up to 8 % long; grain along a vessel is estimated on pieces of 24 pixels,
  which lowers CV and autocorrelation of slowly varying grain (0.057 for 0.070, 0.41 for 0.60 in an AR(1) test).
- `realdata.py`: my own index of the real pictures. `measure_run.py`: the driver. `render_lib.py`,
  `render_batch.py`: rendering of both prototypes. `bench.py`, `analytic_bench.py`: phantoms (not run yet).

What testing changed in the rules (before any comparison was looked at):
- Path tracing first missed junctions where two branches leave side by side; rewritten with the usual rule for
  diagonal neighbours.
- The first rule for wide vessels (above V/2) failed on real PLEX 6 mm exports, whose background is bright
  (median 88 of a plateau of 174): it swallowed the capillary bed and gave V = 112. Now the level is half way
  between the picture's median and V; V comes out at 164 to 175 on four AROMA pictures.
- The zone leaked through gaps of the capillary ring on Triton 6 mm (5.6 mm2). The disc that the zone must admit
  now grows with the zone (0.3 of its inscribed radius, at least 30 um).
- A "break" between B-scans (displacement) is now judged against the running median of the neighbour correlation
  and must be isolated: a false alarm on a clean synthetic picture went away, planted steps of 3 and 4 pixels
  are found, steps of 1 pixel are not (correlation 0.82 against 0.90: inside natural variation).

First numbers on one real scan per device (not yet a result): ridge brightness of capillaries 0.52 to 0.53 of V
on all three devices at 3 mm; ridge width at half height 20 to 22 um; AngioVue zone: 64 % black pixels.

Renders so far: the whole nominal set with the export prototype (108 acquisitions, 12 networks, 3 seeds, 6 presets).
The machine is shared and loaded (load average 11 on 4 cores), so a thin-volume render of a 6 mm field takes
110 to 140 s and peaks at 2.17 GB (PLEX 500 x 500 on the units network): slightly above the 2 GB asked for;
nothing else of mine runs beside it.
A queue (`measure_code/queue.sh`) now runs my jobs strictly one after the other.

## 01:35 Real AngioVue numbers, what the networks hold, an independent overlap-law calculation, Mo's method

Real AngioVue 3 mm superficial (ROSE-1, 39 pictures, my code): plateau V 198 grey (quartiles 196 to 201);
median grey 46 = 0.235 V; zone mean 0.024 V, SD 0.033 V, 40 % black pixels; capillary ridges 0.556 V
(0.51 to 0.575), 20.9 um wide at half height (narrowest tenth of a picture: 17.5 um), 19.0 um between steepest
points; ridge against gap contrast 0.75; beading CV 0.177; wide vessels: edge 10 to 90 % 20.2 um, grain CV 0.098;
vessel density by the fixed rule 0.314, skeleton 13.8 mm/mm2. Deep complex: capillary ridges 0.667 V, brighter
than the superficial ones. The Giarratano regions are brighter and denser than the same cut-outs of ROSE-1
(median 64 against 45 grey): another export of the same device, to be reported apart.

`network_stats.py` (length per area inside the field, projected): capillaries of the stand-in 24.7 / 24.6 / 22.6
mm/mm2 in beds 1 / 2 / 3; the designs 18 to 25 / 16 to 22 / 14 to 19 plus 0.3 to 13 in the nerve fibre bed.
H1b ("the stand-in is too sparse") is not supported: the stand-in has more capillary length per bed than any design.

`analytic_bench.py` (my own calculation of Su's law on straight lumens; no prototype): two readings of "share
of the resolution cell that is lumen": lateral only (export prototype) and lateral times an 18 um axial gate on a
round lumen (thin-volume prototype). For each, the profile is then blurred until a 6 um capillary is as wide
as real ridges (20.9 um) and the ridge is read against a wide vessel.
- Lateral reading, bench beam 8.6 um, B 0.32: Su's channels 0.78 / 0.86 / 0.94 / 0.96 (published 0.77 / 0.84 /
  0.93 / 0.95), widening 6.3 um for every lumen (published 5.7), smallest width 10.4 um: the bench is met. But a
  capillary of 5 / 6 / 7 / 8 um then reads 0.42 / 0.47 / 0.51 / 0.55 V in a picture: the real 0.556 V needs about
  8 um. With B 0.20 it is 0.51 / 0.56 / 0.60 / 0.63 (6 um fits; widening 8.2 um); with a beam of 15 um and
  B 0.32 it is 0.51 / 0.57 (5.8 um fits; widening 11.3 um, Su's 8 um channel 0.65).
- Volume reading with the 18 um gate, beam 8.6 um, B 0.26: Su's channels still fit (they are 17 um deep), but a
  capillary of 5 / 6 / 7 / 8 um reads 0.15 / 0.20 / 0.25 / 0.30 V. No lumen up to 8 um and no B down to 0.15
  reaches 0.556 V (0.40 at 8 um, B 0.15).
So H5 is supported before any rendering is measured: with the axial gate in the overlap, dim capillaries are
a property of the instrument model, not of the network. To be confirmed on the prototypes themselves.

Mo 2016, read again for its method (according to PubMed, full text in PMC,
[DOI](https://doi.org/10.1167/iovs.15-18932)): the lumen was measured on segments "at least 30 pixels long
on OCTA (corresponding to approximately 40 um)", "an average cross-section of the intensities is generated, and
the margins of the lumen are defined as the peak and trough in the derivative of the intensity profile".
30 pixels for 40 um means an OCTA picture of about 1.3 um per pixel: an upsampled export, not the 304 x 304 grid
(9.9 um). New hypothesis H6: the "smallest drawn width 11 um" of Mo is about one acquisition pixel as an
interpolated export draws it, a sampling floor and not a property of beam and B; and capillaries in the
exports we fit to (ROSE-1: 19 um between steepest points) are drawn wider than Mo's rule gives (lumen + 5.7).
To test: phantoms read at native and at upsampled resolution, and thin lines of one pixel.
The two verified research files describe Mo's rule differently (imaging_verified: extrema of the derivative;
plexuses_verified, row 7: full width at half maximum); the paper says derivative.

## 01:50 Export prototype measured on all twelve networks (nominal): it is too bright, not too dark

Ran `measure_run.py rendered nominal export` (108 acquisitions) beside the real 3 mm sets.
Superficial slab, median over pictures (real: median and quartiles):

| | real | stand-in | mesh | units | growth |
|---|---|---|---|---|---|
| AngioVue 3 mm: median grey | 46 (42 to 48.5) | 68 | 78.5 | 74 | 75.5 |
| AngioVue 3 mm: capillary ridges / V | 0.556 (0.51 to 0.575) | 0.639 | 0.702 | 0.739 | 0.682 |
| AngioVue 3 mm: vessel density, fixed rule | 0.314 (0.27 to 0.34) | 0.512 | 0.563 | 0.548 | 0.544 |
| AngioVue 3 mm: beading CV along capillaries | 0.177 | 0.114 | 0.116 | 0.117 | 0.114 |
| Triton 3 mm: median grey | 63 (60 to 65) | 66.5 | 76 | 72 | 73 |
| Triton 3 mm: capillary ridges / V | 0.513 | 0.520 | 0.590 | 0.634 | 0.579 |
| PLEX 3 mm: median grey | 43 (39 to 45) | 63.5 | 75.5 | 70.5 | 71 |
| PLEX 3 mm deep: median grey | 19 (16 to 21) | 76 | 66 | 73.5 | 74 |

- My 68 for the stand-in at AngioVue is the number in the export designer's own `measured.json`
  ("grey levels: median", real 46, rendered 68, verdict misses, marked as depending on the network). So my
  rendering of that prototype reproduces the designer's, and the premise that both prototypes render 30 to 40 %
  too dark holds for the thin-volume prototype only (its designer: 27.5 against 46). The export prototype renders
  the same stand-in 48 % too bright. One network, two instruments, one too dark and one too bright: the network
  cannot be the cause of both. H1 (stand-in capillaries) is refuted as the common cause; H5 stands.
- On the designs' networks the export pictures are brighter still (capillaries of 6.0 to 6.8 um against 5.6 um).
- Real capillaries are dimmer (0.556 V), fewer (ridge length 7.1 against 9.7 to 10.2 mm/mm2) and more beaded
  (CV 0.177 against 0.115) than the export prototype draws. Hypothesis H7: what the export prototype lacks is a
  loss of slow or thin capillaries (it draws every lumen at full brightness whatever its speed); what the
  thin-volume prototype has too much of is exactly that loss plus the axial fill. Tests queued: export with its
  alternative flow response switched on (`flow_export.json`), also with speeds times 5; thin-volume with speeds
  times 5 and with speeds removed; the uniform-lumen series for both.

Also changed in the measurement code (before the thin-volume renderings were measured): every ridge and every
wide-vessel piece is now also read the way Mo 2016 read it (bicubic enlargement by 8, peak and trough of the
derivative), and the per-vessel readings are kept so that `insitu.py` can set them against the true lumen of the
network. All real and rendered pictures are measured again with this code (old files removed by the queue).

## 02:00 Both prototypes on AngioVue 3 mm, all eight 3 mm networks, three seeds (nominal)

Measured with the final code (74 of 74 synthetic checks pass). Median over pictures; real: ROSE-1, 39 pictures.

| superficial slab | real | thin-volume: stand-in / mesh / units / growth | export: stand-in / mesh / units / growth |
|---|---|---|---|
| median grey | 46 | 27 / 27 / 27 / 24.5 | 68 / 78.5 / 74 / 75.5 |
| capillary ridges / V | 0.556 | 0.300 / 0.382 / 0.458 / 0.450 | 0.639 / 0.702 / 0.739 / 0.682 |
| vessel density, fixed rule | 0.314 | 0.184 / 0.194 / 0.229 / 0.213 | 0.512 / 0.563 / 0.548 / 0.544 |
| skeleton length, mm/mm2 | 13.8 | 6.5 / 7.5 / 8.8 / 8.1 | 27.7 / 26.5 / 23.6 / 25.1 |
| zone: share of black pixels | 0.40 | 0.78 / 0.83 / 0.87 / 0.80 | 0.32 / 0.32 / 0.33 / 0.32 |
| beading of capillaries, CV | 0.177 | 0.169 / 0.173 / 0.173 / 0.169 | 0.114 / 0.116 / 0.117 / 0.114 |
| grain of wide vessels, CV | 0.098 | 0.141 / 0.146 / 0.137 / 0.144 | 0.095 / 0.097 / 0.105 / 0.091 |
| edge of wide vessels, 10 to 90 %, um | 20.2 | 19.4 / 19.8 / 21.6 / 20.8 | 18.7 / 21.3 / 18.7 / 22.3 |
| ridge width at half height, um | 20.9 | 19.8 / 20.0 / 21.3 / 20.7 | 18.6 / 19.6 / 21.4 / 19.7 |

- The real superficial slab lies between the two prototypes on every quantity that depends on how bright and how
  many the capillaries are: the thin-volume pictures are about 40 % too dark (27 against 46), the export
  pictures 50 to 70 % too bright. The thin-volume number on the stand-in (27) is its designer's (27.5).
- In the slab of both complexes the thin-volume prototype is near (median 64 to 68.5 against 67; ridges 0.59 to
  0.67 against 0.65; density 0.50 to 0.56 against 0.49); the export prototype is far (123 to 129; 0.78 to 0.88;
  0.81 to 0.83). Deep slab: thin-volume median 48 to 52 against 55 but ridges 0.44 to 0.49 against 0.67;
  export median 72 to 80, ridges 0.66 to 0.73.
- Instrument-only quantities: edges and widths of both are near; the export prototype has the real grain of
  wide vessels and the real zone, but capillaries that are too smooth; the thin-volume prototype has the real
  beading, but grainier wide vessels and a zone that is black (its pit is empty).

H6 confirmed on real pictures: read as Mo 2016 read them, the narrowest capillary ridge of a ROSE-1 picture
is 11.3 um wide (median of the 39 per-picture minima), and 11.4 to 11.9 um in the renderings of both
prototypes. A line one pixel wide reads 10/9 pixel = 11.0 um in a bicubic enlargement (tested). The "smallest
drawn width of 11 um" is the pixel of the 304 grid; it says nothing about beam or B, and both prototypes have it
once their pictures are read as Mo's were. The designers' "15 um against 11 um" came from noise-free phantoms
read without the pixel grid in mind. Typical real capillary ridges read 18.1 um by Mo's rule (5th percentile
13.2 um): wider than "lumen + 5.7 um" for a 5 to 6 um lumen, so Mo's mean widening does not describe the
typical capillary of an exported picture either.

## 02:25 Export prototype: lumen series in the eye, and my bench phantoms

Ran: `dark_export.json` (72 acquisitions: the six 3 mm design networks as built, capillary lumens times 1.2,
1.35, 1.5, every capillary 5, 6, 7, 8 um; AngioVue, and one seed each on Triton and PLEX), measured with
`measure_run.py`; `bench.py export mo su yao gao flow lumen` (own straight channels; 271 s).

Lumen series, AngioVue 3 mm superficial, export prototype (real: ridges 0.556 V, median grey 0.235 V,
density 0.314, skeleton 13.8 mm/mm2):

| capillaries | ridges / V (mesh, units, growth) | median grey / V | density | skeleton, mm/mm2 |
|---|---|---|---|---|
| as built (6.5, 6.1, 6.8 um) | 0.70, 0.74, 0.68 | 0.39 to 0.41 | 0.54 to 0.56 | 23.6 to 26.5 |
| all 5 um | 0.61, 0.66, 0.60 | 0.36 to 0.37 | 0.51 to 0.53 | 20.6 to 23.0 |
| all 6 um | 0.65, 0.71, 0.65 | 0.39 to 0.40 | 0.55 to 0.57 | 21.4 to 24.1 |
| all 8 um | 0.72, 0.78, 0.73 | 0.45 | 0.61 to 0.63 | 21.5 to 24.7 |
| times 1.5 | 0.78, 0.82, 0.78 | 0.48 to 0.49 | 0.63 to 0.66 | 21.1 to 24.7 |

- No lumen from 5 to 8 um brings the export prototype to the real AngioVue picture: at 5 um the ridges are
  still brighter than real (0.60 to 0.66 against 0.556), the median is 55 % too high and the density 65 % too
  high. Widening lumens moves every number further from real. For this prototype wider capillaries are the
  wrong medicine; its designer never said its pictures were too dark in the superficial slab (its own table:
  68 against 46).
- Triton 3 mm: nearer. All capillaries 5 um: ridges 0.50 to 0.56 (real 0.513), median 0.27 to 0.29 V (0.262),
  density 0.40 to 0.41 (0.335), skeleton 20 to 22 (15.7).
- Deep slabs read against the superficial plateau: real AngioVue 0.667 V ridges, export as built 0.69 to 0.73
  (near), but density 0.56 to 0.59 against 0.40. Real PLEX deep slabs are nearly empty by the fixed rule
  (density 0.07, median grey 0.09 V); both prototypes draw a dense mesh there. A deep export may have its own
  display scale in a real device, so "deep against superficial plateau" compares exports as they are, not signal.

Bench, export prototype (AngioVue 3 mm preset unless said):

- Mo 2016. Noise-free picture, derivative rule: widening +6.0 to +6.5 um for lumens of 14 um and more, +9.2 to
  +11.4 um below 10 um (slope -0.15 um per um), smallest width 15.0 um. Noisy pieces of 100 um: +5.4 um from
  14 um, +8.9 um below 10 um, smallest piece 12.0 um. Read as Mo read it (enlarged eight times): +5.3 and
  +8.5 um, smallest piece 12.5 um. The designer's numbers (+5.5, +7 to +11, 15 and 13 um) are reproduced. The
  widening is not independent of the lumen in this prototype: twice as large for capillaries as for arterioles.
- Su 2016. Channels of 8, 12, 24, 32 um against 64 um: nominal preset 0.61, 0.72, 0.88, 0.92; without the
  blur of the eye 0.71, 0.81, 0.92, 0.95; published 0.77, 0.84, 0.93, 0.94. Plateau at steps of 17.4 and 23.0 um
  against 11.5 um: 0.97 and 0.93 nominal (published 0.89, 0.84): a third to a half of the published loss.
- Yao 2021 (PLEX preset). Otsu width minus lumen, my field of five channels: +7.7 to +7.9 um at 10 um sampling
  (published +4.7), +14.4 to +14.7 um at 18 um sampling (published +4.2); at half height +5.3 to +6.2 um and
  +7.4 to +12.6 um. Misses, as the designer says (his +6.9 and +12.1).
- Gao 2016. Mean background against signal strength follows the published line exactly (it is built in);
  SD over mean is a constant 0.70 where the published line falls from 0.59 (S = 917) to 0.31 (S = 1217). Mean
  background over plateau at S = 1067 in the slab of all beds: 0.107 (published, raw decorrelation: 0.057).
- Flow. At nominal settings speed is not read: a capillary of 6 um at 0, 0.01 ... 3 mm/s reads 0.98 to 1.05 of
  the same capillary without a speed. An unperfused capillary (speed 0) is drawn at full brightness. With the
  prototype's alternative response switched on (alpha 2 per ms at 1.3 mm/s) a 6 um capillary reads 0.007,
  0.13, 0.32, 0.69, 0.85, 0.95, 0.98 of saturated at 0, 0.01, 0.03, 0.1, 0.2, 0.3, 0.6 mm/s (AngioVue); Triton
  0.005, 0.07, 0.20, 0.50, 0.72, 0.88, 1.0.
- Brightness against lumen, isolated noise-free capillary, ridge reading over plateau: AngioVue 3 mm 0.48,
  0.52, 0.58, 0.61 at 5, 6, 7, 8 um; Triton 3 mm 0.34, 0.38, 0.43, 0.48; PLEX 3 mm 0.42, 0.46, 0.51, 0.55;
  AngioVue HD 6 mm 0.38, 0.41, 0.43, 0.48; Triton 6 mm 0.21, 0.24, 0.28, 0.31; PLEX 6 mm 0.42, 0.47, 0.54, 0.58.
  In the rendered eye the ridges of the same lumens read 0.12 to 0.17 V higher (0.60 to 0.78): overlap of beds in
  a maximum projection, neighbours, speckle and the choice of ridge pixels add to a lone capillary. The real
  0.556 V is therefore not the brightness of a lone capillary either; the lumen that a real ridge stands for
  has to be read off renderings of a whole network, not off a phantom (H8).

H8 (new): the brightness of a ridge in a mesh exceeds that of the same capillary alone by 0.1 to 0.2 V, in both
prototypes and in real eyes; any statement "a lumen of x um reads y of the plateau" from a phantom is too low
by that amount for the picture. Test: `insitu.py` gives the brightness of rendered ridges by true lumen.

## 02:35 Export prototype: flow response switched on, and a grid of B and beam in the eye

Ran: `flow_export.json` (18 acquisitions; alpha 2 per ms; speeds as built and times 5), `flowd_export.json`
(12; flow response on and every capillary 5 or 6 um), seven `bgrid_*_export.json` (4 each; network of design
"mesh", seed 2001, every capillary 5, 6, 7, 8 um; B 0.20 to 0.63, beam 8.6, 12, 15 um). All measured with the
same code. AngioVue 3 mm superficial; real: ridges 0.556 V (dimmest tenth 0.407), median grey 0.235 V, density
0.314, skeleton 13.8 mm/mm2, beading CV 0.177.

| export prototype | ridges / V | dimmest tenth | median / V | density | skeleton |
|---|---|---|---|---|---|
| nominal (B 0.32, beam 8.6 um, no flow response), lumens as built | 0.68 to 0.74 | 0.57 to 0.59 | 0.39 to 0.41 | 0.54 to 0.56 | 23.6 to 26.5 |
| flow response on, speeds as built | 0.62 to 0.70 | 0.43 to 0.49 | 0.30 to 0.35 | 0.46 to 0.50 | 18.9 to 20.4 |
| flow response on, speeds times 5 | 0.66 to 0.73 | 0.52 to 0.55 | 0.38 to 0.40 | 0.54 to 0.56 | 20.9 to 23.1 |
| flow response on, every capillary 5 um | 0.55 to 0.61 | 0.40 to 0.42 | 0.27 to 0.30 | 0.41 to 0.45 | 16.1 to 18.1 |
| B 0.47, every capillary 5 um (mesh) | 0.53 | 0.42 | 0.29 | 0.44 | 19.2 |
| B 0.63, every capillary 5 um (mesh) | 0.49 | 0.37 | 0.27 | 0.37 | 15.3 |
| B 0.63, every capillary 6 um (mesh) | 0.52 | 0.41 | 0.29 | 0.42 | 18.9 |
| B 0.63, beam 12 um, every capillary 6 um (mesh) | 0.50 | 0.40 | 0.31 | 0.44 | 18.4 |
| B 0.20, every capillary 6 um (mesh) | 0.72 | 0.61 | 0.46 | 0.63 | 23.7 |
| B 0.32, beam 15 um, every capillary 6 um (mesh) | 0.63 | 0.53 | 0.46 | 0.65 | 22.0 |

- H7 half confirmed. The missing flow response is one of the two reasons why the export prototype is too
  bright: with it, and the speeds that the three designs give their capillaries (medians 0.18 to 0.31 mm/s),
  the dim tail of capillaries appears (dimmest tenth 0.43 to 0.49 against 0.57 to 0.59; real 0.41) and the
  ratio of dimmest tenth to median becomes the real one (0.69 to 0.76; real 0.73; nominal 0.83). The median
  ridge and the density stay too high. So the answer depends on the speeds of the network as much as on the
  instrument: with speeds five times higher the gain is gone.
- A wider beam does not help (brighter gaps, denser mask). A larger B does: B 0.63 with lumens of 5 to 6 um
  gives the real ridge brightness, dim tail and median within 15 to 25 %, and a skeleton of 15 to 19 mm/mm2.
  Su's chip gave B 0.32 at a step of 11.5 um and 0.63 only at 23 um, so this needs the bench check on Mo's
  widening for each B and beam (queued next: `bench.py export grid`).
- Density is the stubborn number. Anatomy (histology, the verified research table) puts 21 to 27 mm of
  capillary per mm2 in each plexus; the three designs have 20 to 23 mm/mm2 in the superficial slab; a real
  AngioVue picture shows a skeleton of 13.8 mm/mm2 by my rule (the device's own measure: about 15.5 per mm,
  Garrity 2017, from the same research table). The export prototype draws all of the network (24 to 26); the
  thin-volume prototype draws a third (7.5 to 8.8). A real instrument loses about four tenths of the length:
  this is the instrument's job (slow or thin capillaries below the threshold, neighbours merged), not a reason
  to thin the network (H9).

H9 (new): the gap between anatomical capillary length and the length an export shows is an instrument effect
that both prototypes miss in opposite directions. Tests: flow response and B in the export prototype (above);
speeds removed and speeds times 5 in the thin-volume prototype (queued).

## 02:40 The speeds of the networks against the speeds the flow response was built for

Read (no run): `work/network_stats.json` and the verified research files of this project
(`research/depth_flow_verified.md`, `research/imaging_verified.md`).

- Both prototypes turn a speed into a decay rate by alpha = 2 per ms times speed / 1.3 mm/s. The source of the
  2 per ms (Hwang 2023, as verified in the research file) is the mean healthy capillary, which is then more than
  99 % saturated at 3 ms; the research file says there is no published link from decay rate to mm/s.
- Red-cell speeds measured in human parafoveal capillaries with adaptive optics are 1.2 to 1.5 mm/s (range 0.3
  to 3.5; research table rows 34 to 40). The capillaries of the three designs have medians of 0.18 to 0.31 mm/s
  and a quarter of their length below 0.08 to 0.13 mm/s: four to seven times slower.
- So "flow response on, speeds as built" dims the designs' capillaries (g = 0.50 at 0.09 mm/s and 5 ms), and
  "speeds times 5" is what the published speeds would give: almost every capillary saturated. The flow response
  explains dim capillaries only if the networks' speeds are right and the published ones are not. I keep both
  cases in every table. For the judges of the capillary designs: their speeds are slow against adaptive optics.

Queue: thin-volume prototype on Triton and PLEX 3 mm (48 acquisitions, 26 s each), then the bench grid of B
and beam for the export prototype (now with noisy pieces read as Mo read them), then the thin-volume lumen
series with and without speeds.

## 02:45 Two real AngioVue 3 mm data sets do not agree with each other (H10)

Ran: `tables.py` with the Giarratano regions as a table of their own (real cut-outs of 91 x 91 px against the
same cut-outs of the renderings: fovea and four places beside it), `look_two_real.py` (a look sheet in the
restricted folder, because it shows ROSE-1 cut-outs beside the open regions).

Same rule, same cut-out size, same device and slab:

| superficial cut-outs | ROSE-1 (183 cut-outs of 39 scans) | Giarratano et al. (55 regions) | thin volume, designs | export, designs |
|---|---|---|---|---|
| median grey | 45 (32 to 51) | 64 (42 to 67) | 26 | 71 |
| capillary ridges / V | 0.593 | 0.681 | 0.43 | 0.73 |
| dimmest tenth of ridges / V | 0.424 | 0.516 | 0.27 | 0.59 |
| vessel density, fixed rule | 0.320 | 0.472 | 0.20 | 0.53 |
| skeleton length, mm/mm2 | 13.8 (9.2 to 16.2) | 22.3 (16.8 to 23.2) | 8.4 | 24.9 |
| distance to the nearest vessel, um | 20.3 | 14.5 | 37.8 | 15.0 |
| beading of ridges, CV | 0.176 | 0.166 | 0.174 | 0.119 |

- The two real sets differ by a factor of 1.6 in skeleton length and by 0.09 V in the brightness of
  capillaries: as much as the export prototype differs from ROSE-1. The Giarratano regions have the length
  that anatomy gives a plexus (21 to 27 mm/mm2); ROSE-1 has lost four tenths of it. ROSE-1 is 26 patients with
  Alzheimer's disease and 13 controls, the Edinburgh regions are from adults in mid-life: older eyes, weaker
  signal, fewer capillaries above the threshold. On the look sheet the ROSE-1 cut-outs have darker gaps,
  thinner meshes and dark patches; the Edinburgh ones a full bright mesh.
- So "real" for this device and slab is a range, and ROSE-1 is its dark, sparse end. Against the Edinburgh
  regions the export prototype at nominal is near on brightness, density and length (only its capillaries are
  too smooth); against ROSE-1 it is 50 to 70 % too bright. The thin-volume prototype is too dark against both
  (60 % against the Edinburgh regions).
- H10: what separates the two real sets is an acquisition quantity (signal strength, focus, age of the eye's
  media), not anatomy; a prototype should reach ROSE-1 from the Edinburgh look by lowering its signal
  strength, with the network unchanged. Test queued: both prototypes at lower signal strength on one design
  network (`signal_export.json`, `signal_physics.json`), measured like everything else.

## 02:52 Which B and which beam agree with Mo and with the brightness of real capillaries (export law)

Ran: `bench.py export grid` (20 pairs of beam and B; straight vessels of 3.6 to 38.7 um; noise-free pictures and
noisy pieces of 100 um read as Mo read them; 214 s), `bench_summary.py` (averages the widening over lumens
distributed as in Mo's sample: mean 14.2 um, SD 6.3 um), a first trial of `insitu.py` on one rendering per
prototype, and rank correlations inside the real sets.

| beam FWHM | B | widening, mean over Mo's lumens (published 5.7, two standard errors 0.4) | slope, um per um (published: none) | lone capillary of 5 / 6 / 7 / 8 um over plateau |
|---|---|---|---|---|
| 8.6 um | 0.15 | 9.2 | -0.07 | 0.62 / 0.66 / 0.69 / 0.73 |
| 8.6 um | 0.32 (nominal) | 6.3 | -0.15 | 0.48 / 0.53 / 0.56 / 0.61 |
| 8.6 um | 0.47 | 4.8 | -0.21 | 0.41 / 0.46 / 0.49 / 0.54 |
| 8.6 um | 0.63 | 3.8 | -0.26 | 0.35 / 0.40 / 0.44 / 0.49 |
| 11.8 um | 0.47 | 6.4 | -0.22 | 0.39 / 0.44 / 0.48 / 0.53 |
| 11.8 um | 0.63 | 5.1 | -0.28 | 0.33 / 0.38 / 0.41 / 0.47 |
| 15 um | 0.63 | 6.6 | -0.31 | 0.31 / 0.35 / 0.39 / 0.44 |
| 20 um | 0.63 | 9.4 | -0.34 | 0.27 / 0.31 / 0.34 / 0.39 |

- Mo's mean widening fixes a line, not a point: beam 8.6 um with B about 0.38, 11.8 um with 0.55, 15 um with
  0.75. Su's chip gives B 0.32 at this sampling step, so the short end of the line (the bench beam, B 0.32 to
  0.38) is the one that both bench papers allow.
- On that end, ridges of the rendered eye (mesh network, all capillaries one width) read 0.58, 0.62, 0.66, 0.69 V
  at 5, 6, 7, 8 um. The real 0.556 V of ROSE-1 then stands for a lumen of about 4.6 um, the brighter Edinburgh
  regions for about 6.5 um: between the red-cell column seen with adaptive optics (4.3 to 5.8 um) and the
  lumen of histology (6.9 to 8.3 um). With a beam of 11.8 um and B 0.55 ROSE-1 would need 6.6 um and the
  Edinburgh regions about 9 um; with 15 um more than 8 um. So in the picture-plane law: beam 8.6 to about 12 um,
  B 0.32 to 0.55, lumen 4.5 to 6.6 um agree with Mo's mean, Su's B and real ridges at once. The export
  prototype's nominal pair is inside; its excess brightness against ROSE-1 is a matter of 1 to 2 um of lumen or
  of signal quality, not of the law.
- No pair gives Mo's second finding, a widening that does not depend on the lumen: the slope is -0.15 um per um
  at nominal and only goes to zero where the widening is 9 um and more. A vessel thinner than the resolution is
  drawn about 15 um wide whatever its lumen, so thin vessels are widened more (+10 um at 3.6 um, +5 um at 39 um).
  273 segments with an SD of 3.2 um would have shown a slope beyond 0.06.
- In the rendered eye (first trial, one rendering each, lumens weighted like Mo's): export +8.8 um (SD 6.1, slope
  -0.31), thin volume +5.1 um (SD 3.8, slope -0.39). In the eye the export prototype widens more than on its
  phantom (neighbours and noise), the thin-volume prototype meets Mo's mean and SD. Both keep the slope.
- Inside each real set, the pictures with more skeleton length are the pictures with brighter capillaries: rank
  correlation +0.94 (ROSE-1), +0.92 (Triton), +0.92 (PLEX). In ROSE-1 they are also the sharper ones (edge of
  wide vessels -0.54) and the less beaded (-0.70). Length by a fixed rule measures how far the capillaries
  stand above the threshold, which is an instrument and acquisition matter (supports H9 and H10).

## 03:00 The Edinburgh regions measure like ROSE-1's slab of both complexes; signal strength does not explain the gap

Ran: `signal_export.json` (15 acquisitions of the export prototype at signal strength -0.2, -0.4, -0.6 log units,
with 10 um of defocus, and with 5 um capillaries at -0.4), measured; `rose_slab_tiles.py` (the same cut-outs of
91 x 91 px from each of the three ROSE-1 slabs, 183 per slab, measured with the rule for cut-outs; numbers
only, `work/rose_slab_tiles.json`).

H10 refuted for the export prototype. A weaker signal lowers its background (zone mean 0.032, 0.018, 0.003, 0 V;
black share 0.36, 0.43, 0.79, 1.0) and at -0.6 the whole picture (V 197 to 157), but capillaries keep their
brightness against V (0.677, 0.677, 0.675) and the skeleton its length (23.5 mm/mm2). Defocus of 10 um widens
ridges (21.5 to 24.2 um) and fills gaps; brightness 0.666. The export prototype has no acquisition setting that
leads from the dense real look to the sparse one. (Thin-volume prototype: queued.)

A better account of the two real sets (H11):

| cut-outs of 91 x 91 px | Edinburgh regions ("superficial") | ROSE-1 superficial | ROSE-1 deep | ROSE-1 both complexes |
|---|---|---|---|---|
| median grey / V | 0.323 | 0.235 | 0.322 | 0.318 |
| capillary ridges / V | 0.681 | 0.593 | 0.759 | 0.663 |
| dimmest tenth / V | 0.516 | 0.424 | 0.582 | 0.503 |
| gap beside a ridge / V | 0.177 | 0.137 | 0.202 | 0.191 |
| vessel density, fixed rule | 0.472 | 0.320 | 0.484 | 0.453 |
| skeleton length, mm/mm2 | 22.3 | 13.8 | 23.4 | 21.3 |
| distance to the nearest vessel, um | 14.5 | 20.3 | 14.0 | 15.4 |
| autocorrelation at 1 px, rows | 0.661 | 0.715 | 0.576 | 0.657 |
| spectrum centroid, cycles/mm | 16.9 | 15.6 | 20.6 | 17.6 |
| width of ridges, um | 20.8 | 20.9 | 20.2 | 21.3 |

- On every one of these the Edinburgh regions are the ROSE-1 slab of both complexes, not its superficial slab.
  The Edinburgh pictures show wide superficial vessels, so they are not deep slabs; they look like a slab that
  reaches deeper than ROSE-1's superficial complex (another slab rule or software version). I cannot tell from
  the pictures which rule either set used. Either way the difference between the two real sets is a slab
  matter, on the instrument's side of the interface, and "real AngioVue 3 mm superficial" spans a factor 1.6.
- Consequence for the two prototypes: the export prototype's superficial picture has the numbers of a real
  slab of both complexes (its own slab of both complexes is then far too full: density 0.81 against 0.49);
  the thin-volume prototype's slab of both complexes has the real numbers (density 0.50 to 0.56, ridges 0.59 to
  0.67) while each single slab is too dark and sparse.

## 03:15 Thin-volume lumen series; and the three ROSE-1 slabs are not on one display scale (H12)

Note: the queue runner reached its two-hour limit at 03:11 while it rendered `signal_physics.json`; I put the
job back and started the runner again (one process at a time as before). Nothing was lost; finished
acquisitions are skipped.

Ran: `dark_physics_1.json` (33 acquisitions: the 2001 networks of the three designs with speeds removed
("saturated"), lumens times 1.2, 1.35, 1.5, every capillary 5, 6, 7, 8 um; and with speeds: times 1.35, 6 um,
8 um), `flow_physics.json` (speeds times 5), `dark_standin.json` (both prototypes on the stand-ins: times 1.35,
1.5, all 7 um, all 8 um), all measured; `slab_union.py` and `slab_transfer.py` (ROSE-1 numbers only).

Thin-volume prototype, AngioVue 3 mm, ranges over the three designs (real ROSE-1 in the head):

| capillaries | superficial: median grey (46) | density (0.314) | skeleton (13.8) | both complexes: median grey (67) | density (0.488) |
|---|---|---|---|---|---|
| as built (6.1 to 6.8 um), their speeds | 24 to 27 | 0.19 to 0.23 | 7.5 to 8.8 | 64 to 68 | 0.50 to 0.56 |
| as built, speeds times 5 (the published speeds) | 30 to 33 | 0.24 to 0.26 | 9.1 to 9.5 | 71 to 75 | 0.60 to 0.63 |
| as built, no speeds (all saturated) | 31 to 37 | 0.25 to 0.26 | 9.3 to 10.2 | 74 to 77 | 0.62 to 0.66 |
| times 1.2, saturated | 38 to 44 | 0.29 to 0.33 | 11.9 to 14.1 | 82 to 86 | 0.71 to 0.74 |
| times 1.35, saturated | 43 to 50 | 0.34 to 0.38 | 14.7 to 17.4 | 89 to 93 | 0.76 to 0.79 |
| times 1.5, saturated | 48 to 56 | 0.38 to 0.44 | 17.0 to 20.6 | 96 to 101 | 0.80 to 0.82 |
| every capillary 8 um, saturated | 40 to 44 | 0.29 to 0.30 | 11.7 to 12.8 | 82 to 86 | 0.73 to 0.75 |
| stand-in as it is (5.6 um, no speeds) | 27 | 0.18 | 6.5 | 66 | 0.50 |
| stand-in times 1.35 | 37 | 0.24 | 9.2 | 82 | 0.73 |

- The designer's lumen experiment is reproduced to the grey level (stand-in: 27 to 37 at times 1.35).
- The slow speeds of the designs cost the thin-volume prototype 5 to 10 grey levels of the median; with the
  published speeds or none the designs' networks render at 30 to 37, against 27 for the stand-in. So the three
  designs are brighter than the stand-in by 3 to 10 grey levels, not by the 19 that are missing.
- To reach the superficial slab of ROSE-1 the prototype needs saturated capillaries of 8 to 9 um (lumens
  times 1.2 to 1.35): the upper edge of histology (6.9 to 8.3 um), far from the red-cell column (4.3 to 5.8 um).
  With them the slab of both complexes becomes 25 to 40 % too bright and half again too dense (0.71 to 0.79
  against 0.49). No single lumen fits the prototype to both slabs.
- The ridge reading fails as a capillary measure in this prototype below 6 um: at 5 um the ridges "read" 0.45 to
  0.50 V, more than at 6 um (0.38 to 0.41), because only arterioles and crossings are still found. The in-eye
  reading by true lumen (`insitu.py`) is the one to quote: 0.29, 0.32, 0.35 V at 6, 7, 8 um.

The same structural fault in the export prototype: wherever its single slabs come close (B 0.63, 5 um:
superficial 52, deep 49), its slab of both complexes stays too bright (77 to 80 against 67) and too dense
(0.62 against 0.49).

H12, measured on the 39 ROSE-1 scans: the slab of both complexes is not the plain maximum of the two single
slabs.
- Where the superficial slab is clearly the brighter one, the combined picture equals it (grey 50, 90, 130,
  170 become 51, 93, 139, 183). Where the deep slab is the brighter one, the combined picture is darker than
  it: 50, 90, 130, 170 become 39, 71, 105, 142. The deep export is shown about 1.25 times brighter than the
  same structures in the combined export.
- 9.2 % of the pixels are in the fixed-rule mask of a single slab and not in the mask of the combined slab
  (1.3 % the other way). In the thin-volume prototype the combined slab holds 12 to 15 % of pixels that are in
  neither single mask (replicas at full strength, removal applied to the deep slab only); in the export
  prototype 3 to 4 %. In both prototypes the combined picture is 1.03 to 1.04 times the maximum of the two.
- So a real deep slab read against the superficial plateau is inflated by about 1.25 (its capillaries at
  0.667 V are about 0.53 V on the common scale, like the superficial 0.556), and the "dim deep slab" of both
  designers (export: brightest structures 144 against 180; thin volume: ridges 0.46 to 0.49 against 0.667) is
  in good part a display factor that neither preset has. That miss is the instrument's, not the network's.

## 03:28 Bench, thin-volume prototype (my own phantoms)

Ran: `bench.py physics mo su yao gao flow lumen` (403 s in all), `bench_summary.py`. Also read on the same
footing as the export prototype's bench (02:25).

- Mo 2016 (AngioVue 3 mm preset; vessels at 62 um depth in its flat layer model). Noise-free picture: +10.9 um
  at 3.6 um, +5.3 um at 14.2 um, +4.5 um at 20 to 25 um, +5.3 um at 38.7 um; over lumens like Mo's +6.2 um (the
  designer: 6.5), read as Mo read it +5.7 um, slope -0.20 um per um. Smallest width 14.5 um (12.2 um without the
  export's smoothing; the designer: 15 and 13). With its nominal noise, pieces of 100 um read as Mo: +5.1 um over
  Mo's lumens, but with a slope of -0.50 and an SD of 5.4 um, because vessels of 3.6 to 5 um stand only 0.07 to
  0.11 of the plateau above their surroundings and their "width" is that of the noise (24 um). Smallest piece
  10.0 um.
- Su 2016 (its own channel phantom, 17 um deep). 8, 12, 24, 32 um against 64 um: 0.71, 0.79, 0.90, 0.93
  (published 0.77, 0.84, 0.93, 0.94; the designer: 0.735, 0.831, 0.928, 0.948). Plateau at steps of 17.4 and
  23.0 um: 0.99 and 0.98 (published 0.89, 0.84): the loss with sampling step is absent, as he says.
- Yao 2021 (PLEX preset). Otsu width minus lumen at 10 um sampling: +3.8 um noise-free, -1.0 um with nominal
  noise (published +4.7; the designer: +6.0); at 18 um sampling +8.1 and +2.7 um (published +4.2). Its wide
  vessels are no wider than their lumen at half height (30, 45, 75 um: +2.9, +0.7, -0.6 um). Not the designer's
  number: Otsu's threshold moves with everything else in the picture, and my field holds five channels and
  nothing else.
- Gao 2016. Mean background against signal strength: 0.20, 0.60, 0.81, 1.19, 1.34 of its value at S = 1067 in
  the pit (published 0.19, 0.59, 0.80, 1.20, 1.41): the rise is there. SD over mean at S = 917, 1067, 1217:
  1.66, 1.18, 0.94 in the pit of the slab of all beds, 0.76, 0.57, 0.48 in the whole-retina slab outside the pit
  (published 0.59, 0.39, 0.31; export prototype a flat 0.70).
- Flow. Speeds are read at nominal: a 6 um capillary at 0, 0.01, 0.03, 0.1, 0.2, 0.3, 0.6, 1 mm/s reads 0.00,
  0.08, 0.21, 0.56, 0.81, 0.92, 0.99, 1.00 of the same capillary without a speed (AngioVue, 5 ms); Triton 0.00,
  0.06, 0.16, 0.45, 0.70, 0.85, 0.98, 1.00; PLEX 0.00, 0.05, 0.15, 0.43, 0.68, 0.83, 0.97, 1.00. A capillary
  without flow is not drawn at all; one without a speed in the table (NaN) is drawn saturated.
- Brightness of a lone noise-free capillary of 5, 6, 7, 8 um over the plateau (ridge reading):

| preset | thin volume | export |
|---|---|---|
| AngioVue 3 mm | 0.18, 0.23, 0.28, 0.32 (bed at 62 um); 0.21, 0.28, 0.34, 0.40 (115 um); 0.17, 0.22, 0.26, 0.30 (157 um) | 0.48, 0.52, 0.58, 0.61 |
| Triton 3 mm | 0.15, 0.20, 0.25, 0.29; 0.16, 0.22, 0.28, 0.34; 0.12, 0.17, 0.21, 0.25 | 0.34, 0.38, 0.43, 0.48 |
| PLEX Elite 3 mm | 0.24, 0.32, 0.38, 0.44; 0.24, 0.32, 0.40, 0.47; 0.20, 0.27, 0.33, 0.39 | 0.42, 0.46, 0.51, 0.55 |
| AngioVue HD 6 mm | 0.13, 0.17, 0.21, 0.24 | 0.37, 0.41, 0.43, 0.48 |
| Triton 6 mm | 0.09, 0.12, 0.16, 0.19 | 0.21, 0.24, 0.28, 0.31 |
| PLEX Elite 6 mm | 0.25, 0.34, 0.42, 0.48 | 0.42, 0.47, 0.54, 0.57 |

  The same capillary of 6 um is 2.3 times brighter in the export prototype than in the thin-volume prototype on
  AngioVue 3 mm (0.52 against 0.23), 1.9 times on Triton, 1.4 times on PLEX. The thin-volume designer's "5 um
  0.24, 8 um 0.45" is 0.05 to 0.12 above my reading at every bed depth (0.17 to 0.21 and 0.30 to 0.40).

H5 confirmed on the bench and in the eye: the dim capillaries are the thin-volume instrument's (a round lumen
of 6 um fills a third of its 18 um axial gate). H13 (new): what real instruments add is signal in the tissue
under a capillary (its tail), which a slab projection picks up whatever the axial fill; the thin-volume
prototype's tail (1/e after 50 um of blood) gives a capillary almost none. Tests running: axial gate of 10 and
5 um, and a tail of 5 um, each on the uniform-lumen series (`gate10`, `gate5`, `gate5_b47`, `tail5`), and the
bench grid of gate and B.

## 03:38 Thin-volume prototype: axial gate, B and tail; signal strength

Ran: `signal_physics.json` (15 acquisitions), `gate5_physics.json`, `gate5_b47_physics.json`,
`gate10_physics.json` (4 each: design "mesh", seed 2001, no speeds, every capillary 5, 6, 7, 8 um),
`tail5_physics.json` (7), all measured; `bench.py physics grid` (nine sets of beam, gate and B; 600 s).

- Signal strength (H10) is refuted for the thin-volume prototype too: at -0.2, -0.4, -0.6 log units the plateau
  falls (184, 174, 95 grey) and the zone turns black, but capillaries keep their place against the plateau
  (ridges 0.37 to 0.45 V, skeleton 8.0 to 9.4 mm/mm2). Neither prototype has an acquisition setting that changes
  how bright capillaries are against wide vessels; only lumen, speed, B, beam and gate do.
- Axial gate, AngioVue 3 mm superficial, B 0.26, capillaries without speeds (real ROSE-1: median 46, density
  0.314, skeleton 13.8; slab of both complexes: 67, 0.488):

| gate | every capillary | superficial: median grey | density | skeleton | both complexes: median grey | density |
|---|---|---|---|---|---|---|
| 18 um (nominal) | 6 um | 34 | 0.23 | 8.4 | 69 | 0.57 |
| 18 um | 8 um | 44 | 0.30 | 12.8 | 82 | 0.73 |
| 10 um | 6 um | 47 | 0.29 | 11.0 | 86 | 0.66 |
| 10 um | 7 um | 54 | 0.35 | 15.3 | 95 | 0.73 |
| 5 um | 5 um | 53 | 0.30 | 11.0 | 94 | 0.63 |
| 5 um | 6 um | 62 | 0.37 | 16.0 | 107 | 0.72 |
| 5 um, B 0.47 | 6 um | 47 | 0.25 | 9.6 | 88 | 0.58 |

  The gate is the lever (H5 settled): with a gate of 10 um, capillaries of 6 um give the real superficial median
  and density; with 18 um they have to be 8 to 8.5 um. On the bench a lone 6 um capillary reads 0.23 of the
  plateau at 18 um, 0.35 at 10 um, 0.49 at 5 um (export prototype: 0.52); lowering B from 0.26 to 0.15 at 18 um
  does the same as the 10 um gate (0.33).
- Mo's mean widening does not choose between them: 5.0 um (gate 18, B 0.26), 5.8 (18, 0.15), 5.3 (10, 0.26),
  6.0 (5, 0.26), 4.5 (5, 0.47), all within 1.2 um of the published 5.7; a beam of 15 um gives 9.5 um and is out.
  The slope is -0.28 to -0.77 um per um everywhere (Mo: none).
- In every one of these the slab of both complexes is too bright by a quarter to a half when the superficial
  slab is right. This is the structural fault of 03:15 again, not a matter of gate or lumen.
- H13 is not supported in this prototype: with a tail of 5 um instead of 50 um the superficial slab as built
  goes from 24 to 27 grey levels to 29 to 30, the deep slab from 48 to 50 to 55 to 58. I did not find out why
  the tail does so little for capillaries in its superficial slab.

State of the hypotheses: H1 (stand-in capillaries cause the darkness) refuted; H5 (the thin-volume instrument's
axial fill does) confirmed; H7 and H9 (the export prototype loses nothing and draws too much) confirmed against
ROSE-1, not against the Edinburgh regions; H6 (Mo's 11 um is the pixel) confirmed; H8 (a ridge in a mesh is
brighter than a lone capillary) confirmed, about 0.1 V; H10 (signal strength) refuted; H11 (the two real sets
differ like one slab and two) stands; H12 (deep exports are shown 1.25 times brighter) measured; H13 not
supported. Queue now: real 6 mm pictures, then 36 thin-volume renders of 6 mm fields (about 75 minutes).

## 04:02 Mo's study done inside the rendered eye; ridges by true lumen and by speed

Ran: `insitu.py` (all nominal 3 mm renderings of the designs' networks, three seeds; 260 s): every ridge and
wide-vessel piece that my code finds is given the lumen and speed of the vessel under it.

- In Mo's slab (both complexes), weighted to Mo's lumens: thin volume +5.4 um (SD 5.9; apparent widths mean
  19.7 um, smallest 10.9 um: Mo's 19.9 and 11), export +11.3 um (SD 8.5; apparent mean 24.7 um). Superficial
  slab: thin volume +5.1 (AngioVue), +4.7 (Triton), +5.7 (PLEX); export +8.8, +6.0, +9.9. So the bench flattered
  the export prototype: in a picture as full as its own, a vessel's flanks do not fall before the next vessel,
  and the widening doubles. Both keep a slope (-0.23 to -0.66 um per um) that Mo did not find.
- By true lumen, AngioVue 3 mm superficial (median brightness of the ridges over V): 5 um 0.23 / 0.60, 6 um
  0.27 / 0.64, 7 um 0.30 / 0.68, 8 um 0.34 / 0.71, 10 um 0.48 / 0.80, 14 um 0.63 / 0.88 (thin volume / export).
  Real ridges: 0.556 (ROSE-1). The same real number means "a capillary of 4 um" to one prototype and "a vessel of
  10 to 13 um" to the other.
- By speed: the thin volume finds 35 ridges on capillaries slower than 0.05 mm/s where the export prototype
  finds 814 (0.9 % against 10.8 % of all capillary ridges; such capillaries are 7 to 17 % of the designs'
  capillary length). Slow capillaries are missing from the thin-volume picture, not dimmer in it.

Dropped from the queue to save time: the Cardiff pictures (a second Triton software, not in the list of the
task), the false-alarm renders of the thin volume at 6 mm, one of two cost runs at 6 mm.
Queue now: 36 thin-volume renders of 6 mm fields (about 75 minutes, 2.2 GB peak, nothing beside them), then
slab rules, renders without motion and more seeds for the line detector, then timings.

## 04:32 6 mm fields: real pictures and both prototypes

Ran: `measure_run.py real` on the Edmond controls (80 superficial, 79 deep), OCTAGON 6 mm (36 eyes) and AROMA
6 mm (144 scans, 95 graded Good; 949 s); the 36 thin-volume renders of the four 6 mm networks (three seeds, three
presets; 53 to 100 s each, peak 2.1 GB, alone on the machine as far as my jobs go), measured; `tables.py`.

Superficial slab, real / thin volume / export on the designs' networks:

| device | median grey | ridges / V | density | skeleton, mm/mm2 |
|---|---|---|---|---|
| AngioVue HD 6 mm (Edmond) | 45 / 33 to 35 / 86 to 95 | 0.49 / 0.50 to 0.51 / 0.73 | 0.29 / 0.25 to 0.28 / 0.62 to 0.67 | 8.1 / 6.4 to 7.1 / 20.6 to 23.1 |
| Triton 6 mm (OCTAGON) | 65 / 45 to 47 / 83 to 91 | 0.51 / 0.54 to 0.58 / 0.64 to 0.66 | 0.33 / 0.26 to 0.29 / 0.52 to 0.58 | 9.4 / 5.8 to 6.5 / 13.7 to 15.5 |
| PLEX Elite 6 mm (AROMA) | 79 / 46 / 74 to 80 | 0.72 / 0.60 to 0.66 / 0.78 to 0.79 | 0.68 / 0.38 / 0.69 to 0.72 | 30.4 / 15.5 to 16.4 / 28.4 to 29.3 |

- At 6 mm the two do not bracket the real pictures in the same way on every device: the thin volume is near the
  sparse, dark AngioVue HD pictures (the export prototype is twice too bright there), the export prototype is
  near the bright, dense PLEX pictures (the thin volume shows half the density), Triton lies between.
- Deep without removal (Edmond): copy of wide vessels 0.48 real, 0.66 thin volume, 0.29 export; correlation with
  the superficial slab 0.32, 0.62, 0.35.
- The thin-volume Triton deep slab is nearly empty at 6 mm as at 3 mm (density 0.01 against 0.41): its slab holds
  the deep bed only and its capillaries are dim.
- Counting every quantity of every slab: on the 428 that the instrument alone decides the thin volume is near on
  332 and the export prototype on 324; on the 493 that also depend on the network, 169 and 249.

Next: slab rules of one device applied to the other's presets, renders without motion and more seeds for the
line detector, timings; the runner will reach its two-hour limit at 05:12 and has to be started once more.

## 04:45 Slab rules, and the thin-volume lumen series on Triton and PLEX

Ran: `slabrule_export.json` (12), `slabrule_physics.json` (6), `dark_physics_2.json` (12), measured.

- Each prototype with the other's slab rule (Triton and PLEX 3 mm): the export prototype's superficial slab
  goes from 72 to 76 to 105 to 107 grey levels when it is given the intermediate bed (real 63 and 43); the thin
  volume's goes from 38 to 44 down to 28 to 30 when the intermediate bed is taken out. The slab rule moves a
  slab as much as the instrument does, so which beds a device shows cannot be read off pictures before the
  brightness of a capillary is settled.
- Thin volume on Triton 3 mm without speeds: 53 to 56 (real 63; as built with speeds 38 to 44), density 0.31 to
  0.32 (real 0.335). With its 8 um gate the Triton preset is not dark by axial fill; there the darkness is the
  designs' slow speeds. PLEX 3 mm stays at 30 to 37 against 43 with any lumen.

## 04:58 Line detector validated, timings, and everything assembled

Ran: `nomotion_export.json` (27), `moreseeds_export.json` (54), `nomotion_physics_3.json` (18),
`moreseeds_physics_3.json` (36), all measured; `lines_validation.py` (92 s); six timing jobs (`cost*.json`, single
clean runs); then `tables.py`, `darkness.py`, `experiments.py`, `bench_summary.py`, `claims.py`, `final_rows.py`,
`charts.py`, `make_sheets.py`, `write_report.py`, `assemble.py`, `final_output.py`. The queue is empty; nothing
of mine is running.

- Detector on planted lines: a bright line is found always from a share of 0.2 to 0.4 of the way to the plateau,
  in part at 0.1, never below; a break of 2 px and more in 8 or 9 of 10, a break of 1 px in 1 of 10. On renders
  without motion it reports nothing, except 0.5 per picture in the thin-volume PLEX preset, whose row offsets
  are in the picture. Of the export prototype's 218 planted breaks 90 are under one pixel and leave no trace.
- Rates per picture along rows, real / thin volume / export: AngioVue 3 mm 0.31 / 0.44 / 0.19; AngioVue HD 6 mm
  0.34 / 0.33 / 0.17; Triton 3 mm 0.97 / 0.31 / 1.69; Triton 6 mm 1.31 / 0.33 / 2.17; PLEX 3 mm 0.58 / 0.58 /
  0.17; PLEX 6 mm 0.54 / 0.25 / 0.08. Along AngioVue 3 mm columns 0.33 / 1.00 / 0.24. Within two standard errors
  of the real rate in 9 of 12 cases (thin volume) and 8 of 12 (export).
- Timings, single runs on the stand-ins: thin volume 7 to 8 s and 0.84 GB at 3 mm, 18 to 25 s and 1.54 GB at 6 mm
  (PLEX); export 0.9 s per acquisition once the scene exists (2.6 s with it) and 0.37 GB at 3 mm, 1.6 to 7.8 s and
  0.67 GB at 6 mm. On the designs' networks, which hold five times the segments: thin volume 18 to 43 s at 3 mm and
  43 to 70 s at 6 mm, peak 2.1 GB at 6 mm (above the 2 GB asked of one process; I ran nothing beside it); export
  2 to 20 s and under 1 GB.

Where things are (all under `design/judging_instrument/`): `measure.md` (the report), `measure.json` (every
number), `measure_log.md` (this log), `measure_code/` (the code), `sheets/` (open sheets and charts),
`work/` (renders, per-picture results, tables). Sheets that show a ROSE-1 picture are in
`restricted/_sheets/judging_instrument/` only.

Final state of the hypotheses: H1 refuted (the stand-in's capillaries are not the cause of the darkness); H3
half true (the export prototype uses no speeds at nominal, the thin volume does); H5 confirmed (axial fill of
capillaries in the thin volume: gate 18 um); H6 confirmed (Mo's 11 um is the pixel); H7 and H9 confirmed against
ROSE-1 (the export prototype loses no capillaries and shows the whole anatomical length), not against the
Edinburgh regions; H8 confirmed (a ridge in a mesh reads about 0.1 V above a lone capillary); H10 refuted
(signal strength changes nothing between capillaries and wide vessels in either prototype); H11 stands (the
Edinburgh regions measure like ROSE-1's slab of both complexes); H12 measured (real deep exports about 1.25
times brighter than in the combined slab); H13 not supported (a shorter tail does not brighten the thin
volume's capillaries).

## 05:03 The table that is handed back, and a last check of the rules

- Ran `final_rows.py`, `write_report.py`, `assemble.py`, `final_output.py` once more. The table handed back to
  the workflow has 100 rows (11 quantities for each of the six superficial slabs, 7 for the Edinburgh regions,
  3 for each of nine deeper slabs); of these the thin volume is nearer in 24, the export prototype in 30, 17 are
  ties and in 29 neither is near. The full tables (17 device slabs, every quantity) are in `measure.md`
  section 2 and in `measure.json`.
- Checked what I stored: the per-picture results of ROSE-1 (`work/measured/real__angiovue_3mm.jsonl`, 300
  records: 117 pictures and 183 cut-outs) hold single numbers only, no list and no array; no `.npy` or `.npz`
  of a real picture exists; pictures that show a ROSE-1 image lie only in
  `restricted/_sheets/judging_instrument/` (9 files). `work/look_try_*.png` show renderings only.
- Nothing of mine is running; the queue is empty.

## 05:07 Last reading of the summary against the tables

- Recounted from `work/tables/main.json` on how many quantities each prototype is near: 332 (thin volume) and
  324 (export) of 428 that the instrument alone decides, 169 and 249 of 493 that also depend on the network,
  over 16 device slabs. The numbers of the summary stand.
- Three statements of the summary were wider than the tables allow, and I narrowed them in `measure.md` and in
  the verdict: (a) the thin volume has the real beading of capillaries (CV along the course) on AngioVue and on
  PLEX Elite at 3 mm, near in 4 of 7 real sets against 2 for the export prototype; on Triton both are too
  smooth, and on PLEX Elite 6 mm the thin volume is too beaded; (b) the export prototype has the real grain of
  wide vessels at 3 mm only; at 6 mm both are too grainy; (c) "the real zone background" was true of the export
  prototype on AngioVue 3 mm only (share of black pixels in the zone 0.32 against 0.40 real and 0.83 in the thin
  volume); over the six superficial slabs each prototype is near on four, so I dropped it as an advantage and
  kept the size of the zone at 3 mm (0.29 to 0.30 mm2 against 0.28 to 0.51 real; thin volume 0.85 to 0.89).
- Added to the verdict that the thin volume is the nearer one on the deep slab of PLEX Elite 3 mm, which is
  nearly empty in real exports (density 0.07; thin volume 0.02, export 0.54).
- In the table that is handed back, the evidence from the lumen series is now written on the superficial slab
  only (it had been repeated on the deep and combined slab of AngioVue 3 mm, where it does not apply), the
  spread of the real pictures is named (quartiles) and so is the unit of every distance (real SDs; standard
  errors for the rates of line events).
