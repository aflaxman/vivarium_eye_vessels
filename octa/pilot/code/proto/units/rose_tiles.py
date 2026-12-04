"""Step 1 of the sheet beside ROSE slabs: the model's slabs as pictures (no restricted data is read here)."""
import sys
from pathlib import Path

from PIL import Image

import interchange as ix

prefix, out_dir = sys.argv[1], Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)
nodes, segments, meta = ix.load(prefix)
centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
for k, slab in enumerate(("superficial", "deep", "deep_complex")):
    Image.fromarray(ix.render(nodes, segments, slab, centre, side, 304, seed=k + 1)).save(out_dir / f"model_{slab}.png")
print("tiles in", out_dir)
