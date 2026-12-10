"""The surfaces between the layers of one retina as the OCTA instrument reads them, and the
bounds of the slabs that a device cuts between them.

A device does not show the retina as a whole. It projects the part between two surfaces,
a slab, into one picture, and its software says where each slab begins and ends: at a
surface, or so many micrometres above or below one. :class:`Surfaces` gives the depth of
every surface at any place, and :func:`slab_bounds` the top and the bottom of a slab by
the rule of a preset.

    surfaces = from_layer_grid(layer_grid)             # the layer file of a network
    surfaces = flat({"ILM": 0.0, "IPL_INL": 111.0, "OPL_ONL": 181.0})
    surfaces.boundary("IPL_INL", x_mm, y_mm)           # um below the inner limiting membrane
    top, bottom = slab_bounds(surfaces, rule, x_mm, y_mm)

There are two makers. :func:`from_layer_grid` takes the arrays of the layer file of a
network in the exchange format (:mod:`~vivarium_eye_vessels.retina.interchange`): the
surfaces on a grid over field and margin, between whose points a depth is interpolated
bilinearly. :func:`flat` gives surfaces that lie at one depth everywhere, for tests and
for a network that comes without a layer file. Nothing else makes surfaces: the inner
surface of an eye depends on the vessels of the field, and only the layer file of the
network has it.

The names of the surfaces (``SURFACES``), from the inside: ``ILM``, the inner surface,
which lies at the inner limiting membrane of the layer model (depth 0) and above it
where a wide vessel rises out of a thin retina; the borders of the inner layers
``NFL_GCL``, ``GCL_IPL``, ``IPL_INL``, ``INL_OPL`` and ``OPL_ONL``; ``HFL_ONL`` between
Henle's fibres and the outer nuclear layer; the external limiting membrane ``ELM``; the
ellipsoid zone ``EZ``; ``RPE``, the surface that a device fits to the pigment epithelium;
Bruch's membrane ``BM``. Two more follow from these by the older rule of the Zeiss
software: ``ZEISS_OPL`` lies 110 um above ``RPE``, and ``ZEISS_IPL`` lies below the inner
surface by 0.7 of the thickness from ``ILM`` to ``ZEISS_OPL``. Where the inner surface
lies at depth 0, as in the layer file of every field that the package builds, that is
0.7 of the depth of ``ZEISS_OPL``.

Places are mm in the frame of the growth engine (fovea at the origin, disc at positive
x, +y superior). Depths are um below the inner limiting membrane of the layer model at
the same place, and negative above it. No reflectance of a layer is read.
"""

from __future__ import annotations

import hashlib
import math
from collections.abc import Mapping
from numbers import Real
from typing import TYPE_CHECKING, Any

import numpy as np

if TYPE_CHECKING:
    from vivarium_eye_vessels.octa.presets import Noise, SlabRule

# The surfaces that a layer file holds, with the names of their arrays, from the inside.
_ARRAYS: dict[str, str] = {
    "ILM": "z_ilm",
    "NFL_GCL": "z_nfl_gcl",
    "GCL_IPL": "z_gcl_ipl",
    "IPL_INL": "z_ipl_inl",
    "INL_OPL": "z_inl_opl",
    "OPL_ONL": "z_opl_onl",
    "HFL_ONL": "z_hfl_onl",
    "ELM": "z_elm",
    "EZ": "z_ez",
    "RPE": "z_rpe",
    "BM": "z_bm",
}
# The older rule of the Zeiss software, which its maker prints for the sister device of
# the PLEX Elite 9000 (CIRRUS HD-OCT User Manual, Models 500, 5000, 2660021159751 Rev. A
# 2015-08, pages 7-25 to 7-28) and which print gives for the PLEX Elite 9000 itself under
# its Review Software v1.6.0.21130 (Hong et al. 2020, doi:10.1111/aos.14327) and under
# "v1.7 (Native seg)" (Kleerekooper et al. 2020, doi:10.3389/fneur.2020.604049): the
# outer plexiform surface lies this far above the surface fitted to the pigment
# epithelium, and the inner plexiform surface below the inner surface by this share of
# the thickness from the inner surface to that one. The manual of the PLEX Elite 9000
# was not seen. Whether the real pictures behind the PLEX Elite presets were cut by this
# rule is not established: the evidence of the presets says what is known of it.
_ZEISS_OPL_ABOVE_RPE_UM = 110.0
_ZEISS_IPL_SHARE = 0.7
# The surfaces of the rule, each with the surfaces of a layer file that it follows from.
_FOLLOWS_FROM: dict[str, tuple[str, ...]] = {
    "ZEISS_OPL": ("RPE",),
    "ZEISS_IPL": ("ILM", "RPE"),
}

SURFACES: tuple[str, ...] = (*_ARRAYS, *_FOLLOWS_FROM)

# The surfaces without which the slabs of the presets and the depth axis of a scene
# cannot be made. A layer file from before the exchange format had ``z_ilm`` and ``z_bm``
# lacks those two, and its ``z_rpe`` is Bruch's membrane.
_NEEDED = ("ILM", "IPL_INL", "INL_OPL", "OPL_ONL", "RPE", "BM")

_UM_PER_MM = 1000.0
# A place that lies no further than this outside a layer grid, mm, is taken to lie on its
# edge: what rounding can make of a coordinate on the edge.
_ON_THE_EDGE_MM = 1e-6


class Surfaces:
    """The surfaces between the layers of one retina: the depth of each at any place.

    Made by :func:`from_layer_grid` or by :func:`flat`, and never changed afterwards. It
    need not have every surface of ``SURFACES``: flat surfaces have those that they were
    given, and a layer grid may come without the surfaces that the instrument does not
    read. Asking for one that is not there raises ``ValueError``.
    """

    def __init__(
        self,
        depths_um: Mapping[str, float | np.ndarray],
        x_mm: np.ndarray | None = None,
        y_mm: np.ndarray | None = None,
    ) -> None:
        """``depths_um`` holds one depth per surface: a number, or with the coordinates
        ``x_mm`` and ``y_mm`` of a grid an array ``[j, i]`` of the depths at ``(x_mm[i],
        y_mm[j])``. The two makers check what they are given; this does not."""
        self._depths = {name: depths_um[name] for name in _ARRAYS if name in depths_um}
        self._x, self._y = x_mm, y_mm

    def boundary(
        self, name: str, x_mm: np.ndarray | float, y_mm: np.ndarray | float
    ) -> np.ndarray:
        """Depth of the surface ``name`` at places, um below the inner limiting membrane
        of the layer model.

        ``x_mm`` and ``y_mm`` are numbers or arrays that broadcast together, and the
        result has their common shape. Between the points of a layer grid the depth is
        interpolated bilinearly. ``ValueError`` is raised for a name that these surfaces
        do not have, and for a place outside the layer grid, where no depth is known.
        """
        if not isinstance(name, str) or name not in SURFACES:
            raise ValueError(
                f"Unknown surface {name!r}. surfaces.SURFACES has: {list(SURFACES)}."
            )
        of_file = _FOLLOWS_FROM.get(name, (name,))
        if any(needed not in self._depths for needed in of_file):
            reason = "" if of_file == (name,) else f", which follows from {_listed(of_file)}"
            raise ValueError(
                f"These surfaces have no {name!r}{reason}; they have: {self._names()}."
            )
        x, y = np.broadcast_arrays(
            np.asarray(x_mm, dtype=float), np.asarray(y_mm, dtype=float)
        )
        if name not in _FOLLOWS_FROM:
            return self._interpolated(self._depths[name], x, y)
        outer = self._interpolated(self._depths["RPE"], x, y) - _ZEISS_OPL_ABOVE_RPE_UM
        if name == "ZEISS_OPL":
            return outer
        inner = self._interpolated(self._depths["ILM"], x, y)
        return inner + _ZEISS_IPL_SHARE * (outer - inner)

    def describe(self) -> dict[str, Any]:
        """What tells these surfaces from others, in the plain values that a JSON file
        holds: ``kind`` ("flat" or "layer grid"), the names of the ``surfaces`` they
        have, under ``depths_um`` the least and the greatest depth of each, under
        ``grid`` the first and the last coordinate of the layer grid in mm and the
        number of its points along y and along x (None for flat surfaces), and a
        ``digest`` of all their numbers.

        Two surfaces with the same digest have the same depth at every place.
        """
        on_grid = self._x is not None
        digest = hashlib.sha256(b"layer grid" if on_grid else b"flat")
        for coordinates in (self._x, self._y) if on_grid else ():
            digest.update(np.ascontiguousarray(coordinates, dtype=np.float64).tobytes())
        for name, depth in self._depths.items():
            digest.update(name.encode())
            digest.update(np.ascontiguousarray(depth, dtype=np.float64).tobytes())
        everywhere = np.meshgrid(self._x, self._y) if on_grid else (0.0, 0.0)
        ranges = {}
        for name in self._names():
            depth = self.boundary(name, *everywhere)
            ranges[name] = [float(depth.min()), float(depth.max())]
        grid = None
        if on_grid:
            grid = {
                "x_mm": [float(self._x[0]), float(self._x[-1])],
                "y_mm": [float(self._y[0]), float(self._y[-1])],
                "points": [len(self._y), len(self._x)],
            }
        return {
            "kind": "layer grid" if on_grid else "flat",
            "surfaces": self._names(),
            "depths_um": ranges,
            "grid": grid,
            "digest": digest.hexdigest(),
        }

    def _names(self) -> list[str]:
        """The surfaces that are to be had here, in the order of ``SURFACES``."""
        return [
            name
            for name in SURFACES
            if all(needed in self._depths for needed in _FOLLOWS_FROM.get(name, (name,)))
        ]

    def _interpolated(
        self, depth: float | np.ndarray, x: np.ndarray, y: np.ndarray
    ) -> np.ndarray:
        """One surface at places: its constant, or its array interpolated bilinearly."""
        if self._x is None:
            return np.full(x.shape, depth)
        column, across = _grid_step(self._x, x, "x")
        row, along = _grid_step(self._y, y, "y")
        beyond, above = column + 1, row + 1
        # in this form a grid point gets its own depth to the last digit
        here = (1.0 - across) * depth[row, column] + across * depth[row, beyond]
        there = (1.0 - across) * depth[above, column] + across * depth[above, beyond]
        return np.asarray((1.0 - along) * here + along * there)


def _listed(names: tuple[str, ...]) -> str:
    """Names of surfaces as a message gives them: 'ILM' and 'RPE'."""
    return " and ".join(repr(name) for name in names)


def _grid_step(
    grid: np.ndarray, places: np.ndarray, axis: str
) -> tuple[np.ndarray, np.ndarray]:
    """For places along one axis of a grid: the number of the grid step that each lies
    in, and how far through that step it lies, from 0 at its first point to 1 at its
    second. A place outside the grid raises ``ValueError``."""
    inside = (places >= grid[0] - _ON_THE_EDGE_MM) & (places <= grid[-1] + _ON_THE_EDGE_MM)
    if not inside.all():
        strays = places[~inside]
        raise ValueError(
            f"The layer grid reaches from {axis} = {grid[0]} to {grid[-1]} mm; "
            f"{strays.size} of {places.size} places lie outside it, the first at {axis} = "
            f"{strays.flat[0]}. A surface has no depth there."
        )
    places = np.clip(places, grid[0], grid[-1])
    step = np.clip(np.searchsorted(grid, places, side="right") - 1, 0, len(grid) - 2)
    return step, (places - grid[step]) / (grid[step + 1] - grid[step])


def from_layer_grid(grid: Mapping[str, np.ndarray]) -> Surfaces:
    """The surfaces of the layer grid of a network: the arrays of the file
    ``PREFIX_layers.npz`` of the exchange format, as ``retina.interchange.load`` returns
    them.

    ``grid`` holds the coordinates ``x`` and ``y`` of the grid points (mm, rising) and
    for every surface an array of its depth in mm, ``array[j, i]`` at ``(x[i], y[j])``.
    At a grid point a surface has the depth of the file, and between grid points it is
    bilinear. The arrays are copied: what happens to ``grid`` later does not reach the
    surfaces.

    ``ValueError`` names what is wrong with a grid: one of the arrays ``z_ilm``,
    ``z_ipl_inl``, ``z_inl_opl``, ``z_opl_onl``, ``z_rpe`` and ``z_bm`` is missing;
    coordinates do not rise; an array has another shape than the grid; a depth is not
    finite. The other five surfaces of the format may be missing, and are then not to
    be had from these surfaces. Arrays that the instrument does not know are ignored.
    """
    if not isinstance(grid, Mapping):
        raise ValueError(
            "A layer grid is a dict of arrays; this one is of the type "
            f"{type(grid).__name__}."
        )
    needed = ("x", "y", *(_ARRAYS[name] for name in _NEEDED))
    missing = [array for array in needed if array not in grid]
    if missing:
        raise ValueError(
            f"The layer grid lacks {missing}: the instrument reads {list(needed)} of a "
            "layer file. A file without 'z_ilm' and 'z_bm' is of before the exchange "
            "format had the two, and its 'z_rpe' is Bruch's membrane."
        )
    axes = {}
    for axis in ("x", "y"):
        values = _numbers(grid[axis], axis)
        if values.ndim != 1 or len(values) < 2 or not (np.diff(values) > 0).all():
            raise ValueError(
                f"{axis!r} of the layer grid, of the shape {values.shape}, is not the "
                "coordinates of grid points: numbers of mm along one axis, two or more, "
                "each greater than the one before."
            )
        axes[axis] = values
    shape = (len(axes["y"]), len(axes["x"]))
    depths_um = {}
    for name, array in _ARRAYS.items():
        if array not in grid:
            continue
        depth_mm = _numbers(grid[array], array)
        if depth_mm.shape != shape:
            raise ValueError(
                f"{array!r} of the layer grid has the shape {depth_mm.shape}; a surface "
                f"has the shape {shape}: one depth for every y, then for every x."
            )
        depths_um[name] = _UM_PER_MM * depth_mm
    return Surfaces(depths_um, axes["x"], axes["y"])


def _numbers(values: Any, array: str) -> np.ndarray:
    """An array of a layer grid as finite numbers of the type float64, in a copy, or a
    ``ValueError`` that names the array."""
    values = np.asarray(values)
    if values.dtype.kind not in "fiu":
        raise ValueError(
            f"{array!r} of the layer grid is of the type {values.dtype}; it is an array "
            "of numbers."
        )
    values = values.astype(np.float64)
    if not np.isfinite(values).all():
        raise ValueError(
            f"{array!r} of the layer grid is not finite at "
            f"{int((~np.isfinite(values)).sum())} of its {values.size} points; a surface "
            "has a depth everywhere in field and margin."
        )
    return values


def flat(depths_um: Mapping[str, float]) -> Surfaces:
    """Surfaces that lie at one depth everywhere: ``depths_um`` gives the depth of each
    in um below the inner limiting membrane, by its name.

    For tests, and for a network that comes without a layer file. The surfaces have the
    names that they are given and the two of the Zeiss rule, which follow from them and
    cannot be given: ``ZEISS_OPL`` with ``RPE``, and ``ZEISS_IPL`` with ``RPE`` and
    ``ILM``, the inner surface that its share is counted from. A name that ``SURFACES``
    does not have and a depth that is no finite number raise ``ValueError``.
    """
    if not isinstance(depths_um, Mapping) or not depths_um:
        raise ValueError(
            "Flat surfaces are made of a dict with the depth in um of every surface by "
            f"its name, like {{'ILM': 0.0, 'IPL_INL': 111.0}}; got {depths_um!r}."
        )
    unknown = [name for name in depths_um if name not in _ARRAYS]
    if unknown:
        follow = [name for name in unknown if name in _FOLLOWS_FROM]
        needed = tuple(
            name for name in _ARRAYS if any(name in _FOLLOWS_FROM[made] for made in follow)
        )
        hint = f" {follow} follow from {_listed(needed)} and are not given." if follow else ""
        raise ValueError(
            f"Flat surfaces cannot be given {unknown}; a depth is given for: "
            f"{list(_ARRAYS)}.{hint}"
        )
    for name, depth in depths_um.items():
        if not _is_finite_number(depth):
            raise ValueError(
                f"The depth of the surface {name!r} is a finite number of um; got "
                f"{depth!r}."
            )
    return Surfaces({name: float(depth) for name, depth in depths_um.items()})


def _is_finite_number(value: Any) -> bool:
    """Whether a value is a number, which a truth value is not, and finite."""
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def slab_bounds(
    surfaces: Surfaces,
    rule: SlabRule | Noise,
    x_mm: np.ndarray | float,
    y_mm: np.ndarray | float,
) -> tuple[np.ndarray, np.ndarray]:
    """Top and bottom of a slab at places, um below the inner limiting membrane of the
    layer model.

    ``rule`` says where the slab begins and where it ends, each as a surface and an
    offset in um that is added downward: a slab rule of a preset, or one of its noise
    zones, which has the same two bounds. Where the rule would put the bottom above the
    top, as in the foveal pit, the bottom is put at the top and the slab has no
    thickness there. A slab from ``ILM`` begins at the inner surface of the layer file.
    """
    (upper, upper_offset), (lower, lower_offset) = rule.top, rule.bottom
    top = surfaces.boundary(upper, x_mm, y_mm) + upper_offset
    bottom = surfaces.boundary(lower, x_mm, y_mm) + lower_offset
    return top, np.maximum(bottom, top)
