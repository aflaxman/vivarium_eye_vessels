"""X13b: the Triton superficial slab with the display of 3.11 (white 0.89 V, ceiling 240, JPEG 75) and with a
white per picture (99th percentile at grey 240, clipping at 255, JPEG 75), same signal and noise.
Histogram at the top, grain of wide vessels, beading."""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch
import measure_run as mr
import render_lib as rl

dev = ch.DEVICES["triton_3mm"]
exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))
PRESET = PRESETS["triton_3mm"]
G = ch.plateau_gain(dev.speckle_cv)
P = dev.pixels
out = {}
for net in ("mesh_2001_3", "units_2001_3"):
    nodes, segments, meta = ch.load_cached(net)
    cover, moving, info = ch.occupancy(nodes, segments, dev, flow=True)
    sig = ch.signals(cover, moving, dev)
    del cover, moving
    rr, cc = np.indices((P, P))
    q = np.hypot(rr - (P - 1) / 2, cc - (P - 1) / 2) * dev.pitch_um / 1000.0 / rl.zone_radius(meta)
    t = np.where(q <= 0.35, 0.0, np.where(q <= 1.0, 0.78 * (q - 0.35) / 0.65, np.minimum(1.0, 0.78 + 0.22 * (q - 1.0) / 0.5)))
    rows = {"ceiling": [], "per_picture": []}
    hist = {"ceiling": np.zeros(256), "per_picture": np.zeros(256)}
    for seed in (1, 2, 3):
        F = ch.smooth(ch.project(sig, dev, dev.speckle_cv, seed, noise_scale=0.0)["superficial"], dev)
        family, scale, offset, kmin, kper, cfast, cslow = PRESET["inner"]
        N = G * ch.zone_noise(ch.zone_field((P, P), cslow, cfast, np.random.default_rng([seed, 200])), family, scale, offset, kmin + kper * 102.0 * t)
        L = np.maximum(F, N) / G
        pics = {"ceiling": ch.display_spec(L, 0.89, 0.0, 256, 240, 75)}
        white = float(np.percentile(L, 99.0)) * 255.0 / 240.0
        pics["per_picture"] = ch.display_spec(L, white, 0.0, 256, 255, 75)
        for name, img in pics.items():
            m = mr.measure_scan({"superficial": img.astype(np.float32)}, dev.pitch_um, "triton_3mm")["superficial"]
            rows[name].append({k: float(m[k]) for k in ("V", "grey_p99", "wide_grain_cv", "ridge_beading_cv", "ridge_brightness_rel", "grey_p50_rel", "zone_mean_rel", "zone_sd_rel")})
            hist[name] += np.bincount(img.ravel(), minlength=256)
    out[net] = {}
    for name in rows:
        h = hist[name] / hist[name].sum()
        mean = {k: float(np.mean([r[k] for r in rows[name]])) for k in rows[name][0]}
        mean.update({"per_mille_at_226": 1000 * h[226], "per_mille_at_236": 1000 * h[236], "per_mille_at_240": 1000 * h[240], "per_mille_at_246": 1000 * h[246], "per_mille_at_255": 1000 * h[255], "share_238_to_241": float(h[238:242].sum()), "share_above_241": float(h[242:].sum())})
        out[net][name] = mean
        print(net, name, {k: round(v, 4) for k, v in mean.items()})
(Path(__file__).resolve().parent.parent / "x13b_triton_display.json").write_text(json.dumps(out, indent=1) + "\n")
print("real OCTAGON 3 mm superficial: V 239, 99th percentile 239, grain 0.062, beading 0.159, ridges 0.513; per mille at 226 / 236 / 240 / 246 / 255: 0.72 / 0.66 / 0.66 / 0.56 / 2.19; share 238 to 241 0.0026; above 241 0.0089")
