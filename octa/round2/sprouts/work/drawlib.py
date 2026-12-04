"""Plain line drawings of a network: one bed per panel, lumens true to scale."""
from __future__ import annotations
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


def draw_bed(nodes, segments, beds, centre=(0.0, 0.0), side=3.0, px=1000, trees=True, colour=False, extra=None, min_width=1.0):
    """Lines of the given beds (and the drawn trees) in a square window; returns a PIL image."""
    ss = 2  # supersampling
    n = px * ss
    seg = segments
    role = seg["role"].to_numpy()
    bed = seg["bed"].to_numpy()
    kind = seg["kind"].to_numpy()
    pick = np.isin(bed, beds) & (role != 0)
    if extra is not None:
        pick |= extra
    if trees:
        pick |= role == 0
    xa, ya = nodes["x"].to_numpy()[seg["a"].to_numpy()], nodes["y"].to_numpy()[seg["a"].to_numpy()]
    xb, yb = nodes["x"].to_numpy()[seg["b"].to_numpy()], nodes["y"].to_numpy()[seg["b"].to_numpy()]
    left, top = centre[0] - side / 2, centre[1] + side / 2
    inside = (np.maximum(xa, xb) > left - 0.05) & (np.minimum(xa, xb) < left + side + 0.05) & (np.maximum(ya, yb) > top - side - 0.05) & (np.minimum(ya, yb) < top + 0.05)
    idx = np.flatnonzero(pick & inside)
    im = Image.new("RGB" if colour else "L", (n, n), 0)
    d = ImageDraw.Draw(im)
    scale = n / side
    rad = seg["radius"].to_numpy()
    order = idx[np.argsort(rad[idx])]
    for i in order:
        w = max(min_width * ss, 2 * rad[i] * scale)
        if colour:
            fill = (255, 90, 90) if kind[i] == 1 else (90, 140, 255) if kind[i] == 2 else (235, 235, 235)
            if role[i] == 4:
                fill = (255, 220, 80)
            if role[i] == 10:
                fill = (120, 255, 160)
        else:
            fill = 255
        p0 = ((xa[i] - left) * scale, (top - ya[i]) * scale)
        p1 = ((xb[i] - left) * scale, (top - yb[i]) * scale)
        d.line([p0, p1], fill=fill, width=int(round(w)))
        if w >= 3 * ss:
            r = w / 2
            d.ellipse((p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r), fill=fill)
    return im.resize((px, px), Image.LANCZOS)


def label(im, text, size=18):
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", size)
    except Exception:
        font = ImageFont.load_default()
    box = d.textbbox((0, 0), text, font=font)
    d.rectangle((0, 0, box[2] + 10, box[3] + 8), fill=0)
    d.text((5, 3), text, fill=(255, 255, 0) if im.mode == "RGB" else 255, font=font)
    return im


def row(images, gap=6, bg=40):
    h = max(i.height for i in images)
    w = sum(i.width for i in images) + gap * (len(images) - 1)
    mode = "RGB" if any(i.mode == "RGB" for i in images) else "L"
    out = Image.new(mode, (w, h), bg if mode == "L" else (bg, bg, bg))
    x = 0
    for i in images:
        out.paste(i.convert(mode), (x, 0))
        x += i.width + gap
    return out


def column(images, gap=6, bg=40):
    w = max(i.width for i in images)
    h = sum(i.height for i in images) + gap * (len(images) - 1)
    mode = "RGB" if any(i.mode == "RGB" for i in images) else "L"
    out = Image.new(mode, (w, h), bg if mode == "L" else (bg, bg, bg))
    y = 0
    for i in images:
        out.paste(i.convert(mode), (0, y))
        y += i.height + gap
    return out
