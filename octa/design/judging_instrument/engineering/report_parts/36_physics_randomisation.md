### 3.6 Randomisation for training data

`randomise(preset, rng)` returns a changed preset and strengths. One scan in ten is clean (every artifact off). In the others it draws 19 things:

| what | drawn as | source the design names |
|---|---|---|
| signal strength of the scan | N(0, 140) in the unit of Gao 2016, cut at -350 and +250 | Gao 2016, 16 healthy scans |
| noise; speckle; line noise | x U(0.5, 1.6); x U(0.6, 1.4); x U(0, 3) | quartiles over real pictures (fitted) |
| replica; removal; residual | x U(0, 1.5); the device's in two of three, else none; U(0, 0.8) | copy measure over devices (fitted) |
| motion | off in 30 %, else x lognormal(0, 0.8) | Li 2018 |
| blink | x U(0, 2) on rates of 0.01 to 0.05 | Kamalipour 2021, Abu-Yaghi 2022 |
| vignetting; tilt; shadows | U(0, 80) at 3 mm; N(0, 40); 15 % of scans | rates published, sizes assumed |
| defocus; doubling of merged volumes | 20 %, U(0, 15) um; 10 %, 10 to 40 um | assumed (2 % doubling published for healthy eyes) |
| beam; smoothing; display white, gamma, black | x U(0.9, 1.4); +- 0.12 px; x U(0.8, 1.25), U(0.8, 1.2), + U(0, 0.03) | assumed; quartiles of real pictures; Kreitner 2024 |

Engineering remarks. The caller passes the generator, so the seeding of a data set is the caller's work. There is no knob for "how much". Because beam, smoothing and display are changed in the preset, the labels that depend on the instrument (visible, the policies, kind, bed) need a new response table for nine scans in ten (25 to 31 CPU s at 3 mm by the prototype's own path, 10.5 without the Otsu step that the table does not use; section 3.4), or are drawn with the table of the nominal preset and then differ from the picture by -3.5 to +2.8 um in the width of a 6 um vessel (three draws, `out/misc_physics.json`).

**Spread of 60 randomised acquisitions against real pictures of the same device** (AngioVue 3 mm only, because one acquisition costs 19.6 CPU s; `tools/randomise_run.py`: 30 draws on each of two networks, superficial slab; the statistics, the rule for "too narrow" and "too wide" and the caveat on two eyes against many are those of section 4.6; real pictures: the 39 ROSE-1 superficial images, measured and not shown).

| statistic | real: median (SD) | thin volume: median (SD) | SD rendered / SD real |
|---|---|---|---|
| median grey | 46 (6.2) | 25 (9.9) | 1.61 too wide |
| 99th percentile of grey | 210 (8.3) | 196 (35) | 4.24 too wide |
| mean grey in the core of the zone | 2.69 (2.13) | 0 (0.07) | 0.03 too narrow |
| share of black pixels in the core of the zone | 0.545 (0.205) | 1.00 (0.011) | 0.06 too narrow |
| sharpness (gradient over contrast) | 0.123 (0.0096) | 0.102 (0.0101) | 1.05 about right |
| share of power beyond 0.25 cycles per pixel | 0.138 (0.024) | 0.054 (0.041) | 1.72 too wide |
| banding of rows | 2.46 (0.43) | 1.75 (0.48) | 1.13 about right |
| line events along rows per picture | 0.23 | 0.38, in 22 % of pictures | 1.7 times as many |
| line events along columns per picture | 0.36 | 0.47, in 27 % of pictures | about right |

- **Brightness varies too much.** The white point is drawn x U(0.8, 1.25) and gamma U(0.8, 1.2); the 99th percentile of grey then moves four times as much as the real pictures differ, and the median 1.6 times.
- **Line events are in both directions at about the real rate**, because the second volume is acquired with the fast axis turned. The export prototype has none along the columns.
- Sharpness and banding vary about as the real pictures do; the share of fine grain varies 1.7 times too much (noise x U(0.5, 1.6) and smoothing +- 0.12 px act on it together).
- **The core of the zone is black in all 60 pictures**, and that is not the randomiser: it is black at nominal settings too, with the designs' layers and with the prototype's own `LayerModel` (mean grey 0.00, real 2.69; log, 03:55). At the centre of the pit the superficial slab has no thickness, so no noise voxel falls into it. The export prototype, whose background has a fitted profile across the pit, gives 5.5 there.
- One draw in ten is "clean", every artifact off: 6 of the 60.
