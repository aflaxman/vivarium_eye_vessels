## 8. As it would enter the specification

Kinds of evidence: **F** fitted here on pictures (the data named), **R** from the raw volume (the amendment of
19:05), **P** published, **K** kept as the specification has it because these pictures do not decide it.
`out/presets_fitted.json` holds every fit with its intervals.

### 8.1 Decisions

| decision | entry | evidence |
|---|---|---|
| D4, law of a look | **the mean of P Weibull variates (I2) replaces the log-normal law** | R; F on the AngioVue (the log-normal form has the highest cost in every fit, 9.3 against 3.0 to 5.0 and 4.3 against 2.4 to 3.2, and is told from a Weibull truth in planted cases). On the Triton the pictures cannot tell the two laws (planted cost 0.13, 0.24) |
| D17, count of looks of a thin lumen | **open: D17 and I1 both stay candidates, each with its own numbers; the form that follows the light is not adopted** | F: the cost does not tell D17 from I1 on any device (planted); the statistics kept out do not return a planted form on regions or on scans. Directions that must not be read as a verdict: I1 is nearer on the Giarratano check regions; ROSE-1's check scans are mixed; OCTAGON's show nothing; with 14 um along depth the AngioVue's fit scans prefer D17 and its check parts take that back (4.6). The light's form fits no better, runs to the edges of its boxes (Triton CV 0.60 and B 0.20; AngioVue B 0.11 to 0.17) and leaves V over W 1.1 to 1.3 SD high on ROSE-1; its tail under a capillary is not pinned (interval 0 to 0.4) |
| D3, overlap law | **kept; the published constants stay** | P; F does not contradict them (below) |
| D5, beam 8.6 um | kept for the AngioVue; **open for the Triton** | probe (not a fit): the Triton's ridges take their real width at about 12.5 um of beam on tracer layouts, about 10 um after the tracer's 1.3 um is taken off |
| `looks_max` | **8, K: a number of the device's output that these pictures do not decide** | F: interval = its box on both devices; planted 8 came back as 10 to 13 |
| `speckle_depth_um` | **K / R: not decided by pictures** | F: interval = its box; minimum at 0. With the raw volume's 14 um the AngioVue's D17 fits its fit scans nearly as well (cost + 0.6 to 0.9) with a CV of 0.37 to 0.42 and I1 does not (cost + 5.0 to 5.8); on the check parts that difference is gone (4.6). 4.2 um on the Triton changes nothing |
| `smooth_px` | **the presets' values stay (0.50 and 0.55); it is not to be fitted on the edge of wide vessels** | F: sections 3 and 5.3 |
| D8, the tail's weight by calibre | **R only; not fitted here** | acts in a superficial picture only under the light's form, where its two numbers are not pinned; the deep slab was not rendered |
| the floor, `scale_per_um` | **no law of the instrument; a cut does not replace it in the family of 3.9. AngioVue: something must grow with the tissue, 0.016 is too strong. Triton: the family with one scale is right on vessel-free tissue; `scale_per_um` stands in for content between the lines that layouts lack** | F: section 7 (six scans a device, one seed: a finding, not a fit) |

### 8.2 The numbers, per device and export

**`angiovue_3mm`, exports `rose1` and `giarratano`** (fitted on 10 of the 20 fit scans of the ROSE-1 training folder,
tracer layouts, numbers only, and on Giarratano regions 1 to 21, hand layouts; checked on regions 22 to 30 and on
the 10 ROSE-1 check scans):

| field | with D17 | with I1 | status |
|---|---|---|---|
| law, `speckle_pairs` | I2, P = 1 | I2, P = 1 | F: P 2 or 3 cost 1.2 to 4.9 more (under I1 only at the preset's smoothing) |
| `speckle_cv` | **0.52** [0.32, 0.60] | **0.50** [0.30, 0.55] | F, variant (smoothing at the preset's); inside the raw range 0.37 to 0.77. With the smoothing free: at the edge of the box (0.90) and 0.54 [0.32, 0.83]. With 14 um along depth: 0.37 [0.31, 0.44] |
| `overlap_b` | 0.23 [0.12, 0.43] fitted; **0.32 (published) stays** | 0.19 [0.11, 0.40] fitted; **0.32 stays** | F on tracer layouts, which read the constant low by a factor of 1.3 to 2: 0.24 to 0.46 after that. Moves by a factor of 1.3 to 1.7 per um of the lumen given to a traced line |
| `looks_max` | 8 | 8 | K (free, D17 goes to 4, the edge of the box) |
| `speckle_depth_um` | 0 or the raw volume's (then CV 0.37) | 0 | K / R |
| `smooth_px` | 0.50 | 0.50 | K: on hand layouts the ridges are right at the preset's under I1 (+0.2 um as `vl` stands, -0.25 um fitted) and 0.9 um narrow under D17 |

**`triton_3mm`, export `octagon`** (fitted on 10 of the 24 OCTAGON fit eyes, tracer layouts; checked on the 12 check
eyes):

| field | with D17 | with I1 | status |
|---|---|---|---|
| law, `speckle_pairs` | I2, P = 3 | I2, P = 3 | R; the pictures do not decide P (3 lower than 1 by 0.4 to 0.9 with the smoothing free, level in the variant) nor the law |
| `speckle_cv` | **0.30** [0.23, 0.36] | **0.28** [0.20, 0.35] | F, variant; inside the raw range 0.25 to 0.39. With the smoothing free (+0.15 to +0.20 px): 0.48 [0.33, 0.60] and 0.42 [0.31, 0.60], above the raw range, and the check eyes then lose the cut and the dimmest tenth of ridges |
| `overlap_b` | 0.59 [0.40, 0.80] fitted; **0.50 (published) stays** | 0.48 [0.29, 0.77] fitted; **0.50 stays** | F on tracer layouts (low by a factor of 1.3 to 2 if the AngioVue's bias carries over) |
| `looks_max` | 8 | 8 | K |
| `speckle_depth_um` | 0 to 4 | 0 to 4 | K / R: no effect |
| `smooth_px` | 0.55 | 0.55 | K: the tracer layouts ask for + 0.13 px, of which + 0.07 px is the tracer's; the rest is better given to the beam (probe) |

**`plex_3mm`, export `aroma`**: no entry. Six fit scans on tracer layouts with one depth; under every form the
constant and the CV lie on the lower edges of their boxes (0.20; 0.15 to 0.23) and nothing fits the check scans
(sections 3.3, 4.5). The preset keeps what it has (published 0.55; the update's numbers), marked as not fitted
on real layouts. What carries over: the log-normal law has the highest cost there too.

### 8.3 What a preset must not claim

1. That the pictures chose its count of looks.
2. That `looks_max`, `speckle_depth_um` or the tail's weight were fitted on pictures.
3. That `smooth_px` is pinned by the edge of wide vessels, or by the width of ridges on a tracer's layout
   (which is 1.3 um narrower than on a hand layout of the same region).
4. That its overlap constant is a constant of the device to better than a factor of 2: it moves by a factor
   of 1.3 to 1.7 per um of the lumen given to a traced capillary, and by 1.3 to 2 with the kind of layout.
5. That its CV was fitted free of the smoothing: 0.1 to 0.25 of CV hangs on what the soft edge is taken for.
6. That it gives the continuity of a real bed on a tracer's layout: at equal length of line every form is too
   open on the Triton (closed share 0.05 to 0.12 for 0.16) with 2 to 4 SD too many free ends.
7. That "as beaded as real" is one thing: the judge's beading (in the cost) is met where the beading along
   strands is 3 to 6 SD too high (Triton) or right (ROSE-1).
8. That the grain of wide vessels is known to 0.02: ROSE-1's is 0.097 on the fit scans and 0.116 on the check scans.
9. That `scale_per_um` is physics, or that a mask or a black point would do its work in the family of 3.9.
