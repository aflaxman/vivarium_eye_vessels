"""Checks 5 and 6 in numbers: how the simulated pictures differ from real ones, and how much they vary.

    EVAL_PY -I -B 09_look.py

The same measures on every simulated picture and on the real pictures of the TRAINING parts (through the
harness's loaders; numbers only, nothing of a real picture is written): Giarratano 21 regions, ROSE-1
superficial 25, ROSE-1 deep 25, OCTA-500 140.

Per picture (grey 0..255 as stored):
  grey            mean, standard deviation, 5th / 50th / 99th percentile, share of pixels at 0, number of
                  grey levels
  grain           correlation between neighbouring pixels (along rows) of the picture minus its Gaussian
                  blur of 1.5 px: speckle and noise are grainy (low), resampled smooth pictures high
  bright dots     share of pixels that exceed all eight neighbours by more than a third of the range
                  between the 5th and 99th percentile (single hot pixels)
  density         share of pixels above Otsu's threshold of the picture
  zone            the dark region at the middle: the picture is blurred with 3 px, pixels under half the
                  median of the blurred picture are dark, the largest dark region that touches the disc
                  of 50 px about the middle is the zone; radius of the circle of the same area (um),
                  distance of its centroid from the middle (um), mean grey inside it over the 99th
                  percentile of the picture. (Not for the 91 px regions of Giarratano.)
  lines           rows whose mean differs from the running median of 9 rows by more than 5 robust
                  standard deviations of that difference and more than 2 grey levels; the same for
                  columns: scan lines that stand out
  with labels     median grey on the thin lines off the thick label, between the vessels (more than
                  2 px from any label) and inside the thick label (eroded by one pixel), the first two
                  over the third: how bright capillaries and background are beside wide vessels
                  (ROSE-1 superficial and every superficial set); for deep pictures the median grey on
                  the deep lines over the 99th percentile.

Variety (check 6): for a simulated set the spread of a measure between its 128 pictures is split into
the spread between the 32 eyes (of the eye's mean) and the spread within an eye (between its four
acquisitions); for a real set there is one picture per eye.
Writes out/look.json.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from skimage.filters import threshold_otsu  # noqa: E402

import checklib as cl  # noqa: E402

sys.path.insert(0, str(cl.EVAL_CODE))
import datasets  # noqa: E402


def zone(picture: np.ndarray) -> dict:
    n = picture.shape[0]
    if n < 200:
        return {}
    blurred = ndi.gaussian_filter(picture, 3.0)
    dark = blurred < 0.5 * np.median(blurred)
    labelled, count = ndi.label(dark)
    if count == 0:
        return dict(zone_radius_um=0.0)
    yy, xx = np.indices(picture.shape)
    middle = (n - 1) / 2
    disc = np.hypot(yy - middle, xx - middle) <= 50
    touching = np.unique(labelled[disc & dark])
    if touching.size == 0:
        return dict(zone_radius_um=0.0)
    sizes = ndi.sum(dark, labelled, touching)
    best = int(touching[int(np.argmax(sizes))])
    region = labelled == best
    cy, cx = ndi.center_of_mass(region)
    top = max(float(np.percentile(picture, 99)), 1.0)
    return dict(zone_radius_um=float(np.sqrt(region.sum() / np.pi) * cl.UM), zone_offset_um=float(np.hypot(cy - middle, cx - middle) * cl.UM),
                zone_grey_over_p99=float(picture[ndi.binary_erosion(region, iterations=3)].mean() / top) if ndi.binary_erosion(region, iterations=3).any() else float("nan"),
                zone_touches_edge=float(region[0].any() or region[-1].any() or region[:, 0].any() or region[:, -1].any()))


def standing_out(profile: np.ndarray) -> int:
    residual = profile - ndi.median_filter(profile, 9, mode="nearest")
    sigma = 1.4826 * np.median(np.abs(residual - np.median(residual)))
    return int(((np.abs(residual) > 5 * max(sigma, 1e-6)) & (np.abs(residual) > 2.0)).sum())


def picture_numbers(picture: np.ndarray, valid: np.ndarray | None = None) -> dict:
    values = picture[valid] if valid is not None else picture.ravel()
    p5, p50, p99 = np.percentile(values, [5, 50, 99])
    high = picture - ndi.gaussian_filter(picture, 1.5)
    a, b = high[:, :-1].ravel(), high[:, 1:].ravel()
    grain = float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")
    neighbours = ndi.maximum_filter(picture, footprint=np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], bool), mode="nearest")
    dots = float(((picture - neighbours) > (p99 - p5) / 3.0).mean()) if p99 > p5 else 0.0
    out = dict(mean=float(values.mean()), sd=float(values.std()), p5=float(p5), p50=float(p50), p99=float(p99), zeros=float((values == 0).mean()),
               levels=float(len(np.unique(values))), grain=grain, bright_dots=dots,
               density_otsu=float((values > threshold_otsu(values)).mean()) if values.std() > 0 else 0.0,
               rows_standing_out=float(standing_out(picture.mean(axis=1))), columns_standing_out=float(standing_out(picture.mean(axis=0))))
    out.update(zone(picture))
    return out


def with_superficial_labels(picture: np.ndarray, thick: np.ndarray, thin_lines: np.ndarray, valid: np.ndarray | None = None) -> dict:
    valid = np.ones(picture.shape, bool) if valid is None else valid
    inside = ndi.binary_erosion(thick) & valid
    capillary = thin_lines & ~ndi.binary_dilation(thick, iterations=2) & valid
    between = ~ndi.binary_dilation(thick | thin_lines, iterations=2) & valid
    if inside.sum() < 30 or capillary.sum() < 30:
        return {}
    wide = float(np.median(picture[inside]))
    if wide <= 0:
        return {}
    return dict(wide_vessel_grey=wide, capillary_over_wide=float(np.median(picture[capillary]) / wide), between_over_wide=float(np.median(picture[between]) / wide))


def spread(rows: list[dict], keys: list[str], eyes: list[int] | None = None) -> dict:
    out = {"n": len(rows)}
    for k in keys:
        v = np.array([r.get(k, np.nan) for r in rows], float)
        good = np.isfinite(v)
        if not good.any():
            continue
        entry = dict(mean=float(v[good].mean()), sd=float(v[good].std()), min=float(v[good].min()), max=float(v[good].max()))
        if eyes is not None:
            e = np.array(eyes)
            means = np.array([v[(e == s) & good].mean() for s in sorted(set(eyes)) if ((e == s) & good).any()])
            within = np.array([v[(e == s) & good].std() for s in sorted(set(eyes)) if ((e == s) & good).sum() > 1])
            entry.update(sd_between_eyes=float(means.std()), sd_within_eye=float(np.sqrt(np.mean(within**2))) if within.size else float("nan"))
        out[k] = entry
    return out


KEYS = ["mean", "sd", "p5", "p50", "p99", "zeros", "levels", "grain", "bright_dots", "density_otsu", "rows_standing_out", "columns_standing_out", "zone_radius_um",
        "zone_offset_um", "zone_grey_over_p99", "zone_touches_edge", "wide_vessel_grey", "capillary_over_wide", "between_over_wide", "deep_line_over_p99", "all_label_fraction"]


def real() -> dict:
    out = {}
    out["REAL giarratano (train, 21 regions)"] = spread([dict(picture_numbers(s.image * 255.0), all_label_fraction=float(s.target.mean())) for s in datasets.load("giarratano", "train")], KEYS)
    out["REAL octa500 (train, 140; ILM-OPL)"] = spread([picture_numbers(s.image * 255.0) for s in datasets.load("octa500_3m", "train")], KEYS)
    folder = datasets.paths.ROSE1 / "SVC" / "train"
    rows = []
    for s in datasets.load("rose1_svc", "train"):
        picture = s.image * 255.0
        thick = datasets._mask(folder / "thick_gt" / f"{s.sid.split('_')[-1]}.tif")
        row = picture_numbers(picture, s.valid)
        row.update(with_superficial_labels(picture, thick, s.centre, s.valid))
        rows.append(row)
    out["REAL rose1_svc (train, 25)"] = spread(rows, KEYS)
    rows = []
    for s in datasets.load("rose1_dvc", "train"):
        picture = s.image * 255.0
        row = picture_numbers(picture, s.valid)
        row["deep_line_over_p99"] = float(np.median(picture[s.centre & s.valid]) / max(np.percentile(picture[s.valid], 99), 1.0))
        rows.append(row)
    out["REAL rose1_dvc (train, 25)"] = spread(rows, KEYS)
    return out


def simulated(name: str) -> dict:
    rows, eyes = [], []
    for sample in cl.ids(name):
        picture = cl.image(name, sample)
        row = picture_numbers(picture)
        if name.endswith("_svc"):
            row.update(with_superficial_labels(picture, cl.label(name, "thick", sample), cl.label(name, "thin", sample)))
            row["all_label_fraction"] = float(cl.label(name, "all", sample).mean())
        else:
            lines = cl.label(name, "thin", sample)
            if lines.any():
                row["deep_line_over_p99"] = float(np.median(picture[lines]) / max(np.percentile(picture, 99), 1.0))
        rows.append(row)
        eyes.append(cl.seed_of(sample))
    return spread(rows, KEYS, eyes)


def main() -> None:
    path = cl.OUT / "look.json"
    result = json.loads(path.read_text()) if path.exists() else {"real": {}, "sets": {}}
    if not result["real"]:
        start = time.time()
        result["real"] = real()
        cl.write_json(path, result)
        print(f"real pictures measured in {time.time() - start:.0f} s", flush=True)
    for name in cl.set_names():
        if name not in result["sets"]:
            start = time.time()
            result["sets"][name] = simulated(name)
            cl.write_json(path, result)
            print(f"{name} measured in {time.time() - start:.0f} s", flush=True)

    def v(e: dict, k: str, d: int = 1, what: str = "mean") -> str:
        return f"{e[k][what]:.{d}f}" if k in e and what in e[k] else "-"

    for slab, real_names in (("svc", ["REAL giarratano (train, 21 regions)", "REAL rose1_svc (train, 25)", "REAL octa500 (train, 140; ILM-OPL)"]), ("dvc", ["REAL rose1_dvc (train, 25)"])):
        print(f"\n{slab.upper()} LOOK: mean grey | sd | p5 / p50 / p99 | zeros | levels | grain | bright dots | density (Otsu) | rows / columns standing out | zone grey / p99 | "
              "capillary / wide | between / wide | wide grey | deep line / p99")
        entries = [(n, result["real"][n]) for n in real_names] + [(n, e) for n, e in result["sets"].items() if n.endswith(slab)]
        for n, e in entries:
            print(f"  {n:36s} {v(e, 'mean')} | {v(e, 'sd')} | {v(e, 'p5', 0)} / {v(e, 'p50', 0)} / {v(e, 'p99', 0)} | {v(e, 'zeros', 3)} | {v(e, 'levels', 0)} | {v(e, 'grain', 2)} | "
                  f"{v(e, 'bright_dots', 4)} | {v(e, 'density_otsu', 2)} | {v(e, 'rows_standing_out', 2)} / {v(e, 'columns_standing_out', 2)} | {v(e, 'zone_grey_over_p99', 3)} | "
                  f"{v(e, 'capillary_over_wide', 2)} | {v(e, 'between_over_wide', 2)} | {v(e, 'wide_vessel_grey', 0)} | {v(e, 'deep_line_over_p99', 2)}")
        print(f"\n{slab.upper()} VARIETY: sd between pictures (simulated: between eyes / within an eye) of: mean grey | sd of grey | density (Otsu) | zone radius um [mean] | zone offset um [mean] | labels/all fraction")
        for n, e in entries:
            def s(k: str, d: int = 1) -> str:
                if k not in e:
                    return "-"
                if "sd_between_eyes" in e[k]:
                    return f"{e[k]['sd']:.{d}f} ({e[k]['sd_between_eyes']:.{d}f} / {e[k]['sd_within_eye']:.{d}f})"
                return f"{e[k]['sd']:.{d}f}"
            print(f"  {n:36s} {s('mean')} | {s('sd')} | {s('density_otsu', 3)} | {s('zone_radius_um', 0)} [{v(e, 'zone_radius_um', 0)}] | {s('zone_offset_um', 0)} [{v(e, 'zone_offset_um', 0)}] | {s('all_label_fraction', 3)}")


if __name__ == "__main__":
    main()
