## 7. The floor between the lines

**Question.** With real layouts: what does the real floor need, place by place as the slab thickens, and does
the model's own black point, or a mask on weak signal, make the growth of grain that the renderer update put
into `scale_per_um`?
**Run** (`code/floor.py`; `out/floor__rose1__self_w.md`, `out/floor__octagon__self_w.md`; 6 fit scans each, form I1 with the
limit held, one seed). Places, the same pixels for the real picture and every rendering (the zone and its
centre from the real picture; thickness by the renderer's profile round the zone): **core** of the pit (no
tissue of the slab, no vessel); **slope** inside the zone from 0.7 of its radius (12 to 80 % of the slab, no
vessel); **edge** outside the zone up to 1.6 radii and **ring** (0.5 to 1.4 mm, the whole slab), both only
BETWEEN the lines: 25 um and more from every line of the layout, 30 um from a wide vessel. Mean and SD over each
picture's own W; black = share of pixels at grey 0 or 1.
Variants of the noise: none; the specification's family (3.9) with version 1's numbers, and with three times
the cells per um; the update's `vl` (fewer cells, a scale that grows, `scale_per_um`), and `vl` with the growth
off; a cut that leaves a quarter of a cell's values above zero where the family leaves half (a mask on weak
signal, or a black point inside the noise), with the cells rescaled; the display's own black point (noise
lifted by 0.03 V, black point 0.03 V).

| mean, SD, black | core | slope | edge, between lines | ring, between lines | SD slope / core | SD ring / core |
|---|---|---|---|---|---|---|
| **AngioVue (ROSE-1), real** | 0.030, 0.041, 0.38 | 0.087, 0.068, 0.06 | 0.118, 0.078, 0.02 | 0.121, 0.088, 0.03 | **1.65** | **2.12** |
| no noise (the lines alone) | 0.001, 0.006, 0.99 | 0.000, 0.000, 1.00 | 0.000, 0.002, 0.99 | 0.001, 0.004, 0.98 | | |
| 3.9, version 1's numbers | 0.025, 0.035, 0.44 | 0.049, 0.041, 0.12 | 0.066, 0.041, 0.02 | 0.068, 0.041, 0.01 | 1.17 | 1.18 |
| 3.9, cells per um x 3 | 0.025, 0.035, 0.43 | 0.073, 0.044, 0.03 | 0.096, 0.043, 0.00 | 0.099, 0.042, 0.00 | 1.27 | 1.21 |
| cut 0.25 (mask or black point in the noise) | 0.027, 0.037, 0.42 | 0.050, 0.042, 0.13 | 0.066, 0.042, 0.03 | 0.068, 0.042, 0.02 | 1.13 | 1.13 |
| cut 0.25, cells per um x 3 | 0.028, 0.037, 0.42 | 0.074, 0.045, 0.03 | 0.096, 0.043, 0.00 | 0.099, 0.043, 0.00 | 1.22 | 1.16 |
| the display's black point | 0.026, 0.035, 0.44 | 0.051, 0.042, 0.12 | 0.068, 0.043, 0.02 | 0.070, 0.042, 0.01 | 1.19 | 1.19 |
| `vl` with the growth off | 0.025, 0.035, 0.44 | 0.037, 0.038, 0.24 | 0.048, 0.040, 0.11 | 0.049, 0.039, 0.10 | 1.09 | 1.13 |
| `vl` (scale_per_um 0.016) | 0.025, 0.035, 0.44 | 0.069, 0.074, 0.20 | 0.120, 0.097, 0.07 | 0.131, 0.102, 0.06 | 2.12 | 2.92 |
| **Triton (OCTAGON), real** | 0.027, 0.039, 0.41 | 0.069, 0.067, 0.16 | 0.097, 0.078, 0.10 | 0.144, 0.098, 0.04 | **1.74** | **2.53** |
| no noise (the lines alone) | 0.001, 0.004, 0.97 | 0.003, 0.006, 0.82 | 0.006, 0.010, 0.67 | 0.010, 0.015, 0.57 | | |
| 3.9, version 1's numbers | 0.022, 0.037, 0.46 | 0.085, 0.069, 0.11 | 0.124, 0.073, 0.02 | 0.129, 0.070, 0.01 | 1.86 | 1.91 |
| 3.9, cells per um x 3 | 0.023, 0.038, 0.46 | 0.133, 0.077, 0.02 | 0.180, 0.075, 0.00 | 0.185, 0.072, 0.00 | 2.04 | 1.92 |
| cut 0.25 | 0.024, 0.039, 0.45 | 0.084, 0.070, 0.13 | 0.123, 0.074, 0.03 | 0.128, 0.071, 0.02 | 1.79 | 1.82 |
| cut 0.25, cells per um x 3 | 0.025, 0.040, 0.45 | 0.133, 0.078, 0.03 | 0.180, 0.075, 0.00 | 0.185, 0.073, 0.00 | 1.95 | 1.82 |
| the display's black point | 0.023, 0.038, 0.47 | 0.087, 0.072, 0.11 | 0.128, 0.075, 0.02 | 0.133, 0.073, 0.01 | 1.89 | 1.93 |
| `vl` with the growth off | 0.022, 0.037, 0.47 | 0.072, 0.065, 0.16 | 0.107, 0.071, 0.04 | 0.111, 0.069, 0.03 | 1.78 | 1.88 |
| `vl` (scale_per_um 0.008) | 0.022, 0.037, 0.47 | 0.100, 0.096, 0.14 | 0.184, 0.123, 0.03 | 0.200, 0.125, 0.02 | 2.63 | 3.40 |

1. **What the real floor needs.** The lines of a real layout leave nothing between them: 25 um from every line
   a rendering without noise is black (0.001 W on the AngioVue; 0.010 W on the Triton with its +0.2 px of
   smoothing). So all of the real level between the lines (0.12 W and 0.14 W in the ring) and all of its spread
   (0.088 and 0.098 W) has to come from the floor's model, or from vessels that no layout holds. Against the
   thickness the real level goes 0.03, 0.09, 0.12, 0.12 W (AngioVue) and 0.03, 0.07, 0.10, 0.14 W (Triton), its SD
   0.041, 0.068, 0.078, 0.088 and 0.039, 0.067, 0.078, 0.098, and its black share 0.38, 0.06, 0.02, 0.03 and 0.41, 0.16,
   0.10, 0.04: the SD of the full slab is 2.1 and 2.5 times that of the pit's core.
2. **A cut does not make the growth, in the specification's family.** A mask on weak signal (it thins the
   cells) and a black point (it moves the cut) are the same operation there: a Laplace value has an
   exponential upper tail, and both multiply that tail by a constant, so the shown value depends on (cells x
   share above the cut) alone. The rows say it: "cut 0.25" and "the display's black point" are the family's
   own rows to within 0.004 W. With one scale the SD of the ring is 1.1 to 1.2 times the core's on the
   AngioVue and 1.8 to 1.9 times on the Triton, whatever the cut and the number of cells; more cells raise the
   level and empty the black share and leave the SD where it is.
3. **A scale that grows does make it, and overshoots.** `vl` gives 2.9 times (real 2.1) and 3.4 times (real 2.5);
   between the lines of the Triton's ring it is 0.200 +- 0.125 W for a real 0.144 +- 0.098, and on the AngioVue's
   vessel-free slope it has 0.20 of black pixels for a real 0.06. It was fitted on networks to the measure of
   the whole ring (level 0.18 W there, which it meets on real layouts too: 0.181 for 0.176), not to the places
   between the lines.
4. **The two devices differ in where the growth is.** On the Triton the family with one scale is right where
   there is tissue and no vessel (the slope: 0.085 +- 0.069 for a real 0.069 +- 0.067; SD ratio 1.86 for 1.74), and
   short only between the lines of the ring (SD 0.070 for 0.098). So there the growth of grain from pit to
   ring is not a growth of the noise with the thickness: it sits where the vessels are. Hypothesis, as stage
   1 and the raw volume's note on I4 had it: the dim tail of the bed and capillaries that neither hand nor
   tracer draws. On the AngioVue the family is too smooth already on the vessel-free slope (SD 0.041 to 0.044
   for 0.068; ratio 1.2 for 1.65): there the noise itself needs a spread that grows with the tissue, or another
   law of a cell than one with an exponential tail (the raw volume's mask made its growth on voxels whose law
   is wide, CV 0.65 to 1.5; not tried here).
5. **For the specification**: `scale_per_um` is no law of the instrument, and a cut cannot replace it in the
   family of 3.9. On the AngioVue something does have to grow with the tissue where there is no vessel; the
   update's 0.016 does it too strongly (the ring's SD a sixth too high, its ratio to the pit's a third, three
   times the black pixels on the slope). On the Triton the family with one scale is right on vessel-free
   tissue, and `scale_per_um` there stands in for what lies between the lines of the ring and is not in a
   layout: with it the measure of the whole ring is met (level 0.181 for 0.176, grain 0.048 for 0.054) and the
   places between the lines are 0.06 W too bright; without it the ring's measure falls to 0.133 and 0.034. It
   should be kept only as long as the networks lack that content, and not be called noise. Nothing was fitted
   here: one seed, six scans, one form.
