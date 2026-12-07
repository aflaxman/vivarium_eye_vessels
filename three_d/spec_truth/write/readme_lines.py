import hashlib

import numpy as np
import pandas as pd

scenes = pd.read_parquet("scenes.parquet")
scene = scenes.iloc[0]["scene"]
truth = np.load(f"truth/{scene}.npz")
share = truth["lumen"] / 20480.0
vessel = truth["vessel"] > 0
classes = np.where(vessel, truth["kind"], 0)
lumen_mm3 = truth["lumen"].sum(dtype=np.int64) / 20480.0 * abs(np.prod(truth["step_mm"]))

origin, step = truth["origin_mm"], truth["step_mm"]
k, i, j = 12, 3, 5
depth_mm, y_mm, x_mm = origin + np.array([k, i, j]) * step
nodes = pd.read_parquet(f"networks/{scene}_nodes.parquet")
places = nodes[["depth", "y", "x"]].to_numpy()
voxels = np.floor((places - origin) / step + 0.5).astype(int)

segments = pd.read_parquet(f"networks/{scene}_segments.parquet")
piece = truth["piece"]
strand = np.where(piece >= 0, segments["strand"].to_numpy()[piece], -1)

cells = np.load(f"cells/{scene}.npz")
cover = cells["cover"]
slab = "superficial"
depth = np.arange(cover.shape[0])[:, None, None]
inside = (depth >= cells[f"slab_first_{slab}"]) & (depth < cells[f"slab_end_{slab}"])
inside = np.repeat(np.repeat(inside, 4, axis=1), 4, axis=2)
fine = np.where(inside, cover, 0).max(axis=0)
a = fine.shape[0] // 4
label = (fine.astype(np.float32) / np.float32(255)).reshape(a, 4, a, 4).mean(axis=(1, 3))
cover_a_scans = cover.reshape(cover.shape[0], a, 4, a, 4).sum(axis=(2, 4), dtype=np.uint16)

scans = pd.read_parquet("scans.parquet")
scan = scans[scans["scene"] == scene].iloc[0]
shown = np.load(f"shown/{scan['id']}.npz")["shown"] > 0
not_shown = vessel & ~shown

digest = hashlib.sha256()
for name in sorted(truth.files):
    array = np.ascontiguousarray(truth[name])
    digest.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
    digest.update(array.tobytes())
same = digest.hexdigest() == scenes.iloc[0]["truth_sha256"]
