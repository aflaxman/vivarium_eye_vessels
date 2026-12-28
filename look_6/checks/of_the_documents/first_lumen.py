"""first_lumen.py NET.pkl [...] : the dark middle of the deep slab by geometry (docs/model.md, 13.10): the distance from the centre of the avascular
zone (the centroid of its outline) and from the fovea to the nearest lumen that the deep slab of a preset holds, nothing rendered. After m10_middle.py."""
import pickle, sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
from vivarium_eye_vessels.octa import presets, scene, surfaces

rows = {}
for path in sys.argv[1:]:
    nd, sg, meta, grid = pickle.loads(Path(path).read_bytes())
    at = tuple(float(v) for v in meta["field"]["centre"])
    ring = np.asarray(meta["avascular_zone"]["outline_mm"], dtype=float)
    ahead = np.roll(ring, -1, axis=0)
    cross = ring[:, 0] * ahead[:, 1] - ahead[:, 0] * ring[:, 1]
    centre = ((ring + ahead) * cross[:, None]).sum(axis=0) / (3.0 * cross.sum())
    said = [Path(path).stem]
    for name in ("plex_3mm", "plex_3mm_matched", "plex_3mm_export"):
        made = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), presets.PRESETS[name], at)
        row, column = np.nonzero(made.slabs["deep"].lumen >= 128)
        fine = made.grid.fine_um / 1000.0
        x = made.grid.centre_mm[0] - made.preset.field_mm / 2 + (column + 0.5) * fine
        y = made.grid.centre_mm[1] + made.preset.field_mm / 2 - (row + 0.5) * fine
        rows.setdefault(name, []).append((1000 * np.hypot(x - centre[0], y - centre[1]).min(), 1000 * np.hypot(x, y).min()))
        said.append(f"{name} {rows[name][-1][0]:.0f}")
    print(*said, flush=True)
for name, of in rows.items():
    of = np.array(of)
    print(f"{name}, {len(of)} eyes: from the centre of the avascular zone {np.median(of[:, 0]):.0f} um ({of[:, 0].min():.0f} to {of[:, 0].max():.0f}); from the fovea {np.median(of[:, 1]):.0f} ({of[:, 1].min():.0f} to {of[:, 1].max():.0f})")
