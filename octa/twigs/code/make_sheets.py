"""Sheets: one eye, a real slab beside each rule, with a zoom on the macula.

    run.sh code/make_sheets.py DESIGN EYE DEVICE REAL_KEY RULE [RULE ...] [--mark]

Upper row: the whole 3 x 3 mm picture; lower row: the middle 1.2 x 1.2 mm enlarged. The pictures are those
that render_rules.py wrote (work/renders); the real one is an OCTAGON slab (Triton) or an AROMA scan graded
Good (PLEX Elite) and is shown with any device, said in its caption. No ROSE image is ever opened here.
--mark draws the circles and the vessels that stand out (spokes.measure) on the upper row.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import overlay
import spokes

sys.path.insert(0, str(spokes.JUDGE))
import realdata as rd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TILE = 640
PAD = 26


def _font(size: int = 15):
    for name in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def _pair(img: np.ndarray, um: float, mark: bool) -> tuple[Image.Image, Image.Image]:
    """The whole picture and its middle 1.2 mm, both TILE pixels wide. The middle is that of the zone found."""
    res = spokes.measure(img.astype(float), um)
    if mark:
        whole = overlay.overlay(img, res, scale=2, only_standing_out=True).resize((TILE, TILE), Image.BICUBIC)
    else:
        whole = Image.fromarray(img.astype(np.uint8)).resize((TILE, TILE), Image.BICUBIC).convert("RGB")
    half = int(round(600.0 / um))
    r0 = int(round(res["picture"]["centre_row"])) - half
    c0 = int(round(res["picture"]["centre_col"])) - half
    r0, c0 = min(max(r0, 0), img.shape[0] - 2 * half), min(max(c0, 0), img.shape[1] - 2 * half)
    zoom = Image.fromarray(img[r0 : r0 + 2 * half, c0 : c0 + 2 * half].astype(np.uint8)).resize((TILE, TILE), Image.BICUBIC).convert("RGB")
    return whole, zoom


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--mark"]
    mark = "--mark" in sys.argv
    design, eye, device, real_key, rules = args[0], int(args[1]), args[2], args[3], args[4:]
    real_device = "plex_3mm" if real_key.startswith(("train_", "test_")) else "triton_3mm"
    item = [s for s in rd.scans(real_device, quality=("Good",) if real_device == "plex_3mm" else None) if s["key"] == real_key][0]
    um = {"triton_3mm": 9.375, "angiovue_3mm": 3000.0 / 304}[device]
    tiles = [(f"real: {'OCTAGON, healthy, Triton' if real_device == 'triton_3mm' else 'AROMA, PLEX Elite'} 3 mm, superficial", rd.read_grey(item["slabs"]["superficial"]), item["um"])]
    for rule in rules:
        path = ROOT / "work" / "renders" / design / device / f"eye{eye}__{rule}__loss.png"
        tiles.append((f"simulated eye {eye} ({design}), {device.replace('_', ' ')}: {rule}", np.asarray(Image.open(path)).astype(float), um))
    sheet = Image.new("RGB", (len(tiles) * (TILE + 8) + 8, 2 * (TILE + PAD) + 16), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    font = _font()
    for k, (caption, img, pitch) in enumerate(tiles):
        whole, zoom = _pair(img, pitch, mark)
        x = 8 + k * (TILE + 8)
        draw.text((x, 4), caption, fill=(235, 235, 235), font=font)
        sheet.paste(whole, (x, PAD))
        draw.text((x, PAD + TILE + 6), "the middle 1.2 x 1.2 mm", fill=(200, 200, 200), font=font)
        sheet.paste(zoom, (x, 2 * PAD + TILE + 4))
    out = ROOT / "sheets"
    out.mkdir(exist_ok=True)
    name = f"{design}_{eye}_{device}{'_marked' if mark else ''}.png"
    sheet.save(out / name)
    print(out / name, sheet.size)


if __name__ == "__main__":
    main()
