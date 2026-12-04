### 3.5 Scan plan (thin volume's events, export prototype's kinds; strips new)

For each volume, from its own stream (`plan`), with L its number of B-scans and M the `motion` setting of the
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

For the merged picture, from the stream `strips`, for the rows (axis 0) and for the columns (axis 1):

    n ~ Poisson(`strip_rate`[axis] x M)
    for each strip: line, step and hold as above (no line, no gain)
        strip[axis][line : line + hold] += step

Every variate of an event is drawn whether it is used or not. The A-scan (i, j) of volume v reads its
cells at the place shifted by the offset of its B-scan in that volume plus strip[0][i] plus strip[1][j];
the sum is rounded to whole fine pixels and limited to 24 fine pixels per axis.

An **event** is what tracking and re-scanning leave behind in one volume: a displacement that lasts a few
B-scans and, in some, a B-scan whose repeats were decorrelated by the movement (bright) or that lost signal
(dark). On a device with one volume its held offset leaves a break at its start and one at its end. On a
device that merges two volumes by their mean it does not: the displaced lines of one volume lie as a
ghost at half weight over the undisplaced lines of the other. A **strip** is a run of lines of the merged
picture that is displaced in both volumes alike, which is what a failed registration of the two volumes
leaves; it has a break at each end and no doubling. On a device with one volume a strip along rows would
be an event without a line, so there `strip_rate` is (0, 0).

Why strips (the attack's fault 13, X6, and A6 of this session; the measuring judge's detector on nominal
pictures of `mesh_2001_3`): with the events of version 1 alone A3 had 0.03 and 0.01 breaks per picture
along rows and columns where real pictures have 0.20 and 0.23 (training folder; all 39 scans: 0.23 and
0.18); of the 222 ends of 111 planted held offsets the detector found 8, and reaching the real rate would
have taken four to five doublings of the vessels in every picture. With strips at rates of 0.4 and 0.3
per picture the detector finds 0.44 and 0.315 breaks per picture: 69 % of the ends of strips of 2 pixels
or more and 35 % of the smaller ones (one volume, P3: 38 % of the ends from 2 pixels on). The bright
lines are untouched (0.085 and 0.095 per picture; real 0.10 and 0.07).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `event_rate` (per volume) | 0.35 | 0.45 | 1.0 | 1.4 | 0.95 | 0.9 | E: A3 as run in X6 and A6 (bright lines 0.085 and 0.095 per picture, real 0.10 and 0.07); P3 and P6 from X6 (0.6 gave 0.365 breaks per picture against the real 0.58 and 0.54); T3, T6, A6 as version 1, not met (below) |
| `strip_rate` (rows, columns per picture) | 0.18, 0.22 | 0.11, 0.20 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | E: A3 from A6 (the rates run, 0.4 and 0.3, scaled by the real break rates of the training folder over the 0.44 and 0.315 found); A6 the same scale on its real 0.12 and 0.21, not run |
| `bright_share` | 0.3 | 0.5 | 0.7 | 0.8 | 0 | 0 | E, as run in X6 at 3 mm |
| `dark_share` | 0 | 0.05 | 0.15 | 0.25 | 0 | 0 | E, as run in X6 at 3 mm |
| `bright_strength` | 0.3 to 0.9 | 0.3 to 0.9 | 0.15 to 1.0 | 0.15 to 0.85 | - | - | F by the export designer (OCTAGON) for Triton; A for AngioVue |
| `dark_gain` | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | - | - | A (the export prototype's band gain) |
| `offset_um` | 30 | 30 | 12 | 12 | 30 | 30 | A (thin volume 30; export 12 for Triton); a break is found by the detector from 2 pixels on |
| `hold_lines` | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | A (thin volume) |
| `raise_share`, `raise_mean` | 0, 0 | 0, 0 | 0.3, 0.02 | 0.8, 0.02 | 0, 0 | 0, 0 | F by the export designer (0.03; his rows vary twice too much, 0.021 against 0.010 of the variance, hence 0.02); not met (below) |
| `blink_lines` | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | A (export) |

Where a share is 0 its range is not read; the preset then holds the values of A3.

Targets of the fit (measuring judge's detector, events per picture, mean over the real pictures; A3 on the
training folder of ROSE-1):

{{GEN events}}

**Not met on Triton**, and the reason the fit has an order (4.3, step 7): in X6 the T3 start values gave
1.40 bright lines per picture against the real 0.78, of which only 0.66 were events of the plan; the other
0.74 were rows of the small raises, which the detector counts as bright lines too. One count has two
sources, so the raises are fitted first, with events off, and the events on what the detector finds beyond
them. Dark lines 0.29 (real 0.17), breaks 0.19 (0.17). The T3 and T6 numbers of the table are version 1's
and are known to give too many bright lines.

Left out on purpose: events that begin inside a B-scan (lines of part of the width). The panel named
full-width hairlines as a fault, but the detector counts whole rows on real pictures too and nothing
measures how many real lines are partial. The simpler rule stands; see risk R9.

### 3.6 Sampling (export)

The A-scan (i, j) of a volume takes the three maps of each cell, s[k], o[k] and l[k] of 3.4, at its place
shifted as 3.5 says, by the rule of 3.1 (the mean of four fine pixels). This gives, in the geometry that
the volume acquired, the noise-free signal S_v[k, i, j], the lumen share O_v[k, i, j] and the looks
Phi_v[k, i, j] = (sampled l) / (sampled o) where the sampled o is above 10^-6, else 0. Reference
algorithm: compute the three maps on the whole fine grid, then sample. An implementation may keep the
sampled cells of the undisplaced scan per fast axis and beam width (1.2) and compute the maps again only in
the bands of fine rows or columns that displaced lines need; a test requires the same arrays.

### 3.7 The looks an A-scan sees, speckle, projection (thin volume's place for the speckle; final chain)

For each volume v and A-scan, from the top cell down (k rising):

    b[k]     = O_v[k] x Phi_v[k]                              looks of blood in cell k under the beam
    above[k] = sum of b over the cells above k
    n[k]     = Phi_v[k] x clip((`looks_max` - above[k]) / b[k], 0, 1)     where b[k] > 0, else 0

    xi_v[k]  = exp(sd q - sd^2 / 2),   q = N^-1(N(z)^(1 / n[k])),   sd^2 = ln(1 + c^2),   c = `speckle_cv` x speckle setting
               N: the standard normal distribution function; q = z where n[k] = 1; no value where n[k] = 0;
               in float64, with N(z)^(1 / n) kept inside (0, 1 - 10^-16]
    z: standard normal, independent between cells and between volumes; along the fast axis an AR(1) series
       z_m = rho z_(m-1) + sqrt(1 - rho^2) e_m, z_0 = e_0, rho = `speckle_corr`; independent along the slow axis
    F_v,S = max over the cells k of slab S with n[k] > 0 of S_v[k] xi_v[k]           flow of the slab
    C_v,S = max over the same cells of S_v[k]                                        the same without speckle
    N_v,S = min(`looks_max`, sum over the same cells of n[k])                        looks seen in the slab (for 6.4)

A cell belongs to slab S at an A-scan if top_S <= z_k < bottom_S there (3.9 gives the bounds). A slab whose
top is defined from the ILM begins at the inner surface `z_ilm` of the layer file, which bulges over a
vessel that rises above the layer model (the capillary specification, 3.4 rules 5 and 6), and takes every
cell above that surface too, so that no lumen can lie above every slab. Where a slab has no cell that is
seen, F, C and N are 0. If `speckle_depth_um` > 0, z is first smoothed along depth with a Gaussian of that
FWHM, computed from the normals of the absolute cell numbers and divided by the root of the sum of the
squared weights; the default is 0 on every device. (E3's code started the series with z_0 = sqrt(1 -
rho^2) e_0 and divided the field by its standard deviation over the volume; the form above is stationary
and does not let a cell depend on the size of the volume. The difference is below what any test here
resolves.)

**What this says.** xi is the largest of n independent log-normal looks of mean 1: N(z)^(1 / n) is the
distribution function of the largest of n uniform numbers, for whole and for fractional n. The speckle
stands for the fluctuation of the decorrelation estimate of one resolution cell (few repeats, few red
cells), and the projection takes the largest cell. So a lumen reads, on average, `looks_gain(c, n)` times
its noise-free signal, where n is the number of its looks that the A-scan sees: 1.29 for a capillary of
6.5 um (2.3 looks), 1.74 for anything with 8 looks or more when `looks_max` is 8 (c = 0.45). That, not the
law of 3.4, sets a capillary against a wide vessel.

**An A-scan sees the first `looks_max` looks of blood**, counted from the top, each lumen by the share
of the beam it fills. Deeper in blood nothing is read: neither the lower part of a wide lumen nor a
vessel under it. The picture this stands for is that the reflectance falls under blood until the device
no longer reports a decorrelation; the form (a sharp limit, counted in looks) is the simplest that does
what the evidence asks, and it is a model of an effect like the speckle itself (risk R6). The evidence:

- Version 1 had no limit, and the plateau of a wide vessel rose with its calibre (the attack's fault 6): the
  axis of a straight vessel over the plateau gain read 0.94, 1.01, 1.10, 1.17, 1.21 at 30, 40, 60, 80, 100
  um. With the limit at 8 looks it reads 0.95, 1.00, 1.00, 1.00, 1.00 (A1, 8 seeds). V is then one unit
  whatever calibres a field holds: on the 6 mm network AngioVue HD has V at grey 184 and its 99th
  percentile at 200 (12 looks seen; 183 and 206 with 8), against the real 189 and 202; version 1 had 209
  to 216 and 221 to 225.
- Version 1 showed the lower part of a trunk at full brightness in every deeper slab that its lumen
  reaches (the attack's fault 2). On a phantom, a slab that begins 50 um under the ILM read 0.84, 1.00,
  1.08 of the plateau over vessels of 60, 80, 100 um; with the limit it reads 0 (A1). On the 6 mm network
  with real surfaces (A4; version 1: the attacker's X10): AngioVue HD, deep slab without removal, on wide
  superficial vessels 0.63 V (real 0.63 V, which is the tail weight; version 1 0.96 V); Triton
  6 mm, deep slab with removal, grey 67 on wide vessels against 67 beside them (real 70 against 78;
  version 1 201 against 73).
- A rival form was run and rejected (A1): a signal that falls as exp(-blood above / 25 or 50 um) also
  stops the rise and dims the trunks below, but it takes from wide vessels the looks that set them
  against capillaries (a 6.5 um capillary over the plateau goes from 0.42 to 0.62 and 0.57).

**Plateau gain.** `looks_gain(c, n)` is the expected largest of n looks:

    looks_gain(c, n) = mean over m = 0 ... 200000 of exp(sd N^-1(u_m^(1 / n)) - sd^2 / 2),  u_m = (m + 0.5) / 200001

At c = 0.45: 1.000, 1.239, 1.288, 1.383, 1.487, 1.741, 1.893, 2.003 for n = 1, 2, 2.3, 3, 4, 8, 12, 16; at
n = 8: 1.000, 1.427, 1.479, 1.741, 2.005 for c = 0, 0.27, 0.30, 0.45, 0.60. The **plateau gain of an
acquisition** is `plateau_gain(preset, speckle setting)` = `looks_gain`(`speckle_cv` x speckle setting,
`looks_max`). It is the unit "V" in which the preset gives noise, black and white: every vessel with at
least `looks_max` looks reads one V on average after projection (A1: 0.995 to 1.005 from 40 um on). It
follows the speckle setting of the acquisition, so that the setting changes the grain of a picture and
not the brightness of its wide vessels (5.3).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `speckle_cv` | 0.45 | 0.45 | 0.30 | 0.30 | 0.30 | 0.30 | E: A2 and A4, below; F in fit step 2 |
| `looks_max` | 8 | 12 | 8 | 8 | 8 | 8 | E: A1, A2, A4, below; F in fit step 2 |
| `speckle_corr` | 0.15 | 0.15 | 0.15 | 0.15 | 0.5 | 0.1 | F by the export designer on the grain of wide vessels along rows (its autocorrelation at 1 px); as run in A4 on every preset. The first checkpoint does not see a wrong value (A7: 0.5 in place of 0.15 passes); T-A9 (c) tests it, and fit step 2 sets it |
| `speckle_depth_um` | 0 | 0 | 0 | 0 | 0 | 0 | E: see below |

Evidence 1: the core alone, A3, three bed-coded networks (mesh / units / growth), no static noise, the
measuring judge's code. Version 1 is E3 run again (A2: 2 seeds, E3's display, which puts the 99th
percentile of each picture at grey 209); the final chain is the mean of 16 seeds behind the display of
3.11 (A7, the runs of the first checkpoint). Real: ROSE-1, all 39 scans (the judges' numbers; the
training folder alone gives 0.563, 0.410, 0.176, 0.099 and 0.239 for the first five rows).

| Quantity, superficial slab | Real | Version 1 (one look per cell, no limit) | Final chain (looks by height, 8 seen) |
|---|---|---|---|
| capillary ridges / V | 0.556 | 0.519 / 0.523 / 0.517 | 0.543 / 0.547 / 0.548 |
| dimmest tenth of the ridges | 0.407 | 0.412 / 0.390 / 0.421 | 0.434 / 0.415 / 0.443 |
| beading, CV along a ridge | 0.177 | 0.161 / 0.161 / 0.155 | 0.158 / 0.161 / 0.154 |
| grain of wide vessels, CV | 0.098 | 0.106 / 0.109 / 0.106 | 0.113 / 0.117 / 0.116 |
| median grey / V | 0.235 | 0.266 / 0.234 / 0.246 | 0.276 / 0.246 / 0.262 |
| wide vessels at half height, um | 42.2 | 43.1 / 42.0 / 42.5 | 43.7 / 42.7 / 43.1 |
| ridge at half height, um | 20.9 | 19.6 / 20.7 / 20.0 | 19.7 / 20.8 / 20.1 |

So on networks the two changes leave E3's calibration where it was: the ridges rise by 0.03 V, towards
the real number, because V is no longer lifted by the widest vessels; beading and widths do not move;
the grain of wide vessels is 0.007 higher.

Evidence 2: the whole composition (3.8 to 3.11) at the start values of every preset, on networks of the
units design with their own depths and layer files (3 mm presets: eyes 2001 / 57; 6 mm presets: eye 2001),
saturated flow, three noise seeds each (A4, `a4_compose.py ... start`). Real: median over the pictures of
the set, for A3 over the training folder of ROSE-1. A star marks a rendered value that is not near by the
rule of 8.1.

{{GEN superficial}}

Read with the stars: the widths are near on every preset, and so are the ridges but for one eye of T3;
the beading is 0.02 low on every 3 mm preset; the grain of wide vessels is near on A3, A6 and T3 and 0.03
high on T6, P3 and P6; the gap beside a ridge is twice too bright on P3 (3.9 has its zone). Nothing here
is fitted, and the eye decides as much as the instrument: the two eyes of a 3 mm column differ by up to
0.06 V in the ridges.

**One speckle for every device did not survive.** Version 1 wrote `speckle_cv` 0.45 and Su's B into all six
presets, on the evidence of E6, where a ceiling of the display at grey 240 had made Triton's wide vessels
smooth. Real Triton pictures have no such ceiling (3.11). Without it, and with what else the attack found
repaired, the one-volume devices at 0.45 have wide vessels about twice as grainy as real ones at the
speckle that gives the real beading. T3 on `units_2001_3`, real in brackets (A4, 2 to 3 seeds):

| `speckle_cv`, `overlap_b`, `looks_max` | Ridges (0.513) | Dimmest tenth (0.390) | Beading (0.159) | Grain (0.062) | Median (0.262) | Skeleton (15.7) |
|---|---|---|---|---|---|---|
| 0.45, 0.32, 8 (version 1's numbers) | 0.578 | 0.422 | 0.164 | 0.118 | 0.272 | 18.4 |
| 0.30, 0.32, 8 | 0.589 | 0.453 | 0.132 | 0.087 | 0.299 | 21.3 |
| 0.35, 0.32, 16 | 0.571 | 0.435 | 0.142 | 0.094 | 0.286 | 19.9 |
| 0.30, 0.50, 8 (the start values) | 0.525 | 0.395 | 0.141 | 0.079 | 0.255 | 17.3 |

Less speckle (a device with four repeats averages more) lowers grain and beading together and makes
capillaries too bright; a larger overlap constant brings them down again. So the start values of the
one-volume devices are `speckle_cv` 0.30 with B 0.50 (T3) and 0.55 (P3), and 0.30 with Su's B at 6 mm (T6,
P6, as run). **No setting that was run has the real grain and the real beading of a one-volume device at
once**: at the start values the beading is 0.01 to 0.02 low on all four, and the grain is near on T3
alone and 0.03 high on T6, P3 and P6 (table above). The chain has one source for both, and real
capillaries bead more than the speckle of their device accounts for. This is open (risk R6); fit step 2
reports the three misses and does not pretend to close them. Three forms of an extra beading of
capillaries were tried and rejected: more speckle variance on capillary cells raises their brightness by
0.10 V, and random gaps do not change the beading (E5); a lumen that differs from piece to piece along a
capillary (SD of the logarithm 0.13 and 0.25) leaves the beading at 0.158 to 0.159 and brightens the
ridges (A8).

**The looks seen are a start value per preset too.** A3 is near at 8 looks; on the 6 mm network A6 at 8
looks has ridges at 0.54 V (real 0.492) and a grain of 0.112 (0.086), at 12 looks 0.50 and 0.100, so A6
starts at 12. That one instrument should see 8 looks in one scan pattern and 12 in another is not
explained and is a warning (R6).

What these runs do not show. (i) Flow is saturated in A4; with the designs' own speeds, which are four to
seven times below the published ones, the flow response dims capillaries by a further 0.03 V and empties
the slabs (E3, E6; R2). (ii) Speckle correlated over 18 um of depth fits ridges and beading of A3 better in
E3 (0.557 to 0.561 V, 0.177 to 0.182) and the grain of wide vessels worse (0.134 to 0.146); independent
cells are the simpler choice and are kept. (iii) In real exports the plateau of a wide vessel changes
with its width and the chain's does not; 3.11 has the numbers.

### 3.8 Tails, lines of a volume, merging, smoothing (export)

For a slab whose top is not defined from the ILM, per volume:

    T_v,S = `tail_weight` x tails setting x max over the cells k above top_S with n[k] > 0 of S_v[k] xi'_v[k]

xi' is a second speckle of the same law and the same looks n[k] as xi (3.7), from the stream `tail`; one
field per volume serves every slab. The tail under a vessel is therefore `tail_weight` times a picture
value that the vessel could have had: a copy of a capillary is `tail_weight` of a capillary, a copy of a
trunk `tail_weight` of a trunk, each with a grain of its own. `tail_weight` is the brightness of the copy
of a wide vessel as a share of the vessel's own plateau. (Version 1 had `tail_weight` x plateau gain x
noise-free signal above x a grain, which makes the copy of a capillary 0.82 to 0.91 of the capillary,
because a capillary's own picture value has the gain of 2.3 looks and not of 8: the attack's fault 5.)

No further shadow is drawn under a vessel: what an A-scan does not see under blood (3.7) is the shadow of
this model, and under a wide vessel the deeper slab holds the tail and nothing else.

Then, per volume: F and T of a line are multiplied by the gain of its dark line, and are 0 in a blink band.
Volumes are merged by their mean (F_S, T_S, C_S). Each merged map is smoothed with a Gaussian of
`smooth_px` pixels (edges repeated). `smooth_px` stands for all blur beyond the bench beam: the optics of a
living eye, registration and merging, the interpolation of the export.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `tail_weight` | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | F by the export designer on the Edmond controls (80 pairs without removal; quartiles 0.52 to 0.66), carried to the other devices; as run in A4 |
| `smooth_px` | 0.5 | 0.5 | 0.55 | 0.55 | 0.58 | 0.42 | F by the export designer on the edge of wide vessels and the width of ridges; as run in E3, E6 and A4 |

Evidence (deep slab without removal; real: Edmond, AngioVue HD 6 mm): copy of wide vessels and correlation
with the superficial slab outside the zone are 0.48 and 0.32 in real pictures; the export prototype has
0.29 and 0.35, the thin volume 0.66 and 0.62 (measuring judge); version 1 of this chain 0.80 and 0.68 at
6 mm and 0.57 for the correlation at 3 mm (the attacker's X10 and X4); the final chain is in the table of
3.9. The panel found the trunks in the deep slabs of both prototypes smooth and grey (12 export tiles
and 4 thin-volume tiles of 24); here the tail has the grain of the vessel that casts it, which no panel
has seen.
