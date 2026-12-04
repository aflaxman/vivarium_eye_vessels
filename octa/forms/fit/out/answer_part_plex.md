### 3.3 PLEX Elite (AROMA graded Good, 6 fit scans, tracer layouts): thin, and not numbers for a preset

Stage 1 left the PLEX Elite at layouts with one lumen. Made here: the curve from ridge excess to lumen for the
PLEX preset, layouts with lumens from widths for 6 fit and 6 check scans, real statistics of 24 scans, a design
on the 6 fit scans (48 renderings per form). No planted truths (no time).

| fit | form | cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px + | looks_max | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|---|---|
| declared | W-D17 | 2.68 | 0.23 [0.15, 0.33] | 0.20 [0.20, 0.38] (box) | 7.2 [3.3, 20] | 0.06 [0, 0.37] | 4 [4, 9.8] (box) | 3 (2.34, 2.44, 2.68) |
| | W-I1 | 2.96 | 0.22 [0.15, 0.31] | 0.20 [0.20, 0.33] (box) | 8.3 [0, 20] | 0.06 [0, 0.18] | 4 [4, 14] (box) | 3 (2.52, 2.75, 2.96) |
| | W-light | 3.33 | 0.22 [0.17, 0.36] | 0.20 [0.20, 0.21] (box) | - | 0 [0, 0.10] | - | 3 (4.16, 3.43, 3.33) |
| | LN-D17 | 6.60 | 0.21 [0.12, 0.24] | 0.20 [0.20, 0.32] (box) | - | 0.06 [0, 0.24] | (8) | - |
| limit held | W-D17 | 3.50 | 0.15 [0.15, 0.25] (box) | 0.20 [0.20, 0.25] (box) | 13.4 [4.3, 20] | 0 [0, 0.14] | (8) | 3 (3.06, 3.26, 3.50) |
| | W-I1 | 3.69 | 0.16 [0.15, 0.28] | 0.20 [0.20, 0.22] (box) | 11.1 [0, 20] | 0 [0, 0.11] | (8) | 3 (3.17, 3.58, 3.69) |
| variant | W-D17 | 0.93 | 0.15 [0.15, 0.25] (box) | 0.20 [0.20, 0.30] (box) | 13.2 [0, 20] | (0) | (8) | 3 (1.51, 1.13, 0.93) |
| | W-I1 | 1.19 | 0.16 [0.15, 0.27] | 0.20 [0.20, 0.54] (box) | 11.1 [0, 20] | (0) | (8) | 3 (1.79, 1.51, 1.19) |
| | W-light | 2.98 | 0.23 [0.17, 0.34] | 0.20 [0.20, 0.27] (box) | - | (0) | - | 3 (4.11, 3.42, 2.98) |
| | LN-D17 | 4.06 | 0.21 [0.12, 0.24] | 0.23 [0.20, 0.30] | - | (0) | (8) | - |

- **Under every form the constant lies on the lower edge of its box (0.20) and the CV at or near its lower
  edge (0.15 to 0.23): the fit wants to leave the box**, away from the published 0.55 and from the raw range of
  a complex difference with four repeats (0.41 to 0.46); the renderer update on networks has 0.44 and 0.30.
  **These are not numbers for a preset.**
- What the layouts lack for this device, each a hypothesis: the PLEX slab is 140 um deep and holds three
  beds, and a layout puts every line at one depth, so that lines which cross at different depths in the real
  picture are one lumen here and real ridges are brighter over the plateau than any constant of the box
  gives; the tracer's bias adds its factor of 1.3 to 2; the display has a local background and a removal of
  row offsets, which change what "over V" means; six scans.
- What carries over all the same: the log-normal form is the worst again (6.6 against 2.7 to 3.3; 4.1 against
  0.9 to 3.0); D17 and I1 are within 0.3 of each other in cost; the edge of wide vessels is 4.3 to 6.1 um too
  sharp (1.1 to 1.5 SD of 4.0 um); P is not decided (costs within 0.6; the start value 3 stays).
