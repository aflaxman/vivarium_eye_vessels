"""For looking: the macula panels of three fundus sheets side by side (U | B* | difference), reduced."""
from PIL import Image

from common import HERE, WORK

rows = []
for seed in (102, 103, 104):
    sheet = Image.open(HERE / "sheets" / f"fundus_macula_{seed}.png").convert("RGB")
    w, h = sheet.size
    tw, th = (w - 6) // 2, (h - 6) // 2
    tiles = [sheet.crop((0, 0, tw, th)), sheet.crop((tw + 6, 0, w, th)), sheet.crop((0, th + 6, tw, h))]
    row = Image.new("RGB", (3 * tw + 12, th), "white")
    for i, tile in enumerate(tiles):
        row.paste(tile, (i * (tw + 6), 0))
    rows.append(row)
out = Image.new("RGB", (rows[0].size[0], sum(r.size[1] for r in rows) + 12), "white")
y = 0
for row in rows:
    out.paste(row, (0, y))
    y += row.size[1] + 6
out = out.resize((1560, round(out.size[1] * 1560 / out.size[0])), Image.LANCZOS)
out.save(WORK / "looking" / "fundus_macula_102_103_104.png", optimize=True)
print(out.size)
