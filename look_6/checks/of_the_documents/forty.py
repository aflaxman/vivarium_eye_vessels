"""forty.py NET.pkl OUT.json [COUNT]: COUNT drawn scans (seeds 0, 1, ...) of one field under plex_3mm_matched, whole draws with their
blinks, shadows, defocus and tilt: the mean grey of the tissue 0.15 mm and more from the rim of the dark middle in both slabs, with the
least gain that the preset holds and with none. PYTHONPATH names the tree."""
import json, os, pickle, sys, time, warnings
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
warnings.filterwarnings("ignore")
S = Path("SCRATCH")
sys.path[:0] = [str(S / "tools"), str(S / "rows_w3/deep/scripts")]
import scatter
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces
net, out = pickle.loads(Path(sys.argv[1]).read_bytes()), Path(sys.argv[2])
count = int(sys.argv[3]) if len(sys.argv) > 3 else 40
preset = presets.PRESETS["plex_3mm_matched"]
nd_, sg, meta, grid = net
s = scene.build_scene(nd_, sg, meta, surfaces.from_layer_grid(grid), preset, tuple(float(v) for v in meta["field"]["centre"]))
def greys(settings, seed):
    shot = acquire.acquire(s, seed, settings, slabs=("superficial", "deep"))
    said = []
    for slab in ("superficial", "deep"):
        im = as_print3(shot.images[slab], seed * 2).astype(float)
        m, um = scatter.middle(im / 255.0)
        r = np.where(m, -1.0, nd.distance_transform_edt(~m) * um)
        said.append(float(im[(r >= 150.0) & ~scatter.CORNER].mean()))
    return said
rows = json.loads(out.read_text()) if out.exists() else {}
for seed in range(count):
    if str(seed) in rows: continue
    t = time.time()
    one = randomise.draw(preset, seed)
    two = randomise.draw(preset, seed, params={"display_gain_least": 0.0})
    a = greys(one, seed)
    b = a if one == two else greys(two, seed)
    rows[str(seed)] = [*a, *b]; out.write_text(json.dumps(rows))
    print(seed, np.round(rows[str(seed)], 1), one == two, round(time.time() - t, 1), "s", flush=True)
v = np.array([rows[str(k)] for k in range(count)])
print("held", v[:, :2].std(axis=0, ddof=1).round(2), "free", v[:, 2:].std(axis=0, ddof=1).round(2), "means", v.mean(axis=0).round(1))
