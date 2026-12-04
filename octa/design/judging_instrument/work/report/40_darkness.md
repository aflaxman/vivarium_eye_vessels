## 4. The darkness (item 8)

Both designers report dim renderings and point at the stand-in's capillaries. I rendered the three designs'
networks as they are, with capillary lumens times 1.2, 1.35 and 1.5, and with every capillary 5, 6, 7 or 8 um
wide, in both prototypes, and measured everything with the code of section 1 (`work/tables/darkness.md` has every
row; chart: `sheets/chart_lumen_series.png`).

### 4.1 What is dark and what is not

Median grey level of the superficial slab, nominal acquisition:

@MEDIAN_TABLE@

- Only the thin-volume prototype is too dark in the superficial slab. At 3 mm: by 27 to 41 % on the stand-in, by
  30 to 48 % on the designs' networks (and by 60 % against the Edinburgh regions). At 6 mm on the designs'
  networks: by 22 to 27 % on AngioVue HD (near by the spread of the real pictures), 28 to 31 % on Triton, 42 % on
  PLEX Elite.
- The export prototype is too bright there. At 3 mm: by 5 to 50 % on the stand-in, 14 to 77 % on the designs'
  networks (11 % against the Edinburgh regions). At 6 mm on the designs' networks: twice the real median on
  AngioVue HD (86 to 95 against 45), 28 to 40 % on Triton, and right on PLEX Elite (74 to 80 against 79). What its designer calls dim are the brightest structures of deep slabs
  (99th percentile of the deep AngioVue slab: real 203, stand-in 170, designs 181 to 190; Triton: 215, 176, 192
  to 208). Section 4.5 shows that a display factor, not the network, is the larger part of that.
- So the two prototypes do not share a darkness. One network set, one too dark and one too bright: the network
  cannot be the common cause.

### 4.2 Is it the stand-in's capillaries? No

The designs' capillaries are wider than the stand-in's (medians 6.5, 6.1, 6.8 um against 5.6 um) and no sparser
(20 to 23 mm/mm2 in the superficial slab against 25), yet the thin-volume prototype renders them as dark as the
stand-in (24 to 27 against 27 on AngioVue, 38 to 44 against 46 on Triton). Two things cancel: wider lumens are
brighter, but the designs carry speeds, and the prototype's flow response dims slow capillaries; the stand-in has
no speeds and is drawn saturated.

Thin-volume prototype, AngioVue 3 mm, ranges over the three designs (seed 2001; real ROSE-1 in the head):

| capillaries | superficial: median grey (46) | density (0.314) | skeleton, mm/mm2 (13.8) | both complexes: median grey (67) | density (0.488) |
|---|---|---|---|---|---|
| as built, their speeds | 24 to 27 | 0.19 to 0.23 | 7.5 to 8.8 | 64 to 68 | 0.50 to 0.56 |
| as built, speeds times 5 | 30 to 33 | 0.24 to 0.26 | 9.1 to 9.5 | 71 to 75 | 0.60 to 0.63 |
| as built, no speeds (all saturated) | 31 to 37 | 0.25 to 0.26 | 9.3 to 10.2 | 74 to 77 | 0.62 to 0.66 |
| times 1.2, saturated | 38 to 44 | 0.29 to 0.33 | 11.9 to 14.1 | 82 to 86 | 0.71 to 0.74 |
| times 1.35, saturated | 43 to 50 | 0.34 to 0.38 | 14.7 to 17.4 | 89 to 93 | 0.76 to 0.79 |
| times 1.5, saturated | 48 to 56 | 0.38 to 0.44 | 17.0 to 20.6 | 96 to 101 | 0.80 to 0.82 |
| every capillary 6 um, saturated | 31 to 34 | 0.23 to 0.24 | 8.4 to 8.7 | 69 to 74 | 0.57 to 0.63 |
| every capillary 8 um, saturated | 40 to 44 | 0.29 to 0.30 | 11.7 to 12.8 | 82 to 86 | 0.73 to 0.75 |
| stand-in as it is (5.6 um, no speeds) | 27 | 0.18 | 6.5 | 66 | 0.50 |
| stand-in times 1.35 | 37 | 0.24 | 9.2 | 82 | 0.73 |
| stand-in times 1.5 | 42 | 0.29 | 12.5 | 90 | 0.79 |

- The thin-volume designer's own experiment is reproduced to the grey level (stand-in times 1.35: 27 to 37).
- The designs' slow speeds cost 5 to 10 grey levels. With the speeds that adaptive optics measures in human
  capillaries (1.2 to 1.5 mm/s; the designs: 0.18 to 0.31 mm/s) or with none, the designs render at 30 to 37:
  3 to 10 grey levels above the stand-in, where 19 are missing.
- To reach the superficial slab of ROSE-1 this prototype needs saturated capillaries of 8 to 9 um. That is the
  upper edge of the lumens of histology (6.9 to 8.3 um) and well above the red-cell column that adaptive optics
  sees (4.3 to 5.8 um). And it is the wrong medicine for the slab of both complexes, which is right as built and
  becomes 25 to 40 % too bright and half again too dense with wider capillaries. No single lumen fits this
  prototype to both slabs of the same scans.
- Triton and PLEX Elite 3 mm (same prototype, seed 2001; real medians 63 and 43): as built with speeds 38 to 44
  and 26 to 27; without speeds 53 to 56 and 30 to 31; every capillary 8 um without speeds 66 to 70 and 35 to 37.
  On Triton, whose preset has an axial gate of 8 um and a shorter time between scans (3.7 ms), the darkness is
  mostly the speeds: without them the designs are within 16 % of the real median and at the real density (0.31
  to 0.32 against 0.335). On PLEX Elite the slab stays 15 to 30 % low at any lumen.

Export prototype, AngioVue 3 mm superficial (real ROSE-1: ridges 0.556 V, median grey 0.235 V, density 0.314,
skeleton 13.8 mm/mm2):

| capillaries | ridges / V (mesh, units, growth) | median grey / V | density | skeleton, mm/mm2 |
|---|---|---|---|---|
| as built (6.5, 6.1, 6.8 um) | 0.70, 0.74, 0.68 | 0.39 to 0.41 | 0.54 to 0.56 | 23.6 to 26.5 |
| every capillary 5 um | 0.61, 0.66, 0.60 | 0.36 to 0.37 | 0.51 to 0.53 | 20.6 to 23.0 |
| every capillary 6 um | 0.65, 0.71, 0.65 | 0.39 to 0.40 | 0.55 to 0.57 | 21.4 to 24.1 |
| every capillary 8 um | 0.72, 0.78, 0.73 | 0.45 | 0.61 to 0.63 | 21.5 to 24.7 |
| times 1.5 | 0.78, 0.82, 0.78 | 0.48 to 0.49 | 0.63 to 0.66 | 21.1 to 24.7 |
| as built, flow response switched on | 0.64, 0.70, 0.62 | 0.30 to 0.35 | 0.46 to 0.50 | 18.9 to 20.4 |
| flow response on, speeds times 5 | 0.66, 0.73, 0.66 | 0.38 to 0.40 | 0.54 to 0.56 | 20.9 to 23.1 |
| flow response on, every capillary 5 um | 0.55, 0.61, 0.56 | 0.27 to 0.30 | 0.41 to 0.45 | 16.1 to 18.1 |

Wider capillaries move every number of this prototype further from ROSE-1. It lacks what the other has too much
of: at nominal it does not read speeds, draws a capillary without flow at full brightness (section 6), and shows
every capillary of the slab within a narrow range of brightness (dimmest tenth of ridges 0.57 to 0.59 V against
0.41 real). With its alternative flow response switched on and the designs' slow speeds, the dim tail appears
(0.43 to 0.49) and median and density come a third of the way down; with the published speeds the gain is gone.

### 4.3 Which lumen, which B, which beam (and which gate)

The brightness of a capillary against a wide vessel is set by four numbers in these models: lumen, the constant
B of Su's overlap law, the beam, and in the thin-volume prototype the axial gate. Bench facts: Su's chip gives B
0.32 at a sampling step of 11.5 um (0.47 and 0.63 only at 17.4 and 23.0 um; an AngioVue 3 mm scan has 9.9 um);
Mo found a widening of +5.7 um (two standard errors 0.4 um) over lumens of mean 14.2 um, and no dependence on the
lumen. Real fact: capillary ridges of the superficial slab at 0.556 V (ROSE-1) and about 0.64 V on the same scale
(Edinburgh regions; section 4.4).

A lone noise-free capillary of 6 um reads 0.52 of the plateau in the export prototype and 0.23 in the thin-volume
prototype (AngioVue 3 mm; all presets in section 5.7). A ridge in the mesh of a rendered eye reads about 0.1 V
more than a lone capillary of its lumen (overlap of beds in a maximum projection, neighbours, speckle, the
choice of ridge pixels), so a real ridge brightness must be compared with renderings of a network, not with a
phantom.

Picture-plane law (the export prototype's; my grid of 20 pairs on phantoms, seven pairs in the rendered eye):

| beam FWHM | B | Mo's widening over Mo's lumens (5.7) | slope, um per um (none) | ridges in the eye at 5 / 6 / 7 / 8 um, V |
|---|---|---|---|---|
| 8.6 um | 0.20 | about 8 | -0.09 | 0.69 / 0.72 / 0.75 / 0.78 |
| 8.6 um | 0.32 (nominal) | 6.3 | -0.15 | 0.61 / 0.65 / 0.69 / 0.72 |
| 8.6 um | 0.47 | 4.8 | -0.21 | 0.53 / 0.57 / 0.62 / 0.65 |
| 8.6 um | 0.63 | 3.8 | -0.26 | 0.49 / 0.52 / 0.56 / 0.60 |
| 11.8 um | 0.32 | 8.2 | -0.15 | 0.59 / 0.64 / 0.68 / 0.72 (beam 12 um) |
| 11.8 um | 0.63 | 5.1 | -0.28 | 0.45 / 0.50 / 0.54 / 0.57 (beam 12 um) |
| 15 um | 0.32 | 10.5 | -0.15 | 0.59 / 0.63 / 0.66 / 0.70 |
| 15 um | 0.63 | 6.6 | -0.31 | 0.45 / 0.47 / 0.51 / 0.56 |

- Mo's mean fixes a line: beam 8.6 um with B about 0.38, 11.8 um with about 0.55, 15 um with about 0.75. Su's B
  allows only the short end of it.
- On that end (beam 8.6 um, B 0.32 to 0.38) the real ridge brightness stands for a lumen of about 4.5 um (ROSE-1)
  to 6.5 um (Edinburgh). With a beam of 11.8 um and B 0.55 it would be 6.6 um and about 9 um; with 15 um more
  than 8 um. Jointly consistent in this law: beam 8.6 to about 12 um, B 0.32 to 0.55, lumen 4.5 to 6.6 um. The
  export prototype's nominal pair lies inside; its excess against ROSE-1 is worth 1 to 2 um of lumen.
- No pair gives a widening that is independent of the lumen. A vessel thinner than the resolution is drawn about
  15 um wide whatever its lumen, so capillaries are widened by 9 to 11 um and arterioles by 5 to 6 um.

Volume law (the thin-volume prototype's; my grid of nine sets on phantoms, four in the rendered eye):

| axial gate | B | lone 6 um capillary / plateau | Mo's widening over Mo's lumens | lumen at which the rendered superficial slab has the median of ROSE-1 |
|---|---|---|---|---|
| 18 um (nominal) | 0.26 (nominal) | 0.23 | 5.0 | 8 to 8.5 um |
| 18 um | 0.15 | 0.33 | 5.8 | not rendered (about 6 um by the phantom) |
| 10 um | 0.26 | 0.35 | 5.3 | 6 um |
| 5 um | 0.26 | 0.49 | 6.0 | under 5 um |
| 5 um | 0.47 | 0.38 | 4.5 | 6 um |

- Mo's mean does not choose between these (all within 1.2 um of 5.7; only a beam of 15 um, 9.5 um, is out). The
  capillary brightness does: with the nominal gate of 18 um and B 0.26, real brightness needs capillaries of 8 um
  and more; a gate of 10 um, or B 0.15, brings that to 6 um.
- In every set the slab of both complexes is a quarter to a half too bright when the superficial slab is right.

### 4.4 The real target is a range: two AngioVue 3 mm sets

The same cut-outs of 91 x 91 px, the same rule:

| superficial cut-outs | ROSE-1 (183 from 39 scans) | Edinburgh regions (55) | ROSE-1, slab of both complexes (183) | thin volume, designs | export, designs |
|---|---|---|---|---|---|
| median grey | 45 | 64 | 66 | 26 | 71 |
| median grey / V | 0.235 | 0.323 | 0.318 | 0.155 | 0.368 |
| capillary ridges / V | 0.593 | 0.681 | 0.663 | 0.43 | 0.73 |
| dimmest tenth of ridges / V | 0.424 | 0.516 | 0.503 | 0.27 | 0.59 |
| gap beside a ridge / V | 0.137 | 0.177 | 0.191 | 0.074 | 0.160 |
| vessel density, fixed rule | 0.320 | 0.472 | 0.453 | 0.20 | 0.53 |
| skeleton length, mm/mm2 | 13.8 | 22.3 | 21.3 | 8.4 | 24.9 |
| distance to the nearest vessel, um | 20.3 | 14.5 | 15.4 | 37.8 | 15.0 |
| autocorrelation at 1 px along rows | 0.715 | 0.661 | 0.657 | 0.813 | 0.741 |
| beading of ridges, CV | 0.176 | 0.166 | 0.169 | 0.174 | 0.119 |

- The two real sets differ by a factor of 1.6 in skeleton length and by 0.09 V in the brightness of capillaries.
  On every row the Edinburgh regions, which are called superficial and show the wide superficial vessels, have
  the numbers of ROSE-1's slab of both complexes. I cannot tell from the pictures which slab rule or software
  either set used; the look sheet (restricted folder) shows a full bright mesh in the Edinburgh regions and
  thinner meshes with darker gaps in ROSE-1.
- Anatomy puts 21 to 27 mm of capillary per mm2 in each plexus (research table of this project); the designs have
  20 to 23 mm/mm2 in the superficial slab. ROSE-1 shows 13.8 mm/mm2 by my rule, the Edinburgh regions 22.3.
  A real instrument shows between six tenths and all of the length; the export prototype shows all of it (24 to
  26), the thin-volume prototype a third (7.5 to 8.8).
- Inside each real set the pictures with more skeleton are the pictures with brighter capillaries (rank
  correlation +0.94 in ROSE-1, +0.92 in OCTAGON, +0.92 in AROMA). Length by a fixed rule measures how far the
  capillaries stand above the threshold.
- Neither prototype has an acquisition setting that moves capillaries against wide vessels. A weaker signal (-0.2
  to -0.6 log units) lowers background and plateau and leaves ridges where they were (export 0.677, 0.677, 0.675
  V; thin volume 0.37 to 0.45 V); 10 um of defocus widens ridges by 3 um and fills gaps.

### 4.5 The three slabs of a scan are not on one display scale, and the combined slab is no plain maximum

Measured on the 39 ROSE-1 scans (`slab_union.py`, `slab_transfer.py`; numbers only):

- Where the superficial slab is clearly the brighter of the two, the combined picture equals it (grey 50, 90, 130,
  170 become 51, 93, 139, 183). Where the deep slab is the brighter, the combined picture is darker than it (50,
  90, 130, 170 become 39, 71, 105, 142). The deep export is shown about 1.25 times brighter than the same
  structures in the combined export.
- 9.2 % of the pixels are in the fixed-rule mask of a single slab but not in the mask of the combined slab; 1.3 %
  the other way.
- In both prototypes the combined picture is 1.03 to 1.04 times the maximum of the two single pictures. In the
  thin-volume prototype 12 to 15 % of the pixels are in the combined mask and in neither single mask (it applies
  removal to the deep slab only and keeps full replicas in the combined slab); in the export prototype 3 to 4 %.

Two consequences. First, a real deep slab read against the superficial plateau is inflated by about 1.25: its
capillaries at 0.667 V are about 0.53 V on the common scale, like the superficial 0.556 V. The dim deep slabs of
both designers (export: brightest structures 170 against 203 on the stand-in; thin volume: ridges 0.44 to 0.49
against 0.667) are in good part this factor, which neither preset has. That miss is the instrument's. Second,
neither prototype can have the superficial slab and the slab of both complexes right at once: where the single
slabs fit, the combined slab is a quarter to a half too bright and too dense, in every variant of lumen, B, beam,
gate and flow that I rendered.

### 4.6 Verdict on the darkness

- The stand-in is not the cause. The designs' networks render as dark as the stand-in in the thin-volume
  prototype and brighter than real in the export prototype.
- In the thin-volume prototype the darkness is the instrument's: a capillary fills a third of its 18 um axial
  gate and reads 0.23 of the plateau at 6 um where the export prototype reads 0.52 and real ridges need about
  0.45. The instrument has to change (gate about 10 um, or B about 0.15, with 6 um capillaries), or the network
  has to supply saturated capillaries of 8 um and more, which anatomy does not support and which breaks the
  combined slab.
- The network's share is its speeds, not its lumens: capillaries four to seven times slower than adaptive optics
  measures cost the thin-volume prototype 5 to 10 grey levels, and would cost the export prototype as much if
  its flow response were switched on.
- In the export prototype nothing is dark in the superficial slab. Against ROSE-1 it is too bright and too
  dense; against the Edinburgh regions it is near. Its instrument law (beam 8.6 um, B 0.32) agrees with Su, with
  Mo's mean and with real ridge brightness for lumens of 4.5 to 6.5 um; what it lacks is any loss of capillaries.
- For both: the display scale of each slab and the way slabs combine have to be measured on real scans and built
  into the instrument before any slab but the superficial one can be judged.
