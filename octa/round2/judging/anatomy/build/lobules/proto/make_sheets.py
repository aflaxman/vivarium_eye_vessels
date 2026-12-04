"""The sheets of the design.

    python make_sheets.py slabs NETWORKS_DIR OUT_DIR       four eyes through the instrument copy beside real slabs
    python make_sheets.py lines NETWORKS_DIR OUT_DIR       eye 6001: each bed alone as a line drawing with the drawn trees
    python make_sheets.py rounds LOOK_DIR FINAL_PREFIX OUT.png   the pattern before and after each round of looking

Real pictures: OCTAGON (Topcon Triton, CC BY-NC 4.0), AROMA (Zeiss PLEX Elite, CC BY 4.0) and the traced
regions of Giarratano et al. (CC BY 4.0). No other real data is read.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import lines
import see

REAL_TRITON = {6001: 5, 6002: 11, 6003: 19, 6004: 27}  # which OCTAGON eye stands beside which simulated eye
BED_NAMES = {0: "bed of the nerve fibre layer (round 1, not replaced)", 1: "superficial bed", 2: "intermediate bed", 3: "deep bed"}


def slabs(networks: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for seed, real in REAL_TRITON.items():
        see.beside(str(networks / f"{seed}_fovea3mm"), str(out / f"slabs_{seed}_triton.png"), "triton_3mm", real)
    try:
        see.beside(str(networks / "6001_fovea3mm"), str(out / "slabs_6001_plex.png"), "plex_3mm", 3)
    except Exception as error:  # the Zeiss preset is a second look; say so instead of failing the first
        print("plex sheet not made:", repr(error))


def bed_lines(networks: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    prefix = str(networks / "6001_fovea3mm")
    for bed, name in ((1, "superficial"), (2, "intermediate"), (3, "deep"), (0, "nerve_fibre_layer")):
        lines.one(prefix, str(out / f"lines_6001_{name}.png"), bed, 3.0, (0.0, 0.0), 1500, title=f"eye 6001, 3 mm at the fovea: {BED_NAMES[bed]} alone, with the drawn trees (arteries red, veins blue; stems and arms of the bed light)")
    lines.one(prefix, str(out / "lines_6001_ring.png"), 1, 1.2, (0.0, 0.0), 1200, title="eye 6001, 1.2 mm at the fovea: the terminal ring (superficial bed alone, with the drawn trees)")
    lines.one(prefix, str(out / "lines_6001_deep_1p2mm.png"), 3, 1.2, (0.9, 0.6), 1200, title="eye 6001, 1.2 mm at (0.9, 0.6): lobules of the deep bed (stems light blue)")


def tile(picture: Image.Image, text: str, size: int) -> Image.Image:
    picture = picture.convert("L").resize((size, size), Image.LANCZOS)
    out = Image.new("L", (size, size + 30), 255)
    out.paste(picture, (0, 30))
    pen = ImageDraw.Draw(out)
    words, row, rows = text.split(), "", []
    for word in words:
        if len(row) + len(word) > size // 6:
            rows.append(row)
            row = ""
        row += word + " "
    rows.append(row)
    for k, r in enumerate(rows[:2]):
        pen.text((3, 2 + 13 * k), r, fill=0, font=ImageFont.load_default())
    return out


def rounds(look: Path, final_prefix: str, out: str, size: int = 480) -> None:
    """Simulated superficial and deep slab of eye 6001 through the instrument copy (every capillary) at each
    stage; the crops are the simulated tiles of the sheets that were looked at when the stage was judged.
    All stages with one cut: beds 0, 1 and 2 in the superficial slab, bed 3 alone in the deep slab."""
    stages = [
        ("units_6001_beside_triton.png", "round 1, prototype units (unchanged): what this round started from"),
        ("r3_6001_beside_triton.png", "look 1: strands between feeding and draining structures. Seen: straight spokes, sparse, zone a sharp polygon"),
        ("r4_6001_beside_triton.png", "look 2: swirl, denser. Seen: deep fans, but too curly; zone border one bright line; onion whorls"),
        ("r5_6001_beside_triton.png", "look 3a: places further along a vessel count as further away (barbs). Seen: holes in two beds"),
        ("r6_6001_beside_triton.png", "look 3b: superficial and intermediate bed as weaves. Seen: no holes; ring line with an empty band, capillaries over arteries"),
        ("r8_6001_beside_triton.png", "look 4: free zones as walls, ring of several strands with bays, cross-links by pair of strands. Seen: band round the ring, deep border line, stems as stars"),
    ]
    rows = []
    for name, text in stages:
        with Image.open(look / name) as sheet:
            sheet = sheet.convert("L")
            sup = sheet.crop((0, 22, 640, 662))
            deep = sheet.crop((0, 668 + 22, 640, 668 + 662))
        rows.append((tile(sup, text + " | superficial slab", size), tile(deep, "deep slab (deep bed alone)", size)))
    # every stage of this sheet with the cut that was used while the pattern was made (three beds above, deep bed alone below; with a motion line)
    pictures = see.render(final_prefix, "triton_3mm", 1, intermediate_deep=False, strengths={"motion": 1.0})
    lost = see.render(final_prefix, "triton_3mm", 1, intermediate_deep=False, strengths={"motion": 1.0}, loss=True)
    text = "look 5 (as delivered): beds reach the zone, strands that end at an inner edge go on into the bed above, thin stems"
    rows.append((tile(Image.fromarray(pictures["superficial"]), text + " | superficial slab", size), tile(Image.fromarray(pictures["deep"]), "deep slab (deep bed alone)", size)))
    rows.append((tile(Image.fromarray(lost["superficial"]), "as delivered, after the crude loss of capillaries (see.py) | superficial slab", size), tile(Image.fromarray(lost["deep"]), "deep slab (deep bed alone) after the loss", size)))
    name, sup, deep = see.real_pairs("triton_3mm")[5]
    rows.append((tile(Image.fromarray(see.grey(sup)), f"real: {name}, superficial slab (Topcon Triton, 3 mm)", size), tile(Image.fromarray(see.grey(deep)), "real: deep slab", size)))
    columns = 3
    cells = [cell for row in rows for cell in row]
    per_row = 2 * columns
    count_rows = (len(cells) + per_row - 1) // per_row
    w, h = size, size + 30
    canvas = Image.new("L", (per_row * (w + 6), count_rows * (h + 6)), 255)
    for k, cell in enumerate(cells):
        canvas.paste(cell, ((k % per_row) * (w + 6), (k // per_row) * (h + 6)))
    canvas.save(out)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "slabs":
        slabs(Path(sys.argv[2]), Path(sys.argv[3]))
    elif mode == "lines":
        bed_lines(Path(sys.argv[2]), Path(sys.argv[3]))
    elif mode == "rounds":
        rounds(Path(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
