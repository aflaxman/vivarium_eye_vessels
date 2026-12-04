"""The 72 tiles of the panel, the manifest and the key (python -I -B make_tiles.py).

Every tile, real or rendered, goes through the same export:

  1. the picture on the device's own grid, 8-bit grey (Triton kind 320 x 320, PLEX kind 300 x 300);
  2. Triton kind only: every picture carries exactly one JPEG compression at quality 75 with the standard tables
     on that grid. All real Triton files do already, the ones stored as TIFF too (scripts/jpeg_history.py: the
     same share of DCT coefficients on the quality-75 lattice, and one more round trip changes them by 0.03 grey
     levels), and the export prototype compresses its Triton pictures the same way itself. The physics prototype
     writes no file format, so its Triton pictures get the one round trip here. PLEX kind: none, as the real
     files (PNG) carry none;
  3. 8 pixels cut from every side (the real Triton files have a dark first and last column, the real PLEX files a
     brighter outer line; cut from all tiles alike): 304 x 304 and 284 x 284 pixels, 2.85 and 2.84 mm;
  4. bicubic resampling (Pillow) to 608 x 608;
  5. 8-bit grey PNG without deflate compression (compress_level 0), so that every file has the same number of bytes
     whatever it shows; no text chunks; all files get one modification time.

The order is a shuffle with a fixed seed. tiles/manifest.json: file, slab, field. key/key.json: the key.
"""
from __future__ import annotations

import io
import json
import os
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.fft import dctn

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
TILES, KEY = WORK.parent / "tiles", WORK.parent / "key"
NATIVE = {"triton": 320, "plex": 300}
CROP, SIZE, JPEG_QUALITY, SHUFFLE_SEED = 8, 608, 75, 20261203
MTIME = 1796256000  # 2026-12-03 00:00:00 UTC, the same for every file of the two folders
PRESET = {"triton": "triton_3mm", "plex": "plex_3mm"}


def native_grey(path: str, pixels: int) -> np.ndarray:
    with Image.open(path) as im:
        a = np.asarray(im.convert("RGB")) if im.mode not in ("L",) else np.asarray(im)
    if a.ndim == 3:
        assert np.array_equal(a[..., 0], a[..., 1]) and np.array_equal(a[..., 1], a[..., 2]), path
        a = a[..., 0]
    assert a.dtype == np.uint8 and a.shape == (pixels, pixels), (path, a.dtype, a.shape)
    return np.ascontiguousarray(a)


def jpeg_round_trip(a: np.ndarray) -> np.ndarray:
    buffer = io.BytesIO()
    Image.fromarray(a, "L").save(buffer, "JPEG", quality=JPEG_QUALITY)
    buffer.seek(0)
    with Image.open(buffer) as im:
        return np.asarray(im.convert("L")).copy()


ZIGZAG = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63]


def quality75_table() -> np.ndarray:
    buffer = io.BytesIO()
    Image.fromarray(np.zeros((16, 16), np.uint8), "L").save(buffer, "JPEG", quality=JPEG_QUALITY)
    buffer.seek(0)
    with Image.open(buffer) as im:
        zigzag = [im.quantization[0][i] for i in range(64)]
    q = np.zeros(64)
    q[ZIGZAG] = zigzag
    return q.reshape(8, 8)


def lattice_share(a: np.ndarray, table: np.ndarray) -> float:
    """Share of the DCT coefficients of the 8 x 8 blocks that sit on a multiple of the quality-75 step: about 0.6
    and more for a picture that was compressed that way, 0.4 to 0.5 for one that was not."""
    n = a.shape[0] // 8 * 8
    x = a[:n, :n].astype(float) - 128.0
    c = dctn(x.reshape(n // 8, 8, n // 8, 8).transpose(0, 2, 1, 3), axes=(2, 3), norm="ortho")
    r = c / table
    return float((np.abs(r - np.round(r)) < 0.15).mean())


def export_tile(native: np.ndarray, kind: str, needs_jpeg: bool) -> tuple[np.ndarray, np.ndarray]:
    a = jpeg_round_trip(native) if needs_jpeg else native
    cut = a[CROP:-CROP, CROP:-CROP]
    return np.asarray(Image.fromarray(cut, "L").resize((SIZE, SIZE), Image.BICUBIC)), a


def main() -> None:
    renders = json.loads((WORK / "renders.json").read_text())
    real = json.loads((WORK / "real_selection.json").read_text())
    items, problems = [], []
    for name, r in sorted(renders.items(), key=lambda kv: kv[1]["index"]):
        if not r.get("accepted"):
            problems.append(f"{name}: no rendering was kept ({[a.get('reasons', 'failed') for a in r['attempts']]})")
            continue
        items.append({
            "path": r["accepted"]["file"], "kind": r["device"], "needs_jpeg": r["device"] == "triton" and r["prototype"] == "physics",
            "key": {"real_or_rendered": "rendered", "source_or_instrument": r["prototype"], "preset": PRESET[r["device"]], "capillary_design": r["design"],
                    "eye": r["eye"], "slab": r["slab"], "noise_seed": r["accepted"]["seed"], "device": {"triton": "Topcon DRI OCT Triton", "plex": "Zeiss PLEX Elite 9000"}[r["device"]]},
        })
    for entry in real["octagon"] + real["aroma"]:
        for slab in ("superficial", "deep"):
            items.append({
                "path": entry[slab]["path"], "kind": entry["kind"], "needs_jpeg": False,
                "key": {"real_or_rendered": "real", "source_or_instrument": entry["dataset"], "preset": None, "capillary_design": None, "eye": entry["id"], "slab": slab,
                        "noise_seed": None, "device": entry["device"]},
            })
    random.Random(SHUFFLE_SEED).shuffle(items)

    TILES.mkdir(exist_ok=True)
    KEY.mkdir(exist_ok=True)
    for folder in (TILES, KEY):
        for old in folder.iterdir():
            old.unlink()
    manifest, key, private = [], [], []
    table = quality75_table()
    for number, item in enumerate(items, start=1):
        name = f"tile_{number:03d}.png"
        native = native_grey(item["path"], NATIVE[item["kind"]])
        tile, exported = export_tile(native, item["kind"], item["needs_jpeg"])
        assert tile.dtype == np.uint8 and tile.shape == (SIZE, SIZE)
        share_before, share_after = lattice_share(native, table), lattice_share(exported, table)
        assert (share_after > 0.56) == (item["kind"] == "triton"), (name, item["path"], share_before, share_after)
        private.append({"tile": name, "source_file": item["path"], "kind": item["kind"], "jpeg_round_trip_here": item["needs_jpeg"], "on_quality75_lattice_before": share_before,
                        "on_quality75_lattice_after": share_after, "native_mean": float(native.mean()), "native_min": int(native.min()), "native_max": int(native.max())})
        Image.fromarray(tile, "L").save(TILES / name, format="PNG", optimize=False, compress_level=0)
        manifest.append({"file": name, "slab": item["key"]["slab"], "field": "3 x 3 mm"})
        key.append({"tile": name, **item["key"]})
    (TILES / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    (KEY / "key.json").write_text(json.dumps(key, indent=1) + "\n")
    (WORK / "tiles_private.json").write_text(json.dumps(private, indent=1) + "\n")
    for folder in (TILES, KEY):
        for path in folder.iterdir():
            os.utime(path, (MTIME, MTIME))
        os.utime(folder, (MTIME, MTIME))
    print(f"{len(items)} tiles written to {TILES}; key in {KEY / 'key.json'}")
    for p in problems:
        print("PROBLEM:", p)


if __name__ == "__main__":
    main()
