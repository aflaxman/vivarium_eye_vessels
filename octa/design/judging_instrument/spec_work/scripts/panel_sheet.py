"""Contact sheets of panel tiles for my own reading: rows Triton, PLEX; columns real, physics, export."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

J = Path(sys.argv[1])
out = Path(sys.argv[2])
sets = {
    "superficial": [["047", "013", "023"], ["028", "005", "004"]],
    "deep": [["008", "003", "042"], ["014", "022", "059"]],
}
for name, grid in sets.items():
    W = 608
    sheet = Image.new("L", (3 * W + 20, 2 * W + 10 + 40), 0)
    d = ImageDraw.Draw(sheet)
    for r, row in enumerate(grid):
        for c, t in enumerate(row):
            im = Image.open(J / "tiles" / f"tile_{t}.png").convert("L")
            sheet.paste(im, (c * (W + 10), 20 + r * (W + 30)))
            d.text((c * (W + 10) + 4, 4 + r * (W + 30)), f"tile {t}: {'Triton' if r == 0 else 'PLEX'} / {['real', 'physics', 'export'][c]}", fill=255)
    sheet.save(out / f"panel_sheet_{name}.png")
    print(out / f"panel_sheet_{name}.png", sheet.size)
