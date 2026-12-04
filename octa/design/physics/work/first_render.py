import sys, time, tracemalloc, resource
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
from PIL import Image
import interchange as ix
import octa_instrument as oi

standin = Path(__file__).resolve().parents[2] / "standin"
name, preset_name = sys.argv[1], sys.argv[2]
nodes, segments, meta = ix.load(standin / name)
preset = oi.PRESETS[preset_name]
layers = oi.LayerModel()
t = time.time()
out = oi.render(nodes, segments, layers, preset, seed=1, rules=oi.STANDIN_SLABS)
print("render seconds %.1f" % (time.time() - t), "peak RSS MB %.0f" % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
tiles = []
for slab, entry in out["slabs"].items():
    d = entry["decorrelation"]
    print(slab, "decorrelation: mean %.3f p50 %.3f p99 %.3f max %.3f" % (d.mean(), np.median(d), np.percentile(d, 99), d.max()), "signal max %.3f" % entry["signal"].max(), "replica max %.3f" % entry["replica"].max())
    tiles.append(entry["picture"])
    if "picture_no_removal" in entry:
        tiles.append(entry["picture_no_removal"])
sheet = np.concatenate(tiles, axis=1)
Image.fromarray(sheet).save(Path(__file__).resolve().parent / f"first_{name}_{preset_name}.png")
print(out["events"])
