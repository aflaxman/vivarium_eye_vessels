"""Avascular zones of many eyes, made with each design's own generator (the judge's unchanged
copy of the prototype) and measured with the judge's own code.

zones_many.py DESIGN FIRST LAST     (one design per process: the prototypes share module names)

- mesh: the outline it designs for an eye, Layers(seed, anat).faz_radius(theta), 720 directions.
- units: the points of its terminal ring, field.outline(eye, seed, 0, spacing, wobble).
- growth: its superficial plexus about the fovea of an eye that is not grown (the steps of its
  population.planned_zone up to the lines), the zone taken as in fovea.py from the judge's raster.
The landmarks of an eye come from plexus.anatomy with the generator of the seed, as all three
designs take them; for seeds 2001 and 57 they are compared with the landmarks of the grown eye.
Measures: area, acircularity (perimeter over that of the circle of equal area), axis ratio and
direction of the ellipse with the same second moments. Appends to anatomy_work/zones_many_DESIGN.json."""

from __future__ import annotations

import json
import pickle
import sys
import time

import numpy as np

from paths import WORK

design, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sys.path.insert(0, str(WORK / "build" / design / "proto"))
from vivarium_eye_vessels.retina import plexus  # noqa: E402


def anatomy(seed: int) -> dict:
    with np.errstate(all="ignore"):
        return plexus.anatomy(np.random.default_rng(seed), plexus.parameters())


def polygon_measures(x: np.ndarray, y: np.ndarray) -> dict:
    """Area, perimeter and second moments of a closed polygon (the judge's own formulas)."""
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    signed = 0.5 * cross.sum()
    area = abs(signed)
    perimeter = float(np.hypot(x1 - x, y1 - y).sum())
    cx = ((x + x1) * cross).sum() / (6 * signed)
    cy = ((y + y1) * cross).sum() / (6 * signed)
    u, v, u1, v1 = x - cx, y - cy, x1 - cx, y1 - cy
    c = (u * v1 - u1 * v) * np.sign(signed)
    sxx = (c * (u * u + u * u1 + u1 * u1)).sum() / 12  # integral of x^2
    syy = (c * (v * v + v * v1 + v1 * v1)).sum() / 12
    sxy = (c * (u * v1 + 2 * u * v + 2 * u1 * v1 + u1 * v)).sum() / 24
    values, vectors = np.linalg.eigh(np.array([[sxx, sxy], [sxy, syy]]))
    major = vectors[:, 1]
    angle = (np.degrees(np.arctan2(major[1], major[0])) + 90) % 180 - 90
    return {"area_mm2": float(area), "perimeter_mm": perimeter, "acircularity": float(perimeter / (2 * np.sqrt(np.pi * area))), "axis_ratio": float(np.sqrt(values[1] / values[0])), "long_axis_deg": float(angle), "effective_diameter_um": float(2000 * np.sqrt(area / np.pi))}


def one(seed: int) -> dict:
    anat = anatomy(seed)
    if design == "mesh":
        import layers as mesh_layers

        theta = np.linspace(0, 2 * np.pi, 720, endpoint=False)
        r = mesh_layers.Layers(seed, anat).faz_radius(theta)
        return polygon_measures(r * np.cos(theta), r * np.sin(theta))
    if design == "units":
        import beds as units_beds
        import field as units_field
        import layers as units_layers

        eye = units_layers.eye_traits(seed, anat)
        ring = units_field.outline(eye, seed, 0.0, units_beds.PARAMS["ring_spacing"], units_beds.PARAMS["ring_wobble"])
        return polygon_measures(ring[:, 0], ring[:, 1]) | {"points": int(len(ring))}
    if design == "growth":
        import beds as growth_beds

        import fovea as fv
        from synthetic import make_net

        small = dict(tile=0.1, halo=0.1, tile_inset=0.05, margin=0.3)
        field = growth_beds.Field({"anat": anat}, None, seed, (0.0, 0.0), 1.4, params=small)
        field.vessel_distance = lambda xy, which: (np.full(len(xy), np.inf), np.zeros(len(xy)), np.zeros(len(xy), int), np.zeros(len(xy)))
        field.plexus_of("svp")
        e = field.g.edges()
        xy, _ = field.g.nodes()
        xy = growth_beds.round_corners(xy, e["a"], e["b"], e["role"], np.ones(len(xy), bool))
        use = (e["bed"] == growth_beds.BED_CODE["svp"]) & np.isin(e["role"], (growth_beds.MESH, growth_beds.RING))
        net = make_net(np.asarray(xy, float), np.zeros(len(xy)), np.asarray(e["a"])[use], np.asarray(e["b"])[use], 0.003)
        region, info = fv.zone_region(net, np.ones(net.n_segments, bool))
        if region is None:
            return {"closed": False}
        m = fv.zone_measures(region)
        return {"area_mm2": m["area_mm2"], "acircularity": m["outline_2um"].get("acircularity"), "acircularity_outline_10um": m["outline_10um"].get("acircularity"), "axis_ratio": m["axis_ratio"], "long_axis_deg": m["long_axis_deg_from_horizontal"], "effective_diameter_um": m["effective_diameter_um"]}
    raise SystemExit("unknown design")


def main() -> None:
    path = WORK / f"zones_many_{design}.json"
    result = json.loads(path.read_text()) if path.exists() else {"eyes": {}}
    # the landmarks that the shortcut gives against those of a grown eye
    checks = {}
    for seed in (2001, 57):
        with open(WORK / "build" / "cache_shared" / f"eye{seed}.pkl", "rb") as handle:
            state, _ = pickle.load(handle)
        grown, quick = state["anat"], anatomy(seed)
        checks[str(seed)] = bool(np.allclose(grown["disc"], quick["disc"]) and np.isclose(grown["faz"]["radius"], quick["faz"]["radius"]) and np.isclose(grown["disc_radius"], quick["disc_radius"]))
    result["landmarks_without_growth_equal_those_of_the_grown_eye"] = checks
    start = time.time()
    for seed in range(first, last + 1):
        if str(seed) in result["eyes"]:
            continue
        result["eyes"][str(seed)] = one(seed)
        if seed % 20 == 0:
            path.write_text(json.dumps(result) + "\n")
            print(design, seed, round(time.time() - start, 1), "s", flush=True)
    rows = [r for r in result["eyes"].values() if "area_mm2" in r]
    summary = {"eyes": len(result["eyes"]), "with_a_closed_zone": len(rows)}
    for key in ("area_mm2", "acircularity", "acircularity_outline_10um", "axis_ratio", "effective_diameter_um", "long_axis_deg"):
        v = np.array([r[key] for r in rows if r.get(key) is not None], float)
        if len(v):
            q5, q25, q50, q75, q95 = np.quantile(v, [0.05, 0.25, 0.5, 0.75, 0.95])
            summary[key] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "median": float(q50), "min": float(v.min()), "max": float(v.max()), "p5": float(q5), "p95": float(q95), "iqr": float(q75 - q25)}
    angle = np.array([r["long_axis_deg"] for r in rows], float)
    summary["share_more_than_15deg_from_both_axes"] = float(((np.abs(angle) > 15) & (np.abs(angle) < 75)).mean())
    result["summary"] = summary
    path.write_text(json.dumps(result) + "\n")
    print(design, json.dumps(summary))


if __name__ == "__main__":
    main()
