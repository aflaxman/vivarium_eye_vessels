### 3.7 The looks an A-scan sees, speckle, projection (thin volume's place for the speckle; final chain)

For each volume v and A-scan, from the top cell down (k rising):

    b[k]     = O_v[k] x Phi_v[k]                              looks of blood in cell k under the beam
    above[k] = sum of b over the cells above k
    n[k]     = Phi_v[k] x clip((`looks_max` - above[k]) / b[k], 0, 1)     where b[k] > 0, else 0

    xi_v[k]  = Q(N(z)^(1 / n[k]))      Q: the quantile function of one look, a number of mean 1 with the
               coefficient of variation c = `speckle_cv` x speckle setting, by the law of the preset (below);
               N: the standard normal distribution function; no value where n[k] = 0;
               in float64, with N(z)^(1 / n) kept inside [10^-300, 1 - 10^-16]
    z: standard normal, independent between cells and between volumes; along the fast axis an AR(1) series
       z_m = rho z_(m-1) + sqrt(1 - rho^2) e_m, z_0 = e_0, rho = `speckle_corr`; independent along the slow axis
    F_v,S = max over the cells k of slab S with n[k] > 0 of S_v[k] xi_v[k]           flow of the slab
    C_v,S = max over the same cells of S_v[k]                                        the same without speckle
    N_v,S = min(`looks_max`, sum over the same cells of n[k])                        looks seen in the slab (for 6.4)

A cell belongs to slab S at an A-scan if top_S <= z_k < bottom_S there (3.9 gives the bounds). A slab whose
top is counted from the ILM takes every cell above its top too, whatever the offset of its rule, so that
no lumen can lie above every slab (as built; a slab "that begins 50 um under the ILM" is therefore cut
from another surface in a test). Where a slab has no cell that is seen, F, C and N are 0. If
`speckle_depth_um` > 0, z is first smoothed along depth with a Gaussian of that FWHM, computed from the
normals of the absolute cell numbers (also of cells that the scene does not hold; the Gaussian ends four
sigmas from its centre) and divided by the root of the sum of the squared weights; more than 500 um is
refused. The default is 0 on every device. As built, the speckle has this form and not that of the
reference script (which started the series with z_0 = sqrt(1 - rho^2) e_0 and divided the field by its
standard deviation over the volume): the form here is stationary and does not let a cell depend on the
size of the volume, so the picture of a seed is not the reference's picture of that seed; with the
reference's normals put in it is, pixel for pixel. The projection goes cell by cell from the top with a
running sum of the blood above.

**The law of one look** (a form of the preset: `look_law`, 3.15).

    lognormal:  Q(u) = exp(sd N^-1(u) - sd^2 / 2),   sd^2 = ln(1 + c^2)                (q = z where n = 1)
    weibull:    Q is the quantile function of the mean of P independent Weibull variates, P = `speckle_pairs`
                (1, 2 or 3), scaled to mean 1 and to the coefficient of variation c: each variate has the
                coefficient of variation c sqrt(P), and its shape k solves
                Gamma(1 + 2 / k) / Gamma(1 + 1 / k)^2 - 1 = c^2 P.
                P = 1:  Q(u) = (-ln(1 - u))^(1 / k) / Gamma(1 + 1 / k)
                P = 2, 3: a table without a random generator. Nodes u_i = (1 - cos(pi (i + 0.5) / M)) / 2 with
                the weights w_i = pi sin(pi (i + 0.5) / M) / (2 M), i = 0 ... M - 1 (M = 1024 for P = 2, 128
                for P = 3); q_i the quantile of one variate at u_i (the line of P = 1 with its own k); the
                mean takes the values (q_i + q_j) / 2 with the weights w_i w_j, or (q_i + q_j + q_l) / 3 with
                w_i w_j w_l; sorted by value (a stable sort), with W the running sum of the weights over
                their total, the distribution function at a value is W less half its own weight, and Q is
                its inverse by linear interpolation. The table is made once for each pair (c, P) and kept.

`lognormal` is what the built core has and what every preset holds. `weibull` is the law I2 of the
continuity experiment; P = 1 stands for one pair of repeats, and the mean of two or three for the pairs of
more repeats (3 for four repeats is "repeats less one"; the raw volume says that three neighbouring pairs
are worth 2.0 to 2.3 independent ones and all six pairs of four repeats 2.7 to 3.4, so P is 1 to 3 by the
pairs that a device uses, which is not known for any device here). The rule for P = 2 and 3 is new in
this text; held against 4,000,000 seeded draws it gives the expected largest of 1.3 to 12 looks to 0.0003
(for c 0.30 to 0.60), and the reference of the experiment (`continuity/model/code/chainm.py`, `LookLaw`: a
table of the sorted means of 2,000,000 seeded draws) has the same numbers to three digits. The law of a
complex-difference estimator that is not normalised is as well a gamma or a log-normal law at its CV (raw
volume); it has no form of its own here.

**What this says.** xi is the largest of n independent looks of mean 1: N(z)^(1 / n) is the distribution
function of the largest of n uniform numbers, for whole and for fractional n. The speckle stands for the
fluctuation of the decorrelation estimate of one resolution cell (few repeats, few red cells), and the
projection takes the largest cell. So a lumen reads, on average, `looks_gain(c, n, law, P)` times its
noise-free signal, where n is the number of its looks that the A-scan sees: under the log-normal law at
c = 0.45, 1.29 for a capillary of 6.5 um (2.3 looks by `plus_one`) and 1.74 for anything with 8 looks or
more when `looks_max` is 8. That, not the law of 3.4, sets a capillary against a wide vessel.

**An A-scan sees the first `looks_max` looks of blood**, counted from the top, each lumen by the share
of the beam it fills. Deeper in blood nothing is read: neither the lower part of a wide lumen nor a
vessel under it. **This is a model of the device's output, not of the light** (raw volume, checked: there
is no limit in blood; the structure rises inside a lumen, the moving power over the structure is 0.42 to
0.49 through it, and under a vessel of 19 um or more a normalised estimate stays at the lumen's level
down to the pigment epithelium; the number of independent values that a wide vessel gives a projection
is set by the depth of the slab under the vessel's top and by the band of the device, not by the lumen).
What the limit was built for is in the raw volume all the same: the plateau of a largest-value
projection does not rise with the calibre, and under a wide vessel there is tail and nothing else. The
form (a sharp limit, counted in looks) is the simplest that does what the evidence of version 2 asks:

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
- A form that follows the light (looks along lumen and tail down to the lower border of the slab, a
  length per look of the band) was held against this one on pictures of real layouts and is **not
  adopted** (forms check: of the fitted forms the worst in the check's own statistics on the regions and
  by the fit's cost on the check parts of the Triton and of the PLEX Elite; `not_taken.md` has what
  speaks for it).

**Plateau gain.** `looks_gain(c, n, law, P)` is the expected largest of n looks:

    looks_gain(c, n, law, P) = mean over m = 0 ... 200000 of Q(u_m^(1 / n)),   u_m = (m + 0.5) / 200001

| Law, c, P | n = 1 | 1.3 | 2 | 2.3 | 4 | 8 | 12 |
|---|---|---|---|---|---|---|---|
| lognormal, 0.45 | 1.000 | 1.089 | 1.239 | 1.288 | 1.487 | 1.741 | 1.893 |
| lognormal, 0.30 | 1.000 | 1.063 | 1.164 | 1.197 | 1.324 | 1.479 | 1.568 |
| weibull, 0.60, P 1 | 1.000 | 1.125 | 1.332 | 1.399 | 1.656 | 1.961 | 2.129 |
| weibull, 0.35, P 3 | 1.000 | 1.076 | 1.196 | 1.234 | 1.375 | 1.536 | 1.624 |

(Computed for this text by the rule above; the log-normal rows are those of version 2, which also has
2.003 for 16 looks at 0.45 and 1.000, 1.427, 1.479, 1.741, 2.005 at n = 8 for c = 0, 0.27, 0.30, 0.45,
0.60. The Weibull rows agree with the experiment's 1.960 and 1.125, 1.536 and 1.076.) A capillary of 6.5
um over the plateau of 8 looks is then 0.740 (`plus_one`) and 0.625 (`at_least_one`) under the log-normal
law at 0.45, and 0.713 and 0.574 under the Weibull law at 0.60: the forms move the brightness of a
capillary against a wide vessel by up to 22 %, which is why none of them can be switched alone (3.15).

The **plateau gain of an acquisition** is `plateau_gain(preset, speckle setting)`. Where
`speckle_depth_um` is 0 it is `looks_gain`(`speckle_cv` x speckle setting, `looks_max`, `look_law`,
`speckle_pairs`), as built. It is the unit "V" in which the preset gives noise, black and white: every
vessel with at least `looks_max` looks reads one V on average after projection (A1: 0.995 to 1.005 from
40 um on). It follows the speckle setting of the acquisition, so that the setting changes the grain of a
picture and not the brightness of its wide vessels (5.3). `looks_max` may be infinite in a preset; such a
preset has no unit V and `acquire` refuses it for a scan with speckle (the part of T-A9 without a limit
is run through `project`).

**With a correlation along depth the unit is another number** (new in this text; not run in the package
chain). Looks that are correlated from cell to cell give a projection fewer independent values, and the
largest of them is lower: by the model volumes of the raw-volume check 1.96, 1.72 and 1.56 for the
Weibull law at 0.60 with 8 looks seen and 0, 11 and 18 um along depth. So where `speckle_depth_um` is
above 0, `plateau_gain` is the mean, over 200,000 columns, of the largest xi over the cells of a
reference lumen: full cells from the top down, cell j holding p looks (p = 1 + 5 / 60, the looks of a full
cell of a 60 um lumen, under `plus_one`; p = 1 under `at_least_one`) of which the A-scan sees n_j = min(p,
max(0, `looks_max` - j p)); the normals of the cells are made as the chain makes them along depth, from
`generator(0, "plateau")`, 200,000 for each cell. The value is kept for each set of numbers it depends on
(c, law, P, rule, `looks_max`, `speckle_depth_um`). With `speckle_depth_um` = 0 this construction gives
`looks_gain` within its sampling error, and the closed form is used. T-A21 holds it.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `look_law` | lognormal | lognormal | lognormal | lognormal | lognormal | lognormal | the form with which every number of every preset was set (A2, A4). The raw volume shows the other form (3.15) |
| `speckle_pairs` | 1 | 1 | 3 | 3 | 3 | 1 | not read under `lognormal`. A3, A6, P6: D, one pair of two repeats. T3, T6, P3: A, repeats less one; the raw volume gives 2.0 to 3.4 independent pairs for four repeats by the pairs used, and the renderer update's fit took 1 for P3 on weak evidence (unchecked) |
| `speckle_cv` | 0.45 | 0.45 | 0.30 | 0.30 | 0.30 | 0.30 | E: A2 and A4, below; under the log-normal law. F in fit step 2 (4.3). A CV does not carry from one law to the other |
| `looks_rule` | plus_one | plus_one | plus_one | plus_one | plus_one | plus_one | the form of D17, as built; open (3.15) |
| `looks_max` | 8 | 12 | 8 | 8 | 8 | 8 | E: A1, A2, A4, below; a number of the device's output that pictures of real layouts do not decide (forms check: its interval is its box; planted 8 came back as 10 to 13) |
| `speckle_corr` | 0.15 | 0.15 | 0.15 | 0.15 | 0.5 | 0.1 | F by the export designer on the grain of wide vessels along rows (its autocorrelation at 1 px); as run in A4 on every preset. Raw volume: looks 5.35 um apart correlate with 0.16 (checked); the answer's reading, that at a pitch of 10 um the speckle of the beam gives about 0 under a largest-value projection and that what a preset needs is interpolation, merging or filtering of the device, was not derived again by the check. The first checkpoint does not see a wrong value (0.5 or 0 in place of 0.15 passes); T-A9 (c) tests it |
| `speckle_depth_um` | 0 | 0 | 0 | 0 | 0 | 0 | what the presets were fitted with. Raw volume, checked: the correlation is real for a split spectrum and follows the band (below); not decided by pictures (forms check) |
