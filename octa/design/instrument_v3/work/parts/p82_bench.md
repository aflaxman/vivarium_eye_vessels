### 8.2 Bench (phantoms; no real picture)

`octa_measures.BENCH` holds the eight published numbers with their tolerances, and the phantoms and
readings by which a renderer is held against them: long straight round vessels side by side, level in a
flat retina, as a network of the exchange format (`parallel_vessels`: the vessels stand in the order of
their lumens from the smallest x), read as each study read its pictures. Version 2 had the bench of the
version 1 chain and said that work package 5 would run B1 to B5 once. That run is the last column: the
built core, with `angiovue_3mm` unless another device is named (the documentation step of the build;
`docs/validation.md` of the branch, section 7.3; confirmed to the last digit by the second review). A
bench number depends on which of smoothing, speckle and the processing of the software it is read with,
and the column says which.

| # | Target | Published | Tolerance | Thin | Export | The built core |
|---|---|---|---|---|---|---|
| B1 | Mo 2016: width between the steepest points (picture enlarged eight times) less the lumen, weighted to the lumens of that study (3.6 to 38.7 um, mean 14.2 um) | +5.7 um | +/- 0.8 um | phantoms +5.0 to +5.5 (E1); in the eye +5.1 | phantoms +6.2 to +6.6; in the eye +8.8 | +6.9 um without speckle (0.4 outside); **+5.9 um with speckle: met** (three seeds, pieces of 100 um); +6.3 um without speckle and without `smooth_px` |
| B2 | the same, slope against the lumen | none found | at most 0.1 um per um | -0.30 to -0.38 (E1) | -0.15 to -0.17 on phantoms | -0.14 without speckle, -0.24 with it, -0.07 without `smooth_px`: **not met** with the smoothing of the preset (a thin vessel is widened more than a wide one: +10.9 um at 3.6 um and +5.8 um at 38.7 um without speckle) |
| B3 | Su 2016: channels of 8, 12, 24, 32 um against 64 um, at a sampling step of 11.5 um | 0.768, 0.837, 0.934, 0.945 | +/- 0.05 | 0.710, 0.791, 0.898, 0.934 | 0.614, 0.721, 0.875, 0.924 | 0.713, 0.810, 0.919, 0.949 without `smooth_px` (the channel of 8 um 0.005 outside, the others met); 0.607, 0.714, 0.876, 0.922 with it (only the channel of 32 um met) |
| B4 | Su 2016: plateau of the 64 um channel at sampling steps of 17.4 and 23.0 um over that at 11.5 um | 0.892, 0.838 | +/- 0.05 | 0.988, 0.983 | 0.969, 0.935 | 0.984, 0.966 without `smooth_px`; 0.967, 0.929 with it. **Not met** |
| B5 | Yao 2021: Otsu width less lumen, 30 to 75 um, 10 um sampling, on a PLEX Elite (`plex_3mm`) | +4.7 um (4.0 to 5.4) | within 1 um | +3.8 clean, -1.0 with noise | +7.9, +7.7 | +5.8 um without speckle (0.1 outside); **+4.5 um with speckle and `processing` 0: met**; +2.2 um as the preset shows a picture: **not met** (the local background and the row offsets narrow a wide vessel in this reading, from +3.3 um at 30 um to +0.8 um at 75 um) |
| B6 | Gao 2016: mean background against signal strength (S 767 to 1217 over S 1067) | 0.55, 0.59, 0.80, 1.20, 1.41: the line of the paper with its floor below S of about 900 | +/- 0.05 | 0.20 to 0.27 at the low end, 1.21 to 1.34 at the high end | the line without the floor | not run: the core has no static noise and no reflectance (package 6; the line with the floor by construction, 3.9) |
| B7 | Gao 2016: SD over mean of the background at S 917, 1067, 1217 | 0.59, 0.39, 0.31 | +/- 0.1 | falling, but 0.76 to 1.66 at S 917 and 0.48 to 0.94 at S 1217 | 0.64 to 0.70, flat | not run; flat by construction: **not the chain** |
| B8 | flow response: a vessel whose red cells move at 0, 0.1, 0.3, 1 mm/s over the same vessel saturated (A3) | 0, 0.54, 0.90, 1.00 (the rule of 3.3) | +/- 0.03 | 0, 0.56, 0.92, 1.00 | 1.0 at every speed (reads none) | 0.000, 0.537, 0.901, 1.000: met; the rule read back through the chain, not a measurement |

What the bench says of the core. `smooth_px` stands for the blur of a living eye beyond the beam, which a
chip does not have: without it the law that was fitted on the chip gives the channels of the chip, the
thinnest a little low. The smoothing also adds to what widens a thin vessel more than a wide one. Speckle
narrows what Mo's rule reads of a wide vessel and leaves a thin one as wide, so with speckle the mean is
right and the slope is worse. Nothing was changed in the chain to meet a number of this table. The fit
reports the bench beside its statistics where a step moves it: B1 to B3 with step 1, B5 with step 4
(4.3). The Otsu reading takes 0.09 GB per mm2 of field (3.14).
