# Running log: specification of the OCTA instrument model

Kept by the agent that writes `judging_instrument/panel.md` and `design/instrument_spec.md`.
Times are UTC on 2026-12-03. Newest entries at the bottom. Each entry says what was looked at or run,
what was expected (the hypothesis), what came out, and what follows from it.

All scripts of this log are in `judging_instrument/spec_work/scripts/`; nothing outside
`judging_instrument/` is written (the designers' folders and the repository are read only).

## 05:38 Start

Found on disk: `key/key.json` (72 tiles), `ratings/rater_1.json`, `rater_2.json`, `rater_3.json`
(72 ratings each: `p_real` 0 to 100, `anatomy`, `instrument`, `why`), `measure.md` (216 kB),
`engineering.md` (101 kB), and `design/capillaries_spec.md` (105 kB, written 04:15; a copy
`capillaries_spec_v1.md` appeared at 05:23, same size). So the network specification exists and the
interface need not be marked provisional as a whole; I will check whether the two files differ.

Plan:
1. Score the panel (script, no rendering): by real / instrument, slab, device preset, capillary design,
   rater; sort the reasons into vessel faults and picture faults. Write `panel.md`.
2. Read both designs in full, their code where the text is unclear, the two judges' reports in full,
   the capillary specification, the evaluation protocol (sections 2, 3, 6, 9.3), the research notes on
   imaging.
3. Decide each step of the chain from the evidence. Where a decision rests on something neither
   prototype showed, either test it with a small experiment (one process, under 2 GB) or mark it untested.
4. Write the specification.

Hypotheses at the start (to be checked, not assumed):
- H1. The panel cannot separate the two instruments from the networks: all rendered tiles will be scored
  near zero because the capillary beds give them away (the tile maker and all three raters say so).
- H2. The two judges' reports already imply the trunk of the design: depth handling from the thin
  volume, organisation and labels from the export prototype. What they leave open is the capillary
  brightness law (axial gate against picture-plane law), which the measuring judge says no bench paper fixes.
- H3. A law exists that meets Su's B, Mo's mean widening and the real ridge brightness at once; the
  measuring judge gives candidate constants (picture plane: beam 8.6 to 12 um, B 0.32 to 0.55; volume:
  gate 10 um or B 0.15). I have to pick one and say what remains untested.

## 05:40 Experiment P1: scoring of the blind panel

Ran `scripts/score_panel.py` (reads `key/key.json` and `ratings/rater_*.json`, writes `spec_work/panel_scores.json`).
Scales as used by the raters: `p_real` 1 to 96 of 100; `anatomy` 2 to 9 and `instrument` 2 to 9 of 10.

Result (H1 confirmed):
- Real tiles: mean p 90.2 (all 72 ratings above 50; lowest 78). Thin volume ("physics"): mean 6.4 (highest 24).
  Export: mean 4.9 (highest 18). No rendered tile above 50 by any rater. Every rater separates the groups
  completely (lowest real 78 to 88 against highest rendered 12 to 24).
- Thin volume minus export on the same network, preset and slab (24 pairs, mean of three raters): +1.5 points of
  100 (19 pairs higher, 2 lower, 3 ties). It rests on rater 3 (all 24 pairs higher, +3.1); raters 1 and 2 are
  split (8 against 10; 12 against 7). Instrument score (1 to 10): 3.43 against 3.40. Anatomy score: 2.76 against
  3.03 (the same networks; the thin volume hides capillaries, so its beds are scored as missing).
- Preset matters more than prototype: Triton tiles 7.1 to 8.7, PLEX tiles 2.8 to 4.2.
- Capillary design: mesh 5.4 / 7.1, units 5.9 / 6.8, growth 3.5 / 5.4 (export / thin volume).
- Real tiles by set: OCTAGON 93.4 superficial, 92.2 deep; AROMA 90.5 superficial, 84.7 deep.

What I looked at myself: two contact sheets (`spec_work/panel_sheet_superficial.png`, `panel_sheet_deep.png`;
OCTAGON and AROMA are open sets, no ROSE picture). My reading agrees with the raters: real Triton capillaries
are short dotted strokes with the grain on them; thin-volume tiles are smooth trunks over a faint bed (PLEX:
trunks with periodic beads on striped noise); export tiles are an even bright net of unbroken lines.

Conclusion: the panel does not choose between the instruments. It does say what both lack as pictures. The
reasons are sorted into vessel faults and picture faults in `panel.md`.

## 05:44 Reading

Read in full: both `design.md`, the export README, `research/imaging_verified.md`, `measure.md` sections 1, 2
(AngioVue 3 mm tables), 3 to 10.

Notes that bear on decisions:
- The measuring judge's grid (measure.md 4.3, 5.8) shows that the thin-volume law with its axial gate as a free
  number runs from the thin-volume prototype (gate 18 um: a lone 6 um capillary reads 0.23 of the plateau) to
  the export prototype's law (gate 5 um: 0.49; export 0.52). So the two "laws" are one family with one number
  between them. Real ridges (0.51 to 0.56 V on three devices at 3 mm) need about 0.41 to 0.46 for a lone
  capillary (a ridge in a mesh reads about 0.1 V above a lone capillary).
- Hypothesis H4 (new): beam 8.6 um, B = 0.32 as Su published it (a channel 17 um deep fills a gate of 10 um and
  less, so Su's B needs no correction for axial fill) and an effective gate of about 6 um give Su, Mo's mean
  (5.3 to 6.1 um) and the real ridge brightness at once, for lumens of 6 um. The judge's grid brackets this
  point (gate 5 and 10 um, B 0.26 and 0.47) but did not render it. To be tested on the bench and in one eye
  before it goes into the specification (experiment E1).
- Display: real slabs of one scan are not on one scale (deep about 1.25 times brighter than the same structures
  in the combined slab, ROSE-1); neither prototype has it.
- Speeds: both prototypes use alpha = 2 per ms at 1.3 mm/s; the designs' networks run 4 to 7 times too slow. The
  capillary specification has to be checked for the speed level it promises.

(Correction of this log: the two headings above first carried the times 05:45 and 05:50, which I had guessed;
the clock says the work was done at about 05:40 and 05:44. Times from here on are read from the clock.)

## 05:47 More reading; experiment E1 started

Read in full: `engineering.md`; `capillaries_spec.md` sections 0, 1, 2, 3.3 to 3.6, 4, 5.3, 5.4, 6, 7, 9, 10 and
the appendix; faults 13, 17, 23 and 27 of `judging/spec_attack.md`; `eval/protocol.md` sections 1, 2, 3, 6, 9.3;
`research/prior_work_verified.md` (table of targets); `data/inventory_checked.md`; `restricted/README.txt`.

Facts that the instrument specification has to take from them:
- The network arrives in exchange format version 1: node `depth` is mm below the ILM at (x, y) and may be
  negative (a wide vessel above the ILM of the layer model); segment `radius` in mm, `kind` by role, `bed`
  0 to 4 (4 = between beds), `role` 0 to 12, `speed` = mean over the lumen (not of red cells). Capillary
  lumen 6.5 um (diameter) times a spread per vessel. Field + margin of 0.4 mm are in the files.
- The layer file has six surfaces on a 20 um grid (z_nfl_gcl ... z_opl_onl, z_rpe); `z_rpe` is Bruch's
  membrane by the layer model's own text. It has no reflectance and none of HFL/ONL, ELM, EZ.
- The capillary specification is being revised against an attack of 32 faults (answers started 05:23); the
  file on disk is still the attacked version (byte-identical to `capillaries_spec_v1.md`). Fault 13 (Zeiss
  rule cuts through the deep bed; four surfaces missing) and fault 23 (network deeper than the instrument's
  volume near the disc, lumens above the ILM far out) are about this interface. I will check the file again
  before I finish and mark each requirement as met or not met by the version then on disk.
- The harness reads `SET/meta.json`, `images/<id>.png` and `labels/{all,large,thick,thin}/<id>.png`; one
  folder is one slab; pixel size 9.87 um; label rules may be fitted on the training parts of the real sets
  only. Baselines: pixel fractions of labels decide much of the Dice (strokes 2.3 px for large vessels).

Experiment E1 (running in the background, one process): `scripts/e1_bench.py` runs the unchanged thin-volume
prototype through the measuring judge's bench code for (beam 8.6 um, B 0.32, gate 6.5 / 5 / 8 / 10 um).
Expectation (H4): at a gate of 5 to 6.5 um a lone 6 um capillary reads 0.40 to 0.46 of the plateau, Mo's
mean widening over Mo's lumens stays within 5.3 to 6.1 um, Su's thin channels read 0.71 and 0.81 of the
64 um channel (as in the export prototype without its blur of the eye), because a channel 17 um deep fills
such a gate.

Experiment P2: `scripts/panel_reasons.py` counts how often each fault is named in the raters' 144 one-line
reasons for rendered tiles (patterns written after reading all of them; `spec_work/panel_reasons.json`).
Result in short: "bed too dim, sparse or missing" is named for 23 of the 24 thin-volume tiles and 1 of the 24
export tiles; "too bright, too dense" for 0 and 12; "closed cells" for 14 and 23; "stripe or row noise" for
12 (all PLEX) and 4; "full-width hairlines" for 11 and 5; "pearls on wide vessels" for 9 and 6; "smooth grey
ghosts of trunks in the deep slab" for 4 and 12; grain praised as instrument-like for 0 and 8 (export Triton).
The same words occur as praise in reasons for real tiles ("ragged ring", "beaded"), so the counts for real
tiles are not faults.

## 05:55 Experiment E1: result

`scripts/e1_bench.py`, output `spec_work/e1_bench.json`, 53 to 62 s per set (unchanged thin-volume prototype,
AngioVue 3 mm preset, beam 8.6 um, B 0.32; the judge's readings).

| axial gate (um) | lone noise-free vessel of 5 / 6 / 6.5 / 7 / 8 um over the plateau | Mo's widening, noisy pieces read as Mo, weighted to Mo's lumens (um) | slope (um per um) | Su: channels 8 / 12 / 24 / 32 um over 64 um | plateau at 17.4 / 23.0 um steps |
|---|---|---|---|---|---|
| 5 | 0.37 / 0.46 / 0.49 / 0.52 / 0.57 | 5.46 | -0.30 | 0.713 / 0.794 / 0.900 / 0.935 | 0.988 / 0.983 |
| 6.5 | 0.33 / 0.41 / 0.44 / 0.47 / 0.52 | 5.27 | -0.32 | 0.713 / 0.794 / 0.900 / 0.935 | 0.988 / 0.983 |
| 8 | 0.29 / 0.36 / 0.39 / 0.42 / 0.47 | 5.10 | -0.34 | 0.712 / 0.793 / 0.899 / 0.934 | 0.988 / 0.983 |
| 10 | 0.25 / 0.31 / 0.34 / 0.37 / 0.41 | 5.00 | -0.38 | 0.707 / 0.789 / 0.897 / 0.933 | 0.988 / 0.983 |
| published | no bench value for a round capillary | 5.7 (two standard errors 0.4) | none found | 0.768 / 0.837 / 0.934 / 0.945 | 0.892 / 0.838 |

Reading:
- H4 holds on the bench as far as it goes: with Su's B as published and a gate of 5 to 6.5 um a lone 6.5 um
  capillary reads 0.44 to 0.49 of the plateau, Mo's mean stays inside 5.3 to 6.1 um (at 6.5 um it is at the
  lower edge), and Su's channels read exactly as with the nominal pair (gate 18 um, B 0.26), because the
  channel fills the gate either way.
- But a gate as short as the lumen is the column law in all but name, and it cannot be had on depth bins of
  5 um: a Gaussian gate of 6 um FWHM on 5 um bins has weights 0.77 / 0.11 / 0.11, so a 6 um capillary reads
  0.80 of a full bin when it lies in the middle of a bin and 0.53 when it lies on a bin border (my
  arithmetic). The bench vessel lies 0.5 um from a bin centre, so the table is the bright end of that range.
- In the eye the judge's own renders say more than the bench: thin volume, gate 5 um, B 0.26, every capillary
  6 um, saturated: ridges 0.464 V, median grey 62, density 0.366 (real ROSE-1: 0.556 V, 46, 0.314). Its ridges
  in the eye (0.464 V) are below its lone capillary (0.49), where the export prototype's are above (0.65
  against 0.52). So something besides the law sets the brightness of a capillary against a wide vessel.

Hypothesis H5 (new): that something is the maximum projection over speckled depth cells. A wide vessel fills
several cells, each with its own speckle, and the maximum over them is biased upward; a capillary fills one
or two. The plateau V rises, the capillary does not, and the grain of a wide vessel falls below the beading
of a capillary. Real AngioVue pictures have exactly that pair (grain of wide vessels 0.098, beading of
capillaries 0.177: ratio 0.55); the thin volume has 0.144 and 0.173 (its speckle is correlated over the 18 um
gate, so a wide vessel has two looks), the export prototype 0.097 and 0.116 (its speckle has no depth).
If H5 holds, the column law of the export prototype (beam 8.6 um, B 0.32, no axial dilution) placed in depth
cells with speckle per cell before the maximum should give, with capillaries of 6.5 um: ridges near 0.5 to
0.56 V (the export prototype alone: 0.68 to 0.74), beading near 0.17, grain of wide vessels near 0.10.
Test: experiment E3, a small implementation of that core chain (occupancy cells, beam, law, speckle per
cell, maximum, two merged volumes, smoothing, display) on one network of a capillary design, measured with
the judge's `measures.py` like every other picture.

## 06:05 Experiments E3 and E4: the picked core chain, measured (H5 confirmed)

`scripts/e3_core_chain.py` (220 lines, 5 to 17 s and 0.33 to 0.44 GB per setting, one process): occupancy of
5 um depth cells on a fine grid of a quarter pitch; Gaussian beam of 8.6 um with the travel of the beam during
an A-scan; overlap law per cell in the plane with B = 0.32 and no axial dilution (the export prototype's
law); two volumes with crossed fast axes; log-normal speckle per cell and A-scan before the maximum over the
cells of the slab; a small exponential noise per cell; mean of the volumes, smoothing of 0.5 px, display.
Networks: the judge's bed-coded copies of mesh, units and growth, eye 2001, 3 mm; slabs as the judge cut
them for AngioVue (102 and 190 um); capillary lumens as built (medians 6.5, 6.1, 6.8 um), saturated flow unless
said. Two noise seeds each. Pictures in `spec_work/e3/`, numbers in `spec_work/e3/e3_<net>.json`. Read with
the judge's `measures.py`, like every picture of `measure.md`.

Check of my rasteriser first: without speckle the chain gives, on mesh 2001, ridges 0.688 V, median 0.397 V,
density 0.554, skeleton 26.6 mm/mm2, wide vessels 45.1 um; the export prototype on the same network:
0.704, 0.406, 0.563, 26.5, 45.1. So the small chain stands in for the export prototype's law.

Superficial slab, AngioVue 3 mm (real: ROSE-1, 39 scans, medians; SD between pictures in brackets):

| quantity | real | thin volume (designs) | export (designs) | E3, no speckle | E3, speckle CV 0.45 per cell, independent in depth: mesh / units / growth | the same, correlated over 18 um |
|---|---|---|---|---|---|---|
| capillary ridges / V | 0.556 (0.047) | 0.450 | 0.702 | 0.68 to 0.69 | 0.518 / 0.524 / 0.519 | 0.557 / 0.560 / 0.561 |
| dimmest tenth of ridges / V | 0.407 | 0.261 | 0.577 | 0.57 to 0.61 | 0.413 / 0.390 / 0.421 | 0.440 / 0.423 / 0.452 |
| beading of ridges, CV | 0.177 | 0.173 | 0.116 | 0.06 to 0.08 | 0.161 / 0.159 / 0.155 | 0.178 / 0.182 / 0.177 |
| grain of wide vessels, CV | 0.098 | 0.144 | 0.097 | 0.00 | 0.105 / 0.112 / 0.106 | 0.134 / 0.146 / 0.144 |
| median grey / V | 0.235 (0.026) | 0.144 | 0.389 | 0.36 to 0.40 | 0.270 / 0.239 / 0.246 | 0.279 / 0.248 / 0.261 |
| vessel density, fixed rule | 0.314 (0.052) | 0.213 | 0.548 | 0.52 to 0.55 | 0.403 / 0.375 / 0.398 | 0.426 / 0.398 / 0.418 |
| skeleton, mm/mm2 | 13.8 (3.0) | 8.1 | 25.1 | 24.1 to 26.6 | 20.9 / 17.8 / 20.6 | 22.1 / 19.2 / 21.5 |
| wide vessels: width at half height, um | 42.2 | 41.9 | 44.1 | 45.1 to 45.5 | 43.1 / 41.8 / 42.3 | 43.4 / 42.2 / 42.7 |
| wide vessels: edge 10 to 90 %, um | 20.2 | 20.8 | 21.3 | 18.1 to 19.7 | 20.7 / 19.2 / 20.2 | 19.8 / 19.3 / 20.7 |
| capillary ridges: width at half height, um | 20.9 | 20.7 | 19.7 | 19.9 to 20.9 | 19.3 / 20.4 / 19.7 | 19.4 / 20.6 / 19.7 |

Other settings on mesh 2001 (ridges / beading / grain of wide vessels / median over V / density / skeleton):
CV 0.20 independent 0.584 / 0.101 / 0.050 / 0.325 / 0.494 / 26.7; CV 0.30 independent 0.556 / 0.125 / 0.071 /
0.303 / 0.461 / 25.3; CV 0.30 over 9 um 0.555 / 0.133 / 0.093 / 0.299 / 0.459 / 25.0; CV 0.50 over 5 um
0.507 / 0.176 / 0.117 / 0.258 / 0.381 / 19.1; CV 0.55 independent 0.505 / 0.181 / 0.124 / 0.250 / 0.368 / 18.1;
CV 0.60 independent 0.500 / 0.191 / 0.137 / 0.243 / 0.353 / 17.0.

Slab of both complexes (real 0.652 V ridges, median 0.335 V, density 0.488, skeleton 22.7): E3 with CV 0.45
independent: ridges 0.634 / 0.665 / 0.666, median 0.442 / 0.447 / 0.461, density 0.658 / 0.662 / 0.677,
skeleton 31.2 / 29.0 / 30.9. Ridges right, the slab too full, as the judge found for every variant of both
prototypes. Deep slab on the superficial scale: ridges 0.50 to 0.53 V, median 0.20 to 0.25 V, 99th
percentile 142 to 153 grey; the real deep export divided by the judge's 1.25: 0.53 V, 0.22 V, 162 grey.

Flow response switched on with the networks' own speeds turned into speeds of red cells (alpha 2 per ms at
1.3 mm/s, 5 ms): superficial ridges 0.484 / 0.507 / 0.501, median 0.214 / 0.211 / 0.195, density 0.337 / 0.348
/ 0.339, skeleton 16.7 / 16.2 / 16.3; both complexes: median 0.39 to 0.42, density 0.57 to 0.62.

Red-cell column in place of the lumen (radius less 0.9 um; mesh 2001 only): superficial ridges 0.452,
median 0.206, density 0.294, skeleton 13.7; both complexes: ridges 0.556, median 0.355, density 0.507,
skeleton 25.2. The amounts are then right in both slabs and the ridges 0.10 V too dim.

E4 (`scripts/e4_insitu.py`, the judge's `insitu.py` on the E3 pictures; `spec_work/e4_insitu.json`): Mo's
study inside the rendered eye, weighted to Mo's lumens (published +5.7 um, two standard errors 0.4; apparent
widths mean 19.9, SD 5.9, smallest 11 um):

| picture | superficial slab: widening, slope; apparent mean, SD, smallest | both complexes (Mo's slab) |
|---|---|---|
| thin volume (judge) | +5.1 um, -0.38 | +5.4 um, -0.64; 19.7, 5.4, 10.9 |
| export (judge) | +8.8 um, -0.23 | +11.3 um, -0.62; 24.7, 8.1, 10.9 |
| E3 without speckle | +8.6 um, -0.15 | +12.5 um, -0.62 |
| E3, speckle CV 0.45 per cell | +6.0 um, -0.36; 20.0, 5.6, 11.0 | +7.8 um, -0.69; 21.8, 6.8, 11.4 |

Brightness by true lumen in the E3 superficial picture: 5.5 to 6.5 um 0.44 V (thin volume 0.27, export 0.64);
9 to 12 um 0.58; 16 to 24 um 0.80; 40 um and more 1.02.

What this decides:
1. H5 holds. Speckle per depth cell before the maximum is what sets a capillary against a wide vessel: the
   plateau of wide vessels rises (the display white for the same grey rises from 1.22 to 2.27 in signal
   units at CV 0.45), a capillary keeps its level. With it the export prototype's law, unchanged and with
   its published constants, gives the real ridge brightness, the real dim tail of ridges, the real beading
   AND the real grain of wide vessels at once, on all three designs, for lumens as the networks have them.
   Neither prototype has that pair: the thin volume dilutes the capillary axially and correlates its speckle
   over 18 um; the export prototype has no depth in its speckle.
2. So the specification takes: the volume of depth cells and speckle per cell from the thin volume; the law
   in the plane without axial dilution from the export prototype. No "effective gate" is needed (E1 showed
   that it would have to be as short as the lumen, which is this law).
3. Two numbers per device stay to be fitted on two real numbers: the speckle CV of a cell and its depth
   correlation, on the beading of ridges and the grain of wide vessels. Starting values from the table.
4. Not cured: the slab of both complexes is a third too full when the single slabs fit; the superficial
   slab holds 30 to 50 % more skeleton than ROSE-1 (17.8 to 20.9 against 13.8 mm/mm2; with the flow response
   and the designs' slow speeds 16.2 to 16.7). Mo's widening in Mo's own slab is +7.8 um for that reason.
   Whether the scattering column is the lumen or the red-cell column moves the amounts by as much as the
   real sets differ among themselves; it stays a setting with the lumen as default (both prototypes), and
   an open question.

Limits of E3 and E4: three networks of one eye, two seeds, AngioVue 3 mm only; slabs cut by bed label as in
`measure.md`; background noise, replicas, motion and the device's display are not in the small chain; the
speckle is log-normal and white along the slow axis. They test the core, not the instrument.

## 06:24 Experiment E5: a second device (Triton 3 mm), the slab rule, B, beading, the display ceiling

`scripts/e5_device_beading.py` (the E3 chain with the device as a configuration: 320 x 320, one volume,
interscan 3.7 ms, smoothing 0.55 px, JPEG quality 75, slabs cut as the thin volume cuts Triton's on the
bed-coded networks: superficial to 126.6 um, which holds the nerve-fibre, superficial and intermediate beds).
Network mesh 2001, two seeds, saturated unless "flow" is said. Output `spec_work/e5/`.
Real Triton 3 mm superficial (OCTAGON, 36 eyes): ridges 0.513 V (dimmest tenth 0.390), beading 0.159, grain of
wide vessels 0.062, median 0.262 V, density 0.335, skeleton 15.7 mm/mm2, gap beside a ridge 0.159 V, wide
vessels 42.5 um, capillary ridges 20.0 um wide; plateau V 239 and 99th percentile 239 (both 238 to 241).

| setting | ridges / V | dimmest tenth | beading | grain, wide | median / V | density | skeleton | gap / V |
|---|---|---|---|---|---|---|---|---|
| three beds (rule as published), B 0.32, speckle CV 0.27 | 0.615 | 0.494 | 0.113 | 0.068 | 0.422 | 0.606 | 30.0 | 0.193 |
| three beds, B 0.60 (the export designer's fit), CV 0.27 | 0.521 | 0.405 | 0.125 | 0.073 | 0.329 | 0.457 | 23.4 | 0.152 |
| the same with the flow response | 0.471 | 0.359 | 0.130 | 0.071 | 0.273 | 0.363 | 17.8 | 0.123 |
| three beds, B 0.75 (the thin volume's fit), CV 0.27 | 0.491 | 0.373 | 0.128 | 0.069 | 0.297 | 0.390 | 19.3 | 0.140 |
| two beds (cut as AngioVue), B 0.32, CV 0.27 | 0.552 | 0.453 | 0.122 | 0.076 | 0.316 | 0.469 | 24.7 | 0.112 |
| two beds, B 0.32, CV 0.45 | 0.517 | 0.400 | 0.164 | 0.114 | 0.270 | 0.394 | 19.4 | 0.101 |
| three beds, B 0.60, CV 0.45, display ceiling at grey 240 reached by the 96th percentile, flow response | 0.522 | 0.385 | 0.164 | 0.039 | 0.274 | 0.383 | 18.3 | 0.130 |
| the same, CV 0.27, no flow response | 0.588 | 0.459 | 0.124 | 0.029 | 0.374 | 0.539 | 27.7 | 0.172 |

Hypotheses and what came of them:
- H6: with the brightness law settled on AngioVue, Triton needs nothing but its pattern. Refuted. With the
  published slab rule (three beds in the superficial slab) and B 0.32 the slab is far too full (median 0.42 V
  against 0.26). Both designers had fitted a larger B for Triton independently (0.60 and 0.75); with 0.60 the
  ridges, the dim tail and the gap beside a ridge are right and, with the flow response, median and density
  too (0.273 and 0.363 against 0.262 and 0.335). So B stays a number per device: published for AngioVue,
  fitted for the others.
- H7: capillaries need a beading term of their own (red-cell granularity), because on Triton the grain of
  wide vessels (0.062) is far below the beading of capillaries (0.159). Two forms tried, both rejected:
  more speckle variance on voxels whose signal comes from vessels under 10 um raises the ridges by 0.10 V
  (0.615 to 0.714 at a CV of 0.4) and the grain of wide vessels with them; gaps on capillary voxels (dimmed to
  0.3 with probability 0.15 to 0.35) leave the beading where it was (0.125 to 0.132), because the maximum over
  the cells of the slab fills them.
- H8: Triton's wide vessels are not less grainy, they are clipped. In all 36 real pictures the plateau equals
  the 99th percentile at grey 239 (238 to 241): a ceiling of the display. Confirmed in the small chain: with a
  ceiling at 240 and a speckle CV of 0.45 (as on AngioVue) the beading is 0.164 (real 0.159) and the grain of
  wide vessels falls to 0.039 (real 0.062; with the ceiling reached by the 96th percentile, so the real
  ceiling sits a little higher in the distribution). No beading term is needed.

So for the specification: one speckle CV per cell (start 0.45 on every device), a display with a ceiling per
device, B per device (0.32 AngioVue from Su; 0.60 Triton from the export design; PLEX to be fitted from 0.60,
the thin volume's value, because its superficial slab also holds three beds), the flow response on.
The two rejected beading forms are recorded as tried; capillary beading stays a target.

## 06:41 While writing the specification: E5 read again, the deep slab; experiment E6 started

Writing the chapter on device presets I read the E5 results again, this time the deep slab of each run, which the
entry of 06:24 does not give. It changes one conclusion of that entry.

- Triton, published slab rule (three beds in the superficial slab, the deep bed alone in the deep slab), B 0.60,
  speckle CV 0.27: the superficial slab fits, but the deep slab is nearly empty: ridges 0.378 V, median 0.052 V,
  density 0.073, 99th percentile 130 grey. OCTAGON's deep slab is full: 0.624, 0.287, 0.401, 215. The measuring
  judge found the same for the thin volume (density 0.02). No display gain mends it: the median would need a
  factor of 5.5 and the ridges 1.65.
- Triton with the slab cut of AngioVue (two beds and two beds), B 0.32, CV 0.45, as run in E5: superficial ridges
  0.517 (real 0.513), dimmest tenth 0.400 (0.390), beading 0.164 (0.159), median 0.270 V (0.262), density 0.394
  (0.335), skeleton 19.4 (15.7); deep ridges 0.497, median 0.214, density 0.300, 99th percentile 163, before any
  display gain. With the gain of 1.25 that the judge measured on ROSE-1: ridges 0.62 (real 0.624), median 0.27
  (0.287), 99th percentile 204 (215).
- The run "three beds, B 0.60" is, in its deep slab, the real PLEX Elite 3 mm deep slab: ridges 0.378 against
  0.382, density 0.073 against 0.068, 99th percentile 130 against 125.

So hypothesis H6 (the constants of AngioVue carry over) was refuted too early: it fails with the published Triton
rule and holds with AngioVue's cut. New hypotheses:

- H9: OCTAGON's Triton slabs hold the beds that AngioVue's hold (the intermediate bed is in the deep slab), and
  then B is Su's 0.32 on Triton as on AngioVue.
- H10: PLEX Elite's slabs are the Zeiss rule as published (three beds above, the deep bed alone below), with a
  larger B (0.60, the thin volume's value) and a display that subtracts a local background.

Experiment E6 (`scripts/e6_slab_rule_display.py`, a copy of E5 with a PLEX configuration, a display gain for
the deep slab, a local background subtraction and a black level; results in `e6/`): Triton with both rules,
flow response on, ceiling at grey 240, deep gain; PLEX with both rules and B 0.32 and 0.60, with and without the
local background subtraction. One process at a time.

## 06:48 Experiment E6: result. H9 and H10 confirmed; one overlap constant serves the three devices

Ran `scripts/e6_slab_rule_display.py` twelve times, one process at a time, 16 to 29 s and 0.45 to 0.50 GB each
(networks of the designs as the measuring judge cached them, bed-coded depths; two noise seeds per setting;
measured with the judge's `measure_run.measure_scan`). Every run: beam 8.6 um, speckle CV 0.45 per cell,
flow response on with the networks' own speeds. Numbers and pictures: `e6/`.

Triton 3 mm (320 px, one volume, 3.7 ms, smoothing 0.55 px, display ceiling at grey 240 reached by the 96th
percentile of the superficial picture, JPEG quality 75). Real: OCTAGON, 36 eyes.

| quantity | real | AngioVue's cut, B 0.32, deep gain 1.25: mesh / units / growth | published rule, B 0.60, deep gain 1.65: mesh |
|---|---|---|---|
| superficial: ridges / V | 0.513 | 0.525 / 0.551 / 0.531 | 0.522 |
| dimmest tenth of ridges | 0.390 | 0.388 / 0.376 / 0.370 | 0.385 |
| beading CV | 0.159 | 0.170 / 0.163 / 0.166 | 0.164 |
| grain of wide vessels CV | 0.062 | 0.058 / 0.045 / 0.057 | 0.039 |
| median grey / V | 0.262 | 0.233 / 0.233 / 0.210 | 0.274 |
| density (fixed rule) | 0.335 | 0.368 / 0.374 / 0.357 | 0.383 |
| skeleton mm/mm2 | 15.7 | 17.6 / 16.6 / 16.3 | 18.3 |
| gap beside a ridge / V | 0.159 | 0.091 / 0.094 / 0.067 | 0.130 |
| wide vessels FWHM; edge; ridge FWHM (um) | 42.5; 19.4; 20.0 | 43.1 to 44.2; 17.8 to 19.5; 19.5 to 20.4 | 42.7; 18.1; 20.0 |
| deep: ridges / V | 0.624 | 0.632 / 0.667 / 0.651 | 0.600 |
| median grey / V | 0.287 | 0.228 / 0.292 / 0.234 | 0.067 |
| density | 0.401 | 0.386 / 0.454 / 0.392 | 0.196 |
| skeleton mm/mm2 | 20.7 | 22.1 / 22.9 / 20.7 | 12.4 |
| 99th percentile (grey) | 215 | 232 / 240 / 237 | 229 |
| gap beside a ridge / V | 0.216 | 0.103 / 0.137 / 0.106 | 0.043 |
| zone area mm2 | 0.496 | 0.41 / 0.38 / 0.46 | 0.73 |

With the flow response off (mesh, AngioVue's cut): superficial median 0.301, density 0.449, skeleton 22.5; deep
median 0.297, density 0.471, skeleton 26.4.

PLEX Elite 3 mm (300 px, one volume, 3.5 ms, smoothing 0.58 px, 99th percentile of the superficial picture at grey
215, no JPEG). Slabs by the Zeiss rule on the bed-coded networks: superficial to 140 um (three beds), deep 140 to
200 um (the deep bed alone). Real: AROMA, 109 scans graded Good.

| setting | superficial: ridges | dim tenth | beading | grain | median | density | skeleton | gap | black share | deep: ridges | density | skeleton | p99 | zone mm2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | 0.514 | 0.385 | 0.171 | 0.076 | 0.205 | 0.283 | 12.0 | 0.073 | 0.201 | 0.382 | 0.068 | 2.9 | 125 | 1.33 |
| Zeiss rule, B 0.60, no local background | 0.447 | 0.323 | 0.157 | 0.111 | 0.232 | 0.273 | 11.2 | 0.120 | 0.000 | 0.305 | 0.017 | 1.0 | 98 | 2.13 |
| the same, local background 0.6 x 6 px | 0.404 | 0.264 | 0.221 | 0.136 | 0.091 | 0.168 | 6.9 | 0.036 | 0.364 | 0.322 | 0.022 | 1.4 | 109 | 1.62 |
| Zeiss rule, B 0.50, local 0.3, deep gain 1.25 | 0.446 | 0.312 | 0.183 | 0.130 | 0.191 | 0.245 | 10.2 | 0.072 | 0.194 | 0.415 | 0.079 | 5.1 | 136 | 0.88 |
| Zeiss rule, B 0.32, local 0.3, deep gain 1.25 | 0.506 | 0.356 | 0.181 | 0.133 | 0.235 | 0.324 | 14.1 | 0.088 | 0.185 | 0.487 | 0.132 | 8.4 | 153 | 0.79 |
| Zeiss rule, B 0.32, local 0.35, no deep gain: mesh | 0.503 | 0.350 | 0.187 | 0.141 | 0.223 | 0.308 | 13.3 | 0.080 | 0.212 | 0.395 | 0.068 | 4.3 | 124 | 0.91 |
| the same: units | 0.552 | 0.362 | 0.184 | 0.135 | 0.240 | 0.344 | 14.6 | 0.095 | 0.206 | 0.414 | 0.106 | 5.7 | 138 | 0.67 |
| the same: growth | 0.528 | 0.342 | 0.188 | 0.143 | 0.221 | 0.328 | 14.0 | 0.071 | 0.219 | 0.413 | 0.090 | 5.3 | 132 | 0.73 |
| AngioVue's cut, B 0.32, local 0.3, deep gain 1.25 | 0.449 | 0.324 | 0.198 | 0.133 | 0.149 | 0.251 | 10.5 | 0.045 | 0.280 | 0.543 | 0.271 | 15.6 | 170 | 0.44 |

What it says.

- H9 confirmed on three networks: with the intermediate bed in the deep slab the Triton fits in both slabs with
  the constants of AngioVue (B 0.32, speckle 0.45) and a deep display gain of 1.25. With the published offsets
  (cut 15.6 um below IPL/INL) the deep slab stays half empty at any gain. This is a decision by the pictures
  against a published number; it may as well be the depth of the intermediate bed in the networks against the
  line a device segments, or the settings of OCTAGON's export. It goes to the owner as a question.
- H10 confirmed for the rule, refuted for B: PLEX Elite needs the Zeiss rule (with AngioVue's cut its deep slab
  is four times too full: density 0.271 against 0.068, zone 0.44 against 1.33 mm2), but with the Zeiss rule Su's
  B of 0.32 fits and 0.60 is too dark; the deep slab then needs no display gain. A local background subtraction
  of 0.35 times a Gaussian of 60 um gives the real share of black pixels (0.21 against 0.20) and the real gap
  beside a ridge (0.07 to 0.10 against 0.07); the thin volume's 0.6 is too much in this chain (0.36 black).
- So H6 of 06:24 holds after all: one overlap constant, Su's, serves AngioVue, Triton and PLEX Elite at 3 mm.
  What differs between the devices is the slab rule and the display. The entry of 06:24 is corrected by this one.
- Still off: the grain of wide vessels on PLEX (0.14 against 0.076: four repeats, so less speckle than 0.45; to
  be fitted together with the beading, 0.19 against 0.17); the gap beside a ridge on Triton (0.07 to 0.14
  against 0.16 and 0.22: E6 has a plain exponential noise of 0.02 V and no tails, the real floor is higher); the
  deep median of PLEX (0.010 against 0.093: the same reason); the 99th percentile of the Triton deep slab
  (232 to 240 against 215).
- A caution that goes into the specification: the flow response was fed the designs' speeds, which the
  measuring judge found four to seven times below the published ones. With speeds at the published level the
  response saturates and the slabs are as full as the runs without it (Triton superficial skeleton 22.5 against
  15.7; AngioVue 17.8 to 20.9 against 13.8 in ROSE-1 and 22.3 in the Edinburgh regions).

## 07:12 The specification is written; what was decided, and the check against version 2 of the capillary specification

File: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_spec.md` (1,681 lines, 141 kB), sections 0 to 12. It was written in parts, which
are kept in `spec_work/spec_parts/` (sections 3; 4 to 7; 8 to 12); `spec_work/targets_extract.txt` is the
table of real and prototype values per device that I drew from `measure.md` for section 8. A note on the
numbering of the experiments: there is no E2; the number was never used (E1, then E3 to E6).

Decisions, each as it stands in section 0 of the specification:

- D1 thin volume of 5 um cells, slabs cut from the same cells (thin volume).
- D2 scene once, acquisition per scan, a shot that records what acted (export).
- D3 the overlap law in the plane of each cell, no axial gate (export's law in the thin volume's cells; E1).
- D4 speckle per cell before the maximum over the slab (thin volume; E3, E4).
- D5 beam 8.6 um and Su's B on every device, none fitted (E3, E6). This replaces the entry of 06:24, which
  had B per device.
- D6 flow response on, with red-cell speeds (thin volume).
- D7 static noise: the export prototype's law and numbers, one field per depth zone, the number of projected
  cells a straight line in the thickness of the zone. New as a combination, untested. While writing I gave up
  an earlier plan of one noise field per depth cell: the per-zone form says the same for every slab that is
  a zone and is far simpler.
- D8 tails and the "resolved" removal of the export prototype, the tail with the speckle of one cell
  (untested); no shadow term.
- D9 motion: events with held offsets in both volumes (thin volume), bright and dark lines and the sampling
  of displaced B-scans (export). Lines of part of the width were considered and left out: nothing measures
  them, the simpler rule stands.
- D10 display of the export prototype plus a gain per slab, a ceiling (Triton) and a local background (PLEX
  Elite, 0.35 x 60 um by E6).
- D11 one Gaussian after the merge for all blur beyond the bench beam (export).
- D12 labels in acquired geometry, slab membership by lumen, "visible" against the noise level at the place.
- D13 the export prototype's randomiser, with its three faults repaired.
- D14 presets as frozen records in code with the evidence beside each number (thin volume).
- D15 no reflectance per layer (export).
- D16 slab rules as data: AngioVue and PLEX Elite as published, Triton with AngioVue's cut (E6); the last
  goes against a published number and is a question to the owner.

Where the evidence did not decide I took the simpler option and said so in the text: the lumen as the
scattering column (not the red-cell column), speckle independent between cells (not correlated over 18 um),
one gain of the noise with signal strength (not a second one for its spread), whole-width lines.

What is marked untested in the specification: every 6 mm preset; the noise by zones; the grain of tails;
removal, motion and labels in this chain; the policy labels; the two new variations of the randomiser; the
way the scan-wide signal is kept out of the PLEX flow signal; fields away from the fovea. The first
checkpoint of the build (work package 5) is E3 again, by package code.

Check against the capillary specification. Until 06:31 the file was version 1 (md5 00c5a69d...). At 06:58 I
found it replaced by version 2 (written 06:52, 172,875 bytes, md5 b8fdffc6...; still that at 07:12). I read
its sections 1.1, 1.3, the outer boundaries of 2.1, 2.4 item 5, 3.4 rules 5 and 6, 5.3, the flow targets F1
to F9, target K1 and its questions, and brought sections 2 and 12 of the instrument specification to it:

- now met, where version 1 did not meet it: negative depths said in the format; an inner surface `z_ilm`
  over vessels that rise above the layer model; `z_rpe` as the surface a device fits, apart from `z_bm`;
  a closed polygon of the zone whenever a field holds a piece of the ring; no step in depth at the disc.
- not met as written: the key of the JSON that holds the thickness of the cell-free layer is not named (the
  instrument takes 0.9 um where it is absent and says so).
- specified, not shown: red-cell speeds at the published level (targets F3 to F5; in a rig, not in a
  prototype, never through an instrument).
- not covered: where the intermediate bed lies in a device's slabs. Its target K1 lists the published
  Topcon rule, which E6 speaks against.
- version 2 asks three things of the instrument (read the boundaries from the layer file; take the ends of
  the volume from it; start a slab from the ILM at `z_ilm`); all three are in the specification.
- nothing of the capillary specification is built, so the instrument can only be built and checked on the
  designs' networks until then.

Not done: no run of the whole chain exists; the specification says so in its risk R1.
