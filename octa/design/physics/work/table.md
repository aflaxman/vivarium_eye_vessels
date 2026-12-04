**3 mm.** Real / rendered; = meets, ~ near, x misses (tolerances in `measured.json`).

| Quantity | AngioVue 3 mm | Triton 3 mm | PLEX 3 mm |
|---|---|---|---|
| grey of wide vessels (fitted by the display) | 190 / 183 = | 231 / 219 = | 189 / 187 = |
| zone background / grey of wide vessels: mean, superficial | 0.017 / 0 ~ | 0.022 / 0.016 = | 0.089 / 0.079 = |
| the same, deep slab | 0.102 / 0.117 = | 0.069 / 0.061 = | 0.048 / 0.05 = |
| zone background / grey of wide vessels: SD, superficial | 0.025 / 0 x | 0.032 / 0.024 = | 0.06 / 0.061 = |
| the same, deep slab | 0.073 / 0.079 = | 0.025 / 0.05 x | 0.053 / 0.051 = |
| background grain: autocorrelation at 1 px, deep | 0.433 / 0.35 ~ | 0.544 / 0.563 = | 0.475 / 0.496 = |
| grey level, median (pattern) | 46 / 27.5 ~ | 63 / 45.5 ~ | 43 / 28 ~ |
| capillary width at half height, median (um) | 23.7 / 24.1 = | 23.7 / 23.3 = | 25.3 / 25.0 = |
| edge of wide vessels, 20 to 80 % (um) | 14.5 / 13.3 = | 14.4 / 13.2 = | 15.7 / 14.0 = |
| peak of thin vessels / plateau | 0.64 / 0.669 = | 0.561 / 0.654 ~ | 0.643 / 0.633 = |
| brightness / plateau at apparent width 22-30 um | 0.678 / 0.728 = | 0.64 / 0.754 ~ | 0.711 / 0.699 = |
| vessel grain: SD / plateau | 0.159 / 0.193 = | 0.103 / 0.126 = | 0.198 / 0.228 = |
| vessel grain: autocorrelation at 1 px | 0.596 / 0.62 = | 0.622 / 0.81 x | 0.729 / 0.799 ~ |
| copy of wide superficial vessels in the deep slab / own contrast | -0.02 / 0.011 = | 0.074 / 0.116 = | 0.011 / 0.011 = |
| deep with superficial: correlation outside the zone (pattern) | 0.147 / 0.053 ~ | 0.252 / 0.266 = | -0.015 / 0.056 = |
| line events along rows per picture (16 scans) | 0.64 / 1 ~ | 0.78 / 1.50 ~ | 0.85 / 1.12 = |
| spectrum: rows against columns, high frequency | 0.963 / 0.965 = | 1.35 / 1.06 = | 2.95 / 1.53 ~ |

**6 mm** (predicted: only the scan pattern and the items of section 3 differ from 3 mm).

| Quantity | AngioVue HD 6 mm | Triton 6 mm | PLEX 6 mm |
|---|---|---|---|
| grey of wide vessels (fitted by the display) | 176 / 186 = | 221 / 214 = | 152 / 152 = |
| zone background / grey of wide vessels: mean, deep slab | 0.082 / 0.115 ~ | 0.06 / 0.055 = | 0.16 / 0.133 = |
| zone background / grey of wide vessels: SD, deep slab | 0.065 / 0.077 = | 0.022 / 0.043 x | 0.093 / 0.106 = |
| capillary width at half height, median (um) | 28.1 / 28.2 = | 27.3 / 27.6 = | 24.5 / 22.2 ~ |
| edge of wide vessels, 20 to 80 % (um) | 18.2 / 17.0 = | 19.4 / 19.2 = | 18.3 / 12.8 x |
| brightness / plateau at apparent width 22-30 um | 0.559 / 0.57 = | 0.521 / 0.535 = | 0.842 / 0.943 = |
| vessel grain: SD / plateau | 0.186 / 0.159 = | 0.146 / 0.107 ~ | 0.215 / 0.224 = |
| copy of wide superficial vessels in the deep slab / own contrast | 0.502 / 0.538 = | 0.034 / 0.183 x | 0.096 / -0.013 x |

**Bench tests against published numbers.**

| Test | Published | Rendered | Verdict |
|---|---|---|---|
| Su 2016: channels 8 / 12 / 24 / 32 um wide relative to 64 um | 0.768 / 0.837 / 0.934 / 0.945 | 0.735 / 0.831 / 0.928 / 0.948 | near |
| Su 2016: plateau at steps of 17.4 / 23 um relative to 11.5 um | 0.892 / 0.838 | 1.02 / 0.989 | misses |
| Mo 2016: apparent minus true width, mean (SD), um | 5.70 (3.20) | 6.52 (2.76) | meets |
| Mo 2016: smallest apparent width (um) | 11 | 15 | misses |
| the same two with the smoothing of the export off | 5.70 (3.20); 11 | 5.52 (2.07); 13 | near |
| Yao 2021: Otsu width minus lumen, PLEX 3 mm / 6 mm (um) | 4.70 / 4.20 | 6.04 / 6.65 | misses |
| Gao 2016: zone background at S = 767 / 917 / 992 / 1142 / 1217 relative to 1067 | 0.187 / 0.593 / 0.797 / 1.20 / 1.41 | 0.209 / 0.655 / 0.854 / 1.15 / 1.28 | near |
| Gao 2016: SD / mean of that background at S = 917 / 1067 / 1217 | 0.593 / 0.392 / 0.308 | 0.636 / 0.487 / 0.396 | near |
| Slab without vessels: signal and line events; mean grey of three presets | none | none; 5 / 15 / 26 | meets |
| Field without artifacts: picture equals the noise-free signal, artifact labels empty | yes | yes | meets |
| Same seed, same pictures; other seed, others; network untouched | yes | yes | meets |
| Label "visible" against the noise-free signal (Dice) | 1 | 0.91 | - |
