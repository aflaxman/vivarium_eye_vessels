OCTA instrument model "export": prototype. Spec: ../design.md. Numbers: ../measured.json. Pictures: ../sheets/.

Run every script as:  python -I -B SCRIPT ...   (numpy, scipy, pandas, Pillow, scikit-image, matplotlib)

The model
  instrument.py     the chain: Scene(nodes, segments, meta, preset), render(scene, seed, strengths), presets
  raster.py         exact coverage of the fine grid by lumens, centre lines, strokes
  labels.py         labels(scene, shot): every label from the network, in the geometry of the picture
  randomise.py      draw(preset, seed, amount, population): strengths of one acquisition for training data
  presets_fitted.json   the fitted presets (written by fit_levels.py and fit_show.py --save)
  standin.py        loads the stand-in networks of ../../standin

Measurement (the same code on real and rendered pictures)
  analysis.py       the matched measurements;  summarise.py  medians and quartiles over pictures
  realdata.py       index of the real exported pictures;  measure_real.py, measure_lines.py  real side
  measure_render.py, measure_lines_render.py   rendered side, per preset
  truthwidths.py    widths of vessels of known lumen (rendered only)
  channels.py       straight channels against published numbers;  channel_sheet.py  its figure
  timing.py         time and peak memory per image
  assemble.py       ../measured.json and the tables of ../design.md;  evidence.py  spread between real pictures

Fitting
  fit_levels.py     display white and background of every slab on the avascular zone of the real pictures
  fit_show.py       a preset with overrides beside the real pictures;  fit_law.py, fit_optics.py  lumen to signal
  fitlib.py         shared: scenes, rendered records, comparison

Pictures
  sheets.py         compare OUT RESTRICTED_OUT | labels OUT   (sheets with ROSE images go to RESTRICTED_OUT only)
  look.py, crop.py, check_analysis.py, stock.py, try_render.py, fit_geometry.py   working tools
