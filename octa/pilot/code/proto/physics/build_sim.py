"""Step 1 of the build: render the stand-in networks with every preset, save the pictures and
the matched measurements.

    python build_sim.py OUT_DIR

Writes OUT_DIR/pictures/<preset>/<eye>_seed<n>_<slab>.png and OUT_DIR/sim_measures.json.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image

import measure_render
import octa_instrument as oi

SLABS = {
    "angiovue_3mm": ("superficial", "deep_complex", "all"),
    "angiovue_6mm_hd": ("superficial", "deep_complex"),
    "triton_3mm": ("superficial", "deep_complex", "all"),
    "triton_6mm": ("superficial", "deep_complex"),
    "plex_3mm": ("superficial", "deep_complex", "all", "retina"),
    "plex_6mm": ("superficial", "deep_complex"),
}


def main() -> None:
    out_dir = Path(sys.argv[1])
    only = sys.argv[2:] or list(SLABS)
    path = out_dir / "sim_measures.json"
    results = json.loads(path.read_text()) if path.exists() else {}
    for name in only:
        preset = oi.PRESETS[name]
        eyes = ("eye2001_3mm", "eye2003_3mm") if preset.field_mm < 4 else ("eye2001_6mm",)
        start = time.time()
        res = measure_render.measure_preset(preset, eyes=eyes, seeds=(1, 2), slabs=SLABS[name], keep=True)
        folder = out_dir / "pictures" / name
        folder.mkdir(parents=True, exist_ok=True)
        for (eye, seed), pictures in res.pop("pictures").items():
            for slab, picture in pictures.items():
                Image.fromarray(picture).save(folder / f"{eye}_seed{seed}_{slab}.png")
        widths = res.pop("widths")
        res["width_table"] = measure_render.width_table(widths)
        res["preset"] = {k: (v if not isinstance(v, dict) else {a: list(map(list, b)) for a, b in v.items()}) for k, v in preset.__dict__.items()}
        results[name] = res
        print(f"{name}: {time.time() - start:.0f} s, {res['seconds_per_render']:.1f} s per render", flush=True)
        path.write_text(json.dumps(results, indent=1, default=float))


if __name__ == "__main__":
    main()
