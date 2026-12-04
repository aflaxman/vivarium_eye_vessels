
**As built** (the scene of work package 4, the acquisition of work package 5):

- The three arrays of a scene are kept sparse always: of each cell the fine pixels on which the raster
  wrote. `Scene.cell(k)` gives one cell as dense arrays that cannot be written to (`Cell`: `cover`,
  `moving`, `looks`); no attribute holds all cells as one array, and a cell is the same whichever cells are
  drawn with it and however deep the depth axis reaches. Where no piece of a cell has a flow weight below 1,
  `moving` is `cover`.
- `Scene.cached(beam_um, name, make)` keeps what was computed for the width of a beam, under a name that
  carries the fast axis, for at most two widths (`BEAMS_KEPT`), of which the beam of the preset is always
  one; `Scene.kept(name, make)` keeps what depends on the scene alone, made on first use; what is kept
  cannot be written to, and `Scene.without_cache()` is the same scene keeping nothing (for the test that no
  result depends on a cache). Of the two things above, (a) is built; (b) is made by `labels` (package 8).
- Nothing of a scene can be written to: its arrays, its slabs and counts, and the description of the
  network that it keeps (`scene.meta`: a copy whose dicts and lists refuse a change at every depth;
  `copy.deepcopy` of it gives plain dicts and lists). A scene is built where it is used: it cannot be
  pickled or copied, and 7.2 has every process build its own.
- `scene.counts`: `segments_in_field` (the pieces that can reach the fine grid: the field and eight A-scans
  beyond it, so more than the field alone), `segments_too_thin`, `segments_outside_depth_axis` (always 0),
  `segments_without_speed`, `segments_with_speed_0` and the `lumen_fraction` of each slab.
- **The built core takes two kinds of scan**: `Acquisition(background=0, tails=0, motion=0)` with any
  `speckle`, `display_gain`, `black_shift`, `defocus_um` and `processing`, and `QUIET`. A scan that asks
  for a step that is not built is refused with `NotImplementedError` naming the setting (`signal`,
  `background`, `tilt`, `vignette`, `floaters`, `blinks`, `motion`, `tails`: the table `_WITHOUT_A_STEP` of
  `acquire.py`), not rendered without it. So `acquire(scene, seed)`, `Acquisition()` and every scan that
  `randomise.draw` gives are refused until packages 6 and 7 are in; each of them takes its entries out of
  that table together with the step that acts on them.
