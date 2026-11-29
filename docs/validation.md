# Validation

How the realism of the simulated retinal vasculature was tested, what the tests found, and how
to repeat them. The model itself is described in [model.md](model.md).

**The result in four sentences.** The default model grows a complete, valid pair of trees on
every seed tried (30 of 30), with the gross plan of a healthy posterior pole: disc and fovea in
place, two temporal arcades, a vessel-free centre, alternating arterioles and venules, trunk
calibers and counts as in real eyes. Of 49 anatomical quantities, 34 lie within one tolerance of
their target (for most, the standard deviation between real eyes) and 4 lie more than two away,
all of them about junctions; of 31 image statistics, 30 have their mean inside the range of the
15 real eyes. In three blind panels no simulated image was called real by any judge (204
ratings), and the engine of this package was rated 5.7 out of 10 for realism against 8.9 for
expert masks of real eyes. The judges were AI vision models, not ophthalmologists or trained
graders; no human has graded these images.

Contents: [1. The reference data](#1-the-reference-data) ·
[2. The observation model](#2-the-observation-model) ·
[3. The scorecards](#3-the-scorecards) ·
[4. The blind panels](#4-the-blind-panels) ·
[5. The lesson about scorecards](#5-the-lesson-about-scorecards) ·
[6. How to repeat each step](#6-how-to-repeat-each-step) ·
[7. References](#7-references)

Lengths that anatomy fixes are given in disc-fovea distances (DFD): the distance from the centre
of the optic disc to the fovea of the eye itself, about 4.8 mm. A photograph gives it without
knowing its scale. Calibers are in micrometres (um) through the image scale of section 1.

## 1. The reference data

**The dataset.** The HRF (High-Resolution Fundus) image database holds 45 fundus photographs of
3504 x 2336 pixels, 15 of healthy eyes, 15 with diabetic retinopathy and 15 with glaucoma, each
with a binary vessel mask drawn by experts and a mask of the camera's field of view (Budai et
al. 2013). Every vessel pixel of the same masks was later labelled artery, vein or neither by
Hemelings et al. (2019): red, blue and green, a partition of the mask pixel for pixel. This
package uses the 15 healthy eyes, named `01_h` to `15_h`; eight have the optic disc on the right
of the picture and seven on the left.

**What a mask is.** A mask is a drawing that a person made on a photograph, not a measurement of
vessels. What follows from that is the subject of section 2; three facts matter already here.

- The masks come from two kinds of hand. Masks 01 to 10 are drawn in smooth strokes, masks 11 to
  15 are painted by hand with ragged edges.
- The thinnest strokes are 3 pixels (16 um) wide, and an expert stops following a twig where
  its true caliber falls to about 4.3 pixels (23 um). Capillaries and the last generations of
  arterioles and venules are not in the reference at all.
- Statistics and figures use the masks reduced by 4 to 876 x 584 pixels with a majority vote
  (the "working" image, 20.8 um per pixel). The dashes of thin vessels seen at that resolution
  are made by the reduction: at the resolution of the photograph a label is nearly one piece (3
  to 17 connected components per eye).

**Scale.** One pixel of a photograph is taken as 5.2 um on the retina, uncertain by 5 %
(`observation.UM_PER_NATIVE_PX`). Three derivations agree on 5.1 to 5.3 um: a 60 degree field
across the 3260 pixel circle of the field of view (5.3 um at 0.288 mm per degree); the
disc-fovea distance of the 15 eyes, 912 pixels, against 4.76 mm in the population (Jonas RA et
al. 2015; 5.2 um); and the disc diameters, 344 x 375 pixels, against published disc sizes
(1.76 x 1.92 mm in Jonas JB et al. 1988; 5.1 um). The frame is then 18.2 x 12.1 mm and the field
circle 17.0 mm across. An independent check of the derivation puts the central value at
5.1 ± 0.3 um; 5.2 um lies inside both intervals.

The dataset's own documents do not state the field angle of these photographs. Sixty degrees
rests on the camera (a Canon CF-60UVi according to the dataset's 2011 poster; the model is
listed with 60, 40 and 30 degree settings and none of 45, which was not checked against the
manufacturer's specification) and on anatomy: at 45 degrees the mean disc-fovea distance of the
15 eyes would be 3.6 to 3.8 mm, at or below the smallest value among the 2836 people of Jonas RA
et al. (3.76 mm). The sentence about a 45 degree camera on the dataset's page describes another
sub-dataset. The validation code of the earlier model assumed a 45 degree field, 17.6 um per
working pixel where this package has 20.8
([comprehensive_review.md](comprehensive_review.md), findings measurement-4 and 5).

**What is packaged.** The data is not redistributed. The vessel masks, the field-of-view masks
and the artery/vein labels of the 15 eyes are downloaded on first use (about 30 MB) and cached
under `~/.cache/vivarium_eye_vessels` (or `$VEV_DATA_DIR`); the package never reads the
photographs themselves. Packaged are three files of measurements made once on the data
(`src/vivarium_eye_vessels/vnv/data/`):

- `hrf_frames.json`: for each photograph the fovea and the optic disc (centre and diameters,
  placed by hand and checked against the disc centres published with the dataset), the circle
  of the field of view, and descriptors of the hand of its labellers;
- `hrf_anatomy_reference.json`: 48 anatomical quantities of each eye, measured on its labels;
- `hrf_structure_reference.json`: 31 image statistics of each eye and its map of wide vessels.

A model can therefore be drawn and evaluated without downloading anything. The data is needed
to show real masks beside simulated eyes, to make a blind panel, and to derive the three files
again (section 6.4), which gives the packaged values exactly.

**Limits of the reference.** Fifteen eyes, and probably fewer people: the times recorded in the
photographs pair right and left eyes minutes apart, which suggests eight persons (an inference;
the dataset does not say). One camera and one group of labellers. Healthy adults only. "The
range of the 15 real eyes" is therefore a small-sample range: a real eye held out of the
reference falls outside the range of the other 14 on 3.7 of the 31 image statistics on average
(0 to 10).

## 2. The observation model

`src/vivarium_eye_vessels/vnv/observation.py` models how a camera and an expert labeller turn
vessels into a vessel mask, so that a simulated network can be compared with real masks as one
drawing with another.

### 2.1 Why a network cannot be compared with a mask directly

A simulated network is a set of centrelines with true lumen calibers, every twig continuous
down to 10 um. A mask is what an expert drew. Compared directly, the two differ in ways that
have nothing to do with the vessels:

- Experts draw thin vessels narrower than they are, with a few brush sizes, and stop where a
  vessel is no longer detectable on the photograph. A network drawn at its true calibers has
  two and a half times the vessel length of a mask (in the field of a photograph a simulated eye
  holds about 1,100 mm of vessels, of which an expert would label 450 mm) and none of its broken
  thin vessels.
- Where the eye sits in the frame, which eye it is and the outline of the field of view differ
  from photograph to photograph; a simulation drawn with the fovea at the centre of one fixed
  frame is recognisable by that alone.
- Statistics of fragmentation, free ends and thin-vessel share respond to the drawing more than
  to the network: 0.3 pixels of stroke width changed the number of connected pieces per image
  by 70 % in a first attempt at this model.

None of this is hypothetical. The earlier model's objective counted the dots and dashes that its
own rasteriser made of vessels parked at a caliber floor (comprehensive review, findings
flow_plexus-04 and realism-11). And in the first blind panel, where simulated networks were
still drawn at their true widths in one fixed frame, the forensic judge could tell every
simulated tile by its constant-width strokes, by the one field mask that all of them shared and
by the fovea at the exact centre of the frame, whatever its vessel pattern (section 4.5).

### 2.2 What it does

`observation.render(nodes, frame, seed)` takes a node table in mm and the name of one of the 15
photographs, and returns the mask that the expert of that photograph would have drawn:

1. **Frame.** The network is placed in the frame of the photograph: its fovea where that
   image's fovea is (never at the centre of the frame), mirrored when that eye's disc is on the
   left, under that image's field of view.
2. **Labeller.** The network is drawn at the resolution of the photograph the way the expert of
   that photograph drew: which stretches of a vessel are seen, how wide the stroke is, how
   ragged its edge (2.3).
3. **Artery/vein labeller.** Every stretch that is drawn gets the colour that the experts of the
   artery/vein labels would have given it: artery, vein or unassigned (2.4).
4. **Reduction.** The drawing is reduced exactly as the real masks are: a working pixel is
   vessel when more than half of its 4 x 4 block is.

The model never adds, moves or bends a vessel. Whether and how wide a stretch is drawn depends
only on its caliber and on local random noise. The same node table, frame and seed always give
the same picture. What a network must provide in return: true lumen calibers, and twigs
continued well below the visibility threshold. A network must not break, hide or dot its own
vessels to look like a mask.

### 2.3 The labeller: each rule and the measurement behind it

Every parameter was measured on the 15 expert masks and photographs at the resolution of the
photographs, and is kept in pixels (`observation.PARAMS`, where each has its evidence in a
comment); values in um are at 5.2 um per pixel.

| Rule | Parameter and value | Measurement behind it |
|---|---|---|
| A vessel is drawn at its true width only above a caliber; below it the stroke is caliber^2 / that caliber wide, so a vessel of 4.3 px gets a 3 px stroke | `d_true_px` 6.23 px (32 um) | On the photographs the absorbance integrated across a vessel grows as the square of its diameter (fitted exponent 1.5 to 2.1, median 2.0). Calibrated on labels 8.5 to 14.5 px wide, it gives the true caliber under strokes of each width: strokes of 3.0 to 8.1 px hold vessels of 4.4 to 8.0 px (medians of the 15 eyes), which the law follows within 0.2 px |
| Thin twigs are drawn with one usual brush, kept to the twig's end | `w_usual_px` 4.2 px (22 um); six labellers have a wider one of their own, 4.6 to 5.7 px | The free ends of labelled twigs are 4.24 px wide (median of 15 eyes) over their last 15 px and the same further back, although the caliber there has faded to 4.6 px; 12.8 % of all label length is 4.0 to 4.5 px wide |
| Twigs that are thin throughout get the finest brush | `w_min_px` 3.0 px (16 um); `brush_lag_px` 75 px | In masks 01 to 10, 0.7 % of the label length is under 3 px wide, 3.9 % under 3.5 px and 7.3 % under 4.0 px; 14 % of the free ends are under 3.5 px |
| An expert stops following a vessel below a caliber | `d50_px` 4.34 px (22.6 um); 9 % higher in the frames of the hand-painted masks | The true caliber over the last 30 px of the free ends of labelled twigs is 4.60 px (median of 15 per-eye medians, range 3.74 to 5.15; 49 to 229 ends per eye); with a threshold of 4.34 px the model's own ends read 4.60 px. Beyond a real end the integrated absorbance is 11 % of the value inside: labels end where the vessel stops being detectable |
| The threshold drifts from place to place, so stretches are seen or missed in runs | `vis_sigma` 0.07; `vis_corr_px` 94 px (0.49 mm) | The 105 detached pieces of the 15 labels are 126 px long in the median. The spread is not resolved by the data; 0.07 is a judgement within what the data allow |
| A vessel that was lost is picked up again only where it is clearly above threshold and near | `pickup_ratio` 1.15; `gap_max_px` 94 px | The gap between a detached piece and the rest of a label is 15 px in the median and 83 px at the 95th percentile. `pickup_ratio` is the least well founded number of the model |
| A piece shorter than a least length is not drawn; a side twig counts from the edge of its parent's stroke | `min_dash_px` 28 px (0.15 mm); `dash_from_edge` | Of the 105 detached pieces two are 16 and 17 px long and the next 28 px |
| The edge of a stroke is ragged, more so in hand-painted masks | `edge_jitter_px` per photograph: 0 to 0.19 px (masks 01 to 10), 0.50 to 0.79 px (11 to 15), over 4 px; in 11 to 15 a second, slower wobble of 1.2 times that over 6 px | The wobble of the thinnest strokes of each mask about their running mean; the second difference of stroke width at a lag of 20 px reads 2.1 to 3.9 px on the hand-painted masks against 1.4 to 1.8 px on smooth ones |

### 2.4 The artery/vein labeller

The artery/vein labels are painted in three colours. Green, "unassigned", is 1.1 to 5.6 % of the
vessel pixels in labels 01 to 04 and 5.2 to 11.1 % in labels 05 to 15. It is not where an artery
lies on a vein: it is the trunk on the optic disc (1.0 to 4.8 %), generous patches where an
artery and a vein cross (0.9 to 3.1 %, in labels 05 to 15 only), stretches where the two lie on
each other and thin twigs that leave such a patch, and whole twigs. A simulated tile that showed
green only at exact overlaps (1.1 to 1.6 % of its vessel pixels) was recognised by that alone in
panel 2. The labeller follows four rules:

| Rule | Parameter and value | Measurement behind it |
|---|---|---|
| A trunk is unassigned on the disc, out to a hand-over distance that differs from vessel to vessel and from labeller to labeller | `handover` per photograph, 0.46 to 1.14 disc radii (mean 0.87); `handover_sigma` 0.30 | 200 hand-overs of vessels at least 7 px wide in the 15 labels |
| Where an artery and a vein lie on each other, the patch is unassigned and painted generously, in the frames of the labels that do so; elsewhere one vessel is painted over the other | `crossings_green` per photograph (labels 05 to 15); `cross_arm` 0.43; `artery_on_top` 0.47 | Labels 05 to 15 hold 26 to 59 green crossing patches each, labels 01 to 04 one between them. The area of 331 patches is 2.8 times the product of the two widths in the median. In labels 01 to 04 red is painted across blue 54 times and blue across red 62 times |
| A thin vessel cannot be typed by its own look and takes the label of the place where it leaves its parent | `d_typed_px` 5.66 px (29 um); `stay_unassigned` 1.0 | 1.5 to 2 disc radii from the disc centre, 21.6 % of the centreline under 4.5 px of label width is green and connected to the green of the disc, against 6.2 % at 4.5 to 6.5 px and 4.4 % above |
| A share of the detached pieces and of the thin side twigs of assigned vessels is left unassigned | `detached_unassigned` 0.37; `undetermined_twig` 0.04 | 29 of 79 detached pieces are entirely green; 1.34 % of the length of thin vessels away from disc and crossings is in green twigs |

This labeller is the one part of the observation model that reads anatomy: it has to know where
the optic disc is, as the experts did. There are two kinds of artery and vein images as a
result. `render(...)["artery"]` and `["vein"]` hold every drawn vessel by its true kind and are
what the scorecards read; `["label_artery"]` and `["label_vein"]` are what an expert would have
painted and are what a picture set beside a real label must be made from
(`observation.label_display`).

### 2.5 Tests of the observation model

**Closed loop on real masks, without any generator.** A real mask at the resolution of the
photograph was vectorised into centrelines with local widths, drawn again by the model in its
own frame and reduced. The redrawn mask agrees with the real one at working resolution with a
Dice coefficient of 0.993, 0.992, 0.983 and 0.975 for masks 07, 10, 12 and 14, and keeps the
statistics that respond to the drawing:

| Mask | Share of centreline one pixel wide: real / redrawn / redrawn with smoothed widths and the model's edge raggedness | Connected pieces per megapixel | Vessel pixels in small pieces |
|---|---|---|---|
| 07_h (smooth) | 0.505 / 0.501 / 0.505 | 248 / 241 / 255 | 0.024 / 0.023 / 0.023 |
| 10_h (smooth) | 0.614 / 0.607 / 0.614 | 516 / 502 / 616 | 0.044 / 0.042 / 0.045 |
| 12_h (hand-painted) | 0.484 / 0.464 / 0.480 | 234 / 218 / 262 | 0.014 / 0.013 / 0.015 |
| 14_h (hand-painted) | 0.505 / 0.473 / 0.511 | 190 / 125 / 236 | 0.016 / 0.009 / 0.020 |

The third value of each cell smooths the stroke widths over 5.5 px before the model's raggedness
is added, which leaves the slow wobble of a hand-painted stroke in place. With the widths
smoothed over 17 px, which removes it, and both wobbles of the model added back, mask 12 redraws
with 266 pieces per megapixel (real 234) and mask 14 with 241 (real 190); with the faster wobble
alone they redraw with 187 and 130. The slower wobble of the hand-painted masks is in the model
for that reason.

**The model's own twig ends.** On a test tree with twigs continued far below the threshold, the
ends that the model draws have a true caliber of 4.60 px (real labels 4.60 px) and a drawn width
of 4.20 px (4.24 px), and 20 % of them are under 3.5 px wide (14 %).

**The artery/vein labeller read back.** Labels drawn by the packaged model on three test
networks, measured by the code that measured the real labels: green is 2.2 % of the vessel
pixels in the frames of labels 01 to 04 (real 2.8 %) and 6.5 % in the frames of 05 to 15 (real
7.2 %), and all 45 drawings lie inside the range of their group. In the frames of 05 to 15 the
trunk on the disc is 3.4 % against 3.3 %, crossing patches are 2.8 % against 3.3 %, and the
hand-over distance reads back 0.98 disc radii against 0.94. Where it falls short: 1.5 to 2 disc
radii from the disc centre, 2 % of thin vessels are green and connected to the disc against 17 %
in real labels.

The scripts of these three measurements were written while the model was built and are not part
of the package; the package's own tests (`tests/test_vnv_observation.py`, 53 tests) check each
rule on vessels built by hand, the reduction against whole-number block sums, and, where the HRF
data is cached, that real labels hold the green shares quoted above.

### 2.6 Known limits

- Real ragged labels are also jagged pixel by pixel and carry single-pixel specks; the model's
  hand-painted edges are 30 to 40 % smoother at lags of 3 to 5 px. This is not visible at working
  resolution.
- The model has the finest brush, one usual brush per hand and a continuum above; real strokes
  come in whole brush sizes at every width.
- One visibility threshold serves masks 01 to 10 and one masks 11 to 15, although real labels
  differ within each group (twigs end at 3.7 to 5.2 px between the eyes 01 to 10).
- The calibers behind the width law rest on labels 8.5 to 14.5 px wide being as wide as the blood
  column. If experts draw those 10 % wide, the threshold and the width law are 10 % high.
- The vessel mask does not treat the optic disc specially, although the share of the inner half
  of the disc that is labelled varies between real eyes from 0.02 to 0.48.
- The artery/vein labeller never mistypes a vessel, makes few long thin green twigs and almost no
  detached pieces.
- The sideways wander of a hand-drawn stroke on wide vessels (about one pixel of the photograph)
  is not modelled, so simulated trunks read slightly smoother than real labels.
- The eye is neither rotated to the photograph's disc-fovea angle nor scaled to its disc-fovea
  distance, and the retina is drawn flat at one scale.

## 3. The scorecards

Two sets of numbers are computed for a simulated eye, both against the 15 real eyes. They are
diagnostics. There is no composite score and none should be made (section 5).

### 3.1 The anatomy scorecard (`vnv/anatomy.py`)

Forty-nine quantities read on the network itself: where the disc and the fovea lie, how many
trunks leave the disc and how wide they are, where the arcades run, how close vessels come to
the fovea, what crosses the raphe, how arteries and veins relate, how trunks branch and bend.
Every quantity has a target, a tolerance and a source (`anatomy.targets()`):

- 42 targets are **measured on the HRF labels** at the resolution of the photographs. The
  target is the mean over the 15 eyes and the tolerance their standard deviation; for calibers
  the 5 % uncertainty of the image scale is added.
- 5 come from the **literature**: disc-fovea distance and angle and their ratio to the disc
  (Jonas RA et al. 2015a, 2015b), and the junction exponents of arteries and veins (Luo et al.
  2017; Stanton et al. 1995).
- 2 are **invariants**: no crossing between vessels of one type, no visible artery-to-vein
  connection.

**The same definition on both sides.** A target measured on a label is a statement about what
experts draw, so the network is read as a label would show it: only vessels that would be
labelled are counted (down to the visibility threshold, and nothing downstream of where a vessel
is lost); vessels are sorted into caliber classes by their label width, not their true caliber;
strokes that would overlap count as one. Each measurement exists for a label image and for a
node table, and both feed one summary. `tests/test_vnv_anatomy.py` (76 tests) draws synthetic
trees as labels and requires the two sides to agree.

**Where sources disagreed**, the choice is recorded with the target (`Target.choice`). The ones
that changed a number are in section 5.

### 3.2 Image statistics (`vnv/structure.py`)

Thirty-one statistics of a vessel mask, computed by one function on a real mask and on a
simulated eye drawn through the observation model: density (how much vessel), caliber (how
wide), drawing (how the mask breaks up, which is mostly the labeller), topology (tree or mesh),
layout (where the wide vessels run relative to disc and fovea), voids (how evenly tissue is
covered) and course (how vessels bend). A statistic of a simulated eye is compared with the mean,
standard deviation and range of the 15 real eyes.

Left out on purpose, because each measured something other than its name: a box-counting
dimension (across real eyes it restates centreline density, r = 0.99, and reads random sticks on
target); fragments counted after bridging gaps (the number followed the rule by which thin
vessels were drawn); the take-off angle at skeleton junctions; the radial alignment of wide
vessels about a disc estimated from the image, and the largest vessel-free disc near the centre
of the frame (the first cannot tell an arcade from a hairpin, the second is a void anywhere:
layout is read from the true landmarks instead); and arc over chord from a pixel chain code (a
straight vessel at 22.5 degrees to the pixel grid read 1.08; lengths here come from a smoothed
chain that reads a straight line as 1.00 at every angle).

### 3.3 Negative controls: images that must fail

If images that are not retinas pass, the statistics see nothing that matters. `structure.CONTROLS`
names five controls and the statistics that must put each clearly outside the range of real
eyes; the tests require at least three real standard deviations beyond the range, and require a
real eye held out of the reference to stay within 1.5 on the same statistics. Measured with the
package (controls built on seed 11 drawn in the frame of 07_h):

| Control | Statistic that must reject it | Value in the control | Real range | Beyond the range by |
|---|---|---|---|---|
| Random straight chords at the centreline density of a real eye | share of terminal branches | 0.12 | 0.41 to 0.48 | 14 sd |
| | enclosed loops per DFD^2 | 17.5 | 3.2 to 6.9 | 11 sd |
| | void heterogeneity | 4.28 | 2.64 to 2.96 | 14 sd |
| | correlation with the real layout of wide vessels | -0.02 | 0.55 to 0.87 | 6 sd |
| A square lattice at the same density | share of terminal branches | 0.14 | 0.41 to 0.48 | 13 sd |
| | enclosed loops per DFD^2 | 16.3 | 3.2 to 6.9 | 9 sd |
| | 99th percentile of caliber, um | 59 | 150 to 172 | 10 sd |
| | layout correlation | 0.00 | 0.55 to 0.87 | 6 sd |
| Random sticks with the density and the caliber mix of a real eye | share of terminal branches | 0.61 | 0.41 to 0.48 | 6 sd |
| | layout correlation | 0.02 | 0.55 to 0.87 | 6 sd |
| A realistic image with a trunk drawn through the fovea | fovea to nearest vessel, DFD | 0.002 | 0.088 to 0.167 | 4.5 sd |
| | fovea to nearest wide vessel, DFD | 0.002 | 0.277 to 0.536 | 3.8 sd |
| A network whose vessels are dashed | free ends per DFD | 22.9 | 2.9 to 8.4 | 9 sd |
| | share of terminal branches | 0.97 | 0.41 to 0.48 | 24 sd |
| | vessel pixels in small pieces | 0.117 | 0.002 to 0.045 | 6 sd |

The first three controls match real eyes in vessel density, so they are not rejected for having
too much or too little vessel. The fourth is the defect that the earlier objective could not
see: a trunk through the fovea of a real mask cost that objective 1.4 points against a spread
of 18 between real eyes.

### 3.4 Robustness of the default model

Thirty seeds of the default model (15, 123456, the seeds of the figures and of the report, 0,
2^31 - 1, 2^32 - 1 and others) were grown to completion through Vivarium and again through
`retina.network.generate`:

- 30 of 30 completed, without an exception, a logged warning or a numerical warning, in 186 to
  230 steps (day 165 to 204; the specification runs to day 280);
- every network passed the integrity checks: every tissue site entered and attached in both
  systems, one root per system, every parent present and of the node's type, no cycle, radius
  positive, no vessel wider than its parent, no segment of zero length, no venous channel in the
  plexus edge of an arteriole;
- every one is exactly the eye that `generate(seed)` grows for that seed;
- 60,020 to 62,134 nodes and 3,378 to 3,454 mm of vessel per eye;
- for four of these seeds (0, 42, 909 and 2^32 - 1) the vessel table was also computed and
  checked at every step of development, 808 steps in all, without a failure.

Drawn through the observation model, all 30 have both temporal arcades, a vessel-free fovea and
no empty sector. The least typical (seed 103) has a superior arcade that leaves the disc at a
shallow angle and passes close above the macula; its wide-vessel layout correlates 0.52 with the
mean real map, below every real eye (0.55 to 0.87).

Robustness was established at the default parameters only.

### 3.5 Results: anatomy

`vnv_report` with its defaults: seeds 101 to 108 of the default model. Of the 49 quantities, the
mean of **34 lies within one tolerance** of its target, of **11 between one and two** and of
**4 beyond two**. With the 30 networks of section 3.4 the counts are 36, 9 and 4, and the same
four are beyond two.

What the model reproduces: the position of disc and fovea; the number of trunks at the disc in
every width class and their calibers (central retinal equivalents of 160 and 238 um against 163
and 242, ratio 0.67); the alternation of arteries and veins round the disc; the position of the
arcade veins at 0.5 and 1.0 DFD from the disc and their calibers at all four stations; the
distance from the fovea to the nearest labelled vessel; nothing wider than 40 um across the
raphe; arteries half of the labelled length; the spacing of arteries and veins; no crossing
within a system; the tortuosity of thin vessels.

What it misses, most first:

- **Junctions.** The junction exponent of veins is 2.81 against 2.0 and of arteries 3.22 against
  2.65; the daughters of a junction are 73 degrees apart against 81; side branches of trunks are
  too small (smaller over larger daughter 0.28 against 0.43 for parents over 78 um, 0.34 against
  0.55 for 52 to 78 um); the area ratio at junctions is 1.05 against 1.15; vessels branch too
  often (unbranched runs of 0.110 against 0.138 DFD); side branches leave at 65 against 72
  degrees and bend their trunk by 9 against 13. The two exponents follow from the caliber law
  ([model.md](model.md), section 5.2): no seed can meet them.
- **Too much labelled vessel**: 10.75 against 9.43 DFD per DFD^2 of centreline, and 58.5 against
  44.4 artery-vein crossings.
- **The macula**: vessels over 40 and over 60 um keep further from the fovea than in real eyes
  (0.28 against 0.23 and 0.44 against 0.35 DFD).
- **Wide vessels too straight** (arc over chord 1.004 against 1.011), and the superior arcade
  vein too close to the disc-fovea axis next to the disc (0.43 against 0.61 DFD).

The complete table. "Deviation" is the mean of the eight eyes minus the target, in tolerances;
"eyes beyond 2 tol." counts single eyes; the last column is the deviation of the mean of the 30
networks of section 3.4. `se` is the standard error of the mean of eight eyes.

| Quantity | Unit | Target ± tolerance | Target from | 15 HRF eyes, mean ± sd | Model, mean ± se | Model, range | Deviation | Eyes beyond 2 tol. | Deviation, 30 seeds |
|---|---|---|---|---|---|---|---|---|---|
| `disc_fovea_distance_mm` | mm | 4.76 ± 0.34 | literature | 4.741 ± 0.25 | 4.9 ± 0.083 | 4.479 to 5.285 | +0.41 | 0 of 8 | +0.09 |
| `fovea_below_disc_deg` | degrees | 7.76 ± 3.63 | literature | 8.484 ± 2.2 | 5.432 ± 1.6 | -0.2559 to 11.82 | -0.64 | 2 of 8 | -0.57 |
| `disc_fovea_over_disc_diameter` | ratio | 2.65 ± 0.3 | literature | 2.554 ± 0.27 | 2.626 ± 0.051 | 2.402 to 2.81 | -0.08 | 0 of 8 | +0.09 |
| `disc_circle_arteries_all` | count | 11.67 ± 1.8 | HRF labels | 11.67 ± 1.8 | 12.62 ± 0.75 | 9 to 16 | +0.53 | 1 of 8 | +0.09 |
| `disc_circle_arteries_gt31um` | count | 9 ± 1.25 | HRF labels | 9 ± 1.3 | 8.5 ± 0.53 | 7 to 11 | -0.40 | 0 of 8 | -0.77 |
| `disc_circle_arteries_gt52um` | count | 6.267 ± 1.33 | HRF labels | 6.267 ± 1.3 | 6.625 ± 0.42 | 5 to 8 | +0.27 | 0 of 8 | -0.07 |
| `disc_circle_arteries_gt78um` | count | 4.333 ± 1.23 | HRF labels | 4.333 ± 1.2 | 3.875 ± 0.35 | 2 to 5 | -0.37 | 0 of 8 | -0.62 |
| `disc_circle_veins_all` | count | 11 ± 2.14 | HRF labels | 11 ± 2.1 | 11.5 ± 0.5 | 9 to 14 | +0.23 | 0 of 8 | +0.19 |
| `disc_circle_veins_gt31um` | count | 8.467 ± 1.13 | HRF labels | 8.467 ± 1.1 | 8.75 ± 0.45 | 7 to 10 | +0.25 | 0 of 8 | -0.12 |
| `disc_circle_veins_gt52um` | count | 6.2 ± 1.21 | HRF labels | 6.2 ± 1.2 | 6.75 ± 0.45 | 5 to 8 | +0.46 | 0 of 8 | +0.14 |
| `disc_circle_veins_gt78um` | count | 4.6 ± 0.986 | HRF labels | 4.6 ± 0.99 | 5.125 ± 0.23 | 4 to 6 | +0.53 | 0 of 8 | +0.47 |
| `widest_artery_um` | um | 121.8 ± 23.4 | HRF labels | 121.8 ± 23 | 120 ± 1.6 | 112.7 to 125 | -0.08 | 0 of 8 | -0.07 |
| `widest_vein_um` | um | 155.4 ± 16.8 | HRF labels | 155.4 ± 15 | 144.5 ± 2.2 | 134.7 to 153.5 | -0.65 | 0 of 8 | -0.43 |
| `crae_um` | um | 163.2 ± 18.7 | HRF labels | 163.2 ± 17 | 159.6 ± 1.1 | 152.9 to 162.1 | -0.20 | 0 of 8 | -0.19 |
| `crve_um` | um | 241.9 ± 24.9 | HRF labels | 241.9 ± 22 | 237.9 ± 1.1 | 232.7 to 242.3 | -0.16 | 0 of 8 | -0.18 |
| `avr` | ratio | 0.6753 ± 0.0448 | HRF labels | 0.6753 ± 0.045 | 0.6708 ± 0.0025 | 0.6571 to 0.6803 | -0.10 | 0 of 8 | -0.06 |
| `disc_circle_alternation` | share | 0.7783 ± 0.139 | HRF labels | 0.7783 ± 0.14 | 0.8242 ± 0.047 | 0.625 to 1 | +0.33 | 0 of 8 | +0.40 |
| `superior_vein_offset_dfd_at_0.25` | DFD | 0.6061 ± 0.173 | HRF labels | 0.6061 ± 0.17 | 0.4265 ± 0.046 | 0.2632 to 0.6608 | -1.04 | 0 of 8 | -0.75 |
| `inferior_vein_offset_dfd_at_0.25` | DFD | 0.6142 ± 0.204 | HRF labels | 0.6142 ± 0.2 | 0.4725 ± 0.04 | 0.2799 to 0.6355 | -0.70 | 0 of 8 | -0.59 |
| `superior_vein_offset_dfd_at_0.5` | DFD | 0.7805 ± 0.174 | HRF labels | 0.7805 ± 0.17 | 0.648 ± 0.058 | 0.411 to 0.9746 | -0.76 | 1 of 8 | -0.46 |
| `inferior_vein_offset_dfd_at_0.5` | DFD | 0.7424 ± 0.183 | HRF labels | 0.7424 ± 0.18 | 0.6896 ± 0.075 | 0.4513 to 0.9667 | -0.29 | 0 of 8 | -0.26 |
| `superior_vein_offset_dfd_at_1.0` | DFD | 0.9541 ± 0.162 | HRF labels | 0.9541 ± 0.16 | 0.9548 ± 0.069 | 0.703 to 1.177 | +0.00 | 0 of 8 | +0.12 |
| `inferior_vein_offset_dfd_at_1.0` | DFD | 0.8097 ± 0.17 | HRF labels | 0.8097 ± 0.17 | 0.7624 ± 0.077 | 0.5881 to 1.136 | -0.28 | 0 of 8 | +0.38 |
| `arcade_vein_caliber_um_at_0.25` | um | 136.2 ± 13.7 | HRF labels | 136.2 ± 12 | 138.8 ± 1.8 | 132.3 to 144 | +0.18 | 0 of 8 | +0.20 |
| `arcade_vein_caliber_um_at_0.5` | um | 124.6 ± 17 | HRF labels | 124.6 ± 16 | 128.6 ± 1.1 | 125.5 to 134.2 | +0.24 | 0 of 8 | +0.34 |
| `arcade_vein_caliber_um_at_1.0` | um | 115.5 ± 16 | HRF labels | 115.5 ± 15 | 114.8 ± 2.9 | 97.19 to 124.2 | -0.05 | 0 of 8 | +0.02 |
| `arcade_vein_caliber_um_at_1.5` | um | 100.6 ± 10.4 | HRF labels | 100.6 ± 9.1 | 105.1 ± 1.4 | 100.8 to 112 | +0.43 | 0 of 8 | +0.08 |
| `fovea_to_vessel_dfd` | DFD | 0.1045 ± 0.0199 | HRF labels | 0.1045 ± 0.02 | 0.1163 ± 0.0067 | 0.08368 to 0.1356 | +0.60 | 0 of 8 | +0.34 |
| `fovea_to_vessel_gt40um_dfd` | DFD | 0.2295 ± 0.0425 | HRF labels | 0.2295 ± 0.042 | 0.2784 ± 0.017 | 0.2027 to 0.3571 | +1.15 | 2 of 8 | +0.97 |
| `fovea_to_vessel_gt60um_dfd` | DFD | 0.3461 ± 0.0658 | HRF labels | 0.3461 ± 0.066 | 0.4366 ± 0.023 | 0.2952 to 0.5067 | +1.37 | 2 of 8 | +1.17 |
| `raphe_crossings_gt40um` | count | 0 ± 1 | HRF labels (at most) | 0.06667 ± 0.26 | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `raphe_crossings_all` | count | 2.4 ± 1.45 | HRF labels | 2.4 ± 1.5 | 3.125 ± 0.35 | 2 to 5 | +0.50 | 0 of 8 | +0.46 |
| `centreline_density_per_dfd` | DFD per DFD^2 | 9.432 ± 0.842 | HRF labels | 9.432 ± 0.84 | 10.75 ± 0.15 | 9.887 to 11.36 | +1.57 | 1 of 8 | +1.33 |
| `artery_share_of_length` | share | 0.4957 ± 0.0159 | HRF labels | 0.4957 ± 0.016 | 0.4973 ± 0.0031 | 0.4813 to 0.511 | +0.10 | 0 of 8 | +0.15 |
| `artery_to_vein_spacing_dfd` | DFD | 0.0748 ± 0.00982 | HRF labels | 0.0748 ± 0.0098 | 0.06879 ± 0.0011 | 0.06622 to 0.07406 | -0.61 | 0 of 8 | -0.42 |
| `artery_vein_crossings` | count | 44.4 ± 8.31 | HRF labels | 44.4 ± 8.3 | 58.5 ± 1.7 | 51 to 65 | +1.70 | 3 of 8 | +1.34 |
| `same_type_crossings` | count | 0 ± 1 | anatomy | not measured | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `visible_anastomoses` | count | 0 ± 0.5 | anatomy | not measured | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `asymmetry_parent_gt78um` | ratio | 0.4267 ± 0.0625 | HRF labels | 0.4267 ± 0.063 | 0.2827 ± 0.0082 | 0.2408 to 0.3073 | -2.30 | 5 of 8 | -2.47 |
| `asymmetry_parent_52_78um` | ratio | 0.5454 ± 0.106 | HRF labels | 0.5454 ± 0.11 | 0.3359 ± 0.0026 | 0.326 to 0.3511 | -1.98 | 3 of 8 | -1.93 |
| `junction_area_ratio` | ratio | 1.148 ± 0.0637 | HRF labels | 1.148 ± 0.064 | 1.054 ± 0.0014 | 1.049 to 1.062 | -1.48 | 0 of 8 | -1.46 |
| `bifurcation_angle_deg` | degrees | 81.37 ± 3.06 | HRF labels | 81.37 ± 3.1 | 73.42 ± 0.24 | 72.3 to 74.3 | -2.60 | 8 of 8 | -2.53 |
| `side_branch_main_deviation_deg` | degrees | 13.09 ± 3 | HRF labels | 13.09 ± 3 | 9.196 ± 0.35 | 7.717 to 10.33 | -1.30 | 0 of 8 | -1.25 |
| `side_branch_deviation_deg` | degrees | 71.95 ± 5.46 | HRF labels | 71.95 ± 5.5 | 64.56 ± 0.63 | 61.94 to 67.09 | -1.35 | 0 of 8 | -1.42 |
| `junction_exponent_artery` | exponent | 2.65 ± 0.3 | literature | not measured | 3.218 ± 0.016 | 3.145 to 3.284 | +1.89 | 1 of 8 | +1.92 |
| `junction_exponent_vein` | exponent | 2 ± 0.3 | literature | not measured | 2.806 ± 0.018 | 2.73 to 2.894 | +2.69 | 8 of 8 | +2.67 |
| `run_between_junctions_dfd` | DFD | 0.1376 ± 0.0129 | HRF labels | 0.1376 ± 0.013 | 0.1102 ± 0.0033 | 0.09634 to 0.1265 | -2.13 | 5 of 8 | -2.08 |
| `arc_over_chord_wide` | ratio | 1.011 ± 0.00484 | HRF labels | 1.011 ± 0.0048 | 1.004 ± 0.00015 | 1.003 to 1.004 | -1.54 | 0 of 8 | -1.61 |
| `arc_over_chord_thin` | ratio | 1.028 ± 0.00651 | HRF labels | 1.028 ± 0.0065 | 1.029 ± 0.0015 | 1.025 to 1.037 | +0.25 | 0 of 8 | +0.20 |

Four entries of the card have no target: crossings of the image horizontal temporal to the fovea
by vessels over 40 um (0 in each of the eight eyes; HRF 0.5 ± 0.8) and by all labelled vessels
(6.6; HRF 4.6 ± 2.1), the number of junctions measured (224 per eye; HRF 129 ± 21) and the
labelled length in the field (446 mm).

### 3.6 Results: image statistics

The same eight eyes, each drawn in the frame of a different photograph (01, 08, 15, 07, 14, 06,
13 and 05) by that photograph's labeller, so the spread between eyes includes the frames. The
mean of **30 of 31 statistics lies inside the range of the 15 real eyes**. The one outside is
void heterogeneity (the 95th percentile over the median of the distance from tissue to the
nearest centreline): 3.01 against 2.64 to 2.96, outside in 6 of 8 eyes and in 26 of the 30 of
section 3.4. The simulated eyes have bare patches beside clutter.

Inside the range, but more than one real standard deviation from the real mean: the distance
from the fovea to the nearest wide vessel (0.51 against 0.36 ± 0.07 DFD; 5 of 8 single eyes
above the real maximum), junctions per centreline length (4.2 against 3.8 ± 0.4) and the
distance from the fovea to the nearest vessel. With 30 seeds the share of wide vessels that
leave the disc vertically is beyond one standard deviation as well (13 of 30 single eyes above
the real maximum): the trunks leave the disc more strictly up and down than in real eyes.

A single simulated eye has 2.9 statistics outside the real range on average (1 to 4; 3.0 and 0
to 6 over 30 seeds). A real eye held out of the reference has 3.7 (0 to 10). By this count a
simulated eye is as much a member of the set as a real one, which says how little the count
establishes.

`z` is the mean of the eight eyes minus the real mean, in real standard deviations.

| Statistic | Group | Unit | 15 real eyes, mean ± sd | Real range | Model, mean ± se | Model, range | z | Mean in real range | Eyes outside | z, 30 seeds | Eyes outside, 30 seeds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `vessel_area_share` | density | share of field | 0.1068 ± 0.01 | 0.08906 to 0.1215 | 0.1054 ± 0.00054 | 0.1023 to 0.107 | -0.14 | yes | 0 of 8 | -0.19 | 0 of 30 |
| `centreline_density_per_dfd` | density | DFD per DFD^2 | 8.939 ± 0.76 | 7.268 to 10.33 | 9.383 ± 0.26 | 8.628 to 10.44 | +0.58 | yes | 1 of 8 | +0.35 | 2 of 30 |
| `mean_caliber_um` | caliber | um | 56.64 ± 4.2 | 48.23 to 63.54 | 55.16 ± 0.91 | 52.64 to 59.34 | -0.35 | yes | 0 of 8 | -0.47 | 0 of 30 |
| `caliber_p50_um` | caliber | um | 47.34 ± 8.4 | 41.6 to 58.83 | 45.91 ± 2.8 | 41.6 to 58.83 | -0.17 | yes | 0 of 8 | -0.20 | 0 of 30 |
| `caliber_p90_um` | caliber | um | 109.9 ± 13 | 93.02 to 124.8 | 111.5 ± 4 | 93.02 to 117.7 | +0.13 | yes | 0 of 8 | -0.30 | 0 of 30 |
| `caliber_p99_um` | caliber | um | 158 ± 8.9 | 150 to 171.5 | 158.8 ± 3.4 | 150 to 171.5 | +0.09 | yes | 0 of 8 | -0.14 | 0 of 30 |
| `one_pixel_share` | caliber | share of centreline | 0.5246 ± 0.051 | 0.446 to 0.6256 | 0.5195 ± 0.011 | 0.4653 to 0.5571 | -0.10 | yes | 0 of 8 | +0.04 | 0 of 30 |
| `wide_share` | caliber | share of centreline | 0.1923 ± 0.033 | 0.1283 to 0.2628 | 0.1725 ± 0.0038 | 0.1533 to 0.1877 | -0.60 | yes | 0 of 8 | -0.65 | 0 of 30 |
| `components_per_dfd2` | drawing | per DFD^2 | 14.57 ± 7.7 | 1.501 to 28.68 | 14.81 ± 1.3 | 8.652 to 19.35 | +0.03 | yes | 0 of 8 | +0.02 | 0 of 30 |
| `small_component_share` | drawing | share of vessel pixels | 0.02129 ± 0.012 | 0.001809 to 0.04465 | 0.01912 ± 0.0025 | 0.01361 to 0.03564 | -0.18 | yes | 0 of 8 | -0.25 | 0 of 30 |
| `free_ends_per_dfd` | topology | per DFD | 5.402 ± 1.6 | 2.856 to 8.384 | 5.425 ± 0.28 | 4.196 to 6.406 | +0.01 | yes | 0 of 8 | +0.04 | 0 of 30 |
| `junctions_per_dfd` | topology | per DFD | 3.762 ± 0.36 | 3.001 to 4.295 | 4.221 ± 0.14 | 3.595 to 4.953 | +1.28 | yes | 3 of 8 | +1.21 | 13 of 30 |
| `terminal_branch_share` | topology | share of branches | 0.4429 ± 0.021 | 0.4103 to 0.478 | 0.4382 ± 0.0041 | 0.4214 to 0.4547 | -0.22 | yes | 0 of 8 | -0.17 | 0 of 30 |
| `loops_per_dfd2` | topology | per DFD^2 | 4.754 ± 0.99 | 3.225 to 6.94 | 5.704 ± 0.46 | 4.032 to 7.3 | +0.96 | yes | 1 of 8 | +0.85 | 4 of 30 |
| `single_tree_cycles_per_junction` | topology | per junction | 0.01047 ± 0.014 | 0 to 0.04545 | 0.001226 ± 0.00081 | 0 to 0.005263 | -0.67 | yes | 0 of 8 | -0.56 | 0 of 30 |
| `fovea_to_vessel_dfd` | layout | DFD | 0.1098 ± 0.019 | 0.08753 to 0.1672 | 0.1297 ± 0.0075 | 0.09069 to 0.1471 | +1.06 | yes | 0 of 8 | +0.54 | 3 of 30 |
| `fovea_to_wide_vessel_dfd` | layout | DFD | 0.3619 ± 0.072 | 0.2767 to 0.5355 | 0.5085 ± 0.043 | 0.302 to 0.6287 | +2.03 | yes | 5 of 8 | +1.37 | 9 of 30 |
| `papillomacular_wide_per_dfd` | layout | DFD per DFD^2 | 0.1512 ± 0.27 | 0 to 0.948 | 0 ± 0 | 0 to 0 | -0.57 | yes | 0 of 8 | -0.55 | 0 of 30 |
| `wide_vertical_share_at_disc` | layout | share | 0.8396 ± 0.074 | 0.6701 to 0.9639 | 0.9108 ± 0.035 | 0.7097 to 0.9985 | +0.96 | yes | 3 of 8 | +1.23 | 13 of 30 |
| `layout_correlation` | layout | correlation | 0.7522 ± 0.091 | 0.5493 to 0.8731 | 0.7203 ± 0.028 | 0.5663 to 0.7978 | -0.35 | yes | 0 of 8 | -0.14 | 2 of 30 |
| `trunk_caliber_um_0.2_0.5dfd` | layout | um | 164.9 ± 12 | 141.2 to 180.3 | 165.7 ± 5.7 | 148.3 to 201.1 | +0.07 | yes | 1 of 8 | +0.60 | 8 of 30 |
| `trunk_caliber_um_0.5_1.0dfd` | layout | um | 149.3 ± 11 | 135.5 to 179.1 | 140.7 ± 1.7 | 133.9 to 148.4 | -0.76 | yes | 2 of 8 | -0.58 | 3 of 30 |
| `trunk_caliber_um_1.0_1.5dfd` | layout | um | 135.1 ± 7.7 | 124 to 150.9 | 129.1 ± 1.1 | 124.6 to 135.3 | -0.79 | yes | 0 of 8 | -0.74 | 1 of 30 |
| `trunk_caliber_um_1.5_2.1dfd` | layout | um | 124.3 ± 7 | 111.5 to 135.9 | 123.1 ± 0.55 | 120.2 to 124.9 | -0.18 | yes | 0 of 8 | -0.36 | 1 of 30 |
| `void_median_dfd` | voids | DFD | 0.02789 ± 0.0025 | 0.02389 to 0.03383 | 0.02753 ± 0.00078 | 0.02489 to 0.03029 | -0.14 | yes | 0 of 8 | -0.00 | 0 of 30 |
| `void_p95_dfd` | voids | DFD | 0.07814 ± 0.0078 | 0.06714 to 0.0934 | 0.08302 ± 0.0028 | 0.07257 to 0.09491 | +0.63 | yes | 1 of 8 | +0.87 | 4 of 30 |
| `void_max_dfd` | voids | DFD | 0.164 ± 0.026 | 0.1186 to 0.2067 | 0.171 ± 0.0089 | 0.1332 to 0.2034 | +0.27 | yes | 0 of 8 | +0.14 | 1 of 30 |
| `void_heterogeneity` | voids | ratio | 2.801 ± 0.096 | 2.639 to 2.959 | 3.013 ± 0.028 | 2.911 to 3.133 | +2.21 | **no** | 6 of 8 | +2.53 | 26 of 30 |
| `wide_turning_deg` | course | degrees | 11.75 ± 2.6 | 8.231 to 17.04 | 11.89 ± 0.69 | 8.586 to 14.59 | +0.05 | yes | 0 of 8 | -0.24 | 0 of 30 |
| `branch_tortuosity_median` | course | ratio | 1.017 ± 0.0041 | 1.011 to 1.026 | 1.014 ± 0.00033 | 1.012 to 1.015 | -0.55 | yes | 0 of 8 | -0.63 | 0 of 30 |
| `hairpin_share` | course | share of branches | 0.002626 ± 0.0027 | 0 to 0.009009 | 0.00263 ± 0.0011 | 0 to 0.008174 | +0.00 | yes | 0 of 8 | -0.59 | 0 of 30 |

### 3.7 The spread between eyes

Real eyes differ from each other more than the simulated ones do. The standard deviation
between the eight simulated eyes, as a fraction of that between the 15 real eyes:

| Quantity | sd simulated / sd real |
|---|---|
| Area ratio at junctions; asymmetry of junctions (parents 52 to 78 um) | 0.06; 0.07 |
| Arc over chord of wide vessels | 0.09 |
| Central retinal venular and arteriolar equivalents; their ratio | 0.14; 0.19; 0.16 |
| Widest artery; widest vein | 0.20; 0.42 |
| Angle between daughters | 0.22 |
| Spacing of arteries and veins | 0.32 |
| Labelled centreline density | 0.51 |
| Artery-vein crossings | 0.58 |
| Unbranched runs | 0.73 |
| Number of trunks at the disc, by class | 0.65 to 1.21 |
| Position of the arcade veins | 0.56 to 1.29 |
| Distances from the fovea to vessels | 0.95 to 1.13 |

The median over the 42 measured quantities is 0.57. In the drawings the vessel share of the field
varies by 0.15 percentage points between simulated eyes against 1.0 between real ones. Trunk
counts, arcade positions and fovea clearances vary about as much as in real eyes; calibers and
junctions do not. A reader of a sheet of several seeds sees one eye in variations.

## 4. The blind panels

Whether a simulated network looks like a retina was put to judges who did not know which
pictures were real. Three panels were run while the model was built. Sections 4.1 and 4.2 say
how and by whom, 4.3 and 4.4 give the result, and 4.5 onwards give each panel with its table.

### 4.1 Protocol

- **Tiles.** Two sets. "bw": black vessels on white, 8 expert masks of real eyes among the
  simulated ones. "av": arteries red, veins blue and green for what a label leaves unassigned, 5
  real artery/vein labels among the simulated ones. Each tile is a working image shown at twice
  its size. Tiles are named by random codes and the proportions of real and simulated are not
  disclosed.
- **Judges.** Three, each with a different written brief: a *retina specialist* judges the
  anatomy, a *vascular morphologist* the structure of the trees, and a *forensic image analyst*
  asks only whether a tile is real or synthetic, by any cue, and reports cues of the drawing and
  cues of the vessel pattern separately. Each judge rates every tile for realism of the vessel
  pattern from 1 to 10 (10: cannot fault it as a healthy human retina; 7: plausible at a glance
  with identifiable flaws; 4: clearly artificial but retina-like in layout; 1: not a retina),
  calls it real or simulated with a confidence, and names the visual evidence. Then the judge
  groups the tiles believed simulated into families, ranks the families and says what would do
  most to make each pass.
- **Rules.** A judge sees only the tiles and the instructions, may enlarge tiles and run
  measurements on them, and has no access to the answer key or to any generator.
- **Score.** Per source, the mean realism and the share of ratings that called the tile real.
  The real masks are the yardstick: a model passes when its tiles are rated, and called real, as
  often as they are.
- **From panel 2 on**, every simulated eye is drawn through the observation model in the frame
  of a real photograph chosen at random, one field mask (the part of the frame inside the field
  of view of all 15 photographs) is laid over every tile, real or simulated, and a network or a
  real eye is in one set only. From panel 3 on, the simulated tiles of the "av" set are coloured
  by the artery/vein labeller of section 2.4.
- **Seeds.** Panel 1 showed seeds on which the candidates had been developed (11, 202, 909,
  4242). Panels 2 and 3 showed seeds whose pictures nobody had looked at before (5, 808, 1234,
  2718, 31415; then 7, 4096, 65537, 271828, 161803).

`vnv_blind_panel` makes such tiles, the instructions of the three briefs and the answer key, and
scores the ratings (section 6.3).

### 4.2 Who the judges were, and what that limits

**The judges were AI vision models: general-purpose multimodal language models that look at
images and can run code on them. They were not ophthalmologists, and not graders trained on
fundus images.** "Retina specialist", "vascular morphologist" and "forensic image analyst" are
the briefs they were given, not their qualifications. This limits what the panels establish:

- The scores are not clinical judgements. What such a judge takes for "a healthy retina" comes
  from whatever images it was trained on and from the real tiles of the same panel, which it was
  told to look through first because they resemble each other.
- The three judges are systems of one kind. Their agreement is not the agreement of three
  independent experts, and it overstates how certain the result is.
- They measure. The forensic judge computed skeleton graphs, vessel areas and pixel statistics
  on the tiles and found, for example, that every simulated tile of panel 3 has a vessel area of
  9.7 to 10.8 %. A human grader at a screen would not, and would see other things.
- They can be wrong about real images: in panel 2 the retina specialist called nine of the 13
  real tiles simulated.
- A pass would have shown little: that a model fools these judges does not show that it fools a
  clinician. A fail is easier to read, because the judges say why, and each reason is a
  concrete, checkable property of the pictures (compare
  [vnv/contact_sheet.png](vnv/contact_sheet.png)).

The tiles and ratings of the three panels are not part of this repository; the tables below are
the record. Scores are comparable within a panel. Between panels they can be compared only
through a family shown in both: the engine of panel 1 was rated 6.61 and 6.92 there and 4.72 and
4.92 in panel 2, on other seeds and drawn differently; the best refinement of panel 2 was rated
4.50 and 5.00 there and 5.00 and 5.25 in panel 3, on other seeds and with the same path model.

### 4.3 All panels at a glance

One row per panel; the subsections after the standing result give each panel in full.

| Panel | Tiles, real + simulated | Expert masks: realism bw / av; said "real" | Best simulated family: realism bw / av; said "real" | The engine of this package |
|---|---|---|---|---|
| 1 | 13 + 23 | 9.31 / 9.47; 39 of 39 | 6.61 / 6.92; 0 of 15 | its ancestor is the best family |
| 2 | 13 + 20 | 8.31 / 8.93; 30 of 39 | 4.72 / 4.92; 0 of 15 | not yet built |
| 3 | 13 + 25 | 8.71 / 9.10; 39 of 39 | 5.89 / 6.17; 0 of 15 | 5.83 / 5.58; 0 of 15 |

### 4.4 The standing result

- **No simulated image has passed as real.** In three panels, 68 simulated tiles received 204
  ratings and not one verdict "real". Expert masks of real eyes were called real in 108 of 117
  ratings; all nine misses are one judge's in panel 2.
- **The engine of this package is rated 5.7 out of 10** (5.83 bw, 5.58 av; 15 ratings) against
  8.9 for the real masks of the same panel. On the scale given to the judges, 7 is "plausible at
  a glance with identifiable flaws" and 4 "clearly artificial but retina-like in layout". The
  judges describe the group of tiles it belongs to as passing at a glance and failing at
  reading size next to a real tile, at the optic disc first.
- **Not established:** how often the tiles of the packaged engine would be called real in a
  panel without the pairs of panel 3 (a flaw of that panel, section 4.7), and anything about
  human graders.

**What a human grader would most likely still notice.** No human has graded these images, so
this is an expectation, drawn from the faults that all three judges ranked highest and that are
plain to see in [vnv/contact_sheet.png](vnv/contact_sheet.png): first the optic disc, where a
thick crescent lies across the nerve head instead of vessels converging on a cup; then arteries
and veins leaving the disc as parallel rails; trunks of constant width between branch points;
the missing fan of straight nasal vessels; and, on a sheet of several eyes, that the eyes look
like one eye in variations. A grader who works with fundus photographs daily may notice things
that no judge named.

### 4.5 Panel 1: which kind of growth model

Four candidate growth algorithms, each built to the same interface, and the earlier particle
model. 36 tiles (22 bw, 14 av), 108 ratings. All simulated networks were drawn at their true
calibers in one fixed frame by one piece of code; the observation model did not exist yet.

| Source | Tiles, bw + av | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|
| Expert masks of real eyes | 8 + 5 | 9.31 | 9.47 | 39 of 39 |
| A capillary plexus remodelled by flow (the ancestor of the engine of this package) | 3 + 2 | 6.61 | 6.92 | 0 of 15 |
| Accretion: vessels added one by one where tissue is unserved | 3 + 2 | 5.44 | 5.42 | 0 of 15 |
| Space colonization | 3 + 2 | 4.06 | 4.17 | 0 of 15 |
| Sink-driven angiogenesis | 3 + 2 | 3.44 | 3.50 | 0 of 15 |
| The particle model (commit 091564c) | 2 + 1 | 1.83 | 1.83 | 0 of 9 |

All three judges ranked the plexus model first of the simulated families. Its global statistics
were already inside the range of the real tiles by the forensic judge's own measurements
(vessel density, caliber distribution, branch points per length, the ratio of vein to artery
calibers, the size of the foveal void), and every one of its tiles was still called simulated.

**What gave it away.** (1) The nerve head: every trunk sprang from a single point, 10 to 15
thick trunks at every clock hour, with almost no fine vessels at the disc. (2) Texture: smooth
ribbons of constant caliber with an even undulation, short blunt twigs with too few generations, side
twigs leaving both sides of a parent at one point. (3) Arcades asymmetric or doubled, vessels
crossing the raphe, arteries and veins as two loosely related trees. (4) The test itself leaked:
constant-width strokes without broken thin vessels, one pixel-identical field mask on every
simulated tile, the fovea at the exact centre of the frame and the disc always on the same
side, and five networks shown in both sets, which the judges matched.

**What was changed.** The plexus model was taken as the base. The leaks of the test became the
observation model and the rules of the panel tool (section 4.1). The model got a nerve head with
tissue sites and prescribed central vessels, a field that lets the plexus leave the disc at its
poles first, calibers by anchors and a path model.

### 4.6 Panel 2: three refinements against the unchanged engine

Three refinements of the plexus model, each with a different growth module and all with a new
path model (a vessel as a string under tension), and the engine of panel 1 unchanged. 33 tiles
(20 bw, 13 av), 99 ratings. All simulated eyes were drawn through the observation model.

| Source | Tiles, bw + av | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|
| Expert masks of real eyes | 8 + 5 | 8.31 | 8.93 | 30 of 39 |
| The engine of panel 1, unchanged | 3 + 2 | 4.72 | 4.92 | 0 of 15 |
| Front limited by supply, nerve head with central vessels | 3 + 2 | 4.50 | 5.00 | 0 of 15 |
| Explicit nerve head, plexus spreading in lobes | 3 + 2 | 4.39 | 4.33 | 0 of 15 |
| Template of nerve-fibre courses, pressure step at the raphe | 3 + 2 | 4.28 | 4.08 | 0 of 15 |

The refinements did not score above the engine they refined. They had fixed the point hub, the
calibers and the branching angles, and brought in new faults that the judges saw at thumbnail
size.

**What the drawing did.** In the bw set the drawing no longer separated real from simulated:
the forensic judge wrote that the layout gave the simulated tiles away and the drawing did not,
and the retina specialist took nine real masks in the smooth labelling style for the best
simulated program. In the av set the drawing still separated them: real labels carried 2.4 to
8.7 % green, simulated ones 1.1 to 1.6 %, only at exact overlaps.

**What gave the simulated tiles away.** (1) The macula: a vessel-free corridor along the
horizontal meridian from the fovea to the edge of the field, with twigs standing on it like the
teeth of a comb (a clean stripe in 11 of the 20 simulated tiles and a weaker elongated void in 5
more; in no real tile), an avascular zone too large, and only hair-thin vessels inside the
arcades. (2) The disc: a trunk or a pair of trunks passing straight through it like a spine or a
ladder. (3) Paths: trunks as polylines, straight runs with a kink at every junction. (4) No
artery-vein couples: 0 to 2 stretches of vessels running in contact per tile against 5 to 11 in
the real tiles of the smooth style. (5) In the unchanged engine: the point hub with about 13
thick trunks leaving in all directions, and trunks that do not taper.

**What was changed.** In the growth model: a watershed of its own for each system instead of one
barrier along the meridian; a smaller avascular zone (0.62 to 0.42 mm); a late field that opens
when it is encircled and stays plastic, so that feeders of the macula merge into larger vessels;
couples of trunks next to the disc; short stems on the nerve head, wide from the start, and thin
branches to its rim. In the path model: a vessel as an elastic rod instead of a string, which
passes a side branch without a notch. In the observation model: the artery/vein labeller, the
hands of the individual labellers and the shortest piece that is drawn. In the instructions: the
judges are told that the real masks come from more than one labelling hand. And the targets of
the scorecard were measured again (section 5).

### 4.7 Panel 3: the engine of this package

Five families made of two growth models and their variants and two path models. 38 tiles (23 bw,
15 av), 114 ratings. All simulated eyes were drawn through the observation model as packaged
(section 6.3 has the one difference, the image scale), artery/vein tiles in the labeller's
colours.

| Source | Growth model | Path model | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|---|
| Expert masks of real eyes | | | 8.71 | 9.10 | 39 of 39 |
| A | front limited by supply (panel 2) | rods (as packaged) | 5.89 | 6.17 | 0 of 15 |
| **B: the engine of this package** | as packaged | rods (as packaged) | 5.83 | 5.58 | 0 of 15 |
| C | as packaged | strings (panel 2) | 5.11 | 5.08 | 0 of 15 |
| D: the best refinement of panel 2, unchanged | front limited by supply (panel 2) | strings (panel 2) | 5.00 | 5.25 | 0 of 15 |
| E | a variant with companion vessels at every caliber | rods (as packaged) | 3.89 | 4.17 | 0 of 15 |

Each family is 3 bw and 2 av tiles. The rod path model is worth 0.5 to 0.9 points on either
growth model (D to A, C to B). The packaged growth model is level with the one it was derived
from (5.7 against 6.0 pooled over both sets, 15 ratings each). It was taken because it removes
the empty corridor along the raphe, which judges still named on tiles of family A, and is
faster; its rule for couples added tracks of two vessels at a constant gap (item 2 below).
Family E put small vessels through the fovea and ran arteries and veins as rails at every
caliber.

**A flaw of this panel.** Families that share a growth model were shown on the same seeds, so
ten trees appear twice, once per path model: A with D, and B with C. All three judges found the
pairs. Since no two eyes share a tree, both members of a pair are simulated, and by the judges'
own account 20 of the 25 simulated verdicts rest largely on that, the five tiles of the packaged
engine among them. The judges state that their realism scores do not rest on it. Of their
verdicts without the pairs they say this: the retina specialist would still have called every
one simulated, with a confidence of about 0.85 to 0.9 instead of 0.95; the morphologist wrote
that a single tile of the best group shown alone would be hard to call. Panel 3 therefore
establishes the realism scores of the packaged engine, and does not establish how often its
tiles would be called real in a panel that shows every eye once.

**What the judges found right** in families A and B: the gross plan (disc-fovea distance, two
temporal arcades, a vessel-free centre with converging small vessels), alternation and the ratio
of vein to artery widths; on the morphologist's measurements branch density, spacing of branches
along trunks, junction angles, tortuosity, number of loops and the caliber spectrum could not
be told from real. The drawing, in both labelling hands, was not used against the tiles.

**What gave them away**, most damaging first, by agreement of all three:

1. **The optic disc.** One tidy trunk (a crescent, a spindle of two arcs) lies across the disc
   and every vessel leaves it tangentially from its two poles; nothing emerges from or ends at
   a cup. In the real tiles 8 to 12 vessels of unequal caliber converge on a cup and stop there
   bluntly, with gaps, overlaps and knots, and fine twigs cross the rim all round.
2. **Rails.** An artery and a vein run as twins of equal caliber at a constant gap for hundreds
   of pixels, and bundles of two or three thick vessels leave the disc strictly parallel. Real
   couples run together briefly, with unequal widths, then separate, braid and cross.
3. **Caliber.** Two tiers, thick trunks and hairline twigs, with little between; constant width
   between branch points with a step at each; arcade trunks still thick at the edge of the
   frame. Real vessels taper over a wide range.
4. **The nasal side.** Real: a fan of long, nearly straight radial vessels with few branches.
   Simulated: wavy, forking trees.
5. **The macula.** Too schematic: a starburst of equal spokes, a thin vessel concentric with the
   fovea, or arcades closing into a ring round it.
6. **Regulation.** Every simulated tile has a vessel area of 9.7 to 10.8 % (real 8.9 to 12.1 %),
   veins 10 to 15 % wider than arteries (real 4 to 21 %) and an avascular zone of one size.
7. **Twigs.** Uniform, short, evenly sprinkled, as dense at the edge of the field as in
   mid-periphery, where real labels fade.
8. **Branch points.** The parent runs straight through at 46 to 59 % of medium branch points,
   against 31 to 47 % in real tiles (and 23 to 36 % with the string path model: real lies between
   the two path models).
9. **The drawing**, by measurement only: 19 to 29 isolated fragments per simulated tile against
   0 to 16 in real ones, and crossing marks in artery/vein tiles that are round where real ones
   have the shape of the overlap.

Nothing has been changed in the package in response to panel 3: this list is the list of its
open problems.

## 5. The lesson about scorecards

Twice in this project numbers that were meant to measure realism were satisfied by pictures
that were not realistic.

**First: a composite score.** The earlier model was tuned, change after change, against a score
of 33 image statistics. A real eye left out of the targets scored 26.4 ± 20.2 on its 19 image terms;
the model's own seed scored 31.9, inside the distribution of real eyes
([comprehensive_review.md](comprehensive_review.md), findings measurement-1 and -2). Panel 1
rated its pictures 1.8 out of 10. The score was made of densities and histograms; none of its
terms could see a trunk that loops, an artery that crosses an artery or a vein through the
macula.

**Second: wrong targets in an anatomy scorecard.** The scorecard written for the new model had
anatomical targets, and some of them were wrong as defined. Two did damage:

- *"No vessel wider than 40 um within 1.36 mm of the fovea."* The 1.36 mm was the radius of the
  largest disc free of such vessels whose centre may lie anywhere within 0.15 DFD of the fovea:
  a statistic of the largest void, not of the macula. From the fovea itself the nearest such
  vessel is 0.23 DFD, about 1.1 mm.
- *"No vessel crosses the horizontal meridian temporal to the fovea."* Real masks average 4.6
  crossings of that line between 0.3 and 1.0 DFD from the fovea, 0.5 of them by vessels wider
  than 40 um. The raphe is not the horizontal of the image (it makes 170 ± 4 degrees with the
  line to the disc; Huang et al. 2014), and what real eyes lack is larger vessels crossing it.

The three refinements of panel 2 were built towards these targets. Against the unchanged engine,
the nearest vessel wider than 40 um moved from 0.82 mm to 1.12, 1.16 and 1.31 mm, and the
crossings of the meridian fell from 6.8 per eye to 5.3, 3.2 and 0.7. The panel named exactly the
consequences as what gave the tiles away: a macula that holds only hair-thin vessels, an
avascular zone too large, and a vessel-free corridor along the meridian with twigs like the
teeth of a comb. The refinement that met both targets best was rated lowest (4.28 and 4.08),
below the unchanged engine (4.72 and 4.92).

Other targets of that scorecard were wrong without doing visible damage: a junction exponent of
2.2 to 2.8 for veins, which mixed up the exponent of flow against diameter across trunks (2.84;
Riva et al. 1985) with the exponent at junctions (1.95 to 2.1; Luo et al. 2017); angles between
daughters of 87 to 90 degrees, read from the centre of a skeleton's junction, which makes a
drawn junction about 5 degrees wider than its centrelines (81 degrees when read along the
branches, in agreement with the literature); a deviation of the main vessel at a side branch of
16 degrees (13); and lengths from pixel chain codes, which are 5.5 % long.

**How it was caught.** Not by the scorecard, which the refinements satisfied better than the
engine they were worse than. It was caught by the blind panel, and then by measuring each target
again on the real labels with the same code that measures the network.

**What exists because of it.**

- *One definition for label and network.* Every target taken from the labels is measured on
  the labels and on the network by one definition, and the tests require a synthetic tree
  drawn as a label to give the numbers of the tree (section 3.1). Each target records its
  source and, where sources disagreed, the choice that was made.
- *Negative controls.* Statistics are held to rejecting images that are not retinas, and to
  accepting a real eye that was left out (section 3.3).
- *No composite score.* `vnv_report` counts quantities off target and prints, at the top of
  every summary, that the numbers are diagnostics. Nothing is summed and nothing is to be
  optimised: a model tuned until its table is clean has been fitted to the table.
- *The blind panel is the arbiter*, with the limits of section 4.2.

The corrected scorecard is not sufficient either. The faults that the judges of panel 3 ranked
highest, the trunk across the disc and the rails, are counted by none of its 49 quantities.

## 6. How to repeat each step

Install the package with its development extras (`pip install -e .[dev]`). Every command takes
a model specification as an optional argument and uses the default model without one. Times are
for a four-core machine shared with other jobs.

### 6.1 Scorecards

    vnv_report                                    # seeds 101 to 108 of the default model, about 2 minutes
    vnv_report MODEL_SPEC --seeds 1,2,3,4,5,6,7,8 --output-dir out/report
    vnv_report --network a.parquet --network b.parquet --output-dir out/eyes

It writes a directory (default `vnv_report/`, which git ignores): `summary.md` with the counts
and the quantities off target, `anatomy_summary.csv` and `structure_summary.csv` with every row
of the tables of sections 3.5 and 3.6 and the source of each target, the values of each network,
`report.json`, the drawings that were measured and the node tables. No HRF data is needed. Fewer
than eight seeds are evaluated but the summary says that their means do not separate a defect of
the model from the luck of a seed.

From Python: `vnv.anatomy.anatomy_card(nodes)` and `anatomy.scorecard(card)` for one eye;
`vnv.structure.rendered_image(nodes, frame, seed)`, `structure.image_statistics(image)` and
`structure.z_table(values)`; `anatomy.targets()` lists every target with its source and choice.

### 6.2 Pictures

    vnv_contact_sheet                             # writes docs/vnv/contact_sheet.png, contact_sheet_av.png, contact_sheet.json
    vnv_contact_sheet MODEL_SPEC --seeds 11,202,909,4242 --frames 03_h,06_h,09_h,14_h --output-dir out
    vnv_growth_gif                                # writes docs/vnv/growth.gif
    vnv_growth_gif MODEL_SPEC -o growth.gif --seed 11 --steps-per-frame 2

Each takes about a minute. The contact sheet shows several seeds above the expert masks of the
photographs whose frames they borrow; it needs the HRF data for its lower row (fetched on first
use) and shows the simulated eyes alone without it. The coloured sheet shows the model's true
arteries and veins, green only where one lies on the other; the expert labels below it show
green for what was left unassigned. Run without arguments from the root of the repository, the
two commands overwrite the figures in `docs/vnv/`, so that a change of the model shows as a
change of the pictures.

### 6.3 A blind panel, with human graders

    vnv_blind_panel tiles --seeds 21,22,23 --av-seeds 24,25 --panel-seed 1 \
        --tiles-dir panel/tiles --key-dir panel/key
    vnv_blind_panel score ratings_*.json --key panel/key -o panel/scores.json

`tiles` grows the eyes (about 12 s each), draws them through the observation model, adds 8 expert
masks to the bw set and 5 expert labels to the av set (the HRF data is fetched on first use) and
writes:

- `panel/tiles/bw/tile_<code>.png` and `panel/tiles/av/tile_<code>.png`: what a grader is given;
- `panel/tiles/instructions_clinician.md`, `..._morphologist.md`, `..._forensic.md`: the three
  briefs with the rating scale and the form of the answer;
- `panel/key/key.json`: which tile is what. It must stay away from the graders; the tool refuses
  to write it inside the tiles directory.

Several specifications can be compared in one panel (`LABEL=PATH` names each in the scores), and
saved node tables can be shown with `--networks LABEL=PATH` and `--av-networks LABEL=PATH`.

`score` reads one JSON file per grader:

    {"judge": "grader_1",
     "ratings": [{"set": "bw", "code": "K7", "realism": 6, "verdict": "simulated",
                  "confidence": 0.8, "tells": "one trunk across the disc"}]}

and prints, per source, the number of tiles and ratings, the mean realism and the share called
real; with `-o` it also writes every rating beside the truth about its tile.

For a panel with people:

- **Graders.** People who read fundus photographs or vessel segmentations: ophthalmologists,
  optometrists, trained graders. Three or more, working alone. Give each the tiles directory
  and one instruction file, or one instruction of your own with the same scale; a spreadsheet
  with the columns of the example above converts to the JSON file.
- **Seeds.** Use seeds that nobody has looked at, and say so in the record.
- **Every eye once.** Show every simulated eye in one tile only. The tool refuses a network in
  both sets, but it grows every specification on the same seeds: when two specifications share
  their growth parameters and differ only in the geometry, give them different seeds (grow and
  save the networks yourself and pass them with `--networks`), or the same tree appears twice,
  which is the flaw of panel 3.
- **Say what the judges of panel 3 were told**: that the real masks come from more than one
  labelling hand and that the simulated tiles imitate both. The instruction files say this
  only of the green in the artery/vein labels.
- **Size.** A family of 3 + 2 tiles and three graders gives 15 ratings: enough to see a gap of
  three points, not to rank families half a point apart.
- **Keep** the tiles, the key, the ratings and the instructions together afterwards. The three
  panels reported here were not kept in the repository.

The tiles of panel 3 were drawn by the observation model as it is packaged, at an image scale of
5.3 um per pixel and with parameters that the package has since rounded to pixels. Given that
scale and those values, the packaged code draws the same pictures pixel for pixel (120 drawings
compared). As shipped it draws every length 1.9 % longer in pixels and another realisation of the
labeller's noise. The tiles of panel 2 were drawn by an earlier version of the observation model
(section 4.6 says what was added after it). Neither panel can be reproduced to the pixel with
the package as shipped.

### 6.4 The reference measurements

With the HRF data cached (any command that shows real masks fetches it):

    from vivarium_eye_vessels.vnv import anatomy, structure

    structure.derive_reference()      # the 31 statistics and layout maps of the 15 eyes; 21 s
    anatomy.measure_hrf_labels()      # the label measurements behind the anatomy targets; about 3 minutes

Both reproduce the packaged files exactly; `structure.write_reference` and
`anatomy.write_hrf_reference` store them. The 17 tests (of 447) that need the data are skipped
where it is not cached, as on the continuous integration of the repository. Where it is cached,
they compare three of the 15 eyes with the packaged values.

## 7. References

Only sources whose statements were checked against the publication or its abstract are cited.

- Budai A, Bock R, Maier A, Hornegger J, Michelson G. 2013. Robust vessel segmentation in fundus
  images. Int J Biomed Imaging 2013:154860. doi:10.1155/2013/154860. The HRF database:
  https://www5.cs.fau.de/research/data/fundus-images/
- Hemelings R, Elen B, Stalmans I, Van Keer K, De Boever P, Blaschko MB. 2019. Artery-vein
  segmentation in fundus images using a fully convolutional network. Comput Med Imaging Graph
  76:101636. doi:10.1016/j.compmedimag.2019.05.004
- Huang G, Gast TJ, Burns SA. 2014. Invest Ophthalmol Vis Sci 55:5952-61.
  doi:10.1167/iovs.14-14893
- Jonas JB, Gusek GC, Naumann GO. 1988. Invest Ophthalmol Vis Sci 29:1151-8.
- Jonas RA et al. 2015a. PLoS One 10(9):e0138701. doi:10.1371/journal.pone.0138701
- Jonas RA et al. 2015b. PLoS One 10(11):e0141771. doi:10.1371/journal.pone.0141771
- Luo T et al. 2017. Invest Ophthalmol Vis Sci 58:2685-94. doi:10.1167/iovs.17-21653
- Riva CE et al. 1985. Invest Ophthalmol Vis Sci 26:1124-32.
- Stanton AV et al. 1995. J Hypertens 13:1724-8.
