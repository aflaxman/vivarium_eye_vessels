"""The tube fields of arm N of experiment 3D-1 (protocol, 2.8; amendment A7).

    table = table_of(eyes)                    # one row a piece of the training eyes
    planes = surface_planes(eyes)             # one depth for each layer surface
    nodes, segments, meta, layers, counts = make_field(7001, table, targets(table), planes)
    write_network(prefix, nodes, segments, meta, layers)

A tube field uses nothing of an eye's network but the table of pieces (kind, bed,
calibre, the two end depths, length, length in the field) and one depth for each layer
surface. It has no wiring, no pit, no avascular zone and no layer that bends. It is
written as a network in the form the eyes have, so that the volume maker and the truth
raster read it as they read an eye. Runs under the instrument's Python.

Assumed, made up for the test and marked so in the protocol: the shape of a tube (a chain
of pieces of 10 um that turns by a normal step of 4 degrees in the plane and is straight
in depth), its length (exponential, mean 150 um, cut to 30 to 600 um) and the 50 um of
depth after which it ends.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import places

for _path in (places.VOLUMES_CODE, places.TRUTH_CODE):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
import tubes  # noqa: E402

PIECE_UM = 10.0
TURN_DEG = 4.0
MEAN_LENGTH_UM = 150.0
LENGTH_RANGE_UM = (30.0, 600.0)
MOST_DEPTH_UM = 50.0
LEAST_PIECE_UM = 1.0
SLOPE_BOUNDS_DEG = (10.0, 30.0, 60.0)
FIELD_MM, MARGIN_MM = 3.0, 0.4
DEPTH_OF_THE_SAMPLES_UM = places.SAMPLES * places.SAMPLE_UM
SURFACES = ("NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "RPE", "BM")
LAYER_ARRAYS = {
    "NFL_GCL": "z_nfl_gcl",
    "GCL_IPL": "z_gcl_ipl",
    "IPL_INL": "z_ipl_inl",
    "INL_OPL": "z_inl_opl",
    "OPL_ONL": "z_opl_onl",
    "RPE": "z_rpe",
    "BM": "z_bm",
}
GROUPS = tuple(
    (kinds, slope)
    for kinds in ("capillary", "wide")
    for slope in range(len(SLOPE_BOUNDS_DEG) + 1)
)
# What the protocol's own count gave (2.8), printed beside what is computed here.
BY_THE_COUNT = {
    "capillary_mm": 748.3,
    "capillary_shares": [0.622, 0.194, 0.128, 0.057],
    "wide_mm": 148.8,
    "wide_shares": [0.719, 0.116, 0.082, 0.083],
    "surfaces_um": [23.0, 71.4, 112.9, 149.8, 179.6, 311.4, 331.5],
    "class_voxels_of_a_training_eye": 117774,
}
TABLE_COLUMNS = (
    "eye",
    "kind",
    "bed",
    "calibre_um",
    "depth_a_um",
    "depth_b_um",
    "length_um",
    "length_in_field_um",
)


def table_of(eyes: dict[int, Any]) -> pd.DataFrame:
    """One row for every piece of the opened fields that has length in the field: its
    eye, kind, bed, calibre, the depths of its two ends, its length in space and its
    length in the field, all in um to a thousandth."""
    parts = []
    for number, eye in eyes.items():
        pieces, plane = tubes.of_scene(eye.scene)
        in_field = tubes.length_in_field_um(pieces, plane)
        keep = in_field > 0
        parts.append(
            pd.DataFrame(
                {
                    "eye": number,
                    "kind": pieces.kind[keep].astype(int),
                    "bed": pieces.bed[keep].astype(int),
                    "calibre_um": 2.0 * pieces.radius_um[keep],
                    "depth_a_um": pieces.a_um[keep, 2],
                    "depth_b_um": pieces.b_um[keep, 2],
                    "length_um": tubes.length_um(pieces)[keep],
                    "length_in_field_um": in_field[keep],
                }
            )
        )
    return pd.concat(parts, ignore_index=True).round(3)[list(TABLE_COLUMNS)]


def write_table(table: pd.DataFrame, path: str | Path) -> pd.DataFrame:
    """Write the table as gzipped text (no time in the file: the same table gives the
    same bytes) and return it as it is read back: the file is the table that every tube
    field is made from."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    text = table.to_csv(index=False, float_format="%.3f", lineterminator="\n")
    with open(path, "wb") as handle:
        with gzip.GzipFile(filename="", mode="wb", fileobj=handle, mtime=0) as packed:
            packed.write(text.encode())
    return pd.read_csv(path)


def slope_deg(table: pd.DataFrame) -> np.ndarray:
    """The angle of every piece against the plane, degrees: 0 level, 90 along the beam."""
    descent = np.abs(table["depth_b_um"].to_numpy() - table["depth_a_um"].to_numpy())
    length = np.maximum(table["length_um"].to_numpy(), 1e-9)
    return np.degrees(np.arcsin(np.clip(descent / length, 0.0, 1.0)))


def group_of(table: pd.DataFrame) -> np.ndarray:
    """The number of the group of every row in ``GROUPS``: capillaries, then arteries
    with veins, each in four classes of slope."""
    slope_class = np.searchsorted(
        np.asarray(SLOPE_BOUNDS_DEG), slope_deg(table), side="right"
    )
    wide = table["kind"].to_numpy() != 3
    return wide * (len(SLOPE_BOUNDS_DEG) + 1) + slope_class


def targets(table: pd.DataFrame) -> np.ndarray:
    """The length in the field that each group of a tube field is filled to, um: the
    mean over the fields of the table."""
    summed = np.bincount(
        group_of(table), weights=table["length_in_field_um"].to_numpy(), minlength=len(GROUPS)
    )
    return summed / table["eye"].nunique()


def surface_planes(eyes: dict[int, Any]) -> dict[str, float]:
    """For each layer surface the mean, over the opened fields, of the median depth of
    the surface at the A-scans of the field, um."""
    planes = {}
    for name in SURFACES:
        medians = []
        for eye in eyes.values():
            grid = eye.scene.grid
            x, y = np.meshgrid(grid.x_mm(), grid.y_mm())
            medians.append(float(np.median(eye.scene.surfaces.boundary(name, x, y))))
        planes[name] = round(float(np.mean(medians)), 3)
    return planes


def length_inside_um(a_mm: np.ndarray, b_mm: np.ndarray, length_um: np.ndarray) -> np.ndarray:
    """Length of every piece (ends ``a_mm`` and ``b_mm`` in the plane, (pieces, 2)) whose
    axis lies over the field and not over its margin."""
    half = FIELD_MM / 2.0
    enter, leave = np.zeros(len(a_mm)), np.ones(len(a_mm))
    along = b_mm - a_mm
    with np.errstate(all="ignore"):
        for axis in (0, 1):
            moving = along[:, axis] != 0
            first = np.where(moving, (-half - a_mm[:, axis]) / along[:, axis], -np.inf)
            second = np.where(moving, (half - a_mm[:, axis]) / along[:, axis], np.inf)
            inside = (a_mm[:, axis] >= -half) & (a_mm[:, axis] < half)
            enter = np.maximum(
                enter,
                np.where(
                    moving, np.minimum(first, second), np.where(inside, -np.inf, np.inf)
                ),
            )
            leave = np.minimum(
                leave,
                np.where(
                    moving, np.maximum(first, second), np.where(inside, np.inf, -np.inf)
                ),
            )
    return length_um * np.clip(leave - enter, 0.0, 1.0)


def tube(rng: np.random.Generator, row: Any, slope: float) -> dict[str, np.ndarray] | None:
    """One tube of the kind, calibre, slope and middle depth of a row of the table: its
    nodes (x and y in mm, depth in um), or None where no piece of it fits into the 16
    samples. The draws, in this order: start x, start y, first direction, up or down,
    length, the turns."""
    reach = FIELD_MM / 2.0 + MARGIN_MM
    start = rng.uniform(-reach, reach, size=2)
    heading = rng.uniform(0.0, 2.0 * np.pi)
    downward = 1.0 if rng.random() < 0.5 else -1.0
    length = float(np.clip(rng.exponential(MEAN_LENGTH_UM), *LENGTH_RANGE_UM))
    middle = 0.5 * (row.depth_a_um + row.depth_b_um)
    sine, cosine = np.sin(np.radians(slope)), np.cos(np.radians(slope))
    if sine > 0:
        room = 2.0 * min(middle, DEPTH_OF_THE_SAMPLES_UM - middle)
        length = min(length, MOST_DEPTH_UM / sine, max(room, 0.0) / sine)
    elif not 0.0 <= middle <= DEPTH_OF_THE_SAMPLES_UM:
        length = 0.0
    count = int(length // PIECE_UM)
    piece = PIECE_UM
    if count == 0:
        if length < LEAST_PIECE_UM:
            return None
        count, piece = 1, length
    turns = np.radians(TURN_DEG) * rng.standard_normal(count - 1)
    headings = heading + np.concatenate([[0.0], np.cumsum(turns)])
    steps = piece * cosine / 1000.0 * np.column_stack([np.cos(headings), np.sin(headings)])
    plane = np.vstack([start, start + np.cumsum(steps, axis=0)])
    depth = middle + downward * piece * sine * (np.arange(count + 1) - count / 2.0)
    return {"xy_mm": plane, "depth_um": depth, "piece_um": np.full(count, piece)}


def make_field(
    number: int, table: pd.DataFrame, target_um: np.ndarray, planes: dict[str, float]
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray], dict[str, Any]]:
    """Tube field ``number``: nodes, segments, description and layer arrays of a network
    in the form the eyes have, and counts of what was made. Tubes are added group by
    group until the length in the field of each group is its target. The generator is
    ``numpy.random.default_rng([number, 0])``."""
    rng = np.random.default_rng([number, 0])
    groups, slopes = group_of(table), slope_deg(table)
    xs, ys, zs, a, b, radius, kind, bed = [], [], [], [], [], [], [], []
    made_um, tubes_made, without_a_piece, nodes_so_far = [], [], [], 0
    for group in range(len(GROUPS)):
        rows = np.flatnonzero(groups == group)
        total, count, none = 0.0, 0, 0
        if len(rows) and target_um[group] > 0:
            weight = table["length_in_field_um"].to_numpy()[rows]
            chance = np.cumsum(weight / weight.sum())
            while total < target_um[group]:
                pick = rows[min(int(np.searchsorted(chance, rng.random())), len(rows) - 1)]
                row = table.iloc[pick]
                drawn = tube(rng, row, slopes[pick])
                if drawn is None:
                    none += 1
                    continue
                points = len(drawn["depth_um"])
                total += float(
                    length_inside_um(
                        drawn["xy_mm"][:-1], drawn["xy_mm"][1:], drawn["piece_um"]
                    ).sum()
                )
                xs.append(drawn["xy_mm"][:, 0])
                ys.append(drawn["xy_mm"][:, 1])
                zs.append(drawn["depth_um"] / 1000.0)
                first = nodes_so_far + np.arange(points - 1)
                a.append(first)
                b.append(first + 1)
                radius.append(np.full(points - 1, row.calibre_um / 2000.0))
                kind.append(np.full(points - 1, int(row.kind), dtype=np.int8))
                bed.append(np.full(points - 1, int(row.bed), dtype=np.int8))
                nodes_so_far += points
                count += 1
        made_um.append(round(total, 1))
        tubes_made.append(count)
        without_a_piece.append(none)
    nodes = pd.DataFrame(
        {
            "x": np.concatenate(xs),
            "y": np.concatenate(ys),
            "depth": np.concatenate(zs),
            "pressure": np.nan,
        }
    )
    nodes.index.name = "node"
    kinds = np.concatenate(kind)
    segments = pd.DataFrame(
        {
            "a": np.concatenate(a).astype(np.int64),
            "b": np.concatenate(b).astype(np.int64),
            "radius": np.concatenate(radius),
            "kind": kinds,
            "bed": np.concatenate(bed),
            "flow": np.nan,
            "speed": np.nan,
        }
    )
    meta = {
        "what": (
            f"tube field {number} of arm N of experiment 3D-1 (protocol, 2.8): random tubes "
            "with the kinds, calibres, slopes and depths of the pieces of the training "
            "eyes; no wiring, no pit, no avascular zone, flat layers"
        ),
        "seed": int(number),
        "field": {"centre": [0.0, 0.0], "side": FIELD_MM, "margin": MARGIN_MM},
        "anat": {"fovea": [0.0, 0.0]},
        "built": {"flow_solved": False},
    }
    side = np.round(np.linspace(-2.9, 2.9, 291), 6)
    layers: dict[str, np.ndarray] = {"x": side, "y": side}
    layers["z_ilm"] = np.zeros((len(side), len(side)))
    for name, array in LAYER_ARRAYS.items():
        layers[array] = np.full((len(side), len(side)), planes[name] / 1000.0)
    counts = {
        "groups": [f"{kinds_name}, slope class {slope}" for kinds_name, slope in GROUPS],
        "target_mm": [round(value / 1000.0, 2) for value in target_um],
        "made_mm": [round(value / 1000.0, 2) for value in made_um],
        "tubes": tubes_made,
        "draws_without_a_piece": without_a_piece,
        "pieces": int(len(segments)),
        "nodes": int(len(nodes)),
    }
    return nodes, segments, meta, layers, counts


def write_network(
    prefix: str | Path,
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    layers: dict[str, np.ndarray],
) -> None:
    """The four files of a network, as the eyes have them."""
    prefix = str(prefix)
    Path(prefix).parent.mkdir(parents=True, exist_ok=True)
    nodes.to_parquet(prefix + "_nodes.parquet")
    segments.to_parquet(prefix + "_segments.parquet")
    np.savez_compressed(prefix + "_layers.npz", **layers)
    with open(prefix + ".json", "w") as handle:
        json.dump(meta, handle, indent=1, sort_keys=True)


def summary(table: pd.DataFrame, target_um: np.ndarray, planes: dict[str, float]) -> dict:
    """What the protocol asks the maker to print beside its own count (2.8)."""
    half = len(GROUPS) // 2
    capillary, wide = target_um[:half], target_um[half:]
    return {
        "rows": int(len(table)),
        "fields": sorted(int(eye) for eye in table["eye"].unique()),
        "capillary_mm": round(float(capillary.sum()) / 1000.0, 1),
        "capillary_shares": [round(float(v), 3) for v in capillary / capillary.sum()],
        "wide_mm": round(float(wide.sum()) / 1000.0, 1),
        "wide_shares": [round(float(v), 3) for v in wide / wide.sum()],
        "surfaces_um": [round(planes[name], 1) for name in SURFACES],
        "by_the_protocols_count": BY_THE_COUNT,
    }
