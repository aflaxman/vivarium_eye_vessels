"""Interchange format, version 0, for the three-dimensional vessels of one field of one eye,
and one fixed crude instrument, so that pictures of different designs can be compared.

A network is two tables and a description:

    PREFIX_nodes.parquet     index: node id. Columns x, y (mm; fovea at the origin, optic disc at
                             positive x, +y superior) and depth (mm below the inner limiting
                             membrane at that place).
    PREFIX_segments.parquet  one row per straight piece of vessel between two nodes. Columns
                             a, b (node ids), radius (mm, of the lumen), kind (1 artery, 2 vein,
                             3 capillary), bed (0 capillaries of the nerve fibre layer,
                             1 superficial, 2 intermediate, 3 deep, 4 a vessel that connects
                             beds), flow (mm^3 per second, positive from a to b; NaN where it is
                             not solved) and speed (mm per second, mean over the lumen; NaN
                             where it is not solved).
    PREFIX.json              seed, field (centre, side, margin, all mm), landmarks of the eye,
                             the outline of the avascular zone of the capillaries, and whatever
                             the maker wants to record.

The crude instrument (render) is deliberately fixed: a Gaussian beam, the saturating overlap law
of a decorrelation signal, speckle, a noise floor, one sample per 3/304 mm. It is not the
instrument model; it exists so that every design is looked at through the same glass.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage

ARTERY, VEIN, CAPILLARY = 1, 2, 3
NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP, CONNECTING = 0, 1, 2, 3, 4
SLABS = {
    "superficial": (NFL_BED, SUPERFICIAL),
    "intermediate": (INTERMEDIATE,),
    "deep": (DEEP,),
    "deep_complex": (INTERMEDIATE, DEEP),
    "all": (NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP, CONNECTING),
}
FINE_UM = 2.0  # pixel of the fine canvas
BEAM_FWHM_UM = 12.0
OVERLAP_B = 0.32


def save(prefix: str | Path, nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict) -> None:
    prefix = Path(prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    required_nodes, required_segments = {"x", "y", "depth"}, {"a", "b", "radius", "kind", "bed"}
    if not required_nodes <= set(nodes.columns) or not required_segments <= set(segments.columns):
        raise ValueError("A network needs nodes x, y, depth and segments a, b, radius, kind, bed.")
    for column in ("flow", "speed"):
        if column not in segments:
            segments = segments.assign(**{column: np.nan})
    nodes.to_parquet(f"{prefix}_nodes.parquet")
    segments.to_parquet(f"{prefix}_segments.parquet")
    Path(f"{prefix}.json").write_text(json.dumps(meta, indent=1, default=float) + "\n")


def load(prefix: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    return nodes, segments, json.loads(Path(f"{prefix}.json").read_text())


def lumen_map(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    centre: tuple[float, float] = (0.0, 0.0),
    side: float = 3.0,
    beds: tuple[int, ...] = SLABS["all"],
    include_connecting: bool = True,
) -> np.ndarray:
    """Fraction of each fine pixel (2 um) that is lumen of the chosen beds: 0 or 1."""
    fine = int(round(1000.0 * side / FINE_UM))
    chosen = segments[segments["bed"].isin(beds + ((CONNECTING,) if include_connecting else ()))]
    xa, ya = nodes["x"].reindex(chosen["a"]).to_numpy(), nodes["y"].reindex(chosen["a"]).to_numpy()
    xb, yb = nodes["x"].reindex(chosen["b"]).to_numpy(), nodes["y"].reindex(chosen["b"]).to_numpy()
    left, top = centre[0] - side / 2, centre[1] + side / 2
    canvas = Image.new("L", (fine, fine), 0)
    draw = ImageDraw.Draw(canvas)
    order = np.argsort(chosen["radius"].to_numpy())
    radius = chosen["radius"].to_numpy()
    for i in order:
        u0, v0 = (xa[i] - left) / side * fine - 0.5, (top - ya[i]) / side * fine - 0.5
        u1, v1 = (xb[i] - left) / side * fine - 0.5, (top - yb[i]) / side * fine - 0.5
        if max(u0, u1) < -60 or min(u0, u1) > fine + 60 or max(v0, v1) < -60 or min(v0, v1) > fine + 60:
            continue
        wide = max(1, int(round(2000.0 * radius[i] / FINE_UM)))
        draw.line([(u0, v0), (u1, v1)], fill=255, width=wide)
        if wide >= 3:
            draw.ellipse((u1 - wide / 2, v1 - wide / 2, u1 + wide / 2, v1 + wide / 2), fill=255)
    return np.asarray(canvas, dtype=np.float32) / 255.0


def render(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    slab: str = "superficial",
    centre: tuple[float, float] = (0.0, 0.0),
    side: float = 3.0,
    pixels: int = 304,
    seed: int = 0,
    noise: bool = True,
) -> np.ndarray:
    """The slab through the crude instrument, as an 8-bit image of pixels x pixels."""
    lumen = lumen_map(nodes, segments, centre, side, SLABS[slab])
    sigma = BEAM_FWHM_UM / 2.355 / FINE_UM
    overlap = np.clip(ndimage.gaussian_filter(lumen, sigma), 0.0, 1.0)
    signal = overlap / (OVERLAP_B * (1.0 - overlap) + overlap + 1e-9)
    fine = signal.shape[0]
    index = ((np.arange(pixels) + 0.5) * fine / pixels).astype(int)
    sampled = signal[np.ix_(index, index)]
    if not noise:
        return np.round(255 * sampled).astype(np.uint8)
    rng = np.random.default_rng(seed)
    speckle = rng.gamma(6.0, 1 / 6.0, sampled.shape)
    floor = np.clip(rng.normal(0.07, 0.03, sampled.shape), 0.0, None)
    image = np.clip((sampled * speckle + floor) / 1.15, 0.0, 1.0) ** 0.85
    return np.round(255 * image).astype(np.uint8)


def length_per_area(
    nodes: pd.DataFrame, segments: pd.DataFrame, centre: tuple[float, float], side: float
) -> pd.DataFrame:
    """Vessel length (mm per mm^2 of field) by bed and kind, counting segments by midpoint."""
    xa, ya = nodes["x"].reindex(segments["a"]).to_numpy(), nodes["y"].reindex(segments["a"]).to_numpy()
    xb, yb = nodes["x"].reindex(segments["b"]).to_numpy(), nodes["y"].reindex(segments["b"]).to_numpy()
    da = nodes["depth"].reindex(segments["a"]).to_numpy()
    db = nodes["depth"].reindex(segments["b"]).to_numpy()
    length = np.sqrt((xa - xb) ** 2 + (ya - yb) ** 2 + (da - db) ** 2)
    inside = (np.abs((xa + xb) / 2 - centre[0]) <= side / 2) & (np.abs((ya + yb) / 2 - centre[1]) <= side / 2)
    table = segments.assign(length=length)[inside]
    return (table.groupby(["bed", "kind"])["length"].sum() / side**2).rename("mm_per_mm2").reset_index()
