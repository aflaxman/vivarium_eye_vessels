"""What a scan of the OCTA instrument lays beside the flow of a slab, and how the picture
of a slab is composed of it: the reflectance of the scan, the static noise of the tissue,
the tails that vessels leave in the slabs below them, and the removal of those tails.

The flow of a slab is what the acquisition projects of the blood that moves in it
(:mod:`~vivarium_eye_vessels.octa.acquire`). A picture holds more than that. Tissue that
does not move gives a signal as well, the static noise. A vessel leaves a copy of itself
in every slab below it, its tail. Where the eye reflects less light, the noise falls and,
further down, the flow is lost. And the software of a device takes the tails out of a
deep slab again, more or less, and can take a share of the slab itself with them and
leave a grey in its place.

    log_r, parts = reflectance((304, 304), acquisition, seed)
    of_flow = flow_factor(log_r, acquisition.signal, preset.flow_coupling)
    fields = zone_fields(scene, seed)
    noise = static_noise(scene, fields, "deep", unit, noise_gain(log_r), acquisition.background)
    weight = tail_weights(scene, "deep")
    loss, grey = preset.removal_loss, preset.removal_grey
    lost = lost_to_removal(flow_above, loss, unit)
    rule, residue = preset.slabs["deep"], preset.removal_residue
    made = composed(flow, tail, noise, rule, residue, unit, lost)
    made.linear + unit * grey_of_removal(flow_above, grey, unit)
    made.raw, made.replica

Every array is on the grid of the A-scans of a picture, rows from the superior edge down
and columns from the smallest x, unless a function says otherwise.

**Reflectance** (:func:`reflectance`). The logarithm (base 10) of the reflectance at
every A-scan, relative to the median scan, is the ``signal`` of the scan, less a
``vignette`` that grows towards the corners of the field, less a ``tilt`` that grows from
one edge to the other in the direction ``tilt_angle``, less the shadows of its
``floaters``. With u and v the place of an A-scan in the field, each from -1 to 1, u
growing with x and v with y, the vignette is ``vignette`` x ((u^2 + v^2) / 2)^2 and the
tilt ``tilt`` x (u cos a + v sin a + 1) / 2, not below 0 and not above the tilt itself.
A floater is an ellipse with a Gaussian profile, which ends where it has fallen to a
part in 1e30 of its depth; at a place that several cover, the deepest shadow stands.
Their places, sizes, directions and depths come from a generator of their own, six
uniform numbers for each floater in turn: the centre along u, the centre along v, the
length, the width, the angle and the depth. A scan with one floater more has the
floaters that it had, and no scan has more than 1,000. The sizes and the shapes of
floaters are assumed.

The reflectance acts twice. The static noise is multiplied by :func:`noise_gain`: 1 +
2.164 for every decade, the line of Gao et al. 2016 for the mean background of an
avascular zone against the signal strength of a scan, and not below 0.55, where that
paper finds the fall to end. The flow and the tails are multiplied by
:func:`flow_factor`: the flow is lost where the reflectance falls to the level at which
a device masks its signal, one decade below the median scan, and is whole from half a
decade below it; and on a device whose flow signal follows the reflectance
(``flow_coupling`` of the preset) it follows the reflectance of the place, but not the
level of the scan as a whole, which the display of such a device evens out.

**Static noise** (:func:`zone_fields`, :func:`static_noise`). A preset has two depth
zones, an inner and an outer one. Each has one random field for a scan, which every slab
shares: standard normal numbers, correlated along the rows and along the columns of the
picture with the two lengths of the zone, wrapped at the edges, as the share of a normal
distribution that lies below each (u, between 0 and 1). At an A-scan a zone is the
largest of K values of its family, K growing as a straight line with the thickness of
the zone there. A slab takes of a zone the share psi of its thickness that lies in the
slab:

    x      the quantile of the family at u^(1 / (psi K)); nothing where psi K is 0
    noise  (offset + scale x) x unit x gain x background, not below 0

and shows the largest noise of its zones. In every preset the inner zone is that of the
superficial slab and the outer one that of the deep slab. So the slab of both complexes
shows the noise of the two single slabs where each is the larger. A slab that holds a
part of a zone shows a weaker form of the same field, and one that holds less than one
value of it, psi K below 1, no noise at many places. Tissue in no zone has no noise.
The two zones of a preset meet as its two slabs do; a preset can give either bounds of its
own, and tissue that then lies between the two zones adds nothing to a slab that holds it,
while a slab that holds a part of both shows the larger. With ``scale_per_um`` of a
zone above 0 its scale grows with the tissue of the zone that the slab holds, t um of
it: ``scale`` x (1 + ``scale_per_um`` x t). With a ``thin_power`` p above 0 all of its noise
is multiplied by (100 um / t)^p, t held at 10 um and more, so that a slab which holds less
tissue of the zone shows more of it. With ``clusters`` of a share c above 0 a part c of the
variance of its field belongs to normal numbers that are correlated over the reach of the
clusters: what lies near to each other is noisier or stiller together. And with ``rows`` of a
share d above 0 a part d of it belongs to one normal number for every row, so that faint lines
run along the B-scans. The numbers above then have the rest, and the law of the noise at one
A-scan stays, as long as the clusters reach over a small part of the field.

With ``strokes_px`` of the lengths s and w the field that these numbers make is drawn out into
strokes: at every A-scan it is the largest, over twelve directions, of its means under a
Gaussian of the sigma s along the direction and w across it, less the mean of these numbers
over the picture and over their spread. The largest of twelve means that are so much alike is
nearly a normal number again: for the numbers of ``plex_3mm_matched`` 97.4 % of them lie below
1.96, where the normal law has 97.5 %. And with a ``skew`` k of a zone of the normal family x
becomes

    (exp(k x) - exp(k^2 / 2)) / sqrt(exp(2 k^2) - exp(k^2))

which has the mean 0 and the spread 1 as x has them where a zone is one value, and leans to
large ones: a noise with few very bright grains above many faint ones.

Thicknesses are counted from the inner surface down: where the rule of a zone or of a slab puts
a bound above that surface, as the rule of the deep slab of an AngioVue does in the foveal pit,
the part above it is no tissue.

Where a zone has no thickness, as the inner zone of an AngioVue has none in the pit, no
share of it can be measured, and the rules decide: all of the zone, which is its least
number of cells, goes to a slab whose rule holds the rule of the zone, and nothing of it to
any other slab. The rule of a slab holds that of a zone when the slab begins at the upper
bound of the zone or further in and ends at its lower bound or further out; two bounds at
one surface are compared by their offsets, two at different surfaces by the surfaces, in the
order in which a retina has them. So the superficial slab and the slab of both complexes
show the noise of the inner zone in the pit, and the deep slab, which begins where that zone
ends or below it, shows there the noise of the outer zone alone: the numbers of the outer
zone were set on deep pictures so. A border of the layers and a surface of the Zeiss rule
have no order that every retina has: there the depths of the two bounds at the place decide,
and a slab that reaches beyond the bound of the zone holds it. No preset of the package
has two such bounds; the params of a run can give a preset one.

Given constants in the place of the fields, :func:`static_noise` is the level below
which the noise of each zone stays in that share of all scans, which is what a label of
the visible vessels asks for.

**Tails** (:func:`tail_weights`). The tail of the vessels above a slab is a second
projection of the cells above its top, with a speckle of its own, times a weight. The
acquisition makes the projection; here is the weight: ``tail_weight`` of the preset for
every vessel, or, with ``tail_by_calibre_um`` above 0, a weight that rises with the
calibre d of the widest vessel that has lumen above the slab under the A-scan,

    tail_weight x (1 - exp(-d / tail_by_calibre_um)) / (1 - exp(-35 / tail_by_calibre_um))

which is ``tail_weight`` at 35 um, less under a thinner vessel and more under a wider
one, and nothing beside a vessel. ``plex_3mm_matched`` and ``plex_3mm_export`` hold a length
above 0, and no other preset does.

**Composition and removal** (:func:`composed`). With F the flow of a slab and T its tail,
both merged and smoothed, and N its noise, a slab from the inner surface shows the larger
of gain x F and N; a slab below shows the largest of gain x F, T and N; and where the
device removes projections, the flow is kept where it stands out from what is left of
the tail, F > residue x T, and the slab shows the largest of gain x kept, residue x T
and N. The gain of a slab is a factor on its own flow and on nothing else. Three masks
say where a tail acted.

**What a slab loses to the removal** (:func:`lost_to_removal`). Under a preset with
``removal_loss`` above 0 a slab from which the device removes projections, and which has
a tail, loses a share of its own flow before it is composed: that is multiplied at every
A-scan by

    1 - removal_loss x min(a, 1)        with a = A / V

A is what the scan shows of the vessels above the slab, the projection of the cells above
its top, merged and smoothed as a flow is, and with the speckle of these cells
themselves: that of their own picture, not that of the tail. So the vessels of a deep
picture are dimmer where the picture above it is bright, and by the whole
``removal_loss`` where that shows the plateau of a wide vessel, one V, or more. Under a
dimmer vessel it loses less, in proportion. The tail loses nothing, nor does the
picture before the removal, and a slab from which nothing is removed is what it is without
the rule. The static noise has a rule of its own.

Two forms say how the loss goes with what lies above. With a ``removal_power`` p it is
``removal_loss`` x min(a, 1)^p, so that with a p above 1 a small vessel takes little and a
wide one all. With a ``removal_reach_um`` above 0 a is the mean of A / V under a Gaussian of
that sigma (:func:`above_about`), here and in what the removal does to the noise: a device
that subtracts what it expects of a vessel does not know its speckle, and does not write it
into the slab below.

**What comes back of it** (:func:`back_from_removal`). Under a preset with a ``removal_even``
of the share e and the reach s, e above 0, the slab has at every A-scan

    e x gain x l x G

more than it is composed of, l being the share of its flow that it lost there, G the mean of
its own flow about the place under a Gaussian of the sigma s, and gain that of the slab. So
under a wide vessel the slab is darker than beside it and not black: what is gone is the
pattern of its vessels, and a part of their light is left as a soft grey. The picture before
the removal has none of it.

**What the removal does to the noise** (:func:`noise_after_removal`). Under a preset with a
``removal_noise`` of the level g and the share r above 0 the static noise N of such a slab
becomes, with the same a and before the slab is composed,

    max(N x (1 + r x min(a, 1)) - V x g x min(a, 1), 0)

so that less noise is left under a vessel above, and what is left is rougher: what is
taken is a level, as a device takes one that subtracts what it expects of the vessel above,
and what it takes it from varies the more. Without it the ground under a vessel has the
grain that it has elsewhere.

Under a preset with a ``removal_noise_near`` of the level m and the reach s, m above 0, min(a,
1) is multiplied there by min(G / (V x m), 1), G being the mean of the slab's own flow about
the A-scan under a Gaussian of the sigma s (:func:`share_of_own_flow`). So the removal does
to the noise what it does where the slab shows vessels, and nothing in its dark middle and at
the edge of that, over which the vessels of the slab above reach: there published and saved
pictures have the grain of the rest of that middle.

Under a preset with a ``noise_beside_flow`` of the number b and the reach s, b above 0, what
stands of the noise of such a slab is multiplied at every A-scan (:func:`rise_beside_flow`) by

    1 + b x G / V

G being the mean of the slab's own flow about the A-scan, under a Gaussian of the sigma s. So
the ground between the capillaries of a deep slab, from which the removal has taken a level
nearly everywhere, is grey and grainy as that of published pictures is, and the dark middle,
where no blood flows, stays as it is.

**What the removal leaves grey** (:func:`grey_of_removal`). Under a preset with
``removal_grey`` above 0 such a slab has a grey under the vessels above it. Once it is
composed, at every A-scan

    V x removal_grey x a

is added to it, with the same a: a faint copy of what the scan shows of the vessels
above. Where the tails go by the calibre (``tail_by_calibre_um`` above 0) A is first
multiplied, volume by volume, by the weight of the tail over ``tail_weight``, so that a
thin vessel leaves a fainter copy and there is none beside a vessel; the loss takes A as
it is. It lies under the vessels of the slab and between them alike, so that the gaps
between them are no longer dark there, and it is no flow and no noise: it loses nothing,
has no gain and is in no mask. It has the grain with which the scan shows the vessels
above, and is not held where these are brighter than V, so that it is no smooth band.
What is left of a tail (``removal_residue``) is another thing: that has the grain of the
tail, and is shown where it is the largest of what a slab has. The picture before the
removal has none of this grey.

Under a preset with a ``removal_near`` of the level m and the reach s, m above 0, that grey is
multiplied at every A-scan by the share (:func:`share_of_own_flow`)

    min(G / (V x m), 1)

G being the mean of the slab's own flow about the A-scan, under a Gaussian of the sigma s. So
it is whole where the slab shows vessels and goes to nothing in the dark middle of a deep
slab, over which the vessels of the slab above reach farther in: there published pictures
show no copy of them.

**The haze under the vessels above** (:func:`haze_of_removal`). Under a preset with a
``removal_haze`` of the level g and the reach s, g above 0, such a slab has a soft grey as
well about the places at which the scan shows vessels above it: at every A-scan

    V x g x the mean of min(A / V, 1) under a Gaussian of the sigma s,

A being the projection by which the loss goes, times the share that a ``removal_near``
leaves of the other grey. It is no copy of a vessel: it lies beside one as under it, and
fills the ground between the capillaries of the slab where the picture above is bright. It
is laid on when the backgrounds are taken, as the next one is.

**The grey about the feet of rising venules** (:func:`grey_at_feet`). Under a preset with a
``foot_grey`` such a slab has a soft grey where the venules that drain the bed rise from it
(``Slab.feet`` of a scene): with a level g and a reach s, at every A-scan

    V x g x sum of exp(-d^2 / (2 s^2))

over the feet in the slab, with d the distance in the plane from the foot to the place that
the A-scan reads. A local background would take most of it away again, and what published
pictures show at the places where their capillaries gather lies on slabs that have lost
theirs: so whoever composes a picture lays it on when the background is taken. The gaps
between the capillaries are brighter there, and as rough as the noise is.

**The grey ground in patches** (:func:`grey_in_patches`, :func:`grain_of_scan`). Under a
preset with a ``veil`` such a slab has a faint grey between its vessels as under them, more in
one place than in the next: at every A-scan

    V x level x c x h x g

with c a number of the tissue that is 0 over part of it and changes smoothly from place to
place, h how many vessels the slab holds about the place, 0 at the edge of a dark middle and
in it, and g the grain of the scan (:class:`~vivarium_eye_vessels.octa.presets.Veil` has the
three). Published deep pictures are grey in some patches of the ground between their
capillaries and black in others. What it is that is seen there is not known: capillaries that
no line of the picture resolves would look so, and so would what a removal leaves. It is laid
on where the grey about the feet is, and is in no label and in no truth of a vessel.

These rules say what a picture shows, and not why. A device that subtracts a share of
the slab above, a vessel that shades what lies under it and a removal that rejects what it
cannot tell from a tail would each look like the loss. And as a thought alone: what a scan
measures at a cell does not go above its most, so what a vessel above adds to the light
from below leaves the less room for the flow there the brighter it is; and a device takes
from a deep slab what it expects a vessel above to add, which need not be what it adds.

**What a step checks.** These functions are steps of an acquisition, which checks the
scene, the preset and the settings of a scan before it calls them, and they trust their
caller as the other steps do. What they refuse by themselves, with a ``ValueError``, is
what would give a wrong array without a word: a slab that the preset of the scene does
not have, fields that are not one for each noise zone, and shifts of a volume that are
not whole fine pixels for every A-scan or that read a map beyond the fine grid. And
two things that have no bound otherwise: a static noise that is correlated over more
pixels than a filter of the instrument may reach, which would take memory with its
width, and more than 1,000 floaters, each of which is a pass over the picture.

Lengths are um unless a name ends in ``_mm`` or ``_px``; a level of brightness is in
units of V unless it is given with a ``unit``, by which the levels of a preset are
multiplied.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import NamedTuple

import numpy as np
from scipy import ndimage
from scipy.special import ndtr, ndtri

from vivarium_eye_vessels.octa import raster, uneven
from vivarium_eye_vessels.octa.presets import _MOST_SIGMA_PX, Noise, SlabRule
from vivarium_eye_vessels.octa.randomise import Acquisition, generator
from vivarium_eye_vessels.octa.scene import (
    A_SCANS_BEYOND,
    FINE_PER_A_SCAN,
    Grid,
    Scene,
    Slab,
)
from vivarium_eye_vessels.octa.surfaces import slab_bounds

# The flow of a scan is lost where its reflectance has fallen by this many decades, and
# is whole where it has fallen by no more than that less the ramp.
_MASK_DECADES = 1.0
_MASK_RAMP = 0.5
# The static noise falls by this share of itself for every decade of reflectance (Gao
# et al. 2016), and not below this share.
_NOISE_PER_DECADE = 2.164
_LEAST_NOISE_GAIN = 0.55
# The ranges of the uniform numbers of a floater, in the order in which they are drawn:
# its centre along u and along v, its length and its width as shares of half the field,
# its angle and the depth of its shadow as a logarithm (base 10).
_FLOATER_RANGES = (
    (-0.9, 0.9),
    (-0.9, 0.9),
    (0.1, 0.6),
    (0.04, 0.2),
    (0.0, math.pi),
    (0.15, 0.7),
)
# The shadow of a floater ends where its profile has fallen by this many powers of e, to
# a part in 1e30 of its depth, some twelve widths from its axis.
_SHADOW_ENDS = 69.0
# A scan has no more floaters than this: every one is a pass over the picture, and a
# count without bound would take time without bound.
_MOST_FLOATERS = 1000
# The field of a noise zone is kept this far from 0 and from 1.
_LEAST_SHARE = 1e-9
# Where the noise grows as a slab holds less tissue of a zone, it grows no more below this,
# um.
_LEAST_TISSUE_UM = 10.0
# The directions of the short lines along which a field of noise is drawn out: half a turn in
# twelve steps.
_DIRECTIONS = np.pi * np.arange(12) / 12.0
# Below this skew a number is what it was, to a part in a million.
_LEAST_SKEW = 1e-6
# The largest of K values is the quantile of u^(1 / K): that number is kept inside these.
_LEAST_QUANTILE, _MOST_QUANTILE = 1e-300, 1.0 - 1e-16
# The calibre at which a weight of the tail that rises with the calibre is the tail
# weight of the preset, um.
_CALIBRE_OF_TAIL_WEIGHT_UM = 35.0
# A foot of a venule farther off than this many sigmas of its grey adds nothing: the part
# is below 1 in 1e21 there.
_SIGMAS_OF_A_FOOT = 10.0
# The grain of a grey ground in patches is alike over this many A-scans (a sigma).
_GRAIN_PX = 0.6
# Flow that the removal of projections took away is marked where it was above this level,
# in units of V.
_LEAST_REMOVED_FLOW = 0.2
# The surfaces in the orders in which every retina has them, from the inside: the borders
# of the layers, and the two surfaces of the Zeiss rule, which lie between the inner
# surface and the surface fitted to the pigment epithelium, the inner plexiform one above
# the outer. Where those two lie among the borders of the layers between is not the same
# in every retina.
_FROM_THE_INSIDE = (
    (
        "ILM",
        "NFL_GCL",
        "GCL_IPL",
        "IPL_INL",
        "INL_OPL",
        "OPL_ONL",
        "HFL_ONL",
        "ELM",
        "EZ",
        "RPE",
        "BM",
    ),
    ("ILM", "ZEISS_IPL", "ZEISS_OPL", "RPE", "BM"),
)


# ----------------------------------------------------------------------------
# the reflectance of a scan
# ----------------------------------------------------------------------------
def reflectance(
    shape: tuple[int, int], acquisition: Acquisition, seed: int
) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """The logarithm (base 10) of the reflectance of a scan at every A-scan, relative to
    the median scan, and the parts that it is the sum of.

    ``shape`` is the rows and columns of the picture. The parts are ``signal`` (the
    level of the whole scan), ``vignette``, ``tilt`` and ``floaters``, each an array of
    that shape and none of the last three above 0. A part whose setting is 0 is 0
    everywhere, and the scan without any of them has the reflectance 0 at every place.
    The floaters come from the generator of the seed and the stream ``floaters``, six
    uniform numbers for each in turn. More than 1,000 floaters raise ``ValueError``
    before a shadow is laid.
    """
    if acquisition.floaters > _MOST_FLOATERS:
        raise ValueError(
            f"A scan has no more than {_MOST_FLOATERS} floaters, each of which is a pass "
            "over its picture; setting 'floaters' of the acquisition is "
            f"{acquisition.floaters!r}."
        )
    rows, columns = shape
    u, v = np.meshgrid(
        (np.arange(columns) + 0.5 - columns / 2.0) / (columns / 2.0),
        (rows / 2.0 - np.arange(rows) - 0.5) / (rows / 2.0),
    )
    parts = {name: np.zeros(shape) for name in ("signal", "vignette", "tilt", "floaters")}
    parts["signal"] += acquisition.signal
    if acquisition.vignette:
        towards_corners = np.clip((u * u + v * v) / 2.0, 0.0, 1.0)
        parts["vignette"] = 0.0 - acquisition.vignette * towards_corners * towards_corners
    if acquisition.tilt:
        across = u * math.cos(acquisition.tilt_angle) + v * math.sin(acquisition.tilt_angle)
        parts["tilt"] = 0.0 - acquisition.tilt * np.clip((across + 1.0) / 2.0, 0.0, 1.0)
    if acquisition.floaters:
        rng = generator(seed, "floaters", 0, 0)
        shadow = parts["floaters"]
        for _ in range(acquisition.floaters):
            at_u, at_v, length, width, angle, depth = (
                least + (most - least) * drawn
                for (least, most), drawn in zip(_FLOATER_RANGES, rng.random(6))
            )
            along = (u - at_u) * math.cos(angle) + (v - at_v) * math.sin(angle)
            beside = (v - at_v) * math.cos(angle) - (u - at_u) * math.sin(angle)
            fallen = 0.5 * ((along / length) ** 2 + (beside / width) ** 2)
            profile = np.exp(-np.minimum(fallen, _SHADOW_ENDS))
            profile[fallen >= _SHADOW_ENDS] = 0.0
            np.minimum(shadow, 0.0 - depth * profile, out=shadow)
    total = parts["signal"] + parts["vignette"] + parts["tilt"] + parts["floaters"]
    return total, parts


def flow_factor(
    log10_reflectance: np.ndarray, signal: float, flow_coupling: float
) -> np.ndarray:
    """What the reflectance of a scan makes of the flow and of the tails, as a factor at
    every A-scan.

    The flow is whole down to half a decade below the median scan and falls from there
    to nothing at one decade below it, where a device masks its signal. On a device
    whose flow signal follows the reflectance (``flow_coupling`` 1) it is multiplied by
    the reflectance of the place over that of the scan as a whole (``signal``), to the
    power ``flow_coupling``; on a device that reads a ratio (0), by nothing. A scan
    without tilt, vignette and floaters has the factor 1 while its level lies no more
    than half a decade below the median scan.
    """
    log_r = np.asarray(log10_reflectance, dtype=np.float64)
    above_mask = np.clip((log_r + _MASK_DECADES) / _MASK_RAMP, 0.0, 1.0)
    with np.errstate(under="ignore"):
        of_place = np.power(10.0, flow_coupling * (log_r - signal))
    return above_mask * of_place


def noise_gain(log10_reflectance: np.ndarray) -> np.ndarray:
    """What the reflectance of a scan makes of its static noise, as a factor at every
    A-scan: 1 + 2.164 times the logarithm (base 10) of the reflectance, and not below
    0.55."""
    log_r = np.asarray(log10_reflectance, dtype=np.float64)
    with np.errstate(under="ignore"):
        return np.maximum(_LEAST_NOISE_GAIN, 1.0 + _NOISE_PER_DECADE * log_r)


# ----------------------------------------------------------------------------
# static noise
# ----------------------------------------------------------------------------
def _no_such_slab(scene: Scene, name: object) -> str:
    """What is said of a slab that the preset of a scene does not have."""
    preset = scene.preset
    return (
        f"The preset {preset.name!r} has no slab {name!r}. Its slabs: {list(preset.slabs)}."
    )


def _slab(scene: Scene, name: str) -> Slab:
    """The slab ``name`` of a scene, or a ``ValueError`` that names it."""
    if not isinstance(name, str) or name not in scene.slabs:
        raise ValueError(_no_such_slab(scene, name))
    return scene.slabs[name]


def _correlated(normals: np.ndarray, sigma_px: float | tuple[float, float]) -> np.ndarray:
    """Standard normal numbers over the A-scans of a picture under a Gaussian of the
    sigma ``sigma_px`` (one number, or one across and one along the rows), wrapped at the
    edges and divided by their standard deviation: numbers of unit variance again, that
    are correlated over that length."""
    with np.errstate(under="ignore"):
        field = ndimage.gaussian_filter(normals, sigma_px, mode="wrap")
    spread = float(field.std())
    if spread > 0:
        field /= spread
    return field


def _in_strokes(field: np.ndarray, strokes_px: tuple[float, float]) -> np.ndarray:
    """A field of normal numbers over the A-scans of a picture drawn out into short strokes:
    at every A-scan the largest, over twelve directions, of its means under a Gaussian of
    the first sigma of ``strokes_px`` along the direction and of the second across it,
    wrapped at the edges, less their mean and over their spread."""
    along, across = strokes_px
    down, right = np.meshgrid(
        np.fft.fftfreq(field.shape[0]), np.fft.rfftfreq(field.shape[1]), indexing="ij"
    )
    waves = np.fft.rfft2(field)
    largest = np.full(field.shape, -np.inf)
    for direction in _DIRECTIONS:
        with_it = np.cos(direction) * right + np.sin(direction) * down
        beside_it = np.cos(direction) * down - np.sin(direction) * right
        with np.errstate(under="ignore"):
            left = np.exp(
                -2.0 * np.pi**2 * ((along * with_it) ** 2 + (across * beside_it) ** 2)
            )
            np.maximum(largest, np.fft.irfft2(waves * left, s=field.shape), out=largest)
    largest -= largest.mean()
    spread = float(largest.std())
    return largest / spread if spread > 0 else largest


def zone_fields(scene: Scene, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """The random fields of the two noise zones of a scan of a scene: for the inner and
    for the outer zone, at every A-scan, a number between 0 and 1 that is uniform over
    the scans.

    The field of zone Z is made of the standard normal numbers of the generator of the
    seed, the stream ``noise`` and the key (0, Z): filtered with a Gaussian of
    ``corr_fast_px`` of the zone along the rows of the picture and of ``corr_slow_px``
    along its columns, wrapped at the edges, divided by its standard deviation, and
    taken through the distribution function of the normal law. In a zone with ``clusters`` of
    a share c and with ``rows`` of a share d what is taken through it is the root of 1 - c - d
    times these numbers, the root of c times others, those of the key (1, Z) under a Gaussian
    of the reach of the clusters, brought to the same standard deviation, and the root of d
    times those of the key (2, Z), of which every row has one. In a zone with ``strokes_px``
    the numbers so made are drawn out into short strokes before they are taken through it.
    Every slab of the scan shares the two fields. A correlation over more than 256 pixels
    raises ``ValueError`` before an array is made.
    """
    grid = scene.grid
    shape = (grid.a_scans, grid.a_scans)
    for number, zone in enumerate(scene.preset.noise):
        for name, sigma_px in (
            ("corr_fast_px", zone.corr_fast_px),
            ("corr_slow_px", zone.corr_slow_px),
            ("the reach of clusters", zone.clusters[1] / grid.pitch_um),
            ("strokes_px", max(zone.strokes_px)),
        ):
            if sigma_px > _MOST_SIGMA_PX:
                raise ValueError(
                    "The static noise of a zone is correlated over no more than "
                    f"{_MOST_SIGMA_PX:g} pixels ({name}); zone {number} of the preset "
                    f"{scene.preset.name!r} has {sigma_px!r}."
                )
    fields = []
    for number, zone in enumerate(scene.preset.noise):
        normals = generator(seed, "noise", 0, number).standard_normal(shape)
        field = _correlated(normals, (zone.corr_slow_px, zone.corr_fast_px))
        share, sigma_um = zone.clusters
        if share + zone.rows > 0:
            # two shares that make 1 together can leave a last digit below 0
            field = np.sqrt(max(1.0 - share - zone.rows, 0.0)) * field
        if share > 0:
            normals = generator(seed, "noise", 1, number).standard_normal(shape)
            field += np.sqrt(share) * _correlated(normals, sigma_um / grid.pitch_um)
        if zone.rows > 0:
            of_rows = generator(seed, "noise", 2, number).standard_normal((shape[0], 1))
            field += np.sqrt(zone.rows) * of_rows
        if max(zone.strokes_px) > 0:
            field = _in_strokes(field, zone.strokes_px)
        fields.append(np.clip(ndtr(field), _LEAST_SHARE, 1.0 - _LEAST_SHARE))
    return fields[0], fields[1]


def _inner_surface(scene: Scene) -> np.ndarray:
    """The depth of the inner surface at every A-scan of the field of a scene, um."""

    def at_a_scans() -> np.ndarray:
        x, y = np.meshgrid(scene.grid.x_mm(), scene.grid.y_mm())
        return scene.surfaces.boundary("ILM", x, y)

    return scene.kept("inner surface at the A-scans", at_a_scans)


def _tissue_between(
    top_um: np.ndarray, bottom_um: np.ndarray, inner_um: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The bounds of a zone or of a slab as far as they hold tissue: neither lies above
    the inner surface."""
    return np.maximum(top_um, inner_um), np.maximum(bottom_um, inner_um)


def _not_below(bound: tuple[str, float], other: tuple[str, float]) -> bool | None:
    """Whether a bound of a rule, a surface and an offset, lies at another or above it by
    the rules alone: two bounds at one surface by their offsets, and two at different
    surfaces where the first surface is the inner one in every retina, whatever their
    offsets. None for two surfaces of which no rule says which is the inner one: a border
    of the layers and a surface of the Zeiss rule."""
    (surface, offset), (other_surface, other_offset) = bound, other
    if surface == other_surface:
        return offset <= other_offset
    for order in _FROM_THE_INSIDE:
        if surface in order and other_surface in order:
            return order.index(surface) < order.index(other_surface)
    return None


def _holds_the_rule(
    slab: SlabRule,
    zone: Noise,
    begins_above: np.ndarray | bool = False,
    ends_below: np.ndarray | bool = False,
) -> np.ndarray | bool:
    """Whether the rule of a slab holds the rule of a noise zone: the slab begins at the
    upper bound of the zone or further in, and ends at its lower bound or further out.

    Where the rules do not say it of two bounds (:func:`_not_below`), their depths do:
    ``begins_above`` says whether the slab begins above the upper bound of the zone at a
    place, and ``ends_below`` whether it ends below the lower one."""
    upper, lower = _not_below(slab.top, zone.top), _not_below(zone.bottom, slab.bottom)
    return (begins_above if upper is None else upper) & (
        ends_below if lower is None else lower
    )


def _quantile(family: str, share: np.ndarray) -> np.ndarray:
    """The quantile of one value of a noise family at shares of 0 to 1: of a number with
    the median 0 whose tails fall as those of the Laplace law, or of the normal law."""
    if family == "laplace":
        return np.where(share >= 0.5, -np.log(2.0 * (1.0 - share)), np.log(2.0 * share))
    if family == "normal":
        return ndtri(share)
    raise ValueError(
        f"The family of a static noise is 'laplace' or 'normal'; got {family!r}."
    )


def _skewed(normal: np.ndarray, skew: float) -> np.ndarray:
    """Numbers of the normal law made to lean to large values: the exponential of ``skew``
    times each, less the mean of such numbers and over their spread. It grows with the
    number, so that the largest of several stays the largest."""
    if skew < _LEAST_SKEW:
        return normal
    half = 0.5 * skew**2
    with np.errstate(under="ignore"):
        above = np.expm1(skew * normal) - np.expm1(half)
        return above / (np.exp(half) * np.sqrt(np.expm1(2.0 * half)))


def static_noise(
    scene: Scene,
    fields: Sequence[np.ndarray | float],
    slab: str,
    unit: float,
    gain: np.ndarray | float,
    background: float,
) -> np.ndarray:
    """The static noise of a slab of a scene at every A-scan.

    ``fields`` are the fields of the inner and of the outer zone (:func:`zone_fields`),
    ``unit`` the unit V of the scan, in which the levels of a preset are given, ``gain``
    what the reflectance of the scan makes of the noise (:func:`noise_gain`) and
    ``background`` the background setting of the scan. From each zone the slab takes
    the largest of psi K values of the family of the zone, at the place u of its field:
    K is ``cells_min`` of the zone and ``cells_per_um`` more for every um of its
    thickness, and psi the share of that thickness which lies in the slab. Where the
    zone has no thickness, psi is 1 for a slab whose rule holds the rule of the zone
    (it begins at the upper bound of the zone or further in and ends at its lower bound
    or further out, by the surfaces and, at one surface, by the offsets; by the depths of
    the bounds there where no rule says which of two surfaces is the inner one) and 0 for
    every other slab: in a foveal pit the deep slab of an AngioVue has nothing of the
    inner zone. A value is ``offset`` + ``scale`` x the quantile, with the scale grown
    by ``scale_per_um`` for every um of the zone that the slab holds, times (100 um over
    that thickness, held at 10 um and more)^``thin_power``, times unit, gain
    and background, and not below 0. The slab has the largest value of its zones, and 0
    where it holds nothing of either.

    A field may be one number in the place of an array: with 0.975 for both zones and
    the unit 1 the result is the level, in units of V, below which the noise of each
    zone of the slab stays in 97.5 % of all scans, and so that of a slab with both
    zones in 95 % or more. A slab that the preset does not have raises ``ValueError``,
    and so do fields that are not one for each zone.
    """
    of_slab = _slab(scene, slab)
    zones, rules = scene.zones, scene.preset.noise
    slab_rule = scene.preset.slabs[slab]
    if len(fields) != len(zones):
        raise ValueError(
            f"The static noise of a scene has a field for each of its {len(zones)} "
            "zones, the inner one first: arrays over the A-scans, or numbers."
        )
    inner_um = _inner_surface(scene)
    slab_top, slab_bottom = _tissue_between(of_slab.top_um, of_slab.bottom_um, inner_um)
    level = np.zeros(slab_top.shape)
    for field, zone, rule in zip(fields, zones, rules):
        top, bottom = _tissue_between(zone.top_um, zone.bottom_um, inner_um)
        thickness = bottom - top
        held = np.clip(np.minimum(slab_bottom, bottom) - np.maximum(slab_top, top), 0.0, None)
        # a zone without thickness lies on the bound of two slabs, and is in the one whose
        # rule holds its rule
        whole = (slab_top <= top) & (bottom <= slab_bottom)
        whole &= (thickness > 0) | _holds_the_rule(
            slab_rule, rule, slab_top < top, bottom < slab_bottom
        )
        share = np.where(whole, 1.0, 0.0)
        np.divide(held, thickness, out=share, where=(thickness > 0) & (share == 0))
        cells = share * (rule.cells_min + rule.cells_per_um * thickness)
        drawn = cells > 0
        if not drawn.any():
            continue
        of_one = np.broadcast_to(np.asarray(field, dtype=np.float64), level.shape)[drawn]
        # the largest of next to no value lies deep in the lower tail of its family, at
        # a share that is too small for a number
        with np.errstate(under="ignore", over="ignore"):
            of_largest = of_one ** (1.0 / cells[drawn])
        quantile = _quantile(
            rule.family, np.clip(of_largest, _LEAST_QUANTILE, _MOST_QUANTILE)
        )
        if rule.skew > 0:
            quantile = _skewed(quantile, rule.skew)
        scale = rule.scale * (1.0 + rule.scale_per_um * held[drawn])
        of_zone = np.zeros(level.shape)
        of_zone[drawn] = rule.offset + scale * quantile
        if rule.thin_power > 0:
            thickness_of_100 = np.maximum(held[drawn], _LEAST_TISSUE_UM) / 100.0
            of_zone[drawn] *= thickness_of_100**-rule.thin_power
        np.maximum(level, of_zone * unit * gain * background, out=level)
    # the larger of 0 and a noise of -0 is one or the other, and here it is 0
    return level + 0.0


# ----------------------------------------------------------------------------
# tails
# ----------------------------------------------------------------------------
def _calibre_above(scene: Scene, slab: str) -> np.ndarray:
    """On the fine grid of a scene, the lumen diameter (um) of the widest piece with
    lumen above the top of a slab whose lumen holds the centre of the fine pixel; 0
    where there is none.

    A piece has lumen above the slab when the upper end of its lumen, the lesser depth
    of its two ends less the radius that is drawn, lies above the top of the slab at
    the A-scan that holds its middle. Its diameter is twice the radius that is drawn. A
    slab from the inner surface takes the cells above its top as well: no lumen lies above
    it, not even that of a vessel that bulges out of the retina.
    """
    grid, pieces = scene.grid, scene.pieces
    x, y = np.meshgrid(grid.x_mm(A_SCANS_BEYOND), grid.y_mm(A_SCANS_BEYOND))
    top_um, _ = slab_bounds(scene.surfaces, scene.preset.slabs[slab], x, y)
    middle = (pieces.start + pieces.end) / 2.0
    last = top_um.shape[0] - 1
    column = np.clip(np.floor(middle[:, 0] / FINE_PER_A_SCAN), 0, last).astype(np.intp)
    row = np.clip(np.floor(middle[:, 1] / FINE_PER_A_SCAN), 0, last).astype(np.intp)
    upper_end = pieces.depth_um.min(axis=1) - pieces.drawn_um
    above = (pieces.drawn_um > raster.THINNEST_UM) & (upper_end < top_um[row, column])
    if scene.preset.slabs[slab].top[0] == "ILM":
        above[:] = False
    diameter_um = 2.0 * pieces.drawn_um[above]
    holder = raster.strokes(
        pieces.start[above],
        pieces.end[above],
        diameter_um / grid.fine_um,
        grid.shape,
        rank=diameter_um,
    )
    return raster.values_of(holder, diameter_um.astype(np.float32))


def _widest_at_a_scans(
    grid: Grid, fine_map: np.ndarray, shifts: np.ndarray | None
) -> np.ndarray:
    """The largest value of a map of the fine grid over the four fine pixels that meet
    at the centre of each A-scan, read at the place to which the A-scan is displaced."""
    f, margin, scans = FINE_PER_A_SCAN, grid.margin_px, grid.a_scans
    before_centre = margin + f * np.arange(scans) + f // 2 - 1
    rows = np.broadcast_to(before_centre[:, None], (scans, scans))
    columns = np.broadcast_to(before_centre[None, :], (scans, scans))
    if shifts is not None:
        moved = np.asarray(shifts)
        if moved.shape != (scans, scans, 2) or moved.dtype.kind not in "iu":
            raise ValueError(
                "The shifts of a volume are whole fine pixels along x and along y for "
                f"every A-scan, of the shape {(scans, scans, 2)}; got an array of the "
                f"type {moved.dtype} and the shape {moved.shape}."
            )
        columns = columns + moved[..., 0]
        rows = rows - moved[..., 1]
        beyond = min(int(rows.min()), int(columns.min())) < 0
        if beyond or max(int(rows.max()), int(columns.max())) + 1 >= grid.side_px:
            raise ValueError(
                "A shift of a volume reads a map beyond the fine grid of the scene, "
                f"which reaches {margin} fine pixels beyond the field on every side."
            )
    widest = fine_map[rows, columns]
    for down, right in ((1, 0), (0, 1), (1, 1)):
        widest = np.maximum(widest, fine_map[rows + down, columns + right])
    return widest


def tail_weights(
    scene: Scene, slab: str, shifts: np.ndarray | None = None
) -> np.ndarray | float:
    """The weight of the tail that the vessels above a slab leave in it: the brightness
    of the copy of a vessel as a share of the vessel's own.

    It is ``tail_weight`` of the preset, one number for every vessel, where
    ``tail_by_calibre_um`` is 0. Above 0 it is an array over the A-scans: ``tail_weight``
    x (1 - exp(-d / ``tail_by_calibre_um``)) / (1 - exp(-35 / ``tail_by_calibre_um``)),
    with d the lumen diameter, um, of the widest vessel that has lumen above the top of
    the slab under the A-scan (the largest over the four fine pixels that meet at its
    centre) and 0 where there is none. The weight is ``tail_weight`` at 35 um and is
    not held there: under a wider vessel it is more. The scene keeps the map of the
    calibres for each slab.

    ``shifts`` gives, for a volume whose B-scans are displaced, the place at which
    every A-scan reads: whole fine pixels along x and along y, of the shape (rows,
    columns, 2); an A-scan then reads the map at the fine column c + sx and the fine
    row r - sy of its own place (r, c). ``ValueError`` is raised for a slab that the
    preset does not have and for a shift that reads beyond the fine grid.
    """
    _slab(scene, slab)
    preset = scene.preset
    rise_um = preset.tail_by_calibre_um
    if rise_um == 0:
        return preset.tail_weight
    calibre = scene.kept(("calibre above", slab), lambda: _calibre_above(scene, slab))
    widest_um = _widest_at_a_scans(scene.grid, calibre, shifts).astype(np.float64)
    # with a rise over next to no length every vessel has the same weight
    with np.errstate(over="ignore", under="ignore"):
        of_calibre = np.expm1(-widest_um / rise_um) / math.expm1(
            -_CALIBRE_OF_TAIL_WEIGHT_UM / rise_um
        )
    return preset.tail_weight * of_calibre


# ----------------------------------------------------------------------------
# composition and removal
# ----------------------------------------------------------------------------
class Composition(NamedTuple):
    """A slab of a scan as it is composed of its flow, its tail and its noise, at every
    A-scan and in the unit of the three: ``linear``, the slab as the device shows it,
    and ``raw``, the slab before the removal of projections, which has the values of
    ``linear`` where nothing is removed. Three masks say where a tail acted:
    ``replica`` where the tail stands above flow and noise before the removal,
    ``replica_left`` where what is left of it still does afterwards, and
    ``removed_flow`` where the removal took flow of the slab itself away, all of it: flow
    that only lost a share and is still shown is not marked. The five arrays are each
    their own."""

    linear: np.ndarray
    raw: np.ndarray
    replica: np.ndarray
    replica_left: np.ndarray
    removed_flow: np.ndarray


def above_about(above: np.ndarray, reach_um: float, pitch_um: float) -> np.ndarray:
    """What a scan shows of the vessels above a slab, as the removal of projections goes by
    it: ``above`` itself with a ``reach_um`` of 0, and else its mean about every A-scan under
    a Gaussian of that sigma, which repeats the value at the edge.

    ``above`` is that of :func:`lost_to_removal`, ``reach_um`` the ``removal_reach_um`` of the
    preset and ``pitch_um`` the distance between two places of the map. A sigma over more than
    256 of them raises ``ValueError``.
    """
    if reach_um == 0:
        return above
    sigma_px = reach_um / pitch_um
    if not sigma_px <= _MOST_SIGMA_PX:
        raise ValueError(
            f"The reach by which the removal goes (removal_reach_um) is {sigma_px:.4g} "
            f"pixels; the instrument filters over {_MOST_SIGMA_PX:g} at the most."
        )
    with np.errstate(under="ignore"):
        return ndimage.gaussian_filter(
            np.asarray(above, dtype=np.float64), sigma_px, mode="nearest"
        )


def lost_to_removal(
    above: np.ndarray, loss: float, unit: float, power: float = 1.0
) -> np.ndarray:
    """The share of its own flow that a slab loses at every A-scan where the device removes
    projections from it: ``loss`` x min(``above`` / ``unit``, 1)^``power``.

    ``above`` is what a scan shows of the vessels above the slab at every A-scan, merged
    and smoothed as a flow is (or its mean about the place, :func:`above_about`), ``loss`` the
    ``removal_loss`` of the preset, 0 to 1, ``unit`` the unit V of the scan and ``power`` the
    ``removal_power``. The share is 0 where no vessel lies above, and never more than
    ``loss``, which it is from the plateau of a wide vessel on.
    """
    with np.errstate(under="ignore"):
        under = np.minimum(above / unit, 1.0)
        return loss * (under if power == 1.0 else under**power)


def back_from_removal(
    flow: np.ndarray,
    lost: np.ndarray,
    even: tuple[float, float],
    gain: float,
    pitch_um: float,
) -> np.ndarray:
    """The soft grey that comes back, at every A-scan, of the flow that a slab loses to the
    removal of projections, in the unit of the flow: the share of ``even`` x ``gain`` x
    ``lost`` x the mean of ``flow`` under a Gaussian of the sigma of ``even``.

    ``flow`` is the flow of the slab, merged and smoothed, before it loses anything, ``lost``
    the share that it loses (:func:`lost_to_removal`), ``even`` the ``removal_even`` of the
    preset, a share and a sigma in um, ``gain`` that of the slab and ``pitch_um`` the distance
    between two A-scans. Whoever composes a picture adds it to the slab that :func:`composed`
    gives, and to nothing else. A sigma over more than 256 A-scans raises ``ValueError``.
    """
    share, sigma_um = even
    if share == 0:
        return np.zeros(np.shape(flow))
    about = _own_flow_about(flow, sigma_um, pitch_um, "removal_even")
    with np.errstate(under="ignore"):
        return share * gain * lost * about


def grey_of_removal(above: np.ndarray, grey: float, unit: float) -> np.ndarray:
    """The grey that the removal of projections leaves in a slab at every A-scan, in units
    of V: ``grey`` x ``above`` / ``unit``.

    ``above`` and ``unit`` are those of :func:`lost_to_removal`, but that ``above`` has
    been multiplied, before it was merged, by the weight of the tail over
    ``tail_weight`` where a preset lets its tails go by the calibre; and ``grey`` is the
    ``removal_grey`` of the preset, 0 to 1. Whoever composes a picture adds the grey,
    times the unit, to the slab that :func:`composed` gives, and to nothing else: the
    slab before the removal has none.
    """
    with np.errstate(under="ignore"):
        return grey * (above / unit)


def haze_of_removal(
    above: np.ndarray, haze: tuple[float, float], unit: float, pitch_um: float
) -> np.ndarray:
    """The soft grey that a slab has at every A-scan about the places at which the scan shows
    vessels above it, in units of V: the level of ``haze`` x the mean of min(``above`` /
    ``unit``, 1) under a Gaussian of the sigma of ``haze``, which repeats the value at the edge.

    ``above`` and ``unit`` are those of :func:`lost_to_removal`, ``haze`` the ``removal_haze``
    of the preset, a level in V and a sigma in um, and ``pitch_um`` is the distance between two
    A-scans. Whoever composes a picture lays it on, times the display gain of the scan, when
    the display, which has the picture in units of V, has taken its backgrounds, and gives it to
    nothing else: the slab before the removal has none. A sigma over more than 256 A-scans
    raises ``ValueError``.
    """
    level, sigma_um = haze
    if level == 0:
        return np.zeros(np.shape(above))
    sigma_px = sigma_um / pitch_um
    if not sigma_px <= _MOST_SIGMA_PX:
        raise ValueError(
            f"The reach of the haze that the removal leaves (removal_haze) is {sigma_px:.4g} "
            f"A-scans; the instrument filters over {_MOST_SIGMA_PX:g} at the most."
        )
    with np.errstate(under="ignore"):
        shown = np.minimum(np.asarray(above, dtype=np.float64) / unit, 1.0)
        return level * ndimage.gaussian_filter(shown, sigma_px, mode="nearest")


def share_of_own_flow(
    flow: np.ndarray,
    near: tuple[float, float],
    unit: float,
    pitch_um: float,
    field: str = "removal_near",
) -> np.ndarray:
    """The share of the grey of :func:`grey_of_removal`, and of the haze of
    :func:`haze_of_removal`, that a slab has at every A-scan by what it shows of its own flow
    about the place, 0 to 1; and the share of what the removal does to its noise, with the
    numbers of ``removal_noise_near``.

    ``flow`` is the flow of the slab, merged and smoothed, ``near`` the ``removal_near`` of
    the preset, a level in V and a sigma in um, ``unit`` the unit V of the scan and
    ``pitch_um`` the distance between two A-scans. The share is that of the mean of the flow
    under a Gaussian of that sigma, which repeats the value at the edge, over the level, and
    1 where the mean is above it. A level of 0 gives 1 everywhere. A sigma over more than 256
    A-scans raises ``ValueError``, by the name of the ``field`` of the preset that it is from.
    """
    level, sigma_um = near
    if level == 0:
        return np.ones(np.shape(flow))
    about = _own_flow_about(flow, sigma_um, pitch_um, field)
    # over a level next to nothing every flow is above it, and none is no more than none
    with np.errstate(under="ignore", over="ignore", divide="ignore", invalid="ignore"):
        return np.where(about > 0, np.minimum(about / (level * unit), 1.0), 0.0)


def _own_flow_about(
    flow: np.ndarray, sigma_um: float, pitch_um: float, name: str
) -> np.ndarray:
    """The mean of the flow of a slab about every A-scan, under a Gaussian of a sigma in um
    that repeats the value at the edge. ``name`` is the field of the preset that asks: a
    sigma over more than 256 A-scans raises ``ValueError``."""
    sigma_px = sigma_um / pitch_um
    if not sigma_px <= _MOST_SIGMA_PX:
        raise ValueError(
            f"The reach over which a slab is asked for its own flow ({name}) is "
            f"{sigma_px:.4g} A-scans; the instrument filters over {_MOST_SIGMA_PX:g} at the "
            "most."
        )
    with np.errstate(under="ignore"):
        return ndimage.gaussian_filter(
            np.asarray(flow, dtype=np.float64), sigma_px, mode="nearest"
        )


def rise_beside_flow(
    flow: np.ndarray, beside: tuple[float, float], unit: float, pitch_um: float
) -> np.ndarray:
    """By what the static noise that the removal leaves in a slab is multiplied at every
    A-scan, for what the slab shows of its own flow about the place: 1 or more.

    ``flow`` is the flow of the slab, merged and smoothed, ``beside`` the
    ``noise_beside_flow`` of the preset, a number per V and a sigma in um, ``unit`` the unit V
    of the scan and ``pitch_um`` the distance between two A-scans. The factor is 1 + the
    number x the mean of the flow under a Gaussian of that sigma, which repeats the value at
    the edge, over the unit. A number of 0 gives 1 everywhere. A sigma over more than 256
    A-scans raises ``ValueError``.
    """
    per_unit, sigma_um = beside
    if per_unit == 0:
        return np.ones(np.shape(flow))
    about = _own_flow_about(flow, sigma_um, pitch_um, "noise_beside_flow")
    with np.errstate(under="ignore"):
        return 1.0 + per_unit * about / unit


def noise_after_removal(
    noise: np.ndarray,
    above: np.ndarray,
    taken: tuple[float, float],
    unit: float,
    near: np.ndarray | None = None,
) -> np.ndarray:
    """The static noise of a slab from which the device removes projections, at every A-scan,
    once they are removed: ``noise`` x (1 + share x a) - ``unit`` x level x a, and not below
    0, with a = min(``above`` / ``unit``, 1).

    ``above`` and ``unit`` are those of :func:`lost_to_removal`, ``taken`` the
    ``removal_noise`` of the preset, the level in V and the share, and ``near`` the share of
    it that is done at every A-scan by the slab's own flow (:func:`share_of_own_flow` with the
    ``removal_noise_near``), by which a is multiplied; None is all of it. With 0 for both
    numbers of ``taken`` it is the noise as it is.
    """
    level, share = taken
    with np.errstate(under="ignore"):
        under = np.minimum(above / unit, 1.0)
        if near is not None:
            under = under * near
        return np.maximum(noise * (1.0 + share * under) - unit * level * under, 0.0)


def grey_at_feet(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray:
    """The soft grey of a slab about the feet of the venules that rise from it, at every
    A-scan, in units of V: the level of ``foot_grey`` of the preset times the sum, over the
    feet of the slab, of a Gaussian of the distance from the foot, with the second number of
    ``foot_grey`` for its sigma (um).

    A foot beside the field counts as one in it does. ``shifts`` gives, for a volume whose
    B-scans are displaced, the place at which every A-scan reads, as for
    :func:`tail_weights`. Whoever composes a picture adds the grey, times the display gain of
    the scan, to a slab without its projections once the display, which has the picture in
    units of V, has taken its backgrounds, and gives it to nothing else: the slab before the
    removal has none. ``ValueError`` is raised for a slab that the preset does not have.
    """
    level, sigma_um = scene.preset.foot_grey
    grid, feet = scene.grid, _slab(scene, slab).feet
    grey = np.zeros((grid.a_scans, grid.a_scans))
    if level == 0:
        return grey
    centres = grid.margin_px + FINE_PER_A_SCAN * (np.arange(grid.a_scans) + 0.5)
    column, row = np.meshgrid(centres, centres)
    if shifts is not None:
        column, row = column + shifts[..., 0], row - shifts[..., 1]
    # in sigmas, so that no sigma is too small or too great for the squares; and nothing
    # from so far off that a product with it could be too small for a number
    per_sigma = grid.fine_um / sigma_um
    with np.errstate(under="ignore", over="ignore"):
        for foot_column, foot_row in feet:
            across, along = (column - foot_column) * per_sigma, (row - foot_row) * per_sigma
            apart = across**2 + along**2
            grey += np.where(apart < _SIGMAS_OF_A_FOOT**2, np.exp(-0.5 * apart), 0.0)
    return level * grey


def grey_in_patches(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray:
    """The faint grey ground of a slab under the ``veil`` of the preset, at every A-scan, in
    units of V and without the grain of a scan (:func:`grain_of_scan`): the level x c x h of
    :class:`~vivarium_eye_vessels.octa.presets.Veil`, and 0 for a preset without one.

    ``shifts`` gives, for a volume whose B-scans are displaced, the place at which every A-scan
    reads, as for :func:`tail_weights`. Whoever composes a picture lays the grey on where that
    of :func:`grey_at_feet` is laid on, and gives it to nothing else. ``ValueError`` is raised
    for a slab that the preset does not have and for a reach over more than 256 A-scans.
    """
    grid, held, veil = scene.grid, _slab(scene, slab), scene.preset.veil
    if veil is None:
        return np.zeros((grid.a_scans, grid.a_scans))

    def own_vessels() -> np.ndarray:
        lumen = grid.blocks(held.lumen) / raster.COVER_FULL
        about = _own_flow_about(lumen, veil.reach_um, grid.pitch_um, "veil.reach_um")
        return np.clip(2.0 * about / veil.lumen - 1.0, 0.0, 1.0)

    share = scene.kept(
        ("the share of a veil by the vessels about a place", slab), own_vessels
    )
    x_mm, y_mm = np.meshgrid(grid.x_mm(), grid.y_mm())
    if shifts is not None:
        x_mm = x_mm + shifts[..., 0] * grid.fine_um / 1000.0
        y_mm = y_mm + shifts[..., 1] * grid.fine_um / 1000.0
        row, column = np.indices(share.shape, dtype=np.float64)
        places = [
            row - shifts[..., 1] / FINE_PER_A_SCAN,
            column + shifts[..., 0] / FINE_PER_A_SCAN,
        ]
        share = ndimage.map_coordinates(share, places, order=1, mode="nearest")
    patch = uneven.smooth_number(scene.meta["seed"], "veil", x_mm, y_mm, veil.patches_um)
    with np.errstate(under="ignore"):
        patch = np.maximum(patch - veil.begins, 0.0) / (1.0 - veil.begins)
        return veil.level * patch * share


def grain_of_scan(scene: Scene, seed: int) -> np.ndarray:
    """The grain with which the scan of a seed shows a grey ground in patches, at every
    A-scan, 0 or more: max(1 + the ``grain`` of the ``veil`` x n, 0), with n the standard
    normal numbers of the generator of the seed and the stream ``grain`` under a Gaussian of
    0.6 A-scans, wrapped at the edges, of unit variance again. All volumes of the scan have
    the one grain. The preset of the scene has a ``veil``."""
    shape = (scene.grid.a_scans, scene.grid.a_scans)
    normals = generator(seed, "grain").standard_normal(shape)
    return np.maximum(1.0 + scene.preset.veil.grain * _correlated(normals, _GRAIN_PX), 0.0)


def composed(
    flow: np.ndarray,
    tail: np.ndarray | None,
    noise: np.ndarray,
    rule: SlabRule,
    residue: float,
    unit: float,
    lost: np.ndarray | None = None,
    noise_left: np.ndarray | None = None,
) -> Composition:
    """The picture of a slab before its display, composed of its ``flow``, the ``tail``
    of the vessels above it and its static ``noise``.

    ``rule`` is the rule of the slab, of which the gain and the removal are read,
    ``residue`` the share of a tail that the removal leaves and ``unit`` the unit V of
    the scan. ``tail`` is None for a slab without one: a slab from the inner surface,
    above which there is no vessel, and every slab of a scan whose tails are off.
    ``lost`` is the share of its own flow that the slab loses to the removal at every A-scan
    (:func:`lost_to_removal`), None for a preset without such a loss, and ``noise_left`` what
    the removal leaves of its noise (:func:`noise_after_removal`, :func:`rise_beside_flow`),
    None for a preset whose removal leaves the noise as it is. There are three cases:

    - without a tail the slab is the larger of gain x flow and noise;
    - with a tail, where the device removes nothing, the largest of gain x flow, tail
      and noise;
    - where it removes projections, the flow first loses its share, and is 1 - lost of
      itself. What is left of it is kept where it is above residue x tail and is nothing
      elsewhere, and the slab is the largest of gain x kept, residue x tail and the noise
      that is left. Before the removal it was the slab of the case above, which has lost
      nothing.

    ``lost`` and ``noise_left`` are read in the third case alone: nothing is lost where
    nothing is removed.
    The grey that a removal can leave (:func:`grey_of_removal`) is not in the slab that is
    returned here: it is added to it.

    ``replica`` is where the tail is above 0 and above gain x flow and noise, before the
    removal and so before any loss. ``replica_left`` is where residue x tail is above
    gain x kept and the noise that is left; in a slab without removal all of a replica is
    left.
    ``removed_flow`` is where nothing of the flow was kept though before the removal
    gain x flow was above the noise and the flow above 0.2 V. Flow that lost a share and
    is kept is in no mask: ``lost`` says where that is, and how much.
    """
    in_situ = rule.gain * flow
    nowhere = np.zeros(np.shape(flow), dtype=bool)
    if tail is None:
        shown = np.maximum(in_situ, noise)
        return Composition(shown, shown.copy(), nowhere, nowhere.copy(), nowhere.copy())
    before = np.maximum(np.maximum(in_situ, tail), noise)
    replica = (tail > np.maximum(in_situ, noise)) & (tail > 0)
    if not rule.removal:
        return Composition(before.copy(), before, replica, replica.copy(), nowhere)
    left = residue * tail
    own_flow = flow if lost is None else (1.0 - lost) * flow
    stands_out = own_flow > left
    of_kept = np.where(stands_out, rule.gain * own_flow, 0.0)
    after = noise if noise_left is None else noise_left
    shown = np.maximum(np.maximum(of_kept, left), after)
    replica_left = (left > np.maximum(of_kept, after)) & (tail > 0)
    removed_flow = (in_situ > noise) & ~stands_out & (flow > _LEAST_REMOVED_FLOW * unit)
    return Composition(shown, before, replica, replica_left, removed_flow)
