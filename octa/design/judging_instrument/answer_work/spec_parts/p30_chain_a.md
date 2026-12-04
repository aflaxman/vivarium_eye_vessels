## 3. The chain

Twelve steps. Steps 1 to 3 are done once per scene, the rest per acquisition. Each step names the design it
comes from. "E3 chain" means that the step is as it ran in the experiments E3, E5 and E6 of version 1
(`spec_work/scripts/e3_core_chain.py`, 220 lines). "Final chain" means the E3 chain with the changes that
the attack led to, as it ran in the experiments A1 to A7 of this version
(`answer_work/scripts/chain2.py` on top of `chain_attack.py`, the attacker's copy of the E3 chain, which
gives E3's stored numbers to every digit; `a4_compose.py` is the whole composition). What is written in
this section has produced the numbers quoted for it, except where a paragraph says "not run". One formula
is not the one that produced them: the ramp at the edge of a lumen is capped at the width of the lumen
(3.2), which acts below half a fine pixel only and moved no number of the one run that had such lumens
(A10). Every Gaussian filter of this text is the separable filter of `scipy.ndimage.gaussian_filter`
with its default truncation at 4 sigmas (a kernel of int(4 sigma + 0.5) samples to either side), as the
reference scripts have it; what happens at the edge of an array is said at each place (zero outside the
grid in 3.4, the edge value repeated in 3.8, 3.11 and 6.4, wrapped in 3.9). Columns of
the parameter tables: A3 `angiovue_3mm`, A6 `angiovue_6mm_hd`, T3 `triton_3mm`, T6 `triton_6mm`, P3
`plex_3mm`, P6 `plex_6mm`. Kind of a number: P published, D derived from published numbers, F fitted on
real pictures (section 4.3 says on which and how), E start value from an experiment of this session, to be
fitted, A assumed. **Every preset has run in the final chain (A4), each on one or two networks with two or
three noise seeds and saturated flow; none is fitted.** The start values of the six presets are not one
set of numbers any more: version 1 carried the speckle and the overlap constant of AngioVue to every
device, and that did not survive (3.7).

| # | Step | From |
|---|---|---|
| 1 | grids and depth axis | thin volume (depth cells), export (fine grid) |
| 2 | occupancy and looks of the cells | E3 chain; the idea of an exact lumen coverage on a fine grid is the export prototype's; the looks are new (final chain) |
| 3 | flow weight of a segment | thin volume |
| 4 | beam and overlap law, cell by cell | export (the law), in the cells of the thin volume |
| 5 | scan plan: events of each volume, strips of the merged picture | thin volume, with the export prototype's kinds of lines; strips new (A6) |
| 6 | sampling at the A-scans, B-scan by B-scan | export |
| 7 | the looks an A-scan sees, speckle, maximum over the cells of a slab | thin volume (speckle per voxel), E3 chain; looks seen new (final chain) |
| 8 | tails; lines and blinks of a volume; merging; smoothing | export |
| 9 | static noise; composition; removal of projections | export; zones and thickness new |
| 10 | bright lines of bulk motion | export |
| 11 | display and export | export, with a flow gain per slab, a white per picture where the device has one, local background |
| 12 | the record | export |

### 3.1 Grids and depth axis

{{V1 356 358}}
- Fine grid: fine pixel f = p / 4; side N = 4 (`a_scans` + 16) fine pixels; the field begins at fine pixel 32
  in both axes. A-scan (i, j) has its centre on the corner shared by the fine rows 32 + 4 i + 1 and
  32 + 4 i + 2 and the fine columns 32 + 4 j + 1 and 32 + 4 j + 2; **the value of a fine map at an A-scan is
  the mean of those four fine pixels**: that is how the picture reads every map of the chain. (A soft label
  is reduced otherwise, by the mean of all 16 fine pixels of the A-scan's block; both are centred on the
  A-scan: 6.1. The export prototype took the third fine pixel for the picture, which put its labels 1/8
  pixel off.) Fine rows and columns "of the field" are counted from the first fine pixel of the field:
  fine row R of the field is row 32 + R of the scene's grid, and it belongs to the A-scan row floor(R / 4).
{{V1 364 374}}

### 3.2 Occupancy and looks of the cells

Three arrays of uint8 per scene on the fine grid, `cover[k, r, c]`, `moving[k, r, c]` and `looks[k, r, c]`:
the share of the fine pixel (r, c), times 255, that lies over lumen in cell k; the same weighted by the flow
of the vessel; and the looks, times 100, that the lumen under the fine pixel has in cell k.

For every segment with end nodes a and b (plane positions A, B in fine pixels, depths z_a, z_b in um), drawn
radius r_um = 1000 x `radius` - `scatter_inset_um` (a segment with r_um <= 0.2 is not drawn and is counted)
and r = r_um / f, and for every fine pixel centre q in the bounding box of the segment grown by r + 1:

    t    = clip((q - A) . (B - A) / |B - A|^2, 0, 1)        (0 where A = B)
    d    = |q - A - t (B - A)|                              distance to the axis, fine pixels
    cov  = clip(r - d + 0.5, 0, min(1, 2 r))                the edge is a ramp one fine pixel wide; a lumen
                                                            narrower than a fine pixel covers at most its width
    z    = z_a + t (z_b - z_a)                              depth of the axis under q, um
    h    = sqrt(max(r_um^2 - (d f)^2, 0))                   half height of the lumen under q, um
    for the cells k = floor((z - h) / 5) ... floor((z + h) / 5), both included, where cov > 0:
        h_k  = length of the part of [z - h, z + h] that lies in [5 k, 5 k + 5)      height of lumen in the cell, um
        phi  = h_k (1 / 5 + 1 / (2 h))   if h > 10^-6,  else 1                       looks of the lumen in the cell
        cover[k, q]  = max(cover[k, q],  round(255 cov))
        moving[k, q] = max(moving[k, q], round(255 cov w))  w: flow weight of the segment (3.3)
        looks[k, q]  = max(looks[k, q],  min(255, round(100 phi)))

Vessels that overlap in a cell do not add: the larger value stands, in each array by itself. This is
plain numpy; no drawing library is used (the export prototype's lumens depended on a correction of 0.31 and
0.40 drawing pixels measured on one Pillow). `cover` and `moving` are as in the E3 chain, checked there
against the export prototype on the same network without speckle: capillary ridges 0.688 against 0.704 V,
median 0.397 against 0.406 V, density 0.554 against 0.563, wide vessels 45.1 um in both.

**Looks.** A look is one independent reading of the fluctuating decorrelation of moving blood (3.7). Under a
fine pixel a lumen of height 2 h has 1 + 2 h / 5 um looks, shared out over the cells it touches by the height
of lumen in each: the phi of its cells sum to 1 + 2 h / 5 whatever the place of the lumen in the raster of
cells (a cell that holds the whole lumen has all of them; phi is never above 2). A capillary of 6.5 um has
2.3 looks under its axis, a vessel of 35 um has 8. Version 1 gave every touched cell one whole look; the
brightness of a capillary then stepped with its depth modulo 5 um (the attack's fault 11). A1, parallel
capillaries at depths of 60 + u um, 8 seeds, ridge over the plateau of a 60 um vessel, least to greatest
over u:

| Lumen | One look per touched cell (version 1) | Looks by height |
|---|---|---|
| 5.0 um | 0.311 to 0.389 (ratio 1.25) | 0.364 to 0.374 (1.03) |
| 6.5 um | 0.403 to 0.452 (1.12) | 0.407 to 0.421 (1.03) |
| 8.0 um | 0.461 to 0.499 (1.08) | 0.457 to 0.478 (1.05) |

The means are the same within 1 % (0.373 and 0.369, 0.418 and 0.414, 0.473 and 0.469), so the calibration
of E3 is not moved; the step that is left, 3 to 5 %, comes from the two end cells of a lumen, whose signal
is a little lower.

`scatter_inset_um` (preset, default 0 on every device): the lumen is drawn as the network gives it, as both
prototypes do. With 0.9 um (the red-cell column) E3 gives, on one network, capillary ridges at 0.452 V, a
median of 0.206 V and a skeleton of 13.7 mm/mm2 in the superficial slab against 0.518, 0.270 and 20.9 with
the lumen (ROSE-1: 0.556, 0.235, 13.8). The evidence does not decide which column scatters; the simpler
reading, the lumen, is the default, and the choice is question 3 to the owner.

**Accuracy of the ramp**, which a test has to allow for (A10, `a10_ramp.py`: a straight vessel moved
across itself to 16 places within a fine pixel, at angles from 0 to 45 degrees; sum of `cover` over the
true area 2 r L). Along an axis of the grid the rule is the exact share of every fine pixel, at every
radius. At other angles a single placement is off by up to the amount of the table, and the mean over
the 16 places by much less:

| Radius, fine pixels | One placement | Mean over the places of one angle |
|---|---|---|
| 0.2 to 0.3 | 0.71 to 1.23 | 0.97 to 1.00 |
| 0.3 to 1 | 0.90 to 1.12 | 0.993 to 1.012 |
| 1 to 2 | 0.964 to 1.048 | 0.996 to 1.005 |
| 2 to 4 | 0.975 to 1.020 | 0.998 to 1.002 |
| 4 to 12 | 0.989 to 1.011 | 0.999 to 1.001 |

A radius of half a fine pixel is a lumen of 2.3 to 2.5 um at 3 mm and of 3.0 (P6), 3.75 (A6) and 4.7 um
(T6) at 6 mm.
The cap `min(1, 2 r)` is new in this text. The E3 chain and every run up to A9 had `clip(r - d + 0.5, 0,
1)`, which is the same from half a fine pixel on and below it covers too much: a vessel along an axis
whose axis lies on the centres of a row of fine pixels reads (r + 0.5) / 2 r of its area, 1.06 at 0.45
fine pixels, 1.33 at 0.3 and 1.75 at 0.2 (means over the places 1.005, 1.07, 1.23). The attacker's X15
did not see that (it moved the vessel along itself), and its numbers at 45 degrees hold a loss at the
corners of its window. In the runs of this text only T6 had lumens under half a fine pixel (20 % of the
segments of the 6 mm network, radius 2.12 to 2.34 um); rendered again with the cap, no statistic of its
tables moves by more than 0.001 V, 0.0004 in a CV or a density, or 0.01 mm/mm2 (A10). The cap matters
for the red-cell column (`scatter_inset_um` 0.9 leaves radii of 1.2 um: 0.26 fine pixels on T6).

### 3.3 Flow weight of a segment (thin volume)

    v_red = speed x (r / max(r - c, 0.0005))^2      r = radius (mm), c = meta["flow"]["cell_free_layer_um"] / 1000
    w     = 1 - exp(-`flow_alpha_per_ms` x `interscan_ms` x v_red / `flow_v_ref`)

`speed` is the network's mean over the lumen (mm/s), v_red the speed of the red-cell column by the rule of
the capillary specification. A segment whose speed is NaN has w = 1 and is counted in `scene.counts`; a
speed of exactly 0 gives w = 0, no signal, and the label `no_flow` (section 6). `flow_alpha_per_ms` = 0
switches the response off (w = 1 everywhere).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `flow_alpha_per_ms` | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | P: Hwang 2023, decay rate of the signal of the superficial and intermediate capillaries, about 2 per ms |
| `flow_v_ref` (mm/s) | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | A: the speed at which a capillary is taken to have that decay rate. 1.3 mm/s is an adaptive-optics speed of red cells from another study (depth and flow file, row 33) that the thin-volume designer paired with Hwang's rate; the research file finds no published link from decay rate to mm/s |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 | P for AngioVue (about 5 ms), D for the others (A-scan rate and pattern) |

A vessel whose red cells move at 0.1 mm/s reads 0.54 of its saturated signal on A3 and 0.42 on P3; at 1 mm/s
1.00. The measuring judge's bench gave 0.56 and 0.43 to 0.45 for the thin volume, which takes the speed as
the network gives it. The conversion matters: in a capillary of 6 um the red cells are twice as fast as the
mean over the lumen. The response acts on slow vessels only: with red-cell speeds at the published level
(1.0 to 1.6 mm/s) it is saturated in nearly every capillary.

### 3.4 Beam and overlap law, cell by cell (export prototype's law, E3 chain)

For each volume and each cell that holds lumen:

    sigma  = hypot(`beam_fwhm_um`, defocus_um) / 2.3548 / f                  fine pixels
    s_fast = hypot(sigma, `scan_duty` x 4 / sqrt(12))                        along the fast axis of the volume
    o = G(cover[k] / 255),  m = G(moving[k] / 255),  l = G(cover[k] / 255 x looks[k] / 100)
                                                                             G: Gaussian, sigma across and s_fast
                                                                             along the fast axis, zero outside the grid
    s[k] = m / (B (1 - o) + o)                                               0 where o = 0

o is the share of the beam that lies over lumen in the cell, s the decorrelation signal of the cell relative
to free flow; with every flow weight 1 this is the law of Su 2016, s = o / (B (1 - o) + o). l / o is the
mean number of looks of the lumen that the beam covers in the cell (3.6 takes the quotient at the A-scan).
The travel of the beam during an A-scan is a box of `scan_duty` pitches, replaced by a Gaussian of the same
variance. **Nothing in this step depends on depth**: a lumen is not diluted by an axial gate, and there is
no reflectance of a layer. B = `overlap_b` of the preset.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `beam_fwhm_um` | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | P: Su 2016 (bench beam of an AngioVue); carried to the other devices, whose beams are not published (A) |
| `overlap_b` | 0.32 | 0.41 | 0.50 | 0.52 | 0.55 | 0.33 | A3: P, Su 2016 Table 2. A6, T6, P6: D, the function `overlap_b(p)` = 0.32 + 0.027 max(0, p - 11.5), not above 0.63, at the pitch of the preset (Su: 0.32, 0.47, 0.63 at steps of 11.5, 17.4, 23.0 um). T3, P3: E, start values from A4 (3.7); Su's table gives 0.32 for both |
| `scan_duty` | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | A (thin volume); the export prototype has 1.0; as run in E3, E6 and A1 to A7 |

{{V1 450 471}}
