"""What do the three designs' layer descriptions say on the disc? No rendering.

    python disc_layers.py OUT.json

For each design's disc field: the boundaries (um below the inner limiting membrane) and the two
slab boundaries of each device rule on a line from the field centre outwards, and the depth of the
wide vessels (lumen 20 um and more) in rings round the centre.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402

import eng_lib as el  # noqa: E402

out = {}
for name in ("mesh_disc4p5", "units_disc4p5", "growth_disc4p5"):
    nodes, segments, meta = el.load(name)
    layers = el.design_layers(name, meta)
    cx, cy = meta["field"]["centre"]
    disc = meta.get("anat", {}).get("disc"), meta.get("anat", {}).get("disc_radius")
    radii = np.array([0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 2.0])
    rows = {}
    for angle_name, angle in (("temporal", np.pi), ("superior", np.pi / 2)):
        x, y = cx + radii * np.cos(angle), cy + radii * np.sin(angle)
        entry = {b: [round(float(v), 1) for v in layers.boundary(b, x, y)] for b in ("ILM", "NFL_GCL", "IPL_INL", "OPL_ONL", "RPE")}
        for device in ("ANGIOVUE", "TRITON", "ZEISS"):
            top, mid, low = el.device_bounds(layers, device, x, y)
            entry[device + "_superficial_bottom"] = [round(float(v), 1) for v in mid]
            entry[device + "_deep_bottom"] = [round(float(v), 1) for v in low]
        rows[angle_name] = entry
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    xm = 0.5 * (nodes["x"].reindex(a).to_numpy(float) + nodes["x"].reindex(b).to_numpy(float))
    ym = 0.5 * (nodes["y"].reindex(a).to_numpy(float) + nodes["y"].reindex(b).to_numpy(float))
    zm = 500.0 * (nodes["depth"].reindex(a).to_numpy(float) + nodes["depth"].reindex(b).to_numpy(float))
    r = segments["radius"].to_numpy(float) * 1000.0
    rho = np.hypot(xm - cx, ym - cy)
    rings = {}
    for lo, hi in ((0.0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.25)):
        pick = (rho >= lo) & (rho < hi)
        wide = pick & (r >= 10.0)
        rings[f"{lo}-{hi} mm"] = {
            "segments": int(pick.sum()),
            "capillary_segments": int((pick & (segments["kind"].to_numpy() == 3)).sum()),
            "wide_axis_depth_um_p5_p50_p95": [round(float(v), 0) for v in np.percentile(zm[wide], [5, 50, 95])] if wide.any() else None,
            "all_axis_depth_um_p5_p50_p95": [round(float(v), 0) for v in np.percentile(zm[pick], [5, 50, 95])] if pick.any() else None,
            "share_of_segments_below_205um": round(float((zm[pick] > 205.0).mean()), 3) if pick.any() else None,
        }
    out[name] = {"field_centre": [cx, cy], "disc": disc, "radii_mm": radii.tolist(), "lines": rows, "rings": rings, "layer_source": layers.source}
    print(name, "centre", (cx, cy), "disc", disc, layers.source)
    for angle_name, entry in rows.items():
        print("  ", angle_name, "radii", radii.tolist())
        for key, values in entry.items():
            print(f"     {key:28s}", values)
    for ring, entry in rings.items():
        print("  ", ring, entry)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
