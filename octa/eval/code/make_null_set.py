"""The NULL SET of the harness: random bright curves on noise, with the four label policies. No anatomy.

    python -I make_null_set.py [--out FOLDER] [--n 300] [--check] [--calibrate]

Writes a set in the layout of simset.py (default eval/simsets/null_curves): N images of 304 x 304 px
at 9.87 um per pixel, 8-bit grey, with labels/all, labels/large, labels/thick and labels/thin, and a
meta.json that says "role": "null". It is evaluated like any simulated set,

    python -I evaluate_simulated.py --set ../simsets/null_curves --tag nullcurves --nets unet

and its rows are named NULL SET in the tables. What it is for: a network trained on these images has
seen bright curves of the right widths and labels of the right density, and nothing of a retina: no
tree, no branching, no avascular zone, no capillary mesh, no relation between calibre and place. What
it scores on a real test set is what that test gives for nothing; only what a simulator scores above
it can be credited to the simulator. It is a floor, not a competitor: nothing in this file was
adjusted after the set had been scored.

An image. Curves are random walks: a start anywhere in the image grown by MARGIN on every side, a
direction, 40 to 160 steps of 2 px, and at every step a turn drawn from a normal distribution whose
SD (0.03 to 0.25 rad) is drawn once per curve. A curve belongs to one of four classes (CLASSES),
each with a number of curves per image (Poisson), a range of widths and the labels it enters:

    class    width, px     enters the labels
    fine     1.2 to 1.9    all
    traced   1.6 to 2.3    all, thin
    thick    2.2 to 3.2    all, thin, thick
    large    2.8 to 4.5    all, thin, thick, large

Every curve gets a brightness between 0.6 and 1. The curves are drawn four times finer than the
image, the brightest on top, and averaged down; the result is blurred (Gaussian, SD 0.5 to 0.9 px),
scaled (0.45 to 0.70), put on a ground (0.10 to 0.22) and given noise whose SD (0.05 to 0.10) grows
with the signal: grey = ground + scale * signal + noise * (0.5 + signal), clipped to 0..1. The five
numbers in brackets are drawn once per image.

Labels, each from the curves and never from the picture:
    all     every curve at its drawn width; a pixel is vessel when at least half of it is covered
    large   the centre lines of the class "large" drawn 2.3 px wide (the stroke width that section 5
            of the protocol gives for the large-vessel policy), at half cover
    thick   the classes "thick" and "large" at their drawn width, at half cover
    thin    the centre lines of the classes "traced", "thick" and "large": drawn one fine pixel wide
            at four times the resolution, a pixel is on the line when the line passes through it,
            thinned to one pixel

How the four numbers of curves were set (MEAN_CURVES): so that the four labels mark about the share
of pixels that the real TRAINING labels of the test sets mark (TARGETS; measured with the harness's
loaders on the training parts only, no validation or test image). `--calibrate` does it again: it
measures what one curve of each class adds to each label, solves for the four numbers and corrects
them once on whole pictures. Widths, lengths, turns, brightness and noise were written down once and
not fitted to anything. For ROSE-1 deep (labels/thin grown by one pixel) no number can be right: the
real label covers a ring around the avascular zone and nothing else, and this set has no such zone.

Reproducible: image i depends only on SEED and i (numpy generator seeded with [SEED, i]) and on
Pillow's line drawing; meta.json records the versions. `--check` makes the first images again in
memory and compares them with the files.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import PIL
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

NAME = "null_curves"
TAG = "nullcurves"  # the tag under which the harness's own rows of this set were made
SEED = 20261203
N_IMAGES = 300
SIZE = 304
PIXEL_UM = 9.87
SCALE = 4  # curves are drawn SCALE times finer than the image
MARGIN = 30  # px around the image in which curves may start as well
STEP = 2.0  # px per step of a curve
STEPS = (40, 160)
TURN_SD = (0.03, 0.25)  # rad per step
BRIGHTNESS = (0.6, 1.0)
STROKE_LARGE = 2.3  # px, width of the strokes of labels/large
BLUR_SD = (0.5, 0.9)
SCALE_GREY = (0.45, 0.70)
GROUND = (0.10, 0.22)
NOISE_SD = (0.05, 0.10)

CLASSES = {  # name: (width range in px, labels it enters)
    "fine": ((1.2, 1.9), ("all",)),
    "traced": ((1.6, 2.3), ("all", "thin")),
    "thick": ((2.2, 3.2), ("all", "thin", "thick")),
    "large": ((2.8, 4.5), ("all", "thin", "thick", "large")),
}
LABELS = ("all", "large", "thick", "thin")
# share of pixels marked by the real TRAINING labels (revise/measure_training_labels.py, 3 December 2026):
# Giarratano files 1-21; OCTA-500 eyes 10301-10440; ROSE-1 superficial thick_gt and thin_gt, train folder 01-25
TARGETS = {"all": 0.434, "large": 0.066, "thick": 0.156, "thin": 0.082}
# mean number of curves per image and class: the output of `--calibrate` on 3 December 2026, which gave on
# 150 other pictures the label fractions all 0.435, large 0.066, thick 0.158, thin 0.081
MEAN_CURVES = {"fine": 165.8, "traced": 40.6, "thick": 19.7, "large": 26.7}


def one_curve(rng: np.random.Generator) -> np.ndarray:
    """A random walk as an array of points (x, y) in pixels."""
    start = rng.uniform(-MARGIN, SIZE + MARGIN, 2)
    turn = rng.uniform(*TURN_SD)
    n = int(rng.integers(STEPS[0], STEPS[1] + 1))
    angle = rng.uniform(0.0, 2.0 * np.pi) + np.concatenate([[0.0], np.cumsum(rng.normal(0.0, turn, n - 1))])
    steps = STEP * np.stack([np.cos(angle), np.sin(angle)], axis=1)
    return np.concatenate([start[None], start[None] + np.cumsum(steps, axis=0)])


def draw_curves(rng: np.random.Generator, mean_curves: dict[str, float]) -> list[dict]:
    """The curves of one image: class, points, width and brightness of each."""
    out = []
    for name, (width, _) in CLASSES.items():
        for _ in range(int(rng.poisson(mean_curves[name]))):
            out.append({"class": name, "points": one_curve(rng), "width": float(rng.uniform(*width)), "brightness": float(rng.uniform(*BRIGHTNESS))})
    return out


def _fine_canvas(curves: list[dict], width_of, value_of) -> np.ndarray:
    """The curves drawn SCALE times finer than the image; later curves cover earlier ones."""
    canvas = Image.new("L", (SIZE * SCALE, SIZE * SCALE), 0)
    pen = ImageDraw.Draw(canvas)
    for c in curves:
        xy = [(float(x) * SCALE, float(y) * SCALE) for x, y in c["points"]]
        pen.line(xy, fill=int(value_of(c)), width=max(1, int(round(width_of(c) * SCALE))), joint="curve")
    return np.asarray(canvas)


def _cover(fine: np.ndarray) -> np.ndarray:
    """Mean of each SCALE x SCALE block: the share of a pixel that is covered (for a canvas of 0 and 1)."""
    return fine.reshape(SIZE, SCALE, SIZE, SCALE).mean(axis=(1, 3))


def labels_of(curves: list[dict]) -> dict[str, np.ndarray]:
    """The four label masks of one image, from its curves."""
    def of(label: str) -> list[dict]:
        return [c for c in curves if label in CLASSES[c["class"]][1]]

    out = {
        "all": _cover(_fine_canvas(of("all"), lambda c: c["width"], lambda c: 1)) >= 0.5,
        "large": _cover(_fine_canvas(of("large"), lambda c: STROKE_LARGE, lambda c: 1)) >= 0.5,
        "thick": _cover(_fine_canvas(of("thick"), lambda c: c["width"], lambda c: 1)) >= 0.5,
    }
    line = _cover(_fine_canvas(of("thin"), lambda c: 1.0 / SCALE, lambda c: 1)) > 0
    out["thin"] = skeletonize(line) if line.any() else line
    return out


def picture_of(curves: list[dict], rng: np.random.Generator) -> np.ndarray:
    """The grey picture of one image (uint8), from its curves and the generator that follows them."""
    ordered = sorted(curves, key=lambda c: c["brightness"])  # the brightest on top
    signal = _cover(_fine_canvas(ordered, lambda c: c["width"], lambda c: round(255 * c["brightness"]))) / 255.0
    signal = ndi.gaussian_filter(signal, float(rng.uniform(*BLUR_SD)), mode="reflect")
    scale, ground, noise = (float(rng.uniform(*r)) for r in (SCALE_GREY, GROUND, NOISE_SD))
    grey = ground + scale * signal + rng.normal(0.0, noise, signal.shape) * (0.5 + signal)
    return (np.clip(grey, 0.0, 1.0) * 255.0).round().astype(np.uint8)


def image(i: int, seed: int = SEED, mean_curves: dict[str, float] | None = None) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Picture and labels of image number i; depends on nothing but (seed, i) and the constants above."""
    rng = np.random.default_rng([seed, i])
    curves = draw_curves(rng, mean_curves or MEAN_CURVES)
    return picture_of(curves, rng), labels_of(curves)


def identifier(i: int) -> str:
    return f"null{i:04d}"


def meta(n: int, seed: int, fractions: dict[str, float]) -> dict:
    return {
        "layout": "octa-simset-1",
        "name": NAME,
        "role": "null",
        "pixel_size_um": PIXEL_UM,
        "device": "generic",
        "slab": "svc",
        "labels": {
            "all": "every random curve at its drawn width, pixel is vessel at half cover",
            "large": f"centre lines of the curves of class 'large' drawn {STROKE_LARGE} px wide, at half cover",
            "thick": "the curves of the classes 'thick' and 'large' at their drawn width, at half cover",
            "thin": "centre lines, one pixel wide, of the curves of the classes 'traced', 'thick' and 'large'",
        },
        "what": "NULL SET: random bright curves on noise, no anatomy. The floor of the harness, not a simulator.",
        "source": "code/make_null_set.py",
        "n_images": n,
        "seed": seed,
        "mean_curves_per_image": MEAN_CURVES,
        "classes": {k: {"width_px": list(w), "labels": list(l)} for k, (w, l) in CLASSES.items()},
        "label_fractions": fractions,
        "label_fractions_of_real_training_parts": TARGETS,
        "versions": {"pillow": PIL.__version__, "numpy": np.__version__},
    }


def make(out: Path | None = None, n: int = N_IMAGES, seed: int = SEED) -> Path:
    """Write the set; returns its folder. Existing files of the same names are written again."""
    out = Path(out) if out is not None else paths.SIMSETS / NAME
    if not all(MEAN_CURVES.values()):
        raise RuntimeError("MEAN_CURVES is not set; run --calibrate and write its numbers into this file")
    for sub in ("images", *(f"labels/{label}" for label in LABELS)):
        (out / sub).mkdir(parents=True, exist_ok=True)
    sums = dict.fromkeys(LABELS, 0.0)
    for i in range(n):
        grey, labels = image(i, seed)
        Image.fromarray(grey).save(out / "images" / f"{identifier(i)}.png")
        for label in LABELS:
            Image.fromarray(labels[label].astype(np.uint8) * 255).save(out / "labels" / label / f"{identifier(i)}.png")
            sums[label] += float(labels[label].mean())
    (out / "meta.json").write_text(json.dumps(meta(n, seed, {k: round(v / n, 4) for k, v in sums.items()}), indent=1))
    return out


def check(out: Path | None = None, first: int = 5) -> bool:
    """Are the first images of the set on disk what this file makes now?"""
    out = Path(out) if out is not None else paths.SIMSETS / NAME
    seed = json.loads((out / "meta.json").read_text())["seed"]
    same = True
    for i in range(first):
        grey, labels = image(i, seed)
        same &= np.array_equal(grey, np.asarray(Image.open(out / "images" / f"{identifier(i)}.png")))
        for label in LABELS:
            same &= np.array_equal(labels[label], np.asarray(Image.open(out / "labels" / label / f"{identifier(i)}.png")) > 127)
    return bool(same)


def _fractions(mean_curves: dict[str, float], n: int, seed: int) -> dict[str, float]:
    sums = dict.fromkeys(LABELS, 0.0)
    for i in range(n):
        labels = labels_of(draw_curves(np.random.default_rng([seed, i]), mean_curves))
        for label in LABELS:
            sums[label] += float(labels[label].mean()) / n
    return sums


def calibrate(n_probe: int = 40, n_whole: int = 150, seed: int = 99) -> dict[str, float]:
    """The numbers of curves per class at which the labels mark the shares of TARGETS (see the top of the file).

    For curves that fall independently the share f of marked pixels follows -log(1 - f) = sum over the
    classes of (curves per image) x (what one curve adds). What one curve of a class adds to each label
    is measured on pictures that hold 40 curves of that class alone; the four numbers then follow from
    four equations, and are corrected three times against whole pictures (150 each, other pictures than
    those of the set), because overlaps and the half-cover rule are not exactly additive.
    """
    def depth(f: float) -> float:
        return float(-np.log(1.0 - f))

    probe = 40.0
    adds = {}
    for k, name in enumerate(CLASSES):
        only = {c: (probe if c == name else 0.0) for c in CLASSES}
        got = _fractions(only, n_probe, seed + k)
        adds[name] = {label: depth(got[label]) / probe for label in CLASSES[name][1]}
    m = {}
    m["large"] = depth(TARGETS["large"]) / adds["large"]["large"]
    m["thick"] = (depth(TARGETS["thick"]) - m["large"] * adds["large"]["thick"]) / adds["thick"]["thick"]
    m["traced"] = (depth(TARGETS["thin"]) - m["large"] * adds["large"]["thin"] - m["thick"] * adds["thick"]["thin"]) / adds["traced"]["thin"]
    m["fine"] = (depth(TARGETS["all"]) - sum(m[c] * adds[c]["all"] for c in ("large", "thick", "traced"))) / adds["fine"]["all"]
    for r in range(3):
        got = _fractions(m, n_whole, seed + 10 + r)
        short = {label: depth(TARGETS[label]) - depth(got[label]) for label in LABELS}
        # in the order of the classes: what a class is given also enters the labels of the classes below it
        d_large = short["large"] / adds["large"]["large"]
        d_thick = (short["thick"] - d_large * adds["large"]["thick"]) / adds["thick"]["thick"]
        d_traced = (short["thin"] - d_large * adds["large"]["thin"] - d_thick * adds["thick"]["thin"]) / adds["traced"]["thin"]
        d_fine = (short["all"] - d_large * adds["large"]["all"] - d_thick * adds["thick"]["all"] - d_traced * adds["traced"]["all"]) / adds["fine"]["all"]
        for name, d in (("large", d_large), ("thick", d_thick), ("traced", d_traced), ("fine", d_fine)):
            m[name] += d
    return {c: round(float(m[c]), 1) for c in CLASSES}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--n", type=int, default=N_IMAGES)
    ap.add_argument("--check", action="store_true", help="compare the first images on disk with what this file makes; write nothing")
    ap.add_argument("--calibrate", action="store_true", help="find MEAN_CURVES again and print them; write nothing")
    args = ap.parse_args()
    if args.calibrate:
        m = calibrate()
        print("MEAN_CURVES =", m)
        print("label fractions with them (150 other pictures):", {k: round(v, 4) for k, v in _fractions(m, 150, 12345).items()}, "targets:", TARGETS)
        return 0
    if args.check:
        ok = check(args.out)
        print("the set on disk is what this file makes" if ok else "the set on disk DIFFERS from what this file makes")
        return 0 if ok else 1
    out = make(args.out, args.n)
    print("wrote", out, json.loads((out / "meta.json").read_text())["label_fractions"], "targets", TARGETS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
