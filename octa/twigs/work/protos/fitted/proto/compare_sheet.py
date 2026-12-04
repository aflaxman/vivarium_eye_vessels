"""A sheet for looking: slabs of a network through the instrument copy beside real slabs of the same
kind at the same scale (3 x 3 mm, shown at 2 pixels per pixel of the device).

    python compare_sheet.py PREFIX OUT.png [loss] [real eye numbers, comma separated]

Row 1 superficial, row 2 deep. Columns: real OCTAGON eyes (Topcon Triton, healthy), then the network
with every capillary drawn, then with the crude loss of see.crude_loss.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import see

OCTAGON = Path(__file__).resolve().parents[3] / "data" / "octagon" / "unpacked" / "OCTAGON2.0" / "health_labeled"


def octagon_eyes() -> list[Path]:
    return sorted(p.parent for p in OCTAGON.rglob("angio3superf.tif"))


def real_pair(eye: Path) -> tuple[np.ndarray, np.ndarray]:
    out = []
    for name in ("angio3superf.tif", "angio3prof.tif"):
        im = Image.open(eye / name).convert("L")
        if im.size != (320, 320):
            im = im.resize((320, 320), Image.BICUBIC)
        out.append(np.asarray(im))
    return out[0], out[1]


def sheet(columns: list[tuple[str, np.ndarray, np.ndarray]], out: str, k: int = 2) -> None:
    w = 320 * k + 6
    full = Image.new("L", (len(columns) * w, 2 * w + 16), 40)
    draw = ImageDraw.Draw(full)
    for n, (title, sup, deep) in enumerate(columns):
        for r, pic in enumerate((sup, deep)):
            im = Image.fromarray(pic.astype(np.uint8))
            if im.size != (320, 320):
                im = im.resize((320, 320), Image.BICUBIC)
            full.paste(im.resize((320 * k, 320 * k), Image.BICUBIC), (n * w, 16 + r * w))
        draw.text((n * w + 4, 2), title, fill=255)
    full.save(out)


if __name__ == "__main__":
    prefix, out = sys.argv[1], sys.argv[2]
    loss = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35
    picks = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else [1, 20]
    eyes = octagon_eyes()
    columns = []
    for i in picks:
        sup, deep = real_pair(eyes[i])
        columns.append((f"real (OCTAGON eye {i})", sup, deep))
    full = see.render(prefix, "triton")
    columns.append(("network, every capillary drawn", full["superficial"], full["deep"]))
    if loss > 0:
        lossy = see.render(prefix, "triton", loss=loss)
        columns.append((f"network, crude loss {loss:.2f}", lossy["superficial"], lossy["deep"]))
    sheet(columns, out)
