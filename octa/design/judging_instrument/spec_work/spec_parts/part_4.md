
## 4. Device presets

### 4.1 The record

`Preset` is a frozen dataclass (thin volume). Its fields, in the order of the chain:

| Field | Type | Read in |
|---|---|---|
| `name`, `device` | str | record; `device` is the name the harness knows (section 7) |
| `field_mm`, `a_scans`, `b_scans`, `export_pixels` | float, int, int, int | 3.1, 3.11 |
| `volumes`, `repeats`, `interscan_ms` | int, int, float | 3.1, 3.3; `repeats` is recorded and not read |
| `beam_fwhm_um`, `scan_duty` | float | 3.4 |
| `scatter_inset_um` | float | 3.2 |
| `flow_alpha_per_ms`, `flow_v_ref`, `flow_coupling` | float | 3.3, 5.2 |
| `speckle_cv`, `speckle_corr`, `speckle_depth_um` | float | 3.7 |
| `tail_weight`, `removal_residue`, `smooth_px` | float | 3.8, 3.9 |
| `slabs` | mapping of name to `SlabRule` | 3.9, 3.11 |
| `noise` | (`Noise`, `Noise`) | 3.9 |
| `motion` | `Motion` | 3.5 |
| `display` | `Display` | 3.11 |

About 70 numbers. `EVIDENCE[name][field]` gives for each its kind (P, D, F, E, A), its source or data set
with the count of pictures and, for a fitted number, the statistic it was fitted on. A preset reads no
file: the export prototype's JSON beside the code silently replaced 23 to 35 of 84 values (engineering
judge).

### 4.2 The six presets: pattern

| | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|
| `name` | `angiovue_3mm` | `angiovue_6mm_hd` | `triton_3mm` | `triton_6mm` | `plex_3mm` | `plex_6mm` |
| `device` | `optovue_rtvue_xr` | `optovue_rtvue_xr` | `topcon_triton` | `topcon_triton` | `zeiss_plex_elite` | `zeiss_plex_elite` |
| `field_mm` | 3 | 6 | 3 | 6 | 3 | 6 |
| `a_scans` = `b_scans` = `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 |
| pitch (um) | 9.87 | 15.0 | 9.375 | 18.75 | 10.0 | 12.0 |
| `volumes` | 2 | 2 | 1 | 1 | 1 | 1 |
| `repeats` | 2 | 2 | 4 | 4 | 4 | 2 |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 |
| `flow_coupling` | 0 | 0 | 0 | 0 | 1 | 1 |
| real pictures | ROSE-1, 39 scans, three slabs (restricted); Edinburgh regions, 55 | Edmond controls, 80 and 79 | OCTAGON, 36 eyes, two slabs | OCTAGON, 36 eyes | AROMA graded Good, 109 scans, three slabs | AROMA graded Good, 95 |

Patterns and repeats: Li 2018 Table 1, Munk 2017, Lim 2018, Kraker 2020, Kamalipour 2021, as the research
file confirmed them (AngioVue 70 kHz, two repeats, two volumes with crossed fast axes; Triton 100 kHz, four
repeats); the repeats of PLEX Elite at 6 mm were not found (A). The pixel grids are those of the real
pictures on disk. The Edmond pictures do not name their device; both designers and the measuring judge take
them for AngioVue HD 6 mm. `flow_coupling`: 0 for the ratio algorithms of Optovue and Topcon, 1 for the
difference algorithm of Zeiss; both designs have these values.

All other numbers of the six presets are in the tables of section 3. For a real export on another grid
(the Zeiss software writes 1,024 x 1,024) `preset("plex_3mm", export_pixels=1024)`; pictures and labels
are then both on that grid.

### 4.3 On which pictures a number is fitted, and how the fit is repeated

Every fit is a function of `vnv/octa_fit.py` and a step of the command `vnv_octa_fit PRESET --steps ...`.
It renders the fit eyes (seeds 9000 to 9007 of the capillary model, which no panel and no report of
section 8 uses; one field at the fovea each), measures real and rendered pictures with the same functions
of `vnv/octa_measures.py`, and writes `octa_fit_<preset>.json`: the numbers, each statistic before and
after, the data set, its citation and the count of pictures. A person then changes the preset in
`presets.py` and its line in `EVIDENCE`. Steps in this order; a later step leaves earlier numbers alone:

| Step | Numbers | Statistic matched (median over pictures) | How |
|---|---|---|---|
| 1 | `smooth_px` | width at half height of capillary ridges; 10 to 90 % edge of wide vessels (superficial slab) | search of one number on the two misses in real SDs |
| 2 | `speckle_cv`, `speckle_corr`, `display.white` | beading of capillary ridges (CV along the course); grain of wide vessels (CV along the centre line) and its autocorrelation at 1 px; 99th percentile of grey, or with a ceiling the percentile that reaches it | grid over `speckle_cv` from 0.25 to 0.60 in steps of 0.05, `white` solved after each rendering (it is a scale) |
| 3 | `SlabRule.gain` | brightness of capillary ridges of the deep and of the combined slab over that of the superficial slab of the same scan; for A3 also the grey level of the combined picture where one slab is the brighter | closed form after one rendering |
| 4 | the seven numbers of each noise zone | inside the avascular zone of the superficial and of the deep picture: mean, SD and share of black pixels in the core and in a ring at its edge, skewness, autocorrelation at 1 px along rows and columns | least squares in real SDs from the start values |
| 5 | `tail_weight`; `removal_residue` | copy of wide superficial vessels in the deep slab and correlation of the two slabs outside the zone: without removal (Edmond) for the weight, with removal for the residue | one number each, by bisection |
| 6 | `display.local_background`, `row_offset_removal`, `black` | share of black pixels and gap beside a ridge; share of the variance in whole rows; 5th percentile of grey | grid; then step 4 again |
| 7 | `motion` | line events per picture along rows and along columns, by kind, from at least 60 nominal acquisitions; share of the variance in whole rows for the raises | rates in closed form from the counts; strengths from the detected ones |

Two rules for every fit.

- A number of the instrument is fitted only on a statistic that the instrument decides: widths, edges,
  grain, beading, the zone's noise, rows, lines, copies. **Vessel density, skeleton length, median grey,
  distance to the nearest vessel and the area of the zone are never fitted on**: they depend on network and
  instrument together (measuring judge: they move by 3 to 20 real SDs with the instrument and by 0.4 to 2
  with the capillary design), they are the targets of the pair (section 8), and an instrument fitted on them
  would hide what the network gets wrong.
- The same code reads real and rendered pictures, with the same field mask.

Which preset rests on what today:

| Preset | In this chain | Never run in this chain |
|---|---|---|
| A3 | steps 1 and 2 by E3 (speckle 0.45, white 1.30), slab rule, gains from the judge's measurement | noise, tails, removal, motion |
| T3 | steps 1 and 2 by E6 with ceiling, slab rule and deep gain by E6 | noise, tails, removal, motion, JPEG after noise |
| P3 | slab rule, local background and deep gain by E6; `speckle_cv` known to be too high | noise, tails, removal, motion, row offsets |
| A6, T6, P6 | nothing | everything; start values are the export designer's fits in his chain and Su's table |

### 4.4 Restricted pictures: nothing but numbers

- No array, histogram, profile, texture or patch of a real picture is in the code, in a preset, in a test or
  in a fit report. A fit report holds statistics of a set (median, quartiles, count), never one entry per
  picture (the export designer's working files held three histograms for every real picture, 117 of them of
  ROSE-1: not to be repeated).
- Numbers measured on ROSE-1 that the presets and labels hold or will hold: for A3 `smooth_px`,
  `speckle_cv`, `speckle_corr`, `white`, `levels`, the fourteen noise numbers, `removal_residue`, the gains
  of the deep and of the combined slab, the motion rates; for the labels the cut, level, length and ring
  of the ROSE-1 policies (section 6). Each carries in `EVIDENCE` or in `labels.POLICY_EVIDENCE` the words
  "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)" and the count of pictures. Publishing them is
  within the terms of the data set (numbers, with a citation).
- The package never downloads ROSE. `vnv/octa_fit.py` and `vnv/octa_report.py` read real exports from
  `~/.cache/vivarium_eye_vessels` or `VEV_DATA_DIR`, with an image library only, and execute nothing found
  there; tests that need a set are skipped where it is absent.
- A sheet that shows a real picture is written only where the user names a directory, and the code refuses
  a directory inside the repository or the package.
- UT-FSOCTA: no picture of it was read for this specification. The export designer fitted the noise of A3 on
  ROSE-1 and UT-FSOCTA together, so those fourteen start values rest on both; when step 4 is repeated it
  uses ROSE-1 alone.
- OCTAGON is CC BY-NC 4.0 and AROMA CC BY 4.0. The Triton presets hold numbers fitted on OCTAGON.

### 4.5 Another device

`preset(name, **changes)` or a new entry of `PRESETS`. The law (3.2 to 3.4), the flow response and the tail
weight are carried; pattern and slab rule come from the maker's documents; steps 1, 2, 4, 6 and 7 need real
exports of the device. A preset without them takes the numbers of the nearest device and says "carried
from ..." in `EVIDENCE`. Because the noise is given per zone and not per slab of the software, a device
with other slabs needs no new noise (the reason the engineering judge gave for the thin volume's form).

## 5. Randomisation

### 5.1 The settings of an acquisition

    @dataclass(frozen=True)
    class Acquisition:
        signal: float = 0.0          # log10 of the reflectance of the scan relative to the median scan
        display_gain: float = 1.0    # factor before the display curve
        black_shift: float = 0.0     # added to display.black, units of V
        speckle: float = 1.0         # factor on speckle_cv
        background: float = 1.0      # factor on the static noise
        defocus_um: float = 0.0      # added in quadrature to the beam
        tilt: float = 0.0            # loss of reflectance from one edge to the other, log10
        tilt_angle: float = 0.0      # radians
        vignette: float = 0.0        # loss of reflectance in the corners, log10
        floaters: int = 0            # shadows of opacities
        blinks: int = 0              # bands of B-scans without signal
        motion: float = 1.0          # factor on the event rate and on the offsets
        tails: float = 1.0           # factor on tail_weight
        processing: float = 1.0      # factor on row-offset removal and local background

`QUIET` = `Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)`.

### 5.2 Reflectance (export)

With u, v the place of an A-scan in the field from -1 to 1, and Lr the log10 of the reflectance there:

    Lr = signal - vignette x clip((u^2 + v^2) / 2, 0, 1)^2
                - tilt x clip((u cos a + v sin a + 1) / 2, 0, 1)
                + least over the floaters of -depth x exp(-((p / length)^2 + (q / width)^2) / 2)

where p, q are u, v turned by the angle of the floater about its centre; each floater has a centre uniform
in (-0.9, 0.9)^2, a length uniform in (0.1, 0.6), a width in (0.04, 0.2), an angle in (0, pi) and a depth in
(0.15, 0.7), from its own stream. Sizes and shapes are assumed (export).

Lr acts twice. The static noise is multiplied by g = max(0, 1 + 2.164 Lr) (3.9). The flow F and the tail T
of every volume are multiplied, before the merge, by

    clip((Lr + 1) / 0.5, 0, 1) x 10^(`flow_coupling` x (Lr - signal))

The first factor: flow is lost where the reflectance falls to the mask level, a decade below the median
scan (export; assumed). The second: with a difference algorithm (PLEX Elite) the flow signal follows the
local reflectance, but not the level of the whole scan, which the device's display evens out. This last
point is new and untested; it answers the engineering judge's finding that the export prototype's PLEX
pictures vary six times too much in brightness (median grey 122 with an SD of 32 against 43 with an SD of
5 in 137 real pictures), because there the signal strength of the scan scaled the whole picture.

Not met: a scan of low signal strength should lose capillaries (published: 0.4 to 0.5 % of vessel density
per unit of the signal strength index). Here, as in both prototypes, a lower `signal` lowers the noise
alone. Target T-S of section 8.

### 5.3 `draw(preset, seed, amount, population, only)`

Returns an `Acquisition`; the preset is not touched, so one scene serves every acquisition of an eye
(export). One generator, `default_rng(SeedSequence([seed, STREAMS["randomise"]]))`. **All variates are
drawn first, in the order of the table, each by one call that takes a fixed number of values from the
generator** (uniform or standard normal; a Poisson or gamma number is made from one uniform by the inverse
of its distribution function). Then they are used. A rate is applied as `u < rate x amount`, a size as
`amount x size` or `factor^amount`. So a seed is the same scan at every `amount` and in both populations,
only weaker or with fewer of its artifacts, and an artifact that a seed has at `amount` 0.5 it has at 1
(the export prototype promises this and breaks it for 32 and 39 of 200 seeds, because its Poisson and
gamma calls take a varying number of values).

| Setting | Drawn as | Source |
|---|---|---|
| `signal` | normal, SD 0.10, cut at -0.35 and +0.20, times `amount` | Gao 2016: signal strength 900 to 1220 round 1067 |
| `display_gain` | log-normal, SD of the logarithm 0.05, to the power `amount` | F (export designer): plateau of wide vessels between pictures of one device, SD of the logarithm 0.034 (ROSE-1), 0.063 (AROMA), 0.013 (OCTAGON) |
| `speckle` | log-normal, SD of the logarithm 0.10 | F (export designer): grain of wide vessels between pictures, 0.075 (ROSE-1) to 0.136 (AROMA) |
| `background` | log-normal, SD of the logarithm 0.15 | A, new, untested: the engineering judge found zone level and share of black pixels to vary too little on Triton (0.55 and 0.60 of the real SD) |
| `black_shift` | normal, SD 0.01 V | A, new, untested: the same finding |
| `defocus_um` | with the rate of the population: uniform 3 to 10 um, one in six uniform 10 to 20 um | rates below; size assumed (export) |
| `tilt`, `tilt_angle` | with the rate: uniform 0.05 to 0.30; angle uniform | rates below; size assumed |
| `vignette` | fields above 4 mm only: with probability 0.3 uniform 0 to 0.2 | A |
| `floaters` | Poisson with mean -ln(1 - rate) | rates below; shapes assumed |
| `blinks` | 1 with probability 0.099 | Abu-Yaghi 2022: blink artifact in 9.9 % of scans |
| `motion` | gamma with shape 1.5 and mean 1, times `amount` | F (export designer): counts of bright lines in OCTAGON are over-dispersed (mean 0.56, variance 0.91 at 6 mm) |
| `tails` | 1 + `amount` x (normal with SD 0.11) , not below 0 | F (export designer): Edmond, 80 pairs, quartiles 0.52 and 0.66 round 0.61 |
| `processing` | 1 | not varied |

Rates of scans with the artifact: `population="healthy"` defocus 0.022, tilt 0.039, floaters 0.039 (Abu-Yaghi
2022, Table 1: 181 healthy eyes, Triton 4.5 mm); `population="clinic"`, fields up to 4 mm: 0.190, 0.073,
0.153; above 4 mm: 0.271, 0.368, 0.326 (grades above 0 in AROMA: 137 scans of 3 mm, 144 of 6 mm, patients
and controls). The default is "healthy". `amount` lies in 0 to 1 (else `ValueError`); 0 gives `Acquisition()`
with `motion` 0. `only` keeps the named settings and leaves the others at their nominal value; a name that
`Acquisition` does not have raises.

What is varied beyond the export prototype: the level of the background and the black level (both
untested). What is repaired: the order of the draws; events in both volumes (3.5), where the prototype
drew none along columns in 180 pictures; the brightness of PLEX scans (5.2).

Target for the spread (engineering judge's method): over 60 randomised acquisitions at `amount` 1 on at
least four eyes, the SD of each of nine statistics over the rendered pictures divided by the SD over the
real pictures of the device lies between 0.67 and 1.5: median grey, 99th percentile, mean grey and share of
black pixels in the core of the zone, sharpness (gradient over contrast), share of the power beyond 0.25
cycles per pixel, banding of rows, line events per picture along rows and along columns. The export
prototype was about right in seven of the nine on A3 and in two of the first seven on T3 and on P3
(engineering judge). Nothing of this was run in this chain.

## 6. Labels

`labels(scene, shot, slabs, fine, policies)` returns a dictionary of arrays on the grid of the exported
picture and, with `fine=True`, each soft or boolean label also on the fine grid of the field (4 `a_scans` a
side, key `<name>_fine`). Everything comes from the network and from the record of the shot; nothing is
detected in the picture. `LABELS` holds, for each name, dtype, unit, definition and the slabs it exists
for; the data set writes it as `labels.json`. Module, grids and the geometry are the export prototype's;
slab membership by lumen is the thin volume's.

### 6.1 Geometry: how a label follows displaced B-scans

A label is first a map on the fine grid in the coordinates of the eye. It is then taken through the scan,
as the picture was: fine row R belongs to B-scan floor(R / 4) of volume 0 (fine column C to B-scan
floor(C / 4) of volume 1), and the map is read at the place shifted by the offset of that B-scan. Then:

- a soft label (a share between 0 and 1) of a device with two volumes is the mean of the two displaced
  maps;
- a line or a stroke is drawn in the geometry of volume 0 alone (lines do not average), and `doubling_um`
  says where the two volumes disagree;
- reduction to the picture grid: the mean of each block of 4 x 4 fine pixels, bilinear resampling if
  `export_pixels` differs from `a_scans`; a boolean label is that mean at or above one half; a line is
  drawn on the picture grid directly (6.3).

Requirement (engineering judge's registration tool: correlation of the noise-free picture with a label at
shifts of -6 to 6 pixels, peak refined by a parabola): every label lies within 0.2 pixel of the picture, in
displaced B-scans as elsewhere. The export prototype reaches 0.14, the thin volume is 3.9 pixels off in
displaced rows and 0.5 off for every line.

### 6.2 Exact labels

| Name | Type | Definition |
|---|---|---|
| `lumen_<slab>` | float32, 0 to 1 | share of the pixel that lies over lumen in a cell of the slab: the largest `cover[k]` / 255 over the cells of the slab, the same occupancy and the same bounds as the picture (so a vessel is in the label of every slab its lumen reaches, and of no other) |
| `lumen_artery`, `lumen_vein`, `lumen_capillary` | float32 | the same for the segments of one `kind`, over all depths |
| `bed_<n>`, n = 0 to 4 | float32 | the same for the segments of one `bed` |
| `no_flow` | float32 | the same for the segments whose speed is exactly 0 |
| `calibre` | float32, um | lumen diameter of the widest vessel whose lumen covers the pixel centre; 0 outside every lumen |
| `centreline_<slab>` | float32, um | one-pixel lines along the axes of the vessels whose lumen reaches the slab; the value is the lumen diameter (the largest where lines meet), 0 elsewhere |
| `centreline_kind` | uint8 | 1, 2, 3 on the same lines (the widest vessel wins), 0 elsewhere |
| `zone_<slab>` | bool | the avascular zone of the slab: with free = `lumen_<slab>` below 0.25 on the fine grid, the part of free that stays connected to the foveal centre (`meta["anat"]["fovea"]`) when free is eroded by 15 um, grown back by 15 um inside free. All false when the fovea is not in the field |
| `zone_outline` | bool | the inside of the polygon `meta["avascular_zone"]["outline_mm"]` (the network's own label of the zone: the terminal ring); all false when the network gives none |

### 6.3 Lines

A centre line is drawn piece by piece. Both ends of a piece (at most 15 um, so at most two pixels) are
taken to the picture through the offset of the B-scan each falls in; the pixels are those that hold the
points of the straight line between them at steps of a quarter pixel. When all pieces are drawn, the mask is
thinned to lines one pixel wide with the 8-neighbour rule of Zhang and Suen (1984), written in `raster.py`
(no dependency on scikit-image, which the package does not have); the values are kept on the pixels that
remain. A stroke of width w is the set of pixels whose centre lies within w / 2 of such a line before
thinning.

### 6.4 What a grader of the picture would draw

For slab S, on the fine grid, in the acquired geometry, with the beam of the shot (defocus included):

    c_S     = noise-free signal of the slab: largest s[k] over the cells of the slab, mean of the volumes,
              smoothed with 4 `smooth_px` fine pixels                     (the fine version of C_S of 3.7)
    theta_S = largest over the zones of (`offset` + `scale` Q(0.975^(1 / (psi K_Z)))) x plateau_gain x g,
              not below (b + (`white` - b) / `ceiling`) x plateau_gain    (one grey level above black)
    ridge   = c_S at the nearest fine pixel of a centre line of the slab
    seen    = ridge >= theta_S;  in a slab with removal also ridge > rho x `tail_weight` x tails x
              plateau_gain x (noise-free signal above the slab there)
    visible_<slab> = seen and c_S >= 0.5 ridge

theta_S is the level that the static noise of the slab stays below in 97.5 % of the draws at that place,
for the reflectance of this scan (the noise threshold of Gao 2016, as the export prototype uses it, here
per place instead of one number per slab). A vessel is drawn if its ridge stands above that level, and as
wide as its noise-free cross-section is at half height. The engineering judge tested the export
prototype's rule against a threshold detector over 20 noise seeds: Dice 0.94 in both slabs, 99.5 % and 94 %
of the labelled pixels above the noise; the thin volume's single number of 0.08 V gives 0.86 and 0.49. In
this chain the rule is untested, and it compares a signal without speckle with the noise; the test of
section 9 (T-L3) is the judge's.

| Name | Type | Definition |
|---|---|---|
| `visible_<slab>` | bool | as above |
| `visible_kind_<slab>` | uint8 | at a visible pixel the `kind` of the piece whose centre line is nearest (the wider piece between equals); 0 elsewhere. Arteries and veins come from the pieces themselves, not from a guess by the nearer lumen (the export prototype labels 13 % of vein pixels as artery) |
| `zone_visible_<slab>` | bool | the rule of `zone_<slab>` on the pixels that are not visible, with an erosion of 30 um (on a picture an opening narrower than the meshes are wide is closed by eye) |

### 6.5 Labels by the policies of the public data sets

Four folders of the harness (section 7) and the numbers each has to meet. The harness requires that
whatever in such a rule is fitted to real labels is fitted on the **training parts only** (Giarratano
files 1 to 21, ROSE-1 train folder 01 to 25, OCTA-500 eyes 10301 to 10440), and that a rule changed after
it has been scored on real pictures gets a new tag. The fractions below are of the training parts
(protocol, section 6); lengths, strokes and the ring were measured by the engineering judge on all
pictures of each set and have to be measured again on the training parts before a rule is frozen
(`vnv_octa_fit --labels`). A vessel is kept or dropped whole: for roles 0 and 1 the pieces of one
`tree_segment`, for the others the pieces of one `strand`.

| Label | Slab | Rule | Fitted numbers | Public numbers to meet |
|---|---|---|---|---|
| `policy_all` | superficial | every visible vessel as pixels: seen and c_S >= `all_level` x ridge | `all_level` (start 0.7) so that the stroke (area over length) is 1.6 px | Giarratano: fraction 0.434; 28.0 mm/mm2; stroke 1.64 px |
| `policy_large` | all | vessels of role 0 (kept vessels of the node table) with a median lumen diameter of at least `large_um`; their centre lines drawn 2.3 px wide | `large_um` (start 19.8, the cut of Kreitner et al.) so that the length is 2.8 mm/mm2 | OCTA-500 3 mm: fraction 0.066; 2.82 mm/mm2; stroke 2.35 px |
| `policy_thick` | superficial | vessels of kinds 1 and 2 whose lumen reaches the slab, with a median diameter of at least `thick_um`: seen and c_S >= `thick_level` x ridge | `thick_um` so that the length is 5.8 mm/mm2; `thick_level` so that the stroke is 2.55 px | ROSE-1 thick: fraction 0.156; 5.80 mm/mm2; stroke 2.55 px |
| `policy_thin` | superficial | one-pixel centre lines of the thick vessels and of the visible capillary vessels with the highest mean ridge over theta_S, taken in that order until the length is `thin_mm` | `thin_mm` (9.4 mm/mm2) | ROSE-1 thin: fraction 0.082; 9.36 mm/mm2; half of it inside the thick label |
| `policy_deep` | deep | one-pixel centre lines of the visible vessels of the deep slab that lie within `deep_ring_um` outside `zone_visible_deep`, those with the highest mean ridge over theta_S first, until the length is `deep_mm` | `deep_ring_um` (start 400), `deep_mm` (1.10 mm/mm2) | ROSE-1 deep: fraction 0.009; 1.10 mm/mm2; 5th, 50th, 95th percentile of the distance from the picture centre 25, 47, 63 px |

`policy_rose` is `policy_thick` or `policy_thin`. Pathway vessels (role 1: the drawn twigs below the cut of
the capillary specification) are not large vessels; in `policy_thick` they count by their lumen like any
other.

Where this comes from and what is new. The engineering judge measured both prototypes' policy labels: the
lengths are near, the strokes a pixel too wide (every pixel fraction 34 to 65 % above the public one in the
export prototype), the thin label lacks the centre lines of the wide vessels, the deep label of the export
prototype is the widest deep vessels anywhere and not a ring (distances 60, 121, 179 px), the thin volume
has no deep label. The levels (`all_level`, `thick_level`), the choice of capillaries by how far they stand
above the noise instead of by lumen "whatever the picture shows", the wide vessels' lines in the thin
label and the ring are the remedies; all are new and untested. The numbers of the ROSE-1 policies are
measured on restricted labels and carry the citation of 4.4.

### 6.6 Where each artifact acted

On the picture grid, from the record of the shot: `replica_<slab>`, `replica_left_<slab>`,
`removed_flow_<slab>` (bool), `bright_lines` (float32: the rise of 3.10), `dark_lines` (float32: the gain of
3.8, 1 where none), `blink` (bool), `displacement_um` and `doubling_um` (float32), `reflectance_log10`
(float32).

## 7. The data set command

    octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea
                 [--scans-per-scene 1] [--amount 1.0] [--population healthy] [--seed 0]
                 [--slabs superficial,deep,all] [--networks DIR] [--keep-networks]
                 [--fine-labels] [--no-harness] [--params FILE]

also `python -m vivarium_eye_vessels.octa.dataset`, and `write_dataset(...)` (1.1). For every eye: grow it
(`plexus.run`, `geometry.vessel_nodes`), make its plan once (`capillaries.eye_plan`), and for every field
its network (`capillaries.network`, which returns nodes, segments, meta and layer grid); with `--networks`
the four files of each `PREFIX` in that directory are read with `retina.interchange.load` instead, so the
command works on delivered networks before the capillary model is in the package. For every preset one
scene; for every scan `draw(preset, s, amount, population)` and `acquire(scene, s, ...)` with s the first
32-bit word of `SeedSequence([seed, eye, number of the field, number of the preset, number of the scan])`;
then `labels`. One process, one scene alive at a time; a scan whose files exist is skipped, so a run can
be taken up again; the row of a scan is written last.

A field is `fovea`, `disc`, `temporal` (the standard fields of the capillary specification, the side
taken from the preset) or `x,y` in mm; fields away from the fovea are accepted and untested (risk R10). `--params` names a YAML file with overrides for the engine, the
capillary model and presets (`presets: {angiovue_3mm: {speckle_cv: 0.4}}`); an unknown name raises.

    OUT/
      dataset.json                 command line, package version, every preset used with all fields and
                                   its EVIDENCE, seeds, counts, the note on restricted data
      labels.json                  the data dictionary (LABELS)
      scans.parquet                one row per scan: id, eye, field, centre, preset, seed, the settings of
                                   the acquisition, the events, counts of the scene and of the shot
      images/<slab>/<id>.png       8-bit grey picture
      raw/<slab>/<id>.png          the same slab before removal of projections, where the preset removes
      labels/<name>/<id>.png       boolean and uint8 labels (0 / 255 or the value)
      labels/<name>/<id>.npz       float32 labels, and all `_fine` labels with --fine-labels
      networks/<eye>_<field>...    the four files of the network, with --keep-networks
      harness/<preset>__svc/           \
      harness/<preset>__inner_retina/   } one folder per slab, in the layout of the harness
      harness/<preset>__dvc/           /

`<id>` is `e<eye, 5 digits>_f<field>_p<preset number>_s<scan, 3 digits>`.

**The harness folders** (evaluation protocol, section 6; layout `octa-simset-1`). Each holds

    meta.json
    images/<id>.png              one en face picture per sample
    labels/all/<id>.png          every visible vessel, as pixels               (Giarratano policy)
    labels/large/<id>.png        large vessels only, as strokes                (OCTA-500 policy)
    labels/thick/<id>.png        the wider vessels as pixels                   (ROSE-1 thick_gt)
    labels/thin/<id>.png         centre lines, one pixel wide                  (ROSE-1 thin_gt)

with labels of the size of their picture, vessel where the value is above 127, the same stems in every
folder, and only the label folders of the tests the set is meant for:

| Folder | `slab` in meta.json | Picture | Label folders | Test of the harness |
|---|---|---|---|---|
| `<preset>__svc` | `svc` | slab `superficial` | `all` = `policy_all`, `thick` = `policy_thick`, `thin` = `policy_thin` | `giarratano`, `rose1_svc` |
| `<preset>__inner_retina` | `inner_retina` | slab `all` | `large` = `policy_large` | `octa500_3m` |
| `<preset>__dvc` | `dvc` | slab `deep` | `thin` = `policy_deep` | `rose1_dvc` |

`meta.json` has the keys `layout` ("octa-simset-1"), `name` (`<data set name>_<preset>_<slab>`),
`pixel_size_um` (1000 `field_mm` / `export_pixels`: 9.87 for `angiovue_3mm`, the pixel of all four tests),
`device` (the preset's), `slab`, and `labels` (for each folder one sentence on how the label was made, with
the fitted numbers of 6.5 and the tag of the rule). The harness trains on the first 90 % of the sorted
identifiers and takes its threshold from the last 10 %; the identifiers sort by eye, so no eye is on both
sides. A set whose pixel is more than 5 % from 9.87 um is resampled by the harness: `plex_3mm` at 10.0 um
is not, `triton_3mm` at 9.375 um is 5.0 % away and lies on the border of that rule, and the 6 mm presets
are resampled.

The command does not call the harness (it is not part of the package). A test of the package checks the
folders against the rules above; the engineering judge's sets from both prototypes passed
`evaluate_simulated.py --check-only` after two things were added from outside, the wide vessels' centre
lines in `labels/thin` and a deep label, and both are part of the labels here.

The command reads no real picture and writes none. `setup.py` gets the entry points `octa_dataset`,
`vnv_octa_report` and `vnv_octa_fit`; the package gains no data file (presets are code), so `PACKAGE_DATA`
and `MANIFEST.in` do not change, and Pillow is declared as a requirement if it is not one yet.
