"""The layer model of each capillary design as surfaces over the field, and the slab rule of the panel.
One rule for both instrument prototypes:

    a piece of vessel belongs to the slab between whose two surfaces it lies, the surfaces being the
    device's slab boundaries laid on the layer model of the capillary design that made the network.

    Triton (Li 2018, Table 1):  superficial  ILM + 2.6 um  to  IPL/INL + 15.6 um
                                deep         IPL/INL + 15.6 um  to  IPL/INL + 70.2 um
    Zeiss (PLEX Elite):         superficial  ILM  to  F x (RPE - 110 um)
                                deep         F x (RPE - 110 um)  to  RPE - 110 um,      F = 0.6

The Triton rule is the one both prototypes state (physics: TRITON_SLABS; export: Preset.slab_rule).
For the Zeiss both prototypes state F = 0.7 (Lei 2017, Durbin 2017). On the layer models of these
networks F = 0.7 puts the deep capillary bed of five of the six networks ABOVE the surface over most
of the field (scripts/where_beds_fall_rings.out: 5 %, 100 %, 89 %, 78 %, 72 % and 69 % of its length
would lie in the superficial slab), so the deep slab would show almost no vessels. The panel uses the
other published form of the same rule, F = 0.6 (Kim 2016, Cirrus prototype): the deep slab then holds
83 to 100 % of the deep bed, the superficial slab 99.6 to 100 % of the intermediate bed, and what the
deep slab loses is the deep bed round the foveal pit (units and growth networks: inside about 0.7 mm).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

D = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
WORK = D / "judging_instrument/panel_work"
DESIGNS = ("mesh", "units", "growth")
EYES = (2001, 57)
NETWORK = {
    ("mesh", 2001): D / "mesh/networks/2001_fovea3",
    ("mesh", 57): D / "mesh/networks/57_fovea3",
    ("units", 2001): D / "units/networks/2001_fovea3mm",
    ("units", 57): D / "units/networks/57_fovea3mm",
    ("growth", 2001): D / "growth/networks/2001_fovea3",
    ("growth", 57): D / "growth/networks/57_fovea3",
}
LAYER_FILE = {
    ("mesh", 2001): D / "mesh/networks/2001_fovea3_layers.npz",
    ("mesh", 57): D / "mesh/networks/57_fovea3_layers.npz",
    ("units", 2001): D / "units/networks/2001_fovea3mm_layers.npz",
    ("units", 57): D / "units/networks/57_fovea3mm_layers.npz",
    ("growth", 2001): WORK / "layers/growth_2001_layers.npz",  # made by make_growth_layers.py from the design's own class
    ("growth", 57): WORK / "layers/growth_57_layers.npz",
}
# name here -> name in the file of each design
KEYS = {
    "mesh": {"nfl_gcl": "nfl", "gcl_ipl": "gcl", "ipl_inl": "ipl", "inl_opl": "inl", "opl_onl": "opl", "elm": "onl", "rpe": "pr"},
    "units": {"nfl_gcl": "z_nfl_gcl", "gcl_ipl": "z_gcl_ipl", "ipl_inl": "z_ipl_inl", "inl_opl": "z_inl_opl", "opl_onl": "z_opl_onl", "rpe": "z_rpe"},
    "growth": {"nfl_gcl": "z_nfl_gcl", "gcl_ipl": "z_gcl_ipl", "ipl_inl": "z_ipl_inl", "inl_opl": "z_inl_opl", "opl_onl": "z_opl_onl", "rpe": "z_rpe"},
}
ZEISS_FRACTION = 0.6
SLAB_RULE_TEXT = {
    "triton": "superficial: ILM + 2.6 um to IPL/INL + 15.6 um; deep: IPL/INL + 15.6 um to IPL/INL + 70.2 um (Li 2018, Table 1), on the layer model of the network's capillary design",
    "zeiss": "superficial: ILM to 0.6 x (RPE - 110 um); deep: 0.6 x (RPE - 110 um) to RPE - 110 um (the Zeiss rule with 0.6, Kim 2016, in place of 0.7), on the layer model of the network's capillary design",
}


def load_network(design: str, eye: int) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    prefix = NETWORK[(design, eye)]
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    return nodes, segments, json.loads(Path(f"{prefix}.json").read_text())


class DesignLayers:
    """Depth (mm below the inner limiting membrane) of the layer boundaries of one network's design."""

    def __init__(self, design: str, eye: int):
        self.design, self.eye = design, eye
        z = np.load(LAYER_FILE[(design, eye)], allow_pickle=False)
        self.x, self.y = z["x"].astype(float), z["y"].astype(float)
        self._surface = {}
        for name, key in KEYS[design].items():
            self._surface[name] = RegularGridInterpolator((self.y, self.x), z[key].astype(float), bounds_error=False, fill_value=None)
        self._lowered = None
        if "lowered" in z.files:  # growth: every bed and boundary below the superficial bed lies deeper under a wide vessel
            self._lowered = RegularGridInterpolator((z["ly"].astype(float), z["lx"].astype(float)), z["lowered"].astype(float), bounds_error=False, fill_value=0.0)
        self.names = tuple(self._surface)

    def _clamp(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return np.clip(x, self.x[0], self.x[-1]), np.clip(y, self.y[0], self.y[-1])

    def surface(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        x, y = np.broadcast_arrays(np.asarray(x_mm, dtype=float), np.asarray(y_mm, dtype=float))
        cx, cy = self._clamp(x, y)
        out = self._surface[name]((cy, cx))
        if self._lowered is not None and name != "nfl_gcl":
            out = out + self._lowered((y, x))
        return out

    def slab_surfaces(self, device: str, x_mm: np.ndarray, y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Top of the superficial slab, the surface between the two slabs, bottom of the deep slab (mm)."""
        if device == "triton":
            ipl_inl = self.surface("ipl_inl", x_mm, y_mm)
            top, middle, bottom = np.full_like(ipl_inl, 0.0026), ipl_inl + 0.0156, ipl_inl + 0.0702
        elif device == "zeiss":
            opl = self.surface("rpe", x_mm, y_mm) - 0.110
            top, middle, bottom = np.zeros_like(opl), ZEISS_FRACTION * opl, opl
        else:
            raise ValueError(device)
        middle = np.maximum(middle, top)
        return top, middle, np.maximum(bottom, middle)
