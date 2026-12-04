"""Rendering of both instrument prototypes on the same network tables.

Nothing here measures anything. It loads a network, makes the copy that both prototypes are given
(slabs cut by bed label, see `bed_coded`), applies a variant (capillary lumens, speeds) and calls
one prototype with its own nominal acquisition. The designers' folders are only read.

A prototype is imported from its own folder, one prototype per process (their module names clash).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
DESIGN = OCTA / "design"
HERE = DESIGN / "judging_instrument"
WORK = HERE / "work"
NETS = WORK / "nets"

NETWORKS = {
    "standin_2001_3": "standin/eye2001_3mm",
    "standin_2003_3": "standin/eye2003_3mm",
    "standin_2001_6": "standin/eye2001_6mm",
    "mesh_2001_3": "mesh/networks/2001_fovea3",
    "mesh_57_3": "mesh/networks/57_fovea3",
    "mesh_2001_6": "mesh/networks/2001_fovea6",
    "units_2001_3": "units/networks/2001_fovea3mm",
    "units_57_3": "units/networks/57_fovea3mm",
    "units_2001_6": "units/networks/2001_fovea6mm",
    "growth_2001_3": "growth/networks/2001_fovea3",
    "growth_57_3": "growth/networks/57_fovea3",
    "growth_2001_6": "growth/networks/2001_fovea6",
}
CAPILLARY = 3
CONNECTING = 4
# Depths (um) that a flat layer model cuts by bed label, the ones of the stand-in networks:
# centre of each bed and the range a vessel of the bed may lie in. Every slab boundary of both
# prototypes (export: 91 and 200 um; physics: 102 and 190 um AngioVue, 126.6 and 181.2 um Triton,
# 140 and 200 um Zeiss) lies between two ranges, so a slab holds whole beds and nothing else.
BED_CENTRE_UM = {0: 14.0, 1: 62.0, 2: 115.0, 3: 157.0}
BED_RANGE_UM = {0: (4.0, 32.0), 1: (20.0, 88.0), 2: (105.0, 124.0), 3: (142.0, 178.0)}


def load_raw(name: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    prefix = DESIGN / NETWORKS[name]
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    return nodes, segments, meta


def _surface(x: np.ndarray, y: np.ndarray, z: np.ndarray, cell: float = 0.15):
    """Smooth surface z(x, y) through scattered points: median in cells of `cell` mm, empty cells
    filled from the nearest full one, Gaussian of one cell. Returns a function of (x, y)."""
    x0, y0 = x.min() - cell, y.min() - cell
    nx, ny = int(np.ceil((x.max() - x0) / cell)) + 2, int(np.ceil((y.max() - y0) / cell)) + 2
    ix, iy = ((x - x0) / cell).astype(int), ((y - y0) / cell).astype(int)
    table = pd.DataFrame({"c": iy * nx + ix, "z": z}).groupby("c")["z"].median()
    grid = np.full(nx * ny, np.nan)
    grid[table.index.to_numpy()] = table.to_numpy()
    grid = grid.reshape(ny, nx)
    missing = np.isnan(grid)
    if missing.any():
        nearest = ndimage.distance_transform_edt(missing, return_distances=False, return_indices=True)
        grid = grid[tuple(nearest)]
    grid = ndimage.gaussian_filter(grid, 1.0, mode="nearest")

    def at(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        u = np.clip((px - x0) / cell - 0.5, 0, nx - 1.001)
        v = np.clip((py - y0) / cell - 0.5, 0, ny - 1.001)
        return ndimage.map_coordinates(grid, [v, u], order=1, mode="nearest")

    return at


def bed_coded(nodes: pd.DataFrame, segments: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """The copy of a network that both prototypes render: slabs cut by bed label.

    Neither prototype can read a design's layer file (one takes flat boundaries, the other a
    parametric pit), and the designs' depths follow their own foveal pits, so a flat boundary
    would cut through beds. Here every segment gets two nodes of its own, at the same (x, y),
    with a depth that depends on its bed only: the centre depth of the bed (BED_CENTRE_UM) plus
    the segment end's own offset from the local centre surface of its bed in the design (so the
    thickness of a bed is kept and the pit is taken out), limited to BED_RANGE_UM. Connecting
    vessels (bed 4) are mapped by the piecewise-linear depth map through the four local bed
    centres. Lumens, kinds, beds, flows and speeds are untouched."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    xa, ya, za = (nodes[c].reindex(a).to_numpy(float) for c in ("x", "y", "depth"))
    xb, yb, zb = (nodes[c].reindex(b).to_numpy(float) for c in ("x", "y", "depth"))
    bed = segments["bed"].to_numpy(int)
    kind = segments["kind"].to_numpy(int)
    good = np.isfinite(xa + ya + za + xb + yb + zb)
    surfaces, stats = {}, {}
    for level in (0, 1, 2, 3):
        pick = good & (bed == level) & (kind == CAPILLARY)
        if pick.sum() < 20:
            pick = good & (bed == level)
        if pick.sum() < 20:
            continue
        surfaces[level] = _surface(0.5 * (xa + xb)[pick], 0.5 * (ya + yb)[pick], 500.0 * (za + zb)[pick])
    new_a, new_b = np.empty(len(a)), np.empty(len(a))
    for ends_x, ends_y, ends_z, out in ((xa, ya, za, new_a), (xb, yb, zb, new_b)):
        z_um = 1000.0 * ends_z
        out[:] = z_um
        for level, surface in surfaces.items():
            pick = bed == level
            lo, hi = BED_RANGE_UM[level]
            raw = BED_CENTRE_UM[level] + (z_um[pick] - surface(ends_x[pick], ends_y[pick]))
            stats[f"bed{level}_share_limited"] = float(np.mean((raw < lo) | (raw > hi)))
            out[pick] = np.clip(raw, lo, hi)
        pick = ~np.isin(bed, list(surfaces))
        if pick.any():  # connecting vessels: the monotone map through the local bed centres
            levels = sorted(surfaces)
            local = np.maximum.accumulate(np.array([surfaces[k](ends_x[pick], ends_y[pick]) for k in levels]), axis=0)
            code = np.array([BED_CENTRE_UM[k] for k in levels])
            z = z_um[pick]
            mapped = np.where(z < local[0], code[0] + (z - local[0]), code[-1] + (z - local[-1]))
            for i in range(len(levels) - 1):
                inside = (z >= local[i]) & (z <= local[i + 1])
                t = (z - local[i]) / np.maximum(local[i + 1] - local[i], 1e-6)
                mapped = np.where(inside, code[i] + t * (code[i + 1] - code[i]), mapped)
            out[pick] = np.clip(mapped, 2.0, 200.0)
    count = len(a)
    new_nodes = pd.DataFrame(
        {"x": np.concatenate([xa, xb]), "y": np.concatenate([ya, yb]), "depth": np.concatenate([new_a, new_b]) / 1000.0}
    )
    keep = [c for c in ("radius", "kind", "bed", "flow", "speed") if c in segments]
    new_segments = segments[keep].reset_index(drop=True).copy()
    new_segments.insert(0, "a", np.arange(count))
    new_segments.insert(1, "b", np.arange(count) + count)
    usable = good & np.isfinite(new_a + new_b)
    stats["segments"] = int(count)
    stats["segments_dropped_for_missing_coordinates"] = int((~usable).sum())
    new_segments = new_segments[usable].reset_index(drop=True)
    return new_nodes, new_segments, stats


def network(name: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """The tables that are rendered: the stand-ins as they are, the designs' networks bed-coded
    (cached under work/nets so that both prototypes read the same files)."""
    if name.startswith("standin"):
        nodes, segments, meta = load_raw(name)
        return nodes, segments, meta
    prefix = NETS / name
    if not Path(f"{prefix}_segments.parquet").exists():
        NETS.mkdir(parents=True, exist_ok=True)
        nodes, segments, meta = load_raw(name)
        new_nodes, new_segments, stats = bed_coded(nodes, segments)
        small = {k: meta[k] for k in ("seed", "field", "anat", "avascular_zone_outline_deg_mm") if k in meta}
        small["bed_coding"] = stats
        small["source"] = NETWORKS[name]
        new_nodes.to_parquet(f"{prefix}_nodes.parquet")
        new_segments.to_parquet(f"{prefix}_segments.parquet")
        Path(f"{prefix}.json").write_text(json.dumps(small, indent=1, default=float) + "\n")
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    return nodes, segments, json.loads(Path(f"{prefix}.json").read_text())


def apply_variant(segments: pd.DataFrame, variant: str) -> pd.DataFrame:
    """Variants of a network, joined by '+': asis; sat (no speeds: every lumen saturated);
    x1.2 (capillary lumens times 1.2); d6 (every capillary 6 um wide); v0.5 (speeds times 0.5);
    a part that starts with "@" changes nothing (it names an acquisition setting of the job)."""
    out = segments.copy()
    capillary = out["kind"].to_numpy() == CAPILLARY
    for part in variant.split("+"):
        if part == "asis" or part.startswith("@"):  # "@..." only names an acquisition setting in the file name
            continue
        if part == "sat":
            out["speed"] = np.nan
        elif part.startswith("x"):
            radius = out["radius"].to_numpy(float).copy()
            radius[capillary] *= float(part[1:])
            out["radius"] = radius
        elif part.startswith("d"):
            radius = out["radius"].to_numpy(float).copy()
            radius[capillary] = float(part[1:]) / 2000.0
            out["radius"] = radius
        elif part.startswith("v"):
            out["speed"] = out["speed"].to_numpy(float) * float(part[1:])
        else:
            raise ValueError(f"unknown variant {part}")
    return out


# ----------------------------------------------------------------------------- prototypes

PHYSICS_PROTO = DESIGN / "physics" / "proto"
EXPORT_PROTO = DESIGN / "export" / "proto"
# the slabs the physics designer rendered per preset (build_sim.py), plus "all" at 6 mm
PHYSICS_SLABS = {
    "angiovue_3mm": ("superficial", "deep_complex", "all"),
    "angiovue_6mm_hd": ("superficial", "deep_complex", "all"),
    "triton_3mm": ("superficial", "deep_complex", "all"),
    "triton_6mm": ("superficial", "deep_complex", "all"),
    "plex_3mm": ("superficial", "deep_complex", "all", "retina"),
    "plex_6mm": ("superficial", "deep_complex", "all"),
}
EXPORT_NAME = {"angiovue_6mm_hd": "angiovue_6mm"}  # the export prototype's name of the same device


def physics_module():
    if str(PHYSICS_PROTO) not in sys.path:
        sys.path.insert(0, str(PHYSICS_PROTO))
    import octa_instrument as oi

    return oi


def export_module():
    if str(EXPORT_PROTO) not in sys.path:
        sys.path.insert(0, str(EXPORT_PROTO))
    import instrument as oi

    return oi


def zone_radius(meta: dict) -> float:
    return float(min(r for _, r in meta["avascular_zone_outline_deg_mm"]))


def render_physics(nodes, segments, meta, preset_name: str, seed: int, strengths: dict | None = None, changes: dict | None = None, slabs=None, layer_model: str = "pit", phantom=None, rules: str | None = None) -> dict:
    """One acquisition of the thin-volume prototype, as its designer ran it on the stand-ins:
    the device's own slab rules, and a flat layer model with a pit inside the avascular zone
    (measure_render.standin_layers). For bench phantoms, as in the designer's channels.py:
    layer_model "flat" (no pit) or "uniform" (one material of the reference reflectance), and
    `phantom`, a list of rectangular channels. strengths "clean" = Strengths.clean()."""
    oi = physics_module()
    preset = oi.PRESETS[preset_name]
    if changes:
        preset = oi.replace(preset, **changes)
    if layer_model == "pit":
        radius = zone_radius(meta)
        layers = oi.LayerModel(pit_radii_mm=(0.75 * radius, 0.98 * radius))
    elif layer_model == "flat":
        layers = oi.LayerModel()
    else:
        layers = oi.LayerModel(uniform_reflectance=oi.REFERENCE_REFLECTANCE)
    slabs = PHYSICS_SLABS[preset_name] if slabs is None else slabs
    if strengths == "clean":
        st = oi.Strengths.clean()
    elif isinstance(strengths, dict) and strengths.get("clean"):
        st = oi.Strengths.clean()
        for k, v in strengths.items():
            if k != "clean":
                setattr(st, k, v)
    else:
        st = oi.Strengths(**strengths) if strengths is not None else None
    start = time.time()
    # rules: None = the slab rules of the device (the prototype's nominal); "angiovue" = cut every device's slabs as AngioVue's
    slab_rules = {None: None, "angiovue": oi.ANGIOVUE_SLABS}[rules]
    out = oi.render(nodes, segments, layers, preset, centre=tuple(meta["field"]["centre"]), seed=seed, strengths=st, slabs=slabs, rules=slab_rules, outer="retina" in slabs, phantom=phantom)
    pictures, linear = {}, {}
    names = {"superficial": "superficial", "deep_complex": "deep", "all": "all", "retina": "retina"}
    for slab, entry in out["slabs"].items():
        pictures[names[slab]] = entry["picture"]
        linear[names[slab]] = entry["decorrelation"]
        if "picture_no_removal" in entry:
            pictures[names[slab] + "_raw"] = entry["picture_no_removal"]
            linear[names[slab] + "_raw"] = entry["decorrelation_no_removal"]
    events = []
    for volume, plan in enumerate(out["events"]):
        for e in plan:
            events.append({**e, "volume": volume, "fast_axis": "x" if volume == 0 else "y"})
    return {"pictures": pictures, "linear": linear, "events": events, "seconds": time.time() - start, "segments_in_field": int(len(out["net"]["radius"])), "pitch_um": float(out["acquired"]["pitch_um"])}


_SCENES: dict = {}


def render_export(nodes, segments, meta, preset_name: str, seed: int, strengths: dict | None = None, changes: dict | None = None, scene_key=None, layers=None) -> dict:
    """One acquisition of the export prototype with its fitted preset and its own flat layer
    model (boundaries at 91 and 200 um), as its designer ran it on the stand-ins."""
    oi = export_module()
    preset = oi.PRESETS[EXPORT_NAME.get(preset_name, preset_name)]
    if changes:
        preset = oi.with_preset(preset, **changes)
    start = time.time()
    key = (scene_key, preset_name, json.dumps(changes, sort_keys=True, default=str), str(layers)) if scene_key is not None else None
    if layers is not None and not hasattr(layers, "boundaries"):  # (superficial, intermediate, deep) bottoms in mm
        layers = oi.StandinLayers(*[float(v) for v in layers])
    if key is not None and key in _SCENES:
        scene = _SCENES[key]
    else:
        scene = oi.Scene(nodes, segments, meta, preset, layers=layers)
        if key is not None:
            _SCENES.clear()
            _SCENES[key] = scene
    shot = oi.render(scene, seed=seed, strengths=strengths)
    events = []
    for volume, (e, fast_axis) in enumerate(shot.parts["volumes"]):
        axis = "x" if fast_axis == 1 else "y"
        for line in np.nonzero(e["line"] > 0)[0]:
            events.append({"kind": "motion", "line": int(line), "share": float(e["line"][line]), "volume": volume, "fast_axis": axis})
        step = np.nonzero((np.diff(e["dx"]) != 0) | (np.diff(e["dy"]) != 0))[0] + 1
        for line in step:
            events.append({"kind": "break", "line": int(line), "dx_fine": int(e["dx"][line] - e["dx"][line - 1]), "dy_fine": int(e["dy"][line] - e["dy"][line - 1]), "volume": volume, "fast_axis": axis})
        raised = np.nonzero(e["raise"] > 0)[0]
        if len(raised):
            events.append({"kind": "raises", "count": int(len(raised)), "largest": float(e["raise"].max()), "volume": volume, "fast_axis": axis})
        blink = np.nonzero(e["blink"])[0]
        if len(blink):
            events.append({"kind": "blink", "line": int(blink[0]), "width": int(len(blink)), "volume": volume, "fast_axis": axis})
    return {
        "pictures": dict(shot.images),
        "linear": dict(shot.linear),
        "events": events,
        "seconds": time.time() - start,
        "segments_in_field": int(len(scene.segments)),
        "layers": [(l["slab"], l["group"], l["bed"], round(l["depth"], 4), int(len(l["segments"]))) for l in scene.layers],
    }
