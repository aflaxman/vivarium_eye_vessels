"""Shared reading for the checks of the voxel truth: a simulated prototype network as a
scene of the instrument. Nothing real is read."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
NETWORKS = HERE.parents[3] / "octa" / "round3" / "combined" / "networks"

from vivarium_eye_vessels.octa import presets, scene  # noqa: E402


def prefix_of(eye: int, field: str = "3mm") -> str:
    return str(NETWORKS / f"eye{eye}_{field}_fovea")


def read_tables(prefix: str) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], Any]:
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    return scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)


def read_scene(prefix: str, preset: str) -> Any:
    nodes, segments, meta, surfaces = read_tables(prefix)
    return scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[preset])
