# Running log: the renderer through which the round 2 designs are judged

Kept by the agent that builds `round2/judging/render/`. Times are UTC on 2026-12-03, read from the clock.
Newest entries at the bottom. Each entry: what was looked at or run, what was expected (H: hypothesis),
what came out (R: result), what follows. Everything I write is under `octa/round2/judging/render/`
(module and tests at the top, numbers in `out/`, sheets in `sheets/`, scratch in `work/`); a picture that
shows a ROSE image would go under `octa/restricted/_sheets/round2_judging/` and nowhere else.
`OCTA/` stands for `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`.

## 09:15 Start: what is on disk

Read in full: `e3_core_chain.py`, `e6_slab_rule_display.py`; `spec_work/LOG.md` (all entries, 05:38 to 07:12);
`instrument_spec.md` sections 0 to 4 and 6; `spec_attack.md` (all 27 faults and sections 3 to 5); the answers'
running log `answer_work/LOG.md` (to its entry of 09:11) with `chain2.py`, `a4_compose.py`, `x4_presets.py`;
the attacker's `chain.py` and `x13b_triton_display.py`; `measure_code/measures.py`, `realdata.py`,
`measure_run.py`, `render_lib.py`; the export prototype's `instrument.py` (noise, tails, removal, display);
`kit/interchange.py`; the three READMEs of the round 2 prototypes; the coordinator's notes of 05:55, 07:30,
07:40 and 08:10; `restricted/README.txt`; `eval/splits.json`; `data/inventory_checked.md`; the continuity
work's log and `cont_measures.py` (floor measures).

State of the specification at 09:20: `design/instrument_spec.md` is byte-identical to `instrument_spec_v1.md`
(md5 13482388...), the version that was attacked; `spec_answers.md` does not exist. The answers' log says
where the final text is heading (looks counted by the height of a lumen, an A-scan sees the first 8 looks of
blood; the tail as a second speckled projection of the cells above; the gain of a slab on its in situ flow
only; a white per picture for Triton), with numbers, but the text is not written. So the renderer is built on
the chain "as it stands in the experiments" (E3, E6), with the parts that E3 and E6 never ran (floor, tails)
taken in the form that the attack and the answers' runs found sound, and each such choice is logged here.
I look at the specification again before the report is closed.

Networks found (exchange format of `kit/interchange.py`, checked by `work/peek_nets.py`):

| design | prefix of eye 6001, 3 mm | segments | columns beyond a, b, radius, kind, bed, flow, speed | margin | layer file |
|---|---|---|---|---|---|
| lobules | `round2/lobules/networks/6001_fovea3mm` | 198,447 | role, unit, link | 0.4 mm | x, y, z_nfl_gcl, z_gcl_ipl, z_ipl_inl, z_inl_opl, z_opl_onl, z_rpe (20 um grid) |
| sprouts | `round2/sprouts/networks/eye6001_3mm_fovea` | 155,542 | role, unit, link | 0.4 mm | the same arrays, on a grid 1 mm wider |
| fitted (not delivered; first file 09:15) | `round2/fitted/networks/6001_fovea3mm` | 265,699 | role, unit, link | 0.6 mm | the same arrays |
| units, round 1 | `design/units/networks/2001_fovea3mm`, `57_fovea3mm` | 173,998 | role, unit, link | 0.6 mm | the same arrays |

All four: node index 0..n-1, depth in mm (0.010 to 0.168), speed and flow NaN in the three round 2 designs
(solved in units), kind 1 / 2 / 3, bed 0 to 4, capillary lumens 6.3 to 6.7 um (median diameter). No file has
`z_ilm`, `strand`, `tree_segment`, `format_version`: they are version 0 of the kit, not version 1 of the
capillary specification. The judge's bed-coded copies of round 1 (`judging_instrument/work/nets/`: mesh, units,
growth of eyes 2001 and 57), on which E3 and E6 ran, have a, b, radius, kind, bed, flow, speed only.

Decisions taken before any code (each can be revisited; the reasons are here so that they can be attacked):

- D1 **Slabs by bed, through the judge's bed coding.** The task asks for slabs "by the bed rule of the device".
  E3 and E6 did exactly this by rendering the judge's bed-coded copy of a network (`render_lib.bed_coded`:
  every piece keeps its place in the plane and its own offset from the local centre surface of its bed, the bed
  centres are put at 14 / 62 / 115 / 157 um, the foveal pit is taken out; vessels between beds are mapped
  piecewise linearly) and cutting flat: AngioVue and Triton at 102 and 190 um, PLEX Elite at 140 and 200 um.
  The renderer does the same to any network it is given, with a copy of that function. A wide vessel still
  shows in the deeper slab where its lumen reaches below the cut (fault 2 of the attack; small at 3 mm).
- D2 **Two modes.** `mode="experiment"` is E3 / E6 to the letter (their noise, their display, their random
  streams), kept so that the tables can be reproduced; `mode="judging"` (default) has the floor, the tails and
  the display decided below. The core (cells, beam, law, speckle per cell before the maximum) is one code path.
- D3 **The loss is a per-segment weight** that enters as E3's flow weight does (the "moving" coverage), so the
  step can be exchanged without touching the chain: `LOSS_RULES[name](strands, number) -> weight per strand`.
  Strands are found from the graph (chains of capillary pieces through nodes of degree 2), the same for every
  network; the hash is of the strand's place in the tissue (its node of smallest x, then y, in 0.1 um, and its bed).
- D4 **No motion at all**: no events, no lines, no blinks, no row gains; nothing to switch on.

## 09:36 The core, checked against the stored pictures of E3 and E6

Wrote `octa_render.py` (network check, bed coding, strands and their hash, occupancy, beam and law, speckle and
projection, floor, display, labels, registration, command line). `_occupancy`, `_sample`, `_signals` and the
speckle are copies of `e3_core_chain.py` / `e6_slab_rule_display.py` with the device as an argument.

H: in `mode="experiment"` with the experiments' seeds the module gives the stored PNGs of E3 and E6 exactly,
because nothing in the arithmetic or in the random streams differs.
R: confirmed, pixel for pixel (`work/try_e3.py`, `work/try_e6.py`; network `units_2001_3` of the judge's cache):

| experiment | setting | pictures compared | largest difference (grey) | pixels that differ |
|---|---|---|---|---|
| E3, AngioVue | c45_ind (saturated), seeds 1, 2, three slabs | 6 | 0 | 0 |
| E3, AngioVue | c45_ind_flow (flow response), seeds 1, 2 | 6 | 0 | 0 |
| E6, Triton (AngioVue's cut, ceiling at the 96th percentile, deep gain 1.25, JPEG 75, flow) | seeds 1, 2 | 6 | 0 | 0 |
| E6, PLEX Elite (Zeiss rule, local background 0.35 x 6 px, flow) | seeds 1, 2 | 6 | 0 | 0 |

So the tables of E3 and E6 are not only met within the spread between seeds: the same pictures come out, and
the measured tables follow (run in `reproduce_experiments.py`, below). Cost seen here: occupancy 11 to 18 s for
87,000 pieces (with a second, weighted coverage), beam and law 3 to 10 s, an acquisition 0.3 to 1.1 s, 0.52 GB.

Bed coding (`work/try_bedcode.py`): my copy of the judge's function applied to `design/units/networks/2001_fovea3mm`
gives the depths of his cached `units_2001_3` to 1e-14 um. Share of piece ends that the coding had to pull into the
range of their bed: nerve fibre bed 0.23 (units 2001), 0.25 (lobules 6001), 0.34 (sprouts 6001), 0.27 (fitted, as
it stood at 09:35); superficial 0.02 to 0.04; intermediate 0.03 to 0.08; deep under 0.004. The nerve fibre bed is
the one whose pieces lie farthest from a smooth surface in every design, round 1 included.

Strands (`strands()`: capillary pieces chained through nodes of degree 2): units 2001 13,357 strands of 134,666
capillary pieces; lobules 6001 21,130 (median 49 um, mean 65 um); sprouts 6001 20,173 (52, 70 um); fitted 34,399
(40, 55 um). The designs' own `link` column cuts finer in sprouts (33,030) and fitted (130,263) and equally in
lobules (21,130), which is why the renderer does not use it. Strands of the nerve fibre bed are long in every
design (median 0.48 to 0.50 mm): the loss takes or leaves a whole radial capillary.
A bed-coded copy of the judge's cache has two nodes of its own per piece, so it has no graph and every piece is
its own strand: the loss is refused on such a copy.

## 09:40 Real references (development parts only), and what they say about each display

`instrument_stats.py` (the judge's `measure_scan` with three additions that the floor is set on: single hot
pixels in the core of the zone, a ring at the edge of the zone, the top of the grey scale; tested on synthetic
pictures in `test_render.py`) and `real_reference.py` -> `out/real_reference.json` (statistics of each set,
never one entry per picture): ROSE-1 the 30 scans of the training folders (numbers only; an assertion refuses
a test path), Giarratano regions 1 to 30, OCTAGON 36 eyes, AROMA 109 scans graded Good. 2.7 s, 71 s, 77 s, 157 s.

R: the open-set numbers agree with those the specification quotes (Triton superficial: ridges 0.513 V, beading
0.159, grain of wide vessels 0.062, median 0.262 V, skeleton 15.7 mm/mm2, gap beside a ridge 0.159 V; V and
99th percentile both 239). ROSE-1 on its training scans alone: V 197, 99th percentile 209.5, ridges 0.563 V,
beading 0.176, grain 0.099, median 0.239 V, density 0.326, skeleton 14.05 mm/mm2 (quartiles 11.98 to 15.58),
zone core mean 0.025 V, SD 0.034 V, black share 0.373.

Four things I had not expected:

1. **ROSE-1 pictures use about 223 grey levels (quartiles 216 to 233), not 84.** The specification has `levels`
   84 for AngioVue "F: grey levels used by ROSE-1 and Edmond pictures". Not so for ROSE-1 by the judge's own
   `grey_levels_used`. The renderer quantises to 256 levels on AngioVue.
2. **Single hot pixels are a property of Triton only.** In the core of the zone, pixels of at least 0.15 V that
   no neighbour reaches half of: Triton 3.1 per 1000 pixels (quartiles 1.4 to 4.6; 1.7 % of the pixels reach
   0.15 V at all), AngioVue 0 (0 to 0.4; 1.2 % reach 0.15 V), PLEX Elite 0 (20 % reach 0.15 V: its floor is a
   pedestal). So bright noise comes in clumps on AngioVue and as lone pixels on Triton: the statistic sets the
   correlation length of the noise field (with the autocorrelation at one pixel: 0.55, 0.43, 0.64 along rows).
3. **PLEX Elite's black pixels are not in the zone.** Black share of the picture 0.20, of the zone core 0.008, of
   the ring at its edge 0.03; zone mean 0.108 V. The zone is a pedestal and the ground between vessels is black:
   the local background subtraction does that (it takes most where vessels are near), as the specification says.
4. **The two real AngioVue sets differ by half in how full they are.** Regions of 91 px cut the same way, same
   measure (`region_only`): beside the zone ROSE-1 training scans show 14.7 to 16.2 mm/mm2 of skeleton (density
   0.33 to 0.36), Giarratano's regions 22 to 23 (density 0.48). (From the judge's stored rows, training keys only;
   measured again by `angiovue_regions.py`.) So for AngioVue "the real amount" is a range from 14 to 22, and a
   render with every capillary and one after a loss are both inside it at opposite ends.

On the Triton display (fault 7 of the attack; the answers' log 09:10). The real histogram of the top of the scale
(per picture: 0.26 % of the pixels at grey 238 to 241, 0.87 % above 241, 0.22 % at 255; V = 99th percentile = 239)
is what a straight display gives that puts the 99th percentile of each picture at 240 and clips at 255, if the
cores of wide vessels are the brightest 2 % of the picture with a grain of 0.06 (my arithmetic: a normal spread
of 15 grey about 239 puts 0.9 % of all pixels above 241 and 0.28 % at 255). So the attack's display is the right
one and no ceiling or shoulder is needed; what the chain has wrong on Triton is the grain of wide vessels (0.11
against 0.062) and speckle peaks on capillaries that outshine the plateau, and with them V sits at 0.88 of the
99th percentile where real pictures have 1.0. D5: **Triton: white per picture (99th percentile of the superficial
picture at grey 240), clip at 255, JPEG 75; no ceiling.** The E6 display with its ceiling stays in
`mode="experiment"`. AngioVue and PLEX Elite: a fixed white, set so that the plateau V of wide vessels has its
real grey level (V is decided by the display and the wide vessels alone; the 99th percentile also by how many
bright pixels the bed adds, so it is not fitted on).

## 09:48 First calibration of AngioVue (`calibrate.py`, version 1 of its steps) and what it showed

Networks: round 1 "units" for eyes 9001 to 9004, built from an unchanged copy of its files on the pinned engine
(`units_ref/make_units.py`; 164,000 to 185,000 pieces, 12 to 16 s each). Noise seeds 1 and 2.

Loss (rule "threshold": a strand whose hash is below the number is not shown), skeleton of the superficial
picture: 19.1 mm/mm2 with every capillary, 17.3 / 15.6 / 13.7 at 0.15 / 0.30 / 0.45; real median 14.05 ->
number 0.425. Triton (white per picture): 18.3 with every capillary, 16.7 / 15.1 / 13.4; real 15.73 (quartiles
14.3 to 16.6) -> 0.237.

Floor, AngioVue (Nelder-Mead on the misses in real SDs; plateau and zone of each picture held during a fit):
- zone core met to 0.1 SD with inner scale 0.0334 (start 0.0381), cells 1.33 (1.91), correlation 0.72 px (0.6):
  mean 0.025 V, SD 0.034, black 0.37, 95th percentile 0.093, autocorrelation 0.545, no single hot pixel.
- H: the residue of tails of the specification (0.55) gives the real copy of wide vessels in the deep slab.
  R: refuted in this chain. The fit ran to the lower bound twice (0.069, then 0.009): any residue leaves a
  bright copy, because under a trunk the residue (0.3 V) fills gaps that hold only noise (0.1 V) beside it.
  With no residue the copy is -0.01 to -0.03 (real -0.06, SD 0.15).
- **The ring and the ground are too dark, and the fit of one number could not mend it**: ring at the edge of the
  zone mean 0.031 V (real 0.051), black share 0.33 (0.18); grey beside a ridge 0.124 V with every capillary and
  0.094 V after the loss (real 0.135, SD 0.015); median grey 0.249 V and 0.146 V (real 0.239, SD 0.021).
  `cells_per_um` stayed at its start (0.047): Nelder-Mead in one dimension stalled on a flat, noisy cost. To do:
  a grid, with the grey beside a ridge among the targets.
- The all-or-nothing loss meets skeleton (14.1) and density (0.293 against 0.326) and leaves the median grey 4.4
  real SDs low. Real pictures have the skeleton of the lossy render and the median of the full one. Either the
  tissue floor is much higher than the pit's (the slab is 110 um = 22 cells thick; the start value gives 6.5
  cells), or lost capillaries are dim and not gone. Experiment L (`work/exp_loss_family.py`) tries both.
Stopped the batch after AngioVue (kept as `out/calibration_v1_angiovue_3mm.json`) to run experiment L first.

## 10:07 Experiment L: all-or-nothing against graded weights; cells of noise per um of tissue

`work/exp_loss_family.py` -> `out/exp_loss_family.json`. AngioVue, units eyes 9001 and 9003, noise seeds 1 and 2,
the floor of the first calibration with the inner zone's `cells_per_um` at 0.047 (start), 0.2 (one cell per 5 um:
the cells that the slab really has) and 0.4; seven forms in one scene per eye. Judge's `measure_picture` on the
superficial picture, median of the four pictures. Real: ROSE-1 training scans (SD between pictures in brackets).

H1: at the same skeleton length a graded weight (dim capillaries) is nearer to real pictures than an
all-or-nothing one (gone capillaries) in median grey and in the grey beside a ridge.
H2: more cells per um raise the grey beside a ridge and the ring at the edge of the zone to the real level.

| form (cells per um 0.047 unless said) | skeleton | density | median / V | beside a ridge / V | ridges / V | dimmest tenth | black share | ring mean / V | ring black |
|---|---|---|---|---|---|---|---|---|---|
| real | 14.05 (2.8) | 0.326 (0.043) | 0.239 (0.021) | 0.135 (0.015) | 0.563 (0.047) | 0.410 (0.039) | 0.018 (0.005) | 0.051 (0.022) | 0.18 (0.10) |
| every capillary | 19.1 | 0.382 | 0.243 | 0.117 | 0.546 | 0.408 | 0.009 | 0.027 | 0.33 |
| all or nothing, 0.425 of the strands gone | 14.3 | 0.304 | 0.146 | 0.095 | 0.537 | 0.391 | 0.013 | 0.029 | 0.34 |
| ramp (weight = hash / 0.6, at most 1) | 13.8 | 0.299 | 0.173 | 0.103 | 0.528 | 0.356 | 0.010 | 0.030 | 0.32 |
| graded: 1 - exp(-exp(z) / 0.5) | 14.2 | 0.307 | 0.194 | 0.108 | 0.514 | 0.355 | 0.010 | 0.031 | 0.30 |
| graded, 1.0 | 11.5 | 0.266 | 0.161 | 0.100 | 0.508 | 0.313 | 0.010 | 0.051 | 0.25 |
| all or nothing, 0.2 cells per um | 14.2 | 0.301 | 0.167 | 0.126 | 0.544 | 0.395 | 0.002 | 0.045 | 0.11 |
| graded 0.5, 0.2 cells per um | 14.2 | 0.308 | 0.201 | 0.136 | 0.524 | 0.362 | 0.002 | 0.047 | 0.10 |
| all or nothing, 0.4 cells per um | 14.2 | 0.301 | 0.184 | 0.144 | 0.547 | 0.400 | 0.001 | 0.059 | 0.04 |
| graded 0.5, 0.4 cells per um | 14.2 | 0.308 | 0.208 | 0.154 | 0.541 | 0.376 | 0.001 | 0.062 | 0.03 |

R1: H1 holds, in part. At a skeleton of 14.2 the graded rule has the median grey 2.1 real SDs low where the
all-or-nothing rule has it 4.4 low, and the grey beside a ridge 1.8 against 2.7 SDs low; it pays with the
brightness of ridges (0.514 against 0.537; real 0.563, SD 0.047) and with their dimmest tenth (0.355 against
0.391; real 0.410, SD 0.039). Squared misses in real SDs over the four (median, beside a ridge, ridges, dimmest
tenth): 10.6 against 27; with 0.2 cells per um 5.5 against 12.3. Neither rule gives the real pair "skeleton 14,
median 0.239": real pictures have a brighter ground than any form here. The ramp lies between the two.
R2: H2 holds for the gap and the ring and breaks the black share: at 0.2 cells per um the grey beside a ridge is
0.126 to 0.136 (real 0.135) and the ring 0.045 to 0.047 V with 0.10 to 0.11 black (real 0.051; 0.18), but the
picture has 0.2 % black pixels where real pictures have 1.8 % (SD 0.5). Real tissue keeps about one black pixel
in a hundred beside a ground of 0.13 V; the law "largest of K cells" cannot have both. The fit decides by the
summed misses (a grid over `cells_per_um`, with the grey beside a ridge among the targets).

D6: **the stand-in loss is the graded rule**: weight of a strand = 1 - exp(-exp(z) / number), z standard normal
from the hash of the strand's place: the flow response of the specification on a pseudo speed with a log-normal
spread of one unit. The family was chosen on round 1 "units" by four statistics that its number is not set on;
the number is set on the skeleton alone, as the task says. The all-or-nothing rule stays in `LOSS_RULES`
("threshold") for comparison. D7: labels: lumen and centre lines are geometry (every vessel of the slab, the same
in both forms); `visible_*` and `traced_superficial` are after the loss (weight of the piece times the expected
speckled signal at its place, against the 97.5th percentile of the noise there); `lost_*` holds the lumen of
capillaries left with less than half their signal.

Changed with it (`calibrate.py`, second version of the steps): single numbers by a grid with every picture
measured anew (Nelder-Mead in one dimension had stalled); grey beside a ridge among the targets of the tissue
steps; `cells_per_um` of the outer zone fitted too; display white on the plateau V, not on the 99th percentile;
the skeleton is measured again after the floor and the loss number moved once if it is more than 0.3 mm/mm2 off.

## 10:13 Quick tests on the E3 core (before the port below)

`test_render.py quick`: 64 checks, 59 held. The five that did not, and what each was: (1) the plateau of a wide
vessel over a capillary by the count of touched cells (1.13; bounds were written for another ratio); (2) the
expected ridge over the mean rendered ridge 1.20 (my `_expected` counted cells; superseded, see 10:15);
(3) `visible` after the loss not a subset of `visible` before it by a pixel here and there (two thinnings of
different line sets: compare with a dilation of 2 px); (4) share of deep centre lines that are visible 0.815
with the graded rule (bound was for the all-or-nothing rule); (5) stroke of `traced_superficial` 1.34 px by
area over skeleton length against the nominal 1.66 (junctions and the digital length lower it: the stroke has
to be set so that the measured stroke of a rendered region is 1.66, and the test has to compare measured with
measured).

## 10:15 The specification became final at 10:05 (and was touched again at 10:22): port to its chain

`design/instrument_spec.md` now begins "Final form, 3 December 2026" (2,641 lines at 10:05, 2,733 at 10:22;
version 1 kept as `instrument_spec_v1.md`). `spec_answers.md` is named in it and was not on disk at 10:16 or
10:23. The task says to follow the final text and to say what changed. Read: "What changed from version 1",
0 (D4, D5, D7, D8, D10, D17), 3.2, 3.4, 3.6 to 3.9, 3.11, 6.4. What bears on this renderer, and what I did:

| Final text | In `octa_render.py` (mode "judging") |
|---|---|
| looks: a lumen has 1 + height / 5 um looks, shared over its cells (3.2) | third array `looks` in `_occupancy` (port of `answer_work/scripts/chain2.py`) |
| the ramp at the edge of a lumen is capped at its width (3.2) | `clip(r - d + 0.5, 0, min(1, 2 r))`; acts below a radius of 1.2 um only |
| an A-scan sees the first 8 looks of blood (3.7) | `_seen_looks` |
| speckle: the largest of n looks, n fractional; stationary AR(1) (3.7) | `_looks_speckle`, `_normal_field(stationary=True)` |
| speckle and overlap constant per device: 0.45 / 0.32 (A3), 0.30 / 0.50 (T3), 0.30 / 0.55 (P3); `speckle_corr` 0.5 on P3 | fields of `Device` |
| tail = 0.61 x a second speckled projection of the cells above (3.8) | `_project`, stream `[seed, volume, 7]` |
| flow gain of a slab on its in situ flow only (3.9) | composition in `render` |
| Triton: a white per picture (99th percentile at grey 240, clip at 255), no ceiling (3.11) | `white=None`, `white_at` (I had found the same on OCTAGON at 09:40) |
| PLEX Elite: local background 0.35 x Gaussian of 60 um, row offsets removed 0.65 (3.11) | `local_background`, `row_offset_removal` |
| V is `looks_gain(speckle, 8)`: 1.741 (A3), 1.479 (T3, P3) | `plateau_gain(dev.speckle_cv, dev.looks_max)` |
| visible: noise-free signal x gain of the looks seen, against the 97.5th percentile of the noise, at least one grey level; deep: also above the residue of the expected tail (6.4) | `_expected`, `Shot.threshold`, `labels` |

Kept from the task where it differs from the final text: slabs by the bed rule on bed-coded depths with flat
cuts (the text cuts from surfaces); no motion, no flow response (saturated; the loss is the stand-in), no
reflectance. Mode "experiment" is unchanged: E3 and E6 to the letter (their occupancy without the cap, one
look per cell, B 0.32, speckle 0.45, their noise and display).

Checks of the port:
- experiment mode against the stored E3 pictures (units_2001_3, saturated and with flow, seeds 1 and 2, three
  slabs): 0 pixels differ (`work/try_e3.py`).
- judging core without floor against the specification's own run of the final chain, A7
  (`answer_work/out/a7_gate_units_2001_3.json`, 16 seeds, superficial slab, judge's `measure_scan`;
  `work/try_final_core.py` -> `out/final_core_against_a7.json`). With the text's 84 grey levels, mine / A7:
  V 187.6 / 187.4, ridges 0.5467 / 0.5472, dimmest tenth 0.4145 / 0.4150, beading 0.1614 / 0.1614, grain of wide
  vessels 0.1165 / 0.1166, median 0.2453 / 0.2455, density 0.4036 / 0.4041, skeleton 19.43 / 19.46: every one
  within 0.2 SD of one seed. With 256 levels the median is 0.2498 (+3.3 SD of a seed): the quantisation.
- the whole judging path at the start values, units eye 9001 (`work/smoke.py`): A3 zone mean 0.046 V, SD 0.047,
  black 0.24; deep: copy -0.064, grey on / beside wide vessels 70 / 78 (text, two other eyes: 0.036 / 0.034,
  0.041 / 0.042, 0.31 / 0.36; -0.072 / -0.017; 67 / 77 and 75 / 77). T3 deep 74 / 87 (text 70 / 83). P3 black
  share of the picture 0.096 (text 0.089 / 0.082), deep 22 / 28 (24 / 26). Labels at (0.00, 0.00) px.

## 10:28 Grey levels inside the avascular zone: AngioVue is on a lattice of three grey levels

`work/zone_levels.py` -> `out/zone_levels.json` (inner disc of the judge's zone, pooled over the development
pictures of each set). Share of the zone's pixels at grey 0, 1, 2, ..., 12:
- ROSE-1 training (30): 0.398, 0, 0, 0.234, 0, 0, 0.106, 0.031, 0, 0.052, 0.028, 0, 0.022. Multiples of three:
  0.85 of the zone's pixels under grey 60; in the whole picture 0.40 (a third would be none).
- OCTAGON (36): 0.336, 0.075, 0.070, 0.059, 0.052, ... falling smoothly (JPEG).
- AROMA (109): 0.015, 0.004, 0.005, 0.006, 0.008, ... rising smoothly: the zone is seldom black.
D5 revised: I had read "ROSE-1 pictures use 223 grey levels" (09:40) as "not 84 levels" and set 256. The zone
says otherwise: the dark end is on a lattice with a step of 3 (and of 3.3 to 3.5 in some scans: grey 7 and 10
occur), which is what 84 levels give (255 / 83 = 3.07), and the black share, which the floor is fitted on,
depends on that step (black is below 0.6 % of white with 84 levels and below 0.2 % with 256). So `levels` is 84
on AngioVue, as the final text has it. Not explained: the same pictures use 201 to 256 different grey values
over the whole picture; a render uses 84. That is in the limits.

## 10:33 Calibration on the final chain started

`work/run_calibration.sh` (one process): `calibrate.py` for angiovue_3mm, triton_3mm, plex_3mm; start values
of the final text; candidates of the loss number 0.2, 0.4, 0.8, 1.6; the residue of tails on a grid from 0.1 to
0.8 with two targets (copy of wide superficial vessels in the deep slab; grey on them). The coordinator's note
of 09:40 (seen at 10:35): "fitted" was delivered at 09:38 with eyes 6001 to 6008 at 3 mm; it goes on the
sheets and into the reader's tests as the third design.

## 10:44 A tie rule for the grids; the calibration started again

First run of the batch on the final chain (stopped at 548 s; log kept as `work/old/calibrate_angiovue_3mm_first_try_1033.log`):
loss step, AngioVue: skeleton with every capillary 22.7 / 20.4 / 17.5 / 20.4 mm/mm2 in the four eyes (mean 20.27);
with the graded rule at 0.2, 0.4, 0.8, 1.6: 18.32, 16.02, 12.89, 10.27; real median 14.05 -> number 0.653 at the
start values of the floor. Inner zone, core: cost 4.92 -> 0.04 (scale 0.0318, cells_min 1.66, corr 0.73).
Inner zone, tissue (`cells_per_um` on the grid 0.02 ... 0.4): cost 27.1, 9.7, 6.1, 5.59, 5.65, 5.58, 6.3, 7.8,
10.2: flat from 0.07 to 0.14, and the least by 0.01 was taken (0.14, three times the specification's start
value of 0.046). A difference of 0.01 in a cost of 5.6 from eight pictures decides nothing. Changed: between
grid values that are as good (cost within 0.25, or 5 %, of the least) the one nearest to where the number stood
is taken. Batch started again at 10:44 (the loss step of AngioVue is kept).

`spec_answers.md` is on disk since 10:28 and the specification was touched at 10:28 (2,742 lines, md5
230a7a93dd1b101d18b1fe9fb2019558). Read: its table of the 27 faults, sections 4, 6 and 7, and the head of section
3 of the specification again. Nothing in them changes the chain as ported at 10:15 (the head now says that
every Gaussian is scipy's with truncation at 4 sigmas and names the edge rule of each: zero outside the grid in
3.4, the edge value repeated in 3.8, 3.11 and 6.4, wrapped in 3.9; that is what the module does).

The harness refuses a file named report.md from a subagent ("return findings as text"). So there is no
`report.md`: what the task wanted in it is in the answer that this task returns, the numbers are under `out/`,
`tables.py` prints the tables, and the closing entries of this log hold what came out.

## 11:31 Calibration on the final chain: what came out

`calibrate.py` on the four eyes of round 1 "units" (9001 to 9004), noise seeds 1 and 2, 8 pictures per form
(`out/calibration_DEVICE.json`; logs `work/calibrate_DEVICE.log`; 800 s, 1,046 s and 915 s; peak 1.42, 1.04 and
1.32 GB with four scenes alive). Start values are those of the final specification.

Numbers found (start -> found):

| | AngioVue 3 mm | Triton 3 mm | PLEX Elite 3 mm |
|---|---|---|---|
| inner zone: family | Laplace | Laplace | normal |
| scale (V) | 0.0381 -> 0.0308 | 0.062 -> 0.0512 | 0.0549 -> 0.0322 |
| offset (V) | 0 | 0 | 0.1333 -> 0.1839 |
| cells in the pit | 1.91 -> 1.61 | 0.68 -> 0.55 | 1 |
| cells per um of tissue | 0.046 -> 0.07 | 0.058 -> 0.10 | 0 |
| correlation along / across rows (px) | 0.6 -> 0.735 | 0.55 -> 0.652 | 0.85, 0.6 -> 0.750, 0.563 |
| outer zone: scale (V) | 0.0586 -> 0.0597 | 0.0366 -> 0.0214 | 0.0413 -> 0.0309 |
| offset (V) | 0 | 0 | 0.0776 -> 0.1026 |
| cells in the pit | 5.94 -> 6.76 | 14 -> 23.8 | 1 |
| cells per um of tissue | 0.036 -> 0 | 0 -> 0.4 (end of the grid) | 0 |
| correlation (px) | 0.55 -> 0.613 | 0.55 -> 0.618 | 0.7, 0.5 -> 0.714, 0.559 |
| residue of tails | 0.55 -> 0.48 | 0.48 -> 0.48 | 0.26 -> 0.26 |
| local background, amount | - | - | 0.35 -> 0.5825 |
| display white (V) | 1.30 -> 1.243 | per picture | 1.08 -> 0.8546 |
| loss number (graded rule) | 0.6525 | 0.2859 | none (0) |

Loss, skeleton of the superficial picture (mm/mm2, mean of 8 pictures; real: median [quartiles] of the device):
- AngioVue, real 14.05 [11.98, 15.58] (ROSE-1 training, 30): every capillary 20.27 behind the start floor
  (22.7 / 20.4 / 17.5 / 20.4 in the four eyes); numbers 0.2, 0.4, 0.8, 1.6 give 18.32, 16.02, 12.89, 10.27 ->
  0.6525. Behind the fitted floor: every capillary 20.04, after the loss 13.76 (0.29 under the median, inside
  the tolerance of 0.3 that the script had; not moved).
- Triton, real 15.73 [14.29, 16.63] (OCTAGON, 36): every capillary 18.29; 16.65, 14.50, 11.93, 9.84 -> 0.2859.
  Behind the fitted floor: every capillary 18.11, after the loss 15.49.
- PLEX Elite, real 12.02 [10.67, 13.61] (AROMA Good, 109): behind the start floor every capillary 16.29 and
  14.90, 13.27, 11.43, 10.13 -> 0.671. The floor fit then raised the local background from 0.35 to 0.58
  (to have the real black share of 20 % and the real zone), and behind that floor the same number leaves 9.51;
  the script moved it once by the old slope to 0.127 (11.57). With every capillary the fitted floor gives
  12.05 (median 11.79): inside the real interquartile range. By the task's rule ("none for a device whose
  saturated renders already lie inside the real range") PLEX Elite gets no loss. Decided after the run from its
  final table; `calibrate.py` now makes this check itself after the floor.
The four eyes differ by 2.1 mm/mm2 (SD), so a mean of four has a standard error near 1 and a loss number is
known to about +-0.13 (AngioVue), +-0.1 (Triton).

What the instrument alone decides, real beside rendered (median of the pictures; rendered after the loss; in
brackets the miss in SDs between real pictures; all rows, quartiles and both forms: `tables.py calibration DEVICE`,
saved as `out/table_DEVICE.txt`):

| statistic | AngioVue real / rendered | Triton real / rendered | PLEX Elite real / rendered (every capillary) |
|---|---|---|---|
| share of black pixels, picture | 0.018 / 0.012 (-1.1) | 0.018 / 0.013 (-1.4) | 0.201 / 0.220 (+0.8) |
| grey beside a ridge / V | 0.135 / 0.111 (-1.6); every capillary 0.131 | 0.159 / 0.150 (-0.6) | 0.073 / 0.068 (-0.5) |
| single hot pixels in the zone from 0.15 V, per 1000 | 0 / 0 | 3.1 / 1.6 (-0.6) | 0 / 0 |
| zone core: mean / V | 0.025 / 0.026 | 0.027 / 0.027 | 0.108 / 0.117 (+0.5) |
| zone core: SD / V | 0.034 / 0.033 | 0.040 / 0.040 | 0.048 / 0.049 |
| zone core: share of black pixels | 0.373 / 0.377 | 0.335 / 0.333 | 0.008 / 0.011 |
| zone core: 95th percentile / V | 0.094 / 0.091 | 0.098 / 0.104 | 0.192 / 0.198 |
| zone core: autocorrelation at 1 px along rows | 0.546 / 0.548 | 0.430 / 0.430 | 0.641 / 0.666 |
| zone ring: mean / V | 0.051 / 0.036 (-0.7) | 0.045 / 0.045 | 0.095 / 0.107 (+0.8) |
| zone ring: share of black pixels | 0.182 / 0.309 (+1.2) | 0.226 / 0.224 | 0.032 / 0.026 |
| plateau V (grey) | 197 / 197 | 239 / 234 (-1.7) | 206 / 200 |
| deep: zone core mean / V | 0.116 / 0.115 | 0.073 / 0.075 | 0.063 / 0.065 |
| deep: zone core SD / V | 0.078 / 0.076 | 0.028 / 0.027 | 0.043 / 0.042 |
| deep: share of black pixels, picture | 0.0074 / 0.0011 (-7.8) | 0.0006 / 0.0022 (+6.2) | 0.228 / 0.296 (+2.6) |
| deep: grey beside a ridge / V | 0.185 / 0.178 (-0.6) | 0.216 / 0.166 (-4.4) | 0.037 / 0.023 (-2.0) |
| deep: copy of wide superficial vessels | -0.062 / -0.003 (+0.4) | -0.005 / -0.009 | -0.018 / -0.040 (-0.9) |
| deep: grey on wide superficial vessels / beside them | 60.5, 70.6 / 63.5, 64.3 | 84.9, 86.2 / 74.6, 76.1 | 27.5, 31.0 / 17.1, 23.8 |
| deep: correlation with the superficial slab | 0.175 / 0.069 (-0.8) | 0.269 / 0.066 (-4.3) | -0.017 / 0.008 (+3.1) |

Read: the pit is met on every device in both slabs (mean, SD, black share, 95th percentile, autocorrelation:
all within 0.6 SD). Not met: AngioVue's tissue beside the pit (ring 0.036 V with 31 % black against 0.051 and
18 %; the picture has 1.2 % black pixels against 1.8 %; the "largest of K cells" cannot have a ground of 0.13 V
and one black pixel in fifty at once, experiment L); Triton's deep ground (grey beside a deep ridge 0.166 V
against 0.216, with `cells_per_um` at the end of its grid and the statistics hardly moving along it) and the
correlation of its two slabs after removal (0.07 against 0.27; the specification has the same miss); PLEX
Elite's deep slab (darker than real between the vessels: 0.023 against 0.037 V beside a ridge, grey 17 against
27.5 on wide superficial vessels) and its black share there.

What the instrument does not decide and the fits never saw, on the same pictures (rendered: every capillary,
then after the loss; `units` of round 1, so these say nothing about the designs of round 2):

| statistic | AngioVue real; rendered | Triton real; rendered | PLEX Elite real; rendered (every capillary) |
|---|---|---|---|
| skeleton, superficial (mm/mm2) | 14.0; 20.2, 13.8 | 15.7; 18.2, 15.4 | 12.0; 11.8 |
| density, superficial | 0.326; 0.400, 0.303 | 0.335; 0.366, 0.325 | 0.283; 0.262 |
| median grey / V | 0.239; 0.262, 0.188 | 0.262; 0.259, 0.237 | 0.205; 0.170 |
| capillary ridges / V | 0.563; 0.555, 0.510 | 0.513; 0.529, 0.512 | 0.514; 0.526 |
| dimmest tenth of ridges / V | 0.410; 0.419, 0.352 | 0.390; 0.395, 0.380 | 0.385; 0.346 |
| beading of ridges, CV | 0.176; 0.157, 0.162 | 0.159; 0.138, 0.138 | 0.171; 0.180 |
| grain of wide vessels, CV | 0.099; 0.109, 0.105 | 0.062; 0.073, 0.071 | 0.076; 0.133 |
| zone area (mm2) | 0.506; 0.241, 0.508 | 0.320; 0.295, 0.443 | 0.282; 0.403 |
| skeleton, deep (mm/mm2) | 21.7; 25.6, 18.8 | 20.7; 23.9, 21.0 | 2.9; 5.7 |
| density, deep | 0.420; 0.487, 0.361 | 0.401; 0.442, 0.391 | 0.068; 0.106 |

The loss on AngioVue (0.65) pays for the skeleton with the median grey (0.188 against 0.239, -2.4 SD), the
brightness of ridges (0.510 against 0.563) and the fullness of the deep slab (18.8 against 21.7); on Triton
(0.29) both slabs come out at the real fullness and little else moves. The judge's zone doubles its area on
AngioVue when the loss dims the capillaries at its edge (0.24 to 0.51 mm2; real 0.51): that area is no
property of the instrument.

## 11:37 Stroke of the traced label; AngioVue regions against both real sets

`work/stroke.py` -> `out/stroke.json` (units eyes 9001 and 9003, AngioVue, 10 regions of 91 px cut as the judge
cuts them). Drawn at the stroke of the hand tracings (1.66 px, the median of area over skeleton length in
Giarratano's regions 1 to 30; quartiles 1.60 to 1.73), the traced label reads 1.69 px by the same measure with
every capillary and 1.72 px after the loss; its share of the region is 0.45 and 0.43 (tracings: 0.456). Wider
strokes read 1.91 (drawn 1.9), 2.09 (2.1), 2.27 (2.3). So the label is drawn at 1.66 px (`TRACE_STROKE_PX`) and
reads 0.03 to 0.06 px more than the tracings, inside their quartiles. (On the synthetic mesh of the tests the
same stroke reads 1.34 px: the measure depends on how many junctions a region has.)

`angiovue_regions.py` -> `out/angiovue_regions.json` (`tables.py regions`, saved as `out/table_regions.txt`):
superficial slab in regions of 91 x 91 px, the judge's `measure_picture(region_only=True)`, median [quartiles].

| set | regions | skeleton (mm/mm2) | density | grey beside a ridge / V |
|---|---|---|---|---|
| real: Giarratano regions 1 to 30 | 30 | 22.3 [18.7, 23.1] | 0.481 [0.408, 0.491] | 0.179 [0.163, 0.186] |
| real: ROSE-1 training scans, cut the same way | all 150 | 14.4 [9.5, 16.7] | 0.327 [0.221, 0.370] | 0.139 [0.126, 0.151] |
| | the 120 beside the zone | 15.2 [13.7, 17.2] | 0.347 [0.314, 0.378] | 0.144 [0.133, 0.153] |
| rendered: units 9001 to 9004, every capillary | all 40 | 20.7 [17.9, 21.8] | 0.399 [0.349, 0.439] | 0.123 [0.110, 0.142] |
| | the 32 beside the zone | 21.3 [20.0, 22.3] | 0.414 [0.392, 0.448] | 0.133 [0.117, 0.143] |
| rendered: after the loss (0.6525) | all 40 | 14.0 [12.5, 15.4] | 0.302 [0.267, 0.338] | 0.109 [0.097, 0.122] |
| | the 32 beside the zone | 14.4 [13.5, 15.8] | 0.315 [0.289, 0.344] | 0.114 [0.106, 0.123] |

The two real AngioVue sets differ by half in how full a superficial picture is, and the two forms stand
beside them: every capillary is 7 % under Giarratano's regions (20.7 against 22.3), after the loss the render
is at ROSE-1 (14.0 against 14.4). The loss number was set on whole ROSE-1 pictures (the only whole 3 mm
pictures of the device in the development parts); whoever judges a design against Giarratano's tracings
should take the form with every capillary. In grey the renders are darker beside a ridge than either set.

## 11:34 Two faults of my own that the first queue showed

- With loss numbers in `DEVICES`, a scene in mode "experiment" on a bed-coded copy asked for a loss and was
  refused (`reproduce_experiments.py` and the E3 test stopped). The experiments had no loss: mode "experiment"
  now takes none unless a number is given.
- A test expected the deep slab to read nothing in situ anywhere under a 40 um vessel; it read up to 0.12 V.
  The rule is right and the test was wrong: 15 um from the axis the lumen is 26 um high and has 6.3 looks, so
  1.7 looks of what lies below are still seen. The test now reads the pixels on the axis (9 looks).

## 11:58 The tables of E3 and E6 beside this renderer

`reproduce_experiments.py` -> `out/reproduce_experiments.json` (`tables.py reproduce`, saved as
`out/table_experiments.txt`). Networks: the judge's bed-coded copies of round 1 (units, mesh, growth of eye 2001,
3 mm) on which E3 and E6 ran. Mode "experiment", seeds 1 and 2, three slabs: **0 of 554,496 (AngioVue), 614,400
(Triton) and 540,000 (PLEX Elite) pixels differ from the stored pictures, on each of the three networks** (54
pictures). So every number of their tables is reproduced exactly, not within a spread. Beside them, mode
"judging" on the same vessels (every capillary, 4 seeds; SD between noise seeds in brackets, from mode
"experiment"); units / mesh / growth:

| superficial slab | E3, AngioVue (stored = experiment mode) | judging | E6, Triton | judging | E6, PLEX Elite | judging |
|---|---|---|---|---|---|---|
| plateau V (grey) | 192 / 192 / 191 (1.7) | 197 / 198 / 197 | 236 / 236 / 236 (0.5) | 224 / 224 / 223 | 196 / 198 / 192 (1.9) | 197 / 200 / 197 |
| capillary ridges / V | 0.524 / 0.518 / 0.519 (0.008) | 0.547 / 0.544 / 0.546 | 0.551 / 0.525 / 0.531 (0.009) | 0.524 / 0.512 / 0.517 | 0.552 / 0.503 / 0.528 (0.011) | 0.546 / 0.502 / 0.526 |
| dimmest tenth / V | 0.390 / 0.413 / 0.421 (0.005) | 0.412 / 0.435 / 0.443 | 0.376 / 0.388 / 0.370 (0.006) | 0.395 / 0.404 / 0.409 | 0.362 / 0.350 / 0.342 (0.012) | 0.357 / 0.344 / 0.357 |
| beading, CV | 0.159 / 0.161 / 0.155 (0.003) | 0.159 / 0.157 / 0.151 | 0.163 / 0.170 / 0.166 (0.002) | 0.140 / 0.139 / 0.137 | 0.184 / 0.187 / 0.188 (0.005) | 0.185 / 0.182 / 0.179 |
| grain of wide vessels, CV | 0.112 / 0.105 / 0.106 (0.014) | 0.113 / 0.111 / 0.109 | 0.045 / 0.058 / 0.057 (0.006) | 0.083 / 0.081 / 0.079 | 0.135 / 0.141 / 0.143 (0.010) | 0.121 / 0.126 / 0.130 |
| median grey / V | 0.239 / 0.270 / 0.246 (0.005) | 0.249 / 0.278 / 0.264 | 0.233 / 0.233 / 0.210 (0.003) | 0.255 / 0.276 / 0.265 | 0.240 / 0.223 / 0.221 (0.004) | 0.177 / 0.175 / 0.188 |
| skeleton (mm/mm2) | 17.8 / 20.9 / 20.6 (0.3) | 19.4 / 22.4 / 22.1 | 16.6 / 17.6 / 16.3 (0.2) | 17.4 / 20.3 / 20.1 | 14.6 / 13.3 / 14.0 (0.3) | 12.6 / 12.0 / 13.1 |
| grey beside a ridge / V | 0.095 / 0.099 / 0.071 (0.002) | 0.120 / 0.124 / 0.102 | 0.094 / 0.091 / 0.067 (0.004) | 0.149 / 0.150 / 0.135 | 0.095 / 0.080 / 0.071 (0.004) | 0.069 / 0.064 / 0.062 |
| deep: 99th percentile (grey) | 152 / 142 / 154 | 203 / 188 / 204 | 240 / 232 / 237 | 214 / 196 / 218 | 138 / 124 / 132 | 150 / 131 / 149 |
| deep: density | 0.364 / 0.311 / 0.383 | 0.499 / 0.455 / 0.504 | 0.454 / 0.386 / 0.392 | 0.452 / 0.410 / 0.468 | 0.106 / 0.068 / 0.090 | 0.110 / 0.071 / 0.116 |
| deep: skeleton (mm/mm2) | 20.8 / 20.4 / 23.5 | 25.6 / 26.5 / 27.0 | 22.9 / 22.1 / 20.7 | 24.2 / 25.3 / 26.4 | 5.7 / 4.3 / 5.3 | 5.9 / 4.7 / 7.2 |

Where the judging mode is not within the spread between seeds of the experiments, and why (each is a change of
the final specification or of the task, not an accident):
- AngioVue: ridges +0.025 V and dimmest tenth +0.02 (the limit on the looks takes the widest vessels' lift out
  of V; the specification's own run of the final chain, A7, has 0.547 / 0.543 / 0.548 on these networks); V at
  197 (white set on the real V); skeleton +1.5 (static noise between the vessels and the brighter ridges); grey
  beside a ridge +0.025 (the floor); the deep slab much fuller and brighter (E3 had no deep gain: 1.25 on the
  in situ flow).
- Triton: no ceiling, so V falls from 236 to 224 and the grain of wide vessels rises from 0.05 to 0.08 (real
  0.062; the ceiling had clipped it); speckle 0.30 and B 0.50 lower the beading to 0.14 (real 0.159) and the
  ridges by 0.02; saturated flow fills the slabs (E6 had the flow response on the designs' slow speeds):
  skeleton +1 to +4.
- PLEX Elite: the fitted local background (0.58 against E6's 0.35) and the zone noise: median grey 0.18 against
  0.22 to 0.24, skeleton -1 to -2, grey beside a ridge 0.065 against 0.07 to 0.095 (real 0.073).
The units network as its design wrote it (`design/units/networks/2001_fovea3mm`, with graph and layer file)
gives the same numbers as the judge's bed-coded copy to the third digit (ridges 0.546 against 0.547, skeleton
19.4 and 19.4; Triton 0.525 against 0.524): the bed coding of this module is the judge's, and the thickness of
the noise zones matters little (layer file against the profile round the zone outline). After the loss on that
eye: AngioVue skeleton 13.3, density 0.313, median 0.188; Triton 14.8, 0.331, 0.233.

The final chain itself against the specification's own run of it (A7, `answer_work/out/a7_gate_units_2001_3.json`:
16 seeds, no static noise, white 1.30, 84 grey levels; `work/try_final_core.py`, `out/final_core_against_a7.json`
and a test): V 187.6 / 187.4, ridges 0.5467 / 0.5472, dimmest tenth 0.4145 / 0.4150, beading 0.1614 / 0.1614,
grain 0.1165 / 0.1166, median 0.2453 / 0.2455, density 0.4036 / 0.4041, skeleton 19.43 / 19.46 (mine / A7):
all within 0.2 SD of one seed.

## 12:03 Sheets, labels on their pictures, tests, cost

Sheets (`make_sheets.py`; every render noise seed 1; no ROSE picture on any of them):
`sheets/sheet_angiovue_3mm.png` (real: two mosaics of nine regions of Giarratano et al.; no open real deep
picture of this device), `sheets/sheet_triton_3mm.png` (real: OCTAGON, two eyes, both slabs),
`sheets/sheet_plex_3mm.png` (real: AROMA, two scans, both slabs); under each the eye 6001 of round 1 "units",
lobules, sprouts and fitted: superficial with every capillary, superficial after the loss, deep with every
capillary, deep after the loss. `sheets/labels_DEVICE.png`: the labels of lobules 6001 laid on its pictures.
Seen by me only (an AI model): on Triton the real deep slab is hazy between its vessels and carries the trunks
of the superficial slab as dark tracks; the rendered deep slab is a clean net on black without them.

Labels on their pictures (`octa_render.registration`: correlation of label and noisy picture under shifts of
-3 to 3 pixels, peak refined by a parabola), eye 6001 of four designs on three devices, both forms
(`out/sheet_DEVICE.json`): lumen and traced labels at 0.00 to 0.01 px; centre lines and `visible` lines 0.05 to
0.10 px towards +x and +y on every design and device (the thinning keeps the right and lower pixel where a line
lies between two); largest offset of any of the seven labels 0.096 px; least correlation 0.34. The check finds
a label that was moved by (-1, +2) px at (+1.00, -2.00).

Stroke again on a lower grid (`out/stroke.json`): drawn at 1.3, 1.45, 1.55, 1.66, 1.9, 2.3 px the traced label
reads 1.40, 1.52, 1.61, 1.72, 1.91, 2.27 px after the loss. `TRACE_STROKE_PX` = 1.60: it then reads 1.66 on the
ten calibration regions, 1.64 on lobules 6001 and 1.71 on units 9001 (tracings: 1.66, quartiles 1.60 to 1.73);
its share of a region is 0.42 (tracings: 0.456).

A third fault of a test of mine: after smoothing the deep slab reads 0.027 V on average on the axis of a 40 um
vessel (largest 0.10), and nothing before smoothing. The flanks of a 40 um lumen have fewer than 8 looks and
let through what lies below; the smoothing carries a tenth of it to the axis. The test states that now.

Cost (one core; `out/sheet_DEVICE.json`, `out/calibration_DEVICE.json`): a scene (once per network and device,
both forms) 24 to 45 s: occupancy 20 to 28 s, beam and law 4 to 15 s (AngioVue has two volumes); fitted, the
largest (149 thousand segments near the field, 34 thousand strands), 31 to 45 s. An acquisition (three slabs):
0.8 to 2.9 s for the first form of a seed (the speckle of every cell), 0.2 to 0.6 s for the second; mean over
the calibration renders 0.5 to 0.6 s. Labels 0.4 to 1.5 s per form. Peak memory 0.74 GB with one scene alive
and labels, 1.0 to 1.4 GB with four scenes (the fits).

## 12:10 Closing state

- Tests: `test_render.py` 98 checks, 98 hold (243 s; `out/test_render.json`, `work/test_render.log`). Among them:
  the stored E3 pictures pixel for pixel; the final chain against A7 (mean of 4 seeds against its 16, largest miss
  2.0 standard errors); the looks of a lumen (2.30 for 6.5 um wherever it lies in the cells, 7.98 for 35 um);
  one V on wide vessels (1.004); tails at the tail weight (0.593 against 0.61) and the residue after removal;
  the hash unchanged by another numbering and in a larger field; the two forms; seven labels within 0.2 px on
  lobules (AngioVue), sprouts (Triton), fitted (PLEX Elite) and round 1 units; no line event in 12 pictures.
- The command line and `render_design.py` were run once on fitted (eye 6001 on PLEX Elite: 149,138 segments
  drawn, 10 files; eye 6002 on Triton: 132,376 segments, 30,647 strands, labels within 0.08 px, 630 MB) and
  their output deleted again. Fitted's eye 6001 is on the three sheets.
- On PLEX Elite 0.8 % of the deep bed's lumen touches the superficial slab (fitted 6001: 123 of 15,956 pixel
  shares): the coded range of the deep bed begins 2 um under the cut at 140 um and a lumen is 5 um and more.
- The specification at the end: md5 230a7a93dd1b101d18b1fe9fb2019558 (10:28), `spec_answers.md` of 10:28: what
  the module follows.
- Not made: a file report.md (refused by the harness, 10:44 above); the sheet with ROSE pictures under
  `restricted/_sheets/round2_judging/` (`make_sheets.py restricted` makes it; not run; nothing of mine is in
  the restricted folder, and no ROSE picture is in this folder); the 6 mm presets; motion.
- Removed: the outputs of the two checks above, `work/first_look.png`, the two text files of the port. Kept in
  `work/old/` and `out/old/`: the logs and results of the calibrations on the E3 core (09:48, 10:07) and of the
  first try on the final chain; `work/octa_render_e3core_backup.py` is the module as it was at 10:13.

## 12:14 What the judge's line detector says about renders without motion

The final tables showed "line events along rows" in the calibration renders (AngioVue 0.375 per picture, Triton
0.125, PLEX Elite 0; columns 0 everywhere), although nothing in the module displaces a row, draws a line or
blanks a band. `work/line_events.py` -> `out/line_events.json`: the kinds, on the four calibration eyes, seeds 1
and 2, both forms (16 pictures per device), rows and columns. Bright lines 0, dark lines 0 on both devices in
both directions. Breaks along rows: AngioVue 7 in 16 pictures, Triton 2 in 16, always in the eyes 9001 and 9002
and there with either seed and mostly either form; along columns none. So they follow the eye, not the noise:
the break rule (the correlation of a row with the next falls by more than 6 robust SD and 0.15 under its
running median) fires on something in the anatomy of two of the four eyes. For whoever fits motion: on real
ROSE-1 training pictures the same detector counts 0.3 events along rows per picture, which is the size of its
count on these motion-free renders (0.44 per picture).

---

# The update of the afternoon (a second agent; from 15:04 UTC, 3 December)

Task: bring the renderer up to date with the continuity experiment (new forms `vl`, `vlb`; network switches;
the deep slab; white per export; the floor in the ring), keep `all`, `loss` and mode `experiment` pixel for
pixel. Everything of this update is under `update/` until it is put in place (code under development:
`update/octa_render.py`; scripts `update/*.py`; results `update/out/`; logs of runs `update/logs/`). **For a
colleague who takes over: the last entry below says what is done, what is running and what is next.**

## 15:04 Start: what is on disk and who else uses this folder

- `octa_render.py` here is byte for byte the snapshot `octa/round3/render_v1/octa_render.py` (md5
  11dfbbebc518c225fef8ebeff9a425a6). The old module for every comparison "before" is that snapshot.
- The queue of the training sets (`round2/judging/sets/code/run_queue.py`, running since 13:30) loads
  `render/octa_render.py` "as it stands" and writes its sha256 into every record; its `verify_eye.py` compares
  that entry. So the file here must not change under it: the new module is developed as
  `update/octa_render.py` and copied over `octa_render.py` only when the tests show the old forms pixel for
  pixel AND the sets queue has ended (or, if it has not ended when I finish, not at all: then the README says
  where the new module is and the one command that puts it in place).
- The continuity colleague is still working (`continuity/model/log.md` last entry 15:01; `code/render_vl/`
  touched 15:04; `port_check.py` was running at 15:04). No `continuity/verify/` yet.
- Machine: load average 4.2 to 4.3 at 15:04 with three other compute jobs (round 3 measuring, two pytest
  runs). One process at a time from me, `nice -n 15`, nothing heavy while the load is above 4.
- Coordinator's note of 15:04 (`round3/NOTE_FROM_THE_COORDINATOR_1504.md`): T3 and T1 withdrawn; the switch
  `course_rule` is for `T6@20` only, off by default, last among the tasks.

Plan, in this order (each step leaves its result file; a step whose file exists is not made again):
1. Read: `continuity/model/model_answer.md` 1, 6, 7, 8, (20), 11; the patch `code/render_vl/`; `chainm.py`.
2. `update/octa_render.py`: forms `vl` (I1 + I2) and, if the cost allows, `vlb` (I3); switches `drawn_cut_um`,
   `nerve_fibre_bed`, `course_rule` (`apply_switches` on a copy of the network; written into every record).
3. `update/test_update.py`: old forms and mode experiment pixel for pixel against the snapshot; the new
   forms against `chainm.py` on the same network and seed.
4. Fits under the new forms (I5 white per export, I4 floor in the ring, deep floor / residue / gain), on round 1
   units with the thin drawn vessels and the nerve fibre bed left out, development pictures only.
5. Measures real / before / after (units four eyes; eye 6001 of lobules, sprouts, fitted), sheets, tests,
   checks of trust, README, `update.md`.

## 15:28 Read; the module of version 2 built; first runs on synthetic scenes; the long comparison started

Read: `model_answer.md` 1, 6, 7, 8, (5) to (8), (13) to (22), 11; the patch `code/render_vl/octa_render_vl.patch`;
`chainm.py` whole; `rbc.arcs`; `run_models.py` (the probes); `twigs.py` (apply, the average lumen), the note of
15:04; `cont_measures.py` (definitions), target 1 in `continuity/real/report.md` section 10; `calibrate.py`.

**What the patch does, held against section 7.** It changes the looks in `_occupancy` (I1: the one line of
section 8), adds `speckle_pairs` and the law (`LookLaw`, copied from `chainm.py`), and uses the law in
`_looks_speckle`, `looks_gain`, `plateau_gain`, `_expected`. That is I1 and I2 as section 7 writes them. But it
*replaces*: the device's `speckle_cv` becomes 0.60 / 0.35 / 0.35 and the looks of every scene change, so the
forms `all` and `loss` of a patched module are other pictures. It is therefore not taken as it is: the changes
are built as new forms beside the old ones.

**How version 2 is made.** `update/build_module.py` reads the snapshot (never changed) and applies 39
replacements, each of a text that occurs exactly once; the result is `update/octa_render.py` and the
difference `update/octa_render_v2.patch`. The numbers of the new forms are in `update/vl_numbers.json` and are
written into the module text (the module stays one file: the sets queue loads it by its path).
- `_occupancy` paints a second looks array by the rule of I1 beside the first; `_signals` samples it; the
  scene keeps both (`looks`, `looks_height`). Nothing that the old forms read is touched.
- Form `vl`: `_project_new` (looks seen by the rule of I1, `_law_speckle`: the quantile of the law at
  N(z)^(1/n), the same normals and streams as before), `_expected_new`, and `form_device(device, "vl")`: the
  device with the fields of `Device.vl` (speckle 0.60 / 1 pair on AngioVue, 0.35 / 3 on Triton and PLEX Elite;
  floor, deep slab and display once fitted). `render(scene, seed, "vl:NAME")` is the new instrument on a
  weighted form NAME (for whoever plugs in weights).
- Form `vlb` (I3), built in full: `build_scene(..., trains=True)` keeps the painted entries of every lumen
  under 12 um and the cover of all others; `_train_setup` lays those pieces on vessels (chains through nodes
  where two pieces meet, from the graph alone, whatever the kind; the reference takes the pieces of the
  capillary system by role) and every entry on its place; `_train_signals` draws a train per volume, moves it
  between repeats, and evaluates c / (B (1 - o) + c) at the four fine pixels round every A-scan centre with a
  sparse matrix that holds the rows of ndimage's Gaussian (so only those are computed), using G(m_r) + G(m_r+1)
  = G(m_r + m_r+1): one filter per pair, not per repeat.
- Switches: `apply_switches(net, drawn_cut_um, nerve_fibre_bed, course_rule)` gives a copy without the rows
  left out (`kept`, `switches`); `build_scene` takes the same three arguments; the record of every picture has
  `switches` (also for the network as delivered). Drawn pieces are those whose role the description calls a
  drawn vessel (the list of `twigs.drawn_role`); the lumen of an eye of average calibre is the lumen over the
  trait `caliber` (veins also over `vein_to_artery`), as `twigs.average_lumen_um`. A network without roles is
  refused with a message. The course rule is not built yet (last).
- `Noise.scale_per_um` (default 0: nothing changes) is prepared for the fit of the ring; whether it is used
  is decided on the data.

**First runs** (`update/smoke.py`, `update/smoke_lone.py`; synthetic networks of the tests, devices of 1 mm):
- gains of the law: largest of 8 looks 1.960 (0.60, one pair) and 1.536 (0.35, three pairs); 1.3 looks 1.125
  and 1.076: the numbers the colleague's patched copy gives (log 14:43). Fill of a train 0.4455.
- Trains with every weight set to nought give the scene's own signals to 1.2e-7 (AngioVue) and 1.8e-7
  (Triton): the sparse lattice filter is ndimage's filter followed by `_sample`.
- A lone capillary of 6.5 um (8 seeds, 3 capillaries): without speckle the trains lower its mean to 0.940 (AngioVue) and
  0.947 (Triton) of the value without, CV along the length 0 -> 0.164 and 0.197; with speckle (the new law)
  0.943 and 0.947, CV 0.270 -> 0.324 and 0.231 -> 0.313. The colleague's one acquisition under the specified
  law: 0.925 and 0.190 -> 0.265, i.e. a train term of 0.185 against my 0.179 (in quadrature): the same within
  the error of one capillary. `TRAIN_RIDGE_LOSS` (labels of `vlb`) will be 0.06, my 24 capillaries, not his 0.075.
- Cost on these small scenes: `vl` 0.75 to 1.0 s for the first call (the table of the law), then as `all`.

**Running** (15:28): `update/run.sh test_update test_update.py` -> `update/out/test_update.json`, log
`update/logs/test_update.log`: nine cases (units 9001 on three devices, fitted / lobules / sprouts 6001 on one
each, mode experiment on units 2001 on three), old forms of version 1 against version 2 pixel for pixel,
labels, `vl` against the colleague's patched copy. `run.sh` runs one job of this update at a time, nice 15,
after waiting up to some minutes for a load of 4 or less (three other agents' jobs keep it at 4.2 to 4.5).

**Next**: `fit_vl.py` (white, floor in the ring, deep slab under `vl`, on units 9001 to 9004 with the drawn
vessels under 15 um and the nerve fibre bed left out), then measures, sheets, tests, README, `update.md`.

## 15:39 Version 1's forms in version 2: pixel for pixel in nine cases; `vl` is the colleague's patch pixel for pixel

`update/test_update.py` -> `update/out/test_update.json` (module md5 9f89df9f; 11 minutes, 1.4 GB with three
scenes alive). For every case a scene of the snapshot of version 1 and one of version 2; the new module
renders `vl` between the old forms.
- Mode judging: units 9001 on AngioVue, Triton and PLEX Elite (forms `all` and `loss`, seeds 1 and 2), fitted
  6001 on AngioVue, lobules 6001 on Triton, sprouts 6001 on PLEX Elite (seed 1): every picture (three slabs),
  every linear array, the noise-free and expected arrays, the visibility thresholds and every label array
  (44 to 48 per form) are equal, element for element; also with the floor, the tails, the removal or the
  speckle switched off, and with other floor numbers through `dev=`. 48 comparisons, 0 differences.
- Mode experiment: units 2001 (the judge's bed-coded copy) on the three devices, forms `all` and `flow`, seeds
  1 and 2: equal. 12 comparisons, 0 differences.
- `vl` with the floor and display of version 1 against the form `all` of the colleague's patched copy
  (`continuity/model/code/render_vl/octa_render.py`, scene without loss): 0 pixels differ in all three slabs,
  largest difference of the linear arrays 0.0, in all six judging cases (plateau gain 1.959925 and 1.536301 on
  both sides). So what the colleague measured on his patched copy against `chainm.py` (`out/port_table.md`: on
  lobules and sprouts 6001 the patched renderer and the chain VL agree within the spread of one acquisition:
  AngioVue cut for 15 mm/mm2 0.374 / 0.379, rater's closed share 0.159 / 0.148, beading 0.176 / 0.172, tracer's
  free ends 6.4 / 6.1, ridges over V 0.538 / 0.537; Triton 0.391 / 0.391, 0.218 / 0.232, 0.153 / 0.154, 5.7 /
  5.8, 0.533 / 0.533; deep AngioVue closed share at 15 mm/mm2 0.070 / 0.076, Triton 0.154 / 0.165) holds for
  the form `vl` as it stands before its floor and display are fitted again. Unverified by me beyond that: his
  table is his measurement; mine is the pixel equality with his patch and the read of the patch against
  section 7. One difference between his table's columns that is the renderer's own floor, not the port: grain
  of the AngioVue floor 0.034 (renderer) against 0.048 (chain with the specification's start numbers).
- `vl` twice with one seed: the same pictures.
- Cost seen here: a scene of version 2 takes as long as one of version 1 plus the second looks array (units
  9001: AngioVue occupancy 20.3 -> 20.8 s, beam and law 9.6 -> 11.6 s; Triton 17.3 -> 21.8 and 5.0 -> 6.3 s; PLEX
  Elite 15.6 -> 19.9 and 2.8 -> 4.1 s; the load of the machine moved between the two builds).

Running (15:39): a trial of `update/fit_vl.py` on one eye (`tag=_trial`), to see the baseline before the
grids are fixed.

## 15:57 The numbers of the new forms: white, floor in the ring, deep slab (`update/fit_vl.py`, three devices)

Hypotheses before the run: (H1) under `vl`, on a slab that holds what a real one holds, the floor between the
capillaries is too low and too smooth (the continuity colleague, I4); (H2) the family of noise of the
specification (one scale per zone, the largest of K values) cannot mend that, because its spread does not grow
with K; (H3) target 1 cannot set a white, because its cuts are shares of the picture's own 99th percentile;
(H4) the Giarratano regions are no brighter display of ROSE-1.

Run: `update/fit_vl.py DEVICE` -> `update/out/fit_vl_DEVICE.json` (AngioVue 5 min, Triton 4.6 min, PLEX Elite
3.2 min; 1.0 to 1.4 GB with four scenes). Networks: units 9001 to 9004 WITH the switches drawn_cut_um 15 and
nerve_fibre_bed False (left out per eye: 5,900 to 6,100 of 15,800 to 16,300 drawn pieces, 64 of 170 mm; 26,000
to 27,000 pieces of the nerve fibre bed, 173 mm). Form `vl`; grids, gains and baseline on seed 1 of each eye
(4 pictures), closing table on seeds 1 and 2 (8). A trial on one eye first (`fit_vl_angiovue_3mm_trial.json`).
Cost of a candidate: squared misses in real SDs. A fault of mine found by the trial: the grain of the floor (a
robust SD of whole grey levels) takes two or three values on the AngioVue's lattice of three grey levels, and
nearly every real picture has the same one (0.0422 W; robust SD between pictures 0.001, SD 0.006); with the
robust SD the one statistic was worth 400 of a cost of 450. Mended: for the continuity measures the spread is
at least the plain SD.

**H1 holds on AngioVue and Triton, not on PLEX Elite.** Before (version 1's floor under `vl`) / real, in the
ring of 0.5 to 1.4 mm: AngioVue floor level 0.088 / 0.141 W, grain 0.022 / 0.042, black 0.003 / 0.010, grey
beside a ridge 0.090 / 0.135 V; Triton 0.136 / 0.178, 0.043 / 0.055, 0.009 / 0.011, 0.130 / 0.159; PLEX Elite
0.051 / 0.072, 0.0216 / 0.0214, 0.201 / 0.213, 0.058 / 0.073.

**H2 holds.** Best candidate with one scale per zone (the family of 3.9) against the best with a scale that
grows with the tissue of the zone, `scale x (1 + scale_per_um x thickness)`, superficial slab, 4 pictures:
| | real | family of 3.9 | with scale_per_um |
|---|---|---|---|
| AngioVue: numbers | | cells_per_um 0.05 | cells_per_um 0.03, scale_per_um 0.02 |
| cost (11 statistics) | | 27.1 | 3.3 |
| floor level; grain; black in the ring | 0.141; 0.042; 0.010 | 0.082; 0.022; 0.009 | 0.151; 0.044; 0.014 |
| ring at the pit's edge: mean; SD over V; black | 0.051; 0.061; 0.18 | 0.031; 0.042; 0.34 | 0.035; 0.048; 0.36 |
| pit: mean; SD; black | 0.025; 0.034; 0.37 | 0.027; 0.033; 0.38 | 0.027; 0.034; 0.39 |
| Triton: numbers | | cells_per_um 0.1 | cells_per_um 0.07, scale_per_um 0.008 |
| cost | | 16.7 | 1.8 |
| floor level; grain; black in the ring | 0.178; 0.055; 0.011 | 0.136; 0.043; 0.009 | 0.186; 0.056; 0.009 |
More cells (K) raise the level and leave the grain where it is; the scale is pinned by the pit. The same
growth is in a statistic that was already missed before the update and is free of vessels: the SD in the ring
at the pit's edge is 1.8 times that of the pit's core in real AngioVue pictures (0.061 against 0.034 V).
So `Noise.scale_per_um` is used in the numbers of the new forms. **It is one number per zone that the final
specification (3.9) does not have**; with 0 the module has the family of 3.9 (the numbers above), and the
forms of version 1 do not use it.

**H3 holds** (`white_check` of each fit: one picture under other whites; W, share of pixels at 255, cut that
leaves 15 mm/mm2): AngioVue white x 0.85 / 1 / 1.15 / 1.3: W 246 / 209 / 181 / 160, cut 0.329 / 0.330 / 0.331 /
0.330; only at x 0.7, where 3.7 % of the pixels are at 255 and W is 255, it is 0.386. PLEX Elite 0.252 / 0.252 /
0.253 / 0.253 and 0.300 at x 0.7 (3.3 % at 255). Triton (white per picture) 0.357 / 0.358 / 0.355, 0.365 with
its 99th percentile at 255. None of the development exports clips its 99th percentile (W: ROSE-1 210, Giarratano
regions 212, OCTAGON 239, AROMA Good 215; share at 255 under 0.001). So the white is set where it can be: the
plateau of wide vessels (the judge's V) at its real grey level, as in version 1 (AngioVue 1.243 -> 1.224 V;
PLEX Elite 0.8546 -> 0.8494; Triton keeps its white per picture), and target 1 is reported, not fitted:
cut for 15 mm/mm2 of the one picture measured, rendered / real: AngioVue 0.330 / 0.326, Triton 0.357 / 0.341,
PLEX Elite 0.252 / 0.302 (1.9 SD low).

**H4 holds** (`update/look_exports.py` -> `update/out/look_exports.json`, numbers only): grey percentiles 1 / 5
/ 25 / 50 / 75 / 90 / 95 / 99 / 99.9, Giarratano regions 1 to 30: 3 / 10 / 32 / 64 / 103 / 146 / 171 / 210 / 238;
regions cut the same way from the 30 ROSE-1 training scans (111 beside the zone): 3 / 9 / 25 / 48 / 88 / 134 /
164 / 210 / 241; share at 255: 0.0001 and 0.0002. Top and bottom are the same; the middle is fuller. A white
1.25 times lower would put the 99th percentile at 255. So the export "giarratano" has a white of its own by
the same rule as ROSE-1 (the ratio of the two real sets' 99th percentiles in regions: 210.0 / 212.1): 1.212
against 1.224 V, one per cent, inside the spread between regions. What differs between the two real sets is
not a white (content, or a tone curve; not decided here). This contradicts the coordinator's note as it
passed on the continuity colleague's reading ("an export 1.25 times brighter"); his number is the ratio of
target 1 (0.411 / 0.326), which a fuller slab gives as well.

**The deep slab** (c): gain on the judge's deep capillary ridges over V (real 0.677 ROSE-1, 0.624 OCTAGON, 0.382
AROMA): AngioVue 1.25 -> 1.465, Triton 1.25 -> 1.333, PLEX Elite 1.0 -> 0.993. Outer noise: AngioVue unchanged
(0 cells per um, scale_per_um 0: best of the grid); Triton cells_per_um 0.4 -> 0.07 with scale_per_um 0.008
(cost 12.3; family of 3.9: 20.9); PLEX Elite unchanged. Residue: 0.48 -> 0.40 (AngioVue), 0.55 (Triton), 0.26
(PLEX Elite, unchanged). Gain of the slab of both, where a real one exists (AngioVue): 1.05 -> 1.110.

Closing table, 8 pictures, rendered / real (miss in real SDs):
| | AngioVue | Triton | PLEX Elite |
|---|---|---|---|
| floor level in the ring (W) | 0.152 / 0.141 (+0.7) | 0.187 / 0.178 (+0.6) | 0.051 / 0.072 (-1.3) |
| grain of the floor (W) | 0.044 / 0.042 | 0.056 / 0.055 | 0.021 / 0.021 |
| black pixels in the ring | 0.014 / 0.010 (+1.2) | 0.009 / 0.011 | 0.203 / 0.213 |
| grey beside a ridge (V) | 0.140 / 0.135 | 0.174 / 0.159 (+1.0) | 0.058 / 0.073 (-1.5) |
| pit: mean; SD (V) | 0.026; 0.035 / 0.025; 0.034 | 0.028; 0.043 / 0.027; 0.040 | 0.113; 0.047 / 0.108; 0.048 |
| capillary ridges over V | 0.477 / 0.563 (-1.8) | 0.494 / 0.513 (-0.8) | 0.447 / 0.514 (-1.8) |
| grain of wide vessels | 0.109 / 0.099 (+1.0) | 0.065 / 0.062 | 0.129 / 0.076 (+3.7) |
| beading of ridges (judge) | 0.178 / 0.176 | 0.147 / 0.159 (-1.8) | 0.192 / 0.171 (+3.3) |
| 99th percentile W; plateau V (grey) | 202; 200 / 210; 197 | 240; 240 / 239; 239 | 207; 207 / 215; 206 |
| deep: ridges over V | 0.687 / 0.677 | 0.624 / 0.624 | 0.377 / 0.382 |
| deep: 99th percentile W | 212 / 206 | 230 / 215 (+4.4) | 138 / 125 (+1.1) |
| deep: floor level; grain (W of the slab) | 0.187; 0.045 / 0.190; 0.052 | 0.206; 0.052 / 0.241; 0.061 (-1.6; -1.9) | 0.030; 0.011 / 0.052; 0.020 (-1.7; -0.8) |
| deep: black in the ring | 0.0007 / 0.0068 (-2.0) | 0.0014 / 0.0003 | 0.305 / 0.268 (+1.2) |
| deep: grey beside a ridge (V) | 0.187 / 0.185 | 0.186 / 0.216 (-2.6; was -5.0) | 0.025 / 0.037 (-1.7) |
| deep: copy of wide superficial vessels | -0.067 / -0.062 | 0.061 / -0.005 (+0.5) | -0.001 / -0.018 |
| deep: correlation with the superficial slab | 0.029 / 0.175 (-1.1) | 0.064 / 0.269 (-4.3) | 0.030 / -0.017 (+5.8) |

What the fits did not mend, and what I think it is:
- Capillary ridges over V are 0.08 to 0.09 V low on the mended slab on all three devices (the continuity
  colleague saw "a tenth low"). With one look per capillary the specification's overlap constant leaves a
  capillary dimmer against the plateau of wide vessels; B is a number of the scene's signals, its fit is step 2
  of the specification's order (target 1 beside the judge's ridges) and was not in this task. Target 1 on the
  same pictures is met on AngioVue and Triton, because their 99th percentile is low too (W over V 1.01 against
  1.07 real on AngioVue): the top of a mended picture holds less than a real one's.
- The deep gain is set on deep ridges over V, so it takes up that miss for the deep slab (the ratio of deep to
  superficial ridges is 1.44 rendered against 1.20 real on AngioVue). On Triton the gain that gives the real
  deep ridges puts the deep slab's 99th percentile at 230 against 215.
- PLEX Elite: the start values of the look (3 pairs, CV 0.35; not run by the continuity experiment) leave the
  grain of wide vessels and the beading 3.3 to 3.7 real SDs too high (they were high in version 1 already), and
  its lines 1.9 SD too dim by target 1. Nothing of its floor moved in the fit.
- Triton's two slabs correlate 0.06 against 0.27 and AngioVue's 0.03 against 0.17: unchanged by the new forms
  (the residue of a projection only shows where it is the largest of the three terms of 3.9).

`update/apply_fit.py` wrote the numbers into `update/vl_numbers.json`; `build_module.py` made the module again
(md5 50d72562...). Quick tests of version 2 (`update/test_v2.py quick`): 45 of 50 held; the five that failed
were two faults of the tests, not of the module (a vessel of 40 um has its 8 looks on its axis only under the
new rule: 0.945 V over its whole lumen; and the mesh of the synthetic network runs through the lumen of its
artery, where a train changes the artery by up to 0.02 V, as in the reference code). Tests mended; run again below.

Running (15:57): `update/measure_all.sh` (`measure_update.py`: forms all, loss, vl, vlb and vl, vlb with the
switches, on units 6001 to 6004 and eye 6001 of lobules, sprouts, fitted, three devices; the colleague's and
the judge's measures; pictures for the sheets; cost; labels on pictures). Log: `update/logs/measure_DEVICE.log`.

## 16:07 A fault of the first fit, found by the first measures: the grain was bought with a tail; fitted again

The first measures (`measure_update.py`, AngioVue, units / lobules / sprouts 6001 with the numbers of 15:57)
showed two things that the fit had not looked at:
- **Specks.** Bright pieces of one to three pixels at 0.4 W per mm2, in the ring (part of the colleague's target
  8, which I had left out of the fit): real ROSE-1 103 (SD 16); form `vl` on the slab with the switches 154
  (units) and 167 (lobules); at 0.5 W 177 and 229 against 135.
- **Labels.** The share of the superficial centre lines that `visible_superficial` keeps fell from 0.90 to 0.93
  (`all`) to 0.67 to 0.77 (`vl`), 0.60 to 0.69 (`vlb`) and 0.58 to 0.65 (`vl` with the switches). The colleague's
  patched copy had 0.914 before and after: the fall is the fitted floor, not the look. With scale_per_um 0.02
  the level that the noise stays under in 97.5 % of the draws is 0.42 V in 100 um of tissue (0.16 V before),
  which is where the expected ridge of a capillary lies under the new look (0.36 to 0.50 V).
Reading: the grain of the floor on the AngioVue's lattice has two values, 0.022 and 0.044 W; the fit raised the
scale of the Laplace noise until the measure jumped to the real one, and a Laplace scale three times larger
brings a tail of bright specks with it. A quantised statistic was fitted with the wrong end of a distribution.

Mended in `update/fit_vl.py` (the first results are kept as `out/fit_vl_DEVICE_first.json`,
`out/measured__angiovue_3mm_first_fit.jsonl`):
- the speck count at 0.4 W is a target (it is target 8's);
- two statistics of the same residual in the same pixels that do not sit on whole grey levels,
  `update/real_floor_extra.py` (`floor_extra`: mean and 90th percentile of |picture - its 3 x 3 median| over the
  darker half of the ring, over W), measured on the real development pictures (numbers only):
  ROSE-1 training 0.0455 and 0.111 (deep 0.068, 0.166), OCTAGON 0.0536 and 0.1245 (deep 0.062, 0.145), AROMA Good
  0.0416 and 0.1256 (deep 0.037, 0.110); the quantised grain keeps half its weight;
- on the way the script measured the colleague's own four statistics of target 8 again on the same pictures:
  his numbers to the digit (ROSE-1 0.141, 0.0422, 0.010, 102.9; OCTAGON 0.1776, 0.0551, 0.0114, 137.6; AROMA
  0.0724, 0.0214, 0.2129, 92.0). So his real values of target 8 are verified by a second run of his code,
  not by a second code.
The measure queue was stopped (its rows of the forms `all` and `loss` stay: they do not depend on these
numbers) and the fits are running again from the step `inner` on (16:07).

## 16:13 Correction of 16:07: the grain was not bought with a tail; the specks are pieces of lines

H (16:07): the fitted scale of the noise is too large, and that is where the specks come from.
Run: the fit again with the speck count and the two unquantised statistics as targets
(`out/fit_vl_angiovue_3mm_second_with_specks.json`, the step `inner`; 72 candidates, 4 pictures each).
R: refuted, twice.
- Over the whole grid the speck count at 0.4 W is 144 to 178 per mm2 against 103 real: 144 with the least
  noise of the grid (one scale, cells_per_um 0.05) and 174 to 179 with scale_per_um 0.02 to 0.024. The floor
  moves it by a fifth; the rest are pieces of capillary lines that the new look breaks on a slab with the
  switches (the same thing as the tracer's free ends, 12 to 14 per mm against 10). A statistic that does not
  answer to the floor does not belong in its fit: it is recorded, not a target.
- The unquantised statistics say the same as the quantised grain: real ROSE-1 mean |residual| 0.0455 W and 90th
  percentile 0.111 W; the family of 3.9 at its best 0.024 and 0.063 (half); scale_per_um 0.016 / 0.02 / 0.024:
  0.041 / 0.045 / 0.048 and 0.102 / 0.107 / 0.117. The first fit's number (0.02) is the one that has both, and
  its 90th percentile is not above the real one. So the fitted noise is as grainy as the real floor is by three
  statistics, and the fall of `visible_superficial` is what the rule of 6.4 gives on such a floor.
What stays true of 16:07: the labels. The share of capillary centre lines that `visible_*` keeps falls under
the new forms; callers of `visible_*` and `traced_superficial` must know it (numbers per device in the cost
files of the measures).
What cannot be decided here: how much of the real grain between the capillaries is noise of the instrument and
how much is dim line that a real slab holds and a slab with the switches lacks (the continuity colleague's
last entry says the switches take too much). The fit puts all of it into the noise, because it was to be
made on that slab.
Running (16:12): the fits a third time, without the speck count as a target and with the grain at half weight
beside its two unquantised companions.

## 16:27 The fits, third run: the numbers that go into the module

`update/out/fit_vl_DEVICE.json` (AngioVue 5.5 min, Triton 5 min, PLEX Elite 3.3 min). Targets of the floor now:
level, black share and grain (half weight) of target 8, mean and 90th percentile of the unquantised residual,
the ring at the pit's edge, the black of the picture, the pit.
| | AngioVue | Triton | PLEX Elite |
|---|---|---|---|
| inner noise | cells_per_um 0.07 -> 0.03, scale_per_um 0.02 (cost 3.3; family of 3.9 at its best 59.3) | 0.1 -> 0.07, 0.008 (3.4; 35.7) | offset 0.184 -> 0.15, local background 0.5825 -> 0.5 (8.5) |
| outer noise | unchanged (0; 0) | cells_per_um 0.4 -> 0.05, scale_per_um 0.008 | unchanged |
| residue | 0.48 -> 0.40 | 0.48 -> 0.55 | 0.26 -> 0.18 |
| gain deep; both | 1.25 -> 1.464; 1.05 -> 1.126 | 1.25 -> 1.339; 1.05 (no real slab of both) | 1.0 -> 0.989; 1.0 |
| white | 1.243 -> 1.224 (giarratano 1.212) | per picture | 0.8546 -> 0.897 |
The first run's numbers for AngioVue and Triton came out again (the unquantised statistics choose the same
candidates as the quantised grain did); PLEX Elite moved this time (a lower pedestal and less local
background: floor level 0.051 -> 0.059 against 0.072, deep floor 0.030 -> 0.048 against 0.052, deep grain 0.011
-> 0.022 against 0.020, grey beside a deep ridge 0.025 -> 0.034 against 0.037).
`apply_fit.py` -> `vl_numbers.json`; module built again: md5 1827879ddf9ffd8fa2994b6174b37276.

Read at 16:25, the verification of the continuity experiment in progress (`continuity/verify/log.md`, no verdict
file yet). What bears on this module, all of it the verifier's and consistent with what I measured:
- his run of version 1's quick tests on the colleague's patched copy fails 6 of 73, one of them a real trap:
  `plateau_gain(cv, looks)` without the third argument gives the log-normal gain at the new CV (2.005 instead of
  1.960). In this module the base device keeps CV 0.45 and pairs 0, so version 1's calls give version 1's
  numbers; for a device of the new forms the gain is `plateau_gain(d.speckle_cv, d.looks_max, d.speckle_pairs)`
  and stands in every record (`plateau_gain`).
- with 8.0 looks at 40 um a vessel of 35 to 40 um no longer stops the beam: flow under it shows in the deep slab
  (his number: 0.146 V on average under the axis of a 40 um vessel after smoothing).
- the new look dims a lone capillary against the plateau by 22 % (AngioVue) and 13 % (Triton): my 0.44 to 0.49
  against 0.51 to 0.56 real for ridges over V on the slab with the switches.
- PLEX Elite (held out of the experiment): the look makes worse what fitted before; my fit above moved its
  floor and display, not its look.
- his Monte Carlo: CV 0.60 follows for one pair and four independent bands; "0.35 for Triton and PLEX Elite
  follows from nothing those devices do" (three pairs that share scans, four bands: 0.42; one band: 0.70 to
  0.85). No number is corrected yet; if his verdict gives one before I finish, the CV of those two devices
  changes in `vl_numbers.json` and their fits run again (5 minutes each).

Running (16:27): `update/measure_all.sh` from the start for the new forms (the rows of `all` and `loss` made at
16:00 stay), then `update/after_measures.sh` (cost, tests of version 2, version 1's tests and experiments on
version 2, the pixel comparison once more on the final module).

## 16:52 UTC  The verification's verdict is there (continuity/verify/verify_answer.md, 16:37); what I take from it

Read in full. Verdict: I1 and I2 "can be applied to the AngioVue and Triton presets as start values of a fit",
not to PLEX Elite as they are; four mendings first (its section 6). What it corrects and what I do:
1. **PLEX Elite** (fault 1: at 3 pairs / 0.35 ten of 17 superficial quantities get worse; "leave plex_3mm as it
   is until its CV (and overlap constant) are fitted on AROMA with I1 in; start from 0.30"). My own first
   numbers say the same (grain of wide vessels 0.129 against 0.076). -> fitted now, see 3.
2. **The CV of a look is a fitted number per device** (fault 3: 0.60 follows for one pair and four bands; 0.35
   for Triton and PLEX "follows from nothing those devices do"), **and the overlap constant becomes one**
   (fault 4: a lone capillary is 22 % (AngioVue) and 13 % (Triton) dimmer against the plateau with I1 and I2;
   on a slab without the extra vessels the ridges are 2 SD too dim; my own measure of 16:13 had found the
   same: 0.477 against 0.563, 0.494 against 0.513, 0.451 against 0.514). Its step 2: "Fit speckle_cv and
   overlap_b together in the same step, on beading, grain of wide vessels and brightness of ridges (training
   parts ...). Do not fit the white first."
3. -> **Hypothesis**: one overlap constant and one CV per device, fitted together on those three statistics
   of the judge (superficial slab), bring grain, beading and ridge brightness to the real values on the
   fit networks without a loss of what the floor fit reached. **Run**: `update/fit_core.py DEVICE` (round 1
   units 9001 to 9003 with drawn_cut_um 15 and no nerve fibre bed, form vl, seed 1; grid of 4 overlap constants
   x 4 or 5 CVs; cost: squared misses in real SDs between pictures; real: ROSE-1 training, OCTAGON, AROMA Good
   from render/out/real_reference.json), then `fit_vl.py` again (white, floor, deep slab) under the numbers
   found, then every measure of the new forms again. The measures made so far under the start values are kept
   as `out/measured__DEVICE_start_values.jsonl` (AngioVue: 4 networks; Triton: 4 networks).
4. Module (build_module.py, 15 more replacements, 54 in all): the forms "vl" and "vlb" take an overlap
   constant of their own (`Device.vl["overlap_b"]`); the scene keeps their signals beside those of version 1
   (`Scene.signals_vl`; one more stack per form and volume, no more filtering), trains use it; version 1's
   forms do not see it. `plateau_gain(device)` takes a device (fault 13: the two-argument call gives the
   log-normal gain; version 1's callers need exactly that, so the old call stays and the device call is
   the one to use for the new forms). The record of a picture names overlap_b and looks_max.
5. **The limit of the looks** (fault 14: under I1 a lumen reaches the 8 looks at 40 um, not at 35 um, so a
   vessel of 35 to 40 um lets a look through). Decision: 8 looks stay, as `chainm.py` has them (LOOKS_MAX =
   8.0), because the task holds the new forms against that reference and the residue of the deep slab is
   fitted under it; my test of the new forms checks the axis of a 40 um vessel. Said in the README as a
   decision that rests on the reference and not on a measurement.
6. Fault 8 (the closed share at equal length read off a straight line between two cuts 0.1 W apart): my
   tables took the colleague's `tables.at_length` and inherit it in the deep slab. -> a direct measure at the
   cut itself on my pictures (`update/direct_closed.py`), real values from the verifier's
   `verify/out/equal_length_direct.json` (his run, unverified by me beyond using the same function).
7. Fault 9 (judge's AngioVue reference with the test folders): my tables use the training folders only
   (0.563, 0.099, 14.0, 0.239), checked at 15:28.
Not taken up: the second label `shown_<slab>` the verifier names; N1 to N6 (networks).
State: the queue of measures was stopped after Triton's first pass (16:51); `update/fit_core_all.sh` runs
(AngioVue, Triton, PLEX; about 12 min each). Next: look at the three cost tables, `apply_fit.py`,
`build_module.py`, `fit_all.sh`, measures, tests.

## 17:10 UTC  fit_core, AngioVue: the CV of the start value stays, the overlap constant falls

`update/fit_core.py angiovue_3mm` (10 min; `update/out/fit_core_angiovue_3mm.json`; eyes 9001 to 9003 with the
switches, vl, seed 1). Real: grain of wide vessels 0.0987 (SD 0.011), beading of ridges 0.1755 (0.0088 by my
floor of a twentieth of the median), ridges over V 0.563 (0.047). The grain of wide vessels is measurable in
9 to 12 of the 12 pictures of a CV only (the judge's rule needs 240 um of wide vessel in one piece) and does
not depend on the overlap constant, so it is pooled over the constants (a fault of my first run: a cell
without it had no term in the cost; mended before the choice was made).
| overlap constant | CV 0.46 | 0.53 | 0.60 | 0.67 | ridges over V at CV 0.60 | width of ridges (um; real 20.9) |
|---|---|---|---|---|---|---|
| 0.32 (version 1, published) | 10.3 | 4.0 | 4.3 | 7.4 | 0.478 | 20.2 |
| 0.25 | 10.1 | 3.2 | 3.0 | 6.8 | 0.495 | 20.2 |
| 0.19 | 10.4 | 2.3 | 2.0 | 6.6 | 0.516 | 20.6 |
| 0.14 | 12.3 | 3.1 | 1.2 | 4.6 | 0.543 | 21.0 |
(cost: sum of three squared misses in real SDs.) Grain by CV: 0.084, 0.098, 0.109, 0.119; beading at 0.14: 0.147,
0.160, 0.172, 0.184. Reading: 0.60 is where grain (+0.9 SD) and beading (-0.4 SD) meet; the ridges answer
weakly to the constant (a ridge is kept by a curvature set against V, so dim lines leave the set: the
verifier's remark), and the least cost lies at the edge of the grid. The width of ridges, not in the cost,
is the real one at 0.14. Next: one more constant below (0.10) once the other two devices are through, to see
that the least cost is not beyond the grid; rule set now: the cell of least cost is taken; at most two
steps beyond the first grid.

## 17:20 UTC  fit_core, Triton: the published constant nearly holds, grain and beading pull the CV apart

`update/fit_core.py triton_3mm` (9 min; `update/out/fit_core_triton_3mm.json`). Real: grain of wide vessels 0.0621
(SD 0.012), beading of ridges 0.1586 (0.0079), ridges over V 0.513 (0.026).
| overlap constant | CV 0.24 | 0.29 | 0.35 | 0.41 | ridges over V at 0.35 / 0.41 | width of ridges (um; real 20.0) |
|---|---|---|---|---|---|---|
| 0.50 (version 1, published) | 13.0 | 9.6 | 5.7 | 3.9 | 0.497 / 0.497 | 19.3 |
| 0.40 | 13.9 | 10.7 | 3.5 | 2.8 | 0.515 / 0.512 | 19.3 to 19.4 |
| 0.31 | 16.5 | 7.6 | 6.1 | 4.4 | 0.535 / 0.530 | 19.8 |
| 0.24 | 21.1 | 11.6 | 6.8 | 4.8 | 0.548 / 0.553 | 20.0 |
Grain by CV: 0.047, 0.057, 0.068, 0.079 (real 0.062: a CV of 0.32); beading at 0.40: 0.131, 0.133, 0.144, 0.152
(real 0.159: a CV above 0.41). Reading: on the Triton the capillary of the changed instrument is 0.6 SD too
dim at the published constant, not 2 SD (the verifier's 13 % for a lone capillary is hidden in the judge's
median ridge); 0.40 puts the ridges on the real value. The two statistics that the look alone decides do not
agree on its CV: real capillaries bead 2.55 times the grain of wide vessels, the model's 1.9 to 2.1 times
(AngioVue: 1.78 against 1.58). Trains do not close this in the judge's measure (start-value rows: beading of
ridges with trains 0.164 to 0.177, without 0.168 to 0.180 on the AngioVue). The cost takes the middle: 0.41
with grain +1.4 SD and beading -0.9 SD. That cell is at the edge of the CV grid -> 0.47 at 0.40 is run next.
This disagreement is a miss of the form of the look (or of what a real capillary adds to its beading), not
of a number; it goes into "still missed".

## 17:28 UTC  fit_core, PLEX Elite: the start value does not hold, and neither statistic of the look is met

`update/fit_core.py plex_3mm` (8 min; `update/out/fit_core_plex_3mm.json`). Real: grain of wide vessels 0.0757 (SD
0.014), beading of ridges 0.171 (0.0085), ridges over V 0.514 (0.038), width of ridges 22.4 um.
| overlap constant | CV 0.14 | 0.19 | 0.24 | 0.30 | 0.35 | ridges over V at 0.30 | width of ridges at 0.30 (um) |
|---|---|---|---|---|---|---|---|
| 0.55 (version 1, published) | 17.6 | 6.8 | 4.3 | 5.9 | 13.5 | 0.462 | 20.4 |
| 0.44 | 23.2 | 9.1 | 6.4 | 4.2 | 11.9 | 0.494 | 21.0 |
| 0.34 | 33.8 | 14.0 | 7.0 | 4.8 | 10.2 | 0.529 | 21.7 |
| 0.26 | 47.9 | 23.8 | 10.5 | 5.8 | 9.6 | 0.558 | 22.1 |
Grain by CV: 0.047, 0.073, 0.093, 0.104, 0.118 (real 0.076: a CV of 0.19 to 0.20); beading at 0.44: 0.134, 0.145,
0.152, 0.170, 0.185 (real 0.171: a CV of 0.30). At the start value of 0.35 the plateau is 3 SD too grainy:
the verifier's finding from his side. The least cost (0.44, 0.30) leaves the grain 2 SD too high.
**Hypothesis** (17:22, before this table was complete): the number of pairs behind a look is the number that
decides how the grain of a plateau stands to the beading of a capillary. At one CV a capillary (1.3 looks)
beads alike under any shape; the plateau is the largest of 8 looks and is the less grainy the lighter the
upper end of the law; one Weibull variate at CV c has a lighter upper end than the mean of three variates
of CV 1.7 c. The start value "3 pairs" is the one the verifier found underived for Triton and PLEX Elite.
**Run**: `update/fit_core_more.sh`: AngioVue one constant below the grid (0.10); Triton CV 0.47 at 0.40; Triton
and PLEX Elite with one pair (`pairs=1`) at two constants and four CVs. `fit_core.py` keeps those cells beside
the others and chooses over all.

## 17:56 UTC  fit_core closed: the numbers of the look and the overlap constant; the hypothesis on the pairs

Runs: `update/fit_core_more.sh`, `update/fit_core_last.sh` (17:28 to 17:54; `update/out/fit_core_DEVICE.json`; tables
printed by `update/show_core.py DEVICE`).
- **AngioVue**: one constant below the grid (0.10) costs 1.13 against 0.92 at 0.14: the least cost is inside
  the grid. Taken: P 1, CV 0.60 (the start value), overlap constant 0.14 (published 0.32). Misses there:
  grain of wide vessels +0.8 SD (0.107 against 0.099), beading -0.35 SD (0.172 against 0.1755), ridges over V
  -0.4 SD (0.543 against 0.563); width of ridges 21.0 um (real 20.9; 20.2 at 0.32).
- **Triton**: CV 0.47 at 0.40 costs 4.4 against 2.8 at 0.41: inside the grid. With one pair instead of three
  (two constants, four CVs) the least cost is 2.66 (0.40, CV 0.47) against 2.79: at the same grain of the
  plateau (0.079) a capillary beads the same (0.1519 and 0.1516). **The hypothesis of 17:28 is refuted on
  the Triton.** Rule set after seeing this (said here because it was not set before): the start value of the
  pairs stays unless another number lowers the least cost by more than 1. Taken: P 3, CV 0.41 (start 0.35),
  overlap constant 0.40 (published 0.50). Misses: grain +1.4 SD (0.079 against 0.062), beading -0.9 SD (0.152
  against 0.159), ridges 0.0 SD (0.512 against 0.513); width of ridges 19.4 um (real 20.0).
- **PLEX Elite**: with one pair the least cost is 1.5 (overlap constant 0.44, CV 0.30; one constant below,
  0.34: 3.4; above, 0.55: 2.5; CV 0.24 and 0.35: 5.7 and 5.5) against 4.2 with three pairs: at a grain of 0.086
  to 0.093 the capillary beads 0.163 with one pair and 0.152 with three. Here the hypothesis holds, by more
  than the rule asks; on three eyes and one acquisition, and against the Triton's answer, that is weak
  evidence. Taken: P 1, CV 0.30 (start 0.35; the verifier's "start from 0.30"), overlap constant 0.44
  (published 0.55). Misses: grain +0.7 SD (0.086 against 0.076), beading -0.9 SD (0.163 against 0.171), ridges
  -0.3 SD (0.501 against 0.514); width of ridges 21.2 um (real 22.4, SD 0.8: -1.6 SD).
What no number of this family mends: real capillaries bead more against the grain of real plateaus than the
model's (AngioVue 1.78 against 1.61; Triton 2.55 against 1.92; PLEX 2.26 against 1.89 after the fit).
On the grain of wide vessels alone (what the look alone decides, with no capillary in it) the CVs would be
0.54, 0.32 and 0.26; the fit takes the three statistics the verifier named.
`update/smoke_lone.py` under the new constants: a lone capillary of 6.5 um reads 0.428 V (AngioVue) and 0.388 V
(Triton) with speckle; trains leave 0.942 and 0.947 of its mean, so `TRAIN_RIDGE_LOSS` 0.06 stands.
Numbers into the module: `apply_fit.py`, `build_module.py` (54 replacements, md5 2c43e954).
Running (17:56): `update/refit_chain.sh`: fit_vl.py for the three devices under the new core numbers (the fits
made under the start values are kept as `out/fit_vl_DEVICE_third_at_start_values.json`), apply, build, quick
tests, then `measure_all.sh` (all measures of the new forms again; `all` and `loss` rows stay) and
`after_measures.sh` (direct closed share, cost, tests of version 2, version 1's tests and experiments on
version 2, the pixel comparison on the final module). Expected end: about 20:00.

## 18:32 UTC  White, floor and deep slab fitted again under the fitted look and constant; first measures

`update/refit_chain.sh` (17:56 to 18:19): `fit_vl.py` for the three devices (`update/out/fit_vl_DEVICE.json`; read
with `update/show_fit.py DEVICE`), `apply_fit.py`, `build_module.py` (module md5 07f75f0f), `test_v2.py quick`.
Numbers of the new forms now (`update/vl_numbers.json`):
- AngioVue: P 1, CV 0.60, overlap constant 0.14; white 1.243 V (export giarratano 1.230); inner noise cells per
  um 0.03, scale per um 0.016 (cost 3.1; best of the family of 3.9: 42.1); outer noise as version 1; residue
  0.26; gain of the deep slab 1.211, of the slab of both 0.967.
- Triton: P 3, CV 0.41, overlap constant 0.40; white per picture; inner noise 0.07, 0.008 (cost 3.3; family: 34.1);
  outer noise cells per um 0, scale per um 0.008 (cost 10.6; family 15.4); residue 0.55; gain of the deep slab
  1.288.
- PLEX Elite: P 1, CV 0.30, overlap constant 0.44; white 0.8893 V; inner offset 0.15, local background 0.5;
  outer noise as version 1; residue 0.18; gain of the deep slab 0.873.
On the fit networks (9001 to 9004, switches, vl, eight pictures; miss in real SDs): AngioVue V 196 (197), W 205
(210), floor level 0.150 W (0.141; +0.6), grain 0.0435 (0.0422), ridges over V 0.532 (0.563; -0.7), grain of wide
vessels 0.116 (0.099; +1.6: the four eyes of this fit, not the three of fit_core), deep ridges 0.676 (0.6765),
deep W 197 (206), deep beading 0.171 (0.189; -3.7), deep black pixels 0.0006 (0.0068), slab correlation 0.02
(0.175; -1.2). Triton: floor level 0.187 (0.178), grain 0.0556 (0.0551), ridges 0.504 (0.513), deep W 228 (215;
+3.9), deep ground 0.1845 V (0.2163; -2.7), deep floor level 0.202 (0.241; -1.8), slab correlation 0.07 (0.27;
-4.2). PLEX Elite: V 206.5 (206), floor 0.063 (0.072), ridges 0.490 (0.514), deep W 129 (125), deep black
pixels 0.21 (0.27; -1.8), grey on wide vessels 18 (27.5; -1.9).
White check (eye 9001; the cut that leaves 15 mm/mm2 under whites x 0.7 / 0.85 / 1 / 1.15 / 1.3): AngioVue 0.437
(4.5 % of pixels at 255) / 0.367 / 0.367 / 0.368 / 0.367; Triton 0.366 / 0.366 / 0.356 / 0.356 / 0.355 (white per
picture; under 1 the ceiling of the JPEG is reached); PLEX Elite 0.400 (4.0 % at 255) / 0.344 / 0.345 / 0.344 /
0.344. Target 1 cannot set a white: confirmed under the final numbers.
Quick tests: 55 of 56; the one failure is my test's, not the module's (on PLEX Elite the display takes a local
background off, so trains in the capillaries move the wide vessel by 0.3 % on average; the limit of the mean
difference is now 0.01 V for such a display).
**First measures under the fitted numbers** (AngioVue, units 6001; `update/logs/measure_angiovue_3mm.log`):
the cut that leaves 15 mm/mm2 of line is 0.417 for vl on the network as delivered (real 0.326; version 1's
`all` 0.406; vl under the start values 0.368) and 0.363 with the switches (start values 0.316); the rater's
closed share 0.397 (real 0.008; `all` 0.481; start values 0.187) and 0.044 with the switches (0.021).
**Reading**: with the overlap constant fitted so that a capillary has its real brightness and width on the
mended slab, the changed instrument alone no longer opens a full network: what the verifier warned of
("N1 and N2 cannot be judged by anything read at a fixed share of white until it is fitted"). The open look
of the start values was partly a capillary that was too dim. This has to stand at the head of the report.
Running: `measure_all.sh` (first pass on AngioVue done at about 18:31; Triton, PLEX, then units 6002 to 6004),
then `after_measures.sh`.

## 20:02 UTC  The measures under the fitted numbers; sheets; what the deep slab still lacks

Runs: `update/measure_all.sh` (18:19 to 19:52 on a machine with a load of 5 to 8; `update/out/measured__DEVICE.jsonl`:
seven networks a device, eight variants on eye 6001 of units and designs, six on units 6002 to 6004),
`update/direct_closed.py real ...` (19:55; `update/out/direct_closed.json`), `update/tables_update.py`,
`update/condensed_tables.py` (`update/out/table_update_DEVICE.md`, `update/out/condensed_tables.md`),
`update/make_sheets_update.py DEVICE out=../sheets` and `... restricted`.
- Closed share at the cut that leaves 15 mm/mm2, computed at the cut with the colleague's own function, real:
  AngioVue 0.076 (SD 0.035; off the line 0.089), deep 0.037 (0.042); Triton 0.157 (0.158), deep 0.059 (0.065);
  PLEX Elite 0.070 (0.089), deep 0.044 (0.056). The first four are the verifier's numbers to the digit.
- Superficial slab, units (four eyes), real / all / vl / vl with switches / vlb with switches. Cut for 15 mm/mm2:
  AngioVue 0.326 / 0.388 / 0.402 / 0.359 / 0.345; Triton 0.341 / 0.378 / 0.379 / 0.344 / 0.341; PLEX 0.302 / 0.293 /
  0.350 / 0.317 / 0.312. Rater's closed share: 0.008 / 0.369 / 0.297 / 0.072 / 0.056; 0.018 / 0.284 / 0.170 / 0.036 /
  0.031; 0.002 / 0.049 / 0.139 / 0.034 / 0.034. Closed share at the cut: 0.076 / 0.401 / 0.305 / 0.197 / 0.154; 0.157 /
  0.375 / 0.265 / 0.117 / 0.112; 0.070 / 0.342 / 0.349 / 0.233 / 0.176. Tracer's free ends per mm: 10.1 / 3.7 / 5.1 /
  6.9 / 8.6; 10.4 / 5.9 / 8.2 / 10.8 / 12.5; 13.8 / 13.0 / 8.7 / 10.4 / 11.6. Ridges over V: 0.563 / 0.567 / 0.602 /
  0.548 / 0.553; 0.513 / 0.539 / 0.564 / 0.516 / 0.529; 0.514 / 0.525 / 0.553 / 0.504 / 0.535. Width of ridges (um):
  20.9 / 20.1 / 21.4 / 20.8 / 21.2; 20.0 / 19.3 / 19.8 / 19.4 / 19.6; 22.4 / 20.6 / 21.7 / 21.1 / 21.2.
- **Reading.** (1) As delivered, the new forms are as closed as version 1 by the cut on AngioVue and Triton
  and more closed on PLEX Elite; they are more open by the closed shares and the free ends on AngioVue and
  Triton. (2) With the switches the Triton is on the real values in nearly every row, the AngioVue within
  about one SD in most (not the closed share at the cut, 0.15 to 0.20 against 0.076), PLEX Elite about as near
  as version 1 was on the network as delivered. (3) On PLEX Elite the new forms are no gain in the
  superficial slab. (4) The verdict's fit has moved the weight of the answer "why does a real bed look open"
  from the instrument to what the slab holds.
- Deep slab, units, real / all / vl / vlb / vlb with a quarter of the deep strands out. Rater's closed share:
  AngioVue 0.049 / 0.737 / 0.661 / 0.528 / 0.305; Triton 0.192 / 0.703 / 0.518 / 0.274 / 0.140. Free ends: 8.5 / 2.4 /
  2.7 / 3.3 / 4.3; 6.1 / 2.1 / 3.2 / 5.0 / 6.1. Beading: 0.251 / 0.179 / 0.188 / 0.197 / 0.193; 0.210 / 0.175 / 0.195 /
  0.208 / 0.204. Width of deep ridges: AngioVue 19.9 / 19.8 / 21.2 / 21.2; Triton 18.9 / 19.5 / 19.3 / 19.4; PLEX
  21.3 / 17.1 / 17.5 / 18.0. **On the Triton the deep slab of the units with trains is within one real SD in
  rater's share, closed share at the cut, free ends, beading and cut; on the AngioVue it is far off in all
  of them, and the overlap constant fitted on superficial ridges makes its deep ridges 1.3 um too wide.**
- Labels sit within 0.10 px of their pictures under every new form (worst of seven networks a device);
  `visible_superficial` keeps 0.89 (AngioVue), 0.58 (Triton), 0.79 (PLEX) of the centre lines under vl against
  0.93, 0.92, 0.79 under all; deep 0.87, 0.87, 0.95 either way. Peak memory 1.15 to 1.31 GB.
- Sheets looked at (an AI model's eye, weak evidence): `sheets/pixels_vl_superficial_angiovue_3mm.png`,
  `sheets/pixels_vl_superficial_triton_3mm.png`, `sheets/pixels_vl_deep_triton_3mm.png`,
  `sheets/pixels_vl_deep_plex_3mm.png` and the restricted deep sheet of the AngioVue. Superficial: `all` is smooth
  closed wire on a clean ground; `vl` is the same wire, grainier, on a ground with texture; with the switches
  the bed is sparser and dotted and nearest to the real pictures, whose lines are lumpier and whose loose
  ends are more. Deep: the rendered slab is a honeycomb of even unbroken lines in every form; the real ones
  are a tangle of dotted threads (Triton), broad lumpy strands (AngioVue) or a dark grainy field with a few
  dim threads (PLEX Elite). Not looked at: the PLEX superficial sheet, the three overview sheets after the
  refit (the AngioVue overview was looked at under the start values).
Running (20:02): `after_measures.sh`: cost (running), then test_v2, version 1's tests and experiments on the
new module, the pixel comparison on the final module. Next: put the module in place, README.md, update.md.

## 20:14 UTC  Five notes of the coordinator read late (16:43, 17:44, 17:45, 18:16, 19:05); what follows from them

They lay in this folder and I saw them at 20:12, when I listed it. What each asks, and where I stand:
- 16:43 (the verdict): fit `overlap_b` with `speckle_cv`, the white not first; PLEX Elite not as it is; training
  folders only; `vlb` "is wanted for the judging as a second arm beside vl"; the probe is no model: a picture
  with the switches is named a probe wherever it is shown or scored, and network changes are judged at equal
  length of line, never at a fixed share of white. Done before I read it, except the naming: sheets and
  tables now say "probe" (`make_sheets_update.py`, `condensed_tables.py`), and the tables gain the free ends at
  the cut that leaves 15 mm/mm2. Its point 4 (7 looks) is taken back by 17:44: 8 looks stand for version 2.
- 17:44, 17:45 (raw complex volume, `octa/rawlaw/`): bear on the disagreement of grain and beading; the test of
  17:45 (3 um per look, no ceiling) is replaced by that of 18:16.
- 18:16: "the fall of your overlap constant (AngioVue 0.32 to 0.14) is probably I1 being paid back. Do not
  deliver 0.14 as an instrument number without saying so." And one test asked for: a form "v" with version
  1's looks and the law of I2 at the published constant, CV 0.55 and 0.60 (AngioVue), 0.30 and 0.35 (Triton),
  limit of 8 and of 6 looks, beside `vl` at the fitted numbers.
- 19:05 (the raw experiment checked): the claim that the raw data decide for version 1's looks is withdrawn;
  the choice between the two counts is open; both forms are candidates; `scale_per_um` is to be kept, with
  the remark that a mask or a black point produces such a growth; a look of a split-spectrum device is
  correlated along depth, so CV, limit of looks and overlap constant cannot be fitted one at a time; the tail
  under a vessel has its own grain and a weight that rises with calibre.
**Hypothesis** (the coordinator's, 18:16): with version 1's looks the law of I2 meets grain of wide vessels,
beading of ridges and ridge brightness at the published overlap constant, so that the fall of the constant
under `vl` is I1 being paid back. **Run** (queued behind the tests and the cost, one process at a time):
`update/test_v_form.py angiovue_3mm`, `... triton_3mm`, `... table` -> `update/out/measured_v__DEVICE.jsonl`,
`update/out/v_form.md`. "v" is made without touching the module (the function that gives the looks an A-scan
sees is replaced for that process); units 6001 to 6004, as delivered and as the probe; floor and display
those of `vl`. "v" is therefore NOT a form of the delivered module: adding it needs its own floor fit, labels
and the whole of the tests again, which would not end tonight; the script shows the three lines it takes.
Also queued: `update/cost_cpu.py` (the cost of the forms in processor time: the clock times of
`cost_update.py` on this busy machine vary by a factor of two; by them one `vlb` costs 1.3 (AngioVue), 2.6
(PLEX Elite) and 2.6 to 4.5 (Triton) times one `vl`).

## 21:02 UTC  Tests so far on the final module; documents written with the pending results marked

Module under test: `update/octa_render.py`, md5 07f75f0f16641738ce0800e6f97aa77b (not yet copied over
`octa_render.py` of this folder, which is still version 1; it goes in when the pixel comparison has passed).
- `update/test_v2.py` (20:16): 65 of 65.
- `update/run_v1_tests.py` (20:25): version 1's 98 checks, 98 pass.
- `update/run_v1_experiments.py` (20:49): nine cases (units, mesh, growth 2001 on three devices, mode experiment):
  0 pixels differ from the stored pictures of E3 and E6, 0 numbers differ from version 1's file.
- `update/cost_update.py` (20:08; clock times on a machine with a load of 5 to 8): one acquisition as the first
  form of its seed, fitted 6001: AngioVue all 1.9 s, vl 4.7 s, vlb 6.3 s; Triton 1.2, 2.3, 10.2 s; PLEX 1.0, 2.3,
  5.9 s. The times of one form vary by a factor of two between repeats, so the ratio vlb over vl (1.3; 2.6
  to 4.5; 2.6) is not safe on the Triton -> `update/cost_cpu.py` (processor time) is queued.
- `update/test_update.py` on the final module: running since 20:52; first case (units 9001, AngioVue): old
  forms the same in 9 comparisons, vl at the start values the colleague's patched copy pixel for pixel.
Written: `README.md` and `update.md` of this folder, made by `update/fill_docs.py` from `update/README_final.md`,
`update/update_final.md`, `update/doc_parts/*.md` and `update/doc_tokens.json`; what is not known yet is marked
PENDING in them (the pixel comparison, the cost in processor time, the form "v").
**For whoever takes over**: (1) when `update/logs/test_update_final.done` says 0, read `update/out/test_update.json`
(keys `case@07f75f0f`), then `cp update/octa_render.py update/render_design.py update/course_rule_driver.py .`;
(2) `update/logs/cost_cpu.done` -> `update/out/cost_cpu.json`; (3) `update/logs/v_form_table.done` ->
`update/out/v_form.md`; (4) put the three results into `update/doc_tokens.json` (FINALCOMPARE, COMPARISONS,
PATCHCOMPARE, COSTLINE, COSTFULL, VLBCOST, VBRIEF, VFORM, END), run `update/fill_docs.py`, and check that no
PENDING is left in `README.md` and `update.md`.

## 21:26 UTC  The pixel comparison passed on the final module; the module is in place; a fault of my test found

- `update/test_update.py` (20:52 to 21:24; `update/out/test_update.json`, keys `...@07f75f0f`): nine cases, 60
  comparisons, 60 the same (pictures, linear arrays, noise-free and expected signals, thresholds, 40 to 48
  label arrays each); `vl` at the experiment's start values is the colleague's patched copy pixel for pixel in
  the six judging cases (plateau gains 1.959925 and 1.536301 on both sides).
- **In place** (21:24): `octa_render.py` of this folder is now version 2 (md5 07f75f0f16641738ce0800e6f97aa77b, sha256
  475243b06213a6ebfa49a0d5ca71bb334e3c3d1bb8112ef08ebfe6fc66d9d2e4), with `render_design.py` (version 2) and
  `course_rule_driver.py`. Version 1's `render_design.py` is kept as `update/v1_files/render_design_v1.py` (it is the
  snapshot's). Checked from this folder: the module loads, finds `octa/twigs/run.sh` and the driver, shows
  the fitted numbers, and its command line lists the new arguments.
- **Fault found**: `update/test_v2.py` loads the module from `update/`, where `TWIGS_RUN` (three folders above the
  module) points to a file that is not there, and its two checks of the course rule were skipped silently
  in every run: the switch `course_rule` has not been tested. -> `update/test_course_rule.py` (the same two
  checks, a refusal and a render, on the module in place) is queued behind the running job.
- Queue (21:27, `update/after_tests4.sh`): `test_v_form.py angiovue_3mm eyes=6001,6002` (running), the course-rule
  test, `test_v_form.py triton_3mm eyes=6001,6002`, its table, `cost_cpu.py`, the eyes 6003 and 6004, the table.

## 21:59 UTC  The course rule tested, the form "v" measured, the cost in processor time; documents final

- `update/test_course_rule.py` on the module in place (21:38): 4 of 4 (T6@20 on lobules 6001 moves 6,534 nodes of
  drawn pieces by at most 19.5 um, rms 7.7 um; with a cut the rule comes first; another rule is refused; the
  moved network renders and its record names the rule).
- `update/test_v_form.py` (21:25 to 21:49, the eyes 6001 and 6002; `update/out/v_form_two_eyes.md`). On the probe,
  miss in real SDs of grain of wide vessels / beading of ridges / ridges over V / width of ridges: AngioVue
  `vl` +1.6 / 0.0 / -0.3 / -0.1; "v" at CV 0.55 and 8 looks +0.6 / -1.5 / -0.7 / -1.6; at 0.60 +1.7 / -0.7 / -0.9 /
  -1.8. Triton `vl` +0.9 / -0.2 / +0.1 / -1.2; "v" at 0.30 -0.2 / -2.8 / +0.2 / -1.6; at 0.35 +0.75 / -1.8 / +0.3 /
  -1.6. A limit of 6 looks makes the grain worse. **Reading**: the coordinator's hypothesis holds in its first
  half (with version 1's looks the published overlap constant gives the real ridge brightness: the fall of
  the constant under `vl` is I1 being paid back) and not in its second ("v" does not meet grain and beading
  together, and its ridges are 0.8 to 1.2 um too narrow). On the probe `vl` at fitted numbers meets three of
  the four, "v" unfitted two; the comparison is not even, and "v" is not a form of the module.
- `update/cost_cpu.py` (21:58; processor time, fitted 6001): one acquisition: AngioVue all 1.2 s, vl 2.8 s, vlb 5.0
  s; Triton 0.54, 1.43, 3.85 s; PLEX 0.68, 1.53, 4.1 s: vlb costs 1.8, 2.7, 2.7 times vl (4.0, 7.1, 6.0 times all).
- `README.md` and `update.md` made again by `update/fill_docs.py`; no PENDING left in them.
**State at 21:59.** Done: the module of version 2 in place and tested; the fits; the measures; the sheets
(`sheets/sheet_vl_DEVICE.png`, `sheets/pixels_vl_superficial_DEVICE.png`, `sheets/pixels_vl_deep_DEVICE.png`; three
with ROSE-1 pictures under `octa/restricted/_sheets/round2_judging/` only); `README.md`; `update.md`.
**Still running** (the queue `update/after_tests4.sh`, one process at a time, low priority): `test_v_form.py` for
the eyes 6003 and 6004 on AngioVue and Triton, then its table (`update/out/v_form.md` then holds four eyes; the
table in `update.md` is the two-eye one). Nothing else is started.
**Next, for whoever goes on**: the form "v" as a form of the module with its own fit of CV, limit of looks and
floor (and, by the raw experiment's check, the correlation of a look along depth), fitted together; the
grain of wide vessels against the beading of capillaries; the deep slab of the AngioVue; the second label.
