"""A scene of the OCTA instrument: one field of one eye as one device finds it, before it
scans.

A picture of a device depends on the eye, on the device, and on what happens during one
scan. A scene is the part that does not depend on the scan. It is built once, from the
vessels of a field with their depths (a network in the exchange format of
:mod:`~vivarium_eye_vessels.retina.interchange`), the surfaces between the layers of that
retina, a preset and the centre of the field, and it is not changed afterwards: every
scan of the eye with that device is an acquisition of the same scene.

    check_network(nodes, segments, meta)        # raises for what the instrument cannot read
    scene = build_scene(nodes, segments, meta, surfaces, PRESETS["angiovue_3mm"])
    scene.grid.pitch_um, scene.grid.shape       # 9.87 um between A-scans; 1280 x 1280 fine pixels
    scene.cell(6).cover                         # lumen over every fine pixel, 30 to 35 um deep
    scene.slabs["deep"].top_um                  # where the deep slab begins, at every A-scan
    scene.pieces.weight                         # how much of its full signal each piece gives
    scene.counts, scene.notes

A scene is the first three steps of the chain of the instrument, and each is a function
of its own that another can take the place of: the grids and the depth axis
(:class:`Grid`), the occupancy and the looks of the cells
(:func:`~vivarium_eye_vessels.octa.raster.occupancy`, by the rule of the looks that the
preset holds), and the flow weight of a piece (:func:`flow_weight` and, under a preset with an
``uneven``, :func:`~vivarium_eye_vessels.octa.uneven.shares`).

**The grids** (:class:`Grid`). The pattern of a preset is square: ``a_scans`` A-scans in
each of as many B-scans over a field of ``field_mm``, the pitch p = 1000 ``field_mm`` /
``a_scans`` um apart. Column j of a picture has x = cx - field / 2 + (j + 0.5) p and row
i has y = cy + field / 2 - (i + 0.5) p, with (cx, cy) the centre of the field: row 0 is
the superior edge and column 0 has the smallest x. Vessels are drawn on a fine grid of
four fine pixels to an A-scan in each axis (``FINE_PER_A_SCAN``) that reaches eight
A-scans beyond the field on every side (``A_SCANS_BEYOND``), so the field begins at fine
pixel 32 in both axes. The centre of the A-scan (i, j) lies on the corner that the fine
rows 32 + 4 i + 1 and 32 + 4 i + 2 share with the fine columns 32 + 4 j + 1 and
32 + 4 j + 2. A picture reads a map of the fine grid at an A-scan as the mean of those
four fine pixels (``Grid.at_a_scans``); a label that is a share of a pixel is the mean
of all sixteen fine pixels of the A-scan (``Grid.blocks``). Both are centred on the
A-scan.

**The depth axis.** The depth is cut into cells of 5 um (``raster.DZ_UM``): cell k holds
the depths from 5 k to 5 k + 5 um below the inner limiting membrane (ILM) of the layer
model, its centre lies at 5 k + 2.5 um, and k may be negative. A scene holds the cells
from ``grid.k_top`` to ``grid.k_bottom`` - 1. They begin 10 um above the highest point
of the inner surface and end 20 um below the deepest point of the surface ``OPL_ONL``,
or at the deepest bottom of a slab of the preset, taken at the A-scans of field and
margin; and they hold every lumen of the field, however high or deep it lies. More than
``MOST_CELLS`` = 200 cells are refused: a table that is not in mm.

**The cells** (``Scene.cell``). For every cell and every fine pixel a scene has three
bytes, as :func:`~vivarium_eye_vessels.octa.raster.occupancy` makes them: how much of
the pixel lies over lumen in the cell (``cover``, times 255), the same weighted by the
flow of the vessel (``moving``), and the looks that the lumen has there (``looks``,
times 100). ``Scene.cell(k)`` gives them for one cell as arrays over the fine grid.
Most cells of most pixels hold nothing, and a scene keeps the others only; what
``cell`` returns does not depend on that.

**The slabs** (:class:`Slab`). For every slab of the preset a scene has the top and the
bottom at every A-scan of the field, by the rule of the preset
(:func:`~vivarium_eye_vessels.octa.surfaces.slab_bounds`), and the cells that belong to
it there: cell k belongs to a slab at an A-scan when its centre lies at or below the top
and above the bottom. A slab whose top is counted from ``ILM`` takes every cell above
its top as well, so that no lumen lies above every slab. ``Slab.lumen`` is the lumen of
the slab on the fine pixels of the field: the largest cover over its cells. Every slab is
cut by its own two bounds. Where one slab of a preset begins below the bottom of another
the cells between them belong to neither,
and only a slab that reaches over both has them; where it begins above that bottom, both
have the cells between. Where a rule would put the bottom of a slab above its top, as in
the middle of a fovea, whose inner layers are thin or missing, the slab has no thickness:
no cell belongs to it but, for a slab from ``ILM``, those above its top. ``Slab.feet`` are
the places at which venules rise from the slab: the deep ends of the venules between beds,
of the whole network, that lie between its bounds. For the two noise zones of the preset a
scene has top and bottom (:class:`Zone`).

**The pieces and their flow** (:class:`Pieces`). A scene has the pieces of the network
that can reach its fine grid, with their ends in fine pixels, their depths, radii, kinds
and the rest that labels are made of, as arrays that cannot be written to. Each has a
flow weight between 0 and 1. It is the share of its full signal that
blood of its speed gives between two repeats of a B-scan (:func:`flow_weight`), and under a
preset with an ``uneven`` that of a small vessel whose lumen reaches into the slab ``deep`` or
lies below it is taken times a share that belongs to the vessel
(:func:`~vivarium_eye_vessels.octa.uneven.shares`), of which no speed is asked and which is the
same in every field and every scan of an eye. A vessel that lies above that slab gives all of its
signal, also one of the intermediate bed, most of which lies there. The speed of a network is the
mean over the lumen; the red cells, which give the signal, run faster in a column
inside a layer without cells, whose thickness the description of the network gives as
``meta["flow"]["cell_free_layer_um"]``. Where it does not, the layer is taken to be
``CELL_FREE_LAYER_UM`` = 0.9 um, and a note says so where a piece of the scene has a
speed. A piece without a speed (NaN) gives its full signal, one whose blood is at rest
(0) gives none. The speed of every piece is read whatever the description says of a
solve. A network whose description says that its flow was not solved
(``meta["flow"]["solved"]`` is False) is rendered piece by piece as any other: one that
was made without a solve has no speed on any piece, and every vessel of it gives its
full signal, or under an ``uneven`` the share of its own; one whose pieces were given
their speeds, as those of a phantom of the bench are, gives of every piece what its speed
leaves. A note says how many pieces of the scene have no speed.

**Counts and notes.** ``scene.counts`` holds ``segments_in_field`` (the pieces of the
scene: those that can reach its fine grid, which lies over the field and eight A-scans
beyond it on every side, so the count is of more than the field alone),
``segments_too_thin`` (those that are not drawn because the radius that is drawn is 0.2
um or less), ``segments_outside_depth_axis`` (always 0), ``segments_over_15um`` (the
pieces of the scene whose length in space, depth included, is above 15 um: such a piece
is drawn as any other, and a label takes its slab from the depth cells at its middle,
which a longer piece leaves along its course), ``segments_without_speed``,
``segments_with_speed_0`` and, by slab, the
``lumen_fraction``: the share of the field that lies over lumen in the slab.
``scene.notes`` is text for whoever reads a record: a slab that holds less than
``LEAST_LUMEN_FRACTION`` = 0.02 of lumen is nearly empty, the flow of the network is not
solved, the cell-free layer was assumed, the network is of the kind that
:func:`legacy_network` makes.

**What a scene keeps.** Computing the signal of every cell under a beam is the costly
part of a scan, and it is the same for every scan with the same beam. So a scene may
keep, for whoever computes them, arrays that depend on the width of the beam
(``Scene.cached``): for at most ``BEAMS_KEPT`` = 2 widths, of which the beam of the
preset is always one; another width takes the place of the one that was kept before it.
And it may keep what depends on the scene alone and is made on first use
(``Scene.kept``). What is kept cannot be written to, and no result may depend on whether
something was kept: ``Scene.without_cache`` gives the same scene keeping nothing, for
the test of that. ``Scene.forget_beams`` lets go of what is kept for the widths of
beams, for whoever takes many scans of a scene and knows that no scan still to come has
a beam of those widths: at the largest pattern that is hundreds of megabytes a beam.
``Scene.cached_nbytes`` says how many bytes are kept for beams at the moment, for
whoever decides by their size whether a scene goes on keeping them.

**What is refused.** :func:`check_network` raises ``ValueError``, with a message that
names the entry, for a network that the instrument cannot read: a column or a key that
is missing, a place that is not finite, a radius or a depth that cannot be in mm, a
speed below 0, a kind, bed or role that it does not know. Columns and keys that it does
not read are ignored. :func:`build_scene` checks the network first, and raises for a
field that does not lie in the network with its border (:func:`border_um`), so that a
field outside the network cannot give a picture of noise without a word. It refuses a
preset whose pattern cannot be laid out by the name of the field that is wrong.

**The description of the network** (``Scene.meta``). A scene keeps a copy of the
description that it was built with, and the copy cannot be written to at any depth: its
dicts and lists refuse a change with ``TypeError``. ``copy.deepcopy`` of it, or of a
part of it, gives plain dicts and lists that are the caller's own, which is how the
record of a shot takes what it holds of the eye.

:func:`legacy_network` makes a network of the form that test networks had before the
exchange format had a version into one that is accepted, with flat surfaces or with the
surfaces of its old layer file. It is here until the tests that read those test networks
have been measured again on networks of the capillary model of the package.

Lengths are um unless a name ends in ``_mm`` or ``_px``; places are mm in the frame of
the growth engine (fovea at the origin, disc at positive x, +y superior); depths are um
below the ILM of the layer model at the same place.
"""

from __future__ import annotations

import copy
import dataclasses
import math
import operator
from collections.abc import Callable, Hashable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, NamedTuple, TypeVar

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import raster, uneven
from vivarium_eye_vessels.octa.presets import Preset, _is_number
from vivarium_eye_vessels.octa.randomise import checked_seed
from vivarium_eye_vessels.octa.surfaces import (
    Surfaces,
    flat,
    from_layer_grid,
    slab_bounds,
)
from vivarium_eye_vessels.retina import interchange

# Fine pixels to an A-scan in each axis, and A-scans that the fine grid reaches beyond
# the field on every side: six for the largest displacement of a B-scan and two for the
# beam with its travel.
FINE_PER_A_SCAN = 4
A_SCANS_BEYOND = 8
# The most depth cells that a scene may have.
MOST_CELLS = 200
# Thickness of the layer without cells at the wall of a vessel, um, where the description
# of a network does not give it.
CELL_FREE_LAYER_UM = 0.9
# A slab with a smaller share of lumen in its field gets a note.
LEAST_LUMEN_FRACTION = 0.02
# The slab from whose top on a small vessel gives no more than the share of an ``uneven``.
SLAB_OF_THE_SHARES = "deep"
# Widths of the beam for which a scene keeps what was computed with them.
BEAMS_KEPT = 2
# The flat retina on which a network without a layer file is rendered, um below the ILM.
# The slabs of AngioVue and Triton are then cut at 102 and 190 um and those of PLEX
# Elite at 140 and 200 um.
FLAT_DEPTHS_UM: Mapping[str, float] = MappingProxyType(
    {
        "ILM": 0.0,
        "NFL_GCL": 30.0,
        "GCL_IPL": 62.0,
        "IPL_INL": 111.0,
        "INL_OPL": 130.0,
        "OPL_ONL": 181.0,
        "HFL_ONL": 230.0,
        "ELM": 270.0,
        "EZ": 290.0,
        "RPE": 310.0,
        "BM": 330.0,
    }
)

# Full width at half maximum of a Gaussian over its sigma, and the sigmas of the beam
# of a preset that a network has to hold beyond the fine grid.
_FWHM_PER_SIGMA = 2.3548
_BORDER_SIGMAS = 3.0
# The depth axis begins this far above the inner surface and ends this far below OPL_ONL.
_ABOVE_ILM_UM = 10.0
_BELOW_OPL_ONL_UM = 20.0
# A lumen that ends within this of the border of two cells, um, is given both: what
# rounding can make of a depth on the border.
_ON_A_CELL_BORDER_UM = 1e-6
# A field may leave its network by this much, mm: what rounding can make of an edge.
_ON_THE_EDGE_MM = 1e-9
# The column of red cells of a vessel is not taken to be narrower than this, um of radius.
_NARROWEST_COLUMN_UM = 0.5
# The three arrays of the cells that are drawn at a time take about this many bytes.
_WINDOW_BYTES = 96 * 2**20
# A straight piece that is longer than this, um, is counted: it can lie in more than two
# depth cells and in more than one B-scan. What rounding can make of the length of a
# piece is not counted with it.
_LONGEST_PIECE_UM = 15.0
_LENGTH_SLACK_UM = 1e-6

# What the instrument reads of a network.
_NODE_COLUMNS = ("x", "y", "depth")
_SEGMENT_COLUMNS = (
    "a",
    "b",
    "radius",
    "kind",
    "bed",
    "role",
    "speed",
    "strand",
    "tree_segment",
)
_META_KEYS = ("format_version", "field", "avascular_zone", "seed", "anat")
_FIELD_KEYS = ("centre", "side", "margin")
_KINDS = tuple(interchange.KIND_NAMES)
_BEDS = (*interchange.BEDS, interchange.CONNECTING)
_CODES = {
    "kind": "1 (artery), 2 (vein) or 3 (capillary)",
    "bed": "0 to 3 for a bed, or 4 for a vessel between beds",
}
# The surface of the pigment epithelium above Bruch's membrane in a layer file that has
# only the second, under the name of the first: a share of the length of the outer
# segments, um, which have a hump of this height and width (mm) about the fovea.
_RPE_SHARE = 0.25
_OUTER_SEGMENTS_UM = (80.0, 9.0)
_HUMP_WIDTH_MM = 0.5

_Made = TypeVar("_Made")


# ----------------------------------------------------------------------------
# a description that cannot be written to
# ----------------------------------------------------------------------------
def _refuse_a_change(*args: Any, **kwargs: Any) -> None:
    raise TypeError(
        "The description that a scene keeps of its network cannot be changed. "
        "copy.deepcopy of it, or of a part of it, gives a copy that can."
    )


class _ClosedDict(dict[str, Any]):
    """A dict of the description of a scene: a dict that cannot be changed. A deep copy
    of it is a plain dict."""

    __setitem__ = __delitem__ = __ior__ = _refuse_a_change
    clear = pop = popitem = setdefault = update = _refuse_a_change

    def __deepcopy__(self, memo: dict[int, Any]) -> dict[str, Any]:
        return {key: copy.deepcopy(value, memo) for key, value in self.items()}

    def __reduce__(self) -> tuple[type, tuple[dict[str, Any]]]:
        return type(self), (dict(self),)


class _ClosedList(list[Any]):
    """A list of the description of a scene: a list that cannot be changed. A deep copy
    of it is a plain list."""

    __setitem__ = __delitem__ = __iadd__ = __imul__ = _refuse_a_change
    append = extend = insert = pop = remove = _refuse_a_change
    clear = sort = reverse = _refuse_a_change

    def __deepcopy__(self, memo: dict[int, Any]) -> list[Any]:
        return [copy.deepcopy(value, memo) for value in self]

    def __reduce__(self) -> tuple[type, tuple[list[Any]]]:
        return type(self), (list(self),)


def _closed(value: Any) -> Any:
    """A copy of a description, or of a part of one, that cannot be written to at any
    depth: a dict and a list as ones that refuse a change, a tuple with its parts
    closed, an array as a copy that cannot be written to, anything else as a deep copy
    of itself."""
    if isinstance(value, Mapping):
        return _ClosedDict({key: _closed(part) for key, part in value.items()})
    if isinstance(value, list):
        return _ClosedList(_closed(part) for part in value)
    if isinstance(value, tuple):
        return tuple(_closed(part) for part in value)
    if isinstance(value, np.ndarray):
        return _locked(value.copy())
    return copy.deepcopy(value)


# ----------------------------------------------------------------------------
# the grids
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Grid:
    """Where the A-scans, the fine pixels and the depth cells of a scene lie.

    ``centre_mm`` is the centre of the field (x, y), ``field_mm`` its side and
    ``a_scans`` the number of A-scans in a B-scan, which is also the number of B-scans:
    a picture has ``a_scans`` rows and as many columns. The scene holds the depth cells
    ``k_top`` to ``k_top`` + ``cells`` - 1; cell k lies 5 k to 5 k + 5 um below the ILM.
    """

    centre_mm: tuple[float, float]
    field_mm: float
    a_scans: int
    k_top: int
    cells: int

    @property
    def pitch_um(self) -> float:
        """Distance between two A-scans, and between two B-scans, um."""
        return 1000.0 * self.field_mm / self.a_scans

    @property
    def fine_um(self) -> float:
        """Size of a fine pixel, um."""
        return self.pitch_um / FINE_PER_A_SCAN

    @property
    def margin_px(self) -> int:
        """The fine pixels beside the field on each side: the first fine row and the
        first fine column of the field."""
        return FINE_PER_A_SCAN * A_SCANS_BEYOND

    @property
    def side_px(self) -> int:
        """Fine pixels along one side of the fine grid."""
        return FINE_PER_A_SCAN * (self.a_scans + 2 * A_SCANS_BEYOND)

    @property
    def shape(self) -> tuple[int, int]:
        """Rows and columns of the fine grid."""
        return self.side_px, self.side_px

    @property
    def k_bottom(self) -> int:
        """The first depth cell below those of the scene."""
        return self.k_top + self.cells

    @property
    def cell_centres_um(self) -> np.ndarray:
        """Depth of the centre of every cell of the scene, um below the ILM."""
        return raster.DZ_UM * (self.k_top + np.arange(self.cells)) + raster.DZ_UM / 2.0

    def column(self, x_mm: np.ndarray | float) -> np.ndarray:
        """Places along x as columns of the fine grid, in fine pixels and fractions of
        one: fine column c holds the places from c to c + 1."""
        half = self.field_mm / 2.0
        x = np.asarray(x_mm, dtype=np.float64)
        return (x - self.centre_mm[0] + half) * 1000.0 / self.fine_um + self.margin_px

    def row(self, y_mm: np.ndarray | float) -> np.ndarray:
        """Places along y as rows of the fine grid, which are counted downward from
        the superior edge."""
        half = self.field_mm / 2.0
        y = np.asarray(y_mm, dtype=np.float64)
        return (half - (y - self.centre_mm[1])) * 1000.0 / self.fine_um + self.margin_px

    def x_mm(self, beyond: int = 0) -> np.ndarray:
        """x of the columns of a picture, at the centres of its A-scans, mm; with
        ``beyond``, of that many columns more on either side."""
        number = np.arange(-beyond, self.a_scans + beyond)
        return self.centre_mm[0] - self.field_mm / 2.0 + (number + 0.5) * self._pitch_mm

    def y_mm(self, beyond: int = 0) -> np.ndarray:
        """y of the rows of a picture, from the superior edge down, mm; with ``beyond``,
        of that many rows more on either side."""
        number = np.arange(-beyond, self.a_scans + beyond)
        return self.centre_mm[1] + self.field_mm / 2.0 - (number + 0.5) * self._pitch_mm

    def at_a_scans(self, fine_map: np.ndarray) -> np.ndarray:
        """A map of the fine grid as the A-scans of the field read it: at each A-scan
        the mean of the four fine pixels that meet at its centre.

        The two last axes of ``fine_map`` are those of the fine grid, or of its part
        over the field; the result has the rows and columns of a picture in their
        place.
        """
        of_field = self._of_field(fine_map)
        if of_field.dtype.kind != "f":
            of_field = of_field.astype(np.float64)
        f = FINE_PER_A_SCAN
        first, second = f // 2 - 1, f // 2
        return 0.25 * (
            of_field[..., first::f, first::f]
            + of_field[..., second::f, first::f]
            + of_field[..., first::f, second::f]
            + of_field[..., second::f, second::f]
        )

    def blocks(self, fine_map: np.ndarray) -> np.ndarray:
        """A map of the fine grid as shares of whole pixels of a picture: for each
        A-scan of the field the mean of its sixteen fine pixels.

        The two last axes of ``fine_map`` are those of the fine grid, or of its part
        over the field.
        """
        of_field = self._of_field(fine_map)
        f, scans = FINE_PER_A_SCAN, self.a_scans
        blocks = of_field.reshape(*of_field.shape[:-2], scans, f, scans, f)
        return blocks.mean(axis=(-3, -1))

    @property
    def _pitch_mm(self) -> float:
        return self.pitch_um / 1000.0

    def _of_field(self, fine_map: np.ndarray) -> np.ndarray:
        """The part of a map of the fine grid that lies over the field."""
        fine_map = np.asarray(fine_map)
        of_field = FINE_PER_A_SCAN * self.a_scans
        if fine_map.shape[-2:] == (of_field, of_field):
            return fine_map
        if fine_map.shape[-2:] == self.shape:
            margin = self.margin_px
            return fine_map[..., margin:-margin, margin:-margin]
        raise ValueError(
            f"A map of the fine grid has the shape {self.shape} in its two last axes, "
            f"or {(of_field, of_field)} over the field alone; got {fine_map.shape}."
        )


def border_um(preset: Preset) -> float:
    """How far beyond its field a preset reads a network, um.

    The fine grid reaches ``A_SCANS_BEYOND`` A-scans beyond the field, and a lumen that
    reaches into the grid from just outside it has to be in the tables: three sigmas of
    the beam of the preset more. That is 86 to 161 um for the presets of the package.
    """
    pitch_um = 1000.0 * preset.field_mm / preset.a_scans
    sigma_um = preset.beam_fwhm_um / _FWHM_PER_SIGMA
    return A_SCANS_BEYOND * pitch_um + _BORDER_SIGMAS * sigma_um


# ----------------------------------------------------------------------------
# flow
# ----------------------------------------------------------------------------
def flow_weight(
    speed_mm_s: np.ndarray | float,
    radius_mm: np.ndarray | float,
    preset: Preset,
    cell_free_layer_um: float = CELL_FREE_LAYER_UM,
) -> np.ndarray:
    """The share of its full signal that a vessel gives, for the speed of its blood:
    ``1 - exp(-flow_alpha_per_ms x interscan_ms x v / flow_v_ref)``, v the speed of its
    red cells.

    ``speed_mm_s`` is the mean speed over the lumen of radius ``radius_mm``, as a
    network gives it. The red cells run in a column that is narrower than the lumen by
    ``cell_free_layer_um`` on every side, and faster by the ratio of the two areas (the
    column is not taken to be narrower than 0.5 um of radius). A speed of NaN, not
    solved, gives 1, and a speed of 0 gives 0. With ``flow_alpha_per_ms`` = 0 the
    response is switched off: every vessel gives 1.

    ``ValueError`` is raised for a speed below 0 (a speed is an absolute value), for a
    radius that is not above 0, for a layer without cells below 0, and, by the name of
    its field, for a preset whose ``flow_alpha_per_ms`` or ``interscan_ms`` is below 0
    or whose ``flow_v_ref`` is not above 0.
    """
    speed = np.asarray(speed_mm_s, dtype=np.float64)
    radius_um = np.asarray(radius_mm, dtype=np.float64) * 1000.0
    alpha, between, reference = (
        preset.flow_alpha_per_ms,
        preset.interscan_ms,
        preset.flow_v_ref,
    )
    for name, value, fits, takes in (
        ("flow_alpha_per_ms", alpha, alpha >= 0, "0 or more"),
        ("interscan_ms", between, between >= 0, "0 or more"),
        ("flow_v_ref", reference, reference > 0, "a speed above 0"),
    ):
        if not fits:
            raise ValueError(
                f"Field {name!r} of the preset {preset.name!r} is {value!r}; the flow "
                f"response takes {takes}."
            )
    if not _is_number(cell_free_layer_um) or not cell_free_layer_um >= 0:
        raise ValueError(
            "The thickness of the cell-free layer is a number of um, 0 or more; got "
            f"{cell_free_layer_um!r}."
        )
    with np.errstate(invalid="ignore"):
        backwards, no_lumen = speed < 0, ~(radius_um > 0)
    if backwards.any():
        raise ValueError(
            f"A speed of {float(speed[backwards].flat[0])} mm/s was given; a speed is an "
            "absolute value, 0 or more, or NaN where it is not solved."
        )
    if no_lumen.any():
        raise ValueError(
            f"A radius of {float(radius_um[no_lumen].flat[0]) / 1000.0} mm was given; "
            "the radius of a lumen is a number of mm above 0."
        )
    shape = np.broadcast_shapes(speed.shape, radius_um.shape)
    if alpha == 0:
        return np.ones(shape)
    column_um = np.maximum(radius_um - cell_free_layer_um, _NARROWEST_COLUMN_UM)
    # A fast vessel is saturated to the last digit, also where numpy is set to raise.
    with np.errstate(under="ignore", over="ignore"):
        red_cells = speed * (radius_um / column_um) ** 2
        weight = 1.0 - np.exp(-alpha * between * red_cells / reference)
    return np.where(np.isnan(speed), 1.0, weight)


# ----------------------------------------------------------------------------
# what a scene is made of
# ----------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class Pieces:
    """The straight pieces of a network that can reach the fine grid of a scene, as
    arrays over the pieces that cannot be written to.

    ``row`` is the row of a piece in the segment table of the network. ``start`` and
    ``end`` are its two ends, a and b, as (column, row) on the fine grid, and
    ``depth_um`` the depth of its axis at the two. ``radius_um`` is the radius of its
    lumen and ``drawn_um`` the radius that is drawn: the lumen less the
    ``scatter_inset_um`` of the preset. ``speed_mm_s`` is the mean speed over the lumen
    (NaN: not solved) and ``weight`` the flow weight that follows from it, times the
    share of an ``uneven`` where the preset has one and the piece reaches into its deep slab
    or lies below. ``kind``, ``bed``, ``role``, ``strand`` and ``tree_segment`` are the
    columns of the network.
    ``nodes`` holds the numbers of the two nodes of a piece in the node table, a and
    b: two pieces meet at a node where they have its number, also where another node
    lies at the same place. A record that was made without the numbers has None. No
    picture reads them; the labels find the whole drawn vessels of a network by them.
    """

    row: np.ndarray
    start: np.ndarray
    end: np.ndarray
    depth_um: np.ndarray
    radius_um: np.ndarray
    drawn_um: np.ndarray
    speed_mm_s: np.ndarray
    weight: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    role: np.ndarray
    strand: np.ndarray
    tree_segment: np.ndarray
    nodes: np.ndarray | None = None

    def __len__(self) -> int:
        return len(self.row)


@dataclass(frozen=True, eq=False)
class Slab:
    """One slab of a preset at the A-scans of a scene.

    ``top_um`` and ``bottom_um`` are its bounds at every A-scan of the field (rows,
    columns), by the rule of the preset; the bottom is nowhere above the top. ``first``
    and ``end`` are its depth cells there: cell k belongs to the slab where ``first`` <=
    k < ``end``, which is where the centre of the cell lies at or below the top and
    above the bottom, and for a slab from the ILM in every cell above its top as well.
    ``lumen`` is the share of every fine pixel of the field that lies over lumen in a
    cell of the slab, times 255: the largest cover over its cells. ``feet`` has a row for
    every foot in the slab, as (column, row) on the fine grid, also one beside it: a foot is
    a node at which a venule between beds ends and from which it rises, and it is in the slab
    where its depth lies at or below the top and above the bottom at its place, or at the
    nearest place of the fine grid.
    """

    top_um: np.ndarray
    bottom_um: np.ndarray
    first: np.ndarray
    end: np.ndarray
    lumen: np.ndarray
    feet: np.ndarray

    @property
    def thickness_um(self) -> np.ndarray:
        """Thickness of the slab at every A-scan, um."""
        return self.bottom_um - self.top_um

    def holds(self, k: int) -> np.ndarray:
        """Whether the depth cell ``k`` belongs to the slab, at every A-scan."""
        return (self.first <= k) & (k < self.end)


@dataclass(frozen=True, eq=False)
class Zone:
    """One depth zone of the static noise of a preset at the A-scans of a scene: its
    ``top_um`` and its ``bottom_um`` at every A-scan of the field."""

    top_um: np.ndarray
    bottom_um: np.ndarray

    @property
    def thickness_um(self) -> np.ndarray:
        """Thickness of the zone at every A-scan, um."""
        return self.bottom_um - self.top_um


class Cell(NamedTuple):
    """One depth cell of a scene on its fine grid, as bytes that cannot be written to:
    ``cover`` (the share of a pixel over lumen, times 255), ``moving`` (the same times
    the flow weight of the vessel) and ``looks`` (the looks of the lumen in the cell,
    times 100). In a scene without a flow weight below 1, ``moving`` is ``cover``: the
    same array."""

    cover: np.ndarray
    moving: np.ndarray
    looks: np.ndarray


class _Cells:
    """The cells of a scene, kept as the pixels that hold something.

    Of each cell the fine pixels on which the raster wrote, by their places in the
    flattened grid in rising order, with the three bytes of each. ``offsets`` says where
    the pixels of a cell begin in those arrays.
    """

    def __init__(
        self,
        side_px: int,
        offsets: np.ndarray,
        pixel: np.ndarray,
        cover: np.ndarray,
        moving: np.ndarray | None,
        looks: np.ndarray,
    ) -> None:
        self.side_px, self.offsets, self.pixel = side_px, offsets, pixel
        self.cover, self.moving, self.looks = cover, moving, looks

    @property
    def nbytes(self) -> int:
        """Bytes of the arrays that hold the cells."""
        arrays = (self.offsets, self.pixel, self.cover, self.moving, self.looks)
        return sum(array.nbytes for array in arrays if array is not None)

    def holds_lumen(self) -> np.ndarray:
        """Whether each cell has cover on some pixel."""
        return np.array(
            [
                bool(self.cover[first:last].any())
                for first, last in zip(self.offsets[:-1], self.offsets[1:])
            ],
            dtype=bool,
        )

    def planes(self, number: int) -> Cell:
        """The three arrays of the cell with this number, counted from the first."""
        some = slice(int(self.offsets[number]), int(self.offsets[number + 1]))
        pixel = self.pixel[some]

        def plane(values: np.ndarray) -> np.ndarray:
            flat_plane = np.zeros(self.side_px * self.side_px, dtype=np.uint8)
            flat_plane[pixel] = values[some]
            made = flat_plane.reshape(self.side_px, self.side_px)
            made.flags.writeable = False
            return made

        cover = plane(self.cover)
        moving = cover if self.moving is None else plane(self.moving)
        return Cell(cover, moving, plane(self.looks))


class _Store:
    """What a scene keeps for whoever computes with it.

    ``first_use`` holds what depends on the scene alone. ``beams`` holds, by the width
    of a beam, what depends on that width: for the beam of the preset and for one other
    width, the one that was asked for last. A store that does not keep makes everything
    anew each time.
    """

    def __init__(self, nominal_um: float, keeps: bool = True) -> None:
        self.nominal_um, self.keeps = float(nominal_um), keeps
        self.first_use: dict[Hashable, Any] = {}
        self.beams: dict[float, dict[Hashable, Any]] = {}

    def once(self, name: Hashable, make: Callable[[], _Made]) -> _Made:
        """What ``make`` gives, made at the first call under a name."""
        if not self.keeps:
            return _locked(make())
        if name not in self.first_use:
            self.first_use[name] = _locked(make())
        made: _Made = self.first_use[name]
        return made

    def of_beam(self, beam_um: float, name: Hashable, make: Callable[[], _Made]) -> _Made:
        """What ``make`` gives, made at the first call under a name for a width of the
        beam, for as long as that width is kept."""
        if not _is_number(beam_um) or not 0 <= beam_um < math.inf:
            raise ValueError(
                f"The width of a beam is a number of um, 0 or more; got {beam_um!r}."
            )
        if not self.keeps:
            return _locked(make())
        width = float(beam_um)
        if width not in self.beams:
            if width != self.nominal_um:
                for other in [held for held in self.beams if held != self.nominal_um]:
                    del self.beams[other]
            self.beams[width] = {}
        of_width = self.beams[width]
        if name not in of_width:
            of_width[name] = _locked(make())
        made: _Made = of_width[name]
        return made

    @property
    def beams_nbytes(self) -> int:
        """Bytes of the arrays that are kept for beams, every width together: each
        array once, under however many names it is kept."""
        kept = {id(array): array.nbytes for array in _arrays_in(self.beams)}
        return sum(kept.values())


def _arrays_in(value: Any) -> Iterator[np.ndarray]:
    """The arrays of what a scene keeps: an array, or those in tuples, lists and dicts."""
    if isinstance(value, np.ndarray):
        yield value
    elif isinstance(value, Mapping):
        for part in value.values():
            yield from _arrays_in(part)
    elif isinstance(value, (tuple, list)):
        for part in value:
            yield from _arrays_in(part)


def _locked(value: _Made) -> _Made:
    """A value whose arrays cannot be written to: an array, or tuples, lists and dicts
    of arrays."""
    if isinstance(value, np.ndarray):
        value.flags.writeable = False
    elif isinstance(value, Mapping):
        for part in value.values():
            _locked(part)
    elif isinstance(value, (tuple, list)):
        for part in value:
            _locked(part)
    return value


@dataclass(frozen=True, eq=False)
class Scene:
    """One network and its surfaces as one preset sees them: all of a picture that does
    not depend on a single scan. Made by :func:`build_scene`.

    ``preset`` and ``surfaces`` are those that the scene was built with, and ``meta`` a
    copy of the description of the network whose dicts and lists refuse a change, at
    any depth (a deep copy of it, or of a part of it, is plain and the caller's own).
    ``grid`` lays out the A-scans, the fine pixels and the depth cells. ``pieces`` are
    the pieces of the network that can reach the fine grid, with their flow weights.
    ``slabs`` has every slab of the preset by its name, in the order of the preset, and
    ``zones`` its two noise zones.
    ``occupied`` says for every cell of the scene, from ``grid.k_top`` down, whether
    it holds lumen, and :meth:`cell` gives the three arrays of a cell.
    ``cell_free_layer_um`` is the layer without cells with which the speeds of the red
    cells were computed. ``counts`` and ``notes`` say what became of the network (see
    the head of the module), and ``legacy`` whether it is of the kind that
    :func:`legacy_network` makes, which has no whole vessels to keep or drop.

    Nothing of this can be changed. What :meth:`kept` and :meth:`cached` keep does not
    change what a function returns. A scene is built where it is used: it is not made
    to be copied or to be sent to another process, and cannot be pickled.
    """

    preset: Preset
    surfaces: Surfaces
    meta: Mapping[str, Any]
    grid: Grid
    pieces: Pieces
    slabs: Mapping[str, Slab]
    zones: tuple[Zone, Zone]
    occupied: np.ndarray
    cell_free_layer_um: float
    counts: Mapping[str, Any]
    notes: tuple[str, ...]
    legacy: bool
    _cells: _Cells = dataclasses.field(repr=False)
    _store: _Store = dataclasses.field(repr=False)

    def __repr__(self) -> str:
        grid = self.grid
        return (
            f"Scene(preset={self.preset.name!r}, centre_mm={grid.centre_mm}, "
            f"field_mm={grid.field_mm}, cells={grid.k_top}..{grid.k_bottom - 1}, "
            f"pieces={len(self.pieces)})"
        )

    def cell(self, k: int) -> Cell:
        """The depth cell ``k`` on the fine grid: how much of every fine pixel lies
        over lumen between 5 k and 5 k + 5 um below the ILM, how much of that moves,
        and the looks of the lumen there.

        The arrays are made for the call and cannot be written to. ``ValueError`` is
        raised for a cell that the scene does not hold.
        """
        try:
            number = operator.index(k) - self.grid.k_top
        except TypeError:
            number = -1
        if isinstance(k, (bool, np.bool_)) or not 0 <= number < self.grid.cells:
            raise ValueError(
                f"The scene holds the depth cells {self.grid.k_top} to "
                f"{self.grid.k_bottom - 1}; {k!r} is not one of them."
            )
        return self._cells.planes(number)

    @property
    def nbytes(self) -> int:
        """Bytes of the arrays of the scene, without what it keeps for later."""
        records = [self.pieces, *self.slabs.values(), *self.zones]
        arrays = [
            value
            for record in records
            for value in vars(record).values()
            if isinstance(value, np.ndarray)
        ]
        return self._cells.nbytes + self.occupied.nbytes + sum(a.nbytes for a in arrays)

    def kept(self, name: Hashable, make: Callable[[], _Made]) -> _Made:
        """What ``make()`` gives, made on first use and kept under ``name`` for as
        long as the scene lives: for what depends on the scene alone.

        Arrays in what is returned cannot be written to. A scene of
        :meth:`without_cache` makes it anew at every call.
        """
        return self._store.once(name, make)

    def cached(self, beam_um: float, name: Hashable, make: Callable[[], _Made]) -> _Made:
        """What ``make()`` gives, kept under ``name`` for the beam of the width
        ``beam_um``: for what depends on the scene and on the width of the beam, such
        as the signal of every cell at the A-scans along one fast axis, with the axis
        in the name.

        The width is the full width at half maximum, um. The beam of a scan is that
        of the preset with the defocus of the scan added in quadrature
        (``hypot(beam_fwhm_um, defocus_um)``, with the ``defocus_um`` of an
        :class:`~vivarium_eye_vessels.octa.randomise.Acquisition`); without defocus
        that is the width of the preset to the last digit, so that every sharp scan
        finds what was kept for it.

        A scene keeps this for at most ``BEAMS_KEPT`` widths. The beam of the preset
        is always one of them; another width takes the place of the one that was
        kept before it. Arrays in what is returned cannot be written to. A scene of
        :meth:`without_cache` makes it anew at every call.
        """
        return self._store.of_beam(beam_um, name, make)

    @property
    def cached_beams(self) -> tuple[float, ...]:
        """The widths of the beams, um, for which something is kept now."""
        return tuple(self._store.beams)

    @property
    def cached_nbytes(self) -> int:
        """Bytes of the arrays that :meth:`cached` keeps now, for every width of a beam
        together; an array that is kept under two names is counted once. 0 for a scene
        of :meth:`without_cache`, which keeps nothing.

        It is for whoever takes many scans of a scene and decides by the size of what
        one of them had the scene keep whether the scene goes on keeping it
        (:meth:`forget_beams`).
        """
        return self._store.beams_nbytes

    def forget_beams(self) -> None:
        """Let go of everything that :meth:`cached` keeps, for every width of a beam,
        that of the preset among them: what is asked for again is made again, and no
        result changes by it. What :meth:`kept` keeps for the scene alone stays.

        It is for whoever takes many scans of a scene and knows that no scan still to
        come has a beam of a width that is kept: what was kept for one beam would
        otherwise stand in memory beside the scan of another. A data set takes the
        scans whose beam is that of the preset first, and has the scene let go before
        each of the others. And it is for whoever finds that a scene keeps more for a
        beam than is to stand in memory beside the next step (:attr:`cached_nbytes`): a
        data set has such a scene let go once what a scan could show is read, and again
        once the labels of the scan are made.
        """
        self._store.beams.clear()

    def without_cache(self) -> Scene:
        """This scene, keeping nothing: :meth:`kept` and :meth:`cached` make what they
        are asked for at every call. Everything else is shared with this scene."""
        return dataclasses.replace(self, _store=_Store(self.preset.beam_fwhm_um, keeps=False))


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
def check_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
    """Raise ``ValueError`` unless the instrument can read the network.

    The message names the entry that is wrong, and the first row that has it. Refused
    are: a key of the description or a column of a table that is missing
    (``format_version``, ``field`` with ``centre``, ``side`` and ``margin``,
    ``avascular_zone`` with ``outline_mm``, ``seed``, ``anat``; ``x``, ``y``, ``depth``;
    ``a``, ``b``, ``radius``, ``kind``, ``bed``, ``role``, ``speed``, ``strand``,
    ``tree_segment``); a format version other than 1; a segment table without rows; a
    node table whose index does not number its rows from 0, or an end of a piece that
    is no node; a coordinate, a depth or a radius that is not finite; a radius of 0 or
    less, or above 0.2 mm, and a depth outside -0.3 to 1.5 mm, as a table in um has
    them; a speed that is negative or infinite; a kind other than 1, 2, 3, a bed other
    than 0 to 4 and a role that the roles of the description do not have.

    Accepted are columns and keys that the instrument does not read, a description
    without ``flow`` or ``traits``, and speeds that are NaN. Nothing is changed, and
    next to nothing is allocated.
    """
    with np.errstate(all="ignore"):
        roles = _check_description(meta)
        _check_tables(nodes, segments, roles)


def _check_description(meta: Any) -> int:
    """Refuse a description that lacks what the instrument reads of it. Returns the
    number of roles that a piece can have."""
    if not isinstance(meta, Mapping):
        raise ValueError(f"The description of a network (meta) is a dict; got {_kind(meta)}.")
    missing = [key for key in _META_KEYS if key not in meta]
    if missing:
        raise ValueError(
            f"The description of the network lacks {missing}; the instrument reads "
            f"{list(_META_KEYS)} of it. A network of before the exchange format had a "
            "version is made readable by scene.legacy_network."
        )
    version = meta["format_version"]
    if isinstance(version, bool) or version != interchange.FORMAT_VERSION:
        raise ValueError(
            f"'format_version' of the description is {version!r}; the instrument reads "
            f"format version {interchange.FORMAT_VERSION}."
        )
    _check_field_of_network(meta["field"])
    zone = meta["avascular_zone"]
    if not isinstance(zone, Mapping) or "outline_mm" not in zone:
        raise ValueError(
            "'avascular_zone' of the description is a dict with the key 'outline_mm'; "
            f"got {_shortened(zone)}."
        )
    if zone["outline_mm"] is not None and not _is_polygon(zone["outline_mm"]):
        raise ValueError(
            "'outline_mm' of the avascular zone is a closed polygon, three or more "
            f"points [x, y] in mm, or None; got {_shortened(zone['outline_mm'])}."
        )
    if not isinstance(meta["anat"], Mapping):
        raise ValueError(
            f"'anat' of the description is a dict of landmarks; got {_kind(meta['anat'])}."
        )
    if "flow" in meta:
        flow = meta["flow"]
        if not isinstance(flow, Mapping):
            raise ValueError(f"'flow' of the description is a dict; got {_kind(flow)}.")
        layer = flow.get("cell_free_layer_um", CELL_FREE_LAYER_UM)
        if not _is_number(layer) or not 0 <= layer < math.inf:
            raise ValueError(
                "'cell_free_layer_um' of the flow of the description is the thickness "
                f"of the layer without cells in um, 0 or more; got {layer!r}."
            )
    roles = meta.get("roles", interchange.ROLES)
    if not isinstance(roles, (list, tuple)) or not roles:
        raise ValueError(
            "'roles' of the description is the list of the names of the roles; got "
            f"{_shortened(roles)}."
        )
    return len(roles)


def _check_field_of_network(field: Any) -> None:
    """Refuse a field that is no square with a margin."""
    if not isinstance(field, Mapping) or any(key not in field for key in _FIELD_KEYS):
        raise ValueError(
            f"'field' of the description is a dict with the keys {list(_FIELD_KEYS)}; "
            f"got {_shortened(field)}."
        )
    if not _is_place(field["centre"]):
        raise ValueError(
            f"'centre' of the field of the description is {field['centre']!r}; it is x "
            "and y in mm."
        )
    for key, least in (("side", "above 0"), ("margin", "0 or more")):
        value = field[key]
        fits = _is_number(value) and math.isfinite(value) and value >= 0
        if not fits or (key == "side" and value == 0):
            raise ValueError(
                f"{key!r} of the field of the description is {value!r}; it is a length "
                f"in mm, {least}."
            )


def _check_tables(nodes: Any, segments: Any, roles: int) -> None:
    """Refuse tables that lack a column that the instrument reads, or hold what it
    cannot draw."""
    for table, name, columns in (
        (nodes, "nodes", _NODE_COLUMNS),
        (segments, "segments", _SEGMENT_COLUMNS),
    ):
        if not isinstance(table, pd.DataFrame):
            raise ValueError(
                f"The {name} of a network are a pandas DataFrame; got {_kind(table)}."
            )
        missing = [column for column in columns if column not in table.columns]
        if missing:
            raise ValueError(
                f"The {name} lack the columns {missing}; the instrument reads "
                f"{list(columns)} of them."
            )
    if not len(segments):
        raise ValueError(
            "The segment table has no rows; a network holds one piece of vessel or more."
        )
    if not nodes.index.equals(pd.RangeIndex(len(nodes))):
        raise ValueError(
            "The index of the nodes does not number their rows from 0; the id of a "
            "node, by which 'a' and 'b' of a segment name it, is the number of its row."
        )

    for column in _NODE_COLUMNS:
        values = _numbers(nodes, column, "nodes")
        wrong = ~np.isfinite(values)
        if wrong.any():
            row, such = _first(wrong, "nodes")
            raise ValueError(
                f"Node {row} has {column} = {values[row]}; the place and the depth of a "
                f"node are finite numbers of mm{such}."
            )
    depth = _numbers(nodes, "depth", "nodes")
    shallowest, deepest = interchange.DEPTH_RANGE
    wrong = (depth < shallowest) | (depth > deepest)
    if wrong.any():
        row, such = _first(wrong, "nodes")
        raise ValueError(
            f"Node {row} has the depth {depth[row]}; depths are mm below the inner "
            f"limiting membrane, and no vessel of a retina lies outside {shallowest} to "
            f"{deepest} mm. A table in um?{such}"
        )

    for column in ("a", "b"):
        ends = _whole_numbers(segments, column)
        wrong = (ends < 0) | (ends >= len(nodes))
        if wrong.any():
            row, such = _first(wrong, "segments")
            raise ValueError(
                f"Segment {row} has {column} = {ends[row]}; the node table has "
                f"{len(nodes)} rows, numbered from 0{such}."
            )
    radius = _numbers(segments, "radius", "segments")
    wrong = ~np.isfinite(radius) | (radius <= 0)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the radius {radius[row]}; the radius of a lumen is a "
            f"finite number of mm above 0{such}."
        )
    wrong = radius > interchange.WIDEST_RADIUS
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the radius {radius[row]}; radii are mm, and no vessel "
            f"of a retina has a lumen wider than {2 * interchange.WIDEST_RADIUS} mm. A "
            f"table in um?{such}"
        )
    known = {**_CODES, "role": f"0 to {roles - 1}, a place in the roles of the description"}
    for column, allowed in (("kind", _KINDS), ("bed", _BEDS), ("role", range(roles))):
        codes = _numbers(segments, column, "segments")
        wrong = ~np.isin(codes, list(allowed))
        if wrong.any():
            row, such = _first(wrong, "segments")
            raise ValueError(
                f"Segment {row} has the {column} {codes[row]}; the {column} of a piece "
                f"is {known[column]}{such}."
            )
    speed = _numbers(segments, "speed", "segments")
    wrong = (speed < 0) | np.isinf(speed)
    if wrong.any():
        row, such = _first(wrong, "segments")
        raise ValueError(
            f"Segment {row} has the speed {speed[row]}; a speed is an absolute value in "
            f"mm/s, 0 or more and finite, or NaN where it is not solved{such}."
        )
    for column in ("strand", "tree_segment"):
        _whole_numbers(segments, column)


def _numbers(table: pd.DataFrame, column: str, name: str) -> np.ndarray:
    """A column of a table as the numbers that it holds, or a ``ValueError``."""
    values = table[column].to_numpy()
    if values.dtype.kind not in "fiu":
        raise ValueError(
            f"Column {column!r} of the {name} is of the type {values.dtype}; it holds "
            "numbers."
        )
    return values


def _whole_numbers(segments: pd.DataFrame, column: str) -> np.ndarray:
    """A column of the segments as the whole numbers that it holds, or a ``ValueError``."""
    values = segments[column].to_numpy()
    if values.dtype.kind not in "iu":
        raise ValueError(
            f"Column {column!r} of the segments is of the type {values.dtype}; it holds "
            "whole numbers."
        )
    return values


def _first(wrong: np.ndarray, things: str) -> tuple[int, str]:
    """The first row that is wrong and, if there are more, how many there are, in words."""
    rows = np.flatnonzero(wrong)
    return int(rows[0]), (f" ({len(rows)} such {things})" if len(rows) > 1 else "")


def _is_place(value: Any) -> bool:
    """Whether a value is two finite numbers in a row."""
    in_a_row = isinstance(value, (list, tuple)) or (
        isinstance(value, np.ndarray) and value.ndim == 1
    )
    return (
        in_a_row
        and len(value) == 2
        and all(_is_number(part) and math.isfinite(part) for part in value)
    )


def _is_polygon(value: Any) -> bool:
    """Whether a value is three or more points (x, y) of finite numbers."""
    try:
        points = np.asarray(value, dtype=np.float64)
    except (TypeError, ValueError):
        return False
    return (
        points.ndim == 2
        and points.shape[1] == 2
        and len(points) >= 3
        and bool(np.isfinite(points).all())
    )


def _kind(value: Any) -> str:
    """What a value is, in words: None, or of its type."""
    return "None" if value is None else f"a value of the type {type(value).__name__}"


def _shortened(value: Any, length: int = 80) -> str:
    """A value as text, cut where it is long."""
    text = repr(value)
    return text if len(text) <= length else f"{text[:length]}..."


# ----------------------------------------------------------------------------
# networks from before the exchange format had a version
# ----------------------------------------------------------------------------
def _roles_written(
    tree_roles: Sequence[int],
    role_kinds: Sequence[Sequence[int]],
    role_beds: Sequence[Sequence[int]],
) -> tuple[int, int]:
    """The two roles that are written into a network that is made here, read from the
    tables of the exchange format: that of a drawn vessel, the first role of the node
    table, and that of a capillary of a bed, the first role whose only kind is the
    capillary and whose beds hold the superficial bed. A role is found by what it is,
    never by its number or by its name."""
    capillary, superficial = (interchange.CAPILLARY,), interchange.SUPERFICIAL
    fits = [
        tuple(kinds) == capillary and superficial in beds
        for kinds, beds in zip(role_kinds, role_beds)
    ]
    return tree_roles[0], fits.index(True)


def legacy_network(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    depths_um: dict[str, float] | None = None,
    layer_grid: dict[str, np.ndarray] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], Surfaces]:
    """A network of before the exchange format had a version as one that the instrument
    reads: copies of nodes, segments and description that :func:`check_network`
    accepts, and surfaces.

    Such a network has nodes with ``x``, ``y`` and ``depth``, segments with ``a``,
    ``b``, ``radius``, ``kind``, ``bed`` and ``speed``, and a description with ``seed``,
    ``field`` and ``anat``. What is given is not changed. Of the copies,

    - the segments get as their ``role`` that of a drawn vessel where ``kind`` is 1 or
      2 and that of a capillary of a bed where it is 3, both read from the tables of
      the exchange format and not written as numbers (:func:`_roles_written`), and
      ``strand`` and ``tree_segment`` -1 on every row; a ``role`` that they had, of a
      list of their own, becomes ``role_legacy``;
    - the description gets ``format_version`` 1, the ``roles`` of the format (a list
      that it had becomes ``roles_legacy``), ``legacy`` True and ``avascular_zone``
      with the polygon ``outline_mm``: that of its ``avascular_zone_outline_mm``, or
      made from the pairs of an angle (degrees from +x towards +y) and a radius (mm
      about ``anat["fovea"]``) of its ``avascular_zone_outline_deg_mm``, or None
      where it has neither.

    The surfaces are flat ones at ``depths_um``, by default ``FLAT_DEPTHS_UM``. With a
    ``layer_grid``, the arrays of the layer file of the network, they are those of the
    grid instead. A grid without ``z_bm``, in which ``z_rpe`` is Bruch's membrane, is
    completed first: ``z_bm`` is its ``z_rpe``, and ``z_rpe`` lies above that by a
    quarter of 80 + 9 exp(-(r / 0.5)^2) um, r the distance from the fovea in mm; a grid
    without ``z_ilm`` gets an inner surface at depth 0. That outer retina is the one of
    the layer files that the adapter was written for, which were made with it. It is
    not that of the layer model of the package, which has other numbers since, and it
    is kept here as it is so that the pictures of those networks stay what they were:
    the adapter is no mirror of the layer model.

    A scene of such a network says in its notes what it is, and no label that keeps or
    drops a whole vessel can be made for it. ``ValueError`` names what keeps a network
    from being read even so. A network of the exchange format is refused: its
    description has a ``format_version``, its pieces have their roles and their
    strands, and the instrument reads it as it is; taken through here it would lose
    both.
    """
    if depths_um is not None and layer_grid is not None:
        raise ValueError(
            "A network has flat surfaces (depths_um) or those of its layer file "
            "(layer_grid); both were given."
        )
    for table, name in ((nodes, "nodes"), (segments, "segments")):
        if not isinstance(table, pd.DataFrame):
            raise ValueError(
                f"The {name} of a network are a pandas DataFrame; got {_kind(table)}."
            )
    if not isinstance(meta, Mapping):
        raise ValueError(f"The description of a network (meta) is a dict; got {_kind(meta)}.")
    if "format_version" in meta:
        raise ValueError(
            "The description of the network has a format_version "
            f"({_shortened(meta['format_version'])}): it is a network of the exchange "
            "format, which the instrument reads as it is, with the roles and the strands "
            "of its pieces, and no network of before the format had a version "
            "(legacy_network; for a data set legacy_networks, --legacy-networks)."
        )
    if "kind" not in segments.columns:
        raise ValueError(
            "The segments lack the column 'kind', from which the role of a piece is made."
        )

    made = segments.copy()
    if "role" in made.columns:
        made = made.rename(columns={"role": "role_legacy"})
    capillary = made["kind"].to_numpy() == interchange.CAPILLARY
    drawn, of_a_bed = _roles_written(
        interchange.TREE_ROLES, interchange.ROLE_KINDS, interchange.ROLE_BEDS
    )
    made["role"] = np.where(capillary, of_a_bed, drawn).astype(np.int8)
    made["strand"] = np.full(len(made), -1, dtype=np.int64)
    made["tree_segment"] = np.full(len(made), -1, dtype=np.int64)

    described = copy.deepcopy(dict(meta))
    if "roles" in described:
        described["roles_legacy"] = described["roles"]
    described["format_version"] = interchange.FORMAT_VERSION
    described["roles"] = list(interchange.ROLES)
    described["avascular_zone"] = {"outline_mm": _legacy_outline(meta)}
    described["legacy"] = True

    if layer_grid is None:
        surfaces = flat(FLAT_DEPTHS_UM if depths_um is None else depths_um)
    else:
        surfaces = from_layer_grid(_completed(layer_grid, meta))
    copied = nodes.copy()
    check_network(copied, made, described)
    return copied, made, described, surfaces


def _fovea(meta: Mapping[str, Any]) -> tuple[float, float]:
    """The foveal centre of a description, or a ``ValueError``."""
    anat = meta.get("anat")
    fovea = anat.get("fovea") if isinstance(anat, Mapping) else None
    if not _is_place(fovea):
        raise ValueError(
            "The description of the network has no anat['fovea'] (x and y in mm), "
            "about which its outline of the avascular zone and the outer surfaces of "
            "its layer file are given."
        )
    return float(fovea[0]), float(fovea[1])


def _legacy_outline(meta: Mapping[str, Any]) -> list[list[float]] | None:
    """The outline of the avascular zone of an old description as a polygon in mm."""
    polygon = meta.get("avascular_zone_outline_mm")
    if polygon is not None:
        if not _is_polygon(polygon):
            raise ValueError(
                "'avascular_zone_outline_mm' of the description is three or more "
                f"points [x, y] in mm; got {_shortened(polygon)}."
            )
        return [[float(x), float(y)] for x, y in polygon]
    about_fovea = meta.get("avascular_zone_outline_deg_mm")
    if about_fovea is None:
        return None
    if not _is_polygon(about_fovea):
        raise ValueError(
            "'avascular_zone_outline_deg_mm' of the description is three or more pairs "
            f"[angle in degrees, radius in mm]; got {_shortened(about_fovea)}."
        )
    x, y = _fovea(meta)
    pairs = np.asarray(about_fovea, dtype=np.float64)
    angle = np.deg2rad(pairs[:, 0])
    points = np.column_stack(
        [x + pairs[:, 1] * np.cos(angle), y + pairs[:, 1] * np.sin(angle)]
    )
    return [[float(px), float(py)] for px, py in points]


def _completed(layer_grid: Any, meta: Mapping[str, Any]) -> dict[str, np.ndarray]:
    """The arrays of an old layer file with those that it lacks: an inner surface at
    depth 0, and Bruch's membrane apart from the surface of the pigment epithelium."""
    if not isinstance(layer_grid, Mapping):
        raise ValueError(f"A layer grid is a dict of arrays; got {_kind(layer_grid)}.")
    grid = {name: np.asarray(layer_grid[name]) for name in layer_grid}
    gridded = all(
        name in grid and grid[name].ndim == 1 and grid[name].dtype.kind in "fiu"
        for name in ("x", "y")
    )
    if not gridded:
        return grid
    shape = (len(grid["y"]), len(grid["x"]))
    old = "z_bm" not in grid and "z_rpe" in grid and grid["z_rpe"].shape == shape
    if old and grid["z_rpe"].dtype.kind in "fiu":
        fovea_x, fovea_y = _fovea(meta)
        x, y = np.meshgrid(grid["x"] - fovea_x, grid["y"] - fovea_y)
        length_um, hump_um = _OUTER_SEGMENTS_UM
        with np.errstate(under="ignore"):
            hump = hump_um * np.exp(-(x * x + y * y) / _HUMP_WIDTH_MM**2)
        bruch = grid["z_rpe"].astype(np.float64)
        grid["z_bm"] = bruch
        grid["z_rpe"] = bruch - _RPE_SHARE * (length_um + hump) / 1000.0
    if "z_ilm" not in grid:
        grid["z_ilm"] = np.zeros(shape)
    return grid


# ----------------------------------------------------------------------------
# building a scene
# ----------------------------------------------------------------------------
def build_scene(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    surfaces: Surfaces,
    preset: Preset,
    centre: tuple[float, float] | None = None,
) -> Scene:
    """The scene of a network and its surfaces for a preset, in the field about
    ``centre`` (x, y in mm; by default the centre of the field of the network).

    The network is checked first (:func:`check_network`). ``ValueError`` is raised as
    well for a preset whose pattern cannot be laid out (not square, without A-scans or
    without a field, a beam or an inset of the lumen below 0), by the name of the field
    that is wrong, for a field that does not lie in the field and margin of the network
    with its border (:func:`border_um`), for surfaces that lack a surface that a slab of
    the preset or the depth axis is cut at, or have no depth somewhere in the field, for a
    network whose ``seed`` is no whole number from 0 up if the preset has an ``uneven`` or a
    ``veil``, whose numbers follow from it, and for a depth axis of more than ``MOST_CELLS``
    cells. The tables, the description and the surfaces are the same afterwards, and the
    same arguments give the same scene.
    """
    check_network(nodes, segments, meta)
    check_preset(preset)
    if preset.uneven is not None or preset.veil is not None:
        _check_seed_of_network(meta["seed"], preset)
    if not callable(getattr(surfaces, "boundary", None)):
        raise ValueError(
            "The surfaces of a scene are those of surfaces.from_layer_grid or "
            f"surfaces.flat; got {_kind(surfaces)}."
        )
    if centre is None:
        centre = meta["field"]["centre"]
    if not _is_place(centre):
        raise ValueError(f"The centre of a field is x and y in mm; got {centre!r}.")
    centre_mm = (float(centre[0]), float(centre[1]))
    _check_field_in_network(meta["field"], centre_mm, preset)

    notes = []
    if meta.get("legacy") is True:
        notes.append(
            "The network is of before the exchange format had a version "
            "(scene.legacy_network): its pieces have no strand and no tree_segment, so "
            "no label that keeps or drops a whole vessel can be made for it."
        )
    flow = meta.get("flow", {})
    cell_free_um = flow.get("cell_free_layer_um", CELL_FREE_LAYER_UM)

    with np.errstate(all="ignore"):
        plane = Grid(centre_mm, float(preset.field_mm), int(preset.a_scans), 0, 0)
        bounds, zones, inner_um, outer_um = _cuts(surfaces, preset, plane)
        pieces = _pieces_on(
            nodes, segments, meta["seed"], preset, surfaces, plane, float(cell_free_um)
        )
        k_top, cells = _depth_axis(
            pieces, inner_um, outer_um, {name: bottom for name, (_, bottom) in bounds.items()}
        )
        grid = dataclasses.replace(plane, k_top=k_top, cells=cells)
        in_slab = {
            name: _cells_of_slab(preset.slabs[name].top[0] == "ILM", top, bottom, grid)
            for name, (top, bottom) in bounds.items()
        }
        held, lumen = _draw(pieces, grid, in_slab, preset.looks_rule)
        feet = nodes.iloc[_feet(nodes, segments)]
        in_the_plane = np.column_stack([plane.column(feet["x"]), plane.row(feet["y"])])
        too_long = _length_um(pieces, grid) > _LONGEST_PIECE_UM + _LENGTH_SLACK_UM

    without_speed = int(np.isnan(pieces.speed_mm_s).sum())
    solved = flow.get("solved")
    if isinstance(solved, (bool, np.bool_)) and not solved:
        notes.append(
            "The description of the network says that its flow is not solved "
            f"(flow['solved'] is False): {without_speed} of the {len(pieces)} pieces of "
            "the scene have no speed, and a piece without a speed is rendered with its "
            "full signal."
        )
    if "cell_free_layer_um" not in flow and without_speed < len(pieces):
        notes.append(
            "The description of the network gives no flow['cell_free_layer_um']: the "
            f"layer without cells is taken to be {CELL_FREE_LAYER_UM} um thick."
        )

    beyond = A_SCANS_BEYOND
    slabs = {
        name: Slab(
            top_um=_locked(np.ascontiguousarray(top[beyond:-beyond, beyond:-beyond])),
            bottom_um=_locked(np.ascontiguousarray(bottom[beyond:-beyond, beyond:-beyond])),
            first=_locked(in_slab[name][0]),
            end=_locked(in_slab[name][1]),
            lumen=_locked(lumen[name]),
            feet=_locked(in_the_plane[_between(surfaces, preset.slabs[name], plane, feet)]),
        )
        for name, (top, bottom) in bounds.items()
    }
    fractions = {
        name: float(slab.lumen.mean()) / raster.COVER_FULL for name, slab in slabs.items()
    }
    for name, fraction in fractions.items():
        if fraction < LEAST_LUMEN_FRACTION:
            notes.append(
                f"The slab {name!r} is nearly empty: {fraction:.4f} of the field lies "
                f"over lumen in it, less than {LEAST_LUMEN_FRACTION}."
            )
    drawable = pieces.drawn_um > raster.THINNEST_UM
    low, high = _cells_of_lumens(pieces)
    outside = drawable & ((low < grid.k_top) | (high >= grid.k_bottom))
    counts = {
        "segments_in_field": len(pieces),
        "segments_too_thin": int((~drawable).sum()),
        "segments_outside_depth_axis": int(outside.sum()),
        "segments_over_15um": int(too_long.sum()),
        "segments_without_speed": without_speed,
        "segments_with_speed_0": int((pieces.speed_mm_s == 0).sum()),
        "lumen_fraction": MappingProxyType(fractions),
    }
    return Scene(
        preset=preset,
        surfaces=surfaces,
        meta=_closed(meta),
        grid=grid,
        pieces=pieces,
        slabs=MappingProxyType(slabs),
        zones=zones,
        occupied=_locked(held.holds_lumen()),
        cell_free_layer_um=float(cell_free_um),
        counts=MappingProxyType(counts),
        notes=tuple(notes),
        legacy=meta.get("legacy") is True,
        _cells=held,
        _store=_Store(preset.beam_fwhm_um),
    )


def _check_seed_of_network(seed: Any, preset: Preset) -> None:
    """Refuse a network without the seed of an eye, for a preset that gives the tissue of an
    eye numbers of its own."""
    try:
        checked_seed(seed)
    except ValueError as refused:
        raise ValueError(
            f"The preset {preset.name!r} has numbers that belong to the tissue of an eye "
            "(uneven, veil). They follow from the 'seed' of the description of the network. "
            f"{refused}"
        ) from None


def check_preset(preset: Any) -> None:
    """Refuse what is no preset, and a preset whose pattern cannot be laid out or whose
    lumens cannot be drawn, by the name of the field that is wrong: a pattern that is
    not square, without A-scans or without a field, a beam or an inset of the lumen
    below 0, and an ``uneven`` without the slab that it is of. :func:`build_scene` asks this
    of its preset, with a ``ValueError``."""
    if not isinstance(preset, Preset):
        raise ValueError(
            "A scene is built for a Preset (presets.PRESETS, presets.preset); got "
            f"{_kind(preset)}."
        )
    if preset.a_scans != preset.b_scans:
        raise ValueError(
            f"The preset {preset.name!r} has {preset.a_scans} A-scans in each of "
            f"{preset.b_scans} B-scans; the instrument takes square patterns only "
            "(b_scans = a_scans)."
        )
    for name, fits, takes in (
        ("a_scans", preset.a_scans >= 1, "1 or more"),
        ("field_mm", preset.field_mm > 0, "a side above 0"),
        ("beam_fwhm_um", preset.beam_fwhm_um >= 0, "0 or more"),
        ("scatter_inset_um", preset.scatter_inset_um >= 0, "0 or more"),
    ):
        if not fits:
            raise ValueError(
                f"Field {name!r} of the preset {preset.name!r} is "
                f"{getattr(preset, name)!r}; a scene takes {takes}."
            )
    if preset.uneven is not None and SLAB_OF_THE_SHARES not in preset.slabs:
        raise ValueError(
            f"The preset {preset.name!r} has an 'uneven', which is of the small vessels in "
            f"and below the slab {SLAB_OF_THE_SHARES!r}, and no such slab; it has: "
            f"{list(preset.slabs)}."
        )


def _check_field_in_network(
    field: Mapping[str, Any], centre_mm: tuple[float, float], preset: Preset
) -> None:
    """Refuse a field that does not lie in field and margin of the network with its
    border."""
    reach = preset.field_mm / 2.0 + border_um(preset) / 1000.0
    held = field["side"] / 2.0 + field["margin"]
    for axis, name in enumerate("xy"):
        low, high = centre_mm[axis] - reach, centre_mm[axis] + reach
        first, last = field["centre"][axis] - held, field["centre"][axis] + held
        if low < first - _ON_THE_EDGE_MM or high > last + _ON_THE_EDGE_MM:
            raise ValueError(
                f"The field of {preset.field_mm} mm about {centre_mm} reaches, with its "
                f"border of {border_um(preset):.0f} um, from {name} = {low:.4f} to "
                f"{high:.4f} mm; the network holds its field and margin, from "
                f"{first:.4f} to {last:.4f} mm. A field has to lie in the network with "
                f"its border: {A_SCANS_BEYOND} A-scans and {_BORDER_SIGMAS:g} sigmas of "
                "the beam."
            )


def _pieces_on(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    seed: int,
    preset: Preset,
    surfaces: Surfaces,
    plane: Grid,
    cell_free_um: float,
) -> Pieces:
    """The pieces of a network that can reach the fine grid, with their flow weights:
    those whose box, grown by the radius that is drawn and one fine pixel, meets it."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    column = plane.column(nodes["x"].to_numpy(dtype=np.float64))
    row = plane.row(nodes["y"].to_numpy(dtype=np.float64))
    depth_um = nodes["depth"].to_numpy(dtype=np.float64) * 1000.0
    radius_mm = segments["radius"].to_numpy(dtype=np.float64)
    radius_um = radius_mm * 1000.0
    drawn_um = radius_um - preset.scatter_inset_um
    reach = np.maximum(drawn_um, 0.0) / plane.fine_um + 1.0
    on_grid = np.ones(len(a), dtype=bool)
    for place in (column, row):
        on_grid &= np.maximum(place[a], place[b]) + reach > 0.0
        on_grid &= np.minimum(place[a], place[b]) - reach < plane.side_px
    rows = np.flatnonzero(on_grid)
    a, b = a[rows], b[rows]
    speed = segments["speed"].to_numpy(dtype=np.float64)[rows]
    weight = flow_weight(speed, radius_mm[rows], preset, cell_free_um)
    if preset.uneven is not None:
        x_mm, y_mm, middle_um = (
            (at[a] + at[b]) / 2.0
            for at in (nodes["x"].to_numpy(), nodes["y"].to_numpy(), depth_um)
        )
        begins_um = _where_shares_begin(x_mm, y_mm, surfaces, preset, plane)
        given = uneven.shares(nodes, segments, seed, preset.uneven)[rows]
        reaches = middle_um + radius_um[rows] >= begins_um
        weight = np.where(reaches, weight * given, weight)
    arrays = {
        "row": rows,
        "start": np.column_stack([column[a], row[a]]),
        "end": np.column_stack([column[b], row[b]]),
        "depth_um": np.column_stack([depth_um[a], depth_um[b]]),
        "radius_um": radius_um[rows],
        "drawn_um": drawn_um[rows],
        "speed_mm_s": speed,
        "weight": weight,
    }
    for name in ("kind", "bed", "role"):
        arrays[name] = segments[name].to_numpy()[rows].astype(np.int8)
    for name in ("strand", "tree_segment"):
        arrays[name] = segments[name].to_numpy()[rows].astype(np.int64)
    arrays["nodes"] = np.column_stack([a, b]).astype(np.int64)
    return Pieces(**{name: _locked(array) for name, array in arrays.items()})


def _where_shares_begin(
    x_mm: np.ndarray, y_mm: np.ndarray, surfaces: Surfaces, preset: Preset, plane: Grid
) -> np.ndarray:
    """The depth (um) of the top of the slab ``SLAB_OF_THE_SHARES`` of a preset at places. One
    beyond the A-scans of field and margin, where the surfaces need have no depth, is asked at
    the nearest of these."""
    x, y = plane.x_mm(A_SCANS_BEYOND), plane.y_mm(A_SCANS_BEYOND)
    rule = preset.slabs[SLAB_OF_THE_SHARES]
    top, _ = slab_bounds(
        surfaces, rule, np.clip(x_mm, x[0], x[-1]), np.clip(y_mm, y[-1], y[0])
    )
    return top


def _feet(nodes: pd.DataFrame, segments: pd.DataFrame) -> np.ndarray:
    """The nodes of a network at which a venule between beds ends and from which it rises:
    the deeper end of such a piece at which no other of them ends or begins."""
    rising = segments["kind"].to_numpy() == interchange.VEIN
    rising &= segments["bed"].to_numpy() == interchange.CONNECTING
    a, b = segments["a"].to_numpy()[rising], segments["b"].to_numpy()[rising]
    depth = nodes["depth"].to_numpy(dtype=np.float64)
    pieces_at = np.bincount(np.concatenate([a, b]), minlength=len(nodes))
    deeper = np.where(depth[a] > depth[b], a, b)
    return np.unique(deeper[pieces_at[deeper] == 1])


def _between(
    surfaces: Surfaces, rule: SlabRule, plane: Grid, nodes: pd.DataFrame
) -> np.ndarray:
    """Which nodes lie in a slab: at or below its top and above its bottom at their place,
    or for a node beside the A-scans of field and margin at the nearest of these."""
    x, y = plane.x_mm(A_SCANS_BEYOND), plane.y_mm(A_SCANS_BEYOND)
    top_um, bottom_um = slab_bounds(
        surfaces,
        rule,
        np.clip(nodes["x"].to_numpy(dtype=np.float64), x[0], x[-1]),
        np.clip(nodes["y"].to_numpy(dtype=np.float64), y[-1], y[0]),
    )
    depth_um = nodes["depth"].to_numpy(dtype=np.float64) * 1000.0
    return (top_um <= depth_um) & (depth_um < bottom_um)


def _cuts(
    surfaces: Surfaces, preset: Preset, plane: Grid
) -> tuple[
    dict[str, tuple[np.ndarray, np.ndarray]], tuple[Zone, Zone], np.ndarray, np.ndarray
]:
    """What the surfaces give a scene: top and bottom of every slab of the preset at the
    A-scans of field and margin, its two noise zones at the A-scans of the field, and
    the surfaces ``ILM`` and ``OPL_ONL`` at the A-scans of field and margin, from which
    the depth axis takes its ends."""
    x, y = np.meshgrid(plane.x_mm(A_SCANS_BEYOND), plane.y_mm(A_SCANS_BEYOND))

    def cut(what: str, depths: Callable[[], Any]) -> Any:
        try:
            made = depths()
        except ValueError as error:
            raise ValueError(
                f"The {what} of the preset {preset.name!r} cannot be cut from these "
                f"surfaces. {error}"
            ) from error
        if not np.isfinite(made).all():
            raise ValueError(
                f"The {what} of the preset {preset.name!r} has no depth somewhere in "
                "the field: a surface is not finite there."
            )
        return made

    bounds = {
        name: cut(f"slab {name!r}", lambda rule=rule: slab_bounds(surfaces, rule, x, y))
        for name, rule in preset.slabs.items()
    }
    of_field = (slice(A_SCANS_BEYOND, -A_SCANS_BEYOND),) * 2
    zones = []
    for number, rule in enumerate(preset.noise):
        top, bottom = cut(
            f"noise zone {number}", lambda rule=rule: slab_bounds(surfaces, rule, x, y)
        )
        zones.append(
            Zone(
                top_um=_locked(np.ascontiguousarray(top[of_field])),
                bottom_um=_locked(np.ascontiguousarray(bottom[of_field])),
            )
        )
    inner_um, outer_um = (
        cut(f"depth axis (surface {name!r})", lambda name=name: surfaces.boundary(name, x, y))
        for name in ("ILM", "OPL_ONL")
    )
    return bounds, (zones[0], zones[1]), inner_um, outer_um


def _length_um(pieces: Pieces, grid: Grid) -> np.ndarray:
    """The length of every piece in space, um: from end to end in the plane and in
    depth."""
    in_plane = (pieces.end - pieces.start) * grid.fine_um
    in_depth = pieces.depth_um[:, 1] - pieces.depth_um[:, 0]
    return np.sqrt((in_plane * in_plane).sum(axis=1) + in_depth * in_depth)


def _cells_of_lumens(pieces: Pieces) -> tuple[np.ndarray, np.ndarray]:
    """The highest and the lowest depth cell that the lumen of each piece can lie in,
    as it is drawn."""
    reach = np.maximum(pieces.drawn_um, 0.0) + _ON_A_CELL_BORDER_UM
    low = np.floor((pieces.depth_um.min(axis=1) - reach) / raster.DZ_UM)
    high = np.floor((pieces.depth_um.max(axis=1) + reach) / raster.DZ_UM)
    return low.astype(np.int64), high.astype(np.int64)


def _depth_axis(
    pieces: Pieces,
    inner_um: np.ndarray,
    outer_um: np.ndarray,
    bottoms_um: Mapping[str, np.ndarray],
) -> tuple[int, int]:
    """The first depth cell of a scene and the number of its cells.

    The cells begin ``_ABOVE_ILM_UM`` above the highest point of the inner surface and
    end ``_BELOW_OPL_ONL_UM`` below the deepest point of the surface ``OPL_ONL``, or at
    the deepest bottom of a slab (``bottoms_um``, by the names of the slabs); and they
    hold the lumen of every piece, with the radius of the network. More than
    ``MOST_CELLS`` cells are refused, with what puts each end of the axis where it is.
    """
    top_um, top_by = float(inner_um.min()) - _ABOVE_ILM_UM, "the inner surface (ILM)"
    bottom_um, bottom_by = float(outer_um.max()) + _BELOW_OPL_ONL_UM, "the surface OPL_ONL"
    for name, bottom in bottoms_um.items():
        if float(bottom.max()) > bottom_um:
            bottom_um, bottom_by = float(bottom.max()), f"the bottom of the slab {name!r}"
    k_top, k_bottom = math.floor(top_um / raster.DZ_UM), math.ceil(bottom_um / raster.DZ_UM)
    if len(pieces):
        reach = pieces.radius_um + _ON_A_CELL_BORDER_UM
        highest = float((pieces.depth_um.min(axis=1) - reach).min())
        lowest = float((pieces.depth_um.max(axis=1) + reach).max())
        if math.floor(highest / raster.DZ_UM) < k_top:
            k_top, top_by = math.floor(highest / raster.DZ_UM), "the highest lumen"
        if math.floor(lowest / raster.DZ_UM) + 1 > k_bottom:
            k_bottom, bottom_by = math.floor(lowest / raster.DZ_UM) + 1, "the deepest lumen"
    cells = k_bottom - k_top
    if cells > MOST_CELLS:
        raise ValueError(
            f"The depth axis of the scene would have {cells} cells of {raster.DZ_UM:g} "
            f"um, from {raster.DZ_UM * k_top:g} um below the ILM, where {top_by} puts "
            f"its top, to {raster.DZ_UM * k_bottom:g} um, where {bottom_by} puts its "
            f"bottom; a scene has {MOST_CELLS} at most. Depths of the network or of the "
            "surfaces that are not in mm, or an offset of a slab rule that is not in um?"
        )
    return k_top, cells


def _cells_of_slab(
    from_ilm: bool, top_um: np.ndarray, bottom_um: np.ndarray, grid: Grid
) -> tuple[np.ndarray, np.ndarray]:
    """The first depth cell of a slab and the first cell below it, at every A-scan of
    the field: the cells whose centres lie at or below the top and above the bottom,
    and for a slab from the ILM every cell above its top as well."""
    beyond = A_SCANS_BEYOND
    centres = grid.cell_centres_um
    top = top_um[beyond:-beyond, beyond:-beyond]
    bottom = bottom_um[beyond:-beyond, beyond:-beyond]
    first = np.zeros(top.shape, dtype=np.intp) if from_ilm else np.searchsorted(centres, top)
    end = np.searchsorted(centres, bottom)
    return (grid.k_top + first).astype(np.int16), (grid.k_top + end).astype(np.int16)


def _raise_lumen(
    lumen: Mapping[str, np.ndarray],
    in_slab: Mapping[str, tuple[np.ndarray, np.ndarray]],
    cover: np.ndarray,
    k: int,
) -> None:
    """Raise the lumen of every slab to the cover of the depth cell ``k`` on the fine
    pixels of the field, at the A-scans where the cell belongs to the slab."""
    for name, (first, end) in in_slab.items():
        inside = (first <= k) & (k < end)
        if inside.all():
            np.maximum(lumen[name], cover, out=lumen[name])
        elif inside.any():
            full = np.where(inside, np.uint8(raster.COVER_FULL), np.uint8(0))
            for axis in (0, 1):
                full = np.repeat(full, FINE_PER_A_SCAN, axis=axis)
            np.maximum(lumen[name], cover & full, out=lumen[name])


def _draw(
    pieces: Pieces,
    grid: Grid,
    in_slab: Mapping[str, tuple[np.ndarray, np.ndarray]],
    looks_rule: str,
) -> tuple[_Cells, dict[str, np.ndarray]]:
    """The cells of a scene, and the lumen of every slab on the fine pixels of the
    field.

    The raster draws a few cells at a time, each with the pieces that can reach it, so
    that the three arrays of all cells never stand in memory at once; a cell is the
    same whichever cells are drawn with it. ``looks_rule`` is the rule by which the
    raster gives a lumen its looks.
    """
    side, margin = grid.side_px, grid.margin_px
    in_field = FINE_PER_A_SCAN * grid.a_scans
    drawable = pieces.drawn_um > raster.THINNEST_UM
    weighted = bool((pieces.weight[drawable] != 1.0).any())
    low, high = _cells_of_lumens(pieces)
    lumen = {name: np.zeros((in_field, in_field), dtype=np.uint8) for name in in_slab}
    pixels: list[np.ndarray] = []
    bytes_of: dict[str, list[np.ndarray]] = {"cover": [], "moving": [], "looks": []}
    filled = np.zeros(grid.cells, dtype=np.int64)

    at_a_time = max(1, _WINDOW_BYTES // (3 * side * side))
    with_lumen = np.flatnonzero(drawable)
    k = max(grid.k_top, int(low[with_lumen].min())) if len(with_lumen) else grid.k_bottom
    last = min(grid.k_bottom - 1, int(high[with_lumen].max())) if len(with_lumen) else k
    while k <= last:
        count = min(at_a_time, last - k + 1)
        chosen = with_lumen[(high[with_lumen] >= k) & (low[with_lumen] < k + count)]
        if len(chosen):
            drawn = raster.occupancy(
                pieces.start[chosen],
                pieces.end[chosen],
                pieces.depth_um[chosen],
                pieces.drawn_um[chosen],
                grid.shape,
                grid.fine_um,
                k,
                count,
                pieces.weight[chosen] if weighted else None,
                looks_rule,
            )
            for number in range(count):
                cover = drawn.cover[number]
                looks = drawn.looks[number].reshape(-1)
                written = np.flatnonzero(cover.reshape(-1) | looks)
                if not len(written):
                    continue
                filled[k + number - grid.k_top] = len(written)
                pixels.append(written.astype(np.int32))
                bytes_of["cover"].append(cover.reshape(-1)[written])
                bytes_of["looks"].append(looks[written])
                if weighted:
                    bytes_of["moving"].append(drawn.moving[number].reshape(-1)[written])
                of_field = cover[margin : margin + in_field, margin : margin + in_field]
                _raise_lumen(lumen, in_slab, of_field, k + number)
            del drawn, cover, looks
        k += count

    def joined(parts: list[np.ndarray], kind: type) -> np.ndarray:
        return _locked(np.concatenate(parts) if parts else np.zeros(0, dtype=kind))

    offsets = _locked(np.concatenate([[0], np.cumsum(filled)]))
    cells = _Cells(
        side,
        offsets,
        joined(pixels, np.int32),
        joined(bytes_of["cover"], np.uint8),
        joined(bytes_of["moving"], np.uint8) if weighted else None,
        joined(bytes_of["looks"], np.uint8),
    )
    return cells, lumen
