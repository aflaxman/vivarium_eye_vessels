### (20) The deep slab: its two beds thinned; what removal leaves of a projection (second agent)

Hypotheses: (f, deep) the deep slab holds more line than a real one; (new) the removal of projections cuts
the deep lines where superficial flow lies over them.
Run: TD90 and TD80 (the beds 2 and 3 thinned without blind ends: 89 % and 74 % of their length, 41 and 35 of
47 mm/mm2 in the ring; `code/thin_kept.py`), VLB, lobules 6001. `code/deep_under.py` on 12 OCTAGON eyes: the
brightness of deep crest pixels by the superficial brightness at the same pixel. VLR: what removal leaves
of the projection added to the deep flow in situ.
Result, deep slab (AngioVue; real ROSE-1 / Triton; real OCTAGON):

| quantity | real | VLB (47 mm/mm2) | 41 mm/mm2 | 35 mm/mm2 |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.423 / 0.458 | 0.488 / 0.510 | 0.473 / 0.492 | 0.447 / 0.467 |
| length of line at 0.2; 0.4 W | 24.4; 16.1 / 26.1; 17.7 | 26.5; 19.9 / 26.2; 20.9 | 26.0; 19.0 / 25.4; 19.8 | 25.1; 17.2 / 24.1; 18.2 |
| rater's closed share | 0.049 / 0.192 | 0.630 / 0.695 | 0.521 / 0.573 | 0.335 / 0.328 |
| closed share at 15 mm/mm2 | 0.042 / 0.065 | 0.075 / 0.046 | 0.061 / 0.062 | 0.066 / 0.069 |
| beading | 0.251 / 0.210 | 0.203 / 0.190 | 0.206 / 0.196 | 0.217 / 0.203 |
| tracer: free ends per mm; links | 8.5; 0.64 / 6.1; 0.77 | 3.4; 0.87 / 3.3; 0.85 | 4.0; 0.85 / 3.7; 0.82 | 5.0; 0.84 / 4.6; 0.78 |
| alignment between strands | 0.060 / 0.115 | -0.187 / -0.173 | -0.178 / -0.210 | -0.209 / -0.208 |

Real deep crests are brighter under a bright superficial pixel (0.604 W) than under a dark one (0.536 W),
rank correlation +0.14; in the chain 0.61 and 0.61, correlation 0.00. VLR makes the deep slab worse (AngioVue:
closed share at 15 mm/mm2 0.106 to 0.149, cut 0.498 to 0.516; Triton 0.211 to 0.276, 0.526 to 0.545).
Verdict: **(f, deep) partly confirmed; the removal hypothesis refuted.** With three quarters of its length
the deep slab has the real brightness of its lines and the real curve of length against the cut on both
devices; on Triton the rater's number and the tracer's drawing come within one to two SDs of OCTAGON, on the
AngioVue half of the way. One network and one probe: a direction. The alignment does not move. Removal does
not cut deep lines: its left-over adds a tenth to a deep line under superficial flow (the specification's
known miss of the correlation of the two slabs is the same thing), and adding it in full is no remedy.

### (21) Five frames against one, and a pixel from frame to frame (second agent)

Run: seeds 1 to 5 of A0, VLB and D20 under VLB, lobules 6001, both devices, exactly registered
(`code/run_average.py`, `code/average_table.py`).
Published: five registered frames have 32 % fewer skeleton end points and a 14 % longer mean branch than one
(Schmidt 2019, AngioVue superficial; binarisation not described: only the relative change can be used); a
capillary centre-line pixel varies by 33 % between frames and a large vessel by 16 % (Yu 2023, AngioVue, slab
of the whole retina, after registration); real Triton pairs: the mean of two frames has 0.68 (0.3 W) and
0.77 (0.4 W) of the free ends per mm of one (the colleague, Cardiff).
Result, superficial slab unless said (AngioVue / Triton):

| | A0 | VLB | VLB without drawn vessels under 20 um |
|---|---|---|---|
| free ends per mm2 of the line set, five against one, at 0.3 W | -42 % / -42 % | -31 % / -37 % | -35 % / -42 % |
| the same at 0.4 W | -30 % / -25 % | -23 % / -21 % | -21 % / -18 % |
| free ends per mm2 of the tracer's drawing | -24 % / -45 % | -39 % / -53 % | -46 % / -62 % |
| mean stretch between forks or ends, line set at 0.4 W | +6 % / +7 % | +16 % / +13 % | +24 % / +18 % |
| free ends per mm, mean of two over one, at 0.3; 0.4 W | 0.77; 0.78 / 0.68; 0.83 | 0.76; 0.83 / 0.75; 0.84 | 0.69; 0.83 / 0.71; 0.85 |
| CV between frames: capillary centre lines; wide vessels | 0.157; 0.123 / 0.147; 0.077 | 0.219; 0.122 / 0.198; 0.071 | 0.239; 0.128 / 0.224; 0.073 |
| the same in the slab of both complexes, AngioVue (published 0.33; 0.16) | 0.145; 0.124 | 0.185; 0.120 | 0.197; 0.123 |

Verdict: **averaging does not tell the models apart; the variation between frames is near and not
decided.** Every model loses a fifth to a half of its free ends in five frames and has the real effect of
a second frame; the longer stretches (+14 % published) are there with the changed instrument (+13 to
+24 %). Between frames a capillary pixel of the model varies by 0.19 to 0.24 where 0.33 is published (the
chain as specified 0.15), a wide vessel by 0.12 where 0.16 is; the ratio of the two goes from 1.2 to 1.5 to
1.6 of the published 2.1. Real frames are registered ones: an error of half a pixel across a line of 20 um
lowers its centre pixel by a fifth without beading it, which is the size of what is missing (not tested).

### (22) Two acquisitions of one eye (second agent)

Run: seeds 1 and 2 of every paired variant through the colleague's pair measures (`out/pairs_table.md`); then
the second acquisition warped by a smooth random displacement that the colleague's registration cannot take
out (`code/pairs_warp.py`; a rigid shift is undone by it: `code/pairs_shift.py`), Triton, lobules 6001.
Result, superficial (real: Cardiff, weeks apart / AROMA, a minute apart):

| | wide vessels apart after registration (um) | length at 0.4 W with no line of the other at 0.25 W | correlation of the beading | of the pictures | whole stretches absent | unmatched along stretches after the best move |
|---|---|---|---|---|---|---|
| real | 8 to 10 | 0.31 / 0.23 | 0.24 / 0.19 | 0.50 / 0.53 | 0.052 / 0.024 | 0.148 / 0.072 |
| A0, no warp / RMS 1 px / 1.5 px | 3.7 / 7.6 / 11.3 | 0.097 / 0.236 / 0.380 | 0.46 / 0.27 / 0.15 | 0.89 / 0.61 / 0.45 | 0 / 0 / 0.035 | 0.038 / 0.047 / 0.080 |
| VL without drawn vessels under 20 um | 2.1 / 7.2 / 12.4 | 0.149 / 0.270 / 0.409 | 0.46 / 0.29 / 0.15 | 0.84 / 0.60 / 0.46 | 0 / 0 / 0.013 | 0.054 / 0.058 / 0.089 |

Without a warp, eye 6001, medians of three designs (AngioVue / Triton): unmatched length 0.10 / 0.10 (A0),
0.13 / 0.12 (VL), 0.14 / 0.14 (VLB), 0.18 / 0.15 (VL on the probe); correlation of the beading 0.41 / 0.46,
0.36 / 0.41, 0.36 / 0.39, 0.42 / 0.46.
Verdict: **what real pairs do not share is, in these measures, the error of their registration.** At the
real distance between the wide vessels a rendered pair has the real unmatched length, the real correlation
of the beading and of the pictures, with the chain as specified as with the changed one: the pairs do not
tell the models apart. Left over: whole stretches of 60 um and more absent from the other acquisition, 2 %
a minute apart and 5 % weeks apart in real pairs, 0 to 1 % in the model. That is the size of what a
mechanism that hides whole segments may carry.

### (23) e: sampling alone (first agent's script, run by the second)

Run: `code/sampling_e.py`: a rendered Triton picture against itself at every second pixel, as the colleague
did with real 3 mm scans (which then have the measures of the real 6 mm scans of the same eyes).
Result (before to after; real OCTAGON: free ends per mm at 0.4 W 36.0 to 27.8, length at 0.4 W 11.3 to 10.5,
closed share at 0.3 W 0.320 to 0.217, grain of the floor 0.055 to 0.026): D20 under VLB, three designs: 39.2
to 29.7, 46.2 to 31.8, 37.3 to 30.2; 11.1 to 10.6, 10.6 to 10.3, 9.6 to 9.2; 0.364 to 0.236, 0.306 to 0.223,
0.231 to 0.115; 0.055 to 0.028. A0 (lobules): 18.1 to 13.8; 16.5 to 16.0; 0.771 to 0.663; 0.055 to 0.031.
Verdict: **refuted as a cause of the open look**: coarser sampling takes a quarter of the free ends per mm
and a third of the closed ground, in the model as in real scans. On the probe the numbers before and after
are the real ones.

### (24) The other eyes (second agent)

Run: A0, VLB and D20 under VLB on the eyes 6002 to 6004 of the three designs, both devices, one acquisition
each (`code/batch7.sh`); with eye 6001 twelve networks per device.
Result: section 5. The pattern of eye 6001 holds, and eye 6001 is the most closed of the four under every
model (its cut that leaves 15 mm/mm2 under VLB is 0.377 W, the median of the twelve 0.341). Superficial,
medians of the twelve networks (AngioVue, real ROSE-1 / Triton, real OCTAGON):

| quantity | real | A0 | VLB | D20 under VLB |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.341 | 0.408 / 0.397 | 0.341 / 0.362 | 0.289 / 0.308 |
| rater's closed share | 0.008 / 0.018 | 0.440 / 0.301 | 0.130 / 0.163 | 0.004 / 0.007 |
| closed share at 15 mm/mm2 | 0.089 / 0.158 | 0.403 / 0.364 | 0.284 / 0.290 | 0.168 / 0.159 |
| links at 14 mm/mm2 | 0.312 / 0.311 | 0.426 / 0.436 | 0.430 / 0.420 | 0.220 / 0.215 |
| largest piece at 15 mm/mm2 | 0.110 / 0.096 | 0.173 / 0.202 | 0.178 / 0.183 | 0.066 / 0.061 |
| free ends per mm at 0.4 W | 29.7 / 35.8 | 18.6 / 21.1 | 28.7 / 25.7 | 45.7 / 42.0 |
| beading | 0.197 / 0.181 | 0.161 / 0.148 | 0.184 / 0.164 | 0.214 / 0.199 |
| tracer: free ends per mm | 10.1 / 10.4 | 3.2 / 4.7 | 9.4 / 9.9 | 12.3 / 14.3 |
| grain of the floor (W) | 0.042 / 0.055 | 0.031 / 0.056 | 0.028 / 0.056 | 0.025 / 0.056 |

Verdict: **the instrument's part and the network's part separate more cleanly on four eyes than on one.**
The changed instrument alone gives the real brightness of the lines, the real length of line at every cut
on the AngioVue (21.8 / 17.1 / 11.8 / 7.6 mm/mm2 at 0.2 to 0.5 W against 21.3 / 16.4 / 11.6 / 7.6) and the
tracer's free ends; it leaves the closed shares, the links and the largest piece where they were. The probe
at 20 um takes those to or past the real values and overshoots what was right (lines a tenth too dim,
half again too many free ends at 0.4 W on the AngioVue, beading a tenth high). The grain of the AngioVue
floor is low in every column: that eye 6001 had the real grain as specified was that eye.

### (25) Both network probes at once, at 15 um (second agent)

Hypothesis: the real slab is the network without the bed of the nerve fibre layer and without the drawn
vessels under 15 um: between the networks as delivered and the probe at 20 um.
Run: FD15 under VLB, lobules and sprouts{{FD15_EYES}} (`out/combinations.md` has eye 6001 beside every
other combination; `out/each_alone.md` every mechanism alone).
Result, eye 6001, median of the two designs (real / VLB / D20 / F and D15 / F and D20):

| superficial | AngioVue | Triton |
|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.377 / 0.326 / 0.309 / 0.299 | 0.341 / 0.393 / 0.339 / 0.324 / - |
| rater's closed share | 0.008 / 0.144 / 0.008 / 0.010 / 0.001 | 0.018 / 0.215 / 0.019 / 0.011 / - |
| closed share at 15 mm/mm2 | 0.089 / 0.261 / 0.170 / 0.092 / 0.057 | 0.158 / 0.297 / 0.190 / 0.125 / - |
| links at 14 mm/mm2 | 0.312 / 0.394 / 0.239 / 0.213 / 0.157 | 0.311 / 0.401 / 0.217 / 0.232 / - |
| largest piece at 15 mm/mm2 | 0.110 / 0.176 / 0.061 / 0.063 / 0.036 | 0.096 / 0.144 / 0.063 / 0.049 / - |
| beading | 0.197 / 0.177 / 0.214 / 0.203 / 0.224 | 0.181 / 0.157 / 0.196 / 0.184 / - |
| tracer: free ends per mm; links | 10.1; 0.53 / 7.8; 0.68 / 10.8; 0.54 / 12.6; 0.46 / 12.8; 0.43 | 10.4; 0.59 / 7.5; 0.71 / 10.8; 0.58 / 12.4; 0.52 / - |
| length of line at 0.5 W (mm/mm2) | 7.6 / 8.3 / 5.0 / 5.3 / 4.2 | 6.5 / 9.0 / 5.5 / 5.8 / - |
| floor level; grain (W) | 0.141; 0.042 / 0.166; 0.048 / 0.133; 0.024 / 0.136; 0.036 / 0.126; 0.028 | 0.178; 0.055 / 0.191; 0.056 / 0.165; 0.055 / 0.165; 0.052 / - |

{{FD15_RESULT}}
Verdict: **partly confirmed: the closest single combination found for the closed shares; it takes too
much, and it is no design.** On eye 6001 both closed shares, the brightness of the lines, the beading and
the floor are the real ones on both devices. On the twelve networks the closed shares stay real and the
beading near, but the slab then holds too little: its lines are a tenth too dim against white, its floor
is low and the tracer finds 14 to 15 free ends per mm against 10. One thing is left in every eye: the
bright lines hang together less than real ones (links 0.22 to 0.23 against 0.31; largest piece 0.06 to
0.07 against 0.10 to 0.11). A real slab has more bright line than the probe leaves and fewer closed figures
than the networks as delivered make: fewer vessels that stand out than the node tables hold, and those
wider and longer than twigs of 15 to 20 um. That is the thin-twigs count from the other side.

{{PORT_EXPERIMENT}}

{{PLEX_EXPERIMENT}}
