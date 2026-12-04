from pathlib import Path
import numpy as np
from PIL import Image
OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
OUT = OCTA / "round2/sprouts/work/look"
g = OCTA / "data/giarratano_edinburgh/unpacked"
ids = [1, 5, 9, 14, 20, 27, 3, 7, 11, 17, 23, 29]  # development part only (the first version of 04:44 also showed 33, 38, 44, 50, 53, 55: test part)
z = 5
tiles = []
for i in ids:
    im = np.asarray(Image.open(g / f"original_images/{i}.tif").convert("L"))
    lb = np.asarray(Image.open(g / f"segmented_images/{i}.png").convert("L"))
    lb = (lb > 0).astype(np.uint8) * 255
    pair = np.hstack([np.kron(im, np.ones((z, z), np.uint8)), np.full((91 * z, 4), 128, np.uint8), np.kron(lb, np.ones((z, z), np.uint8))])
    tiles.append(pair)
h, w = tiles[0].shape
cols = 2
rows = len(tiles) // cols
canvas = np.zeros((rows * (h + 8), cols * (w + 8)), np.uint8)
for k, t in enumerate(tiles):
    r, c = divmod(k, cols)
    canvas[r * (h + 8): r * (h + 8) + h, c * (w + 8): c * (w + 8) + w] = t
Image.fromarray(canvas[: 3 * (h + 8)]).save(OUT / "giar_a.png")
Image.fromarray(canvas[3 * (h + 8):]).save(OUT / "giar_b.png")
print(canvas.shape)
