## 8. Pictures

Eyes 6001 to 6004; before (the delivered refined prototype), now (my builds with the bed by rule 3.6) and a PROBE that is no model (my build with no bed of the nerve fibre layer); superficial slab. Renderer: `octa/round3/render_v1`, unchanged, forms all and loss, noise seeds 1 and 2; measured with judge B's `pic_measure.py`, unchanged. Real: judge B's own measurements of 36 OCTAGON scans (Triton) and 37 AROMA scans graded Good (PLEX Elite). AngioVue: the harness of the macula study, quick mode, noise seeds 1 and 2; its real values are numbers of the ROSE-1 training folders. A cell is the mean of the two acquisitions, eye by eye; "noise" is the mean absolute difference between two acquisitions of one network. On the PLEX Elite form loss is form all in this renderer; on the Triton form loss moves before and now alike (`pictures/jm_pic_rows.md`). The instrument is being fitted again elsewhere, so rows are read at equal length of line and nothing is decided by how bright a thin vessel looks.

### At equal length of line (the cut that leaves 15, or 14, mm/mm2 of crest line)

| Device, quantity | Real | Before, eyes 6001 to 6004 | Now | Probe without the bed | Now less before (mean) | Noise | Verdict |
|---|---|---|---|---|---|---|---|
| Triton, closed share of the dark ground | 0.158 (0.092 to 0.206) | 0.353, 0.433, 0.395, 0.401 | 0.346, 0.391, 0.401, 0.402 | 0.315, 0.366, 0.378, 0.366 | -0.010 | 0.015 | unchanged; all miss alike. The bed, old or new, adds 0.03 to 0.04 over no bed |
| Triton, share of line in short pieces between two forks | 0.311 (0.272 to 0.348) | 0.443, 0.449, 0.487, 0.447 | 0.440, 0.447, 0.453, 0.444 | 0.447, 0.472, 0.502, 0.457 | -0.010 | 0.026 | unchanged |
| Triton, alignment between strands | 0.069 (-0.150 to 0.219) | -0.160, -0.171, -0.200, -0.104 | -0.163, -0.146, -0.173, -0.129 | -0.123, -0.147, -0.205, -0.109 | +0.006 | 0.035 | unchanged |
| Triton, free ends per mm of line | 24.7 (21.6 to 26.3) | 22.4, 21.3, 21.1, 20.3 | 22.7, 20.7, 19.9, 20.1 | 22.7, 20.9, 20.5, 20.0 | -0.4 | 0.3 | unchanged (farther by a hair) |
| PLEX Elite, closed share | 0.088 (0.062 to 0.124) | 0.301, 0.280, 0.326, 0.302 | 0.279, 0.246, 0.304, 0.310 | 0.310, 0.295, 0.309, 0.301 | -0.017 | 0.021 | unchanged; all miss alike |
| PLEX Elite, links | 0.303 (0.260 to 0.344) | 0.424, 0.395, 0.437, 0.402 | 0.416, 0.375, 0.423, 0.406 | 0.427 and 0.411 (two eyes) | -0.010 | 0.018 | unchanged |
| PLEX Elite, alignment | -0.095 (-0.166 to 0.150) | -0.184, -0.120, -0.145, -0.154 | -0.172, -0.059, -0.060, -0.156 | -0.185 and -0.155 (two eyes) | +0.039 | 0.051 | unchanged |
| PLEX Elite, free ends per mm | 19.6 (18.1 to 21.2) | 20.2, 20.3, 19.9, 19.3 | 20.0, 20.8, 19.8, 19.2 | 20.0, 20.4, 19.5, 19.0 | 0.0 | 0.4 | unchanged |
| AngioVue (harness), closed share | 0.089 +- 0.035 | 0.319, 0.331, 0.302, 0.320 | 0.257, 0.325, 0.307, 0.303 | 0.233, 0.291, 0.261, 0.299 | -0.020 | 0.023 | unchanged (eye 6001 alone moves by the harness's own limit, -0.062); all miss alike |
| AngioVue, links at 14 mm/mm2 | 0.312 +- 0.026 | 0.426, 0.431, 0.458, 0.416 | 0.385, 0.431, 0.456, 0.419 | 0.420, 0.423, 0.463, 0.419 | -0.010 | 0.012 | unchanged |
| AngioVue, alignment between strands (0.3 W) | 0.187 +- 0.105 | -0.200, -0.199, -0.154, -0.188 | -0.114, -0.188, -0.142, -0.166 | -0.160, -0.189, -0.171, -0.186 | +0.033 | 0.026 | nearer to real by a hair (eye 6001 +0.086) |
| AngioVue, tracer's free ends per mm (0.25 W) | 10.1 +- 4.4 | 6.67, 7.92, 9.62, 8.70 | 5.80, 7.17, 8.10, 8.36 | 8.00, 9.04, 10.45, 9.49 | -0.87 | 0.28 | **farther from real** in all four eyes: the old bed took 1.0 per mm off what no bed has, the new one takes 1.9 |

### Straight lines aimed at the fovea on circles ("the bed should not add any")

| Count | Real | Before | Now | Probe without the bed | Now less before; now less probe (means) | Noise | Verdict |
|---|---|---|---|---|---|---|---|
| Triton, straight lines aimed at the fovea per circle, all crossings (spokes.py through pic_measure) | 2.50 (1.25 to 3.50) | 6.38, 6.75, 9.12, 6.62 | 6.75, 6.75, 9.25, 6.50 | 6.50, 6.38, 9.12, 6.62 | +0.09; +0.16 | 0.62 | all miss alike; the bed adds none that the count can tell |
| PLEX Elite, the same | 2.25 (1.40 to 3.50) | 5.75, 5.25, 7.75, 5.25 | 5.88, 5.62, 8.38, 5.50 | 5.88, 5.38, 8.25, 5.38 | +0.34; +0.12 | 0.58 | all miss alike; inside the noise (one acquisition alone had shown +0.62) |
| Triton, straight vessels aimed at the fovea among those that stand out | 2.00 (1.00 to 3.12) | 4.50, 5.25, 6.12, 4.88 | 4.12, 4.88, 6.00, 4.50 | 5.00, 5.50, 6.62, 4.75 | -0.31; -0.59 | 0.69 | unchanged |
| AngioVue, spokes among all crossings, sum of four circles (spokes.py) | 9.2 | 27.0, 26.5, 36.5, 25.0 | 26.0, 27.0, 38.0, 24.0 | 27.5, 26.5, 35.5, 25.5 | 0.0; 0.0 | 2.2 | all miss alike; unchanged |
| AngioVue, straight radial lines among all crossings, sum of four circles (mycount.py) | 4.9 | 15.5, 17.5, 25.5, 20.0 | 16.0, 18.0, 25.0, 20.0 | 14.5, 15.5, 23.5, 20.5 | +0.1; +1.2 | 3.8 | all miss alike; unchanged |

### Not at equal length (they hang on how bright the renderer draws a thin vessel; given, not decided by)

Length of crest line at 0.4 W in the ring, Triton: 15.3, 13.8, 12.8, 13.4 before, 16.0, 14.4, 13.6, 13.8 now, 13.7, 12.8, 12.1, 12.9 without the bed (real 11.4; noise 0.1): the new bed shows 0.6 mm/mm2 more line than the old one and 1.6 more than no bed. PLEX: +0.2. Closed share at the fixed cut 0.4 W, Triton: +0.039 (noise 0.019; real 0.030, before 0.24 to 0.37). AngioVue, length of line at 0.5 W: +0.3 mm/mm2 (real 7.6; now 7.3 to 8.4).

### The look

Sheets: `sheets/look_triton_3mm_whole.png`, `look_triton_3mm_nasal_zoom.png`, `look_plex_3mm_whole.png`, `look_plex_3mm_nasal_zoom.png` (a real scan, before, now, the probe; four eyes; the zoom is the part 0.45 to 1.45 mm nasal of the fovea, 1 x 1 mm). No ROSE picture is in a sheet. **I looked at them myself, and I am an AI vision model: this is weak evidence, and no person and no panel has seen them.** Triton, enlarged at the nasal edge: in eye 6001, the densest of the four (7.7 mm/mm2 of bed in the ring), the new bed is a patch of fine straight parallel streaks along the fibres at an even pitch with faint rungs across them; the old bed was a tangle of wavy lines there, the probe shows the superficial mesh alone, and none of the eight real crops beside them has anything so regular. In eyes 6002 to 6004 (4.9, 4.5 and 2.9 mm/mm2) I cannot tell now from before with any confidence. At the size of the whole field the streaks can be found at the nasal edge of eyes 6001 and 6002 by one who knows where to look. PLEX Elite: before, now and probe cannot be told apart, enlarged or whole. **So the bed is a tell where it is dense and the device is sharp, and not elsewhere**; a 6 mm field, which holds 15 to 35 mm/mm2 of it nasally, was not rendered and would show it more.
