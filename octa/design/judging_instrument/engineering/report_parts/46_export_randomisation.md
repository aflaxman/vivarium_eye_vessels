### 4.6 Randomisation for training data

`randomise.draw(preset, seed, amount, population, only)` returns strengths; the preset is not touched, so one `Scene` serves every acquisition of an eye and the labels need nothing new. It draws ten things:

| what | drawn as | source the design names |
|---|---|---|
| signal strength (log10 of reflectance) | N(0, 0.10), cut at -0.35 and +0.20 | Gao 2016 |
| display gain; speckle | log-normal, SD 0.05; SD 0.10 | spread between real pictures of one device (fitted) |
| defocus | rate 0.19 (3 mm, clinic) or 0.02 (healthy); 3 to 10 um, a sixth 10 to 20 um | rates: AROMA grades, Abu-Yaghi 2022; size assumed |
| tilt; vignette (6 mm only); floaters | rate 0.07; -; rate 0.15, by a Poisson number | same; sizes and shapes assumed |
| blink | rate 0.10, a band of 3 to 12 B-scans | Abu-Yaghi 2022; width assumed |
| motion | gamma(1.5) with mean 1 on the rates of the preset | over-dispersed line counts in OCTAGON (fitted) |
| tails | N(1, 0.11) | Edmond, 80 pairs (fitted) |

`amount` in 0 to 1 scales every probability and size, `population` chooses between rates of healthy volunteers and of a clinic, `only` keeps single entries, `NONE` switches everything off. This is the more usable design. Its faults: the promise that a seed is the same scan at every setting does not hold (section 4.2); beam, display white and background level are never varied beyond the three scalar factors, and the black level, the grey-level count and the grain of the background stay fixed.

**Spread of 60 randomised acquisitions against real pictures of the same device** (`tools/randomise_run.py`: 30 draws at `amount` 1 with the "clinic" rates on each of two networks, superficial slab; nine statistics of `tools/spread_stats.py`, by one definition for real and rendered pictures, with seven checks on synthetic pictures; `out/spread_summary.json`). The number is the SD over the rendered pictures divided by the SD over the real pictures; below 0.67 I call the spread too narrow, above 1.5 too wide. The rendered pictures are two eyes and the real ones 36 to 137 eyes, so the comparison is hard on "too wide" and soft on "too narrow".

| statistic | AngioVue 3 mm (ROSE-1 superficial, 39) | Triton 3 mm (OCTAGON healthy, 36) | PLEX 3 mm (AROMA, all grades, 137) |
|---|---|---|---|
| median grey | 1.08 about right | 1.97 too wide | 6.27 too wide |
| 99th percentile of grey | 1.44 about right | 3.49 too wide | 2.91 too wide |
| mean grey in the core of the zone | 0.68 about right | 0.55 too narrow | 1.60 too wide |
| share of black pixels in the core of the zone | 0.38 too narrow | 0.60 too narrow | 1.05 about right |
| sharpness (gradient over contrast) | 0.92 about right | 0.97 about right | 1.45 about right |
| share of power beyond 0.25 cycles per pixel | 1.16 about right | 0.61 too narrow | 0.44 too narrow |
| banding of rows | 0.86 about right | 0.89 about right | 2.16 too wide |
| line events along rows per picture: real / rendered | 0.23 / 0.48 | 0.72 / 1.32 | 0.09 / 0.37 |
| line events along columns per picture: real / rendered | 0.36 / 0 | 1.81 / 0 | 0.18 / 0 |

- For AngioVue the spread is about right in seven of nine statistics. That is the device whose real pictures the designer had most of.
- **The brightness of PLEX pictures varies six times too much** (median grey 122 with an SD of 32; the 137 real pictures, of every quality grade, 43 with an SD of 5). The PLEX preset lets the flow signal follow reflectance (`flow_amplitude_coupling`), so the drawn signal strength of the scan scales the whole picture, where the device's exports are levelled. Triton: twice too much.
- Line events along rows are two to four times as frequent as in the real pictures, and none of the 180 pictures has one along the columns, where real AngioVue pictures have them as often as along rows (two volumes with crossed fast axes; the prototype draws lines from the first volume only). For Triton the real count of 1.8 per picture is two columns in nearly every picture, probably a frame of the export and not motion.
- Grain and zone core vary too little on Triton and PLEX: nothing draws the grain or the level of the background.
- With `population="healthy"` (Triton, against the same healthy OCTAGON pictures): brightness still twice too wide (1.89); line events along rows 1.28 per picture against 0.72, the same as with the clinic rates, because motion does not depend on the population; sharpness then varies too little (0.53), defocus being rare.
- The levels themselves (median grey 77 against 46 on AngioVue, 105 against 63 on Triton, 122 against 43 on PLEX with these networks) are the measuring judge's subject.
- Cost and memory of the run: 2.5, 1.5 and 1.2 CPU s per acquisition (superficial slab alone); the cache of a scene grew from 32 to 288 entries and the process from 574 to 2,180 MB in 30 acquisitions (AngioVue).
