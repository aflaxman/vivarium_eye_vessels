### 3.9 Slabs, static noise, composition, removal

**Slabs** (D16). Bounds on the A-scan grid from `surfaces.slab_bounds`: top = surface + offset, bottom =
surface + offset, bottom raised to the top where it would lie above it. Offsets are um, positive downward;
`ILM` is `z_ilm`.

| Preset | Slab | Top | Bottom | Removal | Flow gain | Source |
|---|---|---|---|---|---|---|
| A3, A6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | Lavia 2019, default of the AngioVue software |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes (A6: no) | 1.25 | the same; gain: below |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | both complexes; gain: below |
| T3, T6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | AngioVue's cut (D16). Published and not used: ILM + 2.6 to IPL_INL + 15.6 |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes | 1.25 | published and not used: IPL_INL + 15.6 to + 70.2; gain: E6 |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | as AngioVue's; rendered in A4, and no real Triton picture of this slab was measured |
| P3, P6 | `superficial` | ILM | ZEISS_IPL | no | 1.0 | Zeiss rule (AROMA record) |
| | `deep` | ZEISS_IPL | ZEISS_OPL | yes | 1.0 | the same; gain: E6 |
| | `all` | ILM | ZEISS_OPL | no | 1.0 | both slabs; rendered in A4, and no real picture of this slab was measured (AROMA exports `retina`) |
| | `retina` | ILM | RPE | no | 1.0 | whole retina, as AROMA exports it; not run in either version |

A6 has `removal` off for `deep` because the only real pictures of that device and slab (Edmond) were
exported without it; `preset("angiovue_6mm_hd", ...)` with the rule replaced gives the other. Optional slabs
that any preset may be given by replacing `slabs`: `intermediate` (IPL_INL - 9 to INL_OPL + 6) and
`deep_plexus` (INL_OPL + 6 to OPL_ONL + 9), Lavia's custom split.

**The flow gain of a slab** multiplies the in situ flow of the slab in the composition below, and nothing
else: not its noise, not its tails. Evidence that the real factor is of this kind (39 ROSE-1 scans,
measuring judge's files): the avascular zone of the deep picture and of the picture of both complexes have
the same level (mean 0.114 and 0.114 V, SD 0.078 and 0.075), which a gain of 1.25 on one whole slab and
1.05 on the other would not leave; and the export designer fitted the deep noise and the removal residue
on deep pictures as exported, so a gain on the whole slab counts it twice. Version 1 multiplied the whole
slab, in the display: the deep zone came out at 0.137 V (real 0.114) and wide superficial vessels at grey
95 in the deep slab (real 63) (the attack's fault 8, X4); with the gain on the flow alone the same run
gives 0.110 and 84, and A4 below 0.12 and 67. The values 1.25 and 1.05 are start values (E): the measuring
judge found (4.5 of `measure.md`) that where the deep slab is the brighter the combined picture shows grey
50, 90, 130, 170 as 39, 71, 105, 142, and where the superficial is, as 51, 93, 139, 183. That is a deep
slab 1.20 to 1.28 times the combined one, where 1.25 / 1.05 gives 1.19, and a superficial factor that runs
from 1.02 to 1.08 with the grey level, which no single gain can be (the attack's fault 20). Fit step 3 sets
both gains on capillary ridges alone and reports these pairs as a check that is not expected to close.

Evidence for the slab rules, deep slab, real against the version 1 chain (E6; mesh / units / growth; flat
cuts; flow response on the designs' slow speeds): T3 ridges 0.624 against 0.632 / 0.667 / 0.651 V, density
0.401 against 0.386 / 0.454 / 0.392, skeleton 20.7 against 22.1 / 22.9 / 20.7 mm/mm2. P3 ridges 0.382
against 0.395 / 0.414 / 0.413, density 0.068 against 0.068 / 0.106 / 0.090, skeleton 2.9 against 4.3 / 5.7 /
5.3, 99th percentile 125 against 124 / 138 / 132. With the published Triton offsets: density 0.196,
skeleton 12.4, median 0.067 at a gain of 1.65. With the slabs cut from real surfaces the Zeiss rule dips
under the deep bed inside 0.9 mm (at 0.5 mm the cut lies at 101 to 121 um and INL/OPL at 77 to 98 um), so
that 20 to 21 % of the deep bed of a 3 mm field is in the superficial slab only (the attacker's X9); this
helps the picture (P3 deep density 0.063 and skeleton 3.2 with real surfaces against 0.093 and 4.8 with
E6's flat cut; real 0.068 and 2.9). The final chain on real surfaces is in the table at the end of this
section.

**Static noise** (export prototype's law and numbers; the zones are new). Each preset has two zones,
`noise[0]` with the bounds of its superficial slab and `noise[1]` with those of its deep slab. For a zone
Z, once per acquisition, on the A-scan grid of the picture (array axis 0: rows, axis 1: columns):

    z   = standard normal field, Gaussian-filtered with sigma `corr_fast_px` along the rows of the picture (array
          axis 1: along a B-scan of volume 0) and `corr_slow_px` along its columns (array axis 0: across those
          B-scans), wrapped at the edges, divided by its standard deviation
    u_Z = clip(N(z), 1e-9, 1 - 1e-9)                    N: the standard normal distribution function
    K_Z = `cells_min` + `cells_per_um` x thickness of Z at the A-scan (um)

A slab S takes from every zone Z, with psi = 1 where S contains Z at the A-scan (also where Z has no
thickness there) and else the share of Z's thickness that lies in S:

    x     = Q(u_Z^(1 / (psi K_Z)))              Q: quantile of the family; nothing where psi K_Z = 0
            laplace: -ln(2 (1 - u)) for u >= 0.5, ln(2 u) below;  normal: N^-1(u)
    N_S,Z = max(0, (`offset` + `scale` x) x plateau gain of the acquisition x g x background setting)
    N_S   = largest N_S,Z over the zones;  0 in a blink band
    g     = max(0.55, 1 + 2.164 Lr)             Lr: log10 of the reflectance at the A-scan (section 5.2)

x is distributed as the largest of psi K independent values of the family: the projection over psi K
resolution cells of static tissue. Because a zone has one field, the slab of both complexes shows the noise
of the two single slabs where each is the larger, and a slab that holds part of a zone shows a weaker
version of the same field. g is the law of Gao 2016 for the mean (Da = 5.60e-5 S - 0.0391, S = 800 log10 R +
const; 0.0207 at the mean S of 1067), with the floor that the paper has below S of about 900 (research
file, row 8): g stays at its value at S = 900, 0.55. (Version 1 took the line to zero: the noise was then
exactly 0 at a reflectance 0.46 decades down while the flow was still at full strength, which tilt,
vignette and floaters reach.) The fall of the relative spread of the background with signal strength,
which the same paper gives (target B7), is not built: both prototypes miss it, a second gain for the
spread would be a new construction on a law that is cut at zero, and the simpler form, one gain, is kept.

| Zone | Field | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
{{V1 686 695}}

All F by the export designer, per slab of his prototype, on the avascular zone of real pictures (mean, SD,
share of black pixels and its fall towards the edge of the zone, skewness, two autocorrelations): A3 on
ROSE-1 (all 39 scans) and UT-FSOCTA, A6 on the Edmond controls, T on OCTAGON, P on AROMA; P3 from his
variant with an unsharp mask, which is the one that has a local background as this chain has.
`cells_per_um` is D: his cells in tissue less his cells in the pit, over the nominal thickness of the zone
outside the pit (102 um inner, 88 um outer). They are start values for fit step 5; the numbers of the
real zone and of the chain at these start values are in the table at the end of this section.

**K is a straight line in the thickness, and stays one.** The export designer fitted his numbers with a
profile of his own, which reaches the tissue value of K at 1.5 zone radii (0.34 to 0.46 mm); in the layer
model the inner zone is 15 to 29 um thick at 0.3 mm and reaches its 102 um only at 1.0 mm, so the straight
line gives K 2.6 to 3.3 at 0.3 mm where his profile has 5.5 to 6.3 (the attack's fault 9, X9). The attack
proposed a saturating law, K = `cells_min` + (cells in tissue - `cells_min`) (1 - exp(-thickness / h)).
Both were run against the two real statistics that exist (A4, A3 on two eyes with real surfaces, two
seeds; real, all 39 ROSE-1 scans: zone mean 0.024 V, SD 0.033, share of black pixels 0.40, and share of
black pixels of the whole picture 0.019; the training folder alone: 0.025, 0.034, 0.37 and 0.018):

| Law of K | Zone: mean; SD; black (eyes 2001 / 57) | Black share of the picture |
|---|---|---|
| straight line (this specification) | 0.037 / 0.036; 0.042 / 0.044; 0.30 / 0.35 | 0.016 / 0.025 |
| saturating, h = 12 um | 0.054 / 0.044; 0.046 / 0.047; 0.13 / 0.26 | 0.007 / 0.013 |
| saturating, h = 12 um, from a floor of 6 um (eye 2001) | 0.045; 0.044; 0.22 | 0.009 |
| saturating, h = 20 um, from a floor of 4 um (eye 2001) | 0.044; 0.044; 0.22 | 0.010 |

The saturating law fills the zone itself with noise, because in the layer model the slab is already 5 to
16 um thick inside the zone; and the export prototype, which has the fitted profile, has too few black
pixels in the whole picture (0.011 against 0.019, measuring judge). So the straight line is kept, the fit
of step 5 gets the ring round the zone and the whole picture as explicit statistics, and the saturating
form (a third number per zone) is the next thing to try if core and ring cannot be met together.

**Composition and removal** (export prototype's "resolved" rule), with rho = `removal_residue` and gain_S
the flow gain of the slab:

    slab from the ILM:               L_S = max(gain_S F_S, N_S)
    slab below, removal off:         L_S = max(gain_S F_S, T_S, N_S)
    slab below, removal on:          kept = F_S where F_S > rho T_S, else 0
                                     L_S  = max(gain_S kept, rho T_S, N_S);  raw_S = max(gain_S F_S, T_S, N_S)

In situ flow survives where it stands out from the tail above it, and the tail is left at a share rho.
`shot.raw[S]` is the display of raw_S. Masks for the labels: `replica` = T_S > max(gain_S F_S, N_S) and
T_S > 0; `replica_left` = rho T_S > max(gain_S kept, N_S) and T_S > 0; `removed_flow` = gain_S F_S > N_S and
kept = 0 and F_S > 0.2 x the plateau gain of the acquisition.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `removal_residue` | 0.55 | 0.55 | 0.48 | 0.48 | 0.26 | 0.26 | F by the export designer on the grey level over wide superficial vessels in the deep slab; as run in A4 |

The rule and its numbers come from the export prototype, where a vessel lies in one slab only. They hold
here because of the limit on the looks (3.7): under a trunk the deeper slab has the tail and nothing in
situ, as in his chain. Without the limit no residue mends the trunks (the attack's fault 2).

**The zone and the deep slab of the final chain** (A4, as the table of 3.7: start values, networks of the
units design with their own surfaces, saturated flow, three seeds; real medians, A3 on the training
folder; a star: not near by the rule of 8.1). The avascular zone and the black pixels of the superficial
picture:

{{GEN zone}}

The deep slab, with the device's removal of projections (A6: without, as its real pictures are):

{{GEN deep}}

Read with the stars. Faults 2, 5 and 8 of the attack are closed in these numbers: the grey level on wide
superficial vessels in the deep slab is near on every preset but P6, the copy on every preset but P6 and
one eye of P3, and without removal A6 has the tail weight and no more (grey 116 of V 184 against 120 of
189). What is not near:

- the residue on P6: grey 30 on wide vessels against 55 and a copy of -0.10 against +0.09; its
  `removal_residue` of 0.26 is carried from P3 and is too small there, as the measuring judge found for the
  export prototype (-0.21): the residue is fitted per preset (step 6);
- the correlation of the two slabs after removal on Triton (0.03 to 0.06 against 0.24 to 0.27) and, less,
  on A3: the rule leaves less in common than the devices do;
- the beading of the deep ridges on AngioVue and Triton, 0.02 to 0.04 too smooth;
- the zone of T3's deep slab (0.10 V against 0.07, SD 0.05 against 0.03), the SD and the black share of
  P3's superficial zone, and the black share of the whole picture on A6, P3 and P6 (P3: 0.09 against 0.20):
  the noise numbers of these presets were fitted behind another display (the attack's fault 12), which
  is why the display is fitted before the noise (4.3, steps 4 and 5);
- the fullness of the deep slabs of AngioVue (density 0.46 to 0.53 against 0.35 to 0.42) and their
  skeleton, with saturated flow: R2, and never a number the instrument is fitted on.

### 3.10 Bright lines of bulk motion (export)

With G the plateau gain of the acquisition:

    rise  = mean over the volumes of clip((bright + raise of the B-scan) x texture_v, 0, 1)
            texture_v: log-normal, mean 1, CV 0.35, independent per A-scan
    tau_S = min(1, thickness of slab S at the A-scan / 50 um)
    L_S  <- L_S + rise x tau_S x (G - L_S)    where L_S < G, outside blink bands

{{V1 736 740}}

### 3.11 Display and export (export prototype's chain; a white per picture where the device has one)

With d = L_S / G (the picture in units of V; G the plateau gain of the acquisition), in this order:

    d <- d x display_gain setting
    d <- max(d - `row_offset_removal` x processing x (m_i - trend_i), 0)     m_i: mean of row i; trend: m smoothed
                                                                             with a Gaussian of 15 rows
    d <- max(d - a x processing x Gauss(d, sigma_um / p), 0)                 (a, sigma_um) = `local_background`
    b  = `black` + black_shift setting
    w  = `white`                                                             where `white_percentile` is None
       = b + (q - b) x 255 / `white_grey`   otherwise; q: the `white_percentile` of d of the superficial
                                            slab of this shot, at this point of the chain (all its pixels)
    v  = clip((d - b) / (w - b), 0, 1)^`gamma`
    v  = round(v (`levels` - 1)) / (`levels` - 1)                            if `levels` < 256
    grey = round(255 v), uint8
    resize to `export_pixels` (bicubic) if it differs from `a_scans`; JPEG at `jpeg_quality` and back if set

Both Gaussians (the trend of the row means and the local background) repeat the edge value (mode
"nearest", as E6 ran). `shot.linear[S]` is d after the first line. The flow gain of a slab is not here
any more: it is in the composition (3.9). The white of a shot, w, is in its record. As run (A4, Triton,
where b is 0 and nothing is subtracted) w is the 99th percentile of the superficial picture x 255 / 240;
the form with b is the same rule for a black that is not 0, and is not run.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `white` | 1.30 | 1.36 | - | - | 1.08 | 1.55 | E for A3, P3 (E3, E6: 99th percentile of the superficial slab at the real grey level); A6 and P6 F by the export designer in his chain, as run in A4 |
| `white_percentile`, `white_grey` | - | - | 99, 240 | 99, 240 | - | - | F: in all 36 OCTAGON pictures of each field the plateau and the 99th percentile lie at grey 239 (238 to 241); E: the percentile that is scaled (X13b, A4) |
| `black` | 0 | 0 | 0 | 0 | 0 | 0.045 | F by the export designer (P6); P3: 0 with the local background |
| `gamma` | 1 | 1 | 1 | 1 | 1 | 1 | A: a straight display; nothing in the pictures settles a bend (measuring judge, limits) |
| `levels` | 84 | 84 | 256 | 256 | 256 | 256 | F: grey levels used by ROSE-1 and Edmond pictures (export designer) |
| `jpeg_quality` | - | - | 75 | 75 | - | - | F: read from OCTAGON's files (export designer) |
| `local_background` | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0.35, 60 | 0, 0 | E: E6 (P3). The thin volume has 0.6 and 0.3 with 60 um; real P6 pictures have 3.5 % black pixels against 20 % at 3 mm, so P6 starts without (but see the plateau against the width, below) |
| `row_offset_removal` | 0 | 0 | 0 | 0 | 0.65 | 0.9 | F by the export designer on the share of the variance in whole rows (AROMA: 0.0003 and 0.0000) |
| `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 | the real pictures of each set have the acquisition grid |

**Triton: a white per picture, no ceiling.** Version 1 read "plateau and 99th percentile at grey 239 in
every OCTAGON picture" as a ceiling of the display at grey 240. Real pictures run evenly up to 255 and
clip there: each picture is scaled to its own bright end (the attack's fault 7, X13 and X13b; OCTAGON 3 mm
superficial, 36 pictures, against the chain with the same signal and noise, JPEG 75):

| | Per mille of pixels at grey 226 / 236 / 240 / 246 / 255 | 238 to 241 | above 241 |
|---|---|---|---|
| real | 0.72 / 0.66 / 0.66 / 0.56 / 2.19 | 0.26 % | 0.89 % |
| ceiling at 240 (version 1) | 1.28 / 2.09 / 2.24 / 1.51 / 1.70 | 0.91 % | 1.81 % |
| white per picture (99th percentile at 240, clipping at 255) | 0.47 / 0.50 / 0.45 / 0.45 / 3.46 | 0.18 % | 0.88 % |

The ceiling was what had made Triton's wide vessels smooth in E5 and E6 (it clipped their grain); without
it their grain is the chain's own, and that is what 3.7 reports. One thing is still off behind the white
per picture: in real pictures V equals the 99th percentile; in the chain V lies below it by as much as
the wide vessels are too grainy (T3 in the table of 3.7).

**Local background on PLEX Elite**, E6, P3: share of black pixels 0.000 without, 0.21 with 0.35 x a Gaussian
of 60 um (real 0.20), 0.36 with 0.6; gap beside a ridge 0.120, 0.07 to 0.10, 0.036 V (real 0.073). That was
without the zone noise; with the noise numbers of the table the black share is half the real one (3.9),
which fit steps 4 and 5 have to mend together. Panel: real PLEX tiles are contrast-enhanced with 11 to
17 % black pixels.

**The plateau of a wide vessel against its width** (new target; the attack's fault 6). Read with the
measuring judge's wide-vessel measure per 100 um piece: plateau over V of the picture, regressed on the
width at half height, alone and with the distance of the piece from the centre of the picture held
(A3 of this session; open sets whole, ROSE-1 training folder only):

| Real set | Pictures, pieces | Per 10 um of width | With the place held |
|---|---|---|---|
| Edmond (AngioVue HD 6 mm) | 80; 6,422 | -0.027 +- 0.001 | -0.028 +- 0.001 |
| ROSE-1, training folder (AngioVue 3 mm) | 30; 515 | -0.015 +- 0.002 | -0.010 +- 0.002 |
| AROMA 6 mm (PLEX Elite) | 95; 9,900 | -0.015 +- 0.0004 | -0.014 +- 0.0005 |
| AROMA 3 mm (PLEX Elite) | 109; 1,524 | -0.030 +- 0.003 | -0.031 +- 0.003 |
| OCTAGON 6 mm (Triton) | 36; 1,662 | +0.005 +- 0.001 | +0.005 +- 0.001 |
| OCTAGON 3 mm (Triton) | 36; 877 | +0.012 +- 0.001 | +0.012 +- 0.001 |

So in real exports a wider vessel is dimmer on AngioVue and PLEX Elite and a little brighter on Triton,
and the place in the picture does not explain it (only on ROSE-1 a third of the fall is a fall towards
the rim: 0.05 V per mm from the centre). The final chain, same reading on the rendered pictures of A4:

{{GEN slope}}

At 6 mm the chain is flat (version 1: +0.009 to +0.013, which is Triton's sign and about its size, by a
mechanism that also put the trunks into the deep slab). At 3 mm the rendered slope is -0.03 to -0.05 with
a standard error of 0.013, on 69 to 138 pieces of the same few vessels behind all three presets: one
network cannot tell it from zero or from the real numbers, and the eight eyes of the report have to
(work package 11). Two things follow. On PLEX Elite the fall is what a local background
subtraction does, since a Gaussian of 60 um takes more from the middle of a wide vessel than of a narrow
one: P6 with 0.2 x a Gaussian of 72 um reads -0.0088 +- 0.0011 against -0.0028 without (A4, at a speckle
of 0.45; the arithmetic gives -0.010 for that amount), and the black share of the picture becomes 0.028
(real 0.035; 0.003 without) while V falls behind the fixed white; so the slope is a statistic of fit step
4, and P6's `local_background` is expected to come out above 0. On AngioVue nothing in the chain gives
the fall, and on Triton nothing gives the rise: **not met**, risk R6.

Dropped from the designs: the thin volume's row noise for PLEX Elite (its rows carry 0.016 and 0.050 of the
variance against 0.0003 and 0.0004 real, and its detector finds 0.5 line events per picture without any
motion); the export prototype's `tissue` terms of the PLEX background (they "only reproduce the observation"
that gaps are darker than the pit, which the local background does); version 1's ceiling and its gain
per slab in the display.

### 3.12 The record of a shot

`shot.record` holds: the name of the preset and the fields that were replaced; the seed; the settings of the
acquisition; the plateau gain of the acquisition and the white of the shot; per volume the fast axis, the
list of events (line, kind, strength or gain, width, step in um, hold), the displacement of every B-scan in
fine pixels and in um, the blink bands; the strips (axis, line, step, hold); the reflectance map Lr and its
parts; the maps `rise` (bright lines), `line_gain` (dark lines), `blink`, `displacement_um` (largest over
the volumes, strips included), `doubling_um` (two volumes: distance between the places the two volumes
took for an A-scan), `replica`, `replica_left`, `removed_flow` per slab; and counts: the lumen area
fraction of each slab, the share of the lumen that lies in none of the slabs asked for, the share of the
lumen of each slab that no A-scan sees (3.7), segments without a speed, segments with speed 0.

### 3.13 Not modelled

Axial shape of the signal and any volume export (the cells exist; a volume would need an axial point-spread
function and layer reflectances, both unmeasured); any shadow beyond "an A-scan sees the first `looks_max`
looks of blood" (static tissue under a vessel keeps its noise); the change of the plateau of a wide vessel
with its width on AngioVue and Triton (3.11); a source of capillary beading other than the speckle (3.7);
loss of capillaries with signal strength (neither prototype has the published fall of density of 0.4 to
0.5 % per unit of the signal strength index); the device's own registration of two volumes (the merge is a
mean; its failures are the strips of 3.5); segmentation errors of the slab surfaces; the slab icon that the
AngioVue export stamps into ROSE-1 pictures (rows 273 to 296, columns 7 to 21: the harness masks it out).
What is left of the raster of cells: the brightness of a capillary still varies by 3 to 5 % with its depth
modulo 5 um (3.2).

### 3.14 Cost

Timed in A4 (the final chain as scripts: unoptimised numpy, one core of a machine that other jobs share;
the peak is of the whole process with the judge's measures loaded):

{{GEN cost}}

The 3 mm networks have 86,000 to 92,000 segments drawn, the 6 mm network 336,000 to 347,000 (by the
grid of the preset). Occupancy is a loop over segments and is three quarters of a scene; it has to be
vectorised over segments (work package 2), which should take a 6 mm scene from over a minute to
seconds. The beam step is three Gaussian filters per cell
and volume. An acquisition is cheap, as D2 wants. Not timed: displaced sampling (X6: about 0.1 s more per
picture), the labels, the randomiser. The labels were two thirds of a scan in the export prototype (7.8 of
11 to 15 CPU s at 3 mm; 11 to 28 s at 6 mm, engineering judge); here the scene keeps the fine maps they
need (1.2), and T-A17 times them and prints the number that belongs in this section.

Memory: three uint8 arrays of cells x fine pixels (0.07 GB each at A3, 0.15 GB at A6, 0.23 GB at P6), one
cell's fine maps alive at a time in the beam step, and the caches of 1.2. The limit of 2 GB per process
holds on every preset at the fovea (55 cells; largest run 1.35 GB), so four processes at 6 mm need 5.4 GB.
It does not hold for a 6 mm field on the disc as dense arrays (134 cells: 0.57 GB each on P6). Most cells
of most fine pixels are empty, so an implementation may keep each cell's arrays cropped to the box that
holds its lumen, or sparse; no result may depend on how they are stored, and a scene whose dense arrays
would pass 1.2 GB has to be stored that way.

**A data set of 10,000 scans** (the attack's fault 15; eye 8 s as timed there, network 5 to 10 s at 3 mm by
the capillary specification and taken as four times that at 6 mm, scene and acquisition from the table,
labels from the export prototype until T-A17 has measured them):

| | 3 mm | 6 mm |
|---|---|---|
| eye, network, scene, one acquisition, labels: seconds per scan with one scan per scene | 8 + 5 to 10 + 15 to 26 + 2 to 4 + 6 to 10 = 36 to 58 | 8 + 20 to 40 + 75 to 114 + 3 to 10 + 11 to 28 = 117 to 200 |
| CPU hours per 10,000 scans, one scan per scene | 100 to 160 | 325 to 555 |
| the same with four scans per scene | 40 to 70 | 110 to 220 |
| days in four processes (7.2), one scan per scene | 1.0 to 1.7 | 3.4 to 5.8 |
| files; size | about 8 per scan and 9 in the harness folders: 170,000; of the order of 15 GB | the same count; of the order of 30 GB |

One scan per scene, the default, buys a new eye for every picture at the price of eye, network and scene;
several scans per scene vary the instrument on the same anatomy at a tenth of the cost per picture.
