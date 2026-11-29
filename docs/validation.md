# Validation

How the realism of the simulated retinal vasculature was tested, what the tests found, and how
to repeat them. The model itself is described in [model.md](model.md).

**The result in four sentences.** The default model grows a complete, valid pair of trees on
every seed tried (30 of 30), with the gross plan of a healthy posterior pole: disc and fovea in
place, two temporal arcades, a vessel-free centre, alternating arterioles and venules, trunk
calibers as in real eyes, and eyes that differ from each other about as much as real eyes do.
Of 49 anatomical quantities, 32 lie within one tolerance of their target (for most, the
standard deviation between real eyes) and 3 lie more than two away, all of them about
junctions; of 31 image statistics, all have their mean inside the range of the 15 real eyes,
but a single simulated eye falls outside that range on more of them than a real eye does (6.6
against 3.7). In the last of four blind panels the engine of this package was rated 5.7 out of
10 for realism against 7.7 for expert masks of real eyes, and one of its 24 ratings said
"real": the only such verdict among the 258 ratings of simulated images in the four panels,
given by one judge of three, and not a sign that the eyes pass for real. The judges were AI
vision models, not ophthalmologists or trained graders; no human has graded these images.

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
  its true caliber falls to 3.7 to 5.2 pixels (19 to 27 um), each expert at a caliber of their
  own. Capillaries and the last generations of arterioles and venules are not in the reference
  at all.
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
down to 7 to 10 um. A mask is what an expert drew. Compared directly, the two differ in ways that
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
   that photograph drew: which stretches of a vessel are seen, how wide the stroke is, where it
   lies and how ragged its edge is (2.3).
3. **Artery/vein labeller.** Every stretch that is drawn gets the colour that the experts of the
   artery/vein labels would have given it: artery, vein or unassigned (2.4).
4. **Reduction.** The drawing is reduced exactly as the real masks are: a working pixel is
   vessel when more than half of its 4 x 4 block is.

The model never adds or bends a vessel; the stroke of a wide vessel wanders about the vessel by
a pixel or so, as real strokes do. Whether and how wide a stretch is drawn depends on its
caliber, on local random noise and on two places that the camera and the experts knew: the
nerve head, where vessels are lost in the cup, and the rim of the field, before which they are
let go. Nothing else in the vessel mask knows where in the eye a vessel lies. The same node
table, frame and seed always give the same picture.

What a network must provide in return: true lumen calibers; twigs continued to 17 um or
thinner, below the threshold of the keenest labeller (19 um); and its roots where the central
artery and vein emerge on the disc, because the rule of the cup acts around the roots. The
radius of the cup is read from the node table if it carries one
(`attrs["anat"]["cup_radius"]`, which the growth engine provides) and is drawn per eye
otherwise. A network must not break, hide or dot its own vessels to look like a mask.

### 2.3 The labeller: each rule and the measurement behind it

Every parameter was measured on the 15 expert masks and photographs at the resolution of the
photographs, and is kept in pixels (`observation.PARAMS`, where each has its evidence in a
comment); values in um are at 5.2 um per pixel.

**The stroke.**

| Rule | Parameter and value | Measurement behind it |
|---|---|---|
| A vessel is drawn at its true width only above a caliber; below it the stroke is caliber^2 / that caliber wide, so a vessel of 4.3 px gets a 3 px stroke | `d_true_px` 6.23 px (32 um) | On the photographs the absorbance integrated across a vessel grows as the square of its diameter (fitted exponent 1.5 to 2.1, median 2.0). Calibrated on labels 8.5 to 14.5 px wide, it gives the true caliber under strokes of each width: strokes of 3.0 to 8.1 px hold vessels of 4.4 to 8.0 px (medians of the 15 eyes), which the law follows within 0.2 px |
| Thin twigs are drawn with one usual brush, kept to the twig's end | `w_usual_px` 4.2 px (22 um); six labellers have a wider one of their own, 4.6 to 5.7 px | The free ends of labelled twigs are 4.24 px wide (median of 15 eyes) over their last 15 px and the same further back, although the caliber there has faded to 4.6 px; 12.8 % of all label length is 4.0 to 4.5 px wide |
| Twigs that are thin throughout get the finest brush; the caliber under which they do moves with the labeller's threshold | `w_min_px` 3.0 px (16 um), and 4.0 px in the frame of 05_h, whose labeller had no finer brush; `brush_lag_px` 75 px | In masks 01 to 10, 0.7 % of the label length is under 3 px wide, 3.9 % under 3.5 px and 7.3 % under 4.0 px; 14 % of the free ends are under 3.5 px. On the photographs a stroke of 3 px holds a vessel of 1.00 times the caliber at which the twigs of the same mask end (sd 0.04 over masks 01 to 10). In mask 05 the lower quartile of the widths of thin strokes is 4.0 px (3.5 to 3.75 px in the other smooth masks) |
| An expert stops following a vessel below a caliber, and every expert at a caliber of their own | `d50_px` of the photograph: 3.74 to 5.15 px (19.4 to 26.8 um). Pooled over masks 01 to 10 it is 4.34 px (22.6 um, the value in `PARAMS`), over the hand-painted masks 9 % more | The true caliber over the last 30 px of the free ends of the labelled twigs of each mask (49 to 229 ends per mask), from the absorbance integrated across the vessel. Beyond a real end the integrated absorbance is 11 % of the value inside: labels end where the vessel stops being detectable. The masks themselves show that the difference is the labeller's: over the 15, the logarithm of the threshold correlates with that of the length of thin label at -0.79 and with the number of free ends at -0.74 |
| The threshold drifts from place to place, so stretches are seen or missed in runs | `vis_sigma` 0.07; `vis_corr_px` 94 px (0.49 mm) | The 105 detached pieces of the 15 labels are 126 px long in the median. The spread is not resolved by the data; 0.07 is a judgement within what the data allow |
| A vessel that was lost is picked up again only where it is clearly above threshold and near | `pickup_ratio` 1.15; `gap_max_px` 94 px | The gap between a detached piece and the rest of a label is 15 px in the median and 83 px at the 95th percentile. `pickup_ratio` is the least well founded number of the model |
| A piece shorter than a least length is not drawn; a side twig counts from the edge of its parent's stroke | `min_dash_px` 28 px (0.15 mm); `dash_from_edge` | Of the 105 detached pieces two are 16 and 17 px long and the next 28 px |
| The edge of a stroke is ragged, more so in hand-painted masks | `edge_jitter_px` per photograph: 0 to 0.19 px (masks 01 to 10), 0.50 to 0.79 px (11 to 15), over 4 px; in 11 to 15 a second, slower wobble of 1.2 times that over 6 px | The wobble of the thinnest strokes of each mask about their running mean; the second difference of stroke width at a lag of 20 px reads 2.1 to 3.9 px on the hand-painted masks against 1.4 to 1.8 px on smooth ones |
| The stroke of a wide vessel wanders sideways about the vessel, in the masks drawn in smooth strokes | `WANDER_PX` 0.8 px, persisting over `wander_corr_px` 18 px; in full for strokes of 10 px or more, none under 6 px, none in the frames of masks 11 to 15 | The centre of labels 10 to 22 px wide against the centre of the vessel on the photograph. The offset changes along a vessel like a random walk that saturates: its mean squared change at 3 to 65 px apart is 0.17 to 1.26 px^2 on four smooth masks, a standard deviation of 0.74 to 0.87 px. On two hand-painted masks it is 0.44 px, less than their ragged edges already move a drawn stroke |

**Fifteen labellers.** The masks were not drawn alike, and a network is drawn as the labeller of
its frame drew: with that labeller's visibility threshold, usual and finest brush and
raggedness. One network therefore looks different from frame to frame, as real eyes do from
mask to mask. Over the 15 frames the vessel share of the field of one simulated eye has a
standard deviation of 0.4 to 0.5 % (the default eye covers 9.1 to 10.7 %), and drawings of the
model fall into 28 to 484 pieces per megapixel of field; the 15 real masks cover 8.9 to 12.2 %
(standard deviation 1.0 %) and fall into 32 to 562 pieces. The labellers thus account for about
0.4 of the spread of vessel area between the real masks; the rest is the eyes'. A statistic of a
model has to be taken over several frames. `observation.pooled_labeller_params(frame)` returns
the parameters with which a frame is drawn by the labeller pooled over the masks of its kind,
without the two rules below: that is how the model drew before it had a labeller for every
photograph, and with these parameters the vessel area of a network has a standard deviation
of 0.13 to 0.17 % over the frames.

**Two places.** Two rules of the vessel mask read where a vessel lies.

| Rule | Parameter and value | Measurement behind it |
|---|---|---|
| *The nerve head.* The central vessels come up through the cup of the optic disc, and what descends to them over its wall is hidden from the camera. A share of the vessel courses, which differs from eye to eye, is not drawn closer to the place where the central vessels emerge than a distance of its own. Trunks then end bluntly on the disc and the trees may fall apart there, as they do in real masks. The place is taken to be the roots of the two trees | share of courses lost: drawn per eye from a beta distribution of mean 0.40 and standard deviation 0.23 (`CUP_LOST_BETA`); distance: `cup_depth` 0.55 cup radii in the median, with a spread `cup_sigma` of 0.55 in its logarithm; cup radius from the node table, else 0.55 ± 0.055 disc radii | Of the trunks at least 7 px wide that a mask shows on a circle of 0.6 disc radii about the vessel origin published with the dataset, 0.385 end bluntly inside the circle: 0.40 in the mean of the eyes, none in two eyes, with a standard deviation between eyes of 0.29, of which 0.19 is the scatter of seven trunks. The 42 blunt ends lie 0.30 disc radii from the origin in the median (quartiles 0.17 and 0.40). On the photographs the pale pit of the disc has an equivalent radius of 0.55 disc radii (sd 0.055; 0.46 to 0.67) and its centre lies 0.27 disc radii temporal of the disc centre; 0.10 of the pit is label, against 0.35 of the rest of the disc |
| *The rim of the field.* Towards the round stop of the camera a photograph is dark, and most vessels are let go a little before it. Where the frame cuts the field straight, the rule does not act | vessels thinner than 31 um: `rim_stop_thin` 0.75 of the courses, at a margin before the rim of 55 px (0.29 mm) in the mean; wider ones: `rim_stop_wide` 0.70, at 18 px (0.09 mm) | The length of label centreline per area in bands 0 to 10, 10 to 20, 20 to 40, 40 to 80 and 80 to 160 px inside the round boundary, relative to 80 to 320 px inside: 0.43, 0.58, 0.70, 0.76 and 0.97 for labels under 6 px wide and 0.32, 0.76, 0.81, 0.89 and 0.98 for wider ones. The values were set by reading drawings back. The caliber at which twigs end does not rise towards the rim (0.94 to 1.04 of the photograph's median in seven bands of field radius; 2,314 free ends): the visibility threshold itself is the same over the field |

With a visibility threshold of zero (`d50_px`) every vessel is drawn, at the nerve head and at
the rim too, and no stroke wanders: these are the parameters with which a tracing of a real
label is drawn again (2.5).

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
| Where an artery and a vein lie on each other, the patch is unassigned, in the frames of the labels that paint it so: the overlap of the two strokes and a stretch beyond it along both vessels, longer along the thinner one and cut straight across each. In the other frames, and wherever only the edges of two strokes overlap, one vessel is painted over the other | `crossings_green` per photograph (labels 05 to 15); the patch reaches `cross_arm_thin` 0.56 and `cross_arm_wide` 0.26 widths of each vessel's own stroke beyond the overlap, and in a share `cross_swap` of 0.08 the wider vessel carries the longer arm; `cross_arm` 0.43 decides which twigs leave a patch; `artery_on_top` 0.47 | Labels 05 to 15 hold 26 to 59 green crossing patches each, labels 01 to 04 one between them. 435 patches are 1.73 times as long as wide in the median (3.06, 1.99 and 1.49 where the vessels cross at under 40, at 40 to 65 and at more than 65 degrees), with the long axis 19 degrees from the thinner vessel, and along the wider vessel 0.89 times as long at its edges as on its axis. The area of 331 patches is 2.8 times the product of the two widths. In labels 01 to 04 red is painted across blue 54 times and blue across red 62 times |
| A thin vessel cannot be typed by its own look and takes the label of the place where it leaves its parent | `d_typed_px` 5.66 px (29 um); `stay_unassigned` 1.0 | 1.5 to 2 disc radii from the disc centre, 21.6 % of the centreline under 4.5 px of label width is green and connected to the green of the disc, against 6.2 % at 4.5 to 6.5 px and 4.4 % above |
| A share of the detached pieces and of the thin side twigs of assigned vessels is left unassigned | `detached_unassigned` 0.37; `undetermined_twig` 0.04 | 29 of 79 detached pieces are entirely green; 1.34 % of the length of thin vessels away from disc and crossings is in green twigs |

This labeller reads a place as well: it has to know where the optic disc is, as the experts
did. It takes the centre and the radius of the disc from the node table and, without them, the
mean position of the roots and the mean radius of the 15 real discs. There are two kinds of
artery and vein images as a result. `render(...)["artery"]` and `["vein"]` hold every drawn
vessel by its true kind and are what the scorecards read; `["label_artery"]` and
`["label_vein"]` are what an expert would have painted and are what a picture set beside a real
label must be made from (`observation.label_display`).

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
for that reason. The closed loop draws with a visibility threshold of zero, so the rules of the
nerve head, of the rim and of the wander do not act in it; it was repeated after they were
added and gave the same pictures.

**The model's own twig ends.** On a test tree with twigs continued far below the threshold, the
ends that the model draws with the pooled threshold of 4.34 px have a true caliber of 4.60 px
(real labels 4.60 px) and a drawn width of 4.20 px (4.24 px), and 20 % of them are under 3.5 px
wide (14 %).

**The rules read back on eyes of the growth engine.** Three eyes of the packaged engine (seeds
4099, 6007 and 271829) were drawn in the frames of the photographs (9 to 45 drawings, depending
on the measurement) and measured by the code that measured the real masks and labels.

| What | Real masks and labels | Drawings | Drawings without the rule |
|---|---|---|---|
| Blunt ends of trunks on the disc, per eye | 4.3 (sd 3.1) | 2.3 (sd 2.1) | 0.2 |
| Share of the area within half a disc radius of the disc centre that is label | 0.235 ± 0.129 | 0.373 ± 0.054 | 0.426 |
| Share of the label in its largest piece, at the resolution of the photograph | 0.923 (0.50 at least) | 0.976 (0.51 at least) | 0.998 |
| Thin labels in bands 0 to 10, 10 to 20, 20 to 40 and 40 to 80 px inside the rim, relative to further in | 0.43, 0.58, 0.70, 0.76 | 0.54, 0.43, 0.59, 0.93 | 1.38, 0.76, 0.90, 1.02 |
| Wide labels in the same bands | 0.32, 0.76, 0.81, 0.89 | 0.35, 0.57, 0.73, 0.89 | 0.73, 0.88, 0.90, 0.94 |
| Isolated pixels per working image | 11.5 (0 to 43) | 14.1 (0 to 34) | |
| Pieces per megapixel of field | 278 (32 to 562) | 252 (32 to 417) | |
| Green share of an artery/vein label, frames of 05 to 15 | 7.2 % (5.2 to 11.0) | 6.1 % (4.4 to 8.1) | |
| The same, frames of 01 to 04 | 2.8 % (1.1 to 5.7) | 2.3 % (0.1 to 3.9) | |
| Green crossing patches per label, frames of 05 to 15 | 30.1 | 38.8 | |
| Length over width of a crossing patch, median and quartiles | 1.73 (1.43 to 2.18) | 1.69 (1.55 to 1.91) | 1.31 (1.18 to 1.45) with the patch painted by the brush |
| Distance at which trunks are handed over to their colour, disc radii, median of a label | 0.94 (sd 0.12) | 1.06 (sd 0.10) | |

Eight further eyes of the default model, drawn in all 15 frames, agree where they overlap: the
green share is 6.0 % in the frames of 05 to 15 (4.1 to 7.9 %) and 1.9 % in those of 01 to 04
(0.0 to 3.8 %), with 28 to 484 pieces per megapixel and 0 to 39 isolated pixels. Single
drawings therefore fall below the range of the real labels in green.

**Against the version before.** With `observation.pooled_labeller_params(frame)` the module
gives, bit for bit, the pictures of the version that drew before every photograph had its own
labeller (60 drawings of four eyes in all 15 frames). Against that version the present defaults
change 7 to 17 % of the vessel pixels in the frames of masks 01 to 10 and 2 to 3 % in those of
11 to 15.

The measurements of this section and the evidence columns of 2.3 and 2.4 were made with scripts
that were written while the model was built and are not part of the package. The package's own
tests (`tests/test_vnv_observation.py`, 65 tests) check each rule on vessels built by hand, the
reduction against whole-number block sums, and, where the HRF data is cached, that real labels
hold the green shares quoted above.

### 2.6 Known limits

- Real ragged labels are also jagged pixel by pixel and carry single-pixel specks; the model's
  hand-painted edges are 30 to 40 % smoother at lags of 3 to 5 px. This is not visible at working
  resolution.
- The model has the finest brush, one usual brush per hand and a continuum above; real strokes
  come in whole brush sizes at every width.
- A drawn twig ends where the drifting threshold first exceeds its caliber, which is above the
  median of the threshold (drawn ends read 4.60 px for a threshold of 4.34 px), so a drawing
  follows its twigs a little less far than the mask whose frame it borrows. Drawings in the
  frames of the masks with most thin labels are less broken up than those masks (01_h, 09_h and
  10_h: 380, 310 and 320 pieces per megapixel against 562, 433 and 516), and in the frame of
  05_h more (220 against 104).
- The calibers behind the width law rest on labels 8.5 to 14.5 px wide being as wide as the blood
  column. If experts draw those 10 % wide, the thresholds and the width law are 10 % high.
- The rule of the cup hides vessels; it cannot move the knot of the trunks or empty the cup.
  Drawings hold 0.37 of label within half a disc radius of the disc centre against 0.235 in the
  real masks, and 2.3 blunt ends of trunks against 4.3. The real masks also hold 4.5 thin twigs
  per eye that end on the disc, the drawings 2.0: a network has no such vessels.
- The rule of the rim thins thin labels too much 10 to 40 px inside the rim and too little 40
  to 80 px inside it. Where the frame cuts the field straight, real thin labels thin out a
  little over the last 40 px, which is not modelled.
- The artery/vein labeller never mistypes a vessel. Its green is more on the disc than in real
  labels (4.0 % of the vessel pixels against 3.3 %) and less at crossings (1.9 % against 3.3 %),
  and it makes few of the long thin green twigs of real labels: 1.5 to 2 disc radii from the
  disc centre, 3 % of the thin vessels are green and connected to the green of the disc against
  17 %. The hand-over of a trunk is counted from the disc centre, so an eye whose central
  vessels surface far to the nasal side has no unassigned trunk in the frame of a label that
  hands over near the centre: drawn in the frame of 04_h, such an eye has 0.04 % of green where
  the real label has 2.1 %.
- Crossing patches are all painted by one rule. They have the shape of the real ones in the
  median and vary less.
- The wander of wide strokes closes half of a gap. Between chords of 0.12 mm, vessels wider than
  10 px turn by 4.1 to 6.1 degrees in real masks, by 3.6 to 3.8 in drawings and by 2.8 to 3.1
  without the wander; the rest is in the vessels that were drawn. A slow irregularity of the
  width of wide strokes, about 2 % in real labels, is not modelled.
- The eye is neither rotated to the photograph's disc-fovea angle nor scaled to its disc-fovea
  distance, and the retina is drawn flat at one scale.
- The records that the tools write (`contact_sheet.json`, `report.json`, the key of a panel)
  hold the pooled parameters, with nothing where a value is left to the frame or to the eye.
  What a drawing was made with is these and `observation.frame_info(frame)`.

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
labelled are counted (down to the visibility threshold of the labeller pooled over the masks,
22.6 um, and nothing downstream of where a vessel is lost); vessels are sorted into caliber
classes by their label width, not their true caliber; strokes that would overlap count as one.
The scorecard does not go through a drawing, so the rules of the nerve head and of the rim of
the field (section 2.3) do not act on it. Each measurement exists for a label image and for a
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
| A network whose vessels are dashed | free ends per DFD | 28.2 | 2.9 to 8.4 | 12 sd |
| | share of terminal branches | 1.00 | 0.41 to 0.48 | 25 sd |
| | vessel pixels in small pieces | 0.171 | 0.002 to 0.045 | 10 sd |

The first three controls match real eyes in vessel density, so they are not rejected for having
too much or too little vessel. The fourth is the defect that the earlier objective could not
see: a trunk through the fovea of a real mask cost that objective 1.4 points against a spread
of 18 between real eyes.

### 3.4 Robustness of the default model

Thirty seeds of the default model (15, 123456, the seeds of the figures and of the report, 0,
2^31 - 1, 2^32 - 1 and others) were grown to completion through Vivarium and again through
`retina.network.generate`:

- 30 of 30 completed, without an exception, a logged warning or a numerical warning, in 206 to
  252 steps of one day each (mean 229; the specification runs to day 320), every one ended by
  the engine's own criterion and none by its limit of 420 steps;
- every network passed the integrity checks: every tissue site entered and attached in both
  systems, one root per system, every parent present and of the node's type, no cycle, radius
  positive, no vessel wider than its parent, within an eye one radius for a given flow and
  type, no segment of zero length, no venous channel in the plexus edge of an arteriole, and no
  crossing of two arteries or of two veins;
- every one is exactly the eye that `generate(seed)` grows for that seed;
- 60,318 to 61,938 nodes and 3,373 to 3,447 mm of vessel per eye, 7.2 to 9.9 um wide at the
  thinnest and 142 to 228 um at the widest;
- for six seeds (0, 15, 40, 107, 123456 and 2^32 - 1) the vessel table was also computed and
  checked at every step of development, 1,362 steps in all, without a failure.

Any whole number from 0 up is a seed (2^63 and 10^30 were tried). A negative seed and a
parameter name that the model does not have are refused with a message that names them, by the
Vivarium component and by the functions of the `retina` package.

Drawn through the observation model and looked at, all 30 have both temporal arcades, a
vessel-free fovea and no empty sector: none is plainly not a retina. Measured on the node
tables themselves:

- in every eye the widest vessel that crosses the vertical through the fovea is, above it, an
  artery of 82 to 118 um and a vein of 99 to 145 um and, below it, an artery of 85 to 115 um
  and a vein of 94 to 150 um, 2.9 to 6.7 mm from the fovea: the four temporal arcades;
- no vessel of any caliber lies within 0.32 to 0.55 mm of the fovea (mean 0.43 mm), which is
  the eye's own avascular zone to within 0.07 mm;
- of twelve 30-degree sectors round the fovea, the emptiest holds 0.80 to 0.94 of the median
  sector's length of visible vessel.

Three things are plainly wrong in single eyes:

- **Sparse and heavy eyes.** The vessel share of the field in the 30 drawings is 8.2 to 14.1 %
  (mean 10.8 %), and 7 of the 30 lie outside the range of the 15 real masks (8.9 to 12.2 %):
  three below it (seeds 103, 106 and 777) and four above (42, 102, 107 and 8675309). In the
  sparsest drawings (106 in the frame of 03_h, 103 in that of 12_h) the macula looks bare; the
  heaviest (107 and 8675309) are bolder than any real mask. Section 3.7 has the cause.
- **A crank in an arcade.** In seed 107 the inferior arcade artery (119 um) has three corners of
  50 to 68 degrees within 0.4 mm, and an artery of 65 um has a hairpin 2.3 mm from the fovea.
  Both are where the removal of crossings within a system sent nodes back to their places on
  the plexus ([model.md](model.md), section 5.7). A turn of more than 60 degrees from one
  segment to the next, in a vessel of 40 um or more outside the nerve head, occurs in 14 of the
  30 eyes (0.6 per eye; five in seed 107). In a vessel of 80 um or more a turn of more than 45
  degrees occurs in this one eye only.
- **A wide vessel near the fovea.** In seed 104 a venule of about 60 um comes within 1.1 mm of
  the fovea, and in seed 8675309 a vein of 40 um within 0.81 mm. The usual fault is the
  opposite one (section 3.5).

Robustness was established at the default parameters only.

### 3.5 Results: anatomy

`vnv_report` with its defaults: seeds 101 to 108 of the default model. Of the 49 quantities, the
mean of **32 lies within one tolerance** of its target, of **14 between one and two** and of
**3 beyond two**. With the 30 networks of section 3.4 the counts are 32, 13 and 4.

What the model reproduces: the position of disc and fovea; the number of arteries at the disc
in every width class, and of veins in all and over 78 um; the widest artery and the widest
vein; central retinal equivalents of 163 and 238 um against 163 and 242, and their ratio (0.69
against 0.675); the position of the arcade veins at 0.25, 0.5 and 1.0 DFD from the disc and
their calibers at all four stations; the distance from the fovea to the nearest labelled vessel
and to the nearest wider than 40 um; nothing wider than 40 um across the raphe in seven of the
eight eyes; arteries half of the labelled length; the spacing of arteries and veins; the number
of artery-vein crossings (48.6 against 44.4); no crossing within a system and no visible
connection between the systems.

What it misses, most first:

- **Junctions.** The daughters of a junction are 72.6 degrees apart against 81.4 (more than two
  tolerances off in 7 of 8 eyes, and in 29 of 30). The junction exponent of veins is 2.75
  against 2.0 (8 of 8; 30 of 30) and of arteries 3.22 against 2.65. Side branches of trunks are
  too small: smaller over larger daughter 0.28 against 0.43 for parents over 78 um (7 of 8; 27
  of 30) and 0.36 against 0.55 for 52 to 78 um. The area ratio at junctions is 1.06 against
  1.15; vessels branch too often (unbranched runs of 0.115 against 0.138 DFD); side branches
  leave at 63 against 72 degrees and bend their trunk by 8.4 against 13.1. The two exponents
  follow from the caliber law ([model.md](model.md), section 5.2): no seed can meet them.
- **The macula.** Vessels wider than 60 um keep 0.47 DFD from the fovea against 0.35. Over 30
  seeds it is 0.51 DFD, the fourth quantity more than two tolerances off (in 20 of 30 eyes).
- **The disc.** 10.3 veins wider than 31 um and 8.0 wider than 52 um cross a circle round it,
  against 8.5 and 6.2, and arteries and veins alternate round it more strictly than in the
  real labels (0.92 of neighbours are of the other type, against 0.78).
- **Too much labelled vessel** in the mean: 10.8 against 9.4 DFD per DFD^2 of centreline, with
  single eyes from 8.8 to 12.7.
- **Courses.** Wide vessels are too straight (arc over chord 1.004 against 1.011) and thin ones
  a little too crooked (1.035 against 1.028); 3.9 labelled vessels cross the raphe against 2.4.

The complete table. "Deviation" is the mean of the eight eyes minus the target, in tolerances;
"eyes beyond 2 tol." counts single eyes; the last column is the deviation of the mean of the 30
networks of section 3.4. `se` is the standard error of the mean of eight eyes.

| Quantity | Unit | Target ± tolerance | Target from | 15 HRF eyes, mean ± sd | Model, mean ± se | Model, range | Deviation | Eyes beyond 2 tol. | Deviation, 30 seeds |
|---|---|---|---|---|---|---|---|---|---|
| `disc_fovea_distance_mm` | mm | 4.76 ± 0.34 | literature | 4.741 ± 0.25 | 4.9 ± 0.083 | 4.479 to 5.285 | +0.41 | 0 of 8 | +0.09 |
| `fovea_below_disc_deg` | degrees | 7.76 ± 3.63 | literature | 8.484 ± 2.2 | 5.432 ± 1.6 | -0.2559 to 11.82 | -0.64 | 2 of 8 | -0.57 |
| `disc_fovea_over_disc_diameter` | ratio | 2.65 ± 0.3 | literature | 2.554 ± 0.27 | 2.626 ± 0.051 | 2.402 to 2.81 | -0.08 | 0 of 8 | +0.09 |
| `disc_circle_arteries_all` | count | 11.67 ± 1.8 | HRF labels | 11.67 ± 1.8 | 12.62 ± 0.5 | 11 to 15 | +0.53 | 0 of 8 | +0.19 |
| `disc_circle_arteries_gt31um` | count | 9 ± 1.25 | HRF labels | 9 ± 1.3 | 10 ± 0.5 | 7 to 12 | +0.80 | 1 of 8 | +0.74 |
| `disc_circle_arteries_gt52um` | count | 6.267 ± 1.33 | HRF labels | 6.267 ± 1.3 | 7.5 ± 0.38 | 6 to 9 | +0.92 | 1 of 8 | +1.02 |
| `disc_circle_arteries_gt78um` | count | 4.333 ± 1.23 | HRF labels | 4.333 ± 1.2 | 3.75 ± 0.41 | 2 to 5 | -0.47 | 0 of 8 | -0.70 |
| `disc_circle_veins_all` | count | 11 ± 2.14 | HRF labels | 11 ± 2.1 | 12.62 ± 0.5 | 11 to 15 | +0.76 | 0 of 8 | +0.61 |
| `disc_circle_veins_gt31um` | count | 8.467 ± 1.13 | HRF labels | 8.467 ± 1.1 | 10.25 ± 0.53 | 7 to 12 | +1.58 | 4 of 8 | +1.60 |
| `disc_circle_veins_gt52um` | count | 6.2 ± 1.21 | HRF labels | 6.2 ± 1.2 | 8 ± 0.42 | 6 to 10 | +1.49 | 2 of 8 | +1.46 |
| `disc_circle_veins_gt78um` | count | 4.6 ± 0.986 | HRF labels | 4.6 ± 0.99 | 4.625 ± 0.6 | 2 to 7 | +0.03 | 2 of 8 | +0.37 |
| `widest_artery_um` | um | 121.8 ± 23.4 | HRF labels | 121.8 ± 23 | 121.6 ± 4.8 | 102.7 to 135.8 | -0.01 | 0 of 8 | -0.06 |
| `widest_vein_um` | um | 155.4 ± 16.8 | HRF labels | 155.4 ± 15 | 148.8 ± 6.2 | 123 to 183.1 | -0.39 | 0 of 8 | -0.33 |
| `crae_um` | um | 163.2 ± 18.7 | HRF labels | 163.2 ± 17 | 162.9 ± 5.8 | 142.4 to 183.8 | -0.02 | 0 of 8 | -0.11 |
| `crve_um` | um | 241.9 ± 24.9 | HRF labels | 241.9 ± 22 | 237.8 ± 10 | 195.4 to 290.4 | -0.17 | 0 of 8 | -0.24 |
| `avr` | ratio | 0.6753 ± 0.0448 | HRF labels | 0.6753 ± 0.045 | 0.6884 ± 0.019 | 0.621 to 0.7583 | +0.29 | 0 of 8 | +0.23 |
| `disc_circle_alternation` | share | 0.7783 ± 0.139 | HRF labels | 0.7783 ± 0.14 | 0.9232 ± 0.025 | 0.8235 to 1 | +1.04 | 0 of 8 | +0.83 |
| `superior_vein_offset_dfd_at_0.25` | DFD | 0.6061 ± 0.173 | HRF labels | 0.6061 ± 0.17 | 0.4731 ± 0.051 | 0.3199 to 0.6926 | -0.77 | 0 of 8 | -0.47 |
| `inferior_vein_offset_dfd_at_0.25` | DFD | 0.6142 ± 0.204 | HRF labels | 0.6142 ± 0.2 | 0.4167 ± 0.056 | 0.2721 to 0.7769 | -0.97 | 0 of 8 | -0.47 |
| `superior_vein_offset_dfd_at_0.5` | DFD | 0.7805 ± 0.174 | HRF labels | 0.7805 ± 0.17 | 0.6865 ± 0.043 | 0.5739 to 0.9341 | -0.54 | 0 of 8 | -0.15 |
| `inferior_vein_offset_dfd_at_0.5` | DFD | 0.7424 ± 0.183 | HRF labels | 0.7424 ± 0.18 | 0.6882 ± 0.046 | 0.5631 to 0.9602 | -0.30 | 0 of 8 | +0.16 |
| `superior_vein_offset_dfd_at_1.0` | DFD | 0.9541 ± 0.162 | HRF labels | 0.9541 ± 0.16 | 0.9059 ± 0.057 | 0.6808 to 1.102 | -0.30 | 0 of 8 | +0.03 |
| `inferior_vein_offset_dfd_at_1.0` | DFD | 0.8097 ± 0.17 | HRF labels | 0.8097 ± 0.17 | 0.8306 ± 0.056 | 0.6449 to 1.032 | +0.12 | 0 of 8 | +0.49 |
| `arcade_vein_caliber_um_at_0.25` | um | 136.2 ± 13.7 | HRF labels | 136.2 ± 12 | 143.7 ± 6.5 | 122.6 to 181.2 | +0.54 | 1 of 8 | +0.52 |
| `arcade_vein_caliber_um_at_0.5` | um | 124.6 ± 17 | HRF labels | 124.6 ± 16 | 133.3 ± 5.1 | 109.8 to 155.4 | +0.51 | 0 of 8 | +0.59 |
| `arcade_vein_caliber_um_at_1.0` | um | 115.5 ± 16 | HRF labels | 115.5 ± 15 | 116.4 ± 4.7 | 100.3 to 141.6 | +0.06 | 0 of 8 | +0.02 |
| `arcade_vein_caliber_um_at_1.5` | um | 100.6 ± 10.4 | HRF labels | 100.6 ± 9.1 | 102.8 ± 4.6 | 80.61 to 123.5 | +0.22 | 1 of 8 | -0.02 |
| `fovea_to_vessel_dfd` | DFD | 0.1045 ± 0.0199 | HRF labels | 0.1045 ± 0.02 | 0.1084 ± 0.0066 | 0.08271 to 0.1398 | +0.20 | 0 of 8 | -0.03 |
| `fovea_to_vessel_gt40um_dfd` | DFD | 0.2295 ± 0.0425 | HRF labels | 0.2295 ± 0.042 | 0.2507 ± 0.022 | 0.1712 to 0.3821 | +0.50 | 1 of 8 | +1.02 |
| `fovea_to_vessel_gt60um_dfd` | DFD | 0.3461 ± 0.0658 | HRF labels | 0.3461 ± 0.066 | 0.4701 ± 0.05 | 0.2209 to 0.6672 | +1.88 | 4 of 8 | +2.53 |
| `raphe_crossings_gt40um` | count | 0 ± 1 | HRF labels (at most) | 0.06667 ± 0.26 | 0.125 ± 0.12 | 0 to 1 | +0.12 | 0 of 8 | +0.17 |
| `raphe_crossings_all` | count | 2.4 ± 1.45 | HRF labels | 2.4 ± 1.5 | 3.875 ± 0.3 | 3 to 5 | +1.01 | 0 of 8 | +1.05 |
| `centreline_density_per_dfd` | DFD per DFD^2 | 9.432 ± 0.842 | HRF labels | 9.432 ± 0.84 | 10.77 ± 0.48 | 8.766 to 12.74 | +1.58 | 4 of 8 | +1.53 |
| `artery_share_of_length` | share | 0.4957 ± 0.0159 | HRF labels | 0.4957 ± 0.016 | 0.5008 ± 0.0048 | 0.4772 to 0.515 | +0.32 | 0 of 8 | +0.20 |
| `artery_to_vein_spacing_dfd` | DFD | 0.0748 ± 0.00982 | HRF labels | 0.0748 ± 0.0098 | 0.07999 ± 0.004 | 0.0608 to 0.09668 | +0.53 | 1 of 8 | +0.27 |
| `artery_vein_crossings` | count | 44.4 ± 8.31 | HRF labels | 44.4 ± 8.3 | 48.62 ± 5.1 | 26 to 70 | +0.51 | 3 of 8 | +0.73 |
| `same_type_crossings` | count | 0 ± 1 | anatomy | not measured | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `visible_anastomoses` | count | 0 ± 0.5 | anatomy | not measured | 0 ± 0 | 0 to 0 | +0.00 | 0 of 8 | +0.00 |
| `asymmetry_parent_gt78um` | ratio | 0.4267 ± 0.0625 | HRF labels | 0.4267 ± 0.063 | 0.2817 ± 0.0081 | 0.2506 to 0.327 | -2.32 | 7 of 8 | -2.39 |
| `asymmetry_parent_52_78um` | ratio | 0.5454 ± 0.106 | HRF labels | 0.5454 ± 0.11 | 0.3619 ± 0.0082 | 0.3288 to 0.4104 | -1.73 | 1 of 8 | -1.72 |
| `junction_area_ratio` | ratio | 1.148 ± 0.0637 | HRF labels | 1.148 ± 0.064 | 1.059 ± 0.0011 | 1.054 to 1.063 | -1.40 | 0 of 8 | -1.41 |
| `bifurcation_angle_deg` | degrees | 81.37 ± 3.06 | HRF labels | 81.37 ± 3.1 | 72.62 ± 0.86 | 67.58 to 75.52 | -2.86 | 7 of 8 | -3.15 |
| `side_branch_main_deviation_deg` | degrees | 13.09 ± 3 | HRF labels | 13.09 ± 3 | 8.385 ± 0.41 | 6.969 to 10.53 | -1.57 | 1 of 8 | -1.40 |
| `side_branch_deviation_deg` | degrees | 71.95 ± 5.46 | HRF labels | 71.95 ± 5.5 | 63.27 ± 0.86 | 60.61 to 67.44 | -1.59 | 1 of 8 | -1.76 |
| `junction_exponent_artery` | exponent | 2.65 ± 0.3 | literature | not measured | 3.215 ± 0.018 | 3.164 to 3.3 | +1.88 | 2 of 8 | +1.91 |
| `junction_exponent_vein` | exponent | 2 ± 0.3 | literature | not measured | 2.745 ± 0.024 | 2.67 to 2.858 | +2.48 | 8 of 8 | +2.56 |
| `run_between_junctions_dfd` | DFD | 0.1376 ± 0.0129 | HRF labels | 0.1376 ± 0.013 | 0.1151 ± 0.0066 | 0.09288 to 0.1399 | -1.74 | 5 of 8 | -1.68 |
| `arc_over_chord_wide` | ratio | 1.011 ± 0.00484 | HRF labels | 1.011 ± 0.0048 | 1.004 ± 0.00067 | 1.002 to 1.008 | -1.44 | 0 of 8 | -1.49 |
| `arc_over_chord_thin` | ratio | 1.028 ± 0.00651 | HRF labels | 1.028 ± 0.0065 | 1.035 ± 0.0014 | 1.029 to 1.041 | +1.10 | 1 of 8 | +0.90 |

Four entries of the card have no target: crossings of the image horizontal temporal to the fovea
by vessels over 40 um (0.5 per eye, 0 to 2; HRF 0.5 ± 0.8) and by all labelled vessels (7.3;
HRF 4.6 ± 2.1), the number of junctions measured (217 per eye; HRF 129 ± 21) and the labelled
length in the field (451 mm, 378 to 522).

The eight eyes are a small sample for quantities that now vary between eyes as much as they do
between real eyes: the standard error of the mean is 10 um for the central retinal venular
equivalent and 0.05 DFD for the distance from the fovea to vessels over 60 um, and between 8
and 30 seeds five quantities change class. Read the last column beside the mean of eight.

### 3.6 Results: image statistics

The same eight eyes, each drawn in the frame of a different photograph (01, 08, 15, 07, 14, 06,
13 and 05) by that photograph's labeller, so the spread between eyes includes the frames and
their labellers. The mean of **all 31 statistics lies inside the range of the 15 real eyes**,
with 8 seeds and with 30. Void heterogeneity (the 95th percentile over the median of the
distance from tissue to the nearest centreline), the one statistic that was outside with the
engine before this one, is 2.91 against 2.64 to 2.96.

Inside the range, but more than one real standard deviation from the real mean: the distance
from the fovea to the nearest wide vessel (0.48 against 0.36 ± 0.07 DFD; 6 of 8 single eyes
outside the real range), centreline density (10.1 against 8.9 ± 0.8), the caliber of the trunks
1.5 to 2.1 DFD from the disc (115 against 124 ± 7 um), junctions per centreline length (4.2
against 3.8 ± 0.4), void heterogeneity, the median void and the number of loops. With 30 seeds
the first of these is the largest deviation of either scorecard: wide vessels keep 0.53 DFD
from the fovea, 2.4 real standard deviations above the real mean and just inside the real
maximum of 0.536, and 16 of 30 single eyes are outside the real range.

That the means are inside the range is a statement about means. A single simulated eye has 6.6
statistics outside the real range on average (0 to 13; 4.3 and 0 to 12 over 30 seeds). A real
eye held out of the reference has 3.7 (0 to 10). Two of the eight eyes (103 with 12 and 106
with 13) have more statistics outside than any real eye has. The eyes with most outside are
those at the ends of the model's caliber trait: thin ones are low in vessel area and trunk
calibers and high in voids, wide ones the reverse (section 3.7).

`z` is the mean of the eight eyes minus the real mean, in real standard deviations.

| Statistic | Group | Unit | 15 real eyes, mean ± sd | Real range | Model, mean ± se | Model, range | z | Mean in real range | Eyes outside | z, 30 seeds | Eyes outside, 30 seeds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `vessel_area_share` | density | share of field | 0.1068 ± 0.01 | 0.08906 to 0.1215 | 0.1106 ± 0.0053 | 0.08408 to 0.1327 | +0.37 | yes | 3 of 8 | +0.13 | 7 of 30 |
| `centreline_density_per_dfd` | density | DFD per DFD^2 | 8.939 ± 0.76 | 7.268 to 10.33 | 10.07 ± 0.5 | 7.211 to 11.6 | +1.48 | yes | 5 of 8 | +0.70 | 7 of 30 |
| `mean_caliber_um` | caliber | um | 56.64 ± 4.2 | 48.23 to 63.54 | 54.06 ± 1.9 | 46.13 to 61 | -0.61 | yes | 1 of 8 | -0.44 | 1 of 30 |
| `caliber_p50_um` | caliber | um | 47.34 ± 8.4 | 41.6 to 58.83 | 45.91 ± 2.8 | 41.6 to 58.83 | -0.17 | yes | 0 of 8 | -0.20 | 0 of 30 |
| `caliber_p90_um` | caliber | um | 109.9 ± 13 | 93.02 to 124.8 | 105 ± 5.6 | 83.2 to 124.8 | -0.39 | yes | 1 of 8 | -0.38 | 0 of 30 |
| `caliber_p99_um` | caliber | um | 158 ± 8.9 | 150 to 171.5 | 154 ± 6.5 | 131.6 to 186 | -0.45 | yes | 3 of 8 | -0.13 | 5 of 30 |
| `one_pixel_share` | caliber | share of centreline | 0.5246 ± 0.051 | 0.446 to 0.6256 | 0.5388 ± 0.022 | 0.4302 to 0.6137 | +0.28 | yes | 1 of 8 | +0.03 | 1 of 30 |
| `wide_share` | caliber | share of centreline | 0.1923 ± 0.033 | 0.1283 to 0.2628 | 0.1613 ± 0.016 | 0.09398 to 0.2389 | -0.94 | yes | 2 of 8 | -0.89 | 4 of 30 |
| `components_per_dfd2` | drawing | per DFD^2 | 14.57 ± 7.7 | 1.501 to 28.68 | 15.49 ± 2 | 10.01 to 26.29 | +0.12 | yes | 0 of 8 | -0.22 | 0 of 30 |
| `small_component_share` | drawing | share of vessel pixels | 0.02129 ± 0.012 | 0.001809 to 0.04465 | 0.02218 ± 0.0037 | 0.01052 to 0.03832 | +0.07 | yes | 0 of 8 | -0.27 | 0 of 30 |
| `free_ends_per_dfd` | topology | per DFD | 5.402 ± 1.6 | 2.856 to 8.384 | 5.649 ± 0.34 | 4.678 to 7.44 | +0.15 | yes | 0 of 8 | -0.20 | 2 of 30 |
| `junctions_per_dfd` | topology | per DFD | 3.762 ± 0.36 | 3.001 to 4.295 | 4.231 ± 0.25 | 2.796 to 4.933 | +1.31 | yes | 5 of 8 | +0.76 | 10 of 30 |
| `terminal_branch_share` | topology | share of branches | 0.4429 ± 0.021 | 0.4103 to 0.478 | 0.4436 ± 0.0052 | 0.4222 to 0.4664 | +0.04 | yes | 0 of 8 | -0.20 | 2 of 30 |
| `loops_per_dfd2` | topology | per DFD^2 | 4.754 ± 0.99 | 3.225 to 6.94 | 5.846 ± 0.69 | 2.822 to 9.026 | +1.10 | yes | 2 of 8 | +0.84 | 7 of 30 |
| `single_tree_cycles_per_junction` | topology | per junction | 0.01047 ± 0.014 | 0 to 0.04545 | 0.0008947 ± 0.00059 | 0 to 0.003636 | -0.70 | yes | 0 of 8 | -0.59 | 0 of 30 |
| `fovea_to_vessel_dfd` | layout | DFD | 0.1098 ± 0.019 | 0.08753 to 0.1672 | 0.1134 ± 0.0095 | 0.07919 to 0.1645 | +0.19 | yes | 2 of 8 | +0.33 | 4 of 30 |
| `fovea_to_wide_vessel_dfd` | layout | DFD | 0.3619 ± 0.072 | 0.2767 to 0.5355 | 0.4768 ± 0.061 | 0.2281 to 0.6759 | +1.59 | yes | 6 of 8 | +2.38 | 16 of 30 |
| `papillomacular_wide_per_dfd` | layout | DFD per DFD^2 | 0.1512 ± 0.27 | 0 to 0.948 | 0.01246 ± 0.012 | 0 to 0.09966 | -0.52 | yes | 0 of 8 | -0.52 | 0 of 30 |
| `wide_vertical_share_at_disc` | layout | share | 0.8396 ± 0.074 | 0.6701 to 0.9639 | 0.8826 ± 0.028 | 0.7509 to 0.996 | +0.58 | yes | 1 of 8 | +0.56 | 4 of 30 |
| `layout_correlation` | layout | correlation | 0.7522 ± 0.091 | 0.5493 to 0.8731 | 0.7701 ± 0.013 | 0.711 to 0.8208 | +0.20 | yes | 0 of 8 | +0.14 | 0 of 30 |
| `trunk_caliber_um_0.2_0.5dfd` | layout | um | 164.9 ± 12 | 141.2 to 180.3 | 166 ± 7.6 | 138.5 to 196.1 | +0.09 | yes | 3 of 8 | +0.08 | 9 of 30 |
| `trunk_caliber_um_0.5_1.0dfd` | layout | um | 149.3 ± 11 | 135.5 to 179.1 | 143.9 ± 4.9 | 125.6 to 170.9 | -0.48 | yes | 2 of 8 | -0.45 | 6 of 30 |
| `trunk_caliber_um_1.0_1.5dfd` | layout | um | 135.1 ± 7.7 | 124 to 150.9 | 132 ± 4.5 | 113.1 to 158.7 | -0.41 | yes | 2 of 8 | -0.32 | 6 of 30 |
| `trunk_caliber_um_1.5_2.1dfd` | layout | um | 124.3 ± 7 | 111.5 to 135.9 | 114.5 ± 4.5 | 96.29 to 127.6 | -1.40 | yes | 3 of 8 | -1.03 | 11 of 30 |
| `void_median_dfd` | voids | DFD | 0.02789 ± 0.0025 | 0.02389 to 0.03383 | 0.02506 ± 0.0015 | 0.02119 to 0.03422 | -1.11 | yes | 5 of 8 | -0.46 | 8 of 30 |
| `void_p95_dfd` | voids | DFD | 0.07814 ± 0.0078 | 0.06714 to 0.0934 | 0.07287 ± 0.0043 | 0.06223 to 0.09978 | -0.68 | yes | 3 of 8 | -0.09 | 9 of 30 |
| `void_max_dfd` | voids | DFD | 0.164 ± 0.026 | 0.1186 to 0.2067 | 0.1589 ± 0.013 | 0.1224 to 0.2351 | -0.20 | yes | 1 of 8 | -0.45 | 2 of 30 |
| `void_heterogeneity` | voids | ratio | 2.801 ± 0.096 | 2.639 to 2.959 | 2.91 ± 0.023 | 2.828 to 3 | +1.14 | yes | 2 of 8 | +1.05 | 8 of 30 |
| `wide_turning_deg` | course | degrees | 11.75 ± 2.6 | 8.231 to 17.04 | 11.25 ± 0.42 | 8.861 to 12.44 | -0.19 | yes | 0 of 8 | -0.52 | 0 of 30 |
| `branch_tortuosity_median` | course | ratio | 1.017 ± 0.0041 | 1.011 to 1.026 | 1.017 ± 0.00082 | 1.014 to 1.021 | +0.22 | yes | 0 of 8 | +0.01 | 0 of 30 |
| `hairpin_share` | course | share of branches | 0.002626 ± 0.0027 | 0 to 0.009009 | 0.001966 ± 0.0009 | 0 to 0.006849 | -0.24 | yes | 0 of 8 | -0.60 | 0 of 30 |

### 3.7 The spread between eyes

With the engine that the package held before this one, the simulated eyes were more alike than
real eyes: every eye had the same thinnest vessel, the central retinal equivalents varied by
3 um between seeds where they vary by 17 and 22 um between real eyes, and a sheet of several
seeds showed one eye in variations. Every eye now has traits of its own
([model.md](model.md), section 4.1), and its spread is about that of real eyes. The standard
deviation between the 30 simulated eyes of section 3.4, as a fraction of that between the 15
real eyes, with the engine before this one in brackets:

| Quantity | sd simulated / sd real |
|---|---|
| Area ratio at junctions | 0.08 [0.09] |
| Asymmetry of junctions, parents 52 to 78 um; over 78 um | 0.21 [0.14]; 0.35 [0.28] |
| Arc over chord of wide vessels | 0.28 [0.13] |
| Angle at which side branches leave; by which they bend their trunk | 0.36 [0.32]; 0.48 [0.34] |
| Widest artery; widest vein | 0.42 [0.16]; 1.06 [0.42] |
| Angle between daughters | 0.63 [0.56] |
| Central retinal arteriolar and venular equivalents; their ratio | 0.73 [0.14]; 1.13 [0.13]; 0.94 [0.22] |
| Calibers of the arcade veins at four stations | 0.73 to 1.25 [0.29 to 0.82] |
| Number of trunks at the disc, by class | 0.70 to 1.65 [0.62 to 1.35] |
| Position of the arcade veins | 0.78 to 1.05 [0.80 to 1.07] |
| Spacing of arteries and veins | 0.94 [0.35] |
| Unbranched runs | 1.19 [0.60] |
| Labelled centreline density | 1.20 [0.55] |
| Artery-vein crossings | 1.51 [0.77] |
| Distance from the fovea to vessels over 60 um; over 40 um | 1.53 [1.23]; 1.69 [0.86] |

The median over the 42 quantities that are measured on the labels is 0.87 [0.61]; over the eight
eyes of the report it is 0.92 [0.57]. Between the 30 seeds the central retinal arteriolar
equivalent has a standard deviation of 12 um (real 17), the venular one of 25 um (22) and their
ratio of 0.042 (0.045), and the thinnest vessel of an eye is 7.2 to 9.9 um wide.

Two things remain wrong.

- **Junctions are still alike.** What is read at junctions (the area ratio, the asymmetry of
  the daughters, the angles of side branches and of daughters) varies a tenth to two thirds as
  much as between real eyes, and the straightness of wide vessels a quarter as much. The model
  has one caliber law and one rule for the angles of a fork in every eye.
- **The drawings now vary too much.** Over the 31 image statistics of the 30 drawings the median
  ratio is 0.95 [0.70], but the statistics that respond to how much of the tree a label shows
  vary more than between real eyes: vessel area 1.4 times as much, the calibers of the trunks
  1.2 to 1.6 times, centreline density 1.8 times, junctions per length 1.9 times, loops 2.3
  times, and the distance from the fovea to the nearest wide vessel 1.8 times. The cause is the
  caliber trait. It multiplies every lumen diameter of an eye by 0.89 to 1.15, and so moves a
  large population of twigs across the visibility threshold of the labeller: an eye of thin
  calibers is drawn sparse and one of wide calibers heavy. Eight eyes drawn in all 15 frames
  cover 8.0 to 15.0 % of the field, from 8.6 % in the mean of an eye with a trait of 0.90 to
  14.2 % for one with 1.15, where the 15 real masks cover 8.9 to 12.2 %; the labeller of the
  frame adds a standard deviation of 0.4 to 0.5 % to that. Grown without the two caliber
  traits, four eyes had a labelled centreline density of 10.5 to 11.0 DFD per DFD^2 where the
  same four trees with their traits have 8.8 to 11.8 ([model.md](model.md), section 6). The
  spread of the trait was set to the spread of trunk calibers between real eyes; what it does
  to the amount of vessel in a drawing was found afterwards, by the fourth panel (section 4.8)
  and by this evaluation.

### 3.8 What the last refinement did to the scorecards

The engine of this package is a refinement of the one that the package held before it;
section 4.7 says what was changed and why. Both were evaluated on the same seeds.

| | Engine before | Engine of this package |
|---|---|---|
| Anatomy, 8 seeds: quantities within one tolerance / one to two / beyond two | 34 / 11 / 4 | 32 / 14 / 3 |
| The same, 30 seeds | 36 / 9 / 4 | 32 / 13 / 4 |
| Image statistics with their mean inside the real range, 8 seeds | 30 of 31 | 31 of 31 |
| Statistics outside the real range per eye, 8 seeds (a real eye held out: 3.7) | 2.9 (1 to 4) | 6.6 (0 to 13) |
| The same, 30 seeds | 3.0 (0 to 6) | 4.3 (0 to 12) |
| Spread between 30 eyes over the real spread, median: network quantities; image statistics | 0.61; 0.70 | 0.87; 0.95 |

Closer to its target now (deviation of the mean of eight eyes in tolerances, before and now):
artery-vein crossings (+1.70, +0.51: 58.5 and 48.6 against 44.4), the distance from the fovea to
vessels over 40 um (+1.15, +0.50) and to the nearest labelled vessel (+0.60, +0.20), unbranched
runs (-2.13, -1.74), the asymmetry of junctions with parents of 52 to 78 um (-1.98, -1.73), the
superior arcade vein next to the disc (-1.04, -0.77) and the widest vein (-0.65, -0.39); and
void heterogeneity, the image statistic that was outside the real range (3.01, 2.91, against
2.80 ± 0.10).

Further from its target now: the number of veins wider than 31 and than 52 um at the disc
(+0.25, +1.58 and +0.46, +1.49) and of arteries (-0.40, +0.80 and +0.27, +0.92), the alternation
of arteries and veins round the disc (+0.33, +1.04), the distance from the fovea to vessels over
60 um (+1.37, +1.88; with 30 seeds +1.17, +2.53), labelled vessels across the raphe (+0.50,
+1.01), the tortuosity of thin vessels (+0.25, +1.10), the angle between daughters (-2.60,
-2.86) and the two angles of side branches (-1.35, -1.59 and -1.30, -1.57). The junction
exponents and the asymmetry at the largest junctions did not move.

By these diagnostics the refinement is not an improvement: fewer quantities lie within one
tolerance of their target, and a single eye now falls outside the range of real eyes on more
image statistics than a real eye does. What it bought is eyes that differ from each other
about as much as real eyes do, and 0.7 points of realism over its base in the fourth panel
(section 4.8). The two readings do not conflict. The scorecard counts what was built into it:
the faults that the refinement was aimed at, a bar of trunk across the disc, rails, and one eye
in variations, are not among its 49 quantities, while the new nerve head, which the judges
still fault first, costs it four counts of trunks at the disc.

## 4. The blind panels

Whether a simulated network looks like a retina was put to judges who did not know which
pictures were real. Four panels were run while the model was built. Sections 4.1 and 4.2 say
how and by whom, 4.3 and 4.4 give the result, and 4.5 onwards give each panel with its table.

### 4.1 Protocol

- **Tiles.** Two sets. "bw": black vessels on white, 8 expert masks of real eyes among the
  simulated ones. "av": arteries red, veins blue and green for what a label leaves unassigned, 5
  real artery/vein labels among the simulated ones. Panel 4 showed 9 and 6, which is all 15
  real eyes, each in one set. Each tile is a working image shown at twice its size. Tiles are
  named by random codes and the proportions of real and simulated are not disclosed.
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
  by the artery/vein labeller of section 2.4, and the judges are told that the real masks come
  from more than one labelling hand and that the simulated tiles imitate both.
- **In panel 4** every simulated eye is shown once: each family of simulated eyes has seeds of
  its own, and the judges are told that no two tiles show the same eye. Panel 3 had shown ten
  trees twice (section 4.7).
- **Seeds.** Panel 1 showed seeds on which the candidates had been developed (11, 202, 909,
  4242). Panels 2 and 3 showed seeds whose pictures nobody had looked at before (5, 808, 1234,
  2718, 31415; then 7, 4096, 65537, 271828, 161803), and so did panel 4 (for the engine of this
  package 1013, 2237, 4099, 6007 and 65539 in black and white, 31339, 161807 and 271829 with
  arteries and veins).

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
  real tiles simulated, and in panel 4 the forensic analyst called ten of the 15: every mask
  drawn in smooth strokes, and none of the five that are painted by hand.
- What they say about the pictures is not a measurement. The judges of panel 3 wrote that real
  vessels taper continuously between branch points; measured on the labels, they do not
  (section 4.7).
- A pass would have shown little: that a model fools these judges does not show that it fools a
  clinician. A fail is easier to read, because the judges say why, and each reason is a
  concrete, checkable property of the pictures (compare
  [vnv/contact_sheet.png](vnv/contact_sheet.png)).

The tiles and ratings of the four panels are not part of this repository; the tables below are
the record. Scores are comparable within a panel. Between panels they can be compared only
through a family shown in both: the engine of panel 1 was rated 6.61 and 6.92 there and 4.72 and
4.92 in panel 2, on other seeds and drawn differently; the best refinement of panel 2 was rated
4.50 and 5.00 there and 5.00 and 5.25 in panel 3, on other seeds and with the same path model;
the two best families of panel 3 were rated 5.89 and 6.17, and 5.83 and 5.58, there and 5.56 and
6.00, and 5.00 and 5.00, in panel 4, on other seeds, with their caliber anchors set again and
drawn by the refined observation model. The yardstick moves as well: the real masks were rated
8.71 and 9.10 in panel 3 and 7.28 and 8.36 in panel 4.

### 4.3 All panels at a glance

One row per panel; the subsections after the standing result give each panel in full.

| Panel | Tiles, real + simulated | Expert masks: realism bw / av; said "real" | Best simulated family: realism bw / av; said "real" | The engine of this package |
|---|---|---|---|---|
| 1 | 13 + 23 | 9.31 / 9.47; 39 of 39 | 6.61 / 6.92; 0 of 15 | its first ancestor is the best family |
| 2 | 13 + 20 | 8.31 / 8.93; 30 of 39 | 4.72 / 4.92; 0 of 15 | not yet built |
| 3 | 13 + 25 | 8.71 / 9.10; 39 of 39 | 5.89 / 6.17; 0 of 15 | the engine it was refined from: 5.83 / 5.58; 0 of 15 |
| 4 | 15 + 18 | 7.28 / 8.36; 31 of 45 | two families level: 5.77 / 5.67; 1 of 24, and 5.56 / 6.00; 0 of 15 | 5.77 / 5.67; 1 of 24 |

### 4.4 The standing result

- **No simulated eye passes for real.** In four panels, 86 simulated tiles received 258 ratings,
  and one of them said "real": in panel 4 the forensic analyst took one artery/vein tile of the
  engine of this package for real, while the other two judges called the same tile simulated.
  It is the first such verdict in four panels. It is one of 24 ratings of that engine, against
  31 of 45 for the real masks beside it, and it came from the judge who took ten of the 15 real
  masks for simulated (section 4.8).
- **The engine of this package is rated 5.7 out of 10** (5.77 bw, 5.67 av; 24 ratings) against
  7.7 for the real masks of the same panel (7.28 and 8.36; 45 ratings). On the scale given to
  the judges, 7 is "plausible at a glance with identifiable flaws" and 4 "clearly artificial but
  retina-like in layout". In that panel it scored 0.7 above the engine it was refined from
  (5.0) and level with the growth model of panel 2 drawn with the path model of panel 3 (5.7).
- **The judges separated real from simulated less well in panel 4 than in panel 3.** Of 99
  verdicts 84 were right, against 114 of 114. Of 45 ratings of real masks 14 said "simulated"
  (panel 3: none of 39): ten by the forensic analyst and four by the retina specialist. The
  morphologist separated all 33 tiles correctly. The gap in mean realism between the real masks
  and the packaged engine narrowed from 3.1 points to 2.0, and it narrowed because the real
  masks were rated lower (7.7 after 8.9), not because the simulated eyes were rated higher: the
  two best simulated families were rated 6.0 and 5.7 in panel 3 and 5.7 and 5.7 in panel 4.
- **Not established:** how much of that is the simulated eyes coming closer and how much is the
  panel. Panel 3 had helped its judges with trees shown twice, and panel 4 had not; the
  observation model changed between the two; it is one panel of three judges of one kind. And
  nothing is established about human graders.

**What a human grader would most likely still notice.** No human has graded these images, so
this is an expectation, drawn from the faults that the judges of panel 4 ranked highest and
that are plain to see in [vnv/contact_sheet.png](vnv/contact_sheet.png): first the optic disc,
where the trunks meet in one point as straight spokes, or leave one smooth bar, instead of
forming an irregular knot beside an empty cup with hair-fine twigs round it; then the macula, a
sunburst of forked twigs round a round free zone where real eyes show combs of short twigs
facing a horizontal band; a vessel that runs on from the upper into the lower system temporal
to the fovea; strokes of constant width between branch points; an artery and a vein drawn as
rails or on top of each other; and, on a sheet of several eyes, one that is plainly too sparse
or too heavy. A grader who works with fundus photographs daily may notice things that no judge
named.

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

### 4.7 Panel 3: the engine that this package held first

Five families made of two growth models and their variants and two path models. 38 tiles (23 bw,
15 av), 114 ratings. All simulated eyes were drawn through the observation model as it then
was, with one labeller pooled over the masks of each kind (the package still draws that way
with `observation.pooled_labeller_params(frame)`; section 6.3), artery/vein tiles in the
labeller's colours. Family B is the engine that was packaged after this panel and that the
engine of this package was refined from.

| Source | Growth model | Path model | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|---|
| Expert masks of real eyes | | | 8.71 | 9.10 | 39 of 39 |
| A | front limited by supply (panel 2) | rods | 5.89 | 6.17 | 0 of 15 |
| **B: packaged after this panel** | a watershed for each system, couples of trunks | rods | 5.83 | 5.58 | 0 of 15 |
| C | as B | strings (panel 2) | 5.11 | 5.08 | 0 of 15 |
| D: the best refinement of panel 2, unchanged | front limited by supply (panel 2) | strings (panel 2) | 5.00 | 5.25 | 0 of 15 |
| E | a variant with companion vessels at every caliber | rods | 3.89 | 4.17 | 0 of 15 |

Each family is 3 bw and 2 av tiles. The rod path model is worth 0.5 to 0.9 points on either
growth model (D to A, C to B). The growth model of family B is level with the one it was
derived from (5.7 against 6.0 pooled over both sets, 15 ratings each). It was taken because it
removes the empty corridor along the raphe, which judges still named on tiles of family A, and
is faster; its rule for couples added tracks of two vessels at a constant gap (item 2 below).
Family E put small vessels through the fovea and ran arteries and veins as rails at every
caliber.

**A flaw of this panel.** Families that share a growth model were shown on the same seeds, so
ten trees appear twice, once per path model: A with D, and B with C. All three judges found the
pairs. Since no two eyes share a tree, both members of a pair are simulated, and by the judges'
own account 20 of the 25 simulated verdicts rest largely on that, the five tiles of family B
among them. The judges state that their realism scores do not rest on it. Of their verdicts
without the pairs they say this: the retina specialist would still have called every one
simulated, with a confidence of about 0.85 to 0.9 instead of 0.95; the morphologist wrote that
a single tile of the best group shown alone would be hard to call. Panel 3 therefore
established the realism scores of family B, and did not establish how often its tiles would be
called real in a panel that shows every eye once. Panel 4 showed it that way: none of 15
ratings.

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

**What was measured before anything was changed.** Each item was first measured on the real
labels, by the code that then measured drawings of the model (nine artery/vein labels at the
resolution of the photographs; the measurements were made while the model was built and are not
part of the package). Two of the judges' statements did not hold as they were made:

- *Real vessels do not taper between branch points* (item 3). Along labelled branches wider
  than 40 um the width changes by 0.2 % per mm in the median, for arteries and for veins
  (quartiles -5 % and +4 %). At a branch point it steps down, and the step is complete within
  about 0.1 mm, in the labels as in the drawings. What the drawings lack is a slow irregularity
  of the width within a branch: 1.8 to 2.0 % in the labels against 0.8 %. The caliber law was
  therefore left as it is.
- *Rails exist in real eyes* (item 2). A stretch of 0.5 mm along which an artery and a vein keep
  their distance within 16 um occurs in the real labels too (0.6 mm per eye, the longest
  0.85 mm). What the model did wrong is that every close couple was such a stretch over its
  whole length: a real couple changes its distance by a quarter of itself over a run of 0.7 mm,
  and its walls touch along 8.5 % of its length, against 2.7 % in the model.

**What was changed.** In the growth model: the nerve head has a cup, the central vessels
surface on its nasal side, every eye has a plan of its own for the vessels on the disc, and the
nerve head has a demand of its own (item 1); a template lets vessels leave the disc radially on
its nasal side (item 4) and converge on the fovea, and the core of the macula matures
irregularly (item 5); the demand of the retina falls towards the edge of the imaged region and
nasal of the disc (item 7); couples of trunks are favoured only close to the disc (item 2); and
an eye has traits of its own: the caliber of its vessels, the ratio of its veins to its
arteries, the size and outline of its avascular zone, the demand of its macula (item 6). In the
path model: the gap between the two vessels of a couple varies along their course (item 2),
forks of comparable daughters are opened (item 8), and on the nerve head every trunk is a
course of its own from where its central vessel surfaces (item 1). In the observation model: a
labeller of its own for every photograph, vessels that are lost in the cup of the nerve head
and let go before the rim of the field, crossing patches in the shape of the overlap, and a
sideways wander of wide strokes (items 1, 7 and 9; section 2). In the panel: every simulated
eye is shown once. [model.md](model.md) describes the rules; section 3.8 says what they did to
the scorecards.

### 4.8 Panel 4: the engine of this package

Three families, every simulated eye shown once: the engine of this package on eight seeds, and
on five seeds each the two best families of panel 3. 33 tiles (20 bw, 13 av), among them all 15
real eyes, and 99 ratings. All simulated eyes were drawn through the observation model as
packaged (section 6.3 has the one difference, the image scale). Before the panel, the twig
anchor of the caliber law and the spread of couples were set again for each family, on drawings
of four other eyes through that observation model ([model.md](model.md), sections 5.2 and
5.6).

| Source | Growth model | Path model | Tiles, bw + av | Mean realism, bw | Mean realism, av | Ratings that said "real" |
|---|---|---|---|---|---|---|
| Expert masks of real eyes | | | 9 + 6 | 7.28 | 8.36 | 31 of 45 |
| **The engine of this package** | as packaged | as packaged | 5 + 3 | 5.77 | 5.67 | 1 of 24 |
| A of panel 3 | front limited by supply (panel 2) | rods of panel 3 | 3 + 2 | 5.56 | 6.00 | 0 of 15 |
| B of panel 3: the engine packaged before this one | a watershed for each system, couples of trunks | rods of panel 3 | 3 + 2 | 5.00 | 5.00 | 0 of 15 |

Mean realism by judge, bw / av, with the number of tiles that the judge called real:

| Source | Retina specialist | Vascular morphologist | Forensic analyst |
|---|---|---|---|
| Expert masks of real eyes | 7.83 / 8.92; 11 of 15 | 8.00 / 8.67; 15 of 15 | 6.00 / 7.50; 5 of 15 |
| The engine of this package | 5.60 / 5.83; 0 of 8 | 5.90 / 5.00; 0 of 8 | 5.80 / 6.17; 1 of 8 |
| A of panel 3 | 6.00 / 6.50; 0 of 5 | 5.17 / 6.25; 0 of 5 | 5.50 / 5.25; 0 of 5 |
| B of panel 3 | 5.50 / 5.00; 0 of 5 | 5.17 / 5.25; 0 of 5 | 4.33 / 4.75; 0 of 5 |

**What the scores say.** Pooled over both sets, the engine of this package is rated 5.73,
family A 5.74 and family B 5.00. The refinement lifted its base by 0.7 points: in the
black-and-white scores of all three judges and in the artery/vein scores of two. It did not
pass the growth model of panel 2, which again scored at the top with nothing changed since
panel 2 but its path model and its twig anchor. Two judges put the engine of this package first
of the simulated families (the morphologist in black and white, the forensic analyst in both
sets); the retina specialist put family A first. Family B lost most to the refined observation
model: its trunks cross the cup, where the labeller now loses them, and are drawn as stubs with
round ends on either side of a blank gap. The engine of this package was taken because it is
level with the best family of the panel, is the only one with a tile that a judge took for
real, differs from eye to eye about as much as real eyes do (section 3.7) and came closer to
the real labels in what was measured while it was built: the vessels that cross the rim of the
disc, the direction of the nasal vessels and the fall of vessel density towards the edge of the
field ([model.md](model.md), section 4).

**The verdicts.** The forensic analyst called the artery/vein tile of seed 31339 real, with a
realism of 8.5 ("veins thicker than arteries, natural confluences, several tributaries fanning
into one macular venule, and the artery-vein pair overlapping near the disc"). The other two
judges called the same tile simulated and rated it 5.5. It is the first verdict "real" for a
simulated tile in four panels, and it has to be read beside that judge's other verdicts: the
forensic analyst called real the five real tiles whose masks are painted by hand and no other
real tile, took all ten real masks drawn in smooth strokes for simulated, and ranked a group of
eight real tiles as the best simulated program. The simulated tile it took for real was drawn
in the frame and hand of the hand-painted mask 12_h. Its strongest cue, by its own account, was
the stroke: "constant-width polyline strokes" against a hand with "continuously varying
calibre, webbed junctions, tapering twig ends". In this panel that cue separated the two
labelling hands of the real masks, not the real masks from the simulations. The retina
specialist took
four real tiles for simulated and wrote of two simulated tiles that they could be real; they
are one tile of family A and one of family B, rated 7.5 and 8, and none of the engine of this
package, whose tiles that judge rated 5 to 6.5. The morphologist separated all 33 tiles
correctly. Of 99 verdicts 84 were right.

**What the judges found right** in the engine of this package: the arcades, the alternation of
arteries and veins and the marks at their crossings, veins wider than arteries, the raggedness
of the edges and the dashes of thin twigs. The forensic analyst measured vessel density, the
spectrum of widths and the topology of the skeleton on every tile and could not separate real
from simulated by them.

**What gave it away**, most damaging first:

1. **The optic disc.** All trunks meet in one point as straight spokes, a star of 14 to 20
   rays, or leave one smooth bar. Real tiles show a hollow cup beside an irregular, vertically
   elongated knot of overlapping trunks with slits and holes, and hair-fine dotted twigs round
   the disc. The simulated tiles have neither.
2. **A link across the raphe**, new with this engine. Temporal to the fovea a vessel runs on
   from the superior into the inferior system, thinnest mid-way, as if the tip of an arteriole
   were continuous with the tip of a venule, with thin closed meshes and lens-shaped double
   paths beside it; in colour the path changes from red to blue. The morphologist found it on
   all five black-and-white tiles; the retina specialist describes a medium vessel that joins
   the upper and the lower arcade round the temporal side of the macula. In real eyes the tips
   of superior and inferior twigs interdigitate and do not join.
3. **The macula.** A sunburst of forked twigs, brooms and long ruler-straight twigs round a
   round free zone. Every real tile shows horizontal macular arterioles crossed at right angles
   by venules, combs of short parallel unbranched twigs that face a horizontally elongated free
   band, and a fan of dashed twigs between disc and macula.
4. **Strokes.** Constant width between branch points in a few classes of caliber, edges that are
   noisy pixel by pixel, clean junctions without webbing, round ends, long unbranched stretches,
   trunks that kink at junctions, and jumps from thick to hair-thin. Real labels have a caliber
   that varies continuously, webbed junctions, tapering ends, hooks and small spurs. Part of
   this is the vessel model's and part the observation model's (section 2.6).
5. **Eyes too sparse**, new with this engine. Two of its eight eyes (seeds 1013 and 161807) are
   the sparsest tiles of the panel, with a vessel area of about 8 % of the field against 10 to
   12 % and a very large empty macula: the traits of the individual eye overshoot at the low
   end (section 3.7).
6. **Couples** drawn as rails, or exactly on top of each other for 300 pixels.
7. **Crossings without a mark.** Artery/vein tiles drawn in the frames of the labels 01 to 04
   carry no green at crossings, as those four real labels do not. The judges read the absence
   as a sign of a simulation, on the real label 01_h too, which the retina specialist called
   simulated partly on that ground.

Nothing has been changed in the package in response to panel 4. The engine in the package is
the one that was judged, and this list is the list of its open problems.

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

The corrected scorecard is not sufficient either. The faults that the judges of panels 3 and 4
ranked highest (a trunk across the disc, then a star of trunks that meet in one point; rails; a
link across the raphe; a macula of forked twigs) are counted by none of its 49 quantities. And
the refinement between those two panels, which the judges rated 0.7 points above its base,
shows in the scorecard as no improvement (section 3.8).

**A third case, and this one is in the package.** The engine that the package held first made
eyes that were too alike. The remedy was to give every eye a caliber of its own, with the
spread that trunk calibers have between real eyes, and the scorecard confirms that trunk
calibers now vary as they should (section 3.7). What the same factor does to the twigs at a
labeller's visibility threshold had not been looked at: the amount of vessel in a drawing now
varies 1.4 times as much as between real masks, and two of the eight eyes of this engine in
panel 4 were the sparsest tiles of the panel. A number can be right, in its mean and in its
spread, for the quantity it was set on and wrong for one that nobody measured.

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
- **Seeds.** Use seeds that nobody has looked at, and say so in the record. The defaults of
  `--seeds` and `--av-seeds` are the seeds of panel 2: give your own.
- **Every eye once.** Show every simulated eye in one tile only. The tool refuses a network in
  both sets, but it grows every specification on the same seeds: when two specifications share
  their growth parameters and differ only in the geometry, give them different seeds (grow and
  save the networks yourself and pass them with `--networks`), or the same tree appears twice,
  which is the flaw of panel 3.
- **All real eyes.** `--real-bw 9 --real-av 6` shows all 15 real eyes, as panel 4 did.
- **Say what the judges of panels 3 and 4 were told**: that the real masks come from more than
  one labelling hand, that the simulated tiles imitate both and, when every eye is shown once,
  that no two tiles show the same eye. The instruction files that the tool writes say the
  first two only about the green of the artery/vein labels, and do not say the third.
- **Size.** A family of 3 + 2 tiles and three graders gives 15 ratings: enough to see a gap of
  three points, not to rank families half a point apart.
- **Sparse and heavy eyes.** Some eyes of the default model are drawn with clearly less or more
  vessel than any real mask (section 3.7). A grader will see that; it belongs in the record of
  what was shown, not in a choice of seeds.
- **Keep** the tiles, the key, the ratings and the instructions together afterwards. The four
  panels reported here were not kept in the repository.

The tiles of panel 4 were drawn by the observation model as it is packaged, at an image scale of
5.3 um per pixel and with parameters that the package has since rounded to pixels. Given that
scale and those values, the packaged code draws the same pictures pixel for pixel (225 drawings
compared), and the packaged engine grows the eyes of that panel (compared for three of its
eight seeds). As shipped, at 5.2 um per pixel, the package draws every length 1.9 % longer in
pixels and another realisation of the labeller's noise: 98 % of its vessel pixels then lie
within two working pixels of the panel's picture enlarged by that factor. The tiles of panel 3
were drawn by the observation model before its last refinement, which the package draws with
`observation.pooled_labeller_params(frame)`, and those of panel 2 by an earlier version still
(section 4.6 says what was added after it); the engines of panels 1 to 3 are not in the
package. No panel can be reproduced to the pixel with the package as shipped.

### 6.4 The reference measurements

With the HRF data cached (any command that shows real masks fetches it):

    from vivarium_eye_vessels.vnv import anatomy, structure

    structure.derive_reference()      # the 31 statistics and layout maps of the 15 eyes; 21 s
    anatomy.measure_hrf_labels()      # the label measurements behind the anatomy targets; about 3 minutes

Both reproduce the packaged files exactly; `structure.write_reference` and
`anatomy.write_hrf_reference` store them. The 17 tests (of 472) that need the data are skipped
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
