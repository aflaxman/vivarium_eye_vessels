"""Shared tools of the engineering trial of the two OCTA instrument prototypes.

Nothing here changes a prototype. It holds
  - the list of networks of the three capillary designs and of the stand-ins,
  - one layer model read from each design's own layer description (GridLayers) with the method
    the thin-volume prototype asks of a layer model, boundary(name, x_mm, y_mm) in um,
  - the depth map that the export prototype needs instead (it takes two flat boundaries only),
  - wrappers that call each prototype as its own instructions say, and small helpers.

One prototype per process: both have modules called labels, channels, realdata.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
DESIGN = OCTA / "design"
ENG = DESIGN / "judging_instrument" / "engineering"
OUT = ENG / "out"
PHYSICS_PROTO = ENG / "physics" / "proto"  # my copies
EXPORT_PROTO = ENG / "export" / "proto"

NETWORKS = {
    # name: (design, prefix, kind of field)
    "mesh_fovea3": ("mesh", "mesh/networks/2001_fovea3", "fovea3"),
    "mesh_fovea3b": ("mesh", "mesh/networks/57_fovea3", "fovea3"),
    "mesh_fovea6": ("mesh", "mesh/networks/2001_fovea6", "fovea6"),
    "mesh_temporal3": ("mesh", "mesh/networks/2001_temporal_superior3", "temporal3"),
    "mesh_disc4p5": ("mesh", "mesh/networks/57_disc4p5", "disc4p5"),
    "units_fovea3": ("units", "units/networks/2001_fovea3mm", "fovea3"),
    "units_fovea3b": ("units", "units/networks/57_fovea3mm", "fovea3"),
    "units_fovea6": ("units", "units/networks/2001_fovea6mm", "fovea6"),
    "units_temporal3": ("units", "units/networks/2001_temporalsuperior3mm", "temporal3"),
    "units_disc4p5": ("units", "units/networks/57_disc4p5mm", "disc4p5"),
    "growth_fovea3": ("growth", "growth/networks/2001_fovea3", "fovea3"),
    "growth_fovea3b": ("growth", "growth/networks/57_fovea3", "fovea3"),
    "growth_fovea6": ("growth", "growth/networks/2001_fovea6", "fovea6"),
    "growth_temporal3": ("growth", "growth/networks/2001_temporal3", "temporal3"),
    "growth_disc4p5": ("growth", "growth/networks/57_disc4.5", "disc4p5"),
    "standin_fovea3": ("standin", "standin/eye2001_3mm", "fovea3"),
    "standin_fovea6": ("standin", "standin/eye2001_6mm", "fovea6"),
}
# the two prototypes name the same six presets differently in one case
PHYSICS_PRESET = {"angiovue_6mm": "angiovue_6mm_hd"}
EXPORT_PRESET = {"angiovue_6mm_hd": "angiovue_6mm"}
DEVICE = {"angiovue": "ANGIOVUE", "triton": "TRITON", "plex": "ZEISS"}


def load(name: str, raw: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """The tables of a network. For the growth design the depth of every node is given minus the
    node's own `lowered` (the local thickening of the retina under a wide vessel, by which that
    design pushes the beds down and which its layer object does not return), unless raw: then the
    layer object of design_layers would cut the slabs above those beds."""
    prefix = DESIGN / NETWORKS[name][1]
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    if not raw and "lowered" in nodes:
        nodes = nodes.copy()
        nodes["depth"] = nodes["depth"] - nodes["lowered"]
    return nodes, segments, json.loads(Path(f"{prefix}.json").read_text())


def peak_mb() -> float:
    """High-water mark of the resident memory of this process (MB)."""
    for line in open("/proc/self/status"):
        if line.startswith("VmHWM"):
            return float(line.split()[1]) / 1024.0
    return float("nan")


def now_mb() -> float:
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS"):
            return float(line.split()[1]) / 1024.0
    return float("nan")


def load_average() -> float:
    return float(open("/proc/loadavg").read().split()[0])


def available_mb() -> float:
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable"):
            return float(line.split()[1]) / 1024.0
    return float("nan")


def digest(*arrays: np.ndarray) -> str:
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(a)
        h.update(str(a.dtype).encode() + str(a.shape).encode() + a.tobytes())
    return h.hexdigest()[:16]


# ----------------------------------------------------------------------------- layers


class GridLayers:
    """Layer boundaries of one network on a regular grid, read from the capillary design's own
    layer description. boundary(name, x_mm, y_mm) -> depth in um below the inner limiting membrane,
    the one method the thin-volume prototype calls on a layer model (plus depths_um["BM"] for its
    outer volume and uniform_reflectance). Names as in that prototype's LAYER_ORDER.

    What the designs do not carry is filled in plainly: Henle's fibres are the inner quarter of
    the stretch from OPL/ONL to the ELM; ELM, EZ lie 60 and 35 um above the pigment epithelium
    where only that is given; Bruch's membrane 20 um below it."""

    uniform_reflectance = None

    def __init__(self, x: np.ndarray, y: np.ndarray, surfaces: dict[str, np.ndarray], source: str):
        self.x, self.y, self.source = np.asarray(x, float), np.asarray(y, float), source
        self.surfaces = {k: np.asarray(v, float) * 1000.0 for k, v in surfaces.items()}  # um; rows = y ascending
        s = self.surfaces
        if "ELM" not in s:
            s["ELM"] = np.maximum(s["RPE"] - 60.0, s["OPL_ONL"] + 20.0)
        if "EZ" not in s:
            s["EZ"] = np.maximum(s["RPE"] - 35.0, s["ELM"] + 10.0)
        s["HFL_ONL"] = s["OPL_ONL"] + 0.25 * (s["ELM"] - s["OPL_ONL"])
        s["BM"] = s["RPE"] + 20.0
        s["ILM"] = np.zeros_like(s["RPE"])
        self.depths_um = {k: float(np.median(v)) for k, v in s.items()}
        self.extra: dict = {}

    def _at(self, grid: np.ndarray, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        shape = np.broadcast(x_mm, y_mm).shape
        xx, yy = np.broadcast_to(x_mm, shape).astype(float), np.broadcast_to(y_mm, shape).astype(float)
        u = (xx - self.x[0]) / (self.x[1] - self.x[0])
        v = (yy - self.y[0]) / (self.y[1] - self.y[0])
        return ndimage.map_coordinates(grid, [v, u], order=1, mode="nearest")

    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        if name == "ZEISS_OPL":
            return self.boundary("RPE", x_mm, y_mm) - 110.0
        if name == "ZEISS_IPL":
            return 0.7 * self.boundary("ZEISS_OPL", x_mm, y_mm)
        return self._at(self.surfaces[name], x_mm, y_mm)


def design_layers(name: str, meta: dict) -> GridLayers:
    """The layer model that came with a network, as a GridLayers."""
    design, rel, _ = NETWORKS[name]
    prefix = DESIGN / rel
    if design == "mesh":  # depths of the outer border of each layer, mm
        z = np.load(f"{prefix}_layers.npz", allow_pickle=False)
        surfaces = {"NFL_GCL": z["nfl"], "GCL_IPL": z["gcl"], "IPL_INL": z["ipl"], "INL_OPL": z["inl"], "OPL_ONL": z["opl"], "ELM": z["onl"], "RPE": z["pr"]}
        return GridLayers(z["x"], z["y"], surfaces, "mesh layer file")
    if design == "units":
        z = np.load(f"{prefix}_layers.npz", allow_pickle=False)
        surfaces = {"NFL_GCL": z["z_nfl_gcl"], "GCL_IPL": z["z_gcl_ipl"], "IPL_INL": z["z_ipl_inl"], "INL_OPL": z["z_inl_opl"], "OPL_ONL": z["z_opl_onl"], "RPE": z["z_rpe"]}
        return GridLayers(z["x"], z["y"], surfaces, "units layer file")
    if design == "growth":  # the design's own Layers object, evaluated on a 25 um grid
        proto = str(DESIGN / "growth" / "proto")
        if proto not in sys.path:
            sys.path.append(proto)
        import layers as growth_layers  # noqa: the growth design's module
        from vivarium_eye_vessels.retina import plexus

        seed = int(meta["seed"])
        anat = dict(plexus.anatomy(np.random.default_rng(seed), plexus.parameters()))
        # the growth prototype calls a private function of the engine whose argument has changed since
        # (it passes anat["faz"] where the engine now takes anat): give it a zone that answers both
        anat["faz"] = {**anat["faz"], "faz": anat["faz"]}
        lay = growth_layers.Layers(anat, seed)
        cx, cy = meta["field"]["centre"]
        half = meta["field"]["side"] / 2 + 0.3
        x = np.arange(cx - half, cx + half + 1e-9, 0.025)
        y = np.arange(cy - half, cy + half + 1e-9, 0.025)
        xx, yy = np.meshgrid(x, y)
        b = lay.boundaries(xx.ravel(), yy.ravel())
        g = {k: np.asarray(b[k]).reshape(xx.shape) for k in ("nfl", "gcl", "ipl", "inl", "opl", "rpe")}
        surfaces = {"NFL_GCL": g["nfl"], "GCL_IPL": g["gcl"], "IPL_INL": g["ipl"], "INL_OPL": g["inl"], "OPL_ONL": g["opl"], "RPE": g["rpe"]}
        sys.path.remove(proto)
        sys.modules.pop("layers", None)  # the export prototype's and the growth design's modules must not meet
        return GridLayers(x, y, surfaces, "growth Layers(anat, seed)")
    raise ValueError(design)


# slab rules of the three devices as both designs state them (um): upper and lower boundary of the
# superficial slab and the lower boundary of the deep complex
def device_bounds(layers, device: str, x_mm: np.ndarray, y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    b = lambda n: layers.boundary(n, x_mm, y_mm)  # noqa: E731
    if device == "ANGIOVUE":
        top, mid, low = b("ILM"), b("IPL_INL") - 9.0, b("OPL_ONL") + 9.0
    elif device == "TRITON":
        top, mid, low = b("ILM") + 2.6, b("IPL_INL") + 15.6, b("IPL_INL") + 70.2
    elif device == "ZEISS":
        top, mid, low = b("ILM"), b("ZEISS_IPL"), b("ZEISS_OPL")
    else:
        raise ValueError(device)
    mid = np.maximum(mid, top)
    return top, mid, np.maximum(low, mid)


def flat_depth_nodes(nodes: pd.DataFrame, layers, device: str, flat=(0.091, 0.200)) -> pd.DataFrame:
    """A copy of the node table for the export prototype, which cuts slabs at two flat depths:
    every node's depth is mapped piecewise linearly so that the device's local slab boundaries
    land on those depths (above the superficial slab and below the deep complex the map keeps
    the distance to the nearest boundary). Positions are untouched."""
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    z = nodes["depth"].to_numpy(float) * 1000.0
    top, mid, low = device_bounds(layers, device, x, y)
    f0, f1 = 1000.0 * flat[0], 1000.0 * flat[1]
    upper = f0 * (z - top) / np.maximum(mid - top, 1e-6)
    middle = f0 + (f1 - f0) * (z - mid) / np.maximum(low - mid, 1e-6)
    out = np.where(z < mid, np.minimum(upper, f0 - 1e-3), np.where(z < low, np.minimum(middle, f1 - 1e-3), f1 + (z - low)))
    out = np.where(mid - top < 0.5, np.where(z < low, f0 + 1e-3, f1 + (z - low)), out)  # no superficial slab here (pit)
    copy = nodes[["x", "y"]].copy()
    copy["depth"] = out / 1000.0
    return copy


# ----------------------------------------------------------------------------- the prototypes


def physics_modules():
    if str(PHYSICS_PROTO) not in sys.path:
        sys.path.insert(0, str(PHYSICS_PROTO))
    import labels as lb
    import octa_instrument as oi

    return oi, lb


def export_modules():
    if str(EXPORT_PROTO) not in sys.path:
        sys.path.insert(0, str(EXPORT_PROTO))
    import instrument as oi
    import labels as lb
    import randomise as rz

    return oi, lb, rz


def physics_layers(oi, name: str, meta: dict, how: str):
    """how: 'design' = the network's own layer description; 'standin' = the designer's own
    flat layers with a pit inside the avascular zone (measure_render.standin_layers)."""
    if how == "design" and NETWORKS[name][0] != "standin":
        return design_layers(name, meta)
    radius = min(r for _, r in meta["avascular_zone_outline_deg_mm"])
    return oi.LayerModel(pit_radii_mm=(0.75 * radius, 0.98 * radius))


def safe_response(oi, lb, preset, cache: Path) -> tuple[dict, bool]:
    """The response table of the thin-volume prototype's labels for a preset, and whether it had to be
    computed. The same numbers as labels.response(preset, cache) (checked: tools/test_safe_response.py),
    made with the prototype's own functions (channels.parallel_vessels, oi.render, channels.cross_sections,
    measure.profile_measures), but without the two things that make labels.response too large for this
    machine when the cached table is missing or stale:
      * channels.widening also measures an Otsu width on a grid of 0.8 um over the whole field (7,500 x
        7,500 pixels at 6 mm, with coordinate grids of that size: about 4 GB), which the table does not use;
      * it keeps the rendering of the previous three vessels while it makes the next."""
    import channels  # the prototype's modules
    import measure

    key = json.dumps({k: (v if not isinstance(v, dict) else sorted(v)) for k, v in preset.__dict__.items()}, sort_keys=True, default=str)
    if cache.exists():
        stored = json.loads(cache.read_text())
        if stored.get("key") == key:
            return stored, False
    rows = []
    lumens = lb.CALIBRATION_LUMENS
    layers = oi.LayerModel()
    for start in range(0, len(lumens), 3):
        group = lumens[start : start + 3]
        nodes, segments, xs = channels.parallel_vessels(group, max(45.0, 0.5 * max(group) + 5.0), preset.field_mm)
        reach = max(60.0, 0.5 * max(group) + 45.0)
        strengths = oi.Strengths.clean()
        strengths.motion, strengths.blink = 0.0, 0.0
        out = oi.render(nodes, segments, layers, preset, seed=3, strengths=strengths, slabs=("all",))
        decorrelation, picture, um = out["slabs"]["all"]["decorrelation"], out["slabs"]["all"]["picture"], out["acquired"]["pitch_um"]
        del out
        profiles_dec = channels.cross_sections(decorrelation, um, xs, preset.field_mm, reach_um=reach)
        profiles_pic = channels.cross_sections(picture, 1000.0 * preset.field_mm / preset.export_px, xs, preset.field_mm, reach_um=reach)
        for lumen, profile_dec, profile_pic in zip(group, profiles_dec, profiles_pic):
            p = measure.profile_measures(profile_pic)
            width = p["fwhm_um"] if p else float("nan")
            if np.isfinite(width):
                rows.append({"lumen_um": lumen, "peak": float(profile_dec.max()), "picture_fwhm_um": width})
        del decorrelation, picture
    table = {"key": key, "lumen_um": [r["lumen_um"] for r in rows], "width_um": [r["picture_fwhm_um"] for r in rows], "peak": [r["peak"] for r in rows]}
    cache.write_text(json.dumps(table, indent=1))
    return table, True


def reset_peak() -> bool:
    """Reset the peak-memory counter of this process (VmHWM), so that stages get their own peaks."""
    try:
        with open("/proc/self/clear_refs", "w") as handle:
            handle.write("5")
        return True
    except OSError:
        return False


def picture_stats(picture: np.ndarray) -> dict:
    p = np.asarray(picture)
    return {
        "shape": list(p.shape),
        "dtype": str(p.dtype),
        "finite": bool(np.isfinite(p.astype(float)).all()),
        "min": float(p.min()),
        "max": float(p.max()),
        "mean": float(p.mean()),
        "median": float(np.median(p)),
        "share_0": float((p == 0).mean()),
        "share_255": float((p == 255).mean()),
        "levels": int(len(np.unique(p))),
    }


class Clock:
    def __init__(self) -> None:
        self.t = time.perf_counter()
        self.c = time.process_time()

    def lap(self) -> tuple[float, float]:
        """Wall and CPU seconds since the last lap."""
        t, c = time.perf_counter(), time.process_time()
        out = (t - self.t, c - self.c)
        self.t, self.c = t, c
        return out
