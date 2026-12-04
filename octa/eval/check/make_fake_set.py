"""Audit, task 6: a tiny fake simulated set, written from the DESCRIPTION of the layout only
(the builder's summary and section 6 of protocol.md), and faulty variants of it.

    python -I make_fake_set.py OUT_DIR

OUT_DIR/fake_ok          12 images of 128 x 128 px, 8-bit grey, the four label folders, meta.json
OUT_DIR/variants/<name>  copies of it with one thing changed each (see VARIANTS)

The images are not meant to look like OCTA: bright random curves on a noisy ground.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

N, SIZE = 12, 128


def curve(rng: np.random.Generator, size: int) -> list[tuple[float, float]]:
    x, y = rng.uniform(0, size, 2)
    ang = rng.uniform(0, 2 * np.pi)
    pts = [(x, y)]
    for _ in range(int(rng.integers(30, 120))):
        ang += rng.normal(0, 0.2)
        x, y = x + 2 * np.cos(ang), y + 2 * np.sin(ang)
        pts.append((x, y))
    return pts


def draw(curves: list, widths: list[float], size: int, scale: int = 4) -> np.ndarray:
    """Share of each pixel covered by the curves drawn with the given widths (in pixels)."""
    im = Image.new("L", (size * scale, size * scale), 0)
    d = ImageDraw.Draw(im)
    for pts, w in zip(curves, widths):
        d.line([(x * scale, y * scale) for x, y in pts], fill=255, width=max(1, int(round(w * scale))), joint="curve")
    return (np.asarray(im) > 0).reshape(size, scale, size, scale).mean(axis=(1, 3))


def one_pixel_lines(curves: list, size: int) -> np.ndarray:
    im = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(im)
    for pts in curves:
        d.line([(x - 0.5, y - 0.5) for x, y in pts], fill=255, width=1)
    from skimage.morphology import skeletonize

    return skeletonize(np.asarray(im) > 0)


def save(mask: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(mask.astype(np.uint8) * 255).save(path)


def make_ok(out: Path, n: int = N, size: int = SIZE, seed: int = 5) -> None:
    rng = np.random.default_rng(seed)
    for i in range(n):
        wide = [curve(rng, size) for _ in range(3)]
        fine = [curve(rng, size) for _ in range(14)]
        w_wide = [float(rng.uniform(3.0, 5.0)) for _ in wide]
        w_fine = [float(rng.uniform(1.2, 2.0)) for _ in fine]
        cover_all = draw(wide + fine, w_wide + w_fine, size)
        cover_wide = draw(wide, w_wide, size)
        signal = ndi.gaussian_filter(np.maximum(cover_wide, 0.7 * cover_all), 0.7)
        img = 0.15 + 0.6 * signal + rng.normal(0, 0.07, (size, size)) * (0.5 + signal)
        (out / "images").mkdir(parents=True, exist_ok=True)
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out / "images" / f"eye{i:03d}.png")
        save(cover_all >= 0.5, out / "labels" / "all" / f"eye{i:03d}.png")  # every visible vessel, as pixels
        save(draw(wide, [2.3] * len(wide), size) >= 0.5, out / "labels" / "large" / f"eye{i:03d}.png")  # centre lines drawn 2.3 px wide
        save(cover_wide >= 0.5, out / "labels" / "thick" / f"eye{i:03d}.png")  # the wider vessels as pixels
        save(one_pixel_lines(wide + fine, size), out / "labels" / "thin" / f"eye{i:03d}.png")  # centre lines of every labelled vessel
    meta = {
        "layout": "octa-simset-1",
        "name": "auditfake",
        "pixel_size_um": 9.87,
        "device": "optovue_rtvue_xr",
        "slab": "svc",
        "labels": {
            "all": "every drawn curve, pixel is vessel at half cover",
            "large": "centre lines of the three wide curves drawn 2.3 px wide",
            "thick": "the three wide curves at their drawn width",
            "thin": "centre lines of every curve, one pixel wide",
        },
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=1))


def variant(base: Path, out: Path, name: str) -> Path:
    dst = out / name
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(base, dst)
    return dst


def edit_meta(folder: Path, **changes) -> None:
    meta = json.loads((folder / "meta.json").read_text())
    for k, v in changes.items():
        if v is None:
            meta.pop(k, None)
        else:
            meta[k] = v
    (folder / "meta.json").write_text(json.dumps(meta, indent=1))


VARIANTS = {}


def register(fn):
    VARIANTS[fn.__name__] = fn
    return fn


@register
def deep_slab_other_device(d: Path) -> str:
    edit_meta(d, slab="dvc", device="zeiss_plex_elite")
    return "valid; slab dvc and device zeiss_plex_elite: warnings expected for tests of another slab or device"


@register
def only_all_label(d: Path) -> str:
    for sub in ("large", "thick", "thin"):
        shutil.rmtree(d / "labels" / sub)
    edit_meta(d, labels={"all": "every drawn curve"})
    return "valid; only labels/all: three tests skipped with a message expected"


@register
def pixel_size_5um(d: Path) -> str:
    edit_meta(d, pixel_size_um=4.935)
    return "valid; 4.935 um per pixel: resampling to 9.87 um announced expected (images become 64 px: smaller than the window)"


@register
def pixel_size_within_5_percent(d: Path) -> str:
    edit_meta(d, pixel_size_um=10.2)
    return "valid; 10.2 um per pixel is within 5 %: used as it is expected"


@register
def missing_meta_key(d: Path) -> str:
    edit_meta(d, device=None)
    return "faulty: meta.json lacks 'device': refusal expected"


@register
def unknown_device(d: Path) -> str:
    edit_meta(d, device="nidek")
    return "faulty: device not in the list: refusal expected"


@register
def label_missing_for_one_image(d: Path) -> str:
    (d / "labels" / "thin" / "eye007.png").unlink()
    return "faulty: labels/thin lacks eye007: refusal expected"


@register
def label_wrong_size_first(d: Path) -> str:
    p = d / "labels" / "all" / "eye000.png"
    Image.open(p).resize((64, 64)).save(p)
    return "faulty: label of the FIRST image has another size: refusal expected"


@register
def label_wrong_size_later(d: Path) -> str:
    p = d / "labels" / "all" / "eye005.png"
    Image.open(p).resize((64, 64)).save(p)
    return "faulty: label of a LATER image has another size: refusal expected"


@register
def images_too_small(d: Path) -> str:
    for p in list((d / "images").glob("*.png")) + list((d / "labels").glob("*/*.png")):
        Image.open(p).crop((0, 0, 80, 80)).save(p)
    return "faulty: images of 80 x 80 px, below the stated minimum of 96 px: refusal expected"


@register
def labels_zero_one(d: Path) -> str:
    for p in (d / "labels").glob("*/*.png"):
        Image.fromarray((np.asarray(Image.open(p)) > 127).astype(np.uint8)).save(p)
    return "faulty: 8-bit labels with values 0 and 1 (no pixel above 127, so every label is empty): a refusal or a warning expected"


@register
def labels_one_bit(d: Path) -> str:
    for p in (d / "labels").glob("*/*.png"):
        Image.fromarray(np.asarray(Image.open(p)) > 127).save(p)  # mode "1"
    return "valid by intent: one-bit PNG labels (what PIL writes for a bool array): must be read as vessel where set"


@register
def images_16_bit(d: Path) -> str:
    for p in (d / "images").glob("*.png"):
        a = np.asarray(Image.open(p)).astype(np.uint16) * 257
        Image.fromarray(a).save(p)
    return "valid: 16-bit grey images: must be read at full range"


@register
def images_rgb(d: Path) -> str:
    for p in (d / "images").glob("*.png"):
        Image.open(p).convert("RGB").save(p)
    return "not in the description (it says grey): RGB images: accepted or refused, but not silently wrong"


@register
def one_image_only(d: Path) -> str:
    for p in sorted((d / "images").glob("*.png"))[1:]:
        p.unlink()
        for sub in ("all", "large", "thick", "thin"):
            (d / "labels" / sub / p.name).unlink()
    return "edge: one image only: 90 % / 10 % cannot be made: a clear message expected"


@register
def extra_label_file(d: Path) -> str:
    shutil.copy(d / "labels" / "all" / "eye000.png", d / "labels" / "all" / "stray.png")
    return "faulty by the description (stems must be the same): a label without an image: refusal or warning expected"


if __name__ == "__main__":
    out = Path(sys.argv[1])
    base = out / "fake_ok"
    if base.exists():
        shutil.rmtree(base)
    make_ok(base)
    notes = {}
    for name, fn in VARIANTS.items():
        notes[name] = fn(variant(base, out / "variants", name))
    (out / "variants.json").write_text(json.dumps(notes, indent=1))
    fr = {sub: float(np.mean([(np.asarray(Image.open(p)) > 127).mean() for p in sorted((base / "labels" / sub).glob("*.png"))])) for sub in ("all", "large", "thick", "thin")}
    print("wrote", base, "label fractions", {k: round(v, 3) for k, v in fr.items()}, "and", len(notes), "variants")
