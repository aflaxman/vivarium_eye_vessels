"""Check 2 (overlays): every label laid over its picture, six samples per set, to be looked at.

    /opt/vev/bin/python -I -B 06_overlays.py [SET ...]          the sheets of the named sets (default: all)
    /opt/vev/bin/python -I -B 06_overlays.py --one SET SAMPLE [ROW0 COL0 SIDE ZOOM]   one sample, any cut-out

A superficial set gets two sheets of three samples (sheets/overlay_<set>_1.png, _2.png); per sample a row:
  picture | labels/all (green) | labels/thick (orange) with labels/thin (yellow lines) | labels/large (cyan)
A deep set gets one sheet of six samples: picture | labels/thin (yellow lines), twice per row.

The same six samples in every set, so that designs and instruments can be compared: three are shown at
the fovea, three in the upper left quarter; cut-outs of 152 x 152 px at three times the size. The grey
of a panel is stretched between the 0.5th and 99.5th percentile of its picture (the harness standardises
every picture too), so a dark set is not judged darker than the network sees it. Mask labels are a
colour tint, line labels full colour. No real image is used here.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import checklib as cl  # noqa: E402

# (sample, where): chosen from the records for what the samplers drew (see log.md)
SAMPLES = (
    ("e6001_a0", "fovea"),   # an ordinary acquisition of both instruments
    ("e6008_a2", "corner"),  # mirrored eye; thin-volume: 15 motion events up to 113 um, no projection removal
    ("e6016_a2", "fovea"),   # mirrored eye; thin-volume: a blink and 8 motion events up to 148 um
    ("e6019_a0", "corner"),  # thin-volume: a "clean" scan (no noise at all)
    ("e6029_a0", "fovea"),   # thin-volume: motion strength 8.7, 19 events up to 260 um
    ("e6031_a2", "corner"),  # an eye of the validation part
)
SIDE, ZOOM = 152, 3
GREEN, ORANGE, YELLOW, CYAN = (40, 220, 60), (255, 140, 0), (255, 255, 0), (0, 220, 255)


def stretched(picture: np.ndarray) -> np.ndarray:
    lo, hi = np.percentile(picture, [0.5, 99.5])
    return np.clip((picture - lo) / max(hi - lo, 1.0), 0.0, 1.0)


def cut(array: np.ndarray, where: str | tuple[int, int, int]) -> np.ndarray:
    if where == "fovea":
        r0 = c0 = (cl.PIXELS - SIDE) // 2
        side = SIDE
    elif where == "corner":
        r0 = c0 = 0
        side = SIDE
    else:
        r0, c0, side = where
    return array[r0:r0 + side, c0:c0 + side]


def rgb(grey01: np.ndarray) -> np.ndarray:
    return np.repeat((grey01[..., None] * 255.0), 3, axis=2)


def tint(base: np.ndarray, mask: np.ndarray, colour: tuple[int, int, int], alpha: float) -> np.ndarray:
    out = base.copy()
    out[mask] = (1 - alpha) * out[mask] + alpha * np.array(colour, float)
    return out


def enlarge(panel: np.ndarray, zoom: int) -> Image.Image:
    return Image.fromarray(np.clip(panel, 0, 255).astype(np.uint8)).resize((panel.shape[1] * zoom, panel.shape[0] * zoom), Image.NEAREST)


def panels_of(name: str, sample: str, where, stretch_on_whole: bool = True) -> list[tuple[str, np.ndarray]]:
    picture = cl.image(name, sample)
    grey = cut(stretched(picture), where)
    base = rgb(grey)
    out = [(f"{sample} picture (mean grey {picture.mean():.0f})", base)]
    if name.endswith("_svc"):
        labels = {k: cut(cl.label(name, k, sample), where) for k in cl.SVC_LABELS}
        out.append((f"all, {labels['all'].mean():.2f} of this cut-out", tint(base, labels["all"], GREEN, 0.38)))
        both = tint(tint(base, labels["thick"], ORANGE, 0.40), labels["thin"], YELLOW, 0.85)
        out.append((f"thick {labels['thick'].mean():.2f} + thin lines", both))
        out.append((f"large, {labels['large'].mean():.3f}", tint(base, labels["large"], CYAN, 0.45)))
    else:
        lines = cut(cl.label(name, "thin", sample), where)
        out.append((f"deep thin lines, {lines.mean():.3f}", tint(base, lines, YELLOW, 0.85)))
    return out


def sheet(rows: list[list[tuple[str, np.ndarray]]], title: str, path: Path, zoom: int = ZOOM) -> None:
    side = rows[0][0][1].shape[0] * zoom
    columns = max(len(r) for r in rows)
    pad, head, cap = 6, 26, 18
    width = columns * (side + pad) + pad
    height = head + len(rows) * (side + cap + pad) + pad
    canvas = Image.new("RGB", (width, height), (20, 20, 20))
    pen = ImageDraw.Draw(canvas)
    pen.text((pad, 6), title, fill=(255, 255, 255))
    for i, row in enumerate(rows):
        for j, (caption, panel) in enumerate(row):
            x, y = pad + j * (side + pad), head + i * (side + cap + pad)
            pen.text((x, y), caption, fill=(230, 230, 230))
            canvas.paste(enlarge(panel, zoom), (x, y + cap))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, format="PNG", optimize=True)


def sheets_of(name: str) -> list[Path]:
    made = []
    if name.endswith("_svc"):
        for part in (0, 1):
            path = cl.SHEETS / f"overlay_{name}_{part + 1}.png"
            if not path.exists():
                rows = [panels_of(name, s, w) for s, w in SAMPLES[3 * part:3 * part + 3]]
                sheet(rows, f"{name}: picture | labels/all | labels/thick + labels/thin | labels/large   (152 px cut-outs x 3; grey stretched per picture)", path)
            made.append(path)
    else:
        path = cl.SHEETS / f"overlay_{name}.png"
        if not path.exists():
            pairs = [panels_of(name, s, "fovea") for s, _ in SAMPLES]
            rows = [pairs[0] + pairs[1], pairs[2] + pairs[3], pairs[4] + pairs[5]]
            sheet(rows, f"{name}: picture | labels/thin, twice per row   (152 px at the fovea x 3; grey stretched per picture)", path)
        made.append(path)
    return made


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--one":
        name, sample = sys.argv[2], sys.argv[3]
        where = (int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else "fovea"
        zoom = int(sys.argv[7]) if len(sys.argv) > 7 else ZOOM
        tag = "_".join(map(str, where)) if isinstance(where, tuple) else where
        path = cl.SHEETS / f"one_{name}_{sample}_{tag}.png"
        sheet([panels_of(name, sample, where)], f"{name} {sample} cut-out {where}", path, zoom)
        print(path)
        return
    for name in sys.argv[1:] or cl.set_names():
        for path in sheets_of(name):
            print(path, flush=True)


if __name__ == "__main__":
    main()
