# Running log: answering the attack on the instrument specification

Task: check each of the 27 faults of `spec_attack.md`, change `instrument_spec.md` where a fault is real,
write `spec_answers.md`, bring the interface into line with `capillaries_spec.md`, read the result once more
as the implementer. Everything I run is under `judging_instrument/answer_work/` (scripts in `scripts/`,
numbers in `out/`). Times are UTC of 3 December as the machine's clock gives them.

Conventions: "V" is the plateau of a wide vessel; A3, A6, T3, T6, P3, P6 are the six presets
(AngioVue 3 mm, AngioVue HD 6 mm, Triton 3 and 6 mm, PLEX Elite 3 and 6 mm). A hypothesis is written as
"H: ..." before the run that tests it, the result as "R: ..." after it.

## Entries

- 08:33  Start. Kept the specification as it stood as `design/instrument_spec_v1.md` (md5 13482388..., the
  same file the attack was written against). `design/capillaries_spec.md` is still version 2 (md5
  b8fdffc6...), the version the specification was already checked against: no new interface to bring in, but
  the attack names three places where the two do not fit (drawn lumens below the AngioVue cut, the Zeiss
  sentence of Q9, the `temporal` field at 6 mm); they go into section 12.
- 08:33 to 08:42 (by the clock)  Read in full: the specification (1,681 lines), the attack (27 faults), the attacker's log and
  its scripts `chain.py`, `x1`, `x3`, `x4`, `x10`, `x11`, `x12`, `x14`; the coordinator's note on test parts;
  the README of the restricted data; the judge's `measures.py` where the attack rests on it
  (`wide_vessels`, `wide_vessel_measures`, `profile_measures`, `slab_relation`).

## Plan: what has to be decided by a run, and what by reading

The attack says itself that its remedies "were run once each and are sketches, not fits". A specification
that is rewritten around sketches would repeat the fault of version 1 (parts that never ran together), so
every change to the chain that I write into the specification is run here first, in a copy of the
attacker's chain (which reproduces E3 to every digit), and the numbers go into the text.

Hypotheses (H) to be tested, in the order of their weight:

- HA1 (faults 2, 6): the trunks in the deep slab and the rise of the plateau with calibre are one fault:
  the chain lets an A-scan look through any amount of blood. If an A-scan sees only the first N looks of
  blood (the reflectance falls below the device's mask deeper in a lumen), then (a) V is the largest of
  exactly N looks for every vessel wider than about 40 um, so the plateau stops rising, (b) the lower part
  of a trunk is not in the deep slab, where only the tail is left (real: 0.63 V = the tail weight), (c)
  capillaries are untouched, so E3's calibration stands. To test: synthetic vessels of 12 to 100 um; the E3
  table on three networks; a 6 mm network with real surfaces.
  Rival form: an exponential fall of the signal with the blood above (the attacker's remedy i). It weakens
  the looks of a capillary's own lower cells too, so it should move E3's calibration; to be run as well.
- HA2 (fault 6): the real fall of the plateau with width (-0.015 to -0.030 V per 10 um) is in part a fall
  with the distance from the centre of the picture (wide vessels lie at the rim of a field, where real
  pictures are dimmer). If so, D4 is not contradicted by the sign, only by the rise. To test on the open
  sets (Edmond, AROMA) with the judge's code and the place of every piece.
- HA3 (fault 11): if the looks of a lumen are counted by its height (1 + height / 5 um, shared out over the
  cells it touches, the speckle of a cell being the largest of a fractional number of looks), the
  brightness of a capillary no longer depends on its depth modulo 5 um, and the calibration is unchanged
  because the mean number of looks is the same (2.3 for 6.5 um). To test: the attacker's X1 and the E3
  table.
- HA4 (fault 3): with the gain of the looks in the rule and the width limited by the noise level, `visible`
  reaches Dice 0.90 in the deep slab. To test: X14 with the full remedy.
- HA5 (fault 13): a strip displaced in both volumes of a merged device is found by the judge's detector at
  about the rate of a one-volume device (38 % of the ends from 2 px on). To test: X6 with such events.
- HA6 (fault 1): a synthetic network that a test can build (a capillary mesh, three wide vessels, an empty
  disc) can carry the first checkpoint: the four statistics are stable enough over seeds for windows that a
  right implementation passes and a wrong speckle or law fails. To test: 16 seeds, then the windows.
- HA7 (fault 7): with a white per picture on Triton no `speckle_cv` gives the real grain and the real
  beading together. To test: three values of `speckle_cv` on T3.
- By reading and arithmetic: faults 4, 5 (X4 numbers), 8, 9 (X9 numbers), 10, 12, 14 to 27.

- 08:44  Tool. `scripts/chain_attack.py` is an unchanged copy of the attacker's `chain.py`; `scripts/chain2.py`
  adds what the answers try: a third array beside `cover` and `moving` (the looks of the lumen in each cell),
  the speckle of a cell as the largest of a fractional number of looks, a limit on the looks of blood that
  an A-scan sees, and for comparison an exponential fall with the blood above.
- 08:50  **A1** `scripts/a1_looks_synthetic.py` -> `out/a1_looks_synthetic.json` (A3 and A6 chain, speckle 0.45,
  8 seeds, 314 s). Synthetic straight vessels as in the attacker's X3 and X1.
  R (fault 6 reproduced): with one look per touched cell (version 1) the axis of a vessel over
  `plateau_gain` is 0.936, 1.009, 1.100, 1.167, 1.208 at 30, 40, 60, 80, 100 um: the attacker's numbers.
  R (fault 2 reproduced on a phantom): in a slab that begins 50 um under the ILM the lower part of a vessel of
  60, 80, 100 um whose top lies 6 um under the ILM reads 0.84, 1.00, 1.08 of the plateau: a trunk is in the
  deeper slab at full brightness.
  R (fault 11 reproduced): a capillary of 6.5 um reads 0.403 to 0.452 of the plateau of a 60 um vessel by its
  depth modulo 5 um (ratio 1.12), one of 5.0 um 0.311 to 0.389 (1.25), one of 8 um 1.08.
  HA1 CONFIRMED on phantoms. "An A-scan sees the first 8 looks of blood": the axis reads 0.995, 1.005, 1.004,
  0.999 at 40, 60, 80, 100 um (flat, and equal to `plateau_gain` of 8 looks), the lower part of the trunks
  reads 0 in the deeper slab. Grain of the 100 um vessel 0.128 where version 1 has 0.107 (the same as a 40 um
  vessel now).
  Rival REFUTED. An exponential fall with the blood above (25 and 50 um) also stops the rise (0.68 to 0.69
  and 0.77 to 0.78 of `plateau_gain` from 40 um on) and dims the lower part of a trunk to 0.11 and 0.32, but
  it takes the looks from the wide vessels that set them against capillaries: a 6.5 um capillary over the
  plateau goes from 0.418 to 0.622 and 0.566. It undoes the calibration of D4.
  HA3 CONFIRMED. Looks by height (a lumen of height d has 1 + d / 5 um looks, shared out over the cells it
  touches by the height of lumen in each; the speckle of a cell is the largest of that fractional number of
  looks): the 6.5 um capillary reads 0.407 to 0.421 (ratio 1.03), the 5.0 um one 0.364 to 0.374 (1.03), the
  8 um one 0.457 to 0.478 (1.05); the means are those of version 1 within 1 % (0.414 against 0.418, 0.369
  against 0.373, 0.469 against 0.473): the step is gone and the calibration is not moved.
- 08:54  **A2** `scripts/a2_e3_table.py` -> `out/a2_e3_table_<net>.json` (A3, the three bed-coded networks, 2 seeds,
  no static noise, E3's display, the judge's `measure_scan`; 56 to 62 s and 0.81 GB each).
  Superficial slab, mesh / units / growth; real ROSE-1 in brackets:
    version 1 ("cells"):           ridges 0.519 / 0.523 / 0.517 (0.556), dimmest tenth 0.412 / 0.390 / 0.421
                                   (0.407), beading 0.161 / 0.161 / 0.155 (0.177), grain 0.106 / 0.109 / 0.106
                                   (0.098), median 0.266 / 0.234 / 0.246 (0.235), density 0.403 / 0.374 / 0.396
                                   (0.314), skeleton 20.9 / 17.8 / 20.6 (13.8)  = E3's table, as it should be
    looks by height, 8 looks seen: ridges 0.543 / 0.547 / 0.552, dimmest tenth 0.431 / 0.408 / 0.441, beading
                                   0.158 / 0.160 / 0.154, grain 0.109 / 0.113 / 0.107, median 0.280 / 0.250 /
                                   0.262, density 0.427 / 0.401 / 0.421, skeleton 22.3 / 19.3 / 22.0;
                                   white over `plateau_gain` 1.296 to 1.304 (version 1: 1.303 to 1.308)
  So on real networks the change moves the ridges up by 0.024 to 0.035 V (towards the real 0.556: V is no
  longer raised by the widest vessels), leaves beading, grain and widths where they were, and makes the
  slab 0.02 fuller by the fixed rule. HA1 and HA3 hold on networks; this is the chain that goes into the
  specification. Cost: a third uint8 array per scene and one more Gaussian filter per cell and volume
  (signals 5.3 to 6.7 s against 2.8 to 3.9 s).
- 08:56  **A3** `scripts/a3_plateau_place.py` -> `out/a3_plateau_place.json`, `out/a3_plateau_place_angiovue_3mm.json`
  (python -I -B; the judge's wide-vessel loop with the place of every 100 um piece added; open sets whole,
  ROSE-1 training folder only, numbers only).
  HA2 REFUTED, and something the attack did not see. Plateau over V per 10 um of width at half height, alone
  and with the distance from the picture centre held:
    Edmond (AngioVue HD 6 mm), 80 pictures, 6,422 pieces    -0.027 +- 0.001   -0.028 +- 0.001
    AROMA 6 mm (PLEX Elite), 95, 9,900                      -0.015 +- 0.0004  -0.014 +- 0.0005
    AROMA 3 mm (PLEX Elite), 109, 1,524                     -0.030 +- 0.003   -0.031 +- 0.003
    ROSE-1 training scans (AngioVue 3 mm), 30, 515          -0.015 +- 0.002   -0.010 +- 0.002
    OCTAGON 6 mm (Triton), 36, 1,662                        +0.005 +- 0.001   +0.005 +- 0.001
    OCTAGON 3 mm (Triton), 36, 877                          +0.012 +- 0.001   +0.012 +- 0.001
  So the fall is not a fall towards the rim (holding the place changes nothing, except on ROSE-1, where a
  third of it is place: the plateau falls by 0.05 V per mm from the centre). But the sign is the device's:
  on Triton the plateau RISES with width, about as version 1 of the chain made it rise (+0.009 to +0.013).
  A law of blood cannot have two signs; a display can. New hypothesis HA8: on PLEX Elite the fall is the
  local background subtraction that the preset already has (a Gaussian of 60 um takes more from the middle
  of a wide vessel than of a narrow one: 0.35 x (erf(50 / 85) - erf(20 / 85)) = 0.12 V between 40 and 100
  um, or -0.02 V per 10 um). To test: the slope on rendered P3 pictures with and without it.
- 09:00  **A4** `scripts/a4_compose.py` -> `out/a4/` (the composition as the final text has it, on the units
  networks with their own depths and layer files, as the attacker's X10: looks by height with 8 looks seen;
  the tail as a second speckled projection of the cells above; the gain of a slab on its in situ flow
  only; zone noise, removal, display of 3.9 and 3.11; each change can be switched off).
  A3 on `units_2001_3`, saturated flow, 3 seeds, 37 s, 0.72 GB; real ROSE-1 (all 39 scans, the judge's
  stored medians) in brackets:
    superficial: ridges 0.549 (0.556), dimmest tenth 0.420 (0.407), beading 0.155 (0.177), grain 0.112 (0.098),
      gap beside a ridge 0.127 (0.135), median 0.243 (0.235), density 0.399 (0.314), skeleton 19.1 (13.8)
    deep with removal: grey on wide superficial vessels 67 against 77 beside them (63 against 70), copy -0.07
      (-0.05), correlation with the superficial slab 0.05 (0.148, quartiles 0.04 to 0.22), ridges 0.681 (0.667),
      zone mean 0.126 and SD 0.078 (0.114, 0.078), density 0.52 (0.40), skeleton 26.7 (20.3)
    deep without removal: 116 of V 189 on wide vessels = 0.61 V (the tail weight), correlation 0.27
    both complexes: median 0.49 (0.335), density 0.72 (0.49): too full, as before (N5)
  So faults 5 and 8 are gone with their remedies at 3 mm: the attacker's X4 had, as version 1 specified,
  grey 95 on wide vessels, copy +0.15, deep zone 0.137, correlation without removal 0.57.
- 09:04  **Fault 9 checked by a run, and the attack's remedy not taken.** The attack is right that K as a straight
  line in the thickness is not the profile the export designer fitted with (K at 0.3 mm 2.6 to 3.3 against
  5.5 to 6.3; read again in `attack_work/x9_surfaces.json`). But the two real statistics that exist decide
  for the straight line. A3 superficial, eyes 2001 and 57 of the units design, real in brackets:
    straight line (version 1):                zone mean 0.037 / 0.036 (0.024), SD 0.042 / 0.044 (0.033), black
                                              share 0.30 / 0.35 (0.40); black share of the whole picture
                                              0.016 / 0.025 (0.019)
    K = min + (full - min)(1 - exp(-t / 12)): zone 0.054 / 0.044, 0.046 / 0.047, black 0.13 / 0.26; picture 0.007 / 0.013
    the same from a floor of 6 um:            zone 0.045, 0.044, black 0.22; picture 0.009   (eye 2001)
    scale 20 um, floor 4 um:                  zone 0.044, 0.044, black 0.22; picture 0.010   (eye 2001)
  The saturating law fills the zone itself with noise, because in the layer model the slab is already 5 to
  16 um thick inside the zone; and the export prototype, which has the fitted profile, has too few black
  pixels in the whole picture (0.011 against 0.019, the judge's table). So the straight line stays, the
  share of black pixels in a ring round the zone and in the whole picture become explicit statistics of
  fit step 4, and the saturating form is named as the next thing to try if core and ring cannot be met
  together. The deep zone with the gain on flow only: 0.116 to 0.118 V, SD 0.077 (real 0.114, 0.078).
- 09:05  Running the same composition for A6, T6, P6 on `units_2001_6` and for T3, P3 on `units_2001_3` (in the
  background, one process); meanwhile reading.
- 09:10  **A4 at 6 mm and on the other devices** (`out/a4_batch1.log`, `out/a4/a4_*.json`; `units_2001_6` and
  `units_2001_3` with their own surfaces, saturated flow, 3 seeds; 67 to 99 s and 0.74 to 1.34 GB at 6 mm).
  These runs still had the saturating cell law switched on, so their zone numbers are not quoted; they are
  run again with the straight line (batch 2).
  **Fault 2 is gone with the limit of 8 looks**, real in brackets, version 1 from the attacker's X10 after "v1":
    A6 deep without removal: 113 of V 183 on wide superficial vessels = 0.62 V (0.63 V; v1 0.96 V), copy 0.37
      (0.48; v1 0.80), correlation of the two slabs 0.40 (0.32; v1 0.68)
    T6 deep with removal: grey 64 on wide vessels against 59 beside them (70 against 78; v1 201 against 73),
      copy +0.03 (-0.05; v1 +0.75)
  **Fault 6, the unit V**: A6 V at grey 183 and 99th percentile 206 (real 189 and 202; v1 209 to 216 and 221 to
  225). Plateau over V per 10 um of width, read on the rendered 6 mm pictures by the same lines as the real
  ones: A6 +0.0000 +- 0.0006 (332 pieces), T6 +0.0007 +- 0.0011 (159), P6 -0.0028 +- 0.0006 (530); version 1
  had +0.009 to +0.013. So the chain is flat now; the real pictures are not (A3 result above): the fall on
  AngioVue and PLEX and the small rise on Triton are not in the chain. At 3 mm a rendered slope cannot be
  read on one network (-0.03 +- 0.012 on 118 to 138 pieces of the same few vessels on A3 and T3 alike).
  Price of the limit: wide vessels of a 6 mm field are grainier than in version 1, where the widest had 20
  looks: A6 0.112 (real 0.086; v1 0.091), and ridges stand higher against the lower V: A6 0.544 (0.492; v1
  0.47), T6 0.557 (0.512; v1 0.56).
  P6, which version 1 missed: ridges 0.709 (0.718), median 0.425 (0.455), density 0.69 (0.68), skeleton 30.8
  (30.4), wide vessels 59.7 um (57.0); grain 0.206 (0.107) and beading 0.210 (0.173) too high.
  T3 with a white per picture: V 209 and 99th percentile 239 (real 239 and 239), ridges 0.579 (0.513), beading
  0.165 (0.159), grain 0.116 (0.062), gap 0.157 (0.159); deep with removal: copy -0.12 (-0.005), ridges 0.684
  (0.624). P3: ridges 0.626 (0.514), beading 0.175 (0.171), grain 0.163 (0.076), black share of the picture
  0.096 (0.201), zone 0.117 V, SD 0.068, black 0.059 (0.108, 0.048, 0.008); deep density 0.107 and skeleton
  5.5 (0.068, 2.9).
  HA7 seen already: on the one-volume devices the grain of wide vessels is twice the real one at the
  speckle that gives the real beading (T3 0.116 against 0.062, P3 0.163 against 0.076, P6 0.206 against
  0.107). Fault 7 stands as an open miss; batch 2 tries less speckle with a larger B and with more looks.
  HA8 at 3 mm: P3 with its local background -0.057 +- 0.014 (55 pieces), without -0.023 +- 0.010 (79): the
  background subtraction lowers the slope by about 0.03, as the arithmetic said, but 55 pieces decide
  nothing. Batch 2 puts a local background on P6, where there are 500 pieces.
- 09:11  Wrote `scripts/a6_motion_strip.py` (the attacker's X6 with strips of the merged picture) and
  `scripts/a7_gate.py` (the first checkpoint on a synthetic network and on the three cached ones); both wait
  for batch 2, one process at a time.
- 09:21  **A4, batch 2** (`out/a4_batch2.log`; the straight cell law is the default of the script again).
  Final numbers with the straight line, real in brackets:
    A3 `units_2001_3`: zone 0.036 V, SD 0.041, black 0.31 (0.024, 0.033, 0.40); black share of the picture 0.016
      (0.019). `units_57_3`: zone 0.034, 0.042, 0.36; ridges 0.611 (this eye has few wide vessels: V 185).
    A6: zone 0.033, 0.043, 0.40 (0.021, 0.039, 0.53); V 183 (189); ridges 0.542 (0.492); beading 0.162 (0.164);
      grain 0.112 (0.086); wide vessels 66.9 um (64.9); density 0.37 (0.29); skeleton 11.6 (8.1)
    T6: zone 0.053, 0.057, 0.21 (0.042, 0.061, 0.26); black share of the picture 0.011 (0.010); ridges 0.553
      (0.512); beading 0.168 (0.151); grain 0.111 (0.053); density 0.31 (0.33); skeleton 7.6 (9.4)
    T3: zone 0.044, 0.056, 0.28 (0.027, 0.040, 0.34); black 0.024 (0.018); deep zone 0.098, 0.048 (0.073, 0.028)
  **HA7 (fault 7), T3 on `units_2001_3`, 2 to 3 seeds, a white per picture**; real: ridges 0.513, dimmest tenth
  0.390, beading 0.159, grain 0.062, median 0.262, density 0.335, skeleton 15.7:
    speckle 0.45, B 0.32 (version 1's numbers)   ridges 0.578, tenth 0.422, beading 0.164, grain 0.118, median
                                                 0.272, density 0.401, skeleton 18.4
    speckle 0.30, B 0.32                         0.589, 0.453, 0.132, 0.087, 0.299, 0.447, 21.3
    speckle 0.30, B 0.50                         0.524, 0.394, 0.142, 0.084, 0.255, 0.370, 17.3
    speckle 0.35, B 0.32, 16 looks seen          0.571, 0.435, 0.142, 0.094, 0.286, 0.421, 19.9
  HA7 CONFIRMED in its strict form (no setting has grain 0.062 and beading 0.159 together: the grain stays
  0.02 above), but the miss is not a factor of two any more: with less speckle (four repeats) and a larger
  overlap constant the Triton has ridges, dimmest tenth, median and skeleton near and beading and grain each
  at the edge of the tolerance. So D5's "no device has a fitted B" does not survive the loss of the ceiling:
  B becomes a start value from Su's table that fit step 2 may move on the one-volume devices. More looks
  (16) do less than a larger B.
  **HA8 CONFIRMED in direction and size, at 6 mm**: P6 without a local background -0.0028 +- 0.0006 (530
  pieces), with 0.2 x a Gaussian of 72 um -0.0088 +- 0.0011 (359 pieces); the arithmetic gives -0.010 for
  that amount. Real P6: -0.015. With it the black share of the picture is 0.028 (real 0.035; without 0.003),
  but V falls to grey 132 behind the fixed white and the slab reads emptier (density 0.55 against 0.69 and
  the real 0.68): the white and the noise floor have to be fitted with it. So on PLEX the fall of the
  plateau with width is what a local background subtraction does; it becomes a statistic of fit step 6.
  On AngioVue nothing in the chain gives the real fall (-0.027 at 6 mm): open, named as a risk.
- 09:21  Batch 3 running: the start values that these runs suggest, once each (T6 and P6 with speckle 0.30, P3
  with 0.30 and B 0.55, A6 with 12 looks), and T3, P3 on the second eye.
- 09:27  **A4, batch 3** (`out/a4_batch3.log`): the start values that batch 2 suggested, once each, 2 seeds.
    T6, speckle 0.30 (B 0.52 of Su's table): ridges 0.559 (0.512), dimmest tenth 0.376 (0.384), beading 0.138
      (0.151), grain 0.078 (0.053; with 0.45: 0.111), median 0.278 (0.275), density 0.348 (0.334), skeleton 8.8
      (9.4); deep with removal: 67 on wide vessels against 67 beside, copy +0.004 (-0.05)
    P6, speckle 0.30: ridges 0.694 (0.718), beading 0.164 (0.173; with 0.45: 0.210), grain 0.144 (0.107; 0.206),
      median 0.451 (0.455), density 0.728 (0.677), skeleton 31.5 (30.4)
    P3, speckle 0.30 and B 0.55: ridges 0.563 (0.514; with 0.45 and 0.32: 0.626), beading 0.151 (0.171), grain
      0.107 (0.076; 0.163), median 0.280 (0.205), density 0.393 (0.283), skeleton 17.4 (12.0): still too full
      with saturated flow
    A6, 12 looks seen: ridges 0.503 (0.492; with 8 looks 0.542), dimmest tenth 0.343 (0.361), beading 0.157
      (0.164), grain 0.100 (0.086; 0.112), median 0.250 (0.243), density 0.317 (0.291), skeleton 9.8 (8.1);
      deep without removal 116 of V 184 = 0.63 V (0.63), copy 0.42 (0.48), correlation 0.44 (0.32)
    T3 on the second eye (`units_57_3`), speckle 0.30 and B 0.50: ridges 0.578, beading 0.136, grain 0.060
      (0.062), V 236 beside a 99th percentile of 240 (real: equal); P3 on the second eye, 0.45 and 0.32:
      ridges 0.636, grain 0.151
  So the six presets get start values that have each run once in the final chain: speckle 0.45 on
  AngioVue (two volumes, two repeats), 0.30 on Triton and PLEX; B of Su's table except T3 (0.50) and P3
  (0.55); 8 looks seen except A6 (12). They are start values (kind E) for fit step 2, not fits: one
  network or two, two or three seeds, saturated flow. That A3 wants 8 looks and A6 12, on one instrument,
  is a warning that the looks are a model of an effect (risk R6).
- 09:28  Batch 4 running in this order, one process: the first checkpoint on the synthetic network with wrong
  chains (A7), the `visible` rule (A5), the checkpoint on the three cached networks (A7), strips of the
  merged picture (A6).
- 09:31  **A7, the first checkpoint on a synthetic network** (`scripts/a7_gate.py synthetic 24 variants` ->
  `out/a7_gate_synthetic.json`, `.log`; 206 s). The network is built by `gate_network()` in that script: two
  families of straight 6.5 um capillaries 120 um apart at 20 and 110 degrees, three straight vessels of
  60 um, an empty disc of 0.3 mm radius; 24,722 pieces. Final chain as the checkpoint has it (A3, speckle
  0.45, 8 looks, no noise, tails or motion; white 1.30 V, 84 levels), the judge's measures, 24 seeds:
    capillary ridges 0.4530 V (SD between seeds 0.0036), beading 0.1679 (0.0021), grain of wide vessels
    0.1128 (0.0044), ridge width 18.27 um (0.02), wide vessels 63.5 um (0.2); the six means of four seeds
    lie in 0.4485 to 0.4552, 0.1671 to 0.1696, 0.1114 to 0.1157.
  HA6 CONFIRMED. Wrong chains, mean of four seeds (ridges, beading, grain):
    speckle 0.35: 0.477, 0.141, 0.089      speckle 0.55: 0.429, 0.194, 0.134
    no limit on the looks: 0.413, 0.168, 0.093      version 1 (one look per cell, no limit): 0.416, 0.170, 0.098
    B 0.60: 0.360, 0.184, 0.113      beam 11.8 um: 0.438, 0.158, 0.112      smooth_px 0.8: 0.345, 0.119, 0.063
    one volume: 0.462, 0.214, 0.145      speckle_corr 0.5: 0.452, 0.169, 0.120
    one look per touched cell with 8 cells seen: 0.447, 0.170, 0.114      no travel of the beam: 0.455, 0.172, 0.113
  With windows of 0.441 to 0.465, 0.158 to 0.178 and 0.101 to 0.125 for the mean of four seeds a right
  chain passes (every mean of four inside, with 2 SDs of room) and eight of the eleven wrong chains fail.
  Not caught, and left to tests of their own: looks by height against one look per cell (all capillaries of
  this network lie at one depth; T-A9 tests the step), the travel of the beam (T-A6), the correlation of
  the speckle (T-A9).
- 09:37  **A5, the `visible` rule** (`scripts/a5_visible.py` -> `out/a5_visible_*.json`; A3, final chain with zone
  noise, tails, removal and the flow gain; label on the picture grid; the engineering judge's detector
  over 20 noise seeds). Dice, and centre-line pixels above the noise that the label misses:
    superficial, version 1's rule: 0.947 (0.1 %), units 0.950 (0.1 %), mesh with slow flow 0.941 (2.1 %)
    superficial, with the gain of the looks and the noise level in the width: 0.946 (0.0 %), units 0.949 (0.0 %), 0.947 (0.0 %)
    deep, version 1's rule: 0.887 (14.9 %), 0.885 (15.3 %), 0.821 (24.2 %)   = the attack's fault 3 in the final chain
    deep, new rule: 0.946 (2.3 %), 0.945 (2.6 %), 0.931 (2.6 %)
  HA4 CONFIRMED: target V3 (0.90 in both slabs) is met by the new rule on the three configurations run.
  The width clause alone is worth 0.01 to 0.02 in the deep slab.
- 09:40  **A7 on the three cached networks** (`out/a7_gate_networks.log`, `out/a7_gate_<net>.json`; 16 seeds each,
  the checkpoint's settings, final chain). Mean and SD between seeds:
    mesh_2001_3    ridges 0.5434 (0.0053), beading 0.1583 (0.0026), grain 0.1125 (0.0051), median 0.2764 (0.0022)
    units_2001_3   0.5472 (0.0043), 0.1614 (0.0023), 0.1166 (0.0077), 0.2455 (0.0013)
    growth_2001_3  0.5480 (0.0054), 0.1544 (0.0036), 0.1156 (0.0065), 0.2620 (0.0015)
  The twelve means of four seeds lie in 0.5408 to 0.5514, 0.1536 to 0.1636 and 0.1102 to 0.1179. Windows
  for T-A18 (b): ridges 0.530 to 0.562, beading 0.147 to 0.169, grain 0.100 to 0.128, median per network.
  (Version 1's windows, 0.50 to 0.54 for the ridges, were of the chain without the limit on the looks.)
- 09:42  **A6, strips of the merged picture** (`scripts/a6_motion_strip.py angiovue_3mm 200 0.4 0.3` ->
  `out/a6_motion_strip_angiovue_3mm_0.4_0.3.json`; the attacker's X6 with strips added; version 1's
  projection, which does not matter for a line detector; 200 nominal pictures).
  First the attack's numbers, read again in its files: on A3 111 held offsets of one volume without a line
  were planted and 8 of their 222 ends found; on P3 60 of the 156 ends of offsets of 2 px or more; T3 has
  1.40 bright lines per picture of which 0.66 are planted events. Confirmed as reported.
  HA5 CONFIRMED. A strip that displaces a run of picture lines in both volumes is found: of the 67 strips
  of 2 px or more 44 starts and 48 ends (69 %), of the 74 smaller ones 21 and 31 (35 %). Breaks per picture
  0.44 along rows and 0.315 along columns at strip rates of 0.4 and 0.3 (X6 without strips: 0.03 and 0.01;
  real 0.23 and 0.18). So the start values are 0.21 and 0.17 strips per picture, and a break rate on a
  merged device can be fitted with rates that are not absurd. Bright lines 0.085 and 0.095 per picture
  (real 0.08 and 0.15), unchanged by the strips.
- 09:43  Batch 5: every preset once more at the start values that the final text gives it, three seeds (`a4_compose.py
  ... start`), so that all tables of the specification come from one set of files.
- 09:54  **A4, batch 5** (`out/a4_batch5.log`, files `out/a4/a4_<preset>__<net>__sat__start.json`): all six presets
  at the start values of the final text, three seeds; the two eyes of the units design at 3 mm, eye 2001
  at 6 mm. `scripts/tables.py` writes the tables of the specification from these files and from the
  measuring judge's stored per-picture numbers of the real sets (`spec_parts/gen/*.md`,
  `out/real_development.json`); for ROSE-1 it takes the training folder only (30 scans), so the real
  column of A3 in the new tables is of the development part. A star in a table marks a rendered value that
  is not "near" by the judge's rule. In short:
    near on every preset: widths of wide vessels and ridges; ridges over V but for one eye of T3
    beading: 0.02 low at 3 mm on every device (A3 0.156 / 0.152 against 0.176)
    grain: near on A3, A6, T3; 0.03 high on T6, P3, P6
    zone of the superficial slab: near on AngioVue and Triton; P3's SD and black share off
    deep slab: grey on wide superficial vessels near everywhere but P6 (30 against 55: the residue 0.26 is
      too small there); correlation of the slabs after removal low on Triton (0.03 to 0.06 against 0.24 to 0.27)
    3 mm slabs 10 to 40 % too full by the fixed rule with saturated flow; 6 mm slabs within 10 %
  Timings (shared machine): occupancy with looks 12 to 23 s at 3 mm and 61 to 96 s at 6 mm, beam and law 3
  to 7 s and 4 to 17 s, one acquisition of three slabs 1.7 to 3.9 s and 3.4 to 9.8 s, peak 0.54 to 0.74 GB
  and 0.72 to 1.33 GB.
- 10:00  **A8** `scripts/a8_lumen_along.py mesh_2001_3` -> `out/a8_lumen_along_mesh_2001_3.json`. H: the beading
  that the speckle does not give (0.02 at 3 mm) could come from a lumen that varies along a capillary (the
  capillary specification has one lumen per vessel between two junctions). Roughest form: every capillary
  piece its own factor on the radius, SD of the logarithm 0, 0.13, 0.25; first checkpoint's rendering, 4
  seeds. R: beading 0.158, 0.158, 0.159; ridges 0.541, 0.550, 0.572. REFUTED in this form: pieces of 10 um
  under a beam of 8.6 um average out, and the larger lumens only make the capillaries brighter. A variation
  that is correlated over tens of micrometres along a vessel was not tried. Not proposed to the capillary
  specification.
- 10:02  Correction to the entry of 09:42. The start values of the strip rates of A3 are 0.18 (rows) and 0.22
  (columns), not 0.21 and 0.17: the rates run (0.4, 0.3) are scaled by the real break rates of the ROSE-1
  training folder (0.20 and 0.23 per picture; all 39 scans: 0.23 and 0.18) over the 0.44 and 0.315 found.
  A fit target has to be of the development part, and this one was not.
- 10:05  **The specification assembled.** `build_spec.py` joins `spec_parts/p00` to `p97` into
  `design/instrument_spec.md`. Text of version 1 that did not change is carried over by its line numbers
  (`{{V1 a b}}`), so that nothing is retyped; the tables of the final chain against the real sets are
  written by `scripts/tables.py` from the stored runs (`spec_parts/gen/*.md`), so that no number of them
  is copied by hand. Version 1 stays beside it as `design/instrument_spec_v1.md`.
- 10:06  **A9** `scripts/a9_small_checks_copy.py`: the attacker's X15 run again, unchanged but for the import.
  R: (b) share of zeros of the zone noise in tissue 1.03 %, SD between fields 3.3 % of it, 78 of 200 fields
  further than 3 % from the mean; in the pit 26.6 %, 0.9 %, 0 of 200: as the attack says, T-A12 reworded.
  (c) plateau gain 1.599, 1.741, 1.916 at speckle settings 0.82, 1, 1.22; SD of the logarithm of the
  plateau 0.045, with `display_gain` 0.067: as the attack says (fault 10). (a) the coverage of the ramp:
  0.912 to 1.119 at half a fine pixel as the attack says, but 1.000 to 1.161 at 0.3 and 1.000 to 1.237 at
  0.2 fine pixels, which its sentence "below half a fine pixel 0.91 to 1.13" does not cover. See A10.
- 10:09  **The last reading**, from the first line, as the one who has to build it. H: a text rewritten in
  parts has places where the parts no longer agree, and places where a formula can be read two ways. Found
  and fixed (the list is in `spec_answers.md`, section 6): the signature of `write_dataset` lacked seven
  options of the command; which fine maps the scene keeps for the labels; the `speckle_corr` row and two
  slab rows said "untested" where A4 had run them; the real zone numbers beside the two laws of K did not
  say that they are of all 39 scans; the white per picture was exact only for a black of 0; a cross
  reference; the `motion` setting is a factor on the strips too; the floor of the noise level under a
  display gain; the seeds and names of the data set command were not defined (and a 32-bit seed per scan
  gives two of 10,000 scans the same seed with a probability of about 1 %: 64 bits now); T-A5 asked for
  zero "three sigmas" from a lumen where scipy's filters end at four.
- 10:13  **A10, the ramp of the occupancy** (`scripts/a10_ramp.py` -> `out/a10_ramp.json`). H: the attacker's X15
  (a) does not show the worst case. At angle 0 it moves the vessel along itself, so the axis of a vessel
  along the grid never lies on the centres of a row of fine pixels; and it sums over a square window,
  whose corners cut a strip at 45 degrees (a loss of r / 283 of the area that is the window's). So the
  vessel is moved across itself (16 places, angles 0 to 45 degrees) and summed over whole columns.
  R, CONFIRMED: the rule of version 1, cov = clip(r - d + 0.5, 0, 1), is exact from half a fine pixel on
  along an axis, and below it covers too much: least to greatest 1.000 to 1.750 at 0.2 fine pixels (mean
  over the places 1.23), 1.000 to 1.333 at 0.3 (1.07), 0.937 to 1.128 at 0.45 (1.005). With a cap at the
  width of the lumen, cov = clip(r - d + 0.5, 0, min(1, 2 r)), the rule is exact along an axis at every
  radius; a single placement at another angle is within 0.90 to 1.12 from 0.3 to 1 fine pixel, 0.964 to
  1.048 from 1 to 2, 0.975 to 1.020 from 2 to 4 and 0.989 to 1.011 above; the mean over the places is
  within 1.2 % from 0.3 fine pixels on. The cap goes into 3.2 and T-R1 gets these tolerances.
  Who is touched: half a fine pixel is a radius of 1.2 um at 3 mm, 1.5 (P6), 1.9 (A6) and 2.3 um (T6). Of
  the networks that were run only `units_2001_6` on T6 has such lumens (20 % of its segments, 2.12 to
  2.34 um). The red-cell column (`scatter_inset_um` 0.9) would be touched on every 6 mm preset.
- 10:16  **A10, T6 again with the cap** (`a4_compose.py units_2001_6 triton_6mm start cap` ->
  `out/a4/a4_triton_6mm__units_2001_6__sat__cap__start.json`, `out/a10_t6_cap.log`; 70 s, 0.74 GB). H: the
  cap moves no number of the tables. R, CONFIRMED: ridges 0.5563 -> 0.5571 V, beading 0.1368 -> 0.1372,
  grain 0.0792 -> 0.0790, density 0.3477 -> 0.3475, skeleton 8.780 -> 8.772 mm/mm2; deep ridges 0.5072 ->
  0.5076, grey on wide vessels 67.46 -> 67.49. `chain2.occupancy_looks` has the cap as an option that is
  off by default, so the earlier runs can be repeated as they were.
- 10:22  `judging_instrument/spec_answers.md` written: all 27 faults real; 25 changed as asked or further; two
  remedies tested and not taken as proposed (the saturating law of K; "0.62 by construction"); three
  targets stated as not met (plateau against width on AngioVue and Triton; grain with beading on the
  one-volume devices; slab correlation after removal on Triton).
- 10:28  A second pass over the data set section: what `run.json` holds and how its digest is made, the name of
  a harness set (no name of a directory), what the first checkpoint catches and what it lets through
  (written into T-A18 from A7: it passes one look per touched cell, no travel of the beam and a speckle
  correlation of 0.5).

## Where things are at the end

- `design/instrument_spec.md`: the final specification (built by `answer_work/build_spec.py`).
- `design/instrument_spec_v1.md`: the specification as the attack found it.
- `judging_instrument/spec_answers.md`: what became of each fault.
- `judging_instrument/answer_work/scripts/`: `chain_attack.py` (the attacker's chain, unchanged),
  `chain2.py` (the final chain), `a1` to `a10` (the experiments), `a4_compose.py` (the whole composition),
  `tables.py`, `pieces_lib.py`, `show_a4.py`, `x4_presets.py`; numbers in `answer_work/out/`.

## What these experiments did not do

Nothing is fitted. Every run is one or two eyes, two or three seeds (16 to 24 for the checkpoint), one
network at 6 mm, saturated flow. Not run in either version: the policy labels, labels on the fine grid
and their registration, the randomiser, reflectance and blinks, the bench in the final chain, fields away
from the fovea, the slab `retina`, the data set command, anything on a network of the capillary
specification. Real pictures: OCTAGON, AROMA and the Edmond controls, and of ROSE-1 the 30 scans of the
training folder for one measurement (A3), numbers only; no picture of a real set was written.

- 10:29  Final build of `design/instrument_spec.md`: 2,742 lines, 241,121 bytes, md5
  230a7a93dd1b101d18b1fe9fb2019558 (`python build_spec.py`). Checked on the built file: no include left
  open, every table row has the columns of its head, the code block is closed. `instrument_spec_v1.md` has
  the md5 it had at 08:33 (13482388...). The repository is as it was (`git status` empty).
