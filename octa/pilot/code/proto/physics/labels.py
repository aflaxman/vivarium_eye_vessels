"""Labels of a rendered slab, all computed from the network (never from the picture).

    lumen         share of each pixel that is lumen of a vessel of the slab (0 to 255)
    centreline    centre lines, one pixel wide, with the lumen diameter (um), kind and bed under them
    visible       what a grader of this kind of picture would draw: every vessel whose peak signal
                  passes the visibility threshold, drawn as wide as the instrument shows it
    policy labels the same with the calibre cut and the stroke of a public data set
    kind, bed     artery / vein / capillary and the bed of the vessel on top (the shallower wins)
    zone          the avascular zone: of the network, and as it would be outlined on the slab
    artifacts     where the replica of shallower vessels acts, lines of motion, blink, shadows

The width a vessel is drawn with and its peak signal come from the response of the preset to
straight channels (channels.widening), so labels and pictures share one instrument.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import channels
import octa_instrument as oi

SUPER = 8  # strokes are drawn on a grid this many times finer than the label
CALIBRATION_LUMENS = [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0, 40.0, 60.0, 90.0]


def response(preset: oi.Preset, cache: Path | None = None) -> dict:
    """Apparent width at half height (um, in the exported picture, without noise) and peak signal
    (plateau = 1) of round vessels against their lumen, for interpolation."""
    key = json.dumps({k: (v if not isinstance(v, dict) else sorted(v)) for k, v in preset.__dict__.items()}, sort_keys=True, default=str)
    if cache is not None and cache.exists():
        stored = json.loads(cache.read_text())
        if stored.get("key") == key:
            return stored
    rows = [r for r in channels.widening(preset, CALIBRATION_LUMENS) if np.isfinite(r["picture_fwhm_um"])]
    table = {
        "key": key,
        "lumen_um": [r["lumen_um"] for r in rows],
        "width_um": [r["picture_fwhm_um"] for r in rows],
        "peak": [r["peak"] for r in rows],
    }
    if cache is not None:
        cache.write_text(json.dumps(table, indent=1))
    return table


def _draw(net: dict, pick: np.ndarray, width_um: np.ndarray, value: np.ndarray, order: np.ndarray, centre, side_mm: float, pixels: int) -> np.ndarray:
    """Strokes with round ends on a grid SUPER times finer than `pixels`; later strokes cover earlier ones."""
    fine = pixels * SUPER
    scale = fine / (1000.0 * side_mm)
    left, top = 1000.0 * centre[0] - 500.0 * side_mm, 1000.0 * centre[1] + 500.0 * side_mm
    canvas = Image.new("L", (fine, fine), 0)
    draw = ImageDraw.Draw(canvas)
    for i in order:
        if not pick[i]:
            continue
        u0, v0 = (net["xa"][i] - left) * scale - 0.5, (top - net["ya"][i]) * scale - 0.5
        u1, v1 = (net["xb"][i] - left) * scale - 0.5, (top - net["yb"][i]) * scale - 0.5
        wide = max(1, int(round(width_um[i] * scale)))
        if max(u0, u1) < -wide or min(u0, u1) > fine + wide or max(v0, v1) < -wide or min(v0, v1) > fine + wide:
            continue
        draw.line([(u0, v0), (u1, v1)], fill=int(value[i]), width=wide)
        if wide >= 3:
            for u, v in ((u0, v0), (u1, v1)):
                draw.ellipse((u - wide / 2, v - wide / 2, u + wide / 2, v + wide / 2), fill=int(value[i]))
    return np.asarray(canvas)


def _reduce(mask: np.ndarray) -> np.ndarray:
    """Share of each label pixel that the fine mask covers."""
    n = mask.shape[0] // SUPER
    return mask.reshape(n, SUPER, n, SUPER).mean(axis=(1, 3))


def in_slab(net: dict, layers: oi.LayerModel, rule: tuple) -> np.ndarray:
    """A segment belongs to the slab that holds the middle of its axis."""
    x, y, z = (0.5 * (net[k + "a"] + net[k + "b"]) for k in "xyz")
    top, bottom = oi.slab_bounds(layers, rule, x / 1000.0, y / 1000.0)
    return (z >= top) & (z < bottom)


def centre_lines(net: dict, pick: np.ndarray, centre, side_mm: float, pixels: int) -> dict:
    """One-pixel centre lines on the label grid with diameter, kind and bed (thicker vessels on top)."""
    scale = pixels / (1000.0 * side_mm)
    left, top = 1000.0 * centre[0] - 500.0 * side_mm, 1000.0 * centre[1] + 500.0 * side_mm
    images = {name: Image.new("F" if name == "diameter_um" else "L", (pixels, pixels), 0) for name in ("line", "diameter_um", "kind", "bed")}
    draws = {name: ImageDraw.Draw(image) for name, image in images.items()}
    for i in np.argsort(net["radius"]):
        if not pick[i]:
            continue
        ends = [((net["xa"][i] - left) * scale - 0.5, (top - net["ya"][i]) * scale - 0.5), ((net["xb"][i] - left) * scale - 0.5, (top - net["yb"][i]) * scale - 0.5)]
        draws["line"].line(ends, fill=255, width=1)
        draws["diameter_um"].line(ends, fill=float(2.0 * net["radius"][i]), width=1)
        draws["kind"].line(ends, fill=int(net["kind"][i]), width=1)
        draws["bed"].line(ends, fill=int(net["bed"][i]) + 1, width=1)
    out = {name: np.asarray(image) for name, image in images.items()}
    out["line"] = out["line"] > 0
    return out


POLICIES = {
    # name: calibre cut (lumen diameter, um), least stroke (label pixels), slab, centre lines only
    "grader": {"min_diameter_um": 0.0, "min_stroke_px": 0.0, "lines": False},
    # OCTA-500 "large vessel" label: strokes of 2.25 px along 2.6 to 3.0 mm of centre line per mm2
    # on the projection from ILM to OPL; the cut of Kreitner 2024 (radius above 9.9 um) gave that length.
    "octa500_large": {"min_diameter_um": 19.8, "min_stroke_px": 2.25, "lines": False},
    # Giarratano 2020: every pixel inside any visible vessel of the superficial slab, strokes of 1.6 px.
    "giarratano_all": {"min_diameter_um": 0.0, "min_stroke_px": 1.6, "lines": False},
    # ROSE-1: wide vessels as pixels, capillaries as centre lines one pixel wide (measured on the labels: design.md).
    "rose_thick": {"min_diameter_um": 15.0, "min_stroke_px": 2.0, "lines": False},
    "rose_thin": {"min_diameter_um": 0.0, "max_diameter_um": 15.0, "min_stroke_px": 0.0, "lines": True, "min_peak": 0.35},
}


def make(
    out: dict,
    layers: oi.LayerModel,
    preset: oi.Preset,
    slab: str,
    meta: dict | None = None,
    rules: dict | None = None,
    centre: tuple[float, float] = (0.0, 0.0),
    threshold: float = 0.08,
    table: dict | None = None,
) -> dict:
    """All labels of one slab of a rendering (the dict that octa_instrument.render returned).

    threshold: least peak signal (vessel plateau = 1) of a vessel that a grader still draws.
    """
    rules = preset.slabs if rules is None else rules
    net, pixels, side = out["net"], preset.export_px, preset.field_mm
    table = response(preset) if table is None else table
    diameter = 2.0 * net["radius"]
    drawn_width = np.interp(diameter, table["lumen_um"], table["width_um"])
    drawn_width = np.where(diameter > table["lumen_um"][-1], diameter + (table["width_um"][-1] - table["lumen_um"][-1]), drawn_width)
    peak = np.interp(diameter, table["lumen_um"], table["peak"]) * oi.flow_response(net["speed"], preset)
    member = in_slab(net, layers, rules[slab])
    um = 1000.0 * side / pixels
    deep_first = np.argsort(-0.5 * (net["za"] + net["zb"]))
    ones = np.ones(len(diameter), np.uint8)

    labels = {}
    labels["lumen"] = np.round(255 * _reduce(_draw(net, member, diameter, ones, deep_first, centre, side, pixels))).astype(np.uint8)
    labels["centreline"] = centre_lines(net, member, centre, side, pixels)
    seen = member & (peak >= threshold)
    visible_fine = _draw(net, seen, drawn_width, ones, deep_first, centre, side, pixels)
    labels["visible"] = _reduce(visible_fine) >= 0.5
    labels["perfused_not_seen"] = int((member & ~seen).sum())

    for name, policy in POLICIES.items():
        chosen = seen & (diameter >= policy["min_diameter_um"]) & (diameter < policy.get("max_diameter_um", np.inf))
        chosen &= peak >= policy.get("min_peak", 0.0)
        labels[name + "_length_mm_per_mm2"] = _length(net, chosen, centre, side)
        if policy["lines"]:
            labels[name] = centre_lines(net, chosen, centre, side, pixels)["line"]
        else:
            stroke = np.maximum(drawn_width, policy["min_stroke_px"] * um)
            labels[name] = _reduce(_draw(net, chosen, stroke, ones, deep_first, centre, side, pixels)) >= 0.5

    # Artery, vein, capillary and bed of the vessel on top: drawn from the deepest to the shallowest.
    kind_fine = _draw(net, seen, drawn_width, net["kind"].astype(np.uint8), deep_first, centre, side, pixels)
    bed_fine = _draw(net, seen, drawn_width, (net["bed"] + 1).astype(np.uint8), deep_first, centre, side, pixels)
    for name, fine_map, classes in (("kind", kind_fine, (1, 2, 3)), ("bed", bed_fine, (1, 2, 3, 4, 5))):
        shares = np.stack([_reduce(fine_map == c) for c in classes])
        winner = np.array(classes)[np.argmax(shares, axis=0)]
        labels[name] = np.where(shares.sum(axis=0) >= 0.5, winner, 0).astype(np.uint8)
    labels["bed"] = np.where(labels["bed"] > 0, labels["bed"] - 1, 255).astype(np.uint8)  # 255: no vessel

    # The avascular zone.
    yy, xx = np.mgrid[:pixels, :pixels]
    x_mm = centre[0] - side / 2 + (xx + 0.5) * side / pixels
    y_mm = centre[1] + side / 2 - (yy + 0.5) * side / pixels
    if meta is not None and "avascular_zone_outline_deg_mm" in meta:
        outline = np.array(meta["avascular_zone_outline_deg_mm"])
        fovea = meta.get("anat", {}).get("fovea", [0.0, 0.0])
        angle = np.rad2deg(np.arctan2(y_mm - fovea[1], x_mm - fovea[0])) % 360.0
        limit = np.interp(angle, np.append(outline[:, 0], 360.0), np.append(outline[:, 1], outline[0, 1]))
        labels["zone_network"] = np.hypot(x_mm - fovea[0], y_mm - fovea[1]) <= limit
    else:
        fovea = [0.0, 0.0]
    closed = ndimage.binary_closing(labels["visible"], structure=_disc(15.0 / um), border_value=0)
    free, count = ndimage.label(~closed)
    row = int(np.clip(round((centre[1] + side / 2 - fovea[1]) / side * pixels - 0.5), 0, pixels - 1))
    col = int(np.clip(round((fovea[0] - centre[0] + side / 2) / side * pixels - 0.5), 0, pixels - 1))
    labels["zone_graded"] = (free == free[row, col]) if count and free[row, col] else np.zeros((pixels, pixels), bool)

    # Where artifacts acted.
    entry = out["slabs"][slab]
    replica = _to_grid(entry["replica_above"], pixels)
    labels["replica_signal"] = replica.astype(np.float32)  # expected copy of shallower vessels, before any removal
    labels["replica"] = replica >= threshold
    acquired = out["acquired"]
    lines = np.zeros((pixels, pixels), np.uint8)
    offset = np.zeros((pixels, pixels, 2), np.float32)
    blink = np.zeros((pixels, pixels), bool)
    for index, volume in enumerate(acquired["volumes"]):
        plan = volume["plan"]
        moved = _to_grid(np.broadcast_to(plan["motion"][:, None] if plan["fast_axis"] == "x" else plan["motion"][None, :], entry["replica"].shape).astype(float), pixels)
        lines[moved > 0] |= np.uint8(1 << index)
        for axis in (0, 1):
            shift = plan["offset_um"][:, axis]
            grid = np.broadcast_to(shift[:, None] if plan["fast_axis"] == "x" else shift[None, :], entry["replica"].shape).astype(float)
            offset[:, :, axis] += _to_grid(grid, pixels) / len(acquired["volumes"])
        closed_lid = np.broadcast_to(plan["blink"][:, None] if plan["fast_axis"] == "x" else plan["blink"][None, :], entry["replica"].shape).astype(float)
        blink |= _to_grid(closed_lid, pixels) > 0.5
    labels["motion_lines"] = lines  # bit 0: the x-fast volume, bit 1: the y-fast volume
    labels["displacement_um"] = offset
    labels["blink"] = blink
    labels["signal_strength"] = _to_grid(acquired["signal_strength"], pixels).astype(np.float32)
    labels["events"] = out["events"]
    labels["shadows"] = acquired["shadows"]
    return labels


def _length(net: dict, pick: np.ndarray, centre: tuple[float, float], side_mm: float) -> float:
    """Length of the chosen segments inside the field (by their middle), mm per mm2."""
    x, y = 0.5 * (net["xa"] + net["xb"]), 0.5 * (net["ya"] + net["yb"])
    inside = (np.abs(x - 1000.0 * centre[0]) <= 500.0 * side_mm) & (np.abs(y - 1000.0 * centre[1]) <= 500.0 * side_mm)
    length = np.hypot(net["xb"] - net["xa"], net["yb"] - net["ya"])
    return float(length[pick & inside].sum() / 1000.0 / side_mm**2)


def _disc(radius_px: float) -> np.ndarray:
    k = max(1, int(np.ceil(radius_px)))
    yy, xx = np.mgrid[-k : k + 1, -k : k + 1]
    return yy**2 + xx**2 <= radius_px**2


def _to_grid(values: np.ndarray, pixels: int) -> np.ndarray:
    if values.shape[0] == pixels:
        return values
    return ndimage.zoom(values, pixels / values.shape[0], order=1, grid_mode=True, mode="nearest")


def length_per_area(lines: np.ndarray, um: float) -> float:
    """Length of one-pixel lines in mm per mm2 (steps between 8-neighbours)."""
    straight = (lines[:, 1:] & lines[:, :-1]).sum() + (lines[1:, :] & lines[:-1, :]).sum()
    diagonal = (lines[1:, 1:] & lines[:-1, :-1] & ~lines[1:, :-1] & ~lines[:-1, 1:]).sum() + (lines[1:, :-1] & lines[:-1, 1:] & ~lines[1:, 1:] & ~lines[:-1, :-1]).sum()
    area_mm2 = lines.size * (um / 1000.0) ** 2
    return float((straight + np.sqrt(2.0) * diagonal) * um / 1000.0 / area_mm2)
