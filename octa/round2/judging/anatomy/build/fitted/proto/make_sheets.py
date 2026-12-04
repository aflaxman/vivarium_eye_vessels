"""The sheets of the design (no ROSE image is read or shown here).

    python make_sheets.py slabs      sheets/slabs_<seed>.png for four eyes: superficial and deep slab through the
                                     instrument copy beside real OCTAGON slabs (Topcon Triton, healthy) at the same scale
    python make_sheets.py beds       sheets/beds_6001.png and beds_6001_detail.png: each bed alone as lines with the trees
    python make_sheets.py rounds     sheets/rounds.png: the pattern before and after each round of looking
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOSS = 0.5


def slabs() -> None:
    import compare_sheet as CS
    import see

    eyes = CS.octagon_eyes()
    real = {6001: (0, 7), 6002: (12, 20), 6003: (3, 28), 6004: (16, 33)}
    for seed, picks in real.items():
        prefix = ROOT / "networks" / f"{seed}_fovea3mm"
        columns = []
        for i in picks:
            sup, deep = CS.real_pair(eyes[i])
            columns.append((f"real: OCTAGON healthy eye {i} (Topcon Triton)", sup, deep))
        full = see.render(prefix, "triton")
        columns.append((f"eye {seed}: every capillary drawn", full["superficial"], full["deep"]))
        lossy = see.render(prefix, "triton", loss=LOSS)
        columns.append((f"eye {seed}: crude loss {LOSS} (see.crude_loss)", lossy["superficial"], lossy["deep"]))
        CS.sheet(columns, str(ROOT / "sheets" / f"slabs_{seed}.png"))
        print("slabs", seed)


def beds() -> None:
    import lines

    prefix = str(ROOT / "networks" / "6001_fovea3mm")
    lines.sheet(prefix, str(ROOT / "sheets" / "beds_6001.png"), 3.0, (0.0, 0.0), 1000)
    lines.sheet(prefix, str(ROOT / "sheets" / "beds_6001_detail.png"), 1.5, (0.9, 0.6), 1000)
    lines.sheet(prefix, str(ROOT / "sheets" / "beds_6001_fovea.png"), 1.2, (0.0, 0.0), 1000)
    print("beds")


def rounds() -> None:
    look = ROOT / "work" / "look"
    steps = [
        ("round 1 (first look through the instrument)", "cmp_r1.png", "lines_r1_zoom.png"),
        ("round 2 (edge rule weakened; fans to 150 um)", "cmp_r2.png", "lines_r2_zoom.png"),
        ("round 3 (after histology: aspect 4, curly intermediate bed)", "cmp_r3.png", "lines_r3_zoom.png"),
        ("round 4 (longer stems, smoother waves)", "cmp_r4.png", "lines_r4_fovea.png"),
        ("round 5 (fitted on pictures: more direction, patchier deep bed)", "cmp_r5.png", "lines_r5_zoom.png"),
        ("round 6 (ring on its planned outline; lines: fovea)", "cmp_r6.png", "lines_r6_fovea_final.png"),
        ("round 7, final (stems: two arms, one branch; lines: fovea)", "cmp_final.png", "lines_final_fovea.png"),
    ]
    tile = 420
    full = Image.new("RGB", (len(steps) * (tile + 6), 4 * (tile + 6) + 40), (40, 40, 40))
    draw = ImageDraw.Draw(full)
    labels = ("superficial slab, instrument copy, every capillary", "deep slab (beds 2 and 3), instrument copy, every capillary",
              "superficial bed as lines (detail)", "deep bed as lines (detail)")
    for n, (title, cmp_name, lines_name) in enumerate(steps):
        x0 = n * (tile + 6)
        draw.text((x0 + 4, 4), title, fill=(255, 255, 255))
        cmp_path, lines_path = look / cmp_name, look / lines_name
        if cmp_path.exists():
            im = Image.open(cmp_path).convert("RGB")
            for r in range(2):
                crop = im.crop((2 * 646, 16 + r * 646, 2 * 646 + 640, 16 + r * 646 + 640)).resize((tile, tile), Image.BICUBIC)
                full.paste(crop, (x0, 40 + r * (tile + 6)))
        if lines_path.exists():
            im = Image.open(lines_path).convert("RGB")
            for r, box in enumerate(((0, 0, 900, 900), (908, 908, 1808, 1808))):
                full.paste(im.crop(box).resize((tile, tile), Image.BICUBIC), (x0, 40 + (2 + r) * (tile + 6)))
    for r, text in enumerate(labels):
        draw.text((4, 40 + r * (tile + 6) + 4), text, fill=(255, 255, 0))
    full.save(ROOT / "sheets" / "rounds.png")
    print("rounds")


if __name__ == "__main__":
    {"slabs": slabs, "beds": beds, "rounds": rounds}[sys.argv[1]]()
