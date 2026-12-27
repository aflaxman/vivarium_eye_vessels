"""Observation model: how a camera and an expert labeller turn vessels into a vessel mask.

A simulated network is a set of centrelines with true lumen calibers, every twig
continuous. A real HRF vessel mask is what an expert *drew* on a 3504 x 2336 photograph,
reduced by 4 with a majority vote to the 876 x 584 working image that statistics and
figures use. Comparing the two directly compares a vessel tree with a drawing of one.
This module makes the same kind of drawing from a node table, so that what remains
different is the network::

    from vivarium_eye_vessels.vnv import observation

    images = observation.render(nodes, frame="07_h", seed=0)
    images["all"], images["artery"], images["vein"], images["fov"]   # 584 x 876 booleans
    images["label_artery"], images["label_vein"], images["unassigned"]   # as an expert label
    observation.label_display(images)   # that label as a picture: red, blue and green
    observation.frames()            # the 15 photographs whose frame can be borrowed
    observation.frame_info("07_h")  # its landmarks and the hand of its labellers
    observation.real_mask("07_h")   # the expert mask of that photograph, same reduction

What :func:`render` does:

1. **Frame.** The node table (mm; fovea at the origin, optic disc at positive x, +y
   superior) is placed in the frame of one real photograph: its fovea where that image's
   fovea is, never the frame centre; mirrored when that eye's disc is on the left (7 of
   the 15); under that image's field of view. The landmarks of the 15 photographs are
   packaged (``data/hrf_frames.json``), so nothing is downloaded: the field of view is
   the analytic form of the dataset's own mask, a circle cut by the frame with its
   orientation tab (:func:`native_fov`), the same on every machine.
2. **Labeller.** The network is drawn at the native resolution of the photograph the way
   the expert of that photograph drew (``PARAMS``, and the hand of each labeller in
   :func:`frame_info`): which stretches of a vessel are seen, how wide the stroke is,
   where it lies and how ragged its edge is.
3. **Artery/vein labeller.** Every stretch that is drawn gets the colour that the experts
   of the artery/vein labels would have given it: artery, vein, or the third colour of
   those labels, unassigned (below).
4. **Reduction.** The native drawing gets exactly the reduction of the real masks
   (:func:`reduce`): a working pixel is vessel when more than half of its 4 x 4 block is.

**Scale.** One native pixel of an HRF photograph is ``UM_PER_NATIVE_PX`` = 5.2 um on the
retina (20.8 um per working pixel), uncertain by 5 %. Three derivations agree on
5.1-5.3 um: the camera's 60 degree field across the 3260 px circle (5.3 um at 0.288 mm
per degree); the disc-fovea distance of the 15 eyes, 912 px, against 4.76 mm in the
population (5.2 um); the disc diameters, 344 x 375 px, against 1.77 x 1.88 mm (5.1 um). A
45 degree field is excluded: it would put the mean disc-fovea distance at 3.7 mm. The
frame is then 18.2 x 12.1 mm and the field circle 17.0 mm across. Every parameter of the
labeller was measured in pixels of the photographs and is kept in pixels; physical
values follow through this one constant, here and in :func:`physical_params`. Lengths
that anatomy fixes are better expressed in disc-fovea distances, which do not carry the
uncertainty of the scale.

**Fifteen labellers.** The masks were not drawn alike, and a network is drawn as the
labeller of its frame drew. Ten masks are drawn in smooth strokes (01-10) and five are
painted by hand, with ragged edges (11-15). Every labeller stopped following a twig at a
caliber of their own (3.74-5.15 px at the free ends of the twigs of the 15 masks), six
used a wider brush for twigs and one had no fine brush; every artery/vein label hands
its trunks over to their colour at its own distance from the disc, and four use no
green at crossings. One network therefore looks different from frame to frame, as real
eyes do from mask to mask. Eight eyes of the default model, as it was before its template
round the fovea leaned (docs/model.md, 4.2; seeds 123456, 11, 202, 909, 4242, 15, 103 and
8675309), were each drawn in the 15 frames, with the labeller seed 100
plus the number of the frame from 0. At working resolution the vessel area of one of
them has a standard deviation of 0.4-0.5 % of the field of view over the frames (the
default eye covered 9.3-10.8 %), and a drawing falls into 37-491 pieces per megapixel of
field, with 1-42 isolated pixels; the 15 real masks cover 8.9-12.2 % (1.0 %) and fall
into 32-562 pieces, with 0-43 isolated pixels. Eyes differ by more than frames do:
every eye has calibers of its own, and the eight eyes covered 8.3-14.5 % of the field in
their 120 drawings.
A statistic of a model is to be taken over several frames.
:func:`pooled_labeller_params` draws a frame with the labeller pooled over the masks of
its kind instead.

**Two kinds of artery and vein images.** "artery" and "vein" hold every vessel that is
drawn by its *true* kind, a pixel where the two overlap in both: they are what anatomy
and statistics of the network read. "label_artery" and "label_vein" are the picture an
expert of the artery/vein labels would have painted, in the convention of
:func:`real_artery_vein`: what the expert left unassigned is in both, and "unassigned"
is that intersection, the pixels a picture shows green. A picture that is to be set
beside a real artery/vein label is made from the label images (:func:`label_display`).

**The third colour.** The artery/vein labels of the HRF eyes (Hemelings et al. 2019)
are painted in red, blue and green. At the resolution of the photographs, green is
1.1-5.6 % of the vessel pixels in the labels 01-04 and 5.2-11.1 % in 05-15: the trunk
on the optic disc (1.0-4.8 %), patches where an artery and a vein cross (0.9-3.1 %, in
the labels 05-15 only), stretches where the two lie on each other and thin twigs that
leave such a patch (0.15-3.5 %), and whole twigs (0-1.8 %). The labeller modelled here
follows four rules, each measured on those labels (``PARAMS``):

- a trunk is unassigned on the disc, out to a hand-over distance that differs from
  vessel to vessel and from labeller to labeller;
- where an artery and a vein lie on each other the patch is unassigned, in the frames
  of the labels that use green there (05-15): the overlap of the two strokes and a
  stretch beyond it along both vessels, longer along the thinner one and cut straight
  across each. In the frames of 01-04, and wherever only the edges of two strokes
  overlap, one vessel is painted over the other;
- a thin vessel cannot be typed by its own look and takes the label of the place where
  it leaves its parent: a twig that leaves the unassigned trunk, or a crossing patch,
  stays unassigned over its whole length, and its twigs with it;
- a share of the detached pieces, and of the thin side twigs of assigned vessels, is
  left unassigned.

Unassigned wins where an unassigned stroke lies on an assigned one, and the three colours
share out exactly the pixels of the drawing.

**What the model knows of places.** It never adds or bends a vessel; the stroke of a
wide vessel wanders about the vessel by a pixel or two, as real strokes do
(``WANDER_PX``). Whether and how wide a stretch is drawn depends on its caliber, on
local random noise and on two places that the camera and the experts knew. Nothing
else in the drawing knows where in the eye a vessel lies.

- *The nerve head.* The central vessels come up through the cup of the optic disc, and
  what descends to them over its wall is hidden from the camera. A share of the vessel
  courses, which differs from eye to eye, is therefore not drawn closer to the place
  where the central vessels emerge than a distance of its own (``cup_depth``): trunks
  end bluntly on the disc and the trees may fall apart there, as they do in real
  masks. That place is taken to be the roots of the trees; the radius of the cup is
  read from ``nodes.attrs["anat"]["cup_radius"]`` (mm), else drawn per eye
  (``CUP_RADIUS_DISC_RADII``). The artery/vein labeller leaves the trunk on the disc
  unassigned, as its experts did; it reads the disc from ``attrs["anat"]["disc"]`` and
  ``["disc_radius"]`` (mm), else takes the mean position of the roots and the mean
  radius of the 15 real discs (``DISC_RADIUS_PX``).
- *The rim of the field.* Towards the round stop of the camera a photograph is dark,
  and the experts let most vessels go a little before it (``rim_stop_thin`` and the
  parameters after it). The visibility threshold itself is the same over the field.

The same node table, frame and seed always give the same picture, and the drawing does
not depend on whether its label is asked for. With a visibility threshold of zero
(``d50_px``) every vessel is drawn, at the nerve head and at the rim too, and no stroke
wanders: the parameters with which a tracing of a real label is drawn again.

**What a network must provide.** True lumen calibers, and twigs continued well below the
visibility threshold of the keenest labeller, 3.74 px in the frames of 01_h and 06_h: to
3.2 px (17 um) or thinner. A labeller stops following a twig where its caliber falls
below the threshold; a tree that is itself cut near that caliber ends blunt, and no
drawing can restore its last stretch. Its roots where the central artery and vein
emerge on the disc: the rule of the cup acts around every root. A network must not
break, hide or dot its vessels to look like a mask: the dashes of thin vessels in
working masks are made by the majority vote acting on strokes 3-4.5 px wide. At native
resolution a real label is a few pieces (2-14 of 19 px or more per eye, besides specks of
fewer pixels, up to 26 in a hand-painted mask), of which the largest holds 92 % of the
label in the mean, and half of it in two eyes whose upper and lower trees do not meet on
the disc.

**Known limits.** What this list says of drawings of networks of the growth engine was
measured on three eyes (seeds 4099, 6007 and 271829) of an earlier state of the engine, with
``eye_caliber_sd`` 0.07 and before its template round the fovea leaned (docs/model.md, 4.2).
The package grows other eyes of these seeds now, and the measurements were not repeated on
them.

- Labels 11-15 are hand-painted. The model reproduces their raggedness at the scales
  that survive the reduction (a wobble over 4 px and a slower one over 6 px), but real
  ragged labels are also jagged pixel by pixel and carry single-pixel specks: the
  second difference of the stroke width at lags of 3-5 px is 30-40 % lower in the
  model's drawings. This is not visible at working resolution.
- Real strokes come in whole brush sizes at every width. The model has the finest brush,
  the usual thin brush of each hand and a continuum above.
- The visibility threshold of a frame is the caliber at which the twigs of its own mask
  end. A drawn twig ends where the drifting threshold first exceeds its caliber, which
  is above the median of the threshold (drawn ends read 4.60 px for a threshold of
  4.34 px), so a drawing follows its twigs a little less far than the mask whose frame
  it borrows. The labellers account for 0.4 of the spread of the vessel area between
  the real masks; the rest is the eye's. Drawings in the frames of the masks with most
  thin labels are less broken up than those masks (01_h, 09_h and 10_h: 380, 310 and
  320 pieces per megapixel against 562, 433 and 516), and in the frame of 05_h more
  (220 against 104).
- The calibers behind ``d_true_px`` and ``d50_px`` rest on labels 8.5-14.5 px wide being
  as wide as the blood column. If experts draw those 10 % wide, both are 10 % high.
- The rule of the cup hides vessels; it cannot move the knot of the trunks or empty
  the cup. In the 15 eyes the central vessels emerge 0.39 disc radii (standard
  deviation 0.11) nasal of the disc centre, on the nasal edge of the cup, and 0.235
  (0.13) of the area within half a disc radius of the disc centre is label. Drawings
  of networks of the growth engine hold 0.37 (0.05) there, and 0.43 without the rule;
  they show 2.3 blunt ends of trunks on the disc (2.1) against 4.3 (3.1) in the real
  masks and 0.2 without the rule, and their largest piece holds 0.98 of the label
  (0.09; 0.51 at least) against 0.92 (0.16; 0.50 at least). The real masks also hold
  4.5 thin twigs per eye that end on the disc, the drawings 2.0: a network has no such
  vessels.
- The artery/vein labeller never mistypes a vessel. Measured like the real labels
  05-15, at the resolution of the photographs, its labels of networks of the growth
  engine are green in 6.0 % of their vessel pixels (5.0-7.3 %) against 7.3 %
  (5.2-11.1 %; at working resolution 6.1 % (4.4-8.1 %) of more drawings against 7.2 %
  (5.2-11.0 %)): more on the disc (4.0 % against
  3.3 %), less at crossings (1.9 % against 3.3 %), and few of the long thin green twigs
  of real labels. 1.5-2 disc radii from the disc centre, 3 % of the thin vessels are
  green and connected to the green of the disc against 17 %, and further out none
  against 5 %: a twig is unassigned over its length only where the network has it
  leave the trunk on the disc or a crossing. Trunks are handed over to their colour
  1.06 disc radii from the disc centre in the median of a label (0.94 in the real
  ones), at distances whose logarithms have a standard deviation of 0.29 within a
  label (0.32). The hand-over is counted from the disc centre, so an eye whose central
  vessels emerge further from it than the label of the frame hands over has no
  unassigned trunk: in the frame of 04_h, which hands over nearest the centre, a
  network whose roots lie half a disc radius nasal of the centre is drawn with 0.04 %
  of green, where the real label holds 2.1 %. The tracing gives few detached pieces (2
  per eye where real labels hold 5), so the rule for detached pieces has little to act
  on, and the green of real detached pieces is counted with the undetermined twigs
  (``undetermined_twig``).
- Crossing patches are all painted by one rule. They have the shape of the real ones in
  the median (1.69 times as long as wide against 1.73; 3.25, 1.97 and 1.61 against
  3.06, 1.99 and 1.49 at crossings under 40, at 40-65 and over 65 degrees; 0.88 times
  as long at the edges of the wider vessel as on its axis against 0.89), but vary less
  (quartiles of the elongation 1.55 and 1.91 against 1.43 and 2.18) and lie closer to
  the thinner vessel (11 degrees between it and the long axis against 19).
- The wander of wide strokes was measured on labels 10-22 px wide and is faded out
  below; hand-painted frames get none. Between chords of 0.12 mm, vessels wider than
  10 px turn by 4.1-6.1 degrees in real masks, by 3.6-3.8 in drawings of test networks
  and by 2.8-3.1 without the wander: the stroke accounts for half of the difference,
  the rest is in the vessels that were drawn.
- Where the frame cuts the field straight, thin labels thin out a little over the last
  40 px (0.92, 0.61 and 0.77 of their density further in, in bands of 0-10, 10-20 and
  20-40 px), which is not modelled.
- The eye is neither rotated to the photograph's disc-fovea angle nor scaled to its
  disc-fovea distance, so the simulated disc does not sit on the photograph's own. The
  retina is drawn flat at one scale; the change of scale towards the edge of a 60 degree
  field was not measured.
- ``pickup_ratio`` is the least well founded parameter (see ``PARAMS``).
"""

from __future__ import annotations

import json
import zlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage, signal, spatial

from vivarium_eye_vessels.retina import ARTERY, VEIN
from vivarium_eye_vessels.vnv import reference_data

DATA_DIRECTORY = Path(__file__).resolve().parent / "data"

NATIVE_SHAPE = (2336, 3504)  # rows, columns of an HRF photograph
REDUCTION = 4  # native pixels per working pixel, along each axis
WORKING_SHAPE = (NATIVE_SHAPE[0] // REDUCTION, NATIVE_SHAPE[1] // REDUCTION)

UM_PER_NATIVE_PX = 5.2  # the one image scale (see the module docstring)
SCALE_RELATIVE_UNCERTAINTY = 0.05
MM_PER_NATIVE_PX = UM_PER_NATIVE_PX / 1000.0
UM_PER_WORKING_PX = UM_PER_NATIVE_PX * REDUCTION
MM_PER_WORKING_PX = MM_PER_NATIVE_PX * REDUCTION

Parameter = float | bool | Sequence[float] | None

# The labeller. Every value was measured on the 15 HRF expert masks, artery/vein labels
# and photographs at native resolution, in pixels. um and mm in the comments are at
# UM_PER_NATIVE_PX. Where a labeller's hand differs from mask to mask the value is that of
# the frame (frame_info) unless the parameter is given: see w_usual_px, w_min_px, d50_px,
# edge_jitter_px, edge_slow_px, wander_px, handover and crossings_green.
PARAMS: dict[str, Parameter] = {
    # --- how wide a vessel is drawn -------------------------------------------------
    # Caliber (6.23 px, 32 um) above which a vessel is drawn at its true width. Below it
    # the stroke is d^2 / d_true_px wide: experts under-draw thin vessels (a vessel of
    # 4.3 px gets a 3 px stroke). Evidence: on the photographs the green absorbance
    # integrated across a vessel is conserved by blur and grows as the square of the
    # diameter (fitted exponent on resolved labels 1.5-2.1, median 2.0). Calibrated per
    # eye on labels 8.5-14.5 px wide, it gives the true caliber of the vessels under
    # strokes of each width: WIDTH_EVIDENCE_PX, which this law follows within 0.2 px.
    "d_true_px": 6.23,
    # The brush thin twigs are usually drawn with (21.8 um), kept to the twig's end.
    # Evidence: the free ends of labelled twigs are 4.24 px wide (median of 15 eyes;
    # 4.06-4.34 in nine of the masks 01-10) over their last 15 px and the same 15-30 px
    # further back, although the caliber there has faded to 4.6 px, which the width law
    # alone would draw 3.4 px wide. 12.8 % of all label length is 4.0-4.5 px wide.
    # Six labellers used a wider brush, their own "usual_px" (4.57-5.72 px; frame_info):
    # in their frames that is the brush, unless this parameter is given. The test for
    # the finest brush below goes by this value in every frame.
    "w_usual_px": 4.2,
    # The finest brush (15.6 um), used for twigs that are thin throughout. Evidence:
    # 0.7 % of the label length is under 3 px wide, 3.9 % under 3.5 px and 7.3 % under
    # 4.0 px (means of masks 01-10); 14 % of the free ends are under 3.5 px wide.
    # One labeller had no brush this fine: in the frame of 05_h the finest brush is that
    # hand's own ("finest_px" in frame_info), unless this parameter is given.
    "w_min_px": 3.0,
    # "Thin throughout": the stroke would already be finer than usual this far upstream
    # on the same course (0.39 mm). Read off the real labels, not fitted. "Finer than
    # usual" is a stroke under the mean of w_min_px and w_usual_px by the width law,
    # which holds a vessel of 4.73 px for the pooled labeller; for the labeller of a
    # frame that caliber moves with the visibility threshold (see d50_px).
    "brush_lag_px": 75.0,
    # --- which stretches of a vessel are seen ---------------------------------------
    # Caliber (4.34 px, 22.6 um) below which an expert stops following a vessel: the
    # median over places of a threshold that drifts. Evidence: the true caliber over
    # the last 30 px of the free ends of labelled twigs is 4.60 px (median of the 15
    # per-eye medians; mean 4.47, range 3.74-5.15; 49-229 ends per eye). A twig ends at
    # the first place where the drifting threshold exceeds its caliber, so ends sit
    # above the median threshold: with 4.34 px the model's own ends read 4.60 px. Beyond
    # a real end the integrated absorbance is 11 % of the value inside (1-2 % beside the
    # vessel): labels end where the vessel stops being detectable. Three standard
    # deviations of the background texture over 30 px correspond to 4.2 px.
    # This is the labeller pooled over the masks 01-10 (the mean of their per-eye
    # medians is 4.33 px); pooled over the hand-painted masks the threshold is
    # HAND_PAINTED_D50_GAIN times it. A frame is drawn with the threshold of its own
    # labeller, the per-eye median of its mask ("d50_px" in frame_info), unless this
    # parameter is given. Evidence that the medians differ by the labeller: the mask
    # itself shows it, the logarithm of the threshold correlating with that of the
    # length of thin label at -0.79 over the 15 masks (-0.74 over 01-10) and with the
    # number of free ends at -0.74. The caliber under which a twig gets the finest
    # brush moves with the threshold, in the ratio of the labeller's to the pooled one.
    # Evidence: on the photographs a stroke of 3 px holds a vessel of 1.00 times the
    # caliber at which the twigs of the same mask end (standard deviation 0.04 over
    # the masks 01-10; correlation 0.89). With every labeller's own threshold but one
    # pooled criterion for the brush, test networks in the frames of 01_h and 06_h
    # broke into 815 pieces per megapixel of field at working resolution (the masks:
    # 562 and 347) with 87-90 isolated pixels (43 and 12).
    "d50_px": 4.34,
    # Spread of that threshold from place to place, as the standard deviation of its
    # logarithm (5-95 %: 3.9-4.9 px). Not resolved by the data: within an eye the spread
    # of the end calibers (quartiles 3.9 and 5.1 px) is what measurement noise alone
    # gives, and between eyes the medians vary by 9 %. 0.07 is a judgement inside that.
    "vis_sigma": 0.07,
    # Distance over which the threshold persists (0.49 mm): it is a smooth random field
    # over the image whose correlation falls to 1/e at this distance, so stretches of a
    # vessel are seen or missed in runs and neighbours share their fate. Evidence: the
    # 105 detached pieces of the 15 real labels are 126 px long in the median (quartiles
    # 74 and 230 px).
    "vis_corr_px": 94.0,
    # A vessel that was lost is picked up again only where it is this much above the
    # threshold. The least well founded number here: detached pieces of real labels are
    # somewhat wider than the thinnest attached twigs, and with 1.15 the native drawings
    # of test networks hold 2-10 detached pieces where real labels hold 1-13 (median
    # 8); without the rule they held 46-53.
    "pickup_ratio": 1.15,
    # Longest gap after which a vessel is still picked up again (0.49 mm); further on
    # nothing downstream is drawn. Evidence: the gap between a detached piece and the
    # rest of a real label is 15 px in the median, 68 px at the 90th percentile and
    # 83 px at the 95th.
    "gap_max_px": 94.0,
    # Shortest piece that is drawn, as its visible length (0.15 mm): a shorter one that
    # ends by fading out is left away. Evidence: of the 105 detached pieces of the real
    # labels two are 16 and 17 px long and the next 28 px (2nd, 5th and 10th percentile:
    # 28, 31 and 43 px). Check, not used to set the value: on test networks the terminal
    # branches whose skeleton is 12-40 px long are 13.6 % of all at native resolution
    # (22.4 % with a shortest piece of 19 px counted from the centreline; real smooth
    # masks 12 %).
    "min_dash_px": 28.0,
    # Whether the visible length of a side twig counts from the edge of its parent's
    # stroke: the first part of a twig lies inside that stroke and is no piece of its
    # own. False counts from the parent's centreline.
    "dash_from_edge": True,
    # --- how ragged the edge of the stroke is ---------------------------------------
    # Standard deviation of the displacement of each edge of the stroke, left and right
    # independently. None takes it from the wobble of the frame's own expert mask
    # (edge_jitter_px): 0-0.19 px for the smooth strokes of masks 01-10 and 0.50-0.79 px
    # for the hand-painted masks 11-15.
    "edge_jitter_px": None,
    # Length along the vessel over which an edge wobbles.
    "edge_corr_px": 4.0,
    # Standard deviation of a second, slower displacement of each edge. None takes
    # SLOW_WOBBLE_RATIO times the frame's own edge_jitter_px in the frames of the
    # hand-painted masks and nothing elsewhere, or nothing at all when edge_jitter_px is
    # given.
    "edge_slow_px": None,
    # Length along the vessel of that slower wobble. Evidence: with it the second
    # difference of the stroke width fits the hand-painted masks at lags of 20 and 40 px.
    "edge_slow_corr_px": 6.0,
    # --- where the stroke of a wide vessel lies -------------------------------------
    # Standard deviation of the sideways wander of the stroke about the vessel, for
    # strokes at least WANDER_FULL_PX wide. None takes WANDER_PX in the frames of the
    # masks drawn in smooth strokes and nothing in the frames of the hand-painted ones;
    # nothing either when edge_jitter_px is given or when the visibility threshold is
    # switched off (d50_px of 0), as for a tracing of a real label, which carries its
    # own wander.
    "wander_px": None,
    # Length along the vessel over which the wander persists: its correlation falls to
    # 1/e. Measured with WANDER_PX.
    "wander_corr_px": 18.0,
    # --- the artery/vein labeller: what is left unassigned --------------------------
    # Caliber (5.66 px, 29 um) from which a vessel is typed by its own look. A thinner
    # one takes the label of the place where it leaves its parent, and its twigs follow.
    # Evidence: 1.5-2 disc radii from the disc centre, the share of the centreline that
    # is green and connected to the green of the disc is 21.6 % where the label is under
    # 4.5 px wide, 6.2 % at 4.5-6.5 px and 4.4 % above (2.4 % without label 03, where one
    # whole medium tree is green); a stroke of 5 px holds a vessel of this caliber.
    "d_typed_px": 5.66,
    # Median distance from the disc centre, in disc radii, at which a trunk is handed
    # over from unassigned to artery or vein. None takes that of the frame's own label
    # ("handover" in frame_info): the medians of the 15 labels are 0.46-1.14 (mean 0.87,
    # standard deviation 0.18), over 200 hand-overs of vessels at least 7 px wide.
    "handover": None,
    # Spread of that distance from vessel to vessel, as the standard deviation of its
    # logarithm. Evidence: log(distance / median of the label) pooled over the 15 labels
    # has a standard deviation of 0.30; labels drawn with it read back 0.32, as the real
    # labels 05-15 do.
    "handover_sigma": 0.30,
    # Whether the place where an artery and a vein lie on each other is painted as an
    # unassigned patch. None follows the frame's own label ("crossings_green" in
    # frame_info): the labels 05-15 hold 26-59 such patches each, the labels 01-04 one
    # between them.
    "crossings_green": None,
    # How far the unassigned stretch at a crossing reaches along each vessel beyond the
    # exact overlap, as this times sqrt(width of the artery x width of the vein). It
    # decides which twigs leave a crossing patch, and so stay unassigned; where the
    # patch is not painted in the shape of the overlap (cross_arm_thin of 0) it is the
    # patch itself, painted with the brush. Evidence: the area of 331 patches is 2.8
    # times the product of the two widths in the median (quartiles 2.3 and 3.5), which
    # as an arm beyond the overlap is 0.35-0.48 sqrt(width x width) over five classes
    # of size (4.0 px in the median). Patches painted with the brush, measured the same
    # way, read an area ratio of 2.99 and an arm of 0.48 against 2.86 and 0.45 for real
    # ones; the round end of a stroke already paints pi / 8 of its width, which is
    # taken off.
    "cross_arm": 0.43,
    # How a crossing patch is painted: every pixel of the thinner of the two vessels
    # within this many widths of its own stroke from the exact overlap, and every pixel
    # of the wider vessel within cross_arm_wide widths of its own. That is the overlap
    # and a stretch beyond it along both vessels, cut straight across each. 0 paints
    # the patch with the brush instead (see cross_arm), which makes it round. Evidence:
    # 435 patches of the labels 05-15 are 1.73 times as long as wide (quartiles 1.43
    # and 2.18; 3.06, 1.99 and 1.49 where the vessels cross at under 40, at 40-65 and
    # at more than 65 degrees), with the long axis 19 degrees from the thinner vessel.
    # Along the wider vessel they are 1.40 times its width long, and 0.89 times as long
    # at its edges as on its axis. The two values were set on drawings of test networks:
    # patches painted with the brush read 1.34 (1.91, 1.45 and 1.25) and 0.79 there;
    # painted this way 1.73 (quartiles 1.57 and 1.97; 2.53, 2.00 and 1.63), 1.37 along
    # the wider vessel and 0.88. With the widths read as in this measurement, the
    # largest circle inscribed in each stroke, the area of a patch is 2.44 times their
    # product in real labels, 2.78 painted with the brush and 2.72 painted this way.
    "cross_arm_thin": 0.56,
    "cross_arm_wide": 0.26,
    # How often it is the wider vessel that carries the longer arm. Evidence: the long
    # axis of a real patch lies nearer the wider vessel in 27, 12, 7 and 8 % of the
    # patches whose vessels differ in width by a factor of up to 1.25, 1.75, 3 and
    # more; of patches painted without this, in 17, 5, 0 and 2 %.
    "cross_swap": 0.08,
    # Where one vessel is painted over the other (every crossing in the frames of the
    # labels 01-04, overlapping edges elsewhere), how often it is the artery. Evidence:
    # in the labels 01-04 red is bridged across blue 54 times and blue across red 62.
    "artery_on_top": 0.47,
    # Share of the thin twigs leaving an unassigned trunk or patch that stay unassigned.
    # Evidence: 113 thin green ends against 43 thin assigned vessels in contact with the
    # trunk on the disc, 0.72. Counted the same way, drawn labels return 0.39 when the
    # rule is applied to 72 % of the twigs and 0.57 when to all: the count under-reads,
    # and the rule is applied always.
    "stay_unassigned": 1.0,
    # Share of the detached pieces left unassigned. Evidence: of 79 detached pieces at
    # least 19 px long and away from the disc in the 15 labels, 29 are entirely green
    # and one partly.
    "detached_unassigned": 0.37,
    # Share of the thin side twigs of an assigned vessel left unassigned. Evidence: away
    # from disc and crossings 1.34 % of the length of thin vessels (label under 6.5 px
    # wide) is in green twigs: 0.48 % attached to one assigned vessel and 0.86 % in
    # detached pieces, which the tracing hardly produces and which are therefore counted
    # here. 0.04 gives 1.05 % on drawn labels (0.005 gave 0.23 %, 0.029 gave 0.91 %).
    "undetermined_twig": 0.04,
    # Centre (x, y) and radius of the optic disc of the eye that is drawn, in mm of the
    # eye's own coordinates. None reads them from the node table: attrs["anat"]["disc"]
    # and ["disc_radius"], else the mean position of the roots and DISC_RADIUS_PX.
    "disc_mm": None,
    "disc_radius_mm": None,
    # --- the nerve head: vessels that are lost in the cup ---------------------------
    # Radius of the cup of the eye that is drawn, in mm of the eye's own coordinates.
    # None reads it from the node table (attrs["anat"]["cup_radius"]), else draws it
    # per eye as a share of the disc radius (CUP_RADIUS_DISC_RADII).
    "cup_radius_mm": None,
    # Share of the vessel courses that are lost on the wall of the cup. None draws it
    # per eye (CUP_LOST_BETA): real eyes differ in it.
    "cup_lost": None,
    # Median distance from the place where the central vessels emerge, in cup radii, at
    # which a lost vessel ends: nothing of it is drawn closer. That place is taken to be
    # the roots of the trees; 0 switches the rule off. Evidence: the 42 blunt ends of
    # trunks near the vessel origin of the 15 masks (see CUP_LOST_BETA) lie 0.30 disc
    # radii from it in the median (quartiles 0.17 and 0.40), which is 0.55 radii of the
    # cup of the photographs.
    "cup_depth": 0.55,
    # Spread of that distance from vessel to vessel, as the standard deviation of its
    # logarithm: that of the same 42 distances.
    "cup_sigma": 0.55,
    # --- the rim of the field: vessels that are let go before it --------------------
    # Share of the vessel courses that are let go before the round edge of the field,
    # and the mean distance before it at which one is let go (exponentially distributed;
    # 0.29 mm): for vessels thinner than rim_wide_px. Towards the field stop the
    # illumination falls to a quarter. Evidence: the length of label centreline per
    # area in bands 0-10, 10-20, 20-40, 40-80 and 80-160 px inside the round boundary
    # of the field, relative to 80-320 px inside it, is 0.43, 0.58, 0.70, 0.76 and 0.97
    # for the labels under 6 px wide of the 15 masks. Drawings of test networks that
    # are only cut at the field mask read 1.83, 1.28, 1.12, 1.02; with this rule 0.53,
    # 0.50, 0.68, 0.80 and 1.01 (the values were set by reading drawings back: a share
    # of 0.62 and 45 px gave 0.65, 0.61, 0.78, 0.87). Three eyes of the growth engine
    # (seeds 4099, 6007 and 271829 with eye_caliber_sd 0.07) read 1.38, 0.76, 0.90,
    # 1.02 and 1.01 without the rule and 0.62, 0.44, 0.60, 0.93 and 0.99 with it. The
    # first of these bands read 0.54 while a vessel that is not let go was still cut
    # at the round stop, as it was when the values were set; it is drawn as far as
    # the field reaches now. The caliber at which twigs end does not rise towards the rim
    # (relative to the median of the photograph 1.04, 0.94, 1.00, 0.97, 1.01, 1.01,
    # 1.02 in bands of field radius bounded by 0, 0.3, 0.45, 0.6, 0.7, 0.8, 0.9 and 1;
    # 2314 free ends), so the visibility threshold is the same over the field. Where
    # the frame cuts the field straight, at the bright border of the sensor, the rule
    # does not act.
    "rim_stop_thin": 0.75,
    "rim_margin_thin_px": 55.0,
    # The same for the wider vessels (0.09 mm). Evidence: labels at least 6 px wide
    # read 0.32, 0.76, 0.81, 0.89 and 0.98 in those bands; drawings of test networks
    # cut at the field mask 0.83, 1.03, 0.99, 1.00, and with this rule 0.42, 0.66,
    # 0.81, 0.94 and 0.98; the three eyes of the growth engine 0.73, 0.88, 0.90, 0.94
    # and 0.96 without it and 0.35, 0.57, 0.73, 0.89 and 0.96 with it. At the straight
    # cuts wide labels show no deficit.
    "rim_stop_wide": 0.70,
    "rim_margin_wide_px": 18.0,
    # Caliber (31 um) from which a vessel counts as wide there. The width law draws it
    # 5.9 px wide; the evidence divides the labels at a width of 6 px.
    "rim_wide_px": 6.04,
    # --- numerics -------------------------------------------------------------------
    "step_px": 1.0,  # spacing of the brush stamps along a vessel
}

# Stroke width (px) and true caliber (px) of the vessels drawn with it: medians over the
# 15 eyes of the photographic calibration (between-eye standard deviation 0.3-0.5 px).
WIDTH_EVIDENCE_PX: tuple[tuple[float, float], ...] = (
    (3.0, 4.38),
    (3.6, 4.55),
    (4.1, 5.06),
    (4.4, 5.13),
    (5.2, 5.75),
    (6.0, 6.17),
    (7.1, 7.15),
    (8.1, 8.00),
)

# Edge raggedness from the measured wobble of a mask (``wobble`` in frame_info): a stroke
# with perfectly even edges reads WOBBLE_BASE, and the gain was set so that real masks,
# vectorised and drawn again, keep their fragmentation at working resolution.
WOBBLE_BASE, WOBBLE_GAIN = 0.40, 0.58

# The hand-painted masks 11-15 also wobble more slowly than that: a second displacement
# of each edge, as a multiple of the frame's edge_jitter_px. Evidence: the second
# difference of the width of strokes 4-8 px wide at a lag of 20 px,
# |w(s - 20) - 2 w(s) + w(s + 20)|, reads 2.98, 2.81, 2.11, 3.36 and 3.92 px on the
# masks 11-15 against 1.39-1.79 px on four smooth masks. The excess needs a width
# standard deviation of 1.3, 1.2, 0.7, 1.5 and 1.8 px where the faster wobble gives
# 0.74, 0.77, 0.71, 0.99 and 1.11 px: the missing part is 1.51, 1.23, 0.2, 1.21 and 1.37
# times the frame's jitter (median 1.23). Masks drawn again with both wobbles keep their
# fragmentation: 266 pieces per megapixel against 234 in 12_h (187 with the faster wobble
# alone) and 241 against 190 in 14_h (130).
SLOW_WOBBLE_RATIO = 1.2

# The labellers of the hand-painted masks stopped following a twig at a larger caliber:
# pooled over their masks, the visibility threshold is this times d50_px. Evidence: the
# true caliber at the free ends of their twigs is 4.74 px (standard deviation between
# masks 0.13 px) against 4.34 px (0.47 px) on the masks 01-10, with 109 against 177 free
# ends per mask. A frame is drawn with the threshold of its own labeller; the pooled one
# is what that threshold is compared with for the finest brush (see d50_px), and what
# pooled_labeller_params draws with.
HAND_PAINTED_D50_GAIN = 1.09

# Scale of the hand-over distances that are drawn. The distance is measured on a label
# where green meets red or blue, and a branch that leaves the unassigned trunk beyond its
# own distance changes colour at its origin, further out: labels drawn with 0.96 disc
# radii read back 1.15. Drawn with this factor they read 0.96, where real labels read
# 0.94.
HANDOVER_GAIN = 0.82

# Mean radius of the optic disc in the 15 photographs (0.93 mm; 155-199 px between
# eyes), for a node table that does not say how large its disc is.
DISC_RADIUS_PX = 179.6

# The overlap of an artery and a vein counts up to this many stroke widths towards the
# arm of a crossing patch, so that two vessels lying on each other for a stretch get no
# longer an arm than a crossing at a flat angle. A bound, not a measurement.
CROSSING_RUN_WIDTHS = 6.0

# Where a crossing patch is painted in the shape of the overlap, the brush stamps around
# it that are unassigned for no other reason than the crossing give way to it: those
# within this many times cross_arm x sqrt(width x width), plus this many pixels, of the
# overlap. A margin around the reach of cross_arm, not a measurement.
CROSSING_SURROUND_GAIN, CROSSING_SURROUND_PX = 1.25, 2.0

# Radius of the cup of the nerve head in disc radii, mean and standard deviation between
# eyes, for a node table that does not say how large its cup is: drawn per eye, within
# CUP_RADIUS_MAX_DEVIATION standard deviations. Evidence: the pale pit of the discs of
# the 15 photographs (vessel-free tissue brighter than half-way from the rim of the disc,
# at 0.85-1 disc radii, to the brightest 2 %) has an equivalent radius of 0.55 disc radii
# (standard deviation 0.055, range 0.46-0.67). Its centre lies 0.27 disc radii (0.08)
# temporal of the disc centre; 0.10 of it (0.06) is label, against 0.35 (0.05) of the
# rest of the disc.
CUP_RADIUS_DISC_RADII = (0.55, 0.055)
CUP_RADIUS_MAX_DEVIATION = 2.5

# Share of the vessel courses that are lost on the wall of the cup: it differs from eye
# to eye and is drawn per eye from the beta distribution with these two parameters (mean
# 0.40, standard deviation 0.23). Evidence: of the trunks at least 7 px wide that a mask
# shows on a circle of 0.6 disc radii about the vessel origin published with the
# dataset, the share that end bluntly inside the circle is 0.385 over the 15 masks and
# 0.40 in the mean of the eyes (none in two eyes; eight blunt ends for seven trunks in
# 14_h), with a standard deviation of 0.29, of which 0.185 is the binomial scatter of
# seven trunks.
CUP_LOST_BETA = (1.45, 2.2)

# Sideways wander of the stroke of a wide vessel about the vessel in the masks drawn in
# smooth strokes: standard deviation of the offset, which persists over wander_corr_px
# along the vessel. It is applied in full to strokes at least WANDER_FULL_PX wide and
# fades to nothing at WANDER_FROM_PX. Evidence: the centre of labels 10-22 px wide
# against the centroid of the absorbance dip of the vessel on the photograph. The mean
# squared change of the offset between two places of a vessel 3, 5.5, 10.5, 22.5, 41 and
# 65 px apart is 0.17, 0.30, 0.52, 0.90, 1.14 and 1.26 px^2 on the masks 01, 05, 07 and
# 10, which is 2 x 0.81^2 x (1 - exp(-distance / 18 px)); mask by mask the standard
# deviation is 0.87, 0.76, 0.79 and 0.74 px. On the hand-painted masks 12 and 14 it is
# 0.44 px (0.12 to 0.39 px^2), less than their ragged edges move the centre of a drawn
# stroke (0.6 px): their frames get no wander.
WANDER_PX = 0.8
WANDER_FROM_PX, WANDER_FULL_PX = 6.0, 10.0

# Parameters may also be given in physical units; they convert through the image scale.
PHYSICAL_ALIASES: dict[str, tuple[str, float]] = {
    "d_true_um": ("d_true_px", UM_PER_NATIVE_PX),
    "d50_um": ("d50_px", UM_PER_NATIVE_PX),
    "w_usual_um": ("w_usual_px", UM_PER_NATIVE_PX),
    "w_min_um": ("w_min_px", UM_PER_NATIVE_PX),
    "d_typed_um": ("d_typed_px", UM_PER_NATIVE_PX),
    "rim_wide_um": ("rim_wide_px", UM_PER_NATIVE_PX),
    "brush_lag_mm": ("brush_lag_px", MM_PER_NATIVE_PX),
    "vis_corr_mm": ("vis_corr_px", MM_PER_NATIVE_PX),
    "gap_max_mm": ("gap_max_px", MM_PER_NATIVE_PX),
    "min_dash_mm": ("min_dash_px", MM_PER_NATIVE_PX),
    "rim_margin_thin_mm": ("rim_margin_thin_px", MM_PER_NATIVE_PX),
    "rim_margin_wide_mm": ("rim_margin_wide_px", MM_PER_NATIVE_PX),
}

# The field of view of the camera in the frame: the circle of frame_info (fitted to the
# boundary pixels of the dataset's masks, whose pixels reach FIELD_EDGE_PX beyond it), cut
# by the frame, plus the camera's orientation tab, a disc that overlaps the circle at its
# upper right. In all 15 masks the tab has a radius of 91.9 +/- 0.2 px (drawn half a pixel
# larger, for the same reason), with its centre 34.6 +/- 0.5 px inside the circle at
# 37.7 +/- 0.1 degrees above the horizontal. This field differs from the dataset's masks
# in 0.03 % of their pixels (0.04 % at most); the bare circle cut by the frame, in 0.16 %.
FIELD_EDGE_PX = 0.75
FIELD_TAB_ANGLE_DEG = 37.7
FIELD_TAB_INSET_PX = 34.6
FIELD_TAB_RADIUS_PX = 92.4

FIELD_SOURCES = ("analytic", "real")
DEFAULT_FIELD = "analytic"

LABEL_KEYS = ("label_artery", "label_vein", "label_unassigned")  # of a native drawing

ARTERY_RGB = (200, 30, 30)
VEIN_RGB = (40, 70, 200)
BOTH_RGB = (30, 150, 30)  # in a label: what the expert left unassigned
OUTSIDE_FIELD_GREY = 128

# Random streams beside the one that draws the mask, so that the mask is the same whether
# or not its label is drawn, and that each rule can be switched off without another
# drawing differently
_LABEL_STREAM, _SLOW_WOBBLE_STREAM, _CUP_STREAM, _RIM_STREAM = 3, 5, 7, 9
_CROSSING_STREAM, _WANDER_STREAM = 13, 17
# Stamps that the wander runs through before the first one, to have its spread from there
_WANDER_RUN_IN = 200
# An eye has two roots, and going through them one by one is fastest; a table of many
# detached vessels has thousands, which are searched in a tree
_MANY_PLACES = 32


# ----------------------------------------------------------------------------
# parameters
# ----------------------------------------------------------------------------
def resolve_params(params: dict | None = None) -> dict[str, Parameter]:
    """``PARAMS`` with ``params`` laid over it, every length in native pixels.

    Overrides are named as in ``PARAMS`` or by a physical alias (``d50_um``,
    ``d_true_um``, ``w_usual_um``, ``w_min_um``, ``d_typed_um``, ``rim_wide_um``,
    ``brush_lag_mm``, ``vis_corr_mm``, ``gap_max_mm``, ``min_dash_mm``,
    ``rim_margin_thin_mm``, ``rim_margin_wide_mm``), which converts through the image
    scale. Values that ``PARAMS`` leaves to the frame or to the eye stay None here.
    """
    resolved = dict(PARAMS)
    for name, value in (params or {}).items():
        if name in PHYSICAL_ALIASES:
            name, unit = PHYSICAL_ALIASES[name]
            value = None if value is None else float(value) / unit
        if name not in PARAMS:
            raise ValueError(
                f"Unknown observation parameter {name!r}. The parameters are "
                f"{sorted(PARAMS)}; physical aliases are {sorted(PHYSICAL_ALIASES)}."
            )
        resolved[name] = value
    return resolved


def physical_params(params: dict | None = None) -> dict[str, Parameter]:
    """The parameters in force with their lengths in um and mm at the image scale."""
    resolved = resolve_params(params)
    physical = {
        alias: None if resolved[name] is None else resolved[name] * unit
        for alias, (name, unit) in PHYSICAL_ALIASES.items()
    }
    aliased = {name for name, _ in PHYSICAL_ALIASES.values()}
    physical.update({name: value for name, value in resolved.items() if name not in aliased})
    return physical


def _given(params: dict | None) -> set[str]:
    """The parameters that ``params`` sets, by their names in ``PARAMS``."""
    return {PHYSICAL_ALIASES.get(name, (name,))[0] for name in params or {}}


# ----------------------------------------------------------------------------
# frames
# ----------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _frame_table() -> dict[str, dict]:
    with open(DATA_DIRECTORY / "hrf_frames.json") as f:
        return json.load(f)["frames"]


def _frame(frame: str) -> dict:
    table = _frame_table()
    if frame not in table:
        raise ValueError(f"Unknown frame {frame!r}. The frames are {sorted(table)}.")
    return table[frame]


def frames() -> list[str]:
    """Names of the real photographs whose frame a simulated eye can be placed in."""
    return sorted(_frame_table())


def frame_for_seed(seed: int) -> str:
    """A frame for a simulated eye when none is asked for: seeds take the frames in turn."""
    names = frames()
    return names[int(seed) % len(names)]


def frame_info(frame: str) -> dict:
    """Landmarks of one photograph, in native pixels (x is the column, y the row), and
    the hand of its labellers.

    ``fovea_x, fovea_y``; ``disc_cx, disc_cy, disc_dh, disc_dv`` (centre, horizontal and
    vertical diameter of the optic disc); ``disc_on_right`` (the side of the disc: False
    for an eye that the model draws mirrored); ``fov_cx, fov_cy, fov_diameter`` (the
    circle of the camera's field of view). Of the expert vessel mask: ``wobble``
    (raggedness of thin strokes, which sets the edge jitter), ``rough`` (raggedness of
    the edge of wide labels), ``thin_share`` (share of the label length drawn with the
    finest brush), ``hand_painted`` (whether it is one of the ragged masks 11-15),
    ``d50_px`` (the caliber at which its labeller stopped following a twig), ``usual_px``
    (the brush its twigs are usually drawn with: ``PARAMS["w_usual_px"]`` but for six
    labellers) and ``finest_px`` (the finest brush: ``PARAMS["w_min_px"]`` but for one).
    Of the artery/vein label: ``handover`` (median distance from the disc centre, in
    disc radii, at which a trunk gets its colour) and ``crossings_green`` (whether
    crossings are painted green). ``data/hrf_frames.json`` says how each was measured.
    """
    info = dict(_frame(frame))
    info.setdefault("usual_px", PARAMS["w_usual_px"])
    info.setdefault("finest_px", PARAMS["w_min_px"])
    return info


def edge_jitter_px(frame: str) -> float:
    """The edge raggedness the model draws with in one frame, from the frame's own mask."""
    wobble = float(_frame(frame)["wobble"])
    return WOBBLE_GAIN * float(np.sqrt(max(wobble**2 - WOBBLE_BASE**2, 0.0)))


def pooled_labeller_params(frame: str) -> dict[str, float]:
    """Parameters with which ``frame`` is drawn by the pooled labeller of its kind of
    mask, blind to the nerve head and to the rim of the field.

    The visibility threshold and the finest brush are those pooled over the masks drawn
    in smooth strokes or over the hand-painted ones, whichever the mask of the frame is;
    no vessel is lost in the cup or let go before the rim; strokes lie on their vessels;
    crossing patches are painted with the brush. What then differs between two frames of
    one kind is the place of the eye in the picture, the usual thin brush, the
    raggedness of the edges and the habits of the artery/vein label, so the vessel mask
    of a network varies little from frame to frame::

        observation.render(nodes, frame, seed, observation.pooled_labeller_params(frame))
    """
    gain = HAND_PAINTED_D50_GAIN if _frame(frame)["hand_painted"] else 1.0
    return {
        "d50_px": PARAMS["d50_px"] * gain,
        "w_min_px": PARAMS["w_min_px"],
        "cup_depth": 0.0,
        "rim_stop_thin": 0.0,
        "rim_stop_wide": 0.0,
        "wander_px": 0.0,
        "cross_arm_thin": 0.0,
    }


@dataclass(frozen=True)
class _Hand:
    """What the labellers of one photograph draw with, where ``PARAMS`` leaves it to
    the frame or the caller has not said."""

    brush_px: float  # the usual thin brush
    finest_px: float  # the finest brush
    d50_px: float  # caliber below which a vessel is no longer followed
    d50_to_pooled: float  # that caliber over the one pooled over masks of its kind
    jitter_px: float  # displacement of each edge of a stroke
    slow_px: float  # its slower part
    wander_px: float  # sideways wander of the stroke of a wide vessel
    handover: float  # where a trunk gets its colour, in disc radii
    crossings_green: bool  # whether crossings are unassigned patches


def _hand(frame: str, p: dict, given: set[str]) -> _Hand:
    """The hand of a frame's labellers; a parameter that was ``given`` is taken as given."""
    info = _frame(frame)
    brush = p["w_usual_px"]
    if "w_usual_px" not in given:
        brush = info.get("usual_px", brush)
    finest = p["w_min_px"]
    if "w_min_px" not in given:
        finest = info.get("finest_px", finest)
    d50, d50_to_pooled = p["d50_px"], 1.0
    if "d50_px" not in given:
        d50 = info["d50_px"]
        pooled = p["d50_px"] * (HAND_PAINTED_D50_GAIN if info["hand_painted"] else 1.0)
        d50_to_pooled = d50 / pooled
    own_jitter = p["edge_jitter_px"] is None
    jitter = edge_jitter_px(frame) if own_jitter else p["edge_jitter_px"]
    slow = p["edge_slow_px"]
    if slow is None:
        slow = SLOW_WOBBLE_RATIO * jitter if own_jitter and info["hand_painted"] else 0.0
    wander = p["wander_px"]
    if wander is None:
        smooth_strokes = own_jitter and not info["hand_painted"]
        wander = WANDER_PX if smooth_strokes and p["d50_px"] > 0 else 0.0
    return _Hand(
        brush_px=brush,
        finest_px=finest,
        d50_px=d50,
        d50_to_pooled=d50_to_pooled,
        jitter_px=jitter,
        slow_px=slow,
        wander_px=wander,
        handover=info["handover"] if p["handover"] is None else p["handover"],
        crossings_green=bool(
            info["crossings_green"] if p["crossings_green"] is None else p["crossings_green"]
        ),
    )


def to_native(
    x_mm: np.ndarray | float, y_mm: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Eye coordinates (mm, fovea at the origin, disc at +x, +y superior) to native
    (column, row) in the frame of a photograph."""
    info = _frame(frame)
    side = 1.0 if info["disc_on_right"] else -1.0
    col = info["fovea_x"] + side * np.asarray(x_mm, dtype=float) / MM_PER_NATIVE_PX
    row = info["fovea_y"] - np.asarray(y_mm, dtype=float) / MM_PER_NATIVE_PX
    return col, row


def from_native(
    col: np.ndarray | float, row: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Inverse of :func:`to_native`."""
    info = _frame(frame)
    side = 1.0 if info["disc_on_right"] else -1.0
    x_mm = side * (np.asarray(col, dtype=float) - info["fovea_x"]) * MM_PER_NATIVE_PX
    y_mm = (info["fovea_y"] - np.asarray(row, dtype=float)) * MM_PER_NATIVE_PX
    return x_mm, y_mm


def native_to_working(
    col: np.ndarray | float, row: np.ndarray | float
) -> tuple[np.ndarray, np.ndarray]:
    """Native (column, row) to working (column, row): the centre of working pixel 0 is
    the middle of native pixels 0 to 3."""
    offset = (REDUCTION - 1) / 2.0
    return (
        (np.asarray(col, dtype=float) - offset) / REDUCTION,
        (np.asarray(row, dtype=float) - offset) / REDUCTION,
    )


def to_working(
    x_mm: np.ndarray | float, y_mm: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Eye coordinates (mm) to (column, row) of the working image of a frame."""
    return native_to_working(*to_native(x_mm, y_mm, frame))


def from_working(
    col: np.ndarray | float, row: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Inverse of :func:`to_working`."""
    offset = (REDUCTION - 1) / 2.0
    return from_native(
        np.asarray(col, dtype=float) * REDUCTION + offset,
        np.asarray(row, dtype=float) * REDUCTION + offset,
        frame,
    )


def frame_landmarks(frame: str) -> dict[str, float | bool]:
    """Fovea and optic disc of a real photograph in working pixels.

    ``fovea_col, fovea_row, disc_col, disc_row``, the disc diameters ``disc_dh, disc_dv``
    and the disc-fovea distance ``dfd`` (all working px), and ``disc_on_right``.
    """
    info = _frame(frame)
    fovea_col, fovea_row = native_to_working(info["fovea_x"], info["fovea_y"])
    disc_col, disc_row = native_to_working(info["disc_cx"], info["disc_cy"])
    return {
        "fovea_col": float(fovea_col),
        "fovea_row": float(fovea_row),
        "disc_col": float(disc_col),
        "disc_row": float(disc_row),
        "disc_dh": info["disc_dh"] / REDUCTION,
        "disc_dv": info["disc_dv"] / REDUCTION,
        "dfd": float(np.hypot(disc_col - fovea_col, disc_row - fovea_row)),
        "disc_on_right": bool(info["disc_on_right"]),
    }


def network_landmarks(nodes: pd.DataFrame, frame: str) -> dict[str, float | bool]:
    """Where the fovea and the optic disc of a simulated eye land in a frame.

    The same entries as :func:`frame_landmarks`, read from ``nodes.attrs["anat"]``
    (``disc``, ``disc_radius`` and ``fovea`` in mm) instead of from the photograph. A
    table without them is an error: one that was loaded without its description file,
    for instance.
    """
    anatomy = nodes.attrs.get("anat")
    if not anatomy or any(name not in anatomy for name in ("disc", "disc_radius", "fovea")):
        raise ValueError(
            'The node table has no landmarks (attrs["anat"] with disc, disc_radius and '
            "fovea): a table that network.save_network wrote has them in the .json file "
            "beside it."
        )
    fovea_col, fovea_row = to_working(anatomy["fovea"][0], anatomy["fovea"][1], frame)
    disc_col, disc_row = to_working(anatomy["disc"][0], anatomy["disc"][1], frame)
    diameter = 2.0 * float(anatomy["disc_radius"]) / MM_PER_WORKING_PX
    return {
        "fovea_col": float(fovea_col),
        "fovea_row": float(fovea_row),
        "disc_col": float(disc_col),
        "disc_row": float(disc_row),
        "disc_dh": diameter,
        "disc_dv": diameter,
        "dfd": float(np.hypot(disc_col - fovea_col, disc_row - fovea_row)),
        "disc_on_right": bool(disc_col > fovea_col),
    }


# ----------------------------------------------------------------------------
# field of view
# ----------------------------------------------------------------------------
def analytic_fov(frame: str) -> np.ndarray:
    """The camera's field of view at native resolution from the packaged circle alone:
    the circle cut by the frame, plus the orientation tab (see ``FIELD_TAB_ANGLE_DEG``)."""
    info = _frame(frame)
    radius = info["fov_diameter"] / 2.0
    rows = np.arange(NATIVE_SHAPE[0], dtype=float)[:, None]
    cols = np.arange(NATIVE_SHAPE[1], dtype=float)[None, :]
    field = (cols - info["fov_cx"]) ** 2 + (rows - info["fov_cy"]) ** 2 <= (
        radius + FIELD_EDGE_PX
    ) ** 2
    angle = np.deg2rad(FIELD_TAB_ANGLE_DEG)
    reach = radius - FIELD_TAB_INSET_PX
    tab_col = info["fov_cx"] + reach * np.cos(angle)
    tab_row = info["fov_cy"] - reach * np.sin(angle)
    field |= (cols - tab_col) ** 2 + (rows - tab_row) ** 2 <= FIELD_TAB_RADIUS_PX**2
    return field


def field_source(source: str = DEFAULT_FIELD) -> str:
    """``source`` if it names a field of view, "analytic" or "real"; an error if not."""
    if source not in FIELD_SOURCES:
        raise ValueError(f"The field of view is one of {FIELD_SOURCES}, got {source!r}.")
    return source


@lru_cache(maxsize=4)
def _native_fov(frame: str, source: str, cache_directory: Path) -> np.ndarray:
    if source == "analytic":
        field = analytic_fov(frame)
    else:
        path = reference_data.hrf_fov_mask_path(frame, download=False)
        field = reference_data.load_fov_mask(path)
        if field.shape != NATIVE_SHAPE:
            raise ValueError(
                f"The field-of-view mask of {frame} is {field.shape}, not {NATIVE_SHAPE}."
            )
    field.flags.writeable = False
    return field


def native_fov(frame: str, source: str = DEFAULT_FIELD) -> np.ndarray:
    """The camera's field of view in one photograph at native resolution (read-only).

    ``source`` is "analytic" (from the packaged circle, :func:`analytic_fov`: the
    default, which needs no data and is the same on every machine) or "real" (the
    dataset's own mask, which must be in the cache:
    :func:`reference_data.fetch_hrf_fov_masks` downloads the 15 of them). The two
    differ along the rim only, by about 0.03 % of the field. The packaged measurements
    of the real eyes were made under the analytic field.
    """
    _frame(frame)
    return _native_fov(frame, field_source(source), reference_data.get_cache_dir())


@lru_cache(maxsize=64)
def _field_circle(
    frame: str, source: str, cache_directory: Path
) -> tuple[float, float, float]:
    field = _native_fov(frame, source, cache_directory)
    columns = np.flatnonzero(field.any(axis=0))
    centre_col = 0.5 * (columns[0] + columns[-1])
    radius = 0.5 * (columns[-1] - columns[0] + 1)
    # the frame cuts the circle at the top and at the bottom: each cut is a chord
    centre_rows = []
    for row, towards_centre in ((0, 1.0), (field.shape[0] - 1, -1.0)):
        half_chord = 0.5 * float(field[row].sum())
        if 0 < half_chord < radius:
            to_centre = float(np.sqrt(radius**2 - half_chord**2))
            centre_rows.append(row + towards_centre * to_centre)
    centre_row = float(np.mean(centre_rows)) if centre_rows else 0.5 * (field.shape[0] - 1)
    return float(centre_col), centre_row, float(radius)


def field_circle(frame: str, source: str = DEFAULT_FIELD) -> tuple[float, float, float]:
    """Centre (column, row) and radius, in native pixels, of the round stop of the
    camera's field in one photograph, read off its field of view (:func:`native_fov`,
    which ``source`` chooses): the widest chord gives the radius, and the chords along
    the first and the last row of the frame give the centre. It is the edge before
    which the experts let vessels go (``rim_stop_thin`` in ``PARAMS``). The circle
    packaged with the frame (``fov_cx``, ``fov_cy``, ``fov_diameter``) is a fit to the
    boundary pixels of the dataset's mask: its centre lies within 1 px of this one and
    its radius is 0.4 to 1.2 px smaller, as the pixels of a field reach beyond it.
    """
    _frame(frame)
    return _field_circle(frame, field_source(source), reference_data.get_cache_dir())


@lru_cache(maxsize=64)
def _working_fov(frame: str, source: str, cache_directory: Path) -> np.ndarray:
    field = reduce(_native_fov(frame, source, cache_directory))
    field.flags.writeable = False
    return field


def working_fov(frame: str, source: str = DEFAULT_FIELD) -> np.ndarray:
    """The camera's field of view in one photograph at working resolution (read-only)."""
    _frame(frame)
    return _working_fov(frame, field_source(source), reference_data.get_cache_dir())


def common_fov(source: str = DEFAULT_FIELD) -> np.ndarray:
    """The working pixels inside the field of view of every one of the 15 photographs."""
    common = np.ones(WORKING_SHAPE, dtype=bool)
    for frame in frames():
        common &= working_fov(frame, source)
    return common


# ----------------------------------------------------------------------------
# reduction and real masks
# ----------------------------------------------------------------------------
def reduce(native: np.ndarray) -> np.ndarray:
    """Native label to working image: the reduction that the real masks get.

    Blocks of 4 x 4 native pixels are averaged and a working pixel is vessel when more
    than half of its block is (a tie is not). ``native`` is boolean or a grey-level
    label with values up to 255, as some of the real masks are stored.
    """
    native = np.asarray(native)
    rows, cols = native.shape[0] // REDUCTION, native.shape[1] // REDUCTION
    blocks = native[: rows * REDUCTION, : cols * REDUCTION]
    if native.dtype == bool:
        # four bytes of 0 or 1 read as one integer: times 0x01010101, its top byte is
        # their sum
        quads = np.ascontiguousarray(blocks).view(np.uint32) * np.uint32(0x01010101)
        counts = (quads >> np.uint32(24)).reshape(rows, REDUCTION, cols).sum(axis=1)
        return 2 * counts > REDUCTION**2
    label = blocks.astype(float)
    if label.max() > 1:
        label = label / 255.0
    return label.reshape(rows, REDUCTION, cols, REDUCTION).mean(axis=(1, 3)) > 0.5


def real_mask(frame: str, download: bool = True) -> np.ndarray:
    """The expert vessel mask of one photograph at working resolution.

    The whole frame as labelled; intersect it with :func:`working_fov` as for a
    rendering. Raises ``reference_data.ReferenceDataUnavailable`` when the HRF masks
    are neither cached nor, with ``download``, obtainable.
    """
    _frame(frame)
    return reduce(reference_data.load_mask(reference_data.hrf_mask_path(frame, download)))


def real_artery_vein(frame: str, download: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """The expert artery and vein labels of one photograph at working resolution.

    Pixels that the label paints in its third colour (the trunk on the disc, crossings
    and other stretches left unassigned) are in both images; the "label_artery" and
    "label_vein" of :func:`render` follow the same convention.
    """
    _frame(frame)
    path = reference_data.hrf_av_label_path(frame, download)
    artery, vein = reference_data.load_av_label(path)
    return reduce(artery), reduce(vein)


# ----------------------------------------------------------------------------
# the labeller
# ----------------------------------------------------------------------------
def drawn_width_px(d_px: np.ndarray | float, params: dict | None = None) -> np.ndarray:
    """Width (native px) of the stroke an expert draws for a vessel of true lumen
    diameter ``d_px``: the width law alone, with the finest brush as its floor. Along a
    twig the stroke may be held wider (the usual thin brush; see ``PARAMS``)."""
    p = resolve_params(params)
    return np.maximum(_width_law_px(np.asarray(d_px, dtype=float), p), p["w_min_px"])


def drawn_width_um(d_um: np.ndarray | float, params: dict | None = None) -> np.ndarray:
    """:func:`drawn_width_px` in um: the width an expert draws a vessel of true lumen
    diameter ``d_um``, at the image scale ``UM_PER_NATIVE_PX``."""
    d_px = np.asarray(d_um, dtype=float) / UM_PER_NATIVE_PX
    return drawn_width_px(d_px, params) * UM_PER_NATIVE_PX


def _width_law_px(d_px: np.ndarray, p: dict) -> np.ndarray:
    """True width above ``d_true_px``, ``d^2 / d_true_px`` below it."""
    if p["d_true_px"] <= 0:
        return d_px
    return d_px * np.minimum(1.0, d_px / p["d_true_px"])


@dataclass
class _Stamps:
    """Brush stamps along every vessel course of a network, in native pixels.

    A course starts where a vessel leaves its parent and follows the widest child at
    every branch point. Stamps are stored course after course.
    """

    x: np.ndarray  # column of every stamp
    y: np.ndarray  # row of every stamp
    diameter: np.ndarray  # true lumen diameter of the vessel at the stamp
    vtype: np.ndarray  # ARTERY or VEIN
    course: np.ndarray  # index of the course of every stamp
    first: np.ndarray  # per course: index of its first stamp
    count: np.ndarray  # per course: number of stamps
    step: np.ndarray  # per course: distance between its stamps
    parent_stamp: np.ndarray  # per course: stamp of the parent course it leaves; -1 at a root
    depth: np.ndarray  # per course: courses between it and a root
    root: tuple[float, float] | None  # mean column and row of the roots
    roots: np.ndarray  # column and row of every root, one root per line


def _courses(parent: np.ndarray, radius: np.ndarray) -> list[list[int]]:
    """Vessel courses as lists of node positions, each led by the node it leaves."""
    n = len(parent)
    child = np.flatnonzero(parent >= 0)
    widest = np.full(n, -1, dtype=np.int64)
    if len(child):
        order = child[np.lexsort((-child, radius[child], parent[child]))]
        last = np.r_[parent[order][1:] != parent[order][:-1], True]
        widest[parent[order][last]] = order[last]
    continues = np.zeros(n, dtype=bool)
    continues[child] = (widest[parent[child]] == child) & (parent[parent[child]] >= 0)
    widest_of, parent_of = widest.tolist(), parent.tolist()
    courses = []
    for head in np.flatnonzero((parent >= 0) & ~continues).tolist():
        course = [parent_of[head], head]
        following = widest_of[head]
        while following >= 0:
            course.append(following)
            following = widest_of[following]
        courses.append(course)
    return courses


def _course_depth(course: np.ndarray, parent_stamp: np.ndarray) -> np.ndarray:
    """Number of courses between every course and a root: a side branch is one deeper
    than the course it leaves."""
    n_courses = len(parent_stamp)
    parent_course = np.where(parent_stamp >= 0, course[np.maximum(parent_stamp, 0)], -1)
    depth = np.zeros(n_courses, dtype=np.int64)
    branches = np.flatnonzero(parent_course >= 0)
    for _ in range(n_courses):
        deeper = depth[parent_course[branches]] + 1
        if np.array_equal(deeper, depth[branches]):
            break
        depth[branches] = deeper
    return depth


def _stamps(nodes: pd.DataFrame, frame: str, step_px: float) -> _Stamps | None:
    """Brush-stamp positions along every superficial vessel, with caliber and type."""
    if "layer" in nodes.columns:
        nodes = nodes[nodes["layer"].to_numpy() == 0]
    n = len(nodes)
    parent_id = nodes["parent"].to_numpy()
    parent = np.where(parent_id >= 0, nodes.index.get_indexer(parent_id), -1).astype(np.int64)
    radius = nodes["radius"].to_numpy(dtype=float)
    vtype = nodes["vtype"].to_numpy(dtype=int)
    col, row = to_native(
        nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float), frame
    )
    courses = _courses(parent, radius)
    is_link = [False] * len(courses)
    if "link" in nodes.columns:
        # an anastomosis is drawn as a segment with the caliber of the node it leaves
        link = nodes["link"].to_numpy()
        joined = np.flatnonzero(link >= 0)
        target = nodes.index.get_indexer(link[joined])
        for start, end in zip(joined[target >= 0].tolist(), target[target >= 0].tolist()):
            courses.append([start, end])
            is_link.append(True)
    if not courses:
        return None

    length_nodes = np.array([len(course) for course in courses])
    sequence = np.concatenate([np.asarray(course, dtype=np.int64) for course in courses])
    n_courses = len(courses)
    course_of_vertex = np.repeat(np.arange(n_courses), length_nodes)
    start = np.cumsum(length_nodes) - length_nodes
    x_vertex, y_vertex = col[sequence], row[sequence]
    segment = np.hypot(np.diff(x_vertex), np.diff(y_vertex))
    segment[start[1:] - 1] = 0.0
    cumulative = np.r_[0.0, np.cumsum(segment)]
    arc_vertex = cumulative - cumulative[start][course_of_vertex]
    length = arc_vertex[start + length_nodes - 1]

    count = np.maximum(np.ceil(length / step_px).astype(np.int64), 1) + 1
    step = length / (count - 1)
    first = np.cumsum(count) - count
    course = np.repeat(np.arange(n_courses), count)
    arc_stamp = (np.arange(int(count.sum())) - first[course]) * step[course]
    # one increasing coordinate over all courses, so that one interpolation serves them all
    offset = np.cumsum(length + 1.0) - (length + 1.0)
    along_vertex = arc_vertex + offset[course_of_vertex]
    along_stamp = arc_stamp + offset[course]
    x = np.interp(along_stamp, along_vertex, x_vertex)
    y = np.interp(along_stamp, along_vertex, y_vertex)
    # a stamp has the caliber of the segment it lies on, which is that of its downstream node
    downstream = np.clip(
        np.searchsorted(along_vertex, along_stamp, side="right"),
        start[course] + 1,
        start[course] + length_nodes[course] - 1,
    )
    node = sequence[downstream]
    link_course = np.asarray(is_link)
    if link_course.any():
        node = np.where(link_course[course], sequence[start[course]], node)

    # the stamp at which every node sits on its own course: where its side branches start
    inner = np.ones(len(sequence), dtype=bool)
    inner[start] = False
    inner &= ~link_course[course_of_vertex]
    stamp_of_node = np.full(n, -1, dtype=np.int64)
    safe_step = np.where(step > 0, step, 1.0)
    stamp_of_node[sequence[inner]] = first[course_of_vertex[inner]] + np.rint(
        arc_vertex[inner] / safe_step[course_of_vertex[inner]]
    ).astype(np.int64)
    parent_stamp = stamp_of_node[sequence[start]]
    roots = np.flatnonzero(parent < 0)
    return _Stamps(
        x=x,
        y=y,
        diameter=2.0 * radius[node] / MM_PER_NATIVE_PX,
        vtype=vtype[node],
        course=course,
        first=first,
        count=count,
        step=step,
        parent_stamp=parent_stamp,
        depth=_course_depth(course, parent_stamp),
        root=(float(col[roots].mean()), float(row[roots].mean())) if len(roots) else None,
        roots=np.c_[col[roots], row[roots]],
    )


def _smooth_field(
    rng: np.random.Generator, shape: tuple[int, int], corr_px: float
) -> tuple[np.ndarray, float]:
    """A unit-variance Gaussian random field on a coarse grid (cell = corr_px / 4) whose
    correlation falls to 1/e at ``corr_px``."""
    cell = max(corr_px / 4.0, 1.0)
    rows, cols = int(shape[0] / cell) + 3, int(shape[1] / cell) + 3
    field = ndimage.gaussian_filter(rng.standard_normal((rows, cols)), 2.0, mode="wrap")
    return field / field.std(), cell


def _edge_wobble(
    rng: np.random.Generator, n: int, corr_stamps: float, deviation: float
) -> np.ndarray:
    """Displacement of one edge of the stroke at every stamp: smooth noise of standard
    deviation ``deviation`` that is correlated over ``corr_stamps`` stamps."""
    noise = ndimage.gaussian_filter1d(rng.standard_normal(n), corr_stamps, mode="wrap")
    return noise * (np.sqrt(2.0 * np.sqrt(np.pi) * corr_stamps) * deviation)


def _stroke_width_px(stamps: _Stamps, p: dict, hand: _Hand) -> np.ndarray:
    """Width (native px) of the stroke at every stamp.

    The width law gives the stroke for the local caliber. Experts do not thin the stroke
    as a twig fades towards its end: a twig keeps the usual thin brush of the hand
    unless it was already finer than usual ``brush_lag_px`` upstream on the same course,
    in which case it is drawn with the finest brush of the hand. Finer than usual is a
    stroke that the law draws narrower than the mean of the finest brush and
    ``w_usual_px``. That holds for the pooled labeller: for a hand that follows twigs to
    another caliber the vessel that this stands for is wider or thinner in proportion
    (``d50_to_pooled``), and its stroke by the square of that, as the law has it there.
    """
    law = _width_law_px(stamps.diameter, p)
    lag = np.rint(p["brush_lag_px"] / np.maximum(stamps.step, 1e-6)).astype(np.int64)
    course = stamps.course
    upstream = np.maximum(np.arange(len(law)) - lag[course], stamps.first[course])
    finer_below = 0.5 * (hand.finest_px + p["w_usual_px"]) * hand.d50_to_pooled**2
    usual = law[upstream] >= finer_below
    floor = np.where(usual, max(hand.brush_px, hand.finest_px), hand.finest_px)
    return np.maximum(law, floor)


def _trace(
    seen: np.ndarray,
    strong: np.ndarray,
    stamps: _Stamps,
    gap_max_px: float,
    min_dash_px: float,
    detach_px: float,
    hidden_px: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """What the expert draws, given where each vessel is above the local threshold
    (``seen``) and clearly above it (``strong``).

    A vessel is followed from its parent outward for as long as it is seen. Once lost it
    is picked up again only where it is clearly visible, and only within ``gap_max_px``
    of where it was lost; beyond that nothing downstream is drawn. Pieces that end by
    fading out before their visible length reaches ``min_dash_px`` are not drawn;
    ``hidden_px`` is, per course, the length at its start that lies in the stroke of its
    parent and is not visible.

    Returns what is drawn and, for every drawn stamp, its piece: the stamp at which the
    piece was picked up after a gap longer than ``detach_px``, or -1 where the stamp is
    joined to its root without such a gap.
    """
    first, count, step = stamps.first, stamps.count, stamps.step
    parent_stamp = stamps.parent_stamp
    drawn = seen.copy()
    # unseen distance since the last drawn stamp; infinite once the vessel is lost for good
    gap = np.zeros(len(seen))
    piece = np.full(len(seen), -1, dtype=np.int64)
    all_seen = np.minimum.reduceat(seen.astype(np.int8), first) > 0
    # courses from the roots outwards: a side branch comes after the course it leaves
    for k in np.argsort(stamps.depth, kind="stable").tolist():
        a, b = int(first[k]), int(first[k] + count[k])
        attached = parent_stamp[k] >= 0
        gap_at_start = gap[parent_stamp[k]] if attached else 0.0
        piece_at_start = int(piece[parent_stamp[k]]) if attached else -1
        if gap_at_start == 0.0 and all_seen[k]:
            piece[a:b] = piece_at_start
            continue
        if not np.isfinite(gap_at_start):
            drawn[a:b] = False
            gap[a:b] = np.inf
            continue
        position = np.arange(b - a)
        # 1: picked up, 0: state kept, -1: lost
        event = np.where(strong[a:b], 1, np.where(seen[a:b], 0, -1))
        last_event = np.maximum.accumulate(np.where(event != 0, position, -1))
        on = np.where(
            last_event >= 0, event[np.maximum(last_event, 0)] > 0, gap_at_start == 0.0
        )
        last_on = np.maximum.accumulate(np.where(on, position, -1))
        unseen = np.where(
            last_on >= 0, (position - last_on) * step[k], gap_at_start + position * step[k]
        )
        lost = unseen > gap_max_px
        if lost.any():
            beyond = int(np.argmax(lost))
            unseen[beyond:] = np.inf
            on[beyond:] = False
        edge = np.diff(np.r_[0, on.astype(np.int8), 0])
        begins, ends = np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)
        current = piece_at_start
        for begin, end in zip(begins.tolist(), ends.tolist()):
            hidden = hidden_px[k] if begin == 0 and gap_at_start == 0.0 else 0.0
            if end < b - a and (end - begin) * step[k] - hidden < min_dash_px:
                on[begin:end] = False
                continue
            before = gap_at_start if begin == 0 else unseen[begin - 1] + step[k]
            if before > detach_px:
                current = a + begin
            piece[a + begin : a + end] = current
        drawn[a:b] = on
        gap[a:b] = unseen
    return drawn, piece


def _cup_radius_px(nodes: pd.DataFrame, p: dict, deviate: float) -> float:
    """Radius (native px) of the cup of the eye that is drawn: what the caller or the
    node table says, else the share of the disc radius that ``deviate``, a standard
    normal draw, picks for this eye."""
    anatomy = nodes.attrs.get("anat") or {}
    radius_mm = p["cup_radius_mm"] or anatomy.get("cup_radius")
    if radius_mm:
        return float(radius_mm) / MM_PER_NATIVE_PX
    mean, deviation = CUP_RADIUS_DISC_RADII
    limit = CUP_RADIUS_MAX_DEVIATION
    share = mean + deviation * float(np.clip(deviate, -limit, limit))
    disc_radius_mm = p["disc_radius_mm"] or anatomy.get("disc_radius")
    if disc_radius_mm:
        return float(disc_radius_mm) * share / MM_PER_NATIVE_PX
    return DISC_RADIUS_PX * share


def _lost_in_the_cup(
    nodes: pd.DataFrame, stamps: _Stamps, p: dict, rng: np.random.Generator
) -> np.ndarray:
    """The stamps that the camera does not show because the vessel has descended into
    the cup of the nerve head.

    The central vessels come up through the cup, and the vessels of the disc descend to
    them over its wall: seen from the front that stretch is foreshortened, and hidden
    behind the wall and the other vessels. An expert draws what can be followed, so in
    real labels a share of the trunks end bluntly before they reach the central vessels
    (``CUP_LOST_BETA``, ``cup_depth``). Here a vessel course is lost with the
    probability of the eye, and then nothing of it is drawn closer than a distance of
    its own to the place where the central vessels emerge: the nearest root of the
    trees.
    """
    n = len(stamps.x)
    if len(stamps.roots) == 0 or p["cup_depth"] <= 0:
        return np.zeros(n, dtype=bool)
    radius_draw, lost_in_this_eye = rng.standard_normal(), rng.beta(*CUP_LOST_BETA)
    n_courses = len(stamps.first)
    reach_draw, lost_draw = rng.standard_normal(n_courses), rng.random(n_courses)
    lost = lost_in_this_eye if p["cup_lost"] is None else float(p["cup_lost"])
    reach = (
        _cup_radius_px(nodes, p, radius_draw)
        * p["cup_depth"]
        * np.exp(p["cup_sigma"] * reach_draw)
    )
    reach = np.where(lost_draw < lost, reach, 0.0)[stamps.course]
    near = np.flatnonzero(reach > 0)
    hidden = np.zeros(n, dtype=bool)
    if len(near):
        to_root_squared = _to_nearest_squared(stamps.x[near], stamps.y[near], stamps.roots)
        hidden[near] = to_root_squared < reach[near] ** 2
    return hidden


def _to_nearest_squared(x: np.ndarray, y: np.ndarray, places: np.ndarray) -> np.ndarray:
    """Squared distance of every point to the nearest of ``places`` (one per line)."""
    if len(places) > _MANY_PLACES:
        _, nearest = spatial.cKDTree(places).query(np.c_[x, y])
        return (x - places[nearest, 0]) ** 2 + (y - places[nearest, 1]) ** 2
    squared = np.full(len(x), np.inf)
    for col, row in places:
        squared = np.minimum(squared, (x - col) ** 2 + (y - row) ** 2)
    return squared


def _let_go_before_the_rim(
    stamps: _Stamps, p: dict, frame: str, field: str, rng: np.random.Generator
) -> np.ndarray:
    """The stamps that are not drawn because the vessel was let go before the dark round
    edge of the field.

    In real masks the label thins out over the last 80 px before the field stop, which
    a drawing cut at the field mask does not do. Every vessel course gets a margin of
    its own before the stop (:func:`field_circle`): none for a share of the courses,
    else exponentially distributed (``rim_stop_thin`` and the parameters after it, for
    the thin and for the wide stretches of a course). A course without a margin is
    drawn as far as the field of view reaches, which beyond the round stop is the
    orientation tab of the camera: expert masks hold vessels there too.
    """
    n = len(stamps.x)
    if max(p["rim_stop_thin"], p["rim_stop_wide"]) <= 0:
        return np.zeros(n, dtype=bool)
    centre_col, centre_row, radius = field_circle(frame, field)
    n_courses = len(stamps.first)
    stop_draw = rng.random(n_courses)[stamps.course]
    margin_draw = rng.exponential(1.0, n_courses)[stamps.course]
    margin = np.where(
        stamps.diameter >= p["rim_wide_px"],
        np.where(stop_draw < p["rim_stop_wide"], margin_draw * p["rim_margin_wide_px"], 0.0),
        np.where(stop_draw < p["rim_stop_thin"], margin_draw * p["rim_margin_thin_px"], 0.0),
    )
    to_edge = radius - np.hypot(stamps.x - centre_col, stamps.y - centre_row)
    return (margin > 0) & (to_edge < margin)


def _stroke_wander(
    half: np.ndarray, p: dict, deviation: float, rng: np.random.Generator
) -> np.ndarray:
    """Sideways offset (px) of the stroke from its vessel at every stamp.

    A walk along the stamps that is drawn back towards the vessel: it has a standard
    deviation of ``deviation`` and persists over ``wander_corr_px``, for strokes at
    least ``WANDER_FULL_PX`` wide (``half`` is half the width of the stroke), and fades
    to nothing at ``WANDER_FROM_PX``. One walk runs through all courses in turn.
    """
    persistence = float(np.exp(-p["step_px"] / p["wander_corr_px"]))
    steps = rng.standard_normal(len(half) + _WANDER_RUN_IN)
    walk = signal.lfilter([np.sqrt(1.0 - persistence**2)], [1.0, -persistence], steps)
    # smoothed over 1.5 stamps: a stroke has no kink from one stamp to the next
    walk = ndimage.gaussian_filter1d(walk[_WANDER_RUN_IN:], 1.5, mode="nearest") * deviation
    weight = np.clip(
        (2.0 * half - WANDER_FROM_PX) / (WANDER_FULL_PX - WANDER_FROM_PX), 0.0, 1.0
    )
    return walk * weight


def _moved_sideways(
    stamps: _Stamps, x: np.ndarray, y: np.ndarray, shift: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Stamp positions moved by ``shift`` (px) across their vessel, whose direction at
    a stamp is that between its neighbours on the same course."""
    same_next = np.r_[stamps.course[1:] == stamps.course[:-1], False]
    same_previous = np.r_[False, same_next[:-1]]
    tangent_x = np.where(same_next, np.r_[x[1:], 0] - x, 0) + np.where(
        same_previous, x - np.r_[0, x[:-1]], 0
    )
    tangent_y = np.where(same_next, np.r_[y[1:], 0] - y, 0) + np.where(
        same_previous, y - np.r_[0, y[:-1]], 0
    )
    norm = np.maximum(np.hypot(tangent_x, tangent_y), 1e-9)
    return x - shift * tangent_y / norm, y + shift * tangent_x / norm


def _stamp(
    shape: tuple[int, int], cx: np.ndarray, cy: np.ndarray, r: np.ndarray
) -> np.ndarray:
    """Union of brush stamps: a pixel is label when its centre is inside a disc (cx, cy, r)."""
    rows, cols = shape
    if len(cx) == 0:
        return np.zeros(shape, dtype=bool)
    order = np.argsort(-r)
    cx, cy, r = cx[order], cy[order], r[order]
    row_centre = np.rint(cy).astype(np.int64)
    r_squared = r * r
    starts, ends = [], []
    reach = int(np.ceil(r[0])) + 1
    for offset in range(-reach, reach + 1):
        # the discs are sorted by radius: only the first few are large enough for this row
        n_active = int(np.searchsorted(-r, -(abs(offset) - 0.5), side="right"))
        if n_active == 0:
            continue
        row = row_centre[:n_active] + offset
        half_squared = r_squared[:n_active] - (row - cy[:n_active]) ** 2
        ok = (half_squared > 0) & (row >= 0) & (row < rows)
        if not ok.any():
            continue
        half = np.sqrt(half_squared[ok])
        centre = cx[:n_active][ok]
        span_start = np.clip(np.ceil(centre - half).astype(np.int64), 0, cols)
        span_end = np.clip(np.floor(centre + half).astype(np.int64) + 1, 0, cols)
        good = span_end > span_start
        base = row[ok][good] * (cols + 1)
        starts.append(base + span_start[good])
        ends.append(base + span_end[good])
    if not starts:
        return np.zeros(shape, dtype=bool)
    size = rows * (cols + 1)
    covering = np.bincount(np.concatenate(starts), minlength=size).astype(np.int32)
    covering -= np.bincount(np.concatenate(ends), minlength=size).astype(np.int32)
    return np.cumsum(covering.reshape(rows, cols + 1), axis=1)[:, :cols] > 0


# ----------------------------------------------------------------------------
# the artery/vein labeller
# ----------------------------------------------------------------------------
def _disc(
    nodes: pd.DataFrame, stamps: _Stamps, frame: str, p: dict
) -> tuple[float, float, float] | None:
    """Centre (native column and row) and radius (native px) of the optic disc of the
    eye that is drawn; None for a network that neither says where its disc is nor has
    a root."""
    anatomy = nodes.attrs.get("anat") or {}
    centre = p["disc_mm"] if p["disc_mm"] is not None else anatomy.get("disc")
    radius_mm = p["disc_radius_mm"] or anatomy.get("disc_radius")
    radius = float(radius_mm) / MM_PER_NATIVE_PX if radius_mm else DISC_RADIUS_PX
    if centre is not None:
        col, row = to_native(float(centre[0]), float(centre[1]), frame)
    elif stamps.root is not None:
        col, row = stamps.root
    else:
        return None
    return float(col), float(row), radius


def _crossing_stamps(
    stamps: _Stamps, half: np.ndarray, overlap: np.ndarray, cross_arm: float
) -> np.ndarray:
    """The stamps of the stretches that are unassigned where an artery and a vein lie
    on each other.

    ``overlap`` marks the stamps whose centre is inside the stroke of the other kind.
    Every run of them along a vessel is one overlap. The unassigned stretch is generous:
    it reaches ``cross_arm`` * sqrt(width of the stroke * length of the run) beyond the
    run at both ends, less what the round end of a stroke paints anyway. A twig that
    leaves a vessel within the stretch leaves a crossing patch.
    """
    n = len(half)
    course, first, count, step = stamps.course, stamps.first, stamps.count, stamps.step
    inside = np.flatnonzero(overlap)
    if len(inside) == 0:
        return np.zeros(n, dtype=bool)
    opens = np.r_[
        True, (inside[1:] != inside[:-1] + 1) | (course[inside[1:]] != course[inside[:-1]])
    ]
    run = np.cumsum(opens) - 1
    run_stamps = np.bincount(run)
    run_length = run_stamps * step[course[inside[opens]]]
    width = 2.0 * half[inside]
    arm = (
        cross_arm * np.sqrt(width * np.minimum(run_length[run], CROSSING_RUN_WIDTHS * width))
        - np.pi / 8.0 * width
    )
    arm_stamps = np.rint(arm / np.maximum(step[course[inside]], 1e-6)).astype(np.int64)
    in_run = inside - inside[opens][run]
    # an arm that comes out negative cuts the run back instead, never beyond its middle
    kept = (
        (arm_stamps >= 0)
        | ((in_run >= -arm_stamps) & (in_run <= run_stamps[run] - 1 + arm_stamps))
        | (in_run == run_stamps[run] // 2)
    )
    reach = np.maximum(arm_stamps, 0)[kept]
    centre = inside[kept]
    course_start = first[course[centre]]
    low = np.maximum(centre - reach, course_start)
    high = np.minimum(centre + reach, course_start + count[course[centre]] - 1) + 1
    covering = np.bincount(low, minlength=n + 1) - np.bincount(high, minlength=n + 1)
    return np.cumsum(covering)[:n] > 0


def _unassigned(
    stamps: _Stamps,
    x: np.ndarray,
    y: np.ndarray,
    half: np.ndarray,
    piece: np.ndarray,
    overlap: np.ndarray,
    p: dict,
    handover: float,
    disc: tuple[float, float, float] | None,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Which stamps the artery/vein labeller paints in the third colour, unassigned.

    What the experts of the HRF artery/vein labels did, as measured (``PARAMS``):

    - A trunk is unassigned on the disc, out to a distance from the disc centre that
      differs from vessel to vessel (``handover`` disc radii in the median, spread
      ``handover_sigma``).
    - Where an artery and a vein lie on each other (``overlap``) a stretch of both is
      unassigned (:func:`_crossing_stamps`).
    - A vessel thinner than ``d_typed_px`` cannot be typed by its own look. It takes the
      label of the place where it leaves its parent: a thin twig that leaves the
      unassigned trunk or a crossing patch stays unassigned over its whole length (a
      share ``stay_unassigned`` of them), and then so do its twigs.
    - A detached piece (``piece``) is left unassigned with probability
      ``detached_unassigned``, a thin side twig of an assigned vessel with probability
      ``undetermined_twig``.

    Returns the unassigned stamps; of those, the first ones of an undetermined twig,
    which lie in the stroke of its assigned parent and are not painted; and those that
    are unassigned for no other reason than a crossing.
    """
    n = len(x)
    course, first, count, step = stamps.course, stamps.first, stamps.count, stamps.step
    parent_stamp, depth = stamps.parent_stamp, stamps.depth
    n_courses = len(first)
    in_course = np.arange(n) - first[course]
    handover_draw = rng.standard_normal(n_courses)
    twig_draw = rng.random(n_courses)
    piece_draw = rng.random(n)
    stay_draw = rng.random(n_courses)

    at_crossing = _crossing_stamps(stamps, half, overlap, p["cross_arm"])
    # every stamp of a piece reads the draw of the stamp at which the piece was picked up
    unassigned = at_crossing | (
        (piece >= 0) & (piece_draw[np.maximum(piece, 0)] < p["detached_unassigned"])
    )
    by_another_rule = unassigned & ~at_crossing
    if disc is None:
        lead = np.zeros(n_courses, dtype=np.int64)
        starts_unassigned = np.zeros(n_courses, dtype=bool)
    else:
        from_disc = np.hypot(x - disc[0], y - disc[1]) / disc[2]
        reach = HANDOVER_GAIN * handover * np.exp(p["handover_sigma"] * handover_draw)
        # number of stamps of every course before the first one beyond its hand-over
        beyond = np.where(from_disc >= reach[course], in_course, count[course])
        lead = np.minimum.reduceat(beyond, first)
        starts_unassigned = from_disc[first] < reach

    thin = stamps.diameter[first] < p["d_typed_px"]
    whole = np.zeros(n_courses, dtype=bool)  # courses unassigned from end to end
    kept_lead = np.zeros(n_courses, dtype=np.int64)
    trim_px = np.zeros(n_courses)
    levels = np.arange(int(depth.max()) + 2)
    courses_outward = np.argsort(depth, kind="stable")
    course_level = np.searchsorted(depth[courses_outward], levels)
    stamps_outward = np.argsort(depth[course], kind="stable")
    stamp_level = np.searchsorted(depth[course][stamps_outward], levels)
    # from the roots outwards: a vessel reads the label of the place it leaves
    for level in levels[:-1]:
        these = courses_outward[course_level[level] : course_level[level + 1]]
        attached = parent_stamp[these] >= 0
        origin = np.maximum(parent_stamp[these], 0)
        origin_unassigned = np.where(attached, unassigned[origin], starts_unassigned[these])
        undetermined = (
            ~origin_unassigned
            & thin[these]
            & attached
            & (twig_draw[these] < p["undetermined_twig"])
        )
        # the twig of an unassigned twig stays unassigned whatever the share
        stays = (attached & whole[course[origin]]) | (stay_draw[these] < p["stay_unassigned"])
        whole[these] = (origin_unassigned & thin[these] & stays) | undetermined
        kept_lead[these] = np.where(origin_unassigned & ~thin[these], lead[these], 0)
        trim_px[these] = np.where(undetermined, half[origin], 0.0)
        level_stamps = stamps_outward[stamp_level[level] : stamp_level[level + 1]]
        of = course[level_stamps]
        ruled = whole[of] | (in_course[level_stamps] < kept_lead[of])
        unassigned[level_stamps] |= ruled
        by_another_rule[level_stamps] |= ruled
    in_parent_stroke = in_course * step[course] < trim_px[course]
    return unassigned, in_parent_stroke, at_crossing & ~by_another_rule


def _paint_crossings(
    artery: np.ndarray,
    vein: np.ndarray,
    col: np.ndarray,
    row: np.ndarray,
    half: np.ndarray,
    overlap: np.ndarray,
    is_artery: np.ndarray,
    p: dict,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray] | None:
    """The unassigned patches at crossings as the experts painted them: shaped like the
    overlap of the two strokes.

    Where an artery crosses a vein, a real label is unassigned on the exact overlap of
    the two strokes and a little beyond it along both, cut straight across each
    vessel, and further along the thinner one. A patch is painted here as every pixel
    of the thinner vessel within ``cross_arm_thin`` times its width of the overlap and
    every pixel of the wider vessel within ``cross_arm_wide`` times its width; in a
    share ``cross_swap`` of the patches the other way round.

    ``artery`` and ``vein`` are the native drawings; ``col``, ``row`` and ``half`` the
    pixel and the half width of every stamp; ``overlap`` marks the stamps whose centre
    is inside the stroke of the other kind, which tell the width of the two vessels at
    a crossing. Returns the patches and their surroundings, where the brush stamps that
    are unassigned for the crossing alone give way to them; None when no artery crosses
    a vein.
    """
    both = artery & vein
    rows = np.flatnonzero(both.any(axis=1))
    inside = np.flatnonzero(overlap)
    if len(rows) == 0 or len(inside) == 0:
        return None
    cols = np.flatnonzero(both.any(axis=0))
    box = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1))
    labelled, n_overlaps = ndimage.label(both[box], structure=np.ones((3, 3), dtype=bool))
    overlaps = np.zeros(both.shape, dtype=labelled.dtype)
    overlaps[box] = labelled
    # the overlap that every stamp lies in, and from the stamps the widths of its vessels
    of_stamp = overlaps[
        np.clip(row[inside], rows[0], rows[-1]), np.clip(col[inside], cols[0], cols[-1])
    ]
    size = n_overlaps + 1
    counts, widths = [], []
    for of_kind in (is_artery[inside], ~is_artery[inside]):
        count = np.bincount(of_stamp[of_kind], minlength=size)
        total = np.bincount(of_stamp[of_kind], half[inside][of_kind], size)
        counts.append(count)
        widths.append(2.0 * total / np.maximum(count, 1))
    crossings = np.flatnonzero((counts[0] > 0) & (counts[1] > 0))
    crossings = crossings[crossings > 0]
    if len(crossings) == 0:
        return None
    artery_width, vein_width = widths
    patches = np.zeros(both.shape, dtype=bool)
    surroundings = np.zeros(both.shape, dtype=bool)
    extents = ndimage.find_objects(overlaps)
    swapped = rng.random(len(crossings)) < p["cross_swap"]
    for k, swap in zip(crossings.tolist(), swapped.tolist()):
        artery_is_thinner = (artery_width[k] <= vein_width[k]) != swap
        long_arm, short_arm = p["cross_arm_thin"], p["cross_arm_wide"]
        artery_arm = (long_arm if artery_is_thinner else short_arm) * artery_width[k]
        vein_arm = (short_arm if artery_is_thinner else long_arm) * vein_width[k]
        around = (
            p["cross_arm"] * np.sqrt(artery_width[k] * vein_width[k]) * CROSSING_SURROUND_GAIN
            + CROSSING_SURROUND_PX
        )
        pad = int(np.ceil(max(artery_arm, vein_arm, around))) + 2
        window = tuple(
            slice(max(extent.start - pad, 0), min(extent.stop + pad, side))
            for extent, side in zip(extents[k - 1], both.shape)
        )
        distance = ndimage.distance_transform_edt(overlaps[window] != k)
        patches[window] |= (artery[window] & (distance <= artery_arm)) | (
            vein[window] & (distance <= vein_arm)
        )
        surroundings[window] |= distance <= around
    return patches, surroundings


def _paint_over(
    red: np.ndarray, blue: np.ndarray, artery_on_top: float, rng: np.random.Generator
) -> None:
    """Give every patch that is still both artery and vein to one of them, in place: one
    vessel is painted over the other, the artery with probability ``artery_on_top``."""
    both = red & blue
    rows = np.flatnonzero(both.any(axis=1))
    if len(rows) == 0:
        return
    cols = np.flatnonzero(both.any(axis=0))
    box = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1))
    patches, n_patches = ndimage.label(both[box], structure=np.ones((3, 3), dtype=bool))
    artery_wins = (rng.random(n_patches + 1) < artery_on_top)[patches]
    red[box] &= ~(both[box] & ~artery_wins)
    blue[box] &= ~(both[box] & artery_wins)


def draw_native(
    nodes: pd.DataFrame,
    frame: str = "01_h",
    seed: int = 0,
    params: dict | None = None,
    field: str = DEFAULT_FIELD,
    labels: bool = True,
) -> dict[str, np.ndarray]:
    """The label an expert would have drawn on the photograph ``frame``, at native
    resolution.

    Returns the boolean images "artery" and "vein" (2336 x 3504), every vessel that is
    drawn by its true kind, cut to the camera's field of view, and that field as "fov".
    With ``labels`` also the artery/vein label as its experts would have painted it,
    three images that share out the pixels of the drawing between them: "label_artery"
    (red), "label_vein" (blue) and "label_unassigned" (green).

    ``seed`` seeds the labeller's noise (where the visibility threshold drifts, which
    vessels are lost in the cup or let go before the rim, how the strokes wander and
    their edges wobble, where a trunk gets its colour); ``params`` overrides entries of
    ``PARAMS``; ``field`` chooses the field of view (:func:`native_fov`).
    """
    p = resolve_params(params)
    hand = _hand(frame, p, _given(params))
    fov = native_fov(frame, field)
    stream = [int(seed), zlib.crc32(frame.encode())]
    rng = np.random.default_rng(stream)
    drawing = {
        "artery": np.zeros(NATIVE_SHAPE, dtype=bool),
        "vein": np.zeros(NATIVE_SHAPE, dtype=bool),
        "fov": fov,
    }
    if labels:
        drawing.update({key: np.zeros(NATIVE_SHAPE, dtype=bool) for key in LABEL_KEYS})
    with np.errstate(all="ignore"):
        stamps = _stamps(nodes, frame, p["step_px"])
        if stamps is None:
            return drawing
        x, y = stamps.x, stamps.y
        n = len(x)
        # 1. how wide: the brush
        half = 0.5 * _stroke_width_px(stamps, p, hand)
        # 2. which stretches are seen: caliber against a threshold that drifts with
        # place, and the two places where a vessel that could be seen is not drawn
        piece = np.full(n, -1, dtype=np.int64)
        out_of_sight = np.zeros(n, dtype=bool)
        if p["d50_px"] > 0:
            rng_cup = np.random.default_rng(stream + [_CUP_STREAM])
            rng_rim = np.random.default_rng(stream + [_RIM_STREAM])
            out_of_sight = _lost_in_the_cup(nodes, stamps, p, rng_cup)
            out_of_sight |= _let_go_before_the_rim(stamps, p, frame, field, rng_rim)
            threshold, cell = _smooth_field(rng, NATIVE_SHAPE, p["vis_corr_px"])
            drift = ndimage.map_coordinates(
                threshold, [y / cell + 1.0, x / cell + 1.0], order=1, mode="nearest"
            )
            excess = (
                np.log(np.maximum(stamps.diameter, 1e-9))
                - np.log(hand.d50_px)
                - p["vis_sigma"] * drift
            )
            origin = stamps.parent_stamp
            in_parent = np.where(origin >= 0, half[np.maximum(origin, 0)], 0.0)
            drawn, piece = _trace(
                excess > 0,
                excess > np.log(p["pickup_ratio"]),
                stamps,
                p["gap_max_px"],
                p["min_dash_px"],
                # a shorter gap is closed by the round ends of the strokes beside it
                detach_px=p["w_usual_px"] + 1.0,
                hidden_px=in_parent if p["dash_from_edge"] else np.zeros(len(origin)),
            )
        else:
            drawn = np.ones(n, dtype=bool)
        # 3. where the stroke lies: that of a wide vessel wanders about the vessel
        if hand.wander_px > 0:
            rng_wander = np.random.default_rng(stream + [_WANDER_STREAM])
            wander = _stroke_wander(half, p, hand.wander_px, rng_wander)
            x, y = _moved_sideways(stamps, x, y, wander)
        # 4. how ragged: each edge of the stroke wobbles on its own along the vessel
        if hand.jitter_px > 0:
            corr = p["edge_corr_px"] / p["step_px"]
            left = _edge_wobble(rng, n, corr, hand.jitter_px)
            right = _edge_wobble(rng, n, corr, hand.jitter_px)
            if hand.slow_px > 0:
                rng_slow = np.random.default_rng(stream + [_SLOW_WOBBLE_STREAM])
                corr = p["edge_slow_corr_px"] / p["step_px"]
                left = left + _edge_wobble(rng_slow, n, corr, hand.slow_px)
                right = right + _edge_wobble(rng_slow, n, corr, hand.slow_px)
            x, y = _moved_sideways(stamps, x, y, 0.5 * (left - right))
            half = np.maximum(half + 0.5 * (left + right), np.minimum(half, 1.0))
        margin = 40
        keep = (
            drawn
            & ~out_of_sight
            & (x > -margin)
            & (x < NATIVE_SHAPE[1] + margin)
            & (y > -margin)
            & (y < NATIVE_SHAPE[0] + margin)
        )
        is_artery = stamps.vtype == ARTERY
        for key, vessel_type in (("artery", ARTERY), ("vein", VEIN)):
            chosen = keep & (stamps.vtype == vessel_type)
            drawing[key] = _stamp(NATIVE_SHAPE, x[chosen], y[chosen], half[chosen]) & fov
        if not labels:
            return drawing
        # 5. which colour: the artery/vein labeller
        rng_label = np.random.default_rng(stream + [_LABEL_STREAM])
        col = np.clip(np.rint(x).astype(np.int64), 0, NATIVE_SHAPE[1] - 1)
        row = np.clip(np.rint(y).astype(np.int64), 0, NATIVE_SHAPE[0] - 1)
        overlap = np.zeros(n, dtype=bool)
        if hand.crossings_green:
            overlap = keep & np.where(
                is_artery, drawing["vein"][row, col], drawing["artery"][row, col]
            )
        unassigned, in_parent_stroke, for_crossing_alone = _unassigned(
            stamps,
            x,
            y,
            half,
            piece,
            overlap,
            p,
            hand.handover,
            _disc(nodes, stamps, frame, p),
            rng_label,
        )
        chosen = keep & unassigned & ~in_parent_stroke
        painted = None
        if hand.crossings_green and p["cross_arm_thin"] > 0:
            rng_crossing = np.random.default_rng(stream + [_CROSSING_STREAM])
            painted = _paint_crossings(
                drawing["artery"],
                drawing["vein"],
                col,
                row,
                half,
                overlap,
                is_artery,
                p,
                rng_crossing,
            )
        if painted is not None:
            # a crossing is painted in the shape of the overlap, not with the brush
            chosen &= ~(for_crossing_alone & painted[1][row, col])
        green = _stamp(NATIVE_SHAPE, x[chosen], y[chosen], half[chosen]) & fov
        if painted is not None:
            green |= painted[0] & fov
        red, blue = drawing["artery"] & ~green, drawing["vein"] & ~green
        _paint_over(red, blue, p["artery_on_top"], rng_label)
        drawing.update(label_artery=red, label_vein=blue, label_unassigned=green)
    return drawing


def render(
    nodes: pd.DataFrame,
    frame: str = "01_h",
    seed: int = 0,
    params: dict | None = None,
    return_native: bool = False,
    field: str = DEFAULT_FIELD,
    labels: bool = True,
) -> dict[str, np.ndarray]:
    """Working-resolution images of a node table as an HRF expert mask would show it.

    Returns the boolean images "all", "artery" and "vein" (584 x 876), cut to the
    camera's field of view, and that field as "fov". "artery" and "vein" hold every
    vessel that is drawn by its true kind. With ``labels`` three more, the picture as the
    experts of the artery/vein labels would have painted it, in the convention of
    :func:`real_artery_vein`: "label_artery" (red or green), "label_vein" (blue or
    green) and "unassigned" (both: what a picture shows green); :func:`label_display`
    draws them. ``return_native`` adds the native drawings as "native_artery",
    "native_vein" and "native_fov" (and "native_label_artery", "native_label_vein" and
    "native_label_unassigned", which share out the pixels between them). The other
    arguments are those of :func:`draw_native`.
    """
    native = draw_native(nodes, frame, seed, params, field, labels)
    fov = working_fov(frame, field)
    images = {
        "all": reduce(native["artery"] | native["vein"]) & fov,
        "artery": reduce(native["artery"]) & fov,
        "vein": reduce(native["vein"]) & fov,
        "fov": fov,
    }
    if labels:
        unassigned = native["label_unassigned"]
        images["label_artery"] = reduce(native["label_artery"] | unassigned) & fov
        images["label_vein"] = reduce(native["label_vein"] | unassigned) & fov
        images["unassigned"] = images["label_artery"] & images["label_vein"]
    if return_native:
        images.update({f"native_{key}": image for key, image in native.items()})
    return images


def rendered_artery_vein(
    nodes: pd.DataFrame,
    frame: str = "01_h",
    seed: int = 0,
    params: dict | None = None,
    field: str = DEFAULT_FIELD,
) -> tuple[np.ndarray, np.ndarray]:
    """The artery/vein label of a node table as :func:`real_artery_vein` returns a real
    one: artery and vein at working resolution, an unassigned pixel in both. The
    arguments are those of :func:`render`."""
    images = render(nodes, frame, seed, params, field=field)
    return images["label_artery"], images["label_vein"]


def unassigned_share(artery: np.ndarray, vein: np.ndarray) -> float:
    """Share of the vessel pixels of an artery/vein label (real or rendered, an
    unassigned pixel in both images) that are unassigned."""
    total = int((artery | vein).sum())
    return float((artery & vein).sum() / total) if total else float("nan")


# ----------------------------------------------------------------------------
# pictures
# ----------------------------------------------------------------------------
def to_display(binary: np.ndarray, fov: np.ndarray) -> np.ndarray:
    """A vessel image as a picture: black vessels on white inside the field of view,
    mid-grey outside it (uint8)."""
    image = np.full(binary.shape, 255, dtype=np.uint8)
    image[binary] = 0
    image[~fov] = OUTSIDE_FIELD_GREY
    return image


def av_display(artery: np.ndarray, vein: np.ndarray, fov: np.ndarray) -> np.ndarray:
    """Artery and vein images as one picture: arteries red, veins blue, pixels of both
    green, on white inside the field of view and mid-grey outside it (uint8 RGB). In a
    label, real or rendered, the pixels of both are what the expert left unassigned."""
    image = np.full(artery.shape + (3,), 255, dtype=np.uint8)
    image[vein] = VEIN_RGB
    image[artery] = ARTERY_RGB
    image[artery & vein] = BOTH_RGB
    image[~fov] = OUTSIDE_FIELD_GREY
    return image


def label_display(
    images: Mapping[str, np.ndarray], fov: np.ndarray | None = None
) -> np.ndarray:
    """The artery/vein label of a rendering (:func:`render`) as a picture, drawn exactly
    as the label of a real eye is (``av_display(*real_artery_vein(frame), fov)``):
    arteries red, veins blue, unassigned green. ``fov`` replaces the field of view of
    the rendering, for example by the field that several pictures share."""
    field = images["fov"] if fov is None else fov
    return av_display(images["label_artery"] & field, images["label_vein"] & field, field)


def save_image(array: np.ndarray, path: str | Path, scale: int = 2) -> None:
    """Write a picture as an image file, every pixel enlarged to ``scale`` x ``scale``."""
    image = Image.fromarray(np.ascontiguousarray(array))
    if scale != 1:
        image = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
    image.save(path)
