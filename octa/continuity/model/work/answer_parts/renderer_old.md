## 13. For the renderer: what to do exactly (`octa/round2/judging/render/octa_render.py`)

What to do, in the order of its file (line numbers of the snapshot `octa/round3/render_v1`):

1. `_occupancy`, line 530: `per_um = 1.0 / DZ_UM + 1.0 / np.maximum(2.0 * h, 1e-9)` becomes
   `per_um = np.maximum(1.0 / DZ_UM, 1.0 / np.maximum(2.0 * h, 1e-9))` (I1). Nothing else in the scene.
2. `Device`: new field `speckle_pairs` (1, 3, 3 for `angiovue_3mm`, `triton_3mm`, `plex_3mm`);
   `speckle_cv` 0.60, 0.35, 0.35 (lines 161, 171, 181).
3. Copy `LookLaw` and `weibull_shape` from `code/chainm.py` (lines 97 to 128). In `_looks_speckle` (lines
   882 to 905) replace the log-normal value by `law.quantile(u ** (1.0 / n))` with `u = N(z)` as
   `chainm.project_law` does (lines 131 to 153); `looks_gain` and `plateau_gain` (lines 205 to 229) and
   `_expected` (line 954) take `law.gain(n)` (a table over n as the renderer has it now).
4. The loss: `build_scene(net, device, loss_number=0)`; the form "all" is then the picture. No weight per
   segment is handed over: the evidence carries no mechanism of that kind.
5. Trains (I3), if the cost is accepted: `Scene.train_factors`, `Scene.moving` and the pair lines of
   `Scene.signals` of `code/chainm.py`, with `rbc.arcs`; they need the painted entries per segment, which
   the renderer's `_occupancy` does not keep (`chainm.Scene._paint_entries` shows the form: voxel, lumen
   share, segment and place along it, sorted by voxel).

Cost per picture after 1 to 4: as now (scene 24 to 45 s; a form of a seed 1 to 3 s). With 5: two to three
times the time of an acquisition.

Which real-picture targets it then meets, on the networks as delivered (medians of three designs, eye 6001;
VL and VLB): free ends per mm at equal length (met before), the judge's ridges over V (0.54 to 0.56 against
0.556) and grain of wide vessels (0.105 to 0.107 against 0.098), the distribution of brightness of the
lines level by level within 5 to 10 %. Near: beading (0.175 to 0.177 against 0.197; Triton 0.154 to 0.157
against 0.181), tracer's free ends (6.8 to 7.8 against 10.1). Misses, because the slab holds what it holds:
rater's closed share (0.14 to 0.15 against 0.008; Triton 0.22 against 0.018), closed share at equal length
(0.26 to 0.28 against 0.089), links (0.39 to 0.40 against 0.31), alignment, and every deep number that is
read at a fixed share of white. On a slab without its thin drawn vessels: section 5.
