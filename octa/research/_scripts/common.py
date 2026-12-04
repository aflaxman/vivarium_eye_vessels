"""Shared helpers of the measurement scripts: cached eyes, fields, dense vessel samples.

Nothing here changes the repository; the eyes are those that grow_one.py grew and cached.
"""

from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, plexus

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
RESEARCH = HERE.parent
FIGURES = RESEARCH / "figures"
SEEDS = (2001, 2002, 2003, 2004, 2005, 2006)

GRID_MM = 0.010  # the 10 um grid of the task
SAMPLE_MM = 0.002  # spacing of the points that stand for a vessel centreline
DIAMETER_CLASSES_UM = ((0.0, 15.0), (15.0, 30.0), (30.0, 60.0), (60.0, np.inf))
CLASS_NAMES = ("lt15", "15to30", "30to60", "gt60")
TYPE_NAMES = {ARTERY: "artery", VEIN: "vein"}

# palette (dataviz skill, validated: red and blue pass all-pairs CVD and contrast on white)
ARTERY_COLOR = "#ec4647"
VEIN_COLOR = "#257de0"
INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
SEQUENTIAL_BLUE = (
    "#cce3fd",
    "#b6d5f8",
    "#9dc8f7",
    "#84b9f3",
    "#6aabf1",
    "#519ced",
    "#338ced",
    "#257de0",
    "#2370cd",
    "#1b64be",
    "#1757ac",
    "#0f4a96",
    "#0e3d7e",
)


def load(seed: int) -> tuple[dict[str, Any], pd.DataFrame]:
    """The cached growth state and node table of one eye."""
    with open(CACHE / f"state_{seed}.pkl", "rb") as f:
        state = pickle.load(f)
    with open(CACHE / f"nodes_{seed}.pkl", "rb") as f:
        stored = pickle.load(f)
    nodes = stored["nodes"]
    nodes.attrs = stored["attrs"]
    return state, nodes


def fields(anat: dict[str, Any]) -> dict[str, tuple[float, float, float]]:
    """The four fields of the task as (centre x, centre y, half side) in mm.

    Temporal is -x and superior +y (a right eye as a fundus photograph shows it), so the
    temporal-superior field is centred 6 mm from the fovea at 45 degrees between the two.
    """
    disc = np.asarray(anat["disc"], dtype=float)
    diagonal = 6.0 / np.sqrt(2.0)
    return {
        "fovea_3mm": (0.0, 0.0, 1.5),
        "fovea_6mm": (0.0, 0.0, 3.0),
        "disc_4p5mm": (float(disc[0]), float(disc[1]), 2.25),
        "temporal_superior_3mm": (-diagonal, diagonal, 1.5),
    }


FIELD_TITLES = {
    "fovea_3mm": "3 x 3 mm on the fovea",
    "fovea_6mm": "6 x 6 mm on the fovea",
    "disc_4p5mm": "4.5 x 4.5 mm on the disc",
    "temporal_superior_3mm": "3 x 3 mm, 6 mm temporal-superior",
}


def in_field(xy: np.ndarray, field: tuple[float, float, float]) -> np.ndarray:
    cx, cy, half = field
    return (np.abs(xy[:, 0] - cx) <= half) & (np.abs(xy[:, 1] - cy) <= half)


def grid(field: tuple[float, float, float], step: float = GRID_MM) -> tuple[np.ndarray, int]:
    """Centres of the cells of a square grid over a field: (n*n, 2) points and n."""
    cx, cy, half = field
    n = int(round(2 * half / step))
    offsets = (np.arange(n) + 0.5) * step - half
    gx, gy = np.meshgrid(cx + offsets, cy + offsets)
    return np.column_stack([gx.ravel(), gy.ravel()]), n


def node_arrays(nodes: pd.DataFrame) -> dict[str, np.ndarray]:
    """Columns of a node table as arrays, with the row of every node's parent."""
    parent_id = nodes["parent"].to_numpy()
    parent = np.where(parent_id >= 0, nodes.index.get_indexer(parent_id), -1).astype(np.int64)
    n = len(nodes)
    children = np.bincount(parent[parent >= 0], minlength=n)
    return dict(
        xy=nodes[["x", "y"]].to_numpy(dtype=float),
        parent=parent,
        children=children,
        radius=nodes["radius"].to_numpy(dtype=float),
        diameter_um=2000.0 * nodes["radius"].to_numpy(dtype=float),
        vtype=nodes["vtype"].to_numpy(dtype=int),
        flow=nodes["flow"].to_numpy(dtype=float),
        site=nodes["site"].to_numpy(dtype=np.int64),
        terminal=(children == 0) & (parent >= 0),
        branch=children >= 2,
    )


def dense_samples(a: dict[str, np.ndarray], step: float = SAMPLE_MM) -> dict[str, np.ndarray]:
    """Points along every segment, at most ``step`` apart, each standing for an equal
    piece of its segment (its length is ``weight``, mm)."""
    child = np.flatnonzero(a["parent"] >= 0)
    start, end = a["xy"][a["parent"][child]], a["xy"][child]
    length = np.hypot(*(end - start).T)
    pieces = np.maximum(np.ceil(length / step), 1).astype(np.int64)
    segment = np.repeat(np.arange(len(child)), pieces)
    first = np.cumsum(pieces) - pieces
    fraction = (np.arange(len(segment)) - first[segment] + 0.5) / pieces[segment]
    xy = start[segment] + fraction[:, None] * (end - start)[segment]
    return dict(
        xy=xy,
        weight=(length / pieces)[segment],
        diameter_um=a["diameter_um"][child][segment],
        vtype=a["vtype"][child][segment],
        node=child[segment],
    )


def trees_of(samples: dict[str, np.ndarray]) -> dict[str, cKDTree]:
    """KD-trees of the sample points: of all vessels, of the arteries and of the veins."""
    return {
        "any": cKDTree(samples["xy"]),
        "artery": cKDTree(samples["xy"][samples["vtype"] == ARTERY]),
        "vein": cKDTree(samples["xy"][samples["vtype"] == VEIN]),
    }


def faz_radius_towards(points: np.ndarray, anat: dict[str, Any]) -> np.ndarray:
    """Radius (mm) of the planned avascular zone of the eye in the direction of each point."""
    return plexus._faz_outline(np.asarray(points, dtype=float), anat["faz"])


def inside_faz(points: np.ndarray, anat: dict[str, Any]) -> np.ndarray:
    return np.hypot(points[:, 0], points[:, 1]) < faz_radius_towards(points, anat)


def spread(values: list[float] | np.ndarray) -> dict[str, float]:
    """Mean, standard deviation (ddof 1), smallest and largest of per-eye values."""
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return {"mean": float("nan"), "sd": float("nan"), "min": float("nan"), "max": float("nan"), "n": 0}
    return {
        "mean": float(v.mean()),
        "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
        "min": float(v.min()),
        "max": float(v.max()),
        "n": int(len(v)),
    }


def percentiles(values: np.ndarray) -> dict[str, float]:
    v = np.asarray(values, dtype=float)
    if len(v) == 0:
        return {name: float("nan") for name in ("p10", "median", "mean", "p90", "p99", "max", "min")}
    p10, p50, p90, p99 = np.percentile(v, [10, 50, 90, 99])
    return {
        "min": float(v.min()),
        "p10": float(p10),
        "median": float(p50),
        "mean": float(v.mean()),
        "p90": float(p90),
        "p99": float(p99),
        "max": float(v.max()),
    }
