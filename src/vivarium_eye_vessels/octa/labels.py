"""Labels of the OCTA instrument: what a shot shows of the vessels that it was made of.

A picture of the instrument comes with its truth. ``labels(scene, shot)`` gives, for one
scan of a scene (:mod:`~vivarium_eye_vessels.octa.acquire`), a dictionary of arrays on
the grid of the exported picture: where the lumens of the network lie, where their axes
run, where the avascular zone is, how much of all that the scan can show, what the
graders of a public label set would have marked, and where the scan left its marks.

    shot = acquire(scene, seed)
    made = labels(scene, shot)
    made["lumen_superficial"]           # share of every pixel over lumen in the slab
    made["centreline_deep"]             # lumen diameter on lines one pixel wide, um
    made["visible_superficial"]         # the most that the scan can show of the slab
    made["policy_thin"]                 # the label of one public set, by its record
    made["displacement_um"]             # how far every A-scan read from its place
    labels(scene, shot, fine=True)["lumen_all_fine"]         # four times finer
    LABELS["visible_<slab>"]["definition"]

**The principle.** A label is drawn from the truth of the simulation and never detected
in the picture. The exact labels are geometry: the lumens and the axes of the network,
with the occupancy and the slab bounds that the picture was made with, where the scan
read them. ``visible`` is the truth less what this scan cannot show: it compares the
value that the picture is expected to have at a place, which is a function of the
network, the scene, the settings of the scan and its record and never of the noise that
was drawn, with the level below which a picture hides a vessel. A policy label is the
truth, chosen and drawn as the graders of one public label set choose and draw. Its
rule may read the expected picture value, the level of a place and, where it says so,
the mean and the spread of the grey of the picture, to choose among true vessels and to
give a stroke its width; it marks no pixel that no true vessel explains. A rule that
reads a picture and nothing else is no label of this module. The labels of where the
scan left its marks are the maps of its record.

**Grids.** A label is first a map on the fine grid of the field, four fine pixels to an
A-scan in each axis. A share (``float32``, 0 to 1) is reduced to the picture by the
mean of the sixteen fine pixels of each A-scan, and a truth value is that mean at or
above one half; where a preset exports another number of pixels than it has A-scans,
the reduced map is resampled bilinearly. With ``fine=True`` such a label is returned on
the fine grid as well, under ``<name>_fine``. A line, a stroke and a calibre are drawn
on the grid of the picture itself: each piece of the network between its two ends, by
:func:`~vivarium_eye_vessels.octa.raster.lines` and
:func:`~vivarium_eye_vessels.octa.raster.strokes`. Lines are thinned to one pixel once
all pieces are drawn (``skimage.morphology.skeletonize`` with the method "lee", which
keeps the free end of a line that runs along a diagonal); where several vessels cross
in one place, a thinning that breaks no line can leave a block of two by two pixels.
These labels, the kinds, the policy labels and the maps of the record have no fine
form. Row 0 of a label is the superior edge and column 0 has the smallest x, as in the
picture.

**Through the scan.** A label lies where the picture has what it marks. An A-scan that
the movement of the eye displaced read the eye beside its own place: with the shift
(sx, sy) that the record of the shot holds for it (``shift_px`` of each volume, whole
fine pixels) it read sx fine columns to the right of its place and sy fine rows above
it, and so does each of its sixteen fine pixels in a label. The B-scans of the first
volume are the rows of a picture and those of the second its columns; a strip of the
merged picture displaces both alike. What an A-scan read there is what the picture was
made of: the lumens at the displaced place, in the depth cells that the slab has at the
A-scan where it stands in the picture. The bounds of a slab do not follow a displaced
B-scan, in the labels as in the acquisition; the software of a device finds the layers
in the B-scan as it was taken.

- A share of a device with two volumes is the mean of the two maps, each as its volume
  read it. The zone of a slab is grown through the tissue that this mean leaves free,
  and the inside of an outline is what one half of the volumes or more have inside.
- A line, a stroke and a calibre do not average: they are drawn as the first volume
  read. The picture is drawn part by part, a part being the A-scans that the first
  volume read with one shift: in each the pieces are drawn displaced as the part shows
  them, and the part holds what falls on its own pixels. So a line breaks where the
  picture breaks, and a piece that two parts show is drawn in both. The lines are
  thinned when all parts are drawn, and the thinning can take the last pixel of a
  line that ends at a break. A piece reaches a slab in a part by the cells of the slab
  at the A-scan that shows its middle there. ``doubling_um`` says where the second
  volume read another place than the first: there a picture shows a vessel twice, a
  line follows the first, and the kind of a pixel is that of the vessel which the
  first volume has there or nearest.
- A scan in which no A-scan is displaced has one part, which is drawn as the eye lies. In a
  scan with a drift of the eye the parts are many, and most are one B-scan wide or a few; in
  one that has seams alone they go from seam to seam. They are the same labels: every pixel of
  a line has the piece that the first volume has there, and a vessel across the B-scans is
  drawn as jagged as the picture shows it. How many parts a picture has costs little time: all
  of them are drawn at once, each piece in the window of each part that can show it.
- Between two rows that the drift alone set apart a picture does not break, and no line does.
  A seam counts as a step of the drift here: no list of the record names either, and a step of
  an A-scan or more breaks a line, whichever of the two it is of. Where the walk leaves out
  fine rows of the eye, fewer than an A-scan has, no A-scan reads them, though the beam of
  both rows covers them: they belong to the nearer of the two rows, for a line, a stroke and a
  calibre and for a piece that is asked where the scan shows it. And in a picture with more
  pixels than A-scans, which is resized from them, a line goes on from where the one row shows
  it to where the next one does. Where an event or a strip begins or ends, by the lists of the
  record, nothing is joined: what is left out there is on no row.

For the displaced A-scans the depth cells are laid under the beam again, in the parts
of the fine grid that they read, as the acquisition does it; the other A-scans have
what the scene keeps for the beam of the shot. A volume that is mostly displaced
(:func:`~vivarium_eye_vessels.octa.acquire.mostly_displaced`) reads the whole grid once,
every A-scan at its place, and the scene keeps nothing of it.

**The labels** (``LABELS`` has the type, the unit and the definition of each; in a name
``<slab>`` stands for the name of a slab and ``<n>`` for a bed, 0 to 4):

- ``lumen_<slab>``: the share of the pixel over lumen in the slab. A vessel is in the
  label of every slab that its lumen reaches, also where no A-scan sees it there.
  ``lumen_artery``, ``lumen_vein``, ``lumen_capillary``, ``bed_<n>`` and ``no_flow`` are
  the same for the pieces of one kind, of one bed and for those whose blood is at rest,
  at every depth.
- ``calibre``: the lumen diameter of the widest vessel whose lumen holds the centre of
  the pixel. ``centreline_<slab>``: the lumen diameter on the centre lines of the
  vessels whose lumen reaches the slab, and ``centreline_kind`` the kind on the centre
  lines of all vessels; where lines meet the widest vessel has the pixel.
- ``zone_<slab>``: the avascular zone of the slab, grown from the centre of the fovea
  through the tissue that is free of lumen. ``zone_outline``: the inside of the outline
  that the network gives for its zone.
- ``visible_<slab>``: the vessels of the slab whose ridge is expected to stand above
  the level that hides a vessel in this scan, each as wide as its expected
  cross-section is at half height: the most that the scan can show of the slab. It is of
  the picture before its display, and runs through a dark stretch of a vessel as somebody
  who traces the vessel does.
  ``visible_kind_<slab>`` is the kind of the vessel there and ``zone_visible_<slab>``
  the zone that those vessels leave open. None of the three is what a grader draws of a
  picture, who marks less: the labels that imitate a grader are those of the policies.
- one label for every policy, under the name of the policy.
- ``replica_<slab>``, ``replica_left_<slab>`` and ``removed_flow_<slab>``, for the slabs
  of which the shot has a picture, and ``bright_lines``, ``dark_lines``, ``blink``,
  ``displacement_um``, ``doubling_um`` and ``reflectance_log10``: where the copy of a
  vessel above a slab stood over it, before and after the removal of projections,
  where the removal took flow away, and what the movement of the eye, a blink and the
  reflectance did at every A-scan. Each is a map of the record of the shot on the grid
  of the picture, where the acquisition says how it is made.

Where a label asks which vessel a pixel belongs to, the answer is the widest piece
whose lumen holds the centre of the pixel or whose centre line passes through it, and
for a pixel that no piece has, the piece of the nearest pixel that one has. A pixel
inside a wide lumen is therefore that of the wide vessel, also where a capillary
crosses it.

A piece reaches a slab when, at the A-scan that holds its middle, one of the depth cells
of its lumen belongs to the slab. A piece that is too thin to be drawn is in no label.
The lumen diameter of a label is that of the network; where a lumen lies is decided
with the radius that is drawn, as in the picture.

**What a scan can show.** For a slab, on the fine grid, under the beam of the shot: c,
the largest noise-free signal over the cells of the slab that an A-scan sees, and n,
the looks that it sees there, are worked out for every volume as the acquisition works
them out at the A-scans, where the A-scans of the volume read. The expected picture
value is e, the mean over the volumes of c times the expected largest of n looks
(:func:`~vivarium_eye_vessels.octa.presets.looks_gain`, by the law of a look of the
preset and with the speckle that the slab has in the scan, read from a table at steps of
0.05 looks: up to ``looks_max``, or, for a preset that sees more than 16 looks, as far as
the scan sees looks) and times what the scan leaves of the flow of the volume at the
A-scan, over the unit V that belongs to that speckle, smoothed as the picture is. What a
scan leaves of the flow is the factor that the composition applies for its reflectance
(:func:`~vivarium_eye_vessels.octa.compose.flow_factor`, with the reflectance that the
record holds), the gain of the dark line of the B-scan, and nothing in a B-scan that a
blink took.

Twenty-three forms of a preset act on a label. Three of them lie in what every slab goes by:
the static noise of a zone (``thin_power``, ``skew``) is in the level that hides a vessel, and
the curve and the gain of the display (``shoulder``, ``gain_rule``) in the greys that a policy
asks for. Six more act on every slab. Under a preset with an ``uneven`` the signal of a small
vessel that reaches down into the slab ``deep`` is the share of it that the vessel gives
(:func:`~vivarium_eye_vessels.octa.uneven.shares`), as in a scan. Where a preset has ``gaps``,
the signal of a cell in c is what they leave of it in the mean of all scans, 1 - (1 -
``left``) x the share of all places that lie in a gap there
(:func:`~vivarium_eye_vessels.octa.acquire.share_in_gaps`, with the looks of blood that the 3
x 3 A-scans about a place have in the eye), and never where the gaps of this scan lie. So a
label goes on where the picture has a gap; and a vessel of which the gaps take so much that
its mean lies below the level is not in the label, though it can stand above the level between
its gaps. The drift of the eye (``drift_um``) and its seams (``seam_rate``) act on where the
A-scans read, as every displacement does. With a ``smooth_across`` e is smoothed across the
rows as the picture is, and under a preset with a ``sharpness`` the share of it that the scan
spread, by the map in the record of the shot, lies over the places about each
(:func:`~vivarium_eye_vessels.octa.acquire.spread_out`): where a scan is not sharp a fine
vessel can lie below the level and is then not in the label. How alike the speckle of
neighbouring B-scans is (``speckle_across``) is of the speckle, a fluctuation, and moves no
label but the maps that are taken from the record of the scan as they are
(``replica_<slab>``, ``replica_left_<slab>``, ``removed_flow_<slab>``), which have the
speckle.

Under a preset with a ``speckle_below`` a slab that does not begin at the inner surface has
a speckle of its own, and with it a unit V of its own
(:func:`~vivarium_eye_vessels.octa.presets.speckle_of_slab`): e is taken with the two, as
the scan has them. What lies above such a slab is expected with the speckle of the slab
that shows it; the tail of it, with which the removal compares a vessel, with that of the
slab in which the tail lies.

With ``removal_loss`` a slab from which the device removes projections, and which has a
tail in the scan, is expected with what is left of its flow
(:func:`~vivarium_eye_vessels.octa.compose.lost_to_removal`). The expected picture value e
is multiplied by

    1 - ``removal_loss`` x min(a, 1)

with a the expected value of the cells above the slab at the same place, over V, as the slab
above shows them. So a vessel is expected to be dimmer where it crosses under another: a thin
vessel that stands a little above the noise beside the crossing can be below it there, and is
then not in the label. The label takes the share of the expected value for the expected share.
Scans lose less than that in the mean where the vessel above stands above V at some A-scans
and below it at others, as the plateau of a wide vessel does. With a ``removal_power`` min(a,
1) stands under that power, and with a ``removal_reach_um`` a is the mean of the expected
value about the place (:func:`~vivarium_eye_vessels.octa.compose.above_about`). Under a preset
with a ``removal_noise`` the level of the noise there is what the removal leaves of it
(:func:`~vivarium_eye_vessels.octa.compose.noise_after_removal`), by the same a and, with a
``removal_noise_near``, by the expected flow of the slab about the place, and under one with a
``noise_beside_flow`` that level is multiplied as the noise is
(:func:`~vivarium_eye_vessels.octa.compose.rise_beside_flow`), by the expected flow of the
slab about the place before it loses any.

``removal_grey`` is the grey that the removal leaves in such a slab
(:func:`~vivarium_eye_vessels.octa.compose.grey_of_removal`), taken of the same a, times
the weight of the tail over ``tail_weight`` where tails go by the calibre, and under a
preset with a ``removal_near`` times the share that the slab has of it by its own expected
flow about the place (:func:`~vivarium_eye_vessels.octa.compose.share_of_own_flow`). It lies
under a vessel and beside it alike, so it changes neither how far a ridge stands above its
ground nor how wide a vessel is at half its height: e is without it, and ``seen`` and
``visible`` below ask for what stands on it. Two things that hang on the display it does
change. The black of the shot hides less of a vessel that stands on a grey. And where a
policy goes by the grey levels of the display (the unit "sd", and ``grey``), a vessel has
that of its value and of the grey under it together. The white is asked of no vessel, on a
grey as elsewhere: where a ground is shown at the white, no vessel can be told from it in
the picture, and the label has the vessel. What comes back of the lost flow under a preset
with a ``removal_even`` (:func:`~vivarium_eye_vessels.octa.compose.back_from_removal`), by the
expected flow about the place, is a grey like it and is added to it.

``removal_haze`` is the soft grey of such a slab about the places at which the scan shows
vessels above it (:func:`~vivarium_eye_vessels.octa.compose.haze_of_removal`), taken of the
same a, with the share of a ``removal_near`` as the other; and ``foot_grey`` is that about
the feet of the venules that rise from it
(:func:`~vivarium_eye_vessels.octa.compose.grey_at_feet`). A ``veil`` is the faint grey ground
of such a slab in patches (:func:`~vivarium_eye_vessels.octa.compose.grey_in_patches`), which
a label takes without the grain that a scan has. To a label they are greys like that
of the removal, and they are added. What goes by the flow or the vessels about a place, the
haze, what comes back of a loss, the shares of a ``removal_near`` and of a
``removal_noise_near`` and the rise of a ``noise_beside_flow``, is taken at the
A-scans, as in a scan.

The level theta is what hides a vessel at a place: the level that the static noise of
the slab stays below there in 97.5 of 100 scans, and not below one grey level above the
black of the shot, before its display gain. A grey that the removal leaves takes from
that second level as much of the black as it covers, so that one grey level of the
display is left where it covers all of it. The level of the noise is that of the
composition (:func:`~vivarium_eye_vessels.octa.compose.static_noise`, with a number in
the place of each of its random fields), for the background setting and the reflectance
of the scan as the record of the shot has them; a fine pixel has the level of its
A-scan, and a B-scan that a blink took has no noise. The ridge of a pixel is e at the
nearest pixel of a centre line of the slab, the lines as the first volume read them.
With g the flow gain of the slab,

    seen     g x ridge >= theta, and in a slab from which the device removes
             projections also ridge > what the removal compares it with: the residue
             times the weight of the tail times the tails setting of the scan times
             the expected value of the cells above the slab at the same place, with the
             speckle of this slab
    visible  seen and g x e >= max(theta, 0.5 x g x ridge)

so a vessel is in the label if its ridge is expected to stand above the level, and as wide as
its expected cross-section is at half height. Under a shadow that takes the expected value of
a vessel below the level, the vessel is not visible, and no policy that asks whether a vessel
is seen draws it. The weight of the tail is that of the composition
(:func:`~vivarium_eye_vessels.octa.compose.tail_weights`): one number, or by the calibre of
the vessel above, which a volume reads through its shifts; for a scan with displaced A-scans
it is the mean over the volumes. The label does not follow what the software of a device takes
away after the composition (row offsets, by either ``row_offset_rule``, a local background,
whether of the picture as it is, held at ``background_most`` or above ``background_from``, the
wide background of ``background_wide``, and those of a slab without its projections,
``removal_background`` and ``removal_wide``), nor the bright lines of a scan, which lift
tissue and vessel towards free flow alike and are marked by ``bright_lines``. So a pixel of
the label can be black in the exported picture; how many are, the row of every scan of a data
set says (``visible_black_<slab>``). The level is not taken below a thousandth of V. That
floor is for the shots in which one grey level above the black is no level above 0: where the
black of a shot lies a grey level or more below 0, which the black shift of a scan can bring
about, and where the white of a display lies next to its black. Without it a vessel whose
blood is at rest would stand at its level there, and the ratio of a ridge to its level could
not be read.

The labels read the record of a shot and none of its noise, but for a policy with a level
in the unit "sd", as ``policy_all``: the mean and the spread of its picture hold the noise,
the gaps and the backgrounds of the scan, and move the label at its edge. Two scans of a scene with
the same settings have the same labels, but for what the seed of a scan puts into its
record: what moved in it, where the shadows of its floaters lie and, on a device that
sets its white for every picture, that white. The three masks of where a tail acted
are events of one scan, noise included, and the acquisition makes them.

**Policies are data.** A :class:`Policy` is a record of words and numbers that says
which vessels the graders of one label set mark and how they draw them, and the code
that draws reads nothing else of a policy: no function of this module knows a policy by
its name. ``POLICIES`` holds the numbers of five, ``POLICY_EVIDENCE`` says of every
number of each where it comes from, and ``labels(..., policies={"mine": record})`` draws
any other record. A record is read in five steps:

1. *Candidates*: the pieces of the ``kinds`` named that reach the ``slab``; with
   ``drawn_only`` those of the drawn vessels alone.
2. *Vessels*: with ``whole`` the candidates are grouped into whole vessels. A piece of
   a bed belongs to its ``strand``. A drawn vessel has no name in a network: it is the
   chain of drawn pieces between two nodes at which other than two drawn pieces meet,
   a fork or an end. Two pieces meet at a node where both have its number in the node
   table, which a scene carries for every piece (``Pieces.nodes``): two nodes that lie
   at one place are two. Pieces of the beds that hang on a node end no chain, and a
   chain that leaves what the scene holds ends there.
3. *Choice*: ``lumen_um``, a least lumen diameter; then ``seen``: the level of the
   vessel in units of the noise is at least 1, and in a slab with removal the clause of
   the removal holds along more than half of its length; then ``level``, in its unit.
   The level of a piece is g x e / theta at the fine pixel that holds its middle, and
   that of a whole vessel the mean over its pieces in the field, weighted by their
   lengths in the plane; its lumen is the median over those pieces. In the unit "sd" the
   level is the grey level that the display of the shot gives g x e, with the grey that
   the removal of projections leaves there, in standard deviations of the grey of the
   picture of the slab above its mean: two numbers of the picture as it was drawn, and
   nothing else of it. In a scan with displaced A-scans a piece is asked where the first
   volume shows its middle, at its own place if it is shown there, and on the nearer row
   if the middle lies between two that the drift set apart; a piece that no A-scan shows
   is not in the field. A policy that keeps or drops whole vessels asks the whole
   vessel, also of what a scan took away in places: a vessel that is seen along most of
   its course is drawn through a dark line, the band of a blink or a shadow as it is
   drawn through the dark stretches that the speckle leaves, where a policy that asks
   piece by piece, or pixel by pixel as the drawing "expected" does, marks nothing.
4. *Drawing*: "line", the pixels of the thinned centre lines of the slab whose piece
   was chosen; "stroke", the chosen pieces as strokes, a piece of the lumen d drawn
   max(1, sqrt(w0^2 + (a d)^2) / pixel - margin) pixels wide; "expected", the pixels
   that are seen and stand at ``expected_level`` of their ridge or more (or, with
   ``grey``, at that grey level of the display or more), where they belong to a chosen
   piece. ``ring_um`` keeps the pixels outside ``zone_visible_<slab>`` and within that
   distance of it.
5. *Added policies*: what the policies of ``add`` choose, each by its own record, is
   drawn with the rest, as this policy draws.

Two numbers of ``policy_all``, ``level`` and ``expected_level``, were chosen so that it
marks as large a share of a picture under ``plex_3mm_export``, in lines as long and as
wide, as the rater of 21 regions of another device. The four other rules have not been
fitted for this chain: they are start values. The cut and the width curve of
``policy_large`` are those of a calibration that was made for the pictures of another
renderer; ``CALIBRATIONS`` holds the calibrations that were run for pictures of this
chain, and it is empty.

**What is refused.** ``labels`` raises ``ValueError``, with a sentence that names the
entry, for what is no scene and no shot, for a shot that is no scan of the scene (of
another preset or one with other numbers, of a field about another centre, of another
eye or of other vessels: :func:`~vivarium_eye_vessels.octa.acquire.check_shot`), for a
slab that the preset does not have, and for a preset or a beam with a filter that an
acquisition does not take either: a smoothing of more than 256 pixels of the picture, or
a beam with a sigma of more than 256 fine pixels. It refuses a shot whose record does
not say what happened in its scan as an acquisition writes it: without the shifts, the
events and the blinks of every volume of the preset, without the strips of the merged
picture or without one of its maps, with a shift that reads beyond the fine grid of the
scene, and with lists of dark lines and blinks that say another thing than its maps, for
then the labels would lie beside the picture without a word. Of the policies it refuses
one that is no record or stands under the name of another label, one whose slab was not
asked for, one that adds a policy that was not given, one whose stroke is wider than the
picture, one that counts its level in standard deviations of a picture that the shot
does not have, one that keeps or drops whole vessels in a network whose pieces of the
beds have no strand, and every policy in a scene of a network from before the exchange
format had a version.

Lengths are um unless a name ends in ``_mm`` or ``_px``; a level of brightness is in
units of V, the level at which a picture shows the plateau of its wide vessels.
"""

from __future__ import annotations

import functools
import math
import re
from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from numbers import Integral, Real
from typing import Any, NamedTuple, TypeVar

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.morphology import skeletonize

from vivarium_eye_vessels.octa import compose, raster
from vivarium_eye_vessels.octa.acquire import (
    FAST_AXES,
    GAP_REACH_CELLS,
    Shot,
    _along_b_scans,
    beam_sigmas_px,
    beam_um,
    cell_in_parts,
    cell_under_beam,
    check_shot,
    ends_of_filter,
    gain_of_picture,
    grey_levels,
    looks_seen,
    mostly_displaced,
    parts_to_lay_again,
    share_in_gaps,
    spread_out,
)
from vivarium_eye_vessels.octa.presets import (
    _MOST_SIGMA_PX,
    Preset,
    looks_gain,
    plateau_gain,
    speckle_of_slab,
)
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import (
    A_SCANS_BEYOND,
    FINE_PER_A_SCAN,
    Scene,
)
from vivarium_eye_vessels.retina import interchange

# The surface from which a slab takes every depth cell above its top as well.
_INNER_SURFACE = "ILM"
# Where the beam finds less lumen than this in a cell, the lumen there has no looks.
_LEAST_LUMEN = 1e-6
# The gain of the looks is read from a table at steps of this many looks. For a preset
# that sees no more looks than the second number the table reaches ``looks_max``, and
# for one that sees more, as far as the A-scans of a shot see looks.
_GAIN_STEP = 0.05
_LOOKS_TABLED = 16.0
# A fine pixel is free of lumen where less than this share of it lies over lumen.
_FREE_BELOW = 0.25
# What is taken from the edge of the free tissue before the zone is grown from the
# fovea, um: for the zone of the network, and for the zone that a picture shows.
_ZONE_EROSION_UM = 15.0
_VISIBLE_ZONE_EROSION_UM = 30.0
# A vessel is drawn as wide as its expected cross-section is at this share of its ridge.
_HALF_HEIGHT = 0.5
# The level of the static noise at a place is the value that it stays below in this
# share of the scans.
_NOISE_SHARE = 0.975
# The level that hides a vessel is not taken below this, in units of V: one grey level
# above the black of a shot is 0 or less where that black lies below 0.
_LEAST_LEVEL_V = 1e-3
# The kinds of vessel, the units of a level and the ways of drawing that a policy names.
_KINDS = tuple(interchange.KIND_NAMES)
_LEVEL_UNITS = ("noise", "sd")
_DRAWINGS = ("line", "stroke", "expected")
# The maps and the lists of the record of a shot that say what moved in its scan, and
# how far two numbers of them may lie apart that say the same thing: a list holds a
# gain as it was drawn, a map as a 32-bit number.
_OF_THE_MOTION = ("volumes", "rise", "line_gain", "blink", "displacement_um", "doubling_um")
_SAME_GAIN = 1e-5
# A line is drawn with the pieces that can reach a part of a picture: those whose box,
# grown by this many pixels, meets it.
_BESIDE_A_LINE_PX = 1.0
# The pairs of a piece and a band of rows of a picture that are asked at a time whether
# the band can show the piece.
_PAIRS_AT_A_TIME = 1 << 20

_Made = TypeVar("_Made")
_Blood = TypeVar("_Blood")


# ----------------------------------------------------------------------------
# the data dictionary of the labels
# ----------------------------------------------------------------------------
_SHARE = "share of the pixel, 0 to 1"
_TRUTH = "True or False"
_EACH_SLAB = "each slab that was asked for: its name stands for <slab>"
_EACH_PICTURE = (
    "each slab that was asked for and of which the shot has a picture: its name stands "
    "for <slab>"
)
_NO_SLAB = "none: one array for all depths"
_IN_THE_SLAB = (
    "A piece reaches a slab when, at the A-scan that holds its middle, a depth cell of "
    "its lumen belongs to the slab."
)
_OF_THE_RECORD = (
    "A map of what happened in this scan, taken from the record of the shot: one value "
    "for every A-scan."
)


def _entry(dtype: str, unit: str, slabs: str, fine: bool, definition: str) -> dict[str, str]:
    """One entry of ``LABELS``."""
    return {
        "dtype": dtype,
        "unit": unit,
        "definition": definition,
        "slabs": slabs,
        "fine": "yes" if fine else "no",
    }


# For every label its type, its unit, its definition, the slabs that it exists for and
# whether it has a form on the fine grid (``<name>_fine``, of the same type). In a name
# ``<slab>`` stands for the name of a slab of the preset, ``<n>`` for a bed, 0 to 4, and
# ``<policy>`` for the name under which a policy was given. The labels of the policies
# of ``POLICIES`` are entered below that table, each under its own name.
LABELS: dict[str, dict[str, str]] = {
    "lumen_<slab>": _entry(
        "float32",
        _SHARE,
        _EACH_SLAB,
        True,
        "How much of the pixel lies over lumen in the slab: the largest cover of a "
        "depth cell of the slab, with the lumens and the slab bounds that the picture "
        "is made with. A vessel is in the label of every slab that its lumen reaches, "
        "also where no A-scan sees it there.",
    ),
    "lumen_artery": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of an artery (kind 1), at any depth.",
    ),
    "lumen_vein": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a vein (kind 2), at any depth.",
    ),
    "lumen_capillary": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a capillary (kind 3), at any depth.",
    ),
    "bed_<n>": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a vessel of the bed <n>, at any "
        "depth: 0 the bed of the nerve fibre layer, 1 the superficial, 2 the "
        "intermediate and 3 the deep bed, 4 a vessel between beds.",
    ),
    "no_flow": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a vessel whose blood is at rest "
        "(a speed of exactly 0), at any depth. Such a vessel gives no signal.",
    ),
    "calibre": _entry(
        "float32",
        "um",
        _NO_SLAB,
        False,
        "The lumen diameter of the widest vessel whose lumen holds the centre of the "
        "pixel; 0 outside every lumen.",
    ),
    "centreline_<slab>": _entry(
        "float32",
        "um",
        _EACH_SLAB,
        False,
        "Lines along the axes of the vessels whose lumen reaches the slab, thinned to "
        "one pixel: on a line the lumen diameter of its vessel, of the widest where "
        "lines meet, and 0 elsewhere. Where several vessels cross in one place the "
        f"thinning can leave a block of two by two pixels. {_IN_THE_SLAB}",
    ),
    "centreline_kind": _entry(
        "uint8",
        "1 artery, 2 vein, 3 capillary; 0 no line",
        _NO_SLAB,
        False,
        "The kind of the vessel on the centre lines of all vessels, thinned to one "
        "pixel as those of a slab are; where lines meet, that of the widest vessel.",
    ),
    "zone_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_SLAB,
        True,
        "The avascular zone of the slab. Tissue is free where less than a quarter of a "
        "fine pixel lies over lumen of the slab; the zone is the part of the free "
        "tissue that stays connected to the centre of the fovea when 15 um are taken "
        "from its edge, with those 15 um given back. The border of the field is an "
        "edge of the free tissue. Empty where the field does not hold the centre of "
        "the fovea.",
    ),
    "zone_outline": _entry(
        "bool",
        _TRUTH,
        _NO_SLAB,
        True,
        "The inside of the outline that the network gives for its avascular zone (the "
        "polygon of its terminal ring); empty where the network gives none.",
    ),
    "visible_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_SLAB,
        True,
        "The vessels of the slab whose ridge is expected to stand above the level "
        "that hides a vessel in this scan, each as wide as its expected "
        "cross-section is at half height: the most that the scan can show of the "
        "slab, but for a vessel of which the gaps of a preset take so much that it "
        "stands above the level between them alone. It is of the picture before its "
        "display, and goes on through a stretch of a vessel that the gaps, the speckle "
        "or what the display takes away leave black in the exported picture: the row of "
        "a scan has the share of its pixels that are black there (visible_black_<slab> "
        "of scans.parquet). Where the removal of projections takes a share of the flow of "
        "the slab itself (removal_loss of a preset), a vessel is expected with what is "
        "left of it; the greys that it leaves there (removal_grey, removal_even, "
        "removal_haze), one about the feet of the venules that rise from the slab "
        "(foot_grey) and one in patches of the tissue (veil) lie under a vessel and beside "
        "it alike and are not counted. Where a scan is not sharp (sharpness) a vessel is "
        "expected as faint and as wide as the scan shows it. It is not what a grader draws "
        "of a picture, "
        "who marks less: the labels that imitate a grader are those of the policies. "
        "Computed from the network and the record of the scan, not from the picture.",
    ),
    "visible_kind_<slab>": _entry(
        "uint8",
        "1 artery, 2 vein, 3 capillary; 0 not visible",
        _EACH_SLAB,
        False,
        "The kind of the vessel at every pixel of visible_<slab>: that of the piece "
        "that the pixel belongs to, which is the widest piece whose lumen holds the "
        "centre of the pixel or whose centre line passes through it, and where there "
        "is none, the piece that has the nearest pixel; 0 where visible_<slab> has no "
        "vessel.",
    ),
    "zone_visible_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_SLAB,
        True,
        "The avascular zone that the vessels of visible_<slab> leave open: the rule "
        "of zone_<slab> on the pixels that are not visible, with 30 um taken from "
        "the edge and given back, so that an opening that is narrower than the "
        "meshes are wide is closed. As visible_<slab> it is the most that the scan "
        "can show, and not the outline that a grader draws.",
    ),
    "replica_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_PICTURE,
        False,
        "Where the copy that the vessels above the slab leave in it stood over the "
        "flow and the noise of the slab in this scan, before the device removes "
        "projections. Empty for a slab from the inner surface, above which there is "
        f"no vessel. {_OF_THE_RECORD}",
    ),
    "replica_left_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_PICTURE,
        False,
        "Where what the removal of projections leaves of such a copy still stands "
        "over the flow and the noise of the slab; in a slab from which the device "
        f"removes nothing, all of replica_<slab>. {_OF_THE_RECORD}",
    ),
    "removed_flow_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_PICTURE,
        False,
        "Where the removal of projections took flow of the slab itself away, because "
        "it did not stand out from the copy of a vessel above it. Flow that lost a share "
        "of itself to the removal and is still shown (removal_loss of a preset) is not "
        f"marked. {_OF_THE_RECORD}",
    ),
    "bright_lines": _entry(
        "float32",
        "0 to 1: a share of the way to free flow",
        _NO_SLAB,
        False,
        "How far the bright lines and the small raises of the scan lift a value "
        "below that of free flow towards it, in a slab that holds 50 um of tissue or "
        "more: the mean over the volumes of the scan, and 0 in the band of a blink. "
        f"{_OF_THE_RECORD}",
    ),
    "dark_lines": _entry(
        "float32",
        "a gain: 1 where no line is dimmed",
        _NO_SLAB,
        False,
        "The gain of the dark line of the B-scan of the A-scan: the mean over the "
        f"volumes of the scan, and 1 where no B-scan is dimmed. {_OF_THE_RECORD}",
    ),
    "blink": _entry(
        "bool",
        _TRUTH,
        _NO_SLAB,
        False,
        f"Whether a blink took the B-scan of the A-scan. {_OF_THE_RECORD}",
    ),
    "displacement_um": _entry(
        "float32",
        "um",
        _NO_SLAB,
        False,
        "How far from its own place the A-scan read the eye, the strips of the "
        "merged picture included: the greater of the volumes of the scan. "
        f"{_OF_THE_RECORD}",
    ),
    "doubling_um": _entry(
        "float32",
        "um",
        _NO_SLAB,
        False,
        "How far apart the two volumes of a device read the eye for the A-scan: 0 "
        "where a strip displaces both alike, and on a device with one volume. Where "
        "it is not 0 a picture shows a vessel twice, and a line or a stroke is "
        f"drawn where the first volume has it. {_OF_THE_RECORD}",
    ),
    "reflectance_log10": _entry(
        "float32",
        "decades: 0 is the median scan",
        _NO_SLAB,
        False,
        "The logarithm, base 10, of the reflectance of the scan at the A-scan, "
        "relative to the median scan: its signal strength, its vignette, its tilt "
        f"and the shadows of its floaters together. {_OF_THE_RECORD}",
    ),
}


# ----------------------------------------------------------------------------
# a policy: the rule of a public label set, as data
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Policy:
    """Which vessels the graders of one label set mark in a picture and how they draw
    them, as words and numbers. The head of the module says how a record is read.

    ``slab`` is the slab whose picture the label is for and ``kinds`` the kinds of
    vessel that may be marked (1 artery, 2 vein, 3 capillary). With ``drawn_only``
    only the drawn vessels of a network are candidates, not those of its beds. With
    ``whole`` the cut and the level are those of a whole vessel, which is kept or
    dropped as one; without it they are asked of each piece. ``seen`` asks that the
    slab is expected to show the vessel. ``lumen_um`` is the least lumen diameter (0:
    no cut) and ``level`` the least level (0: no test), in the ``level_unit``: "noise",
    the expected ridge over the level that hides a vessel at its place, or "sd", the
    grey level of the expected ridge in standard deviations of the grey of the picture
    above its mean. ``ring_um`` keeps only the pixels outside the visible zone of the
    slab and within that distance of it (0: everywhere; a field without a zone has no
    ring).

    ``draw`` says how the chosen vessels are drawn: as a "line" one pixel wide, as a
    "stroke", or as "expected", as wide as they are expected to look. ``stroke`` holds
    w0 (um), a and a margin (pixels): a piece of the lumen d is drawn max(1,
    sqrt(w0^2 + (a d)^2) / pixel - margin) pixels wide. ``expected_level`` is the share
    of its ridge from which a pixel is marked, and ``grey`` in its place the grey level
    of the display from which it is. ``add`` names policies whose chosen vessels are
    drawn too, as this policy draws. ``tag`` names the state of the rule: a rule that
    is changed after it has been scored on real pictures gets another.

    The record cannot be changed; ``dataclasses.replace`` gives another. ``ValueError``
    is raised, with the name of the field, for a value of another kind than the field
    holds, for a word that is not one of its list and for a number that the field
    cannot be.
    """

    slab: str
    kinds: tuple[int, ...]
    drawn_only: bool = False
    whole: bool = True
    seen: bool = True
    lumen_um: float = 0.0
    level: float = 0.0
    level_unit: str = "noise"
    ring_um: float = 0.0
    draw: str = "line"
    stroke: tuple[float, float, float] = (0.0, 0.0, 0.0)
    expected_level: float = 0.5
    grey: float | None = None
    add: tuple[str, ...] = ()
    tag: str = "start"

    def __post_init__(self) -> None:
        _settle(self)


def _is_number(value: Any) -> bool:
    """Whether a value is a finite number, which a truth value is not."""
    number = isinstance(value, Real) and not isinstance(value, (bool, np.bool_))
    return number and math.isfinite(value)


def _is_word(value: Any) -> bool:
    """Whether a value is text of letters, digits and underscores."""
    return isinstance(value, str) and re.fullmatch(r"\w+", value, flags=re.ASCII) is not None


def _in_a_row(value: Any) -> bool:
    """Whether a value is a tuple, a list or an array of one axis."""
    return isinstance(value, (tuple, list)) or (
        isinstance(value, np.ndarray) and value.ndim == 1
    )


def _settle(record: Policy) -> None:
    """Give every field of a new policy its value in plain form, or raise a
    ``ValueError`` that names the field."""

    def refuse(name: str, takes: str) -> ValueError:
        return ValueError(
            f"Field {name!r} of a Policy takes {takes}; got {getattr(record, name)!r}."
        )

    def put(name: str, value: Any) -> None:
        object.__setattr__(record, name, value)

    if not _is_word(record.slab):
        raise refuse("slab", "the name of a slab, a word of letters, digits and underscores")
    kinds = record.kinds
    if not _in_a_row(kinds) or not len(kinds):
        raise refuse("kinds", "a tuple of kinds of vessel, one or more")
    for kind in kinds:
        whole = isinstance(kind, Integral) and not isinstance(kind, (bool, np.bool_))
        if not whole or kind not in _KINDS:
            raise refuse("kinds", "kinds of vessel: 1 (artery), 2 (vein), 3 (capillary)")
    put("kinds", tuple(int(kind) for kind in kinds))
    for name in ("drawn_only", "whole", "seen"):
        if not isinstance(getattr(record, name), (bool, np.bool_)):
            raise refuse(name, "True or False")
        put(name, bool(getattr(record, name)))
    for name in ("lumen_um", "ring_um", "expected_level"):
        value = getattr(record, name)
        if not _is_number(value) or value < 0:
            raise refuse(name, "a finite number of 0 or more")
        put(name, float(value))
    if not _is_number(record.level):
        raise refuse("level", "a finite number")
    put("level", float(record.level))
    for name, words in (("level_unit", _LEVEL_UNITS), ("draw", _DRAWINGS)):
        value = getattr(record, name)
        if not isinstance(value, str) or value not in words:
            raise refuse(name, f"one of {list(words)}")
    stroke = record.stroke
    if not _in_a_row(stroke) or len(stroke) != 3 or not all(map(_is_number, stroke)):
        raise refuse("stroke", "three finite numbers: w0 in um, a, and a margin in pixels")
    if stroke[0] < 0 or stroke[1] < 0:
        raise refuse("stroke", "a w0 and an a of 0 or more")
    put("stroke", tuple(float(number) for number in stroke))
    if record.grey is not None:
        if not _is_number(record.grey) or not 0 <= record.grey <= 255:
            raise refuse("grey", "None or a grey level from 0 to 255")
        put("grey", float(record.grey))
    added = record.add
    if not _in_a_row(added) or not all(_is_word(name) for name in added):
        raise refuse("add", "a tuple of names of policies")
    put("add", tuple(str(name) for name in added))
    tag = record.tag
    if not isinstance(tag, str) or not tag.strip() or "\n" in tag:
        raise refuse("tag", "one line of text that names the state of the rule")


# The start values of five policies, by the names of their labels: every vessel that
# the superficial picture shows, as the tracings of Giarratano et al. have them; the
# large vessels, as the labels of OCTA-500 have them; and the thick label, the thin
# lines and the lines of the deep picture of ROSE-1. Two numbers of the first were chosen
# so that it marks as much as its rater; none of the others is fitted for this chain.
POLICIES: dict[str, Policy] = {
    "policy_all": Policy(
        slab="superficial",
        kinds=(1, 2, 3),
        whole=False,
        level=1.1,
        level_unit="sd",
        draw="expected",
        expected_level=0.91,
        tag="read on plex_3mm_export",
    ),
    "policy_large": Policy(
        slab="all",
        kinds=(1, 2),
        whole=False,
        seen=False,
        lumen_um=18.2,
        draw="stroke",
        stroke=(18.89, 0.904, 0.51),
    ),
    "policy_thick": Policy(
        slab="superficial",
        kinds=(1, 2),
        lumen_um=9.0,
        draw="expected",
        expected_level=0.5,
    ),
    "policy_thin": Policy(
        slab="superficial",
        kinds=(1, 2, 3),
        level=2.0,
        draw="line",
        add=("policy_thick",),
    ),
    "policy_deep": Policy(
        slab="deep",
        kinds=(1, 2, 3),
        level=1.5,
        ring_um=250.0,
        draw="line",
    ),
}

# The label sets, with what is needed to cite them. A number that was measured on the
# labels of ROSE-1 names the part of the set. Measurements over a whole set include the
# part of it that is kept for testing methods: the words for that are those by which
# such a number is found.
_ROSE = "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)"
_ROSE_TRAINING = f"{_ROSE}, training folder, pictures 01 to 25"
_GIARRATANO = (
    "the traced regions of Giarratano et al. 2020 (doi:10.1167/tvst.9.13.5, CC BY 4.0)"
)
_OCTA_500 = (
    "OCTA-500 (Li et al. 2024, doi:10.1016/j.media.2024.103092), 3 mm, the eyes 10301 "
    "to 10440, 140 pictures"
)
_AS_THE_RATER = (
    f"Data: {_GIARRATANO}, regions 1 to 21, one rater. Statistics: the share of the "
    "pixels that is marked, the length of the skeleton and their quotient, the width: "
    "0.434, 26.06 mm/mm2 and 16.7 um. The labels of superficial pictures under "
    "plex_3mm_export, read at 304 pixels, have 0.455, 26.8 and 17.0 on the six eyes "
    "on which the two numbers were chosen (30001 to 30006) and 0.433, 25.9 and 16.8 on "
    "six others (30007 to 30012), one scan each. The pictures of the rater are of "
    "another device. Under the presets of other devices the label marks less than half as "
    "much (read on three of the eyes under two of them)."
)
_KREITNER = "Kreitner et al. 2024 (IEEE Trans Med Imaging 43:2061-73)"
_ALL_PICTURES = "all pictures of the set"
_UNTIL_MEASURED_AGAIN = (
    "the number stands as a start value until that is measured again on the training "
    "part alone, and no result on the test part is one on unseen pictures for a method "
    "that was taught this label"
)
_NOT_RUN = "Not fitted, and not run in this chain."
_NO_CUT = "A: 0: no cut by the lumen."
_NO_TEST = "A: 0: no test of the level beyond that the slab is expected to show the vessel."
_NO_RING = "A: 0: the label covers the whole picture."
_NOT_READ = "A: not read while draw is {draw!r}."

# Where every number of every policy comes from, in the form of the evidence of the
# presets: the kind of the number (``P`` published, ``D`` derived, ``F`` fitted on real
# labels or read from them, ``E`` a start value, to be fitted, ``A`` assumed), its
# value, and for a number that rests on a label set the set, its part, its citation and
# the count of its pictures. A number that rests on a measurement over a whole set,
# test part included, says so with the words "all pictures of the set".
POLICY_EVIDENCE: dict[str, dict[str, str]] = {
    "policy_all": {
        "lumen_um": _NO_CUT,
        "level": (f"F: 1.1 standard deviations, chosen with expected_level. {_AS_THE_RATER}"),
        "ring_um": _NO_RING,
        "stroke": _NOT_READ.format(draw="expected"),
        "expected_level": f"F: 0.91, chosen with level. {_AS_THE_RATER}",
        "grey": (
            "A: none: a pixel is marked by expected_level. The other value of the "
            f"record, a grey level of 64, is the level from which {_GIARRATANO}, "
            "regions 1 to 21, mark a pixel of the exported picture; it has not been "
            "run either."
        ),
    },
    "policy_large": {
        "lumen_um": (
            "E: start value: 18.2 um, the cut of a calibration that was made for the "
            "pictures of another renderer and not for this chain. Statistic: the lumen "
            "from which the label 'arteries and veins from this lumen on', read back "
            "from rendered pictures, is half marked where the graders' label is: at a "
            "ridge that stands 1.61 standard deviations of the grey of the picture "
            f"above its mean. Data for the graders' number: {_OCTA_500}. No "
            "calibration has been run for pictures of this chain (CALIBRATIONS is "
            "empty), and the cut is not known to be right for any of them."
        ),
        "level": "A: 0: no test of the level: the label does not change with a scan.",
        "ring_um": _NO_RING,
        "stroke": (
            "E: start value: 18.89 um and 0.904, the width at half height that a "
            "vessel of a lumen shows in the pictures of that other renderer, by the "
            "same calibration, fitted from a lumen of 15 um on. F: the margin, 0.51 "
            f"pixels. Data: {_OCTA_500}. Statistic: the median, over 37,895 pieces of "
            "the graders' own skeletons, of the width that a vessel shows at half "
            "height less the stroke of the graders."
        ),
        "expected_level": _NOT_READ.format(draw="stroke"),
        "grey": _NOT_READ.format(draw="stroke"),
    },
    "policy_thick": {
        "lumen_um": (
            f"P: start value: 9 um, the lumen from which {_KREITNER} take a vessel "
            f"into the thick label of ROSE-1. {_NOT_RUN} To be fitted to the length of "
            f"the graders' label. Data: {_ROSE_TRAINING}: a skeleton of 6.21 mm/mm2."
        ),
        "level": _NO_TEST,
        "ring_um": _NO_RING,
        "stroke": _NOT_READ.format(draw="expected"),
        "expected_level": (
            f"E: start value: 0.5, the width of a vessel at half height. {_NOT_RUN} To "
            f"be fitted to the stroke of the graders' label. Data: {_ROSE_TRAINING}: a "
            "stroke of 2.57 pixels and a label on 0.157 of the pixels."
        ),
        "grey": "A: none: a pixel is marked by expected_level.",
    },
    "policy_thin": {
        "lumen_um": _NO_CUT,
        "level": (
            f"E: start value: 2.0. {_NOT_RUN} Chosen against the amount of line in the "
            f"thin labels of {_ROSE}: 9.36 mm/mm2 over {_ALL_PICTURES}, 39 pictures, "
            f"nine of which are its test folder: {_UNTIL_MEASURED_AGAIN}. To be fitted "
            "to the amount of line off the thick label. Data: "
            f"{_ROSE_TRAINING}: 10.0 mm/mm2 of lines, 4.5 of them off the thick label."
        ),
        "ring_um": _NO_RING,
        "stroke": _NOT_READ.format(draw="line"),
        "expected_level": _NOT_READ.format(draw="line"),
        "grey": _NOT_READ.format(draw="line"),
    },
    "policy_deep": {
        "lumen_um": _NO_CUT,
        "level": (
            f"E: start value: 1.5. {_NOT_RUN} Chosen against the amount of line in the "
            f"labels of the deep pictures of {_ROSE}: 1.10 mm/mm2 over {_ALL_PICTURES}, "
            f"39 pictures, nine of which are its test folder: {_UNTIL_MEASURED_AGAIN}. "
            f"Data for the fit: {_ROSE_TRAINING}: 1.12 mm/mm2 of lines."
        ),
        "ring_um": (
            f"E: start value: 250 um. {_NOT_RUN} Chosen against the ring in which the "
            f"labels of the deep pictures of {_ROSE} lie: their pixels are 25, 47 and "
            "63 pixels from the centre of the picture at their 5th, 50th and 95th "
            f"percentile, over {_ALL_PICTURES}, 39 pictures, nine of which are its "
            f"test folder: {_UNTIL_MEASURED_AGAIN}. To be fitted to how the label thins "
            f"out with the distance from the zone. Data: {_ROSE_TRAINING}: of the "
            "centre lines that a picture shows, 0.89 are marked within 3 pixels of "
            "the zone, 0.46 at 20 to 25 pixels and 0.06 at 30 to 40 pixels."
        ),
        "stroke": _NOT_READ.format(draw="line"),
        "expected_level": _NOT_READ.format(draw="line"),
        "grey": _NOT_READ.format(draw="line"),
    },
}

# The calibrations of the cut and of the width curve of the large-vessel label that
# were run for pictures of this chain, each a record of the preset (its digest), the
# slab and the pixel size of those pictures, the networks, the eyes, the cut and the
# stroke that it gave, what it reported, and the version of the package. None has run.
CALIBRATIONS: tuple[dict[str, Any], ...] = ()

_WHAT_A_POLICY_MARKS = {
    "policy_all": (
        "every vessel that stands clearly above the mean of its picture, as wide as it "
        "is expected to look near its ridge: the rule for the tracings of Giarratano "
        "et al. 2020"
    ),
    "policy_large": (
        "the arteries and veins from one lumen on, as strokes whose width follows the "
        "lumen: the rule for the labels of OCTA-500"
    ),
    "policy_thick": (
        "the wider arteries and veins, as wide as they are expected to look: the rule "
        "for the thick label of ROSE-1"
    ),
    "policy_thin": (
        "lines one pixel wide along the vessels that stand clearly above the noise, "
        "and along those of the thick label: the rule for the thin label of ROSE-1"
    ),
    "policy_deep": (
        "lines one pixel wide along the clear vessels of a ring about the avascular "
        "zone: the rule for the labels of the deep pictures of ROSE-1"
    ),
}
LABELS["<policy>"] = _entry(
    "bool",
    _TRUTH,
    "the slab of its record",
    False,
    "The label of a policy that was given under a name of its own: the vessels that its "
    "record chooses, drawn from the network as the record says.",
)
LABELS.update(
    {
        name: _entry(
            "bool",
            _TRUTH,
            f"{record.slab}: the slab of the record",
            False,
            f"A label by a policy: {_WHAT_A_POLICY_MARKS[name]}. Drawn from the network "
            f"by the record POLICIES[{name!r}], "
            + (
                "which marks as much as a rater under plex_3mm_export, where two of its "
                "numbers were chosen."
                if name == "policy_all"
                else "whose numbers are start values."
            ),
        )
        for name, record in POLICIES.items()
    }
)


# ----------------------------------------------------------------------------
# what the labels need of the pieces of a scene
# ----------------------------------------------------------------------------
class _Vessels(NamedTuple):
    """The pieces of a scene as the labels read them, as arrays over the pieces.

    ``drawable`` says whether a piece is drawn at all and ``drawn`` whether it is a
    drawn vessel of the network, not a vessel of a bed. ``lumen_um`` is its lumen
    diameter and ``length_um`` its length in the plane. ``vessel`` is the number of
    the whole vessel that the piece belongs to: a chain of drawn pieces or a strand,
    and -1 for a piece of a bed without a strand. ``middle`` is the fine pixel that
    holds its middle, as (column, row) counted from the first fine pixel of the
    field, so that it lies outside 0 to the side of the field for a piece beside the
    field. ``highest`` and ``lowest`` are the first and the last depth cell of its
    lumen at its middle.

    The four others say where a scan shows a piece: here, a scan without a displaced
    A-scan. ``row`` and ``column`` name the fine pixel of the field that holds its
    middle, or the nearest one where the middle lies outside the field, and
    ``in_field`` says which it is. ``reaches`` says for every slab of the preset
    whether the lumen of the piece reaches it at the A-scan of that pixel.
    """

    drawable: np.ndarray
    drawn: np.ndarray
    lumen_um: np.ndarray
    length_um: np.ndarray
    vessel: np.ndarray
    middle: np.ndarray
    highest: np.ndarray
    lowest: np.ndarray
    row: np.ndarray
    column: np.ndarray
    in_field: np.ndarray
    reaches: Mapping[str, np.ndarray]


def _chains(scene: Scene, drawn: np.ndarray) -> np.ndarray:
    """The number of the chain of every drawn piece of a scene, and -1 for the others.

    A chain is a run of drawn pieces between two nodes at which other than two drawn
    pieces meet. Two pieces meet at a node where both have its number
    (``Pieces.nodes``): two nodes of a network may lie at one place, and are two all
    the same. For pieces that were made without the numbers of their nodes, a node is
    known by the place and the depth of an end of a piece, which a scene computes from
    the node and which are therefore the same numbers for every piece that ends at it.
    """
    pieces = scene.pieces
    index = np.flatnonzero(drawn)
    chain = np.full(len(pieces), -1, dtype=np.int64)
    if not len(index):
        return chain
    if pieces.nodes is not None:
        ends = np.concatenate([pieces.nodes[index, 0], pieces.nodes[index, 1]])
        _, node = np.unique(ends, return_inverse=True)
    else:
        ends = np.concatenate(
            [
                np.column_stack([pieces.start[index], pieces.depth_um[index, 0]]),
                np.column_stack([pieces.end[index], pieces.depth_um[index, 1]]),
            ]
        )
        _, node = np.unique(ends, axis=0, return_inverse=True)
    node = node.reshape(-1)
    piece = np.tile(np.arange(len(index)), 2)
    passes = np.bincount(node)[node] == 2
    in_order = np.argsort(node[passes], kind="stable")
    joined = piece[passes][in_order].reshape(-1, 2)
    links = coo_matrix(
        (np.ones(len(joined), dtype=np.int8), (joined[:, 0], joined[:, 1])),
        shape=(len(index), len(index)),
    )
    chain[index] = connected_components(links, directed=False)[1]
    return chain


def _reaches(
    vessels: _Vessels,
    slab: Any,
    row: np.ndarray,
    column: np.ndarray,
    pieces: np.ndarray | slice = slice(None),
) -> np.ndarray:
    """Whether the lumen of each of some ``pieces``, by default of every piece, reaches a
    slab of a scene where a scan shows its middle, at the fine pixels of the field
    (``row``, ``column``): whether a depth cell of the lumen belongs to the slab at the
    A-scan of that pixel. At an A-scan at which the slab holds no depth cell, because its two
    bounds meet or cross there or lie nearer to each other than a cell, no lumen does."""
    scan = (row // FINE_PER_A_SCAN, column // FINE_PER_A_SCAN)
    first, end = slab.first[scan], slab.end[scan]
    return (
        vessels.drawable[pieces]
        & (first < end)
        & (vessels.highest[pieces] < end)
        & (vessels.lowest[pieces] >= first)
    )


def _vessels(scene: Scene, tree_roles: tuple[int, ...]) -> _Vessels:
    """What the labels need of the pieces of a scene, with the roles ``tree_roles`` as
    those of the drawn vessels."""
    grid, pieces = scene.grid, scene.pieces
    in_field = FINE_PER_A_SCAN * grid.a_scans
    drawable = pieces.drawn_um > raster.THINNEST_UM
    drawn = np.isin(pieces.role, tree_roles)
    along = (pieces.end - pieces.start) * grid.fine_um
    middle = np.floor((pieces.start + pieces.end) / 2.0 - grid.margin_px).astype(np.int64)
    inside = ((middle >= 0) & (middle < in_field)).all(axis=1)
    held = np.clip(middle, 0, in_field - 1)
    column, row = held[:, 0], held[:, 1]

    chain = _chains(scene, drawn)
    chains = int(chain.max()) + 1 if len(chain) else 0
    named = ~drawn & (pieces.strand >= 0)
    vessel = chain.copy()
    if named.any():
        _, strand = np.unique(pieces.strand[named], return_inverse=True)
        vessel[named] = chains + strand.reshape(-1)

    depth = pieces.depth_um.mean(axis=1)
    radius = np.maximum(pieces.drawn_um, 0.0)
    made = _Vessels(
        drawable=drawable,
        drawn=drawn,
        lumen_um=2.0 * pieces.radius_um,
        length_um=np.sqrt((along * along).sum(axis=1)),
        vessel=vessel,
        middle=middle,
        highest=np.floor((depth - radius) / raster.DZ_UM),
        lowest=np.floor((depth + radius) / raster.DZ_UM),
        row=row,
        column=column,
        in_field=inside,
        reaches={},
    )
    reaches = {name: _reaches(made, slab, row, column) for name, slab in scene.slabs.items()}
    return made._replace(reaches=reaches)


def _cover_by_group(scene: Scene) -> dict[str, np.ndarray]:
    """How much of every pixel of the fine grid lies over lumen at any depth, times
    255: for the pieces of each kind (``kind``: three maps), of each bed (``bed``:
    five) and for the pieces whose blood is at rest (``no_flow``)."""
    grid, pieces = scene.grid, scene.pieces
    kinds, beds = len(_KINDS), len(interchange.BEDS) + 1
    group = (pieces.kind.astype(np.intp) - 1) + kinds * pieces.bed.astype(np.intp)
    cover = raster.coverage(
        pieces.start,
        pieces.end,
        pieces.drawn_um,
        grid.shape,
        grid.fine_um,
        group,
        kinds * beds,
    ).reshape(beds, kinds, *grid.shape)
    at_rest = pieces.speed_mm_s == 0
    no_flow = raster.coverage(
        pieces.start[at_rest],
        pieces.end[at_rest],
        pieces.drawn_um[at_rest],
        grid.shape,
        grid.fine_um,
    )[0]
    return {"kind": cover.max(axis=0), "bed": cover.max(axis=1), "no_flow": no_flow}


# ----------------------------------------------------------------------------
# what an A-scan sees of a slab, on the fine grid
# ----------------------------------------------------------------------------
def _on_fine_grid(a_scan_map: np.ndarray) -> np.ndarray:
    """A map of the A-scans of a field on the fine grid of the scene: every fine pixel
    with the value of its A-scan, and beyond the field with that of the nearest one."""
    padded = np.pad(a_scan_map, A_SCANS_BEYOND, mode="edge")
    return np.repeat(np.repeat(padded, FINE_PER_A_SCAN, axis=0), FINE_PER_A_SCAN, axis=1)


def _cells_of_parts(
    scene: Scene,
) -> tuple[dict[Any, Any], dict[Any, tuple[np.ndarray, np.ndarray]]]:
    """The runs of depth cells that the labels read: for every slab of the preset its
    own cells, and for a slab that does not begin at the inner surface the cells above
    its top as well, under ``("above", name)``.

    Returns the key of the run of each, and by key the first cell of a run and the
    first cell below it at every A-scan. Two runs of the same cells have one key: where
    the deep slab of a preset begins as its superficial slab ends, the cells above the
    one are those of the other. Where tissue lies between the two, they are two runs.
    """
    top = np.full((scene.grid.a_scans, scene.grid.a_scans), scene.grid.k_top, dtype=np.int16)
    key_of: dict[Any, Any] = {}
    runs: dict[Any, tuple[np.ndarray, np.ndarray]] = {}

    def enter(part: Any, first: np.ndarray, end: np.ndarray) -> None:
        key = (first.tobytes(), end.tobytes())
        key_of[part] = key
        runs.setdefault(key, (first, end))

    for name, slab in scene.slabs.items():
        enter(name, slab.first, slab.end)
        if scene.preset.slabs[name].top[0] != _INNER_SURFACE:
            enter(("above", name), top, slab.first)
    return key_of, runs


def _with_the_blood_about(
    numbers: Sequence[int],
    read: Callable[[int], _Made],
    blood_of: Callable[[_Made], _Blood],
) -> Iterator[tuple[int, _Made, list[_Blood]]]:
    """Depth cells one after the other from the top down, each by its number, with what
    ``read`` makes of it and with what ``blood_of`` takes from that of every cell of the
    list that lies no more than ``GAP_REACH_CELLS`` above or below it, itself among them.
    Every cell is read once. Of a cell that was handed on nothing is held here but its
    blood, and that as long as a cell that is still to come lies so near to it."""
    ahead_of_us: dict[int, _Made] = {}
    blood: dict[int, _Blood] = {}
    for place, k in enumerate(numbers):
        for near in numbers[place : place + GAP_REACH_CELLS + 1]:
            if near - k <= GAP_REACH_CELLS and near not in blood:
                ahead_of_us[near] = read(near)
                blood[near] = blood_of(ahead_of_us[near])
        yield k, ahead_of_us.pop(k), [
            blood[near] for near in blood if abs(near - k) <= GAP_REACH_CELLS
        ]
        for passed in [near for near in blood if near <= k - GAP_REACH_CELLS]:
            del blood[passed]


def _left_by_gaps(preset: Preset, blood: Sequence[np.ndarray]) -> np.ndarray:
    """What the gaps of thin vessels leave of the signal of a depth cell in the mean of
    all scans, at every pixel of a part of the fine grid: 1 - (1 - ``left``) x the share
    of all places that lie in a gap there (:func:`~vivarium_eye_vessels.octa.acquire.
    share_in_gaps`), as 32-bit numbers. ``blood`` are the looks of blood in the cells
    about it. ``preset`` is one with gaps."""
    assert preset.gaps is not None
    share = share_in_gaps(blood, preset.gaps, FINE_PER_A_SCAN)
    return (1.0 - (1.0 - preset.gaps.left) * share).astype(np.float32)


def _cells_under_beam(
    scene: Scene, sigma_px: tuple[float, float]
) -> Iterator[tuple[int, np.ndarray, np.ndarray, np.ndarray]]:
    """The depth cells of a scene that hold lumen, from the top down, each under the beam
    on the whole fine grid: its number and the three maps of
    :func:`~vivarium_eye_vessels.octa.acquire.cell_under_beam`, the signal for a preset
    with gaps times what the gaps leave of it in the mean. Of a preset without them no
    map stands here beside the cell that was handed on."""
    preset = scene.preset
    numbers = (scene.grid.k_top + np.flatnonzero(scene.occupied)).tolist()

    def read(k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        return cell_under_beam(scene.cell(k), sigma_px, preset.overlap_b)

    if preset.gaps is None:
        for k in numbers:
            yield (k, *read(k))
        return
    for k, maps, blood in _with_the_blood_about(numbers, read, lambda maps: maps[2]):
        of_cell = maps[0] * _left_by_gaps(preset, blood)
        yield k, of_cell, *maps[1:]
        # nothing of this cell stands here while the next is read
        del of_cell, maps, blood


def _sigmas_on_grid(preset: Preset, beam_fwhm_um: float, volume: int) -> tuple[float, float]:
    """The two sigmas of the beam of one volume of a scan in fine pixels, in the order
    of the axes of the fine grid: from row to row, and from column to column. The beam
    is the wider along the fast axis of the volume."""
    across, along = beam_sigmas_px(preset, beam_fwhm_um)
    return (across, along) if FAST_AXES[volume] == "x" else (along, across)


class _Tiles(NamedTuple):
    """The picture as one volume of a scan read it, cut into tiles: rectangles of A-scans
    that read with one shift, each A-scan in one of them; or a picture on another grid,
    cut into rectangles of its pixels alike.

    ``rows`` and ``columns`` hold the first A-scan (or pixel) of every tile along either
    axis and the one after its last, and ``shift`` its shift: whole fine pixels along x
    and along y. An A-scan with the shift (sx, sy) read the eye sx fine columns to the
    right of its own place and sy fine rows above it: in such a tile a picture shows the
    eye sx fine columns further left and sy fine rows further down than it lies. The
    tiles of one shift are one part of the picture, and ``part`` numbers the shifts: the
    shift (0, 0) first where an A-scan has it, then the others by their two numbers. The
    tiles stand band by band from the top down and from left to right within a band, a
    band being a run of rows of which each reads as the one above it, and in a picture
    with a ``step`` the rows of one A-scan alone: ``band`` holds the first tile of every
    band and, behind them, the number of the tiles. A volume without a displaced A-scan
    has one tile.

    ``step`` holds for every tile, at its upper and at its lower border, how many fine columns
    further right and fine rows further down the rows beyond the border show the eye than the
    tile does, where the drift of the eye or a seam alone sets the two apart and by less than
    an A-scan (or than a row of the picture, if that is higher) along either axis; and 0
    elsewhere. There a picture does not break. ``between`` follows from it: how many fine rows
    of the eye lie between the two that neither shows. What lies there is shown by the nearer
    of the two, by the upper on its last row and by the lower on its first.
    """

    rows: np.ndarray
    columns: np.ndarray
    shift: np.ndarray
    part: np.ndarray
    band: np.ndarray
    step: np.ndarray

    @property
    def still(self) -> bool:
        """Whether no A-scan of the volume is displaced."""
        return not self.shift.any()

    @property
    def first(self) -> np.ndarray:
        """The first column and the first row of every tile."""
        return np.column_stack([self.columns[:, 0], self.rows[:, 0]])

    @property
    def last(self) -> np.ndarray:
        """The column and the row after the last of every tile."""
        return np.column_stack([self.columns[:, 1], self.rows[:, 1]])

    @property
    def moved(self) -> np.ndarray:
        """How many fine columns further right and fine rows further down than it lies
        every tile shows the eye."""
        return self.shift * np.array([-1, 1])

    @property
    def between(self) -> np.ndarray:
        """The fine rows of the eye above every tile and below it that no row shows,
        where the drift of the eye or a seam left them out."""
        return np.maximum(self.step[:, :, 1] * np.array([1, -1]), 0)


def _tiles(shift: np.ndarray) -> _Tiles:
    """The tiles of the picture of a volume whose A-scans have the shifts ``shift``."""
    as_above = (shift[1:] == shift[:-1]).all(axis=(1, 2))
    return _tiles_of_bands(shift, np.append(0, 1 + np.flatnonzero(~as_above)), None)


def _tiles_of_picture(shift: np.ndarray, by_the_drift: np.ndarray, pixels: int) -> _Tiles:
    """The tiles of a picture with ``pixels`` pixels a side, in its pixels: a pixel is of the
    A-scan that holds its centre. ``shift`` holds the shifts of the A-scans, and
    ``by_the_drift`` says of every row of them but the last whether the drift of the eye and
    its seams alone can set it apart from the next: two rows of the picture are set apart so
    where that holds for every A-scan between them."""
    scans = len(shift)
    of_pixel = ((np.arange(pixels) + 0.5) * scans / pixels).astype(np.intp)
    of_pixel = np.minimum(of_pixel, scans - 1)
    # a shift is no longer than the margin of the fine grid, and a byte holds twice that
    as_read = shift.astype(np.int8)[np.ix_(of_pixel, of_pixel)]
    # how much further right and further down than a row the one above it shows the eye
    step = np.zeros((pixels + 1, pixels, 2), dtype=np.int8)
    apart = step[1:-1]
    np.subtract(as_read[1:, :, 0], as_read[:-1, :, 0], out=apart[..., 0])
    np.subtract(as_read[:-1, :, 1], as_read[1:, :, 1], out=apart[..., 1])
    begins = (apart != 0).any(axis=(1, 2))
    breaks = np.append(0, np.cumsum(~by_the_drift))[of_pixel]
    too_far = (np.abs(apart) >= FINE_PER_A_SCAN * max(1.0, scans / pixels)).any(axis=-1)
    apart[too_far | (breaks[1:] != breaks[:-1])[:, None]] = 0
    if apart.any():
        begins = of_pixel[1:] != of_pixel[:-1]
    return _tiles_of_bands(as_read, np.append(0, 1 + np.flatnonzero(begins)), step)


def _tiles_of_bands(shift: np.ndarray, top: np.ndarray, step: np.ndarray | None) -> _Tiles:
    """The tiles of a picture whose lines have the shifts ``shift``, cut into bands of
    rows of which ``top`` holds the first of each. ``step`` holds how much further right
    and further down than every row the one above it shows the eye, with a row of nothing
    behind the last; without it no two rows are joined."""
    scans = len(shift)
    if step is None:
        step = np.zeros((scans + 1, scans, 2), dtype=np.int8)
    of_band = np.dstack([shift[top], step[top], -step[np.append(top[1:], scans)]])
    of_band = of_band.astype(np.int64)
    begins = np.ones(of_band.shape[:2], dtype=bool)
    begins[:, 1:] = (of_band[:, 1:] != of_band[:, :-1]).any(axis=-1)
    number, left = np.nonzero(begins)
    # a tile ends where the next one of its band begins, and the last with the picture
    right = np.append(left[1:], 0)
    right[right == 0] = scans
    of_tile, beside = np.split(of_band[number, left], [2], axis=1)
    found, part = np.unique(of_tile, axis=0, return_inverse=True)
    in_order = np.argsort(found.any(axis=1), kind="stable")
    place = np.empty(len(found), dtype=np.intp)
    place[in_order] = np.arange(len(found))
    return _Tiles(
        rows=np.column_stack([top, np.append(top[1:], scans)])[number],
        columns=np.column_stack([left, right]),
        shift=of_tile,
        part=place[part.reshape(-1)],
        band=np.append(np.flatnonzero(left == 0), len(left)),
        step=beside.reshape(-1, 2, 2),
    )


def _read_through(fine_map: np.ndarray, tiles: _Tiles, margin_px: int) -> np.ndarray:
    """A map of the fine grid of a scene, which reaches ``margin_px`` fine pixels beyond
    the field on every side, as a volume acquired it: over the field alone, every fine
    pixel of an A-scan read at the place to which the A-scan is displaced."""
    side = fine_map.shape[0] - 2 * margin_px
    acquired = np.empty((side, side), dtype=fine_map.dtype)
    rows, columns = FINE_PER_A_SCAN * tiles.rows, FINE_PER_A_SCAN * tiles.columns
    for (top, bottom), (left, right), (sx, sy) in zip(
        rows.tolist(), columns.tolist(), tiles.shift.tolist()
    ):
        down, across = margin_px - sy, margin_px + sx
        acquired[top:bottom, left:right] = fine_map[
            top + down : bottom + down, left + across : right + across
        ]
    return acquired


def _seen(
    scene: Scene, beam_fwhm_um: float, volume: int, tiles: _Tiles | None = None
) -> dict[Any, tuple[np.ndarray, np.ndarray]]:
    """What the A-scans of one volume would see of every slab at every fine pixel,
    under a beam of the width ``beam_fwhm_um`` and without a displacement.

    For every slab of the preset, and under ``("above", name)`` for the cells above a
    slab that does not begin at the inner surface, two maps of the fine grid: the
    largest noise-free signal over the cells that are seen, and the looks that are
    seen in them, not above ``looks_max``. They are worked out cell by cell from the
    top as the projection of the acquisition works them out at the A-scans, with the
    cells of a slab at a fine pixel those of its A-scan. The signal of a cell is what the
    gaps of thin vessels leave of it in the mean of all scans.

    With ``tiles`` it is what the A-scans of a displaced volume saw: the maps are those
    of the field alone, every fine pixel read at the place to which its A-scan is
    displaced, with the cells of a slab those of the A-scan where it stands in the
    picture, as the acquisition reads them.
    """
    grid, preset = scene.grid, scene.preset
    sigma_px = _sigmas_on_grid(preset, beam_fwhm_um, volume)
    side = FINE_PER_A_SCAN * grid.a_scans
    shape = grid.shape if tiles is None else (side, side)
    of_a_scans = _on_fine_grid if tiles is None else _per_fine_pixel
    key_of, runs = _cells_of_parts(scene)
    bounds = {
        key: (int(first.min()), int(first.max()), int(end.min()), int(end.max()))
        for key, (first, end) in runs.items()
    }
    signal = {key: np.zeros(shape, dtype=np.float32) for key in runs}
    looks = {key: np.zeros(shape, dtype=np.float32) for key in runs}
    above = np.zeros(shape)
    # Every map of a cell is let go when it was read for the last time, so that nothing
    # of a cell stands in memory beside the next one under the beam.
    for k, of_cell, lumen, weighted in _cells_under_beam(scene, sigma_px):
        if tiles is not None:
            of_cell = _read_through(of_cell, tiles, grid.margin_px)
            lumen = _read_through(lumen, tiles, grid.margin_px)
            weighted = _read_through(weighted, tiles, grid.margin_px)
        of_lumen = np.zeros_like(weighted)
        np.divide(weighted, lumen, out=of_lumen, where=lumen > _LEAST_LUMEN)
        del weighted
        are_seen = looks_seen(lumen, of_lumen, above, preset.looks_max)
        above += lumen.astype(np.float64) * of_lumen
        del lumen, of_lumen
        seen = are_seen > 0
        if seen.any():
            for key, (first, end) in runs.items():
                least_first, most_first, least_end, most_end = bounds[key]
                if k < least_first or k >= most_end:
                    continue
                picked = seen
                if not (most_first <= k < least_end):
                    # the run holds the cell at some A-scans and not at others
                    picked = seen & of_a_scans((first <= k) & (k < end))
                np.maximum(signal[key], np.where(picked, of_cell, 0.0), out=signal[key])
                looks[key] += np.where(picked, are_seen, 0.0)
                del picked
        del of_cell, are_seen, seen
    if math.isfinite(preset.looks_max):
        for key in runs:
            np.minimum(looks[key], preset.looks_max, out=looks[key])
    return {part: (signal[key], looks[key]) for part, key in key_of.items()}


def _lumen_through(scene: Scene, tiles: _Tiles) -> dict[str, np.ndarray]:
    """The lumen of every slab of a scene on the fine pixels of the field as a displaced
    volume acquired it, times 255: the largest cover over the cells that the slab has at
    the A-scan where it stands in the picture, read at the place to which the A-scan is
    displaced."""
    grid = scene.grid
    side = FINE_PER_A_SCAN * grid.a_scans
    lumen = {name: np.zeros((side, side), dtype=np.uint8) for name in scene.slabs}
    for k in (grid.k_top + np.flatnonzero(scene.occupied)).tolist():
        cover = _read_through(scene.cell(k).cover, tiles, grid.margin_px)
        for name, slab in scene.slabs.items():
            inside = slab.holds(k)
            if inside.any():
                in_slab = np.where(_per_fine_pixel(inside), cover, np.uint8(0))
                np.maximum(lumen[name], in_slab, out=lumen[name])
    return lumen


def _tabled_up_to(most_seen: float, looks_max: float) -> float:
    """The number of looks up to which the gain of the looks is tabled for maps whose
    A-scans see ``most_seen`` looks at most: ``looks_max`` for a preset that sees few
    looks, and for one that sees more, what is seen, as a whole number of looks. So a
    preset that sees nearly every look that there is has a table as long as its
    vessels are deep, and not one of ``looks_max`` over the step entries."""
    if looks_max <= _LOOKS_TABLED:
        return float(looks_max)
    return float(min(looks_max, max(_LOOKS_TABLED, math.ceil(most_seen))))


@functools.lru_cache(maxsize=8)
def _gain_table(
    cv: float, law: str, pairs: int, looks_max: float
) -> tuple[np.ndarray, np.ndarray]:
    """The expected largest of n looks, for n from 0.05 to ``looks_max`` at steps of
    0.05 with ``looks_max`` as the last: the numbers of looks, and the gains."""
    count = int(math.floor(looks_max / _GAIN_STEP + 1e-9))
    looks = np.round(_GAIN_STEP * np.arange(1, count + 1), 10)
    if not len(looks) or looks[-1] < looks_max:
        looks = np.append(looks, looks_max)
    gains = np.array([looks_gain(cv, float(n), law, pairs) for n in looks])
    for array in (looks, gains):
        array.flags.writeable = False
    return looks, gains


# ----------------------------------------------------------------------------
# through the scan: what the displaced A-scans of a volume read
# ----------------------------------------------------------------------------
class _Displaced(NamedTuple):
    """What the displaced A-scans of one volume of a scan read of a scene, at each of
    the sixteen fine pixels of each. It is made of a volume of which half of the A-scans
    or fewer are displaced; of one that is mostly displaced every A-scan is read alike
    (:func:`_seen` and :func:`_lumen_through`, through the tiles of the volume).

    ``row`` and ``column`` name those fine pixels of the field and ``at`` the fine
    pixels of the grid of the scene that they read, row and column. By the key of a
    run of depth cells (``key_of``: for every slab of the preset, and for the cells
    above a slab) ``signal`` and ``looks`` hold what :func:`_seen` holds for a scan
    without a displacement, and ``lumen`` holds by slab the largest cover over the
    cells of the slab. The cells of a slab are those of the A-scan where it stands in
    the picture, read at the place to which the A-scan is displaced, as the
    acquisition reads them.
    """

    row: np.ndarray
    column: np.ndarray
    at: tuple[np.ndarray, np.ndarray]
    key_of: dict[Any, Any]
    signal: dict[Any, np.ndarray]
    looks: dict[Any, np.ndarray]
    lumen: dict[str, np.ndarray]


def _read_displaced(
    scene: Scene, beam_fwhm_um: float, volume: int, shift: np.ndarray
) -> _Displaced | None:
    """What the displaced A-scans of one volume of a scan read of a scene under a beam
    of the width ``beam_fwhm_um``; None for a volume without one.

    ``shift`` is the shift of every A-scan of the volume. For the fine pixels of the
    displaced A-scans every depth cell is laid under the beam again, in the parts of
    the fine grid that they read with as many fine pixels about them as the filter of
    the beam reaches, so that the maps are there what they are on the whole grid; the
    looks that are seen are counted from the top as for a scan without a displacement.
    For a preset with gaps a part reaches one A-scan further to every side: what the
    gaps leave of a vessel at a place follows from the looks of blood in the A-scans
    about that place, as they lie in the eye.
    """
    grid, preset, f = scene.grid, scene.preset, FINE_PER_A_SCAN
    sigma_px = _sigmas_on_grid(preset, beam_fwhm_um, volume)
    about = 0 if preset.gaps is None else f
    to_row, to_column = ends_of_filter(sigma_px)
    parts = parts_to_lay_again(grid, shift, (0, f), (to_row + about, to_column + about))
    if not parts:
        return None
    # the fine pixels of the displaced A-scans, those of one part behind those of another
    of_scan = tuple(
        np.repeat(np.concatenate(of_parts), f * f)
        for of_parts in ([part.row for part in parts], [part.column for part in parts])
    )
    within = np.tile(np.arange(f * f), len(of_scan[0]) // (f * f))
    row, column = f * of_scan[0] + within // f, f * of_scan[1] + within % f
    at_row = grid.margin_px + row - shift[of_scan][:, 1]
    at_column = grid.margin_px + column + shift[of_scan][:, 0]
    behind = np.cumsum([f * f * len(part.row) for part in parts]).tolist()
    pixels_of = [slice(*ends) for ends in zip([0, *behind[:-1]], behind)]

    key_of, runs = _cells_of_parts(scene)
    cells = {key: (first[of_scan], end[of_scan]) for key, (first, end) in runs.items()}
    of_slabs = {
        name: (slab.first[of_scan], slab.end[of_scan]) for name, slab in scene.slabs.items()
    }
    count = len(row)
    signal = {key: np.zeros(count, dtype=np.float32) for key in runs}
    looks = {key: np.zeros(count, dtype=np.float32) for key in runs}
    lumen = {name: np.zeros(count, dtype=np.uint8) for name in scene.slabs}

    def in_parts(k: int) -> Iterator[Any]:
        """A depth cell in one part after the other: what is laid under the beam again."""
        return cell_in_parts(scene, k, parts, sigma_px)

    def blood_of(laid: list[Any]) -> list[np.ndarray | None]:
        """The looks of blood of a cell in every part."""
        return [None if made is None else made[1][2] for made in laid]

    numbers = (grid.k_top + np.flatnonzero(scene.occupied)).tolist()
    in_order: Iterable[tuple[int, Iterable[Any], list[Any]]]
    if preset.gaps is None:
        # one part of one cell stands in memory at a time
        in_order = ((k, in_parts(k), []) for k in numbers)
    else:
        in_order = _with_the_blood_about(numbers, lambda k: list(in_parts(k)), blood_of)
    above = np.zeros(count)
    for k, laid, blood in in_order:
        cover = np.zeros(count, dtype=np.uint8)
        of_cell, under_beam, weighted = (np.zeros(count, dtype=np.float32) for _ in range(3))
        for number, (pixels, part, made) in enumerate(zip(pixels_of, parts, laid)):
            if made is None:
                continue
            covered, fine = made
            place = (at_row[pixels] - part.rows.start, at_column[pixels] - part.columns.start)
            cover[pixels] = covered[place]
            of_cell[pixels] = fine[0][place]
            under_beam[pixels] = fine[1][place]
            weighted[pixels] = fine[2][place]
            if blood:
                of_part = [near[number] for near in blood if near[number] is not None]
                of_cell[pixels] *= _left_by_gaps(preset, of_part)[place]
        # nothing of the parts of this cell stands here while the next is read
        del laid, blood
        for name, (first, end) in of_slabs.items():
            inside = (first <= k) & (k < end)
            np.maximum(lumen[name], np.where(inside, cover, np.uint8(0)), out=lumen[name])
        of_lumen = np.zeros_like(weighted)
        np.divide(weighted, under_beam, out=of_lumen, where=under_beam > _LEAST_LUMEN)
        are_seen = looks_seen(under_beam, of_lumen, above, preset.looks_max)
        above += under_beam.astype(np.float64) * of_lumen
        seen = are_seen > 0
        if not seen.any():
            continue
        for key, (first, end) in cells.items():
            picked = seen & (first <= k) & (k < end)
            np.maximum(signal[key], np.where(picked, of_cell, 0.0), out=signal[key])
            looks[key] += np.where(picked, are_seen, 0.0)
    if math.isfinite(preset.looks_max):
        for key in runs:
            np.minimum(looks[key], preset.looks_max, out=looks[key])
    return _Displaced(row, column, (at_row, at_column), key_of, signal, looks, lumen)


# ----------------------------------------------------------------------------
# one shot of a scene, as the labels read it
# ----------------------------------------------------------------------------
class _OfSlab(NamedTuple):
    """One slab of one shot as the labels read it.

    ``gain`` is the flow gain of the slab. ``expected`` is the picture value that its
    flow is expected to have on the fine pixels of the field, in units of V and before
    that gain, less what the slab is expected to lose to the removal of projections.
    ``level`` is the level that hides a vessel, at the A-scans of the field: a fine
    pixel has the level of its A-scan. ``removed`` is the level that the removal of
    projections compares a vessel with on the fine pixels, None for a slab without
    removal, and ``grey`` the grey that the removal is expected to leave there, in units
    of V, None where it leaves none: no vessel stands higher above its ground for it, but
    the display shows the two together. ``nearest`` holds for every fine pixel the place,
    in the flattened map, of the nearest pixel of a centre line of the slab, lines that
    are not thinned; None where the slab has no line.
    """

    gain: float
    expected: np.ndarray
    level: np.ndarray
    removed: np.ndarray | None
    grey: np.ndarray | None
    nearest: np.ndarray | None

    def on_its_grey(self, flow: np.ndarray, place: Any = ...) -> np.ndarray:
        """What the picture has where it has some flow of the slab, by default at every
        fine pixel and else at a ``place`` of the map: the flow on the grey that lies
        there."""
        return flow if self.grey is None else flow + self.grey[place]


class _Drawn(NamedTuple):
    """Some pieces of a scene on a grid over the field. ``on_line`` holds the number of
    the piece on every pixel that a centre line passes through, lines that are not
    thinned, and -1 elsewhere. ``owner`` holds for every pixel the piece that it
    belongs to, -1 everywhere where there is no piece."""

    on_line: np.ndarray
    owner: np.ndarray


@dataclass(frozen=True, eq=False)
class _Scan:
    """One shot of a scene with what the labels have worked out of it so far.

    ``vessels`` are the pieces of the scene as a scan without a displacement shows them.
    ``shifts`` holds for every volume of the scan the shift of each of its A-scans, and
    ``by_the_drift`` for every B-scan of the first volume but the last whether the drift
    of the eye and its seams alone can set it apart from the next: whether no event and no
    strip of rows begins or ends between the two. ``left`` holds what the reflectance of the
    scan, the dark lines of the volume and its blinks leave of the flow at every A-scan
    (None where they leave all of it everywhere), ``blink`` the A-scans that a blink took
    (None for a scan without one) and ``spread`` the share of the flow that the scan spread
    at every A-scan (None under a preset without a ``sharpness``). ``made`` keeps what was
    worked out, by a name.
    """

    scene: Scene
    shot: Shot
    acquisition: Acquisition
    vessels: _Vessels
    shifts: tuple[np.ndarray, ...]
    by_the_drift: np.ndarray
    left: tuple[np.ndarray | None, ...]
    blink: np.ndarray | None
    spread: np.ndarray | None
    made: dict[Hashable, Any]

    @property
    def side(self) -> int:
        """Fine pixels along one side of the field."""
        return FINE_PER_A_SCAN * self.scene.grid.a_scans

    @property
    def pixels(self) -> int:
        """Pixels along one side of the exported picture."""
        return self.scene.preset.export_pixels

    @property
    def pixel_um(self) -> float:
        """Size of a pixel of the exported picture, um."""
        return 1000.0 * self.scene.preset.field_mm / self.pixels

    @property
    def black(self) -> float:
        """The level that the shot shows at grey 0, in units of V."""
        return self.scene.preset.display.black + self.acquisition.black_shift

    @property
    def beam_um(self) -> float:
        """The width of the beam of the scan, um."""
        return float(self.shot.record["beam_um"])

    def once(self, name: Hashable, make: Callable[[], _Made]) -> _Made:
        """What ``make`` gives, made at the first call under a name."""
        if name not in self.made:
            self.made[name] = make()
        made: _Made = self.made[name]
        return made

    def tiles(self, volume: int = 0) -> _Tiles:
        """The tiles of the picture in which the A-scans of a volume read alike."""
        return self.once(("tiles", volume), lambda: _tiles(self.shifts[volume]))

    def drawn_in(self, pixels: int) -> _Tiles:
        """The tiles of a picture with ``pixels`` pixels a side, in its pixels, as the
        first volume read it, whose B-scans are the rows: so a line and a stroke are
        drawn."""
        return self.once(
            ("tiles of a picture", pixels),
            lambda: _tiles_of_picture(self.shifts[0], self.by_the_drift, pixels),
        )

    @property
    def still(self) -> bool:
        """Whether no A-scan of the scan is displaced, in any volume."""
        return all(self.tiles(volume).still for volume in range(len(self.shifts)))

    def displaced(self, volume: int) -> _Displaced | None:
        """What the displaced A-scans of a volume read that is not mostly displaced; None
        for a volume without."""
        return self.once(
            ("displaced", volume),
            lambda: _read_displaced(self.scene, self.beam_um, volume, self.shifts[volume]),
        )

    def of_field(self, fine_map: np.ndarray) -> np.ndarray:
        """A map of the fine grid of the scene over the field alone, every place where
        it lies in the eye."""
        margin = self.scene.grid.margin_px
        return fine_map[..., margin:-margin, margin:-margin]

    def through(self, fine_map: np.ndarray, volume: int) -> np.ndarray:
        """A map of the fine grid of the scene as one volume of the scan acquired it,
        over the field alone: every fine pixel of an A-scan read at the place to which
        the A-scan is displaced."""
        tiles = self.tiles(volume)
        if tiles.still:
            return self.of_field(fine_map)
        return _read_through(fine_map, tiles, self.scene.grid.margin_px)

    def seen(self, volume: int, part: Any) -> tuple[np.ndarray, np.ndarray]:
        """What the A-scans of a volume see of a slab of the preset, or with ``part``
        ("above", name) of the cells above one, on the fine pixels of the field as the
        volume acquired them: the largest noise-free signal over the cells that are
        seen, and the looks that are seen in them."""
        beam = self.beam_um
        if mostly_displaced(self.shifts[volume]):
            tiles = self.tiles(volume)
            return self.once(
                ("seen", volume), lambda: _seen(self.scene, beam, volume, tiles)
            )[part]
        still = self.scene.cached(
            beam,
            ("labels: what the A-scans see", volume),
            lambda: _seen(self.scene, beam, volume),
        )
        signal, looks = (self.of_field(fine_map) for fine_map in still[part])
        moved = self.displaced(volume)
        if moved is None:
            return signal, looks
        signal, looks = signal.copy(), looks.copy()
        key = moved.key_of[part]
        signal[moved.row, moved.column] = moved.signal[key]
        looks[moved.row, moved.column] = moved.looks[key]
        return signal, looks

    def lumen(self, name: str) -> list[np.ndarray]:
        """The lumen of a slab on the fine pixels of the field as each volume of the
        scan acquired it, times 255: the largest cover over the cells of the slab."""
        still = self.scene.slabs[name].lumen
        of_volumes = []
        for volume, shift in enumerate(self.shifts):
            if mostly_displaced(shift):
                tiles = self.tiles(volume)
                of_slabs = self.once(
                    ("lumen", volume), lambda: _lumen_through(self.scene, tiles)
                )
                of_volumes.append(of_slabs[name])
                continue
            moved = self.displaced(volume)
            acquired = still
            if moved is not None:
                acquired = still.copy()
                acquired[moved.row, moved.column] = moved.lumen[name]
            of_volumes.append(acquired)
        return of_volumes

    def reaching(self, slab: str, pieces: np.ndarray, shift: np.ndarray) -> np.ndarray:
        """Whether the lumen of each of some pieces reaches a slab where a part of the
        picture with the ``shift`` given for the piece shows it: by the cells of the slab
        at the A-scan that holds its middle there."""
        shown = self.vessels.middle[pieces] + shift * np.array([-1, 1])
        np.clip(shown, 0, self.side - 1, out=shown)
        of_slab = self.scene.slabs[slab]
        return _reaches(self.vessels, of_slab, shown[:, 1], shown[:, 0], pieces)

    @property
    def shown(self) -> _Vessels:
        """The pieces of the scene as this scan shows them: where the first volume has
        the middle of each, whether it has it at all, and the slabs that its lumen
        reaches there. A piece that the scan shows at its own place and a second time
        in a displaced B-scan is taken where it lies. One whose middle lies between two
        B-scans that the drift of the eye or a seam set apart, where no A-scan shows it, is
        taken on the nearer of the two, and on the upper where both are as near."""

        def find() -> _Vessels:
            vessels, tiles = self.vessels, self.drawn_in(self.side)
            if tiles.still:
                return vessels
            # of the tiles that show the middle of a piece the first by the order of their
            # parts, and only where there is none the row beside which the middle lies
            parts, count = int(tiles.part.max()) + 1, len(tiles.part)
            first, last, moved = tiles.first, tiles.last, tiles.moved
            above, below = tiles.between[:, 0] // 2, (tiles.between[:, 1] + 1) // 2
            beyond = np.array([0, max(int(above.max()), int(below.max()))])
            none = 2 * parts * count
            shown_in = np.full(len(vessels.middle), none, dtype=np.intp)
            for piece, tile in _pairs(
                tiles, moved, vessels.middle - beyond, vessels.middle + beyond
            ):
                column, row = (vessels.middle[piece] + moved[tile]).T
                past = row - np.clip(row, first[tile, 1], last[tile, 1] - 1)
                held = (column >= first[tile, 0]) & (column < last[tile, 0])
                held &= (past >= -above[tile]) & (past <= below[tile])
                order = ((past != 0) * parts + tiles.part[tile]) * count + tile
                np.minimum.at(shown_in, piece[held], order[held])
            shown = shown_in < none
            tile = shown_in[shown] % count
            there = vessels.middle[shown] + moved[tile]
            row, column = vessels.row.copy(), vessels.column.copy()
            row[shown] = np.clip(there[:, 1], first[tile, 1], last[tile, 1] - 1)
            column[shown] = there[:, 0]
            reaches = {
                name: _reaches(vessels, slab, row, column)
                for name, slab in self.scene.slabs.items()
            }
            return vessels._replace(row=row, column=column, in_field=shown, reaches=reaches)

        return self.once("pieces as the scan shows them", find)

    def ends(self, per_fine_pixel: float) -> tuple[np.ndarray, np.ndarray]:
        """The two ends of every piece of the scene where they lie in the eye, as
        (column, row) on a grid over the field that has ``per_fine_pixel`` pixels to a
        fine pixel."""
        pieces, margin = self.scene.pieces, self.scene.grid.margin_px
        return (pieces.start - margin) * per_fine_pixel, (
            pieces.end - margin
        ) * per_fine_pixel

    def grey(self, values_v: np.ndarray) -> np.ndarray:
        """The grey levels that the display of the shot gives to levels in units of V
        that stand before its display gain, as numbers from 0 to 255. The display is
        that of the picture without what the software of a device takes away."""
        display = self.scene.preset.display
        gain = gain_of_picture(display, self.acquisition.display_gain)
        shown = np.asarray(values_v, dtype=np.float64) * gain
        white = float(self.shot.record["white"])
        curve = (display.gamma, display.levels, display.shoulder)
        return grey_levels(shown, self.black, white, *curve).astype(np.float64)


def _static_noise_level(scan: _Scan, slab: str) -> np.ndarray:
    """The level that the static noise of a slab stays below in 97.5 of 100 scans, at
    every A-scan and in units of V: the static noise of the composition with constants
    in the place of its random fields, for the reflectance and the background setting
    of the scan as the record of the shot has them. A B-scan that a blink took has no
    noise."""
    scene, record = scan.scene, scan.shot.record
    shape = (scene.grid.a_scans, scene.grid.a_scans)
    fields = [np.full(shape, _NOISE_SHARE) for _ in scene.zones]
    gain = compose.noise_gain(record["reflectance_log10"])
    level = compose.static_noise(scene, fields, slab, 1.0, gain, scan.acquisition.background)
    return level if scan.blink is None else np.where(scan.blink, 0.0, level)


def _tail_weight(scan: _Scan, slab: str) -> np.ndarray | float:
    """The weight of the tail of the vessels above a slab, at every A-scan or as one
    number: that of the composition, which reads the calibre of the vessel above an
    A-scan through the shifts of a volume. For a scan with displaced A-scans it is the
    mean over the volumes."""
    if scan.still:
        return compose.tail_weights(scan.scene, slab, None)
    of_volumes = [compose.tail_weights(scan.scene, slab, shift) for shift in scan.shifts]
    if not isinstance(of_volumes[0], np.ndarray):
        return of_volumes[0]
    return np.mean(of_volumes, axis=0)


def _level(
    scan: _Scan,
    slab: str,
    grey: np.ndarray | None,
    above: np.ndarray | None,
    near: np.ndarray | None,
    rise: np.ndarray | None,
) -> np.ndarray:
    """The level that hides a vessel of a slab at every A-scan, in units of V before
    the display gain: the level of the static noise, and not below one grey level
    above the black of the shot, nor below the floor of a thousandth of V, which keeps
    it above 0 where the black of a shot lies below 0.

    ``grey`` is the grey on which the slab is expected to stand, in units of V on the fine
    pixels of the field, None where it stands on none: it lifts a vessel over the black, and
    what it covers of the black hides nothing. ``above`` is the expected value of the cells
    above the slab at every A-scan, where the removal of projections acts on its noise,
    and else None, and ``near`` the share of that which the slab has by the flow that it is
    expected to show about an A-scan, None for all of it. ``rise`` is by what that flow
    multiplies the noise there, and None where it does not."""
    grid = scan.scene.grid
    gain = gain_of_picture(scan.scene.preset.display, scan.acquisition.display_gain)
    shape = (grid.a_scans, grid.a_scans)
    if gain == 0:
        return np.full(shape, math.inf)
    white = float(scan.shot.record["white"])
    level = np.full(shape, (scan.black + (white - scan.black) / 255.0) / gain)
    if grey is not None and scan.black > 0:
        level -= np.minimum(grid.at_a_scans(grey), scan.black / gain)
    np.maximum(level, _LEAST_LEVEL_V, out=level)
    if scan.acquisition.background > 0:
        noise = _static_noise_level(scan, slab)
        if above is not None:
            taken = scan.scene.preset.removal_noise
            noise = compose.noise_after_removal(noise, above, taken, 1.0, near)
        if rise is not None:
            noise = noise * rise
        np.maximum(level, noise, out=level)
    return level


def _per_fine_pixel(a_scan_map: np.ndarray) -> np.ndarray:
    """A map of the A-scans of the field on the fine pixels of the field."""
    return np.repeat(np.repeat(a_scan_map, FINE_PER_A_SCAN, axis=0), FINE_PER_A_SCAN, axis=1)


def _expected(scan: _Scan, part: Any, speckle_of: str | None = None) -> np.ndarray:
    """The picture value that the flow of a slab is expected to have in a shot, on the
    fine pixels of the field, in units of V, before the flow gain of the slab and before
    the slab loses anything to the removal of projections; with ``part`` ("above", name),
    that of the cells above a slab. It is taken with the speckle that the slab
    ``speckle_of`` has in the scan and over the unit V that belongs to it, or without a slab
    with those of the preset, which are those of the slabs from the inner surface.

    For every volume it is the largest noise-free signal over the cells that an A-scan
    sees, read where the A-scan read, times the expected largest of the looks that it
    sees there and times what the reflectance of the scan, the dark line of its B-scan
    and a blink leave of the flow. The volumes are merged by their mean and smoothed as
    the picture is, and the flow of a slab, not that of the cells above one, is spread as the
    scan spread it."""
    preset, speckle = scan.scene.preset, scan.acquisition.speckle
    cv, for_speckle = preset.speckle_cv * speckle, 1.0
    if speckle_of is not None:
        cv, for_speckle = speckle_of_slab(preset, speckle_of, speckle)
    unit = float(scan.shot.record["plateau_gain"]) / for_speckle
    of_volumes = [scan.seen(volume, part) for volume in range(preset.volumes)]
    table = None
    if cv > 0:
        most_seen = max(float(looks.max()) for _, looks in of_volumes)
        table = _gain_table(
            float(cv),
            preset.look_law,
            preset.speckle_pairs,
            _tabled_up_to(most_seen, preset.looks_max),
        )
    total = np.zeros((scan.side, scan.side))
    for (signal, looks), left in zip(of_volumes, scan.left):
        flow = signal if table is None else signal * np.interp(looks, *table)
        total += flow if left is None else flow * _per_fine_pixel(left)
    total /= preset.volumes * unit
    total = ndimage.gaussian_filter(
        total, _smoothing(preset, FINE_PER_A_SCAN), mode="nearest"
    )
    if scan.spread is not None and isinstance(part, str):
        share = _per_fine_pixel(scan.spread)
        sigma_um = preset.sharpness.blur_um[1 if preset.slabs[part].removal else 0]
        grid = scan.scene.grid
        if sigma_um <= _MOST_SIGMA_PX * grid.fine_um:
            total = spread_out(total, share, sigma_um, grid.fine_um)
        else:
            # no filter goes over so many fine pixels: the mean is taken over the A-scans,
            # as the scan takes it
            about = spread_out(grid.at_a_scans(total), 1.0, sigma_um, grid.pitch_um)
            total += share * (_per_fine_pixel(about) - total)
    return total.astype(np.float32)


def _smoothing(preset: Preset, per_a_scan: int = 1) -> tuple[float, float]:
    """The sigmas of the smoothing of a picture, across its rows and along them, in pixels of
    a map with so many of them to an A-scan."""
    along = per_a_scan * preset.smooth_px
    return along * preset.smooth_across, along


def _expected_ground(scan: _Scan, slab: str) -> np.ndarray:
    """The greys that a slab is expected to have whatever lies above it, about the feet of the
    venules that rise from it and in patches, on the fine pixels of the field, in units of V:
    those of the composition where the A-scans of every volume read, without the grain of the
    scan, times what the reflectance of the scan, the dark lines and the blinks leave of a
    flow, merged and smoothed as the picture is."""
    preset, side = scan.scene.preset, scan.scene.grid.a_scans
    total = np.zeros((side, side))
    for volume, left in zip(range(preset.volumes), scan.left):
        shifts = None if scan.still else scan.shifts[volume]
        grey = compose.grey_at_feet(scan.scene, slab, shifts)
        if preset.veil is not None:
            grey += compose.grey_in_patches(scan.scene, slab, shifts)
        total += grey if left is None else grey * left
    total /= preset.volumes
    smooth = ndimage.gaussian_filter(total, _smoothing(preset), mode="nearest")
    return _per_fine_pixel(smooth).astype(np.float32)


def _nearest_line(scan: _Scan, slab: str) -> np.ndarray | None:
    """For every fine pixel of the field the place, in the flattened map, of the
    nearest pixel of a centre line of a slab, the lines as the scan acquired them and
    not thinned; None where the slab has no line. Of the drawing nothing else stays:
    the lines and the index maps of the distance transform are let go here."""
    on_line = _lines_on(scan, slab, scan.side)
    if not (on_line >= 0).any():
        return None
    rows, columns = ndimage.distance_transform_edt(
        on_line < 0, return_distances=False, return_indices=True
    )
    del on_line
    return (rows.astype(np.int64) * scan.side + columns).astype(np.int32)


def _of_slab(scan: _Scan, name: str) -> _OfSlab:
    """One slab of a shot as the labels read it, worked out once for a call."""

    def read() -> _OfSlab:
        preset, acquisition, grid = scan.scene.preset, scan.acquisition, scan.scene.grid
        rule = preset.slabs[name]
        removal = rule.removal and rule.top[0] != _INNER_SURFACE and acquisition.tails > 0
        removed = left = grey = above_noise = near = rise = None
        has_tail = False
        if removal:
            # what lies above the slab, as the slab above shows it
            weight, above = _tail_weight(scan, name), _expected(scan, ("above", name))
            # a slab without a tail has nothing to be removed: it loses nothing, and no
            # grey is left in it
            has_tail = np.any(weight > 0)
            about, reach_um = above, preset.removal_reach_um
            if reach_um > 0:
                # over the A-scans, as the scan takes it
                about = compose.above_about(grid.at_a_scans(above), reach_um, grid.pitch_um)
                about = _per_fine_pixel(about)
            if preset.removal_loss > 0 and has_tail:
                lost = compose.lost_to_removal(
                    about, preset.removal_loss, 1.0, preset.removal_power
                )
                left = 1.0 - lost
            if max(preset.removal_noise) > 0 and has_tail:
                above_noise = grid.at_a_scans(about)
            del about
            grey_is_left = preset.removal_grey > 0 and has_tail
            if isinstance(weight, np.ndarray):
                weight = _per_fine_pixel(weight)
            if grey_is_left:
                copied = above * (weight / preset.tail_weight)
                grey = compose.grey_of_removal(copied, preset.removal_grey, 1.0)
            if preset.removal_haze[0] > 0 and has_tail:
                haze = compose.haze_of_removal(
                    grid.at_a_scans(above), preset.removal_haze, 1.0, grid.pitch_um
                )
                haze = _per_fine_pixel(haze).astype(np.float32)
                grey = haze if grey is None else grey + haze
            # the tail of it has the speckle of the slab in which it lies
            if preset.speckle_below != 1.0 and preset.removal_residue > 0:
                above = _expected(scan, ("above", name), name)
            removed = (preset.removal_residue * acquisition.tails * weight) * above
            del above
        # drawn before the slab's own cells are laid under the beam: of the drawing only
        # the nearest line of every pixel stands beside them
        nearest = _nearest_line(scan, name)
        expected = _expected(scan, name, name)
        if grey is not None and preset.removal_near[0] > 0:
            share = compose.share_of_own_flow(
                grid.at_a_scans(expected), preset.removal_near, 1.0, grid.pitch_um
            )
            grey = grey * _per_fine_pixel(share).astype(np.float32)
        if left is not None and preset.removal_even[0] > 0:
            back = compose.back_from_removal(
                grid.at_a_scans(expected),
                1.0 - grid.at_a_scans(left),
                preset.removal_even,
                rule.gain,
                grid.pitch_um,
            )
            back = _per_fine_pixel(back).astype(np.float32)
            grey = back if grey is None else grey + back
        if rule.removal and (preset.foot_grey[0] > 0 or preset.veil is not None):
            ground = _expected_ground(scan, name)
            grey = ground if grey is None else grey + ground
        if above_noise is not None and preset.removal_noise_near[0] > 0:
            near = compose.share_of_own_flow(
                grid.at_a_scans(expected),
                preset.removal_noise_near,
                1.0,
                grid.pitch_um,
                "removal_noise_near",
            )
        if has_tail and preset.noise_beside_flow[0] > 0:
            rise = compose.rise_beside_flow(
                grid.at_a_scans(expected), preset.noise_beside_flow, 1.0, grid.pitch_um
            )
        if left is not None:
            expected *= left
        return _OfSlab(
            gain=float(rule.gain),
            expected=expected,
            level=_level(scan, name, grey, above_noise, near, rise).astype(np.float32),
            removed=removed,
            grey=grey,
            nearest=nearest,
        )

    return scan.once(("slab", name), read)


def _owner(scan: _Scan, slab: str) -> np.ndarray:
    """The piece that every fine pixel of the field belongs to in a slab, -1 everywhere
    where the slab has no piece (:func:`_drawn_on`): worked out where a policy reads
    it, once for a call."""
    return scan.once(("owner", slab), lambda: _drawn_on(scan, slab, scan.side).owner)


def _in_blocks(fine_map: np.ndarray) -> np.ndarray:
    """A map of the fine pixels of the field as the blocks of the sixteen fine pixels
    of each A-scan: a view of the shape (A-scans, 4, A-scans, 4)."""
    scans = fine_map.shape[0] // FINE_PER_A_SCAN
    return fine_map.reshape(scans, FINE_PER_A_SCAN, scans, FINE_PER_A_SCAN)


def _at_or_above(fine_map: np.ndarray, a_scan_map: np.ndarray) -> np.ndarray:
    """Where a map of the fine pixels of the field stands at the value of its A-scan or
    above it."""
    return (_in_blocks(fine_map) >= a_scan_map[:, None, :, None]).reshape(fine_map.shape)


def _seen_pixels(of_slab: _OfSlab) -> tuple[np.ndarray, np.ndarray]:
    """For every fine pixel of the field the expected value on the nearest centre line
    of the slab, its ridge, and whether a vessel with that ridge is seen: whether the
    ridge stands above the level and, where projections are removed, above what the
    removal compares it with at the same place."""
    if of_slab.nearest is None:
        nothing = np.zeros(of_slab.expected.shape, dtype=np.float32)
        return nothing, np.zeros(of_slab.expected.shape, dtype=bool)
    ridge = of_slab.expected.reshape(-1)[of_slab.nearest]
    seen = _at_or_above(of_slab.gain * ridge, of_slab.level)
    if of_slab.removed is not None:
        seen &= ridge > of_slab.removed.reshape(-1)[of_slab.nearest]
    return ridge, seen


def _visible(of_slab: _OfSlab, share: float = _HALF_HEIGHT) -> np.ndarray:
    """The fine pixels at which a slab is expected to show a vessel: where the vessel
    of the nearest centre line is seen, and the expected value stands above the level
    and at ``share`` of the ridge of that vessel or more."""
    ridge, seen = _seen_pixels(of_slab)
    flow = of_slab.gain * of_slab.expected
    least = share * of_slab.gain * ridge
    del ridge
    # the greater of the level and that share of the ridge, written into the map of the
    # share through the blocks of its A-scans
    blocks = _in_blocks(least)
    np.maximum(of_slab.level[:, None, :, None], blocks, out=blocks)
    return seen & (flow >= least)


# ----------------------------------------------------------------------------
# from the fine grid and from the pieces to the picture
# ----------------------------------------------------------------------------
def _on_export_grid(a_scan_map: np.ndarray, pixels: int) -> np.ndarray:
    """A map of the A-scans on the grid of the exported picture, as 32-bit numbers:
    itself, or resampled bilinearly where the picture has another number of pixels."""
    made = np.ascontiguousarray(a_scan_map, dtype=np.float32)
    if made.shape == (pixels, pixels):
        return made
    return np.array(Image.fromarray(made).resize((pixels, pixels), Image.Resampling.BILINEAR))


def _share(scan: _Scan, fine_map: np.ndarray) -> np.ndarray:
    """A map of the fine pixels of the field as the share of every pixel of the
    picture: the mean of the sixteen fine pixels of each A-scan."""
    return _on_export_grid(scan.scene.grid.blocks(fine_map), scan.pixels)


def _put(
    out: dict[str, np.ndarray], scan: _Scan, name: str, fine_map: np.ndarray, fine: bool
) -> None:
    """Enter a label that is first a map of the fine pixels of the field: a share as a
    share, a truth value as a share of one half or more, and with ``fine`` the map
    itself as well."""
    share = _share(scan, fine_map)
    out[name] = share >= 0.5 if fine_map.dtype == bool else share
    if fine:
        out[f"{name}_fine"] = fine_map.copy()


def _merged_cover(of_volumes: Sequence[np.ndarray]) -> np.ndarray:
    """The share of every fine pixel that lies over lumen, from its cover times 255 as
    each volume of a scan acquired it: the mean over the volumes."""
    full = np.float32(raster.COVER_FULL)
    if all(acquired is of_volumes[0] for acquired in of_volumes):
        return of_volumes[0].astype(np.float32) / full
    total = np.zeros(of_volumes[0].shape, dtype=np.float32)
    for acquired in of_volumes:
        total += acquired
    return total / (full * np.float32(len(of_volumes)))


def _pairs(
    tiles: _Tiles, moved: np.ndarray, low: np.ndarray, high: np.ndarray
) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """Which tiles of a picture show which things: pairs of the number of a thing and the
    number of a tile, a batch at a time, the things in rising order.

    ``low`` and ``high`` are the corners of the box of every thing where it lies in the
    eye, as (column, row) on the grid of the tiles, and ``moved`` is how far every tile
    shows the eye displaced there. A pair is given where the box of the thing, as the
    tile shows it, meets the tile or touches it. For a thing the bands of rows are asked
    that can show it, which are a few beside each other, and of each of them the tiles
    beside each other: so the time goes with what the picture shows, and not with the
    number of its tiles.
    """
    head, first, last = tiles.band[:-1], tiles.first, tiles.last
    top, bottom = first[head, 1], last[head, 1]
    least, most = (
        extreme.reduceat(moved, head, axis=0) for extreme in (np.minimum, np.maximum)
    )
    begin = np.searchsorted(bottom, low[:, 1] + least[:, 1].min(), side="left")
    behind = np.searchsorted(top, high[:, 1] + most[:, 1].max(), side="right")
    bands = np.maximum(behind - begin, 0)
    asked = np.cumsum(bands)
    # the tiles of all bands in one row: a column of a band as a number of its own
    width = int(last[:, 0].max()) + 1
    of_band = np.repeat(np.arange(len(head)), np.diff(tiles.band))
    left, right = width * of_band + first[:, 0], width * of_band + last[:, 0]
    at = 0
    while at < len(low):
        before = int(asked[at - 1]) if at else 0
        stop = int(np.searchsorted(asked, before + _PAIRS_AT_A_TIME, side="right"))
        stop = max(stop, at + 1)
        thing = np.repeat(np.arange(at, stop), bands[at:stop])
        band = begin[thing] + np.arange(len(thing)) - (asked[thing] - bands[thing] - before)
        meets = high[thing, 1] + most[band, 1] >= top[band]
        meets &= low[thing, 1] + least[band, 1] <= bottom[band]
        thing, band = thing[meets], band[meets]
        columns = (low[thing, 0] + least[band, 0], high[thing, 0] + most[band, 0])
        from_left, to_right = (
            width * band + np.clip(column, 0, width - 1) for column in columns
        )
        tile = np.searchsorted(right, from_left, side="left")
        count = np.maximum(np.searchsorted(left, to_right, side="right") - tile, 0)
        thing = np.repeat(thing, count)
        tile = np.repeat(tile - np.cumsum(count) + count, count) + np.arange(len(thing))
        meets = (high[thing] + moved[tile] >= first[tile]).all(axis=1)
        meets &= (low[thing] + moved[tile] <= last[tile]).all(axis=1)
        if meets.any():
            yield thing[meets], tile[meets]
        at = stop


def _on_the_rows_beside(
    start: np.ndarray, end: np.ndarray, rows: np.ndarray, beyond: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """What of some straight pieces lies between the rows of a tile and the rows beside
    it, laid on the row of the tile that is next to it.

    ``start`` and ``end`` are the ends of the pieces as (column, row), ``rows`` holds for
    each the first row of its tile and the one after its last, and ``beyond`` how far
    above the first and below the last the tile shows the eye on that row. Returns the
    place of every piece that has something there, and the two ends of what it has."""
    change = end - start
    level = change[:, 1] == 0.0
    slope = np.where(level, 1.0, change[:, 1])
    found = []
    for on_row, low, high in (
        (rows[:, 0], rows[:, 0] - beyond[:, 0], rows[:, 0]),
        (np.nextafter(rows[:, 1], -np.inf), rows[:, 1], rows[:, 1] + beyond[:, 1]),
    ):
        at_low, at_high = (low - start[:, 1]) / slope, (high - start[:, 1]) / slope
        enter = np.where(level, 0.0, np.maximum(np.minimum(at_low, at_high), 0.0))
        leave = np.where(level, 1.0, np.minimum(np.maximum(at_low, at_high), 1.0))
        lies = np.where(level, (start[:, 1] >= low) & (start[:, 1] <= high), enter <= leave)
        index = np.flatnonzero(lies & (low < high))
        ends = (
            np.column_stack([start[index, 0] + at[index] * change[index, 0], on_row[index]])
            for at in (enter, leave)
        )
        found.append((index, *ends))
    of_pieces, starts, ends_ = (np.concatenate(parts) for parts in zip(*found))
    return of_pieces, starts, ends_


def _over_the_borders(
    start: np.ndarray, end: np.ndarray, rows: np.ndarray, step: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """What joins some straight pieces, as a tile shows them, to what the rows beyond its
    borders show of them: for every piece that crosses the middle between the two in the
    eye, a line from where the one shows that place to where the other does.

    ``start``, ``end`` and ``rows`` are those of :func:`_on_the_rows_beside`, and
    ``step`` is that of the tile of every piece (:class:`_Tiles`), in the pixels of the
    grid. Returns the place of every piece that crosses a border, and the two ends of
    the line."""
    change = end - start
    slope = np.where(change[:, 1] == 0.0, 1.0, change[:, 1])
    found = []
    for border, (of_tile, of_other) in enumerate(
        ((np.maximum, np.minimum), (np.minimum, np.maximum))
    ):
        edge, (right, down) = rows[:, border], step[:, border].T
        at = (edge - down / 2.0 - start[:, 1]) / slope
        crosses = (change[:, 1] != 0.0) & (at >= 0.0) & (at <= 1.0)
        index = np.flatnonzero(crosses & ((right != 0.0) | (down != 0.0)))
        column = start[:, 0] + at * change[:, 0]
        here = np.column_stack([column, of_tile(edge, edge - down / 2.0)])
        there = np.column_stack([column + right, of_other(edge, edge + down / 2.0)])
        found.append((index, here[index], there[index]))
    of_pieces, starts, ends = (np.concatenate(parts) for parts in zip(*found))
    return of_pieces, starts, ends


def _in_parts(
    scan: _Scan,
    pixels: int,
    numbers: np.ndarray,
    slab: str | None,
    beside_px: np.ndarray | float,
    draw: Callable[[np.ndarray, np.ndarray, np.ndarray, raster.Windows | None], np.ndarray],
    rank: np.ndarray | None = None,
) -> np.ndarray:
    """Pieces of a scene drawn on a grid over the field that has ``pixels`` pixels a
    side, as the first volume of the scan acquired them: for every pixel the number of
    the piece that has it, and -1 where none has.

    A picture shows the eye displaced in every part in which its A-scans read beside their
    place. So the pieces are drawn in each part displaced as the part shows them, and the part
    holds what falls on its own pixels: a line breaks where the picture breaks. Between two
    rows that the drift of the eye or a seam set apart by less than an A-scan it does not
    break: what neither reads is drawn on the nearer of the two (:class:`_Tiles`), and in a
    picture with more pixels than A-scans, which is resized from them, the two are joined.
    ``numbers`` are the pieces that are drawn, in rising order, and with a ``slab`` those of
    them whose lumen reaches it where the part shows them. ``draw(start, end, pieces,
    windows)`` draws pieces with those ends, each in its window of the grid, and returns for
    every pixel the place of its piece in the list given, as the raster does. A piece is given
    to it for every tile of the picture that its box meets as the tile shows it, the box grown
    by ``beside_px`` pixels (one number, or one for every piece of the scene). Of two pieces
    on a pixel the one with the larger ``rank`` has it, a number for every piece of the scene
    by which ``draw`` decides too, and among equals the one with the smaller number. All tiles
    are drawn at one go, a batch of pieces at a time: a scan whose B-scans each read a place
    of their own takes little longer than one in which none is displaced. A scan without a
    displaced A-scan has one part, which is drawn as it lies in the eye.
    """
    per_fine_pixel = pixels / scan.side
    start, end = scan.ends(per_fine_pixel)
    tiles = scan.drawn_in(pixels)
    if tiles.still:
        index = numbers
        if slab is not None:
            index = numbers[scan.vessels.reaches[slab][numbers]]
        held = draw(start[index], end[index], index, None)
        return np.append(index, -1)[held].astype(np.int32)
    first, last, moved = tiles.first, tiles.last, tiles.moved * per_fine_pixel
    # the coordinates of the pieces of a part count from the first pixel of the part
    corner = np.full((int(tiles.part.max()) + 1, 2), pixels, dtype=np.intp)
    np.minimum.at(corner, tiles.part, first)
    origin = corner[tiles.part]
    beside = beside_px
    if isinstance(beside_px, np.ndarray):
        beside = beside_px[numbers][:, None]
    beyond, step = 0.5 * per_fine_pixel * tiles.between, per_fine_pixel * tiles.step
    beside = beside + np.array([0.0, float(beyond.max())])
    joins = pixels == scan.pixels > scan.scene.grid.a_scans
    low = np.minimum(start[numbers], end[numbers]) - beside
    high = np.maximum(start[numbers], end[numbers]) + beside
    standing = np.append(np.zeros(len(start)) if rank is None else rank, -math.inf)
    holder = np.full((pixels, pixels), -1, dtype=np.int32)
    for thing, tile in _pairs(tiles, moved, low, high):
        piece = numbers[thing]
        if slab is not None:
            reaches = scan.reaching(slab, piece, tiles.shift[tile])
            piece, tile = piece[reaches], tile[reaches]
        to = moved[tile] - origin[tile]
        ends = start[piece] + to, end[piece] + to
        if step.any():
            rows = np.column_stack([first[tile, 1], last[tile, 1]]) - origin[tile, 1:]
            more = [_on_the_rows_beside(*ends, rows.astype(float), beyond[tile])]
            if joins:
                more.append(_over_the_borders(*ends, rows.astype(float), step[tile]))
            of_pair = np.concatenate([np.arange(len(piece)), *(one[0] for one in more)])
            # in rising order, by which the smaller number has a pixel among equals
            in_order = np.argsort(piece[of_pair], kind="stable")
            piece, tile = piece[of_pair[in_order]], tile[of_pair[in_order]]
            ends = tuple(
                np.concatenate([of_pairs, *(one[at] for one in more)])[in_order]
                for at, of_pairs in enumerate(ends, start=1)
            )
        of_part = origin[tile]
        windows = raster.Windows(of_part, first[tile] - of_part, last[tile] - of_part)
        held = np.append(piece, -1)[draw(*ends, piece, windows)]
        # the pieces of a later batch have larger numbers: they win by their rank alone
        better = standing[held] > standing[holder]
        holder[better] = held[better]
    return holder


def _lines_on(scan: _Scan, slab: str | None, pixels: int) -> np.ndarray:
    """The centre lines of the pieces of a slab, or without a slab of all pieces, as
    the scan acquired them, on a grid over the field that has ``pixels`` pixels a
    side: for every pixel the number of the piece whose line passes through it, of the
    widest where several do, and -1 where none does. The lines are not thinned."""
    lumen, shape = scan.vessels.lumen_um, (pixels, pixels)
    every = np.flatnonzero(scan.vessels.drawable)

    def draw(
        start: np.ndarray, end: np.ndarray, pieces: np.ndarray, windows: raster.Windows | None
    ) -> np.ndarray:
        return raster.lines(start, end, shape, rank=lumen[pieces], windows=windows)

    return _in_parts(scan, pixels, every, slab, _BESIDE_A_LINE_PX, draw, rank=lumen)


def _lumens_on(scan: _Scan, slab: str | None, pixels: int, pixel_um: float) -> np.ndarray:
    """The lumens of the pieces of a slab, or without a slab of all pieces, as the scan
    acquired them, on a grid over the field that has ``pixels`` pixels of ``pixel_um``
    a side: for every pixel the number of the widest piece whose lumen, as it is
    drawn, holds the centre of the pixel, and -1 where none does."""
    lumen, shape = scan.vessels.lumen_um, (pixels, pixels)
    every = np.flatnonzero(scan.vessels.drawable)
    width_px = 2.0 * scan.scene.pieces.drawn_um / pixel_um

    def draw(
        start: np.ndarray, end: np.ndarray, pieces: np.ndarray, windows: raster.Windows | None
    ) -> np.ndarray:
        width = width_px[pieces]
        return raster.strokes(start, end, width, shape, rank=lumen[pieces], windows=windows)

    beside = np.maximum(width_px, 0.0) / 2.0 + _BESIDE_A_LINE_PX
    return _in_parts(scan, pixels, every, slab, beside, draw, rank=lumen)


def _drawn_on(scan: _Scan, slab: str, pixels: int) -> _Drawn:
    """The pieces whose lumen reaches a slab, as the scan acquired them, on a grid over
    the field that has ``pixels`` pixels a side: their centre lines, and the piece that
    every pixel belongs to.

    A pixel belongs to the widest piece whose lumen holds its centre or whose centre
    line passes through it; a pixel that no piece has belongs to the piece of the
    nearest pixel that one has. So a pixel inside a wide lumen is that of the wide
    vessel, also where the line of a capillary passes over it.
    """
    on_line = _lines_on(scan, slab, pixels)
    pixel_um = scan.scene.grid.fine_um / (pixels / scan.side)
    in_lumen = _lumens_on(scan, slab, pixels, pixel_um)
    rank = np.append(scan.vessels.lumen_um, -math.inf)
    owner = np.where(rank[in_lumen] >= rank[on_line], in_lumen, on_line)
    if (owner >= 0).any() and not (owner >= 0).all():
        rows, columns = ndimage.distance_transform_edt(
            owner < 0, return_distances=False, return_indices=True
        )
        owner = owner[rows, columns]
    return _Drawn(on_line, owner.astype(np.int32))


def _thinned(on_line: np.ndarray) -> np.ndarray:
    """What is left of centre lines when they are thinned to one pixel."""
    return skeletonize(on_line >= 0, method="lee").astype(bool)


def _zone(free: np.ndarray, fovea: tuple[int, int] | None, erosion_px: int) -> np.ndarray:
    """The part of the free pixels that stays connected to the pixel ``fovea`` (row,
    column) when ``erosion_px`` pixels are taken from the edge of what is free, with
    those pixels given back inside what is free. Nothing where the fovea is not on the
    grid, or not in what is left."""
    zone = np.zeros(free.shape, dtype=bool)
    if fovea is None:
        return zone
    cross = ndimage.generate_binary_structure(2, 1)
    core = ndimage.binary_erosion(free, structure=cross, iterations=erosion_px)
    parts, _ = ndimage.label(core)
    if not parts[fovea]:
        return zone
    grown = ndimage.binary_dilation(
        parts == parts[fovea], structure=cross, iterations=erosion_px
    )
    return grown & free


def _fovea(scan: _Scan) -> tuple[int, int] | None:
    """The fine pixel of the field that holds the centre of the fovea, as (row,
    column), or None where the field does not hold it or the network names none."""
    grid = scan.scene.grid
    place = scan.scene.meta["anat"].get("fovea")
    try:
        x, y = (float(part) for part in place)
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(x) and math.isfinite(y)):
        return None
    row = math.floor(float(grid.row(y)) - grid.margin_px)
    column = math.floor(float(grid.column(x)) - grid.margin_px)
    if not (0 <= row < scan.side and 0 <= column < scan.side):
        return None
    return row, column


def _inside(scan: _Scan, polygon_mm: Any, beside: int = 0) -> np.ndarray:
    """The fine pixels of the field whose centres lie inside a closed polygon of
    points (x, y) in mm, by the rule of even and odd; with ``beside``, those of the
    field and of so many fine pixels beyond it on every side."""
    grid, side = scan.scene.grid, scan.side
    points = np.asarray(polygon_mm, dtype=np.float64)
    column = grid.column(points[:, 0]) - grid.margin_px
    row = grid.row(points[:, 1]) - grid.margin_px
    crossings = np.zeros((side + 2 * beside, side + 2 * beside + 1), dtype=np.int32)
    for number in range(len(points)):
        (x0, y0), (x1, y1) = (
            (column[at], row[at]) for at in (number, (number + 1) % len(points))
        )
        if y0 == y1:
            continue
        low, high = min(y0, y1), max(y0, y1)
        first = max(math.ceil(low - 0.5), -beside)
        last = min(math.ceil(high - 0.5), side + beside)
        if first >= last:
            continue
        centres = np.arange(first, last) + 0.5
        crossed = x0 + (centres - y0) * (x1 - x0) / (y1 - y0)
        beyond = np.clip(np.ceil(crossed - 0.5), -beside, side + beside).astype(np.int64)
        np.add.at(crossings, (np.arange(first, last) + beside, beyond + beside), 1)
    return (np.cumsum(crossings[:, :-1], axis=1) % 2).astype(bool)


def _outline(scan: _Scan, polygon_mm: Any) -> np.ndarray:
    """The inside of a polygon on the fine pixels of the field as the scan acquired
    it: a truth value, and for a scan whose volumes read it at two places the share
    of the volumes that have a pixel inside."""
    if scan.still:
        return _inside(scan, polygon_mm)
    on_grid = _inside(scan, polygon_mm, scan.scene.grid.margin_px)
    total = np.zeros((scan.side, scan.side), dtype=np.float32)
    for volume in range(len(scan.shifts)):
        total += scan.through(on_grid, volume)
    return total / np.float32(len(scan.shifts))


# ----------------------------------------------------------------------------
# the labels of a policy
# ----------------------------------------------------------------------------
def _medians(group: np.ndarray, value: np.ndarray, groups: int) -> np.ndarray:
    """The median of the values of every group, NaN for a group without a value."""
    order = np.lexsort((value, group))
    group, value = group[order], value[order]
    first = np.searchsorted(group, np.arange(groups), side="left")
    count = np.searchsorted(group, np.arange(groups), side="right") - first
    median = np.full(groups, np.nan)
    some = count > 0
    lower = first[some] + (count[some] - 1) // 2
    upper = first[some] + count[some] // 2
    median[some] = 0.5 * (value[lower] + value[upper])
    return median


def _picture_statistics(scan: _Scan, name: str, slab: str) -> tuple[float, float]:
    """The mean and the standard deviation of the grey of the picture of a slab."""
    if slab not in scan.shot.images:
        raise ValueError(
            f"The policy {name!r} counts its level in standard deviations of the grey of "
            f"the picture of the slab {slab!r} (level_unit 'sd'), and the shot has no "
            f"picture of that slab. Its pictures: {list(scan.shot.images)}."
        )
    picture = np.asarray(scan.shot.images[slab], dtype=np.float64)
    return float(picture.mean()), float(picture.std())


def _chosen(scan: _Scan, name: str, record: Policy) -> np.ndarray:
    """The pieces of a scene that a policy chooses in a shot, by its own record and
    without the policies that it adds: a truth value for every piece. A piece is asked
    where the scan shows it."""
    vessels, pieces = scan.shown, scan.scene.pieces
    of_slab = _of_slab(scan, record.slab)
    candidates = vessels.reaches[record.slab] & np.isin(pieces.kind, record.kinds)
    if record.drawn_only:
        candidates &= vessels.drawn
    place = (vessels.row, vessels.column)
    of_scan = (vessels.row // FINE_PER_A_SCAN, vessels.column // FINE_PER_A_SCAN)
    before_gain = of_slab.expected[place].astype(np.float64)
    in_noise = of_slab.gain * before_gain / of_slab.level[of_scan]
    clause = None
    if record.seen and of_slab.removed is not None:
        clause = before_gain > of_slab.removed[place]
    level = None
    if record.level != 0:
        level = in_noise
        if record.level_unit == "sd":
            mean, spread = _picture_statistics(scan, name, record.slab)
            if spread == 0:
                return np.zeros(len(pieces), dtype=bool)
            shown = of_slab.on_its_grey(of_slab.gain * before_gain, place)
            level = (scan.grey(shown) - mean) / spread

    if not record.whole:
        chosen = candidates.copy()
        if record.lumen_um > 0:
            chosen &= vessels.lumen_um >= record.lumen_um
        if record.seen:
            chosen &= in_noise >= 1.0
        if clause is not None:
            chosen &= clause
        if level is not None:
            chosen &= level >= record.level
        return chosen

    nameless = candidates & (vessels.vessel < 0)
    if nameless.any():
        raise ValueError(
            f"The policy {name!r} keeps or drops whole vessels (whole), and "
            f"{int(nameless.sum())} of the pieces of the beds that it could mark have "
            "no strand, the name of a whole vessel of a bed: the network gives none "
            "(strand -1). A policy with whole=False asks each piece by itself."
        )
    counted = candidates & vessels.in_field
    group, weight = vessels.vessel[counted], vessels.length_um[counted]
    groups = int(vessels.vessel.max()) + 1 if len(vessels.vessel) else 0
    length = np.bincount(group, weight, groups)
    in_field = length > 0

    def over_the_vessel(values: np.ndarray) -> np.ndarray:
        total = np.bincount(group, weight * values[counted], groups)
        return np.divide(total, length, out=np.zeros(groups), where=in_field)

    keep = in_field.copy()
    if record.lumen_um > 0:
        lumen = _medians(group, vessels.lumen_um[counted], groups)
        keep &= np.nan_to_num(lumen, nan=-math.inf) >= record.lumen_um
    if record.seen:
        keep &= over_the_vessel(in_noise) >= 1.0
    if clause is not None:
        keep &= over_the_vessel(clause.astype(np.float64)) > 0.5
    if level is not None:
        keep &= over_the_vessel(level) >= record.level
    chosen = candidates.copy()
    chosen[candidates] = keep[vessels.vessel[candidates]]
    return chosen


def _stroke_px(scan: _Scan, name: str, record: Policy, chosen: np.ndarray) -> np.ndarray:
    """The width in pixels of the picture with which a policy draws each of the pieces
    that it chose: max(1, sqrt(w0^2 + (a d)^2) / pixel - margin) for the lumen d."""
    w0_um, a, margin_px = record.stroke
    lumen = scan.vessels.lumen_um[chosen]
    width = np.maximum(
        1.0, np.sqrt(w0_um * w0_um + (a * lumen) ** 2) / scan.pixel_um - margin_px
    )
    if len(width) and float(width.max()) > scan.pixels:
        raise ValueError(
            f"Field 'stroke' of the policy {name!r} is {record.stroke!r}: it draws a "
            f"vessel of {float(lumen.max()):g} um {float(width.max()):g} pixels wide, "
            f"wider than the {scan.pixels} pixels of the picture."
        )
    return width


def _strokes_of(scan: _Scan, chosen: np.ndarray, width_px: np.ndarray) -> np.ndarray:
    """The pixels of the picture that the strokes of the pieces ``chosen`` cover, each
    drawn ``width_px`` pixels wide (a number for each of them), as the scan acquired
    the pieces."""
    numbers = np.flatnonzero(chosen)
    width, shape = np.zeros(len(chosen)), (scan.pixels, scan.pixels)
    width[numbers] = width_px

    def draw(
        start: np.ndarray, end: np.ndarray, pieces: np.ndarray, windows: raster.Windows | None
    ) -> np.ndarray:
        return raster.strokes(start, end, width[pieces], shape, windows=windows)

    beside = width / 2.0 + _BESIDE_A_LINE_PX
    return _in_parts(scan, scan.pixels, numbers, None, beside, draw) >= 0


def _policy_label(
    scan: _Scan,
    name: str,
    policies: Mapping[str, Policy],
    lines: Mapping[str, tuple[np.ndarray, np.ndarray]],
    zone_visible: np.ndarray,
) -> np.ndarray:
    """The label of one policy on the grid of the exported picture.

    ``lines`` holds for a slab the piece on every pixel of its centre lines and what
    is left of the lines when they are thinned, and ``zone_visible`` is the zone that
    the picture of the slab of the policy shows.
    """
    record = policies[name]
    chosen = _chosen(scan, name, record)
    for added in record.add:
        chosen |= _chosen(scan, added, policies[added])
    shape = (scan.pixels, scan.pixels)
    if record.draw == "line":
        piece, thinned = lines[record.slab]
        label = thinned & np.append(chosen, False)[piece]
    elif record.draw == "stroke":
        label = _strokes_of(scan, chosen, _stroke_px(scan, name, record, chosen))
    else:
        of_slab = _of_slab(scan, record.slab)
        if of_slab.nearest is None:
            label = np.zeros(shape, dtype=bool)
        else:
            if record.grey is None:
                marked = _visible(of_slab, record.expected_level)
            else:
                _, seen = _seen_pixels(of_slab)
                flow = of_slab.gain * of_slab.expected
                above = _at_or_above(flow, of_slab.level)
                shown = scan.grey(of_slab.on_its_grey(flow))
                marked = seen & above & (shown >= record.grey)
            owner = _owner(scan, record.slab)
            label = _share(scan, marked & np.append(chosen, False)[owner]) >= 0.5
    if record.ring_um > 0:
        if not zone_visible.any():
            return np.zeros(shape, dtype=bool)
        away_um = ndimage.distance_transform_edt(~zone_visible) * scan.pixel_um
        label &= ~zone_visible & (away_um <= record.ring_um)
    return label


# ----------------------------------------------------------------------------
# what is refused, and what a record says of its scan
# ----------------------------------------------------------------------------
def _settings(scene: Scene, shot: Shot) -> Acquisition:
    """The settings of the scan of a shot, from its record; ``ValueError`` for a shot
    that was not made of the scene."""
    preset, record = scene.preset, shot.record
    try:
        acquisition = Acquisition(**record["acquisition"])
        made_with = (
            record["preset"],
            float(record["beam_um"]),
            float(record["plateau_gain"]),
            float(record["white"]),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(
            "The record of the shot does not say how the shot was made: labels reads "
            "its 'preset', 'acquisition', 'beam_um', 'plateau_gain' and 'white'. "
            f"({type(error).__name__}: {error})"
        ) from error
    of_scene = (
        preset.name,
        beam_um(preset, acquisition),
        plateau_gain(preset, acquisition.speckle),
    )
    if not 0 < of_scene[2] < math.inf:
        raise ValueError(
            f"The preset {preset.name!r} sees looks_max = {preset.looks_max} looks: a "
            "scan with speckle then has no unit V, and labels cannot be made for it."
        )
    same = made_with[0] == of_scene[0] and all(
        math.isclose(one, other, rel_tol=1e-9, abs_tol=0.0)
        for one, other in zip(made_with[1:3], of_scene[1:])
    )
    shape = (preset.export_pixels, preset.export_pixels)
    if not same or any(np.shape(picture) != shape for picture in shot.images.values()):
        raise ValueError(
            "The shot is not a scan of this scene: its record names the preset "
            f"{made_with[0]!r} with a beam of {made_with[1]:g} um and a unit V of "
            f"{made_with[2]:g}, and the scene has the preset {of_scene[0]!r}, which "
            f"gives a scan with these settings a beam of {of_scene[1]:g} um, a unit V "
            f"of {of_scene[2]:g} and pictures of {shape[0]} pixels a side."
        )
    return acquisition


def _a_scan_map(record: Mapping[str, Any], name: str, shape: tuple[int, int]) -> np.ndarray:
    """A map of the A-scans from the record of a shot, or a ``ValueError`` that names
    it."""
    try:
        found = np.asarray(record[name])
    except KeyError as error:
        raise ValueError(_not_said(f"it has no {name!r}")) from error
    if found.shape != shape or found.dtype.kind not in "biuf":
        raise ValueError(
            _not_said(
                f"its {name!r} is no map of the A-scans, of the shape {shape}: it has "
                f"the type {found.dtype} and the shape {found.shape}"
            )
        )
    return found


def _not_said(what: str) -> str:
    """What is said of a record that does not say what happened in its scan."""
    return (
        "The record of the shot does not say what happened in its scan as an "
        f"acquisition writes it: {what}. The labels read, for every volume, its "
        "'shift_px', its 'events' and its 'blinks', the 'strips' of the merged picture, "
        f"and the maps {', '.join(repr(name) for name in _OF_THE_MOTION[1:])}, "
        "'reflectance_log10' and, under a preset with a sharpness, 'share_spread'."
    )


def _by_the_drift(record: Mapping[str, Any], lines: int) -> np.ndarray:
    """For every B-scan of the first volume of a scan but the last of its ``lines`` whether
    the drift of the eye and its seams alone can set it apart from the next, which no list of
    the record names: whether no event of the volume, and no strip of rows of the merged
    picture, begins or ends between the two, by the lists of the record. ``ValueError`` for a
    record without them."""
    alone = np.ones(lines + 1, dtype=bool)
    try:
        runs = [*record["volumes"][0]["events"]]
        runs += [strip for strip in record["strips"] if strip["axis"] == 0]
        for run in runs:
            first = int(run["line"])
            alone[[min(first, lines), min(first + int(run["hold"]), lines)]] = False
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(
            _not_said(
                "its 'strips', or the events of its first volume, do not say between which "
                f"B-scans they begin and end ({type(error).__name__}: {error})"
            )
        ) from error
    return alone[1:lines]


def _motion(
    scene: Scene, record: Mapping[str, Any]
) -> tuple[tuple[np.ndarray, ...], list[np.ndarray], np.ndarray]:
    """What moved in the scan of a shot, from its record: for every volume the shift of
    each of its A-scans, in whole fine pixels along x and along y, and what its dark
    lines and its blinks leave of the flow of each of its B-scans; and the A-scans
    that a blink took.

    ``ValueError`` is raised for a record that does not hold these for the volumes of
    the preset, for a shift that reads beyond the fine grid of the scene, and for a
    record whose lists of events and blinks say another thing than its maps."""
    grid, volumes = scene.grid, scene.preset.volumes
    shape = (grid.a_scans, grid.a_scans)
    of_volumes = record.get("volumes")
    if not isinstance(of_volumes, (list, tuple)) or len(of_volumes) != volumes:
        raise ValueError(
            _not_said(
                f"its 'volumes' are not the {volumes} of the preset {scene.preset.name!r}"
            )
        )
    shifts, left, gains, blinks = [], [], [], []
    for volume, of_volume in enumerate(of_volumes):
        try:
            shift = np.asarray(of_volume["shift_px"])
            gain, blink = np.ones(shape[0]), np.zeros(shape[0], dtype=bool)
            for event in of_volume["events"]:
                first = int(event["line"])
                gain[first : first + int(event["width"])] *= float(event["gain"])
            for band in of_volume["blinks"]:
                first = int(band["line"])
                blink[first : first + int(band["lines"])] = True
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(
                _not_said(
                    f"volume {volume} lacks its shifts, its events or its blinks "
                    f"({type(error).__name__}: {error})"
                )
            ) from error
        if shift.shape != (*shape, 2) or shift.dtype.kind not in "iu":
            raise ValueError(
                _not_said(
                    f"'shift_px' of volume {volume} is not whole fine pixels along x and "
                    f"along y for every A-scan, of the shape {(*shape, 2)}: it has the "
                    f"type {shift.dtype} and the shape {shift.shape}"
                )
            )
        shift = shift.astype(np.int64)
        if shift.size and int(np.abs(shift).max()) > grid.margin_px:
            raise ValueError(
                _not_said(
                    f"'shift_px' of volume {volume} has a shift of "
                    f"{int(np.abs(shift).max())} fine pixels, and the fine grid of the "
                    f"scene ends {grid.margin_px} fine pixels beside the field"
                )
            )
        shifts.append(shift)
        gains.append(_along_b_scans(gain, volume))
        blinks.append(_along_b_scans(blink, volume))
        left.append(
            np.broadcast_to(_along_b_scans(np.where(blink, 0.0, gain), volume), shape)
        )
    line_gain = _a_scan_map(record, "line_gain", shape)
    taken = _a_scan_map(record, "blink", shape)
    by_lists, in_a_band = np.zeros(shape), np.zeros(shape, dtype=bool)
    for gain, blink in zip(gains, blinks):
        by_lists += gain / volumes
        in_a_band |= blink
    if (
        np.abs(by_lists - line_gain).max() > _SAME_GAIN
        or taken.dtype != bool
        or not np.array_equal(in_a_band, taken)
    ):
        raise ValueError(
            _not_said(
                "the dark lines and the blinks of its lists ('events' and 'blinks' of "
                "every volume) are not those of its maps ('line_gain', 'blink')"
            )
        )
    return tuple(shifts), left, taken


def _scan_of(scene: Scene, shot: Shot, acquisition: Acquisition, vessels: _Vessels) -> _Scan:
    """A shot of a scene as the labels read it: with the shifts of its A-scans, with
    what its reflectance, its dark lines and its blinks leave of the flow of every
    volume, and with the share of the flow that it spread."""
    record, grid = shot.record, scene.grid
    shape = (grid.a_scans, grid.a_scans)
    shifts, of_lines, blink = _motion(scene, record)
    # The record holds the reflectance as 32-bit numbers. The level of the scan is taken
    # as such a number as well, so that a scan whose reflectance is its level alone
    # keeps all of its flow to the last digit.
    of_reflectance = compose.flow_factor(
        _a_scan_map(record, "reflectance_log10", shape),
        float(np.float32(acquisition.signal)),
        scene.preset.flow_coupling,
    )
    left: list[np.ndarray | None] = []
    for of_volume in of_lines:
        of_flow = of_reflectance * of_volume
        left.append(None if (of_flow == 1.0).all() else of_flow)
    spread = None
    if scene.preset.sharpness is not None:
        spread = _a_scan_map(record, "share_spread", shape).astype(np.float64)
    return _Scan(
        scene=scene,
        shot=shot,
        acquisition=acquisition,
        vessels=vessels,
        shifts=shifts,
        by_the_drift=_by_the_drift(record, grid.a_scans),
        left=tuple(left),
        blink=blink if blink.any() else None,
        spread=spread,
        made={},
    )


def _check_filters(scene: Scene, beam_fwhm_um: float) -> None:
    """Refuse a preset or a beam with a filter that an acquisition does not take either:
    the smoothing of a picture, and the beam of the shot, with a sigma of more pixels
    than a Gaussian filter of the instrument may have. No shot of the acquisition is
    refused here; a shot that is given with another scene of its name can be. What the
    labels expect of a picture is smoothed on the fine grid, with four times as many
    of its pixels."""
    preset = scene.preset
    smooth = preset.smooth_px
    if not 0 <= smooth <= _MOST_SIGMA_PX:
        raise ValueError(
            f"Field 'smooth_px' of the preset {preset.name!r} is {smooth!r}; the labels "
            f"take what an acquisition takes: 0 to {_MOST_SIGMA_PX:g} pixels."
        )
    across = smooth * preset.smooth_across
    if not across <= _MOST_SIGMA_PX:
        raise ValueError(
            f"Field 'smooth_across' of the preset {preset.name!r} is "
            f"{preset.smooth_across!r}, with which its smoothing across the rows is "
            f"{across:g} pixels; the labels take what an acquisition takes: 0 to "
            f"{_MOST_SIGMA_PX:g} pixels."
        )
    widest = max(beam_sigmas_px(preset, beam_fwhm_um))
    if widest > _MOST_SIGMA_PX:
        raise ValueError(
            f"The beam of the shot is {beam_fwhm_um:g} um wide (beam_fwhm_um and "
            f"scan_duty of the preset {preset.name!r}, with the defocus_um of the "
            f"scan), a sigma of {widest:g} fine pixels along its fast axis; the labels "
            f"take what an acquisition takes: {_MOST_SIGMA_PX:g} fine pixels at the most."
        )


def _asked(preset: Preset, shot: Shot, slabs: Sequence[str] | None) -> list[str]:
    """The names of the slabs that labels are asked for, each once: by default those
    of the pictures of the shot, in the order of the preset."""
    if slabs is None:
        return [name for name in preset.slabs if name in shot.images]
    if isinstance(slabs, str) or not isinstance(slabs, Sequence) or not len(slabs):
        raise ValueError(
            "The slabs of the labels are a list of names of slabs of the preset, one or "
            f"more, or None for those of the pictures of the shot; got {slabs!r}. The "
            f"preset {preset.name!r} has: {list(preset.slabs)}."
        )
    for name in slabs:
        if not isinstance(name, str) or name not in preset.slabs:
            raise ValueError(
                f"The preset {preset.name!r} has no slab {name!r}. Its slabs: "
                f"{list(preset.slabs)}."
            )
    return list(dict.fromkeys(slabs))


def _label_names(names: Sequence[str]) -> set[str]:
    """The names of the labels that are no policy labels, for the slabs asked for."""
    found = set()
    for pattern, entry in LABELS.items():
        if "<slab>" in pattern:
            found |= {pattern.replace("<slab>", name) for name in names}
        elif "<n>" in pattern:
            found |= {
                pattern.replace("<n>", str(bed)) for bed in range(len(interchange.BEDS) + 1)
            }
        elif entry["slabs"] == _NO_SLAB:
            found.add(pattern)
    return found


def _policies_asked(
    policies: Mapping[str, Policy] | bool, scene: Scene, names: Sequence[str]
) -> tuple[dict[str, Policy], dict[str, Policy]]:
    """The policies whose labels are made, and all the records by which they are made:
    those of the table whose slab was asked for, or those of a mapping."""
    if isinstance(policies, (bool, np.bool_)):
        known = dict(POLICIES) if policies else {}
        of_preset = scene.preset.slabs
        asked = {
            name: record
            for name, record in known.items()
            if record.slab in names
            and all(
                added not in known or known[added].slab in of_preset for added in record.add
            )
        }
    elif isinstance(policies, Mapping):
        known = asked = dict(policies)
        taken = _label_names(names)
        for name, record in asked.items():
            if not _is_word(name) or name in taken or name.endswith("_fine"):
                raise ValueError(
                    f"A policy is given under a name of its own, a word of letters, "
                    f"digits and underscores that is no name of another label; got "
                    f"{name!r}."
                )
            if not isinstance(record, Policy):
                raise ValueError(
                    f"The policy {name!r} is a labels.Policy; got a value of the type "
                    f"{type(record).__name__}."
                )
            if record.slab not in names:
                raise ValueError(
                    f"The policy {name!r} is for the slab {record.slab!r}, which is not "
                    f"among the slabs that labels are asked for: {list(names)}."
                )
    else:
        raise ValueError(
            "policies takes True for the policies of labels.POLICIES, False for none, "
            f"or a dict of names and labels.Policy records; got {policies!r}."
        )
    for name, record in asked.items():
        for added in record.add:
            if added not in known or known[added].slab not in scene.preset.slabs:
                raise ValueError(
                    f"The policy {name!r} adds the vessels of the policy {added!r}, "
                    "which is not among the policies given, or is for a slab that the "
                    f"preset {scene.preset.name!r} does not have."
                )
    if asked and scene.legacy:
        raise ValueError(
            "No policy label can be made for this scene: its network is of before the "
            "exchange format had a version (scene.legacy_network), and its pieces have "
            "no strand, the name of a whole vessel of a bed, which a policy keeps or "
            "drops. labels(..., policies=False) gives every other label."
        )
    return asked, known


# ----------------------------------------------------------------------------
# the labels of a shot
# ----------------------------------------------------------------------------
def labels(
    scene: Scene,
    shot: Shot,
    slabs: Sequence[str] | None = None,
    fine: bool = False,
    policies: Mapping[str, Policy] | bool = True,
) -> dict[str, np.ndarray]:
    """The labels of one shot of a scene, by their names, on the grid of the exported
    picture: what the network holds there, what the scan can show of it, what the
    graders of a label set would mark, and where the scan left its marks.

    ``shot`` is a scan of ``scene`` (:func:`~vivarium_eye_vessels.octa.acquire.acquire`),
    with or without motion. ``slabs`` names the slabs of the preset for which labels
    are wanted, by default those of the pictures of the shot. With ``fine`` every
    label that is a share or a truth value of a place in the eye is returned on the
    fine grid of the field as well, four times the A-scans a side, under
    ``<name>_fine``. ``policies`` is True for the policies of ``POLICIES`` (those whose
    slab was asked for), False for none, or a dict of names and :class:`Policy`
    records, each of which gives a label under its name. ``LABELS`` describes every
    label; the head of the module says how each is made.

    The arrays are the caller's own. Neither the scene nor the shot is changed, but
    for what the scene keeps for the beam of the shot. Of a shot the labels read its
    record and not its noise: two scans of a scene with the same settings have the
    same labels, but for what the seed of a scan puts into its record (what moved in
    it, where the shadows of its floaters lie, and the white of a device that sets it
    for every picture), for the three masks of where a tail acted, which are events
    of a scan, and for a policy that counts its level in standard deviations of the
    grey of the picture.

    ``ValueError`` is raised for what is no scene and no shot, for a shot that was not
    made of the scene or whose record does not say what happened in its scan, for a
    slab that the preset does not have (the message names the slabs that it has), and
    for policies that cannot be drawn, as the head of the module lists them.
    """
    if not isinstance(scene, Scene):
        raise ValueError(
            "Labels are those of a shot of a Scene (scene.build_scene); got a value of "
            f"the type {type(scene).__name__} for the scene."
        )
    if not isinstance(shot, Shot):
        raise ValueError(
            "Labels are those of a Shot of a scene (acquire.acquire); got a value of "
            f"the type {type(shot).__name__} for the shot."
        )
    if not isinstance(fine, (bool, np.bool_)):
        raise ValueError(f"fine takes True or False; got {fine!r}.")
    acquisition = _settings(scene, shot)
    _check_filters(scene, float(shot.record["beam_um"]))
    check_shot(scene, shot)
    names = _asked(scene.preset, shot, slabs)
    asked, known = _policies_asked(policies, scene, names)

    tree_roles = tuple(int(role) for role in interchange.TREE_ROLES)
    with np.errstate(under="ignore"):
        vessels = scene.kept(
            ("labels: the pieces", tree_roles), lambda: _vessels(scene, tree_roles)
        )
        scan = _scan_of(scene, shot, acquisition, vessels)
        # the record is held to say what happened in its scan before anything is drawn;
        # its maps are laid on the grid of the picture where they are entered
        of_record = _of_the_record(scan, names)
        out: dict[str, np.ndarray] = {}
        free = _exact(out, scan, names, bool(fine))
        kind_of = np.append(scene.pieces.kind, 0).astype(np.uint8)
        drawn = {name: _drawn_on(scan, name, scan.pixels) for name in names}
        lines = {name: (drawn[name].on_line, _thinned(drawn[name].on_line)) for name in names}
        # from here on a map that is read no more is let go
        for name in names:
            on_line, thinned = lines[name]
            lumen_um = np.append(vessels.lumen_um, 0.0)[on_line]
            out[f"centreline_{name}"] = np.where(thinned, lumen_um, 0.0).astype(np.float32)
            del lumen_um
        of_all = _lines_on(scan, None, scan.pixels)
        out["centreline_kind"] = np.where(_thinned(of_all), kind_of[of_all], 0).astype(
            np.uint8
        )
        del of_all

        fovea = _fovea(scan)
        zone_visible = {}
        for name in names:
            erosion = max(1, round(_ZONE_EROSION_UM / scene.grid.fine_um))
            _put(out, scan, f"zone_{name}", _zone(free[name], fovea, erosion), bool(fine))
        del free
        outline = scene.meta["avascular_zone"]["outline_mm"]
        inside = np.zeros((scan.side, scan.side), dtype=bool)
        if outline is not None:
            inside = _outline(scan, outline)
        _put_truth(out, scan, "zone_outline", inside, bool(fine))
        del inside

        for name in names:
            visible = _visible(_of_slab(scan, name))
            _put(out, scan, f"visible_{name}", visible, bool(fine))
            out[f"visible_kind_{name}"] = np.where(
                out[f"visible_{name}"], kind_of[drawn[name].owner], 0
            ).astype(np.uint8)
            erosion = max(1, round(_VISIBLE_ZONE_EROSION_UM / scene.grid.fine_um))
            _put(
                out, scan, f"zone_visible_{name}", _zone(~visible, fovea, erosion), bool(fine)
            )
            zone_visible[name] = out[f"zone_visible_{name}"]
            del visible

        for name, a_scan_map in of_record.items():
            out[name] = _on_picture(a_scan_map, scan.pixels)
        for name, record in asked.items():
            out[name] = _policy_label(scan, name, known, lines, zone_visible[record.slab])
    return out


def _put_truth(
    out: dict[str, np.ndarray], scan: _Scan, name: str, fine_map: np.ndarray, fine: bool
) -> None:
    """Enter a label that is a truth value of a place in the eye, from a map of the
    fine pixels of the field that is a truth value or, where the volumes of a scan
    read a place twice, the share of the volumes in which it holds: true from one half
    on, on the fine grid as in the picture."""
    if fine_map.dtype == bool:
        _put(out, scan, name, fine_map, fine)
        return
    out[name] = _share(scan, fine_map) >= 0.5
    if fine:
        out[f"{name}_fine"] = fine_map >= 0.5


def _exact(
    out: dict[str, np.ndarray], scan: _Scan, names: Sequence[str], fine: bool
) -> dict[str, np.ndarray]:
    """Enter the labels that are geometry alone: the lumen of every slab asked for, of
    every kind and of every bed, the vessels without flow, and the calibre. Returns
    for every slab the fine pixels of the field that are free of its lumen."""
    free = {}
    for name in names:
        of_volumes = scan.lumen(name)
        _put(out, scan, f"lumen_{name}", _merged_cover(of_volumes), fine)
        over_lumen = np.sum(of_volumes, axis=0, dtype=np.int32)
        free[name] = over_lumen < _FREE_BELOW * raster.COVER_FULL * len(of_volumes)
    _put_groups(out, scan, fine)
    widest = _lumens_on(scan, None, scan.pixels, scan.pixel_um)
    out["calibre"] = raster.values_of(widest, scan.vessels.lumen_um.astype(np.float32))
    return free


def _put_groups(out: dict[str, np.ndarray], scan: _Scan, fine: bool) -> None:
    """Enter the lumen of every kind and of every bed and that of the vessels without
    flow, at every depth. Their cover on the fine grid, nine maps, is drawn for the
    call and stands no longer than these labels take: it is not kept with the scene."""
    full = np.float32(raster.COVER_FULL)
    cover = _cover_by_group(scan.scene)
    by_name = {
        **{
            f"lumen_{interchange.KIND_NAMES[kind]}": cover["kind"][number]
            for number, kind in enumerate(_KINDS)
        },
        **{f"bed_{bed}": cover["bed"][bed] for bed in range(len(cover["bed"]))},
        "no_flow": cover["no_flow"],
    }
    for name, of_group in by_name.items():
        if scan.still:
            acquired = scan.of_field(of_group).astype(np.float32) / full
        else:
            acquired = _merged_cover(
                [scan.through(of_group, volume) for volume in range(len(scan.shifts))]
            )
        _put(out, scan, name, acquired, fine)


def _of_the_record(scan: _Scan, names: Sequence[str]) -> dict[str, np.ndarray]:
    """The maps of the A-scans by which the record of a shot says where its scan left
    its marks, by the names of their labels and as the record holds them: for every
    slab asked for of which the shot has a picture the three masks of where a tail
    acted, and for the whole scan its bright and dark lines, its blinks, how far its
    A-scans read from their places and from each other, and its reflectance.
    ``ValueError`` for a record that does not hold them. A label is such a map on the
    grid of the exported picture (:func:`_on_picture`)."""
    record, grid = scan.shot.record, scan.scene.grid
    shape = (grid.a_scans, grid.a_scans)
    held: dict[str, np.ndarray] = {}
    for mask in ("replica", "replica_left", "removed_flow"):
        by_slab = record.get(mask)
        if not isinstance(by_slab, Mapping):
            raise ValueError(_not_said(f"it has no masks {mask!r} by slab"))
        for name in names:
            if name in by_slab:
                found = np.asarray(by_slab[name])
                if found.shape != shape or found.dtype != bool:
                    raise ValueError(
                        _not_said(f"{mask!r} of the slab {name!r} is no mask of the A-scans")
                    )
                held[f"{mask}_{name}"] = found
    of_the_scan = {
        "bright_lines": "rise",
        "dark_lines": "line_gain",
        "blink": "blink",
        "displacement_um": "displacement_um",
        "doubling_um": "doubling_um",
        "reflectance_log10": "reflectance_log10",
    }
    for name, of_record in of_the_scan.items():
        held[name] = _a_scan_map(record, of_record, shape)
    return held


def _on_picture(a_scan_map: np.ndarray, pixels: int) -> np.ndarray:
    """A map of the A-scans from the record of a shot on the grid of the exported
    picture, ``pixels`` a side: a mask as the pixels of which one half or more is
    marked, any other map as 32-bit numbers. The array is the caller's own."""
    if a_scan_map.dtype == bool:
        return _on_export_grid(a_scan_map, pixels) >= 0.5
    return np.array(_on_export_grid(a_scan_map, pixels))
