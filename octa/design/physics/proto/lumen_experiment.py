"""What the capillary model must deliver: the stand-in rendered again with capillary lumens of
the size histology gives (the radii of the capillaries times 1.35: 7.6 um instead of 5.6 um).
The network on disk is not changed; a scaled copy of the segment table is rendered.

    python lumen_experiment.py BUILD_DIR
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image

import interchange as ix
import measure
import measure_real
import measure_render
import octa_instrument as oi


def main() -> None:
    build = Path(sys.argv[1])
    preset = oi.PRESETS["angiovue_3mm"]
    um = 1000.0 * preset.field_mm / preset.export_px
    out = {}
    for label, factor in (("stand-in lumens (5.6 um)", 1.0), ("lumens times 1.35 (7.6 um)", 1.35)):
        rows = {"superficial": [], "deep_complex": []}
        for eye in ("eye2001_3mm", "eye2003_3mm"):
            nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
            scaled = segments.copy()
            scaled.loc[scaled["kind"] == oi.CAPILLARY, "radius"] *= factor
            result = oi.render(nodes, scaled, measure_render.standin_layers(meta), preset, seed=1, slabs=("superficial", "deep_complex"))
            for slab in rows:
                picture = result["slabs"][slab]["picture"]
                rows[slab].append(measure_real.flatten(measure.measure_picture(picture.astype(float), um)))
                if eye == "eye2001_3mm":
                    Image.fromarray(picture).save(build / f"lumen_{'thin' if factor == 1.0 else 'wide'}_{slab}.png")
        out[label] = {slab: {k: v["median"] for k, v in measure_real.summarise(value).items() if k in ("plateau.plateau", "ridges.thin_peak_rel_median", "ridges.thin_fwhm_median", "grey.p25", "grey.p50", "grey.p75", "grey.p95", "grey.p99")} for slab, value in rows.items()}
    (build / "lumen_experiment.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
