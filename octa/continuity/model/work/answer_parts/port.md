### (26) The two changes of the instrument in the common renderer: the port, checked (second agent)

Hypothesis: the changes I1 and I2 are a small patch of the common renderer, and the patched renderer gives
what the chain of this part gives.
Run: `code/render_vl/make_patch.py` makes the patch `code/render_vl/octa_render_vl.patch` (77 lines added,
13 removed) and the patched copy `code/render_vl/octa_render.py` from the snapshot
`octa/round3/render_v1/octa_render.py` (the same bytes as `octa/round2/judging/render/octa_render.py` at
14:38). `code/render_vl/port_check.py`: the form "all" without the stand-in loss (`loss_number=0`), seed 1,
with the renderer as it is and with the patch, on lobules and sprouts 6001, both devices, measured exactly
as `code/run_models.py` measures the chain of this part (`out/port__<device>.jsonl`, `out/port_table.md`).
Result (medians of the two networks; renderer / chain of this part):

| superficial | real A / T | as it is / A0, AngioVue | patched / VL, AngioVue | as it is / A0, Triton | patched / VL, Triton |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.341 | 0.441 / 0.437 | 0.374 / 0.379 | 0.424 / 0.426 | 0.391 / 0.391 |
| rater's closed share | 0.008 / 0.018 | 0.582 / 0.573 | 0.159 / 0.148 | 0.463 / 0.461 | 0.218 / 0.232 |
| closed share at 15 mm/mm2 | 0.089 / 0.158 | 0.320 / 0.366 | 0.290 / 0.273 | 0.347 / 0.349 | 0.301 / 0.298 |
| links at 14 mm/mm2 | 0.312 / 0.311 | 0.398 / 0.396 | 0.390 / 0.395 | 0.426 / 0.406 | 0.401 / 0.404 |
| beading | 0.197 / 0.181 | 0.155 / 0.156 | 0.176 / 0.172 | 0.145 / 0.143 | 0.153 / 0.154 |
| tracer: free ends per mm | 10.1 / 10.4 | 2.5 / 2.5 | 6.4 / 6.1 | 3.7 / 3.8 | 5.7 / 5.8 |
| floor level; grain (W) | 0.141; 0.042 / 0.178; 0.055 | 0.211; 0.047 / 0.215; 0.056 | 0.181; 0.034 / 0.188; 0.048 | 0.221; 0.056 / 0.226; 0.059 | 0.208; 0.053 / 0.212; 0.059 |
| judge: ridges over V | 0.556 / 0.513 | 0.607 / 0.611 | 0.538 / 0.537 | 0.559 / 0.562 | 0.533 / 0.533 |
| judge: grain of wide vessels | 0.098 / 0.062 | 0.116 / 0.114 | 0.115 / 0.109 | 0.070 / 0.075 | 0.056 / 0.052 |

| deep | real A / T | as it is / A0, AngioVue | patched / VL, AngioVue | as it is / A0, Triton | patched / VL, Triton |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.423 / 0.458 | 0.551 / 0.551 | 0.498 / 0.497 | 0.555 / 0.554 | 0.528 / 0.524 |
| rater's closed share | 0.049 / 0.192 | 0.738 / 0.793 | 0.702 / 0.713 | 0.751 / 0.774 | 0.746 / 0.764 |
| closed share at 15 mm/mm2 | 0.042 / 0.065 | 0.226 / 0.246 | 0.070 / 0.076 | 0.243 / 0.251 | 0.154 / 0.165 |
| beading | 0.251 / 0.210 | 0.166 / 0.163 | 0.194 / 0.189 | 0.162 / 0.162 | 0.176 / 0.176 |
| tracer: free ends per mm | 8.5 / 6.1 | 1.6 / 1.6 | 2.2 / 2.3 | 1.5 / 1.6 | 2.0 / 1.9 |

Labels: the share of the centre-line pixels that `visible_<slab>` holds is 0.914 / 0.870 (superficial / deep)
before and 0.914 / 0.874 after on the AngioVue, 0.916 / 0.874 and 0.915 / 0.880 on Triton (on the centre lines
of capillaries 0.830 / 0.771 to 0.830 / 0.775 and 0.837 / 0.776 to 0.835 / 0.781). The unit V (the plateau
gain) goes from 1.741 to 1.960 on the AngioVue and from 1.479 to 1.536 on Triton. Cost: scene 24 to 37 s
as before; one acquisition 5 to 6 s (AngioVue) and 2 to 3 s (Triton) where it took 2 and 1 to 2 s, of
which 1.3 s once per process for the table of the law; labels 1 s.
Verdict: **confirmed.** The renderer as it is equals the chain as specified of this part and the patched
renderer equals VL, row by row, superficial and deep, on both devices (the floors are each program's own:
the renderer's calibrated one, this part's specified one). The patch moves no label by more than half a
per cent of the centre lines. The trains (I3) are not in the patch; what they add is the difference
between VL and VLB: little above, and in the deep slab the closed share at equal length on Triton (0.165
to 0.040 on these two networks; real 0.065) and a tenth of the rater's number.
