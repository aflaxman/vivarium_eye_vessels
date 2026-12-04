"""Working sheets to look at real images: tiles at an integer zoom, nearest neighbour.

    python -I look.py WHAT OUT.png [zoom] [crop]
WHAT: triton3, triton6, plex3, plex6, angiovue_open, rose (restricted: OUT must be under restricted/_sheets)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import realdata as rd

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)


def sheet(tiles: list[tuple[str, np.ndarray]], columns: int, zoom: int, out: str, title: str = "") -> None:
    gap, text = 12, 22
    height = max(t[1].shape[0] for t in tiles) * zoom
    width = max(t[1].shape[1] for t in tiles) * zoom
    rows = (len(tiles) + columns - 1) // columns
    top = 34 if title else 6
    canvas = Image.new("RGB", (gap + columns * (width + gap), top + rows * (height + text + gap)), "white")
    draw = ImageDraw.Draw(canvas)
    if title:
        draw.text((gap, 8), title, fill=(20, 20, 20), font=FONT)
    for index, (label, array) in enumerate(tiles):
        x = gap + (index % columns) * (width + gap)
        y = top + (index // columns) * (height + text + gap)
        draw.text((x, y), label, fill=(20, 20, 20), font=FONT)
        tile = Image.fromarray(np.clip(array, 0, 255).astype(np.uint8))
        if tile.mode != "RGB" and array.ndim == 3:
            tile = tile.convert("RGB")
        tile = tile.resize((array.shape[1] * zoom, array.shape[0] * zoom), Image.NEAREST)
        canvas.paste(tile, (x, y + text))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(out, canvas.size)


def pairs(entries: list[rd.Real], slabs: tuple[str, ...]) -> dict[str, dict[str, rd.Real]]:
    table: dict[str, dict[str, rd.Real]] = {}
    for e in entries:
        if e.slab in slabs:
            table.setdefault(e.key, {})[e.slab] = e
    return {k: v for k, v in table.items() if len(v) == len(slabs)}


def main() -> None:
    what, out = sys.argv[1], sys.argv[2]
    zoom = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    crop = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    pick = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None

    def cut(a: np.ndarray) -> np.ndarray:
        if not crop:
            return a
        c0, c1 = a.shape[0] // 2 - crop // 2, a.shape[1] // 2 - crop // 2
        return a[c0 : c0 + crop, c1 : c1 + crop]

    tiles: list[tuple[str, np.ndarray]] = []
    if what in ("triton3", "triton6"):
        field = 3.0 if what == "triton3" else 6.0
        table = pairs([e for e in rd.octagon() if e.field == field], ("superficial", "deep"))
        keys = sorted(table)
        chosen = pick or [0, 7, 14, 21, 28, 35]
        for i in chosen:
            for slab in ("superficial", "deep"):
                tiles.append((f"OCTAGON {keys[i]} {slab}", cut(rd.read(table[keys[i]][slab]))))
        if what == "triton3":
            card = rd.cardiff()
            for i in (0, 33, 66, 98):
                tiles.append((f"Cardiff #{i} superficial", cut(rd.read(card[i]))))
        sheet(tiles, 4, zoom, out, f"Topcon Triton {field:.0f} mm, 320 px (OCTAGON CC BY-NC 4.0; Cardiff CC BY 4.0)")
    elif what in ("plex3", "plex6"):
        field = 3.0 if what == "plex3" else 6.0
        table = pairs([e for e in rd.aroma() if e.field == field], ("superficial", "deep_pr", "retina"))
        keys = sorted(table)
        chosen = pick or [0, 20, 40, 60, 80, 100]
        for i in chosen:
            for slab in ("superficial", "deep_pr", "retina"):
                tiles.append((f"AROMA #{i} {slab}", cut(rd.read(table[keys[i]][slab]))))
        sheet(tiles, 3, zoom, out, f"Zeiss PLEX Elite 9000 {field:.0f} mm (AROMA, CC BY 4.0)")
    elif what == "angiovue_open":
        gia = rd.giarratano()
        row = [rd.read(e) for e in gia[:12]]
        tiles.append(("Giarratano regions 1-12 (91 px each)", np.vstack([np.hstack(row[:6]), np.hstack(row[6:])])))
        ut = [e for e in rd.ut_fsocta() if e.field == 3.0]
        for i in pick or [0, 40, 80, 120, 160]:
            tiles.append((f"UT-FSOCTA #{i} superficial 3 mm", cut(rd.read(ut[i]))))
        sheet(tiles, 3, zoom, out, "Optovue AngioVue 3 mm, 304 px (Giarratano CC BY 4.0; UT-FSOCTA: internal viewing only)")
    elif what == "edmond":
        table = pairs(rd.edmond(), ("superficial", "deep"))
        keys = sorted(table)
        for i in pick or [0, 20, 40, 60]:
            for slab in ("superficial", "deep"):
                tiles.append((f"Edmond {keys[i]} {slab}", cut(rd.read(table[keys[i]][slab]))))
        sheet(tiles, 4, zoom, out, "Optovue AngioVue HD 6 mm, 400 px, deep without projection removal (Edmond controls, CC0)")
    elif what == "rose":
        if "restricted/_sheets" not in out:
            raise SystemExit("ROSE pictures are written under restricted/_sheets only")
        table = pairs(rd.rose1(), ("superficial", "deep_pr", "all"))
        keys = sorted(table)
        for i in pick or [0, 10, 20, 30]:
            for slab in ("superficial", "deep_pr", "all"):
                tiles.append((f"ROSE-1 {keys[i]} {slab}", cut(rd.read(table[keys[i]][slab]))))
        sheet(tiles, 3, zoom, out, "RESTRICTED (ROSE-1, academic use only): Optovue AngioVue 3 mm, 304 px")
    else:
        raise SystemExit(f"unknown: {what}")


if __name__ == "__main__":
    main()
