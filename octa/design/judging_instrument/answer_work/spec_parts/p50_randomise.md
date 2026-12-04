## 5. Randomisation

### 5.1 The settings of an acquisition

{{V1 936 948}}
        motion: float = 1.0          # factor on the rates of events and strips and on their offsets
{{V1 950 953}}

### 5.2 Reflectance (export)

With u, v the place of an A-scan in the field from -1 to 1, and Lr the log10 of the reflectance there:

    Lr = signal - vignette x clip((u^2 + v^2) / 2, 0, 1)^2
                - tilt x clip((u cos a + v sin a + 1) / 2, 0, 1)
                + least over the floaters of -depth x exp(-((p / length)^2 + (q / width)^2) / 2)

where p, q are u, v turned by the angle of the floater about its centre; each floater has a centre uniform
in (-0.9, 0.9)^2, a length uniform in (0.1, 0.6), a width in (0.04, 0.2), an angle in (0, pi) and a depth in
(0.15, 0.7), from its own stream. Sizes and shapes are assumed (export).

Lr acts twice. The static noise is multiplied by g = max(0.55, 1 + 2.164 Lr) (3.9). The flow F and the
tail T of every volume are multiplied, before the merge, by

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
of its distribution function). Then they are used. `amount` enters every setting in one of three ways, and
the table says which: a rate is applied as `u < rate x amount`; a size that is added is `amount x size`; a
factor is `factor^amount`. So a seed is the same scan at every `amount` and in both populations, only
weaker or with fewer of its artifacts, an artifact that a seed has at `amount` 0.5 it has at 1, and
`amount` 0 is the nominal scan (the export prototype promises this and breaks it for 32 and 39 of 200
seeds, because its Poisson and gamma calls take a varying number of values).

| Setting | Drawn as | How `amount` enters | Source |
|---|---|---|---|
| `signal` | normal, SD 0.10, cut at -0.35 and +0.20 | times `amount` | Gao 2016: signal strength 900 to 1220 round 1067 |
| `display_gain` | log-normal, SD of the logarithm `display_gain_sd` of the preset: 0.034 (A3, A6), 0 (T3, T6: the white is per picture, 3.11), 0.063 (P3, P6) | to the power `amount` | F (export designer): plateau of wide vessels between pictures of one device, SD of the logarithm 0.034 (ROSE-1, all 39 scans), 0.063 (AROMA), 0.013 (OCTAGON) |
| `speckle` | log-normal, SD of the logarithm 0.10 | to the power `amount` | F (export designer): grain of wide vessels between pictures, 0.075 (ROSE-1) to 0.136 (AROMA) |
| `background` | log-normal, SD of the logarithm 0.15 | to the power `amount` | A, new, untested: the engineering judge found zone level and share of black pixels to vary too little on Triton (0.55 and 0.60 of the real SD) |
| `black_shift` | normal, SD 0.01 V | times `amount` | A, new, untested: the same finding |
| `defocus_um` | with the rate of the population: uniform 3 to 10 um, one in six uniform 10 to 20 um | the rate | rates below; size assumed (export) |
| `tilt`, `tilt_angle` | with the rate: uniform 0.05 to 0.30; angle uniform | the rate | rates below; size assumed |
| `vignette` | fields above 4 mm only: with probability 0.3 uniform 0 to 0.2 | the rate | A |
| `floaters` | Poisson with mean -ln(1 - rate x `amount`) | in the mean | rates below; shapes assumed |
| `blinks` | 1 with probability 0.099 | the rate | Abu-Yaghi 2022: blink artifact in 9.9 % of scans |
| `motion` | gamma with shape 1.5 and mean 1 | times `amount` | F (export designer): counts of bright lines in OCTAGON are over-dispersed (mean 0.56, variance 0.91 at 6 mm) |
| `tails` | 1 + (normal with SD 0.11), not below 0 | the deviation from 1 times `amount` | F (export designer): Edmond, 80 pairs, quartiles 0.52 and 0.66 round 0.61 |
| `processing` | 1 | - | not varied |

**The speckle setting does not move the plateau.** The picture is in units of V of its own acquisition:
it is divided by `plateau_gain(preset, speckle)` (3.7, 3.11), so that a scan with more speckle has grainier
vessels and the same plateau. In version 1 the plateau gain came from the preset alone, and a setting that
the export design had made for a speckle of mean 1 moved the brightness of wide vessels behind a fixed
white: an SD of the logarithm of 0.045 from this setting alone and 0.067 with `display_gain`, against the
real 0.034, 0.013 and 0.063 that the table quotes (the attack's fault 10; arithmetic checked: the plateau
gain of 8 looks is 1.60, 1.74, 1.92 at speckle 0.82, 1, 1.22 x 0.45).

Rates of scans with the artifact: `population="healthy"` defocus 0.022, tilt 0.039, floaters 0.039 (Abu-Yaghi
2022, Table 1: 181 healthy eyes, Triton 4.5 mm); `population="clinic"`, fields up to 4 mm: 0.190, 0.073,
0.153; above 4 mm: 0.271, 0.368, 0.326 (grades above 0 in AROMA: 137 scans of 3 mm, 144 of 6 mm, patients
and controls). The default is "healthy". `amount` lies in 0 to 1 (else `ValueError`); 0 gives `Acquisition()`
with `motion` 0. `only` keeps the named settings and leaves the others at their nominal value; a name that
`Acquisition` does not have raises.

What is varied beyond the export prototype: the level of the background and the black level (both
untested). What is repaired: the order of the draws; events in both volumes and strips (3.5), where the
prototype drew none along columns in 180 pictures; the brightness of PLEX scans (5.2); the plateau under
the speckle setting. The fixation offset and the side of the eye are drawn by the data set command, not
here (section 7): they belong to the scene.

Target for the spread, V1 (engineering judge's method, with the eyes counted as the real pictures are):
one randomised acquisition at `amount` 1 of each of at least 30 eyes of the capillary model (the report
eyes; as many as there are real pictures of the device where that is fewer); the SD of each of nine
statistics over the rendered pictures divided by the SD over the real pictures of the device lies between
0.67 and 1.5: median grey, 99th percentile, mean grey and share of black pixels in the core of the zone,
sharpness (gradient over contrast), share of the power beyond 0.25 cycles per pixel, banding of rows, line
events per picture along rows and along columns. Version 1 asked for 60 acquisitions on "at least four
eyes"; the real SD of most of the nine holds what differs between eyes, and four eyes estimate that with
three degrees of freedom (a 95 % range of 0.27 to 1.77 for a ratio of SDs), so the target would have
passed or failed by the draw of the eyes (with a true ratio of 1 it lies in 0.67 to 1.5 in 63 % of
the trials). With 30 eyes and 36 to 109 real pictures it does so in 97 to 99 % of the trials. The export
prototype was about right in seven of the nine on A3 and in two of the first seven on T3 and on P3
(engineering judge). Nothing of this was run in this chain.
