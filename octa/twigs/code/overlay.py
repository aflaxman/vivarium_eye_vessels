"""A picture with the circles and the crossings of spokes.measure drawn on it (for looking)."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

SCALE = 3


def overlay(img: np.ndarray, result: dict, scale: int = SCALE, only_standing_out: bool = False) -> Image.Image:
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((img.shape[1] * scale, img.shape[0] * scale), Image.BICUBIC).convert("RGB")
    draw = ImageDraw.Draw(base)
    pic = result["picture"]
    cr, cc = pic["centre_used_row"], pic["centre_used_col"]
    um = pic["um"]

    def xy(r, c):
        return ((c + 0.5) * scale, (r + 0.5) * scale)

    for radius in result["circles"]:
        rp = 1000.0 * float(radius) / um * scale
        x, y = xy(cr, cc)
        draw.ellipse((x - rp, y - rp, x + rp, y + rp), outline=(70, 70, 160))
    x, y = xy(cr, cc)
    draw.line((x - 6, y, x + 6, y), fill=(255, 255, 0))
    draw.line((x, y - 6, x, y + 6), fill=(255, 255, 0))
    for c in result["crossings"]:
        if c.get("stands_out"):
            colour = (255, 60, 60) if c["wide"] else (255, 170, 0)
        elif only_standing_out:
            continue
        else:
            colour = (0, 200, 255)
        if "_course" in c:
            rows, cols = c["_course"]
            pts = [xy(r, q) for r, q in zip(rows, cols) if np.isfinite(r) and np.isfinite(q)]
            if c.get("stands_out") and len(pts) > 1:
                draw.line(pts, fill=colour, width=1)
        x, y = xy(c["row"], c["col"])
        s = 3 if c.get("stands_out") else 1
        draw.ellipse((x - s, y - s, x + s, y + s), outline=colour)
    return base
