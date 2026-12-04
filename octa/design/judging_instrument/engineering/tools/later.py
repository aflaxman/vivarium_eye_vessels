"""Room for later: what happens when a prototype is asked for things it was not fitted for.

    python [-I -B] later.py PROTOTYPE OUT.json

Every trial is run inside try/except; the record says whether it ran and what came out.
Network units_fovea3 (3 mm at the fovea), the network's own layers.
  devices   a Cirrus-like pattern (245 x 245 A-scans exported at 1024 px), a Spectralis-like square
            pattern (512 x 512 over 2.9 mm), a pattern with more A-scans than B-scans (384 x 256),
            mean projection in place of the maximum
  disease   capillaries without flow in a disc of 0.4 mm radius 0.8 mm temporal of the fovea
            (speed 0); all speeds times 0.2; a microaneurysm (a sphere of 60 um, a segment of no
            length) at (0.6, 0.6) mm
  volume    is there a volume to hand out
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import eng_lib as el  # noqa: E402

NETWORK = "units_fovea3"
PATCH = (-0.8, 0.0, 0.4)  # x, y, radius in mm (temporal of the fovea)
ANEURYSM = (0.6, 0.6, 0.030)  # x, y, radius in mm


def region(shape, field_mm: float, x: float, y: float, r: float) -> np.ndarray:
    n = shape[0]
    yy, xx = np.mgrid[:n, :n]
    px = -field_mm / 2 + (xx + 0.5) * field_mm / n
    py = field_mm / 2 - (yy + 0.5) * field_mm / n
    return np.hypot(px - x, py - y) <= r


def no_flow(nodes: pd.DataFrame, segments: pd.DataFrame) -> pd.DataFrame:
    xm = 0.5 * (nodes["x"].reindex(segments["a"]).to_numpy() + nodes["x"].reindex(segments["b"]).to_numpy())
    ym = 0.5 * (nodes["y"].reindex(segments["a"]).to_numpy() + nodes["y"].reindex(segments["b"]).to_numpy())
    inside = (np.hypot(xm - PATCH[0], ym - PATCH[1]) <= PATCH[2]) & (segments["kind"].to_numpy() == 3)
    out = segments.copy()
    speed = out["speed"].to_numpy(float).copy()
    speed[inside] = 0.0
    out["speed"] = speed
    return out


def with_aneurysm(nodes: pd.DataFrame, segments: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A sphere of 60 um at the depth of the nearest superficial capillary: one segment of no length."""
    a = segments["a"].to_numpy()
    pick = (segments["bed"].to_numpy() == 1) & (segments["kind"].to_numpy() == 3)
    xa, ya, za = (nodes[c].reindex(a).to_numpy() for c in ("x", "y", "depth"))
    nearest = np.argmin(np.where(pick, np.hypot(xa - ANEURYSM[0], ya - ANEURYSM[1]), np.inf))
    first = int(nodes.index.max()) + 1
    extra_nodes = pd.DataFrame({"x": [ANEURYSM[0]] * 2, "y": [ANEURYSM[1]] * 2, "depth": [za[nearest]] * 2}, index=[first, first + 1])
    row = {c: segments[c].iloc[nearest] for c in segments.columns}
    row.update({"a": first, "b": first + 1, "radius": ANEURYSM[2], "kind": 3, "bed": 1, "speed": np.nan, "flow": np.nan})
    return pd.concat([nodes, extra_nodes.reindex(columns=nodes.columns)]), pd.concat([segments, pd.DataFrame([row])], ignore_index=True)


def trial(name: str, run, result: dict) -> None:
    try:
        result[name] = {"ran": True, **run()}
    except Exception as error:
        result[name] = {"ran": False, "error": f"{type(error).__name__}: {error}", "where": traceback.format_exc().strip().splitlines()[-3:]}
    print(name, json.dumps(result[name], default=float)[:600], flush=True)


def physics() -> dict:
    oi, lb = el.physics_modules()
    nodes, segments, meta = el.load(NETWORK)
    centre = tuple(meta["field"]["centre"])
    layers = el.design_layers(NETWORK, meta)
    base = oi.PRESETS["angiovue_3mm"]
    table = lb.response(base, cache=el.PHYSICS_PROTO / f"response_{base.name}.json")
    clean = oi.Strengths.clean()
    result: dict = {}

    def shapes(preset, strengths=None, with_labels: bool = True, table_for=None) -> dict:
        out = oi.render(nodes, segments, layers, preset, centre=centre, seed=1, strengths=strengths, slabs=("superficial",))
        picture = out["slabs"]["superficial"]["picture"]
        found = {"picture_shape": list(picture.shape), "decorrelation_shape": list(out["slabs"]["superficial"]["decorrelation"].shape), "mean_grey": float(picture.mean()), "seconds": out["seconds"]}
        if with_labels:
            lab = lb.make(out, layers, preset, "superficial", meta=meta, centre=centre, table=table_for or table)
            found["label_shape"] = list(lab["lumen"].shape)
            found["label_fits_picture"] = bool(lab["lumen"].shape == picture.shape)
            if lab["lumen"].shape == picture.shape:
                found["r_lumen_label_with_picture"] = float(np.corrcoef(lab["lumen"].ravel().astype(float), picture.ravel().astype(float))[0, 1])
        return found

    trial("device: 245 x 245 A-scans, export 1024 px (Cirrus-like)", lambda: shapes(oi.replace(oi.PRESETS["plex_3mm"], name="cirrus_like", a_scans=245, b_scans=245, export_px=1024)), result)
    trial("device: 512 x 512 over 2.9 mm (Spectralis-like, square)", lambda: shapes(oi.replace(oi.PRESETS["plex_3mm"], name="spectralis_like", field_mm=2.9, a_scans=512, b_scans=512, export_px=512, repeats=7, interscan_ms=7.0)), result)
    trial("device: 384 A-scans x 256 B-scans", lambda: shapes(oi.replace(base, name="rect", a_scans=384, b_scans=256, export_px=384)), result)
    trial("device: mean projection", lambda: shapes(oi.replace(base, name="mean_projection", projection="mean")), result)

    def perfusion() -> dict:
        reference = oi.render(nodes, segments, layers, base, centre=centre, seed=1, strengths=clean, slabs=("superficial",))
        changed = oi.render(nodes, no_flow(nodes, segments), layers, base, centre=centre, seed=1, strengths=clean, slabs=("superficial",))
        lab = lb.make(changed, layers, base, "superficial", meta=meta, centre=centre, table=table)
        lab_before = lb.make(reference, layers, base, "superficial", meta=meta, centre=centre, table=table)
        inside = region(reference["slabs"]["superficial"]["signal"].shape, 3.0, *PATCH)
        return {
            "signal_in_patch_before": float(reference["slabs"]["superficial"]["signal"][inside].mean()),
            "signal_in_patch_after": float(changed["slabs"]["superficial"]["signal"][inside].mean()),
            "signal_outside_patch_after_over_before": float(changed["slabs"]["superficial"]["signal"][~inside].mean() / reference["slabs"]["superficial"]["signal"][~inside].mean()),
            "lumen_label_in_patch_before_after": [float(lab_before["lumen"][inside].mean() / 255), float(lab["lumen"][inside].mean() / 255)],
            "visible_label_in_patch_before_after": [float(lab_before["visible"][inside].mean()), float(lab["visible"][inside].mean())],
            "perfused_not_seen_before_after": [int(lab_before["perfused_not_seen"]), int(lab["perfused_not_seen"])],
            "label_that_marks_vessels_without_flow": "none: 'perfused_not_seen' is one count per slab",
        }

    trial("disease: capillaries without flow", perfusion, result)

    def slow() -> dict:
        reference = oi.render(nodes, segments, layers, base, centre=centre, seed=1, strengths=clean, slabs=("superficial",))["slabs"]["superficial"]["signal"]
        slowed = segments.copy()
        slowed["speed"] = slowed["speed"].to_numpy(float) * 0.2
        changed = oi.render(nodes, slowed, layers, base, centre=centre, seed=1, strengths=clean, slabs=("superficial",))["slabs"]["superficial"]["signal"]
        saturated = segments.copy()
        saturated["speed"] = np.nan
        full = oi.render(nodes, saturated, layers, base, centre=centre, seed=1, strengths=clean, slabs=("superficial",))["slabs"]["superficial"]["signal"]
        return {"mean_signal_speeds_as_given": float(reference.mean()), "mean_signal_speeds_x0.2": float(changed.mean()), "mean_signal_no_speeds_(saturated)": float(full.mean())}

    trial("disease: slow flow", slow, result)

    def aneurysm() -> dict:
        n2, s2 = with_aneurysm(nodes, segments)
        out = oi.render(n2, s2, layers, base, centre=centre, seed=1, strengths=clean, slabs=("superficial",))
        reference = oi.render(nodes, segments, layers, base, centre=centre, seed=1, strengths=clean, slabs=("superficial",))
        inside = region(out["slabs"]["superficial"]["signal"].shape, 3.0, *ANEURYSM)
        lab = lb.make(out, layers, base, "superficial", meta=meta, centre=centre, table=table)
        return {"signal_in_sphere_without": float(reference["slabs"]["superficial"]["signal"][inside].mean()), "signal_in_sphere_with": float(out["slabs"]["superficial"]["signal"][inside].mean()), "lumen_label_in_sphere": float(lab["lumen"][inside].mean() / 255), "visible_label_in_sphere": float(lab["visible"][inside].mean()), "pixels_in_sphere": int(inside.sum())}

    trial("disease: microaneurysm (segment of no length)", aneurysm, result)

    def volume() -> dict:
        out = oi.render(nodes, segments, layers, base, centre=centre, seed=1, slabs=("superficial",))
        v = out["acquired"]["volumes"]
        return {"volumes": len(v), "arrays_per_volume": sorted(k for k, a in v[0].items() if isinstance(a, np.ndarray)), "shape_bins_rows_columns": list(v[0]["with_replica"].shape), "dtype": str(v[0]["with_replica"].dtype), "bin_um": oi.BIN_UM, "megabytes_all_arrays": float(sum(a.nbytes for vol in v for a in vol.values() if isinstance(a, np.ndarray)) / 1e6), "merged_or_exported_volume": "no function: slabs are projected per volume and merged in the plane"}

    trial("volume as output", volume, result)
    return result


def export() -> dict:
    oi, lb, rz = el.export_modules()
    nodes, segments, meta = el.load(NETWORK)
    layers = el.design_layers(NETWORK, meta)
    used = el.flat_depth_nodes(nodes, layers, "ANGIOVUE")
    base = oi.PRESETS["angiovue_3mm"]
    result: dict = {}

    def shapes(preset) -> dict:
        scene = oi.Scene(used, segments, meta, preset)
        shot = oi.render(scene, seed=1, slabs=("superficial",))
        picture = shot.images["superficial"]
        lab = lb.labels(scene, shot, fine=True)
        found = {"picture_shape": list(picture.shape), "linear_shape": list(shot.linear["superficial"].shape), "mean_grey": float(picture.mean()), "label_shape": list(lab["lumen_superficial"].shape), "fine_label_shape": list(lab["lumen_superficial_fine"].shape)}
        found["label_fits_picture"] = bool(lab["lumen_superficial"].shape == picture.shape)
        if found["label_fits_picture"]:
            found["r_lumen_label_with_picture"] = float(np.corrcoef(lab["lumen_superficial"].ravel(), picture.ravel().astype(float))[0, 1])
        return found

    trial("device: 245 x 245 A-scans, export 1024 px (Cirrus-like)", lambda: shapes(oi.with_preset(oi.PRESETS["plex_3mm"], name="cirrus_like", pixels=245, export_pixels=1024)), result)
    trial("device: 512 x 512 over 2.9 mm (Spectralis-like, square)", lambda: shapes(oi.with_preset(oi.PRESETS["plex_3mm"], name="spectralis_like", field_mm=2.9, pixels=512, export_pixels=512, repeats=7, interscan_ms=7.0)), result)
    result["device: 384 A-scans x 256 B-scans"] = {"ran": False, "error": "not expressible: the preset has one number `pixels` for A-scans per B-scan and B-scans per volume"}
    result["device: mean projection"] = {"ran": False, "error": "not expressible: the maximum over layers is written into render (np.maximum); there is no projection setting"}

    def perfusion() -> dict:
        found = {}
        for label, preset in (("as fitted (alpha0 None)", base), ("alpha0_per_ms = 2", oi.with_preset(base, alpha0_per_ms=2.0))):
            scene_before = oi.Scene(used, segments, meta, preset)
            scene_after = oi.Scene(used, no_flow(nodes, segments), meta, preset)
            before, after = oi.render(scene_before, seed=1, strengths=dict(oi.QUIET), slabs=("superficial",)), oi.render(scene_after, seed=1, strengths=dict(oi.QUIET), slabs=("superficial",))
            lab_before, lab_after = lb.labels(scene_before, before, fine=False), lb.labels(scene_after, after, fine=False)
            inside = region(before.clean["superficial"].shape, 3.0, *PATCH)
            found[label] = {
                "signal_in_patch_before": float(before.clean["superficial"][inside].mean()),
                "signal_in_patch_after": float(after.clean["superficial"][inside].mean()),
                "lumen_label_in_patch_before_after": [float(lab_before["lumen_superficial"][inside].mean()), float(lab_after["lumen_superficial"][inside].mean())],
                "visible_label_in_patch_before_after": [float(lab_before["visible_superficial"][inside].mean()), float(lab_after["visible_superficial"][inside].mean())],
                "policy_rose_thin_in_patch_before_after": [float(lab_before["policy_rose_thin"][inside].mean()), float(lab_after["policy_rose_thin"][inside].mean())],
            }
        found["label_that_marks_vessels_without_flow"] = "none"
        return found

    trial("disease: capillaries without flow", perfusion, result)

    def slow() -> dict:
        found = {}
        for label, preset in (("as fitted (alpha0 None)", base), ("alpha0_per_ms = 2", oi.with_preset(base, alpha0_per_ms=2.0))):
            slowed = segments.copy()
            slowed["speed"] = slowed["speed"].to_numpy(float) * 0.2
            a = oi.render(oi.Scene(used, segments, meta, preset), seed=1, strengths=dict(oi.QUIET), slabs=("superficial",)).clean["superficial"]
            b = oi.render(oi.Scene(used, slowed, meta, preset), seed=1, strengths=dict(oi.QUIET), slabs=("superficial",)).clean["superficial"]
            found[label] = {"mean_signal_speeds_as_given": float(a.mean()), "mean_signal_speeds_x0.2": float(b.mean())}
        return found

    trial("disease: slow flow", slow, result)

    def aneurysm() -> dict:
        n2, s2 = with_aneurysm(nodes, segments)
        used2 = el.flat_depth_nodes(n2, layers, "ANGIOVUE")
        scene = oi.Scene(used2, s2, meta, base)
        shot = oi.render(scene, seed=1, strengths=dict(oi.QUIET), slabs=("superficial",))
        reference = oi.render(oi.Scene(used, segments, meta, base), seed=1, strengths=dict(oi.QUIET), slabs=("superficial",))
        lab = lb.labels(scene, shot, fine=False)
        inside = region(shot.clean["superficial"].shape, 3.0, *ANEURYSM)
        return {"signal_in_sphere_without": float(reference.clean["superficial"][inside].mean()), "signal_in_sphere_with": float(shot.clean["superficial"][inside].mean()), "lumen_label_in_sphere": float(lab["lumen_superficial"][inside].mean()), "visible_label_in_sphere": float(lab["visible_superficial"][inside].mean()), "pixels_in_sphere": int(inside.sum())}

    trial("disease: microaneurysm (segment of no length)", aneurysm, result)
    result["volume as output"] = {"ran": False, "error": "no volume exists: every step works on layer pictures in the plane of the en face image"}
    return result


if __name__ == "__main__":
    prototype, path = sys.argv[1], Path(sys.argv[2])
    found = physics() if prototype == "physics" else export()
    found["_peak_mb"] = el.peak_mb()
    path.write_text(json.dumps(found, indent=1, default=float))
