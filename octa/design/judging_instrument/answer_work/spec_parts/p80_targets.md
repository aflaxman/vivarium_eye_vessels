## 8. Targets

{{V1 1225 1229}}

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
superficial beside it); "on" is the cores of the wide vessels of the superficial picture, "beside" the
pixels 40 to 100 um from their outline, and the two grey levels of the deep slab are targets of their own.
Plateau against width: over the 100 um pieces of the wide vessels of a set, the slope of the plateau of a
piece over V of its picture against its width at half height, per 10 um. Ring: the pixels between 1 and 2
inscribed radii of the zone from its centre. Line event: a row or column that is brighter or darker than
its neighbours by more than 5 robust SDs and 0.03 V in more than 65 % of its pixels, or a break in the
correlation of consecutive lines by more than 6 robust SDs and 0.15. The full definitions are sections 1.4
and 7.1 of `measure.md`.

**Tolerance**, one rule for every target on real pictures (the judge's "near"): the median over the rendered
pictures of at least eight eyes lies within two robust SDs of the real pictures (quartile range / 1.349,
and at least 5 % of the real median) or within 10 % of the real median. A rate of line events is near if
it lies within two standard errors of the difference from the real mean. Bench targets carry their own
tolerance.

**Which real pictures.** OCTAGON, AROMA (graded Good) and the Edmond controls whole; of ROSE-1 the training
folder (30 scans) and of the Edinburgh regions the first 30, as 4.3 says. The tables that the two judges
measured (the first tables of 8.3 and 8.4) are over all 39 ROSE-1 scans and all 55 regions and say so;
the tables of the final chain (3.7, 3.9) have the training folder. The medians of the two differ little
(ridges 0.556 and 0.563, beading 0.177 and 0.176, density 0.314 and 0.326, share of black pixels of the
zone 0.397 and 0.373, deep ridges 0.667 and 0.677; most in the correlation of the two slabs, 0.148 and
0.175), so no judgement of this text hangs on which is quoted; the rule is kept all the same.

**Which rendered pictures.** "Thin" and "export" are the two prototypes on the designs' networks (measuring
judge). The chain of version 1 (E3, E6) is no longer the chain of this specification, and its numbers are
left out of the tables below; where a sentence still quotes it, it says "version 1 chain". The final
chain at its start values (A4: one or two eyes, three seeds, saturated flow; not the eight eyes that the
tolerance asks for) is in the tables of 3.7 and 3.9 and below. A dash: not run.

### 8.2 Bench (phantoms; no real picture)

The column "Chain" is the version 1 chain; the bench has not been run in the final chain (work package
5 runs B1 to B5, which the looks do not change for a lone vessel but for its plateau).

| # | Target | Published | Tolerance | Thin | Export | Chain |
|---|---|---|---|---|---|---|
{{V1 1260 1264}}
| B6 | Gao 2016: mean background against signal strength (S 767 to 1217 over S 1067) | 0.55, 0.59, 0.80, 1.20, 1.41: the line of the paper with its floor below S of about 900 (the line alone gives 0.19 at S 767; version 1 had that as the target) | +/- 0.05 | 0.20 to 0.27 at the low end, 1.21 to 1.34 at the high end | the line without the floor | the line with the floor, by construction (3.9) |
{{V1 1266 1267}}

### 8.3 What the instrument decides

The fits of 4.3 work on these and on nothing else. First the judges' measurement of the two prototypes,
superficial slab at 3 mm. Real: median (quartiles) over all 39 ROSE-1 scans, 36 OCTAGON eyes, 109 AROMA
scans.

| # | Quantity | A3 real (ROSE-1, all 39) | thin / export | T3 real (OCTAGON) | thin / export | P3 real (AROMA) | thin / export |
|---|---|---|---|---|---|---|---|
{{V1DROP 1275 1288 3,5,7}}

The deep slab, with the device's removal of projections (A6: without):

| # | Quantity | A3 real | thin / export | T3 real | thin / export | P3 real | thin / export |
|---|---|---|---|---|---|---|---|
{{V1DROP 1298 1300 3,5,7}}
| I18 | (ridge - gap) / ridge | 0.708 | 0.578 / 0.636 | - | - | - | - |
{{V1DROP 1302 1303 3,5,7}}
| I21 | without removal (Edmond, 6 mm): copy; correlation | 0.482; 0.320 | 0.659; 0.618 / 0.291; 0.350 | | | | |

Two targets that version 1 did not have (the attack's faults 2 and 6):

| # | Quantity | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
| I22 | grey level of the deep slab on wide superficial vessels; beside them (with removal; A6 without). Real | 60; 71 | 120; 55 | 85; 86 | 70; 78 | 27; 31 | 55; 47 |
| | final chain (3.9) | 67 to 75; 77 | 116; 59 | 70 to 80; 83 to 89 | 67; 67 | 22 to 24; 26 to 32 | 30; 39 |
| I23 | plateau of wide vessels against their width, V per 10 um. Real (3.11) | -0.015 | -0.027 | +0.012 | +0.005 | -0.030 | -0.015 |
| | final chain (3.11) | not readable on one network | +0.001 | not readable | +0.002 | not readable | -0.001 |

**The final chain against these targets**, at the start values of the six presets: the tables of 3.7
(I1 to I8 and I11: widths, grain, ridges, dimmest tenth, beading, gap, autocorrelation, with V and the 99th
percentile) and of 3.9 (I9 and I10: the zone and the black pixels; I15 to I17, I19 to I22: the deep slab),
each with the real median beside it and a star where the rendered value is not near. In short: near on
every preset: I1, I4 (widths); near on all but one or two: I5, I6 (ridges), I9 on AngioVue and Triton,
I20, I22; not near on several: I7 (beading: 0.02 low at 3 mm), I3 (grain: high on T6, P3, P6), I8 on the
PLEX presets, I10, I19 on Triton, I23 on AngioVue and Triton. Not run in the final chain: I2 (edges),
I12 to I14 (rows and line events: A6 ran the breaks of A3 alone), I18.

### 8.4 What network and instrument decide together

Never fitted on (4.3). ROSE-1 is not a sample of healthy young eyes and the two real AngioVue sets differ by
a factor of 1.6, so the first row is a range, not a point. The column "Version 1 chain" is E3 (A3, flow
response off unless said) and E6 (T3, P3, flow response on with the designs' slow speeds).

| # | Quantity | Real | Thin | Export | Version 1 chain |
|---|---|---|---|---|---|
{{V1 1315 1325}}

The final chain at its start values (A4; eyes 2001 / 57 at 3 mm, eye 2001 at 6 mm; saturated flow; real:
A3 on the training folder), superficial slab:

{{GEN joint}}

and the slab of both complexes of A3:

{{GEN all}}

With saturated flow the 3 mm slabs of the final chain are 10 to 40 % too full by the fixed rule on every
device, and the slab of both complexes by 40 %, as in version 1 (R2); the 6 mm slabs are near (A6, T6, P6
within 10 % in density), and P6, which version 1 could not explain (ridges 0.59 against 0.72, density
0.50 against 0.68), is near on ridges, median, density and skeleton: its wide vessels no longer lift V.
The area of the zone by the fixed rule follows the eye more than the instrument (0.48 and 0.78 mm2 on the
two eyes of A3).

The 6 mm presets, real medians of the superficial slab (the targets of the final chain's columns in 3.7):

{{V1 1329 1335}}

### 8.5 Spread and labels

- V1: the nine ratios of 5.3 between 0.67 and 1.5, per preset, on one randomised scan of each of at least
  30 eyes. Not run.
- V2: labels within 0.2 pixel of the picture (6.1). Thin volume: 3.9 px in displaced rows; export: 0.14.
  Not run in this chain; the reduction rules of 6.1 are symmetric about the A-scan by construction.
- V3: `visible` against a threshold detector over 20 noise seeds: Dice at least 0.90 in the superficial and
  in the deep slab. Thin volume 0.86 and 0.49; export 0.94 and 0.94; version 1's rule in the final chain
  0.94 to 0.95 and 0.82 to 0.89; the rule of 6.4 0.946 to 0.949 and 0.931 to 0.946 (A5: A3, three
  configurations, the label on the picture grid). **Met** where it was run.
- V4: each policy label of 6.5 on the eight eyes: pixel fraction within the quartiles of the public labels
  of the training part, mean length within 15 %, stroke within 0.2 px, the ring of the deep label within
  10 px at its three percentiles; the length of `policy_thin` outside `policy_thick` and inside it each
  within 15 % of the public 4.7 mm/mm2; and the spread between pictures: the SD over the pictures of the
  length of `policy_thin` and of the pixel count of `policy_deep` within 0.67 to 1.5 of the public SD.
  **Neither prototype, and not run in this chain**: every fraction of the export prototype is 34 to 65 %
  above the public one, the thin volume has no deep label, the export prototype's is not a ring.
- V5: of the visible pixels that are more than half artery lumen at least 95 % are labelled artery, and
  the same for veins. Thin volume 78 % and 80 %; export 94 % and 82 %. Not run.

### 8.6 What is not met, in one list

What neither prototype met, and where the final chain stands on each (A4 unless said):

1. Capillaries against wide vessels and the fullness of a slab at once (I5, I6, N1, N2, N7, N9): the ridges
   are near on five presets and at the edge on T3; the 3 mm slabs are too full with saturated flow.
   **Open** (R2).
2. Beading of capillaries and grain of wide vessels together (I3, I7): the thin volume has the first, the
   export prototype the second. The final chain is at the edge on both on AngioVue (beading 0.02 low at
   3 mm), and on no one-volume preset has both. **Open** (R6).
3. The slab of both complexes together with the single slabs (N5). **Open.**
4. The deep slab of Triton and of PLEX Elite by one rule (N8, N10): met with a slab rule per device (D16);
   the deep slabs of AngioVue and Triton are still too full.
5. Share of black pixels of the picture (I10): near on A3, T3, T6; half the real share on P3, far too few
   on A6 and P6. **Open** (fit steps 4 and 5).
6. Texture of the deep slab: its beading is 0.02 to 0.04 low on AngioVue and Triton (I17); I18 not run.
7. The mix of bright lines, dark lines and breaks (I13, I14): the breaks of a merged device are in reach
   with strips (A6); Triton's start values give too many bright lines (X6). **Open** (fit step 7).
8. Bench: B2, B4, B5, B7. **Open, and nothing here mends them.**
9. T-S: loss of capillaries with signal strength. **Open.**
10. The public label numbers (V4). **Not run.**
11. The panel (8.7).

New in this version, found by the attack:

12. The plateau of a wide vessel against its width (I23): the chain is flat; real AngioVue and PLEX fall,
    real Triton rises. On PLEX a local background gives the fall; on AngioVue and Triton **open** (R6).
13. The correlation of the deep with the superficial slab after removal on Triton (I19: 0.03 to 0.06
    against 0.24 to 0.27). **Open.**
14. The removal residue of P6 (I22: grey 30 against 55 on wide vessels). **Open** (fit step 6).

### 8.7 The blind panel

{{V1 1377 1394}}
