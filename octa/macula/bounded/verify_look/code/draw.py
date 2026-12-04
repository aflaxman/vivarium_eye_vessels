"""My own sheets of node tables (no code of the colleague's is used): one eye, one window, the five variants.

    py.sh code/draw.py SEED [SEED ...]

Per eye three sheets under sheets/: eyeSEED_within_1p5mm.png (3 x 3 mm about the fovea), eyeSEED_within_3mm.png
(6 x 6 mm about the fovea) and eyeSEED_posterior_pole.png (12 x 12 mm about the point 2.3 mm nasal of the fovea).
Six panels: U | S | B- / B0 | B* | U in grey under B* in colour.  Every row of the node table is a straight
stroke from its parent to itself as wide as its lumen (2 x radius) at the scale of the panel (strokes that
would be thinner than 0.8 pixel are drawn 0.8 pixel wide and paler); arteries red, veins blue; rows of 40 um
and more lie on a yellow band 2.6 times their width; the planned avascular zone is the black outline; the
dotted circle is the reach of the stage (2.4 mm). The nerve head is at positive x (right of the fovea).
For looking, the whole sheet reduced to 1568 pixels (the pole: 1176) under work/looking/; code/zoom.py draws
any window of an eye larger.
"""
from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from PIL import Image, ImageDraw, ImageFont

from common import HERE, ORDER, TITLE, WORK, load_nodes, load_static

RED, BLUE = (0.78, 0.07, 0.15), (0.10, 0.28, 0.75)
WINDOWS = {"within_1p5mm": ((0.0, 0.0), 1.5, 0.5), "within_3mm": ((0.0, 0.0), 3.0, 1.0), "posterior_pole": ((2.3, 0.0), 6.0, 2.0)}
PANEL = 784


def strokes(nodes, centre, half):
    """Segments (n, 2, 2), lumen in um and type of the rows that touch the window."""
    parent = nodes["parent"].to_numpy()
    has = parent >= 0
    index = nodes.index.to_numpy()
    position = np.full(index.max() + 1, -1)
    position[index] = np.arange(len(index))
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    pi = position[parent[has]]
    a = np.c_[x[pi], y[pi]]
    b = np.c_[x[has], y[has]]
    lumen = 2000.0 * nodes["radius"].to_numpy()[has]
    kind = nodes["vtype"].to_numpy()[has]
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    cx, cy = centre
    keep = (hi[:, 0] >= cx - half) & (lo[:, 0] <= cx + half) & (hi[:, 1] >= cy - half) & (lo[:, 1] <= cy + half) & np.isfinite(lumen)
    return np.stack([a[keep], b[keep]], axis=1), lumen[keep], kind[keep]


def panel(layers, static, centre, half, bar, px=PANEL):
    """One panel as an RGB array. `layers` is a list of (nodes, grey) drawn in that order."""
    dpi = 100
    fig = plt.figure(figsize=(px / dpi, px / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(centre[0] - half, centre[0] + half)
    ax.set_ylim(centre[1] - half, centre[1] + half)
    ax.set_aspect("equal")
    ax.axis("off")
    um_per_px = 2000.0 * half / px
    to_points = 72.0 / dpi
    for nodes, grey in layers:
        seg, lumen, kind = strokes(nodes, centre, half)
        width_px = lumen / um_per_px
        thin = width_px < 0.8
        alpha = np.where(thin, np.clip(width_px / 0.8, 0.35, 1.0), 1.0)
        width = np.maximum(width_px, 0.8) * to_points
        if grey:
            colours = np.c_[np.full((len(seg), 3), 0.62), alpha]
        else:
            wide = lumen >= 40.0
            if wide.any():
                ax.add_collection(LineCollection(seg[wide], linewidths=2.6 * width[wide], colors=[(1.0, 0.86, 0.15, 1.0)], capstyle="round", zorder=1))
            base = np.where((kind == 1)[:, None], np.array(RED)[None, :], np.array(BLUE)[None, :])
            colours = np.c_[base, alpha]
        order = np.argsort(lumen)
        ax.add_collection(LineCollection(seg[order], linewidths=width[order], colors=colours[order], capstyle="round", zorder=2 if grey else 3))
    theta, radius = static["zone_theta"], static["zone_radius"]
    ax.plot(radius * np.cos(theta), radius * np.sin(theta), color="black", lw=0.9, zorder=5)
    if half > 2.4:
        t = np.linspace(0, 2 * np.pi, 361)
        ax.plot(2.4 * np.cos(t), 2.4 * np.sin(t), color=(0.2, 0.2, 0.2), lw=1.1, ls=(0, (3, 5)), zorder=5)
        d, r = static["disc"], float(static["disc_radius"])
        ax.plot(d[0] + r * np.cos(t), d[1] + r * np.sin(t), color=(0.25, 0.25, 0.25), lw=0.6, zorder=5)
    x0, y0 = centre[0] - half + 0.06 * half, centre[1] - half + 0.07 * half
    ax.plot([x0, x0 + bar], [y0, y0], color="black", lw=2.0, zorder=6)
    ax.text(x0 + bar / 2, y0 + 0.03 * half, f"{bar:g} mm", ha="center", va="bottom", fontsize=9, zorder=6)
    fig.canvas.draw()
    image = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
    plt.close(fig)
    return image


def titled(image, text):
    """The panel with a title strip above it."""
    strip = Image.new("RGB", (image.shape[1], 30), "white")
    draw = ImageDraw.Draw(strip)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 19)
    except OSError:
        font = ImageFont.load_default()
    draw.text((8, 4), text, fill="black", font=font)
    out = Image.new("RGB", (image.shape[1], image.shape[0] + 30), "white")
    out.paste(strip, (0, 0))
    out.paste(Image.fromarray(image), (0, 30))
    return out


def grid(tiles, columns):
    w, h = tiles[0].size
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * w + (columns - 1) * 6, rows * h + (rows - 1) * 6), "white")
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % columns) * (w + 6), (i // columns) * (h + 6)))
    return sheet


def main(seeds):
    (HERE / "sheets").mkdir(exist_ok=True)
    (WORK / "looking").mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        static = load_static(seed)
        tables = {name: load_nodes(seed, name) for name in ORDER}
        zone = float(np.mean(static["zone_radius"]))
        for window, (centre, half, bar) in WINDOWS.items():
            tiles = [titled(panel([(tables[name], False)], static, centre, half, bar), f"eye {seed}   {TITLE[name]}") for name in ORDER]
            tiles.append(titled(panel([(tables["U"], True), (tables["Bs"], False)], static, centre, half, bar), f"eye {seed}   U in grey under B* in colour"))
            sheet = grid(tiles, 3)
            sheet.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(HERE / "sheets" / f"eye{seed}_{window}.png", optimize=True)
            wide = 1176 if window == "posterior_pole" else 1568
            small = sheet.resize((wide, round(sheet.size[1] * wide / sheet.size[0])), Image.LANCZOS)
            small.save(WORK / "looking" / f"eye{seed}_{window}.png", optimize=True)
        print(f"drawn eye {seed} (planned zone, mean radius {zone:.3f} mm)", flush=True)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
