
## 3. The chain

Twelve steps. Steps 1 to 3 are done once per scene, the rest per acquisition. Each step names the design it
comes from; "E3 chain" means that the step is as it ran in the experiments E3, E5 and E6
(`spec_work/scripts/e3_core_chain.py`, 220 lines), so what is written here has produced the numbers quoted
for it. Columns of the parameter tables: A3 `angiovue_3mm`, A6 `angiovue_6mm_hd`, T3 `triton_3mm`, T6
`triton_6mm`, P3 `plex_3mm`, P6 `plex_6mm`. Kind of a number: P published, D derived from published numbers,
F fitted on real pictures (section 4.3 says on which and how), E start value from an experiment of this
session, to be fitted, A assumed. **No 6 mm preset has run in this chain: every number in the columns A6, T6
and P6 is untested here**, whatever its kind.

| # | Step | From |
|---|---|---|
| 1 | grids and depth axis | thin volume (depth cells), export (fine grid) |
| 2 | occupancy of the cells | E3 chain; the idea of an exact lumen coverage on a fine grid is the export prototype's |
| 3 | flow weight of a segment | thin volume |
| 4 | beam and overlap law, cell by cell | export (the law), in the cells of the thin volume |
| 5 | scan plan: events of each volume | thin volume, with the export prototype's kinds of lines |
| 6 | sampling at the A-scans, B-scan by B-scan | export |
| 7 | speckle per cell, maximum over the cells of a slab | thin volume (per voxel), E3 chain |
| 8 | tails; lines and blinks of a volume; merging; smoothing | export |
| 9 | static noise; composition; removal of projections | export; zones and thickness new |
| 10 | bright lines of bulk motion | export |
| 11 | display and export | export, with gain per slab, ceiling, local background |
| 12 | the record | export |

### 3.1 Grids and depth axis

- Pitch p = 1000 x `field_mm` / `a_scans` (um). All presets are square (`b_scans` = `a_scans`); another
  shape raises. Column j of a picture has x = cx - field/2 + (j + 0.5) p, row i has y = cy + field/2 -
  (i + 0.5) p, with (cx, cy) the `centre` given to `build_scene` or else `meta["field"]["centre"]`.
- Fine grid: fine pixel f = p / 4; side N = 4 (`a_scans` + 16) fine pixels; the field begins at fine pixel 32
  in both axes. A-scan (i, j) has its centre on the corner shared by the fine rows 32 + 4 i + 1 and
  32 + 4 i + 2 and the fine columns 32 + 4 j + 1 and 32 + 4 j + 2; **the value of a fine map at an A-scan is
  the mean of those four fine pixels**. (The export prototype took the third fine pixel for the picture and
  the mean of four for the labels, which put the labels 1/8 pixel off; here both use the mean of four.)
- Volumes: volume 0 has its fast axis along x, its B-scans are the rows; volume 1, on the devices that merge
  two volumes, has its fast axis along y, its B-scans are the columns.
- Depth axis: cells of `DZ_UM` = 5 um; cell k covers the depths [5 k, 5 k + 5) um below the ILM of the layer
  model and has its centre at z_k = 5 k + 2.5; k may be negative. The scene holds the cells k_top to
  k_bottom - 1 with k_top = floor(min(least `ILM` - 10, least depth - radius) / 5) and k_bottom =
  ceil(max(greatest `OPL_ONL` + 20, deepest slab bottom, greatest depth + radius) / 5), over the segments and
  the A-scans of field and margin. So every lumen lies inside the axis and none is dropped (the thin volume
  keeps 45 um above and 205 um below the ILM and silently loses what lies deeper, 15 to 21 % of the deep bed
  of a disc field by the capillary specification; the export prototype loses segments below its deep slab).
  More than 200 cells raise (a table in the wrong unit). 5 um is a constant of the model, not a setting: the
  speckle of step 7 is calibrated for it.

### 3.2 Occupancy of the cells

Two arrays of uint8 per scene, `cover[k, r, c]` and `moving[k, r, c]`, on the fine grid: the share of the
fine pixel (r, c), times 255, that lies over lumen in cell k, and the same weighted by the flow of the vessel.

For every segment with end nodes a and b (plane positions A, B in fine pixels, depths z_a, z_b in um), drawn
radius r_um = 1000 x `radius` - `scatter_inset_um` (a segment with r_um <= 0.2 is not drawn and is counted)
and r = r_um / f, and for every fine pixel centre q in the bounding box of the segment grown by r + 1:

    t    = clip((q - A) . (B - A) / |B - A|^2, 0, 1)        (0 where A = B)
    d    = |q - A - t (B - A)|                              distance to the axis, fine pixels
    cov  = clip(r - d + 0.5, 0, 1)                          the edge is a ramp one fine pixel wide
    z    = z_a + t (z_b - z_a)                              depth of the axis under q, um
    h    = sqrt(max(r_um^2 - (d f)^2, 0))                   half height of the lumen under q, um
    cells floor((z - h) / 5) ... floor((z + h) / 5), both included:
        cover[k, q]  = max(cover[k, q],  round(255 cov))
        moving[k, q] = max(moving[k, q], round(255 cov w))  w: flow weight of the segment (3.3)

Vessels that overlap in a cell do not add: the larger value stands. A capillary of 6.5 um reaches two or
three cells, a vessel of 60 um twelve. This is plain numpy; no drawing library is used (the export
prototype's lumens depended on a correction of 0.31 and 0.40 drawing pixels measured on one Pillow).
Checked in E3 against the export prototype on the same network without speckle: capillary ridges 0.688
against 0.704 V, median 0.397 against 0.406 V, density 0.554 against 0.563, wide vessels 45.1 um in both.

`scatter_inset_um` (preset, default 0 on every device): the lumen is drawn as the network gives it, as both
prototypes do. With 0.9 um (the red-cell column) E3 gives, on one network, capillary ridges at 0.452 V, a
median of 0.206 V and a skeleton of 13.7 mm/mm2 in the superficial slab against 0.518, 0.270 and 20.9 with
the lumen (ROSE-1: 0.556, 0.235, 13.8). The evidence does not decide which column scatters; the simpler
reading, the lumen, is the default, and the choice is question 3 to the owner.

### 3.3 Flow weight of a segment (thin volume)

    v_red = speed x (r / max(r - c, 0.0005))^2      r = radius (mm), c = meta["flow"]["cell_free_layer_um"] / 1000
    w     = 1 - exp(-`flow_alpha_per_ms` x `interscan_ms` x v_red / `flow_v_ref`)

`speed` is the network's mean over the lumen (mm/s), v_red the speed of the red-cell column by the rule of
the capillary specification. A segment whose speed is NaN has w = 1 and is counted in `scene.counts`; a
speed of exactly 0 gives w = 0, no signal, and the label `no_flow` (section 6). `flow_alpha_per_ms` = 0
switches the response off (w = 1 everywhere).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `flow_alpha_per_ms` | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | D: Hwang 2023, saturation of the signal at 1.3 mm/s, as the thin volume uses it; no published link from decay rate to mm/s (research file) |
| `flow_v_ref` (mm/s) | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | P: Hwang 2023 |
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
    o = G(cover[k] / 255),  m = G(moving[k] / 255)                           G: Gaussian, sigma across and s_fast
                                                                             along the fast axis, zero outside the grid
    s[k] = m / (B (1 - o) + o)                                               0 where o = 0

o is the share of the beam that lies over lumen in the cell, s the decorrelation signal of the cell relative
to free flow; with every flow weight 1 this is the law of Su 2016, s = o / (B (1 - o) + o). The travel of the
beam during an A-scan is a box of `scan_duty` pitches, replaced by a Gaussian of the same variance.
**Nothing in this step depends on depth**: a lumen is not diluted by an axial gate, and there is no
reflectance of a layer. B = `overlap_b(p)` = 0.32 + 0.027 max(0, p - 11.5), not above 0.63.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `beam_fwhm_um` | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | P: Su 2016 (bench beam of an AngioVue); carried to the other devices, whose beams are not published (A) |
| B from the pitch | 0.32 | 0.41 | 0.32 | 0.52 | 0.32 | 0.33 | P: Su 2016 Table 2 (0.32, 0.47, 0.63 at steps of 11.5, 17.4, 23.0 um), straight line between; at 6 mm untested |
| `scan_duty` | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | A (thin volume); the export prototype has 1.0; as run in E3 and E6 |

Why here and with these constants (the question the task put). The two prototypes have one family of laws
and differ in what a capillary is diluted by. Bench and real brightness cannot both hold with a gate:

- Bench, E1, on the thin volume's code with Su's B and beam: Mo's widening weighted to Mo's lumens is +5.0 to
  +5.5 um for gates of 10 to 5 um (published +5.7, two standard errors 0.4); Su's ratios for channels of 8,
  12, 24, 32 um are 0.71, 0.79, 0.90, 0.93 (published 0.768, 0.837, 0.934, 0.945). The bench does not choose
  the gate. The brightness of a lone capillary does: 6.5 um reads 0.34 of the plateau behind a gate of 10 um,
  0.44 at 6.5 um, 0.49 at 5 um, and real ridges need about 0.45. So the gate would have to be as short as the
  lumen, which is the law without a gate; on cells of 5 um a gate of 6.5 um cannot even be represented (its
  weights give 0.80 or 0.53 of the signal depending on where the lumen lies in its cell).
- The law without a gate on phantoms, measured by the measuring judge on the export prototype: Mo +6.2 to
  +6.6 um with a slope of -0.15 to -0.17 um per um of lumen; Su 0.709, 0.809, 0.917, 0.948 before the
  smoothing of the export and 0.614, 0.721, 0.875, 0.924 after it.
- In a rendered eye, E4, read as Mo read (the judge's `insitu`): this chain +6.0 um in the superficial slab
  (slope -0.36; apparent width 20.0 um, SD 5.6, smallest 11.0; Mo: 19.9, 5.9, 11) and +7.8 um in Mo's slab of
  both complexes; the thin volume +5.1 and +5.4, the export prototype +8.8 and +11.3, this chain without
  speckle +8.6 and +12.5.
- Real brightness: steps 4 and 7 together, E3 and E6 (tables in 3.7).

Not met by this step, as by neither prototype: Su's fall of the plateau with the sampling step (0.892 and
0.838 at 17.4 and 23.0 um; all variants 0.93 to 0.99); Mo's independence of the widening from the lumen;
Su's thin channels 4 to 8 % low after smoothing.

### 3.5 Scan plan (thin volume's events, export prototype's kinds)

For each volume, from its own stream, with L its number of B-scans and M the `motion` setting of the
acquisition (1 at nominal):

    n ~ Poisson(`event_rate` x M)
    for each event, always in this order:
        line   = uniform integer in [2, L - 2)
        u      = uniform(0, 1): bright if u < `bright_share`, dark if u < `bright_share` + `dark_share`, else neither
        s      = uniform(`bright_strength`);  g = uniform(`dark_gain`)
        width  = 2 with probability 1/6, else 1                      lines that the bright or dark line covers
        step   = (uniform(-1, 1), uniform(-1, 1)) x `offset_um` x M   displacement of the eye, um
        hold   = uniform integer in [`hold_lines`[0], `hold_lines`[1]]
        offset[line : line + hold] += step;  bright[line : line + width] = max(.., s);  gain[line : line + width] *= g
    raise[l] = Exponential(`raise_mean`) with probability `raise_share` x min(M, 1 / `raise_share`), else 0, for every line l
    blinks (acquisition setting `blinks`, volume 0 only): each a band of uniform integer [`blink_lines`] lines
        from a uniform start in [0, L - 4)

Every variate of an event is drawn whether it is used or not. Offsets are rounded to whole fine pixels and
limited to 24 fine pixels per axis. An event is what tracking and re-scanning leave behind: a displacement
that lasts a few B-scans and, in some, a B-scan whose repeats were decorrelated by the movement (bright) or
that lost signal (dark). A held offset leaves a break at its start and one at its end.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `event_rate` (per volume) | 0.35 | 0.45 | 1.0 | 1.4 | 0.6 | 0.55 | E, untested: set from the real rates below |
| `bright_share` | 0.3 | 0.5 | 0.7 | 0.8 | 0 | 0 | E, untested |
| `dark_share` | 0 | 0.05 | 0.15 | 0.25 | 0 | 0 | E, untested |
| `bright_strength` | 0.3 to 0.9 | 0.3 to 0.9 | 0.15 to 1.0 | 0.15 to 0.85 | - | - | F by the export designer (OCTAGON) for Triton; A for AngioVue |
| `dark_gain` | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | - | - | A (the export prototype's band gain) |
| `offset_um` | 30 | 30 | 12 | 12 | 30 | 30 | A (thin volume 30; export 12 for Triton); a break is found by the detector from 2 pixels on |
| `hold_lines` | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | A (thin volume) |
| `raise_share`, `raise_mean` | 0, 0 | 0, 0 | 0.3, 0.02 | 0.8, 0.02 | 0, 0 | 0, 0 | F by the export designer (0.03; his rows vary twice too much, 0.021 against 0.010 of the variance, hence 0.02) |
| `blink_lines` | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | A (export) |

Targets of the fit (measuring judge's detector, events per picture, real): AngioVue 3 mm rows 0.31 (bright
0.08, breaks 0.23), columns 0.33 (0.15, 0.18); AngioVue HD 6 mm rows 0.34 (0.17, dark 0.05, breaks 0.12),
columns 0.51 (0.30, 0.21); Triton 3 mm rows 0.97 (bright 0.78, dark 0.17, breaks 0.17), columns 0.06; Triton
6 mm rows 1.31 (1.19, 0.42, 0.06); PLEX Elite 3 mm rows 0.58, 6 mm rows 0.54, breaks only (no bright line in
204 pictures). Neither prototype has the mix of kinds on all devices; the thin volume draws bright lines
where AngioVue shows breaks, the export prototype has too many events on Triton and too few on PLEX Elite.

Left out on purpose: events that begin inside a B-scan (lines of part of the width). The panel named
full-width hairlines as a fault, but the detector counts whole rows on real pictures too and nothing
measures how many real lines are partial. The simpler rule stands; see risk R9.

### 3.6 Sampling (export)

The A-scan (i, j) of a volume takes each cell's s[k] at its place shifted by the offset of its B-scan (row i
in volume 0, column j in volume 1), by the rule of 3.1. This gives S_v[k, i, j], the noise-free signal of
every cell in the geometry that the volume acquired. Reference algorithm: compute s[k] on the whole fine
grid, then sample. An implementation may keep the sampled cells of the undisplaced scan per fast axis and
beam width and compute s[k] again only in the bands of fine rows or columns that displaced B-scans need; a
test requires the same arrays.

### 3.7 Speckle and projection (thin volume's place for the speckle; E3 chain)

For each volume v, cell k and A-scan:

    xi_v[k] = exp(sd z - sd^2 / 2),  sd^2 = ln(1 + c^2),  c = `speckle_cv` x speckle setting
    z: standard normal, independent between cells and between volumes; along the fast axis an AR(1) series
       z_n = rho z_(n-1) + sqrt(1 - rho^2) e_n, z_0 = e_0, rho = `speckle_corr`; independent along the slow axis
    F_v,S = max over the cells k of slab S at the A-scan of S_v[k] xi_v[k]          flow of the slab
    C_v,S = max over the same cells of S_v[k]                                       the same without speckle

A cell belongs to slab S at an A-scan if top_S <= z_k < bottom_S there (3.9 gives the bounds). A slab whose
top is defined from the ILM begins at the inner surface `z_ilm` of the layer file, which bulges over a
vessel that rises above the layer model (the capillary specification, 3.4 rules 5 and 6), and takes every
cell above that surface too, so that no lumen can lie above every slab. Where a slab has no cell, F and C
are 0.
If `speckle_depth_um` > 0, z is first smoothed along depth with a Gaussian of that FWHM, computed from the
normals of the absolute cell numbers and divided by the root of the sum of the squared weights; the default
is 0 on every device.

The speckle stands for the fluctuation of the decorrelation estimate of one resolution cell (few repeats,
few red cells). Because the projection takes the largest cell, a vessel that fills many cells reads above
its mean and a capillary, which fills two or three, does not. That, not the law of 3.4, sets a capillary
against a wide vessel. **Plateau gain**: the expected largest of 8 independent values of xi,

    plateau_gain(preset) = mean over m = 0 ... 200000 of exp(sd Phi^-1(u_m^(1/8)) - sd^2 / 2),  u_m = (m + 0.5) / 200001

(1.000, 1.427, 1.479, 1.741, 2.005 for `speckle_cv` 0, 0.27, 0.30, 0.45, 0.60). It is the unit "V" in which
the preset gives noise, black and white: a wide vessel reads about one V after projection (E3 at 0.45: 1.71
against 1.741). It is computed from the preset, not from the acquisition's speckle setting.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `speckle_cv` | 0.45 | 0.45 | 0.45 | 0.45 | 0.45 | 0.45 | E: E3 (A3), E6 (T3, P3); F in work package 7 on beading and grain |
| `speckle_corr` | 0.15 | 0.15 | 0.15 | 0.15 | 0.5 | 0.1 | F by the export designer on the grain of wide vessels along rows; in this chain untested beyond 0.15 |
| `speckle_depth_um` | 0 | 0 | 0 | 0 | 0 | 0 | E: see below |

Evidence, superficial slab, real against this chain on the designs' networks mesh / units / growth. A3 is E3
with the flow response off and a plain exponential noise; T3 and P3 are E6 with the flow response on, the
slab rules of D16 and the display of 3.11. One eye of each design, two noise seeds:

| Quantity | A3 real (ROSE-1) | A3 chain | T3 real (OCTAGON) | T3 chain | P3 real (AROMA) | P3 chain |
|---|---|---|---|---|---|---|
| capillary ridges / V | 0.556 | 0.518 / 0.524 / 0.519 | 0.513 | 0.525 / 0.551 / 0.531 | 0.514 | 0.503 / 0.552 / 0.528 |
| dimmest tenth of the ridges | 0.407 | 0.413 / 0.390 / 0.421 | 0.390 | 0.388 / 0.376 / 0.370 | 0.385 | 0.350 / 0.362 / 0.342 |
| beading, CV along a ridge | 0.177 | 0.161 / 0.159 / 0.155 | 0.159 | 0.170 / 0.163 / 0.166 | 0.171 | 0.187 / 0.184 / 0.188 |
| grain of wide vessels, CV | 0.098 | 0.105 / 0.112 / 0.106 | 0.062 | 0.058 / 0.045 / 0.057 | 0.076 | 0.141 / 0.135 / 0.143 |
| median grey / V | 0.235 | 0.270 / 0.239 / 0.246 | 0.262 | 0.233 / 0.233 / 0.210 | 0.205 | 0.223 / 0.240 / 0.221 |
| density, fixed rule | 0.314 | 0.403 / 0.375 / 0.398 | 0.335 | 0.368 / 0.374 / 0.357 | 0.283 | 0.308 / 0.344 / 0.328 |
| skeleton, mm/mm2 | 13.8 | 20.9 / 17.8 / 20.6 | 15.7 | 17.6 / 16.6 / 16.3 | 12.0 | 13.3 / 14.6 / 14.0 |
| wide vessels at half height, um | 42.2 | 43.1 / 41.8 / 42.3 | 42.5 | 43.1 / 44.2 / 43.9 | 44.0 | 42.0 / 41.7 / 42.6 |
| ridge at half height, um | 20.9 | 19.3 / 20.4 / 19.7 | 20.0 | 19.5 / 20.4 / 19.9 | 22.4 | 21.5 / 22.6 / 21.9 |

For comparison, A3: the thin volume has ridges at 0.450 V, grain 0.144, median 0.144 V, skeleton 8.1; the
export prototype 0.702, 0.097, 0.389, 25.1; this chain without speckle 0.68 to 0.69, 0, 0.36 to 0.40, 24 to
27. A3 with the flow response on: ridges 0.484 / 0.507 / 0.501, median 0.214 / 0.211 / 0.195, density 0.337 /
0.348 / 0.339, skeleton 16.7 / 16.2 / 16.3.

What these runs do not show. (i) The flow response was fed the designs' own speeds, which are four to seven
times below the published ones (measuring judge). With published speeds the response saturates and a slab
is as full as without it: skeleton 17.8 to 20.9 mm/mm2 on A3 (ROSE-1 13.8, the Edinburgh regions 22.3) and
22.5 on T3 (15.7). (ii) Speckle correlated over 18 um of depth fits ridges and beading of A3 better (0.557 to
0.561 V, 0.177 to 0.182) and the grain of wide vessels worse (0.134 to 0.146); independent cells are the
simpler choice and are kept. (iii) Two forms of an extra beading of capillaries were tried in E5 and
rejected: more speckle variance on capillary cells raises their brightness by 0.10 V, random gaps do not
change the beading. (iv) P3's wide vessels are too grainy at 0.45 (four repeats); its `speckle_cv` has to
come down and its beading (0.19 against 0.17) leaves room for it.

### 3.8 Tails, lines of a volume, merging, smoothing (export)

For a slab whose top is not defined from the ILM, per volume:

    A_v,S = max over the cells above top_S at the A-scan of S_v[k]             noise-free signal above the slab
    T_v,S = `tail_weight` x tails setting x plateau_gain x A_v,S x eta_v,S

eta is a field of the same law as xi (log-normal, mean 1, `speckle_cv`, AR(1) along the fast axis), one per
slab and volume. `tail_weight` is the brightness of the copy of a saturated wide vessel as a share of the
vessel's own plateau. No shadow is drawn under a vessel: both prototypes assume one (0.3 in the export
prototype) and no measurement constrains it.

Then, per volume: F and T of a line are multiplied by the gain of its dark line, and are 0 in a blink band.
Volumes are merged by their mean (F_S, T_S, C_S). Each merged map is smoothed with a Gaussian of
`smooth_px` pixels (edges repeated). `smooth_px` stands for all blur beyond the bench beam: the optics of a
living eye, registration and merging, the interpolation of the export.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `tail_weight` | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | F by the export designer on the Edmond controls (80 pairs without removal; quartiles 0.52 to 0.66), carried to the other devices; in this chain untested |
| `smooth_px` | 0.5 | 0.5 | 0.55 | 0.55 | 0.58 | 0.42 | F by the export designer on the edge of wide vessels and the width of ridges; as run in E3 and E6 at 3 mm |

Evidence for the export prototype's tail (measuring judge, deep slab without removal, Edmond): copy of wide
vessels 0.29 of their contrast and correlation with the superficial slab 0.35 against 0.48 and 0.32 real;
the thin volume 0.66 and 0.62. The copy is weak but within 1.4 SD, the correlation right. The grain of the
tail is new (the panel found the trunks in deep slabs smooth and grey, on 12 export tiles and 4 thin-volume
tiles of 24): untested.

### 3.9 Slabs, static noise, composition, removal

**Slabs** (D16). Bounds on the A-scan grid from `surfaces.slab_bounds`: top = surface + offset, bottom =
surface + offset, bottom raised to the top where it would lie above it. Offsets are um, positive downward;
`ILM` is `z_ilm`.

| Preset | Slab | Top | Bottom | Removal | Display gain | Source |
|---|---|---|---|---|---|---|
| A3, A6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | Lavia 2019, default of the AngioVue software |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes (A6: no) | 1.25 | the same; gain: measuring judge, 39 ROSE-1 scans |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | both complexes; gain: the same measurement |
| T3, T6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | AngioVue's cut (D16). Published and not used: ILM + 2.6 to IPL_INL + 15.6 |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes | 1.25 | published and not used: IPL_INL + 15.6 to + 70.2; gain: E6 |
| P3, P6 | `superficial` | ILM | ZEISS_IPL | no | 1.0 | Zeiss rule (AROMA record) |
| | `deep` | ZEISS_IPL | ZEISS_OPL | yes | 1.0 | the same; gain: E6 |
| | `retina` | ILM | RPE | no | 1.0 | whole retina; untested |

A6 has `removal` off for `deep` because the only real pictures of that device and slab (Edmond) were
exported without it; `preset("angiovue_6mm_hd", ...)` with the rule replaced gives the other. Optional slabs
that any preset may be given by replacing `slabs`: `intermediate` (IPL_INL - 9 to INL_OPL + 6) and
`deep_plexus` (INL_OPL + 6 to OPL_ONL + 9), Lavia's custom split.

Evidence for the rules, deep slab, real against E6 (mesh / units / growth): T3 ridges 0.624 against 0.632 /
0.667 / 0.651 V, median 0.287 against 0.228 / 0.292 / 0.234, density 0.401 against 0.386 / 0.454 / 0.392,
skeleton 20.7 against 22.1 / 22.9 / 20.7 mm/mm2, 99th percentile 215 against 232 / 240 / 237. P3 ridges 0.382
against 0.395 / 0.414 / 0.413, density 0.068 against 0.068 / 0.106 / 0.090, skeleton 2.9 against 4.3 / 5.7 /
5.3, 99th percentile 125 against 124 / 138 / 132. A3 (E3, on the superficial scale): ridges 0.50 to 0.53,
median 0.20 to 0.25, 99th percentile 142 to 153 against 0.53, 0.22 and 162 for the real export divided by
1.25. With the published Triton offsets: density 0.196, skeleton 12.4, median 0.067 at a gain of 1.65.

**Static noise** (export prototype's law and numbers; the zones are new, untested). Each preset has two
zones, `noise[0]` with the bounds of its superficial slab and `noise[1]` with those of its deep slab. For a
zone Z, once per acquisition, on the A-scan grid:

    z   = standard normal field, Gaussian-filtered with (`corr_slow_px` along rows, `corr_fast_px` along
          columns), wrapped at the edges, divided by its standard deviation
    u_Z = clip(Phi(z), 1e-9, 1 - 1e-9)
    K_Z = `cells_min` + `cells_per_um` x thickness of Z at the A-scan (um)

A slab S takes from every zone Z, with psi = 1 where S contains Z at the A-scan (also where Z has no
thickness there) and else the share of Z's thickness that lies in S:

    x     = Q(u_Z^(1 / (psi K_Z)))              Q: quantile of the family; nothing where psi K_Z = 0
            laplace: -ln(2 (1 - u)) for u >= 0.5, ln(2 u) below;  normal: Phi^-1(u)
    N_S,Z = max(0, (`offset` + `scale` x) x plateau_gain x g x background setting)
    N_S   = largest N_S,Z over the zones;  0 in a blink band
    g     = max(0, 1 + 2.164 Lr)                Lr: log10 of the reflectance at the A-scan (section 5.2)

x is distributed as the largest of psi K independent values of the family: the projection over psi K
resolution cells of static tissue. Because a zone has one field, the slab of both complexes shows the noise
of the two single slabs where each is the larger, and a slab that holds part of a zone shows a weaker
version of the same field. g is the law of Gao 2016 for the mean (Da = 5.60e-5 S - 0.0391, S = 800 log10 R +
const; 0.0207 at the mean S of 1067).

| Zone | Field | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
| inner | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0381, 0 | 0.0422, 0 | 0.062, 0 | 0.0602, 0 | 0.0549, 0.1333 | 0.124, 0.2878 |
| | `cells_min` | 1.91 | 1.19 | 0.68 | 1.14 | 1 | 1 |
| | `cells_per_um` | 0.046 | 0.053 | 0.058 | 0.054 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.6, 0.6 | 0.75, 0.75 | 0.55, 0.55 | 0.55, 0.55 | 0.85, 0.6 | 0.4, 0.3 |
| outer | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0586, 0 | 0.0571, 0 | 0.0366, 0 | 0.0376, 0 | 0.0413, 0.0776 | 0.0902, 0.2016 |
| | `cells_min` | 5.94 | 4.32 | 14 | 14 | 1 | 1 |
| | `cells_per_um` | 0.036 | 0.038 | 0 | 0 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.55, 0.55 | 0.7, 0.7 | 0.55, 0.55 | 0.55, 0.55 | 0.7, 0.5 | 0.4, 0.3 |

All F by the export designer, per slab of his prototype, on the avascular zone of real pictures (mean, SD,
share of black pixels and its fall towards the edge of the zone, skewness, two autocorrelations): A3 on
ROSE-1 and UT-FSOCTA, A6 on the Edmond controls, T on OCTAGON, P on AROMA; P3 from his variant with an
unsharp mask, which is the one that has a local background as this chain has. `cells_per_um` is D: his cells
in tissue less his cells in the pit, over the nominal thickness of the zone outside the pit (102 um inner,
88 um outer). His prototype met the zone on A3 (share of black pixels 0.32 against 0.40 real, mean and SD
over V 0.037 and 0.045 against 0.024 and 0.033) where the thin volume's zone is black (0.83). **In this chain
none of these numbers has run**: E3 and E6 used a plain exponential noise, whose zone is far from real (SD
0.003 V, no black pixel). They are start values for work package 6, and P3's have to be fitted again in any
case, because the local background of 3.11 acts on them.

**Composition and removal** (export prototype's "resolved" rule), with rho = `removal_residue`:

    slab from the ILM:               L_S = max(F_S, N_S)
    slab below, removal off:         L_S = max(F_S, T_S, N_S)
    slab below, removal on:          kept = F_S where F_S > rho T_S, else 0
                                     L_S  = max(kept, rho T_S, N_S);  raw_S = max(F_S, T_S, N_S)

In situ flow survives where it stands out from the tail above it, and the tail is left at a share rho.
`shot.raw[S]` is the display of raw_S. Masks for the labels: `replica` = T_S > max(F_S, N_S) and T_S > 0;
`replica_left` = rho T_S > max(kept, N_S) and T_S > 0; `removed_flow` = F_S > N_S and kept = 0 and F_S >
0.2 plateau_gain.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `removal_residue` | 0.55 | 0.55 | 0.48 | 0.48 | 0.26 | 0.26 | F by the export designer on the grey level over wide superficial vessels in the deep slab; in this chain untested |

Evidence (measuring judge, copy of wide superficial vessels in the deep slab with removal): real -0.05,
-0.01, -0.02 on A3, T3, P3; export prototype 0.02, 0.05, -0.04; thin volume 0.01, 0.12, 0.01. At 6 mm the
export prototype leaves a dark trace on P6 (-0.21 against +0.09) and the thin volume a bright copy on T6
(0.25 against -0.05): the residue has to be fitted per preset.

### 3.10 Bright lines of bulk motion (export)

    rise  = mean over the volumes of clip((bright + raise of the B-scan) x texture_v, 0, 1)
            texture_v: log-normal, mean 1, CV 0.35, independent per A-scan
    tau_S = min(1, thickness of slab S at the A-scan / 50 um)
    L_S  <- L_S + rise x tau_S x (plateau_gain - L_S)    where L_S < plateau_gain, outside blink bands

Movement of the eye between the repeats of a B-scan decorrelates static tissue: every value below that of
free flow rises towards it by the share that the event drew. A line of one of two merged volumes shows at
half strength. The rise fades where the slab is thin (the pit). Applied after smoothing, so a line is one
pixel sharp. 50 um and the CV of the texture are assumed (the export prototype used a fixed profile of the
pit and a gamma law of the same CV).

### 3.11 Display and export (export prototype's chain; gain per slab, ceiling and local background added)

With d = L_S / plateau_gain (the picture in units of V), in this order:

    d <- d x slab gain x display_gain setting
    d <- max(d - `row_offset_removal` x processing x (m_i - trend_i), 0)     m_i: mean of row i; trend: m smoothed
                                                                             with a Gaussian of 15 rows
    d <- max(d - a x processing x G(d, sigma_um / p), 0)                     (a, sigma_um) = `local_background`
    v  = clip((d - b) / (`white` - b), 0, 1)^`gamma`                          b = `black` + black_shift setting
    v  = round(v (`levels` - 1)) / (`levels` - 1)                            if `levels` < 256
    grey = round(`ceiling` x v), uint8
    resize to `export_pixels` (bicubic) if it differs from `a_scans`; JPEG at `jpeg_quality` and back if set

`shot.linear[S]` is d after the first line. `white` is the level that is shown at the top grey level
`ceiling`; everything above it is flat.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `white` | 1.30 | 1.36 | 0.89 | 0.93 | 1.08 | 1.55 | E for A3, T3, P3 (99th percentile of the superficial slab at the real 209, ceiling reached by the 96th percentile, 99th percentile at 215); the others F by the export designer in his chain, T6 scaled by T3's ratio |
| `black` | 0 | 0 | 0 | 0 | 0 | 0.045 | F by the export designer (P6); P3: 0 with the local background |
| `gamma` | 1 | 1 | 1 | 1 | 1 | 1 | A: a straight display; nothing in the pictures settles a bend (measuring judge, limits) |
| `levels` | 84 | 84 | 256 | 256 | 256 | 256 | F: grey levels used by ROSE-1 and Edmond pictures (export designer) |
| `ceiling` | 255 | 255 | 240 | 240 | 255 | 255 | F: E5, plateau and 99th percentile of 36 OCTAGON pictures at 239 (238 to 241) |
| `jpeg_quality` | - | - | 75 | 75 | - | - | F: read from OCTAGON's files (export designer) |
| `local_background` | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0.35, 60 | 0, 0 | E: E6 (P3). The thin volume has 0.6 and 0.3 with 60 um; real P6 pictures have 3.5 % black pixels against 20 % at 3 mm, so P6 starts without |
| `row_offset_removal` | 0 | 0 | 0 | 0 | 0.65 | 0.9 | F by the export designer on the share of the variance in whole rows (AROMA: 0.0003 and 0.0000) |
| `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 | the real pictures of each set have the acquisition grid |

Evidence: gain of the deep slab, measuring judge (39 ROSE-1 scans): where the deep slab is the brighter, the
combined picture shows grey 50, 90, 130, 170 as 39, 71, 105, 142; where the superficial is, as 51, 93, 139,
183. E6 for Triton and PLEX Elite as quoted in 3.9. Ceiling, Triton with AngioVue's cut and a speckle of 0.45:
without it (E5) beading 0.164 and grain of wide vessels 0.114, with it (E6) 0.163 to 0.170 and 0.045 to 0.058;
real 0.159 and 0.062. Local background, E6, P3: share of black pixels 0.000 without, 0.21 with 0.35 (real
0.20), 0.36 with 0.6; gap beside a ridge 0.120, 0.07 to 0.10, 0.036 V (real 0.073); the first and the last of
the three with B 0.60.

Dropped from the designs: the thin volume's row noise for PLEX Elite (its rows carry 0.016 and 0.050 of the
variance against 0.0003 and 0.0004 real, and its detector finds 0.5 line events per picture without any
motion); the export prototype's `tissue` terms of the PLEX background (they "only reproduce the observation"
that gaps are darker than the pit, which the local background does); a display white per picture.

### 3.12 The record of a shot

`shot.record` holds: the name of the preset and the fields that were replaced; the seed; the settings of the
acquisition; `plateau_gain`; per volume the fast axis, the list of events (line, kind, strength or gain,
width, step in um, hold), the displacement of every B-scan in fine pixels and in um, the blink bands; the
reflectance map Lr and its parts; the maps `rise` (bright lines), `line_gain` (dark lines), `blink`,
`displacement_um` (largest over the volumes), `doubling_um` (two volumes: distance between the places the two
volumes took for an A-scan), `replica`, `replica_left`, `removed_flow` per slab; and counts: the lumen area
fraction of each slab, the share of the lumen that lies in none of the slabs asked for, segments without a
speed, segments with speed 0.

### 3.13 Not modelled

Axial shape of the signal and any volume export (the cells exist; a volume would need an axial point-spread
function and layer reflectances, both unmeasured); shadows under vessels; loss of capillaries with signal
strength (neither prototype has the published fall of density of 0.4 to 0.5 % per unit of the signal
strength index); the device's own registration of two volumes (the merge is a mean); segmentation errors of
the slab surfaces; doubled vessels; the slab icon that the AngioVue export stamps into ROSE-1 pictures
(rows 273 to 296, columns 7 to 21: the harness masks it out).

### 3.14 Cost

E3 and E6, unoptimised numpy, one core: occupancy of a 3 mm field with 87,000 segments about 9 s (a loop over
segments); an acquisition with two volumes 5 s; peak memory 0.33 to 0.51 GB. Expected at 6 mm from the sizes
(371,000 segments, 1,664 or 2,064 fine pixels a side, 60 cells): occupancy 40 s, acquisition 15 to 25 s, 0.9
to 1.3 GB: untested. The limit of 2 GB per process holds if the cells are kept as uint8 and only one cell's
fine signal is alive at a time.
