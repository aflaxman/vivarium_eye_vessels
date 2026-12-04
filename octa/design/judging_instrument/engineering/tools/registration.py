"""Are the labels of a prototype registered to its picture, and do they follow displaced B-scans?

    python [-I -B] registration.py PROTOTYPE OUT.json

A. Without noise and motion (units_fovea3; Triton 3 mm = one volume, AngioVue 3 mm = two merged):
   every label is correlated with the noise-free picture of its slab at shifts of -6..6 pixels in
   both axes; the peak is refined by a parabola. Also the best correlation of the label flipped
   and transposed (seven other orientations), which must be clearly lower.
B. With displaced B-scans (Triton 3 mm, one volume, the displacement enlarged so that it can be
   measured: thin volume displacement_um 40 and 6 events per volume; export break_um 30 and
   motion x 4): per block of B-scans with one planted offset, the offset between the lumen label
   and the picture. A label that follows the picture has offset 0 in every block.
C. The rows that the artifact maps mark against the rows in which the picture with motion differs
   from the picture without (same seed).

Sign: an offset (dy, dx) means the label content lies dy rows below and dx columns right of the
same content in the picture.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402

import eng_lib as el  # noqa: E402

NETWORK = "units_fovea3"
REACH = 6


def _z(a: np.ndarray) -> np.ndarray:
    a = a.astype(float)
    s = a.std()
    return (a - a.mean()) / s if s > 0 else a * 0.0


def correlation_surface(picture: np.ndarray, label: np.ndarray, rows: slice | None = None, reach: int = REACH) -> np.ndarray:
    """r[dy + reach, dx + reach] = correlation of picture[y, x] with label[y + dy, x + dx] over the
    rows given (default: all rows that stay inside for every shift)."""
    h, w = picture.shape
    y0, y1 = (reach, h - reach) if rows is None else (max(rows.start, reach), min(rows.stop, h - reach))
    out = np.full((2 * reach + 1, 2 * reach + 1), np.nan)
    if y1 - y0 < 1:
        return out
    p = _z(picture[y0:y1, reach : w - reach])
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            q = _z(label[y0 + dy : y1 + dy, reach + dx : w - reach + dx])
            out[dy + reach, dx + reach] = float((p * q).mean())
    return out


def peak(surface: np.ndarray, reach: int = REACH) -> dict:
    if not np.isfinite(surface).any():
        return {"dy": float("nan"), "dx": float("nan"), "r": float("nan")}
    iy, ix = np.unravel_index(np.nanargmax(surface), surface.shape)
    out = {"r": float(surface[iy, ix])}
    for name, index, line in (("dy", iy, surface[:, ix]), ("dx", ix, surface[iy, :])):
        shift = 0.0
        if 0 < index < len(line) - 1:
            a, b, c = line[index - 1], line[index], line[index + 1]
            denominator = a - 2 * b + c
            shift = 0.5 * (a - c) / denominator if denominator != 0 else 0.0
        out[name] = float(index - reach + shift)
    return out


def orientations(label: np.ndarray) -> dict:
    return {
        "flip_rows": label[::-1, :], "flip_columns": label[:, ::-1], "rotate_180": label[::-1, ::-1],
        "transpose": label.T, "transpose_flip_rows": label.T[::-1, :], "transpose_flip_columns": label.T[:, ::-1], "anti_transpose": label.T[::-1, ::-1],
    }  # fmt: skip


def register(picture: np.ndarray, label: np.ndarray, dark: bool = False) -> dict:
    """Offset of one label against a picture; dark: the label marks what is dark (a zone)."""
    label = np.asarray(label, float)
    if label.shape != picture.shape or label.std() == 0:
        return {"skipped": f"shape {list(label.shape)} against {list(picture.shape)}" if label.shape != picture.shape else "label is empty or constant"}
    p = -picture if dark else picture
    found = peak(correlation_surface(p, label))
    found["r_best_other_orientation"] = max(float(np.nanmax(correlation_surface(p, other))) for other in orientations(label).values())
    return found


def blocks(dy: np.ndarray, dx: np.ndarray) -> list[tuple[int, int]]:
    """Maximal runs of B-scans with one planted offset: (first, one past last)."""
    change = np.nonzero((np.diff(dy) != 0) | (np.diff(dx) != 0))[0] + 1
    edges = [0, *change.tolist(), len(dy)]
    return [(a, b) for a, b in zip(edges[:-1], edges[1:])]


def follow(picture: np.ndarray, label: np.ndarray, planted_dy_px: np.ndarray, planted_dx_px: np.ndarray) -> dict:
    """Per block of rows with one planted offset: offset of the label against the picture."""
    rows = []
    for a, b in blocks(np.round(planted_dy_px, 3), np.round(planted_dx_px, 3)):
        if b - a < 2:
            continue
        found = peak(correlation_surface(picture, label, rows=slice(a, b)))
        rows.append({"first": a, "rows": b - a, "planted_dy_px": float(planted_dy_px[a]), "planted_dx_px": float(planted_dx_px[a]), **found})
    moved = [r for r in rows if abs(r["planted_dy_px"]) + abs(r["planted_dx_px"]) > 0.2 and np.isfinite(r["dx"])]
    still = [r for r in rows if abs(r["planted_dy_px"]) + abs(r["planted_dx_px"]) <= 0.2 and np.isfinite(r["dx"])]
    weight = lambda rs: float(sum(r["rows"] for r in rs))  # noqa: E731
    mean_offset = lambda rs: float(sum(r["rows"] * np.hypot(r["dy"], r["dx"]) for r in rs) / max(weight(rs), 1))  # noqa: E731
    return {
        "blocks": rows,
        "rows_displaced": weight(moved),
        "rows_not_displaced": weight(still),
        "mean_planted_px_displaced": float(sum(r["rows"] * np.hypot(r["planted_dy_px"], r["planted_dx_px"]) for r in moved) / max(weight(moved), 1)),
        "mean_label_offset_px_displaced": mean_offset(moved),
        "mean_label_offset_px_not_displaced": mean_offset(still),
        "largest_label_offset_px_displaced": float(max([np.hypot(r["dy"], r["dx"]) for r in moved], default=0.0)),
        "mean_distance_from_planted_px_displaced": float(sum(r["rows"] * np.hypot(r["dy"] - r["planted_dy_px"], r["dx"] - r["planted_dx_px"]) for r in moved) / max(weight(moved), 1)),
    }


def row_sets(changed: np.ndarray, marked: np.ndarray) -> dict:
    return {"rows_picture_changed": int(changed.sum()), "rows_marked": int(marked.sum()), "changed_not_marked": int((changed & ~marked).sum()), "marked_not_changed": int((marked & ~changed).sum())}


def physics() -> dict:
    oi, lb = el.physics_modules()
    nodes, segments, meta = el.load(NETWORK)
    centre = tuple(meta["field"]["centre"])
    layers = el.design_layers(NETWORK, meta)
    result: dict = {}
    for name in ("triton_3mm", "angiovue_3mm"):
        preset = oi.PRESETS[name]
        table = lb.response(preset, cache=el.PHYSICS_PROTO / f"response_{preset.name}.json")
        out = oi.render(nodes, segments, layers, preset, centre=centre, seed=5, strengths=oi.Strengths.clean())
        entry = {}
        for slab in out["slabs"]:
            picture = out["slabs"][slab]["decorrelation"]
            lab = lb.make(out, layers, preset, slab, meta=meta, centre=centre, table=table)
            found = {}
            found["lumen"] = register(picture, lab["lumen"])
            found["centreline.line"] = register(picture, lab["centreline"]["line"])
            found["visible"] = register(picture, lab["visible"])
            for policy in lb.POLICIES:
                found[policy] = register(picture, lab[policy])
            found["kind>0"] = register(picture, lab["kind"] > 0)
            found["kind==artery"] = register(picture, lab["kind"] == 1)
            found["kind==vein"] = register(picture, lab["kind"] == 2)
            found["bed<255"] = register(picture, lab["bed"] < 255)
            for zone in ("zone_network", "zone_graded"):
                if zone in lab:
                    found[zone] = register(picture, lab[zone], dark=True)
            if slab == "deep_complex":
                found["replica_signal (against the superficial picture)"] = register(out["slabs"]["superficial"]["decorrelation"], lab["replica_signal"])
            entry[slab] = found
        result[f"A.{name}"] = entry
    # B and C: one volume, enlarged displacement
    base = oi.PRESETS["triton_3mm"]
    preset = oi.replace(base, displacement_um=40.0, lines_per_volume=6.0)
    table = lb.response(base, cache=el.PHYSICS_PROTO / f"response_{base.name}.json")  # the instrument is the same
    strengths = oi.Strengths.clean()
    strengths.motion = 1.0
    out = oi.render(nodes, segments, layers, preset, centre=centre, seed=5, strengths=strengths, slabs=("superficial",))
    still = oi.render(nodes, segments, layers, preset, centre=centre, seed=5, strengths=oi.Strengths.clean(), slabs=("superficial",))
    lab = lb.make(out, layers, preset, "superficial", meta=meta, centre=centre, table=table)
    plan = out["acquired"]["volumes"][0]["plan"]
    pitch = out["acquired"]["pitch_um"]
    # the eye offset (x, y) in um moves the sampled place by (+x, +y): content appears x earlier in the columns
    # and y later in the rows, so a label that stayed would lie (+x, -y) / pitch from the picture
    planted_dx, planted_dy = plan["offset_um"][:, 0] / pitch, -plan["offset_um"][:, 1] / pitch
    picture = out["slabs"]["superficial"]["decorrelation"]
    result["B.triton_3mm.lumen"] = follow(picture, lab["lumen"].astype(float), planted_dy, planted_dx)
    result["B.triton_3mm.visible"] = follow(picture, lab["visible"].astype(float), planted_dy, planted_dx)
    result["B.events"] = out["events"]
    changed = np.abs(picture - still["slabs"]["superficial"]["decorrelation"]).max(axis=1) > 1e-6
    marked = (lab["motion_lines"] > 0).any(axis=1) | (np.abs(lab["displacement_um"]).max(axis=(1, 2)) > 0) | lab["blink"].any(axis=1)
    result["C.triton_3mm.rows"] = row_sets(changed, marked)
    result["C.label_displacement_um_max"] = float(np.abs(lab["displacement_um"]).max())
    return result


def export() -> dict:
    oi, lb, rz = el.export_modules()
    nodes, segments, meta = el.load(NETWORK)
    layers = el.design_layers(NETWORK, meta)
    result: dict = {}
    scenes = {}
    for name in ("triton_3mm", "angiovue_3mm"):
        preset = oi.PRESETS[name]
        used = el.flat_depth_nodes(nodes, layers, el.DEVICE[name.split("_")[0]])
        scene = oi.Scene(used, segments, meta, preset)
        scenes[name] = (scene, used)
        shot = oi.render(scene, seed=5, strengths=dict(oi.QUIET))
        lab = lb.labels(scene, shot, fine=False)
        entry = {}
        for slab in ("superficial", "deep", "all"):
            picture = shot.linear[slab]
            found = {}
            found[f"lumen_{slab}"] = register(picture, lab[f"lumen_{slab}"])
            found[f"centreline_{slab}>0"] = register(picture, lab[f"centreline_{slab}"] > 0)
            found[f"visible_{slab}"] = register(picture, lab[f"visible_{slab}"])
            found[f"visible_kind_{slab}>0"] = register(picture, lab[f"visible_kind_{slab}"] > 0)
            found[f"zone_{slab}"] = register(picture, lab[f"zone_{slab}"], dark=True)
            found[f"zone_visible_{slab}"] = register(picture, lab[f"zone_visible_{slab}"], dark=True)
            if slab == "superficial":
                for key in ("policy_rose_thick", "policy_rose_thin", "policy_rose", "policy_giarratano", "lumen_artery", "lumen_vein", "lumen_capillary", "bed_1", "calibre"):
                    found[key] = register(picture, lab[key])
            if slab == "all":
                found["policy_octa500_large"] = register(picture, lab["policy_octa500_large"])
                found["centreline_kind>0"] = register(picture, lab["centreline_kind"] > 0)
            if slab == "deep":
                found["policy_rose_deep"] = register(picture, lab["policy_rose_deep"])
                for bed in (2, 3):
                    if f"bed_{bed}" in lab:
                        found[f"bed_{bed}"] = register(picture, lab[f"bed_{bed}"])
            entry[slab] = found
        result[f"A.{name}"] = entry
    # B and C: one volume, enlarged displacement
    scene, used = scenes["triton_3mm"]
    base = oi.PRESETS["triton_3mm"]
    moving = oi.with_preset(base, motion=replace(base.motion, break_um=30.0))
    scene_moving = oi.Scene(used, segments, meta, moving)
    strengths = {**oi.QUIET, "motion": 4.0}
    shot = oi.render(scene_moving, seed=5, strengths=strengths, slabs=("superficial",))
    still = oi.render(scene_moving, seed=5, strengths=dict(oi.QUIET), slabs=("superficial",))
    lab = lb.labels(scene_moving, shot, fine=False)
    events, fast_axis = shot.parts["volumes"][0]
    sub = scene_moving.grid.sub
    # the sample of B-scan j is taken at fine index base + d: its content appears d earlier in the picture,
    # so a label that stayed would lie +d from the picture
    planted_dy, planted_dx = events["dy"] / sub, events["dx"] / sub
    picture = shot.linear["superficial"]
    result["B.triton_3mm.lumen"] = follow(picture, lab["lumen_superficial"], planted_dy, planted_dx)
    result["B.triton_3mm.visible"] = follow(picture, lab["visible_superficial"].astype(float), planted_dy, planted_dx)
    result["B.triton_3mm.centreline"] = follow(picture, (lab["centreline_superficial"] > 0).astype(float), planted_dy, planted_dx)
    result["B.triton_3mm.policy_rose_thick"] = follow(picture, lab["policy_rose_thick"].astype(float), planted_dy, planted_dx)
    result["B.triton_3mm.policy_rose_thin"] = follow(picture, lab["policy_rose_thin"].astype(float), planted_dy, planted_dx)
    changed = np.abs(picture - still.linear["superficial"]).max(axis=1) > 1e-6
    marked = (lab["white_lines"] > 0).any(axis=1) | (lab["row_raise"] > 0).any(axis=1) | (lab["displacement_um"] > 0).any(axis=1) | lab["blink"].any(axis=1) | (lab["band_gain"] != 1).any(axis=1)
    result["C.triton_3mm.rows"] = row_sets(changed, marked)
    # two merged volumes with displacement: what the labels say
    scene2, used2 = scenes["angiovue_3mm"]
    base2 = oi.PRESETS["angiovue_3mm"]
    moving2 = oi.with_preset(base2, motion=replace(base2.motion, break_um=30.0))
    scene2m = oi.Scene(used2, segments, meta, moving2)
    shot2 = oi.render(scene2m, seed=5, strengths=strengths, slabs=("superficial",))
    lab2 = lb.labels(scene2m, shot2, fine=False)
    result["B.angiovue_3mm.two_volumes"] = {
        "lumen": register(shot2.linear["superficial"], lab2["lumen_superficial"]),
        "centreline (first volume only)": register(shot2.linear["superficial"], lab2["centreline_superficial"] > 0),
        "policy_rose_thick (first volume only)": register(shot2.linear["superficial"], lab2["policy_rose_thick"]),
        "doubling_um_max": float(lab2["doubling_um"].max()),
        "doubling_um_mean": float(lab2["doubling_um"].mean()),
        "r_lumen_label_with_picture": float(np.corrcoef(lab2["lumen_superficial"].ravel(), shot2.linear["superficial"].ravel())[0, 1]),
        "r_still_lumen_label_with_still_picture": float(np.corrcoef(lb.labels(scene2, oi.render(scene2, seed=5, strengths=dict(oi.QUIET), slabs=("superficial",)), fine=False)["lumen_superficial"].ravel(), oi.render(scene2, seed=5, strengths=dict(oi.QUIET), slabs=("superficial",)).linear["superficial"].ravel())[0, 1]),
    }
    return result


if __name__ == "__main__":
    prototype, path = sys.argv[1], Path(sys.argv[2])
    found = physics() if prototype == "physics" else export()
    found["_peak_mb"] = el.peak_mb()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(found, indent=1, default=float))
    for key, value in found.items():
        if key.startswith("A."):
            for slab, labels in value.items():
                for name, f in labels.items():
                    print(key, slab, name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})
        elif key.startswith("B.") and isinstance(value, dict) and "blocks" in value:
            print(key, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in value.items() if k != "blocks"})
        elif key.startswith(("B.", "C.")):
            print(key, value)
