"""Vessel networks as node tables: generation, segments, voxel volumes, files and a summary.

The functions here work on the node table that
:func:`vivarium_eye_vessels.retina.geometry.vessel_nodes` returns (one row per vessel node;
see the package docstring) and need no simulation framework:

    nodes = generate(11)                       # one eye, grown to completion
    summary(nodes)                             # total length, counts, caliber range
    volume = to_volume(nodes)                  # (2, 500, 500, 50) lumen fraction per voxel
    save_network(nodes, "eye11.parquet")       # plus eye11.json with seed, parameters, units
    nodes = load_network("eye11.parquet")

Lengths are in mm, flows in mm^2 of tissue supplied and times in days of development.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from importlib import metadata as importlib_metadata
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from vivarium_eye_vessels.retina import (
    VESSEL_TYPE_NAMES,
    VESSEL_TYPES,
    geometry,
    plexus,
)

NODE_DTYPES: dict[str, type] = {
    "x": np.float64,
    "y": np.float64,
    "z": np.float64,
    "parent": np.int64,
    "radius": np.float64,
    "vtype": np.int64,
    "layer": np.int64,
    "link": np.int64,
    "flow": np.float64,
    "site": np.int64,
}

UNITS: dict[str, str] = {
    "x, y, z": "mm; the fovea is the origin, the optic disc lies nasal to it at positive x "
    "(a right eye as a fundus photograph shows it) and +y is superior",
    "radius": "mm, lumen radius of the segment from the parent node to the node",
    "flow": "mm^2 of tissue supplied downstream of the segment (1 unit is the demand of "
    "1 mm^2 of mid-peripheral retina)",
    "time": "days of development",
}

# An 18 mm square centred on the fovea, which contains the 60 degree field of a fundus
# camera, 1.8 mm deep: 36 um voxels at the default shape.
DEFAULT_VOLUME_SHAPE: tuple[int, int, int] = (500, 500, 50)
DEFAULT_VOLUME_EXTENT: tuple[tuple[float, float], ...] = (
    (-9.0, 9.0),
    (-9.0, 9.0),
    (-0.9, 0.9),
)

# Sample points of a voxel volume handled at a time: bounds the memory it takes to make
# one, whatever its resolution.
POINTS_PER_BATCH = 1_000_000

# What stands for the version of the package where it is run without an installation.
NO_VERSION = "unknown"


# ----------------------------------------------------------------------------
# generation
# ----------------------------------------------------------------------------
def generate(
    seed: int, params: dict | None = None, geometry_params: dict | None = None
) -> pd.DataFrame:
    """Grow one eye to completion and return its vessels as a node table.

    ``seed`` is a whole number from 0 up. ``params`` and ``geometry_params`` override
    entries of ``plexus.PARAMS`` and ``geometry.GEOMETRY_PARAMS``; a name that these do
    not have is an error, raised before anything is grown. The same seed and parameters
    always give the same eye.
    """
    geometry.parameters(geometry_params)
    state = plexus.run(seed, params)
    return vessel_network(state, seed, geometry_params)


def vessel_network(
    state: dict, seed: int | None = None, geometry_params: dict | None = None
) -> pd.DataFrame:
    """The node table of a growth state, with its provenance in ``attrs["metadata"]``."""
    nodes = geometry.vessel_nodes(state, geometry_params)
    nodes.attrs["metadata"] = provenance(state, seed, geometry_params)
    return nodes


def provenance(
    state: dict, seed: int | None = None, geometry_params: dict | None = None
) -> dict[str, Any]:
    """What it takes to reproduce the network of a growth state, and how old it is."""
    return {
        "seed": seed,
        "step": int(state["step"]),
        "developmental_time_days": float(state["time_days"]),
        "development_complete": bool(state["done"]),
        "plexus_parameters": dict(state["params"]),
        "geometry_parameters": geometry.parameters(geometry_params),
        "package_version": package_version(),
    }


def empty_network(anatomy: dict | None = None) -> pd.DataFrame:
    """A node table without vessels, with the landmarks of ``anatomy`` if there is one
    (:func:`vivarium_eye_vessels.retina.geometry.landmarks`)."""
    nodes = pd.DataFrame(
        {name: np.empty(0, dtype=dtype) for name, dtype in NODE_DTYPES.items()}
    )
    nodes.attrs["stats"] = {}
    if anatomy is not None:
        nodes.attrs["anat"] = geometry.landmarks(anatomy)
    return nodes


def package_version() -> str:
    """The version of the package that its installation records, ``NO_VERSION`` where
    the package is not installed. It is the version of the code that is running only
    where :func:`runs_as_installed` says so."""
    try:
        return importlib_metadata.version("vivarium_eye_vessels")
    except importlib_metadata.PackageNotFoundError:
        return NO_VERSION


def runs_as_installed() -> bool:
    """Whether the code that is running is the code that :func:`package_version` names.

    True where this module is one of the files that the installation of the package
    put in place. False where the package was installed in place (in development
    mode), where another copy of its source is run than the installed one, and where
    it is not installed: a version that is recorded then was recorded when the
    installation was made, and the code may have changed since.
    """
    try:
        distribution = importlib_metadata.distribution("vivarium_eye_vessels")
    except importlib_metadata.PackageNotFoundError:
        return False
    here = Path(__file__).resolve()
    return any(
        file.name == here.name and Path(distribution.locate_file(file)).resolve() == here
        for file in distribution.files or ()
    )


# ----------------------------------------------------------------------------
# segments and summary
# ----------------------------------------------------------------------------
def segments(nodes: pd.DataFrame) -> pd.DataFrame:
    """One row per vessel segment, which runs from a node's parent to the node.

    Columns: ``node`` and ``parent`` (ids of the downstream and the upstream end),
    ``x0, y0, z0`` (upstream end, mm), ``x1, y1, z1`` (downstream end, mm), ``length``
    (mm), ``radius`` (lumen radius, mm), ``vtype`` (1 artery, 2 vein) and ``flow`` (mm^2
    of tissue supplied; NaN for a table without flows).
    """
    parent = nodes["parent"].to_numpy()
    has_parent = parent >= 0
    upstream_row = nodes.index.get_indexer(parent[has_parent])
    if (upstream_row < 0).any():
        raise ValueError("The node table names parents that are not among its nodes.")
    position = np.column_stack(
        [
            nodes["x"].to_numpy(dtype=float),
            nodes["y"].to_numpy(dtype=float),
            nodes["z"].to_numpy(dtype=float) if "z" in nodes else np.zeros(len(nodes)),
        ]
    )
    upstream, downstream = position[upstream_row], position[has_parent]
    flow = (
        nodes["flow"].to_numpy(dtype=float)
        if "flow" in nodes
        else np.full(len(nodes), np.nan)
    )
    return pd.DataFrame(
        {
            "node": nodes.index.to_numpy()[has_parent],
            "parent": parent[has_parent],
            "x0": upstream[:, 0],
            "y0": upstream[:, 1],
            "z0": upstream[:, 2],
            "x1": downstream[:, 0],
            "y1": downstream[:, 1],
            "z1": downstream[:, 2],
            "length": np.linalg.norm(downstream - upstream, axis=1),
            "radius": nodes["radius"].to_numpy(dtype=float)[has_parent],
            "vtype": nodes["vtype"].to_numpy()[has_parent],
            "flow": flow[has_parent],
        }
    )


def summary(nodes: pd.DataFrame) -> dict[str, Any]:
    """Size of a network: counts, vessel length (mm) and the range of lumen radii (mm)."""
    table = segments(nodes)
    parent = nodes["parent"].to_numpy()
    children = np.bincount(nodes.index.get_indexer(parent[parent >= 0]), minlength=len(nodes))
    result: dict[str, Any] = {
        "nodes": int(len(nodes)),
        "segments": int(len(table)),
        "roots": int((parent < 0).sum()),
        "branch_points": int((children >= 2).sum()),
        "terminals": int(((children == 0) & (parent >= 0)).sum()),
        "length_mm": float(table["length"].sum()),
    }
    for vessel_type, name in VESSEL_TYPE_NAMES.items():
        of_type = table["vtype"].to_numpy() == vessel_type
        result[f"{name}_segments"] = int(of_type.sum())
        result[f"{name}_length_mm"] = float(table["length"].to_numpy()[of_type].sum())
    radius = table["radius"].to_numpy()
    result["min_radius_mm"] = float(radius.min()) if len(radius) else None
    result["max_radius_mm"] = float(radius.max()) if len(radius) else None
    return result


# ----------------------------------------------------------------------------
# voxel volume
# ----------------------------------------------------------------------------
def to_volume(
    nodes: pd.DataFrame,
    shape: Sequence[int] = DEFAULT_VOLUME_SHAPE,
    extent: Sequence[Sequence[float]] = DEFAULT_VOLUME_EXTENT,
    samples_per_voxel: float = 3.0,
) -> np.ndarray:
    """Voxel volume of the vessel lumen, one channel per vessel type.

    Returns a float32 array of shape ``(2, nx, ny, nz)``. Channel 0 holds the arteries
    and channel 1 the veins; ``volume[c, i, j, k]`` is the fraction of voxel (i, j, k)
    that lies inside the lumen of vessels of that type, from 0 to 1. Within a channel
    axis 0 runs along x, axis 1 along y and axis 2 along z.

    ``extent`` is the physical block the volume covers, in mm:
    ``((x_min, x_max), (y_min, y_max), (z_min, z_max))``. A voxel therefore measures
    ``(max - min) / n`` along each axis; vessels outside the block are left out. The
    default block is an 18 mm square centred on the fovea, 1.8 mm deep, which gives
    36 um voxels at the default shape of 500 x 500 x 50.

    Every segment is a cylinder of its lumen radius. Its volume is shared equally among
    points spread along its axis and across its cross-section, ``samples_per_voxel`` of
    them per voxel edge, and every point adds its share to the voxel it falls in. Where
    vessels of one type overlap (at branch points and bends) the fraction is capped at
    1. With the default of 3 the volume holds the lumen of an eye to within about 1 %,
    and that of a single vessel several voxels wide to within 2 %. The points are many
    where voxels are much smaller than the vessels; they are handled in batches, so
    that fine volumes cost time rather than memory.
    """
    shape, bounds = volume_block(shape, extent)
    if samples_per_voxel <= 0:
        raise ValueError("samples_per_voxel must be positive.")
    voxel = (bounds[:, 1] - bounds[:, 0]) / np.array(shape)

    table = segments(nodes)
    start = table[["x0", "y0", "z0"]].to_numpy()
    end = table[["x1", "y1", "z1"]].to_numpy()
    radius = table["radius"].to_numpy()
    reach = radius[:, None]
    in_block = (
        (np.maximum(start, end) + reach >= bounds[:, 0])
        & (np.minimum(start, end) - reach <= bounds[:, 1])
    ).all(axis=1)
    usable = in_block & (table["length"].to_numpy() > 0) & (radius > 0)

    volume = np.zeros((len(VESSEL_TYPES), *shape), dtype=np.float32)
    for channel, vessel_type in enumerate(VESSEL_TYPES):
        chosen = usable & (table["vtype"].to_numpy() == vessel_type)
        filled = volume[channel].reshape(-1)
        batches = _lumen_samples(
            (start[chosen] - bounds[:, 0]) / voxel,
            (end[chosen] - bounds[:, 0]) / voxel,
            radius[chosen],
            voxel,
            1.0 / samples_per_voxel,
        )
        for points, share in batches:
            cell = np.floor(points).astype(np.int64)
            inside = ((cell >= 0) & (cell < np.array(shape))).all(axis=1)
            flat = np.ravel_multi_index(tuple(cell[inside].T), shape)
            occupied, position = np.unique(flat, return_inverse=True)
            lumen = np.bincount(position, weights=share[inside], minlength=len(occupied))
            filled[occupied] += lumen / voxel.prod()
        np.minimum(filled, 1.0, out=filled)
    return volume


def volume_block(
    shape: Sequence[int], extent: Sequence[Sequence[float]]
) -> tuple[tuple[int, int, int], np.ndarray]:
    """The voxel counts and the bounds of a volume in mm as :func:`to_volume` takes
    them, or an error that says what is wrong with them."""
    try:
        counts = np.asarray(shape, dtype=float)
    except (TypeError, ValueError):
        counts = np.empty(0)
    if counts.shape != (3,) or not ((counts >= 1) & (counts == np.floor(counts))).all():
        raise ValueError(f"shape must be three positive voxel counts, got {shape}.")
    try:
        bounds = np.asarray(extent, dtype=float)
    except (TypeError, ValueError):
        bounds = np.empty(0)
    if bounds.shape != (3, 2) or not (bounds[:, 1] > bounds[:, 0]).all():
        raise ValueError(f"extent must be three (min, max) pairs in mm, got {extent}.")
    nx, ny, nz = (int(count) for count in counts)
    return (nx, ny, nz), bounds


def _lumen_samples(
    start: np.ndarray, end: np.ndarray, radius: np.ndarray, voxel: np.ndarray, step: float
) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """Batches of points that fill cylinders, and the lumen volume each point stands for.

    ``start`` and ``end`` are the ends of the cylinders' axes in voxel edges from the
    corner of the block, and so are the points; ``radius`` and the volumes are in mm
    and mm^3. Neighbouring points are at most ``step`` voxel edges apart, along the
    axis and across the lumen.
    """
    if len(start) == 0:
        return
    axis = end - start
    direction = axis * voxel
    length = np.linalg.norm(direction, axis=1)
    direction /= length[:, None]
    # two unit vectors that span the cross-section: one horizontal, one completing the frame
    horizontal = np.column_stack([-direction[:, 1], direction[:, 0], np.zeros(len(axis))])
    norm = np.linalg.norm(horizontal, axis=1)
    along_z = norm < 1e-9
    horizontal[along_z] = (1.0, 0.0, 0.0)
    norm[along_z] = 1.0
    horizontal /= norm[:, None]
    upright = np.cross(direction, horizontal)
    # the same two radii of the lumen measured in voxel edges, which may differ by axis
    across = radius[:, None, None] * np.stack([horizontal, upright], axis=1) / voxel

    pieces = np.maximum(np.ceil(np.linalg.norm(axis, axis=1) / step), 1).astype(np.int64)
    rows = 2 * np.maximum(np.ceil(np.linalg.norm(across, axis=2) / step), 1).astype(np.int64)
    segment = np.repeat(np.arange(len(axis)), pieces)
    first = np.cumsum(pieces) - pieces
    fraction = (np.arange(len(segment)) - first[segment] + 0.5) / pieces[segment]
    center = start[segment] + fraction[:, None] * axis[segment]
    slab = np.pi * radius**2 * length / pieces

    for layout in np.unique(rows, axis=0):
        lattice = _disc_lattice(int(layout[0]), int(layout[1]))
        samples = np.flatnonzero((rows[segment] == layout).all(axis=1))
        batches = int(np.ceil(len(samples) * len(lattice) / POINTS_PER_BATCH))
        for batch in np.array_split(samples, max(batches, 1)):
            of = segment[batch]
            offset = (
                lattice[None, :, :1] * across[of, None, 0, :]
                + lattice[None, :, 1:] * across[of, None, 1, :]
            )
            points = (center[batch, None, :] + offset).reshape(-1, 3)
            yield points, np.repeat(slab[of] / len(lattice), len(lattice))


def _disc_lattice(rows_first: int, rows_second: int) -> np.ndarray:
    """Points of a regular lattice inside the unit disc, each standing for an equal area.

    With an even number of rows each way the lattice mirrors itself in both axes and
    has no point on either, so a vessel that runs exactly along a boundary between
    voxels is shared evenly between them.
    """
    first = (np.arange(rows_first) + 0.5) * 2 / rows_first - 1
    second = (np.arange(rows_second) + 0.5) * 2 / rows_second - 1
    lattice = np.stack(np.meshgrid(first, second, indexing="ij"), axis=-1).reshape(-1, 2)
    return lattice[(lattice**2).sum(axis=1) <= 1.0]


def save_volume(
    volume: np.ndarray,
    path: str | Path,
    extent: Sequence[Sequence[float]] = DEFAULT_VOLUME_EXTENT,
    metadata: dict | None = None,
) -> Path:
    """Write a volume from :func:`to_volume` as a compressed ``.npz`` file.

    The file holds the arrays ``artery`` and ``vein`` (lumen fraction per voxel, axes
    x, y, z), ``extent`` (mm, one (min, max) row per axis), ``voxel_size`` (mm per axis)
    and ``metadata`` (a JSON string). ``extent`` must be the one the volume was made with.
    """
    path = Path(path)
    if path.suffix != ".npz":
        path = path.with_name(path.name + ".npz")
    bounds = np.asarray(extent, dtype=float)
    channels = {VESSEL_TYPE_NAMES[vt]: volume[i] for i, vt in enumerate(VESSEL_TYPES)}
    np.savez_compressed(
        path,
        **channels,
        extent=bounds,
        voxel_size=(bounds[:, 1] - bounds[:, 0]) / np.array(volume.shape[1:]),
        metadata=json.dumps(_jsonable({"units": "mm", **(metadata or {})})),
    )
    return path


def load_volume(path: str | Path) -> tuple[np.ndarray, dict[str, Any]]:
    """Read a file written by :func:`save_volume`.

    Returns the volume, shape ``(2, nx, ny, nz)`` with arteries first, and a dict with its
    ``extent``, its ``voxel_size`` and the ``metadata`` it was saved with.
    """
    with np.load(Path(path)) as data:
        volume = np.stack([data[VESSEL_TYPE_NAMES[vt]] for vt in VESSEL_TYPES])
        details = {
            "extent": data["extent"],
            "voxel_size": data["voxel_size"],
            "metadata": json.loads(str(data["metadata"])),
        }
    return volume, details


# ----------------------------------------------------------------------------
# files
# ----------------------------------------------------------------------------
def save_network(
    nodes: pd.DataFrame, path: str | Path, metadata: dict | None = None
) -> tuple[Path, Path]:
    """Write a node table and, next to it, a JSON file that describes it.

    ``path`` ends in ``.parquet`` or in ``.csv``, optionally compressed (``.csv.gz``,
    ``.csv.bz2``). The description goes to the same name with the suffix ``.json`` and
    holds the provenance the table carries in ``attrs["metadata"]`` (seed, parameters,
    developmental time, package version; see :func:`provenance`), the entries of
    ``metadata``, the units, the landmarks and traits of the eye under ``"anatomy"``
    and a summary of the network. Returns the two paths.
    """
    table_path = Path(path)
    description_path = _description_path(table_path)
    table = nodes.rename_axis("node").reset_index()
    table.attrs = {}
    if table_path.suffix == ".parquet":
        table.to_parquet(table_path, index=False)
    else:
        table.to_csv(table_path, index=False)
    description = {
        "table": table_path.name,
        **nodes.attrs.get("metadata", {}),
        **(metadata or {}),
        "units": UNITS,
        "anatomy": nodes.attrs.get("anat"),
        "geometry_stats": nodes.attrs.get("stats"),
        "summary": summary(nodes),
    }
    # a table that was loaded carries the name of the file it was read from
    description["table"] = table_path.name
    with open(description_path, "w") as f:
        json.dump(_jsonable(description), f, indent=2)
    return table_path, description_path


def load_network(path: str | Path) -> pd.DataFrame:
    """Read a node table written by :func:`save_network`.

    Its description, if the file is there, is restored to ``attrs``: all of it under
    ``"metadata"``, and the landmarks and geometry statistics under ``"anat"`` and
    ``"stats"``, where a freshly generated table has them.
    """
    table_path = Path(path)
    description_path = _description_path(table_path)
    if table_path.suffix == ".parquet":
        table = pd.read_parquet(table_path)
    else:
        table = pd.read_csv(table_path)
    nodes = table.set_index("node").rename_axis(None)
    nodes.attrs = {}
    if description_path.exists():
        with open(description_path) as f:
            description = json.load(f)
        nodes.attrs["metadata"] = description
        nodes.attrs["anat"] = description.get("anatomy")
        nodes.attrs["stats"] = description.get("geometry_stats")
    return nodes


def _description_path(table_path: Path) -> Path:
    name = table_path.name
    if name.endswith(".parquet"):
        stem = name[: -len(".parquet")]
    elif ".csv" in name:
        stem = name[: name.rindex(".csv")]
    else:
        raise ValueError(f"A node table is a .parquet or a .csv file, got {name}.")
    return table_path.with_name(stem + ".json")


def _jsonable(value: Any) -> Any:
    """``value`` with numpy scalars and arrays, tuples and paths in their JSON forms."""
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, Path):
        return str(value)
    return value
