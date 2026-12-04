
## 8. Targets

There is no composite realism score and none is to be added: every number below is a diagnostic with its
own definition, and realism is judged by a blind panel (8.7). A target measured on real pictures is
measured on rendered pictures by the same code: `vnv/octa_measures.py`, a port of the measuring judge's
`measures.py` with its 74 checks on synthetic pictures. `vnv_octa_report` prints the tables of this
section for eight eyes of the capillary model and the real sets that are in the cache.

### 8.1 Definitions and tolerance

V is the plateau of wide vessels of the superficial picture of a scan (median along the centre lines of
connected bright structures at least 3.2 px and 35 um wide and 250 um long); every brightness is a share
of V, also in deeper slabs. Capillary ridges: centre lines of thin bright lines (Hessian at 1 px, curvature
below -0.05 V per px2, at least 60 um long, away from wide vessels and the zone). Beading: coefficient of
variation of the brightness along a ridge. Grain: the same along the centre line of a wide vessel over
pieces of 240 um after a straight line is taken off. Gap: the darkest value within 60 um beside a ridge.
Fixed rule: a pixel is vessel if the picture smoothed by 0.5 px is above 0.35 V; from that mask the density,
the length of the skeleton per area, the distance of background pixels to the nearest vessel and the area
of the avascular zone. Copy: (deep on a wide superficial vessel - deep beside it) / (superficial on it -
superficial beside it). Line event: a row or column that is brighter or darker than its neighbours by more
than 5 robust SDs and 0.03 V in more than 65 % of its pixels, or a break in the correlation of consecutive
lines by more than 6 robust SDs and 0.15. The full definitions are sections 1.4 and 7.1 of `measure.md`.

**Tolerance**, one rule for every target on real pictures (the judge's "near"): the median over the rendered
pictures of at least eight eyes lies within two robust SDs of the real pictures (quartile range / 1.349,
and at least 5 % of the real median) or within 10 % of the real median. A rate of line events is near if
it lies within two standard errors of the difference from the real mean. Bench targets carry their own
tolerance.

Columns: "thin" and "export" are the two prototypes on the designs' networks (measuring judge); "chain" is
E3 (A3, flow response off unless said) and E6 (T3, P3, flow response on with the designs' slow speeds):
three networks, two noise seeds, a plain exponential noise, no tails, no motion. A dash: not run.

### 8.2 Bench (phantoms; no real picture)

| # | Target | Published | Tolerance | Thin | Export | Chain |
|---|---|---|---|---|---|---|
| B1 | Mo 2016: width between the steepest points (picture enlarged eight times) less the lumen, weighted to Mo's lumens | +5.7 um | +/- 0.8 um | phantoms +5.0 to +5.5 (E1: its code with Su's constants and gates of 5 to 10 um); in the eye +5.1 | phantoms +6.2 to +6.6; in the eye +8.8 | in the eye +6.0 (both complexes: +7.8) |
| B2 | the same, slope against the lumen | none found | at most 0.1 um per um | -0.30 to -0.38 (E1) | -0.15 to -0.17 on phantoms | -0.36 (both complexes -0.69). **Neither prototype; not the chain** |
| B3 | Su 2016: channels of 8, 12, 24, 32 um against 64 um | 0.768, 0.837, 0.934, 0.945 | +/- 0.05 | 0.710, 0.791, 0.898, 0.934 | 0.614, 0.721, 0.875, 0.924 | - (the law is the export prototype's: 0.709, 0.809, 0.917, 0.948 before smoothing). Thin channels 4 to 8 % low in both |
| B4 | Su 2016: plateau at sampling steps of 17.4 and 23.0 um | 0.892, 0.838 | +/- 0.05 | 0.988, 0.983 | 0.969, 0.935 | -. **Neither prototype** |
| B5 | Yao 2021: Otsu width less lumen, 30 to 75 um, 10 um sampling | +4.7 um (4.0 to 5.4) | within 1 um | +3.8 clean, -1.0 with noise | +7.9, +7.7 | -. **Neither prototype** |
| B6 | Gao 2016: mean background against signal strength (S 767 to 1217 over S 1067) | 0.19, 0.59, 0.80, 1.20, 1.41 | +/- 0.05 | 0.20 to 0.27 at the low end, 1.21 to 1.34 at the high end | as published | as the export prototype by construction |
| B7 | Gao 2016: SD over mean of the background at S 917, 1067, 1217 | 0.59, 0.39, 0.31 | +/- 0.1 | falling, but 0.76 to 1.66 at S 917 and 0.48 to 0.94 at S 1217 | 0.64 to 0.70, flat | flat by construction. **Neither prototype; not the chain** |
| B8 | flow response: a vessel whose red cells move at 0, 0.1, 0.3, 1 mm/s over the same vessel saturated (A3) | 0, 0.54, 0.90, 1.00 (the rule of 3.3) | +/- 0.03 | 0, 0.56, 0.92, 1.00 | 1.0 at every speed (reads none) | the rule itself |

### 8.3 What the instrument decides: superficial slab at 3 mm

Real: median (quartiles). The fits of 4.3 work on these and on nothing else.

| # | Quantity | A3 real (ROSE-1) | thin / export / chain | T3 real (OCTAGON) | thin / export / chain | P3 real (AROMA) | thin / export / chain |
|---|---|---|---|---|---|---|---|
| I1 | wide vessels, width at half height (um) | 42.2 (40.9 to 44.7) | 41.9 / 44.1 / 41.8 to 43.1 | 42.5 (41.3 to 47.3) | 40.9 / 42.8 / 43.1 to 44.2 | 44.0 (41.0 to 49.8) | 41.2 / 47.0 / 41.7 to 42.6 |
| I2 | wide vessels, edge 10 to 90 % (um) | 20.2 (19.4 to 21.6) | 20.8 / 21.3 / 19.2 to 20.7 | 19.4 (18.4 to 20.4) | 20.2 / 18.7 / 17.8 to 19.5 | 21.9 (20.1 to 23.4) | 20.7 / 20.6 / 19.9 to 22.3 |
| I3 | grain of wide vessels (CV) | 0.098 (0.092 to 0.107) | 0.144 / 0.097 / 0.105 to 0.112 | 0.062 (0.056 to 0.071) | 0.082 / 0.070 / 0.045 to 0.058 | 0.076 (0.066 to 0.086) | 0.137 / 0.083 / 0.135 to 0.143 |
| I4 | capillary ridges, width at half height (um) | 20.9 | 20.7 / 19.7 / 19.3 to 20.4 | 20.0 | 21.4 / 18.6 / 19.5 to 20.4 | 22.4 | 23.6 / 21.6 / 21.5 to 22.6 |
| I5 | capillary ridges over V | 0.556 (0.512 to 0.575) | 0.450 / 0.702 / 0.518 to 0.524 | 0.513 (0.494 to 0.525) | 0.485 / 0.590 / 0.525 to 0.551 | 0.514 (0.488 to 0.536) | 0.531 / 0.652 / 0.503 to 0.552 |
| I6 | dimmest tenth of the ridges over V | 0.407 | 0.261 / 0.577 / 0.390 to 0.421 | 0.390 | 0.303 / 0.476 / 0.370 to 0.388 | 0.385 | 0.298 / 0.536 / 0.342 to 0.362 |
| I7 | beading of the ridges (CV) | 0.177 | 0.173 / 0.116 / 0.155 to 0.161 | 0.159 | 0.119 / 0.124 / 0.163 to 0.170 | 0.171 | 0.182 / 0.106 / 0.184 to 0.188 |
| I8 | gap beside a ridge over V | 0.135 (0.126 to 0.143) | 0.072 / 0.161 / 0.071 to 0.099 | 0.159 (0.149 to 0.168) | 0.126 / 0.168 / 0.067 to 0.094 | 0.073 (0.066 to 0.079) | 0.073 / 0.114 / 0.071 to 0.095 |
| I9 | avascular zone: mean and SD over V; share of black pixels | 0.024, 0.033; 0.397 | 0.005, 0.021; 0.833 / 0.037, 0.045; 0.322 / - | 0.027, 0.040; 0.335 | 0.034, 0.040; 0.216 / 0.028, 0.040; 0.351 / - | 0.108, 0.048; 0.008 | 0.100, 0.066; 0.069 / 0.102, 0.077; 0.119 / - |
| I10 | share of black pixels of the picture | 0.019 | 0.032 / 0.011 / - | 0.018 | 0.005 / 0.016 / - | 0.201 | 0.104 / 0.154 / 0.206 to 0.219 |
| I11 | autocorrelation along rows at 1 px | 0.735 | 0.824 / 0.756 / 0.77 to 0.80 | 0.760 | 0.854 / 0.774 / - | 0.761 | 0.822 / 0.794 / - |
| I12 | share of the variance in whole rows | 0.0045 | 0.0040 / 0.0052 / - | 0.0100 | 0.0053 / 0.0207 / - | 0.0003 | 0.0164 / 0.0012 / - |
| I13 | line events per picture, rows; columns | 0.31; 0.33 | 0.39; 1.00 / 0.33; 0.39 / - | 0.97; 0.06 | 0.33; 0.39 / 2.11; 0.06 / - | 0.58; 0.06 | 0.50; 0.06 / 0.33; 0.00 / - |
| I14 | of the row events: bright; breaks | 0.08; 0.23 | 0.33; 0.06 / 0.28; 0.06 / - | 0.78; 0.17 | 0.33; 0.00 / 1.28; 0.83 / - | 0.00; 0.58 | 0.06; 0.44 / 0.00; 0.33 / - |

Read with the tolerance: on A3 the chain is near on I1 to I6 and I11 at its lower end, at the edge on I7
(two SDs are 0.018) and low on I8; on T3 near on I1 to I7 and low on I8; on P3 near on all but I3. The low
gaps and everything marked with a dash wait for the noise of 3.9.

The deep slab, with the device's removal of projections (A6: without):

| # | Quantity | A3 real | thin / export / chain | T3 real | thin / export / chain | P3 real | thin / export / chain |
|---|---|---|---|---|---|---|---|
| I15 | capillary ridges over V | 0.667 | 0.480 / 0.694 / 0.63 to 0.66 | 0.624 | 0.305 / 0.582 / 0.632 to 0.667 | 0.382 | 0.336 / 0.656 / 0.395 to 0.414 |
| I16 | 99th percentile (grey) | 203 | 128 / 184 / 178 to 191 | 215 | 95 / 202 / 232 to 240 | 125 | 88 / 174 / 124 to 138 |
| I17 | beading of the ridges (CV) | 0.190 | 0.147 / 0.119 / - | 0.174 | 0.139 / 0.129 / - | 0.215 | 0.188 / 0.112 / - |
| I18 | (ridge - gap) / ridge | 0.708 | 0.578 / 0.636 / - | - | - | - | - |
| I19 | correlation with the superficial slab outside the zone | 0.148 (0.042 to 0.224) | 0.085 / 0.100 / - | 0.269 | 0.276 / 0.127 / - | -0.017 | 0.066 / 0.041 / - |
| I20 | copy of wide superficial vessels | -0.051 (-0.122 to 0.080) | 0.006 / 0.022 / - | -0.005 | 0.121 / 0.047 / - | -0.018 | 0.007 / -0.044 / - |
| I21 | without removal (Edmond, 6 mm): copy; correlation | 0.482; 0.320 | 0.659; 0.618 / 0.291; 0.350 / - | | | | |

For A3 the chain's deep numbers are E3's on the scale of the superficial slab times the gain of 1.25.

### 8.4 What network and instrument decide together

Never fitted on (4.3). ROSE-1 is not a sample of healthy young eyes and the two real AngioVue sets differ by
a factor of 1.6, so the first row is a range, not a point.

| # | Quantity | Real | Thin | Export | Chain |
|---|---|---|---|---|---|
| N1 | A3 superficial: median grey over V | 0.235 (ROSE-1); 0.323 (Edinburgh regions) | 0.144 | 0.389 | 0.24 to 0.27; with the flow response on slow speeds 0.20 to 0.21 |
| N2 | A3 superficial: density by the fixed rule | 0.314 (0.269 to 0.339); 0.472 | 0.213 | 0.548 | 0.38 to 0.40; 0.34 to 0.35 |
| N3 | A3 superficial: skeleton (mm/mm2) | 13.8 (11.0 to 15.0); 22.3 | 8.1 | 25.1 | 17.8 to 20.9; 16.2 to 16.7 |
| N4 | A3 superficial: area of the zone by the fixed rule (mm2) | 0.510 (0.367 to 0.597) | 0.888 | 0.292 | 0.26 to 0.30; 0.28 to 0.40 |
| N5 | A3 both complexes: median over V; density; skeleton | 0.335; 0.488; 22.7 | 0.352; 0.504; 22.2 | 0.646; 0.813; 27.9 | 0.44 to 0.46; 0.66 to 0.68; 29 to 31. With the flow response 0.39 to 0.42; 0.57 to 0.62 |
| N6 | A3 deep: density; skeleton | 0.402; 20.3 | 0.235; 11.7 | 0.589; 27.8 | - |
| N7 | T3 superficial: median over V; density; skeleton | 0.262; 0.335; 15.7 | 0.193; 0.227; 9.0 | 0.308; 0.463; 25.3 | 0.21 to 0.23; 0.36 to 0.37; 16.3 to 17.6. Flow response off: 0.30; 0.45; 22.5 |
| N8 | T3 deep: median over V; density; skeleton | 0.287; 0.401; 20.7 | 0.081; 0.019; 1.0 | 0.312; 0.460; 27.1 | 0.23 to 0.29; 0.39 to 0.45; 20.7 to 22.9 |
| N9 | P3 superficial: median over V; density; skeleton | 0.205; 0.283; 12.0 | 0.137; 0.169; 6.4 | 0.364; 0.523; 26.1 | 0.22 to 0.24; 0.31 to 0.34; 13.3 to 14.6 |
| N10 | P3 deep: density; skeleton; area of the zone (mm2) | 0.068; 2.9; 1.33 | 0.017; 0.7; 7.0 | 0.536; 27.7; 0.49 | 0.07 to 0.11; 4.3 to 5.7; 0.67 to 0.91 |
| T-S | fall of vessel density with the signal strength of the scan | 0.4 to 0.5 % per unit of the signal strength index (research file) | none | none | none: **neither prototype, not the chain** |

The 6 mm presets, real medians of the superficial slab, as targets for work package 9 (nothing has run):

| Quantity | A6 (Edmond) | T6 (OCTAGON) | P6 (AROMA) |
|---|---|---|---|
| ridges over V; dimmest tenth | 0.492; 0.361 | 0.512; 0.384 | 0.718; 0.586 |
| beading; grain of wide vessels | 0.164; 0.086 | 0.151; 0.053 | 0.173; 0.107 |
| wide vessels and ridges at half height (um) | 64.9; 30.1 | 78.0; 33.0 | 57.0; 22.7 |
| median over V; density; skeleton | 0.243; 0.291; 8.1 | 0.275; 0.334; 9.4 | 0.455; 0.677; 30.4 |
| line events, rows; columns | 0.34; 0.51 | 1.31; 0.03 | 0.54; 0.00 |

At 6 mm both prototypes draw wide vessels too grainy (0.114 and 0.116 against 0.086 on A6; 0.197 and 0.170
against 0.107 on P6), and P6's real pictures are far fuller than P3's; nothing in this specification
explains the last point yet (risk R5).

### 8.5 Spread and labels

- V1: the nine ratios of 5.3 between 0.67 and 1.5, per preset.
- V2: labels within 0.2 pixel of the picture (6.1). Thin volume: 3.9 px in displaced rows; export: 0.14.
- V3: `visible` against a threshold detector over 20 noise seeds: Dice at least 0.90 in the superficial and
  in the deep slab. Thin volume 0.86 and 0.49; export 0.94 and 0.94.
- V4: each policy label of 6.5 on the eight eyes: pixel fraction within the quartiles of the public labels
  of the training part, length within 15 %, stroke within 0.2 px, the ring of the deep label within 10 px
  at its three percentiles. **Neither prototype**: every fraction of the export prototype is 34 to 65 %
  above the public one, the thin volume has no deep label, the export prototype's is not a ring.
- V5: of the visible pixels that are more than half artery lumen at least 95 % are labelled artery, and
  the same for veins. Thin volume 78 % and 80 %; export 94 % and 82 %.

### 8.6 What neither prototype met, in one list

1. Capillaries against wide vessels and the fullness of a slab at once: ridges, dimmest tenth, median and
   density of every superficial slab at 3 mm lie between the two (I5, I6, N1, N2, N7, N9). The chain is near
   on the ridges of all three devices and on N7 to N10 with slow speeds; N1 to N3 depend on which real set
   and which speeds.
2. Beading of capillaries and grain of wide vessels together (I3, I7): the thin volume has the first, the
   export prototype the second; on Triton both are too smooth. The chain has both on A3 and T3, not on P3.
3. The slab of both complexes together with the single slabs (N5 against N1 to N3). The thin volume has
   N5 and misses the single slabs; the chain has it the other way round. **Open.**
4. The deep slab of Triton and of PLEX Elite by one rule (N8, N10): the thin volume's Triton slab is empty,
   the export prototype's PLEX slab full. The chain has both, with a slab rule per device (D16).
5. Share of black pixels and of saturated pixels of the picture (I10), on every device.
6. Texture of the deep slab on A3: beading and (ridge - gap) / ridge (I17, I18).
7. The mix of bright lines, dark lines and breaks (I13, I14); events along columns in the export
   prototype's randomised pictures.
8. Bench: B2, B4, B5, B7.
9. T-S: loss of capillaries with signal strength.
10. The public label numbers (V4).
11. The panel (8.7).

### 8.7 The blind panel

Scored in `panel.md`: 72 tiles (24 real, 24 of each prototype; two devices, two slabs, three capillary
designs), three AI vision raters. Mean probability of being real: real 90.2, thin volume 6.4, export 4.9;
scored above 50: 72 of 72, 0 of 72, 0 of 72 ratings. By slab (real / thin volume / export): superficial
92.0 / 7.8 / 5.5; deep 88.4 / 5.1 / 4.4. By device and slab: Triton superficial 93.4 / 11.3 / 8.0, Triton
deep 92.2 / 6.1 / 6.2, PLEX superficial 90.5 / 4.2 / 2.9, PLEX deep 84.7 / 4.2 / 2.7. Paired on the same
network, the thin volume is 1.5 points above the export prototype (SD 1.9; 19 of 24 pairs), which rests on
one rater.

What it supports: neither prototype passes for real on any device, slab or design, and the raters see it
at once; the faults they name are, for the picture: a bed too dim or missing (thin volume, 23 of 24 tiles)
or too bright and dense (export, 12), stripe noise (thin volume on PLEX, 12), full-width hairlines (11 and
5), pearls on wide vessels (9 and 6), smooth grey ghosts of trunks in the deep slab (4 and 12); for the
vessels: closed cells (14 and 23), which is the network's. What it does not support: a choice between the
two prototypes (1.5 points on a scale where both stand at 5), any statement about ophthalmologists or
trained graders, about AngioVue (no tile, its real pictures being restricted), or about this chain, which
no panel has seen. A next panel needs tiles of the chain on networks of the capillary specification, the
restricted device shown to raters only if the terms allow it, and a control that separates network from
instrument (a real network cannot be had; so: one network through both the chain and one prototype).

## 9. Tests

Codable invariants. Files: `tests/test_octa_<module>.py`, `tests/test_vnv_octa_measures.py`. Tests that
need real pictures or networks of the capillary model are skipped where those are absent; none downloads
anything. "Synthetic network" is a hand-made pair of tables with a flat `Surfaces` object.

**presets**
- T-P1 Every preset is frozen. `preset()` raises `ValueError` naming the entry for an unknown preset, an
  unknown field, a value of another kind, a tuple of another length.
- T-P2 Every field of every preset has an entry in `EVIDENCE` with a kind in P, D, F, E, A; an F or E entry
  names a data set or an experiment and a statistic; an entry that names ROSE holds the DOI.
- T-P3 A preset holds only str, int, float, bool, None, pairs of numbers and the four records; importing
  `octa` opens no file.
- T-P4 `plateau_gain` is 1.000, 1.427, 1.479, 1.741, 2.005 (+/- 0.002) at `speckle_cv` 0, 0.27, 0.30, 0.45,
  0.60. T-P5 `overlap_b` is 0.32 up to 11.5 um, 0.47 +/- 0.01 at 17.4, 0.63 at 23.0 and above.

**surfaces**
- T-S1 `from_layer_grid` returns the arrays at the grid points and is bilinear between; it refuses a grid
  without one of the six arrays it needs, by name. `from_layers` agrees with the layer grid of the same eye
  within 0.5 um.
- T-S2 `slab_bounds`: bottom at or below top everywhere; `ZEISS_OPL` = `RPE` - 110; `ZEISS_IPL` = 0.7
  `ZEISS_OPL`; a slab from the ILM begins at `z_ilm`.

**raster**
- T-R1 A straight vessel of radius 2 to 50 um at 0, 30 and 45 degrees: the sum of the largest `cover` over
  the cells is 2 r L within 1 %, whatever its place within a fine pixel.
- T-R2 Under its axis a level vessel at depth z with radius r occupies exactly the cells floor((z - r) / 5)
  to floor((z + r) / 5); a sloped one follows its axis.
- T-R3 Two crossing vessels in one cell give the larger coverage, not the sum. T-R4 `raster.py` imports
  numpy alone.
- T-R5 Thinning: a bar three pixels wide becomes a line one pixel wide; a line one pixel wide is unchanged;
  no 2 x 2 block is set; ends move by at most one pixel.

**scene**
- T-C1 `check_network` refuses each of the seventeen cases of the engineering judge's list (2.1) with a
  message that names the entry, before more than 50 MB is taken.
- T-C2 A field that is not inside `meta["field"]` raises. T-C3 The tables hash the same before and after
  `build_scene`, `acquire` and `labels`.
- T-C4 A vessel at -40 um and one at 400 um are both inside the depth axis; the first is in the
  superficial picture and label.
- T-C5 A slab with a lumen fraction below 0.02 gives a note. T-C6 Unknown columns are ignored; an unknown
  `kind`, `bed` or `role` is refused.
- T-C7 (slow) A 3 mm scene of 90,000 segments stays under 0.8 GB, a 6 mm scene of 370,000 under 2 GB.

**acquire**
- T-A1 The same call gives the same arrays; in a fresh process the same digests of `linear` and of every
  picture that is not a JPEG.
- T-A2 One slab asked alone equals the same slab asked with others. A scene with a deeper depth axis (one
  vessel added far below every slab) gives the same superficial picture. With `motion` 0 instead of 1, every
  line without an event is unchanged.
- T-A3 With and without the scene's cache the arrays are the same; after 30 randomised acquisitions the
  cache holds at most two beam widths and the process has grown by less than 100 MB.
- T-A4 Two seeds: correlation of the background on an empty field below 0.02 in absolute value; of the
  speckle on a wide vessel below 0.05.
- T-A5 `QUIET` gives the display of the clean signal: zero further than three beam sigmas and three
  smoothing sigmas from any lumen.
- T-A6 The law: on the fine grid, without travel of the beam, the axis of a long straight vessel of radius
  r reads o / (B (1 - o) + o) with o = erf(r / (sigma sqrt 2)), within 0.02 (0.84 for 6.5 um, 8.6 um, 0.32);
  the centre of a channel of 64 um reads 1 within 0.01.
- T-A7 B3 of 8.2 through the noise-free chain: 24 and 32 um within 0.05 of the published ratios; 8 and 12
  um reported.
- T-A8 Flow: speed 0 gives no signal, NaN the saturated signal, a red-cell speed of 0.1 mm/s 0.54 +/- 0.01
  of it on A3.
- T-A9 Speckle: over a vessel that fills exactly 8 cells the mean of the projection is `plateau_gain`
  within 1 %; in a single cell the autocorrelation at one A-scan is `speckle_corr` +/- 0.03 along the fast
  axis and 0 +/- 0.03 along the slow one.
- T-A10 A vessel whose lumen reaches two slabs is in both pictures; the record's share of lumen outside
  the slabs asked for is right for a vessel below them.
- T-A11 Tails: a wide vessel above an empty deep slab reads `tail_weight` V in the raw deep picture (mean
  within 5 %) and `removal_residue` times that after removal; `replica` marks it; a deep capillary under it
  is kept where its flow is above the residue of the tail and removed, and marked, where below.
- T-A12 Noise on an empty field: mean, SD and share of zeros of each slab equal those of the law for the K
  of the place, within 3 %; the noise of `all` is nowhere below that of `superficial` or `deep`; with
  `signal` -0.1 the mean is 1 - 0.2164 of the nominal within 2 %.
- T-A13 Motion with a fixed plan: the rows that differ from the picture without motion are those of the
  event; a bright line of strength s raises a pixel of value L by s tau (V - L) on average; a displaced row
  shows a vessel shifted by the planted offset within a quarter pixel. On a preset with two volumes, events
  along columns occur at the rate of the preset (200 seeds, within three standard errors) and a line shows
  at half strength.
- T-A14 Display: monotone in the linear value; at most `levels` grey values; none above `ceiling` before
  the JPEG step; `export_pixels` gives the shape of pictures and labels; the gain of a slab scales
  `linear`.
- T-A15 A blink band is zero in volume 0. T-A16 Reflectance: a tilt lowers the noise on one side by the
  factor g; flow is zero where Lr <= -1; on PLEX Elite `signal` -0.2 leaves a wide vessel's brightness
  within 1 % while a floater dims it.
- T-A17 (slow, as a warning) A 3 mm scene of 90,000 segments is built in 30 s and acquired in 10 s on one
  core.
- T-A18 (first checkpoint; needs the measuring judge's cached networks, else skipped) With flat surfaces
  at the judge's depths, `speckle_cv` 0.45, no tails and no motion, the superficial picture of
  `angiovue_3mm` on the three designs' networks has capillary ridges at 0.50 to 0.54 V, beading 0.15 to
  0.17, grain of wide vessels 0.10 to 0.12, and a median of 0.23 to 0.28 V: the table of 3.7.

**randomise**
- T-D1 The same seed gives the same settings; the generator is in the same state after `draw` whatever
  `amount`, `population` and `only` are.
- T-D2 For 200 seeds every artifact present at `amount` 0.5 is present at 1, and every one present for
  "healthy" is present for "clinic". T-D3 `amount` 0 gives the nominal settings with `motion` 0; outside 0
  to 1, and an unknown name in `only`, raise.
- T-D4 Over 2,000 seeds the rates of defocus, tilt, floaters and blinks are those of the table within
  three standard errors.

**labels**
- T-L1 Registration (6.1) with 20 planted events of 30 um, on a preset with one volume and on one with
  two: every label within 0.2 px of the noise-free picture, in displaced B-scans and in the others.
- T-L2 `lumen_<slab>` is the block mean of the occupancy of the slab; a wide vessel whose axis lies below
  the superficial slab and whose lumen reaches it has a lumen label on at least 99 % of the pixels where
  the noise-free superficial picture is above 0.6 V.
- T-L3 V3 of 8.5. T-L4 V5 of 8.5.
- T-L5 Centre lines are one pixel wide, connected along a vessel, and their length is within 8 % of the
  true length for straight and curved synthetic vessels.
- T-L6 On a synthetic ring `zone_<slab>` is the inside of the ring less its lumen, within one pixel;
  `zone_outline` is the inside of the polygon.
- T-L7 The picture rows that differ between a shot with motion and the same shot without are exactly
  those that `bright_lines`, `dark_lines`, `blink` or `displacement_um` mark.
- T-L8 Every array has an entry in `LABELS` with its dtype, and every entry an array.
- T-L9 A segment with speed 0 is absent from the noise-free picture and present in `lumen_*` and
  `no_flow`.
- T-L10 (needs networks) V4 of 8.5; the share of `policy_thin` that lies inside `policy_thick` is 0.4 to
  0.6.

**dataset**
- T-DS1 A run on two synthetic networks through `--networks`, one preset, two scans, writes the tree of
  section 7 with equal stems and equal picture sizes; a second call writes nothing; a run into a fresh
  directory gives the same bytes (preset without JPEG).
- T-DS2 Each harness folder has `meta.json` with the six keys and allowed values, pictures and labels of
  one size, labels of 0 and 255, and only the label folders of its row of the table.
- T-DS3 With an empty data directory and no network the run succeeds: no real picture is read.
- T-DS4 `tests/test_packaging.py`: the three entry points exist and every import is a declared
  requirement.

**measures**
- T-M1 The 74 checks of the judge's `test_measures.py`. T-M2 The line detector finds every planted bright
  line of a share of 0.4, and 8 of 10 breaks of 2 px.
- T-M3 No function of `octa_measures` takes anything but a picture, a pixel size and a mask: real and
  rendered pictures cannot be read by different definitions.
- T-M4 No picture file of a real data set is in the repository (the tree is searched for files with the
  digests of the cached sets, where the cache exists).

## 10. Work packages

In an order that can be built. "After" names what has to exist; packages without a common "after" can be
built at the same time. Networks: until the capillary model is in the package, the designs' networks as
the measuring judge cached them (`judging_instrument/work/nets`, bed-coded depths) with flat surfaces, read
through `--networks`.

| # | Package | Files | Input | Output | Tests | After |
|---|---|---|---|---|---|---|
| 0 | Measures | `vnv/octa_measures.py`, `tests/test_vnv_octa_measures.py` | the judge's `measures.py`, `measure_run.py`, `insitu.py`, `bench.py`, `test_measures.py` (copied, same definitions); 8.1 | the functions of 8.1, the tolerance rule, phantoms | T-M1 to T-M4 | - |
| 1 | Presets and surfaces | `octa/presets.py`, `octa/surfaces.py`, tests | the tables of sections 3 and 4; 2.2 | six presets with `EVIDENCE`; `Surfaces`, `slab_bounds` | T-P1 to T-P5, T-S1, T-S2 | - |
| 2 | Raster | `octa/raster.py`, tests | 3.2, 6.3; `spec_work/scripts/e3_core_chain.py` (`occupancy`) as the reference | occupancy by cell, coverage by kind and bed, lines, strokes, thinning | T-R1 to T-R5 | - |
| 3 | Randomiser | `octa/randomise.py`, tests | 5.1, 5.3 | `Acquisition`, `QUIET`, `draw` | T-D1 to T-D4 | 1 |
| 4 | Scene | `octa/scene.py`, tests | 2.1, 3.1, 3.3 | `check_network`, `build_scene`, counts and notes | T-C1 to T-C7 | 1, 2 |
| 5 | Core of the acquisition | `octa/acquire.py`, tests | 3.4, 3.6 without offsets, 3.7, merging and smoothing of 3.8, 3.11, 3.12 | `acquire`, `Shot`; the first checkpoint: E3 again, by package code | T-A1 to T-A10, T-A14, T-A17, T-A18 | 4 |
| 6 | Noise, tails, removal, reflectance | `octa/acquire.py` | 3.8, 3.9, 5.2 | the full composition; `shot.raw` | T-A11, T-A12, T-A16 | 5 |
| 7 | Motion | `octa/acquire.py` | 3.5, 3.6 with offsets, 3.10 | events, displaced sampling, lines, blinks | T-A13, T-A15, T-A3 | 5 |
| 8 | Labels | `octa/labels.py`, tests | section 6 | `labels`, `LABELS`; policy rules with start values | T-L1 to T-L9 | 5; T-L1 and T-L7 need 7 |
| 9 | Fit of the presets and of the label rules | `vnv/octa_fit.py`, command `vnv_octa_fit` | 4.3; real sets in the cache; fit eyes | fitted presets with `EVIDENCE`, fit reports; first A3, T3, P3, then the 6 mm presets; the numbers of 6.5 on the training parts | T-L10; the tables of 8.3 as the result | 0, 6, 7, 8 |
| 10 | Data set command | `octa/dataset.py`, `setup.py`, tests | section 7 | `octa_dataset`, the tree, the harness folders | T-DS1 to T-DS4 | 3, 8 |
| 11 | Report and validation | `vnv/octa_report.py`, command `vnv_octa_report`, `docs/validation.md`, `docs/model.md`, `CLAUDE.md`, `README.rst` | section 8; eight eyes of the capillary model; real sets | the tables of section 8 real against rendered; the spread V1; a blind panel; the harness in its development mode on the three sets | - | 9, 10, the capillary model |

At once: 0, 1, 2. Then 3 and 4. Then 5, the checkpoint: if E3's table is not reproduced, nothing after it
is started. Then 6, 7 and 8 side by side (6 and 7 both edit `acquire.py`: one person, or two with the
composition of 3.9 and the plan of 3.5 as separate functions). 9 and 10 side by side. 11 last.

What the packages depend on from outside: package 9 on the real sets being in the cache directory (ROSE-1
on request from its authors, the others public); packages 9 and 11 on networks of the capillary
specification with the layer file of its version 2 (the cached design networks have no such file); package
11 on the harness, which lives outside the package.

Fallbacks, decided now so that a failing step does not stop the build: if the noise by zones (3.9) cannot
be fitted to the zone statistics of step 4, the export prototype's form is taken instead (one field per
slab of the software, with its fitted numbers), at the price of slabs that do not share their noise; if the
ceiling or the local background fail on more real pictures, the display falls back to the export
prototype's per-device white and black.

## 11. Open risks, and questions for the owner

### Risks

- R1. **The chain as a whole has not run.** E3 and E6 are its core (occupancy, law, speckle, projection,
  smoothing, a simple display) with a plain noise, on three networks of the designs with bed-coded depths
  and two noise seeds. The noise by zones, the tails with their grain, removal, motion, the labels, the
  randomiser and every 6 mm preset are untested in this chain. The checkpoint of package 5 and the
  fallbacks of section 10 are the answer.
- R2. **Slabs are a third too full once speeds are right.** The fits of E3 and E6 that look best use the
  flow response on speeds four to seven times below the published ones. With speeds at the published
  level: A3 superficial skeleton 17.8 to 20.9 mm/mm2 against 13.8 (ROSE-1) and 22.3 (Edinburgh regions), T3
  22.5 against 15.7. The slab of both complexes is too full in every variant (N5). The red-cell column
  (`scatter_inset_um` 0.9) brings density and skeleton of both to ROSE-1 (0.294 and 13.7; 0.507 and 25.2)
  and leaves the ridges too dim (0.452 against 0.556 V). The instrument must not be fitted on these
  numbers (4.3); the cure may be the network's.
- R3. **The real target is a range.** Two real AngioVue 3 mm sets differ by 1.6 in skeleton length, and
  ROSE-1 is not a healthy young sample. "Near ROSE-1" is not "right" (question 1).
- R4. **The Triton slab rule goes against a published number** (D16, question 2). If the published offsets
  are what OCTAGON's device used, the fault is elsewhere: in the depth of the intermediate bed, or in a
  deep bed that is too sparse.
- R5. **PLEX Elite is the least supported device.** Its noise, row offsets and tails are untested here;
  its wide vessels are too grainy at the common speckle; its 6 mm pictures are far fuller and brighter
  than its 3 mm pictures (median 0.455 against 0.205 V, density 0.68 against 0.28) for no reason this
  specification gives; its slab rule hangs on `z_rpe`, whose place in the layer model is assumed.
- R6. **The speckle is a model of an effect.** That the largest of several fluctuating cells sets a
  capillary against a wide vessel fits brightness, beading and grain on three devices with one constant.
  An axial point-spread function, a threshold of the device on weak decorrelation, or the granularity of
  red cells could give the same statistics. The cell of 5 um is part of the calibration. A device that
  projects the mean would be a test; none is among the presets.
- R7. **Bench targets B2, B4, B5 and B7 are not met** and nothing here mends them.
- R8. **A scan of low signal does not lose capillaries** (T-S).
- R9. **Motion.** Shares and rates are start values; a held offset leaves two breaks where a real picture
  may show one; lines of part of the width are left out; the panel's objection to hairlines may stand.
- R10. **Fields away from the fovea** are untested: on a disc field the nerve fibre layer is up to 440 um
  thick (more than 100 cells, 0.4 to 0.7 GB of occupancy), devices cut their slabs differently on the
  nerve head, and 18 to 38 % of the kept vessel length of a temporal field has its lower wall at the limit
  of the inner retina (capillary specification, 3.4).
- R11. **Labels.** The visible rule compares a signal without speckle with the noise; the policy rules
  are new; lengths and strokes of the public labels have not been measured on the training parts alone.
- R12. **The panel.** Both prototypes stand at 5 % against 90 %. Closed cells, named on 14 and 23 of 24
  tiles, are the network's and no instrument cures them. This chain has not been before a panel.
- R13. [Left out of this copy: a passage written for the owner of the project.]
- R14. **Cost at 6 mm** is an estimate (3.14); the loop over 370,000 segments may have to be vectorised.
- R15. **JPEG bytes** depend on the library; tests compare before that step.
- R16. **A straight display curve is assumed.** If a device bends it, the lumen that a real ridge
  brightness stands for shifts with it; nothing in the pictures settles this (measuring judge).
- R17. **The capillary specification changed while this was written.** Section 12 is against its version 2.
  Its flow targets (F3 to F5) are shown in a rig, not in a prototype, and never through an instrument.

### Questions that only the owner can answer

1. **Which real pictures define a healthy slab?** ROSE-1 (13.8 mm/mm2 of skeleton, restricted, not a healthy
   young sample) or the Edinburgh regions (22.3)? It decides whether the pair is too full.
2. **Triton slabs.** By OCTAGON's pictures the intermediate bed is in the deep slab, against the published
   offsets (cut 15.6 um below IPL/INL), which put it in the superficial slab. This specification follows the
   pictures. Is that acceptable, and which slabs and labels should the data set carry: device slabs, beds,
   or both? (The capillary specification asks the same from its side: its question 4.)
3. **What scatters: the lumen or the red-cell column?** Default: the lumen as the network gives it. With
   the column the slabs have ROSE-1's density and dimmer capillaries (R2). It is tied to the capillary
   specification's question 5 (which lumen) and question 2 (whether the instrument should be given solved
   speeds as they are; this specification takes them as they are).
4. **Which devices first?** `angiovue_3mm` has the pixel of all four tests of the harness. Are Triton and
   PLEX Elite, and the 6 mm fields, needed for the first data set?
5. **The next panel:** human graders or AI raters again?
6. **Licences.** [Left out of this copy: a passage written for the owner of the project.]
7. **Is a volume wanted?** The cells exist; an exported volume would need an axial point-spread function
   and reflectances that nobody has measured for this model.
8. **Training data: which population and how much artifact?** The default is `population="healthy"`,
   `amount=1`.
9. **The ROSE-1 deep label** marks a ring round the zone and nothing else. Should the data set imitate it
   (`policy_deep`, needed to score on that test) or carry only what is visible?

## 12. What the instrument requires of the network and of the layer model

Each requirement, and whether `capillaries_spec.md` (version 2, 06:52) meets it. "Met" means that the
specification says it; nothing of that specification is built yet.

| # | Requirement | State |
|---|---|---|
| Q1 | Four objects in exchange format version 1: nodes (`x`, `y`, `depth`), segments (`a`, `b`, `radius`, `kind`, `bed`, `role`, `speed`, `strand`, `tree_segment`), meta, layer grid; `interchange.load` and `capillaries.network` return them | **Met** (1.1, 1.3) |
| Q2 | Units: mm for places, depths and radii, mm/s for speeds; finite values; `interchange.validate` refuses others | **Met** (1.3); the instrument checks again (2.1) |
| Q3 | The network complete to 0.1 mm beyond the field on every side, the same in every field of the eye | **Met**: margin 0.4 mm, "complete and the same in every field" |
| Q4 | Straight pieces of at most 15 um | **Met**: 12 um for drawn vessels, 10 um for the others |
| Q5 | `radius` is the lumen, one meaning for every vessel | **Met** as a format. Which lumen is right for pictures (6.5 um chosen for the speed of red cells; histology 6.9 to 8.3) is its question 5 and this specification's question 3 |
| Q6 | `depth` of the centre of the lumen below the ILM of the layer model, with everything that moves a vessel in depth already in it; negative values allowed and said | **Met** (1.3; version 1 said it only in 3.4) |
| Q7 | A lumen never left without a slab: an inner surface over vessels that rise above the layer model | **Met**: `z_ilm` (new in version 2; a minimal shape, assumed, that nobody has rendered) |
| Q8 | The surfaces `z_ipl_inl`, `z_inl_opl`, `z_opl_onl` on a grid over field and margin | **Met** (20 um grid) |
| Q9 | The surface that a device fits to the pigment epithelium, apart from Bruch's membrane, for the Zeiss rule | **Met** in form: `z_rpe` and `z_bm` (version 1 had Bruch's membrane under the name `z_rpe`). Its place, 20 to 22 um above Bruch's membrane (a quarter of the distance from the external limiting membrane), is assumed (its question 4): with it the deep bed lies wholly in the Zeiss deep slab, without it the rule cuts through the bed |
| Q10 | The beds where each device's slab rule expects them, with a target | **Met** for the deep bed (its target K1, at least 0.95 in the deep slab of each rule; rig 0.999 to 1). **Not met** for the Triton as this specification cuts it: K1 lists the published Topcon rule, which this specification does not use (D16); with AngioVue's cut the deep bed is in the deep slab as well. No target says where the intermediate bed lies, and E6 shows that this decides the Triton and PLEX pictures |
| Q11 | `speed` on every piece, as the mean over the lumen, NaN where not solved, 0 only where there is no flow | **Met** (1.3) |
| Q12 | The thickness of the cell-free layer under a fixed key of the JSON | **Not met as written**: the rule and a parameter `cell_free_layer` (0.9 um) are named, the key is not. The instrument reads `meta["flow"]["cell_free_layer_um"]` and, where it is absent, takes 0.9 um and says so in `scene.notes` |
| Q13 | Red-cell speeds at the published level, and few capillaries nearly at rest: the flow response dims what is slow, and a network that is slow all over is dimmed all over (the designs' prototypes: 0.54 to 0.99 mm/s; four to seven times too slow by the measuring judge's reading) | **Specified, not shown**: targets F3 (1.0 to 1.6 mm/s), F4 (SD over mean at most 0.90 or 0.95) and F5 (at most 6 % of the length below a tenth of the mean); in the rig F4 is 0.86 to 0.92 and F5 5.7 to 7.2 %, on single beds with ideal ties; no prototype meets them, and none was looked at through an instrument |
| Q14 | `kind` and `bed` defined by what a vessel is, not by its lumen | **Met** (by `role`) |
| Q15 | A way to tell kept vessels from pathway vessels and from capillaries, for the large-vessel labels | **Met**: `role` 0, 1, 2 to 12. Whether large-vessel labels may leave out pathway vessels is its question 1 |
| Q16 | A name for a whole vessel, stable between fields, for labels that keep or drop a vessel whole | **Met** for roles 2 to 12 (`strand`); for roles 0 and 1 `strand` is -1 and the instrument uses `tree_segment` |
| Q17 | The avascular zone as a closed polygon whenever a field holds a piece of the terminal ring | **Met** (2.4, item 5; version 1 gave an open chain when a field cut the ring) |
| Q18 | Field centre, side and margin, landmarks (fovea) and traits in the JSON | **Met** |
| Q19 | Fields on the disc and in the periphery without steps in depth | **Met** as specified (the step of 118 to 151 um at the edge of the disc of version 1 is gone); untested through an instrument (R10) |
| Q20 | No reflectance of layers | **Not required** any more (D15); the layer model need not give one |
| Q21 | Networks that exist: packages 9 and 11 need eyes of the specification, with fit eyes kept apart from the eyes of reports and panels | **Not met yet**: nothing of the capillary specification is built; until then the instrument is built and checked on the designs' networks |

In the other direction, version 2 of the capillary specification asks three things of the instrument (its
1.3), and risk 24 there says that the instrument prototype cannot read what it writes. All three are in
this specification: the boundaries are read from the layer file (2.2), the depth axis takes its ends from
it (3.1), and a slab from the ILM begins at `z_ilm` (3.7).
