
**As built, and the real numbers corrected** (version 3).

- *V is read, not given.* The plateau V of the measures is the median grey of the cores of wide vessels
  (`vnv/octa_measures.py`). It is not the unit V of the chain (3.7): the median along a grainy plateau
  lies below its mean, at 0.97 to 0.98 of the unit on the synthetic network (grey 190 at a white of
  1.30) and 0.95 on a network with real surfaces; a test holds the ratio between 0.94 and 1.0 with
  speckle and at 1.0 within 0.01 without. Every brightness "over V" of this text, real or rendered, is
  over the measured V.
- *The measures.* `measure_scan(pictures, um, valid)` gives 123 numbers of a scan (`QUANTITIES`: 118 of
  a superficial picture, 111 of a deeper slab); `spread`, `near`, `distance` and `rate_near` are the
  rule of the tolerance above; `LEAST_EYES` = 8 names the count that the rule is meant for and is not
  enforced. Known biases of the readings, the same for real and rendered pictures because both have one
  grid: a ridge is read 3 to 5 % under its true peak, a skeleton is up to 8 % longer than the line it
  follows, the grain over pieces of 24 pixels is low for slow grain. No number has been compared by the
  rule on eight eyes yet.
- *The real numbers of `angiovue_3mm`, on the training folder.* Version 2 quoted, where it named
  ROSE-1 as the target of A3, medians over all 39 scans, nine of which are a test part: ridges over V
  0.556, grain of wide vessels 0.098, skeleton 13.8 mm/mm2, median grey 0.235 V. Over the 30 scans of
  the training folder, by the same file of the measuring judge (continuity check, its section 1.4):
  **0.563 (SD 0.050), 0.099 (0.025), 14.0 (3.0), 0.239 (0.030)**; the dimmest tenth of the ridges 0.410
  (0.044), their beading 0.176 (0.007), their width 20.9 (0.7) um, the width of wide vessels 42.7 (5.5)
  um. These are the numbers that a target of A3 is from now on; the tables of 8.3 and 8.4 keep the
  judges' columns as they were measured and say "all 39" there. The means of the same 30 scans by the
  forms experiment's measures are a little other (ridges 0.550, grain 0.103; 8.8), and the grain of wide
  vessels is not known to better than 0.02: it is 0.097 on 20 scans of the folder and 0.116 on the
  other 10 (forms check). Step 0 of the fit (4.3) measures all of them again with the package's own
  code, on the fit part.
