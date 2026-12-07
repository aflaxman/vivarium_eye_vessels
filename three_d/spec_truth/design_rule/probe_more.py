"""More probes for the proposal on the rule of the truth volume. Simulated things only.

Usage: probe_more.py pattern OUT_JSON
       probe_more.py tilt OUT_JSON
       probe_more.py crossings OUT_JSON PREFIX [PREFIX ...]

pattern    sixteen sample lines to an A-scan placed in two other ways than at the centres
           of its 4 x 4 fine pixels, on planted tubes, against 256 lines to an A-scan
tilt       a tube that is nearly along the beam, on both sides of the limit below which
           the scratch code takes it as upright
crossings  the crossings that the description of a prototype network lists: the two
           pieces that cross there, their depths, and whether the order is the listed one
"""

from __future__ import annotations

import json
import sys
import time
from typing import Any

import numpy as np

TRUTH = (
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b"
    "/scratchpad/three_d/exp1/truth"
)
sys.path.insert(0, TRUTH)
import tubes as tb  # noqa: E402

# one line in every fine pixel of an A-scan, sixteen different x and sixteen different y
NET = np.array([0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15])
LATTICE = (7 * np.arange(16) + 3) % 16


def one_tube(a: np.ndarray, b: np.ndarray, radius: float) -> tb.Tubes:
    return tb.Tubes(
        a[None].astype(np.float64),
        b[None].astype(np.float64),
        np.array([radius]),
        np.array([3], dtype=np.int8),
        np.array([1], dtype=np.int8),
        np.array([0]),
    )


def by_lines(truth: tb.Truth, rows_of_columns: np.ndarray | None, count: int) -> np.ndarray:
    """Share of every voxel from a store with 16 fine columns to an A-scan: all 256 lines
    of an A-scan, or the sixteen at (column c, row ``rows_of_columns[c]``)."""
    plane = truth.plane
    layer = truth.first_layer + np.repeat(np.arange(truth.layers), np.diff(truth.offsets))
    row, column = np.divmod(truth.pixel.astype(np.int64), plane.side)
    keep = (layer >= 0) & (layer < 2 * count)
    lines = 256
    if rows_of_columns is not None:
        keep &= rows_of_columns[column % 16] == row % 16
        lines = 16
    share = np.zeros((count, plane.a_scans, plane.a_scans))
    at = (layer[keep] // 2, row[keep] // 16 - plane.beyond, column[keep] // 16 - plane.beyond)
    np.add.at(share, at, truth.height_um[keep])
    return share / (lines * 5.0)


def pattern() -> dict[str, Any]:
    rng = np.random.default_rng(20261206)
    scans, beyond, count = 24, 2, 44
    directions = {
        "level, along the rows": np.array([1.0, 0.0, 0.0]),
        "level, along the columns": np.array([0.0, 1.0, 0.0]),
        "level, 30 degrees in the plane": np.array([0.8660254037844386, 0.5, 0.0]),
        "level, 45 degrees in the plane": np.array([0.7071067811865476, 0.7071067811865476, 0.0]),
        "45 degrees down": np.array([0.7071067811865476, 0.0, 0.7071067811865476]),
        "along the beam": np.array([0.0, 0.0, 1.0]),
    }
    found: dict[str, Any] = {"seed": 20261206, "places": 24, "rows": []}
    for pitch in (10.0, 18.75):
        for diameter in (4.0, 6.0, 8.0, 12.0, 20.0):
            radius, long = diameter / 2, 60.0
            exact = np.pi * radius**2 * long + 4.0 / 3.0 * np.pi * radius**3
            for name, unit in directions.items():
                kept: dict[str, dict[str, list[float]]] = {
                    rule: {"ratio": [], "rms": [], "worst": []}
                    for rule in ("centres_4x4", "net_16", "lattice_16")
                }
                for _ in range(24):
                    centre = np.array(
                        [
                            (beyond + scans / 2) * pitch + rng.uniform(0, pitch),
                            (beyond + scans / 2) * pitch + rng.uniform(0, pitch),
                            110.0 + rng.uniform(0, 5.0),
                        ]
                    )
                    a, b = centre - 0.5 * long * unit, centre + 0.5 * long * unit
                    tubes = one_tube(a, b, radius)
                    fine = tb.draw(tubes, tb.Plane(scans, pitch, beyond, 16), lines=False)
                    reference = by_lines(fine, None, count)
                    coarse = tb.draw(tubes, tb.Plane(scans, pitch, beyond, 4), lines=False)
                    shares = {
                        "centres_4x4": tb.voxels(coarse, 0.0, 5.0, count)["lumen"].astype(float),
                        "net_16": by_lines(fine, NET, count),
                        "lattice_16": by_lines(fine, LATTICE, count),
                    }
                    cell = pitch * pitch * 5.0
                    for rule, share in shares.items():
                        some = (reference > 0) | (share > 0)
                        gap = (share - reference)[some]
                        kept[rule]["ratio"].append(float(share.sum() * cell / exact))
                        kept[rule]["rms"].append(float(np.sqrt((gap * gap).mean())))
                        kept[rule]["worst"].append(float(np.abs(gap).max()))
                row: dict[str, Any] = {"pitch_um": pitch, "diameter_um": diameter, "direction": name}
                for rule, of in kept.items():
                    r = np.array(of["ratio"])
                    row[rule] = {
                        "volume_over_exact": [
                            round(float(r.min()), 4),
                            round(float(r.mean()), 4),
                            round(float(r.max()), 4),
                        ],
                        "volume_sd": round(float(r.std()), 4),
                        "share_rms": round(float(np.mean(of["rms"])), 4),
                        "share_worst": round(float(np.max(of["worst"])), 4),
                    }
                found["rows"].append(row)
    return found


def tilt() -> dict[str, Any]:
    plane, count = tb.Plane(24, 10.0, 2, 4), 44
    radius, long = 4.0, 60.0
    exact = np.pi * radius**2 * long + 4.0 / 3.0 * np.pi * radius**3
    centre = np.array([141.7, 143.1, 111.3])
    found: dict[str, Any] = {"diameter_um": 8.0, "length_um": long, "rows": []}
    first = None
    for angle in (0.0, 1e-9, 5e-7, 9.9e-7, 1.01e-6, 2e-6, 1e-5, 1e-4, 1e-3):
        unit = np.array([np.sin(angle), 0.0, np.cos(angle)])
        tubes = one_tube(centre - 0.5 * long * unit, centre + 0.5 * long * unit, radius)
        share = tb.voxels(tb.draw(tubes, plane, lines=False), 0.0, 5.0, count)["lumen"]
        share = share.astype(np.float64)
        first = share if first is None else first
        found["rows"].append(
            {
                "angle_to_the_beam_rad": angle,
                "volume_over_exact": float(share.sum() * 500.0 / exact),
                "largest_change_of_a_share_against_upright": float(np.abs(share - first).max()),
            }
        )
    return found


def crossings(prefixes: list[str]) -> dict[str, Any]:
    import pandas as pd

    from vivarium_eye_vessels.octa import scene

    found: dict[str, Any] = {"eyes": []}
    for prefix in prefixes:
        nodes = pd.read_parquet(prefix + "_nodes.parquet")
        segments = pd.read_parquet(prefix + "_segments.parquet")
        meta = json.load(open(prefix + ".json"))
        layer_grid = dict(np.load(prefix + "_layers.npz"))
        nodes, segments, meta, _ = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
        xyz = nodes[["x", "y", "depth"]].to_numpy(dtype=np.float64) * 1000.0
        a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
        radius = segments["radius"].to_numpy(dtype=np.float64) * 1000.0
        kind = segments["kind"].to_numpy()
        middle = 0.5 * (xyz[a, :2] + xyz[b, :2])
        centre = np.array(meta["field"]["centre"], dtype=np.float64) * 1000.0
        half = 500.0 * float(meta["field"]["side"])
        listed = meta.get("crossings", [])
        rows = []
        for entry in listed:
            place = np.array([entry["x"], entry["y"]], dtype=np.float64) * 1000.0
            if np.abs(place - centre).max() > half:
                continue
            near = np.abs(middle - place).max(axis=1) < 60.0
            arteries, veins = np.flatnonzero(near & (kind == 1)), np.flatnonzero(near & (kind == 2))
            best = None
            for i in arteries:
                p, r = xyz[a[i]], xyz[b[i]] - xyz[a[i]]
                for j in veins:
                    q, s = xyz[a[j]], xyz[b[j]] - xyz[a[j]]
                    cross = r[0] * s[1] - r[1] * s[0]
                    if cross == 0.0:
                        continue
                    t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / cross
                    u = ((q[0] - p[0]) * r[1] - (q[1] - p[1]) * r[0]) / cross
                    if not (0.0 <= t <= 1.0 and 0.0 <= u <= 1.0):
                        continue
                    at = p[:2] + t * r[:2]
                    off = float(np.sqrt(((at - place) ** 2).sum()))
                    if best is None or off < best[0]:
                        best = (off, p[2] + t * r[2], q[2] + u * s[2], radius[i], radius[j])
            if best is None:
                rows.append(None)
                continue
            off, za, zv, ra, rv = best
            rows.append(
                {
                    "off_um": float(off),
                    "artery_above": bool(za < zv),
                    "listed_artery_on_top": bool(entry["artery_on_top"]),
                    "between_walls_um": float(abs(za - zv) - (ra + rv)),
                    "between_axes_um": float(abs(za - zv)),
                }
            )
        some = [row for row in rows if row is not None and row["off_um"] <= 2.0]
        found["eyes"].append(
            {
                "network": prefix.rsplit("/", 1)[-1],
                "listed": len(listed),
                "listed_in_the_field": len(rows),
                "no_two_pieces_found_that_cross_within_60_um": sum(row is None for row in rows),
                "found_within_2_um_of_the_listed_place": len(some),
                "order_of_the_depths_is_the_listed_one": int(
                    sum(row["artery_above"] == row["listed_artery_on_top"] for row in some)
                ),
                "lumens_through_each_other_along_the_beam": int(
                    sum(row["between_walls_um"] < 0 for row in some)
                ),
                "of_them_with_the_order_as_listed": int(
                    sum(
                        row["between_walls_um"] < 0
                        and row["artery_above"] == row["listed_artery_on_top"]
                        for row in some
                    )
                ),
                "between_axes_um_median": float(np.median([row["between_axes_um"] for row in some]))
                if some
                else None,
                "between_walls_um_least": float(min(row["between_walls_um"] for row in some))
                if some
                else None,
            }
        )
    return found


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "pattern":
        result = pattern()
    elif mode == "tilt":
        result = tilt()
    else:
        result = crossings(sys.argv[3:])
    result["script"] = "design_rule/probe_more.py " + mode
    result["made_utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime())
    json.dump(result, open(out, "w"), indent=1)
    print("written", out)
