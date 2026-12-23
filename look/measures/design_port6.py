"""Runs of a random design about a centre on the port of the package, many in one process.

    python design_port.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS

DESIGN.json: {"base": {setting: value}, "eyes": [..], "seed": .., "spread": 1.0,
"vary": {name: [how, centre, sd, least, most]}} with how "lin", "log" or "01" (0 or 1).
"""
from __future__ import annotations

import gc
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
T = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(T))
sys.path.insert(0, str(T / "probe"))

PAIRS = {"local_share": ("cam.display.local_background", 0), "local_um": ("cam.display.local_background", 1)}


def settings_of(base: dict, x: dict[str, float]) -> dict:
    s = json.loads(json.dumps(base))
    for name, value in x.items():
        if name in PAIRS:
            of, place = PAIRS[name]
            s[of] = [value if k == place else v for k, v in enumerate(s[of])]
        elif name == "sleeve":
            s["line_beyond_artery"], s["line_beyond_vein"] = 0.018 * value, 0.012 * value
        elif name == "run":
            s["fine_tree_run_low"], s["fine_tree_run_high"] = 0.28 * value, 0.55 * value
        elif name == "clear":
            s["fine_tree_clear_short"], s["fine_tree_clear_long"] = 0.026 * value, 0.042 * value
        elif name == "rim_wide":
            s["fine_tree_rim_lumen"], s["fine_tree_rim_lumen_out"] = 1.15 * value, 1.65 * value
        elif name == "rise":
            s["layer.rise_svp"] = [value, *s["layer.rise_svp"][1:]]
        elif name == "rim_slope":
            s["rim_um_per_mm"], s["fine_tree_rim_slope"] = 1000.0 * value, value
        elif name == "thin":
            s["fine_tree_thin"], s["taper_um_per_mm"], s["ease_um_per_mm"] = value, 800.0 * value, 800.0 * value
        elif name == "sleeve2":
            s["line_beyond_artery"], s["line_beyond_vein"] = 0.0215 * value, 0.0143 * value
        elif name == "noise_corr":
            s["cam.noise.0.corr_fast_px"], s["cam.noise.0.corr_slow_px"] = 0.85 * value, 0.60 * value
        else:
            s[name] = value
    if s.get("fine_tree_leave_short", 66.0) < s.get("fine_tree_leave_long", 32.0) + 4.0:
        s["fine_tree_leave_short"] = s["fine_tree_leave_long"] + 4.0
    return s


def draw(design: dict, k: int) -> dict[str, float]:
    rng = np.random.default_rng([int(design["seed"]), k])
    out = {}
    for name, (how, centre, sd, least, most) in design["vary"].items():
        z = float(np.clip(rng.standard_normal(), -2.2, 2.2)) * design.get("spread", 1.0)
        if how == "01":
            out[name] = float(z > 0)
            continue
        v = centre + sd * z if how == "lin" else centre * float(np.exp(sd * z))
        out[name] = float(np.clip(v, least, most))
    return out


def main() -> None:
    import chain
    from make_tiles import grey
    from numbers7 import numbers7 as numbers2

    design = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    folder = Path(sys.argv[2])
    first, last, worker, workers = (int(v) for v in sys.argv[3:7])
    folder.mkdir(parents=True, exist_ok=True)
    reference = grey(str(T.parent / "controls_19" / "terheyden.png"))
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}.json").exists() or (folder / f"{k}.failed.txt").exists():
            continue
        x = draw(design, k)
        eye = design["eyes"][int(np.random.default_rng([int(design["seed"]), k, 1]).integers(len(design["eyes"])))]
        began = time.time()
        try:
            s = settings_of(design["base"], x)
            made = chain.built(eye, s)
            raw = chain.as_print(chain.scanned(made, s, 1000 + k))
            Image.fromarray(raw).save(folder / f"{k}.png")
            found = {"eye": eye, "numbers": numbers2(raw, reference), "k": k, "x": x, "seconds": round(time.time() - began, 1)}
            (folder / f"{k}.json").write_text(json.dumps(found), encoding="utf-8")
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:], encoding="utf-8")
        made = None
        gc.collect()


if __name__ == "__main__":
    main()
