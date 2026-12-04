"""The pictures of the prototype: three slabs of every network through the crude instrument."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

import interchange as ix

HERE = Path(__file__).resolve().parent
NETWORKS, SHEETS = HERE.parent / "networks", HERE.parent / "sheets"


def three_slabs(name: str) -> Path:
    nodes, segments, meta = ix.load(NETWORKS / name)
    centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
    pixels = int(round(304 * side / 3.0))
    gap, head = 6, 22
    sheet = Image.new("L", (3 * pixels + 2 * gap, pixels + head), 255)
    draw = ImageDraw.Draw(sheet)
    for k, slab in enumerate(("superficial", "intermediate", "deep")):
        tile = ix.render(nodes, segments, slab, centre, side, pixels, seed=k)
        sheet.paste(Image.fromarray(tile), (k * (pixels + gap), head))
        draw.text((k * (pixels + gap) + 4, 5), f"{name}: {slab}, {side:g} x {side:g} mm, {pixels} px", fill=0)
    path = SHEETS / f"{name}_slabs.png"
    SHEETS.mkdir(exist_ok=True)
    sheet.save(path)
    return path


if __name__ == "__main__":
    names = sys.argv[1:] or [p.name[: -len(".build.json")] for p in sorted(NETWORKS.glob("*.build.json"))]
    for name in names:
        print(three_slabs(name))
