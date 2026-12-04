"""The avascular zone and the capillaries about the fovea over many eyes.

    python population.py FIRST LAST STEP OUT.jsonl

For every seed: grow the eye (not cached), make the network of a 1.7 x 1.7 mm field on the
fovea without the flow, measure, and append one line to OUT.
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

import build
import faz
import interchange as ix
import layers as layer_model
from vivarium_eye_vessels.retina import network, plexus

SIDE = 1.7


def measure_eye(seed: int, state=None, table=None) -> dict:
    start = time.time()
    if state is None:
        state = plexus.run(seed)
        table = network.vessel_network(state, seed)
    grown = time.time()
    nodes, segs, meta = build.make_network(seed, (0.0, 0.0), SIDE, eye=(state, table), with_flow=False)
    L = layer_model.Layers(seed, state["anat"])
    half = SIDE / 2
    z = faz.zone(nodes, segs, half)
    region = z.pop("region")
    outline = z.pop("outline_px")
    rings = faz.ring_density(nodes, segs, region, half)
    bed = segs["bed"].to_numpy()
    kind = segs["kind"].to_numpy()
    mesh = segs["strand"].to_numpy() >= 0
    circles = {name: faz.largest_circle_um(nodes, segs, mesh & (bed == code), half) for name, code in (("svp", ix.SUPERFICIAL), ("icp", ix.INTERMEDIATE), ("dcp", ix.DEEP))}
    # the retina on the measured outline and in the central subfield
    edge = np.column_stack([outline[:, 1] * faz.PIXEL - half, half - outline[:, 0] * faz.PIXEL])[::8]
    inner = L.inner_retina(edge)
    # at the four points where the outline meets the horizontal and the vertical through its centroid (Chui 2014)
    cx, cy = z["centroid"]
    rel = edge - [cx, cy]
    four = [edge[np.argmin(np.abs(rel[:, 1]) + 1e3 * (rel[:, 0] < 0))], edge[np.argmin(np.abs(rel[:, 1]) + 1e3 * (rel[:, 0] > 0))],
            edge[np.argmin(np.abs(rel[:, 0]) + 1e3 * (rel[:, 1] < 0))], edge[np.argmin(np.abs(rel[:, 0]) + 1e3 * (rel[:, 1] > 0))]]
    inner_four = L.inner_retina(np.array(four))
    theta = np.linspace(0, 2 * np.pi, 361)[:-1]
    design_area = float(0.5 * np.mean(L.faz_radius(theta) ** 2) * 2 * np.pi)
    engine_area = float(0.5 * np.mean(L.engine_zone_radius(theta) ** 2) * 2 * np.pi)
    rr = np.linspace(0.01, 0.5, 26)[:, None]
    th = np.linspace(0, 2 * np.pi, 25)[None, :-1]
    disc = np.column_stack([(rr * np.cos(th)).ravel(), (rr * np.sin(th)).ravel()])
    t = L.thickness(disc)
    weight = (rr * np.ones_like(th)).ravel()
    total = sum(t[k] for k in ("nfl", "gcl", "ipl", "inl", "opl", "onl", "pr"))
    centre = L.thickness(np.zeros((1, 2)))
    # the innermost arteriole or venule of the node table
    xy = nodes[["x", "y"]].to_numpy()
    tree = segs["role"].to_numpy() == build.TREE
    nearest_tree = float(np.hypot(*xy[segs["a"].to_numpy()[tree]].T).min()) if tree.any() else float("nan")
    return {
        "seed": seed,
        **z,
        **rings,
        **{f"largest_circle_{k}_um": v for k, v in circles.items()},
        "design_area": design_area,
        "engine_zone_area": engine_area,
        "inner_retina_on_outline_um": float(inner.mean()),
        "inner_retina_horizontal_um": float(inner_four[:2].mean()),
        "inner_retina_vertical_um": float(inner_four[2:].mean()),
        "central_subfield_um": float((total * weight).sum() / weight.sum()),
        "central_point_um": float(sum(centre[k][0] for k in ("nfl", "gcl", "ipl", "inl", "opl", "onl", "pr"))),
        "pit_width_factor": L.pit,
        "traits": {k: float(v) for k, v in L.eye.items()},
        "nearest_arteriole_or_venule_mm": nearest_tree,
        "seconds_grow": round(grown - start, 2),
        "seconds_network": round(time.time() - grown, 2),
    }


if __name__ == "__main__":
    first, last, step, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    for seed in range(first, last + 1, step):
        row = measure_eye(seed)
        with open(out, "a") as handle:
            handle.write(json.dumps(row) + "\n")
