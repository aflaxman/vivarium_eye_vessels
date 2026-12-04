"""Where do the wide vessels lie against the device's superficial slab? No rendering.

    python -I -B wide_in_slab.py OUT.json

For every network and device rule, of the length (inside the field) of the vessels with a lumen
of 20 um and more: the share whose axis lies below the lower boundary of the superficial slab
(the export prototype, which sorts segments into slabs by the depth of their axis, draws these
in the deep slab only), and of those the share whose lumen still reaches up into the superficial
slab by 5 um or more (a volume, and a real device, shows them in the superficial slab too).
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    sys.path.insert(0, extra)
import numpy as np
import eng_lib as el

out = {}
for name in el.NETWORKS:
    if name.startswith("standin"):
        continue
    nodes, segments, meta = el.load(name)
    layers = el.design_layers(name, meta)
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    xa, ya, za = (nodes[c].reindex(a).to_numpy(float) for c in ("x", "y", "depth"))
    xb, yb, zb = (nodes[c].reindex(b).to_numpy(float) for c in ("x", "y", "depth"))
    r = segments["radius"].to_numpy(float) * 1000.0
    xm, ym, zm = 0.5 * (xa + xb), 0.5 * (ya + yb), 500.0 * (za + zb)
    cx, cy = meta["field"]["centre"]; half = meta["field"]["side"] / 2
    inside = (np.abs(xm - cx) <= half) & (np.abs(ym - cy) <= half)
    length = np.hypot(xa - xb, ya - yb)
    wide = inside & (r >= 10.0)
    out[name] = {"wide_length_mm": float(length[wide].sum())}
    line = f"{name:18s} wide length {length[wide].sum():6.1f} mm"
    for device in ("ANGIOVUE", "TRITON", "ZEISS"):
        top, mid, low = el.device_bounds(layers, device, xm, ym)
        below = wide & (zm >= mid)
        reaches = below & (zm - r <= mid - 5.0)
        beyond = wide & (zm >= low)
        share = float(length[below].sum() / max(length[wide].sum(), 1e-9))
        out[name][device] = {"axis_below_superficial_slab": share, "of_those_lumen_reaches_into_it": float(length[reaches].sum() / max(length[below].sum(), 1e-9)), "axis_below_deep_slab": float(length[beyond].sum() / max(length[wide].sum(), 1e-9)), "median_slab_bottom_um": float(np.median(mid[wide])) if wide.any() else None}
        line += f" | {device}: axis below superficial {share:.2f} (lumen reaches up {out[name][device]['of_those_lumen_reaches_into_it']:.2f}); below deep {out[name][device]['axis_below_deep_slab']:.2f}"
    print(line, flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
