"""Time and memory of the export prototype's labels with and without the fine grid, and of a second
and third acquisition on one Scene: python -I -B time_export_labels.py OUT.json (units_fovea3, AngioVue 3 mm)."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    sys.path.insert(0, extra)
import numpy as np
import eng_lib as el

oi, lb, rz = el.export_modules()
nodes, segments, meta = el.load("units_fovea3")
layers = el.design_layers("units_fovea3", meta)
out = {}
c = el.Clock()
scene = oi.Scene(el.flat_depth_nodes(nodes, layers, "ANGIOVUE"), segments, meta, oi.PRESETS["angiovue_3mm"])
out["scene"] = c.lap()
shot = oi.render(scene, seed=1)
out["first_acquisition"] = c.lap()
times = []
for seed in (2, 3, 4):
    shot = oi.render(scene, seed=seed)
    times.append(c.lap())
out["later_acquisitions"] = times
out["rss_before_labels_mb"] = el.now_mb()
coarse = lb.labels(scene, shot, fine=False)
out["labels_picture_grid"] = c.lap()
out["peak_after_picture_grid_labels_mb"] = el.peak_mb()
out["picture_grid_arrays"] = sum(1 for v in coarse.values() if isinstance(v, np.ndarray))
out["picture_grid_megabytes"] = sum(v.nbytes for v in coarse.values() if isinstance(v, np.ndarray)) / 1e6
full = lb.labels(scene, shot, fine=True)
out["labels_with_fine_grid"] = c.lap()
out["peak_after_fine_labels_mb"] = el.peak_mb()
out["fine_arrays"] = sum(1 for v in full.values() if isinstance(v, np.ndarray))
out["fine_megabytes"] = sum(v.nbytes for v in full.values() if isinstance(v, np.ndarray)) / 1e6
out["note"] = "pairs are (wall s, CPU s)"
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
