"""Does anything trivial separate real tiles from simulated ones?  (python -I)

    python -I check_tiles.py TILES_DIR KEY_JSON OUT_JSON

Per tile: the file (size, PNG header, chunks), grey-level statistics, the border, sharpness,
grain along rows against columns, the trace of the JPEG step, where the avascular zone lies.
Per feature: mean and SD by group, and how well the feature alone tells real from simulated
(area under the ROC curve: 0.5 none, 0 or 1 complete), within each device and kind of slab and
over all tiles.
"""

from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.fft import dctn

TILES, KEY, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
Q75 = np.array([8, 6, 5, 8, 12, 20, 26, 31, 6, 6, 7, 10, 13, 29, 30, 28, 7, 7, 8, 12, 20, 29, 35, 28, 7, 9, 11, 15, 26, 44, 40, 31,
                9, 11, 19, 28, 34, 55, 52, 39, 12, 18, 28, 32, 41, 52, 57, 46, 25, 32, 39, 44, 52, 61, 60, 51, 36, 46, 48, 49, 56, 50, 52, 50], float).reshape(8, 8)


def png_chunks(path: Path) -> tuple[list[str], dict]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path.name}: not a PNG")
    at, names, header = 8, [], {}
    while at < len(data):
        length, kind = struct.unpack(">I4s", data[at : at + 8])
        if kind == b"IHDR":
            w, h, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", data[at + 8 : at + 21])
            header = {"width": w, "height": h, "bit_depth": depth, "colour_type": colour, "interlace": interlace}
        names.append(kind.decode())
        at += 12 + length
    return names, header


def quantised_share(grey: np.ndarray) -> float:
    h, w = (grey.shape[0] // 8) * 8, (grey.shape[1] // 8) * 8
    blocks = grey[:h, :w].astype(float).reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3) - 128.0
    ratio = dctn(blocks, axes=(2, 3), norm="ortho") / Q75[None, None]
    near = np.abs(ratio - np.round(ratio)) < 0.2
    return float(near[np.broadcast_to(Q75[None, None] >= 3, near.shape)].mean())


def zone_offset(image: np.ndarray, field_mm: float = 2.85) -> tuple[float, float]:
    n = image.shape[0]
    mm = field_mm / n
    smooth = ndimage.gaussian_filter(image, 0.10 / mm)
    yy, xx = np.mgrid[0:n, 0:n]
    x_mm, y_mm = (xx + 0.5) * mm - field_mm / 2, field_mm / 2 - (yy + 0.5) * mm
    lowest = np.where(np.hypot(x_mm, y_mm) < 1.1, smooth, np.inf)
    at = np.unravel_index(np.argmin(lowest), lowest.shape)
    level = smooth[at] + (np.median(smooth) - smooth[at]) / 3.0
    labels, _ = ndimage.label(smooth < level)
    region = labels == labels[at]
    return float(x_mm[region].mean()), float(y_mm[region].mean())


def features(path: Path) -> dict:
    chunks, header = png_chunks(path)
    with Image.open(path) as image:
        mode, size, info = image.mode, image.size, dict(image.info)
        g = np.asarray(image, dtype=float)
    n = g.shape[0]
    hist = np.bincount(g.astype(int).ravel(), minlength=256)
    used = np.nonzero(hist)[0]
    spectrum = np.abs(np.fft.fftshift(np.fft.fft2(g - g.mean()))) ** 2
    fy, fx = np.mgrid[-n // 2 : n - n // 2, -n // 2 : n - n // 2]
    radius = np.hypot(fx, fy) / (n / 2)
    fine = (radius > 1 / 6) & (radius <= 1 / 2)  # the tile is about twice the device grid
    along_rows = spectrum[fine & (np.abs(fx) > 2 * np.abs(fy))].sum()  # structure that varies along a row
    along_cols = spectrum[fine & (np.abs(fy) > 2 * np.abs(fx))].sum()
    half = ndimage.zoom(g, 0.5, order=1) if n % 2 == 0 else g
    frame = np.ones_like(g, bool)
    frame[2:-2, 2:-2] = False
    inner = np.zeros_like(g, bool)
    inner[2:10, 2:-2] = inner[-10:-2, 2:-2] = inner[2:-2, 2:10] = inner[2:-2, -10:-2] = True
    dx, dy = zone_offset(g)
    return {
        "file_bytes": path.stat().st_size, "width": size[0], "height": size[1], "mode": mode, "bit_depth": header["bit_depth"], "colour_type": header["colour_type"],
        "chunks": "+".join(sorted(set(chunks))), "png_info_keys": sorted(info),
        "compressed_bytes_if_png9": len(zlib.compress(g.astype(np.uint8).tobytes(), 9)),
        "mean": float(g.mean()), "median": float(np.median(g)), "sd": float(g.std()), "p1": float(np.percentile(g, 1)), "p99": float(np.percentile(g, 99)),
        "zero_share": float(np.mean(g == 0)), "saturated_share": float(np.mean(g == 255)), "empty_levels": int((hist[used.min() : used.max() + 1] == 0).sum()),
        "frame_over_inside": float(g[frame].mean() / max(g[inner].mean(), 1e-9)),
        "fine_power_share": float(spectrum[fine].sum() / spectrum[radius <= 1 / 2].sum()),
        "rows_over_columns": float(along_cols / max(along_rows, 1e-9)),
        "q75_share_half_size": quantised_share(half),
        "zone_dx_mm": dx, "zone_dy_mm": dy, "zone_distance_mm": float(np.hypot(dx, dy)),
    }


def auc(positive: np.ndarray, negative: np.ndarray) -> float:
    if len(positive) == 0 or len(negative) == 0:
        return float("nan")
    greater = (positive[:, None] > negative[None, :]).sum() + 0.5 * (positive[:, None] == negative[None, :]).sum()
    return float(greater / (len(positive) * len(negative)))


def main() -> None:
    key = {row["tile"]: row for row in json.loads(KEY.read_text())["tiles"]}
    names = sorted(p.name for p in TILES.glob("tile_*.png"))
    if set(names) != set(key):
        raise SystemExit("tiles and key do not match")
    others = sorted(p.name for p in TILES.iterdir() if p.name not in names)
    rows = []
    for name in names:
        row = features(TILES / name)
        row.update({k: key[name][k] for k in ("real_or_simulated", "design", "device", "slab")})
        row["tile"] = name
        rows.append(row)
    numeric = [k for k, v in rows[0].items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    constant = {k: sorted({str(r[k]) for r in rows}) for k in ("file_bytes", "width", "height", "mode", "bit_depth", "colour_type", "chunks", "png_info_keys")}
    print("other files in the tiles folder:", others)
    print("the same for every tile?")
    for k, values in constant.items():
        print(f"   {k:16s} {values}")
    report = {"constant": constant, "other_files": others, "groups": {}, "auc": {}, "tiles": rows}
    kinds = [(d, s) for d in ("Topcon", "Zeiss") for s in ("superficial", "deep")]
    print("\nmean (SD) by group; AUC real against simulated designs, and against the stand-in")
    for feature in numeric:
        if len({r[feature] for r in rows}) == 1:
            continue
        print(f"-- {feature}")
        report["groups"][feature], report["auc"][feature] = {}, {}
        for device, slab in kinds + [("all", "all")]:
            pick = [r for r in rows if (device == "all" or (r["device"] == device and r["slab"] == slab))]
            real = np.array([r[feature] for r in pick if r["real_or_simulated"] == "real"], float)
            design = np.array([r[feature] for r in pick if r["real_or_simulated"] == "simulated" and r["design"] != "standin"], float)
            standin = np.array([r[feature] for r in pick if r["design"] == "standin"], float)
            a, b = auc(real, design), auc(real, standin)
            label = f"{device} {slab}"
            report["groups"][feature][label] = {"real": [float(real.mean()), float(real.std())], "designs": [float(design.mean()), float(design.std())], "standin": [float(standin.mean()), float(standin.std())]}
            report["auc"][feature][label] = {"real_vs_designs": a, "real_vs_standin": b}
            flag = "  <-- separates" if (a <= 0.02 or a >= 0.98) else ""
            print(f"   {label:19s} real {real.mean():9.3f} ({real.std():7.3f})  designs {design.mean():9.3f} ({design.std():7.3f})  stand-in {standin.mean():9.3f} ({standin.std():7.3f})  AUC {a:.2f} / {b:.2f}{flag}")
    by_design = {}
    for r in rows:
        by_design.setdefault((r["real_or_simulated"], r["design"] or "real", r["device"], r["slab"]), []).append(r["mean"])
    print("\nmean grey by design, device and slab:")
    for label, values in sorted(by_design.items()):
        print("   ", label, [round(v, 1) for v in values])
    OUT.write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
