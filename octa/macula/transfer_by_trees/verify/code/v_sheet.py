"""Sheets of the checker's own four eyes (6509, 6514, 6519, 6524), from the files of MY rebuild (verify/work/rebuild/sets),
which are the builder's files byte for byte. Simulated pictures only.

    /opt/vev/bin/python -I verify/code/v_sheet.py  ->  verify/sheets/*.png
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

V = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/verify")
SETS = V / "work" / "rebuild" / "sets"
EYES, ROOTS = (6509, 6514, 6519, 6524), ("U", "S", "Bs")
NAME = {"U": "U (engine as it is)", "S": "S (studied stage)", "Bs": "B* (bound, slack 0.3)"}


def grey(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L"))


def sheet(set_name: str, label: str, out: str, crop: int | None = None, scale: int = 1, label2: str | None = None) -> None:
    side = (2 * crop if crop else 304) * scale
    pad, top, left = 6, 30, 70
    W, H = left + 6 * (side + pad), top + len(EYES) * (side + pad)
    canvas = Image.new("L", (W, H), 30)
    draw = ImageDraw.Draw(canvas)
    for j, root in enumerate(ROOTS):
        draw.text((left + (2 * j) * (side + pad), 8), f"{NAME[root]}: picture", fill=255)
        draw.text((left + (2 * j + 1) * (side + pad), 8), f"{NAME[root]}: label {label}" + (f" (grey) and {label2} (white)" if label2 else ""), fill=255)
    for i, eye in enumerate(EYES):
        draw.text((4, top + i * (side + pad) + 4), f"eye {eye}", fill=255)
        if eye % 2 == 0:
            draw.text((4, top + i * (side + pad) + 18), "mirrored", fill=160)
        for j, root in enumerate(ROOTS):
            folder = SETS / root / set_name
            pic = grey(folder / "images" / f"e{eye}_a0.png")
            lab = (grey(folder / "labels" / label / f"e{eye}_a0.png") > 127)
            shown = np.where(lab, 255, 0).astype(np.uint8)
            if label2:
                lab2 = grey(folder / "labels" / label2 / f"e{eye}_a0.png") > 127
                shown = np.where(lab2, 255, np.where(lab, 120, 0)).astype(np.uint8)
            if crop:
                c = 152
                pic, shown = pic[c - crop:c + crop, c - crop:c + crop], shown[c - crop:c + crop, c - crop:c + crop]
            for k, a in enumerate((pic, shown)):
                im = Image.fromarray(a)
                if scale != 1:
                    im = im.resize((side, side), Image.NEAREST)
                canvas.paste(im, (left + (2 * j + k) * (side + pad), top + i * (side + pad)))
    canvas.save(V / "sheets" / out)
    print("wrote", out, canvas.size)


if __name__ == "__main__":
    sheet("g1lumen_units_inner", "large", "mine_octa500_3m.png")
    sheet("g1_units_dvc", "thin", "mine_rose1_dvc.png")
    sheet("g1s_units_svc", "thick", "mine_rose1_svc.png", label2="thin")
    sheet("g1lumen_units_inner", "large", "mine_octa500_3m_centre.png", crop=76, scale=2)
    sheet("g1_units_dvc", "thin", "mine_rose1_dvc_centre.png", crop=76, scale=2)
