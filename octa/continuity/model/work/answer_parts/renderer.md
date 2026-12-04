## 13. For the renderer: what to do exactly (`octa/round2/judging/render/octa_render.py`)

The coordinator's note of 12:28 asks for this as the end of the report. Everything here was run ((26));
paths without a root are under this part.

### 13.1 Apply the patch (I1 and I2)

In the renderer's folder: `patch octa_render.py < .../continuity/model/code/render_vl/octa_render_vl.patch`,
or take the patched copy `code/render_vl/octa_render.py`. The patch was made against the snapshot
`octa/round3/render_v1/octa_render.py`, which had the same bytes as the renderer's own file at 14:38 UTC;
`code/render_vl/make_patch.py` makes it again and stops if the file has changed where it patches. 77 lines
added, 13 removed. What it does, in the order of the file (line numbers of the snapshot):

| where | what |
|---|---|
| line 55 | `from scipy.special import gamma as gamma_fn` |
| `Device`, line 116 | new field `speckle_pairs: int = 0`; 0 keeps the log-normal look, so the experiment mode (E3, E6) and any device that does not set it are as before |
| `DEVICES`, lines 161, 171, 181 | `speckle_cv=0.60, speckle_pairs=1` (`angiovue_3mm`); `speckle_cv=0.35, speckle_pairs=3` (`triton_3mm` and `plex_3mm`) |
| before `looks_gain`, line 205 | `weibull_shape`, `LookLaw` (copies of lines 97 to 128 of `code/chainm.py`) and `look_law(cv, pairs)`, which keeps one table per (cv, pairs) |
| `looks_gain`, `plateau_gain`, lines 205 to 229 | a third argument `pairs=0`; from 1 on the expected largest of n looks is that of the law (`LookLaw.gain`; for an array of looks a table in eighths of a look, as before) |
| `_occupancy`, line 530 | `per_um = np.maximum(1.0 / DZ_UM, 1.0 / np.maximum(2.0 * h, 1e-9))` in place of the sum of the two terms (I1) |
| `_looks_speckle`, lines 882 to 905 | with `speckle_pairs` from 1 on: `xi[seen] = look_law(cv, pairs).quantile(N(z)[seen] ** (1 / n[seen]))`; the normals, their correlation along the fast axis and the streams are untouched (what `chainm.project_law`, lines 131 to 153, does) |
| `_expected`, line 954; `render`, lines 988 and 993 | pass `dev.speckle_pairs`; `render(dev=...)` refuses another `speckle_pairs` than the scene's |

Nothing else changes: the scene, the flow response, the floor, the tails and their removal, the display,
the definitions of the labels.

### 13.2 Call it without the stand-in loss

```python
scene = R.build_scene(R.load_network(PREFIX), DEVICE, loss_number=0)
shot = R.render(scene, seed=SEED, form="all")        # shot.images["superficial" | "deep" | "all"]
labels = R.labels(scene, shot)
```

The form "loss" and the numbers 0.6525 (AngioVue) and 0.2859 (Triton) go: no experiment of this part needs
a capillary to be lost, and with the patch the form "all" is the picture. No weight per segment is handed
over: the evidence carries no mechanism of that kind (section 6).

### 13.3 Parameters per device, start values

| | `angiovue_3mm` | `triton_3mm` | `plex_3mm` |
|---|---|---|---|
| `speckle_pairs` (new): pairs of repeats behind one look | 1 | 3 | 3 |
| `speckle_cv` | 0.60 (was 0.45) | 0.35 (was 0.30) | 0.35 (was 0.30) |
| looks of a lumen | one per 5 um of height and at least one (1.3 for 6.5 um; was 2.3) | the same | the same |
| `overlap_b`, `looks_max`, `speckle_corr`, `smooth_px`, `volumes` | 0.32, 8, 0.15, 0.5, 2: unchanged | 0.50, 8, 0.15, 0.55, 1: unchanged | 0.55, 8, 0.5, 0.58, 1: unchanged |
| `loss_number` | 0 (was 0.6525) | 0 (was 0.2859) | 0 |
| the unit V (plateau gain; follows from the two above) | 1.960 signal units (was 1.741) | 1.536 (was 1.479) | 1.536 (was 1.479) |
| `white` | 1.243 V kept for now; fit again last | per picture, as before | 0.8546 V kept; fit again last |
| `noise_inner`, `noise_outer` (in V) | kept; the grain of the floor in the ring is then 0.034 W against 0.042: fit on the ring (I4) | kept (0.053 against 0.055 W) | kept |
| trains (I3) | off (not in the patch) | off | off |

To run again after the patch: the renderer's `calibrate.py` (white and floor, on the statistics that its
`LOG.md` names, with the loss at 0) and `test_render.py` (its expectations of the gain and of the looks of
a capillary change with the patch; this part did not run it).{{PLEX_RENDERER}}

### 13.4 Cost per picture

Scene: 24 to 37 s, as before. One acquisition (three slabs): 5 to 6 s on the AngioVue (two volumes) and 2
to 3 s on Triton, where it took 2 s and 1 to 2 s; 1.3 s of that once per process and device for the table
of the law (16 MB). Labels: 1 s. No other memory.

### 13.5 Which targets of real pictures it then meets and misses

On the networks as delivered. The patched renderer was measured on lobules and sprouts of eye 6001 ((26):
it equals the chain VL of this part row by row); the twelve networks were measured with the chain of this
part with trains (VLB, section 5), which differs from the patch only by the trains, a small term in the
superficial slab. Real: ROSE-1 (AngioVue) and OCTAGON (Triton).

| | quantity | patched renderer, eye 6001 (A / T) | twelve networks, VLB (A / T) | real (A / T) |
|---|---|---|---|---|
| meets (within one SD between real eyes on the twelve) | brightness of the lines: cut that leaves 15 mm/mm2 (W) | 0.374 / 0.391 | 0.341 / 0.362 | 0.326 / 0.341 |
| | length of line at 0.2, 0.3, 0.4, 0.5 W (mm/mm2), AngioVue | - | 21.8, 17.1, 11.8, 7.6 | 21.3, 16.4, 11.6, 7.6 |
| | free ends per mm at 0.4 W, AngioVue | - | 28.7 | 29.7 |
| | judge: capillary ridges over V | 0.538 / 0.533 | 0.525 / 0.540 | 0.556 / 0.513 |
| | judge: median grey over V, AngioVue | - | 0.231 | 0.235 |
| | grain of the floor, Triton (W) | 0.053 | 0.056 | 0.055 |
| near | tracer: free ends per mm | 6.4 / 5.7 | 9.4 / 9.9 (with trains) | 10.1 / 10.4 |
| | beading | 0.176 / 0.153 | 0.184 / 0.164 | 0.197 / 0.181 |
| | judge: grain of wide vessels | 0.115 / 0.056 | 0.106 / 0.056 | 0.098 / 0.062 |
| | length of line at 0.4 and 0.5 W, Triton | - | 12.8, 8.2 | 11.4, 6.5 |
| misses: the network's part (N1, N2) | rater's closed share | 0.159 / 0.218 | 0.130 / 0.163 | 0.008 / 0.018 |
| | closed share at equal length (15 mm/mm2) | 0.290 / 0.301 | 0.284 / 0.290 | 0.089 / 0.158 |
| | links at 14 mm/mm2; largest piece at 15 mm/mm2 | 0.390 / 0.401; - | 0.430 / 0.420; 0.178 / 0.183 | 0.312 / 0.311; 0.110 / 0.096 |
| misses: the floor of the AngioVue in the ring (I4) | grain of the floor (W) | 0.034 | 0.028 | 0.042 |
| misses: the deep slab | rater's closed share | 0.702 / 0.746 | 0.454 / 0.514 (with trains) | 0.049 / 0.192 |
| | closed share at equal length | 0.070 / 0.154 | 0.075 / 0.083 (with trains) | 0.042 / 0.065 |
| | beading | 0.194 / 0.176 | 0.208 / 0.197 | 0.251 / 0.210 |
| | tracer: free ends per mm | 2.2 / 2.0 | 3.8 / 3.7 | 8.5 / 6.1 |
| | alignment between strands (superficial; deep) | - | -0.04 / -0.08; -0.19 / -0.17 | 0.19 / 0.09; 0.06 / 0.12 |

Before the patch the same renderer has (eye 6001, A / T): cut 0.441 / 0.424, rater's closed share 0.582 /
0.463, closed share at equal length 0.320 / 0.347, beading 0.155 / 0.145, tracer's free ends 2.5 / 3.7,
ridges over V 0.607 / 0.559.

On a slab with less in it (the closest probe of this part with trains: without the bed of the nerve
fibre layer and without the drawn vessels under 15 um, (25); twelve networks, A / T) both closed shares
meet the real values (0.008 / 0.011; 0.109 / 0.115) and the beading is near (0.205 / 0.189); the lines are
then a tenth too dim (0.287 / 0.306 W), the floor is low (0.108 / 0.145 W), the tracer finds 14 to 15 free
ends per mm, and the links (0.22 / 0.23 against 0.31) and the largest piece stay low.

### 13.6 Trains (I3), if their cost is accepted

Not in the patch. To port from `code/chainm.py`: `Scene.train_factors` (line 342), `Scene.moving` (line
313) and the lines of `Scene.signals` (line 379) that form the pairs, with `rbc.arcs` (`code/rbc.py`, line
277: which piece lies where on which vessel). They need the painted entries per segment (voxel, share of
lumen, segment and place along it, sorted by voxel: `chainm.Scene._paint_entries`, line 216), which the
renderer's `_occupancy` does not keep. Start values: spacing 20 um (SD 8), cell 9 um, 1.3 mm/s, single
file up to a lumen of 8 um and none from 12 um, 1 / 3 / 3 pairs, repeats 5.0 / 3.7 / 3.5 ms apart. Cost in
the code of this part: 23 to 26 s per acquisition against 10 to 11 s (AngioVue), 15 to 20 s against 5 to
7 s (Triton), and one uint8 array of cells x fine pixels per repeat (0.07 GB each). What they buy: in the
superficial slab 0.01 to 0.14 of the gaps and one free end per mm in the tracer's drawing; in the deep slab
the closed share at equal length on Triton (0.165 to 0.040 on eye 6001; real 0.065), a tenth of the rater's
number (0.71 to 0.59, 0.76 to 0.65) and one more free end per mm (2.3 to 3.1, 1.9 to 3.3).

### 13.7 What the renderer cannot mend

The network's part: N1 and N2 of section 8. Until the networks change, a picture of what a slab with less
in it looks like can be had as a form of the scene, for looking and measuring only (it is the probe of
(25), no design: a wide vessel ends where its thin continuation was taken, and its labels are those of
the probe):

```python
seg = net.segments
out = ((seg["role"] == 0) & (2000 * seg["radius"] < 15)) | ((seg["bed"] == 0) & (seg["role"] != 0))
scene = R.build_scene(net, DEVICE, weights={"probe": 1.0 - out.to_numpy(float)})
shot = R.render(scene, seed=SEED, form="probe")
```

(`role` 0: a drawn vessel of the trees; `bed` 0: the bed of the nerve fibre layer; the networks of the
designs carry both columns.) Run through the patched renderer on lobules and sprouts 6001
(`port_check.py ... vlprobe`; medians; real in brackets):

| superficial | AngioVue | Triton |
|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.313 (0.326) | 0.327 (0.341) |
| rater's closed share | 0.010 (0.008) | 0.013 (0.018) |
| closed share at 15 mm/mm2 | 0.111 (0.089) | 0.175 (0.158) |
| beading | 0.197 (0.197) | 0.171 (0.181) |
| tracer: free ends per mm | 10.8 (10.1) | 9.9 (10.4) |
| floor level; grain (W) | 0.132; 0.023 (0.141; 0.042) | 0.168; 0.046 (0.178; 0.055) |
| links at 14 mm/mm2; largest piece at 15 mm/mm2 | 0.225; 0.074 (0.312; 0.110) | 0.248; 0.055 (0.311; 0.096) |

All but the last two rows are within one SD between real eyes. `visible_superficial` then holds 0.71 to
0.76 of the centre lines (0.90 to 0.93 in the form "all"): the pieces left out are not visible, as the
definition has it. The scene costs what it cost; one acquisition 3 s.
