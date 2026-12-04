"""Contact sheet of traced Giarratano regions (development part only: 1 to 30)."""
import sys
import numpy as np
from pathlib import Path
from PIL import Image

D = Path(sys.argv[1]); out = sys.argv[2]
ids = list(range(1, 31))
tiles = []
for i in ids:
    img = np.asarray(Image.open(D / "original_images" / f"{i}.tif").convert("L"))
    lab = np.asarray(Image.open(D / "segmented_images" / f"{i}.png").convert("L")) > 0
    tiles.append((img, lab))
print(tiles[0][0].shape, tiles[0][1].shape, [float(t[1].mean()) for t in tiles[:5]])
k = 4
cols = 10
rows = 6
W = 91 * k + 6
sheet = Image.new("L", (cols * W, rows * W), 40)
for n, (img, lab) in enumerate(tiles):
    r, c = divmod(n, cols)
    a = Image.fromarray(img).resize((91 * k, 91 * k), Image.NEAREST)
    b = Image.fromarray((lab * 255).astype(np.uint8)).resize((91 * k, 91 * k), Image.NEAREST)
    sheet.paste(a, (c * W, (2 * r) * W))
    sheet.paste(b, (c * W, (2 * r + 1) * W))
sheet.save(out)
