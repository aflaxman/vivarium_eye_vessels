"""What would the presets' own depth rules do with the intermediate bed?

The panel cuts slabs by bed label (superficial = beds 0, 1; deep = beds 2, 3).  The presets cut
by depth: Triton between IPL/INL + 15.6 um, Zeiss at 0.7 x (RPE - 110 um).  For the two designs
that wrote their layers as maps (mesh, units) this prints the share of the lumen length of
each bed that lies above the preset's boundary in the design's own layers; and for every
network the same in the instrument's flat layer model.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "instrument"))
sys.path.insert(0, str(HERE))
import numpy as np
from scipy import ndimage
import interchange as ix
import octa_instrument as oi
import panel_slabs

DESIGN = HERE.parents[2]
NETS = {
    "mesh2001": DESIGN / "mesh/networks/2001_fovea3", "mesh57": DESIGN / "mesh/networks/57_fovea3",
    "units2001": DESIGN / "units/networks/2001_fovea3mm", "units57": DESIGN / "units/networks/57_fovea3mm",
    "growth2001": DESIGN / "growth/networks/2001_fovea3", "growth57": DESIGN / "growth/networks/57_fovea3",
    "standin2001": DESIGN / "standin/eye2001_3mm", "standin2003": DESIGN / "standin/eye2003_3mm",
}


def at(grid, gx, gy, x, y):
    """Bilinear value of a map given on axes gx (columns) and gy (rows)."""
    col = np.interp(x, gx, np.arange(len(gx)))
    row = np.interp(y, gy, np.arange(len(gy))) if gy[0] < gy[-1] else np.interp(-y, -gy, np.arange(len(gy)))
    return ndimage.map_coordinates(grid, [row, col], order=1, mode="nearest")


for name, prefix in NETS.items():
    nodes, segments, meta = ix.load(prefix)
    s = panel_slabs.lumen_samples(nodes, segments)
    inside = (np.abs(s["x"]) <= 1.5) & (np.abs(s["y"]) <= 1.5)
    own = None
    path = Path(f"{prefix}_layers.npz")
    if path.exists():
        z = np.load(path)
        if "z_ipl_inl" in z.files:  # units: boundary depths
            scale = 1000.0 if float(np.nanmax(z["z_rpe"])) < 5 else 1.0
            ipl_inl = scale * at(z["z_ipl_inl"], z["x"], z["y"], s["x"], s["y"])
            rpe = scale * at(z["z_rpe"], z["x"], z["y"], s["x"], s["y"])
            how = f"own layers (boundaries, factor {scale:g} to um; z_rpe taken as the RPE)"
        else:  # mesh: depth of the outer boundary of seven layers (its designer's summary says so)
            scale = 1000.0 if float(np.nanmax(z["pr"])) < 5 else 1.0
            monotone = bool(np.all(z["ipl"] >= z["gcl"]) and np.all(z["gcl"] >= z["nfl"]) and np.all(z["pr"] >= z["onl"]))
            if not monotone:
                raise ValueError("mesh layers are not boundary depths")
            ipl_inl = scale * at(z["ipl"], z["x"], z["y"], s["x"], s["y"])
            rpe = scale * at(z["pr"], z["x"], z["y"], s["x"], s["y"]) - 20.0
            how = f"own layers (outer boundaries, factor {scale:g} to um; RPE taken 20 um above the outer boundary of the last layer)"
        own = {"triton_3mm": ipl_inl + 15.6, "plex_3mm": 0.7 * (rpe - 110.0)}
        print(f"== {name}: {how}; median IPL/INL {np.median(ipl_inl[inside]):.0f} um, RPE {np.median(rpe[inside]):.0f} um")
    else:
        print(f"== {name}: no layer file")
    flat = oi.LayerModel()
    rules = {"triton_3mm": flat.boundary("IPL_INL", s["x"], s["y"]) + 15.6, "plex_3mm": flat.boundary("ZEISS_IPL", s["x"], s["y"])}
    for preset in ("triton_3mm", "plex_3mm"):
        row = []
        for bed in (1, 2, 3):
            pick = inside & (s["bed"] == bed)
            total = s["length"][pick].sum()
            share_flat = s["length"][pick & (s["z"] < rules[preset])].sum() / total
            share_own = s["length"][pick & (s["z"] < own[preset])].sum() / total if own else float("nan")
            row.append(f"bed {bed}: own layers {share_own:.3f}, flat layers {share_flat:.3f}")
        print(f"   {preset:11s} share of length above the preset's boundary (in its superficial slab):  " + ";  ".join(row))
