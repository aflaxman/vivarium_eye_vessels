"""Rules of a display tried on one raw signal, held against the exports of real prints.

    python display_lab.py RAW.npz [form a s white noise_mean noise_sd corr smooth c]...

Without rules it runs the list in RULES. Prints, for the real prints and every rule, the greys as
exported (dark middle, ground) and a choice of the properties of what_differs.py at equal greys.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import at_the_greys, grey  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402
from what_differs import properties  # noqa: E402

KEEP = ["greys 0.00-0.04", "greys 0.04-0.20", "greys 0.20-0.45", "crest cv", "crest dim <0.35", "crest high >0.75",
        "finest grain in dark", "line1.4 skew", "line0.9 skew", "same way 1.4~2.2", "way kept along 60", "holes >50um /mm2",
        "holes um cv", "second pixel same", "line2.2 cv", "bright pieces /mm2"]


def noise(shape: tuple[int, int], corr: tuple[float, float], seed: int) -> np.ndarray:
    field = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), corr, mode="wrap")
    return field / field.std()


def shown(raw: np.ndarray, rule: dict, seed: int = 5) -> np.ndarray:
    f = ndimage.gaussian_filter(raw, rule["smooth"], mode="nearest") if rule["smooth"] > 0 else raw
    n = np.maximum(rule["mean"] + rule["sd"] * noise(raw.shape, rule["corr"], seed), 0.0)
    a, s = rule["a"], rule["s"] / 10.0
    if rule["form"] == "before":  # the noise is in the signal that the background is taken from
        x = np.maximum(f, n)
        y = np.maximum(x - a * ndimage.gaussian_filter(x, s, mode="nearest"), 0.0) + rule["c"]
    elif rule["form"] == "after":  # the noise lies on the picture without its background
        y = np.maximum(f - a * ndimage.gaussian_filter(f, s, mode="nearest"), 0.0)
        y = np.hypot(y, n) + rule["c"]
    elif rule["form"] == "sum":
        y = f - a * ndimage.gaussian_filter(f, s, mode="nearest")
        y = np.maximum(y, -rule["floor"]) + rule["mean"] + rule["sd"] * noise(raw.shape, rule["corr"], seed) + rule["c"]
    elif rule["form"] == "divide":
        x = np.maximum(f, n)
        y = x / (ndimage.gaussian_filter(x, s, mode="nearest") + a) - rule["c"]
    else:
        raise SystemExit(rule["form"])
    return np.clip(np.rint(255.0 * y / rule["white"]), 0, 255).astype(np.uint8)


def greys_of(raw: np.ndarray, reference: np.ndarray, zone=None) -> dict[str, float]:
    at = at_the_greys(raw, reference).astype(float)
    if zone is None:
        dark = ndimage.gaussian_filter(at / 255.0, 5.0) < 0.085
        label, many = ndimage.label(dark)
        area = np.bincount(label.ravel())
        area[0] = 0
        zone = label == area.argmax()
    inner = ndimage.binary_erosion(zone, iterations=5)
    broad = ndimage.gaussian_filter(at, 2.0)
    ground = ~ndimage.binary_dilation(zone, iterations=14) & (broad < np.quantile(broad, 0.9))
    z, g = raw[inner].astype(float), raw[ground].astype(float)
    return {"zone": z.mean(), "z sd": z.std(), "z=0": (z < 1).mean(), "z p90": np.quantile(z, 0.9), "ground": g.mean(),
            "g=0": (g < 1).mean(), "g<20": (g < 20).mean(), "g<60": (g < 60).mean(), "g>200": (g > 200).mean(),
            "all sd": raw.std(), "=255": (raw == 255).mean()}


BASE = {"form": "before", "a": 0.68, "s": 19.5, "white": 0.48, "mean": 0.05, "sd": 0.036, "corr": (0.5, 0.7), "smooth": 0.62, "c": 0.0, "floor": 0.0}
RULES = [
    ("before (band_p)", {}),
    ("before a .60", {"a": 0.60}),
    ("before c .02", {"c": 0.02}),
    ("after", {"form": "after", "mean": 0.02, "sd": 0.022}),
    ("after white .40", {"form": "after", "mean": 0.02, "sd": 0.022, "white": 0.40}),
    ("after soft", {"form": "after", "mean": 0.02, "sd": 0.022, "corr": (0.8, 0.9), "white": 0.42}),
    ("sum floor 0", {"form": "sum", "mean": 0.018, "sd": 0.024, "white": 0.44}),
    ("sum floor .03", {"form": "sum", "mean": 0.018, "sd": 0.024, "white": 0.44, "floor": 0.03}),
    ("divide", {"form": "divide", "a": 0.12, "c": 0.35, "white": 1.6, "mean": 0.05, "sd": 0.03}),
]


def main() -> None:
    reference = grey(str(REAL / "terheyden.png"))
    raw = {n: grey(str(p)) for n, (p, b) in PICTURES.items()}
    real = {n: greys_of(raw[n], reference) for n in raw}
    names = list(next(iter(real.values())))
    print(f"{'':22s}" + "".join(f"{n:>8s}" for n in names))
    for n in real:
        print(f"{n:22s}" + "".join(f"{real[n][k]:8.2f}" for k in names))
    signal = np.load(sys.argv[1])["superficial"].astype(float)
    broad = ndimage.gaussian_filter(signal, 5.0)
    label, _ = ndimage.label(broad < 0.35 * np.median(broad))
    area = np.bincount(label.ravel())
    area[0] = 0
    zone = ndimage.binary_dilation(label == area.argmax(), iterations=2)
    table = np.array([[properties(str(p), reference, b)[k] for k in KEEP] for n, (p, b) in PICTURES.items()])
    mean, sd = table.mean(axis=0), table.std(axis=0, ddof=1)
    out = HERE / "mine" / "lab"
    out.mkdir(exist_ok=True)
    lines = []
    for name, change in RULES:
        picture = shown(signal, {**BASE, **change})
        path = out / (name.replace(" ", "_").replace(".", "") + ".png")
        Image.fromarray(picture).save(path)
        g = greys_of(picture, reference, zone)
        print(f"{name:22s}" + "".join(f"{g[k]:8.2f}" for k in names))
        one = properties(str(path), reference, None)
        lines.append((name, [(one[k] - m) / s for k, m, s in zip(KEEP, mean, sd)]))
    print(f"\n{'':22s}" + "".join(f"{k[:11]:>12s}" for k in KEEP))
    print(f"{'real':22s}" + "".join(f"{v:12.3f}" for v in mean))
    for name, away in lines:
        print(f"{name:22s}" + "".join(f"{v:+12.1f}" for v in away))


if __name__ == "__main__":
    main()
