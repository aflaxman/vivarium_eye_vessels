"""Sheets for looking at the tiles (they reveal the key: they stay in panel_work).  (python -I)

    python -I sheet_tiles.py blind TILES_DIR OUT_DIR FIRST LAST     tiles in panel order, three per row, full size, numbered
    python -I sheet_tiles.py overview TILES_DIR KEY_JSON OUT_DIR    by device and slab: real, then each design, half size
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def grid(tiles: list[tuple[str, Path]], columns: int, size: int, path: Path) -> None:
    font = ImageFont.truetype(FONT, 15)
    gap, text = 6, 20
    rows = int(np.ceil(len(tiles) / columns))
    canvas = Image.new("L", (gap + columns * (size + gap), gap + rows * (size + text + gap)), 60)
    draw = ImageDraw.Draw(canvas)
    for i, (caption, tile) in enumerate(tiles):
        r, c = divmod(i, columns)
        left, top = gap + c * (size + gap), gap + r * (size + text + gap)
        draw.text((left, top), caption, fill=235, font=font)
        with Image.open(tile) as image:
            canvas.paste(image if image.size[0] == size else image.resize((size, size), Image.LANCZOS), (left, top + text))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
    print(path, canvas.size)


mode = sys.argv[1]
if mode == "blind":
    tiles_dir, out_dir, first, last = Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    manifest = {row["file"]: row for row in json.loads((tiles_dir / "manifest.json").read_text())}
    names = [f"tile_{n:03d}.png" for n in range(first, last + 1)]
    grid([(f"{name[5:8]}  {manifest[name]['slab']}", tiles_dir / name) for name in names], 3, 608, out_dir / f"blind_{first:03d}_{last:03d}.png")
else:
    tiles_dir, key, out_dir = Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text())["tiles"], Path(sys.argv[4])
    for device in ("Topcon", "Zeiss"):
        for slab in ("superficial", "deep"):
            rows = [r for r in key if r["device"] == device and r["slab"] == slab]
            real = [r for r in rows if r["real_or_simulated"] == "real"]
            sim = sorted((r for r in rows if r["real_or_simulated"] == "simulated"), key=lambda r: (["mesh", "units", "growth", "standin"].index(r["design"]), r["eye"]))
            tiles = [(f"real  {r['tile'][5:8]}", tiles_dir / r["tile"]) for r in real] + [(f"{r['design']} {r['eye']}  {r['tile'][5:8]}", tiles_dir / r["tile"]) for r in sim]
            grid(tiles, 8, 304, out_dir / f"overview_{device}_{slab}.png")
