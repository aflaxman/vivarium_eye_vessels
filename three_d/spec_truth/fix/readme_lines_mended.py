import hashlib

import numpy as np
import pandas as pd

scenes = pd.read_parquet("scenes.parquet")
scene = scenes.iloc[0]["scene"]
truth = np.load(f"truth/{scene}.npz")
share = truth["lumen"] / 20480.0
vessel = truth["vessel"] > 0
# 0 none, or a centre line without lumen; 1 artery, 2 vein, 3 capillary
classes = np.where(vessel, truth["kind"], 0)
lumen_mm3 = truth["lumen"].sum(dtype=np.int64) / 20480.0 * abs(np.prod(truth["step_mm"]))

origin, step = truth["origin_mm"], truth["step_mm"]       # depth, y, x: the order of the axes
k, i, j = 12, 3, 5
depth_mm, y_mm, x_mm = origin + np.array([k, i, j]) * step
nodes = pd.read_parquet(f"networks/{scene}_nodes.parquet")
places = nodes[["depth", "y", "x"]].to_numpy()
voxels = np.floor((places - origin) / step + 0.5).astype(int)   # one (k, i, j) per node
# a network holds field and margin: keep the nodes that lie in the volume
in_volume = ((voxels >= 0) & (voxels < truth["lumen"].shape)).all(axis=1)
voxels = voxels[in_volume]

segments = pd.read_parquet(f"networks/{scene}_segments.parquet")
piece = truth["piece"]
strand = np.where(piece >= 0, segments["strand"].to_numpy()[piece], -1)

one_pixel_an_a_scan = scenes[scenes["pixels"] == scenes["a_scans"]]
scene = one_pixel_an_a_scan.iloc[0]["scene"]
truth = np.load(f"truth/{scene}.npz")
vessel = truth["vessel"] > 0
cells = np.load(f"cells/{scene}.npz")
cover = cells["cover"]
slab = "superficial"
depth = np.arange(cover.shape[0])[:, None, None]
in_slab = (depth >= cells[f"slab_first_{slab}"]) & (depth < cells[f"slab_end_{slab}"])
in_slab = np.repeat(np.repeat(in_slab, 4, axis=1), 4, axis=2)
fine = np.where(in_slab, cover, 0).max(axis=0)
a = fine.shape[0] // 4
label = (fine.astype(np.float32) / np.float32(255)).reshape(a, 4, a, 4).mean(axis=(1, 3))
cover_a_scans = cover.reshape(cover.shape[0], a, 4, a, 4).sum(axis=(2, 4), dtype=np.uint16)

scans = pd.read_parquet("scans.parquet")
still = scans[(scans["scene"] == scene) & (scans["a_scans_displaced"] == 0)]
scan = still.iloc[0]                                      # a scan that did not move
shown = np.load(f"shown/{scan['id']}.npz")["shown"] > 0
not_shown = vessel & ~shown                               # vessel that this scan could not have shown

digest = hashlib.sha256()
for name in sorted(truth.files):
    array = np.ascontiguousarray(truth[name])
    digest.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
    digest.update(array.tobytes())
same = digest.hexdigest() == scenes[scenes["scene"] == scene].iloc[0]["truth_sha256"]
