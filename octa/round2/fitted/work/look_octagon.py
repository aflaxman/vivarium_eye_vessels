"""OCTAGON healthy 3 mm slabs: superficial above deep, a few eyes."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(sys.argv[1]); out = sys.argv[2]; pick = [int(v) for v in sys.argv[3].split(",")]; k = int(sys.argv[4])
eyes = sorted(p.parent for p in root.rglob("angio3superf.tif"))
print(len(eyes), "eyes")
W = 320 * k + 6
sheet = Image.new("L", (len(pick) * W, 2 * W), 60)
for n, i in enumerate(pick):
    for r, name in enumerate(("angio3superf.tif", "angio3prof.tif")):
        im = Image.open(eyes[i] / name).convert("L")
        if im.size != (320, 320):
            im = im.resize((320, 320), Image.BICUBIC)
        sheet.paste(im.resize((320 * k, 320 * k), Image.BICUBIC), (n * W, r * W))
    print(n, eyes[i].relative_to(root))
sheet.save(out)
