"""Time and peak memory per image: python -I timing.py PRESET  (one process per preset; prints JSON)."""
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import instrument as oi
import labels as lb
import standin


def peak_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


name = sys.argv[1]
preset = oi.PRESETS[name]
eye = "eye2001_6mm" if preset.field_mm > 4 else "eye2001_3mm"
nodes, segments, meta = standin.load(eye)
out = {"preset": name, "eye": eye, "segments": int(len(segments)), "pixels": preset.pixels, "baseline_mb": peak_mb()}
t = time.perf_counter()
scene = oi.Scene(nodes, segments, meta, preset)
out["scene_s"] = time.perf_counter() - t
shot = oi.render(scene, seed=0)  # fills the cache of noise-free layers
out["segments_in_field"] = int(len(scene.segments))
out["layers"] = len(scene.layers)
out["scene_peak_mb"] = peak_mb()
times = []
for seed in (1, 2, 3):
    t = time.perf_counter()
    shot = oi.render(scene, seed=seed)
    times.append(time.perf_counter() - t)
out["render_s"] = min(times)
out["render_peak_mb"] = peak_mb()
t = time.perf_counter()
coarse = lb.labels(scene, shot, fine=False)
out["labels_picture_grid_s"] = time.perf_counter() - t
t = time.perf_counter()
full = lb.labels(scene, shot, fine=True)
out["labels_with_fine_grid_s"] = time.perf_counter() - t
out["labels_peak_mb"] = peak_mb()
out["label_arrays"] = sum(1 for v in full.values() if hasattr(v, "shape"))
out["label_megabytes"] = sum(v.nbytes for v in full.values() if hasattr(v, "nbytes")) / 1e6
print(json.dumps(out))
