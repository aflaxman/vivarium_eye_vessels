"""Line statistics of renderings with and without motion: python -I measure_lines_render.py PRESET OUT.json [N]

With motion: N acquisitions per eye drawn with randomise.draw. Without: the same draws with the motion
set to none, which shows what the pattern of the network alone gives (the meshes of the stand-in lie
in rows)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import analysis as an
import fitlib
import instrument as oi
import measure_render as mr
import randomise

name, out_path = sys.argv[1], Path(sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 30
preset = oi.PRESETS[name]
eyes = ("eye2001_6mm",) if preset.field_mm > 4 else ("eye2001_3mm", "eye2003_3mm")
records = {"with_motion": {"superficial": [], "deep": []}, "without_motion": {"superficial": [], "deep": []}}
for eye in eyes:
    scene = fitlib.scene_for(eye, preset)
    for seed in range(100, 100 + n):
        strengths = randomise.draw(preset, seed)
        for key, st in (("with_motion", strengths), ("without_motion", {**strengths, "motion": 0.0, "blinks": 0})):
            shot = oi.render(scene, seed=seed, strengths=st, slabs=("superficial", "deep"))
            valid = an.icon_mask(shot.images["superficial"].shape, preset.device, False)
            for slab in ("superficial", "deep"):
                records[key][slab].append(mr.line_record(shot.images[slab].astype(np.float32), valid))
out = {key: {slab: mr.line_summary(r) for slab, r in slabs.items()} for key, slabs in records.items()}
out_path.write_text(json.dumps(out, indent=1))
print(name, "lines done")
