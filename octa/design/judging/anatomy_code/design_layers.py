"""The layer boundaries that each design gives for a field: depth (mm below the inner limiting
membrane) of the outer border of the nerve fibre layer (nfl), ganglion cell layer (gcl), inner
plexiform (ipl), inner nuclear (inl) and outer plexiform layer (opl).

mesh and units write them on a grid beside each network (PREFIX_layers.npz); growth gives a
closed form (its Layers class, copied unchanged into the judge's work folder when the networks
were snapshot). These are parts of the designs, not of their measuring code.
"""

from __future__ import annotations

import pickle
import sys
from typing import Callable

import numpy as np
from scipy.interpolate import RegularGridInterpolator

from paths import NETWORKS, WORK

KEYS = {
    "mesh": {"nfl": "nfl", "gcl": "gcl", "ipl": "ipl", "inl": "inl", "opl": "opl"},
    "units": {"nfl": "z_nfl_gcl", "gcl": "z_gcl_ipl", "ipl": "z_ipl_inl", "inl": "z_inl_opl", "opl": "z_opl_onl"},
}


def seed_of(name: str) -> int:
    return int(name.rsplit("_", 1)[1])


def anatomy_of(seed: int) -> dict:
    """state["anat"] of an eye that the judge grew (build_cache.py)."""
    with open(WORK / "build" / "cache_shared" / f"eye{seed}.pkl", "rb") as handle:
        state, _ = pickle.load(handle)
    return state["anat"]


def boundaries(design: str, name: str) -> Callable[[np.ndarray, np.ndarray], dict[str, np.ndarray]]:
    if design in KEYS:
        z = np.load(f"{NETWORKS[design][name]}_layers.npz")
        x, y = z["x"], z["y"]
        tables = {key: RegularGridInterpolator((y, x), z[source].astype(float), bounds_error=False, fill_value=np.nan) for key, source in KEYS[design].items()}

        def from_grid(px: np.ndarray, py: np.ndarray) -> dict[str, np.ndarray]:
            points = np.column_stack([np.ravel(py), np.ravel(px)])
            return {key: table(points).reshape(np.shape(px)) for key, table in tables.items()}

        return from_grid
    if design == "growth":
        model_dir = str(WORK / "growth_model")
        if model_dir not in sys.path:
            sys.path.insert(0, model_dir)
        import layers as growth_layers  # noqa: PLC0415  (the copy of the design's model)

        model = growth_layers.Layers(anatomy_of(seed_of(name)), seed_of(name))

        def from_model(px: np.ndarray, py: np.ndarray) -> dict[str, np.ndarray]:
            b = model.boundaries(np.ravel(np.asarray(px, float)), np.ravel(np.asarray(py, float)))
            return {key: np.asarray(b[key]).reshape(np.shape(px)) for key in ("nfl", "gcl", "ipl", "inl", "opl")}

        return from_model
    raise ValueError(design)
