"""Picture of the first sketch: the vessels of today, the sketched capillary layer, and the
sketch seen through a crude instrument (blur, sampling, noise).

    python draw_sketch.py PREFIX OUT_PNG
"""

from __future__ import annotations

import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage

HALF = 1.5
FINE = 1500  # pixels across the 3 mm field: 2 um per pixel
INK, MUTED = "#191919", "#666666"
ARTERY_RGB, VEIN_RGB, CAPILLARY_RGB = (214, 48, 49), (37, 99, 204), (120, 120, 120)


def to_pixel(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return (x + HALF) / (2 * HALF) * FINE - 0.5, (HALF - y) / (2 * HALF) * FINE - 0.5


def draw_lines(image: Image.Image, table: pd.DataFrame, width_um: np.ndarray, fill) -> None:
    draw = ImageDraw.Draw(image)
    u0, v0 = to_pixel(table["x0"].to_numpy(), table["y0"].to_numpy())
    u1, v1 = to_pixel(table["x1"].to_numpy(), table["y1"].to_numpy())
    for a, b, c, d, w in zip(u0, v0, u1, v1, width_um):
        wide = max(1, int(round(w / 2.0)))
        draw.line([(a, b), (c, d)], fill=fill, width=wide)
        if wide >= 3:
            draw.ellipse((c - wide / 2, d - wide / 2, c + wide / 2, d + wide / 2), fill=fill)


def main() -> None:
    prefix, out = sys.argv[1], sys.argv[2]
    vessels = pd.read_parquet(prefix + "_vessels.parquet")
    capillaries = pd.read_parquet(prefix + "_capillaries.parquet")
    capillaries = capillaries[capillaries["perfused"]]
    diameter = 2000.0 * vessels["radius"].to_numpy()
    artery = (vessels["vtype"] == 1).to_numpy()

    panels = []
    for with_capillaries in (False, True):
        image = Image.new("RGB", (FINE, FINE), "white")
        if with_capillaries:
            draw_lines(image, capillaries, np.full(len(capillaries), 6.0), CAPILLARY_RGB)
        draw_lines(image, vessels[~artery], diameter[~artery], VEIN_RGB)
        draw_lines(image, vessels[artery], diameter[artery], ARTERY_RGB)
        panels.append(np.asarray(image))

    lumen = Image.new("L", (FINE, FINE), 0)
    draw_lines(lumen, capillaries, np.full(len(capillaries), 6.0), 255)
    draw_lines(lumen, vessels, diameter, 255)
    signal = np.asarray(lumen, dtype=float) / 255.0
    rng = np.random.default_rng(7)
    blurred = ndimage.gaussian_filter(signal, 8.0 / 2.0)  # sigma 8 um
    block = FINE // 300
    sampled = blurred[: 300 * block, : 300 * block].reshape(300, block, 300, block).mean(axis=(1, 3))
    flow = 1.0 - np.exp(-sampled / 0.22)
    speckle = rng.gamma(4.0, 1 / 4.0, flow.shape)
    floor = rng.gamma(2.0, 0.035, flow.shape)
    octa = np.clip(flow * speckle + floor, 0, 1.3) / 1.3

    figure, axes = plt.subplots(1, 3, figsize=(15.6, 6.3), dpi=140)
    figure.patch.set_facecolor("white")
    titles = [
        ("Today", "arterioles (red) and venules (blue) only"),
        ("Sketch", "one capillary layer added between them"),
        ("Sketch through a crude instrument", "blur, 10 µm pixels, speckle and a noise floor"),
    ]
    for axis, picture, (title, sub) in zip(axes, [panels[0], panels[1], octa], titles):
        axis.imshow(picture, cmap="gray", vmin=0, vmax=1, extent=(-HALF, HALF, -HALF, HALF))
        axis.set_title(title, loc="left", fontsize=13, color=INK, pad=22, fontweight="bold")
        axis.text(0, 1.02, sub, transform=axis.transAxes, fontsize=10.5, color=MUTED)
        axis.set_xticks([-1, 0, 1])
        axis.set_yticks([-1, 0, 1])
        axis.tick_params(colors=MUTED, labelsize=9, length=3)
        for spine in axis.spines.values():
            spine.set_color("#c8c8c8")
        axis.set_xlabel("mm from the fovea (disc to the right)", fontsize=9.5, color=MUTED)
    figure.suptitle(
        "A first feasibility sketch of a capillary layer in the central 3 × 3 mm of a simulated eye"
        " — not the model yet",
        x=0.012,
        ha="left",
        fontsize=14,
        color=INK,
    )
    figure.tight_layout(rect=(0, 0.02, 1, 0.94))
    figure.savefig(out, facecolor="white")


if __name__ == "__main__":
    main()
